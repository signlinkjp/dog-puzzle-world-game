"""Local Chromium regression, with native entitlement messages simulated, not a StoreKit test."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import re,base64,json,os
D=Path(__file__).resolve().parent.parent/'dist'
html=(D/'index.html').read_text();html=re.sub(r'<link[^>]+rel="(?:manifest|icon)"[^>]*>','',html);html=re.sub(r'<link rel="stylesheet" href="[^"]+">',lambda m:'<style>'+(D/'style.css').read_text()+'</style>',html);html=re.sub(r'<script defer src="([^"?]+)(?:\?[^" ]+)?"></script>',lambda m:'<script>'+(D/m[1]).read_text().replace('</script','<\\/script')+'</script>',html)
head,body=html.split('</head>',1);scripts=re.findall(r'<script>.*?</script>',head,re.S);head=re.sub(r'<script>.*?</script>','',head,flags=re.S)
assetmap={f.name:'data:image/webp;base64,'+base64.b64encode(f.read_bytes()).decode() for f in D.glob('portrait-shiba-*.webp')}
assetmap.update({f.name:'data:image/webp;base64,'+base64.b64encode(f.read_bytes()).decode() for f in D.glob('portrait-dog-stage-0-5-*.webp')})
assetmap['icon.svg']='data:image/svg+xml;base64,'+base64.b64encode((D/'icon.svg').read_bytes()).decode()
adapter='<script>const mem={};Object.defineProperty(window,"localStorage",{value:{getItem:k=>mem[k]??null,setItem:(k,v)=>mem[k]=String(v)}});const assets='+json.dumps(assetmap)+';const d=Object.getOwnPropertyDescriptor(HTMLImageElement.prototype,"src");Object.defineProperty(HTMLImageElement.prototype,"src",{get:d.get,set(v){d.set.call(this,assets[v]||v)}});</script>'
html=head+'</head>'+body.replace('</body>',adapter+''.join(scripts)+'</body>')
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage']); c=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,locale='ja-JP',service_workers='block'); page=c.new_page();page.set_default_timeout(5000); errs=[];page.on('pageerror',lambda e:errs.append(str(e)))
 page.set_content(html,wait_until='domcontentloaded');page.locator('.opening-skip').click();assert page.evaluate('breeds.length===100&&regions.flatMap(r=>r[2]).length===100')
 result=page.evaluate('''async()=>{const failures=[];let n=0;for(const w of [0,1,2])for(let lang=0;lang<12;lang++){save.settings.size=w;save.settings.lang=lang;for(const s of ['home','play','map','book','collection','park','pent','challenge','badges','daily','quiz','settings','pro']){try{show(s);n++;const sw=document.documentElement.scrollWidth,cw=document.documentElement.clientWidth;if(sw>cw+2)failures.push([w,lang,s,sw,cw]);}catch(e){failures.push([w,lang,s,e.message]);}}await new Promise(r=>setTimeout(r,0));}return {n,failures}}''');print('Screens:',result,flush=True);assert not result['failures'],result
 page.evaluate("save.settings.lang=0;save.settings.size=0;show('play-dog',19)")
 assert page.locator('button').filter(has_text='PRO ·').count()==3
 assert page.locator('button').filter(has_text='中級 ·').count()==2
 page.locator('button').filter(has_text='PRO ·').first.click();assert page.evaluate("page==='pro'&&game===null")
 page.evaluate("show('play-dog',0)")
 assert page.locator('button').filter(has_text='PRO ·').count()==3
 page.locator('button').filter(has_text='PRO ·').first.click();assert page.evaluate("page==='pro'&&game===null")
 # All native bridge messages are captured, and only mock verified entitlement unlocks.
 page.evaluate("window.DOG_NATIVE={};window.messages=[];window.webkit={messageHandlers:{dogPuzzle:{postMessage:m=>messages.push(m)}}};window.dogProState({entitled:false,price:'¥300',version:'1.0.0',build:'4'});")
 page.get_by_role('button',name='Proを購入 · ¥300',exact=True).click();assert page.evaluate("messages.at(-1).action==='proPurchase'")
 page.get_by_role('button',name='購入を復元',exact=True).click();assert page.evaluate("messages.at(-1).action==='proRestore'")
 page.evaluate("window.dogProState({entitled:true,price:'¥300',result:'success',version:'1.0.0',build:'4'})")
 assert page.get_by_text('購入済み',exact=True).count()>=1
 page.evaluate("window.DOG_NATIVE=undefined;save.settings.motion=true;start(catalogStages.find(s=>difficulty(s)===2))")
 # A real wrong-color move via the production place() path must fail.
 wrong=page.evaluate('''()=>{const s=game.stage;for(let i=0;i<game.pieces.length;i++){const p=game.pieces[i];for(let o=1;o<8;o++){applyOrientation(s,p,i,o);for(let x=0;x<s.w;x++)for(let y=0;y<s.h;y++)if(valid(p.cells,x,y,game.mask,new Map())&&!colorMatches(s,p,x,y,game.mask))return {accepted:place(i,[x,y]),at:p.at};}}return null}''');assert wrong and wrong['accepted'] is False and wrong['at'] is None,wrong
 page.evaluate('''()=>{const s=game.stage;for(let i=0;i<s.solution.length;i++){const pts=s.solution[i][1];applyOrientation(s,game.pieces[i],i,0);if(!place(i,[Math.min(...pts.map(p=>p[0])),Math.min(...pts.map(p=>p[1]))]))throw Error('correct placement rejected');}if(!game.completed||!save.clears[s.id])throw Error('clear failed');}''')
 page.wait_for_function("document.querySelector('#celebrate[open] img.dog-portrait')?.naturalWidth>0")
 page.locator('#celebrate button.primary').click();page.wait_for_function("document.querySelector('.detail .portrait-media img')?.naturalWidth>0")
 page.evaluate("save.clears['0-5']=true;persist();show('collection-dog',0)");assert page.locator('.card[data-stage-id="0-5"]').count()==1
 page.evaluate("show('play-dog',0)");assert page.get_by_text('旧ステージ',exact=False).count()==0
 page.evaluate("proState.entitled=false;show('settings')");page.get_by_text('遊び方・操作方法',exact=True).click();assert page.get_by_text('ヒントは回数無制限で、ピースの正解位置を示します。配置は自分で行います。',exact=True).is_visible()
 page.evaluate("proState.entitled=true;start(catalogStages.find(s=>s.dog===99&&s.pose===2))")
 page.evaluate("""()=>{const s=game.stage;for(let i=0;i<s.solution.length;i++){const pts=s.solution[i][1];applyOrientation(s,game.pieces[i],i,0);if(!place(i,[Math.min(...pts.map(p=>p[0])),Math.min(...pts.map(p=>p[1]))]))throw Error('correct placement rejected');}if(!game.completed||!save.clears[s.id])throw Error('new clear failed');}""")
 assert not errs,errs
 print('PASS: 100-breed region catalog / Pro entry / purchase and restore bridge simulation / gate / wrong-color rejection and correct completion / reward photo / old gallery / help settings',flush=True)
 b.close()
