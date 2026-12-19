"""2026-12-19 본사 요청: 행사 기간이 끝나면 주문 막기 + 행사 종료 표시 시험 (가짜 서버, 운영 서버·실제 고래몰에 아무것도 보내지 않음)
E01 진행 중: 점주 화면 머리에 "12.23까지 보내 주세요 (D-4)", 주문 칸 보임
E02 오늘이 마지막 날: "(오늘 마감)"
E03 끝난 행사: "행사 기간이 끝났어요(12.11까지)" 안내 + "행사 종료" 표시, 주문 칸·보내기 줄 숨김
E04 본사 현황(새 행사): "주문 받는 기간" 칸에 접수 마감일·행사 끝나는 날이 채워져 있고, 저장하면 event_mall_setup 에 두 날짜가 감
E05 본사 현황(예전 행사, 1칸·고래몰 꺼짐): 같은 칸이 있음
G01 고래몰 화면(gw-cart.js): 서버가 closed 를 주면 담지 않고 "12.11에 끝나서 담지 않아요" 안내
사용: python3 harness/tests/t_evend1219.py http://127.0.0.1:8790/
"""
import asyncio, json, os, sys
from playwright.async_api import async_playwright
ROOT = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8790/'
HERE = os.path.dirname(os.path.abspath(__file__))
R = []
def check(name, ok, info=''):
    R.append(bool(ok)); print(('PASS' if ok else 'FAIL'), name, json.dumps(info, ensure_ascii=False)[:400], flush=True)

ITEMS = [{'id': 'i1', 'name': '[검수] 달모어 12년', 'ml': 700, 'pack': 6, 'price': 103000, 'list': 108900, 'ad': 0, 'img': None, 'mall': True, 'mall_min': None}]
BASE = {'open': True, 'locked': False, 'ended': False, 'lock': False, 'title': '[검수] 기간 행사', 'period': '', 'deadline': '2026-12-23', 'period_end': None,
        'end': '2026-12-23', 'today': '2026-12-19', 'stores': ['[검수] 1호점'], 'qty_mode': 'two', 'mall_order': True, 'intro': None, 'items': ITEMS}
HQ = {'ok': True, 'qty_mode': 'two', 'mall_order': True, 'items': [{'id': 'i1', 'name': '[검수] 달모어 12년', 'mall_product_no': 9972, 'mall_variant': 'P0000OTO000A', 'mall_name': '달모어', 'mall_state': 'ok', 'mall_min': 1}], 'orders': []}
HQ_OLD = {'ok': True, 'orders': [], 'items': []}

async def page(b, path, ev):
    c = await b.new_context(viewport={'width': 390, 'height': 800}); log = []; errs = []
    async def h(route):
        u = route.request.url
        fn = u.split('/rest/v1/rpc/')[1].split('?')[0] if '/rest/v1/rpc/' in u else ''
        try: body = json.loads(route.request.post_data or '{}')
        except Exception: body = {}
        log.append([fn, body])
        out = {'event_get': ev, 'event_hq_v2': HQ, 'event_hq_with_opinions': HQ_OLD, 'event_hq': HQ_OLD, 'event_mall_setup': {'ok': True, 'items': 0}, 'event_last_v2': None, 'event_last': None}.get(fn)
        await route.fulfill(status=200, content_type='application/json', body=json.dumps(out, ensure_ascii=False))
    await c.route('**/*supabase.co/**', h)
    await c.route('**/cdn.jsdelivr.net/**', lambda r: r.abort())
    await c.route('https://whalebeermall.com/**', lambda r: r.fulfill(status=204, body=''))
    pg = await c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    await pg.goto(ROOT + path); await pg.wait_for_timeout(900)
    return c, pg, log, errs

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        c, pg, log, errs = await page(b, 'collect.html?e=gw-test', BASE)
        head = await pg.inner_text('.head'); vis = await pg.is_visible('#st')
        check('E01 진행 중: 12.23까지 보내 주세요 (D-4), 주문 칸 보임', '12.23까지 보내 주세요 (D-4)' in head and vis and not errs, [head, vis, errs]); await c.close()

        c, pg, log, errs = await page(b, 'collect.html?e=gw-test', dict(BASE, today='2026-12-23'))
        head = await pg.inner_text('.head')
        check('E02 마지막 날: (오늘 마감)', '(오늘 마감)' in head, head); await c.close()

        ended = dict(BASE, open=False, locked=True, ended=True, deadline='2026-12-11', end='2026-12-11')
        c, pg, log, errs = await page(b, 'collect.html?e=gw-test', ended)
        t = await pg.inner_text('#app'); st = await pg.is_visible('#st'); bar = await pg.evaluate("(()=>{const e=document.querySelector('#bar');return !!e&&getComputedStyle(e).display!=='none'})()")
        check('E03 끝난 행사: 종료 안내·표시, 주문 칸·보내기 숨김', '행사 기간이 끝났어요(12.11까지)' in t and '행사 종료' in t and not st and not bar and not errs, [t[:200], st, bar, errs]); await c.close()

        c, pg, log, errs = await page(b, 'collect.html?e=gw-test#hq=tok123', dict(BASE, period_end='2026-12-31'))
        ok1 = await pg.is_visible('#endset'); dl = await pg.input_value('#dlIn'); pe = await pg.input_value('#peIn'); et = await pg.inner_text('#endset')
        await pg.fill('#peIn', '2027-01-05'); await pg.click('#endsave'); await pg.wait_for_timeout(700)
        sv = [x[1] for x in log if x[0] == 'event_mall_setup']
        check('E04 본사(새 행사): 기간 칸 채워짐·상태 D-4·저장 시 두 날짜 전송',
              ok1 and dl == '2026-12-23' and pe == '2026-12-31' and 'D-4' in et and sv and sv[-1]['p'] == {'deadline': '2026-12-23', 'period_end': '2027-01-05'} and not errs, [ok1, dl, pe, et, sv, errs]); await c.close()

        c, pg, log, errs = await page(b, 'collect.html?e=dec-2026#hq=tok123', dict(BASE, qty_mode='one', mall_order=False, deadline=None, period_end='2026-12-31', end='2026-12-31'))
        ok2 = await pg.is_visible('#endset'); pe = await pg.input_value('#peIn') if ok2 else None
        check('E05 본사(예전 행사): 기간 칸 있음', ok2 and pe == '2026-12-31' and not errs, [ok2, pe, errs]); await c.close()

        g = {'__file__': os.path.join(HERE, 't_cartsync1216.py')}
        exec(open(os.path.join(HERE, 't_cartsync1216.py'), encoding='utf-8').read().split('async def main')[0], g)
        c, pg, s, errs = await g['run'](b, {}, {'ok': False, 'closed': True, 'title': 't', 'end': '2026-12-11'})
        txt = await pg.evaluate('document.body.innerText')
        check('G01 고래몰: 끝난 행사는 담지 않고 안내', not s['adds'] and '12.11에 끝나서 고래몰 장바구니에 담지 않아요' in txt and not errs, [s['adds'], txt[:200], errs]); await c.close()
        await b.close()
    print(f'\nTOTAL {sum(R)} / {len(R)}'); sys.exit(0 if all(R) else 1)

asyncio.run(main())
