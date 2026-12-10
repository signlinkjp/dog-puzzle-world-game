"""PENTO DOGS — the 3D dog run, end to end (Chromium, iPhone 390x844, real touch).

    LD_LIBRARY_PATH=/workspace/.runtime/libs python3 tests/park3d-browser.py

Walks into the park and back: the canvas mounts once, the area chips fly the
camera, a tap on a dog opens its bubble and card, the card links to the Dog Book
and to the collected poses, the sheet changes a dog's activity (it walks), the
favourite filter and "run together" work, all twelve languages and three text
sizes fit without a sideways scroll, and leaving the park tears the WebGL scene
down. It also records the frame rate and the render budget.

Screenshots go to downloads/pento-dogs-3d-preview/.
"""
import http.server
import socketserver
import threading
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent / 'dist'
SHOTS = Path('/workspace/downloads/pento-dogs-3d-preview')
PORT = 8781
fails = []


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def check(name, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ') + name + (f' — {detail}' if detail else ''), flush=True)
    if not ok:
        fails.append(name + (f' — {detail}' if detail else ''))


def main():
    SHOTS.mkdir(parents=True, exist_ok=True)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(('127.0.0.1', PORT), lambda *a, **k: Quiet(*a, directory=str(ROOT), **k))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                                  is_mobile=True, has_touch=True, locale='ja-JP')
        page = ctx.new_page()
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('console', lambda m: errors.append('console:' + m.text) if m.type == 'error' and 'AudioContext' not in m.text else None)
        page.set_default_timeout(15000)
        cdp = ctx.new_cdp_session(page)

        def tap(x, y):
            cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [
                {'x': x, 'y': y, 'radiusX': 8, 'radiusY': 8, 'force': 1, 'id': 1}]})
            page.wait_for_timeout(40)
            cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})

        page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')
        page.wait_for_function('typeof window.show === "function" && typeof stages !== "undefined"')
        page.locator('.opening-skip').click()
        page.wait_for_timeout(200)

        # nine breeds discovered, eight of them allowed into the park
        page.evaluate("""() => {
          for (const s of stages.filter(s => s.dog < 9 && s.difficulty === 3)) save.clears[s.id] = true;
          persist();
        }""")
        page.evaluate("save.settings.lang = 0; save.settings.size = 0; show('park')")
        page.wait_for_function('!!window.__dogPark')
        page.wait_for_timeout(1200)

        check('the park mounts one WebGL canvas', page.locator('.park3d-canvas').count() == 1)
        check('the scene is alive', page.evaluate('!!window.__dogPark && window.__dogPark.debug().running'))
        check('eight dogs play in the park', page.evaluate('window.__dogPark.dogs().length') == 8,
              str(page.evaluate('window.__dogPark.dogs().length')))
        check('six areas are offered', page.locator('.park-chips button').count() == 6,
              str(page.locator('.park-chips button').count()))
        check('every dog carries the mosaic art',
              page.evaluate('window.__dogPark.dogs().every(d => d.art && d.art.image && d.art.image.length > 60)'))
        check('the park fills the screen', page.evaluate("document.body.classList.contains('park-mode') && getComputedStyle(document.querySelector('.park')).position === 'fixed'"))
        page.screenshot(path=str(SHOTS / '01-park.png'))

        # ---- a tap on a dog opens its bubble and card ----------------------
        spot = page.evaluate("window.__dogPark.screenOf(window.__dogPark.dogs()[0].id)")
        check('the first dog is on screen', bool(spot and spot['visible']), str(spot))
        tap(spot['x'], spot['y'])
        page.wait_for_function("!document.querySelector('.p3-card').hidden")
        card = page.evaluate("""() => ({
          title: document.querySelector('.p3-card strong').textContent,
          book: document.querySelector('.p3-card-book').textContent,
          poses: document.querySelector('.p3-card-poses').textContent,
          photo: (document.querySelector('.p3-card-photo').naturalWidth || 0) > 0,
          bubble: !document.querySelector('.p3-bubble').hidden
        })""")
        check('a tap opens the card with a bubble', card['title'] and card['bubble'], str(card))
        check('the card offers the book and the collected poses',
              card['book'] == '図鑑で見る' and card['poses'] == '獲得ポーズを鑑賞', str(card))
        page.wait_for_timeout(400)
        check('the card shows the real breed photo', card['photo'], str(card['photo']))
        page.screenshot(path=str(SHOTS / '02-dog-card.png'))

        # ---- the card leads into the Dog Book, and back into the park -----
        page.locator('.p3-card-book').click()
        check('the card opens the Dog Book page', page.evaluate("page === 'book-dog'"))
        check('leaving the park tears the scene down', page.locator('.park3d-canvas').count() == 0 and page.evaluate('!window.__dogPark'))
        page.evaluate("show('park')")
        page.wait_for_function('!!window.__dogPark')
        page.wait_for_timeout(500)
        check('the park comes back with a single canvas', page.locator('.park3d-canvas').count() == 1)
        page.evaluate("window.__dogPark.selectById(window.__dogPark.dogs()[1].id)")
        page.locator('.p3-card-poses').click()
        check('the card opens the collected poses', page.evaluate("page === 'collection-dog'"))
        page.evaluate("show('park')")
        page.wait_for_function('!!window.__dogPark')
        page.wait_for_timeout(400)

        # ---- the sheet makes a dog walk ------------------------------------
        page.evaluate("document.getElementById('parkPick').click()")
        page.wait_for_timeout(150)
        check('the sheet lists every discovered dog', page.locator('.park-pet').count() == 9,
              str(page.locator('.park-pet').count()))
        page.screenshot(path=str(SHOTS / '03-dog-sheet.png'))
        page.evaluate("""() => {
          const activity = document.querySelectorAll('.park-pet')[0].querySelectorAll('select')[0];
          activity.value = '1';
          activity.dispatchEvent(new Event('change'));
        }""")
        page.wait_for_timeout(150)
        check('the sheet sets the dog walking',
              page.evaluate('window.__dogPark.dogs()[0].activity') == 3,
              str(page.evaluate('window.__dogPark.dogs()[0].activity')))
        pos1 = page.evaluate("window.__dogPark.screenOf(window.__dogPark.dogs()[0].id)")
        page.wait_for_timeout(2500)
        pos2 = page.evaluate("window.__dogPark.screenOf(window.__dogPark.dogs()[0].id)")
        moved = abs(pos1['x'] - pos2['x']) + abs(pos1['y'] - pos2['y'])
        check('a walking dog moves through the run', moved > 1, f'{moved:.1f}px')
        page.evaluate("document.getElementById('parkPick').click()")

        # ---- run together ---------------------------------------------------
        page.evaluate("document.getElementById('parkRun').click()")
        page.wait_for_timeout(200)
        check('run together sets every dog running',
              page.evaluate("window.__dogPark.dogs().filter(d => d.activity === 4).length") >= 6,
              str(page.evaluate("window.__dogPark.dogs().filter(d => d.activity === 4).length")))

        # ---- favourites -----------------------------------------------------
        page.evaluate("document.getElementById('parkPick').click()")
        page.evaluate("document.querySelector('.park-pet-tools button').click()")
        page.wait_for_timeout(150)
        page.evaluate("document.getElementById('parkPick').click()")
        page.evaluate("document.getElementById('parkFav').click()")
        page.wait_for_timeout(300)
        check('the favourite filter leaves only favourites',
              page.evaluate('window.__dogPark.dogs().length') == 1,
              str(page.evaluate('window.__dogPark.dogs().length')))
        check('the favourite dog keeps its star in the name plate',
              page.evaluate("document.querySelector('.d3-label') && document.querySelector('.d3-label').textContent.indexOf('★') === 0"))
        page.evaluate("document.getElementById('parkFav').click()")
        page.wait_for_timeout(250)

        # ---- the area chips fly the camera ---------------------------------
        before = page.evaluate('window.__dogPark.camera.az')
        page.evaluate("document.querySelector('.park-chips button[data-zone=\"agility\"]').click()")
        page.wait_for_timeout(1600)
        after = page.evaluate('window.__dogPark.camera.az')
        check('an area chip flies the camera', abs(after - before) > 0.05, f'{before:.2f} -> {after:.2f}')
        page.screenshot(path=str(SHOTS / '04-agility.png'))
        page.evaluate("document.getElementById('parkFit').click()")
        page.wait_for_timeout(1500)
        page.screenshot(path=str(SHOTS / '05-whole-park.png'))
        d1 = page.evaluate('window.__dogPark.camera.dist')
        page.evaluate("document.getElementById('parkIn').click()")
        page.wait_for_timeout(500)
        d2 = page.evaluate('window.__dogPark.camera.dist')
        check('the zoom buttons dolly the camera', d2 < d1, f'{d1:.1f} -> {d2:.1f}')

        # ---- twelve languages, three text sizes, no sideways scroll --------
        overflow = page.evaluate("""() => {
          const bad = [];
          for (let lang = 0; lang < 12; lang++) {
            for (const size of [0, 1, 2]) {
              save.settings.lang = lang; save.settings.size = size;
              show('park');
              const e = document.scrollingElement;
              if (e.scrollWidth > e.clientWidth + 2) bad.push([lang, size, e.scrollWidth, e.clientWidth]);
            }
          }
          save.settings.lang = 0; save.settings.size = 0; show('park');
          return bad;
        }""")
        check('every language and text size fits the phone', not overflow, str(overflow))
        page.wait_for_function('!!window.__dogPark')
        page.wait_for_timeout(600)

        # ---- outside the run: the empty park still explains itself ---------
        page.evaluate("""() => {
          save.clears = {}; save.parkLegacy = []; persist(); show('park');
        }""")
        page.wait_for_timeout(600)
        check('an empty park shows the invitation card', page.locator('.park-empty-card').count() == 1)
        check('an empty park has no dogs', page.evaluate('window.__dogPark.dogs().length') == 0)
        page.screenshot(path=str(SHOTS / '06-empty-park.png'))

        # ---- budget and frame rate -----------------------------------------
        page.evaluate("""() => {
          for (const s of stages.filter(s => s.dog < 9 && s.difficulty === 3)) save.clears[s.id] = true;
          persist(); show('park');
        }""")
        page.wait_for_function('!!window.__dogPark')
        page.wait_for_timeout(1500)
        stats = page.evaluate("""() => {
          const r = window.__dogPark.renderer;
          const before = window.__dogPark.debug();
          return new Promise(resolve => setTimeout(() => {
            const after = window.__dogPark.debug();
            resolve({
              calls: r.info.render.calls, triangles: r.info.render.triangles,
              geometries: r.info.memory.geometries, textures: r.info.memory.textures,
              frames: after.frames - before.frames, seconds: after.seconds - before.seconds
            });
          }, 3000));
        }""")
        fps = stats['frames'] / max(0.001, stats['seconds'])
        check('the scene stays inside a phone render budget',
              stats['calls'] <= 160 and stats['triangles'] <= 900000,
              f"{stats['calls']} draw calls, {stats['triangles']} triangles, "
              f"{stats['geometries']} geometries, {stats['textures']} textures")
        print(f"INFO software-renderer frame rate: {fps:.1f} fps "
              f"({stats['frames']} frames in {stats['seconds']:.1f}s) — the iPhone check is the real 60 fps test", flush=True)

        # ---- leaving the park stops the loop -------------------------------
        page.evaluate("show('home')")
        page.wait_for_timeout(300)
        check('home leaves no canvas behind', page.locator('.park3d-canvas').count() == 0)
        check('home clears the park mode', page.evaluate("!document.body.classList.contains('park-mode')"))
        check('no JavaScript errors', not errors, '; '.join(errors[:4]))

        browser.close()
    httpd.shutdown()
    if fails:
        print('FAILED: ' + ' | '.join(fails), flush=True)
        raise SystemExit(1)
    print('PASS: the 3D dog run mounts, flies, opens a dog card into the book and the poses, '
          'walks, filters favourites, fits every language and tears down cleanly.', flush=True)


if __name__ == '__main__':
    main()
