import asyncio,os,sys,json
from playwright.async_api import async_playwright
P=os.environ.get('HTTPS_PROXY');ROOT=sys.argv[1] if len(sys.argv)>1 else 'https://iikhyun0483-byte.github.io/whale-event/'
async def main():
  async with async_playwright() as p:
    a=['--no-sandbox',f'--proxy-server={P}','--proxy-bypass-list=127.0.0.1']
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=a);R=[]
    for W,th in ((1440,'light'),(390,'light'),(1440,'dark')):
      c=await b.new_context(viewport={'width':W,'height':900},color_scheme=th);pg=await c.new_page()
      await pg.add_init_script(f"localStorage.setItem('gw_theme','{th}')")
      await pg.goto(ROOT+'gorae-ware.html#/ceo');await pg.wait_for_selector('.mandal .md-c',timeout=90000);await pg.wait_for_timeout(1500)
      if th=='dark': await pg.evaluate("document.documentElement.dataset.theme='dark'");await pg.wait_for_timeout(300)
      r=await pg.evaluate("""(()=>{const cs=[...document.querySelectorAll('.mandal .md-c')];const bg=e=>getComputedStyle(e).backgroundColor;
        const surf=getComputedStyle(document.querySelector('.mandal .md-c[data-ma]')).backgroundColor;
        const acts=cs.filter(e=>e.hasAttribute('data-ma'));const goals=cs.filter(e=>e.classList.contains('md-goal'));const vis=cs.filter(e=>e.classList.contains('md-vision'));
        const gcol={};goals.forEach(e=>{const k=[...e.classList].find(x=>/^k\\d$/.test(x));(gcol[k]=gcol[k]||new Set()).add(bg(e))});
        return{cells:cs.length,acts:acts.length,actColors:[...new Set(acts.map(bg))].length,goals:goals.length,goalKinds:Object.keys(gcol).length,goalPairSame:Object.values(gcol).every(s=>s.size===1),goalDistinct:new Set(Object.values(gcol).map(s=>[...s][0])).size,vision:vis.length,visionDiff:vis.length&&bg(vis[0])!==surf&&!Object.values(gcol).some(s=>s.has(bg(vis[0]))),sw:document.documentElement.scrollWidth}})()""")
      await pg.screenshot(path=f'/tmp/gw-harness/col_{W}_{th}.png',full_page=False) if W==390 else await pg.locator('.mandal').screenshot(path=f'/tmp/gw-harness/col_{W}_{th}.png')
      ok=r['cells']==81 and r['acts']==64 and r['actColors']==1 and r['goals']==16 and r['goalKinds']==8 and r['goalPairSame'] and r['goalDistinct']==1 and r['vision']==1 and r['visionDiff'] and r['sw']<=W
      R.append(ok);print(W,th,'PASS' if ok else 'FAIL',r)
      await c.close()
    print('TOTAL',sum(R),'/',len(R))
asyncio.run(main())
