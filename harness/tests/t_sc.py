import asyncio,os,sys,time
TT='[시험] 쇼카드 점검 '+time.strftime('%H%M%S')
from playwright.async_api import async_playwright
P=os.environ.get('HTTPS_PROXY');ROOT=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8790/'
R=[]
def check(n,ok,info=''):R.append(ok);print('PASS' if ok else 'FAIL',n,'|',str(info)[:200],flush=True)
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox',f'--proxy-server={P}','--proxy-bypass-list=127.0.0.1'])
    c=await b.new_context(viewport={'width':390,'height':844});await c.grant_permissions(['clipboard-read','clipboard-write'])
    await c.add_init_script("localStorage.setItem('gw_me',JSON.stringify('[시험] 점검'))")
    pg=await c.new_page();err=[];pg.on('pageerror',lambda e:err.append(str(e)))
    await pg.goto(ROOT+'gorae-ware.html#/showcard');await pg.wait_for_selector('#scNew',timeout=90000)
    await pg.click('#scNew');await pg.fill('.modal [name=title]',TT);await pg.fill('.modal [name=due]','2026-12-20');await pg.click('.modal [data-r=ok]')
    await pg.wait_for_selector('section.sec h2:has-text("'+TT+'")',timeout=20000);sb=await pg.locator('section.sec',has=pg.locator('h2:has-text("'+TT+'")')).inner_text();check('1. 회차 만들기 (배송 한가람주류 기본)','한가람주류' in sb,sb[:150])
    sec=pg.locator('section.sec',has=pg.locator('h2:has-text("'+TT+'")'))
    await sec.locator('[data-scadd]').click();await pg.fill('#piQ','[시험] 아사히 500ml캔');await pg.wait_for_selector('[data-free]',timeout=20000);nm=await pg.locator('[data-free]').inner_text();await pg.locator('[data-free]').click()
    await pg.wait_for_selector('.modal [name=per_store]');await pg.fill('.modal [name=per_store]','2');await pg.click('.modal [data-r=ok]')
    await pg.wait_for_function("t=>[...document.querySelectorAll('section.sec')].some(s=>s.innerText.includes(t)&&s.querySelector('tr[data-open=scl]'))",arg=TT,timeout=20000);check('2. 쇼카드 종류(상품) 고르기',True,nm.split('\n')[0])
    steps=['업체에 참여 요청 보냄','업체가 참여 확정','본사에 쇼카드 도착']
    for st in steps:
      await sec.locator('tr[data-open=scl]').first.click();await pg.wait_for_selector('#slNext',timeout=15000);t=await pg.inner_text('#slNext')
      if st=='업체에 참여 요청 보냄':
        await pg.click('#slCopy');await pg.wait_for_timeout(500);clip=await pg.evaluate('navigator.clipboard.readText()');check('업체 요청 문구에 업체 부담·한가람 배송',('업체 부담' in clip and '한가람' in clip and '2장' in clip or '× 2장' in clip),clip[:120])
      check(f'다음 단계 버튼: {st}',st in t,t)
      await pg.click('#slNext');await pg.wait_for_timeout(1500)
      if await pg.locator('.modal [data-r=ok]').count():
        if await pg.locator('.modal [name=sup]').count():await pg.fill('.modal [name=sup]','[시험] 업체')
        await pg.click('.modal [data-r=ok]')
      await pg.wait_for_timeout(2000)
      await pg.screenshot(path='/tmp/gw-harness/sc_step.png')
      if await pg.locator('.drawer.on, .drawer[open]').count(): await pg.keyboard.press('Escape')
    sec=pg.locator('section.sec',has=pg.locator('h2:has-text("'+TT+'")'))
    txt=await sec.inner_text();check('3. 참여 확정 → 본사 입고 기록',('본사 입고' in txt),txt[:200])
    await sec.locator('[data-scship]').click();await pg.wait_for_selector('.modal [name=b]');await pg.uncheck('.modal [name=b]');hc=await pg.locator('.modal [name=h]').count();lab=await pg.locator('.modal').inner_text();check('한가람주류 창구로 배송 요청 선택지',hc==1 and '한가람주류' in lab,lab[-80:]);await pg.uncheck('.modal [name=h]');await pg.click('.modal [data-r=ok]');await pg.wait_for_timeout(2500)
    sec=pg.locator('section.sec',has=pg.locator('h2:has-text("'+TT+'")'));txt=await sec.inner_text()
    check('4. 한가람 출고',('출고 1' in txt or '출고' in txt) and 'data-scship' not in await sec.inner_html(),txt[:200])
    await sec.locator('tr[data-open=scl]').first.click();await pg.wait_for_selector('#slNext');t=await pg.inner_text('#slNext');check('5. 매장 도착 확인 버튼',('매장 도착' in t),t);await pg.click('#slNext');await pg.wait_for_timeout(2000)
    sec=pg.locator('section.sec',has=pg.locator('h2:has-text("'+TT+'")'));txt=await sec.inner_text();check('5. 매장 도착까지 기록',('매장 도착' in txt),txt[:250])
    await pg.screenshot(path='/tmp/gw-harness/sc_390.png',full_page=False)
    check('화면 오류 없음',not err,err[:2])
    print('TOTAL',sum(R),'/',len(R))
asyncio.run(main())
