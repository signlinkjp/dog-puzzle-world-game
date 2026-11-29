import os
"""Browser smoke with inlined local assets and simulated storage (not a native iPhone test)."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os, re, base64, json
root=Path(__file__).resolve().parent.parent/'dist'
html=(root/'index.html').read_text()
html=re.sub(r'<link[^>]+rel="(?:manifest|icon)"[^>]*>','',html)
html=re.sub(r'<link rel="stylesheet" href="[^"]+">',lambda m:'<style>'+ (root/'style.css').read_text()+'</style>',html)
html=re.sub(r'<script defer src="([^"?]+)(?:\?[^" ]+)?"></script>',lambda m:'<script>'+ (root/m[1]).read_text().replace('</script','<\\/script')+'</script>',html)
head,body=html.split('</head>',1)
scripts=re.findall(r'<script>.*?</script>',head,re.S);head=re.sub(r'<script>.*?</script>','',head,flags=re.S)
assetmap={f.name:'data:image/webp;base64,'+base64.b64encode(f.read_bytes()).decode() for f in root.glob('*.webp')}
assetmap['icon.svg']='data:image/svg+xml;base64,'+base64.b64encode((root/'icon.svg').read_bytes()).decode()
adapter='<script>const mem={};Object.defineProperty(window,"localStorage",{value:{getItem:k=>mem[k]??null,setItem:(k,v)=>mem[k]=String(v),removeItem:k=>delete mem[k]}});const assets='+json.dumps(assetmap)+';const d=Object.getOwnPropertyDescriptor(HTMLImageElement.prototype,"src");Object.defineProperty(HTMLImageElement.prototype,"src",{get:d.get,set(v){d.set.call(this,assets[v]||v)}});</script>'
html=head+'</head>'+body.replace('</body>',adapter+''.join(scripts)+'</body>')
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM',os.environ.get('CHROMIUM_PATH','/usr/bin/chromium')),args=['--no-sandbox','--disable-dev-shm-usage'])
    page=b.new_page(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True,locale='ja-JP')
    page.set_default_timeout(7000)
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(html,wait_until='load',timeout=25000);page.evaluate("document.querySelectorAll('dialog[open]').forEach(d=>d.close());save.settings.lang=0;save.settings.motion=false;start(stages[0])")
    # Real tap/drag interaction: choose a piece, rotate via UI, then tap the solution anchor.
    page.locator('#tray [data-piece="0"]').tap()
    for _ in range(4):
        if page.evaluate('game.pieces[0].orientation===0'): break
        page.locator('#rotate').tap()
    assert page.evaluate('game.pieces[0].orientation===0')
    pos=page.evaluate('''()=>{const pts=game.stage.solution[0][1],g=game.geom,r=$('board').getBoundingClientRect();return [r.x+g.x0+(Math.min(...pts.map(p=>p[0]))+.5)*g.cell,r.y+g.y0+(Math.min(...pts.map(p=>p[1]))+.5)*g.cell]}''')
    page.touchscreen.tap(*pos);assert page.evaluate('game.pieces[0].at!==null')
    page.locator('#undo').tap();assert page.evaluate('game.pieces[0].at===null')
    # Use real placement code to complete, then challenge the animation lock synchronously.
    page.evaluate('''()=>{const s=game.stage;for(let i=0;i<s.solution.length;i++){const pts=s.solution[i][1];applyOrientation(s,game.pieces[i],i,0);if(!place(i,[Math.min(...pts.map(p=>p[0])),Math.min(...pts.map(p=>p[1]))]))throw Error('place '+i);}const before=JSON.stringify(game.pieces);undo();remove();restart();hint();transform('rotate');if(JSON.stringify(game.pieces)!==before||!game.completed||!save.clears[s.id])throw Error('completion lock');}''')
    assert page.locator('#undo').is_disabled() and page.locator('#reset').is_disabled()
    page.wait_for_function("document.querySelector('#celebrate[open] img.dog-portrait')?.naturalWidth>0")
    page.locator('#celebrate .portrait-open').click();page.wait_for_function("document.querySelector('.portrait-viewer img')?.naturalWidth>0")
    page.locator('.portrait-viewer button').last.click();assert page.locator('.portrait-viewport.zoomed').count()==1
    page.locator('.portrait-viewer button').first.click()
    page.locator('#celebrate button.primary').click();page.wait_for_function("document.querySelector('.detail .portrait-media img')?.naturalWidth>0")
    page.evaluate("save=JSON.parse(localStorage.getItem('dog-puzzle-world-v1'));show('collection-dog',0)")
    page.wait_for_function("document.querySelector('.card[data-stage-id=\"0-0\"] img')?.naturalWidth>0")
    assert page.evaluate('save.clears[stages[0].id]')
    # Decode representative original WebP assets via browser data URLs.
    n=page.evaluate('''async()=>{let n=0;for(const s of stages.filter((s,i)=>i===0||s.id==="18-1-sable-gray"||s.pose===1&&s.coat==="classic")){for(const size of ['thumb','full']){const im=portraitImage(s,size);im.loading='eager';try{await im.decode()}catch(e){throw Error(s.id+' '+size+' '+e.message)}if(!im.naturalWidth)throw Error(s.id);n++;}}return n}''')
    print('Representative browser decodes:',n,flush=True)
    assert n>0
    assert not errors,errors
    print('PASS: real touch selection/rotation/tap placement/undo, completion lock, animated reward, full-screen zoom, book, collection after storage restore, representative inline image decodes')
    b.close()

