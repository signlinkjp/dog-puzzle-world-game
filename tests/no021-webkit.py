"""PENTO DOGS No.021 / Build 10 WebKit QA: both piece-tray scrollers in the iOS engine.

Serves dist/ over http://127.0.0.1 so WebKit loads the shipped files, not an inline copy.
WEBKIT_PATH may point at a MiniBrowser wrapper on hosts that provide the WebKit libraries.
Each check uses a fresh browser so a memory-tight headless WebKit cannot accumulate pages.

Clicks go through the DOM: this headless WPE build crashes inside Playwright's own
scroll-into-view click, which says nothing about the game, so the engine checks below
stay on real wheel events, real overflow geometry and real pointer events.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os, sys, subprocess, socket, time

D = Path(__file__).resolve().parent.parent / 'dist'
OUT = Path.cwd() / 'qa-screenshots'; OUT.mkdir(exist_ok=True)
PORT = int(os.environ.get('WEBKIT_PORT', '8765'))
URL = f'http://127.0.0.1:{PORT}/index.html'
server = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1', '--directory', str(D)],
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def dom_click(page, selector):
    page.evaluate("sel => { const el = document.querySelector(sel); if (!el) throw Error('missing ' + sel); el.click(); }", selector)


def open_game(p, mobile=True):
    browser = p.webkit.launch(executable_path=os.environ.get('WEBKIT_PATH') or None)
    context = browser.new_context(viewport={'width': 390, 'height': 844}, is_mobile=mobile,
                                  has_touch=mobile, locale='ja-JP', service_workers='block')
    page = context.new_page(); page.set_default_timeout(15000)
    page.goto(URL, wait_until='load', timeout=60000)
    page.locator('.opening-skip').click()
    page.evaluate("save.settings.motion=true")
    return browser, page


try:
    for _ in range(50):
        try:
            with socket.create_connection(('127.0.0.1', PORT), timeout=0.2):
                break
        except OSError:
            time.sleep(0.1)
    with sync_playwright() as p:
        # 1) Mobile WebKit: the expanded tray is a real vertical scroller.
        browser, page = open_game(p)
        page.evaluate("proState.entitled=true;start(catalogStages.find(s=>s.solution.length===20))")
        dom_click(page, '#tray-expand')
        assert page.evaluate("getComputedStyle($('tray')).overflowY") == 'auto'
        # Legacy iOS honours the declared property; newer WebKit drops it from computed style.
        assert '-webkit-overflow-scrolling:touch' in (D / 'style.css').read_text()
        assert page.evaluate("getComputedStyle($('tray')).touchAction") == 'pan-y'
        assert page.evaluate("getComputedStyle($('tray')).maxHeight") not in ('none', ''), page.evaluate("getComputedStyle($('tray')).maxHeight")
        assert page.evaluate("$('tray').scrollHeight>$('tray').clientHeight"), page.evaluate("[$('tray').scrollHeight,$('tray').clientHeight,$('tray').children.length]")
        assert page.evaluate("[...$('tray').children].every(c=>getComputedStyle(c).touchAction==='none')")
        dom_click(page, '[aria-label="ピース一覧を下へスクロール"]'); page.wait_for_timeout(800)
        assert page.evaluate("$('tray').scrollTop") > 0, page.evaluate("$('tray').scrollTop")
        top = page.evaluate("$('tray').scrollTop")
        dom_click(page, '[aria-label="ピース一覧を上へスクロール"]'); page.wait_for_timeout(800)
        assert page.evaluate("$('tray').scrollTop") < top
        browser.close()

        # 2) Fresh mobile WebKit: quiz photo and the result-share fallback.
        browser, page = open_game(p)
        page.evaluate("save.clears[stageFor(0,0).id]=true;persist();quizTier='beginner';quizIndex=0;show('quiz')")
        page.wait_for_function("document.querySelector('.quiz-photo')?.naturalWidth>0")
        assert page.evaluate("document.querySelector('.quiz-photo').alt==='犬の写真'")
        page.evaluate("show('home');Object.defineProperty(navigator,'share',{value:undefined,configurable:true});shareResult(stageFor(0,0))")
        assert page.locator('.share-dialog textarea').input_value().startswith('PENTO DOGS')
        page.evaluate("document.querySelectorAll('.share-dialog button')[document.querySelectorAll('.share-dialog button').length-1].click()")
        browser.close()

        # 3) Fresh desktop WebKit: a wheel scrolls the collapsed strip sideways.
        def wheel_check(horizontal):
            # This improvised headless WPE build occasionally kills the page on a wheel
            # event; a fresh browser tells an engine failure apart from that flakiness.
            for attempt in range(3):
                browser, page = open_game(p, mobile=False)
                try:
                    page.evaluate("proState.entitled=true;start(catalogStages.find(s=>s.solution.length===20))")
                    if not horizontal:
                        dom_click(page, '#tray-expand')
                    box = page.locator('#tray').bounding_box()
                    page.mouse.move(box['x'] + box['width'] / 2 if horizontal else box['x'] + box['width'] - 16,
                                    box['y'] + box['height'] / 2)
                    page.mouse.wheel(180 if horizontal else 0, 0 if horizontal else 260)
                    page.wait_for_timeout(400)
                    if horizontal:
                        assert page.evaluate("$('tray').scrollLeft") > 60, page.evaluate("$('tray').scrollLeft")
                        assert page.evaluate("$('tray').scrollTop===0")
                    else:
                        assert page.evaluate("$('tray').scrollTop") > 0, page.evaluate("$('tray').scrollTop")
                    return
                except Exception:
                    if attempt == 2: raise
                finally:
                    try: browser.close()
                    except Exception: pass

        wheel_check(True)
        # 4) Fresh desktop WebKit: a wheel over the expanded tray scrolls it up/down.
        wheel_check(False)

        # 5) Fresh mobile WebKit: a sideways touch swipe on a tile scrolls the collapsed
        #    strip without selecting, dragging or placing, while a vertical move drags.
        browser, page = open_game(p)
        page.evaluate("proState.entitled=true;start(catalogStages.find(s=>s.solution.length===20))")
        assert page.evaluate("getComputedStyle($('tray')).overflowX") == 'auto'
        assert page.evaluate("getComputedStyle($('tray')).overflowY") == 'hidden'
        assert page.evaluate("getComputedStyle($('tray')).touchAction") == 'pan-x'
        assert page.evaluate("[...$('tray').children].every(c=>getComputedStyle(c).touchAction==='none')")
        assert page.evaluate("$('tray').scrollWidth>$('tray').clientWidth")
        # Touches arrive as pointer events; setPointerCapture cannot take a synthetic id, so stub it.
        page.evaluate("Element.prototype.setPointerCapture=function(){};Element.prototype.releasePointerCapture=function(){};selectPiece(0)")
        swipe = page.evaluate("""() => {
          const t = $('tray'), el = [...t.children].find(c => { const q = c.getBoundingClientRect(), r = t.getBoundingClientRect();
                                                             return q.left >= r.left && q.right <= r.right; });
          const r = el.getBoundingClientRect(), x = r.x + r.width / 2, y = r.y + r.height / 2;
          const fire = (type, cx, cy) => el.dispatchEvent(new PointerEvent(type, { bubbles: true, cancelable: true, pointerId: 9,
                          pointerType: 'touch', isPrimary: true, button: 0, buttons: 1, clientX: cx, clientY: cy }));
          fire('pointerdown', x, y);
          for (let step = 1; step <= 8; step++) fire('pointermove', x - step * 22, y);
          fire('pointerup', x - 176, y);
          return { left: t.scrollLeft, selected: game.selected, drag: Boolean(game.drag), placed: game.pieces.some(p => p.at) };
        }""")
        assert swipe['left'] > 120, swipe
        assert swipe['selected'] == 0 and not swipe['drag'] and not swipe['placed'], swipe
        vertical = page.evaluate("""() => {
          const t = $('tray'), el = [...t.children].find(c => { const q = c.getBoundingClientRect(), r = t.getBoundingClientRect();
                                                             return q.left >= r.left && q.right <= r.right; });
          const r = el.getBoundingClientRect(), x = r.x + r.width / 2, y = r.y + r.height / 2;
          const fire = (type, cx, cy) => el.dispatchEvent(new PointerEvent(type, { bubbles: true, cancelable: true, pointerId: 10,
                          pointerType: 'touch', isPrimary: true, button: 0, buttons: 1, clientX: cx, clientY: cy }));
          const left = t.scrollLeft;
          fire('pointerdown', x, y);
          for (let step = 1; step <= 6; step++) fire('pointermove', x + step * 2, y - step * 7);
          const dragging = Boolean(game.drag && game.drag.active) && !game.drag.scrolling;
          fire('pointerup', x + 12, y - 42);
          return { dragging, left, sameLeft: t.scrollLeft === left, placed: game.pieces.some(p => p.at) };
        }""")
        assert vertical['dragging'] and vertical['sameLeft'] and not vertical['placed'], vertical
        page.screenshot(path=str(OUT / 'no021-webkit-collapsed.png'))
        browser.close()
        print('PASS WebKit: expanded tray is a real vertical scroller (-webkit-overflow-scrolling touch, pan-y, max-height), ▲/▼ and a wheel scroll it, quiz photo decodes, result share falls back to the copy sheet, the collapsed strip is a horizontal scroller that a tile swipe scrolls without selecting or placing, and a vertical move still drags', flush=True)
finally:
    server.terminate()
    server.wait(timeout=5)
