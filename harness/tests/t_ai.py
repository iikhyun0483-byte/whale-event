import asyncio,os,sys,time,json,urllib.request
from playwright.async_api import async_playwright
P=os.environ.get('HTTPS_PROXY');ROOT=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8790/'
SB='https://jvzegpgnuolevutfgirt.supabase.co';KEY='sb_publishable_G0VE5OfYbaiRP-wZOR1r0Q_NgOAh-BE'
def rpc(fn,body):
  r=urllib.request.Request(SB+'/rest/v1/rpc/'+fn,data=json.dumps(body).encode(),headers={'apikey':KEY,'Authorization':'Bearer '+KEY,'Content-Type':'application/json'});return json.loads(urllib.request.urlopen(r,timeout=30).read() or 'null')
R=[]
def check(n,ok,info=''):R.append(ok);print('PASS' if ok else 'FAIL',n,'|',str(info)[:200],flush=True)
async def main():
  st=time.strftime('%H%M%S')
  q=rpc('gw_save_task',{'p':{'title':f'[시험] AI 질문 점검 {st}','who':'[시험] 점검','memo':'[AI 질문] 1번 표로 할까요, 2번 차트로 할까요?'}})['id']
  a=rpc('gw_save_task',{'p':{'title':f'[시험] AI 승인 점검 {st}','who':'[시험] 점검','memo':'[AI 승인 필요] 시험 자료를 지워도 될까요? 되돌릴 수 없어요'}})['id']
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox',f'--proxy-server={P}','--proxy-bypass-list=127.0.0.1'])
    for W in (390,1440):
      c=await b.new_context(viewport={'width':W,'height':900});await c.add_init_script("localStorage.setItem('gw_me',JSON.stringify('[시험] 점검'))")
      pg=await c.new_page();err=[];pg.on('pageerror',lambda e:err.append(str(e)))
      await pg.goto(ROOT+'gorae-ware.html#/ai');await pg.wait_for_selector('#view h1:has-text("AI 개발 현황")',timeout=90000);await pg.wait_for_selector('.facts',timeout=30000)
      t=await pg.inner_text('#view');tag=f'[{W}]'
      check(tag+' 화면: 다음 확인·마지막 실행·답 필요 건수',all(k in t for k in ['다음 확인','마지막 실행','내 답이 필요한 요청','기다리는 요청','최근 완료','실행 기록']),t[:80])
      check(tag+' 질문·승인 요청이 "내 답이 필요한 요청"에',f'AI 질문 점검 {st}' in t and f'AI 승인 점검 {st}' in t)
      check(tag+' 최근 완료에 오늘 끝낸 요청',('점주들에게 문자' in t) or ('쇼카드 코너' in t),'')
      sw=await pg.evaluate('document.documentElement.scrollWidth');check(tag+' 넘침 없음',sw<=W,sw)
      small=await pg.evaluate("[...document.querySelectorAll('#view button,#view a.btn')].filter(e=>e.offsetParent&&e.getBoundingClientRect().height<40).map(e=>e.innerText)");check(tag+' 버튼 높이',not small,small[:4])
      if W==390:
        await pg.click(f'[data-aians="{q}"]');await pg.fill('.modal [name=a]','2번 차트로 해 주세요');await pg.click('.modal [data-r=ok]')
        await pg.wait_for_function("document.getElementById('toast').textContent.includes('답을 보냈어요')",timeout=20000)
        t=await pg.inner_text('#view');check('답하기 → "AI가 처리하는 중"으로 이동',('AI 질문 점검 '+st in t.split('AI가 처리하는 중')[1].split('기다리는 요청')[0]),'')
        await pg.click(f'[data-aiok="{a}"]');await pg.wait_for_selector('.modal [data-r=ok], [role=dialog] button',timeout=10000)
        btn=pg.locator('.modal button:has-text("승인")').last;await btn.click()
        await pg.wait_for_function("document.getElementById('toast').textContent.includes('승인했어요')",timeout=20000);check('승인 → 기록',True)
      check(tag+' 화면 오류 없음',not err,err[:2]);await c.close()
  bd=rpc('gw_ai_board',{'p_me':'[시험] 점검'})
  m1=next(x['memo'] for x in bd['tasks'] if x['id']==q);m2=next(x['memo'] for x in bd['tasks'] if x['id']==a)
  check('서버: 답이 메모 맨 앞에 [AI 질문 답 …]',m1.startswith('[AI 질문 답 · [시험] 점검') and '2번 차트' in m1,m1[:60])
  check('서버: 승인이 메모 맨 앞에 [승인됨 …]',m2.startswith('[승인됨 · [시험] 점검'),m2[:40])
  for i in (q,a):rpc('gw_save_task',{'p':{'id':i,'title':'[시험] 정리','who':'[시험] 점검','status':'숨김'}})
  print('TOTAL',sum(R),'/',len(R))
asyncio.run(main())
