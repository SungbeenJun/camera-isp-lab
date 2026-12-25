"""Reproduce the four real-data studies and their publication artifacts."""
from pathlib import Path
import json,platform,subprocess,time,hashlib,os
os.environ.setdefault('MPLCONFIGDIR',str(Path(__file__).resolve().parents[1]/'.cache/matplotlib'))
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from isp_lab.core import process,default_config
from isp_lab.data import read_bundle
from isp_lab.experiments import validate_split,paired_scores,scene_average,roi
from isp_lab.metrics import psnr

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'reports';OUT.mkdir(exist_ok=True)
DOC=ROOT/'docs/experiments';DOC.mkdir(parents=True,exist_ok=True)
plt.rcParams.update({'figure.facecolor':'#f5f7f5','axes.facecolor':'#f5f7f5','font.size':10,'axes.spines.top':False,'axes.spines.right':False})


def dump(path,obj):path.write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n',encoding='utf-8')
def image(name,rgb):Image.fromarray(rgb).save(OUT/name)
def view(result):return result['rgb'][16:-16,16:-16]
def montage(name,images,labels):
    fig,axes=plt.subplots(1,len(images),figsize=(4*len(images),4.3),squeeze=False)
    for ax,a,label in zip(axes[0],images,labels):ax.imshow(a);ax.set_title(label);ax.axis('off')
    fig.tight_layout();fig.savefig(OUT/name,dpi=140);plt.close(fig)
def table(rows,columns):
    return '| '+' | '.join(label for key,label in columns)+' |\n|'+'|'.join('---' for _ in columns)+'|\n'+'\n'.join('| '+' | '.join(f'{r[k]:.3f}' if isinstance(r[k],float) else str(r[k]) for k,label in columns)+' |' for r in rows)+'\n'
def write_report(name,text): (DOC/name).write_text(text,encoding='utf-8')


def main():
    start=time.perf_counter();sources=json.loads((ROOT/'data/camera-samples.json').read_text())
    paired=json.loads((ROOT/'data/sidd-manifest.json').read_text());validate_split(paired['samples'])
    evidence={'protocol_version':1,'source_revision':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
      'source_dirty':bool(subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True).strip()),
      'python':platform.python_version(),'numpy':np.__version__,'platform':platform.platform(),'processor':platform.processor(),
      'dataset_revision':paired['revision'],'crop':'512x512 interior of 544x544; 16px real context',
      'metrics':'RAW signed normalized Bayer; rendered piecewise encoded sRGB float before uint8 quantization. Data range 1 for both. Fixed clean renderer; no reference filtering.'}
    evidence['implementation_sha256']={str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in [ROOT/'scripts/run_studies.py',*sorted((ROOT/'src/isp_lab').glob('*.py'))]}
    data={s['id']:read_bundle(ROOT/'data/samples'/s['id']) for s in sources+paired['samples']}
    refs={s['id']:read_bundle(ROOT/'data/samples'/s['id'],reference=True)[0] for s in paired['samples']}
    shadow=[];demo=[]
    for s in sources:
        a,m=data[s['id']];base=process(a,m,{'exposure_ev':2});luma=base['stages']['exposed'][roi(m)].mean(axis=2)
        mask=luma<=np.quantile(luma,.2)
        for name,change in [('baseline',{}),('black +0.002',{'black_offset':.002}),('black -0.002',{'black_offset':-.002}),('red gain 1.2',{'wb_r':1.2}),('early floor',{'clip_negative':True})]:
            r=process(a,m,{'exposure_ev':2,**change});v=r['stages']['exposed'][roi(m)][mask]
            shadow.append({'sample':s['id'],'variant':name,'shadow_rgb_mean':v.mean(axis=0).tolist(),
                           'shadow_mean':float(v.mean()),'below_zero_pct':float(np.mean(v<0)*100),
                           'high_clip_pct':r['stats']['clipped_high_pct']})
        b=process(a,m,{'demosaic':'bilinear'});mh=process(a,m,{'demosaic':'mhc'})
        diff=b['stages']['output'][roi(m)]-mh['stages']['output'][roi(m)]
        times={}
        for method in ['bilinear','mhc']:
            times[method]=float(np.median([process(a,m,{'demosaic':method})['timings']['demosaiced'] for _ in range(3)]))
        demo.append({'sample':s['id'],'srgb_rms_difference':float(np.sqrt(np.mean(diff**2))),
                     'max_abs_difference':float(np.max(np.abs(diff))),'bilinear_ms':times['bilinear'],'mhc_ms':times['mhc']})
        if s['id']=='pixls-2249':
            montage('01-shadow.png',[view(base),view(process(a,m,{'exposure_ev':2,'black_offset':.002})),view(process(a,m,{'exposure_ev':2,'wb_r':1.2}))],['Baseline at +2 EV','Black offset +0.002','Red gain ×1.2'])
            image('01-card.png',view(base))
        if s['id']=='pixls-880':
            montage('02-demosaic.png',[view(b),view(mh),np.rint(np.clip(np.abs(diff)*4,0,1)*255).astype('uint8')],['Bilinear','Malvar–He–Cutler','Absolute difference ×4'])
            image('02-card.png',view(mh))
    evidence['shadow']=shadow;evidence['demosaic']=demo
    grid=[{'denoise':'gaussian','noise_spatial':v} for v in [.5,1.]]+[
        {'denoise':'bilateral','noise_spatial':spatial,'noise_sigma':sigma} for spatial in [.5,1.] for sigma in [.01,.025,.05]]
    tuning=[]
    for config in grid:
        rows=[]
        for s in paired['samples']:
            if s['split']!='tune':continue
            a,m=data[s['id']];r=process(a,m,config)
            rows.append({'sample':s['id'],'scene':s['scene'],'raw_psnr_db':psnr(r['stages']['raw_denoised'][roi(m)],refs[s['id']][roi(m)],1)})
        tuning.append({'config':config,'rows':rows,'score':scene_average(rows,'raw_psnr_db')['mean']})
    chosen={method:max([r for r in tuning if r['config']['denoise']==method],key=lambda r:r['score'])['config'] for method in ['gaussian','bilateral']}
    dump(ROOT/'experiments/frozen-denoisers.json',chosen)
    print('Frozen on scenes 001/002:',chosen,flush=True)
    variants={'identity':{},**chosen};denoise=[];ablation=[]
    stage_variants={'identity':{},'RAW bilateral':chosen['bilateral'],
                    'RGB bilateral':{**chosen['bilateral'],'denoise_position':'rgb'},
                    'RAW + sharpen 0.75':{**chosen['bilateral'],'sharpen':.75},
                    'RAW + sharpen 1.5':{**chosen['bilateral'],'sharpen':1.5}}
    for s in paired['samples']:
        if s['split']!='evaluation':continue
        a,m=data[s['id']];ref=refs[s['id']]
        for name,config in variants.items():
            denoise.append({'sample':s['id'],'scene':s['scene'],'variant':name,**paired_scores(a,ref,m,config)})
        for name,config in stage_variants.items():
            ablation.append({'sample':s['id'],'scene':s['scene'],'variant':name,**paired_scores(a,ref,m,config)})
        print('Evaluated',s['id'],flush=True)
        if s['id']=='siddcc-0076':
            rendered={k:process(a,m,v) for k,v in stage_variants.items()};reference=process(ref,m)
            montage('03-denoise.png',[view(rendered['identity']),view(rendered['RAW bilateral']),view(reference)],['Real noisy RAW','Tuned bilateral','Estimated SIDD-CC reference'])
            image('03-card.png',view(rendered['RAW bilateral']))
            montage('04-order.png',[view(rendered[k]) for k in ['RAW bilateral','RGB bilateral','RAW + sharpen 1.5']],['Denoise in RAW','Denoise in linear RGB','RAW denoise + sharpen 1.5'])
            image('04-card.png',view(rendered['RAW + sharpen 1.5']))
            error=np.abs(rendered['RAW bilateral']['stages']['output'][roi(m)]-reference['stages']['output'][roi(m)])
            image('03-error-x4.png',np.rint(np.clip(error*4,0,1)*255).astype('uint8'))
            fig,ax=plt.subplots(figsize=(10,4))
            for key in ['RAW bilateral','RAW + sharpen 1.5']:
                a1=rendered[key]['stages']['sharpened'][roi(m)][254:259].mean(axis=(0,2));ax.plot(a1,label=key,alpha=.8,lw=1)
            ax.plot(reference['stages']['sharpened'][roi(m)][254:259].mean(axis=(0,2)),label='Fixed reference',color='black',lw=1)
            ax.set(xlabel='Sensor x in evaluated crop',ylabel='Mean linear RGB (5 rows)',title='Scene 004 / Nexus 6 / ISO 3200: a horizontal signal profile');ax.legend();fig.tight_layout();fig.savefig(OUT/'04-profile.png',dpi=140);plt.close(fig)
    evidence.update(tuning=tuning,frozen_denoisers=chosen,denoise=denoise,ablation=ablation)
    summary=[]
    for name in variants:
        rows=[r for r in denoise if r['variant']==name]
        summary.append({'variant':name,**{key:scene_average(rows,key)['mean'] for key in ['raw_psnr_db','srgb_psnr_db','srgb_ssim']}})
    stages=[]
    for name in stage_variants:
        rows=[r for r in ablation if r['variant']==name]
        stages.append({'variant':name,**{key:scene_average(rows,key)['mean'] for key in ['srgb_psnr_db','srgb_ssim']}})
    evidence.update(denoise_summary=summary,ablation_summary=stages,elapsed_s=time.perf_counter()-start)
    dump(OUT/'results.json',evidence)
    raw_gain=summary[2]['raw_psnr_db']-summary[0]['raw_psnr_db']
    sharp_change=stages[-1]['srgb_psnr_db']-stages[1]['srgb_psnr_db']
    common='\n\n## Reproduce\n\n```powershell\npython scripts/run_studies.py\n```\n\nFull per-instance records, timings, and environment are in [results.json](../../reports/results.json). These are builder-generated measurements; the owner should add their own interpretation after reproducing them.\n'
    write_report('01-shadow.md','# 01 · Shadow and color sensitivity\n\n## Question\n\nHow sensitive are dark regions to an additive black offset and multiplicative white-balance error?\n\nAll six CC0 captures use +2 EV. The shadow mask is frozen from the lowest 20% of baseline mean linear RGB. Each variant changes one factor. Black offset is a fraction of the normalized white range, not DN.\n\n![Matched shadow and color variants](../../reports/01-shadow.png)\n\n'+table(shadow,[('sample','Capture'),('variant','Change'),('shadow_mean','Mean linear RGB in fixed shadows'),('below_zero_pct','Below zero %')])+'\n## Interpretation and limits\n\nThe table measures sensitivity, not color accuracy. A common black offset propagates through unequal white-balance gains and the color matrix. Clipping negative noise changes its mean; the effect depends on how many source samples fall below black. The as-shot white balance and fixed matrix are an approximate baseline. These scenes have no calibrated reflectance reference.\n\n## Your reflection\n\nWhich crop changes most? Predict what a channel-specific black error would do, then implement and test it.\n'+common)
    write_report('02-demosaic.md','# 02 · Demosaicing trade-offs\n\n## Question\n\nHow do bilinear and Malvar–He–Cutler reconstruction differ with every later stage fixed?\n\n![Matched demosaicing views and difference](../../reports/02-demosaic.png)\n\n'+table(demo,[('sample','Capture'),('srgb_rms_difference','sRGB RMS difference'),('max_abs_difference','Maximum difference'),('bilinear_ms','Bilinear ms'),('mhc_ms','MHC ms')])+'\n## Interpretation and limits\n\nThe RMS difference quantifies disagreement, not error against ground truth. Inspect fine edges at native scale for zippering, false color, and blur. MHC uses cross-channel gradients and negative filter coefficients; it can reconstruct sharper transitions while introducing overshoot. Both preserve the measured CFA samples before the color matrix. Timings are the median of three warm native runs on 544×544 pixels; they do not predict hardware ISP throughput.\n\n## Your reflection\n\nChoose a difficult edge and explain the actual interpolation stencil. Which artifact is visible, and what alternative reference would be needed to claim accuracy?\n'+common)
    write_report('03-denoise.md','# 03 · Real noise versus detail\n\n## Question\n\nCan simple same-color RAW filters improve agreement with a paired estimated reference without erasing structure?\n\nDataset: SIDD-CC, revision `'+paired['revision']+'`. Twelve instances from four physical scenes and three phone models. Scenes 001/002 tune eight configurations. Scenes 003/004 are held out, three instances per scene. We selected one configuration per method by scene-averaged RAW PSNR and froze it before evaluation. This is a custom split of the upstream train pool.\n\n```json\n'+json.dumps(chosen,indent=2)+'\n```\n\n![Noisy, filtered and reference crop](../../reports/03-denoise.png)\n\n## Held-out scene-weighted results\n\n'+table(summary,[('variant','Method'),('raw_psnr_db','RAW PSNR dB'),('srgb_psnr_db','sRGB PSNR dB'),('srgb_ssim','sRGB SSIM')])+'\n## Per-instance evidence\n\n'+table(denoise,[('sample','Instance'),('scene','Physical scene'),('variant','Method'),('raw_psnr_db','RAW PSNR dB'),('srgb_psnr_db','sRGB PSNR dB'),('srgb_ssim','sRGB SSIM')])+'\n![Absolute rendered error multiplied by four](../../reports/03-error-x4.png)\n\n## Interpretation and limits\n\nBilateral minus identity RAW PSNR is '+f'{raw_gain:+.3f}'+' dB on the mean of two held-out scene means. Read individual rows for regressions. Gaussian filtering can reduce variance while losing texture; bilateral filtering conditions averaging on signal distance. A single range sigma does not model signal-dependent shot noise across cameras or ISO levels. The burst estimate is not perfect truth.\n\nRAW metrics retain signed values and use nominal data range 1. Rendered metrics use floating encoded sRGB, with the same unfiltered and unsharpened reference renderer for every candidate. SSIM averages valid 11×11 Gaussian windows (sigma 1.5) over channels. The 16-pixel halo is excluded. No full-dataset or leaderboard claim is made.\n\n## Your reflection\n\nFind the worst regression. Explain why a higher score can coexist with missing texture. Add a residual histogram and test a signal-dependent denoiser.\n'+common)
    write_report('04-order.md','# 04 · Stage order and sharpening\n\n## Question\n\nWhat changes when the frozen bilateral filter moves across demosaicing and color correction, or is followed by sharpening?\n\n![Denoising placement and sharpening](../../reports/04-order.png)\n\n'+table(stages,[('variant','Variant'),('srgb_psnr_db','sRGB PSNR dB'),('srgb_ssim','sRGB SSIM')])+'\n## Per-instance results\n\n'+table(ablation,[('sample','Instance'),('variant','Variant'),('srgb_psnr_db','sRGB PSNR dB'),('srgb_ssim','sRGB SSIM')])+'\n![Linear signal profile](../../reports/04-profile.png)\n\n## Interpretation and limits\n\nSharpening at 1.5 changes mean sRGB PSNR by '+f'{sharp_change:+.3f}'+' dB relative to the same RAW denoiser without sharpening. Inspect the profile for larger residual excursions. The plotted signal is a five-row mean of linear RGB, not a calibrated MTF measurement.\n\nMoving the filter changes both the noise correlation and its units. RAW sigma is in same-color samples (twice sensor pitch); RGB sigma is in sensor pixels. The bilateral RGB distance is the mean squared three-channel difference after color correction. Holding numeric settings fixed demonstrates this interaction; it does not isolate order at equal physical support or optimize RGB filtering separately. The clean reference always has denoising and sharpening disabled.\n\n## Your reflection\n\nRepeat with matched physical support and separately tuned range sigma. State which comparison isolates ordering and which compares complete practical configurations.\n'+common)
    dump(OUT/'index.json',[
      {'number':'01','title':'Shadow & color sensitivity','description':'Small offsets become visible after gain.','value':'6 captures','note':'fixed shadow masks · one factor at a time','image':'reports/01-card.png','alt':'A real board-game shelf crop at raised exposure','href':'docs/experiments/01-shadow.html'},
      {'number':'02','title':'Demosaicing trade-offs','description':'Compare reconstruction on native sensor edges.','value':f'{np.median([r["mhc_ms"] for r in demo]):.1f} ms','note':'MHC stage · median native 544² crop','image':'reports/02-card.png','alt':'Printed color patches from a real RAW photograph','href':'docs/experiments/02-demosaic.html'},
      {'number':'03','title':'Noise versus detail','description':'Tune on two scenes. Evaluate on two others.','value':f'{raw_gain:+.2f} dB','note':'bilateral vs identity · mean RAW PSNR','image':'reports/03-card.png','alt':'A denoised real smartphone RAW crop','href':'docs/experiments/03-denoise.html'},
      {'number':'04','title':'Order & sharpening','description':'Follow noise through nonlinear decisions.','value':f'{sharp_change:+.2f} dB','note':'sharpen 1.5 · change in mean sRGB PSNR','image':'reports/04-card.png','alt':'Sharpened crop showing residual noise','href':'docs/experiments/04-order.html'}])
    print(f'Studies completed in {time.perf_counter()-start:.1f}s; RAW gain {raw_gain:+.3f} dB',flush=True)


if __name__=='__main__':main()
