import {LabState,defaults,parseConfig,formatPixel,parseLaunch} from './state.js';
const $=id=>document.getElementById(id), state=new LabState();
let cfg={...defaults}, samples=[], metadata=null, worker, result=null, currentCanvas=null, renderTimer, ready=false;
const stageNotes={output:'Final display: clipped to [0, 1], then piecewise sRGB encoding.',raw:'False-color mosaic, black-normalized for visibility; no interpolation. Pixel readout retains original RAW units.',normalized:'False-color mosaic after black correction. Negative signal is retained unless early clipping is enabled.',raw_denoised:'Same-color CFA planes are filtered independently before white balance.',white_balanced:'False-color mosaic after as-shot gains × your relative gains.',demosaiced:'Camera RGB, shown with a display transfer for inspection; not yet color-corrected.',color_corrected:'Linear sRGB through a fixed camera matrix. The view uses sRGB encoding; readouts remain linear.',rgb_denoised:'Optional filtering in linear sRGB, after demosaicing and color correction.',exposed:'Exposure multiplies linear values by 2^EV; it cannot restore clipped sensor data.',tone_mapped:'Reinhard-style channel curve x / (1 + strength × max(x, 0)).',sharpened:'Linear unsharp mask; halos and negative undershoot remain visible in the statistics.'};
const groups=[
 ['LINEAR SIGNAL',[
  ['exposure_ev','Exposure',-5,5,.1,'EV · gain applied in linear RGB'],
  ['black_offset','Extra black subtraction',-.05,.05,.0005,'Deliberate residual error after metadata correction; +0.002 subtracts 0.2% of the white range'],
  ['clip_negative','Clip below black','checkbox','Demonstrates the bias from discarding negative samples']]],
 ['COLOR & RECONSTRUCTION',[
  ['wb_r','Red gain',.1,8,.05,'Relative to as-shot white balance'],['wb_g','Green gain',.1,8,.05,'Relative to as-shot white balance'],['wb_b','Blue gain',.1,8,.05,'Relative to as-shot white balance'],
  ['demosaic','Demosaic',{mhc:'Malvar–He–Cutler',bilinear:'Bilinear'},'MHC uses 5 × 5 linear interpolation kernels']]],
 ['NOISE & DETAIL',[
  ['denoise','Filter',{none:'Off',gaussian:'Gaussian',bilateral:'Bilateral'},'Compare smoothing with edge preservation'],
  ['denoise_position','Placement',{raw:'RAW planes',rgb:'Linear RGB'},'RAW radius is measured in same-color pixels (2× sensor pitch)'],
  ['noise_spatial','Spatial sigma',.1,2,.1,'Filter-plane pixels; support limited to radius 4'],
  ['noise_sigma','Range sigma',.0001,.5,.0001,'Bilateral signal distance in the selected domain'],
  ['sharpen','Sharpening',0,3,.1,'Unsharp amount · also amplifies remaining noise']]],
 ['DISPLAY', [['tone_strength','Tone compression',0,2,.05,'0 = no compression; per-channel curve can change hue']]]
];
function buildControls(){
 for(const [title,items] of groups){
  const fs=document.createElement('fieldset'),legend=document.createElement('legend');legend.textContent=title;fs.append(legend);
  for(const item of items){
   const [key,label,lo,hi,step,help]=item;const row=document.createElement('div');row.className='control';
   const top=document.createElement('div');top.className='control-top';const lab=document.createElement('label');lab.htmlFor=key;lab.textContent=label;top.append(lab);let input,note;
   if(typeof lo==='object'){
    input=document.createElement('select');for(const [value,text] of Object.entries(lo)){const o=new Option(text,value);input.add(o);}note=hi;top.append(input);
   }else if(lo==='checkbox'){
    input=document.createElement('input');input.type='checkbox';note=hi;top.append(input);
   }else{
    const number=document.createElement('input');number.type='number';number.min=lo;number.max=hi;number.step=step;number.id=key+'-value';number.setAttribute('aria-label',label+' numeric value');top.append(number);
    input=document.createElement('input');input.type='range';input.min=lo;input.max=hi;input.step=step;note=help;
    number.addEventListener('change',()=>{try{parseConfig(JSON.stringify({[key]:number.valueAsNumber}));cfg[key]=number.valueAsNumber;input.value=cfg[key];requestRender();}catch(e){showError(e.message);syncControls();}});
   }
   input.id=key;input.addEventListener('input',()=>{cfg[key]=input.type==='checkbox'?input.checked:typeof lo==='number'?Number(input.value):input.value;if($(key+'-value'))$(key+'-value').value=cfg[key];requestRender();});
   row.append(top);if(typeof lo==='number')row.append(input);const hint=document.createElement('span');hint.className='control-help';hint.textContent=note;row.append(hint);fs.append(row);
  }
  if(title==='COLOR & RECONSTRUCTION'){const b=document.createElement('button');b.type='button';b.id='gray-world';b.className='text-button';b.textContent='Try full-scene gray world';b.addEventListener('click',()=>{const g=metadata?.gray_world_white_balance;if(!g)return;cfg.wb_r=g[0]/metadata.white_balance[0];cfg.wb_b=g[2]/metadata.white_balance[2];try{parseConfig(JSON.stringify(cfg));syncControls();requestRender();}catch(e){showError(e.message);}});fs.append(b);}
  $('controls').append(fs);
 }
 syncControls();$('controls').addEventListener('submit',e=>e.preventDefault());
}
function syncControls(){for(const [key,value] of Object.entries(cfg)){if($(key)){if($(key).type==='checkbox')$(key).checked=value;else $(key).value=value;}if($(key+'-value'))$(key+'-value').value=value;}}
function showError(message){$('error').textContent=message;$('error').hidden=false;$('status').textContent='Needs attention';$('status-dot').classList.remove('loading');}
function busy(text){$('status').textContent=text;$('status-dot').classList.add('loading');$('hold').disabled=true;$('export-png').disabled=true;}
function requestRender(){
 clearTimeout(renderTimer);const id=state.request();result=null;busy(ready?'Processing latest settings…':'Starting Python + NumPy…');$('error').hidden=true;
 renderTimer=setTimeout(()=>worker?.postMessage({id,sample:state.sample,config:{...cfg},stage:$('stage').value}),120);
}
async function selectSample(id,initialConfig=defaults){
 state.select(id);const expected=state.selection;metadata=null;currentCanvas=null;result=null;clearComparison();cfg={...defaults,...initialConfig};syncControls();busy('Loading real RAW crop…');$('preview-label').hidden=false;$('preview-label').textContent='Stored baseline preview · runtime starting';
 $('gray-world').disabled=true;$('camera-caption').textContent='Loading sample metadata…';$('metadata').replaceChildren();$('overview').hidden=true;$('source-link').removeAttribute('href');$('source-note').textContent='';
 const sample=samples.find(s=>s.id===id);
 try{
  const m=await state.loadMetadata(async()=>{const r=await fetch(`${sample.path}/metadata.json`);if(!r.ok)throw Error('Could not load sample metadata.');return r.json();});
  if(!m||state.selection!==expected)return;metadata=m;
  const preview=new Image();preview.onload=()=>{if(state.selection===expected&&!result){$('image').getContext('2d').drawImage(preview,0,0,512,512);}};preview.src=`${sample.path}/preview.png`;
  $('camera-caption').textContent=`${m.camera} · ISO ${m.iso} · ${m.pattern}`;
  const fields={Camera:m.camera,ISO:m.iso,CFA:m.pattern,Domain:m.domain,Origin:m.crop_origin.join(', '),Region:'512 × 512 + 16 px halo',License:m.license,Split:m.split??'Unpaired qualitative study'};
  $('metadata').replaceChildren();for(const [k,v] of Object.entries(fields)){const dt=document.createElement('dt'),dd=document.createElement('dd');dt.textContent=k;dd.textContent=v;$('metadata').append(dt,dd);}
  $('source-link').href=m.source_url;$('source-note').textContent=(m.reference_description??'Overview rendered by LibRaw for scene context; it is not a clean reference.')+' All experiment views use native sensor coordinates.';
  $('overview').hidden=m.dataset==='SIDD-CC';if(!$('overview').hidden)$('overview').src=`${sample.path}/overview.jpg`;
  $('gray-world').disabled=!m.gray_world_white_balance;
  requestRender();
 }catch(e){if(state.selection===expected)showError(e.message);}
}
function canvasFromRGB(bytes,w,h){const canvas=document.createElement('canvas');canvas.width=w;canvas.height=h;const pixels=new Uint8ClampedArray(w*h*4);for(let i=0,j=0;i<bytes.length;i+=3,j+=4){pixels[j]=bytes[i];pixels[j+1]=bytes[i+1];pixels[j+2]=bytes[i+2];pixels[j+3]=255;}canvas.getContext('2d').putImageData(new ImageData(pixels,w,h),0,0);return canvas;}
function draw(){if(!currentCanvas)return;const ctx=$('image').getContext('2d');ctx.drawImage(currentCanvas,0,0);if(state.snapshot&&$('stage').value==='output'){const x=Math.round(512*Number($('wipe').value)/100);ctx.save();ctx.beginPath();ctx.rect(0,0,x,512);ctx.clip();ctx.drawImage(state.snapshot.pixels,0,0);ctx.restore();ctx.strokeStyle='#d6ffe8';ctx.lineWidth=1;ctx.beginPath();ctx.moveTo(x+.5,0);ctx.lineTo(x+.5,512);ctx.stroke();}}
function clearComparison(){state.snapshot=null;$('compare-bar').hidden=true;draw();}
function onWorker({data:m}){
 if(m.type==='ready'){ready=true;return;}
 if(m.type==='status'){if(!ready)$('status').textContent=m.text;return;}
 if(m.type==='error'){if(!m.id||state.accept(m.id,m.sample))showError(m.message);return;}
 if(m.type==='pixel'){if(m.id!==state.id||!result)return;const text=formatPixel(m);if(text)$('pixel').textContent=text;return;}
 if(!state.accept(m.id,m.sample))return;
 result=m;currentCanvas=canvasFromRGB(m.pixels,m.width,m.height);draw();$('preview-label').hidden=true;$('hold').disabled=$('stage').value!=='output';$('export-png').disabled=false;$('status-dot').classList.remove('loading');$('status').textContent='Ready · computed from RAW';
 $('stage-note').textContent=stageNotes[m.stage];$('high-clip').textContent=m.stats.clipped_high_pct.toFixed(2)+'%';$('low-clip').textContent=m.stats.negative_pct.toFixed(2)+'%';
 $('compute').textContent=Math.round(Object.values(m.timings).reduce((a,b)=>a+b,0))+' ms';
 const hist=m.stats.histogram,max=Math.max(...hist.flat(),1);$('histogram').replaceChildren();
 hist.forEach((channel,c)=>{const path=document.createElementNS('http://www.w3.org/2000/svg','path');path.setAttribute('d',channel.map((n,i)=>`${i?'L':'M'}${i*260/63},${58-55*Math.sqrt(n/max)}`).join(' '));path.setAttribute('fill','none');path.setAttribute('stroke',['#e37a79','#89d4a6','#7daae7'][c]);path.setAttribute('stroke-width','1.5');$('histogram').append(path);});
 // Small, data-only bridge used by parity and interaction QA.
 window.__ispResult={sample:m.sample,id:m.id,config:m.config,probes:m.probes,stats:m.stats,timings:m.timings};
}
function download(blob,name){const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);}
function exportConfig(){download(new Blob([JSON.stringify(cfg,null,2)+'\n'],{type:'application/json'}),`${state.sample}-settings.json`);}
async function studies(){try{const data=await(await fetch('reports/index.json')).json();for(const s of data){const a=document.createElement('article');a.className='study-card';const img=document.createElement('img');img.src=s.image;img.alt=s.alt;img.loading='lazy';const num=document.createElement('span');num.className='small-label';num.textContent=s.number+' / STUDY';const title=document.createElement('h3');title.textContent=s.title;const p=document.createElement('p');p.textContent=s.description;const value=document.createElement('strong');value.textContent=s.value;const note=document.createElement('small');note.textContent=s.note;const link=document.createElement('a');link.href=s.href;link.textContent='Read the experiment →';a.append(img,num,title,p,value,note,link);$('study-grid').append(a);}}catch{$('study-grid').textContent='Experiment reports are available in the repository.';}}
buildControls();studies();worker=new Worker(new URL('./worker.js',import.meta.url),{type:'module'});worker.onmessage=onWorker;worker.onerror=e=>showError('Worker failed to start. Check your connection and reload. '+e.message);
$('sample').addEventListener('change',()=>selectSample($('sample').value));$('stage').addEventListener('change',()=>{clearComparison();requestRender();});$('reset').addEventListener('click',()=>{cfg={...defaults};syncControls();requestRender();});
$('hold').addEventListener('click',()=>{if(result){state.hold(result.config,currentCanvas);$('compare-bar').hidden=false;$('wipe').value=50;draw();}});$('clear-a').addEventListener('click',clearComparison);$('wipe').addEventListener('input',draw);
$('save-config').addEventListener('click',exportConfig);$('export-png').addEventListener('click',()=>{if(result&&currentCanvas)currentCanvas.toBlob(blob=>download(blob,`${state.sample}-${$('stage').value}.png`));});
$('import-config').addEventListener('change',async e=>{const file=e.target.files[0];if(!file)return;try{if(file.size>20000)throw Error('Settings file is too large.');cfg={...defaults,...parseConfig(await file.text())};syncControls();requestRender();}catch(error){showError(error.message);}finally{e.target.value='';}});
$('zoom').addEventListener('change',()=>{const zoom=$('zoom').value;$('image').style.width=zoom==='fit'?'min(100%,512px)':`${512*Number(zoom)}px`;$('image').style.maxWidth=zoom==='fit'?'100%':'none';document.querySelector('.canvas-wrap').style.maxWidth=zoom==='fit'?'100%':'none';});
let lastPick=0;$('image').addEventListener('pointermove',e=>{if(!result||performance.now()-lastPick<80)return;lastPick=performance.now();const rect=$('image').getBoundingClientRect();worker.postMessage({type:'pixel',id:state.id,x:Math.floor((e.clientX-rect.left)*512/rect.width),y:Math.floor((e.clientY-rect.top)*512/rect.height)});});
try{const r=await fetch('samples.json');if(!r.ok)throw Error('Sample catalog could not load.');samples=await r.json();for(const group of [...new Set(samples.map(s=>s.group))]){const optgroup=document.createElement('optgroup');optgroup.label=group;for(const s of samples.filter(s=>s.group===group))optgroup.append(new Option(s.name,s.id));$('sample').append(optgroup);} const launch=parseLaunch(location.search,samples.map(s=>s.id));$('sample').value=launch.sample;await selectSample(launch.sample,launch.config);}catch(e){showError(e.message);}
