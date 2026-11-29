from pathlib import Path
from playwright.sync_api import sync_playwright
import mimetypes
from urllib.parse import urlsplit
import os
D=Path(__file__).resolve().parents[1]/'dist'; O=D.parent/'docs/no019'
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage']); c=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,service_workers='block'); page=c.new_page();page.set_default_timeout(7000);errs=[];page.on('pageerror',lambda e:errs.append(str(e)))
 def serve(r):
  f=D/(urlsplit(r.request.url).path.lstrip('/') or 'index.html')
  if r.request.url.startswith('https://dogpuzzle.test/') and f.is_file():r.fulfill(status=200,body=f.read_bytes(),content_type=mimetypes.guess_type(str(f))[0] or 'application/octet-stream')
  else:r.abort()
 c.route('**/*',serve);page.goto('https://dogpuzzle.test/',wait_until='domcontentloaded');page.locator('.opening-skip').click();page.evaluate("show('settings')");t=page.locator('.hint-toggle input');assert t.is_checked();t.click();assert not t.is_checked();page.reload(wait_until='domcontentloaded');page.locator('.opening-skip').click();page.evaluate("show('settings')");assert not t.is_checked();page.evaluate("show('play-dog',0)");assert not t.is_checked();t.click();assert t.is_checked();print('PASS: hint toggle persists on actual browser reload',flush=True)
 page.evaluate("proState.entitled=true;save.clears['40-1']=true;show('book-dog',40)");page.wait_for_function("Array.from(document.images).some(i=>i.src.includes('portrait-dog-stage-40-1')&&i.naturalWidth>0)");page.screenshot(path=O/'book-40.png');print('PASS: replacement portrait loaded in book',flush=True)
 for size in range(3):
  for lang in range(12):
   out=page.evaluate('''([size,lang])=>{save.settings.size=size;save.settings.lang=lang;let n=0,miss=[];for(const [s,d] of [['home'],['play'],['book'],['collection'],['map'],['map-region',1],['park'],['pent'],['challenge'],['badges'],['daily'],['quiz'],['settings'],['pro'],['play-dog',99],['book-dog',99]]){show(s,d??0);n++;const e=document.scrollingElement;if(e.scrollWidth>e.clientWidth+2)miss.push(s);}return {n,miss}}''',[size,lang]);print(size,lang,out,flush=True);assert not out['miss']
 assert not errs,errs;b.close();print('PASS: 576 layout checks',flush=True)
