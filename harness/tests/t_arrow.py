import asyncio,os,sys
from playwright.async_api import async_playwright
P=os.environ.get('HTTPS_PROXY');ROOT=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8790/'
JS="""(()=>{const out=[];document.querySelectorAll('.mandal .md-dir').forEach(a=>{const c=a.parentElement,s=c.querySelector('span');const r=document.createRange();r.selectNodeContents(s);
 const A=a.getBoundingClientRect();const rs=[...r.getClientRects()];const C=c.getBoundingClientRect();
 const hit=rs.some(t=>!(t.right<=A.left||t.left>=A.right||t.bottom<=A.top||t.top>=A.bottom));
 const inside=A.left>=C.left-1&&A.right<=C.right+1&&A.top>=C.top-1&&A.bottom<=C.bottom+1;
 const words=s.innerText.split(/[\\s·]+/).filter(Boolean);const m=document.createElement('span');m.style.cssText='position:absolute;visibility:hidden;white-space:nowrap;font:'+getComputedStyle(s).font+';letter-spacing:'+getComputedStyle(s).letterSpacing;document.body.appendChild(m);const cw=s.getBoundingClientRect().width;const broken=words.filter(w=>{m.textContent=w;return m.getBoundingClientRect().width>cw+0.5});m.remove();const clip=broken.length>0;out.push({t:s.innerText.replace(/\\n/g,''),hit,inside,clip})});return out})()"""
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox',f'--proxy-server={P}','--proxy-bypass-list=127.0.0.1']);T=0;N=0
    for W in (320,360,390,412,768,1440):
      c=await b.new_context(viewport={'width':W,'height':900});pg=await c.new_page()
      await pg.goto(ROOT+'gorae-ware.html#/ceo');await pg.wait_for_selector('.mandal .md-dir',state='attached',timeout=90000);await pg.wait_for_timeout(1500)
      r=await pg.evaluate(JS);bad=[x for x in r if x['hit'] or not x['inside'] or x['clip']]
      sw=await pg.evaluate('document.documentElement.scrollWidth')
      ok=len(r)==8 and not bad and sw<=W;N+=1;T+=ok;print(W,'PASS' if ok else 'FAIL',len(r),bad,sw)
      if W in (390,360): await pg.locator('.mandal').screenshot(path=f'/tmp/gw-harness/arrow_{W}.png')
      await c.close()
    print('TOTAL',T,'/',N)
asyncio.run(main())
