import asyncio,os,sys,json
from playwright.async_api import async_playwright
P=os.environ.get('HTTPS_PROXY');ROOT=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8790/'
res=[];errs=[]
def check(n,ok,d=''):res.append(bool(ok));print(('PASS ' if ok else 'FAIL ')+n+(' | '+str(d)[:220] if d!='' else ''),flush=True)
async def page(b,w,h,theme='light'):
  c=await b.new_context(viewport={'width':w,'height':h});pg=await c.new_page();pg.on('pageerror',lambda e:errs.append(f'{w}:'+str(e)))
  await pg.add_init_script("localStorage.setItem('gw_me',JSON.stringify('[시험] 점검'))")
  if theme=='dark': await pg.add_init_script("document.addEventListener('DOMContentLoaded',()=>document.documentElement.dataset.theme='dark')")
  await pg.goto(ROOT+'gorae-ware.html#/ceo');await pg.wait_for_selector('.mandal',timeout=90000);await pg.wait_for_timeout(1200);return c,pg
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox',f'--proxy-server={P}','--proxy-bypass-list=127.0.0.1'])
    c,A=await page(b,1440,900)
    ORIG=await A.evaluate("(async()=>{const r=await fetch(SB+'/rest/v1/gw_settings?key=eq.ceo_plan&select=value',{headers:H});const j=await r.json();return j[0]?j[0].value:null})()")
    ORIG=json.loads(ORIG) if isinstance(ORIG,str) else ORIG
    ORIG['week']=[];ORIG['reviews']=[x for x in ORIG.get('reviews',[]) if not str(x.get('who','')).startswith('[시험]')];ORIG['rev']=[x for x in ORIG.get('rev',[]) if not str(x.get('who','')).startswith('[시험]')]
    await A.evaluate("v=>rpc('gw_setting_set',{p_key:'ceo_plan',p_value:JSON.stringify(v),p_who:'고래(AI)'})",ORIG)
    await A.reload();await A.wait_for_selector('.mandal',timeout=90000);await A.wait_for_timeout(1200)
    g=await A.evaluate("""()=>{const cs=[...document.querySelectorAll('.mandal .md-c')];const at=(r,c)=>cs[r*9+c];
      return{n:cs.length,center:at(4,4).innerText.trim(),A_center:at(5,4).querySelector('span').innerText,A_outer:at(7,4).querySelector('span').innerText,B:at(4,3).querySelector('span').innerText,B_outer:at(4,1).querySelector('span').innerText,
      C:at(3,4).querySelector('span').innerText,F_outer:at(1,1).querySelector('span').innerText,goals:cs.filter(e=>e.classList.contains('md-goal')).length,thick:cs.filter(e=>e.classList.contains('bt')||e.classList.contains('bl')).length,
      arrows:[...document.querySelectorAll('.md-dir')].map(e=>e.textContent).join(''),acts:CEO.G.flatMap(x=>x.acts.map(a=>a[0]))}}""")
    check('81칸 = 가운데 1 + 목표 8 + 옮겨 적은 목표 8 + 실행 64',g['n']==81 and g['goals']==16,g['n'])
    check('가운데 칸 = 기업 정상화',g['center'].startswith('기업 정상화'),g['center'])
    check('창시자 순서: A는 가운데 아래, 같은 이름이 아래 묶음 가운데로 옮겨짐',g['A_center']==g['A_outer']=='매출 정상화',(g['A_center'],g['A_outer']))
    check('창시자 순서: B 왼쪽, C 위, F 왼위',g['B']==g['B_outer'] and g['C'] and g['F_outer'],(g['B'],g['C'],g['F_outer']))
    check('가운데 묶음 목표 칸에 바깥 방향 화살표 8개',len(g['arrows'])==8,g['arrows'])
    check('묶음 경계 굵은 선',g['thick']>=24,g['thick'])
    vague=[a for a in g['acts'] if not any(ch.isdigit() for ch in a) and not any(w in a for w in ['매일','매주','매월','매번','당일','분기','전원','첫날','유지','공개','등록','지정'])]
    check('64칸 모두 숫자·주기·기한이 있는 행동',not vague,vague)
    t=await A.inner_text('.md-ops');check('실행 칸 구체성 64/64 표시',('64/64' in t),t[t.find('구체성'):][:80])
    check('비전 칸에 기준 표시',await A.locator('.vt-due').count()==1,await A.inner_text('.vt-due'))
    # 이번 주 칸
    await A.locator('[data-ma="0:0"]').first.click();await A.wait_for_selector('#aWeek');await A.click('#aWeek')
    await A.wait_for_function("CEO&&CEO.plan.week.includes('0:0')",timeout=20000);await A.wait_for_timeout(800)
    check('칸 → 이번 주 칸으로 고르기 → 표시됨',await A.locator('.mandal .md-week').count()==1 and '1/3' in await A.inner_text('.md-ops'))
    for k in ['1:0','2:0']:
      await A.locator(f'.mandal [data-ma="{k}"]').click();await A.wait_for_selector('#aWeek');await A.click('#aWeek');await A.wait_for_function(f"CEO.plan.week.includes('{k}')",timeout=20000);await A.wait_for_timeout(500)
    await A.locator('.mandal [data-ma="3:0"]').click();await A.wait_for_selector('#aWeek');await A.click('#aWeek');await A.wait_for_timeout(300)
    tt=await A.evaluate("document.getElementById('toast').textContent")
    wl=await A.evaluate("CEO.plan.week");check('4번째 칸은 막고 안내 (한 주 3칸)',len(wl)==3 and '3칸' in tt,(wl,tt))
    await A.keyboard.press('Escape');await A.wait_for_timeout(400)
    # 구체성 안내
    await A.locator('.mandal [data-ma="4:1"]').click();await A.wait_for_selector('#aT');await A.fill('#aT','상품 자료 신경 쓰기');await A.wait_for_timeout(200)
    q=await A.inner_text('.md-q');check('애매한 칸 이름 → 숫자·주기 넣으라고 안내',('숫자' in q),q)
    await A.fill('#aT','상품 목록 주 50개 정리');await A.wait_for_timeout(200);check('구체적이면 안내 사라짐',(await A.inner_text('.md-q')).strip()=='')
    await A.keyboard.press('Escape');await A.wait_for_timeout(400)
    # 주간 점검
    await A.click('#mdReview');await A.wait_for_selector('#rvSave');await A.click('#rvSave');await A.wait_for_timeout(500)
    check('빈 점검은 막음',await A.locator('#rvSave').count()==1)
    await A.fill('#rvDid','[시험] 하락 매장 2곳 상담');await A.fill('#rvLearn','[시험] 상권 영향');await A.fill('#rvNext','[시험] 쇼카드 발송');await A.click('#rvSave')
    await A.wait_for_function("CEO&&CEO.plan.reviews.length>=1",timeout=20000);await A.wait_for_timeout(600)
    t=await A.inner_text('.md-ops');check('주간 점검 저장 → 마지막 점검·다음 걸음 표시',('쇼카드 발송' in t and '이번 주 함' in t),t[:300])
    check('고친 기록 남음',(await A.evaluate("CEO.plan.rev.length"))>=1 and '고친 기록' in t)
    # 인쇄
    await A.emulate_media(media='print');await A.set_viewport_size({'width':1123,'height':794})
    pr=await A.evaluate("(()=>{const m=document.querySelector('.mandal').getBoundingClientRect();const vis=getComputedStyle(document.querySelector('.print-md')).visibility;const side=getComputedStyle(document.querySelector('.vision-top')).visibility;return{w:m.width,h:m.height,vis,side}})()")
    check('A4 가로 인쇄: 만다라트만 한 장',pr['vis']=='visible' and pr['side']=='hidden' and pr['w']<=1123 and pr['h']<=794,pr)
    await A.screenshot(path='/tmp/gw-harness/md2_print.png');await A.pdf(path='/tmp/gw-harness/md2_print.pdf',format='A4',landscape=True) if False else None
    await A.emulate_media(media='screen');await A.set_viewport_size({'width':1440,'height':900});await A.wait_for_timeout(300)
    await (await A.query_selector('.md-wrap')).screenshot(path='/tmp/gw-harness/md2_1440_light.png')
    await c.close()
    for th in ['light','dark']:
      c,M=await page(b,390,844,th)
      r=await M.evaluate("""()=>{const cs=[...document.querySelectorAll('.mandal .md-c')];return{n:cs.length,out:cs.filter(e=>e.getBoundingClientRect().right>innerWidth+0.5).length,clip:cs.filter(e=>{const s=e.querySelector('span');return s.scrollHeight>s.clientHeight+1||s.getBoundingClientRect().bottom>e.getBoundingClientRect().bottom+1||s.getBoundingClientRect().right>e.getBoundingClientRect().right+1}).map(e=>e.innerText),page:document.documentElement.scrollWidth}}""")
      check(f'[390 {th}] 81칸 한 화면·글자 잘림 0·넘침 0',r['n']==81 and r['out']==0 and not r['clip'] and r['page']<=391,r)
      await (await M.query_selector('.md-wrap')).screenshot(path=f'/tmp/gw-harness/md2_390_{th}.png')
      if th=='light':
        await M.locator('.mandal [data-ma="0:0"]').click();await M.wait_for_selector('.md-zoom');await M.wait_for_timeout(700)
        z=await M.evaluate("(()=>({title:document.querySelector('.drawer h2').innerText,n:document.querySelectorAll('.md-zoom .md-c').length,center:document.querySelectorAll('.md-zoom .md-c')[4].querySelector('span').innerText,h:Math.min(...[...document.querySelectorAll('.md-zoom .md-c')].map(e=>e.getBoundingClientRect().height))}))()")
        check('[390] 묶음 크게 보기: A 묶음 9칸, 가운데는 목표',z['n']==9 and z['title'].startswith('A.') and z['center']=='매출 정상화' and z['h']>=44,z)
        await M.screenshot(path='/tmp/gw-harness/md2_390_zoom.png')
      await c.close()
    c,R=await page(b,1440,900);await R.evaluate("v=>rpc('gw_setting_set',{p_key:'ceo_plan',p_value:JSON.stringify(v),p_who:'고래(AI)'})",ORIG);await c.close()  # 시험 흔적 되돌리기
    check('화면 오류 없음',not errs,errs[:3]);print('TOTAL',sum(res),'/',len(res))
asyncio.run(main())
