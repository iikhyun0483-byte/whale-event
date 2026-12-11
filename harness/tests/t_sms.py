import asyncio,os,sys,json,urllib.parse
from playwright.async_api import async_playwright
P=os.environ.get('HTTPS_PROXY');ROOT=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8790/'
R=[]
def check(n,ok,info=''):R.append(ok);print('PASS' if ok else 'FAIL',n,'|',str(info)[:200],flush=True)
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox',f'--proxy-server={P}','--proxy-bypass-list=127.0.0.1'])
    for W,ua in ((1440,None),(390,'Mozilla/5.0 (Linux; Android 14; SM-S911N) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36'),(390,'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148')):
      kw={'viewport':{'width':W,'height':900}}
      if ua:kw['user_agent']=ua
      c=await b.new_context(**kw);await c.grant_permissions(['clipboard-read','clipboard-write'])
      await c.add_init_script("localStorage.setItem('gw_me',JSON.stringify('[시험] 점검'))")
      pg=await c.new_page();err=[];pg.on('pageerror',lambda e:err.append(str(e)))
      await pg.goto(ROOT+'hq-settlement.html');await pg.wait_for_function("document.querySelector('#conn')&&!/연결 중/.test(document.querySelector('#conn').textContent)",timeout=90000)
      await pg.click('[data-page=sms]');await pg.wait_for_function("SMSLOG.__ok===true",timeout=30000)
      n=await pg.locator('tr[data-sk]').count();tag=f'[{W}{" iOS" if ua and "iPhone" in ua else " Android" if ua else ""}]'
      check(tag+' 점주 문자 화면: 매장 줄 표시',n>=40,n)
      sw=await pg.evaluate('document.documentElement.scrollWidth');check(tag+' 가로 넘침 없음(표는 안에서 스크롤)',sw<=W,sw)
      if W==1440:
        await pg.evaluate("window.__k=[...document.querySelectorAll('tr[data-sk]')].filter(t=>t.innerText.includes('아직 안 보냄')).slice(0,2).map(t=>t.dataset.sk)");K=await pg.evaluate('window.__k');T=lambda i:pg.locator(f'tr[data-sk="{K[i]}"]')
        tr=T(0);name=(await tr.locator('b').inner_text()).replace('고래맥주창고 ','')
        await tr.locator('.sm').fill('12345');await tr.locator('.sSave').click();await pg.wait_for_timeout(1500)
        m=await pg.inner_text('#smsMsg');check('잘못된 번호는 이유를 알려 줌',('010' in m),m)
        tr=T(0)
        await tr.locator('.so').fill('[시험] 점주');await tr.locator('.sm').fill('01012345678');await tr.locator('.sSave').click()
        await pg.wait_for_function("document.querySelector('#smsMsg').textContent.includes('저장했어요')",timeout=20000)
        tr=T(0)
        v=await tr.locator('.sm').input_value();check('번호 저장·형식 맞춤 (010-1234-5678)',v=='010-1234-5678',v)
        href=await tr.locator('.sGo').get_attribute('href');body=urllib.parse.unquote(href.split('body=')[1])
        check('문자 링크: 받는 번호·내용 채움',href.startswith('sms:01012345678?body=') and name in body and '정산 안내' in body and 'POS 순매출' in body,href[:80])
        check('확정 전 매장은 금액이 바뀔 수 있다고 표시',('기준 확정 전' in body) or ('청구' in body) or ('드릴 금액' in body) or ('차액' in body),body)
        await pg.fill('#smsFoot','[시험] 입금 계좌 테스트');await pg.click('#smsFootSave');await pg.wait_for_function("document.querySelector('#smsFootMsg').textContent.includes('저장')",timeout=20000)
        href=await T(0).locator('.sGo').get_attribute('href');check('끝말이 모든 문자에 붙음',('%5B%EC%8B%9C%ED%97%98%5D' in href) or ('[시험]' in urllib.parse.unquote(href)),'')
        await T(0).locator('.sCopy').click();await pg.wait_for_timeout(1500)
        clip=await pg.evaluate('navigator.clipboard.readText()');check('내용 복사',name in clip and '정산 안내' in clip,clip[:60])
        await pg.wait_for_function('k=>{const t=[...document.querySelectorAll("tr[data-sk]")].find(x=>x.dataset.sk===k);return t&&t.innerText.includes("내용 복사")&&!t.innerText.includes("아직 안 보냄")}',arg=K[0],timeout=20000)
        check('보낸 기록 표시',True)
        # 차례로 보내기 (문자 링크는 막고 기록만 확인)
        await pg.evaluate("document.addEventListener('click',e=>{const a=e.target.closest('a[href^=\"sms:\"]');if(a)e.preventDefault()},true)")
        dis=await pg.locator('#smsQueue').is_disabled();check('안 보낸 번호가 없으면 차례로 보내기 잠김',dis,dis)
        tr2=T(1);await tr2.locator('.sm').fill('010-9876-5432');await tr2.locator('.sSave').click();await pg.wait_for_function("document.querySelector('#smsMsg').textContent.includes('저장했어요')",timeout=20000)
        await pg.click('#smsQueue');await pg.wait_for_selector('#smsDlg[open]');t=await pg.inner_text('#smsDlg')
        check('차례로 보내기: 매장·번호·내용 보임',('010-9876-5432' in t and '남은 매장 1곳' in t),t[:80])
        await pg.click('#qGo');await pg.wait_for_timeout(2500)
        op=await pg.evaluate("document.querySelector('#smsDlg')?document.querySelector('#smsDlg').open:false");m=await pg.inner_text('#smsMsg')
        check('마지막 매장 뒤 자동으로 닫히고 끝 안내',(not op) and '마쳤어요' in m,(op,m))
        rows=await pg.evaluate("window.__k.map(k=>document.querySelector('tr[data-sk=\"'+k+'\"]')).map(t=>t.innerText.includes('문자 앱 열기')||t.innerText.includes('내용 복사'))")
        check('두 매장 모두 보낸 기록',all(rows),rows)
        await pg.select_option('#filter','sent');await pg.wait_for_timeout(500);check('보낸 매장만 보기',await pg.locator('tr[data-sk]').count()>=2,await pg.locator('tr[data-sk]').count())
        await pg.select_option('#filter','all');await pg.wait_for_timeout(300)
        # 되돌리기
        for i in (0,1):
          tr=T(i);await tr.locator('.so').fill('');await tr.locator('.sm').fill('');await tr.locator('.sSave').click();await pg.wait_for_function("document.querySelector('#smsMsg').textContent.includes('지웠어요')",timeout=20000);await pg.wait_for_timeout(300)
        await pg.fill('#smsFoot','');await pg.click('#smsFootSave');await pg.wait_for_timeout(1500)
        await pg.screenshot(path='/tmp/gw-harness/sms_1440.png',full_page=False)
      else:
        mob=await pg.evaluate("navigator.userAgent")
        # 번호가 있는 매장이 없으면 링크 형식만 함수로 확인
        h=await pg.evaluate("smsHref('010-1111-2222','가 나')");exp='sms:01011112222'+('&' if 'iPhone' in mob else '?')+'body=%EA%B0%80%20%EB%82%98'
        check(tag+' 폰 종류별 문자 링크 형식',h==exp,h)
        await pg.screenshot(path=f'/tmp/gw-harness/sms_{W}_{"ios" if "iPhone" in mob else "and"}.png',full_page=False)
      check(tag+' 화면 오류 없음',not err,err[:2])
      await c.close()
    print('TOTAL',sum(R),'/',len(R))
asyncio.run(main())
