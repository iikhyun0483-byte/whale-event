"""2026-12-14 행사 원본 파일로 주문 모으기 만들기 시험 (가짜 서버, 운영 서버에 아무것도 보내지 않음)
F01 워드(docx) 표를 읽는다(브랜드 빈칸은 윗줄 브랜드로 채움) · F02 표 줄 사진 11장을 상품 이름과 짝지음
F03 '광선비 N원' 줄을 읽는다 · F04 주문 모으기 카드 실행 → 사진 올림·img 주소·광선비·안내 60자
F05 대화창 '주문 모으기 시작해줘' → 할 일이 아니라 실제 주문 모으기 카드 + 파일 올리라는 안내
F06 claude.ai 링크만 붙이면 '원본 파일을 올려 주세요' 안내(고래 서버 안 부름) · F07 파일 올린 뒤 '주문 모으기 만들어 줘'는 고래(AI)에게 감
사용: python3 harness/tests/t_evfile1214.py http://127.0.0.1:8790/
"""
import asyncio, json, os, sys, base64
SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 't_hold1212.py'), encoding='utf-8').read()
exec(SRC.split('\nasync def main')[0])
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
DOCX = base64.b64encode(open(os.path.join(HERE, 'fixtures', 'ev_dalmore_tamnavulin.docx'), 'rb').read()).decode()
JSZIP = '/tmp/jz/node_modules/jszip/dist/jszip.min.js'
async def page(b, log):
    scn = {'slug': 'gw-qa-f', 'orders': []}
    c = await ctx(b, 390, scn)
    base = mock(scn)
    async def h(route):
        u = route.request.url; m = route.request.method
        if '/storage/v1/object/gw-photos/' in u and m == 'POST':
            log.append(('PHOTO', u.split('/gw-photos/')[1], len(route.request.post_data_buffer or b''))); return await route.fulfill(status=200, content_type='application/json', body='{"Key":"x"}')
        if '/storage/v1/object/gw-docs/' in u and m == 'POST':
            log.append(('DOC', u.split('/gw-docs/')[1])); return await route.fulfill(status=200, content_type='application/json', body='{"Key":"x"}')
        if '/functions/v1/' in u and m == 'POST':
            try: log.append(('AIQ', json.loads(route.request.post_data or '{}').get('q', '')))
            except Exception: pass
        if '/rest/v1/rpc/' in u:
            fn = u.split('/rest/v1/rpc/')[1].split('?')[0]
            if fn in ('gw_create_campaign', 'gw_save_task', 'gw_request_create', 'event_mall_setup', 'event_mall_automatch'):
                log.append((fn, json.loads(route.request.post_data or '{}')))
                out = {'gw_create_campaign': {'slug': 'gw-qa-new', 'token': 't' * 24}, 'event_mall_automatch': {'ok': True, 'matched': 2, 'missing': 9}}.get(fn, {'ok': True})
                return await route.fulfill(status=200, content_type='application/json', body=json.dumps(out))
        if '/functions/v1/' in u:
            log.append(('AI', u.split('/functions/v1/')[1])); return await route.fulfill(status=200, content_type='application/json', body=json.dumps({'answer': '[검수] 답', 'actions': [{'act': 'collect_new', 'args': {'title': '2027년 1월 달모어 / 탐나불린 행사', 'deadline': '2099-12-21', 'items': '달모어 12년 700ml 6 103000원'}}]}))
        return await base(route)
    await c.route('**/*supabase.co/**', h)
    await c.route('https://cdn.jsdelivr.net/npm/jszip@3.10.1/dist/jszip.min.js', lambda r: r.fulfill(status=200, content_type='application/javascript', path=JSZIP))
    pg = await c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    await pg.goto(ROOT + FILE + '#/home'); await pg.wait_for_timeout(3500)
    return c, pg, errs
MKFILE = "(()=>{const b=Uint8Array.from(atob(%s),c=>c.charCodeAt(0));return new File([b],'20261214_달모어탐나불린_1월_행사.docx',{type:'application/vnd.openxmlformats-officedocument.wordprocessingml.document'})})()"
async def main2():
    async with async_playwright() as p:
        P = os.environ.get('HTTPS_PROXY')
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'] + ([f'--proxy-server={P}', '--proxy-bypass-list=127.0.0.1'] if P else []))
        log = []; c, pg, errs = await page(b, log)
        r = await pg.evaluate("async()=>{const f=" + (MKFILE % json.dumps(DOCX)) + ";const t=await fileText(f,'.docx');return{t,n:DOCIMG.length,keys:DOCIMG.map(x=>x.key),items:DOCITEMS.slice()}}")
        t = r['t']
        check('F01 워드 표를 읽고 빈 브랜드 칸은 윗줄 브랜드로 채운다', '달모어 | 12년 셰리 | 6 | 700 | 150,700 | 142,500 | 6,000' in t and '탐나불린 | 저먼피노누아' in t and '광고선전비' in t, t[:500])
        check('F02 표 줄 사진 11장을 상품 이름과 짝지어 둔다', r['n'] == 11 and '달모어12년셰리' in r['keys'] and '탐나불린쇼비뇽블랑' in r['keys'], r['keys'])
        check('F02b 표에서 상품 줄 11개를 바로 만든다(할인가·입수·광선비 그대로)', len(r['items']) == 11 and r['items'][0] == '달모어 12년 700ml 6입 103,000원 광선비 5,000원' and r['items'][8] == '탐나불린 저먼피노누아 700ml 6입 43,400원 광선비 2,000원', r['items'])
        it = await pg.evaluate("parseItems('달모어 12년 700ml 6입 103,000원 광선비 5,000원\\n탐나불린 더블캐스크 700ml 6입 43,400원 광고선전비 5,000원')")
        check('F03 "광선비 N원"을 읽고 상품명·가격은 그대로', it[0]['name'] == '달모어 12년' and it[0]['price'] == '103000' and it[0]['ad'] == '5000' and it[1]['name'] == '탐나불린 더블캐스크' and it[1]['ad'] == '5000', it)
        lines = '\\n'.join(['달모어 12년 700ml 6입 103,000원 광선비 5,000원', '달모어 12년 셰리 700ml 6입 142,500원 광선비 6,000원', '탐나불린 저먼피노누아 700ml 6입 43,400원 광선비 2,000원', '[검수] 파일에 없는 상품 700ml 6입 10,000원'])
        res = await pg.evaluate("async(L)=>{const r=await ACTX.collect_new.run({title:'[검수] 1월 행사',deadline:'2099-12-21',period:'가'.repeat(80),items:L});return r}", lines)
        cc = [x[1]['p'] for x in log if x[0] == 'gw_create_campaign']; ph = [x for x in log if x[0] == 'PHOTO']
        items = cc[0]['items'] if cc else []
        imgs = [bool(i.get('img')) for i in items]
        check('F04a 주문 모으기를 만들 때 파일 속 같은 이름 상품 사진을 올리고 주소를 붙인다(없는 상품은 사진 없음)', imgs == [True, True, True, False] and len(ph) == 3 and all(x[1].startswith('h/ev/') and x[2] > 1000 for x in ph) and all(i['img'].startswith('https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/ev/') for i in items[:3]), [items, ph])
        check('F04b "12년"과 "12년 셰리" 사진이 서로 다른 사진', len(items) > 1 and items[0].get('img') != items[1].get('img'), [i.get('img') for i in items[:2]])
        check('F04c 광선비가 들어가고 안내는 60자로 잘라 보낸다', items and items[0]['ad'] == '5000' and len(cc[0]['period']) == 60, cc[0]['period'] if cc else '')
        check('F04d 결과 안내에 사진 장수', '상품 사진 3장' in (res or {}).get('msg', ''), res)
        await c.close()
        log = []; c, pg, errs = await page(b, log)
        await pg.fill('#q', '달모어 탐나불린 행사 주문 모으기 시작해줘'); await pg.press('#q', 'Enter'); await pg.wait_for_timeout(1200)
        body = await pg.evaluate('document.body.innerText')
        hasBtn = await pg.evaluate("[...document.querySelectorAll('button')].some(x=>x.innerText.includes('주문 모으기 시작 (점주 링크 만들기)'))")
        check('F05 "주문 모으기 시작해줘" → 할 일이 아니라 실제 주문 모으기 카드와 파일 올리기 안내', hasBtn and '행사 원본 파일' in body and not [x for x in log if x[0] in ('gw_save_task', 'gw_request_create')], body[-400:])
        n0 = len([x for x in log if x[0] == 'AI'])
        await pg.fill('#q', '이 링크로 주문 발주 링크 만들어줘 https://claude.ai/public/artifacts/abc'); await pg.press('#q', 'Enter'); await pg.wait_for_timeout(1200)
        body = await pg.evaluate('document.body.innerText')
        check('F06 claude.ai 링크만 붙이면 원본 파일을 올려 달라고 안내(고래 서버 안 부름)', '링크 속 내용은 고래가 열어 볼 수 없어요' in body and len([x for x in log if x[0] == 'AI']) == n0, [x for x in log if x[0] == 'AI'])
        await c.close()
        log = []; c, pg, errs = await page(b, log)
        await pg.evaluate("CHAT.push({role:'user',text:'',files:['행사.docx']},{role:'gorae',text:'[검수] 읽었어요'});DOCITEMS.push('[검수] 파일 상품 700ml 6입 10,000원 광선비 1,000원')")
        n0 = len([x for x in log if x[0] == 'AI'])
        await pg.fill('#q', '이 파일로 주문 모으기 만들어 줘'); await pg.press('#q', 'Enter'); await pg.wait_for_timeout(2500)
        check('F07 파일을 올린 뒤 "주문 모으기 만들어 줘"는 고래(AI)가 파일을 보고 카드를 만든다', len([x for x in log if x[0] == 'AI']) > n0 and not [x for x in log if x[0] in ('gw_save_task',)], [x for x in log if x[0] == 'AI'])
        ti = await pg.evaluate("(CHAT.slice().reverse().find(m=>m.acts&&m.acts.length)||{acts:[{v:{}}]}).acts[0].v.title")
        check('F07b "이 파일로 주문 모으기"라고 해도 행사 이름이 "파일로 주문 모으기"로 바뀌지 않는다', ti == '2027년 1월 달모어 / 탐나불린 행사', ti)
        iv = await pg.evaluate("(CHAT.slice().reverse().find(m=>m.acts&&m.acts.length)||{acts:[{v:{}}]}).acts[0].v.items")
        check('F07c 워드 파일을 올린 대화에서는 고래가 적은 상품 줄 대신 파일 표에서 읽은 줄을 쓴다(가격·광선비 빠짐 방지)', iv == '[검수] 파일 상품 700ml 6입 10,000원 광선비 1,000원', iv)
        p2 = await pg.evaluate("parseItems('달모어 12년 700ml 6 103000')[0]")
        check('F03c "원" 없이 "700ml 6 103000"이어도 가격·입수·이름을 바르게 읽는다', p2['price'] == '103000' and p2['pack'] == '6' and p2['name'] == '달모어 12년', p2)
        pk = await pg.evaluate("parseItems('달모어 12년 700ml 6 103000원')[0]")
        check('F03b "700ml 6 103000원"처럼 입 없이 적어도 6병 들이로 읽는다', pk['pack'] == '6' and pk['price'] == '103000' and pk['name'] == '달모어 12년', pk)
        await c.close()
        log = []; c, pg, errs3 = await page(b, log)
        await pg.goto(ROOT + FILE + '#/c/event'); await pg.wait_for_timeout(2500)
        sec = await pg.evaluate("(document.querySelector('section.cstart')||{}).innerText||''")
        top = await pg.evaluate("(()=>{const a=document.querySelector('section.cstart'),b=document.querySelector('#tT');return !!(a&&b&&(a.compareDocumentPosition(b)&Node.DOCUMENT_POSITION_FOLLOWING))})()")
        check('F09 행사·광선비 맨 위에 "주문 모으기 만들기"(1 파일 · 2 마감 · 3 만들기)가 할 일 칸보다 먼저 보인다', '점주 주문 링크 만들기' in sec and '3. 링크 만들기' in sec and '1. 행사 파일' in sec and '2. 마감 날짜' in sec and top, sec[:200])
        await pg.click('[data-act="cstart"]'); await pg.wait_for_timeout(500)
        check('F10 파일 없이 누르면 1번을 고르라고 안내하고 아무것도 안 보낸다', not [x for x in log if (x[0] == 'AIQ' and x[1]) or x[0] == 'DOC'], [x for x in log if x[0] in ('AIQ', 'DOC')])
        await pg.set_input_files('#csF', os.path.join(HERE, 'fixtures', 'ev_dalmore_tamnavulin.docx')); await pg.fill('#csD', '2099-12-21')
        await pg.click('[data-act="cstart"]'); await pg.wait_for_timeout(4000)
        q = [x[1] for x in log if x[0] == 'AIQ']; docs = [x for x in log if x[0] == 'DOC']
        check('F11 파일·마감을 넣고 누르면 자료보관함에 올리고 고래에게 "이 파일로 주문 모으기 … 마감 12월 21일"로 보낸다', docs and any('주문 모으기' in x and '12월 21일' in x for x in q) and '#/home' in pg.url, [q, docs, pg.url])
        chips = await pg.evaluate("homeChips().map(c=>c.t)")
        check('F12 첫 화면 단추에 "주문 모으기 만들기"가 있다', '점주 주문 링크 만들기' in chips, chips)
        errs += errs3
        check('F08 화면 오류 없음', not errs, errs)
        await c.close(); await b.close()
    print(f'TOTAL {sum(R)} / {len(R)}'); sys.exit(0 if all(R) else 1)
asyncio.run(main2())
