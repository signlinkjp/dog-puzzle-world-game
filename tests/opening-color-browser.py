import os
"""Chromium DOM/touch smoke, inlined JS/CSS, simulated storage, no native iOS claims."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import re,base64,os
D=Path(__file__).resolve().parent.parent/'dist';OUT=Path(os.environ.get('DPW_QA_OUTPUT','/tmp/dpw008-qa'));OUT.mkdir(exist_ok=True,parents=True)
html=(D/'index.html').read_text()
html=re.sub(r'<link[^>]+rel="(?:manifest|icon)"[^>]*>','',html)
html=re.sub(r'<link rel="stylesheet" href="[^"]+">',lambda m:'<style>'+ (D/'style.css').read_text()+'</style>',html)
html=re.sub(r'<script defer src="([^"?]+)(?:\?[^" ]+)?"></script>',lambda m:'<script>'+ (D/m[1]).read_text().replace('</script','<\\/script')+'</script>',html)
head,body=html.split('</head>',1);scripts=re.findall(r'<script>.*?</script>',head,re.S);head=re.sub(r'<script>.*?</script>','',head,flags=re.S)
icon='data:image/svg+xml;base64,'+base64.b64encode((D/'icon.svg').read_bytes()).decode()
adapter='''<script>const mem={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>mem[k]??null,setItem:(k,v)=>mem[k]=String(v)}});Object.defineProperty(window,'sessionStorage',{get(){throw new Error('storage denied')}});const d=Object.getOwnPropertyDescriptor(HTMLImageElement.prototype,'src');Object.defineProperty(HTMLImageElement.prototype,'src',{get:d.get,set(v){d.set.call(this,v==='icon.svg'?''' +repr(icon)+''':v)}});</script>'''
html=head+'</head>'+body.replace('src="icon.svg"','src="'+icon+'"').replace('</body>',adapter+''.join(scripts)+'</body>')
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage'],timeout=12000)
 page=b.new_page(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True,locale='ja-JP');page.set_default_timeout(7000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content(html,wait_until='domcontentloaded',timeout=25000)
 assert page.locator('.opening-v8[open]').count()==1
 page.wait_for_timeout(1300);page.screenshot(path=str(OUT/'opening.png'))
 page.locator('.opening-skip').tap();assert page.locator('.opening-v8').count()==0
 page.evaluate('opening()');assert page.locator('.opening-v8').count()==0
 # Force a new document opening for timer/reduced-motion test without changing persistence.
 page.evaluate('openingShown=false;save.settings.motion=true;opening()');assert page.locator('.opening-v8.still[open]').count()==1
 page.wait_for_function("!document.querySelector('.opening-v8')")
 page.evaluate('save.settings.motion=false;openingShown=false;opening()');page.wait_for_function("!document.querySelector('.opening-v8')",timeout=6500)
 # Real drag via touch events, with the normal snap and lift logic, not direct placement.
 cdp=page.context.new_cdp_session(page)
 def send(t,x=None,y=None):
  cdp.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[] if x is None else [{'x':x,'y':y,'id':1,'radiusX':2,'radiusY':2}]})
 for level in [0,1,2]:
  page.evaluate(f'proState.entitled=true;start(catalogStages.find(s=>difficulty(s)==={level}))')
  page.evaluate('applyOrientation(game.stage,game.pieces[0],0,0);refresh()')
  tile=page.locator('#tray [data-piece="0"]');tile.scroll_into_view_if_needed();box=tile.bounding_box();x=box['x']+box['width']/2;y=box['y']+box['height']/2
  dest=page.evaluate('''()=>{const pts=game.stage.solution[0][1],p=game.pieces[0],g=game.geom,r=$('board').getBoundingClientRect();return [r.x+g.x0+Math.min(...pts.map(p=>p[0]))*g.cell+(Math.max(...p.cells.map(c=>c[0]))+1)*g.cell/2,r.y+g.y0+Math.min(...pts.map(p=>p[1]))*g.cell+(Math.max(...p.cells.map(c=>c[1]))+1)*g.cell+[9,18,31][save.settings.lift]]}''')
  assert 0<dest[1]<844,(level,dest)
  send('touchStart',x,y)
  # Lift vertically out of the horizontally scrolling tray before moving sideways.
  y0=y-35;send('touchMove',x,y0);page.wait_for_timeout(60)
  for j in range(1,11):send('touchMove',x+(dest[0]-x)*j/10,y0+(dest[1]-y0)*j/10)
  assert page.evaluate('game.drag?.active&&game.hover!==null'),(level,dest,box,page.evaluate('JSON.stringify({drag:game.drag,hover:game.hover,selected:game.selected,scroll:scrollY})'),errors)
  if level==0:page.screenshot(path=str(OUT/'drag.png'))
  send('touchEnd');assert page.evaluate('!!game.pieces[0].at'),(level,dest)
  assert page.evaluate('game.pieces.filter(p=>p.at).length===1')
  if level<2:
   # Exact color sample from a placed subcell (center of first subpixel).
   assert page.evaluate('''()=>{const p=game.pieces[0],g=game.geom,s=game.stage,c=$('board'),ctx=c.getContext('2d'),ratio=Math.min(devicePixelRatio,3);const [x,y,pat]=s.pixels.find(([x,y])=>p.cells.some(([a,b])=>a+p.at[0]===x&&b+p.at[1]===y));const hex=s.palette[parseInt(pat[5],16)];const tmp=document.createElement('canvas').getContext('2d');tmp.fillStyle=hex;tmp.fillRect(0,0,1,1);const want=tmp.getImageData(0,0,1,1).data;const got=ctx.getImageData(Math.round((g.x0+x*g.cell+g.cell*.375)*ratio),Math.round((g.y0+y*g.cell+g.cell*.375)*ratio),1,1).data;return [0,1,2].every(i=>Math.abs(want[i]-got[i])<=2)}'''),level
  page.screenshot(path=str(OUT/['easy-placed.png','normal-placed.png','hard-placed.png'][level]));page.locator('#undo').click();assert page.evaluate('!game.pieces[0].at'),(level,page.evaluate('JSON.stringify({at:game.pieces[0].at,history:game.history.length})'))
 assert not errors,errors
 print('PASS: opening with denied sessionStorage, skip, one-per-document, auto-close, reduced motion, touch drag/placement/undo on EASY/NORMAL/HARD; exact destination color sampled in Chromium')
 b.close()
