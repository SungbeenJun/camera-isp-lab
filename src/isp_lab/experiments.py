"""Frozen-reference evaluation on scene-separated real paired RAW crops."""
import numpy as np
from .core import process, default_config, valid_region
from .metrics import psnr, ssim


def validate_split(samples):
    seen={}
    for sample in samples:
        scene,split=sample['scene'],sample['split']
        if split not in ('tune','evaluation'): raise ValueError('Unknown split')
        if scene in seen and seen[scene]!=split: raise ValueError(f'Physical scene {scene} leaks across splits')
        seen[scene]=split
    if set(seen.values())!={'tune','evaluation'}: raise ValueError('Both tuning and evaluation scenes are required')


def roi(metadata,shape=None):
    y,x,h,w=valid_region(metadata,shape if shape is not None else metadata.get('shape'))
    return np.s_[y:y+h,x:x+w]


def fixed_reference(reference,metadata):
    """Reference color/tone path is invariant to every candidate setting."""
    return process(reference,metadata,default_config())['stages']['output'][roi(metadata,reference.shape)].copy()


def paired_scores(noisy,reference,metadata,config,include_ssim=True):
    if noisy.shape!=reference.shape or metadata.get('domain') not in ('normalized_bayer','normalized_unclipped_bayer'):
        raise ValueError('Require registered, normalized Bayer pairs')
    result=process(noisy,metadata,config); region=roi(metadata,noisy.shape)
    rendered=fixed_reference(reference,metadata)
    candidate=result['stages']['output'][region]
    # RAW scores describe RAW placement only, never a post-demosaic RGB filter.
    raw_score=psnr(result['stages']['raw_denoised'][region],reference[region],1.) if result['config']['denoise_position']=='raw' else None
    return {'raw_psnr_db':raw_score,'srgb_psnr_db':psnr(candidate,rendered,1.),
            'srgb_ssim':ssim(candidate,rendered,1.) if include_ssim else None,
            'negative_pct':result['stats']['negative_pct'],'clipped_high_pct':result['stats']['clipped_high_pct'],
            'timings_ms':result['timings']}


def scene_average(rows,key):
    scenes=sorted({r['scene'] for r in rows})
    means={s:float(np.mean([r[key] for r in rows if r['scene']==s])) for s in scenes}
    return {'per_scene':means,'mean':float(np.mean(list(means.values())))}
