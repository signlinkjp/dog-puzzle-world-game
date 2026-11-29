'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const sandbox={window:{},navigator:{language:'ja-JP'},document:{getElementById:()=>({}),addEventListener(){}},localStorage:{getItem:()=>null,setItem(){}}};
const context=vm.createContext(sandbox),run=s=>vm.runInContext(s,context);
for(const f of ['stages.js','breeds.js','i18n.js','locales.js','engine.js','world.js','native.js','explore.js','portraits.js','portrait-view.js'])run(fs.readFileSync('dist/'+f,'utf8'));
run(fs.readFileSync('dist/game.js','utf8').split("$('brand').onclick")[0]);
assert.equal(run('breeds.length'),100);
assert.equal(run('catalogStages.length'),346);
assert.equal(run('stages.length-catalogStages.length'),50);
assert(run('breeds.every((_,i)=>new Set(catalogStages.filter(s=>s.dog===i).map(s=>s.pose)).size===(i<19?5:3))'));
assert(run('breeds.slice(19).every(b=>b.proOnly===true)'));
assert(run('catalogStages.filter(s=>s.dog>=19).every(s=>requiresPro(s))'));
assert.equal(run('catalogStages.filter(s=>!requiresPro(s)).length'),46);
assert.equal(run('challenges.filter(s=>!requiresPro(s)).length'),4);
assert(run('requiresPro({dog:19,difficulty:0,pose:0,id:"future"})'));
assert(run('!accessibleStage(catalogStages.find(requiresPro))'));
assert(run('!accessibleStage(stages.find(archivedStage))'));
// Existing clear flags stay valid and imported data never creates a purchase entitlement.
run('applyImportedSave({clears:{"0-5":true},boards:{},pro:true,entitled:true,settings:{pro:true}})');
assert(run('save.clears["0-5"]===true&&!proState.entitled'));
run('globalThis.calledPage=null;show=(page)=>{calledPage=page};start(catalogStages.find(requiresPro));');assert.equal(run('calledPage'),'pro');
run('calledPage=null;start(challenges.find(requiresPro))');assert.equal(run('calledPage'),'pro');
run('window.DOG_NATIVE={};window.dogProState({entitled:true,price:"¥300"});');assert(run('proState.entitled&&accessibleStage(catalogStages.find(requiresPro))'));
run('window.dogProState({entitled:false})');assert(run('!proState.entitled&&!accessibleStage(catalogStages.find(requiresPro))'));
// Every canonical solution, including legacy orientations and all active/preserved stages, matches destination colors.
const stats=JSON.parse(run(`JSON.stringify((()=>{let good=0,bad=0,wrongFull=0;for(const s of [...stages,...challenges]){const mask=new Map(s.pixels.map(([x,y,d])=>[key(x,y),d]));const pieces=initialPieces(s);for(let i=0;i<pieces.length;i++){const p=pieces[i],pts=s.solution[i][1];applyOrientation(s,p,i,0);p.at=[Math.min(...pts.map(a=>a[0])),Math.min(...pts.map(a=>a[1]))];if(!validPlacement(s,p,...p.at,mask,occupancy(pieces,i)))throw Error(s.id+' correct placement '+i);}if(!completePlacement(s,pieces,mask))throw Error(s.id+' correct completion');good++;if(!s.challenge&&difficulty(s)>=2){for(let i=0;i<pieces.length;i++){const p=pieces[i];for(let o=1;o<8;o++){applyOrientation(s,p,i,o);if(valid(p.cells,...p.at,mask,new Map())&&!colorMatches(s,p,...p.at,mask)){if(validPlacement(s,p,...p.at,mask,new Map()))throw Error('wrong color accepted');bad++;if(solved(pieces,mask)){if(completePlacement(s,pieces,mask))throw Error('wrong completion accepted');wrongFull++;}}}applyOrientation(s,p,i,0);}}}return {good,bad,wrongFull};})())`));
assert.equal(stats.good,412);assert(stats.bad>0&&stats.wrongFull>0);
console.log('PASS: 346 active / 50 archived / 16 pure challenges, 100 breeds (19 free / 81 Pro), 3 poses for every new breed; save import cannot grant Pro; mock verified entitlement and revocation gate; '+JSON.stringify(stats));
