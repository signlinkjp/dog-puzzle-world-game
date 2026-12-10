'use strict';
/* 5段階（1.0.2 / Build 14）の盤面データを生成する。
 *
 *   入力: 現行 dist/stages.js（396犬面 + 16純ペンタ）
 *   出力: dist/stages.js（犬100種×5段階=500 + 予備 + 純ペンタ16）
 *         dist/art.js    （犬のピクセル画をRLEで圧縮した共有プール）
 *
 * - 各面のピース数: EASY 4 / NORMAL 7 / HARD 10 / EXPERT 12 / MASTER 15
 * - ポーズ3/4を持たない犬は、ポーズ1/2の盤面を2倍に拡大して EXPERT / MASTER を作る
 * - 解はそのまま解答（exact cover）。全ピースは連結。
 * - 途中保存の互換: 旧解を archivedPartitions[旧revision]（または legacySolution）へ残す。
 */
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const { solveBoard, checkSolution, scaleStage, LABELS, TARGETS } = require('./five-tiers.cjs');

const root = path.join(__dirname, '..');
const input = process.argv[2] || path.join(root, 'dist/stages.js');
const ctx = vm.createContext({ window: {} });
vm.runInContext(fs.readFileSync(input, 'utf8'), ctx);
const OLD = ctx.window.STAGES;
if (!OLD.some(s => Array.isArray(s.image) || Array.isArray(s.imageRle))) {
  throw new Error('input has no artwork: pass the original stages.js (e.g. git show HEAD:dist/stages.js)');
}

const REVISION = 4;
const POOL = [];
const POOL_INDEX = new Map();

// ---- 画像のRLE圧縮（1行 = 長さの列 '|' 記号の列） ------------------------
function base26(n) {
  let out = '';
  while (n > 0) { out = String.fromCharCode(65 + ((n - 1) % 26)) + out; n = Math.floor((n - 1) / 26); }
  return out || 'A';
}
function rleRows(rows) {
  // 行末の余白ドットを落とし、4回以上の繰り返しを *<回数><記号> に縮める。
  const width = rows[0].length;
  const body = rows.map(row => {
    let end = row.length;
    while (end > 0 && row[end - 1] === '.') end--;
    return row.slice(0, end).replace(/(.)\1{3,}/g, (m, ch) => '*' + base26(m.length) + ch);
  }).join('/');
  return width + '|' + body;
}
function artIndex(rows) {
  if (!rows) return null;
  const key = rleRows(rows);
  if (!POOL_INDEX.has(key)) { POOL_INDEX.set(key, POOL.length); POOL.push(key); }
  return POOL_INDEX.get(key);
}

// ---- 盤面の組み立て -------------------------------------------------------
const byDog = new Map();
for (const s of OLD) {
  if (s.challenge) continue;
  if (!byDog.has(s.dog)) byDog.set(s.dog, []);
  byDog.get(s.dog).push(s);
}
const challenges = OLD.filter(s => s.challenge);

function orientations(id, n) {
  let seed = 0;
  for (const ch of id) seed = (Math.imul(seed, 31) + ch.charCodeAt(0)) >>> 0;
  const out = [];
  for (let i = 0; i < n; i++) { seed = (Math.imul(seed, 1103515245) + 12345) >>> 0; out.push(seed % 8); }
  return out;
}

function buildStage({ id, dog, pose, coat, w, h, palette, pixels, solution, revision, old, difficulty, imagePalette, art }) {
  const stage = { id, dog, pose, w, h, palette, pixels, solution };
  if (coat) stage.coat = coat;
  if (revision !== undefined) stage.revision = revision;
  if (old) {
    if (old.legacySolution) stage.legacySolution = old.legacySolution;
    if (old.previousPartition) stage.previousPartition = old.previousPartition;
    if (old.archivedPartitions) stage.archivedPartitions = old.archivedPartitions;
    if (old.expansionPreview) stage.expansionPreview = old.expansionPreview;
  }
  stage.imagePalette = imagePalette;
  stage.art = art;
  stage.difficulty = difficulty;
  stage.initialOrientations = orientations(id, solution.length);
  return stage;
}

function carryHistory(entry, existing) {
  const oldRevision = existing.revision ?? 0;
  if (existing.legacySolution) entry.legacySolution = existing.legacySolution;
  else if (oldRevision === 0) entry.legacySolution = existing.solution;
  if (existing.previousPartition) entry.previousPartition = existing.previousPartition;
  if (oldRevision !== 0) {
    entry.archivedPartitions = { ...(existing.archivedPartitions || {}), [oldRevision]: { solution: existing.solution, initialOrientations: existing.initialOrientations } };
  } else if (existing.archivedPartitions) {
    entry.archivedPartitions = existing.archivedPartitions;
  }
}

function finishSolution(stage, id, difficulty, strict = true) {
  const r = solveBoard({ ...stage, difficulty }, id);
  const err = checkSolution(stage, r.solution.map((p, i) => [LABELS[i], p]));
  if (err) throw new Error(id + ': ' + err);
  if (r.solution.length > 15) throw new Error(id + ': too many pieces ' + r.solution.length);
  if (strict && r.solution.length !== TARGETS[difficulty]) throw new Error(id + ': pieces ' + r.solution.length + ' != target ' + TARGETS[difficulty]);
  const labelled = r.solution.map((points, i) => [LABELS[i], points]);
  return { solution: labelled, sizes: r.sizes };
}

const out = [];
const report = { dogs: 0, tiers: 0, derived: 0, archived: 0, coats: 0, pieceCounts: {}, sizes: [99, 0] };
for (let dog = 0; dog < 100; dog++) {
  const list = byDog.get(dog) || [];
  const classic = list.filter(s => s.coat === 'classic' && s.pose < 5);
  const poseOf = p => classic.find(s => s.pose === p);
  const coats = list.filter(s => s.coat !== 'classic');
  const archived = list.filter(s => s.pose >= 5);

  for (let tier = 0; tier < 5; tier++) {
    const existing = poseOf(tier);
    const isNew = !existing;
    const artSource = existing || poseOf(tier === 3 ? 1 : 2);
    const board = existing || scaleStage(artSource, 2);
    const diff = tier;
    const id = isNew ? `${dog}-x${tier}` : existing.id;
    const { solution, sizes } = finishSolution(board, id, diff);
    const entry = buildStage({
      id, dog, pose: artSource.pose, coat: 'classic', w: board.w, h: board.h, palette: board.palette,
      pixels: board.pixels, solution, revision: REVISION, difficulty: diff,
      imagePalette: artSource.imagePalette, art: artIndex(artSource.image),
    });
    // 既存面を切り直した: どのrevisionの途中保存からも再開できるよう旧解を残す
    if (!isNew) carryHistory(entry, existing);
    out.push(entry);
    report.tiers++;
    if (isNew) report.derived++;
    report.pieceCounts[solution.length] = (report.pieceCounts[solution.length] || 0) + 1;
    report.sizes[0] = Math.min(report.sizes[0], ...sizes);
    report.sizes[1] = Math.max(report.sizes[1], ...sizes);
  }

  for (const s of coats) {
    const { solution, sizes } = finishSolution(s, s.id, 0);
    const entry = buildStage({
      id: s.id, dog, pose: s.pose, coat: s.coat, w: s.w, h: s.h, palette: s.palette, pixels: s.pixels,
      solution, revision: REVISION, difficulty: 0, imagePalette: s.imagePalette, art: artIndex(s.image),
    });
    carryHistory(entry, s);
    out.push(entry);
    report.coats++;
    report.pieceCounts[solution.length] = (report.pieceCounts[solution.length] || 0) + 1;
    report.sizes[0] = Math.min(report.sizes[0], ...sizes);
    report.sizes[1] = Math.max(report.sizes[1], ...sizes);
  }

  for (const s of archived) {
    const { solution, sizes } = finishSolution(s, s.id, 4, false);
    const entry = buildStage({
      id: s.id, dog, pose: s.pose, coat: s.coat, w: s.w, h: s.h, palette: s.palette, pixels: s.pixels,
      solution, revision: REVISION, difficulty: 4, imagePalette: s.imagePalette, art: artIndex(s.image),
    });
    carryHistory(entry, s);
    out.push(entry);
    report.archived++;
    report.pieceCounts[solution.length] = (report.pieceCounts[solution.length] || 0) + 1;
    report.sizes[0] = Math.min(report.sizes[0], ...sizes);
    report.sizes[1] = Math.max(report.sizes[1], ...sizes);
  }
  report.dogs++;
}

// 純ペンタ16面はそのまま（画像だけ共有プールへ）
for (const s of challenges) {
  const entry = { ...s };
  if (s.image) { entry.art = artIndex(s.image); delete entry.image; }
  out.push(entry);
}

const stagesJs = 'window.STAGES=' + JSON.stringify(out) + ';\n';
const artJs = 'window.STAGE_ART=' + JSON.stringify(POOL) + ';\n';
fs.writeFileSync(path.join(root, 'dist/stages.js'), stagesJs);
fs.writeFileSync(path.join(root, 'dist/art.js'), artJs);

console.log({
  total: out.length,
  dogStages: out.filter(s => !s.challenge).length,
  challenges: out.length - out.filter(s => !s.challenge).length,
  derived: report.derived,
  pieceCounts: report.pieceCounts,
  pieceSizeRange: report.sizes,
  stagesBytes: stagesJs.length,
  artBytes: artJs.length,
  poolSize: POOL.length,
});
