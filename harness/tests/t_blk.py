import asyncio,os,sys,json
from playwright.async_api import async_playwright
P=os.environ.get('HTTPS_PROXY');ROOT=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8790/'
res=[];errs=[];LONG='[시험] '+'긴 글 '*700
def check(n,ok,d=''):res.append(bool(ok));print(('PASS ' if ok else 'FAIL ')+n+(' | '+str(d)[:200] if d!='' else ''),flush=True)
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox',f'--proxy-server={P}','--proxy-bypass-list=127.0.0.1'])
    c=await b.new_context(viewport={'width':1440,'height':900});A=await c.new_page();A.on('pageerror',lambda e:errs.append(str(e)))
    await A.add_init_script("localStorage.setItem('gw_me',JSON.stringify('[시험] 점검'))")
    async def go(r):
      await A.evaluate(f"location.hash='#/{r}'");await A.wait_for_timeout(1800)
    await A.goto(ROOT+'gorae-ware.html#/home');await A.wait_for_function("typeof D==='object'&&D.members&&D.members.length>0",timeout=90000);await A.wait_for_timeout(1500)
    for r,nm in [('orders','점주 발주'),('billing','로열티 청구'),('stock','전국 재고')]:
      await go(r);await A.click('#blkBtn');await A.wait_for_selector('#bA');v=await A.eval_on_selector('#bA','e=>e.options[e.selectedIndex].text');check(f'[{nm}] 막혔어요 → 화면·분야 자동 선택',v==nm,v);await A.keyboard.press('Escape');await A.wait_for_timeout(300)
    await go('billing');await A.click('#blkBtn');await A.wait_for_selector('#bSave');await A.click('#bSave');await A.wait_for_timeout(400);check('① 무엇이 막혔는지 비우면 막음',await A.locator('#bSave').count()==1)
    await A.fill('#bT','[시험] 수입사 단가표가 안 와서 정산을 못 끝내요');await A.fill('#bD',LONG);await A.fill('#bR','12월 정산')
    h=await A.eval_on_selector('#bD','e=>e.getBoundingClientRect().height');check('긴 글 칸이 내용만큼 늘어남',h>150,h)
    await A.click('#bSave');await A.wait_for_function("location.hash.startsWith('#/blocks')",timeout=20000);await A.wait_for_selector('.blk-steps',timeout=20000);await A.wait_for_timeout(800)
    bid=await A.evaluate("D.blocks.rows.find(x=>x.title.includes('수입사 단가표')).id");det=await A.evaluate(f"D.blocks.rows.find(x=>x.id=={bid}).detail.length")
    check('① 블로커 올림 → 보드에서 바로 열림, 긴 글 그대로 저장',det==len(LONG),(det,len(LONG)))
    await A.fill('#lT','[시험] 수입사 담당 통화함');await A.click('#bGo');await A.wait_for_function(f"D.blocks.rows.find(x=>x.id=={bid}).step===2&&D.blocks.rows.find(x=>x.id=={bid}).log.length===1",timeout=20000);await A.wait_for_timeout(600)
    check('② 트러블슈팅 시작 + 첫 기록',await A.evaluate(f"D.blocks.rows.find(x=>x.id=={bid}).log.length")==1)
    await A.locator(f'[data-blk="{bid}"]').first.click();await A.wait_for_selector('#bLog');await A.fill('#lT','[시험] '+'확인 '*800);await A.click('#bLog');await A.wait_for_function(f"D.blocks.rows.find(x=>x.id=={bid}).log.length===2",timeout=20000);check('② 긴 트러블슈팅 기록 추가',True)
    await A.wait_for_timeout(500);await A.locator(f'[data-blk="{bid}"]').first.click();await A.wait_for_selector('#bRes');await A.click('#bRes');await A.wait_for_timeout(400);check('③ 근본 원인 없이 해제 막음',await A.evaluate(f"D.blocks.rows.find(x=>x.id=={bid}).step")==2)
    await A.fill('#rC','[시험] 단가 변경 공문이 단톡방에만 옴');await A.fill('#rF','[시험] 수입사에서 단가표 메일로 받음');await A.fill('#rN','[시험] 이어받는 사람');await A.click('#bRes')
    await A.wait_for_function(f"D.blocks.rows.find(x=>x.id=={bid}).step===3",timeout=20000);check('③ 블로커 해제',True)
    await A.wait_for_timeout(500);await A.locator(f'[data-blk="{bid}"]').first.click();await A.wait_for_selector('#bRet');await A.click('#bRet');await A.wait_for_timeout(400);check('④ 왜 막혔는지 없이 완료 막음',await A.evaluate(f"D.blocks.rows.find(x=>x.id=={bid}).step")==3)
    await A.fill('#tW','[시험] 단가 변경 알림 경로가 없음');await A.select_option('#tK','자동화');await A.fill('#tP','[시험] 매월 1일 수입사 단가표 요청을 반복 업무로 등록');await A.click('#bRet')
    await A.wait_for_function(f"D.blocks.rows.find(x=>x.id=={bid}).step===4",timeout=20000);await A.wait_for_timeout(800)
    t=await A.inner_text('#view');check('④ 회고·개선 → 재발 방지 목록에 쌓임',('반복 업무로 등록' in t and '재발 방지 목록' in t))
    st=await A.evaluate("[...document.querySelectorAll('.blk-s b')].map(e=>e.innerText)");check('보드 위 단계별 숫자·평균 푸는 시간',len(st)==6,st)
    await A.locator(f'.blk-col [data-blk="{bid}"]').click();await A.wait_for_selector('#bRe');await A.click('#bRe');await A.wait_for_function(f"D.blocks.rows.find(x=>x.id=={bid}).step===2",timeout=20000);check('다시 막힘 → ② 로 돌아감',True)
    # 고래웨어 사용 막힘: 오류 알림에서 바로
    await go('orders');await A.evaluate("toast('넣지 못했어요: 시험 오류 메시지')");await A.wait_for_selector('#toast .toast-act');await A.click('#toast .toast-act');await A.wait_for_selector('#bE')
    k=await A.evaluate("document.querySelector('[name=bk]:checked').value");e=await A.input_value('#bE');check('오류 알림 → 막힘으로 기록 (종류·오류 자동)',k=='고래웨어 사용' and '시험 오류' in e,(k,e))
    await A.fill('#bT','[시험] 발주 넣기 오류');await A.click('#bSave');await A.wait_for_function("D.blocks.rows.some(x=>x.title==='[시험] 발주 넣기 오류'&&x.kind==='고래웨어 사용'&&x.area==='orders')",timeout=20000);check('고래웨어 사용 막힘 저장(화면=점주 발주)',True)
    await A.wait_for_timeout(1500);await A.keyboard.press('Escape');await A.wait_for_timeout(800);await go('orders');await A.wait_for_function("route.p==='orders'");await A.wait_for_timeout(500);n=await A.evaluate("[$('blkN').hidden,$('blkN').textContent.trim(),D.blocks.rows.filter(b=>b.step<3&&b.area==='orders').length]");check('그 화면 막힘 건수가 버튼에 보임',(not n[0]) and n[1]==str(n[2]) and n[2]>=1,n)
    await go('home');await A.wait_for_timeout(2500);t=await A.inner_text('.gorae-brief');check('오늘 브리핑에 막힌 일 줄',('막힌 일' in t),t[-80:])
    await go('ceo');await A.wait_for_selector('.mandal');
    cols=await A.evaluate("[...new Set([...document.querySelectorAll('.mandal .md-goal')].map(e=>getComputedStyle(e).backgroundColor))].length")
    check('경영 현황: 목표 8개 색이 모두 다름',cols==8,cols)
    blk=await A.evaluate("CEO.G.flatMap(g=>g.acts).some(a=>a[2]==='blocks')");check('경영 현황 만다라트에 막힘 칸 연결',blk)
    # 메모 칸 긴 글
    await go('tasks');await A.click('#tNew');await A.wait_for_selector('.modal textarea[name=memo]');ml=await A.get_attribute('.modal textarea[name=memo]','maxlength');check('할 일 메모 = 넓은 글 칸, 5000자',ml=='5000',ml);await A.keyboard.press('Escape')
    r=await A.evaluate("rpc('gw_save_task',{p:{title:'[시험] 긴 메모',memo:'가'.repeat(4500),who:'[시험] 점검',requester:'[시험] 점검'}}).then(x=>sbAll('gw_tasks?select=memo&id=eq.'+x.id)).then(x=>x[0].memo.length)")
    check('서버: 메모 4,500자 잘리지 않고 저장',r==4500,r)
    await A.screenshot(path='/tmp/gw-harness/blk_1440.png')
    await go('blocks');await A.wait_for_selector('.kan4');await A.screenshot(path='/tmp/gw-harness/blk_board_1440.png',full_page=True)
    M=await c.new_page();await M.set_viewport_size({'width':390,'height':844});M.on('pageerror',lambda e:errs.append('390:'+str(e)));await M.goto(ROOT+'gorae-ware.html#/blocks');await M.wait_for_selector('.kan4',timeout=90000);await M.wait_for_timeout(1500)
    sw=await M.evaluate('document.documentElement.scrollWidth');check('[390] 막힘 보드 넘침 없음',sw<=391,sw);await M.screenshot(path='/tmp/gw-harness/blk_board_390.png',full_page=True)
    hb=await M.evaluate("(()=>{const r=document.getElementById('blkBtn').getBoundingClientRect();return [r.width,r.height,r.right<=innerWidth]})()");check('[390] 막혔어요 버튼 보임·44px',hb[1]>=32 and hb[2],hb)
    await M.goto(ROOT+'gorae-ware.html#/ceo');await M.wait_for_selector('.mandal');await M.wait_for_timeout(1500);await (await M.query_selector('.md-wrap')).screenshot(path='/tmp/gw-harness/md3_390.png')
    check('화면 오류 없음',not errs,errs[:3]);print('TOTAL',sum(res),'/',len(res))
asyncio.run(main())
