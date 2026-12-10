import os
"""Chromium touch smoke for No.009. Native share is verified via message stub, not UIKit."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os,time
D=Path(__file__).resolve().parent.parent/'dist';OUT=Path(os.environ.get('DPW_QA_OUTPUT','/tmp/dpw009-qa'));OUT.mkdir(exist_ok=True,parents=True)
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
 page.set_content(html,wait_until='domcontentloaded',timeout=25000);page.locator('.opening-v8[open]').wait_for();t=time.monotonic()
 page.wait_for_timeout(2050);assert page.locator('.opening-v8[open]').count()==1
 page.locator('.opening-photo:not([hidden])').wait_for();page.screenshot(path=str(OUT/'opening.png'))
 page.wait_for_timeout(1050);assert page.locator('.opening-v8[open]').count()==1
 page.locator('.opening-v8').wait_for(state='detached');print('opening visible elapsed:',round(time.monotonic()-t,2))
 page.evaluate('openingShown=false;opening()');page.locator('.opening-skip').tap();assert page.locator('.opening-v8').count()==0
 page.locator('.hero-photo:not([hidden])').wait_for();assert page.locator('.hero-photo').evaluate('(e)=>e.naturalWidth>0');page.screenshot(path=str(OUT/'home.png'))
 page.locator('.share-tile').scroll_into_view_if_needed();page.screenshot(path=str(OUT/'share-home.png'))
 assert page.locator('.tile').count()==13
 assert page.locator('.share-tile').evaluate('(e)=>e.previousElementSibling.textContent.includes("設定")')
 # native bridge sends app text, never saved progress
 page.evaluate('''()=>{window.DOG_NATIVE={};window.__messages=[];window.webkit={messageHandlers:{dogPuzzle:{postMessage:m=>__messages.push(m)}}};}''')
 page.locator('.share-tile').tap();assert page.evaluate("__messages.length===1&&__messages[0].action==='shareApp'&&__messages[0].text.includes('PENTO DOGS')&&!('json' in __messages[0])")
 page.evaluate("delete window.DOG_NATIVE;Object.defineProperty(navigator,'share',{value:undefined,configurable:true});")
 page.locator('.share-tile').tap();assert page.locator('.share-dialog textarea').input_value().endswith('https://apps.apple.com/app/id6840310314');page.screenshot(path=str(OUT/'share.png'));page.locator('.share-dialog button').last.tap()
 page.locator('#top-settings').tap();assert page.locator('label').filter(has_text='ピースの高さ').count()==0;assert page.locator('label').filter(has_text='吸着感度').count()==0
 assert page.evaluate('save.settings.lift===2&&save.settings.snap===2');page.screenshot(path=str(OUT/'settings.png'))
 cdp=context.new_cdp_session(page)
 def send(t,x=None,y=None):cdp.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[] if x is None else [{'x':x,'y':y,'id':1,'radiusX':2,'radiusY':2}]})
 for level in [0,1,2]:
  for expanded in [False,True]:
   page.evaluate(f'proState.entitled=true;start(catalogStages.find(s=>difficulty(s)==={level}))');page.evaluate('applyOrientation(game.stage,game.pieces[0],0,0);refresh()')
   if expanded:page.locator('#tray-expand').click()
   tile=page.locator('#tray [data-piece="0"]');tile.scroll_into_view_if_needed();box=tile.bounding_box();x=box['x']+box['width']/2;y=box['y']+box['height']/2
   assert tile.evaluate("e=>getComputedStyle(e).touchAction")=="none"
   dest=page.evaluate('''()=>{const pts=game.stage.solution[0][1],p=game.pieces[0],g=game.geom,r=$('board').getBoundingClientRect();return [r.x+g.x0+Math.min(...pts.map(p=>p[0]))*g.cell+(Math.max(...p.cells.map(c=>c[0]))+1)*g.cell/2,r.y+g.y0+Math.min(...pts.map(p=>p[1]))*g.cell+(Math.max(...p.cells.map(c=>c[1]))+1)*g.cell+FIXED_LIFT]}''')
   assert 0<dest[1]<844,(level,expanded,dest)
   send('touchStart',x,y)
   # 5段階（1.0.2）ではピースが大きくなり、折りたたみトレイは横スクロールする。
   # 盤面へ運ぶ操作は上方向が主なので、上方向優先のジェスチャーでドラッグが始まる。
   send('touchMove',x+2,y-12);page.wait_for_timeout(35)
   assert page.evaluate('game.drag?.active'),(level,expanded,'start')
   for j in range(1,11):send('touchMove',x+2+(dest[0]-x-2)*j/10,y-12+(dest[1]-y+12)*j/10)
   page.wait_for_timeout(50)
   if expanded and level==1:page.screenshot(path=str(OUT/'expanded-drag.png'))
   assert page.evaluate('game.drag?.active&&game.hover!==null'),(level,expanded,'move')
   send('touchEnd');assert page.evaluate('!!game.pieces[0].at'),(level,expanded,dest)
   if expanded and level==1:page.screenshot(path=str(OUT/'expanded-placed.png'))
   page.locator('#undo').click();assert page.evaluate('!game.pieces[0].at'),(level,expanded,page.evaluate('JSON.stringify({at:game.pieces[0].at,history:game.history.length,completed:game.completed})'))
 # Large expanded tray can scroll using its reserved whitespace, without selecting a piece.
 page.evaluate('start([...catalogStages].sort((a,b)=>b.solution.length-a.solution.length)[0])');page.locator('#tray-expand').click();tray=page.locator('#tray');tray.scroll_into_view_if_needed();box=tray.bounding_box();assert tray.evaluate('e=>e.scrollHeight>e.clientHeight'),tray.evaluate('e=>[e.className,e.scrollHeight,e.clientHeight,e.children.length]')
 x=box['x']+box['width']-13;y=box['y']+box['height']-22
 send('touchStart',x,y)
 for j in range(1,8):send('touchMove',x,y-j*15)
 send('touchEnd');page.wait_for_timeout(150);assert tray.evaluate('e=>e.scrollTop>0');assert page.evaluate('!game.drag')
 assert not errors,errors
 print('PASS: 3.8-second opening, skip, real home image, bottom share, native bridge mock, web fallback, fixed settings, six touch drags (collapsed/expanded EASY/NORMAL/HARD), expanded whitespace scroll')
 b.close()

