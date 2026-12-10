"""PENTO DOGS Build 10 Chromium QA: collapsed tray sideways swipe vs. exact drag.

Serves dist/ over http://127.0.0.1. Touch gestures are sent through CDP so the
real pointer handlers in game.js see pointerType=touch, as on a phone.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os, sys, subprocess, socket, time

D = Path(__file__).resolve().parent.parent / 'dist'
OUT = Path.cwd() / 'qa-screenshots'; OUT.mkdir(exist_ok=True)
PORT = int(os.environ.get('CHROMIUM_TEST_PORT', '8773'))
server = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1', '--directory', str(D)],
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    for _ in range(50):
        try:
            with socket.create_connection(('127.0.0.1', PORT), timeout=0.2):
                break
        except OSError:
            time.sleep(0.1)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH', '/usr/bin/chromium'),
                              args=['--no-sandbox', '--disable-dev-shm-usage'])
        c = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True,
                          has_touch=True, locale='ja-JP', service_workers='block')
        page = c.new_page(); page.set_default_timeout(15000)
        errs = []; page.on('pageerror', lambda e: errs.append(str(e)))
        page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='load', timeout=60000)
        page.locator('.opening-skip').click()
        assert page.title() == 'PENTO DOGS'
        cdp = c.new_cdp_session(page)

        def send(kind, x=None, y=None):
            cdp.send('Input.dispatchTouchEvent', {'type': kind, 'touchPoints': [] if x is None else
                                                [{'x': x, 'y': y, 'id': 1, 'radiusX': 2, 'radiusY': 2}]})

        def slide(start, end, steps=8):
            send('touchStart', *start)
            for step in range(1, steps + 1):
                send('touchMove', start[0] + (end[0] - start[0]) * step / steps,
                     start[1] + (end[1] - start[1]) * step / steps)
            send('touchEnd')

        # A 20-piece stage overflows the collapsed strip even on a wide phone.
        page.evaluate("proState.entitled=true;start(catalogStages.find(s=>s.solution.length===15&&!s.challenge))")
        tray = page.locator('#tray'); tray.scroll_into_view_if_needed()
        assert page.evaluate("$('tray').scrollWidth>$('tray').clientWidth")
        assert page.evaluate("getComputedStyle($('tray')).overflowX") == 'auto'
        assert page.evaluate("getComputedStyle($('tray')).overflowY") == 'hidden'
        assert page.evaluate("$('tray').scrollLeft===0&&!$('tray').classList.contains('expanded')")

        def tile_point(index=None, fraction=.5):
            box = page.evaluate("""(index) => {
              const t = $('tray'), tiles = [...t.children];
              const el = index === null ? tiles.find(c => { const q = c.getBoundingClientRect(), r = t.getBoundingClientRect();
                                                             return q.left >= r.left && q.right <= r.right; }) : tiles[index];
              const q = el.getBoundingClientRect(); return [q.x + q.width / 2, q.y + q.height / 2, Number(el.dataset.piece)];
            }""", index)
            return (box[0], box[1]), box[2]

        # 1) A vertical touch move started on a tile still drags the piece.
        page.evaluate('selectPiece(0)')
        point, piece_index = tile_point()
        before = page.evaluate("$('tray').scrollLeft")
        send('touchStart', *point)
        for step in range(1, 7):
            send('touchMove', point[0] + 2 * step, point[1] - 7 * step)
        page.wait_for_timeout(60)
        assert page.evaluate("Boolean(game.drag?.active)&&!game.drag.scrolling"), page.evaluate('JSON.stringify(game.drag)')
        assert page.evaluate("Boolean(game.drag?.ghost)")
        send('touchEnd'); page.wait_for_timeout(120)
        assert page.evaluate("$('tray').scrollLeft") == before
        assert page.evaluate('game.pieces.every(p=>!p.at)')
        print('PASS collapsed tray: a vertical move on a tile keeps the exact drag (held/ghost, no scroll, nothing placed)', flush=True)

        # 2) A sideways swipe over a tile scrolls the strip and selects nothing new.
        page.evaluate('selectPiece(0)')
        point, piece_index = tile_point(fraction=.5)
        slide(point, (point[0] - 190, point[1]))
        page.wait_for_timeout(120)
        assert page.evaluate("$('tray').scrollLeft") > 150, page.evaluate("$('tray').scrollLeft")
        assert page.evaluate('game.selected') == 0
        assert page.evaluate('!game.drag&&!game.hover')
        assert page.evaluate('game.pieces.every(p=>!p.at)')
        assert page.locator('.ghost').count() == 0
        page.screenshot(path=str(OUT / 'tray-swipe-left.png'))
        print('PASS collapsed tray: a sideways swipe over a tile scrolls instead of selecting, dragging or placing', flush=True)

        # 3) Repeated swipes reach the last tile, which a tap still selects.
        for _ in range(40):
            if page.evaluate("$('tray').scrollLeft>=$('tray').scrollWidth-$('tray').clientWidth-1"):
                break
            point, _ = tile_point()
            slide(point, (point[0] - 210, point[1]))
        assert page.evaluate("$('tray').scrollLeft>=$('tray').scrollWidth-$('tray').clientWidth-2")
        assert page.evaluate('game.pieces.every(p=>!p.at)')
        last = page.locator('#tray .piece').last
        last.tap(); page.wait_for_timeout(120)
        assert page.evaluate("game.selected===Number($('tray').lastElementChild.dataset.piece)")
        assert page.evaluate('game.pieces.every(p=>!p.at)')
        print('PASS collapsed tray: swipes reach the last tile and a tap selects it', flush=True)

        # 4) The opposite swipe goes back, again without changing the selection.
        selected = page.evaluate('game.selected'); before = page.evaluate("$('tray').scrollLeft")
        point, _ = tile_point()
        slide(point, (point[0] + 160, point[1]))
        page.wait_for_timeout(120)
        assert page.evaluate("$('tray').scrollLeft") < before - 120
        assert page.evaluate('game.selected') == selected
        print('PASS collapsed tray: the reverse swipe scrolls back and keeps the selection', flush=True)

        # 5) A tiny wobble below the 7 px threshold is still a tap, not a scroll.
        point, piece_index = tile_point()
        before = page.evaluate("$('tray').scrollLeft")
        send('touchStart', *point); send('touchMove', point[0] - 4, point[1] + 1); send('touchEnd')
        page.wait_for_timeout(120)
        assert page.evaluate("$('tray').scrollLeft") == before
        assert page.evaluate('game.selected') == piece_index
        print('PASS collapsed tray: movement under 7 px stays a tap and selects that tile', flush=True)

        # 6) Expanding keeps the vertical scroller and never scrolls sideways.
        page.locator('#tray-expand').tap(); page.wait_for_timeout(150)
        assert page.evaluate("getComputedStyle($('tray')).overflowX") == 'hidden'
        assert page.evaluate("getComputedStyle($('tray')).overflowY") == 'auto'
        assert page.evaluate("$('tray').scrollLeft===0")
        page.get_by_label('ピース一覧を下へスクロール').tap(); page.wait_for_timeout(700)
        assert page.evaluate("$('tray').scrollTop") > 0, page.evaluate("[$('tray').scrollTop,$('tray').scrollHeight,$('tray').clientHeight]")
        page.evaluate("$('tray').scrollTop=0")
        tray.scroll_into_view_if_needed()
        box = tray.bounding_box()
        gutter = (box['x'] + box['width'] - 20, box['y'] + box['height'] - 26)
        assert 0 < gutter[1] < 844, (box, gutter)
        send('touchStart', *gutter)
        for step in range(1, 8):
            send('touchMove', gutter[0], gutter[1] - step * 16)
        send('touchEnd'); page.wait_for_timeout(300)
        assert page.evaluate("$('tray').scrollTop") > 0
        assert page.evaluate("$('tray').scrollLeft===0")
        assert page.evaluate('!game.drag')
        page.screenshot(path=str(OUT / 'tray-expanded-gutter.png'))
        print('PASS expanded tray: still scrolls down from the gutter and ▲/▼, with no sideways offset', flush=True)

        assert not errs, errs
        b.close()
finally:
    server.terminate()
    server.wait(timeout=5)
