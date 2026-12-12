"""2026-12-12 HOLD 수정 시험 (가짜 서버 응답, 운영 서버에 요청하지 않음)
T01~T08 주문 모으기 본사 집계 / T09~T10 한글 글자 파일 열기 / T11~T12 할 일 초안
사용: python3 harness/tests/t_hold1212.py http://127.0.0.1:8790/
"""
import asyncio, json, sys, time
from playwright.async_api import async_playwright

ROOT = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8790/'
import os as _os
FILE = _os.environ.get('GW_FILE', 'gorae-ware-next.html')  # 예전 화면은 GW_FILE=gorae-ware-classic.html
LIST = ['고래맥주창고 [검수]등록A', '고래맥주창고 [검수]등록B', '고래맥주창고 [검수]등록C']
ITEM = {'id': 'i1', 'name': '[검수] 상품', 'ml': 500, 'pack': 1, 'price': 1000, 'ad': 0}
TXT_UTF8 = '[검수] 한글 원문이 보여야 해요'.encode('utf-8')
TXT_EUCKR = '[검수] 옛 메모장 한글'.encode('euc-kr')
R = []

def order(store, qty, at='2026-12-12T13:00:00Z', name='[검수] 점주'):
    return {'store': store, 'name': name, 'tail': None, 'lines': {'i1': qty}, 'qty': qty, 'amt': qty * 1000, 'at': at, 'sends': 1, 'first_at': at}

def camp(slug, open_=True):
    return {'slug': slug, 'title': f'[검수] {slug}', 'period': '', 'deadline': '2026-12-20', 'open': open_, 'created': '2026-12-12T12:00:00Z',
            'token': 'tok', 'stores': len(LIST), 'items': 1, 'responded': 0, 'qty': 0, 'amt': 0, 'last': None}

def mock(scn):
    """scn: {'slug':..., 'orders':[...], 'opinions': bool, 'open': bool}"""
    async def handle(route):
        u = route.request.url
        body = {}
        try: body = json.loads(route.request.post_data or '{}')
        except Exception: pass
        def j(x, status=200): return route.fulfill(status=status, content_type='application/json', body=json.dumps(x, ensure_ascii=False))
        if '/rest/v1/rpc/' in u:
            fn = u.split('/rest/v1/rpc/')[1].split('?')[0]
            if fn == 'gw_campaign_list': return await j([dict(camp(scn['slug'], scn.get('open', True)), **scn.get('list', {}))])
            if fn == 'gw_event_order_assign':
                for o in scn['orders']:
                    if o['store'] == body.get('p_from'): o['store'] = body.get('p_to')
                scn.setdefault('assigned', []).append([body.get('p_from'), body.get('p_to')])
                return await j({'ok': True, 'moved': 1})
            if fn == 'event_get': return await j({'title': f"[검수] {scn['slug']}", 'period': '', 'deadline': '2026-12-20', 'open': scn.get('open', True), 'stores': LIST, 'items': [ITEM]})
            if fn == 'event_hq_with_opinions':
                if scn.get('opinions'): return await j({'ok': True, 'orders': [dict(o, opinion='[검수] 의견') for o in scn['orders']]})
                return await j(None)
            if fn == 'event_hq': return await j({'ok': True, 'orders': scn['orders']})
            if fn in ('gw_whoami',): return await j({'member': scn.get('me', '[검수] 점검')})
            return await j([])
        if '/storage/v1/object/sign/' in u and route.request.method == 'POST':
            name = u.split('/object/sign/gw-docs/')[1]
            return await j({'signedURL': '/object/sign/gw-docs/' + name + '?token=t'})
        if '/storage/v1/object/sign/' in u:
            data = TXT_EUCKR if 'euckr' in u else TXT_UTF8
            return await route.fulfill(status=200, headers={'content-type': 'text/plain'}, body=data)
        if '/rest/v1/gw_members' in u: return await j([{'name': scn.get('me', '[검수] 점검'), 'role': '이사', 'active': True, 'sort': 1}, {'name': '[검수] 다른사람', 'role': '사원', 'active': True, 'sort': 2}])
        if '/rest/v1/gw_docs' in u: return await j([{'id': 9001, 'title': '[검수] 한글.txt', 'kind': '자료', 'file_name': '한글.txt', 'file_path': '2026-12-12/qa-utf8.txt', 'mime': 'text/plain', 'source': '고래웨어 올림', 'who': '[검수] 점검', 'created_at': '2026-12-12T12:00:00Z', 'hidden': False, 'size': 40},
                                                      {'id': 9002, 'title': '[검수] 옛한글.txt', 'kind': '자료', 'file_name': '옛한글.txt', 'file_path': '2026-12-12/qa-euckr.txt', 'mime': 'text/plain', 'source': '고래웨어 올림', 'who': '[검수] 점검', 'created_at': '2026-12-12T12:00:00Z', 'hidden': False, 'size': 30}])
        if '/rest/v1/' in u: return await j([])
        if '/functions/v1/' in u: return await j({})
        if '/auth/v1/' in u: return await j({})
        return await route.abort()
    return handle

SESS = "sessionStorage.setItem('gw_sess',JSON.stringify({access_token:'t',refresh_token:'r',expires_at:Date.now()+36e5,email:'qa@goraeware.kr'}))"

async def ctx(b, W, scn):
    c = await b.new_context(viewport={'width': W, 'height': 900 if W > 500 else 844})
    await c.add_init_script(SESS)
    await c.add_init_script("localStorage.setItem('gw_me','\"[검수] 점검\"');localStorage.setItem('me','\"[검수] 점검\"')")
    if scn.get('opinions'): await c.add_init_script("localStorage.setItem('gw_ctab','\"sum\"')")
    await c.route('**/*supabase.co/**', mock(scn))
    await c.route('**/cdn.jsdelivr.net/**', lambda r: r.abort())
    return c

async def detail(b, W, scn):
    c = await ctx(b, W, scn); pg = await c.new_page()
    await pg.goto(ROOT + 'gorae-ware.html#/collect/' + scn['slug'])
    await pg.wait_for_selector('.facts', timeout=30000); await pg.wait_for_timeout(500)
    r = await pg.evaluate("""()=>{const f={};document.querySelectorAll('.facts .fact').forEach(x=>f[x.querySelector('span').innerText.trim()]=x.querySelector('b').innerText.trim());
      const off=document.getElementById('offlist');const rows=[...document.querySelectorAll('h2.h')].find(h=>h.innerText.startsWith('매장별 응답'));
      const sum=[...document.querySelectorAll('h2.h')].find(h=>h.innerText.startsWith('상품별 합계'));const st=sum?sum.nextElementSibling.querySelector('tbody td:last-child'):null;
      return{facts:f,off:off?off.innerText.replace(/\\s+/g,' '):'',rowsH:rows?rows.innerText:'',itemSum:st?st.innerText.trim():'',sw:document.documentElement.scrollWidth}}""")
    await pg.screenshot(path=f"/tmp/gw-harness/hold_{scn['id']}_{W}.png", full_page=True)
    await c.close(); return r

def check(name, ok, info):
    R.append(ok); print(('PASS' if ok else 'FAIL'), name, json.dumps(info, ensure_ascii=False)[:400], flush=True)

async def main():
    import os
    P = os.environ.get('HTTPS_PROXY')
    async with async_playwright() as p:
        a = ['--no-sandbox'] + ([f'--proxy-server={P}', '--proxy-bypass-list=127.0.0.1'] if P else [])
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=a)
        for W in (390, 1440):
            # T01 등록 매장 1병
            r = await detail(b, W, {'id': 'T01', 'slug': 'gw-qa-1', 'orders': [order(LIST[0], 1)]})
            check(f'T01 {W} 등록 매장 1병', r['facts'].get('응답 매장') == '1 / 3' and r['facts'].get('총 수량') == '1개' and '확인 필요' not in r['facts'] and r['itemSum'] == '1' and not r['off'] and r['sw'] <= W, r)
            # T02 목록 밖 1병
            r = await detail(b, W, {'id': 'T02', 'slug': 'gw-qa-2', 'orders': [order('[검수] 목록외매장', 1)]})
            check(f'T02 {W} 목록 밖 1병', r['facts'].get('응답 매장') == '0 / 3' and r['facts'].get('확정 수량') == '0개' and r['facts'].get('확인 필요') == '1개' and '목록에 없는 매장 1곳' in r['off'] and '[검수] 목록외매장' in r['off'] and r['sw'] <= W, r)
            # T03 등록 1 + 목록 밖 1
            r = await detail(b, W, {'id': 'T03', 'slug': 'gw-qa-3', 'orders': [order(LIST[1], 1), order('[검수] 목록외매장', 1)]})
            check(f'T03 {W} 등록1+목록밖1', r['facts'].get('응답 매장') == '1 / 3' and r['facts'].get('확정 수량') == '1개' and r['facts'].get('확인 필요') == '1개' and '목록에 없는 매장 1곳' in r['off'] and r['itemSum'] == '1', r)
            # T04 같은 매장 다시 제출: 서버(event_hq)가 매장별 마지막 1건만 준다 → 3만 집계
            r = await detail(b, W, {'id': 'T04', 'slug': 'gw-qa-4', 'orders': [dict(order(LIST[2], 3), sends=2)]})
            check(f'T04 {W} 다시 제출은 마지막 값', r['facts'].get('응답 매장') == '1 / 3' and r['facts'].get('총 수량') == '3개', r)
            # T06 기존 행사(의견 함수 응답) 회귀
            r = await detail(b, W, {'id': 'T06', 'slug': 'dec-2026', 'opinions': True, 'orders': [order(LIST[0], 2)]})
            check(f'T06 {W} 기존 행사 그대로', r['facts'].get('총 수량') == '2개' and r['facts'].get('응답 매장') == '1 / 3', r)
        # T05 마감 상태: 본사 수량 변동 없음(서버 응답 기준) + 마감 표시
        r = await detail(b, 1440, {'id': 'T05', 'slug': 'gw-qa-5', 'open': False, 'orders': [order(LIST[0], 1)]})
        check('T05 마감 행사 표시', r['facts'].get('상태') == '마감' and r['facts'].get('총 수량') == '1개', r)
        # T07 가맹점 표 응답 현황(respLoad): gw- 행사 응답이 잡히는지
        c = await ctx(b, 1440, {'slug': 'gw-qa-7', 'orders': [order(LIST[0], 1)]}); pg = await c.new_page()
        await pg.goto(ROOT + 'gorae-ware.html#/collect'); await pg.wait_for_timeout(4000)
        n = await pg.evaluate("(async()=>{RESP=null;const R=await respLoad();return Object.keys(R).length?R[nkey('고래맥주창고 [검수]등록A')]||[]:[]})()")
        check('T07 응답 현황에 gw- 행사', n == ['gw-qa-7'], n); await c.close()
        # T08 엑셀: 목록 밖 열과 합계 (XLSX 대역으로 받은 표 검사)
        c = await ctx(b, 1440, {'slug': 'gw-qa-8', 'orders': [order(LIST[0], 1), order('[검수] 목록외매장', 2)]}); pg = await c.new_page()
        await pg.goto(ROOT + 'gorae-ware.html#/collect/gw-qa-8'); await pg.wait_for_selector('#xl', timeout=30000)
        x = await pg.evaluate("""()=>{let got=null;window.XLSX={utils:{book_new:()=>({s:[]}),aoa_to_sheet:a=>a,book_append_sheet:(wb,a,n)=>wb.s.push([n,a])},writeFile:wb=>{got=wb.s}};document.getElementById('xl').click();
          const m=got[0][1];const h=m[0];const col=h.indexOf('목록 밖');const tcol=h.indexOf('합계');const rows=m.slice(1).filter(r=>r.length>2);
          return{header:h,off:rows.filter(r=>r[col]==='목록 밖').map(r=>r[0]),sum:rows.reduce((a,r)=>a+(+r[tcol]||0),0),items:got[1][1][1]}}""")
        check('T08 엑셀 확정·확인 필요 분리', x['off'] == ['[검수] 목록외매장'] and x['sum'] == 3 and x['items'][-1] == 1, x); await c.close()
        # T13 매장 정하기: 목록 밖 주문을 미응답 매장으로 확정 → 확정 수량에 들어감
        for W in (390, 1440):
            scn = {'slug': 'gw-qa-13', 'orders': [order(LIST[0], 1), order('[검수] 목록외매장', 2)]}
            c = await ctx(b, W, scn); pg = await c.new_page()
            await pg.goto(ROOT + 'gorae-ware.html#/collect/gw-qa-13'); await pg.wait_for_selector('[data-assign]', timeout=30000)
            await pg.click('[data-assign]'); await pg.wait_for_selector('#asTo')
            await pg.click('.modal [data-ok]'); err = await pg.inner_text('#pmErr')
            dis = await pg.evaluate("[...document.querySelectorAll('#asTo option')].filter(o=>o.disabled).map(o=>o.value)")
            await pg.select_option('#asTo', LIST[1]); await pg.click('.modal [data-ok]'); await pg.wait_for_timeout(2500)
            f = await pg.evaluate("(()=>{const f={};document.querySelectorAll('.facts .fact').forEach(x=>f[x.querySelector('span').innerText.trim()]=x.querySelector('b').innerText.trim());return [f,!!document.getElementById('offlist'),document.documentElement.scrollWidth]})()")
            check(f'T13 {W} 매장 정하기 → 확정(응답한 매장은 못 고름)', err == '매장을 골라 주세요.' and dis == [LIST[0]] and scn.get('assigned') == [['[검수] 목록외매장', LIST[1]]] and f[0].get('응답 매장') == '2 / 3' and f[0].get('총 수량') == '3개' and not f[1] and f[2] <= W, [err, scn.get('assigned'), f])
            await c.close()
        # T14 새 화면 목록: 확정과 확인 필요를 따로 표시
        c = await ctx(b, 390, {'slug': 'gw-qa-14', 'orders': [], 'list': {'responded': 1, 'qty': 1, 'off_stores': 1, 'off_qty': 2}}); pg = await c.new_page()
        await pg.goto(ROOT + FILE + '#/c/event'); await pg.wait_for_timeout(4000)
        t = await pg.evaluate("(()=>{const e=[...document.querySelectorAll('.card2 .sub')].find(x=>x.innerText.includes('응답'));return e?e.innerText:''})()")
        check('T14 새 화면 확정·확인 필요 표시', '응답 1 / 3곳' in t and '확정 1병' in t and '확인 필요 1곳 2병' in t, t); await c.close()
        # T09·T10 글자 파일 열기 (새 화면 자료보관함)
        for tid, path, want in (('T09', '2026-12-12/qa-utf8.txt', '[검수] 한글 원문이 보여야 해요'), ('T10', '2026-12-12/qa-euckr.txt', '[검수] 옛 메모장 한글')):
            c = await ctx(b, 1440, {'slug': 'gw-qa-9', 'orders': []}); pg = await c.new_page()
            await pg.goto(ROOT + FILE + '#/files'); await pg.wait_for_timeout(3500)
            await pg.evaluate(f"""()=>{{const b=document.createElement('button');b.dataset.act='opendoc';b.dataset.path='{path}';b.id='qaopen';document.body.appendChild(b)}}""")
            async with c.expect_page() as pi:
                await pg.evaluate("ACTS.opendoc(document.getElementById('qaopen'))")
            np = await pi.value; await np.wait_for_load_state(); await np.wait_for_timeout(500)
            t = await np.evaluate("document.body?document.body.innerText:''")
            check(f'{tid} 글자 파일 한글 ({path.split("-")[-1]})', t.strip() == want, t[:60]); await c.close()
        # T11 할 일 초안 → 새로고침 → 되살아남, 넣은 뒤엔 비어 있음
        for W in (390, 1440):
            c = await ctx(b, W, {'slug': 'gw-qa-11', 'orders': []}); pg = await c.new_page()
            await pg.goto(ROOT + FILE + '#/c/order'); await pg.wait_for_selector('#tT', timeout=30000)
            await pg.fill('#tT', '[검수] 저장 안 한 초안'); await pg.wait_for_timeout(200)
            await pg.reload(); await pg.wait_for_selector('#tT', timeout=30000); await pg.wait_for_timeout(800)
            v1 = await pg.input_value('#tT')
            await pg.evaluate("document.querySelector('form[data-form=task]').dispatchEvent(new Event('submit',{bubbles:true,cancelable:true}))"); await pg.wait_for_timeout(300)
            await pg.reload(); await pg.wait_for_selector('#tT', timeout=30000); await pg.wait_for_timeout(800)
            v2 = await pg.input_value('#tT')
            check(f'T11 {W} 초안 되살림·보낸 뒤 비움', v1 == '[검수] 저장 안 한 초안' and v2 == '', [v1, v2])
            # T12 다른 사람: 같은 창에서 이름만 바뀌면 앞 사람 초안 안 보임
            await pg.fill('#tT', '[검수] 앞 사람 초안'); await pg.wait_for_timeout(200)
            await pg.evaluate("ME='[검수] 다른사람';draw()"); await pg.wait_for_timeout(300)
            v3 = await pg.input_value('#tT')
            await pg.reload(); await pg.wait_for_selector('#tT', timeout=30000); await pg.wait_for_timeout(800)
            await pg.evaluate("ME='[검수] 다른사람';draw()"); await pg.wait_for_timeout(300)
            v4 = await pg.input_value('#tT')
            check(f'T12 {W} 다른 사람에게 초안 안 보임', v4 == '', [v3, v4]); await c.close()
        await b.close()
    print('TOTAL', sum(R), '/', len(R))

asyncio.run(main())
