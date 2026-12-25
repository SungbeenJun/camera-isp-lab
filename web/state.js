export const defaults = {exposure_ev:0,black_offset:0,wb_r:1,wb_g:1,wb_b:1,demosaic:'mhc',denoise:'none',denoise_position:'raw',noise_spatial:1,noise_sigma:.025,tone_strength:0,sharpen:0,clip_negative:false};
const ranges={exposure_ev:[-5,5],black_offset:[-.05,.05],wb_r:[.1,8],wb_g:[.1,8],wb_b:[.1,8],noise_spatial:[.1,2],noise_sigma:[.0001,.5],tone_strength:[0,2],sharpen:[0,3]};
const choices={demosaic:['bilinear','mhc'],denoise:['none','gaussian','bilateral'],denoise_position:['raw','rgb']};
export function parseConfig(text){
 const cfg=JSON.parse(text);
 if(!cfg||Array.isArray(cfg)||typeof cfg!=='object') throw Error('Settings must be a JSON object.');
 for(const [key,v] of Object.entries(cfg)){
  if(!Object.hasOwn(defaults,key)) throw Error(`Unknown setting: ${key}`);
  if(key in ranges && (typeof v!=='number'||!Number.isFinite(v)||v<ranges[key][0]||v>ranges[key][1])) throw Error(`Invalid value for ${key}.`);
  if(key in choices && !choices[key].includes(v)) throw Error(`Invalid value for ${key}.`);
  if(key==='clip_negative'&&typeof v!=='boolean') throw Error('Early clipping must be true or false.');
 }
 return cfg;
}
export function parseLaunch(search,sampleIds){
 const params=new URLSearchParams(search),sample=params.get('sample')??'pixls-2249';
 if(!sampleIds.includes(sample))throw Error('Unknown sample in workbench link. Choose a sample to start.');
 const text=params.get('config');
 if(text!==null&&text.length>20000)throw Error('Settings in workbench link are too large.');
 return {sample,config:{...defaults,...(text===null?{}:parseConfig(text))}};
}
export class LabState{
 constructor(){this.id=0;this.selection=0;this.sample=null;this.snapshot=null;}
 select(sample){this.sample=sample;this.snapshot=null;this.id++;this.selection++;}
 async loadMetadata(load){
  const selection=this.selection;
  try{const metadata=await load();return selection===this.selection?metadata:null;}
  catch(error){if(selection===this.selection)throw error;return null;}
 }
 request(){return ++this.id;}
 accept(id,sample){return id===this.id&&sample===this.sample;}
 hold(config,pixels){this.snapshot={sample:this.sample,config:structuredClone(config),pixels};}
}
export function formatPixel(message){
 if(!Number.isFinite(message.raw)||message.value===undefined)return null;
 const values=Array.isArray(message.value)?message.value:[message.value];
 if(!values.every(Number.isFinite))return null;
 return `RAW ${message.raw.toFixed(3)} · ${message.stage}: ${values.map(v=>v.toFixed(4)).join(' / ')}`;
}
