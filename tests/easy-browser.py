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

 page.screenshot(path=str(OUT/'easy.png'))
 page.evaluate("hint()")
 assert page.evaluate('game.hint!==null&&game.pieces.every(p=>!p.at)')
 page.screenshot(path=str(OUT/'easy-hint.png'))
 page.evaluate("proState.entitled=true;start(catalogStages.find(s=>difficulty(s)===1))")
 page.screenshot(path=str(OUT/'normal.png'))
 assert page.evaluate("neutralDifficulty(game.stage)&&!document.querySelector('[data-filter=color]')")
 before=page.evaluate('JSON.stringify(game.pieces)');page.evaluate('hint()');assert page.evaluate('JSON.stringify(game.pieces)')==before
 assert page.evaluate('game.hint!==null');page.screenshot(path=str(OUT/'normal-hint.png'))
 page.evaluate("proState.entitled=true;start(catalogStages.find(s=>difficulty(s)===2))")
 assert page.evaluate("!neutralDifficulty(game.stage)&&!!document.querySelector('[data-filter=color]')")
 page.screenshot(path=str(OUT/'hard.png'))
 page.evaluate('hint()');assert page.evaluate('game.hint!==null&&game.pieces[game.selected].orientation===0&&game.pieces.every(p=>!p.at)')
 assert not errors,errors
 print('PASS: browser EASY/NORMAL/HARD, neutral color filters, hints, no auto placement')
 b.close()
