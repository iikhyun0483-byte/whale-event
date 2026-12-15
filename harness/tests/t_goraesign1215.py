"""2026-12-15 고래싸인 (모두싸인 오마주) 전체 시험
본사(#/sign): 문서함·필터·검색 / 서명 요청 4단계(문서→서명자→입력란→기타·전송) / 기한·참조자·첨부 요청·템플릿 저장 / 카카오 알림톡 보내기 / 템플릿으로 요청 / 대량전송 / 카카오 연결 설정 / 완료 PDF 내보내기
서명자(sign.html): 첫 화면 → 약관·개인정보 동의(4가지 고지) → 본인 확인(번호·카카오 인증번호) → 입력란 차례로(다음) → 사인 그리기·만들기·도장·저장 → 서명 완료 확인 → 완료·PDF / 첨부파일 / 반려 / 순서 기다림 / 위조 차단 / 취소·기한 지남
사용: python3 harness/tests/t_goraesign1215.py http://127.0.0.1:8790/   (시험 파일: harness/tests/fixtures/sign/)
"""
import asyncio, json, os, sys, hashlib
SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 't_hold1212.py'), encoding='utf-8').read()
exec(SRC.split('\nasync def main')[0])
from playwright.async_api import async_playwright
async def SHOT(pg,n):
    d=os.environ.get('SHOTS')
    if d: os.makedirs(d,exist_ok=True); await pg.screenshot(path=f'{d}/{n}.png')
FX = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fixtures', 'sign')
sha = lambda b: hashlib.sha256(b).hexdigest()
def party(i, name, role, st='대기', **k):
    return dict({'id': 500 + i, 'ord': i, 'name': name, 'role': role, 'phone': '0101234567' + str(i), 'status': st, 'token': str(i) * 36, 'sent_at': None, 'sent_via': '', 'sign_img': '', 'opened_at': None, 'verified_at': None, 'verify_method': '', 'signed_at': None, 'sign_hash': '', 'sign_ip': '', 'vals': {}, 'reject_reason': '', 'agreed_at': None, 'attachments': []}, **k)

async def hq(b, kakao):
    scn = {'slug': 'gw-qa-s', 'orders': []}
    c = await ctx(b, 1280, scn); base = mock(scn)
    await c.unroute('**/cdn.jsdelivr.net/**')
    await c.route('**/cdn.jsdelivr.net/**', lambda r: r.abort() if 'supabase' in r.request.url else r.continue_())
    S = {'up': [], 'rpc': [], 'fn': [], 'new': [], 'tplsave': [], 'cfg': []}
    DONE = {'id': 41, 'title': '[검수] 완료된 확인서', 'kind': '거래 조건 확인서', 'msg': '', 'src_name': '거래조건확인서.json', 'src_hash': 'a' * 64, 'n_pages': 1, 'doc_hash': 'b' * 64, 'status': '완료', 'created_by': '[검수] 점검', 'created_at': '2026-12-14T04:00:00Z', 'sealed_at': '2026-12-14T04:00:01Z', 'done_at': '2026-12-14T05:00:00Z', 'final_hash': 'c' * 64,
            'ordered': False, 'fields_txt': '', 'fields_hash': '', 'terms': '', 'prev_id': None, 'next_id': None, 'reject_reason': '', 'expires_at': None, 'cc': [], 'attach_req': [], 'dir': 'd' * 24, 'pages': [], 'src_path': '', 'chain_ok': True,
            'events': [{'id': 1, 'at': '2026-12-14T05:00:00Z', 'action': '모두 서명 완료', 'who': '', 'ip': '', 'ua': '', 'detail': {}, 'hash': 'e' * 64}],
            'parties': [party(1, '[검수] 본사', '본사', '서명', signed_at='2026-12-14T04:30:00Z'), party(2, '[검수] 거래처', '거래처', '서명', signed_at='2026-12-14T05:00:00Z')]}
    LIST = [DONE, dict(DONE, id=40, title='[검수] 반려된 것', status='반려', reject_reason='[검수] 거래처: 금액 틀림'), dict(DONE, id=39, title='[검수] 받는 중', status='진행', expires_at='2026-12-31T14:59:59Z', parties=[party(1, '[검수] 본사', '본사', '서명', signed_at='2026-12-14T04:30:00Z'), party(2, '[검수] 거래처', '거래처', '열람')])]
    TPL = [{'id': 5, 'name': '[검수] 프로모션 확인서', 'mode': 'form', 'kind': '거래 조건 확인서', 'title': '[검수] 프로모션 확인서', 'msg': '', 'terms': '[검수] 특약', 'form': {'party': '[검수] 한가람', 'item': '[검수] 1월 행사', 'fee': '[검수] 병당 3,000원'}, 'fields_txt': '', 'parties': [{'name': '[검수] 박부장', 'phone': '01011112222', 'role': '본사'}, {'name': '', 'phone': '', 'role': '점주'}], 'ordered': True, 'attach_req': [], 'cc': [], 'src_path': '', 'src_name': '', 'created_by': '[검수] 점검', 'created_at': '2026-12-15T01:00:00Z'}]
    nid = [100]
    async def h(route):
        u = route.request.url; m = route.request.method
        def j(x, st=200): return route.fulfill(status=st, content_type='application/json', body=json.dumps(x, ensure_ascii=False))
        if '/rest/v1/rpc/' in u:
            fn = u.split('/rest/v1/rpc/')[1].split('?')[0]; body = json.loads(route.request.post_data or '{}'); S['rpc'].append([fn, body])
            if fn == 'gw_sign_list': return await j(LIST)
            if fn == 'gw_sign_seal_get': return await j({'hash': 'e2'*32, 'img': open(os.path.join(FX,'seal.txt')).read(), 'by': '[검수] 관리자', 'at': '2026-12-15T05:00:00Z', 'can_use': True})
            if fn == 'gw_sign_cfg_state': return await j({'on': kakao, 'has': {'api_key': True} if kakao else {}, 'admin': True})
            if fn == 'gw_sign_cfg_set': S['cfg'].append(body['p']); return await j({'ok': True})
            if fn == 'gw_sign_tpl_list': return await j(TPL)
            if fn == 'gw_sign_tpl_save': S['tplsave'].append(body['p']); return await j({'id': 9})
            if fn == 'gw_sign_new': nid[0] += 1; S['new'].append((nid[0], body['p'])); return await j({'id': nid[0], 'dir': ('%024d' % nid[0])})
            if fn == 'gw_sign_detail':
                if body['p_id'] in (39, 40, 41): return await j([d for d in LIST if d['id'] == body['p_id']][0])
                p = dict(S['new'])[body['p_id']]
                return await j(dict(DONE, id=body['p_id'], title=p['title'], status='진행', ordered=p['ordered'], expires_at=None, parties=[party(i + 1, x['name'], x['role'], phone=x['phone']) for i, x in enumerate(p['parties'])], events=[]))
            if fn in ('gw_sign_sent', 'gw_sign_cancel'): return await j({'ok': True})
        if '/storage/v1/object/gw-docs/' in u and m == 'POST': S['up'].append(u.split('/gw-docs/')[1]); return await j({'Key': 'x'})
        if '/functions/v1/gw-sign' in u:
            a = json.loads(route.request.post_data or '{}'); S['fn'].append(a)
            if a.get('a') == 'seal': return await j({'ok': True, 'doc_hash': 'b' * 64})
            if a.get('a') == 'hq': return await j({'pages': [{'url': 'http://127.0.0.1:8790/harness/tests/fixtures/sign/t.png.jpg', 'hash': 'x'}], 'src': '', 'ttl': 3600})
            if a.get('a') == 'notify': return await j({'ok': True, 'sent': ['[검수] 받는사람']})
            if a.get('a') == 'att': return await j({'files': []})
        return await base(route)
    await c.route('**/*supabase.co/**', h)
    pg = await c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append((str(e) + ' @ ' + str(getattr(e, 'stack', '') or ''))[:300]))
    T = 'K' if kakao else 'G'
    await pg.goto(ROOT + FILE + '#/home'); await pg.wait_for_timeout(3000)
    if not kakao: check('G01 왼쪽 메뉴에 "고래싸인"', await pg.evaluate("(document.querySelector('#side a[href=\"#/sign\"]')||{}).innerText||''") == '고래싸인', '')
    await pg.goto(ROOT + FILE + '#/sign'); await pg.wait_for_timeout(2000)
    t = await pg.evaluate("document.querySelector('#view').innerText")
    if not kakao:
        check('G02 문서함: 탭(문서함·서명 요청·템플릿·대량전송·카카오 연결)·상태 필터 개수·진본 확인', all(k in t for k in ['문서함', '서명 요청', '템플릿', '대량전송', '설정', '전체 3', '서명 받는 중 1', '완료 1', '반려 1', '진본 확인', '기한 2026-12-31']), t[:500])
        await SHOT(pg,'h1_문서함')
        await pg.click('[data-act=sgf][data-k=rej]'); await pg.wait_for_timeout(300)
        t2 = await pg.evaluate("document.querySelector('#view .ulist').innerText")
        await pg.click('[data-act=sgf][data-k=all]'); await pg.fill('#sg_q', '받는 중'); await pg.wait_for_timeout(600)
        t3 = await pg.evaluate("document.querySelector('#view .ulist').innerText")
        check('G03 상태 필터·검색이 목록을 거른다', '반려된 것' in t2 and '완료된' not in t2 and '받는 중' in t3 and '반려된' not in t3, [t2[:80], t3[:80]])
    await pg.goto(ROOT + FILE + '#/sign/new'); await pg.wait_for_timeout(1200)
    t = await pg.evaluate("document.querySelector('#view').innerText")
    if not kakao: check('G04 서명 요청 4단계 표시(문서·서명자·입력란·기타 설정·전송)', all(k in t for k in ['1문서', '2서명자', '3입력란', '4기타 설정·전송']) or all(k in t.replace('\n', '') for k in ['1문서', '2서명자', '3입력란', '4기타 설정·전송']), t[:200])
    if not kakao: await SHOT(pg,'h2_요청_1문서')
    await pg.click('[data-act=sgnext]'); await pg.wait_for_timeout(300)
    e = await pg.evaluate("document.querySelector('#sg_e').textContent")
    if not kakao: check('G05 1단계: 거래처 없이 다음으로 못 간다', '거래처' in e, e)
    await pg.fill('#sgf_p', '[검수] 한가람'); await pg.fill('#sgf_i', '[검수] 달모어'); await pg.fill('#sgf_f', '[검수] 병당 5,000원'); await pg.fill('#sg_tm', '[검수] 특약 한 줄')
    await pg.click('[data-act=sgnext]'); await pg.wait_for_timeout(500)
    await pg.fill('.sgp input[aria-label="1번째 서명자 이름"]', '[검수] 본사'); await pg.fill('.sgp input[aria-label="1번째 서명자 휴대폰"]', '010-1111-2222')
    await pg.fill('.sgp input[aria-label="2번째 서명자 이름"]', '[검수] 거래처'); await pg.fill('.sgp input[aria-label="2번째 서명자 휴대폰"]', '010-1111-2222')
    await pg.click('[data-act=sgnext]'); await pg.wait_for_timeout(300)
    e = await pg.evaluate("document.querySelector('#sg_e').textContent")
    if not kakao: check('G06 2단계: 두 서명자 번호가 같으면 막는다', '같아요' in e, e)
    await pg.fill('.sgp input[aria-label="2번째 서명자 휴대폰"]', '010-3333-4444')
    await pg.click('[data-act=sgord][data-v="1"]'); await pg.click('[data-act=sgattadd]'); await pg.wait_for_timeout(200)
    await pg.fill('input[aria-label="첨부 이름"]', '[검수] 사업자등록증')
    if not kakao: await SHOT(pg,'h2b_요청_2서명자')
    await pg.click('[data-act=sgnext]')
    for _ in range(60):
        await pg.wait_for_timeout(500)
        if await pg.evaluate("document.querySelectorAll('#sged .sgpg').length"): break
    nf = await pg.evaluate("SG.fields.map(f=>f.type+':'+f.party).sort().join(',')")
    if not kakao: check('G07 3단계: 양식 쪽을 만들고 두 사람 사인·날짜 입력란을 서명 줄에 자동 배치', nf == 'date:1,date:2,sign:1,sign:2', nf)
    if not kakao: await SHOT(pg,'h3_요청_3입력란')
    await pg.select_option('#sged select', '2'); await pg.click('#sged [data-act=sgtype][data-t=text]')
    await pg.evaluate("document.querySelector('#sged .sgpg').scrollIntoView({block:'start'})"); await pg.wait_for_timeout(200)
    box = await pg.evaluate("(()=>{const r=document.querySelector('#sged .sgpg').getBoundingClientRect();return [r.x,r.y,r.width,r.height]})()")
    await pg.mouse.click(box[0] + box[2] * .3, box[1] + min(box[3] * .45, 500)); await pg.wait_for_timeout(300)
    await pg.click('[data-act=sgnext]'); await pg.wait_for_timeout(300)
    e = await pg.evaluate("document.querySelector('#sg_e').textContent")
    if not kakao: check('G08 3단계: 이름 없는 글 입력란이 있으면 막는다', '이름을 붙여' in e, e)
    await pg.fill('#sged .sgsel input[aria-label="입력란 이름"]', '[검수] 담당자 연락처')
    await pg.click('[data-act=sgnext]'); await pg.wait_for_timeout(500)
    t = await pg.evaluate("document.querySelector('#view').innerText")
    if not kakao: check('G09 4단계: 서명 기한·참조자·보내기 전 확인 요약(순서·입력란·첨부·특약)', all(k in t for k in ['서명 기한', '참조자', '보내기 전에 확인', '순서대로', '입력란: 5개', '[검수] 사업자등록증', '특약 있음']), t[:600])
    if not kakao: await SHOT(pg,'h4_요청_4전송')
    await pg.fill('#sg_ex', '2099-12-31'); await pg.click('[data-act=sgccadd]'); await pg.wait_for_timeout(200)
    await pg.fill('input[aria-label="참조자 이름"]', '[검수] 최의장'); await pg.fill('input[aria-label="참조자 휴대폰"]', '010-5555-6666')
    await pg.evaluate("[...document.querySelectorAll('#view label')].find(l=>l.textContent.includes('템플릿으로도 저장')).querySelector('input').click()"); await pg.wait_for_timeout(300)
    await pg.fill('#sg_tn', '[검수] 새 템플릿')
    btxt = await pg.evaluate("document.querySelector('[data-act=sgmake]').innerText")
    await pg.click('[data-act=sgmake]'); await pg.wait_for_timeout(500)
    await pg.click('#a2y')
    for _ in range(60):
        await pg.wait_for_timeout(500)
        if await pg.evaluate("!!SG.made"): break
    await pg.wait_for_timeout(500)
    nid0, p = S['new'][-1] if S['new'] else (0, {})
    seal = [x for x in S['fn'] if x.get('a') == 'seal']
    ft = json.loads(seal[-1]['fields_txt']) if seal else []
    if not kakao:
        check('G10 만들기: 기한·참조자·첨부 요청·순서·특약을 보내고 src.json·쪽을 올리고 입력란 5개를 봉인', p.get('expires') == '2099-12-31' and p.get('cc') == [{'name': '[검수] 최의장', 'phone': '010-5555-6666'}] and p.get('attach_req') == [{'party': 2, 'label': '[검수] 사업자등록증', 'req': True}] and p.get('ordered') is True and p.get('terms') == '[검수] 특약 한 줄' and any(x.endswith('/src.json') for x in S['up']) and len(ft) == 5, [p, len(ft), S['up'][:3]])
        check('G11 템플릿으로도 저장: 양식·서명자·입력란을 함께 저장', S['tplsave'] and S['tplsave'][0]['name'] == '[검수] 새 템플릿' and S['tplsave'][0]['mode'] == 'form' and S['tplsave'][0]['form']['party'] == '[검수] 한가람' and len(json.loads(S['tplsave'][0]['fields_txt'])) == 5, S['tplsave'][:1])
        t = await pg.evaluate("document.querySelector('#view').innerText")
        check('G12 카카오 미연결: 링크 보내기 단추(카톡 복사·문자·대면 서명)만, 알림톡 단추 없음', '서명 요청을 만들었어요' in t and '카톡으로 보낼 글 복사' in t and '대면 서명' in t and '카카오 알림톡 보내기' not in t and btxt.strip() == '만들고 서명 링크 받기' and not [x for x in S['fn'] if x.get('a') == 'notify'], [btxt, t[:300]])
        await SHOT(pg,'h5_만듦_링크보내기')
    else:
        nt = [x for x in S['fn'] if x.get('a') == 'notify']
        t = await pg.evaluate("document.querySelector('#view').innerText")
        check('K20 카카오 연결: "만들고 알림톡 보내기" → 만들자마자 알림톡 요청, 결과를 보여 준다', btxt.strip() == '만들고 알림톡 보내기' and nt and nt[0]['id'] == nid0 and '카카오 알림톡을 보냈어요' in t and '카카오 알림톡 보내기' in t, [btxt, nt, t[:300]])
        await pg.goto(ROOT + FILE + '#/sign/39'); await pg.wait_for_timeout(2500)
        t = await pg.evaluate("document.querySelector('#view').innerText")
        check('K21 문서 보기: "안 한 사람 모두 다시 알림" 단추', '안 한 사람 모두 다시 알림' in t, t[:300])
        await c.close(); return errs
    # 템플릿으로 요청
    await pg.goto(ROOT + FILE + '#/sign/tpl'); await pg.wait_for_timeout(1500)
    t = await pg.evaluate("document.querySelector('#view').innerText")
    check('G13 템플릿 목록', '[검수] 프로모션 확인서' in t and '이 템플릿으로 요청' in t and '대량전송' in t, t[:300])
    await pg.click('[data-act=sgtpluse]')
    for _ in range(40):
        await pg.wait_for_timeout(500)
        if await pg.evaluate("location.hash==='#/sign/new'&&SG.genPages.length>0"): break
    st = await pg.evaluate("({p:SG.form.party,fee:SG.form.fee,terms:SG.terms,ord:SG.ordered,ps:SG.parties.map(x=>x.name),tpl:SG.tpl_id})")
    check('G14 템플릿으로 요청: 양식·특약·순서·서명자를 불러온다', st['p'] == '[검수] 한가람' and st['fee'] == '[검수] 병당 3,000원' and st['terms'] == '[검수] 특약' and st['ord'] is True and st['ps'] == ['[검수] 박부장', ''] and st['tpl'] == 5, st)
    # 대량전송
    await pg.goto(ROOT + FILE + '#/sign/bulk'); await pg.wait_for_timeout(1200)
    await pg.select_option('#view select', '5'); await pg.wait_for_timeout(300)
    await pg.fill('#view textarea', '[검수] 홍점주 / 01012340001 / 성수점\n[검수] 김점주 / 01012340002 / 강남점\n[검수] 이상함 / 0101\n[검수] 홍점주2 / 01012340001')
    await pg.click('[data-act=sgbchk]'); await pg.wait_for_timeout(300)
    t = await pg.evaluate("document.querySelector('#view table').innerText")
    check('G15 대량전송 확인: 번호 오류·중복을 걸러내고 보낼 수 있는 2건을 보여 준다', '휴대폰 번호를 확인' in t and '같은 번호가 위에' in t and await pg.evaluate("document.querySelector('[data-act=sgbgo]').innerText") == '2건 만들기', t)
    n0 = len(S['new']); await pg.click('[data-act=sgbgo]'); await pg.wait_for_timeout(400); await pg.click('#a2y')
    for _ in range(80):
        await pg.wait_for_timeout(500)
        if len(S['new']) >= n0 + 2 and await pg.evaluate("!SGB.busy"): break
    made = [p for _, p in S['new'][n0:]]
    check('G16 대량전송: 사람마다 문서를 따로 만들고(바뀌는 자리=2번 점주), 고정 자리(박부장)는 그대로, 제목에 매장명', len(made) == 2 and made[0]['parties'][0]['name'] == '[검수] 박부장' and made[0]['parties'][1] == {'name': '[검수] 홍점주', 'phone': '01012340001', 'role': '점주'} and made[1]['title'].endswith('- 강남점') and made[0]['ordered'] is True, made)
    # 카카오 연결 설정
    await pg.goto(ROOT + FILE + '#/sign/set'); await pg.wait_for_timeout(1200)
    t = await pg.evaluate("document.querySelector('#view').innerText")
    check('G17 카카오 연결: 키 입력 칸·등록할 알림톡 템플릿 3개(변수 포함)·법 기준', all(k in t for k in ['솔라피 API Key', '카카오 채널 pfId', '서명 요청 템플릿 ID', '#{인증번호}', '#{토큰}', '전자서명법 제3조', '개인정보 보호법 제15조', '상법 제33조']), t[:400])
    await SHOT(pg,'h6_설정')
    await pg.fill('#kc_api_key', 'NCSTEST'); await pg.fill('#kc_api_secret', 'SECRETX'); await pg.fill('#kc_sender', '02-123-4567')
    await pg.click('[data-act=sgcfgsave]'); await pg.wait_for_timeout(600)
    check('G18 카카오 연결 저장: 넣은 값만 보내고(발신번호 숫자만), 비밀값 칸은 비밀번호 칸', S['cfg'] == [{'api_key': 'NCSTEST', 'api_secret': 'SECRETX', 'sender': '021234567'}] and await pg.evaluate("document.querySelector('#kc_api_secret').type") == 'password', S['cfg'])
    # 완료 문서 PDF 내보내기
    await pg.goto(ROOT + FILE + '#/sign/41'); await pg.wait_for_timeout(2500)
    t = await pg.evaluate("document.querySelector('#view').innerText")
    check('G19 완료 문서: PDF 내보내기·감사 추적 인증서·진본 확인 안내', '완료 문서 PDF 내보내기' in t and '고래싸인 감사 추적 인증서' in t and 'sign-verify.html' in t, t[:300])
    await SHOT(pg,'h7_완료_인증서')
    async with pg.expect_download(timeout=60000) as dl:
        await pg.click('[data-act=sgpdf]')
    d = await dl.value; path = await d.path(); head = open(path, 'rb').read(5).decode('latin1'); size = os.path.getsize(path)
    check('G20 PDF 내보내기: 진짜 PDF 파일이 내려받아진다(문서 쪽 + 인증서)', d.suggested_filename.endswith('_완료.pdf') and head == '%PDF-' and size > 20000, [d.suggested_filename, head, size])
    await c.close()
    return errs

async def signer(b, W=390, kakao=False, me=1, ordered=False, st1='열람', tamper=False, status='진행', att=False, agreed=False, verified=False):
    img = open(os.path.join(FX, 'contract_p34.jpg'), 'rb').read(); hp = sha(img); src_hash = 'f' * 64; title = '[검수] 가맹계약서'; seal = open(os.path.join(FX, 'seal.txt')).read(); shh = 'e2' * 32
    FT = json.dumps([{'id': 'fs1', 'page': 0, 'type': 'sign', 'party': 1, 'x': .56, 'y': .437, 'w': .2, 'h': .044}, {'id': 'fd1', 'page': 0, 'type': 'date', 'party': 1, 'x': .31, 'y': .222, 'w': .2, 'h': .02},
                     {'id': 'ft1', 'page': 0, 'type': 'text', 'party': 1, 'x': .42, 'y': .503, 'w': .4, 'h': .02, 'label': '[검수] 가맹점명', 'req': True}, {'id': 'fp0', 'page': 0, 'type': 'stamp', 'party': 0, 'x': .67, 'y': .32, 'w': .07, 'h': .0495, 'val': 'seal:' + shh},
                     {'id': 'fs2', 'page': 0, 'type': 'sign', 'party': 2, 'x': .56, 'y': .9, 'w': .2, 'h': .044}], ensure_ascii=False, separators=(',', ':'))
    fh = sha(FT.encode()); dh = sha((title + '|' + src_hash + '|' + hp + '|' + fh).encode())
    S = {'st': {1: st1, 2: '대기'}, 'doc': status, 'agreed': agreed, 'ver': verified, 'sub': None, 'rej': None, 'agree': None, 'fn': [], 'att': [], 'code': None}
    def doc():
        P = []
        for o, n in [(1, '[검수] 거래처 담당'), (2, '[검수] 본사')]:
            s = S['st'][o]; mine = S['sub'] if o == me else None
            P.append({'id': o, 'ord': o, 'name': n, 'role': '거래처' if o == 1 else '본사', 'phone': '010-****-567' + str(o), 'status': s, 'sign_img': mine['p_img'] if mine else '', 'signed_at': '2026-12-15T05:00:00Z' if s == '서명' else None, 'verified_at': None, 'verify_method': '휴대폰 번호 확인', 'sign_hash': 'ab' * 32 if s == '서명' else '', 'sign_ip': '1.2.3.4',
                      'vals': dict({k: v for k, v in mine['p_vals'].items() if not k.startswith('_')}, fd1='2026-12-15') if mine else {}, 'reject_reason': S['rej'] or '', 'agreed_at': '2026-12-15T04:59:00Z' if S['agreed'] and o == me else None,
                      'attachments': [{'rid': 'a1', 'name': x['name'], 'hash': 'h' * 64, 'size': 5} for x in S['att']] if o == me else []})
        return {'id': 9, 'title': title, 'kind': '가맹계약서', 'msg': '[검수] 확인 부탁드려요', 'src_name': 'a.hwp', 'seals': {shh: seal}, 'src_hash': src_hash, 'n_pages': 1, 'doc_hash': dh, 'status': S['doc'], 'created_by': '[검수] 본사', 'created_at': '2026-12-15T04:00:00Z', 'sealed_at': '2026-12-15T04:00:00Z', 'done_at': None, 'final_hash': '', 'parties': P,
                'ordered': ordered, 'fields_txt': FT, 'fields_hash': fh, 'terms': '', 'prev_id': None, 'next_id': None, 'reject_reason': ('[검수] 거래처 담당: ' + S['rej']) if S['rej'] else '', 'rejected_at': None, 'expires_at': '2026-12-20T14:59:59Z',
                'attach_req': [{'id': 'a1', 'party': 1, 'label': '[검수] 사업자등록증', 'req': True}] if att else [], 'cc': []}
    c = await b.new_context(viewport={'width': W, 'height': 900}, has_touch=W < 600, accept_downloads=True)
    async def h(route):
        u = route.request.url
        def j(x, st=200): return route.fulfill(status=st, content_type='application/json', body=json.dumps(x, ensure_ascii=False))
        if '/rpc/gw_portal_sign_get' in u:
            turn = not ordered or me == 1 or S['st'][1] == '서명'
            r = {'doc': doc(), 'kakao': kakao, 'me': {'id': me, 'ord': me, 'name': '[검수] 거래처 담당', 'role': '거래처', 'phone': '010-****-5671', 'status': S['st'][me], 'agreed': S['agreed'], 'verified': S['ver'], 'locked': False, 'turn': turn}}
            if S['doc'] in ('완료', '반려'): r.update({'events': [{'id': 1, 'at': '2026-12-15T04:00:00Z', 'action': '약관·개인정보 동의', 'party': '[검수] 거래처 담당', 'ip': '1.2.3.4', 'ua': 'Android Chrome/1', 'detail': {'terms': 'v1'}, 'hash': '9' * 64}], 'chain_ok': True})
            return await j(r)
        if '/rpc/gw_portal_sign_agree' in u: S['agree'] = json.loads(route.request.post_data); S['agreed'] = True; return await j({'ok': True})
        if '/rpc/gw_portal_sign_verify_code' in u:
            body = json.loads(route.request.post_data)
            if body['p_code'] == '123456': S['ver'] = True; S['st'][me] = '확인'; return await j({'ok': True})
            return await j({'ok': False, 'left': 4})
        if '/rpc/gw_portal_sign_verify' in u:
            body = json.loads(route.request.post_data)
            if body['p_phone'].replace('-', '') == '01012345671': S['ver'] = True; S['st'][me] = '확인'; return await j({'ok': True})
            return await j({'ok': False, 'left': 3})
        if '/rpc/gw_portal_sign_submit' in u: S['sub'] = json.loads(route.request.post_data); S['st'][me] = '서명'; S['st'][2] = '서명'; S['doc'] = '완료'; return await j({'ok': True, 'done': True})
        if '/rpc/gw_portal_sign_reject' in u: S['rej'] = json.loads(route.request.post_data)['p_reason']; S['st'][me] = '반려'; S['doc'] = '반려'; return await j({'ok': True})
        if '/functions/v1/gw-sign' in u:
            a = json.loads(route.request.post_data); S['fn'].append(a)
            if a['a'] == 'pages': return await j({'pages': [{'url': 'https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/sign/gw-docs/sign/x/p001.jpg?token=t', 'hash': hp}], 'src': '', 'src_name': '', 'ttl': 3600})
            if a['a'] == 'otp': return await j({'ok': True, 'to': '010-****-5671', 'sec': 180})
            if a['a'] == 'attach': S['att'].append(a); return await j({'ok': True, 'hash': 'h' * 64, 'size': 5})
            if a['a'] == 'after': return await j({'ok': True})
        if '/storage/v1/object/sign/' in u: return await route.fulfill(status=200, headers={'content-type': 'image/jpeg', 'access-control-allow-origin': '*'}, body=(img[:-10] + b'0123456789') if tamper else img)
        return await route.abort()
    await c.route('**/*supabase.co/**', h)
    pg = await c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    await pg.goto(ROOT + 'sign.html#t=' + '1' * 36); await pg.wait_for_timeout(2500)
    return c, pg, errs, S, dh

async def draw_on(pg, sel='#cv'):
    await pg.evaluate(f"document.querySelector('{sel}').scrollIntoView({{block:'center'}})"); await pg.wait_for_timeout(200)
    box = await pg.evaluate(f"(()=>{{const r=document.querySelector('{sel}').getBoundingClientRect();return [r.x,r.y,r.width,r.height]}})()")
    await pg.mouse.move(box[0] + 30, box[1] + 100); await pg.mouse.down()
    for i in range(20): await pg.mouse.move(box[0] + 30 + i * 12, box[1] + 100 + (30 if i % 2 else -30))
    await pg.mouse.up(); await pg.wait_for_timeout(200)

async def main2():
    async with async_playwright() as p:
        P = os.environ.get('HTTPS_PROXY')
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'] + ([f'--proxy-server={P}', '--proxy-bypass-list=127.0.0.1'] if P else []))
        if os.environ.get('ONLY') != 'S':
            e1 = await hq(b, False); e2 = await hq(b, True)
            check('G21 본사 화면 오류 없음', not e1 and not e2, e1 + e2)
        # 서명자: 처음부터 끝까지
        c, pg, errs, S, dh = await signer(b)
        t = await pg.evaluate("document.body.innerText")
        check('S01 첫 화면: 요청한 곳·받는 사람·기한·남긴 말·서명자·"서명 시작하기"', all(k in t for k in ['주식회사 고래맥주창고에서 서명을 요청했어요', '[검수] 거래처 담당', '서명 기한', '2026-12-20', '[검수] 확인 부탁드려요', '서명할 사람', '서명 시작하기']), t[:400])
        await SHOT(pg,'s1_첫화면')
        await pg.click('#go'); await pg.wait_for_timeout(300)
        t = await pg.evaluate("document.body.innerText")
        check('S02 약관 동의: 이용약관·개인정보 수집·이용(필수 2개), 동의 전에는 다음 단추가 꺼져 있다', '고래싸인 이용약관' in t and '개인정보 수집·이용 동의' in t and await pg.evaluate("document.querySelector('#go').disabled"), t[:300])
        await SHOT(pg,'s2_약관')
        await pg.click('.vw[data-v=p]'); await pg.click('.vw[data-v=u]'); await pg.wait_for_timeout(200)
        vp = await pg.evaluate("document.querySelector('#vp').innerText"); vu = await pg.evaluate("document.querySelector('#vu').innerText")
        check('S03 개인정보 동의: 목적·항목·보유기간(10년, 상법 제33조)·거부권 4가지, 이용약관에 전자서명법 제3조', all(k in vp for k in ['수집·이용 목적', '수집 항목', '보유·이용 기간', '10년', '상법 제33조', '동의를 거부할 권리', '거부하면']) and '전자서명법 제3조' in vu, [vp[:200], vu[:120]])
        await pg.click('#ta'); await pg.wait_for_timeout(100)
        check('S04 모두 동의 → 두 칸 모두 체크, 다음 단추 켜짐', await pg.evaluate("document.querySelector('#t1').checked&&document.querySelector('#t2').checked&&!document.querySelector('#go').disabled"), '')
        await pg.click('#go'); await pg.wait_for_timeout(500)
        check('S05 동의를 서버에 약관 버전과 함께 기록한다', S['agree'] and 'v1' in S['agree']['p_terms'] and '개인정보' in S['agree']['p_terms'], S['agree'])
        await pg.fill('#ph', '010-1234-5671'); await pg.click('#go'); await pg.wait_for_timeout(1200)
        t = await pg.evaluate("document.body.innerText")
        check('S06 본인 확인 뒤 문서: 지문 일치·입력 개수(0/2)·깜빡이는 내 입력란·본사가 쓴 글', '문서 지문 일치' in t and '0 / 2' in t.replace('\n', ' ') and await pg.evaluate("document.querySelectorAll('#pages .sgf.mine').length") == 2 and await pg.evaluate("!!document.querySelector('#pages .sgf[data-f=fp0] img')"), t[:300])
        await SHOT(pg,'s3_문서')
        await pg.click('#go'); await pg.wait_for_timeout(800)
        sh = await pg.evaluate("(document.querySelector('.sheet h3')||{}).innerText||''")
        check('S07 "다음" → 문서 순서(위→아래)로 첫 빈 칸(을 성명 서명)으로 옮겨 입력 창을 연다', '사인·도장 입력' in sh, sh)
        tabs = await pg.evaluate("[...document.querySelectorAll('.tabs button')].map(b=>b.innerText).join(',')")
        check('S08 사인 칸 → 사인·도장 입력 창(그리기·사인 만들기·도장 만들기·사진 올리기)', '사인·도장 입력' in sh and tabs == '그리기,사인 만들기,도장 만들기,사진 올리기', [sh, tabs])
        await pg.click('.tabs button[data-t=make]'); await pg.wait_for_timeout(800)
        n_make = await pg.evaluate("document.querySelectorAll('#gen img').length")
        await pg.click('.tabs button[data-t=stamp]'); await pg.wait_for_timeout(500)
        n_stamp = await pg.evaluate("document.querySelectorAll('#gen img').length")
        check('S09 사인 만들기 3가지·도장 만들기 2가지(원형·사각)를 이름으로 만들어 보여 준다', n_make == 3 and n_stamp == 2, [n_make, n_stamp])
        await SHOT(pg,'s4_사인만들기')
        await pg.click('.tabs button[data-t=draw]'); await pg.wait_for_timeout(300)
        await pg.click('#sok'); await pg.wait_for_timeout(200)
        check('S10 아무것도 안 그리고 입력하면 막는다', '그려 주세요' in await pg.evaluate("document.querySelector('#sm').textContent"), '')
        await draw_on(pg); await pg.evaluate("document.querySelector('#sm').textContent=''"); await SHOT(pg,'s5_손가락서명'); await pg.click('#sok'); await pg.wait_for_timeout(900)
        sh = await pg.evaluate("(document.querySelector('.sheet h3')||{}).innerText||''")
        check('S08b 사인을 넣으면 다음 빈 칸(가맹점명 글 칸)이 이어서 열린다', '[검수] 가맹점명' in sh, sh)
        await pg.fill('#tv', '[검수] 김담당'); await pg.click('#tok'); await pg.wait_for_timeout(900)
        t = await pg.evaluate("document.querySelector('#bt').innerText"); sig = await pg.evaluate("!!document.querySelector('#pages .sgf[data-f=fs1] img')")
        fs = await pg.evaluate("(()=>{const e=document.querySelector('#pages .sgf[data-f=ft1]');const s=e.querySelector('span');return [parseFloat(getComputedStyle(s).fontSize), e.getBoundingClientRect().height]})()")
        check('S11b 채운 글 칸: 글자가 보이고(0보다 크고) 칸 높이를 넘지 않는다', 3 <= fs[0] <= fs[1] + 1, fs)
        im = await pg.evaluate("(()=>{const r=document.querySelector('#pages .sgf[data-f=fs1] img').getBoundingClientRect();return [Math.round(r.width),Math.round(r.height)]})()")
        check('S11c 서명 칸에 넣은 사인 그림이 실제로 보인다(크기 0 아님)', im[0] > 10 and im[1] > 5, im)
        check('S11 사인이 쪽 위 칸에 들어가고, 다 채우면 "서명 완료" 단추', sig and '모두 채웠어요' in t and await pg.evaluate("document.querySelector('#go').innerText") == '서명 완료', t)
        await pg.click('#go'); await pg.wait_for_timeout(300)
        check('S12 서명 완료 확인 창: 체크해야 완료 단추가 켜진다', await pg.evaluate("document.querySelector('#sub').disabled") and '전자서명으로 체결하는 것에 동의' in await pg.evaluate("document.querySelector('.sheet').innerText"), '')
        await SHOT(pg,'s6_서명완료확인')
        await pg.click('#ag'); await pg.click('#sub'); await pg.wait_for_timeout(3000)
        sub = S['sub'] or {}
        check('S13 서명 보내기: 문서 지문·PNG 사인·채운 값·서명 방법(그리기)', sub.get('p_doc_hash') == dh and str(sub.get('p_img', '')).startswith('data:image/png;base64,') and sub.get('p_vals') == {'_how': '그리기', 'ft1': '[검수] 김담당'} and sub.get('p_agree') is True, {k: str(v)[:60] for k, v in sub.items()})
        check('S14 서명 직후 서버에 "after"(다음 순서·완료 알림)를 부른다', any(x['a'] == 'after' for x in S['fn']), [x['a'] for x in S['fn']])
        t = await pg.evaluate("document.body.innerText")
        check('S15 완료 화면: 완료 문서 PDF 받기·감사 추적 인증서(동의 기록·진본 확인)', all(k in t for k in ['모든 서명이 완료됐어요', '완료 문서 PDF 받기', '고래싸인 감사 추적 인증서', '약관·개인정보 동의', 'sign-verify.html']) and await pg.evaluate("!!document.querySelector('.cert .pg .sgf[data-f=fs1] img')"), t[:300])
        await SHOT(pg,'s7_완료')
        async with pg.expect_download(timeout=60000) as dl:
            await pg.click('#pdf')
        d = await dl.value; path = await d.path(); head = open(path, 'rb').read(5).decode('latin1')
        check('S16 완료 문서 PDF 받기 → 진짜 PDF 파일', d.suggested_filename.endswith('_완료.pdf') and head == '%PDF-' and os.path.getsize(path) > 20000, [d.suggested_filename, os.path.getsize(path)])
        check('S17 화면 오류 없음(휴대폰)', not errs, errs)
        await c.close()
        # 카카오 인증번호 + 저장한 사인 + 첨부파일
        c, pg, errs, S, dh = await signer(b, kakao=True, att=True, agreed=True)
        await pg.evaluate("localStorage.setItem('gw_sign_saved','data:image/png;base64,'+'A'.repeat(900))"); await pg.wait_for_timeout(300)
        t = await pg.evaluate("document.body.innerText")
        check('S18 이미 동의했으면 첫 화면·약관을 건너뛰고 바로 본인 확인(카카오 인증번호 받기)', '카카오톡으로 인증번호 받기' in t and '고래싸인 이용약관' not in t, t[:200])
        await pg.click('#snd'); await pg.wait_for_timeout(600)
        check('S19 인증번호 받기 → 서버(otp)를 부르고 3분 타이머·입력 칸', any(x['a'] == 'otp' for x in S['fn']) and await pg.evaluate("!!document.querySelector('#cd')") and '안에 입력해 주세요' in await pg.evaluate("document.body.innerText"), [x['a'] for x in S['fn']])
        await SHOT(pg,'s8_카톡인증번호')
        await pg.fill('#cd', '111111'); await pg.click('#go'); await pg.wait_for_timeout(500)
        m1 = await pg.evaluate("document.querySelector('#vm').textContent")
        await pg.fill('#cd', '123456'); await pg.click('#go'); await pg.wait_for_timeout(1200)
        check('S20 인증번호가 틀리면 남은 횟수, 맞으면 문서로', '맞지 않아요' in m1 and '4번' in m1 and '문서 지문' in await pg.evaluate("document.body.innerText"), m1)
        t = await pg.evaluate("document.body.innerText")
        check('S21 첨부 요청이 있으면 첨부파일 칸과 남은 입력에 들어간다', '[검수] 사업자등록증' in t and '0 / 3' in t.replace('\n', ' '), t[:300])
        await pg.set_input_files('input[data-r=a1]', os.path.join(FX, 't.pdf')); await pg.wait_for_timeout(1500)
        a = S['att'][0] if S['att'] else {}
        check('S22 첨부파일을 고르면 서버(attach)로 보내고 낸 파일 이름을 보여 준다', a.get('rid') == 'a1' and a.get('name') == 't.pdf' and len(a.get('data', '')) > 100 and '낸 파일: t.pdf' in await pg.evaluate("document.body.innerText"), {k: str(v)[:40] for k, v in a.items()})
        await pg.click('#pages .sgf[data-f=ft1]'); await pg.wait_for_timeout(300); await pg.fill('#tv', '[검수] 박담당'); await pg.click('#tok'); await pg.wait_for_timeout(900)
        tabs = await pg.evaluate("[...document.querySelectorAll('.tabs button')].map(b=>b.innerText).join(',')")
        check('S23 이 기기에 저장한 사인이 있으면 "저장한 사인" 탭이 먼저 열린다', tabs.startswith('저장한 사인') and await pg.evaluate("document.querySelector('.tabs button[data-t=saved]').getAttribute('aria-pressed')") == 'true', tabs)
        await pg.click('#sok'); await pg.wait_for_timeout(500)
        check('S24 저장한 사인으로 채우면 "서명 완료"가 된다', await pg.evaluate("document.querySelector('#go').innerText") == '서명 완료', await pg.evaluate("document.querySelector('#bt').innerText"))
        check('S25 화면 오류 없음(카카오·첨부)', not errs, errs)
        await c.close()
        # 반려
        c, pg, errs, S, dh = await signer(b, agreed=True, verified=True)
        await pg.wait_for_timeout(1500); await pg.click('#rj'); await pg.wait_for_timeout(200); await pg.click('#rgo'); await pg.wait_for_timeout(200)
        m1 = await pg.evaluate("document.querySelector('#rm').textContent")
        await pg.fill('#rjt', '[검수] 광선비가 3,000원이에요'); await pg.click('#rgo'); await pg.wait_for_timeout(2500)
        t = await pg.evaluate("document.body.innerText")
        check('S26 수정 요청(반려): 사유 없으면 막고, 보내면 반려 화면·사유', '사유' in m1 and S['rej'] == '[검수] 광선비가 3,000원이에요' and '수정 요청(반려)으로 멈춘 문서' in t, [m1, t[:200]])
        await SHOT(pg,'s9_반려')
        await c.close()
        c, pg, errs, S, dh = await signer(b, me=2, ordered=True)
        t = await pg.evaluate("document.body.innerText")
        check('S27 순서 서명: 앞 사람이 끝나기 전에는 기다림 화면(미리 보기만)', '서명 순서를 기다리는 중' in t and '[검수] 거래처 담당님이 서명하면' in t and not await pg.evaluate("!!document.querySelector('#go')"), t[:200])
        await c.close()
        c, pg, errs, S, dh = await signer(b, W=1280, tamper=True, agreed=True, verified=True)
        await pg.wait_for_timeout(1500)
        t = await pg.evaluate("document.body.innerText")
        check('S28 쪽 그림이 바뀌면 지문 불일치·서명 단추 꺼짐', '문서 지문이 맞지 않아요' in t and await pg.evaluate("document.querySelector('#go').disabled"), t[:200])
        await c.close()
        for stt, word, code in [('취소', '취소했어요', 'S29'), ('기한 지남', '서명 기한', 'S30')]:
            c, pg, errs, S, dh = await signer(b, status=stt)
            check(f'{code} {stt} 문서는 서명 없이 안내만', word in await pg.evaluate("document.body.innerText") and not await pg.evaluate("!!document.querySelector('#go')"), '')
            await c.close()
        c = await b.new_context(); pg = await c.new_page(); await pg.goto(ROOT + 'sign.html'); await pg.wait_for_timeout(800)
        check('S31 토큰 없는 링크는 열 수 없다고 알려 준다', '링크가 잘못됐어요' in await pg.evaluate("document.body.innerText"), '')
        await pg.goto(ROOT + 'sign-verify.html'); await pg.wait_for_timeout(500)
        check('S32 진본 확인 페이지가 열린다(문서 번호·지문 입력)', '이 문서가 진짜인지 확인하기' in await pg.evaluate("document.body.innerText") and await pg.evaluate("!!document.querySelector('#h')"), '')
        await c.close(); await b.close()
    print(f'TOTAL {sum(R)} / {len(R)}'); sys.exit(0 if all(R) else 1)
asyncio.run(main2())
