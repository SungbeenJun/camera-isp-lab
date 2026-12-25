"""Strict SIDD-CC MAT adapter. Dataset values are already normalized and signed."""
import struct
import numpy as np
from .data import camera_to_srgb


def mat_layout(header):
    """Locate an uncompressed real float32 2D `data` matrix in a MAT v5 file.

    Reject other representations; this narrow reader enables exact HTTP range
    crops of the pinned public release. It is not a general MATLAB parser.
    """
    if len(header)<184 or header[126:128]!=b'IM' or struct.unpack_from('<I',header,128)[0]!=14:
        raise ValueError('Expected an uncompressed little-endian MAT v5 matrix')
    pos=136
    def element():
        nonlocal pos
        tag=struct.unpack_from('<I',header,pos)[0]
        if tag>>16:
            kind,size=tag&65535,tag>>16; start=pos+4; pos+=8
        else:
            kind,size=struct.unpack_from('<II',header,pos); start=pos+8; pos=start+(size+7)//8*8
        return kind,size,start
    kind,size,start=element()
    flags=struct.unpack_from('<I',header,start)[0]
    if kind!=6 or flags&0xFF!=7 or flags&0x800: raise ValueError('Expected real single-precision data')
    kind,size,start=element()
    if kind!=5 or size!=8: raise ValueError('Expected two dimensions')
    shape=struct.unpack_from('<ii',header,start)
    if any(s<2 or s%2 for s in shape) or np.prod(shape)>64_000_000: raise ValueError('Invalid Bayer dimensions')
    kind,size,start=element()
    if kind!=1 or header[start:start+size]!=b'data': raise ValueError('Expected the data variable')
    kind,size,start=element()
    if kind!=7 or size!=shape[0]*shape[1]*4: raise ValueError('Invalid float32 payload')
    return start,shape


def sidd_metadata(meta):
    neutral=np.asarray(meta['AsShotNeutral'],dtype=float).reshape(3)
    if not np.isfinite(neutral).all() or np.any(neutral<=0): raise ValueError('Invalid AsShotNeutral')
    wb=1/neutral; wb/=wb[1]
    matrix=np.asarray(meta['ColorMatrix2'],dtype=float).reshape(3,3)
    pattern=str(meta['cfa_str']).upper()
    if pattern not in ('RGGB','BGGR','GRBG','GBRG'): raise ValueError('Unsupported CFA')
    return dict(pattern=pattern,domain='normalized_unclipped_bayer',white_balance=wb.tolist(),
                camera_to_srgb=camera_to_srgb(matrix).tolist(),xyz_to_camera=matrix.tolist(),
                source_black_level=float(meta['BlackLevel']),source_white_level=float(meta['WhiteLevel']),
                preprocessing='Black-subtracted and normalized by source; negative values retained; no second normalization.',
                color_transform='SIDD-CC ColorMatrix2; D65 row-normalized inverse approximation.',orientation=0)
