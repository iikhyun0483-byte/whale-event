"""2026-12-16 주문 모으기 → 고래몰 장바구니: 다시 보내면 수량이 더해지던 문제 → 마지막 수량으로 맞추기 시험
가짜 고래몰(장바구니 상태를 기억)로 mall/gw-cart.js 를 돌린다. 운영 서버·실제 고래몰에는 아무것도 보내지 않는다.
S1 빈 장바구니: 주문 수량 그대로 담기
S2 박도형 부장님 상황: 1차 1·1·1 담긴 뒤 2차 2·2·1 → 장바구니 2·2·1 (더해져서 3·3·2 가 되면 실패)
S3 점주가 따로 담아 둔 몫은 남긴다: 장바구니 5(따로 4 + 행사 1), 새 수량 2 → 6
S4 줄이기: 장바구니 3(전부 행사), 새 수량 1 → 그 줄을 지우고 1 담기
S5 점주가 장바구니에서 지운 뒤 다시 보냄: 장바구니 0, 전에 2, 새 2 → 2
S6 장바구니를 못 읽으면 예전처럼 더하기만(오류 없이)
S7 본사에 이번에 담은 행사 수량(JSON)을 남긴다 + 장바구니 화면에 "맞췄어요" 안내
S8 같은 주문 "다시 맞추기"를 눌러도 수량이 그대로(두 번 눌러도 안 늘어남)
S9 다시 보낼 때 0개로 뺀 품목: 장바구니의 행사 몫을 지운다(제임슨 2 → 없음)
S10 0개로 뺀 품목에 점주가 따로 담은 몫이 있으면 그 몫만 남긴다(5 = 따로 3 + 행사 2 → 3)
S11 고래몰이 "담았다"고 답했는데 장바구니에 안 생긴 품목(패키지 6969 등, 12-16 실측): 담았다고 하지 않고 안 담긴 품목·본사 실패 기록으로 남김
S12 전부 그런 품목이면 장바구니로 넘어가지 않고 실패 안내
S13 고래몰 화면의 로그인 표시(IS_LOGIN)가 늦게 켜져 false 인데 실제로는 로그인 상태(12-16 실측): 로그인 화면으로 보내지 않고 담는다
S14 그래서 로그인 화면에 와 있어도 실제 로그인 상태면 첫 화면으로 돌아가 이어서 담는다
S15 정말 로그아웃이면 예전처럼 로그인 화면으로
S16 다른 데서 담아 둔 몫(전에 이 행사로 담은 적 없음)에 더한 것은 "맞췄어요"라고 하지 않는다(12-16 실측 문구)
사용: python3 harness/tests/t_cartsync1216.py http://127.0.0.1:8790/
"""
import asyncio, json, os, sys
from urllib.parse import urlparse, parse_qs
from playwright.async_api import async_playwright
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CART_JS = open(os.path.join(REPO, 'mall', 'gw-cart.js'), encoding='utf-8').read()
R = []
def check(name, ok, info=''):
    R.append(bool(ok)); print(('PASS' if ok else 'FAIL'), name, json.dumps(info, ensure_ascii=False)[:400], flush=True)

TOK = 'b' * 36
ITEMS = [{'product_no': 9955, 'variants_code': 'P0000OSX000A', 'name': '제임슨'},
         {'product_no': 9940, 'variants_code': 'P0000OSI000A', 'name': '글렌버기 15년'},
         {'product_no': 3578, 'variants_code': 'P0000FHQ000A', 'name': '테라'}]

def server_resp(qty, prev, cart_at=None):
    zero = [dict(it, quantity=0) for it, q in zip(ITEMS, qty) if q == 0 and ('%d:000A' % it['product_no']) in prev]
    return {'ok': True, 'title': 't', 'store': '[검수] 1호점', 'cart_at': cart_at, 'order_at': None, 'label': '바로 주문', 'prev': prev,
            'items': [dict(it, quantity=q) for it, q in zip(ITEMS, qty) if q > 0], 'zero': zero, 'missing': []}

STUB = """<script>
window.CAPP_ASYNC_METHODS={IS_LOGIN:__LOGIN__,AppCommon:{addCart:function(bt,pf,list){var it=list[0];
  return fetch('/__add',{method:'POST',body:JSON.stringify(it)}).then(function(r){return r.json()})}}};
</script>"""

async def run(b, cart, resp, basket_ok=True, url=None, ls=None, wait=2500, ghost=(), login=True, server_login='T'):
    """cart: {product_no: qty} 시작 장바구니. 돌려줌: (끝 장바구니, 고래몰 호출 기록, 서버 기록, 페이지 글, 오류)"""
    state = {'cart': dict(cart), 'adds': [], 'dels': [], 'rpc': [], 'seq': 100}
    c = await b.new_context(viewport={'width': 390, 'height': 800}); errs = []
    async def sb(route):
        u = route.request.url; fn = u.split('/rest/v1/rpc/')[1].split('?')[0]
        body = json.loads(route.request.post_data or '{}'); state['rpc'].append([fn, body])
        out = resp if fn == 'event_mall_cart' else 'ok'
        return await route.fulfill(status=200, content_type='application/json', body=json.dumps(out, ensure_ascii=False))
    async def mp(route):
        rq = route.request; path = urlparse(rq.url).path
        if path == '/__add':
            it = json.loads(rq.post_data); state['adds'].append([it['product_no'], it['quantity']])
            if it['product_no'] not in ghost: state['cart'][it['product_no']] = state['cart'].get(it['product_no'], 0) + it['quantity']
            return await route.fulfill(status=200, content_type='application/json', body=json.dumps({'cart': [it]}))
        if path == '/exec/front/order/basket/' and rq.method == 'GET':
            state.setdefault('logincheck', 0); state['logincheck'] += 1
            return await route.fulfill(status=200, content_type='application/json', body=json.dumps({'result': 0, 'isLogin': server_login, 'from': None}))
        if path == '/exec/front/order/basket/':
            q = parse_qs(rq.post_data or '')
            for row in q.get('checked_product', [''])[0].split(','):
                no = int(row.split(':')[0]); state['dels'].append(no); state['cart'].pop(no, None)
            return await route.fulfill(status=200, content_type='application/json', body='{"result":0}')
        if path.endswith('/order/basket.html') and rq.resource_type == 'fetch':
            if not basket_ok: return await route.fulfill(status=500, body='err')
            lines = ['var aBasketProductData = [];']
            for i, (no, q) in enumerate(state['cart'].items()):
                state['seq'] += 1
                lines.append('aBasketProductData[%d] = %s;' % (i, json.dumps({'product_no': no, 'opt_id': '000A', 'quantity': q, 'is_set_product': 'F', 'basket_prd_no': state['seq'], 'custom_data_idx': None, 'delvtype': 'A'})))
            return await route.fulfill(status=200, content_type='text/html; charset=utf-8', body='<html><body><script>\n' + '\n'.join(lines) + '\n</script></body></html>')
        await route.fulfill(status=200, content_type='text/html; charset=utf-8',
                            body='<!doctype html><html><head><meta charset="utf-8">' + STUB.replace('__LOGIN__', 'true' if login else 'false') + '</head><body><script>' + CART_JS + '</script></body></html>')
    await c.route('**/*supabase.co/**', sb); await c.route('https://mall.test/**', mp)
    pg = await c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    if ls is not None:
        await pg.goto('https://mall.test/blank.html'); await pg.evaluate("v=>{v.at=Date.now();localStorage.setItem('gw_cart',JSON.stringify(v))}", ls)
    await pg.goto(url or ('https://mall.test/?gwo=' + TOK)); await pg.wait_for_timeout(wait)
    return c, pg, state, errs

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        c, pg, s, errs = await run(b, {}, server_resp([1, 1, 1], {}))
        check('S1 빈 장바구니: 주문 수량 그대로 담김', s['cart'] == {9955: 1, 9940: 1, 3578: 1} and not s['dels'], s['cart'])
        check('S1b 담은 뒤 장바구니 화면으로 감, 오류 없음', pg.url.endswith('/order/basket.html') and not errs, [pg.url, errs]); await c.close()

        prev = {'9955:000A': 1, '9940:000A': 1, '3578:000A': 1}
        c, pg, s, errs = await run(b, {9955: 1, 9940: 1, 3578: 1}, server_resp([2, 2, 1], prev))
        check('S2 부장님 상황: 1·1·1 담긴 뒤 2·2·1 보내면 장바구니 2·2·1 (더해지지 않음)', s['cart'] == {9955: 2, 9940: 2, 3578: 1}, s['cart'])
        check('S2b 차이만 담음: 제임슨 +1, 글렌버기 +1, 테라는 그대로', s['adds'] == [[9955, 1], [9940, 1]] and not s['dels'], s['adds'])
        marks = [x[1] for x in s['rpc'] if x[0] == 'event_mall_mark' and x[1]['p_step'] == 'cart']
        check('S7 본사에 이번 행사 수량(JSON) 기록', marks and json.loads(marks[0]['p_ref']) == {'9955:000A': 2, '9940:000A': 2, '3578:000A': 1}, marks)
        st = await pg.evaluate("JSON.parse(localStorage.getItem('gw_cart'))")
        check('S7b 장바구니 화면에 "맞췄어요" 안내(제임슨 1→2)', st and any('제임슨 1→2' in a for a in st.get('adj', [])), st); await c.close()
        c, pg, s2, errs = await run(b, {9955: 2, 9940: 2, 3578: 1}, server_resp([2, 2, 1], prev), url='https://mall.test/order/basket.html', ls={k: v for k, v in st.items() if k != 'noted'}, wait=800)
        t = await pg.evaluate('document.body.innerText')
        check('S7c 장바구니 화면 안내 문구 표시', '맞췄어요' in t and '제임슨 1→2' in t, t[:200]); await c.close()

        c, pg, s, errs = await run(b, {9955: 5}, server_resp([2, 0, 0], {'9955:000A': 1}))
        check('S3 점주가 따로 담은 4병은 남기고 행사 몫만 1→2 (5→6)', s['cart'] == {9955: 6} and s['adds'] == [[9955, 1]], s); await c.close()

        c, pg, s, errs = await run(b, {9955: 3}, server_resp([1, 0, 0], {'9955:000A': 3}))
        check('S4 줄이기: 3 → 1 (줄 지우고 1 담기)', s['cart'] == {9955: 1} and s['dels'] == [9955] and s['adds'] == [[9955, 1]], s); await c.close()

        c, pg, s, errs = await run(b, {}, server_resp([2, 0, 0], {'9955:000A': 2}))
        check('S5 점주가 장바구니에서 지운 뒤 다시 보내면 2 담김', s['cart'] == {9955: 2}, s['cart']); await c.close()

        c, pg, s, errs = await run(b, {9955: 1}, server_resp([2, 0, 0], {'9955:000A': 1}), basket_ok=False)
        check('S6 장바구니를 못 읽으면 예전처럼 더하기(1+2=3), 오류 없음', s['cart'] == {9955: 3} and not errs, [s['cart'], errs]); await c.close()

        r = server_resp([2, 2, 1], {'9955:000A': 2, '9940:000A': 2, '3578:000A': 1}, cart_at='2026-12-16T07:00:00Z')
        c, pg, s, errs = await run(b, {9955: 2, 9940: 2, 3578: 1}, r, wait=1200)
        t = await pg.evaluate('document.body.innerText')
        check('S8a 이미 담은 주문: 다시 맞추기 버튼 안내(더해지지 않는다고 설명)', '다시 맞추기' in t and '더해지지 않아요' in t and not s['adds'], t[:200])
        await pg.evaluate("document.querySelector('[data-gw=again]').click()"); await pg.wait_for_timeout(2000)
        check('S8b 다시 맞추기를 눌러도 수량 그대로 2·2·1', s['cart'] == {9955: 2, 9940: 2, 3578: 1} and not s['adds'] and not s['dels'], s); await c.close()
        c, pg, s, errs = await run(b, {9955: 2, 3578: 1}, server_resp([0, 0, 1], {'9955:000A': 2, '3578:000A': 1}))
        check('S9 0개로 뺀 제임슨: 장바구니에서 행사 몫(2) 지움, 테라는 그대로', s['cart'] == {3578: 1} and s['dels'] == [9955] and not s['adds'] and not errs, [s['cart'], s['dels'], s['adds'], errs]); await c.close()
        c, pg, s, errs = await run(b, {9955: 5, 3578: 1}, server_resp([0, 0, 1], {'9955:000A': 2, '3578:000A': 1}))
        check('S10 0개로 뺀 제임슨에 점주가 따로 담은 3병은 남김(5→3)', s['cart'] == {9955: 3, 3578: 1} and s['dels'] == [9955] and s['adds'] == [[9955, 3]], [s['cart'], s['dels'], s['adds']]); await c.close()
        c, pg, s, errs = await run(b, {}, server_resp([1, 1, 1], {}), ghost={9940})
        st = await pg.evaluate("JSON.parse(localStorage.getItem('gw_cart'))")
        marks = [x[1] for x in s['rpc'] if x[0] == 'event_mall_mark']
        cartm = [json.loads(m['p_ref']) for m in marks if m['p_step'] == 'cart']; failm = [m['p_ref'] for m in marks if m['p_step'] == 'fail']
        check('S11 장바구니에 안 생긴 글렌버기 15년: 안 담긴 품목으로 안내', st and any('글렌버기 15년' in x for x in st.get('miss', [])), st)
        check('S11b 본사 기록: 담은 수량에서 빠지고 실패 기록에 남음', cartm and '9940:000A' not in cartm[0] and cartm[0].get('9955:000A') == 1 and failm and '글렌버기 15년' in failm[0], [cartm, failm]); await c.close()
        c, pg, s, errs = await run(b, {}, server_resp([0, 1, 0], {}), ghost={9940})
        t = await pg.evaluate('document.body.innerText')
        failm = [x[1]['p_ref'] for x in s['rpc'] if x[0] == 'event_mall_mark' and x[1]['p_step'] == 'fail']
        check('S12 전부 안 생기면 장바구니로 안 넘어가고 실패 안내·본사 기록', not pg.url.endswith('/order/basket.html') and '담지 못했어요' in t and failm, [pg.url, t[:160], failm]); await c.close()
        c, pg, s, errs = await run(b, {}, server_resp([1, 1, 1], {}), login=False, server_login='T')
        check('S13 IS_LOGIN=false 인데 실제 로그인: 로그인 화면으로 안 가고 1·1·1 담음', s['cart'] == {9955: 1, 9940: 1, 3578: 1} and pg.url.endswith('/order/basket.html') and not errs, [s['cart'], pg.url, errs]); await c.close()
        c, pg, s, errs = await run(b, {}, server_resp([1, 1, 1], {}), login=False, server_login='T', url='https://mall.test/member/login.html?returnUrl=' + '%2F%3Fgwo%3D' + TOK, wait=4000)
        check('S14 로그인 화면에 왔지만 실제 로그인: 첫 화면으로 돌아가 이어서 담음', s['cart'] == {9955: 1, 9940: 1, 3578: 1} and pg.url.endswith('/order/basket.html'), [s['cart'], pg.url]); await c.close()
        c, pg, s, errs = await run(b, {}, server_resp([1, 1, 1], {}), login=False, server_login='F')
        check('S15 정말 로그아웃: 로그인 화면으로 보냄, 아무것도 안 담음', '/member/login.html' in pg.url and not s['adds'], [pg.url, s['adds']]); await c.close()
        c, pg, s, errs = await run(b, {9955: 1}, server_resp([1, 0, 0], {}))
        st = await pg.evaluate("JSON.parse(localStorage.getItem('gw_cart'))")
        check('S16 전에 이 행사로 담은 적 없으면 1+1=2 담고 "맞췄어요" 안내 없음', s['cart'] == {9955: 2} and st and not st.get('adj'), [s['cart'], st]); await c.close()
        await b.close()
    print(f'\nTOTAL {sum(R)} / {len(R)}'); sys.exit(0 if all(R) else 1)

asyncio.run(main())
