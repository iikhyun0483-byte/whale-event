"""2026-12-13 고주에 새 틀(v2) 시험 — 가짜 서버 응답만 쓰고 운영 서버에는 아무것도 보내지 않는다.
사용: python3 harness/tests/t_v2_1213.py http://127.0.0.1:8790/        (파일을 바꾸려면 GW_FILE=gojue.html)
A 틀      : 접힌 메뉴·오른쪽 패널·입력창·오류/넘침·왼쪽 메뉴 3단·묶음 접기·내 메뉴
B 첫 화면 : 인사+입력창+내 일에서 뽑은 단추(최대 4개)·색 규칙(직접 쓴 색 0개)
C 대화    : 복사·다시 답하기·좋아요/아쉬워요·읽은 자료·멈춤·원인별 오류·적던 글 보존
D 기록    : 이 기기 보관(서버 기능 없을 때)·서버 보관·새로고침 복원·이름/고정/지우기/되살리기·다른 기기
E 명령 창 : Ctrl+K·방향키·Enter·Esc·고래에게 묻기·휴대폰 단추
F 기능 46 : 같은 틀 안에서 열림·예전 메뉴 숨김·안쪽 이동 주소 반영·화면 정보 붙여 묻기·휴대폰 머리줄 하나
G 업무    : 목록 먼저·넣기 접힘·긴급은 펴짐
H 일정표  : 월 달력·칸 넘침 없음·달 이동·그날로 이동
I 에이전트: 바깥 명령 수신 꺼짐·도구 목록(MCP 형식)·제안은 카드로만(서버에 쓰지 않음)
"""
import asyncio, json, os, sys, datetime
from playwright.async_api import async_playwright
ROOT = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8790/'
FILE = os.environ.get('GW_FILE', 'gojue.html')
ME = '[검수] 점검'
KST = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None) + datetime.timedelta(hours=9)
TD = KST.strftime('%Y-%m-%d'); YM = TD[:7]
OTHER = YM + ('-24' if TD[8:] != '24' else '-25')
LAST = (datetime.date(KST.year + (KST.month == 12), KST.month % 12 + 1, 1) - datetime.timedelta(days=1)).day
R = []
def check(name, ok, info=''):
    R.append(bool(ok)); print(('PASS' if ok else 'FAIL'), name, json.dumps(info, ensure_ascii=False)[:420], flush=True)
TASKS = [
 {'id': 1, 'title': '[검수] 발주서 보내기', 'owner': ME, 'due': TD, 'status': '할 일', 'memo': '', 'stage': '발주', 'requester': '[검수] 요청자', 'created_by': ME, 'updated_at': TD + 'T00:00:00Z'},
 {'id': 2, 'title': '[검수] 정산 확인', 'owner': ME, 'due': OTHER, 'status': '할 일', 'memo': '', 'stage': '정산', 'requester': '', 'created_by': ME, 'updated_at': TD + 'T00:00:00Z'},
 {'id': 4, 'title': '[검수] ' + '띄어쓰기없이아주긴제목' * 16, 'owner': '', 'due': '', 'status': '할 일', 'memo': '', 'stage': '상품', 'requester': '', 'created_by': ME, 'updated_at': TD + 'T00:00:00Z'},
 {'id': 5, 'title': '[검수] <b>꺾쇠</b> & "따옴표"', 'owner': ME, 'due': '', 'status': '할 일', 'memo': '', 'stage': '가맹점관리', 'requester': '', 'created_by': ME, 'updated_at': TD + 'T00:00:00Z'},
 {'id': 3, 'title': '[검수] 신메뉴 안내문', 'owner': '[검수] 동료', 'due': '', 'status': '하는 중', 'memo': '', 'stage': '공지', 'requester': '', 'created_by': ME, 'updated_at': TD + 'T00:00:00Z'}]
def ev(i, d, t, title, owner=ME): return {'id': i, 'at_date': d, 'at_time': t, 'end_time': None, 'title': title, 'owner': owner, 'created_by': ME, 'hidden': False, 'memo': ''}
EVENTS = [ev(11, TD, '10:00:00', '[검수] 주간 회의'), ev(12, TD, '14:30:00', '[검수] 거래처 미팅 아주 긴 제목이 들어와도 칸을 넘지 않아야 한다 ' * 2, '[검수] 동료'),
          ev(13, TD, None, '[검수] 종일 행사'), ev(14, TD, '16:00:00', '[검수] 네 번째'), ev(15, OTHER, '09:00:00', '[검수] 월말 점검')]
WRITES = ('gw_task', 'gw_notice', 'gw_event_save', 'gw_campaign', 'gw_board', 'gw_owner', 'gw_block', 'gw_partner_save', 'gw_gorae_note', 'gw_routine_save', 'gw_feedback_add')
def make(st, server_chats=False, delay=0, fail=0, member=ME, ai2=None):
    st.setdefault('chats', {}); st.setdefault('seq', 100); st.setdefault('calls', []); st.setdefault('asks', []); st.setdefault('fb', [])
    async def h(route):
        u = route.request.url
        async def j(x, status=200):
            try: await route.fulfill(status=status, content_type='application/json', body=json.dumps(x, ensure_ascii=False))
            except Exception: pass
        try: body = json.loads(route.request.post_data or '{}')
        except Exception: body = {}
        if '/rest/v1/rpc/' in u:
            fn = u.split('/rest/v1/rpc/')[1].split('?')[0]; st['calls'].append(fn)
            if fn.startswith('gw_chat_'):
                if not server_chats: return await j({'code': 'PGRST202', 'message': 'Could not find the function public.%s in the schema cache' % fn}, 404)
                C = st['chats']
                who = body.get('p_who') if 'p_who' in body else (body.get('p') or {}).get('who')
                if who is None: st.setdefault('nowho', []).append(fn)
                if fn == 'gw_chat_list':
                    L = [{'id': c['id'], 'title': c['title'], 'pinned': c['pinned'], 'updated_at': c['updated_at'], 'n': len(c['msgs'])} for c in C.values() if not c['hidden'] and c['owner'] == who]
                    L.sort(key=lambda c: (not c['pinned'], -c['id'])); return await j(L)
                if fn == 'gw_chat_save':
                    p = body.get('p', {}); cid = int(p['id']) if p.get('id') else 0
                    if cid and (cid not in C or C[cid]['owner'] != who): cid = 0
                    if not cid: st['seq'] += 1; cid = st['seq']; C[cid] = {'id': cid, 'owner': who, 'title': p.get('title', ''), 'pinned': False, 'hidden': False, 'msgs': [], 'updated_at': ''}
                    C[cid]['msgs'] = p.get('msgs', []); C[cid]['updated_at'] = TD + 'T00:00:%02dZ' % (len(st['calls']) % 60); return await j({'id': cid})
                if fn == 'gw_chat_get':
                    c = C.get(int(body.get('p_id', 0))); return await j(c if c and not c['hidden'] and c['owner'] == who else None)
                if fn == 'gw_chat_set':
                    c = C.get(int(body.get('p_id', 0)))
                    if c and c['owner'] == who: c.update({k: v for k, v in body.get('p', {}).items() if k != 'who'})
                    return await j({'ok': True})
            if fn == 'gw_agent_list': return await j(st.setdefault('agents', []))
            if fn == 'gw_photos_list': return await j({'total': 0, 'rows': []})
            if fn in st.get('rpc', {}): st.setdefault('rpcb', []).append([fn, body]); return await j(st['rpc'][fn])  # 16차: 시험마다 서버 답을 넣어 본다
            if fn == 'gw_know_search':
                st.setdefault('know', []).append(body)
                return await j({'mode': 'meaning', 'rows': [{'src': 'note', 'ref': 1, 'label': '고래 노트', 'title': '[검수] 영수증 용지 교체', 'body': '[검수] 영수증 용지 교체\n포스 프린터 뚜껑을 열고 감열지 롤을 갈아 끼운다', 'score': 0.74}]} if '종이' in str(body.get('p_q')) else {'mode': 'meaning', 'rows': [{'src': 'doc', 'ref': 7, 'label': '자료보관함', 'title': '[검수] 10월 정산 안내', 'body': '[검수] 10월 정산 안내\n로열티와 행사비를 상계해요', 'score': 0.73}]} if '정산' in str(body.get('p_q')) else {'mode': 'word', 'rows': []})
            if fn == 'gw_overview':
                st['now_calls'] = st.get('now_calls', 0) + 1
                if st.get('now_fail'): return await j({'message': '[검수] 집계 오류'}, 500)
                return await j({'stores': 63, 'event_orders': 60, 'event_orders_24h': st.get('now_24h', 2), 'messages_today': 5, 'store_approvals_pending': 1, 'pos_last': '2026-11'})
            if fn == 'gw_event_rates':
                it = st.setdefault('rate_items', [{'id': 'b28-1', 'event': '[검수] 12월 행사 발주', 'name': '[검수] 한정판 와인', 'unit_price': 67200, 'ad_fee': 0}])
                return await j({'items': it, 'history': st.get('rate_hist', [])})
            if fn == 'gw_event_item_rate_set':
                pp = body.get('p') or {}; st.setdefault('rate_set', []).append(pp)
                if st.get('rate_fail'): return await j({'message': '[검수] 금액이 맞지 않아요'}, 400)
                x = st['rate_items'][0]; st.setdefault('rate_hist', []).insert(0, {'at': '12.13 15:00', 'who': pp.get('who'), 'kind': '행사 단가', 'target': x['event'] + ' · ' + x['name'], 'field': '광선비', 'old': str(x['ad_fee']), 'new': str(pp.get('ad_fee'))})
                x['unit_price'] = int(pp.get('unit_price')); x['ad_fee'] = int(pp.get('ad_fee')); return await j({'ok': True})
            if fn == 'gw_ceo_metrics':
                if st.get('now_fail'): return await j({'message': '[검수] 집계 오류'}, 500)
                return await j({'orders_30d': 4, 'pickups_30d': 0, 'leads': 3})
            if fn == 'gw_agent_inbox_list': return await j([v for v in st.setdefault('inbox', []) if v['status'] == (body.get('p_status') or '대기')])
            if fn == 'gw_agent_create':
                lv = 'work' if (body.get('p') or {}).get('level') == 'work' else 'propose'; st.setdefault('agent_new', []).append(body.get('p'))
                a = {'id': len(st.setdefault('agents', [])) + 1, 'name': (body.get('p') or {}).get('name'), 'key_tail': 'abcd', 'active': True, 'calls': 0, 'last_seen_at': None, 'level': lv}
                st['agents'].append(a); return await j({'id': a['id'], 'key': 'gwa_' + 'a' * 64, 'tail': 'abcd', 'level': lv})
            if fn == 'gw_agent_set':
                for a in st.setdefault('agents', []):
                    if a['id'] == body.get('p_id'): a['active'] = bool((body.get('p') or {}).get('active'))
                return await j({'ok': True})
            if fn == 'gw_agent_inbox_decide':
                for v in st.setdefault('inbox', []):
                    if v['id'] == body.get('p_id') and v['status'] == '대기': v['status'] = (body.get('p') or {}).get('status')
                st.setdefault('decided', []).append(body); return await j({'ok': True})
            if fn == 'gw_whoami': return await j({'member': member})
            if fn == 'gw_blocks_list': return await j({'rows': []})
            if fn == 'gw_partner_inbox': return await j({'partners': [{'id': 1, 'kind': '거래처', 'name': '[검수] 맥주상사', 'contact': '010-0000-0000', 'active': True}]})
            if fn == 'gw_feedback_add':
                pp = body.get('p') or {}
                if pp.get('kind') not in ('불편해요', '이런 기능이 필요해요', '아이디어', '좋아요') or not str(pp.get('body') or '').strip() or (not pp.get('anon') and not str(pp.get('who') or '').strip()): return await j({'code': '23514', 'message': 'violates check constraint'}, 400)
                st['fb'].append(body); return await j({'id': 1})
            return await j([])
        if '/rest/v1/gw_members' in u: return await j([{'name': ME, 'role': '이사', 'sort': 1}, {'name': '[검수] 동료', 'role': '대리', 'sort': 2}])
        if '/rest/v1/gw_tasks' in u: return await j(TASKS)
        if '/rest/v1/gw_events' in u: st['calls'].append('events?' + u.split('gw_events?')[1]); return await j(EVENTS)
        if '/rest/v1/gw_docs' in u: return await j([{'id': 1, 'title': '[검수] 가맹 계약서 양식', 'kind': '양식', 'file_path': 'x', 'file_name': 'contract.pdf', 'size': 1000, 'area': '', 'who': ME, 'created_at': TD + 'T00:00:00Z'}])
        if '/rest/v1/' in u: return await j([])
        if '/functions/v1/' in u:
            fn = u.split('/functions/v1/')[1].split('?')[0]
            if body.get('mode') in ('reg', 'save', 'runs', 'seen', 'jobs', 'job_save'): return await j({'runs': [], 'jobs': [], 'ok': True})  # 고래 AI 에이전트 서버 실행기 기록(AI 아님)
            st.setdefault('ai_fns', []).append(fn)
            if fn == 'gw-gorae-flow':  # 흐르는 답 함수(2026-12-14): 서버 설정이 꺼져 있으면(기본) 예전 함수로 넘긴다. st['flow'] 에 글을 넣어 두면 그 글을 흘려보낸 것으로 답한다
                if not st.get('flow'): return await j({'useOld': True, 'why': 'off'})
                st['asks'].append(body)
                try: return await route.fulfill(status=200, headers={'content-type': 'text/event-stream; charset=utf-8', 'access-control-allow-origin': '*'}, body=st['flow'])
                except Exception: return
            if fn == 'gw-gorae2' and ai2 == 'nokey': return await j({'useOld': True, 'why': 'nokey'})
            if fn == 'gw-gorae2' and ai2 == 'broken': return await j({'useOld': True, 'why': 'Claude 401: [검수]'})
            if fn == 'gw-gorae2' and ai2 == 'down': return await j({'message': 'boot error'}, 503)
            if fn == 'gw-gorae2' and ai2 == 'claude': st['asks'].append(body); return await j({'answer': '[검수] Claude가 답했어요. 열려 있는 할 일은 2개예요.', 'used': ['get_tasks'], 'model': 'claude-haiku-5-5', 'usage': {'calls': 2}})
            st['asks'].append(body)
            if delay: await asyncio.sleep(delay)
            if fail: return await j({'error': '[검수] 서버 오류'}, fail)
            if '홍보 문구' in str(body.get('q', '')): return await j({'answer': '[검수] 비 오는 날 문구예요.\n1. 비 오는 날엔 따뜻한 정종 | 우산 쓰고 오시면 어묵탕이 기다려요\n2. **빗소리와 생맥주 한 잔** | 창가 자리에서 즐기는 오늘의 생맥주\n설명만 있는 줄', 'used': [], 'model': 'test'})
            return await j({'answer': '[검수] 열려 있는 할 일은 2개예요.', 'used': ['get_tasks', 'get_people'], 'model': 'test'})
        if '/auth/v1/' in u: return await j({})
        try: await route.abort()
        except Exception: pass
    return h
SESS = "sessionStorage.setItem('gw_sess',JSON.stringify({access_token:'t',refresh_token:'r',expires_at:Date.now()+36e5,email:'qa@goraeware.kr'}))"
FXJ = {'amount': 1.0, 'base': 'USD', 'date': '2026-12-11', 'rates': {'CNY': 6.6806, 'EUR': 0.92421, 'JPY': 161.2, 'KRW': 1325.5, 'GBP': 0.7812}}
async def wait_ff(pg):
    try: await pg.wait_for_selector('#fframe')
    except Exception:  # 기능 화면이 안 뜨면 그때 화면 상태를 적어 두고 멈춘다(원인 찾기용)
        try: d = await pg.evaluate("({h:location.hash,cls:document.body.className,app:document.getElementById('app').hidden,land:document.getElementById('landing').hidden,skel:!!document.querySelector('#view .skeleton'),view:document.getElementById('view').innerText.slice(0,200),dlg:document.getElementById('dlg').innerText.slice(0,160),ff:!!document.getElementById('fframe'),sess:!!sessionStorage.getItem('gw_sess'),me:localStorage.getItem('gw_me'),members:(typeof D!=='undefined'&&D.members?D.members.length:-1),tasks:(typeof D!=='undefined'&&D.tasks?D.tasks.length:-1),route:(typeof route!=='undefined'?JSON.stringify(route):'?'),ov:(typeof OV!=='undefined'?OV.length:-1),pend:(typeof OV_PEND!=='undefined'?OV_PEND:-1),hl:history.length})")
        except Exception as e2: d = 'evaluate 실패: ' + str(e2)[:200]
        print('STALL ' + json.dumps(d, ensure_ascii=False), flush=True); raise
async def page(b, W, H, path='#/home', extra='', st=None, engine=False, wx=False, fx=False, **kw):
    st = {} if st is None else st
    c = await b.new_context(viewport={'width': W, 'height': H})
    await c.add_init_script(SESS + ";localStorage.setItem('gw_me',JSON.stringify('%s'));" % ME + ('' if engine else "localStorage.setItem('gw_noengine','true');") + extra)
    await c.route('**/*supabase.co/**', make(st, **kw))
    await c.route('**/cdn.jsdelivr.net/**', lambda r: r.abort())
    async def met(route):
        st.setdefault('wx', []).append(route.request.url)
        if not wx: return await route.abort()
        one = lambda t, v, sym: {'time': TD + t, 'data': {'instant': {'details': {'air_temperature': v}}, 'next_1_hours': {'summary': {'symbol_code': sym}}}}
        await route.fulfill(status=200, content_type='application/json', headers={'access-control-allow-origin': '*'}, body=json.dumps({'properties': {'timeseries': [one('T03:00:00Z', 3.4, 'rain' if wx == 'rain' else 'partlycloudy_day'), one('T06:00:00Z', 7.9, 'cloudy'), one('T09:00:00Z', -1.2, 'clearsky_night')]}}))
    await c.route('**/api.met.no/**', met)
    async def fxr(route):
        st.setdefault('fx', []).append(route.request.url)
        if not fx: return await route.abort()
        await route.fulfill(status=200, content_type='application/json', headers={'access-control-allow-origin': '*'}, body=json.dumps(FXJ))
    await c.route('**/api.frankfurter.dev/**', fxr)
    pg = await c.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    await pg.goto(ROOT + FILE + path)
    await pg.wait_for_selector('#app:not([hidden])', timeout=30000); await pg.wait_for_timeout(900)
    return c, pg, errs, st
async def go(pg, h, ms=600):
    await pg.evaluate("h=>{location.hash=h}", h); await pg.wait_for_timeout(ms)
async def ask(pg, q, ms=1300):
    await pg.fill('#q', q); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(ms)
NMSG = "document.querySelectorAll('#view .msg').length"
OVER = "[document.documentElement.scrollWidth,innerWidth]"
def frame_of(pg):
    for f in pg.frames:
        if f != pg.main_frame and 'gorae-ware.html' in f.url: return f
async def main():
    async with async_playwright() as p:
        P = os.environ.get('HTTPS_PROXY')
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'] + ([f'--proxy-server={P}', '--proxy-bypass-list=127.0.0.1'] if P else []))
        src = await (await b.new_context()).request.get(ROOT + FILE); html = await src.text()

        # ── A 틀 ──
        c, pg, errs, st = await page(b, 1440, 900, extra="localStorage.setItem('gw_sideoff','true');")
        fold = await pg.query_selector('.side .fold'); vis = bool(fold) and await fold.is_visible()
        r = await pg.evaluate("(()=>{const n=document.querySelector('.newbtn'),s=n.querySelector('svg');return{stroke:getComputedStyle(s).stroke,svgW:Math.round(s.getBoundingClientRect().width),names:[...document.querySelectorAll('#side .nav .n')].filter(e=>e.getBoundingClientRect().width>0).length,titles:[...document.querySelectorAll('#side .nav')].every(a=>a.title),rows:[...document.querySelectorAll('#side .nav')].filter(e=>e.getBoundingClientRect().width>0).length}})()")
        if vis: await fold.click(); await pg.wait_for_timeout(300)
        opened = not await pg.evaluate("document.body.classList.contains('side-off')")
        check('A01 1440 접힌 메뉴: 펴는 단추·새 대화 아이콘이 보이고, 이름표(title)가 모두 있고, 누르면 펴진다', vis and opened and 'rgba(0, 0, 0, 0)' not in r['stroke'] and r['svgW'] >= 14 and r['names'] == 0 and r['titles'], r)
        check('A05 1440 접힌 틀 오류 없음', not errs, errs[:3]); await c.close()
        c, pg, errs, st = await page(b, 1440, 900)
        await pg.wait_for_function("Array.isArray(D.menu)", timeout=20000); await pg.wait_for_timeout(300)
        r = await pg.evaluate("(()=>{const q=s=>[...document.querySelectorAll(s)].map(e=>e.innerText.trim());return{grp:q('#side .grp'),pins:q('#side .mymenu .nav'),urgIcon:[...document.querySelectorAll('#side .nav[href=\"#/c/urgent\"] > svg')].filter(e=>getComputedStyle(e).display!=='none').length}})()")
        check('A02 1440 왼쪽 메뉴 묶음(업무·도구·내 메뉴)이 있고 내 메뉴에 예전 독의 고정 메뉴가 보인다 · 긴급 아이콘은 하나', r['grp'][:2] == ['업무', '도구'] and '내 메뉴' in r['grp'] and len(r['pins']) == 4 and '할 일' in r['pins'] and r['urgIcon'] == 0, r)
        await pg.click('#side [data-act=sgrp][data-g=tool]'); await pg.wait_for_timeout(200)
        hid = await pg.evaluate("document.querySelector('#sg_tool').hidden")
        await pg.reload(); await pg.wait_for_selector('#app:not([hidden])'); await pg.wait_for_timeout(900)
        hid2 = await pg.evaluate("document.querySelector('#sg_tool').hidden&&document.querySelector('#side [data-g=tool]').getAttribute('aria-expanded')==='false'")
        await pg.click('#side [data-act=sgrp][data-g=tool]'); await pg.wait_for_timeout(200)
        check('A03 1440 묶음을 접으면 새로고침 뒤에도 접혀 있고, 다시 누르면 펴진다', hid and hid2 and not await pg.evaluate("document.querySelector('#sg_tool').hidden"), {'접힘': hid, '새로고침뒤': hid2})
        await pg.set_viewport_size({'width': 1440, 'height': 620}); await pg.wait_for_timeout(300)
        r = await pg.evaluate("(()=>{const v=s=>{const e=document.querySelector(s);if(!e)return false;const b=e.getBoundingClientRect();return b.height>0&&b.top>=0&&b.bottom<=innerHeight+1};const sc=document.querySelector('#side .sscroll');return{top:v('#side .newbtn')&&v('#side [data-act=pal]'),bottom:v('#side .me'),scrolls:sc.scrollHeight>sc.clientHeight}})()")
        check('A04 낮은 화면(620px)에서도 새 대화·검색·내 이름은 항상 보이고 가운데만 스크롤된다', r['top'] and r['bottom'] and r['scrolls'], r)
        check('A05b 1440 펼친 틀 오류 없음', not errs, errs[:3]); await c.close()
        for W, H in ((1000, 800), (390, 844)):
            c, pg, errs, st = await page(b, W, H)
            inview = "(()=>{const r=document.querySelector('#right').getBoundingClientRect();return r.width>0&&r.x<innerWidth-40&&r.y<innerHeight-40})()"
            before = await pg.evaluate(inview); await pg.click('[data-act=panel]'); await pg.wait_for_timeout(500); mid = await pg.evaluate(inview)
            await pg.click('#right [data-act=rhide]'); await pg.wait_for_timeout(500); after = await pg.evaluate(inview)
            check(f'A06 {W} 오른쪽 패널을 열고 닫을 수 있다', (not before) and mid and (not after), {'전': before, '연뒤': mid, '닫은뒤': after})
            bad = []
            for h in ('#/home', '#/c/order', '#/c/product', '#/c/store', '#/c/etc', '#/c/urgent', '#/cal', '#/day/' + TD, '#/board', '#/files', '#/contacts', '#/notes', '#/help', '#/all', '#/agent', '#/agent/manage'):
                await go(pg, h, 450); sw = await pg.evaluate(OVER)
                if sw[0] > sw[1] + 1: bad.append([h, sw])
            check(f'A07 {W} 화면 15곳에서 오류·가로 넘침 없음(190자 제목·담당 없는 일·꺾쇠 글자 포함)', not errs and not bad, {'errs': errs[:3], 'bad': bad}); await c.close()

        # ── B 첫 화면 ──
        c, pg, errs, st = await page(b, 1440, 900)
        r = await pg.evaluate("(()=>{const g=document.querySelector('.gw-landmark h1').getBoundingClientRect(),a=document.querySelector('#ask').getBoundingClientRect(),ch=[...document.querySelectorAll('#below .chipb')];return{he:document.body.classList.contains('home-empty'),greet:document.querySelector('.gw-landmark h1').innerText,gap:Math.round(a.top-g.bottom),chips:ch.map(e=>e.innerText),chipsBelow:ch.every(e=>e.getBoundingClientRect().top>a.bottom-1),imgs:document.querySelectorAll('#view img').length,title:document.querySelector('#title').innerText}})()")
        check('B01 1440 첫 화면은 인사 + 바로 아래 입력창 + 단추(최대 4개)뿐이고 고래 그림이 없다', r['he'] and '무엇을 할까요' in r['greet'] and 0 < r['gap'] < 140 and 1 <= len(r['chips']) <= 4 and r['chipsBelow'] and r['imgs'] == 0, r)
        bl = await pg.evaluate("(()=>{const e=document.querySelector('.sub1');return{txt:e.innerText,links:[...e.querySelectorAll('a')].map(a=>a.getAttribute('href'))}})()")
        check('B01b 인사 아래 한 줄 브리핑: 오늘 일정·오늘까지 할 일·남은 내 할 일(누르면 그 화면으로)', '오늘 일정 4개' in bl['txt'] and '오늘까지 할 일 1개' in bl['txt'] and '남은 내 할 일' in bl['txt'] and '#/day/' + TD in bl['links'], bl)
        check('B02 1440 단추가 내 일에서 나온다(오늘까지 1건·나에게 온 요청 1건)', '오늘까지 할 일 1건' in r['chips'] and '나에게 온 요청 1건' in r['chips'], r['chips'])
        import re
        css = re.sub(r'url\("data:[^"]*"\)', '', html[html.find('<style>'):html.find('</style>')])
        raw = re.findall(r'#[0-9a-fA-F]{6}\b|rgba?\([^)]*\)', css)
        check('B03 화면 색을 직접 쓴 곳 0개(모두 색 규칙 이름으로)', not raw, raw[:6])
        await pg.click('#below .chipb >> text=오늘까지 할 일 1건'); await pg.wait_for_timeout(1300)
        r = await pg.evaluate(f"({{n:{NMSG},he:document.body.classList.contains('home-empty'),below:document.querySelector('#below').innerText}})")
        check('B04 단추를 누르면 그 질문이 고래에게 가고 대화 화면으로 바뀐다', r['n'] == 2 and not r['he'] and r['below'] == '' and st['asks'] and '오늘까지' in json.dumps(st['asks'][-1], ensure_ascii=False), r)

        # ── C 대화 ──
        r = await pg.evaluate("(()=>{const m=[...document.querySelectorAll('#view .msg.in')].pop();return{src:(m.querySelector('.msrc')||{}).innerText||'',acts:[...m.querySelectorAll('.mact button')].map(b=>(b.innerText.trim()||b.getAttribute('aria-label')))}})()")
        check('C01 답 아래에 복사·다시 답하기·소리로 듣기·좋아요·아쉬워요가 있고, 읽은 자료·답한 AI 줄은 없다(2026-12-14 삭제)', r['src'] == '' and r['acts'] == ['복사', '다시 답하기', '더 짧게', '더 자세히', '소리로 듣기', '좋아요', '아쉬워요'], r)
        n0 = len(st['asks']); await pg.click('[data-act=regen]'); await pg.wait_for_timeout(1300)
        check('C02 다시 답하기: 같은 질문을 다시 보내고 대화 줄 수는 그대로', len(st['asks']) == n0 + 1 and await pg.evaluate(NMSG) == 2, {'보낸수': len(st['asks']) - n0})
        await pg.click('[data-act=vote][data-v=down]'); await pg.wait_for_timeout(300)
        pressed = await pg.evaluate("document.querySelector('[data-act=vote][data-v=down]').getAttribute('aria-pressed')")
        tb = await pg.query_selector('#tundo'); lab = (await tb.inner_text()) if tb else ''
        if tb: await tb.click(); await pg.wait_for_timeout(500)
        fb = json.dumps(st['fb'], ensure_ascii=False)
        check('C03 아쉬워요: 눌린 상태가 되고, "의견 보내기"를 누를 때만 의견으로 보낸다(질문·답 포함)', pressed == 'true' and lab == '의견 보내기' and '오늘까지' in fb and '열려 있는 할 일' in fb, {'눌림': pressed, '단추': lab})
        check('C04 1440 대화 중 오류 없음', not errs, errs[:3]); await c.close()
        c, pg, errs, st = await page(b, 1440, 900, delay=4)
        await pg.fill('#q', '[검수] 오래 걸리는 질문'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(700)
        r1 = await pg.evaluate("(()=>{const g=document.querySelector('#goBtn');return{stop:g.classList.contains('stop'),label:g.getAttribute('aria-label'),wait:!!document.querySelector('.gm-think')}})()")
        await pg.fill('#q', '[검수] 적던 글'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(200)
        kept = await pg.input_value('#q')
        await pg.click('#goBtn'); await pg.wait_for_timeout(500)
        r2 = await pg.evaluate("(()=>{const g=document.querySelector('#goBtn'),m=[...document.querySelectorAll('#view .msg.in')].pop();return{stop:g.classList.contains('stop'),label:g.getAttribute('aria-label'),txt:m.innerText,busy:BUSY,q:document.querySelector('#q').value}})()")
        check('C05 답하는 중에는 보내기 자리가 "멈춤"이 되고, 누르면 멈춘다', r1['stop'] and r1['label'] == '멈춤' and r1['wait'] and not r2['stop'] and r2['label'] == '보내기' and '멈췄어요' in r2['txt'] and not r2['busy'], {'중': r1, '뒤': r2['txt'][:40]})
        check('C06 답을 기다리는 중에 Enter를 눌러도 적던 글이 지워지지 않는다', kept == '[검수] 적던 글' and r2['q'] == '[검수] 적던 글', {'q': kept})
        check('C07 멈춘 뒤 다시 답하기 단추가 있다', await pg.query_selector('[data-act=regen]') is not None and not errs, errs[:2]); await c.close()
        c, pg, errs, st = await page(b, 1440, 900, fail=500)
        await ask(pg, '[검수] 오류 나는 질문')
        t = await pg.evaluate("[...document.querySelectorAll('#view .msg.in')].pop().innerText")
        check('C08 서버 오류는 원인과 다음에 할 일을 말한다(다시 답하기 단추 포함)', '서버가 응답하지 않았어요' in t and '다시 답하기' in t and not errs, t[:80]); await c.close()

        # ── D 기록: 서버 기능이 없을 때(이 기기 보관) ──
        c, pg, errs, st = await page(b, 1440, 900)
        await ask(pg, '[검수] 첫 번째 대화 질문', 2200)
        r = await pg.evaluate("({rec:[...document.querySelectorAll('#side .recents .crow')].map(e=>e.innerText.trim()),srv:CHAT_SRV,cur:sessionStorage.getItem('gw_chat_cur')})")
        check('D01 서버 기능이 없으면 이 기기에 보관하고 왼쪽 "최근 대화"에 뜬다', r['srv'] is False and len(r['rec']) == 1 and '첫 번째 대화' in r['rec'][0] and (r['cur'] or '').startswith('l'), r)
        await pg.reload(); await pg.wait_for_selector('#app:not([hidden])'); await pg.wait_for_timeout(1200)
        check('D02 새로고침해도 하던 대화가 그대로 있다', await pg.evaluate(NMSG) == 2, {'줄': await pg.evaluate(NMSG)})
        await pg.click('#side .newbtn'); await pg.wait_for_timeout(600)
        r = await pg.evaluate(f"({{n:{NMSG},he:document.body.classList.contains('home-empty'),rec:document.querySelectorAll('#side .recents .crow').length}})")
        await go(pg, '#/board'); await pg.click('#side .recents .crow .nav'); await pg.wait_for_timeout(700)
        back = await pg.evaluate(f"({{n:{NMSG},hash:location.hash}})")
        check('D03 새 대화는 빈 첫 화면이 되고, 최근 대화를 누르면 다른 화면에서도 그 대화가 열린다', r['n'] == 0 and r['he'] and r['rec'] == 1 and back['n'] == 2 and back['hash'] == '#/home', {'새대화': r, '다시열기': back})
        await pg.click('.brand-link'); await pg.wait_for_timeout(400)
        check('D04 왼쪽 위 고주에를 눌러도 하던 대화가 사라지지 않는다', await pg.evaluate(NMSG) == 2)
        await pg.hover('#side .recents .crow'); await pg.click('#side .recents .cmore'); await pg.wait_for_timeout(300)
        await pg.fill('#cmN', '[검수] 바꾼 이름'); await pg.click('#cm1'); await pg.wait_for_timeout(500)
        nm = await pg.evaluate("document.querySelector('#side .recents .crow').innerText.trim()")
        await pg.click('#side .recents .cmore'); await pg.wait_for_timeout(300); await pg.click('#cm2'); await pg.wait_for_timeout(500)
        pin = await pg.evaluate("CHATS[0].pinned")
        await pg.click('#side .recents .cmore'); await pg.wait_for_timeout(300); await pg.click('#cm3'); await pg.wait_for_timeout(500)
        gone = await pg.evaluate(f"({{rec:document.querySelectorAll('#side .recents .crow').length,n:{NMSG}}})")
        await pg.click('#tundo'); await pg.wait_for_timeout(600)
        again = await pg.evaluate("document.querySelectorAll('#side .recents .crow').length")
        check('D05 대화 이름 바꾸기·고정·지우기·되살리기가 된다', nm == '[검수] 바꾼 이름' and pin is True and gone['rec'] == 0 and gone['n'] == 0 and again == 1, {'이름': nm, '고정': pin, '지운뒤': gone, '되살린뒤': again})
        check('D06 1440 기록 다루는 중 오류 없음', not errs, errs[:3]); await c.close()
        # ── D 기록: 서버 기능이 있을 때 ──
        shared = {}
        c, pg, errs, st = await page(b, 1440, 900, st=shared, server_chats=True)
        await ask(pg, '[검수] 서버에 남는 대화', 2200)
        r = await pg.evaluate("({srv:CHAT_SRV,id:CHAT_ID,rec:document.querySelectorAll('#side .recents .crow').length})")
        saved = list(shared['chats'].values())
        check('D07 서버 기능이 있으면 서버에 보관한다(질문·답·읽은 자료까지)', r['srv'] is True and len(saved) == 1 and len(saved[0]['msgs']) == 2 and saved[0]['msgs'][1].get('used') == ['get_tasks', 'get_people'] and r['rec'] == 1, {'r': r, '저장': len(saved)})
        await pg.reload(); await pg.wait_for_selector('#app:not([hidden])'); await pg.wait_for_timeout(1200)
        check('D08 서버 보관: 새로고침해도 이어진다', await pg.evaluate(NMSG) == 2 and not errs, errs[:2]); await c.close()
        c, pg, errs, st = await page(b, 390, 844, st=shared, server_chats=True)
        await pg.click('#mbtn'); await pg.wait_for_timeout(400)
        row = await pg.query_selector('#side .recents .crow .nav'); t = (await row.inner_text()) if row else ''
        if row: await row.click(); await pg.wait_for_timeout(800)
        check('D09 다른 기기(휴대폰)에서 같은 사람으로 들어오면 그 대화가 보이고 열린다', '서버에 남는 대화' in t and await pg.evaluate(NMSG) == 2 and not errs, {'줄': t}); await c.close()

        seed = json.dumps([{'id': 'l1', 'title': '[검수] 기기에만 있던 대화', 'pinned': True, 'updated_at': TD + 'T00:00:00Z', 'msgs': [{'role': 'user', 'text': '[검수] 옮길 질문'}, {'role': 'gorae', 'text': '[검수] 옮길 답', 'ai': True}]}], ensure_ascii=False)
        moved = {}
        c, pg, errs, st = await page(b, 1440, 900, st=moved, server_chats=True, extra="localStorage.setItem('gw_chats_%s',%s);sessionStorage.setItem('gw_chat_cur','l1');" % (ME, json.dumps(seed, ensure_ascii=False)))
        await pg.wait_for_timeout(600)
        r = await pg.evaluate("({left:JSON.parse(localStorage.getItem('gw_chats_'+ME)||'[]').length,rec:[...document.querySelectorAll('#side .recents .crow')].map(e=>e.innerText.trim()),id:CHAT_ID,n:document.querySelectorAll('#view .msg').length})")
        sv = list(moved['chats'].values())
        check('D10 서버 보관이 켜지면 이 기기에만 있던 대화를 서버로 옮기고(고정·열려 있던 대화 유지) 이 기기 것은 비운다', len(sv) == 1 and sv[0]['pinned'] is True and len(sv[0]['msgs']) == 2 and r['left'] == 0 and r['rec'] == ['[검수] 기기에만 있던 대화'] and r['id'] == sv[0]['id'] and r['n'] == 2 and not errs, {'r': r, '서버': len(sv)}); await c.close()

        c, pg, errs, st = await page(b, 1440, 900, st=shared, server_chats=True, member='[검수] 동료', extra="localStorage.setItem('gw_me',JSON.stringify('[검수] 동료'));")
        await pg.wait_for_timeout(500)
        o = await pg.evaluate("({me:ME,rec:document.querySelectorAll('#side .recents .crow').length,n:document.querySelectorAll('#view .msg').length})")
        check('D11 같은 로그인을 같이 써도 이름이 다르면 남의 대화가 보이지 않는다(모든 요청에 이름을 함께 보냄)', o['me'] == '[검수] 동료' and len(shared['chats']) >= 1 and o['rec'] == 0 and o['n'] == 0 and not shared.get('nowho') and not moved.get('nowho'), {'o': o, '이름없이보낸요청': shared.get('nowho')}); await c.close()

        # ── E 명령 창 ──
        c, pg, errs, st = await page(b, 1440, 900)
        await pg.wait_for_function("Array.isArray(D.menu)", timeout=20000)
        await pg.focus('#q'); await pg.keyboard.press('Control+k'); await pg.wait_for_timeout(300)
        op = await pg.evaluate("({open:!document.querySelector('#pal').hidden,focus:document.activeElement.id,n:document.querySelectorAll('#pall [role=option]').length})")
        await pg.fill('#palq', '발주'); await pg.wait_for_timeout(300)
        r = await pg.evaluate("({g:[...document.querySelectorAll('#pall .pg')].map(e=>e.innerText),o:[...document.querySelectorAll('#pall [role=option]')].map(e=>e.innerText.split('\\n')[0])})")
        check('E01 Ctrl+K로 명령 창이 열리고, "발주"를 치면 화면·기능·할 일이 한 번에 나온다', op['open'] and op['focus'] == 'palq' and op['n'] > 5 and '화면' in r['g'] and any(x.startswith('기능') for x in r['g']) and '할 일' in r['g'] and '점주 발주' in r['o'] and '[검수] 발주서 보내기' in r['o'], {'연': op, '묶음': r['g']})
        await pg.keyboard.press('ArrowDown'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(600)
        h1 = await pg.evaluate("({hash:location.hash,open:!document.querySelector('#pal').hidden})")
        check('E02 방향키로 고르고 Enter로 그 화면이 열린다', h1['hash'] == '#/c/order' and not h1['open'], h1)
        await pg.keyboard.press('Control+k'); await pg.wait_for_timeout(200); await pg.keyboard.press('Escape'); await pg.wait_for_timeout(200)
        check('E03 Esc로 닫힌다', await pg.evaluate("document.querySelector('#pal').hidden"))
        await pg.keyboard.press('Control+k'); await pg.fill('#palq', '[검수] 명령 창에서 묻기'); await pg.wait_for_timeout(200); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(1300)
        check('E04 찾는 말이 그대로 "고래에게 묻기"가 되어 대화로 간다', await pg.evaluate(NMSG) == 2 and '명령 창에서 묻기' in json.dumps(st['asks'][-1], ensure_ascii=False) and not errs, errs[:2]); await c.close()
        c, pg, errs, st = await page(b, 390, 844)
        await pg.click('.top [data-act=pal]'); await pg.wait_for_timeout(300)
        r = await pg.evaluate("(()=>{const p=document.querySelector('#pal > *').getBoundingClientRect();return{open:!document.querySelector('#pal').hidden,fits:p.left>=0&&p.right<=innerWidth+1}})()")
        check('E05 390 휴대폰은 위쪽 돋보기로 명령 창을 열고, 화면 안에 들어온다', r['open'] and r['fits'] and not errs, r); await c.close()

        # ── F 기능 46개를 같은 틀 안에서 ──
        c, pg, errs, st = await page(b, 1440, 900, path='#/all')
        await pg.wait_for_function("Array.isArray(D.menu)", timeout=20000); await pg.wait_for_timeout(400)
        await pg.evaluate("document.querySelectorAll('#view details').forEach(d=>d.open=true)")
        r = await pg.evaluate("(()=>{const a=[...document.querySelectorAll('#view a[href]')].map(e=>e.getAttribute('href'));return{n:a.filter(h=>h.startsWith('#/f/')).length,out:a.filter(h=>h.includes('gorae-ware.html')).length,total:D.menu.reduce((s,g)=>s+g[1].length,0)}})()")
        check('F01 전체 기능의 모든 항목이 같은 틀 안에서 열리는 주소다(밖으로 나가는 링크 0개)', r['n'] == r['total'] and r['total'] >= 40 and r['out'] == 0, r)
        await go(pg, '#/f/sales', 400); await wait_ff(pg); await pg.wait_for_timeout(2500)
        f = frame_of(pg)
        r = await f.evaluate("(()=>{const off=s=>[...document.querySelectorAll(s)].every(e=>getComputedStyle(e).display==='none');return{side:off('.side'),dock:off('#dock'),tab:off('#tabbar'),go:off('#goHead'),home:off('.bar a[href=\"gojue.html\"]'),hash:location.hash,ph:document.querySelector('#q').placeholder}})()") if f else {}
        o = await pg.evaluate("(()=>{const v=s=>{const e=document.querySelector(s);return !!e&&e.getBoundingClientRect().width>0};return{side:v('#side'),ask:v('#ask'),top:v('.top'),right:v('#right'),ctx:document.querySelector('#ctx').innerText,frameH:Math.round(document.querySelector('#fframe').getBoundingClientRect().height),doc:document.documentElement.scrollHeight,vh:innerHeight}})()")
        check('F02 1440 매출 화면이 틀 안에 열리고 예전 화면의 메뉴·독·처음 링크·예전 고래 단추는 숨는다(고래는 대화창 하나)', bool(f) and all(r.get(k) for k in ('side', 'dock', 'tab', 'go', 'home')) and r['hash'] == '#/sales' and 'Ctrl+K' not in r['ph'], r)
        check('F03 1440 바깥 틀(왼쪽 메뉴·입력창)은 그대로이고 머리줄은 하나, 화면이 두 번 스크롤되지 않는다', o['side'] and o['ask'] and not o['top'] and not o['right'] and '매출 화면에서 묻는 중' in o['ctx'] and o['frameH'] > 500 and o['doc'] <= o['vh'] + 1, o)
        await pg.wait_for_timeout(1700)
        bd = await pg.evaluate("(()=>{const r=document.querySelector('#side .mymenu .nav[href=\"#/f/tasks\"] .cnt');return r?r.innerText.trim():''})()")
        fb = await f.evaluate("String(badges().tasks||'')")
        check('F02c 예전 메뉴에 뜨던 확인할 것 숫자가 왼쪽 "내 메뉴"에 그대로 뜬다', fb != '' and fb != '0' and bd == fb, {'왼쪽메뉴': bd, '예전화면': fb})
        await f.evaluate("location.hash='#/stock'"); await pg.wait_for_timeout(700)
        r = await pg.evaluate("({hash:location.hash,ctx:document.querySelector('#ctx').innerText,frames:document.querySelectorAll('#fframe').length})")
        check('F04 안쪽 화면에서 다른 기능으로 가면 바깥 주소도 따라 바뀐다(화면은 다시 불러오지 않음)', r['hash'] == '#/f/stock' and '전국 재고' in r['ctx'] and r['frames'] == 1, r)
        await f.evaluate("window.__keep='살아있음';const i=document.querySelector('#q');i.value='[검수] 적던 검색어'")
        await ask(pg, '[검수] 이 화면에서 묻기')
        r = await pg.evaluate(f"({{hash:location.hash,n:{NMSG},tag:(document.querySelector('.utag')||{{}}).innerText||''}})")
        sent = json.dumps(st['asks'][-1], ensure_ascii=False)
        check('F05 기능 화면에서 물으면 어느 화면에서 물었는지 함께 보내고 대화로 간다', r['hash'] == '#/home' and r['n'] == 2 and '전국 재고' in r['tag'] and '(전국 재고 화면에서 물음)' in sent, {'r': r, '보냄': sent[:120]})
        await pg.click('a.utag'); await pg.wait_for_timeout(600)
        f2 = frame_of(pg); k = await f2.evaluate("({keep:window.__keep||'',q:document.querySelector('#q').value,hash:location.hash})") if f2 else {}
        o = await pg.evaluate("({hash:location.hash,vis:document.querySelector('#fframe').getBoundingClientRect().height>300})")
        check('F05b 물은 화면으로 돌아가는 링크를 누르면 그 화면이 다시 불러오지 않고 그대로 있다(적던 글 유지)', o['hash'] == '#/f/stock' and o['vis'] and k.get('keep') == '살아있음' and k.get('q') == '[검수] 적던 검색어', {'o': o, 'k': k})
        await f2.evaluate("document.querySelector('a[href=\"gojue.html#/notes\"]').click()"); await pg.wait_for_timeout(600)
        o = await pg.evaluate("({hash:location.hash,h2:(document.querySelector('#view h2')||{}).innerText||'',nested:[...document.querySelectorAll('iframe')].length})")
        check('F05c 예전 화면 안의 "고래 노트" 같은 링크는 바깥 틀에서 열린다(틀 안에 틀이 생기지 않음)', o['hash'] == '#/notes' and '고래 노트' in o['h2'] and frame_of(pg) is not None and all('gojue.html' not in x.url and 'gorae-ware-next' not in x.url and 'gorae-ware-v2' not in x.url for x in pg.frames if x != pg.main_frame), o)
        await go(pg, '#/c/order'); await pg.click('#q'); await pg.click('#ctx [data-act=noctx]'); await ask(pg, '[검수] 화면 정보 없이 묻기')  # 2026-12-14: 칩은 입력창을 눌렀을 때만 보임
        sent = json.dumps(st['asks'][-1], ensure_ascii=False)
        check('F06 화면 정보(×)를 빼면 질문만 간다', '화면에서 물음' not in sent and '화면 정보 없이 묻기' in sent, sent[:120])
        await pg.click('#side .me'); await pg.wait_for_timeout(300); await pg.click('#mm0'); await wait_ff(pg); await pg.wait_for_timeout(3200)
        f = frame_of(pg); cc = await f.evaluate("!!document.querySelector('[aria-label=\"제어 센터\"]')") if f else False
        check('F07 내 이름 → "화면 설정 · 내 메뉴"로 예전 설정(글자 크게·금액 단위·알림·내 메뉴)이 열린다', cc and (await pg.evaluate("location.hash")).startswith('#/f/'), {'hash': await pg.evaluate("location.hash")})
        fe = [e for e in errs]
        check('F08 1440 기능 화면 오류 없음', not fe, fe[:3]); await c.close()
        c, pg, errs, st = await page(b, 390, 844, path='#/f/tasks'); await wait_ff(pg); await pg.wait_for_timeout(2800)
        f = frame_of(pg)
        r = await pg.evaluate("({top:document.querySelector('.top').getBoundingClientRect().height,sw:document.documentElement.scrollWidth,w:innerWidth})")
        mv = await f.evaluate("(()=>{const m=document.querySelector('#gwMenu'),g=document.querySelector('#goHead'),v=e=>!!e&&e.getBoundingClientRect().width>0&&e.getBoundingClientRect().right<=innerWidth+1;return v(m)})()") if f else False
        lw = await f.evaluate("[document.documentElement.scrollWidth,innerWidth]") if f else [0, 0]
        print('INFO 예전 할 일 화면 안쪽 가로 폭(띄어쓰기 없는 180자 제목 시험 자료):', lw, '· 예전 화면 자체의 특성이라 합격 기준에 넣지 않음', flush=True)
        if mv: await f.click('#gwMenu'); await pg.wait_for_timeout(400)
        opened = await pg.evaluate("document.querySelector('#side').classList.contains('open')")
        check('F09 390 기능 화면은 머리줄이 하나이고 그 머리줄의 메뉴 단추로 왼쪽 메뉴가 열린다', r['top'] == 0 and mv and opened and r['sw'] <= r['w'] + 1 and not errs, {'r': r, '단추': mv, '열림': opened, 'errs': errs[:2]}); await c.close()

        # ── S 기능 46개 전부 열어 보기(틀 안 / 예전 화면 그대로 비교) ──
        for W, H in ((1440, 900), (390, 844)):
            c, pg, errs, st = await page(b, W, H, path='#/f/tasks'); await wait_ff(pg); await pg.wait_for_function("Array.isArray(D.menu)", timeout=20000); await pg.wait_for_timeout(2600)
            keys = await pg.evaluate("D.menu.flatMap(g=>g[1].map(m=>m[0]))"); blank = []; wide = []; outer = []
            for k in keys:
                await go(pg, '#/f/' + k, 420); f = frame_of(pg)
                r = await f.evaluate("({n:(document.querySelector('#view')||{innerText:''}).innerText.trim().length,sw:document.documentElement.scrollWidth,w:innerWidth})") if f else {'n': 0, 'sw': 0, 'w': 0}
                o = await pg.evaluate(OVER)
                if r['n'] < 4: blank.append(k)
                if r['sw'] > r['w'] + 1: wide.append(k)
                if o[0] > o[1] + 1: outer.append(k)
            seam = await pg.evaluate("(()=>{try{const a=getComputedStyle(document.querySelector('#composer')).backgroundColor,d=document.querySelector('#fframe').contentDocument;return a===getComputedStyle(d.body).backgroundColor||a===getComputedStyle(d.querySelector('.main')).backgroundColor}catch(e){return false}})()")
            # 같은 가짜 자료로 예전 화면을 그대로(틀 없이) 열었을 때와 비교: 틀에 넣어서 새로 생긴 빈 화면·오류가 없어야 한다
            p2 = await pg.context.new_page(); e2 = []; p2.on('pageerror', lambda e: e2.append(str(e)[:200]))
            await p2.goto(ROOT + 'gorae-ware.html#/tasks'); await p2.wait_for_timeout(2600); blank0 = []
            for k in keys:
                await p2.evaluate("h=>{location.hash=h}", '#/' + k); await p2.wait_for_timeout(420)
                if await p2.evaluate("(document.querySelector('#view')||{innerText:''}).innerText.trim().length") < 4: blank0.append(k)
            newblank = [k for k in blank if k not in blank0]; newerr = sorted(set(errs) - set(e2))
            print(f'INFO {W} 가짜 자료로는 그려지지 않는 기능(틀과 무관, 예전 화면 그대로도 같음):', blank0, '· 같은 조건의 화면 오류', len(set(e2)), '종', flush=True)
            print(f'INFO {W} 예전 화면 안쪽이 옆으로 넘치는 기능(시험 자료의 띄어쓰기 없는 180자 제목 포함):', wide, flush=True)
            check(f'S01 {W} 기능 {len(keys)}개를 하나씩 모두 틀 안에서 열어 봄: 틀에 넣어서 새로 생긴 빈 화면 0 · 새 오류 0 · 바깥 틀 넘침 0 · 이음매 없음', len(keys) >= 40 and not newblank and not newerr and not outer and seam is True, {'연 수': len(keys), '틀에서만 빈 화면': newblank, '틀에서만 난 오류': newerr[:3], '바깥넘침': outer, '같은 바탕': seam, '그려진 수': len(keys) - len(blank)}); await c.close()

        # ── G 업무 화면 ──
        c, pg, errs, st = await page(b, 1440, 900, path='#/c/order')
        r = await pg.evaluate("(()=>{const t=document.querySelector('#tT'),f=document.querySelector('#view form.qadd'),li=document.querySelector('#view [data-act=tog]'),hid=s=>{const e=f.querySelector(s);return !e||e.getBoundingClientRect().height===0},d=[...document.querySelectorAll('#view details.fd')];return{title:!!t&&t.getBoundingClientRect().height>0,btn:f.querySelector('button').innerText,extraHidden:hid('select')&&hid('textarea')&&hid('.dlab'),formAboveList:!!li&&(f.compareDocumentPosition(li)&4)>0,own:d.map(x=>x.querySelector('summary').innerText.trim().split('\\n')[0]),ownOpen:d.map(x=>x.open),txt:document.querySelector('#view').innerText.includes('[검수] 발주서 보내기')}})()")
        check('G01 업무 화면: 할 일 한 줄 넣기가 제목 바로 아래에 항상 보이고(담당·기한·자세한 내용은 숨김), 담당 정하기는 접혀 있다', r['title'] and r['btn'] == '할 일 넣기' and r['extraHidden'] and r['formAboveList'] and r['txt'] and len(r['own']) == 1 and r['own'][0].startswith('담당') and r['ownOpen'] == [False], r)
        await pg.click('#view [data-act=tog]'); await pg.wait_for_timeout(500)
        tw = await pg.evaluate("(()=>{const t=document.querySelector('#toast');return{shown:!t.hidden,txt:t.innerText,whale:!!t.querySelector('img.tw'),undo:!!t.querySelector('#tundo')}})()")
        check('G01b 할 일을 끝내면 "끝냈어요"와 작은 고래, 되돌리기가 나온다(고래 그림은 끝낸 순간에만)', tw['shown'] and '끝냈어요' in tw['txt'] and tw['whale'] and tw['undo'], tw)
        await pg.click('#tundo'); await pg.wait_for_timeout(500)
        await pg.click('#tT'); await pg.wait_for_timeout(200)
        vis = await pg.evaluate("(()=>{const f=document.querySelector('#view form.qadd'),v=s=>f.querySelector(s).getBoundingClientRect().height>0;return v('select')&&v('textarea')&&v('.dlab')})()")
        await go(pg, '#/c/urgent')
        u = await pg.evaluate("(()=>{const f=document.querySelector('#view form.qadd');return{open:!!f&&f.querySelector('textarea').getBoundingClientRect().height>0,btn:f?f.querySelector('button').innerText:''}})()")
        check('G02 한 줄 칸을 누르면 담당·기한·자세한 내용이 펴지고, 긴급 화면은 처음부터 다 펴져 있다', vis and u['open'] and u['btn'] == '긴급으로 알리기' and not errs, {'펴짐': vis, '긴급': u, 'errs': errs[:2]})
        await go(pg, '#/c/product'); await pg.fill('#tT', '[검수] 적다 만 할 일'); await pg.wait_for_timeout(300)
        await pg.reload(); await pg.wait_for_selector('#app:not([hidden])'); await pg.wait_for_timeout(1000)
        d = await pg.evaluate("(()=>{const f=document.querySelector('#view form.qadd'),t=document.querySelector('#tT');return{val:t?t.value:'',has:!!f&&f.classList.contains('has'),more:!!f&&f.querySelector('textarea').getBoundingClientRect().height>0}})()")
        check('G03 적다 만 글이 있으면 새로고침 뒤에도 그 글이 보이고 나머지 칸도 펴져 있다', d['val'] == '[검수] 적다 만 할 일' and d['has'] and d['more'], d)
        n0 = len(st['calls']); await pg.fill('#tT', '[검수] 빠른 넣기 시험'); await pg.click('#view form.qadd button'); await pg.wait_for_timeout(700)
        sv = [x for x in st['calls'][n0:] if x == 'gw_save_task']; after = await pg.evaluate("({val:document.querySelector('#tT').value,toast:document.querySelector('#toast').innerText})")
        check('G04 한 줄만 적고 넣기를 누르면 저장 요청이 가고 칸이 비워진다', len(sv) == 1 and after['val'] == '' and '할 일에 넣었어요' in after['toast'] and not errs, {'요청': len(sv), 'after': after, 'errs': errs[:2]}); await c.close()

        # ── K 막히지 않게 ──
        c, pg, errs, st = await page(b, 1440, 900)
        await pg.click('#side .me'); await pg.wait_for_timeout(300)
        cl = await pg.evaluate("({link:!!document.querySelector('#mmC'),any:/gorae-ware-classic/.test(document.documentElement.innerHTML)})")
        await pg.click('#mm3'); n0 = len(st['fb'])
        await pg.evaluate("for(let i=0;i<2;i++)window.dispatchEvent(new ErrorEvent('error',{message:'[검수] 시험 오류',filename:location.href}))"); await pg.wait_for_timeout(600)
        got = st['fb'][n0:]; pp = (got[0].get('p') if got else {}) or {}
        check('K01 예전 화면으로 가는 길은 없고, 화면 오류는 이름 없이 자동 보고된다(같은 오류는 한 번만, 실제 서버 규칙의 종류로)', not cl['link'] and not cl['any'] and len(got) == 1 and pp.get('anon') is True and pp.get('kind') == '불편해요' and '시험 오류' in pp.get('body', '') and not pp.get('who'), {'c': cl, '보고수': len(got)}); await c.close()
        c0 = await b.new_context(viewport={'width': 1440, 'height': 900})
        await c0.add_init_script(SESS + ";localStorage.setItem('gw_me',JSON.stringify('%s'));" % ME)
        async def down(route): await route.fulfill(status=500, content_type='application/json', body='{"message":"[검수] 서버 꺼짐"}')
        await c0.route('**/*supabase.co/**', down); await c0.route('**/cdn.jsdelivr.net/**', lambda r: r.abort()); await c0.route('**/api.met.no/**', lambda r: r.abort())
        pg = await c0.new_page(); await pg.goto(ROOT + FILE + '#/home'); await pg.wait_for_selector('#app:not([hidden])', timeout=30000); await pg.wait_for_timeout(1500)
        fbk = await pg.evaluate("({txt:document.querySelector('#view').innerText,btn:[...document.querySelectorAll('#view button')].map(a=>a.innerText)})")
        check('K02 서버가 답하지 않으면 무슨 일인지와 "다시 불러오기"가 보인다', '불러오지 못했어요' in fbk['txt'] and '다시 불러오기' in fbk['btn'], fbk); await c0.close()

        # ── L 일정 한 줄 넣기 ──
        c, pg, errs, st = await page(b, 1440, 900)
        got = await pg.evaluate("(()=>{const T=s=>{const p=parseWhen(s,'2026-12-13');return [p.date,p.time,p.end,p.title].join('|')};return ['내일 오후 3시 수원점 미팅','12월 20일 10시~12시 본사 회의','금요일 종일 워크숍','다음 주 화요일 오전 9시 반 점검','모레 14:30 거래처 통화 1시간','오후 3시부터 5시까지 교육','17일 3시 미팅','12/24 저녁 7시 송년회','점주 간담회','1월 5일 시무식'].map(T)})()")
        want = ['2026-12-14|15:00||수원점 미팅', '2026-12-20|10:00|12:00|본사 회의', '2026-12-18|||워크숍', '2026-12-22|09:30||점검', '2026-12-15|14:30|15:30|거래처 통화', '2026-12-13|15:00|17:00|교육', '2026-12-17|15:00||미팅', '2026-12-24|19:00||송년회', '2026-12-13|||점주 간담회', '2027-01-05|||시무식']
        check('L01 한 줄에서 날짜·시간·제목을 읽는다(내일·요일·월일·오전오후·~까지·몇 시간 10가지)', got == want, [(g, w) for g, w in zip(got, want) if g != w])
        tm = (KST + datetime.timedelta(days=1)).strftime('%Y-%m-%d')
        await pg.fill('#right form.evq input[name=line]', '내일 오후 3시 [검수] 미팅'); await pg.wait_for_timeout(200)
        pv = await pg.evaluate("document.querySelector('#right form.evq .evq-p').innerText")
        await pg.evaluate("drawRight()"); kept = await pg.input_value('#right form.evq input[name=line]')
        ev = {}
        async def grab(route):
            if 'gw_event_save' in route.request.url: ev.update(json.loads(route.request.post_data or '{}'))
            await route.fallback()
        await pg.context.route('**/rest/v1/rpc/gw_event_save', grab)
        await pg.click('#right form.evq button'); await pg.wait_for_timeout(800)
        pp = ev.get('p') or {}
        check('L02 오른쪽 달력 아래 한 줄 칸: 적는 동안 읽은 결과를 보여 주고(다시 그려도 글 유지), 넣으면 그 날짜·시간으로 저장한다', '오후 3시' in pv and '[검수] 미팅' in pv and kept == '내일 오후 3시 [검수] 미팅' and pp.get('at_date') == tm and pp.get('at_time') == '15:00' and pp.get('title') == '[검수] 미팅' and pp.get('owner') == ME and not errs, {'미리보기': pv, '저장': pp, 'errs': errs[:2]})
        await go(pg, '#/day/' + TD); await pg.fill('#view form.evq input[name=line]', '10시~11시 반 [검수] 점검'); await pg.click('#view form.evq button'); await pg.wait_for_timeout(700)
        pp = ev.get('p') or {}
        check('L03 그날 화면의 한 줄 칸은 날짜를 안 적어도 그날로 넣는다', pp.get('at_date') == TD and pp.get('at_time') == '10:00' and pp.get('end_time') == '11:30' and pp.get('title') == '[검수] 점검' and await pg.evaluate("!!document.querySelector('#view form[data-form=event]')"), pp); await c.close()

        # ── M 날씨 ──
        c, pg, errs, st = await page(b, 1440, 900, wx=True)
        await pg.wait_for_timeout(800)
        w = await pg.evaluate("({txt:document.querySelector('#right .wx').innerText,btn:[...document.querySelectorAll('#right .wx button')].map(x=>x.innerText)})")
        n1 = len(st['wx']); await pg.evaluate("weather()"); await pg.wait_for_timeout(500)
        check('M01 위치를 허용하지 않아도 날씨가 보이고(서울 기준, 받은 시각 표시) 다시 받을 수 있다', '3°' in w['txt'] and '서울 기준' in w['txt'] and '받음' in w['txt'] and '최고 8°' in w['txt'] and '내 위치로 바꾸기' in w['btn'] and len(st['wx']) == n1 + 1 and not errs, w); await c.close()

        # ── N 기능 아이콘 ──
        c, pg, errs, st = await page(b, 1440, 900, path='#/all')
        await pg.wait_for_function("Array.isArray(D.menu)", timeout=20000); await pg.wait_for_timeout(400)
        n = await pg.evaluate("(()=>{const cards=[...document.querySelectorAll('#view .fcard')],col=[...document.querySelectorAll('#view .fgh')].map(h=>getComputedStyle(h.nextElementSibling.querySelector('.fi')).color);const f4=document.querySelector('#side .fi4');return{cards:cards.length,withIcon:cards.filter(c=>c.querySelector('.fi svg')).length,groups:col.length,colors:new Set(col).size,f4:!!f4&&f4.getBoundingClientRect().width>0&&new Set([...f4.children].map(i=>getComputedStyle(i).backgroundColor)).size,pins:[...document.querySelectorAll('#side .mymenu .nav')].filter(a=>a.querySelector('.fi svg')).length,total:D.menu.reduce((s,g)=>s+g[1].length,0),sw:[document.documentElement.scrollWidth,innerWidth]}})()")
        check('N01 전체 기능 46개가 모두 색 아이콘과 함께 한 화면에 펼쳐지고(묶음 4개 색이 서로 다름), 왼쪽 메뉴의 전체 기능·내 메뉴에도 색 표시가 있다', n['cards'] == n['total'] and n['withIcon'] == n['total'] and n['groups'] == 4 and n['colors'] == 4 and n['f4'] == 4 and n['pins'] == 4 and n['sw'][0] <= n['sw'][1] + 1 and not errs, n); await c.close()

        # ── O 바깥 에이전트 연결 ──
        seed = {'inbox': [{'id': 7, 'agent_name': '[검수] 듀엣', 'tool': 'gw_card_task', 'args': {'what': '[검수] 에이전트가 올린 일'}, 'note': '', 'status': '대기', 'created_at': TD + 'T00:00:00Z'}]}
        c, pg, errs, st = await page(b, 1440, 900, st=seed, path='#/agent/manage')
        await pg.wait_for_timeout(600)
        a = await pg.evaluate("({side:(document.querySelector('#side a[href=\"#/agent\"] .cnt')||{}).innerText||'',txt:document.querySelector('#view').innerText,special:getComputedStyle(document.querySelector('#side .nav.agent')).backgroundColor!==getComputedStyle(document.querySelector('#side a[href=\"#/board\"]')).backgroundColor})")
        await pg.fill('#agN', '[검수] 새 에이전트'); await pg.click('#view form[data-form=agentnew] button'); await pg.wait_for_selector('#agU'); url = await pg.input_value('#agU'); await pg.click('#ag2'); await pg.wait_for_timeout(300)
        rows = await pg.evaluate("[...document.querySelectorAll('#agc .arow b')].map(e=>e.innerText)")
        await pg.click('#agc [data-act=agtoggle]'); await pg.wait_for_timeout(500)
        offtxt = await pg.evaluate("document.querySelector('#agc .arow small').innerText")
        check('O01 에이전트 메뉴는 따로 눈에 띄고, 연결 주소를 만들면 한 번 보여 주며(MCP 주소), 끄고 켤 수 있다', a['side'] == '1' and a['special'] and '외부 에이전트가 올린 제안 1건' in a['txt'] and '/functions/v1/gw-mcp/gwa_' in url and rows == ['[검수] 새 에이전트'] and '· 꺼짐 ·' in offtxt[:30], {'a': {k: v for k, v in a.items() if k != 'txt'}, 'url': url[-30:], 'rows': rows, 'off': offtxt[:12]})
        n0 = len(st['calls']); await pg.click('#view [data-act=inboxopen]'); await pg.wait_for_timeout(600)
        cd = await pg.evaluate("(()=>{const m=[...document.querySelectorAll('#view .msg.in')].pop();return{hash:location.hash,form:!!m&&!!m.querySelector('form'),val:m?[...m.querySelectorAll('input,textarea')].map(e=>e.value).join('|'):'',src:(CHAT[CHAT.length-1]||{}).src,inbox:(CHAT[CHAT.length-1]||{}).inbox}})()")
        early = [v for v in st['calls'][n0:] if v.startswith(WRITES) or v == 'gw_agent_inbox_decide']
        await pg.evaluate("(()=>{const m=[...document.querySelectorAll('#view .msg.in')].pop(),f=m.querySelector('form');const b=f.querySelector('button.primary,button:not([type=button])');b.click()})()"); await pg.wait_for_timeout(1200)
        dec = st.get('decided', []); wr = [v for v in st['calls'][n0:] if v in ('gw_save_task', 'gw_request_create')]
        await go(pg, '#/agent/manage', 900)
        hs = await pg.evaluate("(()=>{const e=document.querySelector('#agh');return e?e.innerText:''})()")
        check('O03 처리한 제안은 에이전트 화면에 시간순 기록으로 남는다(누가·무엇을·완료)', '제안 처리 기록' in hs and '[검수] 듀엣' in hs and '완료' in hs, hs[:90])
        check('O02 에이전트 제안은 카드로 열릴 뿐이고(그 전에는 서버에 쓰지 않음), 사람이 누르면 실행되고 제안은 "완료"로 돌려준다', cd['hash'] == '#/home' and cd['form'] and '에이전트가 올린 일' in cd['val'] and cd['src'] == '[검수] 듀엣' and cd['inbox'] == 7 and not early and len(wr) == 1 and len(dec) == 1 and dec[0]['p']['status'] == '완료' and dec[0]['p_id'] == 7 and not errs, {'카드': cd, '먼저쓴것': early, '실행': wr, '돌려줌': dec[:1], 'errs': errs[:2]}); await c.close()

        # ── W 고래 하나로 ──
        c, pg, errs, st = await page(b, 1440, 900, engine=True)
        await pg.wait_for_function("(()=>{try{return typeof document.querySelector('#fframe').contentWindow.goraeLocal==='function'&&Array.isArray(D.menu)}catch(e){return false}})()", timeout=40000); await pg.wait_for_timeout(1800)
        n0 = len(st['asks']); await ask(pg, '내 할 일 알려줘', 1500)
        w1 = await pg.evaluate("(()=>{const m=[...document.querySelectorAll('#view .msg.in')].pop();return{txt:m.innerText,go:(m.querySelector('a[href^=\"#/f/\"]')||{getAttribute(){return ''}}).getAttribute('href'),acts:[...m.querySelectorAll('.mact button')].map(b=>(b.innerText.trim()||b.getAttribute('aria-label'))),badge:(document.querySelector('#side .mymenu .nav[href=\"#/f/tasks\"] .cnt')||{}).innerText||'',goHidden:getComputedStyle(document.querySelector('#fframe').contentDocument.querySelector('#goHead')||document.body).display==='none'||!document.querySelector('#fframe').contentDocument.querySelector('#goHead')}})()")
        check('W01 예전 고래의 빠른 답이 같은 대화창에서 나온다(AI를 부르지 않음, 근거·바로 가기·AI로 더 자세히·소리로 듣기)', '열린 할 일' in w1['txt'] and '빠른 답' not in w1['txt'] and len(st['asks']) == n0 and w1['go'] == '#/f/tasks' and 'AI로 더 자세히' in w1['acts'] and '소리로 듣기' in w1['acts'] and w1['badge'] != '', {k: (v[:60] if k == 'txt' else v) for k, v in w1.items()})
        await pg.click('[data-act=regen]'); await pg.wait_for_timeout(1400)
        w2 = await pg.evaluate("[...document.querySelectorAll('#view .msg.in')].pop().innerText")
        check('W02 "AI로 더 자세히"를 누르면 같은 질문을 AI에게 보낸다', len(st['asks']) == n0 + 1 and '열려 있는 할 일은 2개' in w2, w2[:50])
        n1 = len(st['calls']); await ask(pg, '오늘 브리핑', 1500)
        w3 = await pg.evaluate("[...document.querySelectorAll('#view .msg.in')].pop().innerText")
        await ask(pg, '매출 열어줘', 900); h = await pg.evaluate("location.hash")
        check('W03 브리핑도 대화창에서 나오고, "매출 열어줘"는 그 화면을 연다. 예전 화면의 고래 단추는 숨겨 고래가 하나다', '할 일' in w3 and '빠른 답' not in w3 and h == '#/f/sales' and w1['goHidden'] and not errs, {'브리핑': w3[:60], 'hash': h, 'errs': errs[:2]}); await c.close()

        # ── H 일정표 ──
        for W, H in ((1440, 900), (390, 844)):
            c, pg, errs, st = await page(b, W, H)
            if W <= 760: await pg.click('#mbtn'); await pg.wait_for_timeout(300)
            await pg.click("#side a.nav[title^='일정표']"); await pg.wait_for_timeout(900)
            r = await pg.evaluate("(()=>{const d=[...document.querySelectorAll('.xcal a.xd')],t=document.querySelector('.xcal a.xd.td'),g=document.querySelector('.xcal').getBoundingClientRect();return{hash:location.hash,h2:document.querySelector('#view h2').innerText,days:d.length,cols:getComputedStyle(document.querySelector('.xcal')).gridTemplateColumns.split(' ').length,over:d.filter(e=>e.scrollWidth>e.clientWidth+1||e.getBoundingClientRect().right>g.right+1).length,today:t?t.querySelector('b').innerText:'',ev:t?t.querySelectorAll('.xe').length:0,more:t?(t.querySelector('.xmore')||{}).innerText||'':'',due:t?!!t.querySelector('.xdue'):false,label:t?t.getAttribute('aria-label'):'',sw:document.documentElement.scrollWidth,w:innerWidth}})()")
            q = [x for x in st['calls'] if x.startswith('events?') and 'at_date=gte.' + YM + '-01' in x and 'at_date=lte.' + YM + '-%02d' % LAST in x]
            check(f'H01 {W} 일정표 메뉴가 월 달력을 연다: 7칸·날짜 수 맞음·오늘 표시·일정 3개+"더"·할 일 기한', r['hash'] == '#/cal' and r['cols'] == 7 and r['days'] == LAST and r['today'] == str(int(TD[8:])) and r['ev'] == 3 and '+1' in r['more'] and r['due'] and '일정 4개' in r['label'] and bool(q), r)
            check(f'H02 {W} 달력 칸 밖으로 글자·숫자가 나가지 않는다', r['over'] == 0 and r['sw'] <= r['w'] + 1, {'넘친칸': r['over'], 'sw': r['sw']})
            await pg.click("#view a.btn >> text=다음 달"); await pg.wait_for_timeout(700)
            nx = await pg.evaluate("({hash:location.hash,h2:document.querySelector('#view h2').innerText})")
            await pg.click("#view a.btn >> text=이번 달"); await pg.wait_for_timeout(500)
            await pg.click('.xcal a.xd.td'); await pg.wait_for_timeout(700)
            dy = await pg.evaluate("({hash:location.hash,back:!!document.querySelector('#view a[href^=\"#/cal/\"]')})")
            check(f'H03 {W} 달 이동이 되고, 날짜를 누르면 그날 화면으로 가며 거기서 월 전체로 돌아올 수 있다', nx['hash'].startswith('#/cal/') and nx['hash'] != '#/cal/' + YM and dy['hash'] == '#/day/' + TD and dy['back'] and not errs, {'다음달': nx, '그날': dy, 'errs': errs[:2]}); await c.close()
        c, pg, errs, st = await page(b, 1440, 900)
        r = await pg.evaluate("(()=>{const cal=document.querySelector('#right .cal'),p=cal.getBoundingClientRect(),cells=[...cal.querySelectorAll('.cd')];return{n:cells.length,over:cells.filter(e=>{const b=e.getBoundingClientRect();return b.left<p.left-1||b.right>p.right+1||b.top<p.top-1||b.bottom>p.bottom+1||e.scrollWidth>e.clientWidth+1||e.scrollHeight>e.clientHeight+1}).length,hidden:cal.getAttribute('aria-hidden'),tabs:[...document.querySelectorAll('#right .rtabs [role=tab]')].map(e=>e.innerText+':'+e.getAttribute('aria-selected'))}})()")
        await pg.click('#right [data-act=rtabsel][data-t=gorae]'); await pg.wait_for_timeout(300)
        g = await pg.evaluate("({txt:document.querySelector('#right').innerText,sel:document.querySelector('#right [data-t=gorae]').getAttribute('aria-selected')})")
        check('H04 1440 오른쪽 작은 달력 숫자가 틀 밖으로 나가지 않고, 패널 탭(내 일/고래가 한 일)이 바뀐다', r['n'] >= 28 and r['over'] == 0 and r['hidden'] is None and r['tabs'] == ['내 일:true', '고래가 한 일:false'] and g['sel'] == 'true' and '고래가 카드로 할 수 있는 일' in g['txt'], {'r': r})

        # ── I 에이전트 ──
        r = await pg.evaluate("(()=>{const t=GW_AGENT.tools();return{n:t.length,shape:t.every(x=>x.name&&x.description&&x.input_schema&&x.input_schema.type==='object'&&x.risk),names:t.slice(0,4).map(x=>x.name),listen:String(agentListen).replace(/\\s+/g,' ').slice(0,40),sub:/channel\\(['\"]agent-cmd/.test(document.documentElement.innerHTML)}})()")
        check('I01 바깥 명령 수신은 꺼져 있고, 고래 도구 목록이 MCP 형식으로 나온다', r['n'] >= 20 and r['shape'] and 'return' in r['listen'] and not r['sub'], r)
        n0 = len(st['calls'])
        pr = await pg.evaluate("GW_AGENT.propose('gw_card_task',{what:'[검수] 에이전트가 제안한 일'},'[검수] 바깥 에이전트')"); await pg.wait_for_timeout(500)
        r = await pg.evaluate("(()=>{const m=[...document.querySelectorAll('#view .msg.in')].pop();return{card:!!m&&!!m.querySelector('form'),val:m?[...m.querySelectorAll('input,textarea')].map(e=>e.value).join('|'):'',bad:GW_AGENT.propose('gw_없는도구',{}).ok}})()")
        wrote = [x for x in st['calls'][n0:] if x.startswith(WRITES)]
        check('I02 에이전트 제안은 확인 카드로만 올라오고 사람이 누르기 전에는 서버에 아무것도 쓰지 않는다', pr.get('ok') and pr.get('card') and r['card'] and '에이전트가 제안한 일' in r['val'] and r['bad'] is False and not wrote, {'제안': pr, '쓴요청': wrote})
        await go(pg, '#/agent/manage')
        a = await pg.evaluate("(()=>({h2:document.querySelector('#view h2').innerText,tiles:document.querySelectorAll('#view .stat3 > *').length,tools:document.querySelectorAll('#view .agrid .arow').length,want:Object.keys(KIND).length+Object.keys(ACTX).length,wait:document.querySelector('#view .stat3 b').innerText,side:(document.querySelector('#side a[href=\"#/agent\"] .cnt')||{}).innerText||'',off:document.querySelector('#agc').innerText,form:!!document.querySelector('#agN')}))()")
        check('I04 고래 AI 에이전트 화면: 맡길 수 있는 일 전부(카드 정의 수와 같음)·기다리는 카드 수·바깥 에이전트 연결 칸', a['h2'] == '고래 AI 에이전트' and a['tiles'] == 3 and a['tools'] == a['want'] and a['want'] >= 20 and a['wait'] == '1' and a['side'] == '1' and 'MCP' in a['off'] and a['form'], {k: v for k, v in a.items() if k != 'off'})
        n1 = len(st['calls']); await pg.click('#view .agrid .arow[data-n=notice]'); await pg.wait_for_timeout(500)
        a2 = await pg.evaluate("(()=>{const m=[...document.querySelectorAll('#view .msg.in')].pop();return{hash:location.hash,form:!!m&&!!m.querySelector('form'),src:(CHAT[CHAT.length-1]||{}).src||''}})()")
        wrote2 = [x for x in st['calls'][n1:] if x.startswith(WRITES)]
        check('I05 에이전트 화면에서 일을 고르면 대화에 확인 카드가 열리고, 누르기 전에는 서버에 쓰지 않는다', a2['hash'] == '#/home' and a2['form'] and a2['src'] == '' and not wrote2, {'a': a2, '쓴요청': wrote2})
        nm = await pg.evaluate("[...document.querySelectorAll('#side button,#side a,.top button,#composer button,#view button,#right button')].filter(e=>e.getBoundingClientRect().width>0&&!(e.innerText.trim()||e.getAttribute('aria-label')||e.title)).length")
        check('I03 보이는 단추·링크에 모두 이름이 있다(읽어 주는 프로그램용)', nm == 0 and not errs, {'이름없음': nm, 'errs': errs[:2]}); await c.close()
        # ── S 뜻으로 찾기: 질문과 뜻이 비슷한 사내 글을 찾아 AI에게 참고 자료로 같이 보낸다 ──
        c, pg, errs, st = await page(b, 1440, 900, ai2='claude'); await ask(pg, '계산대 종이가 다 떨어졌어요 어떻게 해요', 1500)
        s1 = await pg.evaluate("[...document.querySelectorAll('#view .msg')].pop().innerText.replace(/\\s+/g,' ')"); b1 = (st['asks'] or [{}])[-1]; f1 = b1.get('files') or []; lk1 = await pg.evaluate("[...[...document.querySelectorAll('#view .msg')].pop().querySelectorAll('.msrc a')].map(a=>a.getAttribute('href'))")
        check('S01 질문과 낱말은 달라도 뜻이 비슷한 고래 노트가 있으면: 그 글을 참고 자료로 AI에게 같이 보내고, 답 아래 "읽은 자료"에 어느 글인지 적고 누르면 그 화면(고래 노트)이 열린다', len(st.get('know', [])) == 1 and st['know'][0].get('p_q') == '계산대 종이가 다 떨어졌어요 어떻게 해요' and len(f1) == 1 and '뜻이 비슷한 글' in f1[0]['name'] and '감열지 롤을 갈아 끼운다' in f1[0]['text'] and '[고래 노트]' in f1[0]['text'] and '읽은 자료' not in s1 and lk1 == [] and not errs, {'찾기 요청': st.get('know'), '같이 보낸 자료': [x['name'] for x in f1], '답 아래': s1[-120:], '읽은 자료 링크': lk1})
        await ask(pg, '오늘 점심 뭐 먹을까요', 1500); s2 = await pg.evaluate("[...document.querySelectorAll('#view .msg')].pop().innerText.replace(/\\s+/g,' ')"); b2 = st['asks'][-1]
        check('S02 비슷한 글이 없으면: 아무것도 덧붙이지 않고 그대로 묻는다(꾸며낸 참고 자료 없음)', len(st['know']) == 2 and not b2.get('files') and '고래 노트 "' not in s2 and not errs, {'같이 보낸 자료': b2.get('files'), '답 아래': s2[-100:]}); await c.close()
        # ── T 작은 편의 기능: 답 다듬기, ↑로 방금 질문, 단축키 안내, 맨 아래로 ──
        c, pg, errs, st = await page(b, 1440, 900, ai2='claude'); await ask(pg, '할 일 알려줘', 1300)
        tb = await pg.evaluate("[...document.querySelectorAll('#view .msg')].pop().querySelectorAll('[data-act=refine]').length")
        await pg.click('[data-act=refine][data-k=short]'); await pg.wait_for_timeout(1300)
        t1 = await pg.evaluate("({n:document.querySelectorAll('#view .msg.meq').length,u:[...document.querySelectorAll('#view .msg.meq')].pop().innerText.trim(),old:[...document.querySelectorAll('#view .msg')].slice(0,-1).reduce((a,m)=>a+m.querySelectorAll('[data-act=refine]').length,0)})"); a1 = st['asks'][-1]
        check('T01 마지막 AI 답 아래에 "더 짧게·더 자세히"가 있고, 누르면 방금 답을 줄여 달라는 말이 앞 대화와 함께 AI에게 간다(예전 답에는 단추가 안 남음)', tb == 2 and t1['n'] == 2 and t1['u'] == '방금 답을 핵심만 남겨 절반 길이로 줄여 줘' and a1.get('q') == t1['u'] and any('Claude가 답했어요' in str(h.get('content')) for h in a1.get('history') or []) and t1['old'] == 0 and not errs, {'단추': tb, '보낸 말': a1.get('q'), '앞 대화 수': len(a1.get('history') or []), '예전 답 단추': t1['old']})
        await pg.focus('#q'); await pg.keyboard.press('ArrowUp'); v1 = await pg.input_value('#q'); await pg.fill('#q', '적는 중'); await pg.keyboard.press('ArrowUp'); v2 = await pg.input_value('#q'); await pg.fill('#q', '')
        check('T02 빈 입력 칸에서 ↑를 누르면 방금 보낸 질문이 다시 들어오고, 적는 중일 때는 건드리지 않는다', v1 == '방금 답을 핵심만 남겨 절반 길이로 줄여 줘' and v2 == '적는 중', {'빈 칸에서': v1, '적는 중': v2})
        await pg.keyboard.press('Control+/'); await pg.wait_for_timeout(300); k1 = await pg.evaluate("({n:document.querySelectorAll('#dlg .kys div').length,t:(document.querySelector('#dlg h2')||{}).innerText||''})"); await pg.click('#kyX'); k2 = await pg.evaluate("document.getElementById('dlg').innerHTML.length")
        await pg.keyboard.press('Control+k'); await pg.wait_for_timeout(300); await pg.fill('#palq', '단축키'); await pg.wait_for_timeout(300); await pg.keyboard.press('ArrowDown'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(300); k3 = await pg.evaluate("document.querySelectorAll('#dlg .kys div').length"); await pg.click('#kyX')
        check('T03 Ctrl+/ 를 누르면 단축키 안내(7줄)가 뜨고 닫기로 닫힌다. 찾기 창에서 "단축키"로도 열린다', k1['n'] == 7 and '자판으로 빨리 하기' in k1['t'] and k2 == 0 and k3 == 7 and not errs, {**k1, '닫은 뒤': k2, '찾기 창에서': k3})
        await pg.evaluate("(()=>{for(let i=0;i<40;i++){CHAT.push({role:'user',text:'[검수] 긴 대화 '+i});CHAT.push({role:'gorae',text:'[검수] 답 '+i+' 입니다. 줄을 채우는 글입니다.',ai:true})}draw()})()"); await pg.wait_for_timeout(500)
        await pg.evaluate("window.scrollTo(0,0)"); await pg.wait_for_timeout(500); b1 = await pg.evaluate("({hid:document.getElementById('tobtm').hidden,left:document.documentElement.scrollHeight-innerHeight-scrollY})")
        await pg.click('#tobtm'); await pg.wait_for_timeout(1200); b2 = await pg.evaluate("({hid:document.getElementById('tobtm').hidden,left:Math.round(document.documentElement.scrollHeight-innerHeight-scrollY)})")
        await pg.evaluate("window.scrollTo(0,0)"); await pg.wait_for_timeout(300); await go(pg, '#/now', 900); b3 = await pg.evaluate("document.getElementById('tobtm').hidden")
        check('T04 긴 대화를 위로 올려 읽을 때만 "맨 아래로" 단추가 보이고, 누르면 최신 답으로 내려가며 단추가 사라진다. 다른 화면에서는 안 보인다', b1['hid'] is False and b1['left'] > 600 and b2['hid'] is True and b2['left'] < 80 and b3 is True and not errs, {'위에서': b1, '누른 뒤': b2, '다른 화면': b3, 'errs': errs[:2]}); await c.close()
        # ── U 자주 쓰는 말 · 고쳐 쓰기 · 대화 전체 복사 · 선택한 부분 더 물어보기 ──
        c, pg, errs, st = await page(b, 1440, 900, ai2='claude'); await c.grant_permissions(['clipboard-read', 'clipboard-write']); await ask(pg, '이번 주 발주 현황 알려줘', 1300)
        u0 = await pg.evaluate("[...document.querySelectorAll('#view .uact button')].map(b=>b.innerText.trim())")
        await pg.click('[data-act=favq]'); await pg.wait_for_timeout(300)
        u1 = await pg.evaluate("({b:[...document.querySelectorAll('#view .uact button')].map(b=>b.innerText.trim()),s:JSON.parse(localStorage.getItem('gw_favq')||'[]')})")
        await pg.click('[data-act=qedit]'); v = await pg.input_value('#q'); await pg.fill('#q', '')
        check('U01 내 마지막 질문 아래에 "자주 쓰는 말에 넣기·고쳐 쓰기"가 있다. 넣으면 이 기기에 저장되고 단추가 "빼기"로 바뀐다. 고쳐 쓰기는 질문을 입력 칸으로 가져온다', u0 == ['자주 쓰는 말에 넣기', '고쳐 쓰기'] and u1['b'][0] == '자주 쓰는 말에서 빼기' and u1['s'] == ['이번 주 발주 현황 알려줘'] and v == '이번 주 발주 현황 알려줘' and not errs, {'처음': u0, '넣은 뒤': u1, '고쳐 쓰기': v})
        await pg.click('#plusBtn'); await pg.wait_for_timeout(200); await pg.click('[data-act=chatcopy]'); await pg.wait_for_timeout(400); clip = await pg.evaluate("navigator.clipboard.readText()")
        check('U02 + 메뉴의 "대화 전체 복사": 지금 대화가 "질문: … / 고래: …" 글로 복사된다', clip.startswith('질문: 이번 주 발주 현황 알려줘') and '고래: [검수] Claude가 답했어요' in clip and not errs, {'복사된 글': clip[:120]})
        await pg.evaluate("(()=>{const m=[...document.querySelectorAll('#view .msg:not(.meq)')].pop(),w=document.createTreeWalker(m,NodeFilter.SHOW_TEXT);let n;while((n=w.nextNode())){const k=n.textContent.indexOf('열려 있는 할 일은 2개');if(k>=0){const r=document.createRange();r.setStart(n,k);r.setEnd(n,k+13);const s=getSelection();s.removeAllRanges();s.addRange(r);return}}})()"); await pg.wait_for_timeout(600)
        q1 = await pg.evaluate("({hid:document.getElementById('qsel').hidden,sel:String(getSelection())})"); await pg.click('#qsel'); await pg.wait_for_timeout(200); qv = await pg.input_value('#q'); q2 = await pg.evaluate("document.getElementById('qsel').hidden"); await pg.fill('#q', '')
        await pg.evaluate("(()=>{const m=document.querySelector('#view .msg.meq'),r=document.createRange();r.selectNodeContents(m);const s=getSelection();s.removeAllRanges();s.addRange(r)})()"); await pg.wait_for_timeout(600); q3 = await pg.evaluate("document.getElementById('qsel').hidden"); await pg.evaluate("getSelection().removeAllRanges()")
        check('U03 고래 답에서 글을 고르면 "선택한 부분 더 물어보기"가 뜨고, 누르면 그 부분을 따옴표로 넣은 질문이 입력 칸에 준비된다. 내 질문을 고를 때는 안 뜬다', q1['hid'] is False and qv == '"' + q1['sel'] + '" 이 부분을 더 자세히 알려줘' and '열려 있는 할 일은 2개' in qv and q2 is True and q3 is True and not errs, {'고른 글': q1['sel'], '입력 칸': qv, '누른 뒤 숨김': q2, '내 질문 고름': q3})
        await pg.evaluate("(()=>{CHAT.length=0;history.replaceState(history.state,'','#/home');draw()})()"); await pg.wait_for_timeout(500)
        ch = await pg.evaluate("[...document.querySelectorAll('#below .chipb')].map(b=>b.innerText.trim())"); n0 = len(st['asks'])
        await pg.click('#below .chipb >> nth=' + str(next((i for i, t in enumerate(ch) if t.startswith('★')), 0))); await pg.wait_for_timeout(1300)
        sent = st['asks'][-1].get('q') if len(st['asks']) > n0 else None
        await pg.keyboard.press('Control+k'); await pg.wait_for_timeout(300); await pg.fill('#palq', '발주 현황'); await pg.wait_for_timeout(300); pl = await pg.evaluate("document.getElementById('pal').innerText.replace(/\\s+/g,' ')"); await pg.fill('#palq', '자주 쓰는 말 정리'); await pg.wait_for_timeout(300); await pg.keyboard.press('ArrowDown'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(300)
        fv = await pg.evaluate("[...document.querySelectorAll('#dlg .favt')].map(b=>b.innerText.trim())"); await pg.click('#dlg [data-act=favdel]'); await pg.wait_for_timeout(300); fv2 = await pg.evaluate("({n:document.querySelectorAll('#dlg .favt').length,s:JSON.parse(localStorage.getItem('gw_favq')||'[]'),t:document.getElementById('dlg').innerText})"); await pg.click('#fvX')
        check('U04 넣어 둔 말은 첫 화면 단추(★)와 찾기 창에 뜨고, 누르면 그 말이 그대로 고래에게 간다. "자주 쓰는 말 정리"에서 지우면 저장에서도 빠진다', any(t.startswith('★ 이번 주 발주 현황') for t in ch) and sent == '이번 주 발주 현황 알려줘' and '자주 쓰는 말' in pl and fv == ['이번 주 발주 현황 알려줘'] and fv2['n'] == 0 and fv2['s'] == [] and '아직 넣어 둔 말이 없어요' in fv2['t'] and not errs, {'첫 화면 단추': ch, '보낸 말': sent, '정리 창': fv, '지운 뒤': fv2['s'], 'errs': errs[:2]}); await c.close()
        # ── W "/" 메뉴(자주 쓰는 말·바로 하기) ──
        c, pg, errs, st = await page(b, 1440, 900, ai2='claude', extra="localStorage.setItem('gw_favq',JSON.stringify(['[검수] 오늘 들어온 발주 정리해줘']));")
        await pg.focus('#q'); await pg.keyboard.type('/'); await pg.wait_for_timeout(300)
        w1 = await pg.evaluate("({hid:document.getElementById('slash').hidden,it:[...document.querySelectorAll('#slash button')].map(b=>b.innerText.replace(/\\s+/g,' ').trim()),box:(()=>{const r=document.getElementById('slash').getBoundingClientRect(),a=document.getElementById('ask').getBoundingClientRect();return {in:r.top>=0&&r.bottom<=innerHeight&&r.left>=0&&r.right<=innerWidth,cover:!(r.bottom<=a.top+1||r.top>=a.bottom-1)}})()})")
        await pg.keyboard.type('현'); await pg.wait_for_timeout(300); w2 = await pg.evaluate("[...document.querySelectorAll('#slash button')].map(b=>b.querySelector('b').innerText)")
        await pg.keyboard.press('Enter'); await pg.wait_for_timeout(700); w3 = await pg.evaluate("({h:location.hash,q:document.getElementById('q').value,hid:document.getElementById('slash').hidden})")
        check('W01 입력 칸 맨 앞에 / 를 치면 자주 쓰는 말(★)과 바로 하기 목록이 화면 안에(입력 칸을 가리지 않고) 뜬다. 글자를 더 치면 걸러지고 Enter로 고르면 그 일이 된다(/현 → 지금 현황 열림). 고른 뒤 입력 칸은 비워진다', w1['hid'] is False and w1['box'] == {'in': True, 'cover': False} and w1['it'][0].startswith('★') and '[검수] 오늘 들어온 발주 정리해줘' in w1['it'][0] and len(w1['it']) == 9 and '/아침 아침 한 장 열기' in w1['it'] and w2 == ['/현황'] and w3['h'] == '#/now' and w3['q'] == '' and w3['hid'] is True and len(st.get('asks', [])) == 0 and not errs, {'목록': w1['it'], '걸러진 뒤': w2, '고른 뒤': w3})
        await go(pg, '#/home', 600); await pg.focus('#q'); await pg.keyboard.type('/'); await pg.wait_for_timeout(300); await pg.keyboard.press('Escape'); await pg.wait_for_timeout(200)
        w4 = await pg.evaluate("({hid:document.getElementById('slash').hidden,q:document.getElementById('q').value})"); await pg.fill('#q', ''); await pg.keyboard.type('/'); await pg.wait_for_timeout(300)
        await pg.click('#slash button >> nth=0'); await pg.wait_for_timeout(1300); w5 = (st.get('asks') or [{}])[-1].get('q')
        await pg.fill('#q', '/할일'); await pg.wait_for_timeout(300); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(300); w6 = await pg.input_value('#q'); await pg.fill('#q', '할 일 / 공지'); await pg.wait_for_timeout(300); w7 = await pg.evaluate("document.getElementById('slash').hidden")
        check('W02 Esc로 닫으면 적던 글은 그대로 남는다. 자주 쓰는 말을 누르면 그 말이 고래에게 가고, /할일은 "할 일로 넣어줘: "를 입력 칸에 준비한다. 글 가운데의 / 에는 목록이 안 뜬다', w4 == {'hid': True, 'q': '/'} and w5 == '[검수] 오늘 들어온 발주 정리해줘' and w6 == '할 일로 넣어줘: ' and w7 is True and not errs, {'Esc 뒤': w4, '보낸 말': w5, '/할일': w6, '글 가운데 /': w7, 'errs': errs[:2]}); await c.close()
        # ── X 고래 자료함: 낱말로 못 찾아도 뜻이 비슷한 글을 보여 준다 ──
        c, pg, errs, st = await page(b, 1440, 900); await go(pg, '#/f/kb', 2600); f = frame_of(pg); await f.wait_for_selector('#kbq', timeout=20000)
        x0 = await f.evaluate("document.body.innerText.includes('자료함 AI 답변')")
        await f.fill('#kbq', '계산대 종이가 떨어졌어요'); await f.click('#kbGo'); await f.wait_for_timeout(900)
        x1 = await f.evaluate("({t:document.getElementById('kbRes').innerText.replace(/\\s+/g,' '),rows:document.querySelectorAll('#kbSem .row').length,links:document.querySelectorAll('#kbSem a.row').length})")
        await f.fill('#kbq', '정산은 어떻게 하나요'); await f.click('#kbGo'); await f.wait_for_timeout(900)
        x2 = await f.evaluate("({t:document.getElementById('kbRes').innerText.replace(/\\s+/g,' '),href:[...document.querySelectorAll('#kbSem a.row')].map(a=>a.getAttribute('href'))})")
        await f.fill('#kbq', '오늘 점심'); await f.click('#kbGo'); await f.wait_for_timeout(900); x3 = await f.evaluate("document.getElementById('kbRes').innerText.replace(/\\s+/g,' ')")
        check('X01 고래 자료함 찾기: 낱말로는 0건이어도 뜻이 비슷한 글이 있으면 "뜻이 비슷한 글"로 보여 준다(자료는 눌러서 열림, 노트는 글만). 비슷한 글도 없으면 "찾은 게 없어요". 낡은 "개발 예정 · 자료함 AI 답변" 안내는 없어졌다', x0 is False and '뜻이 비슷한 글' in x1['t'] and '[검수] 영수증 용지 교체' in x1['t'] and '찾은 게 없어요' not in x1['t'] and x1['rows'] == 1 and x1['links'] == 0 and x2['href'] == ['#/kb/7'] and '[검수] 10월 정산 안내' in x2['t'] and '찾은 게 없어요' in x3 and not errs, {'종이': x1, '정산': x2, '점심': x3[:60], 'errs': errs[:2]}); await c.close()
        # ── Q Claude 판 함수(gw-gorae2)와 예전 함수(gw-gorae) 사이 넘겨 주기 ──
        c, pg, errs, st = await page(b, 1440, 900, ai2='claude'); await ask(pg, '할 일 알려줘', 1300)
        t1 = await pg.evaluate("[...document.querySelectorAll('#view .msg')].pop().innerText.replace(/\\s+/g,' ')")
        check('Q01 Claude 키가 있을 때: Claude 판 함수 한 번만 부르고, 답 아래에 "답한 AI Claude Haiku 5.5"가 보인다', 'Claude가 답했어요' in t1 and '답한 AI' not in t1 and st['ai_fns'] == ['gw-gorae2'] and not errs, {'답': t1[:160], '부른 함수': st['ai_fns']}); await c.close()
        c, pg, errs, st = await page(b, 1440, 900, ai2='nokey'); await ask(pg, '할 일 알려줘', 1300); await ask(pg, '한 번 더', 1300)
        t2 = await pg.evaluate("[...document.querySelectorAll('#view .msg')].pop().innerText.replace(/\\s+/g,' ')")
        check('Q02 Claude 키가 없을 때: 첫 질문만 Claude 판 함수와 흐르는 답 함수(꺼짐)에 들렀다가 예전 함수로 답하고, 그 뒤 10분은 예전 함수로 바로 간다(답은 끊기지 않음)', '열려 있는 할 일은 2개' in t2 and st['ai_fns'] == ['gw-gorae2', 'gw-gorae-flow', 'gw-gorae', 'gw-gorae'] and len(st['asks']) == 2 and not errs, {'부른 함수': st['ai_fns'], '답': t2[:100]}); await c.close()
        for mode in ('broken', 'down'):
            c, pg, errs, st = await page(b, 1440, 900, ai2=mode); await ask(pg, '할 일 알려줘', 1300)
            t3 = await pg.evaluate("[...document.querySelectorAll('#view .msg')].pop().innerText.replace(/\\s+/g,' ')")
            check(f'Q03 Claude 판 함수가 {"Claude 실패를 알려 올 때" if mode == "broken" else "아예 응답하지 못할 때(503)"}: 같은 질문을 예전 함수에 다시 물어 답한다', '열려 있는 할 일은 2개' in t3 and st['ai_fns'][:3] == ['gw-gorae2', 'gw-gorae-flow', 'gw-gorae'] and not errs, {'부른 함수': st['ai_fns'], '답': t3[:100]}); await c.close()
        # ── P 5차(12.13 사용자 지적): 메뉴를 접어도 적는 칸이 보인다 · 머리줄 겹침 · 번개 색칠 · 낱말 · 환율 ──
        c, pg, errs, st = await page(b, 1512, 945, path='#/all', extra="localStorage.setItem('gw_sideoff','true');", fx=True); await pg.wait_for_timeout(900)
        VIS = "(sel)=>[...document.querySelectorAll(sel)].map(e=>{const r=e.getBoundingClientRect();return [Math.round(r.width),Math.round(r.height),getComputedStyle(e).display]})"
        r1 = await pg.evaluate(VIS, '#right form.evq input[name=line]')
        await pg.fill('#right form.evq input[name=line]', '내일 오후 3시 [검수] 접은 메뉴 일정'); await pg.click('#right form.evq button'); await pg.wait_for_timeout(700)
        sent = [x for x in st['calls'] if x == 'gw_event_save']
        hid = {}
        for h_ in ('#/c/order', '#/cal', '#/day/' + TD, '#/board', '#/contacts', '#/help', '#/files', '#/agent', '#/agent/manage'):
            await go(pg, h_, 500); z = await pg.evaluate("[...document.querySelectorAll('#view .grow, #right .grow')].filter(e=>getComputedStyle(e).display==='none'||e.getBoundingClientRect().width<40).map(e=>e.name||e.id||e.placeholder||e.className)")
            if z: hid[h_] = z
        check('P01 1512 왼쪽 메뉴를 접은 상태: 오른쪽 "일정 한 줄로 넣기"에 적는 칸이 보이고(폭 120px 이상) 실제로 넣어진다. 다른 화면의 넓은 입력 칸도 하나도 숨지 않는다', len(r1) == 1 and r1[0][0] >= 120 and r1[0][2] != 'none' and len(sent) == 1 and not hid and not errs, {'칸': r1, '보낸 일정': len(sent), '숨은 칸': hid, 'errs': errs[:2]})
        await go(pg, '#/all', 500)
        fxs = await pg.evaluate("(()=>{const f=document.querySelector('#right #fx');return f?{t:f.innerText.replace(/\\s+/g,' '),n:f.querySelectorAll('.fxg>div').length}:null})()")
        check('P02 환율 칸: 달러·유로·100엔·파운드·위안을 원으로, 받은 날짜와 "하루 한 번·실시간 아님"을 적는다(무료 공개 자료 한 곳만 부름)', bool(fxs) and fxs['n'] == 5 and '1,325.5원' in fxs['t'] and '1,434.2원' in fxs['t'] and '822.3원' in fxs['t'] and '12.11 기준' in fxs['t'] and '실시간' in fxs['t'] and len(st.get('fx', [])) >= 1 and all('frankfurter' in u for u in st['fx']), {'글': (fxs or {}).get('t', '')[:200], '부른 곳': st.get('fx', [])[:2]})
        n0 = len(st['asks']); await go(pg, '#/home', 400); await ask(pg, '3만 달러면 원화로 얼마야?', 900)
        ans = await pg.evaluate("[...document.querySelectorAll('#view .msg')].pop().innerText.replace(/\\s+/g,' ')")
        check('P03 "3만 달러면 얼마" 같은 환율 물음은 AI를 부르지 않고 받은 값으로 바로 답하고, 기준 날짜와 실제 은행 값과 다르다는 말을 붙인다', '39,765,000원' in ans and '12.11' in ans and '은행' in ans and len(st['asks']) == n0, {'답': ans[:200], 'AI 호출': len(st['asks']) - n0})
        ic = await pg.evaluate("(()=>{const a=document.querySelector('.side .nav.agent svg');const cs=getComputedStyle(a);return [cs.fill,cs.color]})()")
        check('P04 고래 AI 에이전트 번개는 속이 채워져 있다(글자색과 같은 색)', ic[0] not in ('none', '') and ic[0] == ic[1], ic)
        await go(pg, '#/all', 500); gt = await pg.evaluate("[...document.querySelectorAll('#view .fgh')].map(e=>e.innerText.replace(/\\s+/g,' ').trim())"); await go(pg, '#/agent/manage', 600); at = await pg.evaluate("document.querySelector('#view').innerText")
        check('P05 낱말: "바깥 소통" → "대외 협력", "바깥 에이전트" → "외부 에이전트"(화면에 "바깥"이 없다)', any('대외 협력' in x for x in gt) and not any('바깥' in x for x in gt) and '외부 에이전트 연결' in at and '바깥' not in at, {'묶음': gt})
        await go(pg, '#/all', 500); await pg.evaluate("window.scrollTo(0,400)"); await pg.wait_for_timeout(250)
        tb = await pg.evaluate("getComputedStyle(document.querySelector('.top')).backgroundColor"); await c.close()
        c, pg, errs, st = await page(b, 390, 844, path='#/all'); await pg.wait_for_timeout(700); await pg.evaluate("window.scrollTo(0,500)"); await pg.wait_for_timeout(250)
        tm = await pg.evaluate("(()=>{const t=document.querySelector('.top'),r=t.getBoundingClientRect();const el=document.elementFromPoint(120,Math.round(r.top+r.height/2));return [getComputedStyle(t).backgroundColor,!!(el&&el.closest('.top'))]})()")
        await go(pg, '#/home', 400); th = await pg.evaluate("getComputedStyle(document.querySelector('.top')).backgroundColor")
        check('P06 내려 읽을 때 머리줄 아래로 글이 비쳐 겹치지 않는다(머리줄 바탕이 채워짐, PC·휴대폰). 빈 첫 화면만 투명', tb not in ('rgba(0, 0, 0, 0)', 'transparent') and tm[0] not in ('rgba(0, 0, 0, 0)', 'transparent') and tm[1] and th in ('rgba(0, 0, 0, 0)', 'transparent') and not errs, {'PC': tb, '휴대폰': tm, '빈 첫 화면': th}); await c.close()

        # ── R 6차(12.13): 소리로 읽기·말로 주고받기 · 점검 전용 주소 · 날씨에 맞춘 홍보 문구 ──
        VOX = """window.__utt=[];window.__srStarts=0;window.__cancel=0;
        window.SpeechSynthesisUtterance=class{constructor(t){this.text=t}};
        Object.defineProperty(window,'speechSynthesis',{configurable:true,value:{speaking:false,getVoices:()=>[{name:'Microsoft Heami',lang:'ko-KR'},{name:'Google 한국의',lang:'ko-KR'},{name:'English',lang:'en-US'}],cancel(){this.speaking=false;window.__cancel++},speak(u){this.speaking=true;window.__utt.push({t:u.text,v:u.voice&&u.voice.name,lang:u.lang});setTimeout(()=>{this.speaking=false;u.onend&&u.onend()},25)}}});
        window.SpeechRecognition=class{constructor(){window.__sr=this}start(){window.__srStarts++;this.on=true}stop(){if(!this.on)return;this.on=false;setTimeout(()=>this.onend&&this.onend(),10)}};"""
        SAYFIN = "(t)=>{window.__sr.onresult({results:[Object.assign([{transcript:t}],{isFinal:true})]})}"
        c, pg, errs, st = await page(b, 1440, 900, extra=VOX); await pg.wait_for_timeout(300)
        LONG = ' '.join(f'[검수] {i}번째 문장은 환율 1,325.5원처럼 소수점이 있어도 끊기지 않아야 해요.' for i in range(1, 41))
        await pg.evaluate("t=>say(t)", LONG); await pg.wait_for_timeout(2600)
        u = await pg.evaluate("window.__utt")
        tot = sum(len(x['t']) for x in u)
        check('R01 소리로 읽기: 1,700자 넘는 답을 문장 단위로 나눠 끝까지 읽는다(예전에는 800자에서 잘림). 소수점에서는 끊지 않고, 한국어 목소리를 고른다', len(u) == 40 and tot >= 1700 and all('1,325.5원' in x['t'] for x in u) and all(x['v'] == 'Google 한국의' and x['lang'] == 'ko-KR' for x in u) and max(len(x['t']) for x in u) <= 200 and not errs, {'조각': len(u), '글자': tot, '원문': len(LONG), '목소리': u[0]['v'] if u else None, '가장 긴 조각': max([len(x['t']) for x in u] or [0])})
        await pg.evaluate("t=>{window.__utt=[];say(t);setTimeout(()=>say(t),60)}", LONG); await pg.wait_for_timeout(900)
        u2 = await pg.evaluate("[window.__utt.length,SAYON]")
        check('R02 읽는 중에 읽기 단추를 다시 누르면 멈춘다', 0 < u2[0] < 6 and u2[1] is False, u2)
        m0 = await pg.evaluate("(()=>{document.getElementById('plusBtn').click();const v=document.getElementById('pmVoice');return [v.hidden,v.innerText.replace(/\\s+/g,' '),v.getAttribute('aria-pressed')]})()")
        await pg.click('#pmVoice'); await pg.wait_for_timeout(300)
        m1 = await pg.evaluate("(()=>{const on=(JSON.parse(localStorage.getItem('gw_os')||'{}')).voice;document.getElementById('plusBtn').click();const v=document.getElementById('pmVoice');const r=[on,v.innerText.replace(/\\s+/g,' '),v.getAttribute('aria-pressed'),document.getElementById('toast').innerText];document.getElementById('plusBtn').click();return r})()")
        check('R03 입력창 + 메뉴에 "말로 주고받기" 켜기/끄기가 있고, 누르면 이 기기에 저장된다', m0[0] is False and '말로 주고받기 켜기' in m0[1] and m0[2] == 'false' and m1[0] is True and '말로 주고받기 끄기' in m1[1] and m1[2] == 'true' and '켰어요' in m1[3], {'전': m0, '후': m1})
        await pg.evaluate("window.__utt=[];window.__srStarts=0"); await pg.click('#micBtn'); await pg.wait_for_timeout(150)
        await pg.evaluate(SAYFIN, '할 일 알려줘'); await pg.wait_for_timeout(700)
        early = len(st['asks'])
        await pg.wait_for_timeout(3600)
        v = await pg.evaluate("({utt:window.__utt.map(x=>x.t),starts:window.__srStarts,q:document.getElementById('q').value,msgs:[...document.querySelectorAll('#view .msg')].length,rec:!!REC})")
        check('R04 말로 주고받기 켬: 말이 끝나고 1.6초 조용하면 저절로 보내고(그 전에는 안 보냄), 답을 소리로 읽은 뒤 마이크를 다시 연다', early == 0 and len(st['asks']) == 1 and st['asks'][0].get('q', st['asks'][0].get('question', '')) != None and any('할 일은 2개' in x for x in v['utt']) and v['starts'] == 2 and v['q'] == '' and v['rec'] and not errs, {'1.6초 전 보낸 수': early, 'AI 호출': len(st['asks']), '읽은 말': v['utt'][:2], '마이크 연 횟수': v['starts'], '입력칸': v['q']})
        await pg.evaluate("window.__sr.stop()"); await pg.wait_for_timeout(200)
        tq = await pg.evaluate("document.getElementById('toast').innerText")
        check('R05 다시 열린 마이크에 말이 없어 닫혀도 알림을 띄우지 않고, 다시 보내지도 않는다', len(st['asks']) == 1 and not any(x in tq for x in ('허용', '들리지 않았어요', '켜지지 않았어요', '입력하지 못했어요')) and not await pg.evaluate("!!REC"), {'AI 호출': len(st['asks']), '알림': tq[:40]}); await c.close()
        c, pg, errs, st = await page(b, 390, 844, extra=VOX); await pg.wait_for_timeout(300)
        await pg.click('#micBtn'); await pg.wait_for_timeout(150); await pg.evaluate(SAYFIN, '할 일 알려줘'); await pg.wait_for_timeout(2600)
        v0 = await pg.evaluate("({q:document.getElementById('q').value,utt:window.__utt.length,rec:!!REC})")
        check('R06 말로 주고받기 끔(기본): 말해도 저절로 보내지 않고 입력칸에 글만 들어간다. 답을 저절로 읽지도 않는다', len(st['asks']) == 0 and v0['q'].strip() == '할 일 알려줘' and v0['utt'] == 0 and v0['rec'] and not errs, {'AI 호출': len(st['asks']), **v0}); await c.close()
        # 점검 전용 주소
        c, pg, errs, st = await page(b, 1440, 900, path='#/agent/manage'); await pg.wait_for_timeout(500)
        await pg.fill('#agN', '[검수] 밤 점검'); await pg.select_option('#agL', 'propose'); await pg.click('#view form[data-form=agentnew] button'); await pg.wait_for_selector('#agW')
        ad = await pg.evaluate("({u:document.getElementById('agU').value,w:document.getElementById('agW').value,t:document.querySelector('#dlg .dlg').innerText.replace(/\\s+/g,' ')})")
        check('R07 "제안만"으로 만들면 연결 주소 창에 점검 전용 주소(주소 끝 /watch)가 같이 나오고 복사 단추가 있다', ad['w'] == ad['u'] + '/watch' and st['agent_new'][-1].get('level') == 'propose' and '/functions/v1/gw-mcp/gwa_' in ad['u'] and '점검 전용 주소 복사' in ad['t'] and not errs, {'주소 끝': ad['w'][-12:], '글': ad['t'][:120]})
        await pg.click('#ag2'); await pg.wait_for_timeout(300)
        dflt = await pg.evaluate("document.getElementById('agL').value")
        await pg.fill('#agN', '[검수] Claude Duet'); await pg.click('#view form[data-form=agentnew] button'); await pg.wait_for_selector('#agK')
        wk = await pg.evaluate("({k:document.getElementById('agK').value,u:document.getElementById('agU').value,w:!!document.getElementById('agW'),t:document.querySelector('#dlg .dlg').innerText.replace(/\\s+/g,' '),foc:document.activeElement.id})")
        await pg.click('#ag2'); await pg.wait_for_timeout(300)
        rows = await pg.evaluate("[...document.querySelectorAll('#view .arow small')].map(e=>e.innerText).filter(t=>/주소 끝/.test(t))")
        check('R10 기본은 "같이 일하는 동료": 서버에 등급 work 로 만들고, 창에 일하는 주소(주소 끝 /work)가 먼저 나오며, 목록에 등급이 보인다', dflt == 'work' and st['agent_new'][-1].get('level') == 'work' and wk['k'] == wk['u'] + '/work' and not wk['w'] and '일하는 주소 복사' in wk['t'] and wk['foc'] == 'agK' and any('같이 일하는 동료' in x for x in rows) and any('제안만' in x for x in rows) and not errs, {'기본': dflt, '보낸 등급': st['agent_new'][-1].get('level'), '주소 끝': wk['k'][-10:], '목록': [x[:14] for x in rows]}); await c.close()
        # 날씨에 맞춘 홍보 문구
        c, pg, errs, st = await page(b, 1512, 945, wx='rain'); await pg.wait_for_timeout(900)
        chips = await pg.evaluate("[...document.querySelectorAll('#below .chipb')].map(e=>e.innerText.trim())")
        wl = await pg.evaluate("[...document.querySelectorAll('#right .wxlink')].map(e=>e.innerText.trim())")
        await pg.click('#below .chipb:has-text("홍보 문구")'); await pg.wait_for_timeout(1400)
        sent = json.dumps(st['asks'][-1], ensure_ascii=False) if st['asks'] else ''
        wh = await pg.evaluate("location.hash")
        lk = await pg.evaluate("[...document.querySelectorAll('#view .msg a.btn')].map(a=>a.innerText.trim()+'|'+a.getAttribute('href'))")
        check('R08 비 오는 날: 첫 화면에 "비 오는 날 홍보 문구" 칩이 나오고(급한 일 칩 다음, 기본 칩보다 앞), 누르면 받은 날씨 값(3도·비·최고 8도·최저 -1도)을 그대로 넣어 AI에게 묻고, 답 아래에 "홍보엔진 열기"(이미지·영상 만들기)가 붙는다', '비 오는 날 홍보 문구' in chips and chips.index('비 오는 날 홍보 문구') < chips.index('오늘 브리핑') and '이 날씨로 홍보 문구 받기' in wl and len(st['asks']) == 1 and '현재 3도 비' in sent and '최고 8도' in sent and '최저 -1도' in sent and '없는 행사' in sent and wh == '#/home' and any(x.endswith('|#/f/promo') and '홍보엔진' in x for x in lk) and not errs, {'바로 가기': lk, '칩': chips, '날씨 칸 링크': wl, '보낸 글': sent[:200], '주소': wh})
        sd = await pg.evaluate("[...document.querySelectorAll('#view .msg [data-act=promoseed]:not([data-auto])')].map(b=>b.innerText.trim())")
        await pg.click('#view .msg [data-act=promoseed]'); await pg.wait_for_timeout(1500)
        sd2 = await pg.evaluate("({h:location.hash,seed:sessionStorage.getItem('gw_promo_seed')})")
        fr = frame_of(pg); sd3 = await fr.evaluate("({t:(document.getElementById('prT')||{}).value,s:(document.getElementById('prS')||{}).value})") if fr else {}
        check('R11 날씨 홍보 문구 답에서 "제목 | 설명" 줄마다 "이미지·영상 만들기" 단추가 붙고(설명만 있는 줄은 제외), 누르면 그 문구를 들고 홍보엔진이 열린다', len(sd) == 2 and '비 오는 날엔 따뜻한 정종' in sd[0] and '빗소리와 생맥주 한 잔' in sd[1] and '**' not in sd[1] and sd2['h'] == '#/f/promo' and sd2['seed'] is None and sd3.get('t') == '비 오는 날엔 따뜻한 정종' and sd3.get('s') == '우산 쓰고 오시면 어묵탕이 기다려요' and not errs, {'단추': sd, '뒤': sd2, '홍보엔진 칸': sd3, 'errs': errs[:1]}); await c.close()
        c, pg, errs, st = await page(b, 390, 844, wx=True); await pg.wait_for_timeout(900)
        chips2 = await pg.evaluate("[...document.querySelectorAll('#below .chipb')].map(e=>e.innerText.trim())")
        await pg.click('.top [data-act=panel]')
        await pg.wait_for_timeout(500)
        opened = await pg.evaluate("document.getElementById('right').classList.contains('open')")
        if opened:
            await pg.click('#right .wxlink[data-act=wxpromo]'); await pg.wait_for_timeout(1500)
        st2 = await pg.evaluate("({open:document.getElementById('right').classList.contains('open'),scrim:!document.getElementById('scrim').hidden,msgs:document.querySelectorAll('#view .msg').length,ov:OV.length})")
        sent2 = json.dumps(st['asks'][-1], ensure_ascii=False) if st['asks'] else ''
        check('R09 보통 날씨(구름 조금)에는 칩이 끼어들지 않는다. 휴대폰 오른쪽 창의 날씨 칸 링크로도 물을 수 있고, 누르면 창이 닫히고 대화가 보인다', not any('홍보 문구' in x for x in chips2) and opened and not st2['open'] and not st2['scrim'] and st2['msgs'] >= 2 and '현재 3도 구름 조금' in sent2 and not errs, {'칩': chips2, '창 열림': opened, '뒤': st2, '보낸 글': sent2[:120]}); await c.close()

        # ── N 9차(12.13): 지금 현황(실시간 집계 한 장) ──
        c, pg, errs, st = await page(b, 1440, 900); n0 = len(st['asks'])
        await ask(pg, '현황 보여줘', 1500)
        TILES = "(id)=>Object.fromEntries([...document.querySelectorAll('#'+id+' > *')].map(e=>[e.querySelector('span').innerText,e.querySelector('b').innerText]))"
        hv = await pg.evaluate("({h:location.hash,h2:(document.querySelector('#view h2')||{}).innerText,open:D.tasks.filter(isOpen).length,ev:(D.events||[]).filter(e=>e.at_date===today()&&!e.hidden).length})")
        live = await pg.evaluate(TILES, 'nowLive'); srv = await pg.evaluate(TILES, 'nowSrv')
        check('H01 "현황 보여줘"라고 하면 AI를 부르지 않고 지금 현황이 열린다. 위 칸은 화면에 들어와 있는 자료와 같은 수(일반 계정에는 접속자 칸 없음 · 12-15), 아래 칸은 서버가 센 값', hv['h'] == '#/now' and hv['h2'] == '지금 현황' and len(st['asks']) == n0 and live.get('열린 할 일') == str(hv['open']) and live.get('오늘 일정') == str(hv['ev']) and len(live) == 5 and '지금 접속 중' not in live and srv.get('영업 중 가맹점') == '63' and srv.get('최근 24시간 행사 주문') == '2' and srv.get('점주 발주 (30일)') == '4' and srv.get('가맹 문의') == '3' and srv.get('POS 판매 자료 마지막 달') == '2026-11' and not errs, {'위': live, '아래': srv})
        st['now_24h'] = 7; k0 = st.get('now_calls', 0); await pg.evaluate("NOW.at=Date.now()-31000"); await pg.wait_for_timeout(11500)
        srv2 = await pg.evaluate(TILES, 'nowSrv')
        check('H02 화면을 열어 두면 30초보다 오래된 서버 집계를 스스로 다시 받아 숫자가 바뀐다', srv2.get('최근 24시간 행사 주문') == '7' and st.get('now_calls', 0) == k0 + 1, {'다시 받은 뒤': srv2.get('최근 24시간 행사 주문'), '서버 호출': st.get('now_calls', 0) - k0})
        st['now_fail'] = True; await pg.evaluate("NOW.at=0;draw(true)"); await pg.wait_for_timeout(900)
        f3 = await pg.evaluate("({err:(document.getElementById('nowErr')||{}).innerText||'',srv:[...document.querySelectorAll('#nowSrv b')].map(e=>e.innerText).join(''),live:document.querySelectorAll('#nowLive > *').length})")
        check('H03 서버 집계를 못 받으면 그렇다고 적고 빈칸(–)으로 둔다(가짜 숫자 없음). 위 칸은 그대로 보인다', '받지 못했어요' in f3['err'] and set(f3['srv']) == {'–'} and f3['live'] == 5 and not errs, f3)
        await go(pg, '#/home', 400); lk = await pg.evaluate("(()=>{const a=document.querySelector('#right a.nowlink');return a?a.getAttribute('href'):null})()"); await c.close()
        c, pg, errs, st = await page(b, 390, 844, path='#/now'); await pg.wait_for_timeout(1200)
        mo = await pg.evaluate("({sw:document.documentElement.scrollWidth,iw:innerWidth,n:document.querySelectorAll('#nowLive > *, #nowSrv > *').length})")
        check('H04 오른쪽 창에 "지금 현황" 바로 가기가 있고, 휴대폰 폭에서도 옆으로 넘치지 않는다', lk == '#/now' and mo['sw'] <= mo['iw'] and mo['n'] == 13 and not errs, {'바로 가기': lk, **mo}); await c.close()

        # ── 10차(12.13): 행사 단가·광선비 바꾸기(지금 현황) ──
        c, pg, errs, st = await page(b, 1440, 900, path='#/now'); await pg.wait_for_timeout(1500)
        r0 = await pg.evaluate("document.getElementById('nowRate').innerText.replace(/\\s+/g,' ')")
        await pg.click('#nowRate [data-act=rateedit]'); await pg.wait_for_selector('#rtU'); v0 = await pg.evaluate("[document.getElementById('rtU').value,document.getElementById('rtA').value]")
        await pg.click('#rtS'); await pg.wait_for_timeout(300); same = (await pg.evaluate("document.getElementById('toast').innerText"), len(st.get('rate_set', [])))
        await pg.fill('#rtA', '5,000'); await pg.fill('#rtU', '67300'); await pg.click('#rtS'); await pg.wait_for_timeout(1500)
        r1 = await pg.evaluate("document.getElementById('nowRate').innerText.replace(/\\s+/g,' ')"); sent = (st.get('rate_set') or [{}])[-1]
        check('H05 지금 현황에서 모으는 중인 행사의 단가·광선비를 바꾼다: 바뀐 값이 없으면 보내지 않고, 바꾸면 서버에 숫자만 보내고(누가 바꿨는지 포함) 화면 값과 "최근 변경"이 바로 바뀐다', '단가 67,200원 · 광선비 0원' in r0 and v0 == ['67200', '0'] and '바뀐 값이 없어요' in same[0] and same[1] == 0 and sent.get('unit_price') == '67300' and sent.get('ad_fee') == '5000' and sent.get('who') == ME and sent.get('id') == 'b28-1' and '단가 67,300원 · 광선비 5,000원' in r1 and '최근 변경' in r1 and '0 → 5,000' in r1 and not await pg.locator('#rtU').count() and not errs, {'전': r0[:70], '보낸 값': sent, '후': r1[:150]})
        st['rate_fail'] = True; await pg.click('#nowRate [data-act=rateedit]'); await pg.wait_for_selector('#rtU'); await pg.fill('#rtU', '1'); await pg.click('#rtS'); await pg.wait_for_timeout(700)
        f2 = await pg.evaluate("[document.getElementById('toast').innerText,!!document.getElementById('rtU'),document.getElementById('rtS').disabled]")
        check('H06 서버가 거절하면 이유를 알리고 창을 닫지 않는다(다시 고칠 수 있음)', '바꾸지 못했어요' in f2[0] and '금액이 맞지 않아요' in f2[0] and f2[1] and not f2[2] and not errs, f2); await c.close()
        # ── 12.16: 연락처 고치기(거래 업체 연락처 수정 요청) ──
        c, pg, errs, st = await page(b, 390, 844, path='#/contacts'); st['rpc'] = {'gw_partner_save': {'id': 1}}; await pg.wait_for_timeout(900)
        await pg.click('#clist [data-act=editC]'); await pg.wait_for_selector('form[data-form=contactEdit]')
        await pg.fill('form[data-form=contactEdit] input[name=contact]', '010-1111-2222'); await pg.click('form[data-form=contactEdit] button.primary'); await pg.wait_for_timeout(900)
        sv = [x for x in st.get('rpcb', []) if x[0] == 'gw_partner_save']
        tt = await pg.evaluate("document.getElementById('toast').innerText")
        check('K02 연락처 고치기: 고치기 → 칸에 원래 값 → 저장하면 같은 번호(id)로 서버에 보내고 창이 닫힌다', sv and str(sv[-1][1]['p'].get('id')) == '1' and sv[-1][1]['p']['contact'] == '010-1111-2222' and '고쳤어요' in tt and not await pg.query_selector('form[data-form=contactEdit]') and not errs, [sv[-1:], tt, errs])
        await c.close()
        await b.close()
    print(f'TOTAL {sum(R)} / {len(R)}')
asyncio.run(main())
