"""NumPy-only reference ISP, shared unchanged by native Python and Pyodide.

Linear stages preserve signed values and highlight headroom. All spatial
filters reflect at boundaries; curated bundles include additional context.
MHC coefficients: Malvar, He & Cutler, ICASSP 2004, equations 4-7.
"""
from time import perf_counter
import numpy as np

PATTERNS = ("RGGB", "BGGR", "GRBG", "GBRG")
RANGES = {"exposure_ev": (-5, 5), "black_offset": (-.05, .05),
          "wb_r": (.1, 8), "wb_g": (.1, 8), "wb_b": (.1, 8),
          "noise_spatial": (.1, 2), "noise_sigma": (.0001, .5),
          "tone_strength": (0, 2), "sharpen": (0, 3)}


def default_config():
    return dict(exposure_ev=0., black_offset=0., wb_r=1., wb_g=1., wb_b=1.,
                demosaic="mhc", denoise="none", denoise_position="raw",
                noise_spatial=1., noise_sigma=.025, tone_strength=0.,
                sharpen=0., clip_negative=False)


def validate_config(config=None):
    cfg=default_config()
    if config is not None:
        if not isinstance(config, dict) or set(config)-set(cfg):
            raise ValueError("Configuration contains unsupported fields")
        cfg.update(config)
    for name,(lo,hi) in RANGES.items():
        value=cfg[name]
        if isinstance(value,bool) or not isinstance(value,(int,float)) or not np.isfinite(value) or not lo<=value<=hi:
            raise ValueError(f"{name} must be finite and between {lo} and {hi}")
    for name,choices in {"demosaic":("bilinear","mhc"),"denoise":("none","gaussian","bilateral"),"denoise_position":("raw","rgb")}.items():
        if cfg[name] not in choices: raise ValueError(f"Unsupported {name}")
    if not isinstance(cfg["clip_negative"],bool): raise ValueError("clip_negative must be boolean")
    return cfg


def validate_raw(raw, pattern):
    a=np.asarray(raw,dtype=np.float64)
    if pattern not in PATTERNS: raise ValueError("Only RGGB, BGGR, GRBG, GBRG Bayer mosaics are supported")
    if a.ndim!=2 or min(a.shape)<2 or any(n%2 for n in a.shape):
        raise ValueError("Bayer input must have even height and width, at least 2 by 2")
    if not np.isfinite(a).all(): raise ValueError("RAW input contains non-finite values")
    return a


def convolve(a,kernel):
    """Small explicit spatial convolution; channel axes are never padded."""
    k=np.asarray(kernel,dtype=np.float64); radius=k.shape[0]//2
    pads=[(radius,radius),(radius,radius)]+([(0,0)] if a.ndim==3 else [])
    p=np.pad(a,pads,mode="reflect"); result=np.zeros_like(a,dtype=np.float64)
    h,w=a.shape[:2]
    for y,x in np.argwhere(k!=0):
        result += k[y,x]*p[y:y+h,x:x+w]
    return result


def demosaic(raw, pattern="RGGB", method="mhc"):
    a=validate_raw(raw,pattern)
    if method not in ("bilinear","mhc"): raise ValueError("Unsupported demosaicer")
    masks=np.zeros((*a.shape,3),dtype=bool)
    for i,c in enumerate(pattern): masks[i//2::2,i%2::2,"RGB".index(c)]=True
    rgb=np.zeros((*a.shape,3))
    if method=="bilinear":
        kernels=[[[1,2,1],[2,4,2],[1,2,1]],[[0,1,0],[1,4,1],[0,1,0]],[[1,2,1],[2,4,2],[1,2,1]]]
        for c,k in enumerate(kernels):
            weights=convolve(masks[:,:,c].astype(float),k)
            rgb[:,:,c]=convolve(a*masks[:,:,c],k)/weights
    else:
        green=np.array([[0,0,-1,0,0],[0,0,2,0,0],[-1,2,4,2,-1],[0,0,2,0,0],[0,0,-1,0,0]])/8
        horizontal=np.array([[0,0,.5,0,0],[0,-1,0,-1,0],[-1,4,5,4,-1],[0,-1,0,-1,0],[0,0,.5,0,0]])/8
        cross=np.array([[0,0,-1.5,0,0],[0,2,0,2,0],[-1.5,0,6,0,-1.5],[0,2,0,2,0],[0,0,-1.5,0,0]])/8
        g=convolve(a,green); horiz=convolve(a,horizontal); vert=convolve(a,horizontal.T); opposite=convolve(a,cross)
        rgb[:,:,1]=g
        rows=np.indices(a.shape)[0]%2
        for c,letter in ((0,"R"),(2,"B")):
            same_row=rows==pattern.index(letter)//2
            rgb[:,:,c]=np.where(masks[:,:,1],np.where(same_row,horiz,vert),opposite)
    for c in range(3): rgb[:,:,c][masks[:,:,c]]=a[masks[:,:,c]]
    return rgb


def spatial_filter(a, method, spatial=1., intensity=.025):
    if method=="none": return a.copy()
    if method not in ("gaussian","bilateral"): raise ValueError("Unsupported filter")
    if not np.isfinite(spatial) or spatial<=0 or not np.isfinite(intensity) or intensity<=0:
        raise ValueError("Filter scales must be positive and finite")
    radius=min(4,max(1,int(np.ceil(2*spatial))))
    p=np.pad(a,[(radius,radius),(radius,radius)]+([(0,0)] if a.ndim==3 else []),mode="reflect")
    total=np.zeros_like(a,dtype=float); weight_sum=np.zeros(a.shape[:2])
    h,w=a.shape[:2]
    for dy in range(-radius,radius+1):
        for dx in range(-radius,radius+1):
            neighbor=p[radius+dy:radius+dy+h,radius+dx:radius+dx+w]
            weight=np.full((h,w),np.exp(-(dx*dx+dy*dy)/(2*spatial*spatial)))
            if method=="bilateral":
                distance=(neighbor-a)**2
                if a.ndim==3: distance=distance.mean(axis=2)
                weight *= np.exp(-distance/(2*intensity*intensity))
            total += neighbor*(weight[:,:,None] if a.ndim==3 else weight)
            weight_sum += weight
    return total/(weight_sum[:,:,None] if a.ndim==3 else weight_sum)


def srgb_encode(linear):
    x=np.clip(linear,0,1)
    return np.where(x<=.0031308,12.92*x,1.055*np.power(x,1/2.4)-.055)


def _vector(metadata,name,length,default=None):
    value=np.asarray(metadata.get(name,default),dtype=float)
    if value.shape!=(length,) or not np.isfinite(value).all(): raise ValueError(f"Invalid {name}")
    return value


def validate_metadata(metadata):
    if not isinstance(metadata,dict) or metadata.get('pattern') not in PATTERNS:
        raise ValueError('Metadata must specify a supported Bayer pattern')
    if metadata.get('domain') not in ('sensor_dn','normalized_bayer','normalized_unclipped_bayer'):
        raise ValueError('Input domain must explicitly describe Bayer normalization')
    if metadata['domain']=='sensor_dn':
        black=_vector(metadata,'black_level',4);white=_vector(metadata,'white_level',4)
        if np.any(white<=black):raise ValueError('White level must exceed black level at every CFA site')
    wb=_vector(metadata,'white_balance',3)
    if np.any(wb<=0):raise ValueError('White balance gains must be positive')
    matrix=np.asarray(metadata.get('camera_to_srgb'),dtype=float)
    if matrix.shape!=(3,3) or not np.isfinite(matrix).all() or np.linalg.cond(matrix)>1e5:
        raise ValueError('A finite, nonsingular camera-to-sRGB matrix is required')


def valid_region(metadata,shape):
    """Return a bounded, phase-preserving Bayer ROI; never truncate silently."""
    if not isinstance(shape,(list,tuple)) or len(shape)!=2 or any(
        isinstance(v,bool) or not isinstance(v,(int,np.integer)) or v<2 or v%2 for v in shape):
        raise ValueError('valid_region requires the actual even Bayer shape')
    region=metadata.get('valid_region',[0,0,*shape])
    if not isinstance(region,(list,tuple)) or len(region)!=4 or any(
        isinstance(v,bool) or not isinstance(v,(int,np.integer)) for v in region):
        raise ValueError('valid_region must contain four integers: y, x, height, width')
    y,x,h,w=region
    if min(y,x)<0 or min(h,w)<2 or any(v%2 for v in region) or y+h>shape[0] or x+w>shape[1]:
        raise ValueError('valid_region must be positive, bounded, and preserve Bayer phase')
    return tuple(region)


def process(raw, metadata, config=None):
    validate_metadata(metadata)
    cfg=validate_config(config); a=validate_raw(raw,metadata.get("pattern"))
    valid_region(metadata,a.shape)
    domain=metadata.get("domain")
    if domain not in ("sensor_dn","normalized_bayer","normalized_unclipped_bayer"):
        raise ValueError("Input domain must explicitly describe Bayer normalization")
    stages={"raw":a.copy()}; timings={}; start=perf_counter()
    def save(name,value):
        nonlocal start
        now=perf_counter(); timings[name]=(now-start)*1000; stages[name]=value; start=now
        return value
    normalized=a.copy()
    if domain=="sensor_dn":
        black=_vector(metadata,"black_level",4); white=_vector(metadata,"white_level",4)
        if np.any(white<=black): raise ValueError("White level must exceed black level at every CFA site")
        for i in range(4): normalized[i//2::2,i%2::2]=(a[i//2::2,i%2::2]-black[i])/(white[i]-black[i])
    normalized-=cfg["black_offset"]
    if cfg["clip_negative"]: normalized=np.maximum(normalized,0)
    save("normalized",normalized)
    filtered=normalized.copy()
    if cfg["denoise_position"]=="raw" and cfg["denoise"]!="none":
        for y in range(2):
            for x in range(2): filtered[y::2,x::2]=spatial_filter(normalized[y::2,x::2],cfg["denoise"],cfg["noise_spatial"],cfg["noise_sigma"])
    save("raw_denoised",filtered)
    wb=_vector(metadata,"white_balance",3)*[cfg["wb_r"],cfg["wb_g"],cfg["wb_b"]]
    if np.any(wb<=0): raise ValueError("White balance gains must be positive")
    balanced=filtered.copy()
    for i,c in enumerate(metadata["pattern"]): balanced[i//2::2,i%2::2]*=wb["RGB".index(c)]
    save("white_balanced",balanced)
    rgb=save("demosaiced",demosaic(balanced,metadata["pattern"],cfg["demosaic"]))
    matrix=np.asarray(metadata.get("camera_to_srgb"),dtype=float)
    if matrix.shape!=(3,3) or not np.isfinite(matrix).all() or np.linalg.cond(matrix)>1e5:
        raise ValueError("A finite, nonsingular camera-to-sRGB matrix is required")
    linear=save("color_corrected",rgb@matrix.T)
    if cfg["denoise_position"]=="rgb": linear=spatial_filter(linear,cfg["denoise"],cfg["noise_spatial"],cfg["noise_sigma"])
    save("rgb_denoised",linear)
    exposed=save("exposed",linear*(2.**cfg["exposure_ev"]))
    tone=save("tone_mapped",exposed/(1+cfg["tone_strength"]*np.maximum(exposed,0)))
    sharpened=tone
    if cfg["sharpen"]:
        smooth=spatial_filter(tone,"gaussian",1.,.025)
        sharpened=tone+cfg["sharpen"]*(tone-smooth)
    save("sharpened",sharpened)
    encoded=save("output",srgb_encode(sharpened))
    rgb8=np.rint(encoded*255).astype(np.uint8)
    stats={"clipped_high_pct":float(np.mean(sharpened>=1)*100),
           "negative_pct":float(np.mean(sharpened<0)*100),
           "raw_min":float(a.min()),"raw_max":float(a.max()),
           "normalized_mean":float(normalized.mean()),
           "histogram":[np.histogram(encoded[:,:,c],bins=64,range=(0,1))[0].tolist() for c in range(3)]}
    return dict(stages=stages,rgb=rgb8,stats=stats,timings=timings,config=cfg)
