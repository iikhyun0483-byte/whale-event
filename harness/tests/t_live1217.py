"""고래몰 상태 자동 확인(gw-cart.js __gwLive) 판별 시험 — 12-17 실제 고래몰 상세 페이지에서 확인한 변수·화면 구조로 만든 가짜 페이지.
판매 중(옵션 없음) · 품절(재고 변수는 정상인데 화면 SOLD OUT + 구매 단추 숨김) · 옵션 상품(product_code 없음) · 없어진 상품 · 로그인 화면 · 6시간 간격 · 담기 중엔 안 돎
사용: python3 harness/tests/t_live1217.py http://127.0.0.1:8790/
"""
import asyncio, json, sys
from playwright.async_api import async_playwright
ROOT = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8790/'
R = []
def check(n, ok, d=''):
    R.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + n, json.dumps(d, ensure_ascii=False)[:300])

OK = """<html><head><meta property="og:title" content="(W) 판매봉투 소 - whalebeermall - 주류샵 전문몰"></head><body>
<script>var product_code = 'P00000CN'; var item_code = 'P00000CN000D'; var has_option = 'F'; var product_min = '1';
var single_option_stock_data = '{"use_stock":true,"use_soldout":"T","stock_number":8}';</script>
<div class="infoArea"><div class="headingArea"><h2>(W) 판매봉투 소</h2></div>
<div class="btnArea"><span class="displaynone"><span>SOLD OUT</span></span><a href="#"><span id="actionBuy">바로 구매</span></a></div></div></body></html>"""
SOLD = """<html><body><script>var product_code = 'P00000CM'; var item_code = 'P00000CM000A'; var has_option = 'F';
var single_option_stock_data = '{"use_stock":false,"use_soldout":"F","stock_number":10,"is_reserve_stat":"N"}';</script>
<div class="infoArea"><div class="headingArea"><h2>자석케이스</h2></div>
<div class="btnArea"><span><span>SOLD OUT</span></span><a href="#" class="displaynone"><span id="actionBuy">바로 구매</span></a></div></div></body></html>"""
OPT = """<html><body><script>var item_code = ''; var has_option = 'T';
var option_stock_data = '{"P00000CV000A":{"option_value":"4캔","is_selling":"T","is_display":"T","use_soldout":"F","stock_number":0},"P00000CV000B":{"option_value":"6캔","is_selling":"T","is_display":"T","use_soldout":"F","stock_number":0}}';</script>
<div class="infoArea"><div class="headingArea"><h2>냉장고 부착 스티커</h2></div><select id="product_option_id1"></select>
<div class="btnArea"><a href="#"><span id="actionBuy">바로 구매</span></a></div></div></body></html>"""
GONE = "<html><body><p>상품 정보가 없습니다.</p></body></html>"

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); c = await b.new_context(); errs = []
        calls = []
        async def h(route):
            u = route.request.url
            if '/rest/v1/rpc/' in u:
                fn = u.split('/rest/v1/rpc/')[1].split('?')[0]; calls.append([fn, json.loads(route.request.post_data or '{}')])
                if fn == 'event_mall_watch':
                    return await route.fulfill(status=200, content_type='application/json', body=json.dumps({'check': [65, 64], 'search': ['달모어 12년'], 'every_hours': 6}, ensure_ascii=False))
                return await route.fulfill(status=200, content_type='application/json', body='{"ok":true}')
            return await route.fallback()
        await c.route('**/*supabase.co/**', h)
        async def mall(route):
            u = route.request.url
            if 'select_prdcnt' in u: return await route.fulfill(status=200, content_type='application/json', body='{"isLogin":"T"}')
            if 'product_no=65' in u: return await route.fulfill(status=200, content_type='text/html', body=OK)
            if 'product_no=64' in u: return await route.fulfill(status=200, content_type='text/html', body=SOLD)
            if 'product_no=9979' in u: return await route.fulfill(status=200, content_type='text/html', body=OK.replace('P00000CN', 'P0000OTV').replace('판매봉투 소', '달모어 12년 700ml'))
            if 'product_no=9990' in u: return await route.fulfill(status=200, content_type='text/html', body=OK.replace('판매봉투 소', '달모어 15년 700ml'))
            if 'search.html' in u: return await route.fulfill(status=200, content_type='text/html', body='<div id="anchorBoxId_9979"><p class="name">상품명 : (W) 달모어 12년 700ml</p></div><div id="anchorBoxId_9990"><p class="name">달모어 15년 700ml</p></div>')
            return await route.fulfill(status=200, content_type='text/html', body='<html><body>mall</body></html>')
        await c.route('**/mall-mock/**', mall)
        pg = await c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        src = open('mall/gw-cart.js', encoding='utf-8').read()
        await pg.goto('http://127.0.0.1:8790/mall-mock/index.html')
        await pg.evaluate("window.__gwNoLive=1")
        await pg.add_script_tag(content=src)
        # fetch 경로를 가짜 고래몰로(BASE 는 '' 이므로 같은 주소 아래 /product/...)
        r = await pg.evaluate("""(h)=>({ok:__gwLive.parseDetail(65,h.OK,'x'),sold:__gwLive.parseDetail(64,h.SOLD,'x'),opt:__gwLive.parseDetail(73,h.OPT,'x'),gone:__gwLive.parseDetail(1,h.GONE,'x'),login:__gwLive.parseDetail(1,h.OK,'https://x/member/login.html')})""", {'OK': OK, 'SOLD': SOLD, 'OPT': OPT, 'GONE': GONE})
        check('L01 판매 중·옵션 없음 → ok, 품목코드·이름(몰 이름 꼬리 없음)·최소 수량', r['ok']['state'] == 'ok' and r['ok']['items'] == ['P00000CN000D'] and r['ok']['name'] == '(W) 판매봉투 소' and r['ok']['min_qty'] == 1 and r['ok']['code'] == 'P00000CN', r['ok'])
        check('L02 재고 변수는 정상이어도 화면 SOLD OUT·구매 단추 숨김 → soldout', r['sold']['state'] == 'soldout', r['sold'])
        check('L03 옵션 상품(product_code 없음) → option, 상품코드는 품목코드 앞 8자리', r['opt']['state'] == 'option' and r['opt']['code'] == 'P00000CV' and len(r['opt']['items']) == 2, r['opt'])
        check('L04 상품 변수가 없는 페이지 → gone', r['gone']['state'] == 'gone', r['gone'])
        check('L05 로그인 화면으로 넘어가면 판정하지 않음(null)', r['login'] is None, r['login'])
        # 전체 흐름: 확인 목록 2개 + 검색 1개 → 보고 1번. 담기 안 함
        await pg.evaluate("localStorage.removeItem('gw_live_at')")
        await pg.route('**/product/**', mall); await pg.route('**/exec/front/**', mall)
        await pg.evaluate("__gwLive.run()")
        rep = [x for x in calls if x[0] == 'event_mall_live_report']
        body = rep[0][1] if rep else {}
        rows = {x['pno']: x['state'] for x in body.get('p_rows', [])}
        fnd = [(x['pno'], x.get('q')) for x in body.get('p_found', [])]
        check('L06 확인 목록을 읽어 보고: 65 ok · 64 soldout', rows == {65: 'ok', 64: 'soldout'}, rows)
        check('L07 검색: 이름·숫자가 맞는 후보만 상세를 읽어 보냄(달모어 15년은 뺌)', fnd == [(9979, '달모어 12년')], fnd)
        check('L08 장바구니에 담는 요청 없음', not any('basket' in x[0] for x in calls), [x[0] for x in calls])
        n0 = len(calls); await pg.evaluate("__gwLive.run()")
        check('L09 6시간 안에는 다시 안 돎', len(calls) == n0, len(calls) - n0)
        check('E01 화면 오류 없음', not errs, errs)
        await b.close()
    print(f'TOTAL {sum(R)} / {len(R)}')
asyncio.run(main())
