"""Native preparation and rendering, including bounded-memory full-frame processing."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import sys
import time
import numpy as np
from PIL import Image
from . import __version__
from .core import process, validate_config, validate_metadata, valid_region
from .data import read_bundle, write_bundle, read_raw, crop_bayer


def dump(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False)+"\n", encoding="utf-8")


def render_tiled(raw, metadata, config=None, tile=512):
    """16 sensor pixels cover the maximum composite filter radius (12).

    Internal tile boundaries have real image context. Only actual image boundaries
    use reflection. Tiles and origins are even to preserve Bayer phase.
    """
    if not isinstance(tile,int) or tile < 2 or tile % 2:
        raise ValueError("Tile size must be a positive even integer")
    validate_config(config)
    validate_metadata(metadata)
    valid_region(metadata,raw.shape)
    h,w=raw.shape
    output=np.empty((h,w,3),dtype=np.uint8)
    for y in range(0,h,tile):
        for x in range(0,w,tile):
            y0,x0=max(0,y-16),max(0,x-16)
            y1,x1=min(h,y+tile+16),min(w,x+tile+16)
            a,m=crop_bayer(raw,metadata,y0,x0,y1-y0,x1-x0)
            # Evaluation ROI belongs to the complete input, not these work tiles.
            m.pop('valid_region',None)
            result=process(a,m,config)['rgb']
            oh,ow=min(tile,h-y),min(tile,w-x)
            output[y:y+oh,x:x+ow]=result[y-y0:y-y0+oh,x-x0:x-x0+ow]
    return output


def main(argv=None):
    parser=argparse.ArgumentParser(prog="isp-lab",description=__doc__)
    commands=parser.add_subparsers(dest="command",required=True)
    prepare=commands.add_parser("prepare",help="Decode a supported Bayer camera file into a lossless bundle")
    prepare.add_argument("input",type=Path)
    prepare.add_argument("--output",type=Path,required=True)
    prepare.add_argument("--crop",nargs=4,type=int,metavar=("Y","X","HEIGHT","WIDTH"))
    run=commands.add_parser("run",help="Render a bundle or local RAW file")
    run.add_argument("input",type=Path)
    run.add_argument("--output",type=Path,required=True)
    run.add_argument("--config",type=Path)
    args=parser.parse_args(argv)
    try:
        if args.output.exists():
            raise FileExistsError("Output already exists; choose a new run directory")
        if args.command=="prepare":
            a,m,_=read_raw(args.input)
            m.update(source_filename=args.input.name,source_sha256=hashlib.sha256(args.input.read_bytes()).hexdigest())
            if args.crop: a,m=crop_bayer(a,m,*args.crop)
            write_bundle(args.output,a,m)
        else:
            cfg=validate_config(json.loads(args.config.read_text(encoding="utf-8")) if args.config else None)
            a,m=read_bundle(args.input) if args.input.is_dir() else read_raw(args.input)[:2]
            start=time.perf_counter()
            if a.size <= 1024**2:
                result=process(a,m,cfg)
                rgb=result['rgb']
                metrics={'stats':result['stats'],'timings_ms':result['timings']}
            else:
                rgb=render_tiled(a,m,cfg)
                metrics={'mode':'512px tiles with 16px context', 'stats':{
                    'display_zero_pct':float(np.mean(rgb==0)*100),
                    'display_max_pct':float(np.mean(rgb==255)*100)}}
            metrics['elapsed_s']=time.perf_counter()-start
            args.output.mkdir(parents=True)
            Image.fromarray(rgb).save(args.output/'output.png')
            dump(args.output/'config.json',cfg)
            dump(args.output/'metrics.json',metrics)
            dump(args.output/'provenance.json',{'pipeline_version':__version__,'python':platform.python_version(),
                  'numpy':np.__version__,'metadata':m,'orientation':'native sensor coordinates; no display rotation'})
        return 0
    except (ValueError,OSError,KeyError) as error:
        print(f"isp-lab: {error}",file=sys.stderr)
        return 2


if __name__=='__main__':
    raise SystemExit(main())
