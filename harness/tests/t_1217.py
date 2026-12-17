"""2026-12-17 김익현 이사 지시 3건 시험 (가짜 서버, 운영 서버에 아무것도 보내지 않음)
U 직원 관리: 멈춘 계정에만 '목록에서 지우기' → gw_user_hide(숨김, 완전 삭제 아님) · '지운 계정' 접기 칸 · 되살리기
S 사이드바: '모든 기능'이 검색·고래 AI 에이전트 바로 아래(업무 묶음보다 위)
P 상품 사진: 공통 사진 창(ds/prodphoto.js) · 주문 모으기 상품 이름/사진 누르면 사진 · 줄 누르면 정보 창에 사진이 판매 자료보다 먼저 · 이름만 있는 곳은 서버 gw_prod_photos 로 찾기
사용: python3 harness/tests/t_1217.py http://127.0.0.1:8790/
"""
import asyncio, json, os, sys
SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 't_users1215.py'), encoding='utf-8').read()
exec(SRC.split('\nasync def main2')[0])
from playwright.async_api import async_playwright

U3 = USERS + [{'email': 'gone@goraeware.kr', 'id': 'gone', 'member': '[검수] 나간사람', 'title': '주임', 'role': 'staff', 'active': False, 'has_password': True, 'off_at': '2026-12-16T00:00:00Z', 'off_by': '[검수] 점검'},
              {'email': 'old@goraeware.kr', 'id': 'old', 'member': '[검수] 예전사람', 'title': '사원', 'role': 'staff', 'active': False, 'has_password': True, 'off_at': '2026-12-01T00:00:00Z', 'hidden': True, 'hidden_at': '2026-12-02T00:00:00Z', 'hidden_by': '[검수] 점검'}]
EVIMG = 'https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/ev/qa/1.jpg'
PIX = bytes.fromhex('89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c4890000000d49444154789c6360000002000154a24f5d0000000049454e44ae426082')

async def gojue(b, st, w=1280, hash_='#/users'):
    st.setdefault('rpc', []); st.setdefault('fn', []); st.setdefault('auth', []); st.setdefault('slug', 'gw-qa-u'); st.setdefault('orders', [])
    c = await b.new_context(viewport={'width': w, 'height': 900 if w > 500 else 844})
    await c.add_init_script("if(!sessionStorage.getItem('qa_once')){sessionStorage.setItem('qa_once','1');" + SESS + "}")
    await c.add_init_script("localStorage.setItem('gw_me','\"[검수] 점검\"');localStorage.setItem('me','\"[검수] 점검\"')")
    base = make(st)
    async def h(route):
        u = route.request.url
        if '/storage/v1/object/public/' in u: return await route.fulfill(status=200, content_type='image/png', body=PIX)
        if '/rest/v1/rpc/' in u:
            fn = u.split('/rest/v1/rpc/')[1].split('?')[0]
            try: body = json.loads(route.request.post_data or '{}')
            except Exception: body = {}
            if fn == 'gw_users_list': st['rpc'].append((fn, body)); return await route.fulfill(status=200, content_type='application/json', body=json.dumps(st['users'], ensure_ascii=False))
            if fn == 'gw_user_hide':
                st['rpc'].append((fn, body))
                for x in st['users']:
                    if x['email'] == body.get('p_email'): x['hidden'] = bool(body.get('p_hide')); x['hidden_at'] = '2026-12-17T01:00:00Z' if x['hidden'] else None
                return await route.fulfill(status=200, content_type='application/json', body='{"ok":true}')
            if fn == 'gw_prod_photos':
                st['rpc'].append((fn, body))
                out = [{'n': n, 'code': 'WH00366', 'name': '달모어 12년 700ml(+케이스)', 'file': 'WH00366.png'} for n in body.get('p_names', []) if '달모어' in n]
                return await route.fulfill(status=200, content_type='application/json', body=json.dumps(out, ensure_ascii=False))
        return await base(route)
    await c.route('**/*supabase.co/**', h); await c.route('**/cdn.jsdelivr.net/**', lambda r: r.abort())
    pg = await c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    await pg.goto(ROOT + 'gojue.html' + hash_); await pg.wait_for_timeout(3200)
    return c, pg, errs

async def main3():
    allerr = []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        # ── U 직원 관리 ──
        st = {'role': 'admin', 'users': json.loads(json.dumps(U3))}; c, pg, errs = await gojue(b, st)
        rows = await pg.evaluate("""[...document.querySelectorAll('.ulist')].map(ul=>[...ul.children].map(li=>({n:li.querySelector('.un b').innerText,b:[...li.querySelectorAll('.acts button')].map(x=>x.innerText.trim())})))""")
        main = rows[0] if rows else []
        by = {r['n']: r['b'] for r in main}
        check('U01 지운 계정은 기본 목록에 없음', '[검수] 예전사람' not in by and len(main) == 3, list(by))
        check('U02 멈춘 계정에만 "목록에서 지우기"(사용 중·관리자는 없음)', '목록에서 지우기' in by.get('[검수] 나간사람', []) and '다시 켜기' in by.get('[검수] 나간사람', []) and not any('목록에서 지우기' in v for k, v in by.items() if k != '[검수] 나간사람'), by)
        hid = await pg.evaluate("(()=>{const b=document.querySelector('[data-act=uhidtog]');return b?b.innerText:''})()")
        check('U03 "지운 계정 1명" 접기 칸', '지운 계정 1명' in hid, hid)
        await pg.click('[data-act=uhide]'); await pg.wait_for_timeout(300)
        msg = await pg.evaluate("(document.querySelector('#dlg')||{}).innerText||''")
        check('U04 확인 창: 기록은 남고 되살릴 수 있다는 설명', '그대로 남아요' in msg and '되살릴 수' in msg and '목록에서 지우기' in msg, msg[:200])
        await pg.click('#a2y'); await pg.wait_for_timeout(900)
        call = [x for x in st['rpc'] if x[0] == 'gw_user_hide']
        check('U05 gw_user_hide(p_hide=true) 호출 · 지운 뒤 기본 목록에서 빠짐', call and call[-1][1] == {'p_email': 'gone@goraeware.kr', 'p_hide': True} and '[검수] 나간사람' not in await pg.evaluate("[...document.querySelectorAll('.ulist')][0].innerText"), call)
        await pg.click('[data-act=uhidtog]'); await pg.wait_for_timeout(300)
        h2 = await pg.evaluate("(()=>{const s=document.querySelector('.uhid');return s?{t:s.innerText,b:[...s.querySelectorAll('[data-act=uunhide]')].length}:null})()")
        check('U06 지운 계정 펼치면 2명 · 되살리기 단추 2개 · 기록 보존 안내', h2 and '지운 계정 2명' in h2['t'] and h2['b'] == 2 and '그대로 남아요' in h2['t'], h2)
        await pg.click('.uhid [data-act=uunhide]'); await pg.wait_for_timeout(900)
        call = [x for x in st['rpc'] if x[0] == 'gw_user_hide']
        check('U07 되살리기 → gw_user_hide(p_hide=false)', call[-1][1].get('p_hide') is False, call[-1])
        sw = await pg.evaluate('document.documentElement.scrollWidth'); allerr += errs; await c.close()
        # 360px 넘침
        st = {'role': 'admin', 'users': json.loads(json.dumps(U3))}; c, pg, errs = await gojue(b, st, w=360)
        await pg.click('[data-act=uhidtog]'); await pg.wait_for_timeout(300)
        sw = await pg.evaluate('document.documentElement.scrollWidth')
        check('U08 360px 휴대폰에서 옆으로 넘치지 않음', sw <= 360, sw); allerr += errs; await c.close()

        # ── S 사이드바 ──
        for W in (1280, 390):
            st = {'role': 'admin', 'users': json.loads(json.dumps(U3))}; c, pg, errs = await gojue(b, st, w=W, hash_='#/home')
            o = await pg.evaluate("""(()=>{const s=document.getElementById('side');const all=[...s.querySelectorAll('a,button')];const t=e=>(e.innerText||'').trim().split('\\n')[0];
              const i=x=>all.findIndex(e=>t(e).startsWith(x));const sc=s.querySelector('.sscroll');const ab=s.querySelector('.allbox');
              return {search:i('검색'),agent:i('고래 AI 에이전트'),all:i('모든 기능'),work:all.findIndex(e=>e.dataset.g==='work'),inScroll:!!(sc&&ab&&sc.contains(ab))}})()""")
            check(f'S01 {W} 모든 기능이 검색·에이전트 바로 아래, 업무 묶음 위, 스크롤 밖', o['search'] < o['agent'] < o['all'] < o['work'] and o['all'] == o['agent'] + 1 and not o['inScroll'], o)
            allerr += errs; await c.close()
        # 접힌 사이드바에서도 아이콘이 보임
        st = {'role': 'admin', 'users': json.loads(json.dumps(U3))}; c, pg, errs = await gojue(b, st, w=1280, hash_='#/home')
        await pg.click('#side [data-act=menu]'); await pg.wait_for_timeout(400)
        v = await pg.evaluate("(()=>{const a=document.querySelector('#side .allbox');const r=a.getBoundingClientRect();return {w:r.width,h:r.height,vis:getComputedStyle(a).display!=='none'}})()")
        check('S02 사이드바 접어도 모든 기능 아이콘 보임(40px)', v['vis'] and v['w'] >= 36 and v['h'] >= 36, v)
        allerr += errs; await c.close()

        # ── P 상품 사진 ──
        st = {'role': 'admin', 'users': json.loads(json.dumps(U3))}; c, pg, errs = await gojue(b, st, w=1280, hash_='#/home')
        ok = await pg.evaluate("typeof window.ProdPhoto==='object'&&typeof ProdPhoto.open==='function'")
        check('P01 새 화면에 공통 사진 모듈', ok, ok)
        await pg.evaluate("document.body.insertAdjacentHTML('beforeend','<b id=qapp '+ProdPhoto.attr('[검수] 달모어 12년')+'>[검수] 달모어 12년</b>')")
        await pg.click('#qapp'); await pg.wait_for_timeout(700)
        r = await pg.evaluate("(()=>{const b=document.getElementById('ppBox');const i=b&&b.querySelector('img.pp-img');return {open:!!b,src:i?i.getAttribute('src'):'',t:b?b.innerText:''}})()")
        check('P02 이름 누르면 사진 창 · 서버에서 이름으로 찾은 상품 사진(catalog-photos)', r['open'] and r['src'].endswith('/catalog-photos/WH00366.png') and 'WH00366' in r['t'], r)
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(200)
        gone = await pg.evaluate("!document.getElementById('ppBox')")
        check('P03 Esc 로 닫힘', gone, gone)
        await pg.evaluate("ProdPhoto.open('[검수] 없는 상품')"); await pg.wait_for_timeout(600)
        t = await pg.evaluate("document.getElementById('ppBox').innerText")
        check('P04 사진 없는 상품은 "아직 찾지 못했어요"', '아직 찾지 못했어요' in t, t)
        await pg.evaluate("ProdPhoto.close()")
        await pg.evaluate("ProdPhoto.open('[검수] 행사 상품',{img:'" + EVIMG + "'})"); await pg.wait_for_timeout(300)
        r = await pg.evaluate("(()=>{const i=document.querySelector('#ppBox img.pp-img');return i?i.getAttribute('src'):''})()")
        check('P05 행사 파일 사진(img)이 있으면 그 사진을 바로', r == EVIMG, r)
        await pg.evaluate("ProdPhoto.close()")
        n1 = len([x for x in st['rpc'] if x[0] == 'gw_prod_photos'])
        await pg.evaluate("ProdPhoto.open('[검수] 달모어 12년')"); await pg.wait_for_timeout(400)
        n2 = len([x for x in st['rpc'] if x[0] == 'gw_prod_photos'])
        check('P06 한 번 찾은 이름은 서버에 다시 묻지 않음', n1 == n2, [n1, n2])
        allerr += errs; await c.close()

        # 주문 모으기(예전 화면) — 화면 사진 3: 달모어 12년을 누르면 회색 칸만 보이던 곳
        for W in (1440, 390):
            scn = {'slug': 'gw-qa-p', 'orders': [order(LIST[0], 2)]}
            c = await ctx(b, W, scn); seen = []
            item = {'id': 'i1', 'name': '[검수] 달모어 12년', 'ml': 700, 'pack': 6, 'price': 103000, 'ad': 0, 'img': EVIMG}
            base2 = mock(scn)
            async def h2(route):
                u = route.request.url
                if '/storage/v1/object/public/' in u: return await route.fulfill(status=200, content_type='image/png', body=PIX)
                if '/rest/v1/rpc/event_get' in u:
                    return await route.fulfill(status=200, content_type='application/json', body=json.dumps({'title': '[검수] gw-qa-p', 'period': '', 'deadline': '2026-12-20', 'open': True, 'stores': LIST, 'items': [item]}, ensure_ascii=False))
                if '/rest/v1/rpc/gw_prod_photos' in u: seen.append('pp'); return await route.fulfill(status=200, content_type='application/json', body='[]')
                if '/rest/v1/rpc/gw_prod_info' in u:
                    body = json.dumps({'code': 'WH00366', 'name': '달모어 12년 700ml', 'summary': '[검수] 요약 한 줄', 'desc': '[검수] 설명 글<b>굵게</b>', 'spec': {'용량': '700ml', '판매가': '1원'}, 'dimgs': ['https://whalebeermall.com/web/upload/a.jpg', 'https://evil.example/x.jpg'], 'pno': '1234'} if W == 1440 else None, ensure_ascii=False)
                    return await route.fulfill(status=200, content_type='application/json', body=body)
                if '/rest/v1/hqs_' in u or 'gw_sales' in u or '/rest/v1/rpc/hqs' in u:
                    seen.append('slow'); await asyncio.sleep(6)  # 판매 자료는 느림(운영에서 몇 초)
                return await base2(route)
            await c.route('**/*supabase.co/**', h2)
            pg = await c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
            await pg.goto(ROOT + 'gorae-ware.html#/collect/gw-qa-p'); await pg.wait_for_selector('tr[data-open=pname]', timeout=30000)
            th = await pg.evaluate("(()=>{const tr=document.querySelector('tr[data-open=pname]');const im=tr.querySelector('img[data-pp]');return {img:im?im.getAttribute('src'):'',name:!!tr.querySelector('span[data-pp]')}})()")
            check(f'P07 {W} 상품별 합계에 행사 사진 작게 + 이름 누를 수 있음', th['img'] == EVIMG and th['name'], th)
            await pg.click('tr[data-open=pname] span[data-pp]'); await pg.wait_for_timeout(400)
            r = await pg.evaluate("(()=>{const i=document.querySelector('#ppBox img.pp-img');return {src:i?i.getAttribute('src'):'',drawer:!!document.querySelector('.drawer')}})()")
            check(f'P08 {W} 상품 이름 누르면 사진 창(행사 사진) · 정보 창은 안 열림', r['src'] == EVIMG and not r['drawer'], r)
            await pg.keyboard.press('Escape'); await pg.wait_for_timeout(200)
            await pg.click('tr[data-open=pname] td.r >> nth=-1'); await pg.wait_for_timeout(1200)
            r = await pg.evaluate("(()=>{const d=document.querySelector('.drawer');const i=d&&d.querySelector('#prodPh img');return {drawer:!!d,src:i?i.getAttribute('src'):'',grey:!!(d&&d.querySelector('#prodPh .skeleton'))}})()")
            check(f'P09 {W} 줄 누르면 정보 창: 1.2초 안에 사진(판매 자료 기다리지 않음)', r['drawer'] and r['src'] == EVIMG and not r['grey'], r)
            await pg.wait_for_function("!document.querySelector('.drawer .skeleton')", timeout=20000)
            r = await pg.evaluate("(()=>{const d=document.querySelector('.drawer');const t=d?d.innerText:'';return {h:t.includes('상품 설명'),sum:t.includes('[검수] 요약 한 줄'),raw:!!(d&&d.querySelector('.pdesc b')),vol:t.includes('700ml'),price:t.includes('1원'),imgs:d?[...d.querySelectorAll('.pdesc img')].map(i=>i.getAttribute('src')):[],none:t.includes('설명을 아직 찾지 못했어요'),src:t.includes('상품 번호 1234')}})()")
            if W == 1440:
                check(f'P11 {W} 정보 창에 고래몰 설명(요약·글·사양·출처), 글은 그대로 글자로, 가격 칸 빼고, 고래몰 아닌 사진은 안 씀', r['h'] and r['sum'] and not r['raw'] and r['vol'] and not r['price'] and r['imgs'] == ['https://whalebeermall.com/web/upload/a.jpg'] and r['src'], r)
            else:
                check(f'P12 {W} 설명이 없으면 없다고 말함', r['none'], r)
            sw = await pg.evaluate('document.documentElement.scrollWidth')
            check(f'P10 {W} 옆으로 넘치지 않음', sw <= W, sw)
            allerr += errs; await c.close()
        check('E01 화면 오류 없음', not allerr, allerr)
        await b.close()
    print(f'TOTAL {sum(R)} / {len(R)}')

asyncio.run(main3())
