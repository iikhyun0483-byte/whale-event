"""2026-12-14 흐르는 답 — 답 글자가 만들어지는 대로 화면에 나온다(서버 함수 gw-gorae-flow 가 흘려보냄).
가짜 서버 응답만 쓰고 운영 서버에는 아무것도 보내지 않는다. 흘려보내는 쪽은 화면 안에서 한 줄씩 손으로 넘기며(next) 중간 모습을 본다.
사용: python3 harness/tests/t_stream1214.py http://127.0.0.1:8790/
S01 흐름      : 찾는 중 안내 → 무엇을 보는 중인지 → 글자가 이어 붙음 → 끝나면 예전과 같은 답(출처·답한 AI 포함). 예전 함수는 안 부름
S02 지우기    : 서버가 지우라고 하면(reset) 보인 글자를 지우고 다시 찾는 중으로
S03 확인 카드 : 끝 줄에 담긴 확인 카드가 예전처럼 뜬다
S04 멈춤      : 중간에 멈추면 요청을 끊고, 그때까지 나온 글자는 남긴다. 다시 답하기 가능
S05~S09 넘김  : 서버 설정 꺼짐·함수 오류·연결 실패·끝 줄 없음·글자 전 실패 → 예전 함수가 답한다(답이 끊기지 않음), 헛걸음은 10분/2분 쉰다
S10 중간 실패 : 글자가 나온 뒤 실패하면 두 번 묻지 않고 그대로 알린다
S11 로그인    : 로그인이 풀렸으면 예전과 같은 안내
S12 Claude    : Claude 가 답하면 흐르는 답 함수는 부르지 않는다
S13 한글      : 글자가 바이트 중간에서 잘려 와도 깨지지 않는다
S14 따라가기  : 맨 아래를 보고 있으면 따라 내려가고, 위로 올려 읽는 중이면 끌어내리지 않는다
S15 보관      : 대화 보관에는 다 끝난 답만 들어간다
S16 휴대폰    : 360 폭에서 옆으로 넘치지 않는다 / S17 업무 화면에서도 같은 흐름 / S18 route 로 온 한 덩어리 응답도 읽는다
"""
import asyncio, os, sys, json
sys.argv = [sys.argv[0], sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8790/']
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 't_mobile1213.py'), encoding='utf-8').read().split('# 누르는 곳 크기')[0]
exec(compile(src, os.path.join(HERE, 't_mobile1213.py'), 'exec'))
# 화면 안의 가짜 흐름 서버: __FLOW.on 이면 gw-gorae-flow 요청을 가로채 __FLOW.events 를 한 줄씩 흘려보낸다. manual 이면 next() 를 부를 때마다 한 줄
FLOWJS = r"""(()=>{const F=window.__FLOW={on:false,events:[],manual:false,tok:0,wake:null,reqs:[],mode:'',sent:0,aborted:false,next(n){F.tok+=(n||1);if(F.wake){const w=F.wake;F.wake=null;w()}}};
const of=window.fetch.bind(window);
window.fetch=(u,init)=>{const url=String((u&&u.url)||u);if(!F.on||url.indexOf('/functions/v1/gw-gorae-flow')<0)return of(u,init);
  let body={};try{body=JSON.parse(init.body)}catch(e){}F.reqs.push(body);const J=(o,s)=>Promise.resolve(new Response(JSON.stringify(o),{status:s,headers:{'content-type':'application/json'}}));
  if(F.mode==='http500')return J({error:'x'},500);if(F.mode==='http401')return J({error:'고래웨어에 로그인해야 해요'},401);if(F.mode==='off')return J({useOld:true,why:'off'},200);if(F.mode==='neterr')return Promise.reject(new TypeError('Failed to fetch'));
  const enc=new TextEncoder(),sig=init&&init.signal;let i=0;const dead=()=>{F.aborted=true;return new DOMException('aborted','AbortError')};
  return Promise.resolve(new Response(new ReadableStream({async pull(c){
    if(sig&&sig.aborted)return c.error(dead());if(i>=F.events.length)return c.close();
    if(F.manual){while(F.tok<=0&&!(sig&&sig.aborted))await new Promise(res=>{F.wake=res;if(sig)sig.addEventListener('abort',res,{once:true})});if(sig&&sig.aborted)return c.error(dead());F.tok--}
    const e=F.events[i++];F.sent=i;c.enqueue(e instanceof Uint8Array?e:enc.encode(typeof e==='string'?e:'data: '+JSON.stringify(e)+'\n\n'))}}),{status:200,headers:{'content-type':'text/event-stream; charset=utf-8'}}))}})();"""
WT = "(()=>{const e=document.getElementById('wtxt');return e?e.textContent:null})()"
LAST = "(()=>{const m=[...document.querySelectorAll('#view .msg.in')].pop();return m?m.innerText.replace(/\\s+/g,' ').trim():''})()"
OLD = '열려 있는 할 일은 2개예요'
D = lambda s: {'t': 'd', 's': s}
ST_ = lambda s: {'t': 'st', 's': s}
END = lambda ans, **k: {'t': 'end', 'j': {'answer': ans, 'action': None, 'actions': [], 'gap': None, 'used': [], 'model': 'gemini-2.5-flash', **k}}
async def fpage(b, W=1440, H=900, path='#/home', ai2='nokey', st=None, phone=False):
    if not phone: return await tv.page(b, W, H, path=path, extra=FLOWJS, st=st, ai2=ai2)
    st = {} if st is None else st
    c = await b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=2, is_mobile=True, has_touch=True, user_agent=UA_A)
    await c.add_init_script(tv.SESS + ";localStorage.setItem('gw_me',JSON.stringify('%s'));localStorage.setItem('gw_noengine','true');" % tv.ME + FLOWJS)
    await c.route('**/*supabase.co/**', tv.make(st, ai2=ai2))
    for u in ('**/cdn.jsdelivr.net/**', '**/api.met.no/**', '**/api.frankfurter.dev/**'): await c.route(u, lambda r: r.abort())
    pg = await c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    await pg.goto(ROOT + FILE + path); await pg.wait_for_selector('#app:not([hidden])', timeout=30000); await pg.wait_for_timeout(900)
    return c, pg, errs, st
async def flow(pg, events, manual=False, mode=''):
    await pg.evaluate("([ev,m,mode])=>{Object.assign(__FLOW,{on:true,events:ev,manual:m,mode:mode,tok:0,sent:0,aborted:false,reqs:[]})}", [events, manual, mode])
async def step(pg, n=1, ms=160):
    await pg.evaluate("n=>__FLOW.next(n)", n); await pg.wait_for_timeout(ms)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); allerr = []
        # ── S01 흐름 ──
        c, pg, errs, st = await fpage(b)
        await flow(pg, [{'t': 'hi'}, ST_('get_sales'), D('11월 매출 1위는 '), D('동탄점이에요.'), END('11월 매출 1위는 동탄점이에요.', used=['get_sales'])], manual=True)
        await tv.ask(pg, '11월 매출 1위 알려줘', 450)
        a0 = await pg.evaluate("({w:" + WT + ",sec:!!document.getElementById('wsec'),think:!!document.querySelector('.msg .gm-think'),busy:BUSY,stop:document.querySelector('#goBtn').classList.contains('stop')})")
        await step(pg, 2); a1 = await pg.evaluate(WT)
        await step(pg); a2 = await pg.evaluate("({w:" + WT + ",sec:!!document.getElementById('wsec'),busy:BUSY})")
        await step(pg); a3 = await pg.evaluate(WT)
        await step(pg, 1, 500)
        a4 = await pg.evaluate("({w:" + WT + ",last:" + LAST + ",busy:BUSY,reqs:__FLOW.reqs,stop:document.querySelector('#goBtn').classList.contains('stop'),m:(m=>({used:m.used,model:m.model,wait:!!m.wait,ai:!!m.ai,err:!!m.err,text:m.text}))(CHAT[CHAT.length-1])})")
        rq = a4['reqs'][0] if a4['reqs'] else {}
        check('S01a 묻자마자: 찾는 중 안내와 걸린 시간 자리, 멈춤 단추', a0['w'] == '고래웨어 자료를 찾는 중이에요' and a0['sec'] and a0['think'] and a0['busy'] and a0['stop'], a0)
        check('S01b 도구를 부르면 무엇을 보는 중인지 알린다', a1 == '매출 자료를 보는 중이에요', a1)
        check('S01c 글자가 오는 대로 이어 붙는다(아직 답하는 중)', a2['w'] == '11월 매출 1위는 ' and a2['sec'] and a2['busy'] and a3 == '11월 매출 1위는 동탄점이에요.', [a2, a3])
        check('S01d 끝나면 예전과 같은 답 모양: 답 글·쓴 자료·답한 AI 가 그대로 남고, 기다림 표시는 사라지고 답 아래 단추가 나온다', a4['w'] is None and a4['last'].startswith('11월 매출 1위는 동탄점이에요.') and all(x in a4['last'] for x in ('복사', '다시 답하기', '더 짧게', '더 자세히')) and a4['m'] == {'used': ['get_sales'], 'model': 'gemini-2.5-flash', 'wait': False, 'ai': True, 'err': False, 'text': '11월 매출 1위는 동탄점이에요.'} and not a4['busy'] and not a4['stop'], {'화면': a4['last'][:80], '기록': a4['m']})
        check('S01e 보낸 요청: 예전과 같은 칸에 stream 만 더 붙고, 예전 함수는 부르지 않는다', rq.get('stream') is True and rq.get('q') == '11월 매출 1위 알려줘' and rq.get('who') == tv.ME and isinstance(rq.get('history'), list) and st['ai_fns'] == ['gw-gorae2'] and len(a4['reqs']) == 1, {'req': {k: (v if k != 'history' else len(v)) for k, v in rq.items()}, 'fns': st['ai_fns']})
        # 다시 답하기도 같은 길로
        await flow(pg, [{'t': 'hi'}, D('다시 쓴 답이에요.'), END('다시 쓴 답이에요.')])
        await pg.click('#view [data-act=regen]'); await pg.wait_for_timeout(900)
        r = await pg.evaluate("({last:" + LAST + ",n:__FLOW.reqs.length})")
        check('S01f 다시 답하기도 같은 길로 받아 온다', '다시 쓴 답이에요.' in r['last'] and r['n'] == 1 and 'gw-gorae' not in st['ai_fns'], r)
        allerr += errs; await c.close()
        # ── S02 지우기 / S03 확인 카드 ──
        c, pg, errs, st = await fpage(b)
        await flow(pg, [{'t': 'hi'}, D('확인해 볼게요.'), {'t': 'reset'}, ST_('get_stores'), D('가맹점은 2곳이에요.'), END('가맹점은 2곳이에요.', used=['get_stores'])], manual=True)
        await tv.ask(pg, '가맹점 몇 곳이야', 400)
        await step(pg, 2); b1 = await pg.evaluate(WT)
        await step(pg); b2 = await pg.evaluate(WT)
        await step(pg); b3 = await pg.evaluate(WT)
        await step(pg); b4 = await pg.evaluate(WT)
        await step(pg, 1, 500); b5 = await pg.evaluate(LAST)
        check('S02 서버가 지우라고 하면 보인 글자를 지우고 다시 찾는 중으로, 그다음 새 글자', b1 == '확인해 볼게요.' and b2 == '고래웨어 자료를 찾는 중이에요' and b3 == '가맹점 자료를 보는 중이에요' and b4 == '가맹점은 2곳이에요.' and '가맹점은 2곳이에요.' in b5 and '확인해 볼게요' not in b5, [b1, b2, b3, b4])
        await flow(pg, [{'t': 'hi'}, ST_('propose_action'), D('카드를 확인하고 누르면 공지가 올라가요.'), END('카드를 확인하고 누르면 공지가 올라가요.', used=['propose_action'], actions=[{'kind': 'act', 'act': 'notice', 'args': {'title': '[검수] 연말 휴무', 'body': '12.31 쉽니다'}}])])
        await pg.evaluate("Object.assign(__FLOW,{manual:true})"); await tv.ask(pg, '연말 휴무 공지 올려줘', 400); await step(pg, 2)
        c0 = await pg.evaluate(WT); await step(pg, 2, 600)
        check('S03a 확인 카드 도구를 부르면 카드를 만드는 중이라고 알린다', c0 == '확인 카드를 만드는 중이에요', c0)
        c1 = await pg.evaluate("(()=>{const m=[...document.querySelectorAll('#view .msg.in')].pop();return{t:m.innerText.replace(/\\s+/g,' '),val:[...m.querySelectorAll('input,textarea')].map(x=>x.value),btn:[...m.querySelectorAll('button')].map(x=>x.innerText.trim()).filter(Boolean).slice(0,8)}})()")
        check('S03 끝 줄에 담긴 확인 카드가 예전처럼 뜬다(사람이 눌러야 실행)', '공지 올리기' in c1['btn'] and '그만두기' in c1['btn'] and '[검수] 연말 휴무' in c1['val'] and '12.31 쉽니다' in c1['val'] and not any('notice' in str(x) for x in st['calls'][-4:]), c1)
        allerr += errs; await c.close()
        # ── S04 멈춤 ──
        c, pg, errs, st = await fpage(b)
        await flow(pg, [{'t': 'hi'}, D('첫 문장이에요. '), D('둘째 문장이에요.'), END('첫 문장이에요. 둘째 문장이에요.')], manual=True)
        await tv.ask(pg, '길게 답해줘', 400); await step(pg, 2)
        await pg.click('#goBtn'); await pg.wait_for_timeout(500)
        s4 = await pg.evaluate("({last:" + LAST + ",busy:BUSY,ab:__FLOW.aborted,sent:__FLOW.sent,re:!!document.querySelector('#view [data-act=regen]'),w:" + WT + "})")
        check('S04 중간에 멈추면 요청을 끊고, 그때까지 나온 글자는 남기고, 다시 답하기를 낼 수 있다', '첫 문장이에요.' in s4['last'] and '멈췄어요' in s4['last'] and '둘째 문장' not in s4['last'] and not s4['busy'] and s4['ab'] and s4['sent'] == 2 and s4['re'] and s4['w'] is None and 'gw-gorae' not in st['ai_fns'], s4)
        allerr += errs; await c.close()
        # ── S05~S09 예전 함수로 넘기기 ──
        for name, mode, ev, again in (('S05 서버 설정이 꺼져 있으면(useOld)', 'off', [], False), ('S06 흐르는 답 함수가 오류(500)를 내면', 'http500', [], False), ('S07 흐르는 답 함수에 연결하지 못하면', 'neterr', [], False),
                                      ('S08 글자를 보내다가 끝 줄 없이 끊기면', '', [{'t': 'hi'}, D('반쯤 쓴 ')], True), ('S09 글자를 보내기 전에 실패를 알리면', '', [{'t': 'hi'}, {'t': 'end', 'status': 502, 'j': {'error': 'boom'}}], True)):
            c, pg, errs, st = await fpage(b)
            await flow(pg, ev, mode=mode); await tv.ask(pg, '할 일 알려줘', 1300)
            t1 = await pg.evaluate(LAST); n1 = await pg.evaluate("__FLOW.reqs.length"); f1 = list(st['ai_fns'])
            await tv.ask(pg, '한 번 더', 1300); n2 = await pg.evaluate("__FLOW.reqs.length"); t2 = await pg.evaluate(LAST)
            ok = OLD in t1 and '반쯤' not in t1 and n1 == 1 and f1 == ['gw-gorae2', 'gw-gorae'] and OLD in t2 and (n2 == 2 if again else n2 == 1)
            check(name + ': 예전 함수가 답한다(답이 끊기지 않음)' + ('' if again else ', 그 뒤 한동안은 헛걸음하지 않는다'), ok and not errs, {'답': t1[:60], '흐름 요청': [n1, n2], '부른 함수': st['ai_fns']})
            allerr += errs; await c.close()
        # ── S10 글자가 나온 뒤 실패 / S11 로그인 풀림 / S12 Claude ──
        c, pg, errs, st = await fpage(b)
        await flow(pg, [{'t': 'hi'}, D('글자가 나오다가 '), {'t': 'end', 'status': 502, 'j': {'error': 'boom'}}]); await tv.ask(pg, '할 일 알려줘', 1200)
        t = await pg.evaluate(LAST)
        check('S10 글자가 나온 뒤 실패하면 두 번 묻지 않고 그대로 알린다', '고래 서버가 응답하지 않았어요' in t and 'gw-gorae' not in st['ai_fns'] and await pg.evaluate("!!document.querySelector('#view [data-act=regen]')"), {'답': t[:80], '부른 함수': st['ai_fns']})
        allerr += errs; await c.close()
        c, pg, errs, st = await fpage(b)
        await flow(pg, [], mode='http401'); await tv.ask(pg, '할 일 알려줘', 1200); t = await pg.evaluate(LAST)
        check('S11 로그인이 풀렸으면 예전과 같은 안내(예전 함수에 다시 묻지 않음)', '고래웨어에 로그인해야 해요' in t and 'gw-gorae' not in st['ai_fns'], {'답': t[:90], '부른 함수': st['ai_fns']})
        allerr += errs; await c.close()
        c, pg, errs, st = await fpage(b, ai2='claude')
        await flow(pg, [{'t': 'hi'}, D('흐르는 답'), END('흐르는 답')]); await tv.ask(pg, '할 일 알려줘', 1200); t = await pg.evaluate(LAST)
        check('S12 Claude 가 답하면 흐르는 답 함수는 부르지 않는다', 'Claude가 답했어요' in t and await pg.evaluate("__FLOW.reqs.length") == 0 and st['ai_fns'] == ['gw-gorae2'], {'답': t[:50], '부른 함수': st['ai_fns']})
        allerr += errs; await c.close()
        # ── S13 한글이 바이트 중간에서 잘려도 ──
        c, pg, errs, st = await fpage(b)
        await pg.evaluate("""()=>{const all=new TextEncoder().encode(['{"t":"hi"}','{"t":"d","s":"한글이 깨지지 않아요. "}','{"t":"d","s":"매출은 1,234,000원이에요."}','{"t":"end","j":{"answer":"한글이 깨지지 않아요. 매출은 1,234,000원이에요.","actions":[],"used":[],"model":"gemini-2.5-flash"}}'].map(x=>'data: '+x+'\\n\\n').join(''));const ev=[];for(let i=0;i<all.length;i+=5)ev.push(all.slice(i,i+5));Object.assign(__FLOW,{on:true,events:ev,manual:false,mode:''})}""")
        await tv.ask(pg, '매출 알려줘', 1300); t = await pg.evaluate(LAST)
        check('S13 글자가 바이트 중간에서 잘려 와도 깨지지 않는다', '한글이 깨지지 않아요. 매출은 1,234,000원이에요.' in t and '�' not in t, t[:80])
        allerr += errs; await c.close()
        # ── S14 따라 내려가기 ──
        c, pg, errs, st = await fpage(b, H=700)
        long1 = '\n'.join('%d번째 줄이에요.' % i for i in range(1, 41)); long2 = '\n'.join('%d번째 줄이에요.' % i for i in range(41, 81))
        await flow(pg, [{'t': 'hi'}, D(long1), D('\n' + long2), D('\n끝 줄이에요.'), END(long1 + '\n' + long2 + '\n끝 줄이에요.')], manual=True)
        await tv.ask(pg, '길게', 400); await step(pg, 2, 300)
        y1 = await pg.evaluate("({y:scrollY,bottom:innerHeight+scrollY>=document.body.scrollHeight-4,sh:document.body.scrollHeight})")
        await pg.evaluate("window.scrollTo(0,0)"); await pg.wait_for_timeout(120); await step(pg, 1, 300)
        y2 = await pg.evaluate("({y:scrollY,sh:document.body.scrollHeight})")
        await pg.evaluate("window.scrollTo(0,document.body.scrollHeight)"); await pg.wait_for_timeout(120); await step(pg, 1, 300)
        y3 = await pg.evaluate("({bottom:innerHeight+scrollY>=document.body.scrollHeight-4})")
        await step(pg, 1, 500)
        check('S14 맨 아래를 보고 있으면 따라 내려가고, 위로 올려 읽는 중이면 끌어내리지 않는다', y1['bottom'] and y1['y'] > 200 and y2['y'] == 0 and y2['sh'] > y1['sh'] and y3['bottom'], [y1, y2, y3])
        # ── S15 보관 ──
        await pg.wait_for_timeout(1500)
        sv = await pg.evaluate("(()=>{const L=JSON.parse(localStorage.getItem('gw_chats_'+ME)||localStorage.getItem('chats_'+ME)||'[]');const keys=Object.keys(localStorage).filter(k=>/chats_/.test(k));const all=keys.map(k=>localStorage.getItem(k)).join('');return{keys:keys.length,hasEnd:all.indexOf('끝 줄이에요.')>=0,wait:all.indexOf('\"wait\":true')>=0}})()")
        saved = [x for x in st['calls'] if 'gw_chat_save' in str(x)]
        check('S15 대화 보관에는 다 끝난 답만 들어간다(답하는 중인 글은 안 넣음)', (sv['hasEnd'] or len(saved) > 0) and not sv['wait'], {'기기 보관': sv, '서버 보관 요청': len(saved)})
        allerr += errs; await c.close()
        # ── S16 휴대폰 360 ──
        c, pg, errs, st = await fpage(b, W=360, H=700, phone=True)
        await flow(pg, [{'t': 'hi'}, ST_('get_billing'), D('11월 로열티 청구 합계는 12,345,000원이고 가맹점 38곳에 나갔어요. '), D('가장 큰 곳은 동탄점 1,200,000원이에요. https://example.com/a-very-long-address-that-should-wrap/and/not/overflow/the/screen'), END('끝')], manual=True)
        await pg.fill('#q', '정산 알려줘'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(450); await step(pg, 2)
        m1 = await pg.evaluate(WT); await step(pg, 2, 300)
        m2 = await pg.evaluate("({w:" + WT + ",over:document.documentElement.scrollWidth-innerWidth,bubble:(()=>{const e=document.getElementById('wtxt').closest('.msg').getBoundingClientRect();return Math.round(e.right)})()})")
        await step(pg, 1, 500)
        check('S16 휴대폰 360 폭: 흐르는 글자가 옆으로 넘치지 않는다', m1 == '정산 자료를 보는 중이에요' and '동탄점' in m2['w'] and m2['over'] <= 0 and m2['bubble'] <= 360 and not errs, {'안내': m1, '넘침': m2['over'], '말풍선 오른쪽': m2['bubble']})
        allerr += errs; await c.close()
        # ── S17 업무 화면에서도 ──
        c, pg, errs, st = await fpage(b, path='#/c/order')
        await flow(pg, [{'t': 'hi'}, D('발주는 '), D('1건이에요.'), END('발주는 1건이에요.')], manual=True)
        await tv.ask(pg, '오늘 발주 몇 건이야', 500); await step(pg, 2, 250)
        w1 = await pg.evaluate("({w:" + WT + ",h:location.hash})"); await step(pg, 2, 600)
        w2 = await pg.evaluate("({last:" + LAST + ",q:(__FLOW.reqs[0]||{}).q||''})")
        check('S17 업무 화면에서 물어도 같은 흐름으로 답한다', w1['w'] == '발주는 ' and '발주는 1건이에요.' in w2['last'] and '오늘 발주 몇 건이야' in w2['q'], [w1, w2['last'][:60], w2['q'][:60]])
        allerr += errs; await c.close()
        # ── S18 실제 길(route)로 온 한 덩어리 응답 ──
        st0 = {'flow': ''.join('data: ' + json.dumps(e, ensure_ascii=False) + '\n\n' for e in [{'t': 'hi', 'v': 'flow-1'}, ST_('get_tasks'), D('열려 있는 할 일은 '), D('3개예요.'), END('열려 있는 할 일은 3개예요.', used=['get_tasks'])])}
        c, pg, errs, st = await fpage(b, st=st0)
        await tv.ask(pg, '할 일 알려줘', 1400); t = await pg.evaluate(LAST)
        check('S18 서버가 보낸 흐름 응답을 그대로 읽어 답한다(가로채지 않은 실제 요청 길)', '열려 있는 할 일은 3개예요.' in t and st['ai_fns'] == ['gw-gorae2', 'gw-gorae-flow'] and st['asks'][-1].get('stream') is True, {'답': t[:60], '부른 함수': st['ai_fns']})
        allerr += errs; await c.close()
        check('S19 모든 장면에서 화면 오류 없음', not allerr, allerr[:3])
        await b.close()
    print(f'\nTOTAL {sum(R)} / {len(R)}')
asyncio.run(main())
