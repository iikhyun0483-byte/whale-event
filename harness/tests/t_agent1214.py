"""2026-12-14 고래 AI 에이전트 — 번개 단추로 들어가는 전용 화면, 고래 팀이 계획 → 나눠서 처리 → 보고, 채팅창 연동.
가짜 서버 응답만 쓰고 운영 서버에는 아무것도 보내지 않는다.
사용: python3 harness/tests/t_agent1214.py http://127.0.0.1:8790/
X01 들어가기   : 왼쪽 메뉴 번개 → 전용 화면(바탕이 본 화면과 다름), 고래 5마리, 추천 6개, 입력창 안내가 에이전트용
X02 한 번 실행 : 계획(2단계) → 단계 순서·앞 단계 결과 넘기기 → 정리. 팀·단계·진행·작업 기록이 화면에 보인다
X03 결과       : 최종 보고(표·목록), 확인 카드는 대화로 이어짐(대화에서 눌러야 실행), 끝난 기록 전송, 최근 맡긴 일
X04 스스로 추가: 단계가 막히면 도우미 고래, 일이 크면 검토 고래가 스스로 합류. 동시에 여러 단계
X05 멈춤·실패  : 멈춤 단추, 계획을 못 받으면 한 단계로, 한도 초과 안내
X06 그대로인 것: 예전 관리 화면(#/agent/manage), 보통 대화는 예전 그대로 대화 함수로
X10 실제 처리  : 되돌릴 수 있는 내부 일(할 일·요청·메모·노트·품절 요청)은 사람 누름 없이 바로 서버에 보내고, 공지·입출금·긴급은 확인 카드로만. 되돌리기. 빈 칸이면 카드로
X11 AI 연결    : 연결 상태 펼치기(열쇠 이름 안내), 서버가 준 호출 상한 적용
X12 말뜻       : 최근 대화·보던 화면을 같이 보내고, 이해한 뜻을 먼저 보여 준다
X15 예약       : "매일 아침 9시에 ~"·예약 칸 → 서버 예약, 지우기
X16 창 닫기    : 진행 남기기, 닫으면 서버로 넘김, 넘겨받으면 손 떼기, 서버 결과 받아 오기
X14 쓰는 법    : 처음 쓰는 사람용 물음 칩, 안내 고래가 사용 안내를 찾아 알려 주고 그 화면을 열어 둠(서버에 쓰는 일 없음)
X13 능동       : 알아서 챙기기(계획 호출 없이 정해 둔 순서), 매일 자동 둘러보기(켠 사람만·하루 한 번·대화를 막지 않음)
X07 휴대폰     : 머리줄 번개 단추 44px, 옆 넘침 없음, 누르는 곳 44px
X08 안전       : 답 속 태그가 그대로 글자로만 보인다(화면에 끼어들지 않음)
"""
import asyncio, json, os, sys, types
from playwright.async_api import async_playwright
ROOT = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8790/'
HERE = os.path.dirname(os.path.abspath(__file__))
def load(name, cut):
    src = open(os.path.join(HERE, name), encoding='utf-8').read().split(cut)[0]
    m = types.ModuleType(name); old = sys.argv; sys.argv = [old[0], ROOT]; m.__dict__['__file__'] = os.path.join(HERE, name); exec(compile(src, os.path.join(HERE, name), 'exec'), m.__dict__); sys.argv = old; return m
tm = load('t_mobile1213.py', '# 누르는 곳 크기'); tv = tm.tv
R = []
def check(name, ok, info=''):
    R.append(bool(ok)); print(('PASS' if ok else 'FAIL'), name, json.dumps(info, ensure_ascii=False)[:560], flush=True)
PLAN2 = {'title': '안주 분기별 분석', 'level': 'normal', 'steps': [{'n': 1, 'role': 'research', 'title': '안주 판매 조회', 'task': '안주 분류의 최근 12개월 분기별 판매를 조회해 표로 정리', 'after': []}, {'n': 2, 'role': 'write', 'title': '추천 안주 정리', 'task': '1단계 결과로 추천 안주 3개와 이유를 정리하고 고래 노트 카드를 준비', 'after': [1]}], 'cannot': ''}
PLAN4 = {'title': '행사 추천', 'level': 'hard', 'steps': [{'n': 1, 'role': 'research', 'title': '주류 판매 조회', 'task': '주류 분기별 판매 조회', 'after': []}, {'n': 2, 'role': 'research', 'title': '안주 판매 조회', 'task': '안주 분기별 판매 조회', 'after': []}, {'n': 3, 'role': 'analyze', 'title': '행사 후보 비교', 'task': '1·2단계로 행사 후보 3개 비교', 'after': [1, 2]}, {'n': 4, 'role': 'write', 'title': '공지 초안', 'task': '공지 초안', 'after': [3]}], 'cannot': '카톡 발송'}
OUT1 = '안주는 2026년 1분기에 5,339개 나갔어요.\n| 분기 | 수량 | 실매출 |\n| --- | --- | --- |\n| 2026-Q1 | 5,339 | 34,955,521 |\n| 2026-Q2 | 5,544 | 36,066,443 |\n근거: 품목별 판매(2026-01~2026-12)'
OUT2 = '추천 안주 3개예요.\n- [검수] 먹태\n- [검수] 육포\n- [검수] 나초\n근거: 1단계 결과'
FINAL = '안주 판매는 2분기에 가장 많았어요.\n핵심\n- 2026-Q2 5,544개로 가장 많음\n- 추천 안주 3개: [검수] 먹태, 육포, 나초\n| 분기 | 수량 |\n| --- | --- |\n| 2026-Q1 | 5,339 |\n| 2026-Q2 | 5,544 |\n사람이 할 일\n- 확인 카드 누르기 <img src=x onerror="window.__xss=1"> **굵게**'
def agent_route(st, script):
    """mode 가 붙은 요청만 가로챈다. script: {'plan':[...], 'step':[...], 'final':[...]} 값은 답(dict)·(status, dict)·함수(body)·('wait', 초, 답)"""
    st.setdefault('ag', [])
    async def h(route):
        try: body = json.loads(route.request.post_data or '{}')
        except Exception: body = {}
        mode = body.get('mode')
        if not mode: return await route.fallback()
        import time
        if mode in ('reg', 'save', 'runs', 'seen', 'jobs', 'job_save'):  # 서버 실행기와 주고받는 기록(AI 아님)
            st.setdefault('agr', []).append({**body, '_t': time.time()}); J = st.setdefault('jobs', [])
            if mode == 'reg': x = {'rid': st.get('rid', 900)}
            elif mode == 'save': x = {'ok': True, 'takeover': bool(st.get('takeover'))}
            elif mode == 'runs': x = {'runs': st.get('runs', [])}
            elif mode == 'jobs': x = {'jobs': [j for j in J if j.get('active', True)]}
            elif mode == 'job_save':
                jid = body.get('id') or next((j['id'] for j in J if body.get('kind') == 'patrol' and j.get('kind') == 'patrol'), None)
                if jid: j = next(j for j in J if j['id'] == jid); j.update({k: v for k, v in body.items() if k in ('goal', 'cadence', 'day', 'hhmm', 'active') and v is not None})
                else: j = {'id': len(J) + 1, 'goal': body.get('goal'), 'kind': body.get('kind', 'task'), 'cadence': body.get('cadence') or '매일', 'day': body.get('day') or 1, 'hhmm': body.get('hhmm') or '09:00', 'active': body.get('active', True), 'last_run': None}; J.append(j)
                x = {'job': j}
            else: x = {'ok': True}
            return await route.fulfill(status=200, content_type='application/json', body=json.dumps(x, ensure_ascii=False))
        st['ag'].append({**body, '_t': time.time()})
        if mode == 'done': return await route.fulfill(status=200, content_type='application/json', body='{"ok":true}')
        q = script.get(mode) or []; x = q.pop(0) if q else {'error': '[검수] 준비된 답 없음'}
        if callable(x): x = x(body)
        status = 200
        if isinstance(x, tuple) and x[0] == 'wait': await asyncio.sleep(x[1]); x = x[2]
        if isinstance(x, tuple): status, x = x
        if 'error' in x and status == 200: status = 502
        try: await route.fulfill(status=status, content_type='application/json', body=json.dumps(x, ensure_ascii=False))
        except Exception: pass
    return h
WR = {'gw_save_task': {'id': 901}, 'gw_request_create': {'id': 902}, 'gw_gorae_note_save': {'id': 77}, 'gw_save_notice': {'id': 55}, 'gw_request_answer': {'ok': True}}
def wrote(st, n0=0): return [x[0] for x in st.get('rpcb', [])[n0:]]
STATE = "(()=>{const r=AXX.run||{};return{st:r.st,steps:(r.steps||[]).map(s=>s.st+':'+s.who),team:(r.team||[]).map(t=>t.id+':'+t.st+(t.joined?':j':'')),calls:r.calls,final:(r.final||'').slice(0,30),busy:!!AXX.busy,hash:location.hash,cards:r.cards}})()"
async def wait_run(pg, ms=9000):
    await pg.wait_for_function("AXX.run&&AXX.run.t1>0", timeout=ms); await pg.wait_for_timeout(350)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        # ── X01 들어가기 ──
        c, pg, errs, st = await tv.page(b, 1440, 900, st={'rpc': dict(WR)})
        home_bg = await pg.evaluate("getComputedStyle(document.querySelector('main')).backgroundImage")
        await pg.click('#side a.nav.agent'); await pg.wait_for_timeout(600)
        a = await pg.evaluate("""({hash:location.hash,cls:document.body.classList.contains('route-agent'),bg:getComputedStyle(document.querySelector('main')).backgroundImage,whales:document.querySelectorAll('#view .ax-crew img.whale').length,
          h2:(document.querySelector('#view .ax-hero h2')||{}).innerText||'',sug:document.querySelectorAll('#view .ax-sugb').length,tabs:[...document.querySelectorAll('#view .ax-tabs a')].map(x=>x.innerText.trim()),ph:document.getElementById('q').placeholder,
          pressed:document.getElementById('agBtn').getAttribute('aria-pressed'),btnVis:document.getElementById('agBtn').getBoundingClientRect().width>0,cur:document.querySelector('#side a.nav.agent').getAttribute('aria-current'),flow:document.querySelectorAll('#view .ax-flow li').length,
          bolt:[getComputedStyle(document.querySelector('#view .ax-tabs a[aria-current] svg')).fill,getComputedStyle(document.querySelector('#view .ax-tabs a[aria-current]')).backgroundColor,getComputedStyle(document.querySelector('#agBtn svg')).fill],uniq:[new Set([...document.querySelectorAll('#view .ax-sugb img.whale')].map(x=>x.getAttribute('src'))).size,new Set([...document.querySelectorAll('#view .ax-crew img.whale')].map(x=>x.getAttribute('src'))).size,new Set([...document.querySelectorAll('#view .ax-hero img.whale, #view .ax-pat img.whale, #view .ax-sugb img.whale')].map(x=>x.getAttribute('src'))).size],pat:(document.querySelector('#view .ax-pat-h b')||{}).innerText||'',patBtn:!!document.querySelector('#view .ax-pat [data-act=axpatrol]'),sw:(document.querySelector('#view .ax-sw')||{getAttribute(){}}).getAttribute('aria-checked'),rule:document.querySelectorAll('#view .ax-rule > div').length,hint:document.getElementById('chint').innerText,label:[...document.querySelectorAll('#view img.whale')].map(s=>s.getAttribute('alt')).slice(0,5),ov:document.documentElement.scrollWidth>innerWidth})""")
        check('X01 왼쪽 메뉴 번개 → 고래 AI 에이전트 화면: 고래 5마리·추천 6개·순서 4칸·탭 2개, 입력창 안내가 에이전트용으로 바뀐다', a['hash'] == '#/agent' and a['cls'] and a['whales'] == 5 and '고래 AI 에이전트 비서 팀' in a['h2'] and a['sug'] == 6 and a['flow'] == 4 and a['tabs'][0] == '일 맡기기' and a['tabs'][1].startswith('카드·연결·기록') and '에이전트' in a['ph'] and a['pressed'] == 'true' and a['btnVis'] and a['cur'] == 'page' and '확인 카드' in a['hint'] and '팀장 고래' in a['label'] and '실행 고래' in a['label'] and '챙길 일을 찾았어요' in a['pat'] and a['patBtn'] and a['sw'] == 'false' and a['rule'] == 3 and not a['ov'], a)
        check('X01c 고래 색이 겹치지 않는다: 추천 6개는 6가지, 맨 위 고래 5마리는 5가지 서로 다른 고래이고, 처음 화면 전체에 고래 그림은 7가지가 모두 쓰인다', a['uniq'] == [6, 5, 7], a['uniq'])
        check('X01d 고른 탭(일 맡기기)은 옅은 하늘색으로 꽉 차고 글자·번개가 보인다. 입력창 옆 번개는 하늘색', a['bolt'][0] == 'rgb(11, 127, 184)' and a['bolt'][1] not in ('rgb(255, 255, 255)', 'rgba(0, 0, 0, 0)', 'rgb(22, 35, 61)') and a['bolt'][2] == 'rgb(76, 201, 251)', a['bolt'])
        check('X01b 본 화면과 구분: 에이전트 화면만 바다빛 바탕(그라데이션), 대화 화면은 그대로', 'gradient' in a['bg'] and 'gradient' not in home_bg, {'home': home_bg[:40], 'agent': a['bg'][:60]})
        await pg.screenshot(path='/tmp/ax_idle_pc.png')
        # ── X02 한 번 실행 ──
        script = {'plan': [('wait', 0.7, {'plan': PLAN2, 'model': 'gemini-2.5-flash'})], 'step': [('wait', 0.9, {'answer': OUT1, 'used': ['get_product_sales'], 'model': 'gemini-2.5-flash', 'actions': []}), ('wait', 0.9, {'answer': OUT2, 'used': [], 'model': 'gemini-2.5-flash', 'actions': [{'kind': 'act', 'act': 'note', 'args': {'topic': '[검수] 추천 안주', 'steps': '먹태·육포·나초'}}, {'kind': 'act', 'act': 'notice', 'args': {'title': '[검수] 추천 안주 안내', 'body': '먹태·육포·나초를 추천해요'}}]})], 'final': [('wait', 0.5, {'answer': FINAL, 'model': 'gemini-2.5-flash'})]}
        await c.route('**/functions/v1/gw-gorae2', agent_route(st, script))
        await pg.fill('#q', '안주류 분기별 판매 추이와 추천 안주 정리해 줘'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(350)
        s0 = await pg.evaluate("({pill:(document.querySelector('#axrun .ax-pill')||{}).innerText||'',mates:[...document.querySelectorAll('#axrun .ax-mate b')].map(x=>x.innerText),work:!!document.querySelector('#axrun .ax-mate.st-work img.whale.work'),stop:!!document.querySelector('#axrun .ax-stop'),goStop:document.getElementById('goBtn').classList.contains('stop'),goal:(document.querySelector('#axrun .ax-goal b')||{}).innerText||'',q:document.getElementById('q').value})")
        check('X02a 맡기자마자(0.4초 안) 화면이 바뀐다: "계획 세우는 중", 팀장 고래가 일하는 모습, 멈춤 단추', s0['pill'] == '계획 세우는 중' and s0['mates'] == ['팀장 고래'] and s0['work'] and s0['stop'] and s0['goStop'] and '안주류' in s0['goal'] and s0['q'] == '', s0)
        await pg.wait_for_function("AXX.run&&AXX.run.st==='run'&&AXX.run.steps.some(s=>s.st==='run')", timeout=5000); await pg.wait_for_timeout(250)
        s1 = await pg.evaluate("({pill:document.querySelector('#axrun .ax-pill').innerText,mates:[...document.querySelectorAll('#axrun .ax-mate')].map(x=>x.querySelector('b').innerText+':'+[...x.classList].find(c=>c.startsWith('st-'))),steps:[...document.querySelectorAll('#axrun .ax-step')].map(x=>[...x.classList].find(c=>c.startsWith('st-'))),sec:!!document.querySelector('#axrun [data-axsec]'),log:document.querySelectorAll('#axrun .ax-log li').length,logOpen:document.querySelector('#axrun .ax-log').open,bar:+document.querySelector('#axrun .ax-bar').getAttribute('aria-valuenow')})")
        check('X02b 계획이 오면 팀(팀장·조사·글)과 2단계가 보이고, 1단계만 먼저 일한다(2단계는 1단계를 기다림). 작업 기록이 펼쳐져 쌓인다', s1['pill'] == '나눠서 일하는 중' and s1['mates'] == ['팀장 고래:st-done', '조사 고래:st-work', '글 고래:st-wait'] and s1['steps'] == ['st-run', 'st-wait'] and s1['sec'] and s1['log'] >= 3 and s1['logOpen'] and 0 < s1['bar'] < 100, s1)
        await pg.screenshot(path='/tmp/ax_run_pc.png')
        await wait_run(pg)
        ag = st['ag']; modes = [x['mode'] for x in ag]
        st1 = next(x for x in ag if x['mode'] == 'step' and x['role'] == 'research'); st2 = next(x for x in ag if x['mode'] == 'step' and x['role'] == 'write'); fin = next(x for x in ag if x['mode'] == 'final')
        check('X02c 서버로 간 순서와 내용: 계획 → 조사 단계(계획의 할 일 그대로) → 글 단계(1단계 결과를 자료로 넘김) → 정리(두 단계 결과) → 끝난 기록', modes == ['plan', 'step', 'step', 'final', 'done'] and ag[0]['goal'].startswith('안주류') and st1['q'] == PLAN2['steps'][0]['task'] and not st1.get('files') and st2['files'][0]['name'].startswith('1단계 조사') and '5,339' in st2['files'][0]['text'] and len(fin['files']) == 2 and '추천 안주 3개' in fin['files'][1]['text'] and '[처리 결과]' in fin['files'][1]['text'] and '고래 노트 저장: 저장했어요' in fin['files'][1]['text'] and '(바로 처리함)' in fin['files'][1]['text'] and '공지 올리기: 사람 확인을 기다려요 (확인 카드)' in fin['files'][1]['text'] and st2['_t'] > st1['_t'] and ag[4]['stats']['steps'] == 2 and ag[4]['stats']['team'] == 3 and ag[4]['stats']['did'] == 1 and ag[4]['stats']['cards'] == 1 and ag[4]['title'] == '안주 분기별 분석' and all(x.get('who') == tv.ME for x in ag), {'modes': modes, 'st2files': [f['name'] for f in st2.get('files', [])], 'done': ag[4].get('stats')})
        # ── X03 결과 ──
        f = await pg.evaluate("""({pill:document.querySelector('#axrun .ax-pill').innerText,bar:+document.querySelector('#axrun .ax-bar').getAttribute('aria-valuenow'),h3:document.querySelector('#axrun .ax-final h3').innerText.trim(),tbl:document.querySelectorAll('#axrun .ax-final .ax-tbl tbody tr').length,li:document.querySelectorAll('#axrun .ax-final .ax-md li').length,bold:!!document.querySelector('#axrun .ax-final .ax-md b'),
          img:document.querySelectorAll('#axrun .ax-md img').length,xss:window.__xss||0,txt:document.querySelector('#axrun .ax-final .ax-md').innerText.includes('<img src=x'),card:(document.querySelector('#axrun .ax-final a.btn.primary')||{}).innerText||'',stop:!!document.querySelector('#axrun .ax-stop'),goStop:document.getElementById('goBtn').classList.contains('stop'),busy:!!AXX.busy,
          steps:[...document.querySelectorAll('#axrun .ax-step')].map(x=>x.querySelector('.ax-st').innerText),det:document.querySelectorAll('#axrun .ax-step details').length,model:(document.querySelector('#axrun .ax-final .ax-note')||{}).innerText||'',chat:CHAT.map(m=>m.role+':'+(m.agent?'a':'')+':'+((m.acts||[]).length)),toast:document.getElementById('toast').innerText})""")
        check('X03a 끝나면 "끝냈어요"·진행 100, 최종 보고가 표(2줄)·목록·굵은 글씨로 보이고, 단계마다 걸린 시간·읽은 자료와 결과 펼치기가 있다', f['pill'] == '끝냈어요' and f['bar'] == 100 and f['h3'] == '최종 보고' and f['tbl'] == 2 and f['li'] >= 3 and f['bold'] and '품목별 판매' in f['steps'][0] and f['det'] == 2 and f['model'] == '' and not f['stop'] and not f['goStop'] and not f['busy'] and '끝냈어요' in f['toast'], f)
        check('X08 답 속의 태그는 글자로만 보인다(그림·스크립트가 화면에 끼어들지 않음)', f['img'] == 0 and f['xss'] == 0 and f['txt'], {'img': f['img'], 'xss': f['xss']})
        w = wrote(st)
        d10 = await pg.evaluate("""({did:(document.querySelector('#axrun .ax-did h3')||{}).innerText||'',row:[...document.querySelectorAll('#axrun .ax-did .ax-act')].map(x=>x.innerText.replace(/\\s+/g,' ').trim()),undo:document.querySelectorAll('#axrun .ax-did [data-act=actundo]').length,
          need:(document.querySelector('#axrun .ax-need h3')||{}).innerText||'',form:document.querySelectorAll('#axrun .ax-need form[data-form=act]').length,title:(document.querySelector('#axrun .ax-need input[name=title]')||{}).value||'',body:(document.querySelector('#axrun .ax-need textarea[name=body]')||{}).value||'',
          cnt:[...document.querySelectorAll('#axrun .ax-meta .ax-cnt')].map(x=>x.innerText),say:[...document.querySelectorAll('#axrun .ax-mate small')].map(x=>x.innerText),runlog:RUNLOG[0]&&RUNLOG[0].src})""")
        check('X10a 실제 처리: 고래 노트 저장은 사람이 누르지 않아도 바로 서버에 보냈고(처리한 일 1건·되돌리기 있음), 공지는 보내지 않고 내용이 채워진 확인 카드로만 올라온다', w.count('gw_gorae_note_save') == 1 and 'gw_save_notice' not in w and '처리한 일 1건' in d10['did'] and '고래 노트 저장' in d10['row'][0] and d10['undo'] == 1 and '확인이 필요한 일 1건' in d10['need'] and d10['form'] == 1 and d10['title'] == '[검수] 추천 안주 안내' and '먹태' in d10['body'] and d10['cnt'] == ['처리 1건', '확인 1건'] and '1건 처리했어요' in d10['say'] and d10['runlog'] == '고래 AI 에이전트가 바로 처리', {'w': w, 'd': d10})
        note_b = next(x[1] for x in st['rpcb'] if x[0] == 'gw_gorae_note_save')
        check('X10b 서버로 간 내용: 로그인한 사람 이름으로, 에이전트가 채운 칸 그대로', note_b['p']['topic'] == '[검수] 추천 안주' and note_b['p']['steps'] == '먹태·육포·나초' and note_b['p']['who'] == tv.ME, note_b)
        check('X03b 대화 기록에 이어진다: 맡긴 말과 보고가 대화에 들어가고, 처리한 일·확인 카드 2건도 같이 간다', f['chat'][-2:] == ['user:a:0', 'gorae:a:2'], {'chat': f['chat']})
        n1 = len(st['rpcb']); await pg.click('#axrun .ax-need form[data-form=act] button.btn.primary'); await pg.wait_for_timeout(900)
        d11 = await pg.evaluate("({did:(document.querySelector('#axrun .ax-did h3')||{}).innerText||'',need:!!document.querySelector('#axrun .ax-need'),rows:[...document.querySelectorAll('#axrun .ax-did .ax-act')].map(x=>x.innerText.replace(/\\s+/g,' ').trim()),cnt:[...document.querySelectorAll('#axrun .ax-meta .ax-cnt')].map(x=>x.innerText),hash:location.hash})")
        nb = [x[1] for x in st['rpcb'][n1:] if x[0] == 'gw_save_notice']
        check('X10c 확인 카드는 에이전트 화면에서 바로 누를 수 있고, 눌러야만 공지가 올라간다. 누른 뒤에는 "사람이 확인"으로 처리한 일에 들어간다', len(nb) == 1 and nb[0]['p']['title'] == '[검수] 추천 안주 안내' and '처리한 일 2건' in d11['did'] and not d11['need'] and any('사람이 확인' in x for x in d11['rows']) and d11['cnt'] == ['처리 2건'] and d11['hash'] == '#/agent', {'nb': len(nb), 'd': d11})
        n2 = len(st['rpcb']); await pg.click('#axrun .ax-did [data-act=actundo][data-j="0"]'); await pg.wait_for_timeout(900)
        d12 = await pg.evaluate("({rows:[...document.querySelectorAll('#axrun .ax-did .ax-act')].map(x=>x.className+'|'+x.innerText.replace(/\\s+/g,' ').trim()),did:(document.querySelector('#axrun .ax-did h3')||{}).innerText||''})"); ub = [x[1] for x in st['rpcb'][n2:] if x[0] == 'gw_gorae_note_save']
        check('X10d 되돌리기: 바로 처리한 일을 누르면 서버에 되돌림을 보내고 줄이 "되돌렸어요"로 바뀐다', len(ub) == 1 and ub[0]['p'].get('hidden') is True and ub[0]['p'].get('id') == 77 and 'off' in d12['rows'][0] and '되돌렸어요' in d12['rows'][0] and '처리한 일 1건' in d12['did'], {'ub': ub, 'd': d12})
        await pg.screenshot(path='/tmp/ax_done_pc.png', full_page=True)
        await pg.click('#axrun .ax-final a[href="#/home"]'); await pg.wait_for_timeout(700)
        h = await pg.evaluate("({hash:location.hash,cls:document.body.classList.contains('route-agent'),tag:(document.querySelector('#view .msg.in .ax-tag')||{}).innerText||'',tbl:document.querySelectorAll('#view .msg.in .ax-tbl').length,card:document.querySelectorAll('#view .msg.in .card2').length,ph:document.getElementById('q').placeholder,regen:!!document.querySelector('#view [data-act=regen]'),src:(document.querySelector('#view .msrc')||{}).innerText||'',calls:CHAT.length})")
        check('X03c 대화 화면: 본 화면 모양으로 돌아오고, 보고에 "고래 AI 에이전트가 한 일" 꼬리표·표·처리 결과 카드가 보인다. 다시 답하기(대화용)는 안 붙는다', h['hash'] == '#/home' and not h['cls'] and '고래 AI 에이전트가 한 일' in h['tag'] and h['tbl'] == 1 and h['card'] >= 1 and h['ph'] == '고래에게 물어보기' and not h['regen'] and h['src'] == '', h)
        await pg.screenshot(path='/tmp/ax_chat_pc.png')
        n0 = len(st['asks']); await tv.ask(pg, '[검수] 보통 질문', 1300)
        check('X06a 대화 화면에서 물으면 예전 그대로 대화 함수로 간다(에이전트로 가지 않음)', len(st['asks']) == n0 + 1 and not st['asks'][-1].get('mode') and len([x for x in st['ag'] if x['mode'] == 'plan']) == 1, {'asks': len(st['asks']) - n0})
        await pg.click('#view .msg.in .ax-tag'); await pg.wait_for_timeout(600)
        pr = await pg.evaluate("({hash:location.hash,goal:(document.querySelector('#axrun .ax-goal b')||{}).innerText||'',fin:!!document.querySelector('#axrun .ax-final'),steps:document.querySelectorAll('#axrun .ax-step').length,store:JSON.parse(localStorage.getItem('gw_agruns_'+ME)||'[]').length})")
        check('X03d "과정 보기"를 누르면 그 일의 과정(단계·보고)이 다시 열린다. 이 기기에 보관', pr['hash'].startswith('#/agent/r') and '안주류' in pr['goal'] and pr['fin'] and pr['steps'] == 2 and pr['store'] == 1, pr)
        await pg.click('#axrun [data-act=axnew]'); await pg.wait_for_timeout(500)
        rc = await pg.evaluate("({hash:location.hash,hero:!!document.querySelector('#view .ax-hero'),rec:[...document.querySelectorAll('#view .ax-recb b')].map(x=>x.innerText)})")
        check('X03e "새 일 맡기기" → 처음 화면으로, "최근 맡긴 일"에 방금 일이 보인다', rc['hash'] == '#/agent' and rc['hero'] and rc['rec'] == ['안주 분기별 분석'], rc)
        # ── X04 스스로 추가 ──
        st['ag'].clear(); script['plan'] = [{'plan': PLAN4, 'model': 'test'}]
        script['step'] = [lambda b: ('wait', 0.8, {'answer': '[검수] ' + b['q'][:12] + ' 결과', 'used': ['get_product_sales']}) if '주류' in b['q'] else (502, {'error': '[검수] 자료 서버 오류'}) if b['role'] == 'research' else ('wait', 0.3, {'answer': '[검수] ' + b['role'] + ' 결과', 'used': []}) for _ in range(8)]
        script['final'] = [{'answer': '[검수] 행사 3개를 추천해요.', 'model': 'test'}]
        await pg.click('#view .ax-sugb[data-k="3"]')
        await wait_run(pg, 15000)
        rs = sorted(x['_t'] for x in st['ag'] if x['mode'] == 'step' and x['role'] == 'research'); par = 2 if len(rs) == 2 and rs[1] - rs[0] < 0.3 else 1
        x4 = await pg.evaluate(STATE)
        dom = await pg.evaluate("({mates:[...document.querySelectorAll('#axrun .ax-mate')].map(x=>x.querySelector('b').innerText+(x.querySelector('.tagn')?':합류':'')),steps:document.querySelectorAll('#axrun .ax-step').length,cannot:document.querySelector('#axrun').innerText.includes('사람에게 넘기는 부분: 카톡 발송'),log:document.querySelector('#axrun .ax-log').innerText})")
        ag = st['ag']; helper = [x for x in ag if x['mode'] == 'step' and x['role'] == 'helper']; chk = [x for x in ag if x['mode'] == 'step' and x['role'] == 'check']
        check('X04a 일이 크면(4단계·hard) 검토 고래가 스스로 합류해 5단계가 되고, 기다릴 필요 없는 1·2단계는 동시에 시작한다', dom['steps'] == 5 and '검토 고래:합류' in dom['mates'] and par == 2 and len(chk) == 1 and len(chk[0]['files']) >= 3 and '검토 고래를 더 불렀어요' in dom['log'], {'mates': dom['mates'], 'par': par, 'chk': len(chk)})
        check('X04b 단계가 막히면 도우미 고래를 스스로 불러 이어받아 끝낸다(막힌 이유를 같이 넘김). 추천 단추로도 바로 맡겨진다', len(helper) == 1 and '자료 서버 오류' in helper[0]['q'] and '도우미 고래:합류' in dom['mates'] and x4['st'] == 'done' and all(s.startswith('done') for s in x4['steps']) and x4['steps'][1] == 'done:helper' and dom['cannot'] and '도우미 고래를 불렀어요' in dom['log'] and ag[0]['goal'].startswith('품목별 판매'), {'x4': x4, 'helper': len(helper)})
        await pg.screenshot(path='/tmp/ax_big_pc.png', full_page=True)
        # ── X05 멈춤·실패 ──
        st['ag'].clear(); script['plan'] = [{'plan': PLAN2, 'model': 'test'}]; script['step'] = [{'answer': OUT1, 'used': []}, ('wait', 5, {'answer': OUT2, 'used': []})]; script['final'] = []
        await pg.click('#axrun [data-act=axnew]'); await pg.wait_for_timeout(300); await pg.fill('#q', '[검수] 멈춤 시험'); await pg.keyboard.press('Enter')
        await pg.wait_for_function("AXX.run&&AXX.run.steps.length===2&&AXX.run.steps[0].st==='done'&&AXX.run.steps[1].st==='run'", timeout=6000)
        await pg.click('#axrun .ax-stop'); await pg.wait_for_timeout(700)
        x5 = await pg.evaluate(STATE); d5 = await pg.evaluate("({pill:document.querySelector('#axrun .ax-pill').innerText,h3:(document.querySelector('#axrun .ax-final h3')||{}).innerText||'',go:document.getElementById('goBtn').classList.contains('stop'),stopBtn:!!document.querySelector('#axrun .ax-stop')})")
        check('X05a 멈춤 단추: 바로 멈추고(보내기 단추도 돌아옴), 끝난 1단계 결과는 "여기까지 한 결과"로 남는다. 정리 호출은 가지 않는다', x5['st'] == 'stopped' and not x5['busy'] and x5['steps'] == ['done:research', 'stop:write'] and d5['pill'] == '멈췄어요' and '여기까지 한 결과' in d5['h3'] and not d5['go'] and not d5['stopBtn'] and 'final' not in [x['mode'] for x in st['ag']] and st['ag'][-1]['mode'] == 'done' and st['ag'][-1]['stats']['stopped'] is True, {'x5': x5, 'd5': d5})
        st['ag'].clear(); script['plan'] = [{'plan': None, 'raw': '모르겠어요'}]; script['step'] = [{'answer': '[검수] 바로 답이에요.', 'used': ['get_tasks']}]
        await pg.click('#axrun [data-act=axnew]'); await pg.wait_for_timeout(300); await pg.fill('#q', '[검수] 쉬운 일'); await pg.keyboard.press('Enter'); await wait_run(pg)
        x5b = await pg.evaluate(STATE)
        check('X05b 계획을 못 받으면 한 단계로 바로 처리한다(정리 호출 없이 그 답이 보고가 됨)', x5b['st'] == 'done' and x5b['steps'] == ['done:research'] and x5b['final'].startswith('[검수] 바로 답') and [x['mode'] for x in st['ag']] == ['plan', 'step', 'done'] and st['ag'][1]['q'] == '[검수] 쉬운 일', {'x': x5b, 'modes': [x['mode'] for x in st['ag']]})
        st['ag'].clear(); script['plan'] = [(429, {'error': '오늘 고래 AI 에이전트가 일할 수 있는 횟수 240번을 다 썼어요. 내일 다시 맡겨 주세요.', 'limit': True})]
        await pg.click('#axrun [data-act=axnew]'); await pg.wait_for_timeout(300); await pg.fill('#q', '[검수] 한도'); await pg.keyboard.press('Enter'); await wait_run(pg)
        x5c = await pg.evaluate("({st:AXX.run.st,alert:(document.querySelector('#axrun [role=alert]')||{}).innerText||'',busy:!!AXX.busy,n:CHAT.filter(m=>m.text==='[검수] 한도').length})")
        check('X05c 하루 한도를 넘으면 이유를 그대로 보여 주고 멈춘다(대화 기록에는 넣지 않음)', x5c['st'] == 'error' and '240번' in x5c['alert'] and not x5c['busy'] and x5c['n'] == 0 and [x['mode'] for x in st['ag']] == ['plan', 'done'], x5c)
        # ── X10 실제 처리(여러 건) ──
        PLAN_ACT = {'title': '기한 지난 일 챙기기', 'level': 'normal', 'steps': [{'n': 1, 'role': 'research', 'title': '기한 지난 일 조회', 'task': '기한 지난 할 일을 담당자별로 조회', 'after': []}, {'n': 2, 'role': 'act', 'title': '담당자에게 맡기기', 'task': '1단계 결과로 담당자마다 일을 맡기고 필요한 요청을 처리', 'after': [1]}], 'cannot': '카톡 보내기'}
        A1 = [{'kind': 'act', 'act': 'request', 'args': {'to': '[검수] 동료', 'title': '[검수] 기한 지난 일 확인', 'detail': '안내문이 늦었어요'}}]
        A2 = [{'kind': 'act', 'act': 'todo', 'args': {'title': '[검수] 발주 마감 챙기기'}}, {'kind': 'act', 'act': 'todo', 'args': {'title': '[검수] 안내문 마무리', 'owner': '[검수] 동료', 'due': '2026-12-20'}}, {'kind': 'act', 'act': 'memo', 'args': {'task_id': '1', 'memo': '[검수] 에이전트 메모'}},
              {'kind': 'act', 'act': 'soldout', 'args': {'mode': '걸기', 'product': '[검수] 기네스 440ml'}}, {'kind': 'act', 'act': 'soldout', 'args': {'product': '[검수] 모드 없음'}}, {'kind': 'act', 'act': 'pay', 'args': {'sub': '환불', 'name': '[검수] 수원점', 'bank': '국민', 'account': '1-2-3', 'amount': '50,000원', 'reason': '오입금'}}]
        st['ag'].clear(); st['rpcb'] = []; script['plan'] = [{'plan': PLAN_ACT, 'model': 'test', 'cap': 14}]; script['step'] = [{'answer': '[검수] 기한 지난 일은 2건이에요.', 'used': ['get_tasks'], 'actions': A1}, ('wait', 0.5, {'answer': '[검수] 담당자에게 처리 요청했어요.', 'used': ['get_people', 'do_action'], 'actions': A2})]; script['final'] = [{'answer': '[검수] 기한 지난 일 2건을 챙겼어요.\n- 바로 처리한 일 5건\n- 확인이 필요한 일 2건', 'model': 'test'}]
        await pg.click('#axrun [data-act=axnew]'); await pg.wait_for_timeout(300); await pg.fill('#q', '[검수] 기한 지난 일 담당자에게 챙기라고 맡겨 줘'); await pg.keyboard.press('Enter'); await wait_run(pg, 15000)
        w = wrote(st); B = st['rpcb']; bt = lambda fn: [x[1]['p'] for x in B if x[0] == fn]
        e = await pg.evaluate("""({st:AXX.run.st,did:AXX.run.did,cards:AXX.run.cards,cap:AXX.run.cap,mates:[...document.querySelectorAll('#axrun .ax-mate b')].map(x=>x.innerText),didH:(document.querySelector('#axrun .ax-did h3')||{}).innerText||'',needH:(document.querySelector('#axrun .ax-need h3')||{}).innerText||'',
          forms:[...document.querySelectorAll('#axrun .ax-need form[data-form=act]')].map(f=>f.querySelector('h3').innerText.trim()+'|'+((f.querySelector('.l-err')||{}).innerText||'')),amount:(document.querySelector('#axrun .ax-need input[name=amount]')||{}).value||'',
          step2:document.querySelectorAll('#axrun .ax-step .ax-st')[1].innerText,meta:document.querySelector('#axrun .ax-meta').innerText.replace(/\\s+/g,' '),cannot:document.querySelector('#axrun').innerText.includes('사람에게 넘기는 부분: 카톡 보내기'),ov:document.documentElement.scrollWidth>innerWidth,
          go:[...document.querySelectorAll('#axrun .ax-did .ax-act a.btn')].length,log:document.querySelector('#axrun .ax-log').innerText})""")
        sv = bt('gw_save_task'); rq = bt('gw_request_create')
        check('X10e 여러 건 실제 처리: 누르지 않아도 할 일 2건(내 것·동료 것)·일 맡기기·메모·품절 요청 5건이 서버로 갔고, 빈 칸 있는 요청과 환불 요청 2건은 보내지 않고 확인 카드로 남는다', w.count('gw_save_task') == 3 and w.count('gw_request_create') == 2 and e['st'] == 'done' and e['did'] == 5 and e['cards'] == 2 and '처리한 일 5건' in e['didH'] and '확인이 필요한 일 2건' in e['needH'] and len(e['forms']) == 2 and '실행 고래' in e['mates'] and '4건 처리' in e['step2'] and '확인 카드 2장' in e['step2'] and not e['ov'], {'w': w, 'e': {k: e[k] for k in ('st', 'did', 'cards', 'didH', 'needH', 'forms', 'step2', 'mates')}})
        todo_me = next((x for x in sv if x.get('title') == '[검수] 발주 마감 챙기기'), {}); memo_b = next((x for x in sv if x.get('id') == 1), {}); so = next((x for x in sv if str(x.get('title', '')).startswith('품절 걸기')), {}); todo_co = next((x for x in rq if x.get('title') == '[검수] 안내문 마무리'), {}); req = next((x for x in rq if x.get('title') == '[검수] 기한 지난 일 확인'), {})
        check('X10f 서버로 간 내용: 담당을 비우면 맡긴 사람 할 일로, 동료 이름이면 업무 요청으로(기한 포함), 메모는 그 할 일에 덧붙이고, 품절은 "품절 걸기 · 상품" 제목으로. 모두 맡긴 사람 이름', todo_me.get('owner') == tv.ME and todo_me.get('who') == tv.ME and todo_co.get('to') == '[검수] 동료' and todo_co.get('due') == '2026-12-20' and str(memo_b.get('memo', '')).endswith('[검수] 에이전트 메모') and so.get('title') == '품절 걸기 · [검수] 기네스 440ml' and '고래 AI 에이전트' in so.get('memo', '') and req.get('to') == '[검수] 동료' and '안내문이 늦었어요' in req.get('memo', ''), {'me': todo_me, 'co': todo_co, 'memo': memo_b.get('memo'), 'so': so.get('title'), 'req': req.get('to')})
        check('X10g 확인 카드 내용: 환불 요청은 금액이 숫자로 채워져 있고(50000), 빈 칸 있는 품절 요청은 어느 칸이 비었는지 알려 준다. 확인이 필요한 건수는 위쪽 단추로도 보인다', e['amount'] == '50000' and any('입출금 요청' in x for x in e['forms']) and any('품절' in x and '칸을 채워' in x for x in e['forms']) and '확인 2건' in e['meta'] and '처리 5건' in e['meta'] and e['cannot'], {'forms': e['forms'], 'amount': e['amount'], 'meta': e['meta']})
        check('X11a 서버가 알려 준 호출 상한(14)을 쓴다: "AI 호출 n/15"', e['cap'] == 14 and '/15' in e['meta'] and '바로 처리했어요: 할 일 넣기' in e['log'] and '확인 카드로 올렸어요: 입출금 요청' in e['log'], {'cap': e['cap'], 'meta': e['meta']})
        fin10 = next(x for x in st['ag'] if x['mode'] == 'final'); s2f = fin10['files'][1]['text']; dn10 = st['ag'][-1]
        check('X10h 최종 보고에는 실제 처리 결과가 그대로 넘어간다(바로 처리 4줄·확인 카드 2줄), 끝난 기록에도 건수가 남는다', s2f.count('(바로 처리함)') == 4 and s2f.count('(확인 카드)') == 2 and '[처리 결과]' in fin10['files'][0]['text'] and dn10['mode'] == 'done' and dn10['stats']['did'] == 5 and dn10['stats']['cards'] == 2, {'s2': s2f[-260:], 'done': dn10.get('stats')})
        await pg.screenshot(path='/tmp/ax_act_pc.png', full_page=True)
        # 바로 처리하다 서버가 거절하면 확인 카드로 돌린다. 계획을 못 받은 "해 줘" 일은 실행 고래 한 단계로
        async def fail500(route): await route.fulfill(status=500, content_type='application/json', body='{"message":"[검수] 서버 오류"}')
        await c.route('**/rest/v1/rpc/gw_block_save', fail500)
        st['ag'].clear(); script['plan'] = [{'plan': None, 'raw': 'x'}]; script['step'] = [{'answer': '[검수] 도움을 요청했어요.', 'used': ['do_action'], 'actions': [{'kind': 'act', 'act': 'help', 'args': {'title': '[검수] 포스 연결이 안 돼요'}}, {'kind': 'act', 'act': 'help', 'args': {'title': '[검수] 포스 연결이 안 돼요'}}, {'kind': 'act', 'act': '없는처리', 'args': {}}]}]
        await pg.click('#axrun [data-act=axnew]'); await pg.wait_for_timeout(300); await pg.fill('#q', '[검수] 포스 연결 도움 요청해 줘'); await pg.keyboard.press('Enter'); await wait_run(pg)
        g = await pg.evaluate("({st:AXX.run.st,did:AXX.run.did,cards:AXX.run.cards,role:AXX.run.steps[0].role,n:AXX.run.acts.length,err:(document.querySelector('#axrun .ax-need .l-err')||{}).innerText||'',val:(document.querySelector('#axrun .ax-need input[name=title]')||{}).value||'',mates:[...document.querySelectorAll('#axrun .ax-mate b')].map(x=>x.innerText)})")
        check('X10i 바로 처리하다 서버가 거절하면 처리한 것으로 치지 않고 이유와 함께 확인 카드로 돌린다. 같은 요청 두 번·모르는 처리는 걸러 낸다. "해 줘" 일은 실행 고래가 맡는다', g['st'] == 'done' and g['did'] == 0 and g['cards'] == 1 and g['n'] == 1 and '바로 처리하지 못했어요' in g['err'] and '서버 오류' in g['err'] and g['val'] == '[검수] 포스 연결이 안 돼요' and g['role'] == 'act' and '실행 고래' in g['mates'], g)
        await c.unroute('**/rest/v1/rpc/gw_block_save', fail500)
        # ── X12 말뜻 ──
        await tv.go(pg, '#/home'); await pg.evaluate("CHAT.length=0"); await tv.go(pg, '#/c/event'); await pg.click('#q'); await tv.ask(pg, '[검수] 12월 행사 취합 어디까지 됐어', 1300)
        st['ag'].clear(); script['plan'] = [{'plan': {'understood': '아까 말한 12월 행사 주문 모으기를 내일까지 마감하는 일로 이해했어요', 'title': '모으기 마감', 'level': 'easy', 'steps': [{'n': 1, 'role': 'act', 'title': '모으기 마감', 'task': '12월 행사 주문 모으기 마감', 'after': []}], 'cannot': ''}, 'model': 'test'}]; script['step'] = [('wait', 0.6, {'answer': '[검수] 마감을 요청했어요.', 'used': ['get_collects']})]
        await pg.click('#agBtn'); await pg.wait_for_timeout(500); await pg.fill('#q', '그거낼까지마감해'); await pg.keyboard.press('Enter')
        await pg.wait_for_function("AXX.run&&AXX.run.und", timeout=5000); und = await pg.evaluate("(document.querySelector('#axrun .ax-und')||{}).innerText||''"); await wait_run(pg)
        pl = next(x for x in st['ag'] if x['mode'] == 'plan'); sp = next(x for x in st['ag'] if x['mode'] == 'step')
        check('X12 말뜻: 띄어쓰기 없는 "그거낼까지마감해"를 보낼 때 최근 대화(행사 취합 질문과 답)와 보던 화면(행사·광선비)을 같이 넘기고, 이해한 뜻을 일 시작 때 먼저 보여 준다. 단계에도 같은 맥락이 간다', pl['goal'] == '그거낼까지마감해' and pl['ctx'] == '행사·광선비' and len(pl['history']) >= 2 and pl['history'][-2]['role'] == 'user' and '취합' in pl['history'][-2]['content'] and pl['history'][-1]['role'] == 'assistant' and '이해했어요' in und and sp['ctx'] == '행사·광선비' and len(sp['history']) >= 2, {'ctx': pl.get('ctx'), 'hist': [h['role'] + ':' + h['content'][:14] for h in pl.get('history', [])], 'und': und})
        # ── X13 능동: 알아서 챙기기 ──
        st['ag'].clear(); st['rpcb'] = []; script['plan'] = []; script['final'] = [{'answer': '[검수] 둘러봤어요. 챙길 일 1건을 할 일에 넣었어요.', 'model': 'test'}]
        script['step'] = [lambda b: ('wait', 0.3, {'answer': '[검수] ' + b['role'] + ' 결과', 'used': ['get_tasks'], 'actions': [{'kind': 'act', 'act': 'todo', 'args': {'title': '[검수] 담당 없는 일 정하기'}}] if b['role'] == 'act' else []}) for _ in range(6)]
        await pg.click('#axrun [data-act=axnew]'); await pg.wait_for_timeout(300); await pg.click('#view [data-act=axpatrol]'); await pg.wait_for_timeout(250)
        p0 = await pg.evaluate("({small:(document.querySelector('#axrun .ax-goal small')||{}).innerText||'',und:(document.querySelector('#axrun .ax-und')||{}).innerText||'',steps:document.querySelectorAll('#axrun .ax-step').length,par:AXX.run.steps.filter(s=>s.st==='run').length})")
        await wait_run(pg, 15000); modes = [x['mode'] for x in st['ag']]; stp = [x for x in st['ag'] if x['mode'] == 'step']
        p1 = await pg.evaluate("({st:AXX.run.st,did:AXX.run.did,patrol:AXX.run.patrol,calls:AXX.run.calls,day:localStorage.getItem('gw_agautoday_'+ME),title:AXX.run.title})")
        check('X13a 알아서 챙기기: 단추 한 번으로 계획 호출 없이 정해 둔 순서(할 일·주문 모으기와 발주·거래처와 점주 점검 → 처리 → 검토 5단계)로 돌고, 점검 3단계는 동시에 시작한다. 찾은 일은 바로 처리', 'plan' not in modes and modes.count('step') == 5 and modes[-2:] == ['final', 'done'] and p0['steps'] == 5 and p0['par'] == 3 and '스스로' in p0['small'] and '이해했어요' in p0['und'] and p1['st'] == 'done' and p1['did'] == 1 and p1['patrol'] and wrote(st).count('gw_save_task') == 1 and tv.ME in stp[0]['q'] and [x['role'] for x in stp][-2:] == ['act', 'check'] and st['ag'][-1]['stats']['did'] == 1, {'modes': modes, 'p0': p0, 'p1': p1, 'roles': [x['role'] for x in stp]})
        await pg.screenshot(path='/tmp/ax_patrol_pc.png', full_page=True)
        # 매일 자동 둘러보기: 스위치는 서버 예약(매일 08:50)으로 건다. 창을 닫아 둬도 서버가 돈다
        st['agr'] = []; st['jobs'] = []
        await pg.click('#axrun [data-act=axnew]'); await pg.wait_for_timeout(300); await pg.click('#view .ax-sw'); await pg.wait_for_timeout(800)
        js = [x for x in st['agr'] if x['mode'] == 'job_save']
        sw = await pg.evaluate("({on:document.querySelector('#view .ax-sw').getAttribute('aria-checked'),toast:document.getElementById('toast').innerText,txt:document.querySelector('#view .ax-auto').innerText})")
        check('X13b 매일 알아서 둘러보기 스위치: 켜면 서버 예약(매일 08:50, 둘러보기)으로 걸리고 켜짐으로 보인다. 창을 닫아 둬도 서버가 돈다고 안내', len(js) == 1 and js[0]['kind'] == 'patrol' and js[0]['hhmm'] == '08:50' and js[0]['cadence'] == '매일' and js[0]['active'] is True and js[0]['who'] == tv.ME and sw['on'] == 'true' and '08:50' in sw['toast'] and '창을 닫아' in sw['txt'], {'js': js, 'sw': sw})
        await pg.click('#view .ax-sw'); await pg.wait_for_timeout(700); js = [x for x in st['agr'] if x['mode'] == 'job_save']; off = await pg.evaluate("document.querySelector('#view .ax-sw').getAttribute('aria-checked')")
        check('X13c 다시 누르면 같은 예약을 끈다(새로 만들지 않음)', len(js) == 2 and js[1]['active'] is False and len(st['jobs']) == 1 and off == 'false', {'js': js[-1:], 'off': off})
        # ── X15 예약: 말로도, 칸으로도 ──
        st['ag'].clear(); st['agr'] = []
        await pg.fill('#q', '매일 아침 9시에 어제 업무 정리해 줘'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(900)
        js = [x for x in st['agr'] if x['mode'] == 'job_save']
        r15 = await pg.evaluate("({jobs:[...document.querySelectorAll('#view .ax-jobl li')].map(x=>x.innerText.replace(/\\s+/g,' ')),toast:document.getElementById('toast').innerText,busy:!!AXX.busy})")
        check('X15a "매일 아침 9시에 어제 업무 정리해 줘": 지금 하지 않고 서버 예약(매일 09:00, 할 일 "어제 업무 정리해 줘")으로 건다. 예약 목록에 보인다', len(js) == 1 and js[0]['goal'] == '어제 업무 정리해 줘' and js[0]['cadence'] == '매일' and js[0]['hhmm'] == '09:00' and not [x for x in st['ag'] if x['mode'] == 'plan'] and any('어제 업무 정리해 줘' in j and '매일 09:00' in j for j in r15['jobs']) and '예약했어요' in r15['toast'] and not r15['busy'], {'js': js, 'r': r15})
        dv0 = await pg.evaluate("getComputedStyle(document.querySelector('#axjobs select[name=day]')).display")
        await pg.fill('#axjobs input[name=goal]', '[검수] 주간 매출 정리'); await pg.select_option('#axjobs select[name=cadence]', '매주')
        dv1 = await pg.evaluate("getComputedStyle(document.querySelector('#axjobs select[name=day]')).display")
        await pg.select_option('#axjobs select[name=day]', '5'); await pg.fill('#axjobs input[name=hhmm]', '18:30'); await pg.click('#axjobs .ax-jobr .btn'); await pg.wait_for_timeout(800)
        js2 = [x for x in st['agr'] if x['mode'] == 'job_save'][-1]
        await pg.fill('#q', '평일 오후 3시 반에 기한 지난 일 챙겨 줘'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(800)
        js3 = [x for x in st['agr'] if x['mode'] == 'job_save'][-1]
        n_li = await pg.evaluate("document.querySelectorAll('#view .ax-jobl li').length")
        await pg.click('#axjobs [data-act=axjoboff]'); await pg.wait_for_timeout(800); js4 = [x for x in st['agr'] if x['mode'] == 'job_save'][-1]
        n_li2 = await pg.evaluate("document.querySelectorAll('#view .ax-jobl li').length")
        check('X15b 예약 칸: 매주를 고를 때만 요일이 보이고(매주 금 18:30), "평일 오후 3시 반에 ~"은 평일 15:30으로 알아듣는다. 예약 지우기는 끄기로 보낸다', dv0 == 'none' and dv1 != 'none' and js2['cadence'] == '매주' and js2['day'] == 5 and js2['hhmm'] == '18:30' and js2['goal'] == '[검수] 주간 매출 정리' and js3['cadence'] == '평일' and js3['hhmm'] == '15:30' and js3['goal'] == '기한 지난 일 챙겨 줘' and n_li == 3 and js4['active'] is False and js4['id'] == 2 and n_li2 == 2, {'dv': [dv0, dv1], 'js2': js2, 'js3': js3, 'js4': js4, 'li': [n_li, n_li2]})
        # ── X16 창을 닫아도: 진행 남기기 → 서버가 넘겨받기 → 결과 받아 오기 ──
        st['ag'].clear(); st['agr'] = []; st['rpcb'] = []; st['takeover'] = False; st['runs'] = []
        script['plan'] = [{'plan': PLAN2, 'model': 'test'}]; script['step'] = [('wait', 0.5, {'answer': OUT1, 'used': []}), ('wait', 2.2, {'answer': OUT2, 'used': [], 'actions': [{'kind': 'act', 'act': 'note', 'args': {'topic': '[검수] 두 번 하면 안 됨', 'steps': 'x'}}]})]; script['final'] = []
        await pg.fill('#q', '[검수] 창 닫기 시험'); await pg.keyboard.press('Enter')
        await pg.wait_for_function("AXX.run&&AXX.run.steps.length===2&&AXX.run.steps[1].st==='run'", timeout=6000)
        await pg.evaluate("window.dispatchEvent(new Event('pagehide'))"); await pg.wait_for_timeout(300)
        reg = [x for x in st['agr'] if x['mode'] == 'reg']; beats = [x for x in st['agr'] if x['mode'] == 'save']; leave = [x for x in beats if x.get('status') == 'leave']
        st['takeover'] = True
        SRUN = {'id': 900, 'goal': '[검수] 창 닫기 시험', 'status': 'server', 'owner': 'server', 'seen': False, 'created_at': '2026-12-14T04:00:00Z', 'updated_at': '2026-12-14T04:01:00Z',
                'state': {'title': '안주 분기별 분석', 'steps': [{'n': 1, 'role': 'research', 'title': '안주 판매 조회', 'task': 't', 'after': [], 'st': 'done', 'out': OUT1}, {'n': 2, 'role': 'write', 'title': '추천 안주 정리', 'task': 't', 'after': [1], 'st': 'wait', 'out': ''}], 'team': [{'id': 'lead', 'role': 'lead', 'st': 'work'}, {'id': 'research', 'role': 'research', 'st': 'done'}, {'id': 'write', 'role': 'write', 'st': 'wait'}], 'log': [{'t': '13:00:00', 'who': 'lead', 'text': '창이 닫혀서 서버가 이어서 맡았어요.'}], 'acts': []}}
        st['runs'] = [SRUN]
        await pg.wait_for_function("!AXX.busy", timeout=8000); await pg.wait_for_timeout(900)
        h1 = await pg.evaluate("({hash:location.hash,pill:(document.querySelector('#axrun .ax-pill')||{}).innerText||'',stop:!!document.querySelector('#axrun .ax-stop'),log:(document.querySelector('#axrun .ax-log')||{}).textContent||'',chat:CHAT.filter(m=>m.agent&&String(m.agent).startsWith('r')&&m.text==='[검수] 창 닫기 시험').length})")
        w16 = wrote(st)
        check('X16a 일을 맡기면 서버에 등록하고 단계마다 진행을 남긴다. 창을 닫으면(pagehide) 바로 서버로 넘긴다. 서버가 넘겨받은 뒤 화면이 살아나면 처리 직전에 알아채고 손을 뗀다(같은 처리를 두 번 하지 않음, 끝난 기록·대화도 안 남김) → 서버 진행 화면으로', len(reg) == 1 and reg[0]['goal'] == '[검수] 창 닫기 시험' and len(reg[0]['plan']['steps']) == 2 and any(b.get('state', {}).get('steps', [{}])[0].get('st') == 'done' for b in beats) and len(leave) == 1 and leave[0]['rid'] == 900 and 'gw_gorae_note_save' not in w16 and not [x for x in st['ag'] if x['mode'] == 'done'] and h1['chat'] == 0 and h1['hash'] == '#/agent/srv900' and h1['pill'] == '서버에서 일하는 중' and not h1['stop'] and '서버가 이어서' in h1['log'], {'reg': len(reg), 'beats': len(beats), 'leave': len(leave), 'w': w16, 'h1': h1})
        SRUN2 = {**SRUN, 'status': 'done', 'state': {**SRUN['state'], 'final': '[검수] 서버가 끝냈어요.\n- 할 일 1건 넣음', 't1': 1797220000000, 'acts': [{'act': 'todo', 'args': {'title': '[검수] 서버 할 일'}, 'done': True, 'auto': True, 'msg': '내 할 일에 넣었어요 · [검수] 서버 할 일', 'res': {'id': 905, 'req': False}}, {'act': 'notice', 'args': {'title': '[검수] 서버 공지', 'body': '본문'}, 'done': False, 'why': '사람 확인이 필요한 일이에요'}]}}
        st['runs'] = [SRUN2]; await pg.evaluate("axSyncRuns()"); await pg.wait_for_timeout(900)
        h2 = await pg.evaluate("({chat:CHAT.filter(m=>m.agent==='srv900').map(m=>m.role+':'+((m.acts||[]).length)),toast:document.getElementById('toast').innerText,fin:(document.querySelector('#axrun .ax-final .ax-md')||{}).innerText||'',did:(document.querySelector('#axrun .ax-did h3')||{}).innerText||'',need:(document.querySelector('#axrun .ax-need input[name=title]')||{}).value||''})")
        seen = [x for x in st['agr'] if x['mode'] == 'seen']
        await tv.go(pg, '#/agent'); rec = await pg.evaluate("[...document.querySelectorAll('#view .ax-recb')].map(x=>x.innerText.replace(/\\s+/g,' '))[0]||''")
        check('X16b 서버가 끝낸 결과를 받아 온다: 대화에 맡긴 말과 보고(처리한 일 1건·확인 카드 1장)가 들어오고, 받아 갔다고 서버에 알린다. 그 일 화면에 최종 보고·처리한 일·확인할 공지 카드, 최근 맡긴 일에 "자리 비운 동안"', h2['chat'] == ['user:0', 'gorae:2'] and len(seen) == 1 and seen[0]['rid'] == 900 and '자리 비운 동안' in h2['toast'] and '서버가 끝냈어요' in h2['fin'] and '처리한 일 1건' in h2['did'] and h2['need'] == '[검수] 서버 공지' and '자리 비운 동안' in rec and '처리 1건' in rec, {'h2': h2, 'seen': len(seen), 'rec': rec})
        st['takeover'] = False; st['runs'] = []
        # ── X14 쓰는 법 안내 ──
        st['ag'].clear(); st['rpcb'] = []; script['plan'] = [{'plan': {'understood': '공지 올리는 방법을 알고 싶은 것으로 이해했어요', 'title': '공지 올리는 법', 'level': 'easy', 'steps': [{'n': 1, 'role': 'guide', 'title': '공지 올리는 법', 'task': '사용 안내에서 공지 올리는 법을 찾아 순서대로 안내하고 화면 열어 두기', 'after': []}], 'cannot': ''}, 'model': 'test'}]
        script['step'] = [('wait', 0.5, {'answer': '공지는 왼쪽 메뉴 업무 묶음의 공지에서 올려요.\n1. 왼쪽 메뉴에서 공지를 눌러요\n2. 제목과 내용을 적고 올려요\n고래에게 "공지 올려 줘"라고 해도 돼요.', 'used': ['how_to', 'do_action'], 'actions': [{'kind': 'act', 'act': 'open', 'args': {'screen': 'n:c/notice', 'why': '공지 올리기'}}]})]
        await tv.go(pg, '#/agent'); await pg.evaluate("AXX.run=null"); await tv.go(pg, '#/home'); await tv.go(pg, '#/agent')
        chips = await pg.evaluate("[...document.querySelectorAll('#view .ax-howb')].map(x=>x.innerText)")
        await pg.click('#view .ax-howb[data-k="1"]'); await pg.wait_for_timeout(300)
        g0 = await pg.evaluate("[...document.querySelectorAll('#axrun .ax-mate b')].map(x=>x.innerText)")
        await wait_run(pg)
        gd = await pg.evaluate("({st:AXX.run.st,mates:[...document.querySelectorAll('#axrun .ax-mate b')].map(x=>x.innerText),ol:document.querySelectorAll('#axrun .ax-final .ax-md ol li').length,row:(document.querySelector('#axrun .ax-did .ax-act')||{}).innerText||'',go:(document.querySelector('#axrun .ax-did .ax-act a.btn')||{getAttribute(){}}).getAttribute('href'),src:document.querySelector('#axrun .ax-step .ax-st').innerText,need:!!document.querySelector('#axrun .ax-need')})")
        check('X14 쓰는 법 안내: 처음 쓰는 사람용 물음 칩 4개가 있고, 누르면 안내 고래가 사용 안내를 찾아 번호 순서로 알려 주며 그 화면을 "보기"로 열 수 있게 해 둔다. 서버에 쓰는 일은 없다', len(chips) == 4 and '공지는 어떻게 올려요?' in chips and st['ag'][0]['goal'] == '공지는 어떻게 올려요?' and '안내 고래' in gd['mates'] and gd['st'] == 'done' and gd['ol'] == 2 and '화면 열어 두기' in gd['row'] and '공지' in gd['row'] and gd['go'] == '#/c/notice' and '사용 안내' in gd['src'] and not gd['need'] and wrote(st) == [], {'chips': chips, 'gd': gd, 'w': wrote(st)})
        await pg.click('#axrun .ax-did .ax-act a.btn'); await pg.wait_for_timeout(600); gh = await pg.evaluate("location.hash")
        check('X14b "보기"를 누르면 안내한 화면(공지 업무)이 바로 열린다', gh == '#/c/notice', gh)
        await tv.go(pg, '#/agent')
        # ── X06 예전 관리 화면 ──
        await pg.click('#view .ax-tabs a[href="#/agent/manage"]'); await pg.wait_for_timeout(900)
        m = await pg.evaluate("({hash:location.hash,h2:(document.querySelector('#view h2')||{}).innerText||'',tiles:document.querySelectorAll('#view .stat3 > *').length,tools:document.querySelectorAll('#view .agrid .arow').length,want:Object.keys(KIND).length+Object.keys(ACTX).length,conn:!!document.querySelector('#view #agc'),form:!!document.querySelector('#view form[data-form=agentnew]'),tab:(document.querySelector('#view .ax-tabs a[aria-current]')||{}).innerText||'',side:document.querySelector('#side a.nav.agent').getAttribute('aria-current')})")
        check('X06b 예전 에이전트 화면(카드·맡길 수 있는 일·연결·기록)은 "카드·연결·기록" 탭에 그대로 있다', m['hash'] == '#/agent/manage' and m['h2'] == '고래 AI 에이전트' and m['tiles'] == 3 and m['tools'] == m['want'] and m['conn'] and m['form'] and m['tab'].startswith('카드·연결·기록') and m['side'] == 'page', m)
        script['status'] = [{'v': 't', 'ais': [{'id': 'claude', 'name': 'Claude', 'model': 'claude-sonnet-5-5', 'ready': False, 'why': '방금 실패해서 10분 쉬는 중(잔액·한도 확인)', 'paid': True}, {'id': 'openai', 'name': 'OpenAI', 'model': 'gpt-4o-mini', 'ready': False, 'why': '열쇠 없음', 'paid': True}, {'id': 'custom', 'name': '다른 AI', 'model': '', 'ready': False, 'why': '열쇠 없음', 'paid': True}, {'id': 'gemini', 'name': 'Gemini', 'model': 'gemini-2.5-flash', 'ready': True, 'why': '', 'paid': False}], 'first': 'gemini', 'smart': None, 'day': {'max': 240, 'used': 12}, 'run': 10}]
        n_st = len([x for x in st['ag'] if x['mode'] == 'status']); await pg.click('#view .ax-ai summary'); await pg.wait_for_timeout(900)
        ai = await pg.evaluate("({rows:[...document.querySelectorAll('#view .ax-ail li')].map(x=>x.innerText.replace(/\\s+/g,' ').trim()),txt:document.querySelector('#view .ax-ai').innerText,open:document.querySelector('#view .ax-ai').open,ov:document.documentElement.scrollWidth>innerWidth})")
        check('X11b AI 연결 상태: 펼칠 때만 서버에 물어 4가지 AI의 연결 여부·모델을 보여 주고, 유료 모델을 붙이는 열쇠 이름을 안내한다(열쇠 값은 없음)', n_st == 0 and len([x for x in st['ag'] if x['mode'] == 'status']) == 1 and len(ai['rows']) == 4 and '연결됨' in ai['rows'][3] and '무료' in ai['rows'][3] and '열쇠 없음' in ai['rows'][1] and 'Gemini gemini-2.5-flash' in ai['txt'] and '12/240번' in ai['txt'] and 'AI_CLAUDE' in ai['txt'] and 'AI_CUSTOM_BASE' in ai['txt'] and 'AI_AGENT_SMART' in ai['txt'] and ai['open'] and not ai['ov'], ai)
        await pg.screenshot(path='/tmp/ax_manage_pc.png')
        check('X09 PC 화면 오류 없음', not errs, errs[:3]); await c.close()
        # ── X07 휴대폰 ──
        for W in (360, 412):
            c, pg, errs, st = await tm.mpage(b, '#/home', W=W, H=800)
            t = await pg.evaluate("(()=>{const b=document.getElementById('agTop').getBoundingClientRect(),g=document.getElementById('agBtn').getBoundingClientRect();return{w:b.width,h:b.height,vis:b.width>0&&b.right<=innerWidth,pc:g.width}})()")
            await pg.tap('#agTop'); await pg.wait_for_timeout(600)
            small = "[...document.querySelectorAll('#view a[href],#view button,#view summary')].filter(e=>{const r=e.getBoundingClientRect();return r.width>0&&(r.height<44||r.width<44)}).map(e=>(e.className||e.tagName)+':'+Math.round(e.getBoundingClientRect().width)+'x'+Math.round(e.getBoundingClientRect().height))"
            i = await pg.evaluate("({th:Math.round(document.getElementById('title').getBoundingClientRect().height),hash:location.hash,ov:document.documentElement.scrollWidth>innerWidth,whales:document.querySelectorAll('#view .ax-crew img.whale').length,crewW:Math.round(document.querySelector('#view .ax-crew').scrollWidth),vw:innerWidth,small:" + small + ",pressed:document.getElementById('agTop').getAttribute('aria-pressed')})")
            check(f'X07a {W} 머리줄 번개 단추(44px 이상)로 들어간다. 옆으로 넘치지 않고 누르는 곳은 모두 44px 이상', t['vis'] and t['w'] >= 44 and t['h'] >= 44 and t['pc'] == 0 and i['hash'] == '#/agent' and not i['ov'] and i['whales'] == 5 and i['crewW'] <= i['vw'] and not i['small'] and i['pressed'] == 'true' and i['th'] <= 26, {'t': t, 'i': i})
            if W == 412: await pg.screenshot(path='/tmp/ax_idle_m.png')
            script = {'plan': [{'plan': PLAN4, 'model': 'test'}], 'step': [('wait', 0.6, {'answer': OUT1, 'used': ['get_product_sales']}) for _ in range(6)], 'final': [{'answer': FINAL, 'model': 'gemini-2.5-flash'}]}
            await c.route('**/functions/v1/gw-gorae2', agent_route(st, script))
            await pg.tap('#q'); await pg.fill('#q', '[검수] 휴대폰에서 맡기기'); await pg.tap('#goBtn')
            await pg.wait_for_function("AXX.run&&AXX.run.steps.some(s=>s.st==='run')", timeout=5000); await pg.wait_for_timeout(200)
            r1 = await pg.evaluate("({ov:document.documentElement.scrollWidth>innerWidth,small:" + small + ",stop:(()=>{const r=document.querySelector('#axrun .ax-stop').getBoundingClientRect();return [Math.round(r.width),Math.round(r.height)]})()})")
            if W == 412: await pg.screenshot(path='/tmp/ax_run_m.png', full_page=True)
            await wait_run(pg, 15000)
            r2 = await pg.evaluate("({st:AXX.run.st,ov:document.documentElement.scrollWidth>innerWidth,small:" + small + ",tblScroll:(()=>{const w=document.querySelector('#axrun .ax-final .ax-tblw');return w?w.scrollWidth>=w.clientWidth:null})()})")
            check(f'X07b {W} 일하는 중·끝난 뒤 화면도 옆 넘침 없음, 멈춤 등 누르는 곳 44px 이상(표는 그 칸 안에서만 밀림)', not r1['ov'] and not r1['small'] and r1['stop'][1] >= 44 and r2['st'] == 'done' and not r2['ov'] and not r2['small'], {'r1': r1, 'r2': r2})
            if W == 412: await pg.screenshot(path='/tmp/ax_done_m.png', full_page=True)
            await pg.tap('#agTop'); await pg.wait_for_timeout(500)
            bk = await pg.evaluate("({hash:location.hash,pressed:document.getElementById('agTop').getAttribute('aria-pressed'),tag:!!document.querySelector('#view .msg.in .ax-tag'),ov:document.documentElement.scrollWidth>innerWidth})")
            check(f'X07c {W} 번개 단추를 다시 누르면 대화로 돌아가고, 방금 보고가 대화에 남아 있다', bk['hash'] == '#/home' and bk['pressed'] == 'false' and bk['tag'] and not bk['ov'], bk)
            check(f'X09 {W} 화면 오류 없음', not errs, errs[:3]); await c.close()
        await b.close()
    print(f'\nTOTAL {sum(R)} / {len(R)}')
asyncio.run(main())
