'use strict';
// Collapse the portrait catalog to one real photo per dog breed.
// Keeps the classic standing (pose 1) stage photo as the breed representative,
// rewrites dist/portraits.js with those 100 entries only, and deletes the other
// pose/coat photos so the payload stays at 100 photos x (full + thumb).
const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(__dirname, '..');
const dist = path.join(root, 'dist');
const box = { window: {} };
const vm = require('node:vm');
const context = vm.createContext(box);
for (const file of ['stages.js', 'breeds.js', 'portraits.js'])
  vm.runInContext(fs.readFileSync(path.join(dist, file), 'utf8'), context);
const stages = box.window.STAGES;
const breeds = box.window.BREEDS;
const portraits = box.DOG_PORTRAITS;
const byDog = new Map();
for (const [key, asset] of Object.entries(portraits)) {
  if (!byDog.has(asset.dog)) byDog.set(asset.dog, []);
  byDog.get(asset.dog).push([key, asset]);
}
const kept = {};
const keepFiles = new Set();
const rows = [];
const missing = [];
for (let dog = 0; dog < breeds.length; dog++) {
  const entries = byDog.get(dog) || [];
  const stage = stages.find(s => !s.challenge && s.dog === dog && s.pose === 1 && portraits[s.id]);
  const fallback = entries.find(([, a]) => a.pose === 1) || entries[0];
  const chosen = stage ? [stage.id, portraits[stage.id]] : fallback;
  if (!chosen) { missing.push(dog); continue; }
  const [key, asset] = chosen;
  kept[key] = asset;
  keepFiles.add(asset.full);
  keepFiles.add(asset.thumb);
  rows.push({
    dog, breed: breeds[dog].name[1], stageId: key,
    full: asset.full, thumb: asset.thumb,
    fullBytes: fs.statSync(path.join(dist, asset.full)).size,
    thumbBytes: fs.statSync(path.join(dist, asset.thumb)).size
  });
}
if (missing.length) throw new Error('Dogs without a representative photo: ' + missing.join(','));
fs.writeFileSync(path.join(dist, 'portraits.js'), 'globalThis.DOG_PORTRAITS= ' + JSON.stringify(kept) + ';\n');
let removed = 0, removedBytes = 0;
for (const file of fs.readdirSync(dist)) {
  if (!file.endsWith('.webp') || keepFiles.has(file)) continue;
  removedBytes += fs.statSync(path.join(dist, file)).size;
  fs.unlinkSync(path.join(dist, file));
  removed++;
}
const docs = path.join(root, 'docs/no021');
fs.mkdirSync(docs, { recursive: true });
fs.writeFileSync(path.join(docs, 'representative-photos.csv'),
  'dog,breed,stage,full,thumb,full_bytes,thumb_bytes\n' +
  rows.map(r => [r.dog, JSON.stringify(r.breed), r.stageId, r.full, r.thumb, r.fullBytes, r.thumbBytes].join(',')).join('\n') + '\n');
const keptFull = rows.reduce((n, r) => n + r.fullBytes, 0);
const keptThumb = rows.reduce((n, r) => n + r.thumbBytes, 0);
console.log(JSON.stringify({ breeds: breeds.length, entries: Object.keys(kept).length, files: keepFiles.size, removed, removedBytes, keptFull, keptThumb }, null, 2));
