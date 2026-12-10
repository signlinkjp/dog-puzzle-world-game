'use strict';
// 検証用: 現行データの各盤面を 5段階の目標ピース数へ切り分けられるか確認する。
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const { solveBoard, checkSolution, scaleStage, TARGETS } = require('./five-tiers.cjs');

const root = path.join(__dirname, '..');
const ctx = vm.createContext({ window: {} });
vm.runInContext(fs.readFileSync(path.join(root, 'dist/stages.js'), 'utf8'), ctx);
const STAGES = ctx.window.STAGES;

function run(stage, id) {
  const t0 = Date.now();
  const out = solveBoard(stage, id);
  const ms = Date.now() - t0;
  const labels = out.solution.map((_, i) => 'A' + i);
  const solution = out.solution.map((p, i) => ['x' + i, p]);
  const err = checkSolution(stage, solution);
  return { ...out, ms, err, labels };
}

let checked = 0, fallback = 0, errors = 0, maxMs = 0;
const byDiff = {};
const worst = [];
for (const s of STAGES) {
  if (s.challenge) continue;
  const d = s.difficulty ?? s.pose;
  const tier = Math.min(4, d);
  const r = run(s, s.id);
  checked++;
  if (r.fallback) fallback++;
  if (r.err) { errors++; console.log('ERR', s.id, r.err); }
  maxMs = Math.max(maxMs, r.ms);
  byDiff[tier] = byDiff[tier] || { n: 0, pieces: {}, sizes: [99, 0] };
  byDiff[tier].n++;
  byDiff[tier].pieces[r.solution.length] = (byDiff[tier].pieces[r.solution.length] || 0) + 1;
  byDiff[tier].sizes[0] = Math.min(byDiff[tier].sizes[0], ...r.sizes);
  byDiff[tier].sizes[1] = Math.max(byDiff[tier].sizes[1], ...r.sizes);
  if (r.ms > 1500) worst.push([s.id, r.ms]);
}
console.log({ checked, fallback, errors, maxMs, byDiff, worst: worst.slice(0, 10) });

// 拡大盤面（EXPERT/MASTER 用）も試す
for (const factor of [2]) {
  let n = 0, fb = 0, err = 0, maxMs2 = 0;
  for (const s of STAGES) {
    if (s.challenge) continue;
    if ((s.difficulty ?? s.pose) > 2) continue;
    const d = (s.difficulty ?? s.pose) === 1 ? 3 : 4;
    const base = scaleStage(s, factor);
    const t0 = Date.now();
    const r = solveBoard(base, s.id + 'x' + factor + '-' + d);
    const ms = Date.now() - t0;
    maxMs2 = Math.max(maxMs2, ms);
    n++;
    if (r.fallback) fb++;
    const solution = r.solution.map((p, i) => ['x' + i, p]);
    const e = checkSolution(base, solution);
    if (e) { err++; console.log('ERR', s.id, 'x' + factor, d, e); }
  }
  console.log('scaled', { factor, n, fb, err, maxMs: maxMs2 });
}
