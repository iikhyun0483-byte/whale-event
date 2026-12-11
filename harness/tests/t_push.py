import asyncio,os,sys
from playwright.async_api import async_playwright
P=os.environ.get('HTTPS_PROXY');ROOT=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8790/'
R=[]
def check(n,ok,info=''):R.append(ok);print('PASS' if ok else 'FAIL',n,'|',str(info)[:200],flush=True)
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox',f'--proxy-server={P}','--proxy-bypass-list=127.0.0.1'])
    for perm,W in (('prompt',390),('denied',390),('prompt',1440)):
      c=await b.new_context(viewport={'width':W,'height':844},user_agent='Mozilla/5.0 (Linux; Android 14; SM-S911N) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36' if W==390 else None)
      await c.add_init_script("localStorage.setItem('gw_me',JSON.stringify('[시험] 점검'))")
      if perm=='denied': await c.add_init_script("Object.defineProperty(Notification,'permission',{get:()=> 'denied'})")
      pg=await c.new_page();err=[];pg.on('pageerror',lambda e:err.append(str(e)))
      await pg.goto(ROOT+'gorae-ware.html#/home');await pg.wait_for_selector('#pushNudge',timeout=60000)
      t=await pg.inner_text('#pushNudge');tag=f'[{W} {perm}]'
      if perm=='prompt':
        check(tag+' 오늘 화면 맨 위 알림 켜기 안내',('알림이 꺼져' in t) and await pg.locator('#pnOn').count()==1,t[:60])
        h=await pg.evaluate("document.getElementById('pnOn').getBoundingClientRect().height");check(tag+' 버튼 44px 이상',h>=44,h)
        first=await pg.evaluate("document.getElementById('view').firstElementChild.id");check(tag+' 맨 위에 있음',first=='pushNudge',first)
        await pg.click('#pnLater');await pg.wait_for_timeout(300);check(tag+' 나중에 → 숨김',await pg.locator('#pushNudge').count()==0)
        await pg.reload();await pg.wait_for_timeout(5000);check(tag+' 다시 열어도 3일간 안 보임',await pg.locator('#pushNudge').count()==0)
      else:
        check(tag+' 막혀 있으면 허용 방법 안내',('막혀' in t and '사이트 권한' in t),t[:80])
      sw=await pg.evaluate('document.documentElement.scrollWidth');check(tag+' 넘침 없음',sw<=W,sw)
      check(tag+' 오류 없음',not err,err[:2]);await c.close()
    print('TOTAL',sum(R),'/',len(R))
asyncio.run(main())
