"""PENTO DOGS 1.0.2（Build 14）: 5段階（4/7/10/12/15ピース）とパーク解放のChromium QA。

390×844 の実画面で、EASY→MASTER の5段階を順にクリアし、12ピースの EXPERT で
その犬がわんこパークに来ることを確認する。3Dパークが立ち上がることも見る。
"""
import base64, json, os, re
from pathlib import Path
from playwright.sync_api import sync_playwright

D = Path(__file__).resolve().parent.parent / 'dist'
html = (D / 'index.html').read_text()
html = re.sub(r'<link[^>]+rel="(?:manifest|icon)"[^>]*>', '', html)
html = re.sub(r'<link rel="stylesheet" href="[^"]+">', lambda m: '<style>' + (D / 'style.css').read_text() + '</style>', html)
html = re.sub(r'<script defer src="([^"?]+)(?:\?[^" ]+)?"></script>', lambda m: '<script>' + (D / m[1]).read_text().replace('</script', '<\\/script') + '</script>', html)
head, body = html.split('</head>', 1)
scripts = re.findall(r'<script>.*?</script>', head, re.S)
head = re.sub(r'<script>.*?</script>', '', head, flags=re.S)
def fixture(seed=None):
    adapter = ('<script>const mem=' + json.dumps(seed or {}) + ';Object.defineProperty(window,"localStorage",{value:{getItem:k=>mem[k]??null,'
               'setItem:(k,v)=>mem[k]=String(v)}});</script>')
    return head + '</head>' + body.replace('</body>', adapter + ''.join(scripts) + '</body>')
page_html = fixture()

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH', '/usr/bin/chromium'),
                          args=['--no-sandbox', '--disable-dev-shm-usage'])
    c = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True,
                      locale='ja-JP', service_workers='block')
    page = c.new_page()
    page.set_default_timeout(8000)
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)))
    page.set_content(page_html, wait_until='domcontentloaded')
    page.locator('.opening-skip').click()

    # 1) どの犬種でも5段階（4/7/10/12/15）が並ぶ
    page.evaluate("save.settings.lang=0;save.settings.size=0;show('play-dog',19)")
    rows = page.evaluate("Array.from(document.querySelectorAll('main button')).map(b=>b.textContent).filter(t=>/EASY|NORMAL|HARD|EXPERT|MASTER/.test(t))")
    assert len(rows) == 5, rows
    counts = page.evaluate("catalogStages.filter(s=>s.dog===19&&s.coat==='classic').map(s=>s.solution.length).sort((a,b)=>a-b)")
    assert counts == [4, 7, 10, 12, 15], counts
    assert page.evaluate("catalogStages.filter(s=>s.dog===19&&s.coat==='classic').every(s=>s.pose<5)")

    # 2) 5段階を順にクリア（EXPERT=12ピースでパーク解放）
    result = page.evaluate("""() => {
      proState.entitled = true;
      const out = [];
      const dog = 19;
      for (const s of catalogStages.filter(s => s.dog === dog && s.coat === 'classic').sort((a,b)=>a.difficulty-b.difficulty)) {
        const before = unlocked(dog);
        start(s);
        if (game.stage.id !== s.id) throw new Error('did not start ' + s.id);
        for (let i = 0; i < s.solution.length; i++) {
          const pts = s.solution[i][1];
          applyOrientation(s, game.pieces[i], i, 0);
          if (!place(i, [Math.min(...pts.map(p=>p[0])), Math.min(...pts.map(p=>p[1]))])) throw new Error('placement rejected ' + s.id + ' #' + i);
        }
        if (!game.completed || !save.clears[s.id]) throw new Error('no clear ' + s.id);
        const after = unlocked(dog);
        out.push([s.difficulty, s.solution.length, before, after]);
        const dialog = document.querySelector('#celebrate[open]');
        if (dialog) dialog.close();
      }
      return out;
    }""")
    assert [r[1] for r in result] == [4, 7, 10, 12, 15], result
    assert all(r[2] is False for r in result[:3]), result
    assert result[3][3] is True, result
    assert result[4][3] is True, result

    # 3) 12ピースクリアでパークに犬が来る（3Dパークが立ち上がる）
    page.evaluate("save.settings.lang=0;save.settings.motion=false;show('park')")
    page.wait_for_function('!!window.__dogPark', timeout=15000)
    page.wait_for_timeout(800)
    assert page.evaluate('window.__dogPark.dogs().length') >= 1
    assert page.evaluate('!!window.__dogPark.debug().running')
    assert page.locator('.park3d-canvas').count() == 1
    page.screenshot(path='/workspace/scratch/pento-dogs/park-expert.png')

    # 4) 旧セーブ（1.0.1でEASYだけクリア）でも犬が残る
    old_save = {'dog-puzzle-world-v1': json.dumps({'clears': {'5-0': True}, 'boards': {}, 'settings': {'lang': 0, 'size': 0}})}
    ctx2 = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ja-JP', service_workers='block')
    page2 = ctx2.new_page(); page2.set_default_timeout(8000); errs2 = []
    page2.on('pageerror', lambda e: errs2.append(str(e)))
    page2.set_content(fixture(old_save), wait_until='domcontentloaded')
    if page2.locator('.opening-skip').count():
        page2.locator('.opening-skip').click()
    assert page2.evaluate('unlocked(5)') is True
    assert page2.evaluate('unlocked(6)') is False
    assert page2.evaluate('save.parkLegacy.includes(5)') is True
    assert not errs2, errs2
    ctx2.close()

    # 5) どの画面も横スクロールせず、JSエラー0
    screens = ['home', 'play', 'book', 'collection', 'park', 'pent', 'quiz', 'settings', 'pro', 'map', 'badges', 'daily']
    bad = page.evaluate("""(list) => {
      const out = [];
      for (const name of list) {
        try {
          show(name);
          if (document.documentElement.scrollWidth > document.documentElement.clientWidth + 2) out.push(name);
        } catch (e) { out.push(name + ': ' + e.message); }
      }
      return out;
    }""", screens)
    assert not bad, bad
    assert not errs, errs
    print('PASS: 5 tiers 4/7/10/12/15 playable and solvable in Chromium; EXPERT (12) unlocks the park dog; 3D park mounts; 1.0.1 save keeps its dogs; every screen fits 390x844; no JS errors', flush=True)
    b.close()
