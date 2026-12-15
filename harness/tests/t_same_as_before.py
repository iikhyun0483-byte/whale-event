"""리빌딩 전 화면(커밋 66ea1cf)과 지금 화면에서 같은 조작 38가지(확인 카드 23·입력 양식·끝내기·되돌리기·묻기)를 하고,
서버로 나가는 요청(이름과 내용)이 똑같은지 비교한다. 가짜 서버 응답만 쓴다. local 에서만 돈다.
사용: python3 harness/tests/t_same_as_before.py http://127.0.0.1:8790/
"""
import asyncio,json,sys,re,importlib.util
import os,subprocess
HERE=os.path.dirname(os.path.abspath(__file__));REPO=os.path.dirname(os.path.dirname(HERE))
ROOT=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8790/'
if '127.0.0.1' not in ROOT and 'localhost' not in ROOT:
    print('이 시험은 내 컴퓨터(local)에서만 돈다: 예전 화면 파일은 올려 두지 않는다');print('TOTAL 0 / 0');sys.exit(0)
OLD=os.path.join(REPO,'_old_shell.html')
if not os.path.exists(OLD):
    r=subprocess.run(['git','-C',REPO,'show','66ea1cf:gorae-ware-next.html'],capture_output=True);open(OLD,'wb').write(r.stdout)
src=open(os.path.join(HERE,'t_v2_1213.py'),encoding='utf-8').read().replace("asyncio.run(main())","")
g={'__name__':'t'};sys.argv=['x',ROOT];exec(compile(src,'t','exec'),g)
from playwright.async_api import async_playwright
TD=g['TD'];ME=g['ME']
SKIP=re.compile(r'^(gw_login_mark$|gw_online$|gw_whoami|gw_routine_tick|gw_blocks_list|gw_partner_inbox|gw_campaign_list|gw_gorae_gaps|gw_know_search$|gw_chat_|gw_agent_|gw_feedback_add$|gw_orders_list|gw_owner)')
FILL="""(f)=>{if(!f)return 'noform';for(const e of f.elements){if(!e.name||e.type==='hidden'||e.type==='file'||e.readOnly||e.disabled||e.type==='submit'||e.tagName==='BUTTON')continue;if(e.tagName==='SELECT'){const o=[...e.options].find(o=>o.value);if(o&&!e.value)e.value=o.value}else if(e.type==='checkbox'||e.type==='radio'){e.checked=true}else if(e.type==='date'){if(!e.value)e.value='%s'}else if(e.type==='time'){if(!e.value)e.value='10:00'}else if(e.type==='number'){if(!e.value)e.value='1'}else if(!e.value){e.value='[검수] 값'}e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))}if(f.requestSubmit)f.requestSubmit();else f.dispatchEvent(new Event('submit',{bubbles:true,cancelable:true}));return 'ok'}"""%TD
async def run(b,file):
    g['FILE']=file
    c,pg,errs,st=await g['page'](b,1440,900)
    log=[]
    async def grab(route):
        u=route.request.url
        if '/rest/v1/rpc/' in u:
            fn=u.split('/rest/v1/rpc/')[1].split('?')[0]
            if not SKIP.match(fn):
                try:body=json.loads(route.request.post_data or '{}')
                except Exception:body={}
                log.append([fn,body])
        elif '/functions/v1/' in u:
            fb=json.loads(route.request.post_data or '{}')
            if fb.get('mode') not in ('reg','save','runs','seen','jobs','job_save'): log.append(['AI',fb.get('q')])  # 고래 에이전트 서버 실행기의 기록 맞추기(12-14 추가, 사람이 한 조작이 아님)는 비교에서 뺀다. gw_agent_ 요청을 빼는 것과 같은 까닭
        await route.fallback()
    await pg.context.route('**/*supabase.co/**',grab)
    out={}
    async def step(name,js,wait=650):
        await pg.evaluate("document.getElementById('dlg').innerHTML=''");n=len(log)
        try: r=await pg.evaluate(js)
        except Exception as e: r='ERR '+str(e)[:80]
        await pg.wait_for_timeout(wait);out[name]=[r,log[n:]]
    keys=await pg.evaluate("({a:Object.keys(ACTX),k:Object.keys(KIND)})")
    for k in keys['a']:
        await step('카드:'+k,"(()=>{CHAT.length=0;const a=newAct('%s',{});if(!a)return 'nocard';CHAT.push({role:'gorae',text:'t',acts:[a]});draw();const f=[...document.querySelectorAll('#view .msg.in form')].pop();return (%s)(f)})()"%(k,FILL))
    for k in keys['k']:
        await step('요청카드:'+k,"(()=>{CHAT.length=0;CHAT.push({role:'gorae',text:'t',action:newCard('%s',{})});draw();const f=[...document.querySelectorAll('#view .msg.in form')].pop();return (%s)(f)})()"%(k,FILL))
    for route in ['#/c/order','#/c/urgent','#/c/notice','#/c/money','#/board','#/contacts','#/help','#/notes','#/day/'+TD,'#/files']:
        await pg.evaluate("h=>{location.hash=h}",route);await pg.wait_for_timeout(500)
        forms=await pg.evaluate("[...new Set([...document.querySelectorAll('#view form[data-form]')].map(f=>f.dataset.form))].filter(n=>n!=='evq'&&n!=='agentnew')")
        for fm in forms:
            await pg.evaluate("h=>{location.hash=h}",route);await pg.wait_for_timeout(200)
            await step('양식:'+route.replace(TD,'오늘')+':'+fm,"(()=>{const f=document.querySelector('#view form[data-form=%s]');return (%s)(f)})()"%(fm,FILL))
    await pg.evaluate("location.hash='#/c/order'");await pg.wait_for_timeout(500)
    await step('끝내기','(()=>{const b=document.querySelector("#view [data-act=tog]");if(!b)return "nobtn";b.click();return "ok"})()')
    await step('되돌리기','(()=>{const b=document.querySelector("#tundo");if(!b)return "nobtn";b.click();return "ok"})()')
    await step('말로 요청(규칙)','(async()=>{await askGorae("할 일로 넣어줘: [검수] 발주서 확인");const f=[...document.querySelectorAll("#view .msg.in form")].pop();return f?"card":"nocard"})()',900)
    await step('말로 묻기(AI)','(async()=>{CHAT.length=0;await askGorae("[검수] 그냥 묻기");return "ok"})()',1200)
    await c.close();return out,errs
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        old,e1=await run(b,'_old_shell.html');new,e2=await run(b,'gojue.html');await b.close()
    same=0;diff=[]
    for k in old:
        if json.dumps(old[k],ensure_ascii=False,sort_keys=True).replace('\uace0\ub798\uc6e8\uc5b4','고주에')==json.dumps(new.get(k),ensure_ascii=False,sort_keys=True): same+=1  # 2026-12-15 이름만 바뀐 것(고주에→고주에)은 같은 것으로 본다
        else: diff.append(k)
    wrote=sum(1 for k in old if old[k][1])
    print('비교한 조작',len(old),'· 서버에 요청이 나간 조작',wrote,'· 같음',same,'· 다름',len(diff),'· 새 화면에만 있는 조작',[k for k in new if k not in old])
    for k in diff: print('다름',k,'\n  예전',json.dumps(old[k],ensure_ascii=False)[:330],'\n  새  ',json.dumps(new.get(k),ensure_ascii=False)[:330])
    print('화면 오류 예전',e1[:3],'새',e2[:3]);print('요청 종류',sorted(set(c[0] for k in old for c in old[k][1])))
    print('TOTAL',same,'/',len(old))
asyncio.run(main())
