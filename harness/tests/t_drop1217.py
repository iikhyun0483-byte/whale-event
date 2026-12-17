"""2026-12-17 끌어다 놓기 시험 (가짜 서버, 운영 서버에 아무것도 보내지 않음)
실제 마우스 끌어다 놓기와 같은 브라우저 신호(CDP Input.dispatchDragEvent, 진짜 파일 경로)를 써서 시험한다.
F 자료보관함: 점선 상자 제목에 빨리 놓기 · 검색칸 · 목록 · 제목 · 파일 고르기 단추 — 어디에 놓아도 저장(gw-docs 올림 + gw_doc_add)
G 다른 화면(연락처): 끌고 들어오면 놓을 칸이 크게 뜸 · '자료보관함에 저장'(화면 그대로) · 칸 밖에 놓아도 첫 칸 · '고래에게 보내기'
H 행사 화면: 화면의 파일 칸('행사 파일')에 바로 넣기
S 고래싸인: 문서함에서 놓아도 서명 요청으로 열림 · 만들던 문서가 있으면 바꿀지 묻기 · 큰 점선 상자
X 파일이 아닌 글자 끌기는 무시 · 휴대폰 390px 넘침 없음 · 화면 오류 없음
사용: python3 harness/tests/t_drop1217.py http://127.0.0.1:8790/   (캡처 저장: SHOT_DIR=폴더)
"""
import asyncio, json, os, sys, tempfile
SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 't_users1215.py'), encoding='utf-8').read()
exec(SRC.split('\nasync def main2')[0])
from playwright.async_api import async_playwright

SHOT = os.environ.get('SHOT_DIR', '')
TMP = tempfile.mkdtemp(prefix='qa-drop-')
TXT = os.path.join(TMP, 'qa-drop-test.txt'); open(TXT, 'w', encoding='utf-8').write('[시험] 끌어다 놓기 점검')
def _png(w=240, h=320):  # 고래싸인이 쪽 그림으로 바꿀 수 있는 크기의 진짜 PNG (흰 바탕)
    import zlib, struct
    raw = b''.join(b'\x00' + b'\xff\xff\xff' * w for _ in range(h))
    ch = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    return b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw)) + ch(b'IEND', b'')
PNG = os.path.join(TMP, 'qa-drop-photo.png'); open(PNG, 'wb').write(_png())
DOCX = os.path.join(TMP, 'qa-event.docx'); open(DOCX, 'wb').write(b'PK\x03\x04qa')

async def gopage(b, hash_, w=1280):
    st = {'role': 'admin', 'up': []}
    st.setdefault('rpc', []); st.setdefault('fn', []); st.setdefault('auth', []); st.setdefault('slug', 'gw-qa-u'); st.setdefault('orders', [])
    c = await b.new_context(viewport={'width': w, 'height': 900 if w > 500 else 844})
    await c.add_init_script(SESS)
    await c.add_init_script("localStorage.setItem('gw_me','\"[검수] 점검\"');localStorage.setItem('me','\"[검수] 점검\"')")
    base = make(st)
    async def h(route):
        u = route.request.url
        if '/storage/v1/object/gw-docs/' in u and route.request.method == 'POST':
            st['up'].append(u.split('/object/gw-docs/')[1]); return await route.fulfill(status=200, content_type='application/json', body='{"Key":"x"}')
        return await base(route)
    await c.route('**/*supabase.co/**', h); await c.route('**/cdn.jsdelivr.net/**', lambda r: r.abort())
    pg = await c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    await pg.goto(ROOT + 'gojue.html' + hash_); await pg.wait_for_timeout(3000)
    cdp = await c.new_cdp_session(pg)
    return c, pg, st, errs, cdp

def dd(files): return {'items': [], 'files': files, 'dragOperationsMask': 1}
async def enter(cdp, pg, x, y, files, overs=1):
    await cdp.send('Input.dispatchDragEvent', {'type': 'dragEnter', 'x': x, 'y': y, 'data': dd(files)})
    for i in range(overs):
        await cdp.send('Input.dispatchDragEvent', {'type': 'dragOver', 'x': x, 'y': y, 'data': dd(files)}); await pg.wait_for_timeout(20)
async def drop(cdp, pg, x, y, files):
    await cdp.send('Input.dispatchDragEvent', {'type': 'dragOver', 'x': x, 'y': y, 'data': dd(files)})
    await cdp.send('Input.dispatchDragEvent', {'type': 'drop', 'x': x, 'y': y, 'data': dd(files)})
async def center(pg, sel, dy=None):
    bb = await pg.locator(sel).first.bounding_box(); return bb['x'] + min(30, bb['width'] / 2), bb['y'] + (dy if dy is not None else bb['height'] / 2)
async def shot(pg, name):
    if SHOT: await pg.screenshot(path=os.path.join(SHOT, name))
ZONES = "[...document.querySelectorAll('#dzl .dz')].map(z=>z.querySelector('b').innerText)"
OV = "!document.getElementById('dropov').hidden"

async def main():
    allerr = []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        # ── F 자료보관함: 예전에 안 되던 곳 전부 ──
        for k, sel, label in [('F01', '#dropT', '점선 상자 제목에 바로 놓기(예전에 실패)'), ('F02', '#fq', '검색칸 위에 놓기'), ('F03', '#flist', '자료 목록 위에 놓기'),
                              ('F04', '#view .h h2', '화면 제목 위에 놓기'), ('F05', '#drop label', '파일 고르기 단추 위에 놓기')]:
            c, pg, st, errs, cdp = await gopage(b, '#/files')
            x, y = await center(pg, sel)
            await enter(cdp, pg, x, y, [TXT])
            ov = await pg.evaluate(OV); zs = await pg.evaluate(ZONES)
            if k == 'F01': await shot(pg, '1-files-drag.png')
            await drop(cdp, pg, x, y, [TXT]); await pg.wait_for_timeout(1500)
            add = [x2[1]['p'] for x2 in st['rpc'] if x2[0] == 'gw_doc_add']
            check(f'{k} 자료보관함 {label} → 저장됨(파일 1번 올림 + 자료 1건 기록) · 놓을 칸 "자료보관함에 저장"',
                  ov and zs == ['자료보관함에 저장'] and len(st['up']) == 1 and len(add) == 1 and add[0]['file_name'] == 'qa-drop-test.txt' and add[0]['body'].startswith('[시험]') and pg.url.endswith('#/files'),
                  {'ov': ov, 'zones': zs, 'up': st['up'], 'add': [a.get('file_name') for a in add], 'url': pg.url[-12:]})
            if k == 'F01':
                await pg.wait_for_timeout(300); await shot(pg, '2-files-saved.png')
                t = await pg.evaluate("(document.getElementById('toast')||{}).innerText||''")
                check('F06 저장 뒤 "자료보관함에 저장했어요" 알림 · 놓을 칸 사라짐', '저장했어요' in t and not await pg.evaluate(OV), t)
            allerr += errs; await c.close()
        # 여러 개 한 번에
        c, pg, st, errs, cdp = await gopage(b, '#/files'); x, y = await center(pg, '#flist')
        await enter(cdp, pg, x, y, [TXT, PNG]); await drop(cdp, pg, x, y, [TXT, PNG]); await pg.wait_for_timeout(1800)
        check('F07 파일 2개를 한 번에 놓으면 2개 다 저장', len(st['up']) == 2 and len([1 for r in st['rpc'] if r[0] == 'gw_doc_add']) == 2, st['up'])
        allerr += errs; await c.close()

        # ── G 다른 화면 ──
        c, pg, st, errs, cdp = await gopage(b, '#/contacts')
        await enter(cdp, pg, 640, 450, [PNG], overs=2)
        zs = await pg.evaluate(ZONES); await shot(pg, '3-global-drag.png')
        check('G01 연락처 화면에 끌고 들어오면 놓을 칸 2개("자료보관함에 저장" 먼저, "고래에게 보내기")', await pg.evaluate(OV) and zs == ['자료보관함에 저장', '고래에게 보내기'], zs)
        x, y = await center(pg, '#dzl .dz:nth-child(1)')
        await drop(cdp, pg, x, y, [PNG]); await pg.wait_for_timeout(1500)
        t = await pg.evaluate("(document.getElementById('toast')||{}).innerText||''"); await shot(pg, '4-global-saved.png')
        check('G02 "자료보관함에 저장" 칸에 놓으면 화면은 연락처 그대로 · 저장 · "자료보관함 보기" 단추', pg.url.endswith('#/contacts') and len(st['up']) == 1 and '자료보관함 보기' in t, {'url': pg.url[-12:], 'up': st['up'], 't': t})
        # 칸 밖(맨 위 귀퉁이)에 놓기
        await enter(cdp, pg, 10, 10, [TXT]); await drop(cdp, pg, 10, 10, [TXT]); await pg.wait_for_timeout(1500)
        check('G03 칸 밖에 놓아도 첫 칸(자료보관함 저장)으로 들어감', len(st['up']) == 2, st['up'])
        # 그만두기: 화면 밖으로 빼기(더 이상 신호 없음) → 칸이 사라짐
        await enter(cdp, pg, 640, 450, [TXT]); await pg.wait_for_timeout(1000)
        check('G04 끌다가 화면 밖으로 빼면 놓을 칸이 저절로 사라짐(파일 안 올림)', not await pg.evaluate(OV) and len(st['up']) == 2, len(st['up']))
        await enter(cdp, pg, 640, 450, [TXT]); await pg.keyboard.press('Escape'); await pg.wait_for_timeout(100)
        check('G05 Esc 로 그만두기', not await pg.evaluate(OV), '')
        # 고래에게 보내기
        await enter(cdp, pg, 640, 450, [TXT], overs=1); x, y = await center(pg, '#dzl .dz:nth-child(2)')
        await enter(cdp, pg, x, y, [TXT], overs=2)
        on = await pg.evaluate("(document.querySelector('#dzl .dz.on b')||{}).innerText||''")
        await drop(cdp, pg, x, y, [TXT]); await pg.wait_for_timeout(2500)
        chat = await pg.evaluate("JSON.stringify(CHAT.filter(m=>m.files).map(m=>m.files))")
        check('G06 "고래에게 보내기" 칸 위에 오면 그 칸이 밝아지고, 놓으면 대화로 가서 저장 + 고래가 읽기 시작', on == '고래에게 보내기' and pg.url.endswith('#/home') and len(st['up']) == 3 and 'qa-drop-test.txt' in chat, {'on': on, 'url': pg.url[-10:], 'up': len(st['up']), 'chat': chat})
        allerr += errs; await c.close()
        # 첫 화면(대화)에서는 고래가 먼저
        c, pg, st, errs, cdp = await gopage(b, '#/home'); await enter(cdp, pg, 640, 450, [TXT]); zs = await pg.evaluate(ZONES)
        check('G07 첫 화면(대화)에서는 "고래에게 보내기"가 첫 칸', zs == ['고래에게 보내기', '자료보관함에 저장'], zs)
        await pg.keyboard.press('Escape'); allerr += errs; await c.close()
        # 글자 끌기는 무시
        c, pg, st, errs, cdp = await gopage(b, '#/contacts')
        await cdp.send('Input.dispatchDragEvent', {'type': 'dragEnter', 'x': 640, 'y': 450, 'data': {'items': [{'mimeType': 'text/plain', 'data': 'hello'}], 'dragOperationsMask': 1}})
        await cdp.send('Input.dispatchDragEvent', {'type': 'dragOver', 'x': 640, 'y': 450, 'data': {'items': [{'mimeType': 'text/plain', 'data': 'hello'}], 'dragOperationsMask': 1}})
        check('X01 파일이 아닌 글자를 끌면 놓을 칸이 뜨지 않음', not await pg.evaluate(OV), '')
        await cdp.send('Input.dispatchDragEvent', {'type': 'drop', 'x': 640, 'y': 450, 'data': {'items': [{'mimeType': 'text/plain', 'data': 'hello'}], 'dragOperationsMask': 1}})
        allerr += errs; await c.close()

        # ── H 행사 화면 파일 칸 ──
        c, pg, st, errs, cdp = await gopage(b, '#/c/event')
        has = await pg.evaluate("!!document.getElementById('csF')")
        await enter(cdp, pg, 640, 450, [DOCX]); zs = await pg.evaluate(ZONES); await shot(pg, '5-event-drag.png')
        x, y = await center(pg, '#dzl .dz:nth-child(1)'); await drop(cdp, pg, x, y, [DOCX]); await pg.wait_for_timeout(600)
        r = await pg.evaluate("(()=>{const i=document.getElementById('csF'),w=document.getElementById('csW');return {f:i&&i.files[0]?i.files[0].name:'',w:w&&!w.hidden?w.innerText:''}})()")
        check('H01 행사 화면: 첫 칸이 "1. 행사 파일…에 넣기" · 놓으면 행사 파일 칸에 들어가고 워드 안내가 뜸(자료보관함엔 안 올림)', has and zs and zs[0].startswith('"1. 행사 파일') and r['f'] == 'qa-event.docx' and '워드' in r['w'] and not st['up'], {'zones': zs, 'r': r, 'up': st['up']})
        allerr += errs; await c.close()

        # ── S 고래싸인 ──
        c, pg, st, errs, cdp = await gopage(b, '#/sign')
        await enter(cdp, pg, 640, 450, [PNG]); zs = await pg.evaluate(ZONES); await shot(pg, '6-sign-drag.png')
        check('S01 고래싸인 문서함에 끌고 오면 첫 칸 "서명 요청 문서로 열기"', zs and zs[0] == '서명 요청 문서로 열기', zs)
        await drop(cdp, pg, 640, 450, [PNG]); await pg.wait_for_timeout(2500)
        r = await pg.evaluate("({u:location.hash,f:SG.files.map(f=>f.name),m:SG.mode,step:SG.step,err:SG.err})")
        await shot(pg, '7-sign-opened.png')
        check('S02 놓으면 서명 요청(1. 문서)으로 넘어가 그 파일로 열림', r['u'] == '#/sign/new' and r['f'] == ['qa-drop-photo.png'] and r['m'] == 'file' and r['step'] == 1, r)
        await pg.evaluate("SG.step=2"); await enter(cdp, pg, 640, 450, [TXT]); await drop(cdp, pg, 640, 450, [TXT]); await pg.wait_for_timeout(500)
        q = await pg.evaluate("(document.getElementById('a2t')||{}).innerText||''")
        await pg.click('#a2n'); await pg.wait_for_timeout(300)
        r2 = await pg.evaluate("({f:SG.files.map(f=>f.name),step:SG.step})")
        check('S03 만들던 문서(2단계)가 있으면 "이 파일로 바꿀까요?" 묻고, 그만두면 그대로', '바꿀까요' in q and r2 == {'f': ['qa-drop-photo.png'], 'step': 2}, [q, r2])
        allerr += errs; await c.close()
        c, pg, st, errs, cdp = await gopage(b, '#/sign/new')
        await pg.evaluate("SG.mode='file';draw(true)"); await pg.wait_for_timeout(300)
        bx = await pg.evaluate("(()=>{const d=document.querySelector('.sgdrop');if(!d)return null;const r=d.getBoundingClientRect();return {h:Math.round(r.height),t:d.innerText.replace(/\\s+/g,' '),svg:!!d.querySelector('svg'),btn:!!d.querySelector('.sgpick')}})()")
        await pg.locator('.sgdrop').scroll_into_view_if_needed(); await shot(pg, '8-sign-box.png')
        check('S04 고래싸인 파일 상자: 높이 200px 이상 · 그림 · "파일 고르기" 단추 · "어디에나 끌어다 놓으세요" · 형식 표시', bx and bx['h'] >= 200 and bx['svg'] and bx['btn'] and '어디에나 끌어다 놓으세요' in bx['t'] and 'PDF' in bx['t'] and '한글' in bx['t'], bx)
        await pg.evaluate("SG.mode='form';draw(true)"); await pg.wait_for_timeout(200)
        hint = await pg.evaluate("document.getElementById('view').innerText.includes('계약서 파일이 있으면 이 화면 어디에나 끌어다 놓으세요')")
        check('S05 양식 모드에서도 "계약서 파일이 있으면 어디에나 끌어다 놓으세요" 안내', hint, '')
        allerr += errs; await c.close()

        # ── 휴대폰 390px ──
        c, pg, st, errs, cdp = await gopage(b, '#/contacts', w=390)
        await enter(cdp, pg, 200, 400, [TXT]); sw = await pg.evaluate('document.documentElement.scrollWidth')
        ow = await pg.evaluate("document.querySelector('#dropov .dzw').getBoundingClientRect().width"); await shot(pg, '9-mobile-drag.png')
        check('X02 390px: 놓을 칸이 화면 안에 들어감(옆 넘침 없음)', sw <= 390 and ow <= 390, [sw, ow])
        await pg.keyboard.press('Escape'); allerr += errs; await c.close()
        check('E01 화면 오류 없음', not allerr, allerr)
        await b.close()
    print(f'TOTAL {sum(R)} / {len(R)}')

asyncio.run(main())
