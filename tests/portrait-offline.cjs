'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const scope='https://local.test/';
const nativeHandler=fs.readFileSync('ios/DogPuzzleWorld/AppDelegate.swift','utf8');
assert.match(nativeHandler,/"webp":\s*"image\/webp"/);
assert.match(nativeHandler,/case "shareApp":/);
assert.match(nativeHandler,/https:\/\/apps\.apple\.com\/app\/id6840310314/);
assert.match(nativeHandler,/UIActivityViewController\(activityItems: \[text, url\]/);
const handlers={};
const files=new Map();
const sandbox={
  self:{registration:{scope}, addEventListener:(event,handler)=>{handlers[event]=handler;}, skipWaiting(){}},
  caches:{
    open:async()=>({addAll:async paths=>{
      for(const path of paths){
        const url=new URL(path,scope);
        const filename=url.pathname.slice(1)||'index.html';
        files.set(url.href,fs.readFileSync('dist/'+filename));
      }
    }}),
    match:async request=>files.get(typeof request==='string'?new URL(request,scope).href:request.url)
  },
  fetch:async()=>{throw Error('Network disabled');}
};
const context=vm.createContext(sandbox);
sandbox.importScripts=path=>vm.runInContext(fs.readFileSync('dist/'+path.slice(2).split('?')[0],'utf8'),context);
vm.runInContext(fs.readFileSync('dist/sw.js','utf8'),context);
async function main(){
  let pending;
  handlers.install({waitUntil:promise=>{pending=promise;}});
  await pending;
  const request=(path,mode)=>new Promise(resolve=>{
    handlers.fetch({request:{method:'GET',mode,url:scope+path},respondWith:promise=>resolve(promise)});
  });
  assert.ok((await request('reopened','navigate')).includes(Buffer.from('<title>DOG PUZZLE WORLD</title>')));
  for(const item of Object.values(sandbox.DOG_PORTRAITS))for(const key of ['thumb','full']){
    const response=await request(item[key],'same-origin');
    assert.ok(response&&response.subarray(8,12).toString()==='WEBP',item[key]);
  }
  console.log('PASS: service worker returns the game and every portrait with fetch disabled');
}
main().catch(error=>{console.error(error);process.exitCode=1;});
