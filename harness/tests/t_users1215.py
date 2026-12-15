"""2026-12-15 사용자 계정 관리 · 보관함 · 관리 현황 · 첫 로그인 링크 · 내 비밀번호 (가짜 서버, 운영 서버에 아무것도 보내지 않음)
사용: python3 harness/tests/t_users1215.py http://127.0.0.1:8790/
"""
import asyncio, json, os, sys
SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 't_hold1212.py'), encoding='utf-8').read()
exec(SRC.split('\nasync def main')[0])
from playwright.async_api import async_playwright
USERS = [{'email': 'qa-admin@goraeware.kr', 'id': 'qa-admin', 'member': '[검수] 점검', 'title': '이사', 'role': 'admin', 'active': True, 'has_password': True, 'last_sign_in_at': '2026-12-15T00:00:00Z'},
         {'email': 'kim@goraeware.kr', 'id': 'kim', 'member': '[검수] 다른사람', 'title': '사원', 'role': 'staff', 'active': True, 'has_password': False, 'last_sign_in_at': None, 'invited_by': '[검수] 점검', 'invited_at': '2026-12-15T00:00:00Z'}]
ARCH = [{'kind': 'task', 'id': 1, 'title': '[검수] 내 할 일', 'who': '[검수] 점검', 'owner': '', 'at': '2026-12-15T00:00:00Z', 'by': '[검수] 점검', 'wrong': False, 'prev': '완료'},
        {'kind': 'doc', 'id': 2, 'title': '[검수] 남의 자료', 'who': '[검수] 다른사람', 'owner': '', 'at': '2026-12-15T00:00:00Z', 'by': '[검수] 다른사람', 'wrong': False, 'prev': ''},
        {'kind': 'notice', 'id': 3, 'title': '[검수] 틀린 공지', 'who': '[검수] 다른사람', 'owner': '', 'at': '2026-12-15T00:00:00Z', 'by': '[검수] 다른사람', 'wrong': True, 'prev': ''}]
DEV = {'ai': [{'model': 'gemini-2.5-flash', 'ok': True, 'n': 44, 'last': '2026-12-15T00:00:00Z'}, {'model': 'claude-sonnet-5-5', 'ok': False, 'n': 15, 'last': '2026-12-14T12:00:00Z'}], 'ai_setting': 'claude-sonnet-5-5',
       'errors': [], 'jobs': [{'name': 'gw_archive_tick', 'schedule': '20 18 * * *', 'active': True, 'status': None, 'at': None, 'msg': ''}, {'name': 'gw_fx_refresh', 'schedule': '*/10', 'active': True, 'status': 'succeeded', 'at': '2026-12-15T00:00:00Z', 'msg': '1 row'}],
       'agents': [{'name': 'Duet', 'active': True, 'level': 'work', 'last_seen_at': '2026-12-15T00:00:00Z', 'calls': 457}], 'know': {'total': 49, 'ready': 46}, 'users': {'active': 2, 'off': 0}}

AUDIT = {'total': 5, 'people': [{'who': '[검수] 점검', 'n': 3}, {'who': '[검수] 다른사람', 'n': 1}], 'tables': [{'tbl': 'gw_tasks', 'n': 4}, {'tbl': 'gw_items', 'n': 1}], 'rows': [
    {'id': 5, 'at': '2026-12-15T02:00:00Z', 'who': '[검수] 점검', 'via': '사람', 'said': '남의이름', 'fn': 'gw_save_task', 'tbl': 'gw_tasks', 'op': 'U', 'row_id': '7', 'title': '[검수] 발주 확인', 'n': 1, 'data': {'owner': ['손인석', '박도형'], 'due': [None, '2026-12-31']}},
    {'id': 4, 'at': '2026-12-15T01:59:00Z', 'who': '', 'via': 'AI·서버', 'said': 'Duet', 'fn': None, 'tbl': 'gw_tasks', 'op': 'U', 'row_id': '7', 'title': '[검수] 발주 확인', 'n': 1, 'data': {'status': ['할 일', '완료']}},
    {'id': 3, 'at': '2026-12-15T01:58:00Z', 'who': '[검수] 다른사람', 'via': '사람', 'said': None, 'fn': 'gw_item_state', 'tbl': 'gw_tasks', 'op': 'D', 'row_id': '6', 'title': '[검수] 지운 일', 'n': 1, 'data': {'owner': '손인석', 'status': '숨김'}},
    {'id': 2, 'at': '2026-12-15T01:57:00Z', 'who': '[검수] 점검', 'via': '사람', 'said': None, 'fn': 'gw_supplier_assign', 'tbl': 'gw_items', 'op': 'U', 'row_id': None, 'title': '30줄을 고침', 'n': 30, 'data': None},
    {'id': 1, 'at': '2026-12-15T01:56:00Z', 'who': '(이름 숨김)', 'via': '사람', 'said': None, 'fn': 'gw_feedback_add', 'tbl': 'gw_feedback', 'op': 'I', 'row_id': '9', 'title': '[검수] 숨긴 의견', 'n': 1, 'data': {'body': '[검수] 숨긴 의견', 'anon': True}}]}

def make(st):
    base = mock(st)
    async def h(route):
        u = route.request.url; m = route.request.method
        try: body = json.loads(route.request.post_data or '{}')
        except Exception: body = {}
        def j(x, s=200): return route.fulfill(status=s, content_type='application/json', body=json.dumps(x, ensure_ascii=False))
        adm = st.get('role', 'admin') == 'admin'
        if '/rest/v1/rpc/' in u:
            fn = u.split('/rest/v1/rpc/')[1].split('?')[0]; st['rpc'].append((fn, body))
            if fn == 'gw_whoami': return await j({'email': 'qa@goraeware.kr', 'member': '[검수] 점검', 'role': st.get('role', 'admin'), 'active': st.get('active', True)})
            if fn == 'gw_users_list': return await j(USERS)
            if fn == 'gw_online': return await (j([{'member': '[검수] 다른사람', 'at': '2026-12-15T00:00:00Z'}]) if adm else j({'message': '관리자만'}, 400))
            if fn == 'gw_user_activity': return await j([{'at': '2026-12-15T00:00:00Z', 'kind': '기록', 'what': '할 일 끝냄', 'detail': '[검수] 끝낸 일'}])
            if fn == 'gw_archived': return await j(ARCH)
            if fn == 'gw_item_state': return await j({'ok': True})
            if fn == 'gw_dev_status': return await j(DEV)
            if fn == 'gw_audit_list': return await j(AUDIT)
            if fn in ('gw_login_mark', 'gw_user_set'): return await j({'ok': True})
        if '/functions/v1/gw-users' in u and m == 'POST':
            st['fn'].append(body)
            if body.get('mode') == 'invite':
                return await j({'ok': True, 'email': body['id'] + '@goraeware.kr', 'name': body['name'], 'kind': 'invite', 'token': 'tok' + body['id'] + '0123456789'})
            if body.get('mode') == 'link': return await j({'ok': True, 'email': body['email'], 'kind': 'recovery', 'token': 'rtok0123456789'})
            return await j({'ok': True})
        if '/auth/v1/verify' in u:
            st['auth'].append(('verify', body))
            return await (j({'access_token': 'newtok', 'refresh_token': 'newr', 'expires_in': 3600, 'user': {'email': 'son@goraeware.kr'}}) if st.get('verify_ok', True) else j({'msg': 'Token has expired or is invalid'}, 403))
        if '/auth/v1/user' in u and m == 'PUT': st['auth'].append(('setpw', body, route.request.headers.get('authorization'))); return await j({'id': 'x'})
        if '/auth/v1/token' in u:
            st['auth'].append(('token', body)); ok = body.get('password') == 'right-now-pass' or 'refresh_token' in body
            return await (j({'access_token': 't2', 'refresh_token': 'r2', 'expires_in': 3600, 'user': {'email': 'qa@goraeware.kr'}}) if ok else j({'error_description': 'Invalid login credentials'}, 400))
        if '/auth/v1/logout' in u: st['auth'].append(('logout', u.split('?')[1] if '?' in u else '')); return await route.fulfill(status=204, body='')
        return await base(route)
    return h

async def page(b, st, w=1280, sess=True, hash_='#/home'):
    st.setdefault('rpc', []); st.setdefault('fn', []); st.setdefault('auth', []); st.setdefault('slug', 'gw-qa-u'); st.setdefault('orders', [])
    c = await b.new_context(viewport={'width': w, 'height': 900 if w > 500 else 844})
    if sess: await c.add_init_script("if(!sessionStorage.getItem('qa_once')){sessionStorage.setItem('qa_once','1');"+SESS+"}")  # 새로 고침(멈춘 계정 내보내기) 뒤에 시험이 표를 다시 넣지 않게
    await c.add_init_script("localStorage.setItem('gw_me','\"[검수] 점검\"');localStorage.setItem('me','\"[검수] 점검\"')")
    await c.grant_permissions(['clipboard-read', 'clipboard-write'], origin=ROOT.rstrip('/'))
    await c.route('**/*supabase.co/**', make(st)); await c.route('**/cdn.jsdelivr.net/**', lambda r: r.abort())
    pg = await c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    await pg.goto(ROOT + FILE + hash_); await pg.wait_for_timeout(3200)
    return c, pg, errs
TXT = "document.querySelector('#view').innerText"
MENU = "[...document.querySelectorAll('#dlg button')].map(b=>b.innerText.trim())"

async def main2():
    allerr = []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        # ── 관리자 ──
        st = {'role': 'admin'}; c, pg, errs = await page(b, st)
        await pg.click('[data-act=mem]'); await pg.wait_for_timeout(300); menu = await pg.evaluate(MENU)
        check('A01 관리자 메뉴: 이름 바꾸기 · 내 비밀번호 바꾸기 · 보관함 · 사용자 계정 관리 · 관리 현황', all(x in menu for x in ['이름 바꾸기', '내 비밀번호 바꾸기', '보관함', '사용자 계정 관리', '관리 현황']), menu)
        beats = [x[1].get('p_kind') for x in st['rpc'] if x[0] == 'gw_login_mark']
        check('A02 시작하면 접속 신호(seen)를 보내고, 관리자만 접속자(gw_online)를 서버에서 읽는다', 'seen' in beats and any(x[0] == 'gw_online' for x in st['rpc']), beats)
        await pg.click('#mm6'); await pg.wait_for_timeout(800); t = await pg.evaluate(TXT)
        check('A03 사용자 계정 관리: 목록 2명, 관리자 표시, 비밀번호 아직, 접속 중', '사용자 계정 관리' in t and '관리자' in t and '비밀번호 아직 안 정함' in t and '● 접속 중' in t and '아이디 kim' in t and '사용 중인 계정' in t, t[:600])
        offbtn = await pg.evaluate("[...document.querySelectorAll('[data-act=uoff]')].map(b=>b.dataset.e)")
        check('A04 관리자 자기 계정에는 "사용 멈추기"가 없고, 직원에게만 있다', offbtn == ['kim@goraeware.kr'], offbtn)
        await pg.fill('#ua_n', '손인석'); await pg.fill('#ua_t', '대표'); await pg.fill('#ua_i', '한글아이디'); await pg.click('[data-act=uadd]'); await pg.wait_for_timeout(300)
        e1 = await pg.inner_text('#ua_e'); n1 = len(st['fn'])
        await pg.fill('#ua_i', 'Son'); await pg.click('[data-act=uadd]'); await pg.wait_for_timeout(1200); t = await pg.evaluate(TXT)
        inv = st['fn'][-1] if st['fn'] else {}
        link = await pg.evaluate("(document.querySelector('.ulinks input')||{}).value||''")
        check('A05 한 명 등록: 잘못된 아이디는 화면에서 막고(요청 없음), 맞으면 이름·직책·아이디(소문자)를 보내고 처음 들어오는 링크를 보여 준다', '영문 소문자' in e1 and n1 == 0 and inv == {'mode': 'invite', 'id': 'son', 'name': '손인석', 'title': '대표'} and link.endswith('#/join/invite/tokson0123456789') and link.startswith(ROOT.rstrip('/')) and '카톡으로 각자에게' in t, [e1, n1, inv, link])
        check('A06 등록 요청·화면 어디에도 비밀번호를 받거나 보여 주지 않는다', 'password' not in json.dumps(st['fn']) and '비밀번호:' not in t, st['fn'])
        await pg.click('[data-act=ucopy]'); await pg.wait_for_timeout(300); clip = await pg.evaluate('navigator.clipboard.readText()')
        check('A07 "안내문과 함께 복사"하면 이름·아이디·링크가 든 안내문이 복사된다', '손인석님' in clip and '아이디는 son' in clip and link in clip, clip)
        await pg.click('[data-act=ubtog]'); await pg.wait_for_timeout(400)
        await pg.fill('#ub_t', '최인식 / 의장 / choi\n김민수 / 과장 / minsu\n잘못 / 직원 / 한글\nkim중복 / 사원 / kim\n이름만')
        await pg.evaluate("draw(true)"); await pg.wait_for_timeout(300)  # 실제 서버에서는 자료가 바뀔 때마다 화면이 다시 그려진다
        kept = await pg.evaluate("(()=>{const t=document.getElementById('ub_t');return t?t.value.split('\\n').length:0})()")
        check('A07b "여러 명 한 번에 등록"을 눌러 펼치면, 화면이 다시 그려져도 펼친 채로 있고 붙여 넣은 글도 남는다', kept == 5, kept)
        await pg.click('[data-act=ubchk]'); await pg.wait_for_timeout(300)
        tab = await pg.evaluate("[...document.querySelectorAll('.utab tbody tr')].map(r=>r.innerText.replace(/\\s+/g,' '))")
        btn = await pg.evaluate("(document.querySelector('[data-act=ubgo]')||{}).innerText")
        check('A08 여러 명 붙여 넣기: 줄마다 확인(아이디 모양·이미 있는 아이디·아이디 없음)하고 되는 사람만 센다', len(tab) == 5 and '등록할 수 있어요' in tab[0] and '등록할 수 있어요' in tab[1] and '영문 소문자' in tab[2] and '이미 등록된' in tab[3] and '아이디가 없어요' in tab[4] and btn == '2명 등록하고 링크 만들기', [tab, btn])
        n0 = len(st['fn']); await pg.click('[data-act=ubgo]'); await pg.wait_for_timeout(300); await pg.click('#a2y'); await pg.wait_for_timeout(1500)
        sent = [x.get('id') for x in st['fn'][n0:]]; links = await pg.evaluate("document.querySelectorAll('.ulinks li').length")
        check('A09 "2명 등록" → 두 사람만 차례로 등록 요청, 링크 3개(앞의 1명 + 2명)와 "전부 한 번에 복사"', sent == ['choi', 'minsu'] and links == 3 and await pg.locator('[data-act=ucopyall]').count() == 1, [sent, links])
        await pg.click('[data-act=uact]'); await pg.wait_for_timeout(600); a = await pg.evaluate("(document.querySelector('.uactl')||{}).innerText||''")
        ua = [x[1] for x in st['rpc'] if x[0] == 'gw_user_activity']
        check('A10 활동 기록: 그 사람 이름으로 30일 기록을 불러와 보여 준다', ua and ua[-1] == {'p_member': '[검수] 점검', 'p_days': 30} and '할 일 끝냄' in a, [ua, a[:200]])
        await pg.click('[data-act=uoff]'); await pg.wait_for_timeout(300); q = await pg.inner_text('#a2t'); await pg.click('#a2y'); await pg.wait_for_timeout(800)
        check('A11 사용 멈추기: "1분 안에 끊김 · 다시 켤 수 있음"을 묻고 멈춤 요청', '1분 안에' in q and '다시 켤 수' in q and st['fn'][-1] == {'mode': 'off', 'email': 'kim@goraeware.kr'}, [q, st['fn'][-1]])
        await pg.click('[data-act=ulink]'); await pg.wait_for_timeout(300); await pg.click('#a2y'); await pg.wait_for_timeout(800)
        l2 = await pg.evaluate("(document.querySelector('.ulinks input')||{}).value||''")
        check('A12 비밀번호 링크: 비밀번호 다시 정하는 링크(#/join/recovery/…)를 맨 위에 보여 준다', st['fn'][-1]['mode'] == 'link' and l2.endswith('#/join/recovery/rtok0123456789'), [st['fn'][-1], l2])
        await pg.evaluate("location.hash='#/ops'"); await pg.wait_for_timeout(1200); t = await pg.evaluate(TXT)
        check('A13 관리 현황: 지금 접속 중 이름, AI 모델(실패 표시), 자동 작업, 에이전트, 학습 자료 수', '관리 현황' in t and '다른사람' in t and 'claude-sonnet-5-5' in t and '실패' in t and '보관함 자동 정리' in t and '아직 안 돎' in t and 'Duet' in t and '46/49' in t, t[:700])
        await pg.evaluate("location.hash='#/archive'"); await pg.wait_for_timeout(1000); t = await pg.evaluate(TXT)
        acts = await pg.evaluate("[...document.querySelectorAll('#view .urow')].map(r=>[...r.querySelectorAll('button')].map(b=>b.innerText.trim()))")
        check('A14 보관함(관리자): "고래가 참고 중"/"틀린 내용" 표시, 모두 되살리기·영구 삭제, 틀린 내용 아닌 것만 학습에서 빼기', '보관함' in t and '고래가 참고 중' in t and '틀린 내용 · 학습에서 뺌' in t and len(acts) == 3 and all('되살리기' in a and '영구 삭제' in a for a in acts) and ('틀린 내용이라 학습에서 빼기' in acts[0]) and ('틀린 내용이라 학습에서 빼기' not in acts[2]), acts)
        await pg.click('.urow [data-act=apurge]'); await pg.wait_for_timeout(300); await pg.click('#aiY'); await pg.wait_for_timeout(200); e2 = await pg.inner_text('#aiE')
        await pg.fill('#aiV', '개인정보가 들어 있어서'); await pg.click('#aiY'); await pg.wait_for_timeout(800)
        pr = [x[1] for x in st['rpc'] if x[0] == 'gw_item_state']
        check('A15 영구 삭제: 이유를 안 적으면 막고, 적으면 종류·번호·이유와 함께 보낸다', '이유' in e2 and pr and pr[-1] == {'p_kind': 'task', 'p_id': 1, 'p_to': 'purge', 'p_reason': '개인정보가 들어 있어서'}, [e2, pr])
        await pg.evaluate("location.hash='#/now'"); await pg.wait_for_timeout(1500); t = await pg.evaluate(TXT)
        check('A16 지금 현황: 관리자에게는 "지금 접속 중"이 보인다', '지금 접속 중' in t, t[:300])
        allerr += errs; await c.close()
        # ── 일반 직원 ──
        st = {'role': 'staff'}; c, pg, errs = await page(b, st)
        await pg.click('[data-act=mem]'); await pg.wait_for_timeout(300); menu = await pg.evaluate(MENU)
        check('S01 직원 메뉴: 내 비밀번호 바꾸기·보관함은 있고, 이름 바꾸기·사용자 계정 관리·관리 현황은 없다', '내 비밀번호 바꾸기' in menu and '보관함' in menu and not any(x in menu for x in ['이름 바꾸기', '사용자 계정 관리', '관리 현황']), menu)
        check('S02 직원 화면은 접속자를 서버에 묻지도 않는다(gw_online 0번) · 접속 신호(seen)는 보낸다', not any(x[0] == 'gw_online' for x in st['rpc']) and any(x[0] == 'gw_login_mark' for x in st['rpc']), [x[0] for x in st['rpc']][:30])
        await pg.click('#mm3'); await pg.evaluate("location.hash='#/now'"); await pg.wait_for_timeout(1500); t = await pg.evaluate(TXT); onl = await pg.evaluate("(document.getElementById('online')||{}).innerText||''")
        check('S03 직원의 지금 현황·오른쪽 패널에 "접속 중" 숫자가 없다', '지금 접속 중' not in t and '접속 중' not in onl, [t[:300], onl])
        await pg.evaluate("location.hash='#/users'"); await pg.wait_for_timeout(800); t = await pg.evaluate(TXT)
        await pg.evaluate("location.hash='#/ops'"); await pg.wait_for_timeout(800); t2 = await pg.evaluate(TXT)
        check('S04 직원이 주소로 들어가도 사용자 계정 관리·관리 현황은 "관리자만"이고 목록·현황을 부르지 않는다', '관리자만 볼 수 있어요' in t and '관리자만 볼 수 있어요' in t2 and not any(x[0] in ('gw_users_list', 'gw_dev_status') for x in st['rpc']), [t[:120], t2[:120]])
        await pg.evaluate("location.hash='#/archive'"); await pg.wait_for_timeout(1000)
        acts = await pg.evaluate("[...document.querySelectorAll('#view .urow')].map(r=>[...r.querySelectorAll('button')].map(b=>b.innerText.trim()))")
        check('S05 보관함(직원): 내가 쓴 것만 되살리기·학습에서 빼기, 남의 것은 단추 없음, 영구 삭제는 어디에도 없음', acts[0] == ['되살리기', '틀린 내용이라 학습에서 빼기'] and acts[1] == [] and acts[2] == [], acts)
        allerr += errs; await c.close()
        # ── 멈춘 계정 ──
        st = {'role': 'staff', 'active': False}; c, pg, errs = await page(b, st)
        s = await pg.evaluate("({app:!document.getElementById('app').hidden,landing:!document.getElementById('landing').hidden,err:document.getElementById('lerr').innerText,sess:!!sessionStorage.getItem('gw_sess')})")
        check('O01 멈춘 계정: 업무 화면을 열지 않고 로그인 화면에 "사용이 멈춰 있어요", 로그인 표는 지운다', not s['app'] and s['landing'] and '사용이 멈춰' in s['err'] and not s['sess'], s)
        allerr += errs; await c.close()
        # ── 처음 들어오는 링크 ──
        st = {'role': 'staff'}; c, pg, errs = await page(b, st, w=390, sess=False, hash_='#/join/invite/abcdef0123456789')
        vis = await pg.evaluate("({jf:!!document.getElementById('jf'),lf:!document.getElementById('lf').hidden,t:(document.getElementById('jf')||{}).innerText||''})")
        await pg.click('#jbtn'); e1 = await pg.inner_text('#jerr')
        await pg.fill('#jp1', 'goodpass99'); await pg.fill('#jp2', 'goodpass98'); await pg.click('#jbtn'); e2 = await pg.inner_text('#jerr')
        await pg.check('#jf [data-pweye]'); ty = await pg.evaluate("[...document.querySelectorAll('#jf input[autocomplete=new-password]')].map(i=>i.type)")
        check('J01 링크로 오면 "처음 오셨어요 · 비밀번호 정하기"가 뜨고, 빈칸·두 칸 다름만 막는다(자리수 제한 없음) · "비밀번호 보이기"로 적은 글이 보인다', vis['jf'] and not vis['lf'] and '처음 오셨어요' in vis['t'] and '8자' not in vis['t'] and '관리자도 몰라요' in vis['t'] and '적어 주세요' in e1 and '달라요' in e2 and not st['auth'] and ty == ['text', 'text'], [vis, e1, e2, ty])
        await pg.fill('#jp2', 'goodpass99'); await pg.click('#jbtn'); await pg.wait_for_timeout(3500)
        s = await pg.evaluate("({app:!document.getElementById('app').hidden,hash:location.hash,url:location.href,toast:(document.getElementById('toast')||{}).innerText||''})")
        au = st['auth']; mk = [x[1].get('p_kind') for x in st['rpc'] if x[0] == 'gw_login_mark']
        check('J02 맞게 넣으면: 링크 확인(invite·토큰) → 새 표로 비밀번호 저장 → "처음 로그인" 기록 → 업무 화면, 주소에서 토큰이 지워진다', len(au) >= 2 and au[0] == ('verify', {'type': 'invite', 'token_hash': 'abcdef0123456789'}) and au[1][0] == 'setpw' and au[1][1] == {'password': 'goodpass99'} and au[1][2] == 'Bearer newtok' and 'join' in mk and s['app'] and 'abcdef' not in s['url'] and s['hash'] == '#/home', [au, mk, s])
        check('J03 들어온 뒤 "다음부터 아이디 son 으로 로그인해요"를 알려 준다', '아이디 son' in s['toast'], s['toast'])
        allerr += errs; await c.close()
        st = {'role': 'staff', 'verify_ok': False}; c, pg, errs = await page(b, st, w=390, sess=False, hash_='#/join/recovery/abcdef0123456789')
        await pg.fill('#jp1', 'goodpass99'); await pg.fill('#jp2', 'goodpass99'); await pg.click('#jbtn'); await pg.wait_for_timeout(800); e = await pg.inner_text('#jerr')
        check('J04 지난·쓴 링크면 "이미 쓰였거나 시간이 지났어요"이고 비밀번호는 보내지 않는다', '이미 쓰였거나' in e and not any(x[0] == 'setpw' for x in st['auth']), [e, st['auth']])
        allerr += errs; await c.close()
        # ── 내 비밀번호 바꾸기 ──
        st = {'role': 'admin'}; c, pg, errs = await page(b, st)
        await pg.click('[data-act=mem]'); await pg.wait_for_timeout(200); await pg.click('#mm4'); await pg.wait_for_timeout(200)
        bg = await pg.evaluate("getComputedStyle(document.getElementById('pwF').parentElement).backgroundColor")
        await pg.check('#pwF [data-pweye]'); ty = await pg.evaluate("[...document.querySelectorAll('#pwF input')].filter(i=>i.id&&i.id.startsWith('pw')).map(i=>i.type)")
        check('P00 내 비밀번호 창은 다른 창처럼 바탕이 있고(뒤 글자가 비치지 않음), "비밀번호 보이기"를 누르면 세 칸 모두 글자가 보인다', bg not in ('rgba(0, 0, 0, 0)', 'transparent') and ty == ['text', 'text', 'text'], [bg, ty])
        await pg.fill('#pw0', 'wrong-pass'); await pg.fill('#pw1', 'brandnew77'); await pg.fill('#pw2', 'brandnew77'); await pg.click('#pwY'); await pg.wait_for_timeout(600); e1 = await pg.inner_text('#pwE')
        n0 = len(st['auth']); await pg.fill('#pw0', 'right-now-pass'); await pg.click('#pwY'); await pg.wait_for_timeout(1200)
        tail = st['auth'][n0:]; closed = await pg.evaluate("!document.getElementById('pwF')")
        check('P01 내 비밀번호: 지금 비밀번호가 틀리면 "맞지 않아요"이고 바꾸지 않는다', '맞지 않아요' in e1 and not any(x[0] == 'setpw' for x in st['auth'][:n0]), [e1, st['auth'][:n0]])
        check('P02 맞으면 새 비밀번호로 바꾸고 다른 기기의 내 로그인을 끊는다(logout scope=others)', [x[0] for x in tail] == ['token', 'setpw', 'logout'] and tail[1][1] == {'password': 'brandnew77'} and tail[2][1] == 'scope=others' and closed, tail)
        allerr += errs; await c.close()
        # ── 전체 기록 ──
        st = {'role': 'admin'}; c, pg, errs = await page(b, st)
        await pg.click('[data-act=mem]'); await pg.wait_for_timeout(200); menu = await pg.evaluate(MENU); await pg.click('#mm9'); await pg.wait_for_timeout(900)
        t = await pg.evaluate(TXT); rows = await pg.evaluate("[...document.querySelectorAll('#view .aud')].map(r=>r.innerText.replace(/\\s+/g,' '))")
        check('U01 전체 기록(관리자 메뉴): 누가·한 일·자료·제목이 줄마다 보이고, 고친 칸은 "담당 손인석 → 박도형"처럼 전·후가 보인다', '전체 기록' in menu and len(rows) == 5 and '[검수] 점검' in rows[0] and '고침' in rows[0] and '할 일' in rows[0] and '담당 손인석 → 박도형' in rows[0] and '기한 없음 → 2026-12-31' in rows[0], rows[:1])
        check('U02 줄에 적힌 이름과 실제 로그인이 다르면 알려 준다 · AI는 "AI·서버 (Duet)" · 지움 표시 · 여러 줄은 줄 수 · 이름 숨김은 그대로 숨김', '적힌 이름은 "남의이름"' in rows[0] and 'AI·서버 (Duet)' in rows[1] and '지움' in rows[2] and '30줄' in rows[3] and '(이름 숨김)' in rows[4] and '의견' in rows[4], rows[1:])
        await pg.select_option('[data-af=who]', '@ai'); await pg.wait_for_timeout(600); await pg.select_option('[data-af=op]', 'D'); await pg.wait_for_timeout(600)
        al = [x[1] for x in st['rpc'] if x[0] == 'gw_audit_list']
        check('U03 누가·한 일·기간을 고르면 그 조건으로 서버에 다시 묻는다', al[0]['p_who'] is None and al[0]['p_days'] == 7 and al[-1]['p_who'] == '@ai' and al[-1]['p_op'] == 'D', al[-1])
        await pg.evaluate("location.hash='#/users'"); await pg.wait_for_timeout(900)
        href = await pg.evaluate("[...document.querySelectorAll('#view .urow a')].map(a=>decodeURIComponent(a.getAttribute('href')))")
        await pg.evaluate("location.hash='#/audit/'+encodeURIComponent('[검수] 다른사람')"); await pg.wait_for_timeout(900)
        al = [x[1] for x in st['rpc'] if x[0] == 'gw_audit_list']
        check('U04 사용자 계정 관리의 "바꾼 자료 전부"를 누르면 그 사람 것만 묻는다', '#/audit/[검수] 다른사람' in href and al[-1]['p_who'] == '[검수] 다른사람', [href, al[-1]])
        allerr += errs; await c.close()
        st = {'role': 'staff'}; c, pg, errs = await page(b, st, hash_='#/audit'); t = await pg.evaluate(TXT)
        check('U05 직원이 주소로 들어가도 전체 기록은 "관리자만"이고 서버에 묻지 않는다', '관리자만 볼 수 있어요' in t and not any(x[0] == 'gw_audit_list' for x in st['rpc']), t[:100])
        allerr += errs; await c.close()
        # ── 관리자 한 계정으로 일반 화면 오가기 ──
        st = {'role': 'admin'}; c, pg, errs = await page(b, st)
        await pg.click('[data-act=mem]'); await pg.wait_for_timeout(200); m0 = await pg.evaluate(MENU)
        await pg.click('#mm8'); await pg.wait_for_timeout(500)
        bar = await pg.evaluate("(document.querySelector('.asbar')||{}).innerText||''")
        await pg.click('[data-act=mem]'); await pg.wait_for_timeout(200); m1 = await pg.evaluate(MENU); await pg.click('#mm3')
        await pg.evaluate("location.hash='#/now'"); await pg.wait_for_timeout(1200); t = await pg.evaluate(TXT)
        await pg.evaluate("location.hash='#/archive'"); await pg.wait_for_timeout(900)
        acts = await pg.evaluate("[...document.querySelectorAll('#view .urow')].map(r=>[...r.querySelectorAll('button')].map(b=>b.innerText.trim()))")
        await pg.evaluate("location.hash='#/users'"); await pg.wait_for_timeout(700); tu = await pg.evaluate(TXT)
        check('V01 관리자 메뉴의 "일반 화면으로 보기" → 관리자 메뉴·접속자·영구 삭제가 숨고, 위에 "일반 화면으로 보는 중" 띠가 뜬다', '일반 화면으로 보기' in m0 and '일반 화면으로 보는 중' in bar and '관리자 화면으로 돌아가기' in m1 and not any(x in m1 for x in ['사용자 계정 관리', '관리 현황', '이름 바꾸기']) and '지금 접속 중' not in t and not any('영구 삭제' in a for a in acts) and '관리자만 볼 수 있어요' in tu, [m0, bar, m1, acts])
        await pg.reload(); await pg.wait_for_timeout(3000); bar2 = await pg.evaluate("(document.querySelector('.asbar')||{}).innerText||''")
        check('V02 새로 고쳐도 일반 화면 보기가 유지된다', '일반 화면으로 보는 중' in bar2, bar2)
        await pg.click('[data-act=asadm]'); await pg.wait_for_timeout(600)
        await pg.click('[data-act=mem]'); await pg.wait_for_timeout(200); m2 = await pg.evaluate(MENU)
        bar3 = await pg.evaluate("!!document.querySelector('.asbar')")
        check('V03 띠의 "관리자 화면으로"를 누르면 바로 관리자 화면으로 돌아온다', not bar3 and '사용자 계정 관리' in m2 and '일반 화면으로 보기' in m2, m2)
        allerr += errs; await c.close()
        st = {'role': 'staff'}; c, pg, errs = await page(b, st)
        await pg.click('[data-act=mem]'); await pg.wait_for_timeout(200); m3 = await pg.evaluate(MENU)
        check('V04 일반 직원 메뉴에는 화면 오가기 단추가 없다', not any('관리자 화면' in x or '일반 화면' in x for x in m3), m3)
        allerr += errs; await c.close()
        # ── 휴대폰 폭 ──
        st = {'role': 'admin'}; c, pg, errs = await page(b, st, w=360, hash_='#/users'); await pg.wait_for_timeout(600)
        ov = await pg.evaluate("document.documentElement.scrollWidth>document.documentElement.clientWidth+1")
        await pg.screenshot(path='/tmp/p16/users_360.png', full_page=True)
        check('M01 360px 휴대폰에서 사용자 계정 관리가 옆으로 넘치지 않는다', not ov, ov)
        pc = await pg.evaluate("(()=>{const keep=D.members;D.members=[{name:'최인식',sort:1},{name:'김익현',sort:2},{name:'손인석',sort:4},{name:'박도형'},{name:'박아름'},{name:'[시험] 점검',sort:3}];const names=['최인식','김익현','손인석','박도형','박아름'];const r=names.map(pcol);const r2=names.map(pcol);D.members=keep;return{r,same:JSON.stringify(r)===JSON.stringify(r2)}})()")
        check('M02 이름 동그라미 색: 직원 5명이 모두 다른 색이고, 다시 그려도 같은 색', len(set(pc['r'])) == 5 and pc['same'], pc)
        sg = await pg.evaluate("(()=>{const keep=D.members;D.members=[{name:'최인식'},{name:'김익현'},{name:'손인석'},{name:'박도형'},{name:'박아름'}];const r=['최인식','김익현','손인석','박도형','박아름'].map(sung);r.push(sung('김익현'));D.members=keep;return r})()")
        check('M03 동그라미에는 성 빼고 이름만(인식·익현·인석·도형·아름, 관리자도 익현)', sg == ['인식', '익현', '인석', '도형', '아름', '익현'], sg)
        fx = await pg.evaluate("({a:axClaim('- 4건의 상태를 모두 완료로 변경하고 처리 메모를 남겼어요.'),b:axClaim('- 할 일 끝내기: 확인 카드를 누르면 완료 처리가 반영돼요.'),c:axClaim('- 미처리 4건을 모두 조회했어요.'),d:axNoClaim('조회했어요.\\n- 4건을 완료로 변경했어요.\\n- 카드를 누르면 돼요.'),e:axFact(0,1),f:axFact(2,0)})")
        check('X01 에이전트 사실 확인(화면 실행): "완료로 변경했어요"는 거짓 줄로 잡고, "카드를 누르면 ~돼요"·"조회했어요"는 그대로 두며, 사실 줄은 "바로 처리 0건 · 카드 1장 · 아직 안 바뀜"', fx['a'] and not fx['b'] and not fx['c'] and fx['d'] == '조회했어요.\n- 카드를 누르면 돼요.' and '바로 처리 0건 · 확인을 기다리는 카드 1장 · 아직 아무것도 바뀌지 않았어요' in fx['e'] and fx['f'].endswith('카드 0장'), fx)
        allerr += errs; await c.close()
        check('E01 화면 오류 없음', not allerr, allerr)
        await b.close()
    print(f'TOTAL {sum(R)} / {len(R)}'); sys.exit(0 if all(R) else 1)
asyncio.run(main2())
