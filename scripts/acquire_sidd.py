"""Download exact column strips from a pinned, uncompressed SIDD-CC release.

Only ~160 MB is transferred for 12 noisy/reference pairs. Committed 544x544
bundles contain the exact original float32 samples, not resized imagery.
"""
from concurrent.futures import ThreadPoolExecutor
import hashlib
from io import BytesIO
import json
from pathlib import Path
import urllib.request
import numpy as np
from scipy.io import loadmat
from PIL import Image
from isp_lab.sidd import mat_layout,sidd_metadata
from isp_lab.data import write_bundle
from isp_lab.core import process

ROOT=Path(__file__).resolve().parents[1]
MANIFEST=json.loads((ROOT/'data/sidd-manifest.json').read_text())
BASE=f'https://huggingface.co/datasets/MhdMohammadi/SIDD-CC/resolve/{MANIFEST["revision"]}/'


def byte_range(url,start,end):
    req=urllib.request.Request(url+f'?download=true&range={start}-{end}',headers={'Range':f'bytes={start}-{end}'})
    with urllib.request.urlopen(req,timeout=90) as r:
        expected=f'bytes {start}-{end}/'
        if r.status!=206 or not r.headers.get('Content-Range','').startswith(expected):
            raise ValueError('Server did not honor the exact byte range')
        data=r.read(end-start+2)
    if len(data)!=end-start+1: raise ValueError('Truncated range response')
    return data


def crop_remote(path):
    url=BASE+path; offset,(h,w)=mat_layout(byte_range(url,0,4095))
    y,x=(h//2-272)//2*2,(w//2-272)//2*2
    start=offset+x*h*4; end=start+544*h*4-1
    payload=byte_range(url,start,end)
    a=np.frombuffer(payload,dtype='<f4').reshape((h,544),order='F')[y:y+544].copy()
    return a,{'original_shape':[h,w],'crop_origin':[y,x],'range':[start,end],
              'range_sha256':hashlib.sha256(payload).hexdigest(),'source_url':url}


def acquire(s):
    target=ROOT/'data/samples'/s['id']
    if target.exists(): return
    noisy,provenance=crop_remote(s['path'])
    clean,ref_provenance=crop_remote(s['path'].replace('_NOISY_','_GT_'))
    if provenance['original_shape']!=ref_provenance['original_shape']: raise ValueError('Pair mismatch')
    meta_url=BASE+s['path'].replace('_NOISY_','_METADATA_')
    raw_meta=urllib.request.urlopen(meta_url,timeout=45).read()
    m=sidd_metadata(loadmat(BytesIO(raw_meta),simplify_cells=True))
    m.update(s); m.update(provenance)
    m.update(name=f'Scene {s["scene"]} / {s["camera"]} / ISO {s["iso"]}',dataset='SIDD-CC',
             dataset_revision=MANIFEST['revision'],license='SIDD terms of use (upstream MIT)',
             source_author='SIDD: Abdelhamed, Lin, Brown; SIDD-CC: Mohammadi et al.',
             reference_provenance=ref_provenance,metadata_source=meta_url,acquired='2026-12-25',
             reference_description='SIDD-CC burst-averaged estimated reference, not noise-free physical truth',
             halo=16,valid_region=[16,16,512,512])
    write_bundle(target,noisy,m,reference=clean)
    Image.fromarray(process(noisy,m)['rgb'][16:-16,16:-16]).save(target/'preview.png')
    print(s['id'],noisy.shape,float(noisy.min()),s['split'],flush=True)


def main():
    with ThreadPoolExecutor(max_workers=3) as pool: list(pool.map(acquire,MANIFEST['samples']))

if __name__=='__main__': main()
