import os
from pathlib import Path
from playwright.sync_api import sync_playwright
import base64,re,json
D=Path(__file__).resolve().parent.parent/'dist'
OUT=Path.cwd()/'qa-screenshots';OUT.mkdir(exist_ok=True)
html=(D/'index.html').read_text()
html=re.sub(r'<link[^>]+rel="(?:manifest|icon)"[^>]*>','',html)
html=re.sub(r'<link rel="stylesheet" href="[^"]+">',lambda m:'<style>'+ (D/'style.css').read_text()+'</style>',html)
# Inline the same JS for a DOM rendering test without external network navigation.
html=re.sub(r'<script defer src="([^"?]+)(?:\?[^" ]+)?"></script>',lambda m:'<script>'+ (D/m[1]).read_text().replace('</script','<\\/script')+'</script>',html)
head,body=html.split('</head>',1)
# Move scripts after body DOM (same order as defer), install in-memory localStorage and asset adapter.
scripts=re.findall(r'<script>.*?</script>',head,re.S);head=re.sub(r'<script>.*?</script>','',head,flags=re.S)
assetmap={f.name:'data:image/webp;base64,'+base64.b64encode(f.read_bytes()).decode() for f in D.glob('*.webp')}
assetmap['icon.svg']='data:image/svg+xml;base64,'+base64.b64encode((D/'icon.svg').read_bytes()).decode()
adapter='''<script>const mem={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>mem[k]??null,setItem:(k,v)=>mem[k]=String(v),removeItem:k=>delete mem[k]}});const assets='''+json.dumps(assetmap)+''';window.__originalPhoto=assets['portrait-shiba-red-sit-full.webp'];const d=Object.getOwnPropertyDescriptor(HTMLImageElement.prototype,'src');Object.defineProperty(HTMLImageElement.prototype,'src',{get:d.get,set(v){d.set.call(this,assets[v]||v)}});</script>'''
html=head+'</head>'+body.replace('</body>',adapter+''.join(scripts)+'</body>')
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage'],timeout=10000)
 page=b.new_page(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True,locale='ja-JP',reduced_motion='reduce'); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content(html,wait_until='load',timeout=25000)
 page.evaluate("document.querySelectorAll('dialog[open]').forEach(d=>d.close());save.settings.lang=0;save.settings.motion=true;document.querySelector('#brand img').src='icon.svg';start(stages[0])")
 page.screenshot(path=str(OUT/'board.png'))
 assert page.locator('#board-progress').get_attribute('max')=='4'
 # Complete a real stage via production placement function and actual solution geometry.
 page.evaluate('''()=>{const s=game.stage;for(let i=0;i<s.solution.length;i++){const cells=s.solution[i][1];applyOrientation(s,game.pieces[i],i,0);if(!place(i,[Math.min(...cells.map(p=>p[0])),Math.min(...cells.map(p=>p[1]))]))throw Error('placement '+i);}}''')
 page.wait_for_function("document.querySelector('#celebrate img.dog-portrait')?.naturalWidth>0 && !document.querySelector('#celebrate img.dog-portrait').hidden")
 page.screenshot(path=str(OUT/'reward.png'))
 page.evaluate("document.querySelector('#celebrate').close();show('book-dog',0)")
 page.wait_for_function("document.querySelector('.detail .portrait-media img')?.naturalWidth>0 && !document.querySelector('.detail .portrait-media img').hidden")
 page.screenshot(path=str(OUT/'book.png'))
 page.locator('.detail .portrait-open').click();page.wait_for_function("document.querySelector('.portrait-viewer img')?.naturalWidth>0")
 page.locator('.portrait-viewer button').last.click();assert page.locator('.portrait-viewport.zoomed').count()==1
 page.locator('.portrait-viewer button').first.click()
 # Confirm acquired portraits appear in collection and book cards, and missing assets fall back visibly.
 page.evaluate("show('collection-dog',0)")
 page.wait_for_function("document.querySelector('.card[data-stage-id=\"0-0\"] img')?.naturalWidth>0 && !document.querySelector('.card[data-stage-id=\"0-0\"] img').hidden")
 page.evaluate("(()=>{let f=portraitFor(bookRepresentative(0)).full;window.__repAsset=f;window.__repOriginal=assets[f];assets[f]='data:image/webp;base64,AAAA';show('book-dog',0)})()")
 page.wait_for_function("document.querySelector('.portrait-feature figcaption small')?.textContent.includes('読み込めません')")
 assert page.locator('.detail .portrait-open').is_disabled()
 # All 153 portraits via file integrity checks; representative portraits via browser image decoding.
 page.evaluate("assets[window.__repAsset]=window.__repOriginal")
 result=page.evaluate('''async()=>{let count=0;for(const s of stages.filter((s,i)=>i===0||s.id==="18-1-sable-gray"||s.pose===1&&s.coat==="classic")){if(!portraitFor(s))throw Error(s.id);for(const size of ['thumb','full']){const im=portraitImage(s,size);im.loading="eager";await im.decode();if(!im.naturalWidth)throw Error(s.id);count++;}}return count}''')
 print("Browser image decodes:",result,flush=True)
 # Smoke layout at phone widths and all language and font settings on representative book & board.
 for w in (320,390,430):
  page.set_viewport_size({'width':w,'height':844})
  for lang in range(12):
   for size in (0,2):
    for screen in ('board','book'):
     page.evaluate("([lang,size,screen])=>{save.settings.lang=lang;save.settings.size=size;screen==='board'?start(stages[0]):show('book-dog',0)}",[lang,size,screen])
     assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+2'), (w,lang,size,screen,page.evaluate('document.documentElement.scrollWidth'))
 assert not errors,errors
 print('PASS: actual Chromium DOM/Canvas, solved Shiba stage, reward, book, viewer zoom, representative decoded images; 144 layout cases (320/390/430 × 12 languages × 2 sizes × 2 screens); inlined local asset adapter, not native WKWebView')
 b.close()
