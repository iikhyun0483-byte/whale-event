import asyncio,os,sys
from playwright.async_api import async_playwright
P=os.environ.get('HTTPS_PROXY');ROOT=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8790/'
R=[]
def check(n,ok,info=''):R.append(ok);print('PASS' if ok else 'FAIL',n,'|',str(info)[:220],flush=True)
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox',f'--proxy-server={P}','--proxy-bypass-list=127.0.0.1'])
    for W,th in ((1440,'light'),(390,'light'),(390,'dark')):
      c=await b.new_context(viewport={'width':W,'height':900},color_scheme=th);await c.grant_permissions(['clipboard-read','clipboard-write'])
      await c.add_init_script("localStorage.setItem('gw_me',JSON.stringify('[시험] 점검'));if(!sessionStorage.getItem('clr')){['gw_tgrp','gw_tb','gw_tmode','gw_ts_계절','gw_ts_분기'].forEach(k=>localStorage.removeItem(k));sessionStorage.setItem('clr','1')}")
      pg=await c.new_page();err=[];pg.on('pageerror',lambda e:err.append(str(e)))
      tag=f'[{W} {th}]'
      await pg.goto(ROOT+'gorae-ware.html#/trend');await pg.wait_for_selector('#view h1:has-text("인기 상품")',timeout=90000)
      await pg.wait_for_selector('[data-ts]',timeout=30000)
      n=await pg.locator('.tbl table').first.locator('tbody tr').count();check(tag+' 계절별 순위 20줄',n==20,n)
      sel=await pg.locator('[data-ts][aria-selected=true]').inner_text();check(tag+' 지금 계절(겨울) 먼저 보임',sel.startswith('겨울'),sel)
      sw=await pg.evaluate('document.documentElement.scrollWidth');check(tag+' 가로 넘침 없음',sw<=W,sw)
      if W==1440:
        await pg.click('[data-ts="1"]');await pg.wait_for_timeout(300);t=await pg.locator('.tbl tbody').first.inner_text();check('여름 탭 바꾸기',('여름' in await pg.locator('[data-ts][aria-selected=true]').inner_text()),t[:60])
        await pg.click('[data-tmode="분기"]');await pg.wait_for_timeout(300);check('분기별로 바꾸기',await pg.locator('[data-ts]').first.inner_text()!='' and '1분기' in await pg.locator('.tabs-line').first.inner_text())
        await pg.click('[data-tb="v"]');await pg.wait_for_timeout(300);t=await pg.locator('.tbl tbody').first.inner_text();check('실매출 기준으로 바꾸기','원' in t,t[:80])
        await pg.click('[data-tg="안주"]');await pg.wait_for_selector('h2:has-text("안주")',timeout=10000);t=await pg.locator('.tbl tbody').first.inner_text()
        check('안주만 보기 (요청 360)',pg.url.endswith('#/trend/%EC%95%88%EC%A3%BC') and '안주' in t,pg.url[-30:])
        rows=await pg.locator('details.row').count();check('달마다 행사 추천 12개월',rows==12,rows)
        op=await pg.locator('details.row[open]').count();check('이번 달 추천이 열려 있음',op==1,op)
        await pg.click('[data-tg=""]');await pg.wait_for_timeout(500)
        first=await pg.locator('details.row').first.inner_text();check('12월 추천 내용',('12월' in first and '크리스마스' in first and '추천 행사' in first),first[:160])
        await pg.locator('details.row[open] [data-tcopy]').click();await pg.wait_for_timeout(600);clip=await pg.evaluate('navigator.clipboard.readText()');check('행사 안내 복사',('행사 추천' in clip and '1.' in clip),clip[:100])
        pk=await pg.locator('h2:has-text("우리 매장에 없는")+.tbl tbody tr').count();no=await pg.locator('h2:has-text("우리 매장에 없는")+.tbl tbody').inner_text()
        check('밖의 인기 상품 표 (판매 기록 없음 표시)',pk>=15 and '판매 기록 없음' in no,pk)
        lk=await pg.locator('h2:has-text("우리 매장에 없는")+.tbl a').first.get_attribute('href');check('근거 링크',lk.startswith('https://'),lk)
        bars=await pg.locator('[role=img] > div').count();check('월별 추이 막대 (2024.01~2026.11 = 35달)',bars==35,bars)
        await pg.reload();await pg.wait_for_selector('[data-ts]',timeout=60000);check('새로 열어도 고른 기준 유지',await pg.locator('[data-tb="v"][aria-checked=true]').count()==1)
        await pg.screenshot(path='/tmp/gw-harness/trend_1440.png',full_page=True)
      else:
        await pg.screenshot(path=f'/tmp/gw-harness/trend_390_{th}.png',full_page=False)
      # 접근성: 버튼 높이
      small=await pg.evaluate("[...document.querySelectorAll('#view button,#view summary')].filter(e=>e.offsetParent&&e.getBoundingClientRect().height<40).map(e=>e.innerText.slice(0,20))")
      check(tag+' 누르는 곳 40px 이상',not small,small[:5])
      check(tag+' 화면 오류 없음',not err,err[:2])
      await c.close()
    print('TOTAL',sum(R),'/',len(R))
asyncio.run(main())
