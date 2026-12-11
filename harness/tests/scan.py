import asyncio,os,sys,json,time
from playwright.async_api import async_playwright
P=os.environ.get('HTTPS_PROXY');ROOT=sys.argv[1] if len(sys.argv)>1 else 'https://iikhyun0483-byte.github.io/whale-event/'
OUT='/tmp/gw-harness'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox',f'--proxy-server={P}'])
    res=[]
    for W,H in ((1440,900),(390,844)):
      c=await b.new_context(viewport={'width':W,'height':H});await c.add_init_script("localStorage.setItem('gw_me',JSON.stringify('[시험] 점검'))")
      A=await c.new_page();ev={'pe':[],'ce':[],'net':[]}
      A.on('pageerror',lambda e:ev['pe'].append(str(e)[:200]))
      A.on('console',lambda m:ev['ce'].append(m.text[:200]) if m.type=='error' else None)
      A.on('response',lambda r:ev['net'].append(f'{r.status} {r.url[:120]}') if r.status>=400 and 'favicon' not in r.url else None)
      await A.goto(ROOT+'gorae-ware.html#/home');await A.wait_for_function("typeof D==='object'&&D.members&&D.members.length>0",timeout=90000)
      routes=await A.evaluate("MENU.flatMap(g=>g[1].map(x=>({r:x[0],n:x[1],g:g[0]})))")
      extra=[{'r':'sup/고래몰','n':'수입사별 상품 · 고래몰','g':'하위'},{'r':'collect/dec-2026','n':'12월 행사 취합 상세','g':'하위'},{'r':'partners/공지','n':'거래처 공지','g':'하위'},{'r':'search','n':'검색','g':'하위'}]
      for it in routes+extra:
        for k in ev:ev[k].clear()
        t0=time.time()
        await A.evaluate(f"location.hash='#/{it['r']}'")
        try:
          await A.wait_for_function("(()=>{const v=document.querySelector('#view');return v&&v.innerText.trim().length>20&&!v.querySelector('.skeleton')})()",timeout=30000);ok=True
        except Exception: ok=False
        await A.wait_for_timeout(1200);dt=round(time.time()-t0,1)
        info=await A.evaluate("""(()=>{const v=document.querySelector('#view');const t=v?v.innerText:'';const btns=[...v.querySelectorAll('button,a.btn,[role=button]')].filter(b=>b.offsetParent).map(b=>(b.innerText||b.getAttribute('aria-label')||'').trim().slice(0,30)).filter(Boolean);
          const inputs=[...v.querySelectorAll('input,select,textarea')].filter(b=>b.offsetParent).length;
          return{h1:(v.querySelector('h1')||{}).innerText||'',len:t.length,btns:[...new Set(btns)].slice(0,40),nb:btns.length,inputs,errs:(t.match(/[^\\n]*(못했어요|오류|실패|에러|Error|undefined|NaN|null)[^\\n]*/g)||[]).slice(0,5),need:(t.match(/[^\\n]*(자료 수집 필요|개발 중|자료 필요)[^\\n]*/g)||[]).slice(0,3),sw:document.documentElement.scrollWidth,
          crumb:(document.querySelector('.crumb,#crumb')||{}).innerText||''}})()""")
        name=f"{it['r'].replace('/','_')}_{W}.png"
        try: await A.screenshot(path=f'{OUT}/shots/{name}',full_page=(W==1440))
        except Exception: pass
        res.append({**it,'W':W,'ok':ok,'sec':dt,**info,'pe':list(ev['pe']),'ce':list(ev['ce'])[:4],'net':list(ev['net'])[:4],'shot':name})
        print(W,it['r'],'OK' if ok else 'NOLOAD',dt,'s',info['h1'][:20],'btn',info['nb'],'err',len(ev['pe']),len(info['errs']),'sw',info['sw'],flush=True)
      await c.close()
    json.dump(res,open(f'{OUT}/scan.json','w'),ensure_ascii=False,indent=1)
    IFR={'settle','insight','sales','chat'}  # 화면 안 화면(별도 페이지)은 글자 수 판정에서 뺀다
    good=[x for x in res if (x['ok'] or x['r'] in IFR) and not x['pe'] and x['sw']<=x['W']+1]
    for x in res:
      if x not in good:print('FAIL',x['W'],x['r'],x['ok'],x['pe'][:1],x['sw'])
    print('TOTAL',len(good),'/',len(res))
asyncio.run(main())
