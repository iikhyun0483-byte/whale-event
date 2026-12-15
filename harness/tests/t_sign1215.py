"""2026-12-15 고래 전자계약: 본사 화면(#/sign)에서 파일 넣기 → 쪽 그림 → 만들기(올리기·봉인) → 링크 / 서명자 화면(sign.html) 지문 확인 → 본인 확인 → 동의 → 서명 → 완료 증명서
사용: python3 harness/tests/t_sign1215.py http://127.0.0.1:8790/   (서버는 저장소 루트를 띄운 것. 시험 파일은 harness/tests/fixtures/sign/)
"""
import asyncio, json, os, sys, hashlib
SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 't_hold1212.py'), encoding='utf-8').read()
exec(SRC.split('\nasync def main')[0])
from playwright.async_api import async_playwright
FX = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fixtures', 'sign')
sha = lambda b: hashlib.sha256(b).hexdigest()

async def hq(b):
    scn = {'slug': 'gw-qa-s', 'orders': []}
    c = await ctx(b, 1280, scn); base = mock(scn)
    await c.unroute('**/cdn.jsdelivr.net/**')  # 파일 읽기 도구(워드·PDF·그림)는 실제로 받는다. 로그인 도구만 막는다
    await c.route('**/cdn.jsdelivr.net/**', lambda r: r.abort() if 'supabase' in r.request.url else r.continue_())
    S = {'up': [], 'rpc': [], 'seal': 0, 'docadd': 0}
    DOC = {'id': 77, 'title': '[검수] 거래 약정서', 'kind': '계약서', 'msg': '', 'src_name': 't.docx', 'src_hash': 'a' * 64, 'n_pages': 3, 'doc_hash': 'b' * 64, 'status': '진행', 'created_by': '[검수] 점검', 'created_at': '2026-12-15T04:00:00Z', 'sealed_at': '2026-12-15T04:00:01Z',
           'done_at': None, 'canceled_at': None, 'final_hash': '', 'dir': 'd' * 24, 'pages': [], 'src_path': '', 'chain_ok': True,
           'events': [{'id': 1, 'at': '2026-12-15T04:00:00Z', 'action': '만듦', 'who': '[검수] 점검', 'party': None, 'ip': '1.2.3.4', 'ua': 'Mozilla Windows Chrome/1', 'detail': {}, 'prev_hash': '', 'hash': 'c' * 64}],
           'parties': [{'id': 501, 'ord': 1, 'name': '[검수] 홍점주', 'role': '점주', 'phone': '01012345678', 'status': '대기', 'token': 'e' * 36, 'sent_at': None, 'sent_via': '', 'sign_img': '', 'opened_at': None, 'verified_at': None, 'verify_method': '', 'signed_at': None, 'sign_hash': '', 'sign_ip': ''}]}
    async def h(route):
        u = route.request.url; m = route.request.method
        def j(x, st=200): return route.fulfill(status=st, content_type='application/json', body=json.dumps(x, ensure_ascii=False))
        if '/rest/v1/rpc/' in u:
            fn = u.split('/rest/v1/rpc/')[1].split('?')[0]; body = json.loads(route.request.post_data or '{}')
            S['rpc'].append([fn, body])
            if fn == 'gw_sign_list': return await j([DOC] if S['seal'] else [])
            if fn == 'gw_sign_new': S['new'] = body; return await j({'id': 77, 'dir': 'd' * 24})
            if fn == 'gw_sign_detail': return await j(DOC)
            if fn == 'gw_sign_sent': return await j({'ok': True})
            if fn == 'gw_doc_add': S['docadd'] += 1
        if '/storage/v1/object/gw-docs/sign/' in u and m == 'POST': S['up'].append(u.split('/gw-docs/')[1]); return await j({'Key': 'x'})
        if '/functions/v1/gw-sign' in u:
            a = json.loads(route.request.post_data or '{}')
            if a.get('a') == 'seal': S['seal'] += 1; return await j({'ok': True, 'doc_hash': 'b' * 64})
            if a.get('a') == 'hq': return await j({'pages': [], 'src': '', 'ttl': 3600})
        return await base(route)
    await c.route('**/*supabase.co/**', h)
    pg = await c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    await pg.goto(ROOT + FILE + '#/home'); await pg.wait_for_timeout(3500)
    check('A01 왼쪽 메뉴 도구에 "전자계약"이 있다', await pg.evaluate("!!document.querySelector('#side a[href=\"#/sign\"]')"), '')
    await pg.goto(ROOT + FILE + '#/sign'); await pg.wait_for_timeout(1500)
    t = await pg.evaluate("document.querySelector('#view').innerText")
    check('A02 전자계약 화면: 파일 넣는 곳·서명할 사람·빈 목록 안내', '계약서 파일을 여기에 끌어다 놓거나' in t and '서명할 사람' in t and '아직 보낸 계약이 없어요' in t, t[:300])
    dis = await pg.evaluate("document.querySelector('[data-act=sgmake]').disabled")
    check('A03 파일을 넣기 전에는 만들기 단추가 꺼져 있다', dis, dis)
    await pg.set_input_files('#sgf', os.path.join(FX, 't.docx'))
    for _ in range(60):
        await pg.wait_for_timeout(500)
        n = await pg.evaluate("document.querySelectorAll('.sgthumbs img').length")
        if n: break
    t = await pg.evaluate("document.querySelector('#view').innerText"); ttl = await pg.evaluate("document.querySelector('#sg_t').value")
    check('A04 워드 파일을 넣으면 쪽 그림을 만들고 문서 이름을 파일 이름으로 채운다', n >= 1 and '워드' in t and ttl == 't', [n, ttl])
    await pg.click('[data-act=sgmake]'); await pg.wait_for_timeout(300)
    e1 = await pg.evaluate("document.querySelector('#sg_e').textContent")
    check('A05 서명할 사람이 없으면 막고 알려 준다', '서명할 사람' in e1, e1)
    await pg.fill('.sgp input[aria-label="1번째 서명자 이름"]', '[검수] 홍점주'); await pg.fill('.sgp input[aria-label="1번째 서명자 휴대폰"]', '010-123')
    await pg.click('[data-act=sgmake]'); await pg.wait_for_timeout(300)
    e2 = await pg.evaluate("document.querySelector('#sg_e').textContent")
    check('A06 휴대폰 번호가 틀리면 막고 알려 준다', '휴대폰' in e2, e2)
    await pg.fill('.sgp input[aria-label="1번째 서명자 휴대폰"]', '010-1234-5678')
    await pg.click('[data-act=sgmake]'); await pg.wait_for_timeout(400)
    q = await pg.evaluate("(document.querySelector('#dlg .dlg')||{}).innerText||''")
    check('A07 만들기 전에 "바꿀 수 없어요" 확인을 받는다', '바꿀 수 없어요' in q and '[검수] 홍점주' in q, q)
    await pg.click('#a2y')
    for _ in range(40):
        await pg.wait_for_timeout(500)
        if S['seal']: break
    await pg.wait_for_timeout(800)
    np = S.get('new', {}).get('p', {})
    srcs = [x for x in S['up'] if '/src.' in x]; pgs = [x for x in S['up'] if '/p0' in x]
    check('A08 원본 1개 + 쪽 그림을 sign/<dir>/ 에 올리고 서버 봉인을 부른다', len(srcs) == 1 and srcs[0].endswith('src.docx') and len(pgs) == n and S['seal'] == 1 and all(x.startswith('sign/' + 'd' * 24 + '/') for x in S['up']), [srcs, len(pgs), n, S['seal']])
    check('A09 서명자 이름·번호(숫자만)·역할을 보낸다', np.get('parties') == [{'name': '[검수] 홍점주', 'phone': '01012345678', 'role': '점주'}] and np.get('src_name') == 't.docx', np)
    t = await pg.evaluate("document.querySelector('#view').innerText")
    check('A10 만든 뒤 사람별 보내기 단추가 보인다', '링크를 만들었어요' in t and '카톡으로 보낼 글 복사' in t and '문자로 보내기' in t, t[:400])
    sms = await pg.evaluate("document.querySelector('[data-act=sgsms]').getAttribute('href')")
    check('A11 문자 보내기에 서명 링크와 번호가 들어 있다', sms.startswith('sms:01012345678') and 'sign.html%23t%3D' + 'e' * 36 in sms, sms[:200])
    await c.grant_permissions(['clipboard-read', 'clipboard-write'])
    await pg.click('[data-act=sgcopy]'); await pg.wait_for_timeout(600)
    sent = [x for x in S['rpc'] if x[0] == 'gw_sign_sent']
    clip = await pg.evaluate("navigator.clipboard.readText()")
    check('A12 카톡 글 복사 → 보낸 기록(gw_sign_sent)이 남고, 글에 이름·문서·링크가 있다', sent and sent[0][1] == {'p_party': 501, 'p_via': '카톡(복사)'} and '[검수] 홍점주님' in clip and 'sign.html#t=' + 'e' * 36 in clip, [sent, clip[:200]])
    await pg.goto(ROOT + FILE + '#/sign/77'); await pg.wait_for_timeout(2500)
    t = await pg.evaluate("document.querySelector('#view').innerText")
    check('A13 계약을 열면 서명할 사람·진행 기록·증명서 단추가 보인다', '서명할 사람' in t and '기록 사슬 일치' in t and '지금 상태 인쇄' in t and '이 계약 취소' in t, t[:400])
    # 이 화면에서 파일을 끌어다 놓아도 자료보관함(대화)으로 올라가지 않는다
    check('A14 전자계약 화면의 파일은 자료보관함에 올리지 않는다', S['docadd'] == 0, S['docadd'])
    check('A15 화면 오류 없음', not errs, errs)
    await c.close()

async def signer(b, W, tamper=False):
    img = open(os.path.join(FX, 't.png.jpg'), 'rb').read()
    hp = sha(img); src_hash = 'f' * 64; title = '[검수] 가맹계약서'
    dh = sha((title + '|' + src_hash + '|' + hp).encode())
    S = {'st': '열람', 'doc': '진행', 'ver': False, 'sub': None, 'vtries': 0}
    def doc():
        P = [{'id': 1, 'ord': 1, 'name': '[검수] 홍점주', 'role': '점주', 'phone': '010-****-5678', 'status': S['st'], 'sign_img': S['sub']['p_img'] if S['sub'] else '', 'signed_at': '2026-12-15T05:00:00Z' if S['sub'] else None, 'verified_at': '2026-12-15T04:59:00Z' if S['ver'] else None, 'verify_method': '휴대폰 번호 확인', 'sign_hash': 'ab' * 32 if S['sub'] else '', 'sign_ip': '1.2.3.4'}]
        return {'id': 9, 'title': title, 'kind': '계약서', 'msg': '[검수] 확인 부탁드려요', 'src_name': 'a.pdf', 'src_hash': src_hash, 'n_pages': 1, 'doc_hash': dh, 'status': S['doc'], 'created_by': '[검수] 본사', 'created_at': '2026-12-15T04:00:00Z', 'sealed_at': '2026-12-15T04:00:00Z', 'done_at': '2026-12-15T05:00:00Z' if S['doc'] == '완료' else None, 'final_hash': 'cd' * 32 if S['doc'] == '완료' else '', 'parties': P}
    c = await b.new_context(viewport={'width': W, 'height': 900}, has_touch=W < 600)
    async def h(route):
        u = route.request.url
        def j(x, st=200): return route.fulfill(status=st, content_type='application/json', body=json.dumps(x, ensure_ascii=False))
        if '/rpc/gw_portal_sign_get' in u:
            r = {'doc': doc(), 'me': {'id': 1, 'name': '[검수] 홍점주', 'role': '점주', 'phone': '010-****-5678', 'status': S['st'], 'verified': S['ver'], 'locked': False}}
            if S['doc'] == '완료': r.update({'events': [{'id': 1, 'at': '2026-12-15T04:00:00Z', 'action': '서명', 'who': '', 'party': '[검수] 홍점주', 'ip': '1.2.3.4', 'ua': 'Android Chrome/1', 'detail': {}, 'hash': '9' * 64}], 'chain_ok': True})
            return await j(r)
        if '/rpc/gw_portal_sign_verify' in u:
            body = json.loads(route.request.post_data); S['vtries'] += 1
            if body['p_phone'].replace('-', '') == '01012345678': S['ver'] = True; S['st'] = '확인'; return await j({'ok': True})
            return await j({'ok': False, 'left': 3})
        if '/rpc/gw_portal_sign_submit' in u:
            S['sub'] = json.loads(route.request.post_data); S['st'] = '서명'; S['doc'] = '완료'; return await j({'ok': True, 'done': True})
        if '/functions/v1/gw-sign' in u: return await j({'pages': [{'url': 'https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/sign/gw-docs/sign/x/p001.jpg?token=t', 'hash': hp}], 'src': '', 'src_name': '', 'ttl': 3600})
        if '/storage/v1/object/sign/' in u: return await route.fulfill(status=200, headers={'content-type': 'image/jpeg', 'access-control-allow-origin': '*'}, body=(img[:-10] + b'0123456789') if tamper else img)
        return await route.abort()
    await c.route('**/*supabase.co/**', h)
    pg = await c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    await pg.goto(ROOT + 'sign.html#t=' + '1' * 36); await pg.wait_for_timeout(2500)
    return c, pg, errs, S, dh

async def main2():
    async with async_playwright() as p:
        P = os.environ.get('HTTPS_PROXY')
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'] + ([f'--proxy-server={P}', '--proxy-bypass-list=127.0.0.1'] if P else []))
        await hq(b)
        c, pg, errs, S, dh = await signer(b, 390)
        t = await pg.evaluate("document.body.innerText")
        check('B01 서명자 화면: 문서 이름·요청 문구·지문 일치 안내', '[검수] 가맹계약서' in t and '[검수] 확인 부탁드려요' in t and '문서 지문이 일치해요' in t, t[:300])
        check('B02 처음에는 서명하기 단추가 꺼져 있고 남은 단계를 알려 준다', await pg.evaluate("document.querySelector('#go').disabled") and '본인 확인' in await pg.evaluate("document.querySelector('#bt').textContent"), '')
        await pg.fill('#ph', '01011112222'); await pg.click('#vbtn'); await pg.wait_for_timeout(500)
        vm = await pg.evaluate("document.querySelector('#vmsg').textContent")
        check('B03 번호가 틀리면 남은 횟수를 알려 준다', '맞지 않아요' in vm and '3번' in vm, vm)
        await pg.fill('#ph', '010-1234-5678'); await pg.click('#vbtn'); await pg.wait_for_timeout(600)
        check('B04 번호가 맞으면 본인 확인을 마친다', '본인 확인을 마쳤어요' in await pg.evaluate("document.body.innerText"), '')
        await pg.click('#a1'); await pg.click('#a2')
        await pg.evaluate("document.querySelector('#cv').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(200)
        box = await pg.evaluate("(()=>{const r=document.querySelector('#cv').getBoundingClientRect();return [r.x,r.y,r.width,r.height]})()")
        await pg.mouse.move(box[0] + 30, box[1] + 100); await pg.mouse.down()
        for i in range(20): await pg.mouse.move(box[0] + 30 + i * 12, box[1] + 100 + (30 if i % 2 else -30))
        await pg.mouse.up(); await pg.wait_for_timeout(200)
        en = await pg.evaluate("!document.querySelector('#go').disabled")
        check('B05 동의 두 개와 서명을 하면 서명하기 단추가 켜진다', en, await pg.evaluate("document.querySelector('#bt').textContent"))
        await pg.click('#go'); await pg.wait_for_timeout(2500)
        sub = S['sub'] or {}
        check('B06 서명을 보낼 때 다시 계산한 문서 지문·PNG 서명·동의를 보낸다', sub.get('p_doc_hash') == dh and str(sub.get('p_img', '')).startswith('data:image/png;base64,') and sub.get('p_agree') is True, {k: str(v)[:60] for k, v in sub.items()})
        t = await pg.evaluate("document.body.innerText")
        check('B07 모두 서명하면 완료 증명서(지문·서명·감사 기록)를 보여 준다', '전자서명 완료 증명서' in t and '기록 사슬 일치' in t and '쪽 그림 지문 모두 일치' in t and '감사 기록' in t and await pg.evaluate("!!document.querySelector('.cert img.sig')"), t[:400])
        check('B08 화면 오류 없음(휴대폰 폭)', not errs, errs)
        await c.close()
        c, pg, errs, S, dh = await signer(b, 1280, tamper=True)
        t = await pg.evaluate("document.body.innerText")
        check('B09 쪽 그림이 바뀌면 "지문이 맞지 않아요"를 띄우고 서명을 막는다', '문서 지문이 맞지 않아요' in t and await pg.evaluate("document.querySelector('#go').disabled"), t[:300])
        await c.close()
        c = await b.new_context(); pg = await c.new_page(); await pg.goto(ROOT + 'sign.html'); await pg.wait_for_timeout(800)
        check('B10 토큰 없는 링크는 열 수 없다고 알려 준다', '링크가 잘못됐어요' in await pg.evaluate("document.body.innerText"), '')
        await c.close(); await b.close()
    print(f'TOTAL {sum(R)} / {len(R)}'); sys.exit(0 if all(R) else 1)
asyncio.run(main2())
