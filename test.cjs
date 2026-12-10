'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

const storage = new Map();
function createRuntime() {
  const element = {};
  const context = vm.createContext({
    window:{}, navigator:{language:'ja-JP'},
    document:{getElementById:()=>element,addEventListener(){}},
    localStorage:{getItem:key=>storage.get(key)||null,setItem:(key,value)=>storage.set(key,value)}
  });
  const run = code => vm.runInContext(code,context);
  for (const file of ['stages.js','art.js','breeds.js','i18n.js','locales.js','engine.js','world.js','native.js','explore.js','portraits.js','portrait-view.js']) run(fs.readFileSync('dist/'+file,'utf8'));
  const source = fs.readFileSync('dist/game.js','utf8').split("$('brand').onclick")[0];
  run(source);
  return run;
}
const run=createRuntime();

/* ---- 5段階（1.0.2）: 100犬種 × EASY 4 / NORMAL 7 / HARD 10 / EXPERT 12 / MASTER 15 ---- */
assert.equal(run('stages.length'),558);
assert.equal(run('challenges.length'),16);
assert.equal(run('breeds.length'),100);
assert.equal(run('window.STAGES.length'),574);
assert.equal(run('new Set(window.STAGES.map(s=>s.id)).size'),574);
assert.equal(run(`breeds.every((_,dog)=>JSON.stringify(catalogStages.filter(s=>s.dog===dog&&s.coat==='classic').map(s=>s.difficulty).sort((a,b)=>a-b))==='[0,1,2,3,4]')`),true);
assert.equal(run(`catalogStages.filter(s=>s.coat==='classic').every(s=>s.solution.length===[4,7,10,12,15][s.difficulty])`),true);
assert.equal(run(`[...stages,...challenges].every(s=>s.solution.length<=15)`),true);

// 全ての解: 連結ピース・重複なし・盤面を過不足なく覆う
assert.equal(run(`[...stages,...challenges].every(s=>{
  const mask = new Set(s.pixels.map(([x,y])=>key(x,y)));
  const parts=s.solution.map(([label,points])=>{
    if(points.length<3||points.length>30) throw Error(s.id+' has an invalid piece size');
    const cells=normalize(points);
    const at=[Math.min(...points.map(p=>p[0])),Math.min(...points.map(p=>p[1]))];
    return {cells,at};
  });
  const placed=[];
  for(const p of parts){if(!valid(p.cells,...p.at,mask,occupancy(placed)))return false;placed.push(p);}
  const linked=cells=>{const set=new Set(cells.map(([x,y])=>key(x,y)));const start=[...set][0];const seen=new Set([start]);const stack=[start];while(stack.length){const [x,y]=stack.pop().split(',').map(Number);for(const [a,b] of [[1,0],[-1,0],[0,1],[0,-1]]){const n=key(x+a,y+b);if(set.has(n)&&!seen.has(n)){seen.add(n);stack.push(n);}}}return seen.size===set.size;};
  return parts.every(p=>linked(p.cells))&&solved(parts,mask);
})`), true);
assert.equal(run(`[...stages,...challenges].every(s=>initialPieces(s).every((p,i)=>{
  const original=JSON.stringify(p.cells);
  let cells=p.cells;
  for(let j=0;j<4;j++)cells=rotate(cells);
  return JSON.stringify(cells)===original&&
    JSON.stringify(flip(flip(cells,true),true))===original&&
    JSON.stringify(flip(flip(cells,false),false))===original&&
    cells.length===s.solution[i][1].length;
}))`), true);

// 5段階のピース数内訳（カタログ: 100×5＝500 + 毛色違い8）
assert.equal(run('catalogStages.length'),508);
assert.equal(run('catalogStages.filter(s=>s.coat!==\'classic\').length'),8);
assert.equal(run('catalogStages.filter(s=>s.difficulty===3).length'),100);
assert.equal(run('catalogStages.filter(s=>s.difficulty===4).length'),100);

// solved / valid の基本動作
assert.equal(run(`(()=>{
  const mask=new Set(['0,0','1,0','2,0','3,0']);
  const parts=[{cells:[[0,0],[1,0]],at:[0,0]},{cells:[[0,0],[1,0]],at:[2,0]}];
  const reverse=[{...parts[0],at:[2,0]},{...parts[1],at:[0,0]}];
  return solved(parts,mask)&&solved(reverse,mask)&&
    !valid(parts[0].cells,-1,0,mask,new Map())&&
    !valid(parts[1].cells,1,0,mask,occupancy(parts,1))&&
    !solved([parts[0],{...parts[1],at:[1,0]}],mask)&&
    !solved([parts[0],{...parts[1],at:null}],mask);
})()`), true);

/* ---- 旧セーブの復元: revision 0（初期解）と 1〜3（過去の分割） ---- */
assert.equal(run(`(()=>{
  const s=stages[0], legacy={...s,solution:s.legacySolution,initialOrientations:undefined,ink:undefined};
  const [label,points]=legacy.solution[0];
  const pieces=initialPieces(legacy);
  pieces[0]={label,cells:normalize(points),at:[Math.min(...points.map(p=>p[0])),Math.min(...points.map(p=>p[1]))]};
  save.boards[s.id]=pieces.map(({at,cells})=>({at,cells}));
  save.clears['0-1']=true;save.settings.lang=1;
  return persist();
})()`),true);
const reopened=createRuntime();
assert.equal(reopened(`(()=>{
  const s=stages[0], mask=new Map(s.pixels.map(([x,y,p])=>[key(x,y),p]));
  const {stage,pieces,restored}=restoreBoard(s,mask,save.boards[s.id]);
  if(!restored||stage.revision!==0)return false;
  return pieces[0].at!==null&&valid(pieces[0].cells,...pieces[0].at,mask,new Map())&&
    save.clears['0-1']&&unlocked(0)&&save.settings.lang===1;
})()`),true);
assert.equal(reopened(`(()=>{
  const s=stages[0],mask=new Set(s.pixels.map(([x,y])=>key(x,y)));
  save.boards[s.id][0].at=[999,999];
  const reset=restoreBoard(s,mask,save.boards[s.id]);
  return !reset.restored&&reset.stage.revision===s.revision&&reset.pieces.every(p=>p.at===null)&&save.clears['0-1'];
})()`),true);

/* ---- 絵・盤面・IDは据え置き（解の切り直しだけ） ---- */
const ART_FIELDS=['id','dog','pose','w','h','pixels','palette'];
const ART_FIELDS_COAT=[...ART_FIELDS,'coat'];
const plain=vm.createContext({window:{}});
vm.runInContext(fs.readFileSync('dist/stages.js','utf8'),plain);
const stageFile=JSON.stringify(plain.window.STAGES);
const byId=new Map(JSON.parse(stageFile).map(s=>[s.id,s]));
const pickup=(snapshot,fields)=>snapshot.map(base=>{
  const now=byId.get(base.id);
  assert.ok(now, 'stage '+base.id+' disappeared');
  return fields.map(f=>now[f]);
});
const baseline=JSON.parse(fs.readFileSync('base-stages.json'));
assert.equal(baseline.length,60);
assert.equal(JSON.stringify(pickup(baseline,ART_FIELDS)),JSON.stringify(baseline.map(base=>ART_FIELDS.map(f=>base[f]))));

// 16の純ペンタ盤面は解もそのまま（12ピース・FILNPTUVWXYZ）
assert.equal(run(`challenges.every(s=>s.solution.length===12&&s.solution.every(p=>p[1].length===5))`),true);
assert.equal(run(`challenges.filter(s=>!s.dogChallenge).every(s=>{
  const pack=(label,pts)=>({label,cells:normalize(pts),at:[Math.min(...pts.map(p=>p[0])),Math.min(...pts.map(p=>p[1]))]});
  const parts=s.solution.map(([k,p])=>pack(k,p));
  const reflect=(xFlip,yFlip)=>s.solution.map(([k,p])=>pack(k,p.map(([x,y])=>[xFlip?s.w-1-x:x,yFlip?s.h-1-y:y])));
  const answer=canonicalSolution(parts,s.w,s.h);
  if([...new Set(parts.map(p=>p.label))].sort().join('')!=='FILNPTUVWXYZ')return false;
  if(!isCanonicalBoard(answer,s)||isCanonicalBoard('F'.repeat(60),s))return false;
  if(![reflect(true,false),reflect(false,true),reflect(true,true)].every(p=>canonicalSolution(p,s.w,s.h)===answer))return false;
  if(!recordSolution(s,parts)||recordSolution(s,reflect(true,true))||save.solutions[s.id].length!==1)return false;
  return canonicalSolution(parts.slice().reverse(),s.w,s.h)===answer;
})`),true);
assert.equal(run(`challenges.filter(s=>s.dogChallenge).every(s=>{
  const mask=new Set(s.pixels.map(([x,y])=>key(x,y)));
  const parts=s.solution.map(([label,pts])=>({label,cells:normalize(pts),at:[Math.min(...pts.map(p=>p[0])),Math.min(...pts.map(p=>p[1]))]}));
  const answer=canonicalSolution(parts,s.w,s.h,mask);
  return mask.size===60&&parts.length===12&&parts.every(p=>p.cells.length===5)&&
    [...new Set(parts.map(p=>p.label))].sort().join('')==='FILNPTUVWXYZ'&&
    solved(parts,mask)&&isCanonicalBoard(answer,s)&&!isCanonicalBoard(answer.replace('.','F'),s);
})`),true);

assert.equal(run(`stages.filter(s=>s.dog===0).length===13&&
  new Set(stages.filter(s=>s.id.startsWith('0-0')).map(s=>JSON.stringify([s.image,s.imagePalette]))).size===4`),true);
assert.equal(run(`languageNames.length===12&&languageCodes.length===12&&Object.values(translations).every(a=>a.length===10)&&
  new Set(languageCodes.map((_,i)=>translate(i,'回転','Rotate'))).size>=9`),true);

/* ---- パークの解放条件（EXPERT=12ピース）と旧セーブの互換 ---- */
assert.equal(run(`(()=>{
  applyImportedSave({clears:{'8-1':true,'0-0-black':true},boards:{}});
  return unlocked(8)&&unlocked(0);
})()`),true);
assert.equal(run(`(()=>{
  save.clears={};save.parkLegacy=[];save.boards={};
  const easy=catalogStages.find(s=>s.dog===3&&s.difficulty===0);
  const expert=catalogStages.find(s=>s.dog===3&&s.difficulty===3);
  save.clears[easy.id]=true;
  const before=unlocked(3);
  save.clears[expert.id]=true;
  return before===false&&unlocked(3)===true;
})()`),true);
assert.equal(run(`(()=>{
  // 1.0.1 からあげた利用者: EASYクリアだけでも犬は残る（parkLegacy）
  save.clears={};save.parkLegacy=undefined;
  save.clears[catalogStages.find(s=>s.dog===5&&s.difficulty===0).id]=true;
  return unlocked(5)===true&&legacyPark().includes(5);
})()`),true);
assert.equal(run(`(()=>{
  save.clears={};save.parkLegacy=[];
  save.clears[catalogStages.find(s=>s.dog===6&&s.difficulty===2).id]=true;
  return unlocked(6)===false;
})()`),true);

/* ---- 過去スナップショット（v020〜v050）との盤面一致 ---- */
for(const file of ['v020-stages.js','v030-stages.js','v040-stages.js','v050-stages.js']){
  const snap=JSON.parse(fs.readFileSync(file,'utf8').trim().slice('window.STAGES='.length,-1));
  assert.equal(JSON.stringify(pickup(snap,ART_FIELDS_COAT)),JSON.stringify(snap.map(base=>ART_FIELDS_COAT.map(f=>base[f]))),file);
}
assert.equal(run(`new Set(stages.map(s=>s.dog+':'+s.coat)).size`),108);
assert.equal(run(`new Set(stages.map(s=>s.pose)).size`),10);
const revised=JSON.parse(stageFile).filter(s=>!s.challenge);
assert.equal(revised.every(s=>s.revision===4),true);
assert.equal(revised.every(s=>Array.isArray(s.initialOrientations)&&s.initialOrientations.length===s.solution.length&&s.initialOrientations.every(o=>Number.isInteger(o)&&o>=0&&o<=7)),true);

/* ---- revision 1〜3 の途中保存も復元できる ---- */
for(const s of JSON.parse(stageFile).filter(stage=>!stage.challenge)){
  const oldRevision=Math.max(0,...Object.keys(s.archivedPartitions||{}).map(Number));
  if(!s.archivedPartitions||!Object.keys(s.archivedPartitions).length)continue;
  assert.equal(run(`(()=>{
    const latest=stages.find(stage=>stage.id===${JSON.stringify(s.id)});
    const mask=new Set(latest.pixels.map(([x,y])=>key(x,y)));
    const archived={...latest,...latest.archivedPartitions[${oldRevision}],revision:${oldRevision},ink:undefined};
    const pieces=initialPieces(archived);
    const pts=archived.solution[0][1];
    applyOrientation(archived,pieces[0],0,0);
    pieces[0].at=[Math.min(...pts.map(p=>p[0])),Math.min(...pts.map(p=>p[1]))];
    const stored=encodeBoard(archived,pieces);
    const restored=restoreBoard(latest,mask,stored);
    delete save.boards[latest.id];
    applyImportedSave({boards:{[latest.id]:stored},clears:{}});
    return restored.restored&&restored.stage.revision===${oldRevision}&&restored.pieces[0].at!==null;
  })()`),true,s.id);
}

/* ---- 絵の共有プール（dist/art.js）が元の絵と一致 ---- */
assert.equal(run('Array.isArray(window.STAGE_ART)&&window.STAGE_ART.length===396'),true);
assert.equal(run(`window.STAGES.filter(s=>s.art!==undefined).every(s=>Array.isArray(s.image)&&s.image.length>0&&s.image.every(row=>row.length===s.image[0].length))`),true);

/* ---- 図鑑の写真 ---- */
assert.equal(run(`Object.values(portraitWords).every(words=>words.length===12&&words.every(Boolean))`),true);
assert.equal(run(`Object.entries(globalThis.DOG_PORTRAITS).every(([id,entry])=>{
  const stage=stages.find(s=>s.id===id);
  return entry.pose===1&&entry.coat==='classic'&&portraitFor(stage)===entry&&
    portraitFor({...stage,pose:0,coat:'black'})===entry&&
    !portraitFor({...stage,dog:-1})&&!portraitFor({...stage,challenge:true});
})`),true);
assert.equal(run(`Object.values(globalThis.DOG_PORTRAITS).length===breeds.length&&new Set(Object.values(globalThis.DOG_PORTRAITS).map(a=>a.dog)).size===breeds.length`),true);
assert.equal(run(`regions.flatMap(r=>r[2]).length===breeds.length`),true);

/* ---- 設定の移行 ---- */
storage.set('dog-puzzle-world-v1',JSON.stringify({clears:{'0-0':true},boards:{},settings:{lift:0,snap:0,lang:1}}));
const migrated=createRuntime();
assert.equal(migrated('save.settings.lift===2&&save.settings.snap===2&&save.settings.lang===1&&save.clears["0-0"]'),true);
assert.equal(migrated('FIXED_LIFT===31&&FIXED_SNAP_RADIUS===1.10&&FIXED_SNAP_BIAS===.48'),true);
assert.equal(migrated('save.settings.lift=0;save.settings.snap=0;persist();save.settings.lift===2&&save.settings.snap===2'),true);

console.log('PASS: 558 dog stages (100 breeds x 5 tiers, max 15 pieces) + 16 pure pentomino boards; every solution connected and exact; artwork, mask and stage IDs preserved; revisions 0/1/2/3 restore; EXPERT unlocks the park with 1.0.1 saves kept.');
