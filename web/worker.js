// Module worker: the numerical implementation is the repository's Python core.
import {loadPyodide} from 'https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.mjs';
let py, pending=null, busy=false, active=null;
async function checked(url){const r=await fetch(url);if(!r.ok)throw Error(`${url}: HTTP ${r.status}`);return r;}
const ready=(async()=>{
 postMessage({type:'status',text:'Starting Python runtime…'});
 py=await loadPyodide(); await py.loadPackage('numpy');
 py.FS.mkdirTree('/home/pyodide/isp_lab');
 for(const name of ['__init__.py','core.py'])py.FS.writeFile(`/home/pyodide/isp_lab/${name}`,await (await checked(`python/${name}`)).text());
 await py.runPythonAsync(`
import json, base64, hashlib
import numpy as np
from isp_lab.core import process, srgb_encode, validate_raw
_cache = {}
_last = None
def _bundle(sample, metadata_text, payload):
    m = json.loads(metadata_text)
    shape=m.get('shape',[]); dtype=m.get('dtype')
    dtypes={'uint16':'<u2','float32':'<f4','float64':'<f8'}
    if m.get('schema_version')!=1 or dtype not in dtypes or len(shape)!=2 or any(type(v)!=int or v<2 or v%2 for v in shape) or max(shape)>1024:
        raise ValueError('Invalid browser bundle')
    b=bytes(payload)
    if len(b)!=int(np.prod(shape))*np.dtype(dtypes[dtype]).itemsize or hashlib.sha256(b).hexdigest()!=m.get('payload_sha256'):
        raise ValueError('RAW checksum or size mismatch')
    a=np.frombuffer(b,dtype=dtypes[dtype]).reshape(shape).copy()
    validate_raw(a,m['pattern'])
    _cache[sample]=(a,m)
def _render(sample,config,stage):
    global _last
    a,m=_cache[sample]
    result=process(a,m,json.loads(config))
    _last=(a,m,result,stage)
    y,x,h,w=m['valid_region']; roi=np.s_[y:y+h,x:x+w]
    v=result['stages'][stage][roi]
    if v.ndim==2:
        if stage=='raw':
            v=result['stages']['normalized'][roi]
        display=np.zeros((h,w,3))
        for i,c in enumerate(m['pattern']): display[i//2::2,i%2::2,'RGB'.index(c)]=v[i//2::2,i%2::2]
        display=srgb_encode(display)
    else: display=v if stage=='output' else srgb_encode(v)
    rgb=np.rint(np.clip(display,0,1)*255).astype(np.uint8)
    linear=result['stages']['sharpened'][roi]; output=result['stages']['output'][roi]
    stats={'clipped_high_pct':float(np.mean(linear>=1)*100),'negative_pct':float(np.mean(linear<0)*100),
           'histogram':[np.histogram(output[:,:,c],bins=64,range=(0,1))[0].tolist() for c in range(3)]}
    probes={k:{'mean':float(v.mean()),'min':float(v.min()),'max':float(v.max()),'samples':v.ravel()[::max(1,v.size//32)][:32].tolist()} for k,v in result['stages'].items()}
    return json.dumps({'pixels':base64.b64encode(rgb.tobytes()).decode(),'width':w,'height':h,
        'stats':stats,'timings':result['timings'],'config':result['config'],'probes':probes},allow_nan=False)
def _pixel(x,y):
    a,m,r,stage=_last
    oy,ox,h,w=m['valid_region']
    if not (0<=x<w and 0<=y<h): return '{}'
    v=r['stages'][stage][y+oy,x+ox]
    return json.dumps({'raw':float(a[y+oy,x+ox]),'value':v.tolist(),'stage':stage})
`);
 postMessage({type:'ready'});
})();
ready.catch(error=>postMessage({type:'error',message:`Runtime could not start: ${error.message}`}));
const loaded=new Set();
async function drain(){
 if(busy)return; busy=true;
 try{
  await ready;
  while(pending){
   const job=pending; pending=null;
   try{
    const {sample,id,config,stage}=job;
    if(!loaded.has(sample)){
     const [mr,br]=await Promise.all([checked(`samples/${sample}/metadata.json`),checked(`samples/${sample}/raw.bin`)]);
     const meta=await mr.text(),bytes=new Uint8Array(await br.arrayBuffer());
     py.globals.set('_sample',sample);py.globals.set('_metadata_text',meta);py.globals.set('_payload',bytes);
     py.runPython('_bundle(_sample,_metadata_text,_payload.to_py())');
     py.globals.delete('_payload');loaded.add(sample);
    }
    py.globals.set('_sample',sample);py.globals.set('_config',JSON.stringify(config));py.globals.set('_stage',stage);
    const start=performance.now();
    const result=JSON.parse(await py.runPythonAsync('_render(_sample,_config,_stage)'));
    const encoded=result.pixels;delete result.pixels;
    const bytes=Uint8Array.from(atob(encoded),c=>c.charCodeAt(0));
    active={id,sample};
    postMessage({type:'result',id,sample,stage,...result,pixels:bytes,wall_ms:performance.now()-start},[bytes.buffer]);
   }catch(error){postMessage({type:'error',id:job.id,sample:job.sample,message:error.message});}
  }
 }finally{busy=false;}
}
self.onmessage=event=>{
 const m=event.data;
 if(m.type==='pixel'){
  if(!active||busy||m.id!==active.id)return;
  py.globals.set('_px',m.x);py.globals.set('_py',m.y);
  postMessage({type:'pixel',id:m.id,...JSON.parse(py.runPython('_pixel(_px,_py)'))});
 }else{pending=m;drain().catch(error=>postMessage({type:'error',message:error.message}));}
};
