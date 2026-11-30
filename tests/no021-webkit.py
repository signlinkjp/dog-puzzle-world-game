"""PENTO DOGS No.021 WebKit QA: the expanded piece tray really scrolls in the iOS engine.

Serves dist/ over http://127.0.0.1 so WebKit loads the shipped files, not an inline copy.
WEBKIT_PATH may point at a MiniBrowser wrapper on hosts that provide the WebKit libraries.
Each check uses a fresh browser so a memory-tight headless WebKit cannot accumulate pages.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os, sys, subprocess, socket, time

D = Path(__file__).resolve().parent.parent / 'dist'
PORT = int(os.environ.get('WEBKIT_PORT', '8765'))
URL = f'http://127.0.0.1:{PORT}/index.html'
server = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1', '--directory', str(D)],
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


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
        page.locator('#tray-expand').click()
        tray = page.locator('#tray'); tray.scroll_into_view_if_needed()
        assert tray.evaluate("e=>getComputedStyle(e).overflowY") == 'auto'
        # Legacy iOS honours the declared property; newer WebKit drops it from computed style.
        assert '-webkit-overflow-scrolling:touch' in (D / 'style.css').read_text()
        assert tray.evaluate("e=>getComputedStyle(e).touchAction") == 'pan-y'
        assert tray.evaluate("e=>getComputedStyle(e).maxHeight") not in ('none', ''), tray.evaluate("e=>getComputedStyle(e).maxHeight")
        assert tray.evaluate("e=>e.scrollHeight>e.clientHeight"), tray.evaluate("e=>[e.scrollHeight,e.clientHeight,e.children.length]")
        assert tray.evaluate("e=>[...e.children].every(c=>getComputedStyle(c).touchAction==='none')")
        page.get_by_label('ピース一覧を下へスクロール').click(); page.wait_for_timeout(700)
        assert tray.evaluate("e=>e.scrollTop") > 0, tray.evaluate("e=>e.scrollTop")
        top = tray.evaluate("e=>e.scrollTop")
        page.get_by_label('ピース一覧を上へスクロール').click(); page.wait_for_timeout(700)
        assert tray.evaluate("e=>e.scrollTop") < top
        browser.close()

        # 2) Fresh mobile WebKit: quiz photo and the result-share fallback.
        browser, page = open_game(p)
        page.evaluate("save.clears[stageFor(0,0).id]=true;persist();quizTier='beginner';quizIndex=0;show('quiz')")
        page.wait_for_function("document.querySelector('.quiz-photo')?.naturalWidth>0")
        assert page.evaluate("document.querySelector('.quiz-photo').alt==='犬の写真'")
        page.evaluate("show('home');Object.defineProperty(navigator,'share',{value:undefined,configurable:true});shareResult(stageFor(0,0))")
        assert page.locator('.share-dialog textarea').input_value().startswith('PENTO DOGS')
        page.locator('.share-dialog button').last.click()
        browser.close()

        # 3) Fresh desktop WebKit: a wheel over the reserved gutter also scrolls the tray.
        browser, page = open_game(p, mobile=False)
        page.evaluate("proState.entitled=true;start(catalogStages.find(s=>s.solution.length===20))")
        page.locator('#tray-expand').click()
        dtray = page.locator('#tray'); dtray.scroll_into_view_if_needed()
        dbox = dtray.bounding_box()
        page.mouse.move(dbox['x'] + dbox['width'] - 16, dbox['y'] + dbox['height'] / 2)
        page.mouse.wheel(0, 260); page.wait_for_timeout(500)
        assert dtray.evaluate("e=>e.scrollTop") > 0, dtray.evaluate("e=>e.scrollTop")
        browser.close()
        print('PASS WebKit: expanded tray is a real vertical scroller (-webkit-overflow-scrolling touch, pan-y, max-height), ▲/▼ and a wheel scroll it, quiz photo decodes, result share falls back to the copy sheet', flush=True)
finally:
    server.terminate()
    server.wait(timeout=5)
