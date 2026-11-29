"""Chromium QA of actual shipped JS/CSS, inline fixture (mock storage, no HTTP/SW)."""
import re,base64,json,os
from pathlib import Path
from playwright.sync_api import sync_playwright
D=Path(__file__).resolve().parent.parent/'dist'; O=D.parent/'docs/no019'; O.mkdir(exist_ok=True)
html=(D/'index.html').read_text();html=re.sub(r'<link[^>]+rel="(?:manifest|icon)"[^>]*>','',html)
html=re.sub(r'<link rel="stylesheet" href="[^"]+">',lambda m:'<style>'+(D/'style.css').read_text()+'</style>',html)
html=re.sub(r'<script defer src="([^"?]+)(?:\?[^" ]+)?"></script>',lambda m:'<script>'+(D/m[1]).read_text().replace('</script','<\\/script')+'</script>',html)
head,body=html.split('</head>',1);scripts=re.findall(r'<script>.*?</script>',head,re.S);head=re.sub(r'<script>.*?</script>','',head,flags=re.S)
assets={f.name:'data:image/webp;base64,'+base64.b64encode(f.read_bytes()).decode() for f in D.glob('portrait-dog-stage-40-1-thumb.webp')}
for f in D.glob('portrait-dog-stage-40-1-full.webp'):assets[f.name]='data:image/webp;base64,'+base64.b64encode(f.read_bytes()).decode()
assets['icon.svg']='data:image/svg+xml;base64,'+base64.b64encode((D/'icon.svg').read_bytes()).decode()
def fixture(seed):
 adapter='<script>const mem='+json.dumps(seed)+';Object.defineProperty(window,"localStorage",{value:{getItem:k=>mem[k]??null,setItem:(k,v)=>mem[k]=String(v),removeItem:k=>delete mem[k]}});const assets='+json.dumps(assets)+';const d=Object.getOwnPropertyDescriptor(HTMLImageElement.prototype,"src");Object.defineProperty(HTMLImageElement.prototype,"src",{get:d.get,set(v){d.set.call(this,assets[v]||v)}});</script>'
 return head+'</head>'+body.replace('src="icon.svg"','src="'+assets['icon.svg']+'"').replace('</body>',adapter+''.join(scripts)+'</body>')
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage']); c=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,service_workers='block'); page=c.new_page(); page.set_default_timeout(7000); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content(fixture({}),wait_until='domcontentloaded',timeout=20000); page.locator('.opening-skip').click();page.evaluate("proState.entitled=true;save.clears['40-1']=true;show('book-dog',40)");page.wait_for_function("Array.from(document.images).some(i=>i.naturalWidth>0&&i.src.startsWith('data:image/webp'))");page.screenshot(path=O/'book-40.png'); print('PASS: replacement image in dog book (inline fixture)',flush=True)
 for size in range(3):
  for lang in range(12):
   v=page.evaluate("""([size,lang])=>{save.settings.size=size;save.settings.lang=lang;let misses=[];for(const [s,d] of [['settings',0],['play-dog',99],['book-dog',40],['pro',0]]){show(s,d);const e=document.scrollingElement;if(e.scrollWidth>e.clientWidth+2)misses.push(s);}return misses;}""",[size,lang]);assert not v,(size,lang,v);print('4 screens',size,lang,flush=True)
 assert not errors,errors;print('PASS: 144 layout checks',flush=True);b.close()
