"""2026-12-14 주문 모으기 → 고래몰 장바구니 자동 담기 시험 (가짜 서버, 운영 서버에 아무것도 보내지 않음)
A. 점주 링크(collect.html): 바로 주문·추가 예정 두 칸, 보내기 요청 내용, 고래몰 버튼·안내, 연결 안 된/최소 수량 표시, 수량 고치기, 예전 행사(한 칸)는 예전 그대로
B. 본사 현황(collect.html#hq=): 고래몰 주문 완료/담기만/안 넘어감/담기 실패, 품절·판매중지 경고, 상품 고르기·자동 연결·설정 저장 요청, 엑셀(CSV) 칸
C. 고래몰 스크립트(mall/gw-cart.js): 열쇠 기억·주소에서 지우기, 로그인 안 됨 → 로그인 화면(돌아올 주소에 열쇠), 회원 안내 화면의 returnUrl 에서 열쇠 찾기,
   하나씩 담기, {errors} 응답·거절 모두 실패 처리, 착불 상품 재시도, 일부 실패/전부 실패(비품 섞임) 안내와 본사 기록, 이미 담은 주문 다시 담기 확인,
   장바구니 안내, 주문완료 화면 주문번호 보고, 디자인 미리보기 주소 유지
사용: python3 harness/tests/t_mall1214.py http://127.0.0.1:8790/
"""
import asyncio, json, os, sys
from playwright.async_api import async_playwright
ROOT = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8790/'
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CART_JS = open(os.path.join(REPO, 'mall', 'gw-cart.js'), encoding='utf-8').read()
R = []
def check(name, ok, info=''):
    R.append(bool(ok)); print(('PASS' if ok else 'FAIL'), name, json.dumps(info, ensure_ascii=False)[:400], flush=True)

TOK = 'a' * 36
E2 = {'open': True, 'title': '[검수] 연말 행사', 'period': '12/15~12/31', 'deadline': '2026-12-20', 'stores': ['[검수] 1호점', '[검수] 2호점'],
      'qty_mode': 'two', 'mall_order': True,
      'items': [{'id': 'i1', 'name': '[검수] 테라 캔', 'ml': 500, 'pack': 24, 'price': 46800, 'ad': 0, 'mall': True, 'mall_min': None},
                {'id': 'i2', 'name': '[검수] 연결 안 된 상품', 'ml': 700, 'pack': 6, 'price': 10000, 'ad': 0, 'mall': False, 'mall_min': None},
                {'id': 'i3', 'name': '[검수] 조니워커 200', 'ml': 200, 'pack': 24, 'price': 9000, 'ad': 0, 'mall': True, 'mall_min': 6}]}
E1 = dict(E2, qty_mode='one', mall_order=False, items=[dict(i, mall=False) for i in E2['items']])
HQ = {'ok': True, 'qty_mode': 'two', 'mall_order': True,
      'items': [{'id': 'i1', 'name': '[검수] 테라 캔', 'limit_qty': 12, 'mall_product_no': 3578, 'mall_variant': 'P0000FHQ000A', 'mall_name': '(W) 99-테라 500ml캔 *24EA', 'mall_state': 'ok', 'mall_min': 1},
                {'id': 'i2', 'name': '[검수] 연결 안 된 상품', 'mall_product_no': None},
                {'id': 'i3', 'name': '[검수] 조니워커 200', 'mall_product_no': 7148, 'mall_variant': 'P0000KOY000A', 'mall_name': '(W) 조니워커 레드 200ml', 'mall_state': 'soldout', 'mall_min': 6}],
      'orders': [
        {'store': '[검수] 1호점', 'name': '김', 'tail': None, 'lines': {'i1': 2}, 'est': {'i1': 5}, 'qty': 2, 'amt': 93600, 'at': '2026-12-14T05:00:00Z', 'cart_at': '2026-12-14T05:01:00Z', 'order_at': '2026-12-14T05:03:00Z', 'order_id': '20261214-0000123', 'fail': None, 'sends': 1},
        {'store': '[검수] 2호점', 'name': '이', 'tail': '1234', 'lines': {'i1': 1, 'i3': 6}, 'est': {}, 'qty': 7, 'amt': 100800, 'at': '2026-12-14T05:10:00Z', 'cart_at': '2026-12-14T05:11:00Z', 'order_at': None, 'order_id': None, 'fail': ['[검수] 조니워커 200: 품절'], 'sends': 2},
        {'store': '한가람', 'name': '정', 'tail': None, 'lines': {'i1': 1}, 'est': {}, 'qty': 1, 'amt': 46800, 'at': '2026-12-14T05:30:00Z', 'cart_at': None, 'order_at': None, 'order_id': None, 'fail': None, 'sends': 1},
        {'store': '[검수] 3호점', 'name': '박', 'tail': None, 'lines': {}, 'est': {'i2': 3}, 'qty': 0, 'amt': 0, 'at': '2026-12-14T05:20:00Z', 'cart_at': None, 'order_at': None, 'order_id': None, 'fail': None, 'sends': 1}]}

PG = {'ok': True, 'title': '[검수] 연말 행사', 'period': '', 'deadline': '2026-12-20', 'responded': 2,
      'items': [{'id': 'i1', 'name': '[검수] 테라 캔', 'ml': 500, 'price': 46800, 'limit': 12, 'stores': 3, 'hg': 1, 'hq': 0},
                {'id': 'i3', 'name': '[검수] 조니워커 200', 'ml': 200, 'price': 9000, 'limit': None, 'stores': 6, 'hg': 0, 'hq': 0}]}

async def collect_page(b, path, ev, W=390):
    c = await b.new_context(viewport={'width': W, 'height': 800}, accept_downloads=True); log = []; errs = []
    async def h(route):
        u = route.request.url
        if '/rest/v1/rpc/' in u:
            fn = u.split('/rest/v1/rpc/')[1].split('?')[0]
            try: body = json.loads(route.request.post_data or '{}')
            except Exception: body = {}
            log.append([fn, body])
            out = {'event_get': ev, 'event_submit_v2': {'r': 'ok', 'token': TOK, 'mall_items': 2}, 'event_last_v2': {'lines': {'i1': 3}, 'est': {'i1': 9}},
                   'event_last': {}, 'event_hq_v2': HQ, 'event_hq_with_opinions': {'ok': True, 'orders': []}, 'event_mall_setup': {'ok': True, 'items': 1},
                   'event_mall_automatch': {'ok': True, 'matched': 1, 'missing': 0}, 'event_extra_save': {'ok': True, 'qty': 5}, 'event_limit_save': {'ok': True, 'items': 3}, 'event_partner_token': 'c'*32,
                   'event_partner_get': PG if body.get('p_token') == 'c'*32 else {'ok': False}, 'event_partner_save': {'ok': True, 'qty': 7},
                   'event_mall_search': [{'product_no': 3513, 'code': 'P0000FFD', 'name': '(W) 99-카스 500ml캔 * 24EA', 'supplier': 'OB맥주', 'state': 'ok', 'min': 1},
                                         {'product_no': 64, 'code': 'P00000CM', 'name': '자석케이스', 'supplier': '텍포유', 'state': 'soldout', 'min': 1}]}.get(fn, 'ok' if fn.startswith('event_submit') or fn == 'gw_event_submit' else None)
            return await route.fulfill(status=200, content_type='application/json', body=json.dumps(out, ensure_ascii=False))
        await route.fulfill(status=200, content_type='application/json', body='null')
    await c.route('**/*supabase.co/**', h); await c.route('**/cdn.jsdelivr.net/**', lambda r: r.abort())
    async def mallnav(route):
        log.append(('NAV', route.request.url)); await route.fulfill(status=204, body='')
    await c.route('https://whalebeermall.com/**', mallnav)
    pg = await c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    await pg.goto(ROOT + path); await pg.wait_for_timeout(900)
    return c, pg, log, errs

FILL = """async (o)=>{const w=ms=>new Promise(r=>setTimeout(r,ms)),ev=(e,t)=>e.dispatchEvent(new Event(t,{bubbles:true}));
 const st=document.querySelector('#st');st.value=st.options[1].value;ev(st,'change');await w(400);
 const nm=document.querySelector('#nm');nm.value='[검수] 점주';ev(nm,'input');
 for(const [sel,v] of o){const e=document.querySelector(sel);e.value=String(v);ev(e,'input')}
 await w(100);window.__btn=document.querySelector('.bar .btn').textContent;document.querySelector('.bar .btn').click();await w(1500);return document.body.innerText}"""

# ── 가짜 고래몰 ──
def mall_html(path, login=True, mode='ok', body=''):
    stub = """<script>
window.__calls={push:function(x){var a=JSON.parse(localStorage.getItem('__calls')||'[]');a.push(x);localStorage.setItem('__calls',JSON.stringify(a))}};
window.CAPP_ASYNC_METHODS={IS_LOGIN:%s,AppCommon:{addCart:function(bt,pf,list){window.__calls.push([bt,pf,list[0].product_no,list[0].variants_code,list[0].quantity]);var it=list[0],M='%s';
  if(M==='mix')return Promise.reject({code:422,message:'Failed to add the product to the cart'});
  if(it.product_no===7148)return Promise.resolve({errors:[{code:422,message:'The minimum purchase quantity is 6.'}]});
  if(it.product_no===912&&pf==='P')return Promise.resolve({errors:[{code:422,message:'Check which shipping fee payment method is configured for this product and try again.'}]});
  return Promise.resolve({cart:[it]})}}};
</script>""" % ('true' if login else 'false', mode)
    return '<!doctype html><html><head><meta charset="utf-8">' + stub + '</head><body>' + body + '<script>' + CART_JS + '</script></body></html>'

async def mall(b, url, server, login=True, mode='ok', body='', ls=None, wait=1500):
    """server: dict fn -> response; 기록은 server['_log']"""
    c = await b.new_context(viewport={'width': 390, 'height': 800}); errs = []
    server.setdefault('_log', [])
    async def sb(route):
        u = route.request.url; fn = u.split('/rest/v1/rpc/')[1].split('?')[0]
        body_ = json.loads(route.request.post_data or '{}'); server['_log'].append([fn, body_])
        return await route.fulfill(status=200, content_type='application/json', body=json.dumps(server.get(fn, 'ok'), ensure_ascii=False))
    async def mp(route):
        u = route.request.url
        from urllib.parse import urlparse
        await route.fulfill(status=200, content_type='text/html; charset=utf-8', body=mall_html(urlparse(u).path, login, mode, body))
    await c.route('**/*supabase.co/**', sb); await c.route('https://mall.test/**', mp)
    pg = await c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    if ls is not None:
        await pg.goto('https://mall.test/blank.html'); await pg.evaluate("v=>{if(!('at' in v))v.at=Date.now();localStorage.setItem('gw_cart',JSON.stringify(v))}", ls)
    await pg.goto(url); await pg.wait_for_timeout(wait)
    return c, pg, errs

CART = {'ok': True, 'title': 't', 'store': 's', 'cart_at': None, 'order_at': None,
        'items': [{'product_no': 3578, 'variants_code': 'P0000FHQ000A', 'quantity': 2, 'name': '테라 캔'},
                  {'product_no': 7148, 'variants_code': 'P0000KOY000A', 'quantity': 1, 'name': '조니워커 200'},
                  {'product_no': 912, 'variants_code': 'P0000BJC000A', 'quantity': 1, 'name': '칵테일 도구'}],
        'missing': [{'name': '연결 안 된 상품', 'quantity': 3}]}

async def main():
    async with async_playwright() as p:
        P = os.environ.get('HTTPS_PROXY')
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'] + ([f'--proxy-server={P}', '--proxy-bypass-list=127.0.0.1,mall.test'] if P else []))

        # ── A. 점주 화면 ──
        c, pg, log, errs = await collect_page(b, 'collect.html?e=gw-test', E2)
        t = await pg.evaluate('document.body.innerText')
        check('A01 두 칸 행사: 바로 주문·추가 예정 칸과 쉬운 설명이 보인다', '바로 주문' in t and '추가 예정' in t and '주문 아님' in t and len(await pg.query_selector_all('input[id^=e]')) == 3, t[:200])
        check('A02 초도·예상 같은 어려운 말이 없다', '초도' not in t and '예상' not in t)
        check('A03 고래몰 연결 안 된 품목·최소 수량 안내가 품목에 붙는다', '고래몰 담기 안 됨' in t and '6병부터' in t)
        body = await pg.evaluate(FILL, [['#qi1', 2], ['#ei1', 5], ['#ei2', 3]])
        sub = [x for x in log if x[0] == 'event_submit_v2']
        check('A04 보내기 요청 1번, 바로 주문/추가 예정이 따로 간다', len(sub) == 1 and sub[0][1]['p_lines'].get('i1') == 2 and sub[0][1]['p_est'] == {'i1': 5, 'i2': 3}, sub)
        btn = await pg.query_selector('#mallgo'); href = await btn.get_attribute('href') if btn else ''
        check('A05 보낸 뒤 "고래몰에서 바로 주문하기" 버튼이 열쇠를 달고 고래몰로 간다', href == 'https://whalebeermall.com/?gwo=' + TOK + '#gwo=' + TOK and '로그인한 상태에서 누르면' in body, href)
        lbl = await pg.evaluate('window.__btn'); nav = [x[1] for x in log if x[0] == 'NAV']
        check('A05b 보내기 버튼 이름이 "본사에 보내고 고래몰에서 바로 주문하기"', lbl.strip() == '본사에 보내고 고래몰에서 바로 주문하기', lbl)
        check('A05c 보내면 따로 안 눌러도 고래몰(열쇠 단 주소)로 바로 넘어간다', nav == ['https://whalebeermall.com/?gwo=' + TOK], nav)
        check('A06 보낸 화면 표에 바로 주문·추가 예정이 같이 나온다', '추가 예정' in body and '5병' in body, body[:300])
        await pg.evaluate("document.querySelector('.btn2').click()"); await pg.wait_for_timeout(300)
        v = await pg.evaluate("[document.querySelector('#qi1').value,document.querySelector('#ei1').value,document.querySelector('#nm').value]")
        check('A07 수량 고치기를 누르면 넣었던 수량·이름이 그대로 있다', v == ['2', '5', '[검수] 점주'], v)
        check('A08 화면 오류 없음', not errs, errs); await c.close()

        c, pg, log, errs = await collect_page(b, 'collect.html?e=gw-test', E2)
        opts = await pg.evaluate("[...document.querySelectorAll('#st option')].map(o=>o.value)")
        check('A13 점주 링크 매장 목록에는 한가람·본사가 없다(본사 현황에서 넣음)', '한가람' not in opts and '본사' not in opts, opts); await c.close()

        c, pg, log, errs = await collect_page(b, 'collect.html?e=gw-test', E2)
        body = await pg.evaluate(FILL, [['#ei1', 4]])
        sub = [x for x in log if x[0] == 'event_submit_v2']
        check('A09 추가 예정만 넣어도 보낼 수 있다', len(sub) == 1 and sub[0][1]['p_lines'].get('i1', 0) == 0 and sub[0][1]['p_est'] == {'i1': 4}, sub)
        check('A09b 고래몰에 담을 바로 주문이 없으면 고래몰로 넘어가지 않고 고래몰 버튼도 없다', not [x for x in log if x[0] == 'NAV'] and not await pg.query_selector('#mallgo'), [x for x in log if x[0] == 'NAV']); await c.close()

        c, pg, log, errs = await collect_page(b, 'collect.html?e=gw-test', E2)
        await pg.evaluate("(async()=>{const st=document.querySelector('#st');st.value=st.options[2].value;st.dispatchEvent(new Event('change',{bubbles:true}))})()"); await pg.wait_for_timeout(600)
        v0 = await pg.evaluate("[document.querySelector('#qi1').value,document.querySelector('#ei1').value]")
        await pg.evaluate("localStorage.setItem('gwsent:gw-test:[검수] 1호점',JSON.stringify({lines:{i1:3},est:{i1:9}}))")
        await pg.evaluate("(async()=>{const st=document.querySelector('#st');st.value=st.options[1].value;st.dispatchEvent(new Event('change',{bubbles:true}))})()"); await pg.wait_for_timeout(600)
        v = await pg.evaluate("[document.querySelector('#qi1').value,document.querySelector('#ei1').value]")
        check('A10 이 폰에서 보낸 매장만 전에 보낸 수량(두 칸)을 불러오고, 다른 매장 수량은 안 보인다(서버에 묻지 않음)', v == ['3', '9'] and v0 == ['', ''] and not any(x[0].startswith('event_last') for x in log), [v0, v]); await c.close()

        c, pg, log, errs = await collect_page(b, 'collect.html?e=gw-test', E1)
        t = await pg.evaluate('document.body.innerText')
        await pg.evaluate(FILL, [['#qi1', 2]])
        fns = [x[0] for x in log]
        check('A11 예전 행사(한 칸)는 예전 화면·예전 보내기 그대로', '추가 예정' not in t and 'gw_event_submit' in fns and 'event_submit_v2' not in fns, fns); await c.close()

        c, pg, log, errs = await collect_page(b, 'collect.html?e=gw-test', E2, W=360)
        sw = await pg.evaluate('[document.documentElement.scrollWidth,innerWidth]')
        check('A12 휴대폰 폭(360)에서 옆으로 넘치지 않는다', sw[0] <= sw[1] + 1, sw); await c.close()

        # ── B. 본사 현황 ──
        c, pg, log, errs = await collect_page(b, 'collect.html?e=gw-test#hq=tok123', E2)
        t = await pg.evaluate('document.body.innerText')
        check('B01 고래몰 주문 완료/담기만/안 넘어감 숫자', '주문 완료 1곳' in t and '담기만 1곳' in t and '안 넘어감 1곳' in t and '가맹점 외(한가람·본사) 1곳' in t, t[:300])
        check('B02 매장별 상태·주문번호·담기 실패 이유가 보인다', '20261214-0000123' in t and '고래몰 담기 실패: [검수] 조니워커 200: 품절' in t and '담기 실패 있음 1곳' in t)
        check('B12 한가람은 "가맹점 외"로 표시되고 안 보낸 매장 목록에 안 섞인다', '한가람 가맹점 외' in t.replace('\n',' ') and '안 보낸 매장 0곳' in t, t[t.find('안 보낸'):t.find('안 보낸')+40])
        wt = await pg.evaluate("(document.querySelector('#whoTop')||{}).innerText||''")
        tw = await pg.evaluate("[...document.querySelectorAll('#total .who')].map(e=>e.innerText).join('|')")
        check('B14 위쪽에 주문한 매장 이름·상태, 총 발주 표 품목 밑에 매장별 수량', '주문한 매장' in wt and '예정' in wt and '고래몰 주문 완료' in wt and '가맹점 외' in wt and len(tw) > 0, [wt[:200], tw[:200]])
        if os.environ.get('SHOTS'): await pg.screenshot(path=os.environ['SHOTS'] + '/hq_who.png', full_page=False)
        check('B03 품절·연결 안 됨 경고', '고래몰 품절' in t and '고래몰 연결 안 됨' in t and '최소 6개' in t)
        check('B04 바로 주문·추가 예정 합계', '바로 주문 10병' in t and '추가 예정 8병' in t, t[:120])
        await pg.evaluate("[...document.querySelectorAll('.mapr button')][1].click()"); await pg.wait_for_timeout(500)
        t2 = await pg.evaluate("document.querySelector('#mpi2').innerText")
        check('B05 상품 고르기: 고래몰 검색 결과에 공급사·코드·품절 표시', '카스' in t2 and 'P0000FFD' in t2 and '품절' in t2, t2)
        await pg.evaluate("document.querySelector('#mri2 button').click()"); await pg.wait_for_timeout(500)
        s = [x for x in log if x[0] == 'event_mall_setup']
        check('B06 고른 상품을 저장하는 요청(본사 열쇠·품목·상품번호)', s and s[-1][1]['p_token'] == 'tok123' and s[-1][1]['p']['items'] == [{'id': 'i2', 'product_no': 3513}], s[-1:])
        await pg.evaluate("document.querySelector('#automatch').click()"); await pg.wait_for_timeout(500)
        check('B07 이름으로 자동 연결 버튼', any(x[0] == 'event_mall_automatch' for x in log))
        await pg.evaluate("document.querySelector('#tgTwo').click()"); await pg.wait_for_timeout(500)
        s = [x for x in log if x[0] == 'event_mall_setup']
        check('B08 두 칸 끄기 설정 저장', s[-1][1]['p'] == {'qty_mode': 'one'}, s[-1:])
        async with pg.expect_download() as d:
            await pg.evaluate("csv2()")
        dl = await d.value; csv = open(await dl.path(), encoding='utf-8-sig').read()
        check('B09 엑셀(CSV)에 가맹점·한가람·본사·총 발주량 칸, 매장별 바로/추가 예정, 고래몰 상태 줄', '가맹점 바로 주문,한가람,본사,총 발주량' in csv and '가맹점 외(고래몰 아님)' in csv and '[검수] 1호점 바로' in csv and '[검수] 1호점 추가예정' in csv and '주문 완료 20261214-0000123' in csv and '담기만' in csv, csv[:300])
        t = await pg.evaluate("document.querySelector('#total').innerText")
        check('B13 총 발주량 = 가맹점 + 한가람 + 본사', '총 발주량 10병' in t and '가맹점 바로 주문 9 + 한가람 1 + 본사 0' in t, t[:200])
        await pg.fill('.xq[data-x="본사"][data-i="i1"]', '5'); await pg.click('#xsave'); await pg.wait_for_timeout(700)
        s_ = [x for x in log if x[0] == 'event_extra_save']
        check('B14 가맹점 외 추가 발주 저장: 바뀐 곳(본사)만 본사 열쇠로 저장', len(s_) == 1 and s_[0][1]['p_store'] == '본사' and s_[0][1]['p_lines']['i1'] == 5 and s_[0][1]['p_token'] == 'tok123', s_)
        t = await pg.evaluate("document.querySelector('#total').innerText")
        check('B15 총 발주량 표에 광선비 한도와 부족분', '12 8병 부족' in t.replace('\t',' '), t[:300])
        await pg.fill('.lq[data-i="i3"]', '20'); await pg.click('#xsave'); await pg.wait_for_timeout(700)
        s_ = [x for x in log if x[0] == 'event_limit_save']
        check('B16 한도 수량을 바꾸면 저장 요청(본사 열쇠)', s_ and {'id': 'i3', 'limit': '20'} in s_[-1][1]['p_items'] and s_[-1][1]['p_token'] == 'tok123', s_[-1:])
        await pg.evaluate("document.querySelector('#hglink').click()"); await pg.wait_for_timeout(500)
        hl = await pg.evaluate('window.__hglink||""')
        check('B17 한가람 링크 복사: 한가람 열쇠(#hg=)로 된 링크', hl.endswith('collect.html?e=gw-test#hg=' + 'c'*32) and 'tok123' not in hl, hl)
        check('B10 화면 오류 없음', not errs, errs); await c.close()

        # ── D. 한가람 링크 ──
        c, pg, log, errs = await collect_page(b, 'collect.html?e=gw-test#hg=' + 'c'*32, E2)
        t = await pg.evaluate('document.body.innerText')
        check('D01 한가람 화면: 품목별 가맹점·본사·한도·부족분과 한가람 칸만, 매장별 상세 없음', '한가람' in t and '총 발주 10병' in t and '8병 부족' in t and '[검수] 1호점' not in t and len(await pg.query_selector_all('.hq_')) == 2 and not any(x[0] in ('event_hq_v2', 'event_get') for x in log), [t[:300], [x[0] for x in log]])
        await pg.fill('.hq_[data-i="i3"]', '4'); await pg.click('#hgsave'); await pg.wait_for_timeout(800)
        s_ = [x for x in log if x[0] == 'event_partner_save']
        check('D02 한가람 수량 저장: 한가람 열쇠로, 넣은 수량 그대로', s_ and s_[0][1]['p_token'] == 'c'*32 and s_[0][1]['p_lines'] == {'i1': 1, 'i3': 4}, s_)
        check('D03 화면 오류 없음', not errs, errs); await c.close()
        c, pg, log, errs = await collect_page(b, 'collect.html?e=gw-test#hg=' + 'd'*32, E2)
        t = await pg.evaluate('document.body.innerText')
        check('D04 틀린 한가람 열쇠는 열리지 않는다', '열 수 없어요' in t, t[:80]); await c.close()

        c, pg, log, errs = await collect_page(b, 'collect.html?e=gw-test#hq=tok123', E1)
        t = await pg.evaluate('document.body.innerText')
        await pg.evaluate("document.querySelector('#mallon').click()"); await pg.wait_for_timeout(600)
        fns = [x[0] for x in log]
        check('B11 예전 행사 본사 화면: 고래몰 담기 켜기 → 설정·자동 연결 요청', '고래몰 담기 켜기' in t and 'event_mall_setup' in fns and 'event_mall_automatch' in fns, fns); await c.close()

        # ── C. 고래몰 스크립트 ──
        srv = {'event_mall_cart': CART}
        c, pg, errs = await mall(b, 'https://mall.test/?gwo=' + TOK, srv, wait=2500)
        calls = await pg.evaluate("JSON.parse(localStorage.getItem('__calls')||'[]')"); u = pg.url
        log = srv['_log']
        check('C01 로그인 상태: 품목을 하나씩 담는다(최소 수량 실패 품목도 시도, 착불 상품은 C로 재시도)',
              [x[2] for x in calls] == [3578, 7148, 912, 912] and calls[3][1] == 'C' and calls[0][3] == 'P0000FHQ000A', calls)
        check('C02 담은 뒤 장바구니 화면으로 간다', u.endswith('/order/basket.html'), u)
        marks = [x[1] for x in log if x[0] == 'event_mall_mark']
        check('C03 본사에 "담음"과 실패 이유(최소 6개)를 남긴다', marks and marks[0]['p_step'] == 'cart' and marks[1]['p_step'] == 'fail' and '최소 6개' in marks[1]['p_ref'], marks)
        st = await pg.evaluate("JSON.parse(localStorage.getItem('gw_cart'))")
        t = await pg.evaluate('document.body.innerText')
        check('C04 장바구니 화면 안내: 담았어요 + 안 담긴 품목(연결 안 됨·최소 수량)', '주문하기' in t and '연결 안 된 상품' in t and '최소 6개' in t, t[:300])
        check('C05 오류 없음', not errs, errs); await c.close()

        srv = {'event_mall_cart': dict(CART, cart_at='2026-12-14T05:01:00Z')}
        c, pg, errs = await mall(b, 'https://mall.test/product/detail.html?gwo=' + TOK + '&x=1', srv, wait=800)
        u0 = await pg.evaluate('location.search')
        check('C06 주소창에서 열쇠를 지운다(다른 값은 남김)', 'gwo' not in u0 and 'x=1' in u0, u0); await c.close()

        srv = {'event_mall_cart': CART}
        c, pg, errs = await mall(b, 'https://mall.test/?gwo=' + TOK, srv, login=False, wait=2000)
        u = pg.url
        check('C07 로그인 안 됨: 로그인 화면으로, 돌아올 주소에 열쇠', '/member/login.html' in u and TOK in u and not [x for x in srv['_log'] if x[0] == 'event_mall_cart'], u); await c.close()

        srv = {'event_mall_cart': CART}
        c, pg, errs = await mall(b, 'https://mall.test/intro/member.html?returnUrl=%2F%3Fgwo%3D' + TOK, srv, login=False, wait=800)
        st = await pg.evaluate("JSON.parse(localStorage.getItem('gw_cart'))"); t = await pg.evaluate('document.body.innerText')
        check('C08 회원 안내 화면(returnUrl)에서도 열쇠를 기억하고 로그인 안내', st and st['t'] == TOK and st['step'] == 'new' and '로그인하면' in t and pg.url.find('/intro/member.html') > 0, st); await c.close()

        srv = {'event_mall_cart': CART}
        c, pg, errs = await mall(b, 'https://mall.test/intro/member.html?returnUrl=%2Findex.html#gwo=' + TOK, srv, login=False, wait=800)
        st = await pg.evaluate("JSON.parse(localStorage.getItem('gw_cart'))"); t = await pg.evaluate('document.body.innerText')
        check('C08b 로그인 안 된 점주: 고래몰이 주소의 열쇠(?gwo)를 지우고 회원 안내로 보내도, 주소 뒤 #gwo 로 열쇠를 기억하고 로그인 안내', st and st['t'] == TOK and st['step'] == 'new' and '로그인하면' in t, st); await c.close()

        srv = {'event_mall_cart': CART}
        c, pg, errs = await mall(b, 'https://mall.test/index.html', srv, ls={'t': TOK, 'step': 'new', 'at': 0}, wait=500)
        calls = await pg.evaluate("JSON.parse(localStorage.getItem('__calls')||'[]')")
        check('C09 열쇠가 너무 오래됐으면(하루 넘음) 아무것도 안 한다', calls == [], calls); await c.close()

        srv = {'event_mall_cart': CART}
        c, pg, errs = await mall(b, 'https://mall.test/index.html', srv, ls={'t': TOK, 'step': 'new'}, wait=2500)
        calls = await pg.evaluate("JSON.parse(localStorage.getItem('__calls')||'[]')")
        check('C10 로그인하고 돌아오면(열쇠만 기억된 상태) 이어서 담는다', len(calls) == 4, calls); await c.close()

        srv = {'event_mall_cart': CART}
        c, pg, errs = await mall(b, 'https://mall.test/?gwo=' + TOK, srv, mode='mix', wait=2500)
        t = await pg.evaluate('document.body.innerText'); marks = [x[1] for x in srv['_log'] if x[0] == 'event_mall_mark']
        check('C11 전부 실패(장바구니에 비품 섞임): 이유 안내, 장바구니로 안 넘어감, 본사에 실패 기록', '함께 주문할 수 없는' in t and '/order/basket.html' not in pg.url and marks and marks[-1]['p_step'] == 'fail', [t[:120], marks]); await c.close()

        srv = {'event_mall_cart': dict(CART, cart_at='2026-12-14T05:01:00Z')}
        c, pg, errs = await mall(b, 'https://mall.test/?gwo=' + TOK, srv, wait=1500)
        t = await pg.evaluate('document.body.innerText'); calls = await pg.evaluate("JSON.parse(localStorage.getItem('__calls')||'[]')")
        check('C12 이미 담은 주문: 바로 또 담지 않고 물어본다', '이미 장바구니에 담았어요' in t and calls == [], t[:150])
        await pg.evaluate("document.querySelector('[data-gw=again]').click()"); await pg.wait_for_timeout(2000)
        calls = await pg.evaluate("JSON.parse(localStorage.getItem('__calls')||'[]')")
        check('C13 "한 번 더 담기"를 누르면 담는다', len(calls) == 4, calls); await c.close()

        srv = {'event_mall_cart': {'ok': False}}
        c, pg, errs = await mall(b, 'https://mall.test/?gwo=' + TOK, srv, wait=1500)
        t = await pg.evaluate('document.body.innerText'); st = await pg.evaluate("localStorage.getItem('gw_cart')")
        check('C14 틀린 열쇠: 안내만 하고 기억을 지운다', '찾지 못했어요' in t and st is None, t[:100]); await c.close()

        srv = {}
        c, pg, errs = await mall(b, 'https://mall.test/order/order_result.html', srv, ls={'t': TOK, 'step': 'cart', 'at': 0}, body='<p>주문번호 20261214-0001234</p>', wait=200)
        marks = [x[1] for x in srv['_log'] if x[0] == 'event_mall_mark']
        check('C15 오래된 기록은 주문완료 화면에서도 보고하지 않는다', not marks, marks); await c.close()

        srv = {}
        c, pg, errs = await mall(b, 'https://mall.test/order/order_result.html', srv, ls={'t': TOK, 'step': 'cart'}, body='<div>주문이 완료되었습니다. 주문번호 : 20261214-0001234</div>', wait=1200)
        marks = [x[1] for x in srv['_log'] if x[0] == 'event_mall_mark']; st = await pg.evaluate("localStorage.getItem('gw_cart')")
        check('C16 주문완료 화면: 주문번호를 본사에 알리고 기억을 지운다', marks == [{'p_token': TOK, 'p_step': 'order', 'p_ref': '20261214-0001234'}] and st is None, marks); await c.close()

        srv = {'event_mall_cart': CART}
        c, pg, errs = await mall(b, 'https://mall.test/skin-skin16/?gwo=' + TOK, srv, wait=2500)
        check('C17 디자인 미리보기 주소(/skin-skin16)에서는 같은 미리보기 장바구니로 간다', pg.url.endswith('/skin-skin16/order/basket.html'), pg.url); await c.close()

        srv = {'event_mall_cart': CART}
        c, pg, errs = await mall(b, 'https://mall.test/index.html', srv, wait=500)
        calls = await pg.evaluate("JSON.parse(localStorage.getItem('__calls')||'[]')"); n = len(srv['_log'])
        check('C18 열쇠 없이 고래몰을 열면 아무것도 하지 않는다(서버 요청 0)', calls == [] and n == 0, [calls, n]); await c.close()

        await b.close()
    print(f'\n결과: {sum(R)}/{len(R)} 통과'); sys.exit(0 if all(R) else 1)

asyncio.run(main())
