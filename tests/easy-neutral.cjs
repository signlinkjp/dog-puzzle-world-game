'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
let fills=[],stack=[];
const ctx={fillStyle:'',strokeStyle:'',globalAlpha:1,lineWidth:1,fillRect(x,y,w,h){fills.push([this.fillStyle,this.globalAlpha,x,y,w,h])},strokeRect(){},setTransform(){},clearRect(){},save(){stack.push([this.fillStyle,this.globalAlpha])},restore(){[this.fillStyle,this.globalAlpha]=stack.pop()},beginPath(){},moveTo(){},lineTo(){},stroke(){},setLineDash(){}};
const canvas={getContext:()=>ctx,getBoundingClientRect:()=>({width:390,height:300})};
const sandbox={window:{},navigator:{language:'ja-JP'},document:{getElementById:id=>id==='board'?canvas:{querySelector:()=>null},addEventListener(){}},localStorage:{getItem:()=>null,setItem(){}},devicePixelRatio:2,ctx};
const run=s=>vm.runInContext(s,runtime),runtime=vm.createContext(sandbox);
for(const file of ['stages.js','breeds.js','i18n.js','locales.js','engine.js','world.js','native.js','explore.js','portraits.js','portrait-view.js'])run(fs.readFileSync('dist/'+file,'utf8'));
run(fs.readFileSync('dist/game.js','utf8').split("$('brand').onclick")[0]);
run(`refresh=()=>{};status=()=>{};saveBoard=()=>{};globalThis.setup=(i,mode='normal')=>{const stage=window.STAGES[i];game={stage,mode,mask:new Map(stage.pixels.map(([x,y,d])=>[key(x,y),d])),pieces:initialPieces(stage),history:[],selected:0,moves:0,zoom:1,pan:[0,0],hint:null,tray:{unused:true,shape:'',color:'',sort:'original'}};};`);
let easy=0,normal=0,colored=0,pure=0;
for(let i=0;i<run("window.STAGES.length");i++){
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
 fills=[];run('drawBoard()');if(neutral){
  const expected=run(`JSON.stringify(game.stage.pixels.filter(([x,y])=>occupancy(game.pieces).has(key(x,y))).flatMap(([x,y,ink])=>[...ink].map(v=>game.stage.palette[parseInt(v,16)])))`);
  const cell=run('game.geom.cell');const actual=fills.filter(([c,a,x,y,w,h])=>a===1&&w>1.2&&h>1.2&&w<cell*.5&&h<cell*.5).map(([c])=>c);
  assert.deepEqual(actual,JSON.parse(expected),`destination mosaic ${i}`);
  // Moving a piece to any other valid position must use the destination palette too.
  run(`(()=>{const p=game.pieces[0];const stage=game.stage;for(let y=0;y<stage.h;y++)for(let x=0;x<stage.w;x++)if((x!==p.at[0]||y!==p.at[1])&&valid(p.cells,x,y,game.mask,occupancy(game.pieces,0))){p.at=[x,y];return;}})()`);
  for(const mode of ['normal','nohint']){run(`game.mode=${JSON.stringify(mode)}`);fills=[];run('drawBoard()');
   const want=JSON.parse(run(`JSON.stringify(game.stage.pixels.filter(([x,y])=>occupancy(game.pieces).has(key(x,y))).flatMap(([x,y,ink])=>[...ink].map(v=>game.stage.palette[parseInt(v,16)])))`));
   // Empty guide background has opaque cells; filter actual coat by subcell dimensions.
   const g=run('game.geom.cell');const coat=fills.filter(([c,a,x,y,w,h])=>a===1&&w>1.2&&h>1.2&&w<g*.5&&h<g*.5).map(([c])=>c);
   assert.deepEqual(coat,want,`destination mosaic alternate ${mode} ${i}`);
  }
 }
}
assert(easy===108&&normal===100&&colored===350&&pure===16&&easy+normal+colored===558);console.log(`PASS: ${easy} EASY and ${normal} NORMAL stages neutral in tray, reveal destination coat on board; ${colored} HARD+ stages keep coat colors; ${pure} pure unchanged; all 574 hints show target, never place; EASY/NORMAL keep orientation, rotations keep target, nohint stays disabled.`);
