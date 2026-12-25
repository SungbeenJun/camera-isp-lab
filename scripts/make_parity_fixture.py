"""Prepare native expectations for the actual browser-worker QA (not synthetic images)."""
from pathlib import Path
import json
from isp_lab.core import process
from isp_lab.data import read_bundle

ROOT=Path(__file__).resolve().parents[1]
cases=[]
for sample,config in [('pixls-2249',{}),('siddcc-0019',{'denoise':'bilateral','demosaic':'bilinear','sharpen':.75,'exposure_ev':1})]:
    a,m=read_bundle(ROOT/'data/samples'/sample);r=process(a,m,config)
    probes={k:{'mean':float(v.mean()),'min':float(v.min()),'max':float(v.max()),'samples':v.ravel()[::max(1,v.size//32)][:32].tolist()} for k,v in r['stages'].items()}
    cases.append({'sample':sample,'config':config,'probes':probes,'rgb':r['rgb'][16:-16,16:-16].ravel().tolist()})
(ROOT/'dist/qa-parity.json').write_text(json.dumps(cases))
print('Native parity fixture prepared for two real crops')
