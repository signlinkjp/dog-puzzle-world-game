"""Exercise the packaged Web app on localhost, including an offline reload."""
import functools, http.server, json, os, pathlib, threading, time
from playwright.sync_api import sync_playwright

root = pathlib.Path(__file__).resolve().parents[1]
out = root / 'docs/no015'
out.mkdir(exist_ok=True)
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root/'dist')))
threading.Thread(target=server.serve_forever,daemon=True).start()
url='http://127.0.0.1:'+str(server.server_port)+'/'
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage'])
    ctx=browser.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
    page=ctx.new_page()
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(url)
    page.locator('.opening-skip').click()
    page.wait_for_function('!!navigator.serviceWorker.controller',timeout=90000)
    page.screenshot(path=out/'home.png')
    dev=ctx.new_cdp_session(page)
    dev.send('Performance.enable')
    results={'browser':browser.version,'viewport':'390x844','layoutSamples':0,'overflow':[]}
    for size in range(3):
        for lang in range(12):
            result=page.evaluate("""([size,lang])=>{
                save.settings.size=size;save.settings.lang=lang;
                let misses=[];
                const screens=[['home'],['play'],['book'],['collection'],['map'],['map-region',1],['park'],['pent'],['challenge'],['badges'],['daily'],['quiz'],['settings'],['pro'],['play-dog',99],['book-dog',99]];
                for(const [key,id] of screens){
                    show(key,id??0);
                    const el=document.scrollingElement;
                    if(el.scrollWidth>el.clientWidth+2)misses.push(key+': width');
                    el.scrollTop=el.scrollHeight;
                    if(el.scrollHeight>el.clientHeight+2&&el.scrollTop+el.clientHeight<el.scrollHeight-3)misses.push(key+': scroll');
                    el.scrollTop=0;
                }
                return [misses,screens.length];
            }""",[size,lang])
            results['layoutSamples']+=result[1]
            results['overflow'] += [(size,lang,s) for s in result[0]]
    page.evaluate("save.settings.lang=0;save.settings.size=0;show('pro')")
    page.screenshot(path=out/'pro.png')
    page.evaluate("show('play-dog',99)")
    page.screenshot(path=out/'last-breed.png')
    results['proStandingRewards']=page.evaluate("""()=>{
        save.settings.motion=true;proState.entitled=true;
        let count=0;
        for(const s of catalogStages.filter(s=>s.dog>=19&&s.difficulty===1)){
          start(s);
          for(let i=0;i<s.solution.length;i++){
            const pts=s.solution[i][1];
            applyOrientation(s,game.pieces[i],i,0);
            if(!place(i,[Math.min(...pts.map(p=>p[0])),Math.min(...pts.map(p=>p[1]))]))throw Error(s.id);
          }
          if(!game.completed||!save.clears[s.id]||!document.querySelector('#celebrate[open] img'))throw Error(s.id);
          document.querySelector('#celebrate').close();count++;
        }
        return count;
    }""")
    assert results['proStandingRewards']==81
    results['heapBytes']=dev.send('Runtime.getHeapUsage')
    ctx.set_offline(True)
    page.reload()
    page.wait_for_function("document.querySelector('#brand') && typeof show === 'function'")
    results['offlineImageLoad']=page.evaluate("""async()=>{
      const begin=performance.now(); let decoded=0;
      for(const s of Object.values(DOG_PORTRAITS)) for(const key of ['thumb','full']){
        const im=new Image(); im.src=s[key]; await im.decode(); decoded++;
        if(im.naturalWidth!==(key==='thumb'?320:1024))throw Error(s[key]);im.src='';
      }
      return {decoded,elapsedMs:Math.round(performance.now()-begin)};
    }""")
    results['pageErrors']=errors
    (out/'browser.json').write_text(json.dumps(results,indent=2))
    print(results,flush=True)
    assert not errors and not results['overflow']
    browser.close()
server.shutdown()
