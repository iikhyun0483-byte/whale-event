"""2026-12-15 달모어·탐나불린 행사 요청서 반영 시험 (가짜 서버, 운영 서버에 아무것도 보내지 않음)
A 점주 화면: 안내문 4줄, 고래 노트 버튼 2개(새 탭, https만), 수량 설명(초기·예상 + 예시), 칸 이름 '초기 발주수량'·'예상 발주수량', 정상가 줄긋기, 사진,
  하단 합계 3종(초기 금액·예상 금액·광고선전비 = (초기+예상)×광선비), 보낸 요청 내용, 보낸 뒤 요약(금액·광고선전비), 마감 지나면 잠김 안내
B 예전 행사(안내문 없음)는 예전 그대로(칸 이름 '바로 주문'·'추가 예정', 하단 한 줄)
C 본사 현황: 총 발주금액(초기+예상)·광고선전비 합계, 매장별 엑셀(매장 × 품목, 안 보낸 매장 포함, 품목별 합계 시트)
사용: python3 harness/tests/t_event1215.py http://127.0.0.1:8790/
"""
import asyncio, json, sys
from playwright.async_api import async_playwright
ROOT = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8790/'
R = []
def check(name, ok, info=''):
    R.append(bool(ok)); print(('PASS' if ok else 'FAIL'), name, json.dumps(info, ensure_ascii=False)[:400], flush=True)

IMG = 'https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/ev/x/1.jpg'
INTRO = {'lines': ['[검수] 안내 첫 줄', '[검수] 안내 둘째 줄'],
         'links': [{'t': '고래 노트_001 달모어', 'u': 'https://claude.ai/artifact/AAA'}, {'t': '고래 노트_002 탐나불린', 'u': 'https://claude.ai/artifact/BBB'}, {'t': '나쁜 링크', 'u': 'javascript:alert(1)'}],
         'labels': {'init': '초기 발주수량', 'est': '예상 발주수량'},
         'explain': [{'h': '초기 발주수량', 't': '조사가 끝나면 바로 발주 진행되는 수량이에요.', 'ex': '예) 달모어 12년 / 6 → 바로 6병 입고'},
                     {'h': '예상 발주수량', 't': '행사 기간 중 주류몰에서 추가로 주문할 예정 수량이에요.', 'ex': '예) 셰리 / 12 → 1월 중 12병 더'}], 'totals': True}
EV = {'open': True, 'locked': False, 'lock': True, 'title': '[검수] 달모어 행사', 'period': '', 'deadline': '2026-12-21', 'stores': ['[검수] 1호점', '[검수] 2호점', '[검수] 3호점'],
      'qty_mode': 'two', 'mall_order': True, 'intro': INTRO,
      'items': [{'id': 'i1', 'name': '[검수] 달모어 12년', 'ml': 700, 'pack': 6, 'price': 103000, 'list': 108900, 'ad': 5000, 'img': IMG, 'mall': True, 'mall_min': None},
                {'id': 'i2', 'name': '[검수] 탐나불린 셰리', 'ml': 700, 'pack': 6, 'price': 43400, 'list': 43450, 'ad': 2000, 'img': IMG, 'mall': True, 'mall_min': None}]}
EV_OLD = dict(EV, intro=None, lock=False, items=[dict(i, list=None) for i in EV['items']])
EV_LOCK = dict(EV, open=False, locked=True)
HQ = {'ok': True, 'qty_mode': 'two', 'mall_order': True,
      'items': [{'id': 'i1', 'name': '[검수] 달모어 12년', 'mall_product_no': 9972, 'mall_variant': 'P0000OTO000A', 'mall_name': '달모어 12년 700ml(+케이스)', 'mall_state': 'ok', 'mall_min': 1},
                {'id': 'i2', 'name': '[검수] 탐나불린 셰리', 'mall_product_no': 9983, 'mall_variant': 'P0000OTZ000A', 'mall_name': '탐나불린 셰리 700ml', 'mall_state': 'ok', 'mall_min': 1}],
      'orders': [{'store': '[검수] 1호점', 'name': '김', 'tail': '1234', 'lines': {'i1': 6}, 'est': {'i1': 6, 'i2': 12}, 'qty': 6, 'amt': 618000, 'at': '2026-12-15T05:00:00Z',
                  'cart_at': '2026-12-15T05:01:00Z', 'order_at': None, 'order_id': None, 'fail': None, 'sends': 2, 'opinion': '[검수] 의견'}]}

async def page(b, path, ev, xlsx_js=None):
    c = await b.new_context(viewport={'width': 390, 'height': 800}, accept_downloads=True); log = []; errs = []
    async def h(route):
        u = route.request.url
        if '/rest/v1/rpc/' in u:
            fn = u.split('/rest/v1/rpc/')[1].split('?')[0]
            try: body = json.loads(route.request.post_data or '{}')
            except Exception: body = {}
            log.append([fn, body])
            out = {'event_get': ev, 'event_submit_v2': {'r': 'ok', 'token': 'a' * 36, 'mall_items': 2}, 'event_hq_v2': HQ, 'event_last_v2': None}.get(fn)
            return await route.fulfill(status=200, content_type='application/json', body=json.dumps(out, ensure_ascii=False))
        await route.fulfill(status=200, content_type='application/json', body='null')
    await c.route('**/*supabase.co/rest/**', h)
    async def cdn(route):
        if xlsx_js and 'xlsx' in route.request.url: return await route.fulfill(status=200, content_type='application/javascript', body=xlsx_js)
        await route.abort()
    await c.route('**/cdn.jsdelivr.net/**', cdn)
    await c.route('https://whalebeermall.com/**', lambda r: r.fulfill(status=204, body=''))
    await c.route('**/*supabase.co/storage/**', lambda r: r.fulfill(status=200, content_type='image/jpeg', body=b''))
    pg = await c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    await pg.goto(ROOT + path); await pg.wait_for_timeout(900)
    return c, pg, log, errs

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        # ── A ──
        c, pg, log, errs = await page(b, 'collect.html?e=gw-test', EV)
        t = await pg.evaluate('document.body.innerText')
        check('A01 안내문 줄이 보인다', '[검수] 안내 첫 줄' in t and '[검수] 안내 둘째 줄' in t, t[:200])
        L = await pg.evaluate("[...document.querySelectorAll('a.notebtn')].map(a=>[a.textContent,a.href,a.target,a.rel])")
        check('A02 고래 노트 버튼 2개(새 탭), javascript 링크는 버림', L == [['고래 노트_001 달모어', 'https://claude.ai/artifact/AAA', '_blank', 'noopener'], ['고래 노트_002 탐나불린', 'https://claude.ai/artifact/BBB', '_blank', 'noopener']], L)
        check('A03 수량 설명(초기·예상 + 예시)', '초기 발주수량 = 조사가 끝나면 바로 발주 진행되는 수량이에요.' in t and '예) 달모어 12년 / 6 → 바로 6병 입고' in t and '예상 발주수량 = 행사 기간 중' in t, '')
        check('A04 칸 이름이 초기 발주수량·예상 발주수량', t.count('초기 발주수량') >= 3 and t.count('예상 발주수량') >= 3 and '바로 주문' not in t.replace('바로 주문하기', ''), '')
        s = await pg.evaluate("[...document.querySelectorAll('.info s')].map(x=>x.textContent)")
        check('A05 정상가 줄긋기 + 할인가', s == ['108,900원', '43,450원'] and '103,000원' in t, s)
        al = await pg.evaluate("""(()=>{const R=[...document.querySelectorAll('.row.grid')];const r=e=>e.getBoundingClientRect();
          const dd=R.map(x=>[...x.querySelectorAll('.kv dd')].map(d=>Math.round(r(d).right))),dt=R.map(x=>[...x.querySelectorAll('.kv dt')].map(d=>Math.round(r(d).left)));
          const ip=R.map(x=>[...x.querySelectorAll('.st input')].map(d=>Math.round(r(d).left))),bt=R.map(x=>[...x.querySelectorAll('.st button')].map(d=>Math.round(r(d).top)));
          const same=a=>a.every(v=>JSON.stringify(v)===JSON.stringify(a[0]));return {dd:same(dd)&&dd[0].every(v=>v===dd[0][0]),dt:same(dt)&&dt[0].every(v=>v===dt[0][0]),ip:same(ip),bt:bt.every(b=>b.every(v=>v===b[0])),n:R.length,kv:R.map(x=>x.querySelectorAll('.kv dt').length)}})()""")
        check('A11 줄·칸 맞춤: 값 오른쪽 끝·이름 왼쪽 끝·수량 칸 위치가 모든 품목에서 같고, − 와 + 높이가 같다', al['dd'] and al['dt'] and al['ip'] and al['bt'] and al['n'] == 2 and al['kv'] == [4, 4], al)
        await pg.evaluate("""(()=>{const ev=(e,t)=>e.dispatchEvent(new Event(t,{bubbles:true}));const st=document.querySelector('#st');st.value=st.options[1].value;ev(st,'change');
          const nm=document.querySelector('#nm');nm.value='[검수] 점주';ev(nm,'input');
          for(const [s,v] of [['#qi1',6],['#ei1',6],['#ei2',12]]){const e=document.querySelector(s);e.value=String(v);ev(e,'input')}})()""")
        await pg.wait_for_timeout(300)
        bar = await pg.evaluate("document.querySelector('#bar').innerText")
        # 초기 6×103,000=618,000 / 예상 6×103,000+12×43,400=1,138,800 / 광선비 (6+6)×5,000+12×2,000=84,000
        check('A06 하단 합계 3종: 초기 618,000 · 예상 1,138,800 · 광고선전비 84,000', all(x in bar.replace('\t',' ').replace('\n',' ') for x in ['초기 발주수량 6병 618,000원','예상 발주수량 18병 1,138,800원','받으실 광고선전비 84,000원']), bar)
        await pg.evaluate("document.querySelector('.bar .btn').click()"); await pg.wait_for_timeout(1500)
        sub = [x for x in log if x[0] == 'event_submit_v2']
        check('A07 보낸 요청: 초기·예상 수량 그대로', sub and sub[-1][1]['p_lines'] == {'i1': 6} and sub[-1][1]['p_est'] == {'i1': 6, 'i2': 12} and sub[-1][1]['p_name'] == '[검수] 점주', sub[-1:])
        d = await pg.evaluate('document.body.innerText')
        check('A08 보낸 뒤 요약: 초기·예상 금액과 광고선전비', '초기 발주수량 6병 · 618,000원' in d and '예상 발주수량 18병 · 1,138,800원' in d and '받으실 광고선전비 84,000원' in d and '광고선전비 84,000원' in d, d[:300])
        check('A09 화면 오류 없음', not errs, errs); await c.close()
        c, pg, log, errs = await page(b, 'collect.html?e=gw-test', EV_LOCK)
        t = await pg.evaluate('document.body.innerText'); vis = await pg.evaluate("getComputedStyle(document.querySelector('#bar')).display")
        check('A10 마감 지나면 잠김 안내, 보내기 막대 숨김', '마감일이 지나 접수가 끝났어요' in t and vis == 'none', [t[:120], vis]); await c.close()
        # ── B ──
        c, pg, log, errs = await page(b, 'collect.html?e=gw-test', EV_OLD)
        t = await pg.evaluate('document.body.innerText'); bar = await pg.evaluate("document.querySelector('#bar').innerText")
        check('B01 예전 행사는 예전 그대로(바로 주문·추가 예정, 안내문·노트 버튼·정상가 없음, 하단 한 줄)', '바로 주문' in t and '추가 예정' in t and '초기 발주수량' not in t and not await pg.evaluate("document.querySelectorAll('a.notebtn,.info s').length") and '받으실 광고선전비' not in bar, bar)
        check('B02 화면 오류 없음', not errs, errs); await c.close()
        # ── C ──
        xjs = open('/tmp/xlsx.full.min.js', encoding='utf-8').read()
        c, pg, log, errs = await page(b, 'collect.html?e=gw-test#hq=tok123', EV, xjs)
        t = await pg.evaluate('document.body.innerText')
        # 총 발주금액 618,000 + 1,138,800 = 1,756,800 / 광고선전비 84,000
        check('C01 본사 현황: 총 발주금액(초기+예상) 1,756,800 · 광고선전비 84,000', '총 발주금액(초기+예상) 1,756,800원' in t and '광고선전비 합계 84,000원' in t, t[:300])
        async with pg.expect_download() as dl:
            await pg.evaluate("document.querySelector('#xlsx').click()")
        f = await (await dl.value).path()
        rows = await pg.evaluate("""async (b64)=>{const wb=XLSX.read(b64,{type:'base64'});return {names:wb.SheetNames,s:XLSX.utils.sheet_to_json(wb.Sheets['매장별'],{header:1}),t:XLSX.utils.sheet_to_json(wb.Sheets['품목별 합계'],{header:1})}}""", __import__('base64').b64encode(open(f, 'rb').read()).decode())
        hd, r1 = rows['s'][0], rows['s'][1]
        ok = rows['names'] == ['매장별', '품목별 합계'] and len(rows['s']) == 4 and r1[0] == '[검수] 1호점' and r1[1] == '보냄' and r1[2] == '김' and r1[6] == '담기만' \
             and r1[hd.index('[검수] 달모어 12년 초기 발주수량')] == 6 and r1[hd.index('[검수] 탐나불린 셰리 예상 발주수량')] == 12 \
             and r1[hd.index('총 발주금액(초기+예상)')] == 1756800 and r1[hd.index('광고선전비')] == 84000 and r1[hd.index('점주 의견')] == '[검수] 의견' \
             and rows['s'][2][1] == '안 보냄' and rows['t'][-1][7] == 1756800 and rows['t'][-1][8] == 84000
        check('C02 매장별 엑셀: 매장 × 품목(초기·예상), 금액·광고선전비·의견·고래몰 상태, 안 보낸 매장 포함, 품목별 합계 시트', ok, {'hd': hd[:10], 'r1': r1[:8], 'sum': rows['t'][-1]})
        mx = await pg.evaluate("document.querySelector('#mx').innerText")
        check('C04 화면의 매장 × 품목 표: 보낸 매장 줄(초기 / 예상), 안 보낸 매장은 안 보냄', '6 / 6' in mx and '0 / 12' in mx and '[검수] 의견' in mx and mx.count('안 보냄') == 2, mx[:300])
        check('C05 품목별 표에 초기·예상 금액과 광고선전비, 합계', '1,138,800원' in t and '84,000원' in t and '예상 금액' in t, '')
        n0 = len([x for x in log if x[0] == 'event_hq_v2']); await pg.evaluate("document.activeElement&&document.activeElement.blur()"); await pg.wait_for_timeout(31500)
        n1 = len([x for x in log if x[0] == 'event_hq_v2'])
        check('C06 본사 현황은 30초마다 저절로 새로 불러온다', n1 > n0, [n0, n1])
        await pg.fill('.xq[data-x="본사"][data-i="i1"]', '3'); await pg.evaluate("document.activeElement.blur()"); n2 = len([x for x in log if x[0] == 'event_hq_v2']); await pg.wait_for_timeout(31500)
        v = await pg.evaluate("document.querySelector('.xq[data-x=\"본사\"][data-i=\"i1\"]').value")
        check('C07 추가 발주 칸을 고치는 중이면 새로 불러오지 않아 적은 값이 지워지지 않는다', len([x for x in log if x[0] == 'event_hq_v2']) == n2 and v == '3', v)
        check('C03 화면 오류 없음', not errs, errs); await c.close()
        await b.close()
    print(f'TOTAL {sum(R)} / {len(R)}')
asyncio.run(main())
