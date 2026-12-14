"""2026-12-14 '가급적 워드로' 안내 시험 (가짜 서버, 운영 서버에 아무것도 보내지 않음)
W01 행사·광선비 '점주 주문 링크 만들기' 1번 칸에 '가급적 워드로 · 워드(.docx) 파일이 제일 좋아요'와 이유가 보인다
W02 워드가 아닌 파일을 고르면 '워드 원본으로 바꿔 주세요', 워드를 고르면 '워드 파일이에요', 비우면 사라짐
W03 대화창 '주문 모으기 시작해줘' 안내에도 '가급적 워드(.docx)로 · 워드가 제일 좋아요'
W04 워드 파일·마감을 넣고 누르면 예전처럼 자료보관함에 올리고 고래에게 보낸다 · W05 360px에서 옆으로 넘치지 않음 · W06 화면 오류 없음
사용: python3 harness/tests/t_wordhint1214.py http://127.0.0.1:8790/
"""
import asyncio, json, os, sys, io, zipfile
SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 't_hold1212.py'), encoding='utf-8').read()
exec(SRC.split('\nasync def main')[0])
from playwright.async_api import async_playwright
JSZIP = '/tmp/jz/node_modules/jszip/dist/jszip.min.js'
def docx():
    W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
    row = lambda cs: '<w:tr>' + ''.join(f'<w:tc><w:p><w:r><w:t>{c}</w:t></w:r></w:p></w:tc>' for c in cs) + '</w:tr>'
    doc = f'<?xml version="1.0" encoding="UTF-8"?><w:document xmlns:w="{W}"><w:body><w:p><w:r><w:t>시험 행사</w:t></w:r></w:p><w:tbl>{row(["브랜드","품목","입수","용량","할인가","광고선전비"])}{row(["시험","라거","6","700","103,000","5,000"])}</w:tbl></w:body></w:document>'
    b = io.BytesIO()
    with zipfile.ZipFile(b, 'w') as z:
        z.writestr('[Content_Types].xml', '<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="xml" ContentType="application/xml"/></Types>')
        z.writestr('word/document.xml', doc)
    return b.getvalue()
async def page(b, log, w=390):
    scn = {'slug': 'gw-qa-w', 'orders': []}
    c = await ctx(b, w, scn); base = mock(scn)
    async def h(route):
        u = route.request.url; m = route.request.method
        if '/storage/v1/object/gw-docs/' in u and m == 'POST':
            log.append(('DOC', u.split('/gw-docs/')[1])); return await route.fulfill(status=200, content_type='application/json', body='{"Key":"x"}')
        if '/functions/v1/' in u and m == 'POST':
            try: log.append(('AIQ', json.loads(route.request.post_data or '{}').get('q', '')))
            except Exception: pass
            return await route.fulfill(status=200, content_type='application/json', body=json.dumps({'answer': '[검수] 답'}))
        if '/rest/v1/rpc/' in u and u.split('/rest/v1/rpc/')[1].split('?')[0] in ('gw_save_task', 'gw_request_create', 'gw_create_campaign'):
            log.append(('WRITE', u)); return await route.fulfill(status=200, content_type='application/json', body='{"ok":true}')
        return await base(route)
    await c.route('**/*supabase.co/**', h)
    await c.route('https://cdn.jsdelivr.net/npm/jszip@3.10.1/dist/jszip.min.js', lambda r: r.fulfill(status=200, content_type='application/javascript', path=JSZIP))
    pg = await c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    return c, pg, errs
async def main2():
    D = docx(); allerrs = []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        log = []; c, pg, errs = await page(b, log)
        await pg.goto(ROOT + FILE + '#/c/event'); await pg.wait_for_timeout(3000)
        sec = await pg.evaluate("(document.querySelector('section.cstart')||{}).innerText||''")
        check('W01 1번 칸에 "가급적 워드로 · 워드(.docx) 파일이 제일 좋아요"와 이유(사진·가격·광선비)가 보인다', '1. 행사 파일 — 가급적 워드로' in sec and '워드(.docx) 파일이 제일 좋아요' in sec and '사진이 안 붙' in sec and '2. 마감 날짜' in sec and '3. 링크 만들기' in sec, sec[:400])
        w0 = await pg.evaluate("document.querySelector('#csW').hidden")
        await pg.set_input_files('#csF', {'name': '행사.pdf', 'mimeType': 'application/pdf', 'buffer': b'%PDF-1.4 x'}); await pg.wait_for_timeout(200)
        w1 = await pg.evaluate("(e=>e.hidden?'':e.innerText)(document.querySelector('#csW'))")
        await pg.set_input_files('#csF', {'name': '행사.xlsx', 'mimeType': 'application/vnd.ms-excel', 'buffer': b'x'}); await pg.wait_for_timeout(200)
        w1b = await pg.evaluate("(e=>e.hidden?'':e.innerText)(document.querySelector('#csW'))")
        await pg.set_input_files('#csF', {'name': '시험 행사.DOCX', 'mimeType': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', 'buffer': D}); await pg.wait_for_timeout(200)
        w2 = await pg.evaluate("(e=>e.hidden?'':e.innerText)(document.querySelector('#csW'))")
        await pg.set_input_files('#csF', []); await pg.wait_for_timeout(200)
        w3 = await pg.evaluate("document.querySelector('#csW').hidden")
        check('W02a 처음에는 안내 줄이 숨어 있고, PDF·엑셀을 고르면 "워드가 아니에요 … 바꿔 주세요"', w0 and all('워드가 아니에요' in x and '바꿔 주세요' in x and '이대로 만들어도 돼요' in x for x in (w1, w1b)), [w0, w1, w1b])
        check('W02b 워드를 고르면(.DOCX 대문자도) "워드 파일이에요", 비우면 사라진다', w2.startswith('워드 파일이에요') and w3, [w2, w3])
        sent = [x for x in log if (x[0] == 'AIQ' and x[1]) or x[0] in ('DOC', 'WRITE')]
        check('W02c 파일만 골라서는 질문·파일·저장을 아무것도 보내지 않는다', not sent, sent)
        DS = "(()=>{const i=document.querySelector('#csD'),h=document.querySelector('.dpick .dph');return{ph:!!h&&getComputedStyle(h).display!=='none'&&h.innerText,col:getComputedStyle(i).color}})()"
        d0 = await pg.evaluate(DS)
        await pg.fill('#csD', '2099-12-21'); await pg.wait_for_timeout(100); d1 = await pg.evaluate(DS)
        await pg.fill('#csD', ''); await pg.wait_for_timeout(100); d2 = await pg.evaluate(DS)
        check('W07 마감 칸이 비어 있으면 "날짜를 눌러 골라 주세요"가 보이고, 날짜를 고르면 사라지고 날짜 글자가 보인다(지우면 다시 보임)', d0['ph'] == '날짜를 눌러 골라 주세요' and d0['col'] == 'rgba(0, 0, 0, 0)' and d1['ph'] is False and d1['col'] != 'rgba(0, 0, 0, 0)' and d2['ph'] == '날짜를 눌러 골라 주세요', [d0, d1, d2])
        await pg.set_input_files('#csF', {'name': '시험 행사.docx', 'mimeType': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', 'buffer': D}); await pg.fill('#csD', '2099-12-21')
        await pg.click('[data-act="cstart"]'); await pg.wait_for_timeout(4000)
        q = [x[1] for x in log if x[0] == 'AIQ']; docs = [x for x in log if x[0] == 'DOC']
        check('W04 워드 파일·마감을 넣고 누르면 자료보관함에 올리고 고래에게 "이 파일로 주문 모으기 … 마감 12월 21일"로 보낸다', docs and any('주문 모으기' in x and '12월 21일' in x for x in q) and '#/home' in pg.url, [q, docs, pg.url])
        allerrs += errs; await c.close()
        log = []; c, pg, errs = await page(b, log)
        await pg.goto(ROOT + FILE + '#/home'); await pg.wait_for_timeout(3000)
        await pg.fill('#q', '달모어 탐나불린 행사 주문 모으기 시작해줘'); await pg.press('#q', 'Enter'); await pg.wait_for_timeout(1200)
        body = await pg.evaluate('document.body.innerText')
        check('W03 대화창 안내에도 "가급적 워드(.docx)로 · 워드가 제일 좋아요"(고래 서버·저장 안 부름)', '행사 원본 파일' in body and '가급적 워드(.docx)로 올려 주세요' in body and '워드가 제일 좋아요' in body and not [x for x in log if x[0] in ('WRITE',)], body[-500:])
        allerrs += errs; await c.close()
        for w in (360, 1280):
            log = []; c, pg, errs = await page(b, log, w)
            await pg.goto(ROOT + FILE + '#/c/event'); await pg.wait_for_timeout(3000)
            await pg.set_input_files('#csF', {'name': '행사.pdf', 'mimeType': 'application/pdf', 'buffer': b'%PDF-1.4 x'}); await pg.wait_for_timeout(200)
            m = await pg.evaluate("(()=>{const s=document.querySelector('section.cstart'),r=s.getBoundingClientRect(),de=document.documentElement;const kids=[...s.querySelectorAll('*')].filter(e=>e.getBoundingClientRect().right>r.right+1||e.getBoundingClientRect().left<r.left-1).map(e=>e.id||e.tagName);return{over:de.scrollWidth>de.clientWidth+1,kids,w:r.width}})()")
            check(f'W05 {w}px: 카드 안 글자·칸이 옆으로 넘치지 않는다', not m['over'] and not m['kids'], m)
            await pg.locator('section.cstart').screenshot(path=f'/tmp/p16/wordhint_{w}.png')
            allerrs += errs; await c.close()
        check('W06 화면 오류 없음', not allerrs, allerrs)
        await b.close()
    print(f'TOTAL {sum(R)} / {len(R)}'); sys.exit(0 if all(R) else 1)
asyncio.run(main2())
