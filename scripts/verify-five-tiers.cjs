'use strict';
// 5段階データの検証: 絵・盤面・IDの保持、段階ごとのピース数、全ピースの連結と完全被覆、
// 旧セーブ（revision 0〜3）の復元経路、100犬種×5段階の網羅。
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const { checkSolution, TARGETS } = require('./five-tiers.cjs');

const root = path.join(__dirname, '..');
const origPath = process.argv[2] || '/workspace/scratch/pento-dogs/orig-stages.js';
const origCtx = vm.createContext({ window: {} });
vm.runInContext(fs.readFileSync(origPath, 'utf8'), origCtx);
const ORIG = origCtx.window.STAGES;
const origById = new Map(ORIG.map(s => [s.id, s]));

const ctx = vm.createContext({
  window: {}, navigator: { language: 'ja-JP' },
  document: { getElementById: () => ({}), addEventListener() {} },
  localStorage: { getItem: () => null, setItem() {} },
});
const run = code => vm.runInContext(code, ctx);
for (const f of ['stages.js', 'art.js', 'breeds.js', 'i18n.js', 'locales.js', 'engine.js', 'world.js', 'native.js', 'explore.js', 'portraits.js', 'portrait-view.js'])
  run(fs.readFileSync(path.join(root, 'dist', f), 'utf8'));
run(fs.readFileSync(path.join(root, 'dist/game.js'), 'utf8').split("$('brand').onclick")[0]);
const NEW = ctx.window.STAGES;

// 1) 元の盤面（絵・マス・パレット・ID）が保たれている
let comparedArt = 0;
for (const old of ORIG) {
  const now = NEW.find(s => s.id === old.id);
  assert.ok(now, 'missing stage ' + old.id);
  assert.equal(JSON.stringify(now.pixels), JSON.stringify(old.pixels), old.id + ' pixels');
  assert.equal(JSON.stringify(now.palette), JSON.stringify(old.palette), old.id + ' palette');
  assert.equal(now.dog, old.dog); assert.equal(now.pose, old.pose);
  assert.equal(now.coat || 'classic', old.coat || 'classic');
  if (old.image) {
    assert.equal(JSON.stringify(now.image), JSON.stringify(old.image), old.id + ' artwork');
    comparedArt++;
  }
}
console.log('artwork identical for', comparedArt, 'stages');

// 2) 純ペンタ16面は解もそのまま
for (const old of ORIG.filter(s => s.challenge)) {
  const now = NEW.find(s => s.id === old.id);
  assert.equal(JSON.stringify(now.solution), JSON.stringify(old.solution), old.id + ' challenge solution');
  assert.equal(now.difficulty, old.difficulty);
}

// 3) 全犬種が5段階、ピース数は 4/7/10/12/15
const catalog = NEW.filter(s => !s.challenge && s.pose < 5);
for (let dog = 0; dog < 100; dog++) {
  const tiers = catalog.filter(s => s.dog === dog && s.coat === 'classic');
  const counts = tiers.map(s => s.difficulty).sort();
  assert.equal(JSON.stringify(counts), JSON.stringify([0, 1, 2, 3, 4]), 'dog ' + dog + ' tiers');
  for (const s of tiers) assert.equal(s.solution.length, TARGETS[s.difficulty], s.id + ' pieces');
}

// 4) すべての犬面: 完全被覆・連結・15ピース以下
let maxPieces = 0, minPiece = 99, maxPiece = 0;
for (const s of NEW.filter(s => !s.challenge)) {
  const err = checkSolution(s, s.solution);
  assert.equal(err, null, s.id + ' ' + err);
  maxPieces = Math.max(maxPieces, s.solution.length);
  for (const [, pts] of s.solution) { minPiece = Math.min(minPiece, pts.length); maxPiece = Math.max(maxPiece, pts.length); }
}
assert.ok(maxPieces <= 15, 'max pieces ' + maxPieces);

// 5) 旧セーブの復元経路（revision 0/1/2/3 のいずれでも既存の解が残っている）
let legacyOk = 0;
for (const now of NEW) {
  const old = origById.get(now.id);
  if (!old || old.challenge) continue;
  const oldRev = old.revision ?? 0;
  if (oldRev === 0) assert.equal(JSON.stringify(now.legacySolution), JSON.stringify(old.solution), now.id + ' legacySolution');
  else assert.equal(JSON.stringify(now.archivedPartitions?.[oldRev]?.solution), JSON.stringify(old.solution), now.id + ' archived ' + oldRev);
  legacyOk++;
}
console.log({ stages: NEW.length, catalog: catalog.length, maxPieces, minPiece, maxPiece, legacyOk });
console.log('PASS five-tier data');
