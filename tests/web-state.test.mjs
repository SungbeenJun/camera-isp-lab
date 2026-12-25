import test from 'node:test';
import assert from 'node:assert/strict';
import { LabState, parseConfig, formatPixel, defaults } from '../web/state.js';
import * as stateModule from '../web/state.js';

test('only newest request for current sample may commit',()=>{
 const s=new LabState(); s.select('camera-a'); const a=s.request(); const b=s.request();
 assert.equal(s.accept(a,'camera-a'),false); assert.equal(s.accept(b,'camera-a'),true);
 s.select('camera-b'); assert.equal(s.accept(b,'camera-a'),false);
});
test('snapshots copy settings and clear across samples',()=>{
 const s=new LabState(); s.select('a'); const cfg={exposure_ev:1}; s.hold(cfg,'pixels'); cfg.exposure_ev=2;
 assert.equal(s.snapshot.config.exposure_ev,1); s.select('b'); assert.equal(s.snapshot,null);
});
test('config imports reject malformed, nonfinite, unknown and out of range values',()=>{
 assert.deepEqual(parseConfig('{"exposure_ev":1.5}'),{exposure_ev:1.5});
 for(const text of ['null','[]','{"exposure_ev":99}','{"exposure_ev":"1"}','{"hack":1}','{"denoise":"magic"}'])
  assert.throws(()=>parseConfig(text));
});
test('pixel messages outside the canvas have no value and cannot crash the UI',()=>{
 assert.equal(formatPixel({type:'pixel',id:2}),null);
 assert.equal(formatPixel({raw:12,value:[.1,.2,.3],stage:'output'}),'RAW 12.000 · output: 0.1000 / 0.2000 / 0.3000');
});

test('delayed metadata survives settings changes for the same selection',async()=>{
 const state=new LabState();state.select('camera-a');
 let resolve;const pending=state.loadMetadata(()=>new Promise(r=>{resolve=r;}));
 state.request();state.request();
 resolve({camera:'Camera A',white_balance:[2,1,1.5]});
 assert.deepEqual(await pending,{camera:'Camera A',white_balance:[2,1,1.5]});
});

test('reselecting the same sample discards older metadata and stale errors',async()=>{
 const state=new LabState();state.select('a');
 let resolve;const old=state.loadMetadata(()=>new Promise(r=>{resolve=r;}));
 state.select('b');let reject;
 const failed=state.loadMetadata(()=>new Promise((_,r)=>{reject=r;}));
 state.select('a');
 resolve({camera:'Old A'});reject(Error('Stale network failure'));
 assert.equal(await old,null);assert.equal(await failed,null);
 await assert.rejects(state.loadMetadata(()=>Promise.reject(Error('Current failure'))),/Current failure/);
});

test('walkthrough launch selects a known sample and merges a validated recipe with defaults',()=>{
 assert.equal(typeof stateModule.parseLaunch,'function');
 const ids=['pixls-2249','siddcc-0019'];
 assert.deepEqual(stateModule.parseLaunch('',ids),{sample:'pixls-2249',config:defaults});
 const query=new URLSearchParams({sample:'siddcc-0019',config:JSON.stringify({denoise:'bilateral',noise_sigma:.05})});
 assert.deepEqual(stateModule.parseLaunch('?'+query,ids),{sample:'siddcc-0019',config:{...defaults,denoise:'bilateral',noise_sigma:.05}});
});

test('walkthrough launch rejects unknown samples and unsafe settings before any data request',()=>{
 assert.equal(typeof stateModule.parseLaunch,'function');
 const ids=['pixls-2249','siddcc-0019'];
 for(const query of ['?sample=../../private','?sample=unknown','?config=null','?config={bad','?config='+encodeURIComponent('{"sharpen":99}'),'?config='+encodeURIComponent(' '.repeat(20001))])
  assert.throws(()=>stateModule.parseLaunch(query,ids));
});

test('settings reject object-prototype names as unknown pipeline parameters',()=>{
 for(const name of ['__proto__','constructor','toString'])
  assert.throws(()=>parseConfig('{"'+name+'":{}}'),/Unknown setting/);
});
