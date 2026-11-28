'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
let fills=[],stack=[];
const ctx={fillStyle:'',strokeStyle:'',globalAlpha:1,lineWidth:1,fillRect(){fills.push([this.fillStyle,this.globalAlpha])},strokeRect(){},setTransform(){},clearRect(){},save(){stack.push([this.fillStyle,this.globalAlpha])},restore(){[this.fillStyle,this.globalAlpha]=stack.pop()},beginPath(){},moveTo(){},lineTo(){},stroke(){},setLineDash(){}};
const canvas={getContext:()=>ctx,getBoundingClientRect:()=>({width:390,height:300})};
const sandbox={window:{},navigator:{language:'ja-JP'},document:{getElementById:id=>id==='board'?canvas:{querySelector:()=>null},addEventListener(){}},localStorage:{getItem:()=>null,setItem(){}},devicePixelRatio:2,ctx};
const run=s=>vm.runInContext(s,runtime),runtime=vm.createContext(sandbox);
for(const file of ['stages.js','breeds.js','i18n.js','locales.js','engine.js','world.js','native.js','explore.js','portraits.js','portrait-view.js'])run(fs.readFileSync('dist/'+file,'utf8'));
run(fs.readFileSync('dist/game.js','utf8').split("$('brand').onclick")[0]);
run(`refresh=()=>{};status=()=>{};saveBoard=()=>{};globalThis.setup=(i,mode='normal')=>{const stage=window.STAGES[i];game={stage,mode,mask:new Map(stage.pixels.map(([x,y,d])=>[key(x,y),d])),pieces:initialPieces(stage),history:[],selected:0,moves:0,zoom:1,pan:[0,0],hint:null,tray:{unused:true,shape:'',color:'',sort:'original'}};};`);
let easy=0,normal=0,colored=0,pure=0;
for(let i=0;i<169;i++){
 run(`setup(${i})`); const neutral=run('neutralDifficulty(game.stage)'),challenge=run('!!game.stage.challenge');
 const level=run("difficulty(game.stage)");
 assert.equal(neutral,!challenge&&level<=1);
 if(neutral&&level===0)easy++;else if(neutral&&level===1)normal++;else if(challenge)pure++;else colored++;
 for(let j=0;j<run('game.pieces.length');j++){
  fills=[];run(`drawPiece(ctx,game.pieces[${j}],12,0,0)`);
  const n=run(`game.pieces[${j}].cells.length`);
  assert.equal(fills.length,neutral||challenge?n:n*16);
  if(neutral)assert(fills.every(([c])=>c==='#d9d9d5'));
  else if(challenge)assert(fills.every(([c])=>c===run(`game.pieces[${j}].color`)));
 }
 const before=run('JSON.stringify(game.pieces)');const orientation=run('game.pieces[0].orientation');
 run('hint()');assert.equal(run('JSON.stringify(game.hint)'),run('JSON.stringify(game.stage.solution[0][1])'));
 assert(run('game.pieces.every(p=>p.at===null)'));
 if(neutral){assert.equal(run('JSON.stringify(game.pieces)'),before);assert.equal(run('game.history.length'),0);assert.equal(run('game.pieces[0].orientation'),orientation);run("transform('rotate')");assert(run('game.hint!==null'));}
 else assert.equal(run('game.pieces[0].orientation'),0);
 run('game.hint=null;game.mode="nohint";hint()');assert.equal(run('game.hint'),null);
 run('game.mode="normal";applyOrientation(game.stage,game.pieces[0],0,0);const pts=game.stage.solution[0][1];game.pieces[0].at=[Math.min(...pts.map(p=>p[0])),Math.min(...pts.map(p=>p[1]))];'.replace('const pts','var pts'));
 fills=[];run('drawBoard()');if(neutral)assert.equal(fills.filter(([c,a])=>c==='#d9d9d5'&&a===1).length,run('game.pieces[0].cells.length'));
}
assert(easy===22&&normal>0&&colored>0&&pure===16&&easy+normal+colored===153);console.log(`PASS: ${easy} EASY and ${normal} NORMAL stages neutral in tray/board; ${colored} HARD+ stages keep coat colors; ${pure} pure unchanged; all 169 hints show target, never place; EASY/NORMAL keep orientation, rotations keep target, nohint stays disabled.`);
