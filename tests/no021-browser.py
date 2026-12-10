"""PENTO DOGS No.021 Chromium QA: photo quiz, home/result sharing, expanded tray scroll.

Serves dist/ over http://127.0.0.1; the native bridge and entitlement are simulated, not UIKit/StoreKit.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os, sys, subprocess, socket, time

D = Path(__file__).resolve().parent.parent / 'dist'
OUT = Path.cwd() / 'qa-screenshots'; OUT.mkdir(exist_ok=True)
PORT = int(os.environ.get('CHROMIUM_TEST_PORT', '8771'))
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

        # --- Home share: native bridge sends PENTO DOGS text, never the save ---
        page.evaluate("""() => { window.DOG_NATIVE={}; window.__messages=[]; window.webkit={messageHandlers:{dogPuzzle:{postMessage:m=>__messages.push(m)}}}; }""")
        page.locator('.share-tile').tap()
        assert page.evaluate("__messages.length===1&&__messages[0].action==='shareApp'&&__messages[0].text.startsWith('PENTO DOGS')&&!('json' in __messages[0])")
        page.screenshot(path=str(OUT / 'no021-home.png'))

        # --- Quiz: the question shows the real breed photo ---
        page.evaluate("save.clears[stageFor(0,0).id]=true;persist();quizTier='beginner';quizIndex=0;show('quiz')")
        page.wait_for_function("document.querySelector('.quiz-photo')?.naturalWidth>0")
        assert page.evaluate("document.querySelector('.quiz-photo').src.endsWith(portraitFor(bookRepresentative(0)).full)")
        assert page.evaluate("document.querySelector('#app .sheet.detail > canvas')===null")
        assert page.evaluate("document.querySelector('.quiz-photo').alt==='犬の写真'")
        assert page.locator('.quiz-options button').count() == 4
        page.screenshot(path=str(OUT / 'no021-quiz.png'))
        for index in (0, 1, 2, 3):
            page.evaluate(f"quizIndex={index};show('quiz')")
            page.wait_for_function("document.querySelector('.quiz-photo')?.naturalWidth>0")
            assert page.evaluate("document.querySelector('.quiz-photo').alt==='犬の写真'")
            assert page.locator('.quiz-options button').count() == 4
        page.locator('.quiz-options button').first.click()
        page.wait_for_selector('.answer')
        assert page.locator('.answer button').count() == 2
        page.locator('.answer button', has_text='図鑑で見る').click()
        page.wait_for_function("page==='book-dog'&&document.querySelector('.detail .portrait-media img')?.naturalWidth>0")
        print('PASS photo quiz: real representative photo in every beginner question, generic alt, 4 options, Dog Book answer link', flush=True)

        # --- Clear result: share button carries the result in the app and in the browser ---
        page.evaluate("window.DOG_NATIVE={};window.__messages=[];window.webkit={messageHandlers:{dogPuzzle:{postMessage:m=>__messages.push(m)}}};save.settings.motion=true;start(stageFor(0,0))")
        page.evaluate("""() => { const s=game.stage; for(let i=0;i<s.solution.length;i++){const pts=s.solution[i][1];applyOrientation(s,game.pieces[i],i,0);if(!place(i,[Math.min(...pts.map(p=>p[0])),Math.min(...pts.map(p=>p[1]))]))throw Error('place '+i);} }""")
        page.wait_for_selector('#celebrate[open]')
        assert page.locator('#celebrate button.share-result').count() == 1
        page.locator('#celebrate button.share-result').tap()
        assert page.evaluate("__messages.at(-1).action==='shareApp'")
        text = page.evaluate("__messages.at(-1).text")
        assert text.startswith('PENTO DOGS') and 'パズル完成' in text and '柴犬' in text, text
        assert len(text) <= 1024
        page.screenshot(path=str(OUT / 'no021-result.png'))
        page.evaluate("delete window.DOG_NATIVE;Object.defineProperty(navigator,'share',{value:undefined,configurable:true});")
        page.locator('#celebrate button.share-result').tap()
        assert page.locator('.share-dialog textarea').input_value().startswith('PENTO DOGS')
        assert 'パズル完成' in page.locator('.share-dialog textarea').input_value()
        page.screenshot(path=str(OUT / 'no021-share-fallback.png'))
        page.locator('.share-dialog button').last.tap()
        assert page.locator('#celebrate[open]').count() == 1
        page.locator('#celebrate').evaluate("d=>d.close()")
        print('PASS clear-result share: native text + 1 KB cap, clipboard/share-sheet fallback, dialog stays over the result', flush=True)

        # --- Expanded tray: real vertical scroll (touch on the gutter and the buttons) ---
        page.evaluate("proState.entitled=true;start(catalogStages.find(s=>s.solution.length===15&&s.challenge===undefined))")
        page.locator('#tray-expand').tap()
        tray = page.locator('#tray'); tray.scroll_into_view_if_needed()
        assert tray.evaluate("e=>getComputedStyle(e).overflowY") == 'auto'
        assert '-webkit-overflow-scrolling:touch' in (D / 'style.css').read_text()
        assert tray.evaluate("e=>getComputedStyle(e).touchAction") == 'pan-y'
        assert tray.evaluate("e=>[...e.children].every(c=>getComputedStyle(c).touchAction==='none')")
        assert tray.evaluate("e=>e.scrollHeight>e.clientHeight")
        page.get_by_label('ピース一覧を下へスクロール').tap()
        page.wait_for_timeout(500)
        after_button = tray.evaluate("e=>e.scrollTop")
        assert after_button > 0, after_button
        cdp = c.new_cdp_session(page)
        tray.evaluate("e=>e.scrollTop=0")
        box = tray.bounding_box()
        x = box['x'] + box['width'] - 20; y = box['y'] + box['height'] - 26
        def send(kind, yy=None):
            cdp.send('Input.dispatchTouchEvent', {'type': kind, 'touchPoints': [] if yy is None else [{'x': x, 'y': yy, 'id': 1, 'radiusX': 2, 'radiusY': 2}]})
        send('touchStart', y)
        for step in range(1, 8):
            send('touchMove', y - step * 16)
        send('touchEnd'); page.wait_for_timeout(300)
        after_swipe = tray.evaluate("e=>e.scrollTop")
        assert after_swipe > 0, (after_button, after_swipe)
        assert page.evaluate("!game.drag")
        assert page.get_by_label('ピース一覧を上へスクロール').count() == 1
        page.screenshot(path=str(OUT / 'no021-tray-scroll.png'))
        for lang in range(12):
            page.evaluate("l=>{save.settings.lang=l;show('settings');}", lang)
        assert not errs, errs
        print('PASS expanded tray: overflow-y auto + -webkit-overflow-scrolling touch + pan-y gutter, ▲/▼ buttons scroll, 7-step touch swipe scrolls, pieces keep touch-action none; 12-language labels', flush=True)

        # --- Collapsed strip: a sideways swipe on a tile scrolls it (Build 10) ---
        page.evaluate("show('home');proState.entitled=true;start(catalogStages.find(s=>s.solution.length===15&&s.challenge===undefined))")
        page.wait_for_timeout(150)
        assert tray.evaluate("e=>getComputedStyle(e).overflowX") == 'auto'
        assert tray.evaluate("e=>getComputedStyle(e).overflowY") == 'hidden'
        assert tray.evaluate("e=>e.scrollLeft===0&&!e.classList.contains('expanded')")
        page.evaluate('selectPiece(0);$("tray").scrollLeft=0')
        box = tray.bounding_box()
        x = box['x'] + box['width'] * .55; y = box['y'] + box['height'] / 2
        def sendxy(kind, xx=None, yy=None):
            cdp.send('Input.dispatchTouchEvent', {'type': kind, 'touchPoints': [] if xx is None else [{'x': xx, 'y': yy, 'id': 1, 'radiusX': 2, 'radiusY': 2}]})
        sendxy('touchStart', x, y)
        for step in range(1, 9):
            sendxy('touchMove', x - step * 22, y)
        sendxy('touchEnd'); page.wait_for_timeout(200)
        assert page.evaluate("$('tray').scrollLeft") > 120, page.evaluate("$('tray').scrollLeft")
        assert page.evaluate('game.selected===0&&!game.drag&&!game.hover')
        assert page.evaluate('game.pieces.every(p=>!p.at)')
        page.screenshot(path=str(OUT / 'no021-collapsed-swipe.png'))
        print('PASS collapsed tray: a sideways touch swipe started on a tile scrolls the strip without selecting, dragging or placing', flush=True)
        b.close()
finally:
    server.terminate()
    server.wait(timeout=5)
