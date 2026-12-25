"""Create the committed CC0 native-resolution crops after visual scene inspection."""
import hashlib
import json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from isp_lab.core import process
from isp_lab.data import read_raw,crop_bayer,write_bundle

ROOT=Path(__file__).resolve().parents[1]
# Coordinates are visible sensor coordinates, selected on the decoded overview.
CHOICES={
 'pixls-131':('Warm indoor still life',1250,2120,'Shadows, glass and mixed warm color'),
 'pixls-830':('Woven fabric',1160,1860,'High-ISO texture and detail smoothing'),
 'pixls-880':('Printed color target',1570,2540,'Saturated patches and sharp printed edges; no calibrated target reference'),
 'pixls-1035':('Butterfly and petals',990,3660,'Fine edges and saturated natural color'),
 'pixls-1325':('Spring branches',1260,760,'Fine branches against a bright sky'),
 'pixls-2249':('Board game shelf',1380,1280,'Lettering, shadow detail and colored packaging')}


def main():
    sources=json.loads((ROOT/'data/manifest.json').read_text())['sources']; samples=[]
    for s in sources:
        name,y,x,focus=CHOICES[s['id']]; target=ROOT/'data/samples'/s['id']
        if target.exists():
            m=json.loads((target/'metadata.json').read_text())
        else:
            raw,m,overview=read_raw(ROOT/'data/raw'/s['filename'])
            a,m=crop_bayer(raw,m,y,x,544,544)
            m.update(id=s['id'],name=name,camera=s['camera'],focus=focus,source_url=s['url'],source_sha256=s['sha256'],
                     license='CC0-1.0',source_author='raw.pixls.us contributor; name unavailable in catalog',
                     acquired='2026-12-25',halo=16,valid_region=[16,16,512,512],source_filename=s['filename'])
            # A full-scene gray-world comparison, not an illuminant ground truth.
            means={c:[] for c in 'RGB'}
            for i,c in enumerate(m['pattern']):
                plane=raw[i//2::2,i%2::2].astype(float)
                means[c].append(float(np.maximum(plane-m['black_level'][i],0).mean()/(m['white_level'][i]-m['black_level'][i])))
            means={c:float(np.mean(v)) for c,v in means.items()}
            m['gray_world_white_balance']=[means['G']/means[c] for c in 'RGB']
            write_bundle(target,a,m)
            Image.fromarray(process(a,m)['rgb'][16:-16,16:-16]).save(target/'preview.png')
            image=Image.fromarray(overview); image.thumbnail((600,420))
            draw=ImageDraw.Draw(image); sy=image.height/raw.shape[0]; sx=image.width/raw.shape[1]
            draw.rectangle((x*sx,y*sy,(x+544)*sx,(y+544)*sy),outline='#49f3ba',width=3)
            image.save(target/'overview.jpg',quality=88)
        samples.append({'id':s['id'],'name':name,'camera':s['camera'],'focus':focus,'group':'Camera RAW','path':f'samples/{s["id"]}'})
        print(s['id'],m['pattern'],m['crop_origin'],flush=True)
    (ROOT/'data/camera-samples.json').write_text(json.dumps(samples,indent=2)+'\n')

if __name__=='__main__': main()
