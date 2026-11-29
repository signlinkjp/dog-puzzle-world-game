'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs'),vm=require('node:vm');
let calls=[], stack=[];
const ctx={globalAlpha:1,fillStyle:'',strokeStyle:'',lineWidth:1,setTransform(){},clearRect(){},save(){stack.push([this.globalAlpha,this.fillStyle,this.strokeStyle,this.lineWidth])},restore(){[this.globalAlpha,this.fillStyle,this.strokeStyle,this.lineWidth]=stack.pop()},fillRect(x,y,w,h){calls.push({type:'fill',alpha:this.globalAlpha,color:this.fillStyle,x,y,w,h})},strokeRect(x,y,w,h){calls.push({type:'stroke',alpha:this.globalAlpha,color:this.strokeStyle,x,y,w,h})},beginPath(){},moveTo(){},lineTo(){},stroke(){}};
const canvas={getContext:()=>ctx,getBoundingClientRect:()=>({width:390,height:300})};
const sandbox={window:{},navigator:{language:'ja-JP'},document:{getElementById:id=>id==='board'?canvas:{},addEventListener(){}},localStorage:{getItem:()=>null,setItem(){}},devicePixelRatio:2};
const runtime=vm.createContext(sandbox),run=s=>vm.runInContext(s,runtime);
for(const file of ['stages.js','breeds.js','i18n.js','locales.js','engine.js','world.js','native.js','explore.js','portraits.js','portrait-view.js'])run(fs.readFileSync('dist/'+file,'utf8'));
run(fs.readFileSync('dist/game.js','utf8').split("$('brand').onclick")[0]);
function draw(index,mode){calls=[];run(`(()=>{let stage=window.STAGES[${index}];game={stage,mode:${JSON.stringify(mode)},zoom:1,pan:[0,0],mask:new Map(stage.pixels.map(([x,y,d])=>[key(x,y),d])),pieces:initialPieces(stage),selected:-1};drawBoard()})()`);assert.equal(stack.length,0);assert.equal(ctx.globalAlpha,1);return calls;}
for(let i=0;i<run("window.STAGES.length");i++){
 const n=run(`window.STAGES[${i}].pixels.length`),dog=run(`!window.STAGES[${i}].challenge`);
 let normal=draw(i,'normal');assert.equal(normal.filter(x=>x.type==='fill'&&x.alpha===.38).length,dog?n*16:0);assert.equal(normal.filter(x=>x.type==='stroke').length,n);
 let hidden=draw(i,'nohint');assert.equal(hidden.filter(x=>x.alpha!==1).length,0);assert.equal(hidden.filter(x=>x.type==='stroke').length,n);
 if(dog){calls=[];run(`(()=>{const stage=game.stage;game.mode='normal';const cells=stage.solution[0][1];applyOrientation(stage,game.pieces[0],0,0);game.pieces[0].at=[Math.min(...cells.map(p=>p[0])),Math.min(...cells.map(p=>p[1]))];drawBoard()})()`);const size=run('game.pieces[0].cells.length');assert.equal(calls.filter(x=>x.type==='fill'&&x.alpha===.38).length,(n-size)*16);}
}
console.log('PASS: all 396 dog boards show exact pale coat mosaic; placed cells fully opaque; nohint and 16 pure challenge boards unchanged (Canvas mock).');
