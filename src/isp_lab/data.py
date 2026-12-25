"""Native RAW decoding and lossless, portable Bayer bundles."""
import copy
import hashlib
import json
from pathlib import Path
import numpy as np
from .core import validate_raw, validate_metadata, valid_region

DTYPES={"uint16":"<u2","float32":"<f4","float64":"<f8"}
RGB_TO_XYZ=np.array([[.4124564,.3575761,.1804375],[.2126729,.7151522,.0721750],[.0193339,.1191920,.9503041]])


def camera_to_srgb(xyz_to_camera):
    """D65 row-normalized inverse of XYZ-to-camera times sRGB-to-XYZ.

    This is a fixed-illuminant approximation, not a dual-illuminant DNG
    profile implementation. Input comes from LibRaw cam_xyz / DNG matrix.
    White balance is applied separately to the mosaic.
    """
    matrix=np.asarray(xyz_to_camera,dtype=float)
    if matrix.shape!=(3,3) or not np.isfinite(matrix).all(): raise ValueError("Invalid XYZ-to-camera matrix")
    rgb_to_camera=matrix@RGB_TO_XYZ
    sums=rgb_to_camera.sum(axis=1)
    if np.any(np.abs(sums)<1e-10): raise ValueError("Degenerate camera matrix")
    rgb_to_camera/=sums[:,None]
    if np.linalg.cond(rgb_to_camera)>1e5: raise ValueError("Singular camera matrix")
    return np.linalg.inv(rgb_to_camera)


def crop_bayer(raw,metadata,y,x,height,width):
    if any(isinstance(v,bool) or not isinstance(v,(int,np.integer)) for v in (y,x,height,width)):
        raise ValueError("Crop coordinates must be integers")
    if min(y,x)<0 or min(height,width)<2 or height%2 or width%2 or y+height>raw.shape[0] or x+width>raw.shape[1]:
        raise ValueError("Crop is outside the image or has an odd size")
    m=copy.deepcopy(metadata); tile=np.array(list(m["pattern"])).reshape(2,2)
    order=[((r+y)%2)*2+(c+x)%2 for r in range(2) for c in range(2)]
    m["pattern"]="".join(tile.ravel()[order])
    for field in ("black_level","white_level"):
        if field in m: m[field]=[m[field][i] for i in order]
    old=m.get("crop_origin",[0,0]); m["crop_origin"]=[old[0]+y,old[1]+x]
    return raw[y:y+height,x:x+width].copy(),m


def write_bundle(path,raw,metadata,reference=None):
    path=Path(path)
    if path.exists() and any(path.iterdir()): raise FileExistsError(f"Output already exists: {path}")
    validate_raw(raw,metadata.get("pattern"))
    validate_metadata(metadata)
    valid_region(metadata,raw.shape)
    dtype=np.dtype(raw.dtype).name
    if dtype not in DTYPES: raise ValueError("Supported bundle dtypes: uint16, float32, float64")
    m=copy.deepcopy(metadata)
    m.update(schema_version=1,shape=list(raw.shape),dtype=dtype)
    payload=np.asarray(raw,dtype=DTYPES[dtype]).tobytes(order="C")
    m["payload_sha256"]=hashlib.sha256(payload).hexdigest()
    if reference is not None:
        if reference.shape!=raw.shape or not np.isfinite(reference).all(): raise ValueError("Reference must match RAW shape")
        reference_bytes=np.asarray(reference,dtype=DTYPES[dtype]).tobytes(order="C")
        m["reference_sha256"]=hashlib.sha256(reference_bytes).hexdigest()
    json_text=json.dumps(m,indent=2,allow_nan=False)
    path.mkdir(parents=True,exist_ok=True)
    (path/"raw.bin").write_bytes(payload)
    if reference is not None: (path/"reference.bin").write_bytes(reference_bytes)
    (path/"metadata.json").write_text(json_text,encoding="utf8")


def read_bundle(path,reference=False):
    path=Path(path); m=json.loads((path/"metadata.json").read_text(encoding="utf8"))
    shape=m.get("shape",[]); dtype=m.get("dtype")
    if m.get("schema_version")!=1 or dtype not in DTYPES or len(shape)!=2 or any(type(v) is not int or v<2 or v%2 for v in shape) or shape[0]*shape[1]>64_000_000:
        raise ValueError("Invalid or oversized Bayer bundle")
    name="reference.bin" if reference else "raw.bin"
    file=path/name; expected=shape[0]*shape[1]*np.dtype(DTYPES[dtype]).itemsize
    if file.stat().st_size!=expected: raise ValueError("Bundle payload size does not match metadata")
    payload=file.read_bytes(); key="reference_sha256" if reference else "payload_sha256"
    if hashlib.sha256(payload).hexdigest()!=m.get(key): raise ValueError("Bundle checksum mismatch")
    a=np.frombuffer(payload,dtype=DTYPES[dtype]).reshape(shape).copy()
    validate_raw(a,m.get("pattern"))
    validate_metadata(m)
    valid_region(m,a.shape)
    return a,m


def read_raw(path):
    import rawpy
    with rawpy.imread(str(path)) as raw:
        if raw.raw_pattern is None or raw.raw_pattern.shape!=(2,2): raise ValueError("Only Bayer camera RAW is supported")
        a=raw.raw_image_visible.copy(); h,w=a.shape
        a=a[:h-h%2,:w-w%2]
        colors=raw.raw_colors_visible[:2,:2].ravel(); desc=raw.color_desc.decode("ascii")
        pattern="".join(desc[int(c)] for c in colors)
        validate_raw(a,pattern)
        gains=np.asarray(raw.camera_whitebalance,dtype=float)
        if len(gains)<3 or min(gains[:3])<=0: raise ValueError("Missing usable as-shot white balance")
        wb=[gains[desc.index(c)] for c in "RGB"]; wb=np.asarray(wb)/wb[1]
        white=raw.camera_white_level_per_channel
        if white is None: white=[raw.white_level]*4
        xyz=np.asarray(raw.rgb_xyz_matrix[:3],dtype=float)
        matrix=camera_to_srgb(xyz)
        other=raw.other
        m=dict(pattern=pattern,domain="sensor_dn",black_level=[float(raw.black_level_per_channel[int(c)]) for c in colors],
               white_level=[float(white[int(c)]) for c in colors],white_balance=wb.tolist(),
               camera_to_srgb=matrix.tolist(),xyz_to_camera=xyz.tolist(),
               color_transform="LibRaw cam_xyz; D65 sRGB matrix product, row normalization, inversion. Approximate fixed illuminant.",
               original_shape=list(a.shape),crop_origin=[0,0],orientation=int(raw.sizes.flip),
               iso=float(other.iso_speed),exposure_seconds=float(other.shutter_speed),aperture=float(other.aperture),
               focal_length=float(other.focal_length),decoder=f"rawpy {rawpy.__version__}")
        # A separately labelled LibRaw view helps inspect composition and color.
        context=raw.postprocess(use_camera_wb=True,half_size=True,no_auto_bright=False,output_bps=8)
    return a,m,context
