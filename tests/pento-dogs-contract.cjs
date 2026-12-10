'use strict';
// PENTO DOGS Build 13 (1.0.2) release contract: one real photo per breed, real-photo quiz,
// share on home and on the clear result, a collapsed tray that swipes sideways and an
// expanded tray that scrolls down, and the Pro line.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const root = path.resolve(__dirname, '..');
const read = file => fs.readFileSync(path.join(root, file), 'utf8');

// --- Name and packaging -------------------------------------------------------
const html = read('dist/index.html');
assert.match(html, /<title>PENTO DOGS<\/title>/);
assert.match(html, /PENTO <b>DOGS<\/b>/);
assert.match(html, /apple-mobile-web-app-title" content="PENTO DOGS"/);
const manifest = JSON.parse(read('dist/manifest.webmanifest'));
assert.equal(manifest.name, 'PENTO DOGS');
assert.equal(manifest.short_name, 'PENTO DOGS');
assert.deepEqual(manifest.icons.map(icon => icon.src), ['icon-192.png', 'icon-512.png']);
assert.match(read('ios/DogPuzzleWorld/Info.plist'), /<key>CFBundleDisplayName<\/key><string>PENTO DOGS<\/string>/);
assert.match(read('dist/explore.js'), /textContent='PENTO DOGS'/);
assert.match(read('dist/native.js'), /const appName='PENTO DOGS'/);
assert.match(read('ios/DogPuzzleWorld.xcodeproj/project.pbxproj'), /CURRENT_PROJECT_VERSION = 14;/);
assert.match(read('ios/DogPuzzleWorld.xcodeproj/project.pbxproj'), /MARKETING_VERSION = 1\.0\.2;/);
for (const size of [192, 512]) {
  const png = fs.readFileSync(path.join(root, `dist/icon-${size}.png`));
  assert.equal(png.readUInt32BE(16), size);
  assert.equal(png.readUInt32BE(20), size);
}
const appIcon = fs.readFileSync(path.join(root, 'ios/DogPuzzleWorld/Assets.xcassets/AppIcon.appiconset/AppIcon.png'));
assert.equal(appIcon.readUInt32BE(16), 1024);
assert.equal(appIcon.readUInt32BE(20), 1024);
assert.equal(appIcon[24], 8, '8-bit depth');
assert.equal(appIcon[25], 2, 'RGB without alpha');

// --- One real photo per breed -------------------------------------------------
const box = { window: {}, navigator: { language: 'ja-JP' }, document: { getElementById: () => ({}), addEventListener() {} }, localStorage: { getItem: () => null, setItem() {} } };
const context = vm.createContext(box);
const run = code => vm.runInContext(code, context);
for (const file of ['stages.js', 'breeds.js', 'i18n.js', 'locales.js', 'engine.js', 'world.js', 'native.js', 'explore.js', 'portraits.js', 'portrait-view.js'])
  run(read(`dist/${file}`));
run(read('dist/game.js').split("$('brand').onclick")[0]);
assert.equal(run('breeds.length'), 100);
assert.equal(run('Object.keys(DOG_PORTRAITS).length'), 100);
assert.equal(run('new Set(Object.values(DOG_PORTRAITS).map(a => a.dog)).size'), 100);
const portraits = run('JSON.stringify(DOG_PORTRAITS)');
assert.equal((portraits.match(/-full\.webp/g) || []).length, 100);
assert.equal((portraits.match(/-thumb\.webp/g) || []).length, 100);
const disk = fs.readdirSync(path.join(root, 'dist')).filter(name => name.endsWith('.webp'));
assert.equal(disk.length, 200, '200 WebP = 100 photos x full/thumb');
assert.equal(disk.filter(name => name.endsWith('-thumb.webp')).length, 100);
for (const asset of Object.values(JSON.parse(portraits))) {
  assert.equal(asset.pose, 1);
  assert.equal(asset.coat, 'classic');
  assert.ok(fs.existsSync(path.join(root, 'dist', asset.full)), asset.full);
  assert.ok(fs.existsSync(path.join(root, 'dist', asset.thumb)), asset.thumb);
}
// Every breed resolves its encyclopedia/clear/quiz photo, including a non-representative pose.
assert.equal(run('breeds.every((_, dog) => { const s = stages.find(s => !s.challenge && s.dog === dog && s.pose === 2); return s && portraitFor(s) === dogPortrait(dog); })'), true);
assert.equal(run('portraitFor(stages.find(s => s.challenge))'), null);

// --- Quiz uses the real photo -------------------------------------------------
const game = read('dist/game.js');
assert.match(game, /portraitImage\(acquired,'full'/);
assert.match(game, /classList\.add\('quiz-photo'\)/);
assert.match(game, /tr\('写真の犬の名前は？','Which breed is in the photo\?'\)/);
assert.match(game, /tr\('この写真の毛色は？','What coat is shown in the photo\?'\)/);
assert.doesNotMatch(game, /シルエットの犬は/);
assert.doesNotMatch(game, /art\(illustration,acquired/);
assert.equal(run(`(() => { const a = translations['Which breed is in the photo?'], b = translations['What coat is shown in the photo?']; return a.length === 10 && b.length === 10 && [...a, ...b].every(Boolean); })()`), true);

// --- Share on home and on the clear result ------------------------------------
const native = read('dist/native.js');
assert.match(native, /function shareText\(/);
assert.match(native, /navigator\.share\(\{title:appName/);
assert.match(native, /navigator\.clipboard\.writeText/);
assert.match(native, /function shareResult\(stage\)/);
assert.match(native, /tr\('パズル完成！','Puzzle complete!'\)/);
assert.match(read('dist/world.js'), /tr\('結果をシェア','Share result'\)/);
assert.match(read('dist/game.js'), /tile share-tile/);
assert.equal(run(`(() => { const a = translations['Share result']; return a.length === 10 && a.every(Boolean); })()`), true);
for (let lang = 0; lang < 12; lang++) {
  assert.equal(run(`translate(${lang},'シェア','Share').length > 0`), true);
}

// --- Expanded tray scrolls ----------------------------------------------------
const css = read('dist/style.css');
assert.match(css, /\.tray\.expanded\{[^}]*overflow-y:auto/);
assert.match(css, /\.tray\.expanded\{[^}]*overflow-x:hidden/);
assert.match(css, /\.tray\.expanded\{[^}]*webkit-overflow-scrolling:touch/);
assert.match(css, /\.tray\.expanded\{[^}]*touch-action:pan-y/);
assert.match(read('dist/world.js'), /scrollBy\(\{top:direction\*tray\.clientHeight\*\.8/);
assert.match(read('dist/world.js'), /tr\('ピース一覧を下へスクロール','Scroll piece list down'\)/);
assert.match(read('dist/world.js'), /toggle\.id='tray-expand'/);
assert.equal(run(`translations['Scroll piece list down'].length === 10 && translations['Scroll piece list up'].length === 10`), true);

// --- Collapsed tray swipes sideways (Build 10, No.021) ------------------------
assert.match(css, /\.tray:not\(\.expanded\)\{[^}]*overflow-x:auto/);
assert.match(css, /\.tray:not\(\.expanded\)\{[^}]*overflow-y:hidden/);
assert.match(css, /\.tray \.piece,\.tray\.expanded \.piece\{[^}]*touch-action:none/);
assert.match(game, /swipeCandidate=e\.pointerType==='touch'&&!game\.tray\.expanded&&tray\.scrollWidth>tray\.clientWidth/);
assert.match(game, /if\(Math\.hypot\(dx,dy\)<7\)return;/);
assert.match(game, /if\(Math\.abs\(dx\)>Math\.abs\(dy\)\*1\.2\)\{d\.scrolling=true;suppressTouchClick=true;\}/);
assert.match(game, /if\(d\.scrolling\)\{tray\.scrollLeft=d\.scrollStart-\(e\.clientX-d\.start\[0\]\);return;\}/);
assert.match(game, /if\(d\.swipeCandidate&&!d\.active\)\{selectPiece\(i\);cancelDrag\(\);return;\}/);
assert.match(game, /d\.swipeCandidate=false;selectPiece\(i\);tile\.classList\.add\('held'\)/);

// --- Pro boundary (free 50 / Pro 312 active boards) ---------------------------
assert.equal(run('freeBreedIds.size'), 19);
assert.equal(run('breeds.filter(b => b.proOnly).length'), 81);
assert.equal(run('breeds.every((b, i) => Boolean(b.proOnly) === (i >= 19))'), true);
assert.equal(run('window.STAGES.length'), 574);
assert.equal(run('catalogStages.length'), 508);
assert.equal(run('challenges.length'), 16);
assert.equal(run('stages.filter(archivedStage).length'), 50);
assert.equal(run('catalogStages.filter(s => !requiresPro(s)).length'), 46);
assert.equal(run('challenges.filter(s => !requiresPro(s)).length'), 4);
assert.equal(run('catalogStages.filter(requiresPro).length'), 462);
assert.equal(run('challenges.filter(requiresPro).length'), 12);
assert.equal(run('catalogStages.filter(s => !requiresPro(s) && !freeBreedIds.has(s.dog)).length'), 0);
assert.equal(run('catalogStages.filter(s => !requiresPro(s) && (difficulty(s) >= 2 || s.dogChallenge)).length'), 0);
assert.equal(run('catalogStages.filter(requiresPro).every(s => s.dog >= 19 || difficulty(s) >= 2)'), true);
assert.equal(run('challenges.filter(requiresPro).every(s => s.dogChallenge)'), true);
assert.equal(run('challenges.filter(s => !requiresPro(s)).every(s => !s.dogChallenge)'), true);
assert.equal(run('catalogStages.filter(s => s.dog < 19 && difficulty(s) >= 2).every(requiresPro)'), true);
assert.equal(run('catalogStages.filter(s => s.dog >= 19).every(requiresPro)'), true);
// The Pro screen's own arithmetic.
assert.equal(run(`(() => { const free = catalogStages.filter(s => !requiresPro(s)).length + challenges.filter(s => !requiresPro(s)).length; const total = catalogStages.length + challenges.length; return free === 50 && total === 524 && freeBreedIds.size === 19 && breeds.length === 100; })()`), true);

// --- PENTO tier rule (1.0.1): Beginner -> Intermediate free, Advanced + book PRO ------
assert.equal(run('beginnerStages.length'), 46, 'Beginner = the 19 free breeds at EASY / NORMAL');
assert.equal(run('intermediateStages.length'), 38, 'Intermediate = breeds 19-37 at EASY / NORMAL');
assert.equal(run('intermediateBreedIds.size'), 19);
assert.equal(run('beginnerStages.every(s => freeBreedIds.has(s.dog) && difficulty(s) <= 1)'), true);
assert.equal(run('intermediateStages.every(s => s.dog >= 19 && s.dog <= 37 && difficulty(s) <= 1)'), true);
// Locked by default: no free board appears before its tier is earned.
assert.equal(run('intermediateOpen()'), false);
assert.equal(run('intermediateStages.every(requiresPro)'), true);
assert.equal(run('catalogStages.filter(s => s.dog >= 38).every(requiresPro)'), true);
assert.equal(run('catalogStages.filter(s => s.dog < 19 && difficulty(s) >= 2).every(requiresPro)'), true);
assert.equal(run('catalogStages.filter(s => s.dog >= 19 && s.dog <= 37 && difficulty(s) >= 2).every(requiresPro)'), true);
assert.equal(run('challenges.filter(requiresPro).every(s => s.dogChallenge)'), true);
assert.equal(run('breedTag(0)'), '');
assert.equal(run('breedTag(19)'), '中級 · ');
assert.equal(run('breedTag(38)'), 'PRO · ');
// A partial Beginner clear changes nothing.
assert.equal(run(`(() => { beginnerStages.slice(1).forEach(s => save.clears[s.id] = true); return !intermediateOpen() && intermediateStages.every(requiresPro); })()`), true);
// Every Beginner board cleared opens Intermediate without a purchase; nothing else opens.
assert.equal(run('(() => { beginnerStages.forEach(s => save.clears[s.id] = true); return intermediateOpen(); })()'), true);
assert.equal(run('intermediateStages.every(s => !requiresPro(s) && accessibleStage(s))'), true);
assert.equal(run('breedTag(19)'), '');
assert.equal(run('catalogStages.filter(s => s.dog < 19 && difficulty(s) >= 2).every(requiresPro)'), true);
assert.equal(run('catalogStages.filter(s => s.dog >= 38).every(requiresPro)'), true);
assert.equal(run('catalogStages.filter(s => s.dog >= 19 && s.dog <= 37 && difficulty(s) >= 2).every(requiresPro)'), true);
assert.equal(run('challenges.every(s => !s.dogChallenge || requiresPro(s))'), true);
// An owned Intermediate board cannot be started without Pro only if it is Advanced;
// the Intermediate board itself starts with the saved Beginner progress and no entitlement.
assert.equal(run('proState.entitled'), false);
// --- 5 tiers (1.0.2): 100 breeds x EASY 4 / NORMAL 7 / HARD 10 / EXPERT 12 / MASTER 15 ------
assert.equal(run('catalogStages.filter(s => s.coat === "classic").length'), 500);
assert.equal(run('catalogStages.filter(s => s.difficulty === 3).length'), 100);
assert.equal(run('[...stages,...challenges].every(s => s.solution.length <= 15)'), true);
assert.equal(run('breeds.every((_, dog) => JSON.stringify(catalogStages.filter(s => s.dog === dog && s.coat === "classic").map(s => s.solution.length).sort((a,b)=>a-b)) === "[4,7,10,12,15]")'), true);
assert.equal(run('parkTier'), 3);
assert.equal(run('(() => { save.clears = {}; save.parkLegacy = []; const easy = catalogStages.find(s => s.dog === 2 && s.difficulty === 0); save.clears[easy.id] = true; const locked = unlocked(2); save.clears[catalogStages.find(s => s.dog === 2 && s.difficulty === 3).id] = true; return locked === false && unlocked(2) === true; })()'), true);
assert.equal(run(`translations['Park unlock'].length === 10 && translations['Clear EXPERT (12 pieces) to bring that dog into My Dog Park.'].length === 10`), true);

// --- Breed lists are paged, not one long scroll (Build 12) --------------------
assert.match(game, /breedFilters\(bar,/);
assert.match(game, /let page=typeof matchMedia==='function'&&matchMedia\('\(max-width:480px\)'\)\.matches\?12:24;/);
assert.match(game, /dataset\.pager='prev'/);
assert.match(game, /dataset\.pager='label'/);
assert.match(game, /dataset\.pager='next'/);
assert.doesNotMatch(game, /bookSearch\(grid\)/);
assert.match(css, /\.pager\{/);

// The Pro screen arithmetic now quotes three tiers: 19 + 19 + 62 breeds = 100.
assert.equal(run('freeBreedIds.size'), 19);
assert.equal(run('intermediateBreedIds.size'), 19);
assert.equal(run('breeds.filter((b, i) => i >= 38).length'), 62);
assert.equal(run('freeBreedIds.size + intermediateBreedIds.size + breeds.filter((b, i) => i >= 38).length'), 100);
console.log('PASS: PENTO DOGS contract — name, icon, 100 photos/200 WebP, photo quiz, home+result share (12 languages), collapsed tray sideways swipe, scrollable expanded tray, Beginner 46 / Intermediate 38 (free after every Beginner clear) / Pro 462 + 12 (524 active), archived 50.');
