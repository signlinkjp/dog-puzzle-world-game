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
  for (const file of ['stages.js','breeds.js','i18n.js','locales.js','engine.js','world.js','native.js','explore.js','portraits.js','portrait-view.js']) run(fs.readFileSync('dist/'+file,'utf8'));
  const source = fs.readFileSync('dist/game.js','utf8').split("$('brand').onclick")[0];
  run(source);
  return run;
}
const run=createRuntime();
run(`globalThis.legacyStageData=({legacySolution,previousPartition,archivedPartitions,revision,initialOrientations,ink,...stage})=>{
  if(legacySolution)stage.solution=legacySolution;
  return stage;
};`);
assert.equal(run('stages.length'),396);
assert.equal(run('challenges.length'),16);
assert.equal(run('breeds.length'),100);
assert.equal(run('new Set(stages.map(s=>s.id)).size'),396);
assert.equal(run('new Set(stages.flatMap(s=>s.solution.map(p=>p[0]))).size'),13);

assert.equal(run(`[...stages,...challenges].every(s=>{
  const mask = new Set(s.pixels.map(([x,y])=>key(x,y)));
  const parts=s.solution.map(([label,points])=>{
    if(label!=='+'&&points.length!==5) throw Error(s.id+' has an invalid pentomino');
    if(label==='+' && (points.length<1||points.length>4)) throw Error(s.id+' has an invalid support piece');
    const cells=normalize(points);
    const at=[Math.min(...points.map(p=>p[0])),Math.min(...points.map(p=>p[1]))];
    return {cells,at};
  });
  const placed=[];
  for(const p of parts){if(!valid(p.cells,...p.at,mask,occupancy(placed)))return false;placed.push(p);}
  return solved(parts,mask);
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
assert.equal(run(`(()=>{
  const s=stages[0], legacy={...s,solution:s.legacySolution,initialOrientations:undefined};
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

const baseline=JSON.parse(fs.readFileSync('base-stages.json'));
assert.equal(baseline.length,60);
for(const base of baseline) {
  const current=JSON.parse(run(`JSON.stringify(legacyStageData(stages.find(s=>s.id===${JSON.stringify(base.id)})))`));
  for(const field of ['id','dog','pose','w','h','pixels','solution','palette'])assert.deepEqual(current[field],base[field]);
}
assert.equal(run(`challenges.filter(s=>!s.dogChallenge).every(s=>{
  const pack=(label,pts)=>({label,cells:normalize(pts),at:[Math.min(...pts.map(p=>p[0])),Math.min(...pts.map(p=>p[1]))]});
  const parts=s.solution.map(([k,p])=>pack(k,p));
  const reflect=(xFlip,yFlip)=>s.solution.map(([k,p])=>pack(k,p.map(([x,y])=>[xFlip?s.w-1-x:x,yFlip?s.h-1-y:y])));
  const answer=canonicalSolution(parts,s.w,s.h);
  if(s.solution.length!==12||[...new Set(parts.map(p=>p.label))].sort().join('')!=='FILNPTUVWXYZ')return false;
  if(!isCanonicalBoard(answer,s)||isCanonicalBoard('F'.repeat(60),s))return false;
  if(![reflect(true,false),reflect(false,true),reflect(true,true)].every(p=>canonicalSolution(p,s.w,s.h)===answer))return false;
  if(!recordSolution(s,parts)||recordSolution(s,reflect(true,true))||save.solutions[s.id].length!==1)return false;
  return canonicalSolution(parts.slice().reverse(),s.w,s.h)===answer;
})`),true);
assert.equal(run(`stages.filter(s=>s.dog===0).length===13&&
  new Set(stages.filter(s=>s.id.startsWith('0-0')).map(s=>JSON.stringify([s.image,s.imagePalette]))).size===4`),true);
assert.equal(run(`languageNames.length===12&&languageCodes.length===12&&Object.values(translations).every(a=>a.length===10)&&
  new Set(languageCodes.map((_,i)=>translate(i,'回転','Rotate'))).size>=9`),true);
assert.equal(run(`(()=>{
  applyImportedSave({clears:{'8-1':true,'0-0-black':true},boards:{}});
  return unlocked(8)&&unlocked(0)&&save.clears['0-0-black']&&l(breeds[0].work).length>0;
})()`),true);

const v020=JSON.parse(fs.readFileSync('v020-stages.js','utf8').trim().slice('window.STAGES='.length,-1));
assert.equal(v020.length,67);
for(const base of v020){
  const latest=JSON.parse(run(`JSON.stringify(legacyStageData(window.STAGES.find(s=>s.id===${JSON.stringify(base.id)})))`));
  for(const field of ['id','dog','pose','w','h','pixels','solution','palette','coat','challenge'])assert.deepEqual(latest[field],base[field]);
}
assert.equal(run(`challenges.filter(s=>s.dogChallenge).every(s=>{
  const mask=new Set(s.pixels.map(([x,y])=>key(x,y)));
  const parts=s.solution.map(([label,pts])=>({label,cells:normalize(pts),at:[Math.min(...pts.map(p=>p[0])),Math.min(...pts.map(p=>p[1]))]}));
  const answer=canonicalSolution(parts,s.w,s.h,mask);
  return mask.size===60&&parts.length===12&&parts.every(p=>p.cells.length===5)&&
    [...new Set(parts.map(p=>p.label))].sort().join('')==='FILNPTUVWXYZ'&&
    solved(parts,mask)&&isCanonicalBoard(answer,s)&&!isCanonicalBoard(answer.replace('.','F'),s);
})`),true);
assert.equal(run(`(()=>{
  const unique='0123456789abcdef';
  const points=[[0,0],[1,0],[0,1]], inks=[unique,'0'.repeat(16),'f'.repeat(16)];
  const expected={
    rotate:'c840d951ea62fb73',
    'flip-x':'32107654ba98fedc',
    'flip-y':'cdef89ab45670123'
  };
  if(!Object.entries(expected).every(([operation,pattern])=>orientTiles([[0,0]],[unique],nextOrientation(0,operation))[0][2]===pattern))return false;
  for(let orientation=0;orientation<8;orientation++){
    for(const operation of ['flip-x','flip-y','rotate']){
      const original=orientTiles(points,inks,orientation);
      const next=orientTiles(points,inks,nextOrientation(orientation,operation));
      const operationIndex={'flip-x':4,'flip-y':6,rotate:1}[operation];
      if(JSON.stringify(next)!==JSON.stringify(orientTiles(original.map(p=>p.slice(0,2)),original.map(p=>p[2]),operationIndex)))return false;
    }
  }
  return true;
})()`),true);
assert.equal(run(`new Set(regions.flatMap(r=>r[2])).size===breeds.length&&stages.filter(s=>s.dog===16&&s.coat==='classic').length===10`),true);

function originalStage({legacySolution,previousPartition,archivedPartitions,revision,initialOrientations,...stage}){
  if(legacySolution)stage.solution=legacySolution;
  return stage;
}
const original=JSON.parse(fs.readFileSync('v030-stages.js','utf8').trim().slice('window.STAGES='.length,-1));
const stageFile=JSON.parse(fs.readFileSync('dist/stages.js','utf8').trim().slice('window.STAGES='.length,-1));
for(const base of original)assert.deepEqual(originalStage(stageFile.find(stage=>stage.id===base.id)),base);
assert.equal(run(`new Set(stages.map(s=>s.dog+':'+s.coat)).size`),108);
assert.equal(run(`new Set(stages.map(s=>s.pose)).size`),10);
assert.equal(run(`challenges.filter(s=>s.dogChallenge).length`),12);
assert.equal(run(`[0,5,6,8,12,13,15,16,17,18].every(id=>new Set(stages.filter(s=>s.coat==='classic'&&s.dog===id).map(s=>JSON.stringify(s.image))).size===10)`),true);
assert.equal(run(`(()=>{
  applyImportedSave({boards:{},clears:{'15-0':true},park:{'name-15':'ゆき','fav-15':true,'coat-15':'cream','decor-tree':'left'}});
  return unlocked(15)&&parkName(15)==='ゆき'&&save.park['fav-15']&&save.park['decor-tree']==='left';
})()`),true);

const v040=JSON.parse(fs.readFileSync('v040-stages.js','utf8').trim().slice('window.STAGES='.length,-1));
assert.equal(v040.length,121);
for(const prior of v040)assert.deepEqual(originalStage(stageFile.find(latest=>latest.id===prior.id)),prior);
assert.equal(run(`(()=>{
  applyImportedSave({boards:{},clears:{'18-1-solid-black':true},park:{'name-18':'クロ','fav-18':true,'coat-18':'solid-black','decor-fence':'left','decor-playset':'right'}});
  return unlocked(18)&&parkName(18)==='クロ'&&save.park['fav-18']&&save.park['decor-fence']==='left'&&save.park['decor-playset']==='right';
})()`),true);

const v050=JSON.parse(fs.readFileSync('v050-stages.js','utf8').trim().slice('window.STAGES='.length,-1));
assert.deepEqual(stageFile.slice(0,v050.length).map(originalStage),v050);
const revised=stageFile.filter(stage=>stage.revision>=1);
assert.ok(revised.some(s=>s.solution.length===4));
assert.ok(revised.some(s=>s.solution.length===10));
assert.ok(revised.some(s=>s.solution.length===20));
assert.ok(revised.some(s=>s.difficulty===4||s.pose===4));
for(const s of revised){
  assert.equal(s.solution.length,s.legacySolution.length);
  assert.equal(s.initialOrientations.length,s.solution.length);
  assert.ok(s.initialOrientations.every(o=>Number.isInteger(o)&&o>=0&&o<=7));
  const first=[...s.solution.map(([,p])=>JSON.stringify(p))].sort();
  const previous=[...(s.previousPartition?.solution??s.legacySolution).map(([,p])=>JSON.stringify(p))].sort();
  assert.notDeepEqual(first,previous);
  assert.ok(s.solution.filter(([,cells])=>cells.length===1).length<=s.legacySolution.filter(([,cells])=>cells.length===1).length);
}
assert.equal(run(`(()=>{
  const s=stages[0], mask=new Set(s.pixels.map(([x,y])=>key(x,y)));
  const fresh=restoreBoard(s,mask);
  const [label,points]=s.solution[0];
  applyOrientation(s,fresh.pieces[0],0,0);
  fresh.pieces[0].at=[Math.min(...points.map(p=>p[0])),Math.min(...points.map(p=>p[1]))];
  const revisionOne=encodeBoard(s,fresh.pieces);
  if(revisionOne.revision!==s.revision||!restoreBoard(s,mask,revisionOne).restored)return false;
  const legacy={...s,revision:0,solution:s.legacySolution,initialOrientations:undefined,ink:undefined};
  const legacyPieces=initialPieces(legacy);
  applyOrientation(legacy,legacyPieces[0],0,0);
  const placed=legacy.solution[0][1];
  legacyPieces[0].at=[Math.min(...placed.map(p=>p[0])),Math.min(...placed.map(p=>p[1]))];
  const versionZero=legacyPieces.map(({at,cells,orientation})=>({at,cells,orientation}));
  delete save.boards[s.id];
  const before=JSON.stringify(save.park);
  applyImportedSave({boards:{[s.id]:versionZero},clears:{'0-0-sesame':true},settings:{snap:0,lift:1},records:{'0-0':9}});
  const restored=restoreBoard(s,mask,save.boards[s.id]);
  const unknown=restoreBoard(s,mask,{...revisionOne,revision:99});
  return restored.restored&&restored.stage.revision===0&&restored.pieces[0].at!==null&&
    save.boards[s.id].revision===0&&save.clears['0-0-sesame']&&save.records['0-0']===9&&
    save.settings.snap===2&&save.settings.lift===2&&before===JSON.stringify(save.park)&&!unknown.restored;
})()`),true);
const history=JSON.parse(fs.readFileSync('no001-first-partitions.json'));
for(const s of revised.filter(stage=>stage.revision===2)){
  assert.deepEqual(s.previousPartition.solution,history[s.id].solution);
  assert.deepEqual(s.previousPartition.initialOrientations,history[s.id].initialOrientations);
  assert.equal(run(`(()=>{
    const latest=stages.find(stage=>stage.id===${JSON.stringify(s.id)});
    const mask=new Set(latest.pixels.map(([x,y])=>key(x,y)));
    const revisionOne={...latest,...latest.previousPartition,revision:1,ink:undefined};
    const pieces=initialPieces(revisionOne);
    const cells=revisionOne.solution[0][1];
    applyOrientation(revisionOne,pieces[0],0,0);
    pieces[0].at=[Math.min(...cells.map(p=>p[0])),Math.min(...cells.map(p=>p[1]))];
    const saved=encodeBoard(revisionOne,pieces);
    const restored=restoreBoard(latest,mask,saved);
    delete save.boards[latest.id];
    applyImportedSave({boards:{[latest.id]:saved},clears:{}});
    return restored.restored&&restored.stage.revision===1&&restored.pieces[0].at!==null&&save.boards[latest.id].revision===1;
  })()`),true,s.id);
}
console.log('PASS: 412 valid tilings; all 16 pure challenges identical; artwork, mask and stage IDs preserved; revision 0/1/2/3 and corrupted-save fallback; `'+revised.length+'` revised dog stages.');
const allocation=JSON.parse(fs.readFileSync('docs/fix-001-audit.json'));
assert.equal(allocation.groups.flatMap(group=>group.assignments).length,153);
const boardsById=new Map(stageFile.map(stage=>[stage.id,stage]));
for(const group of allocation.groups){
  const representatives=group.assignments.filter(row=>row.priority==='A');
  assert.equal(new Set(representatives.map(row=>row.dog)).size,group.breeds);
  assert.equal(new Set(representatives.map(row=>row.pattern)).size,group.breeds);
  assert.equal(new Set(group.assignments.map(row=>row.pattern)).size,group.assignments.length);
  for(const row of group.assignments){
    const board=boardsById.get(row.stage);
    assert.equal(group.pieces,board.solution.length);
    assert.equal(group.pose,board.pose);
    assert.equal(row.dog,board.dog);
    assert.equal(row.coat,board.coat);
  }
}
const sesame=boardsById.get('0-0-sesame');
assert.equal(sesame.revision,3);
assert.equal(boardsById.get('2-0').revision,1);
for(const [id,pattern] of [['0-0-sesame','d20d3674a498'],['2-0','a20f6361e8cf']]){
  const entry=allocation.groups.find(g=>g.pieces===4).assignments.find(r=>r.stage===id);
  assert.equal(entry.pattern,pattern);
}
assert.equal(run(`(()=>{
  const latest=stages.find(s=>s.id==='0-0-sesame');
  const mask=new Set(latest.pixels.map(([x,y])=>key(x,y)));
  const archived={...latest,...latest.archivedPartitions[2],revision:2,ink:undefined};
  const pieces=initialPieces(archived);
  const cells=archived.solution[0][1];
  applyOrientation(archived,pieces[0],0,0);
  pieces[0].at=[Math.min(...cells.map(p=>p[0])),Math.min(...cells.map(p=>p[1]))];
  const stored=encodeBoard(archived,pieces);
  const restored=restoreBoard(latest,mask,stored);
  delete save.boards[latest.id];
  applyImportedSave({boards:{[latest.id]:stored},clears:{}});
  return restored.restored&&restored.stage.revision===2&&restored.pieces[0].at!==null&&
    save.boards[latest.id].revision===2;
})()`),true);

assert.equal(run(`Object.values(portraitWords).every(words=>words.length===12&&words.every(Boolean))`),true);
assert.equal(run(`Object.entries(globalThis.DOG_PORTRAITS).every(([id,entry])=>{
  const stage=stages.find(s=>s.id===id);
  return entry.pose===1&&entry.coat==='classic'&&portraitFor(stage)===entry&&
    portraitFor({...stage,pose:0,coat:'black'})===entry&&
    !portraitFor({...stage,dog:-1})&&!portraitFor({...stage,challenge:true});
})`),true);
assert.equal(run(`portraitFor({...stages.find(s=>!s.challenge&&s.dog===40),id:'missing-portrait-test'})===dogPortrait(40)`),true);
assert.equal(run(`Object.values(globalThis.DOG_PORTRAITS).length===breeds.length&&new Set(Object.values(globalThis.DOG_PORTRAITS).map(a=>a.dog)).size===breeds.length`),true);

// Legacy settings on load and export must always become strong.
storage.set('dog-puzzle-world-v1',JSON.stringify({clears:{'0-0':true},boards:{},settings:{lift:0,snap:0,lang:1}}));
const migrated=createRuntime();
assert.equal(migrated('save.settings.lift===2&&save.settings.snap===2&&save.settings.lang===1&&save.clears["0-0"]'),true);
assert.equal(migrated('FIXED_LIFT===31&&FIXED_SNAP_RADIUS===1.10&&FIXED_SNAP_BIAS===.48'),true);
assert.equal(migrated('save.settings.lift=0;save.settings.snap=0;persist();save.settings.lift===2&&save.settings.snap===2'),true);
console.log('PASS: legacy import, startup, persist and fixed strong handling values');
