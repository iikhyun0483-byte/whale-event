"""2026-12-19 점주 주문 화면에서 상품 이름·사진을 누르면 사진·설명 창 시험 (가짜 서버, 운영 서버에 아무것도 보내지 않음)
V01 상품 이름에 누를 수 있는 표시(data-pv)가 있음
V02 이름을 누르면 창이 열리고 event_item_info 에 행사 주소·상품 id 가 감, 고래몰 사진·요약·사양이 보임, 가격 칸은 안 보임
V03 Esc 로 닫힘
V04 정보 없는 상품: "사진을 아직 찾지 못했어요"·"설명을 아직 찾지 못했어요" 안내
V05 서버 오류여도 창이 깨지지 않고 안내가 나옴, 화면 오류 0
사용: python3 harness/tests/t_pv1219.py http://127.0.0.1:8790/
"""
import asyncio, json, sys
from playwright.async_api import async_playwright
ROOT = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8790/'
R = []
def check(name, ok, info=''):
    R.append(bool(ok)); print(('PASS' if ok else 'FAIL'), name, json.dumps(info, ensure_ascii=False)[:400], flush=True)
ITEMS = [{'id': 'a1', 'name': '[시험] 화요 3종 선물세트', 'ml': 375, 'pack': 4, 'price': 30000, 'list': 0, 'ad': 0, 'img': None, 'mall': False},
         {'id': 'b2', 'name': '[시험] 없는 상품', 'ml': 700, 'pack': 6, 'price': 10000, 'list': 0, 'ad': 0, 'img': None, 'mall': False},
         {'id': 'c3', 'name': '[시험] 오류 상품', 'ml': 700, 'pack': 6, 'price': 10000, 'list': 0, 'ad': 0, 'img': None, 'mall': False}]
EV = {'open': True, 'locked': False, 'ended': False, 'lock': False, 'title': '[시험] 사진 창', 'period': '', 'deadline': '2026-12-23', 'period_end': None,
      'end': '2026-12-23', 'today': '2026-12-19', 'stores': ['[시험] 1호점'], 'qty_mode': 'one', 'mall_order': False, 'intro': None, 'items': ITEMS}
INFO = {'a1': {'name': '[시험] 화요 3종 선물세트', 'img': 'https://whalebeermall.com/web/product/big/test.jpg',
               'info': {'name': '[★선물세트★] 화요 3종 선물세트', 'summary': '화요17·25·41 한 병씩', 'desc': None, 'spec': {'제품구분': '소주', '판매가': '30,000원'}, 'pno': 9914, 'src': 'mall'}},
        'b2': {'name': '[시험] 없는 상품', 'img': None, 'info': None}}
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); c = await b.new_context(viewport={'width': 390, 'height': 800}); log = []; errs = []
        async def h(route):
            u = route.request.url; fn = u.split('/rest/v1/rpc/')[1].split('?')[0] if '/rest/v1/rpc/' in u else ''
            body = json.loads(route.request.post_data or '{}'); log.append([fn, body])
            if fn == 'event_item_info' and body.get('p_item') == 'c3':
                return await route.fulfill(status=500, body='{}')
            out = {'event_get': EV, 'event_item_info': INFO.get(body.get('p_item'))}.get(fn)
            await route.fulfill(status=200, content_type='application/json', body=json.dumps(out, ensure_ascii=False))
        await c.route('**/*supabase.co/**', h); await c.route('**/cdn.jsdelivr.net/**', lambda r: r.abort())
        await c.route('https://whalebeermall.com/**', lambda r: r.fulfill(status=204, body=''))
        pg = await c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto(ROOT + 'collect.html?e=gw-test'); await pg.wait_for_timeout(900)
        n = await pg.locator('b.pn[data-pv]').count()
        check('V01 상품 이름 3개 누를 수 있음', n == 3, n)
        await pg.click('b.pn[data-pv="a1"]'); await pg.wait_for_timeout(500)
        t = await pg.inner_text('#pvBox'); src = await pg.get_attribute('#pvBox .pv-img', 'src')
        call = [x[1] for x in log if x[0] == 'event_item_info']
        check('V02 창: 고래몰 사진·요약·사양, 가격 없음, 서버에 행사·상품 id', src and 'whalebeermall' in src and '화요17·25·41' in t and '소주' in t and '30,000' not in t and '고래몰 9914' in t
              and call == [{'p_slug': 'gw-test', 'p_item': 'a1'}], [t, src, call])
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(200)
        check('V03 Esc 로 닫힘', await pg.locator('#pvBox').count() == 0)
        await pg.click('b.pn[data-pv="b2"]'); await pg.wait_for_timeout(400); t = await pg.inner_text('#pvBox')
        check('V04 정보 없는 상품 안내', '사진을 아직 찾지 못했어요' in t and '설명을 아직 찾지 못했어요' in t, t)
        await pg.click('.pv-x'); await pg.click('b.pn[data-pv="c3"]'); await pg.wait_for_timeout(400); t = await pg.inner_text('#pvBox')
        check('V05 서버 오류에도 안내, 화면 오류 0', '찾지 못했어요' in t and not errs, [t, errs])
        await b.close()
    print(f'{sum(R)}/{len(R)}'); sys.exit(0 if all(R) else 1)
asyncio.run(main())
