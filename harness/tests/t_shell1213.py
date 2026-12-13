"""2026-12-13 새 화면 틀(왼쪽 메뉴·오른쪽 패널·입력창) 회귀 시험 (가짜 서버 응답, 운영 서버에 요청하지 않음)
S01 접힌 왼쪽 메뉴를 다시 펼 수 있다 / S02 접힌 '새 대화' 아이콘이 보인다 / S03 좁은 화면에서 오른쪽 패널을 열고 닫는다
S04 입력창 뒤로 본문이 비치지 않는다 / S05 일정표 메뉴가 그날 일정 화면으로 간다 / S06 대화가 다른 화면에 다녀와도 남는다
S07 화면 오류·가로 넘침 없음 / S08 외부 명령 수신(agent-cmd)이 꺼져 있다
사용: python3 harness/tests/t_shell1213.py http://127.0.0.1:8790/
"""
import asyncio, json, sys
from playwright.async_api import async_playwright
ROOT = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8790/'
import os as _os
FILE = _os.environ.get('GW_FILE', 'gorae-ware-next.html')  # 예전 화면은 GW_FILE=gorae-ware-classic.html
ME = '[검수] 점검'
R = []
def mock():
    async def h(route):
        u = route.request.url
        def j(x): return route.fulfill(status=200, content_type='application/json', body=json.dumps(x, ensure_ascii=False))
        if '/rest/v1/rpc/' in u:
            fn = u.split('/rest/v1/rpc/')[1].split('?')[0]
            if fn == 'gw_whoami': return await j({'member': ME})
            if fn == 'gw_blocks_list': return await j({'rows': []})
            if fn == 'gw_partner_inbox': return await j({'partners': []})
            return await j([])
        if '/rest/v1/gw_members' in u: return await j([{'name': ME, 'role': '이사', 'sort': 1}])
        if '/rest/v1/gw_tasks' in u: return await j([{'id': 1, 'title': '[검수] 발주서 보내기', 'owner': ME, 'due': '2026-12-13', 'status': '할 일', 'memo': '', 'stage': '발주', 'requester': '', 'created_by': ME, 'updated_at': '2026-12-13T00:00:00Z'}])
        if '/rest/v1/' in u: return await j([])
        if '/functions/v1/' in u: return await j({'answer': '[검수] 열려 있는 할 일은 1개예요.'})
        if '/auth/v1/' in u: return await j({})
        return await route.abort()
    return h
SESS = "sessionStorage.setItem('gw_sess',JSON.stringify({access_token:'t',refresh_token:'r',expires_at:Date.now()+36e5,email:'qa@goraeware.kr'}))"
async def page(b, W, H, extra=''):
    c = await b.new_context(viewport={'width': W, 'height': H})
    await c.add_init_script(SESS + ";localStorage.setItem('gw_me',JSON.stringify('%s'));" % ME + extra)
    await c.route('**/*supabase.co/**', mock())
    await c.route('**/cdn.jsdelivr.net/**', lambda r: r.abort())
    await c.route('**/api.met.no/**', lambda r: r.abort())
    pg = await c.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.goto(ROOT + FILE + '#/home')
    await pg.wait_for_selector('#app:not([hidden])', timeout=30000); await pg.wait_for_timeout(700)
    return c, pg, errs
def check(name, ok, info=''):
    R.append(ok); print(('PASS' if ok else 'FAIL'), name, json.dumps(info, ensure_ascii=False)[:300], flush=True)
INVIEW = "(()=>{const r=document.querySelector('#right').getBoundingClientRect();return r.width>0&&r.x<innerWidth-40&&r.y<innerHeight-40})()"
async def main():
    async with async_playwright() as p:
        import os
        P = os.environ.get('HTTPS_PROXY')
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'] + ([f'--proxy-server={P}', '--proxy-bypass-list=127.0.0.1'] if P else []))
        # S01·S02 접힌 왼쪽 메뉴 (PC)
        c, pg, errs = await page(b, 1440, 900, "localStorage.setItem('gw_sideoff','true');")
        off = await pg.evaluate("document.body.classList.contains('side-off')")
        fold = await pg.query_selector('.side .fold'); vis = bool(fold) and await fold.is_visible()
        if vis: await fold.click(); await pg.wait_for_timeout(300)
        opened = not await pg.evaluate("document.body.classList.contains('side-off')")
        check('S01 1440 접힌 메뉴에 펴는 단추가 보이고 누르면 펴진다', off and vis and opened, {'접힘': off, '단추보임': vis, '펴짐': opened})
        await pg.click('.side .fold'); await pg.wait_for_timeout(300)
        r = await pg.evaluate("(()=>{const n=document.querySelector('.newbtn'),s=n.querySelector('svg'),c=getComputedStyle(s).stroke,b=s.getBoundingClientRect();return{stroke:c,w:Math.round(n.getBoundingClientRect().width),svgW:Math.round(b.width),names:[...document.querySelectorAll('#side .nav .n')].filter(e=>e.getBoundingClientRect().width>0).length,titles:[...document.querySelectorAll('#side .nav')].every(a=>a.title)}})()")
        check('S02 1440 접힌 새 대화 아이콘이 보이고 메뉴마다 이름표(title)가 있다', 'rgba(0, 0, 0, 0)' not in r['stroke'] and r['svgW'] >= 14 and r['w'] <= 48 and r['names'] == 0 and r['titles'], r)
        check('S07 1440 화면 오류 없음', not errs, errs[:2]); await c.close()
        # S03 좁은 화면에서 오른쪽 패널
        for W, H in ((1000, 800), (390, 844)):
            c, pg, errs = await page(b, W, H)
            before = await pg.evaluate(INVIEW)
            op = await pg.query_selector('.top [data-act=panel]'); ov = bool(op) and await op.is_visible()
            if ov: await op.click(); await pg.wait_for_timeout(450)
            mid = await pg.evaluate(INVIEW)
            cl = await pg.query_selector('#right [data-act=rhide]') or await pg.query_selector('#right [data-act=panel]')  # 12.13 4차: 좁은 화면의 닫기 단추를 '닫기 ×' 하나로 합침
            if cl and await cl.is_visible(): await cl.click(); await pg.wait_for_timeout(450)
            after = await pg.evaluate(INVIEW)
            check(f'S03 {W} 오른쪽 패널을 열고 닫는다', (not before) and ov and mid and (not after), {'처음': before, '단추': ov, '연뒤': mid, '닫은뒤': after})
            sw = await pg.evaluate("[document.documentElement.scrollWidth,innerWidth]")
            check(f'S07 {W} 오류·가로 넘침 없음', not errs and sw[0] <= sw[1], {'errs': errs[:2], 'sw': sw}); await c.close()
        # S04·S05·S06 (PC)
        c, pg, errs = await page(b, 1440, 900)
        await pg.evaluate("location.hash='#/c/order'"); await pg.wait_for_timeout(500)
        r = await pg.evaluate("(()=>{const c=document.querySelector('#composer'),s=getComputedStyle(c),f=document.querySelector('#ask').getBoundingClientRect();const el=document.elementFromPoint(f.x+f.width/2,f.y+f.height+10);return{bg:s.backgroundImage.slice(0,40),under:!!(el&&el.closest('#composer'))}})()")
        check('S04 1440 입력창 아래쪽이 바탕색으로 덮여 본문이 비치지 않는다', 'gradient' in r['bg'] and r['under'], r)
        link = await pg.query_selector("#side a.nav[title^='일정표']"); await link.click(); await pg.wait_for_timeout(500)
        r = await pg.evaluate("({hash:location.hash,h:(document.querySelector('#view h2')||{}).innerText||''})")
        check('S05 1440 일정표 메뉴가 일정 화면으로 간다(새 화면은 월 달력, 예전 화면은 그날)', (r['hash'].startswith('#/day/') or r['hash'] == '#/cal') and '년' in r['h'] and '월' in r['h'], r)
        await pg.evaluate("location.hash='#/home'"); await pg.wait_for_timeout(400)
        await pg.fill('#q', '[검수] 열려 있는 할 일 알려줘'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(1200)
        n1 = await pg.evaluate("document.querySelectorAll('.msg').length")
        await pg.evaluate("location.hash='#/board'"); await pg.wait_for_timeout(400)
        await pg.click('.brand-link'); await pg.wait_for_timeout(500)
        n2 = await pg.evaluate("document.querySelectorAll('.msg').length")
        check('S06 1440 대화가 다른 화면에 다녀와도 남는다(로고로 돌아와도)', n1 == 2 and n2 == 2, {'보낸뒤': n1, '다녀온뒤': n2})
        check('S07 1440 대화 중 오류 없음', not errs, errs[:2]); await c.close()
        # S08 외부 명령 수신이 꺼져 있는지(코드 확인)
        c, pg, errs = await page(b, 1440, 900)
        r = await pg.evaluate("({fn:String(agentListen).slice(0,40),called:/weather\\(\\);\\s*agentListen\\(\\)/.test(document.documentElement.innerHTML)})")
        check('S08 외부 명령 수신(agent-cmd)이 꺼져 있다', ('return;' in r['fn'] or 'return}' in r['fn'].replace(' ', '')) and not r['called'], r); await c.close()
        await b.close()
    print(f'TOTAL {sum(R)} / {len(R)}')
asyncio.run(main())
