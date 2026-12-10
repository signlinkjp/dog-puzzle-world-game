"""Chromium QA of actual shipped JS/CSS, inline fixture (mock storage, no HTTP/SW)."""
import re,base64,json,os
from pathlib import Path
from playwright.sync_api import sync_playwright
D=Path(__file__).resolve().parent.parent/'dist'; O=D.parent/'docs/no020'; O.mkdir(exist_ok=True)
html=(D/'index.html').read_text();html=re.sub(r'<link[^>]+rel="(?:manifest|icon)"[^>]*>','',html)
html=re.sub(r'<link rel="stylesheet" href="[^"]+">',lambda m:'<style>'+(D/'style.css').read_text()+'</style>',html)
html=re.sub(r'<script defer src="([^"?]+)(?:\?[^" ]+)?"></script>',lambda m:'<script>'+(D/m[1]).read_text().replace('</script','<\\/script')+'</script>',html)
head,body=html.split('</head>',1);scripts=re.findall(r'<script>.*?</script>',head,re.S);head=re.sub(r'<script>.*?</script>','',head,flags=re.S)
assets={f.name:'data:image/webp;base64,'+base64.b64encode(f.read_bytes()).decode() for f in D.glob('*-thumb.webp')}
for f in D.glob('*-full.webp'):
 if not re.search(r'dog-stage-(0|40)-1-full',f.name):continue
 assets[f.name]='data:image/webp;base64,'+base64.b64encode(f.read_bytes()).decode()
assets['icon.svg']='data:image/svg+xml;base64,'+base64.b64encode((D/'icon.svg').read_bytes()).decode()
def fixture(seed):
 adapter='<script>const mem='+json.dumps(seed)+';Object.defineProperty(window,"localStorage",{value:{getItem:k=>mem[k]??null,setItem:(k,v)=>mem[k]=String(v),removeItem:k=>delete mem[k]}});const assets='+json.dumps(assets)+';const d=Object.getOwnPropertyDescriptor(HTMLImageElement.prototype,"src");Object.defineProperty(HTMLImageElement.prototype,"src",{get:d.get,set(v){d.set.call(this,assets[v]||v)}});</script>'
 return head+'</head>'+body.replace('src="icon.svg"','src="'+assets['icon.svg']+'"').replace('</body>',adapter+''.join(scripts)+'</body>')
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage']); c=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,service_workers='block'); page=c.new_page();page.set_default_timeout(10000);errs=[];page.on('pageerror',lambda e:errs.append(str(e)))
 page.set_content(fixture({}),wait_until='domcontentloaded',timeout=60000);page.locator('.opening-skip').click()
 page.evaluate("save.settings.lang=0;show('book')")
 # 図鑑は1ページ12枚（1.0.1以降）。全9ページをめくって100枚すべてを確認する。
 seen={}
 for _ in range(12):
  page.evaluate("document.querySelectorAll('.card img').forEach(i=>i.loading='eager')")
  page.wait_for_function("document.querySelectorAll('.card img').length>0&&[...document.querySelectorAll('.card img')].every(i=>i.complete&&i.naturalWidth>0)",timeout=30000)
  assert page.evaluate("[...document.querySelectorAll('.card')].every(el=>el.querySelector('img').src===assets[portraitFor(bookRepresentative(Number(el.dataset.breed))).thumb]&&el.querySelector('canvas').hidden)")
  assert page.evaluate("!proState.entitled&&Object.keys(save.clears).length===0&&[...document.querySelectorAll('.card small')].every(e=>e.textContent.startsWith('0 /'))")
  for breed,src in page.evaluate("Array.from(document.querySelectorAll('.card')).map(el=>[Number(el.dataset.breed),el.querySelector('img').src])"):seen[breed]=src
  if not page.evaluate("!!document.querySelector('[data-pager=next]:not([disabled])')"):break
  page.locator('[data-pager=next]').click()
 assert len(seen)==100,seen.keys()
 page.screenshot(path=O/'book-all.png');print('PASS 100/100 actual thumbnails decoded and correctly mapped with zero clears / no Pro',flush=True)
 page.evaluate("show('book-dog',40)");page.wait_for_function("document.querySelector('.portrait-feature img')?.naturalWidth>0&&!document.querySelector('.portrait-open').disabled");page.screenshot(path=O/'book-detail.png');page.locator('.portrait-open').click();assert page.locator('dialog.portrait-viewer').is_visible();page.locator('dialog.portrait-viewer button').first.click();assert page.evaluate("!proState.entitled&&Object.keys(save.clears).length===0")
 page.evaluate("start(bookRepresentative(40))");assert page.evaluate("page==='pro'&&!proState.entitled")
 page.evaluate("show('play')");assert page.locator('.card canvas').count()>=12 and page.locator('.card img').count()==0;page.screenshot(path=O/'play.png')
 page.evaluate("show('collection')");assert page.locator('.card img').count()==0
 page.evaluate("save.clears[stageFor(0,0).id]=true;show('book');document.querySelector('.book-search input[type=checkbox]').click()")
 assert page.evaluate("[...document.querySelectorAll('.card')].filter(e=>!e.hidden).length===1")
 page.evaluate("show('book-dog',0)");assert page.evaluate("document.querySelectorAll('.portrait-gallery .card').length===1")
 assert not errs,errs;print('PASS book detail zoom unearned, Pro start locked, play icons and collection unchanged, discovered filter and earned gallery preserved',flush=True)
 for lang in range(12):
  for size in range(3):
   assert page.evaluate("""([lang,size])=>{save.settings.lang=lang;save.settings.size=size;show('book');let a=document.scrollingElement.scrollWidth<=document.scrollingElement.clientWidth+2;show('book-dog',40);return a&&document.scrollingElement.scrollWidth<=document.scrollingElement.clientWidth+2;}""",[lang,size]),(lang,size)
 print('PASS 72 layout cases (book and detail)',flush=True);assert not errs,errs;b.close()
