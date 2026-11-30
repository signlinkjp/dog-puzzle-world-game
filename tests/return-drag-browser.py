import os
"""Chromium touch return regression for No.010."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os,time
D=Path(__file__).resolve().parent.parent/'dist';OUT=Path(os.environ.get('DPW_QA_OUTPUT','/tmp/dpw010-qa'));OUT.mkdir(exist_ok=True,parents=True)
# Inline the actual local scripts and the two needed images: network access is unavailable in this runner.
import re,base64
html=(D/'index.html').read_text()
html=re.sub(r'<link[^>]+rel="(?:manifest|icon)"[^>]*>','',html)
html=re.sub(r'<link rel="stylesheet" href="[^"]+">',lambda m:'<style>'+(D/'style.css').read_text()+'</style>',html)
html=re.sub(r'<script defer src="([^"?]+)(?:\?[^" ]+)?"></script>',lambda m:'<script>'+(D/m[1]).read_text().replace('</script','<\\/script')+'</script>',html)
head,body=html.split('</head>',1);scripts=re.findall(r'<script>.*?</script>',head,re.S);head=re.sub(r'<script>.*?</script>','',head,flags=re.S)
icon='data:image/svg+xml;base64,'+base64.b64encode((D/'icon.svg').read_bytes()).decode()
photo='data:image/webp;base64,'+base64.b64encode((D/'portrait-shiba-red-stand-thumb.webp').read_bytes()).decode()
adapter='<script>const mem={"dog-puzzle-world-v1":JSON.stringify({clears:{},boards:{},settings:{lift:0,snap:0}})};Object.defineProperty(window,"localStorage",{value:{getItem:k=>mem[k]??null,setItem:(k,v)=>mem[k]=String(v)}});const d=Object.getOwnPropertyDescriptor(HTMLImageElement.prototype,"src");Object.defineProperty(HTMLImageElement.prototype,"src",{get:d.get,set(v){d.set.call(this,v==="icon.svg"?'+repr(icon)+':v==="portrait-shiba-red-stand-thumb.webp"?'+repr(photo)+':v)}});</script>'
html=head+'</head>'+body.replace('src="icon.svg"','src="'+icon+'"').replace('</body>',adapter+''.join(scripts)+'</body>')
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage'],timeout=12000)
 context=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True,locale='ja-JP',service_workers='block')
 page=context.new_page();page.set_default_timeout(8000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content(html,wait_until='domcontentloaded',timeout=25000)
 page.locator('.opening-skip').tap()
 page.evaluate('proState.entitled=true') # QA only: exercise premium stage without StoreKit
 cdp=context.new_cdp_session(page)
 def send(t,x=None,y=None):cdp.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[] if x is None else [{'x':x,'y':y,'id':1,'radiusX':2,'radiusY':2}]})
 def center(locator):
  box=page.locator(locator).bounding_box();return (box['x']+box['width']/2,box['y']+box['height']/2)
 def grab():return page.evaluate('''()=>{const p=game.pieces[0],g=game.geom,r=$('board').getBoundingClientRect(),c=p.cells[0];return [r.x+g.x0+(p.at[0]+c[0]+.5)*g.cell,r.y+g.y0+(p.at[1]+c[1]+.5)*g.cell]}''')
 def move(a,b):
  for j in range(1,9):send('touchMove',a[0]+(b[0]-a[0])*j/8,a[1]+(b[1]-a[1])*j/8)
  page.wait_for_timeout(55)
 n=0
 for level in [0,1,2]:
  for expanded in [False,True]:
   for zone in ['#selection-preview','#tray']:
    page.evaluate(f'start(stages.find(s=>difficulty(s)==={level}))');page.evaluate('applyOrientation(game.stage,game.pieces[0],0,0);refresh()')
    if expanded:page.locator('#tray-expand').click()
    tile=page.locator('#tray [data-piece="0"]');tile.scroll_into_view_if_needed();a=center('#tray [data-piece="0"]')
    dest=page.evaluate('''()=>{const pts=game.stage.solution[0][1],p=game.pieces[0],g=game.geom,r=$('board').getBoundingClientRect();return [r.x+g.x0+Math.min(...pts.map(p=>p[0]))*g.cell+(Math.max(...p.cells.map(c=>c[0]))+1)*g.cell/2,r.y+g.y0+Math.min(...pts.map(p=>p[1]))*g.cell+(Math.max(...p.cells.map(c=>c[1]))+1)*g.cell+FIXED_LIFT]}''')
    send('touchStart',*a);move(a,dest);send('touchEnd');assert page.evaluate('!!game.pieces[0].at'),(level,expanded,zone,'placement')
    # Explicitly exclude the returned piece with a filter, then verify it is revealed.
    page.evaluate('game.tray.shape="nonexistent";renderTray()') if zone=='#selection-preview' else None
    a=grab();z=center(zone);assert 0<a[1]<844 and 0<z[1]<844,(a,z)
    send('touchStart',*a);move(a,z)
    assert page.evaluate('game.drag?.returning&&game.hover===null&&!!game.pieces[0].at'),(level,expanded,zone,'preview')
    assert page.locator('#tray.return-ready').count()==1
    if level==1 and expanded and zone=='#tray':page.screenshot(path=str(OUT/'return-drag.png'))
    send('touchEnd');assert page.evaluate('game.pieces[0].at===null&&game.selected===0&&!game.drag'),(level,expanded,zone,'return')
    assert page.locator('#tray [data-piece="0"][aria-pressed=true]').count()==1
    assert page.locator('#tray.return-ready').count()==0
    if level==1 and expanded and zone=='#tray':page.screenshot(path=str(OUT/'returned.png'))
    page.locator('#undo').click();assert page.evaluate('!!game.pieces[0].at'),(level,expanded,zone,'undo')
    # Cancelled drag must keep the original placement, clear feedback and ghost.
    a=grab();z=center('#selection-preview');send('touchStart',*a);move(a,z);send('touchCancel');assert page.evaluate('!!game.pieces[0].at&&!game.drag');assert page.locator('.return-ready,.ghost').count()==0
    page.evaluate('remove()');assert page.evaluate('game.pieces[0].at===null')
    n+=1
 assert not errors,errors
 print(f'PASS: {n} place/return scenarios, both destinations, collapsed/expanded, EASY/NORMAL/HARD, filter reveal, undo and touch cancellation')
 b.close()
