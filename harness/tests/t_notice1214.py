"""2026-12-14 고정 공지 띄우기: 들어오면 고정 공지를 창으로 한 번 띄우고, 확인 누르면 이 기기에서는 다시 안 띄움. 고정 아닌 공지·숨긴 공지는 안 띄움.
사용: python3 harness/tests/t_notice1214.py http://127.0.0.1:8790/
"""
import asyncio, json, os, sys
SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 't_hold1212.py'), encoding='utf-8').read()
exec(SRC.split('\nasync def main')[0])
from playwright.async_api import async_playwright
NOTES = [{'id': 901, 'title': '[검수] 고정 공지', 'body': '[검수] 첫 줄\n둘째 줄', 'author': '[검수] 점검', 'kind': '공지', 'pinned': True, 'status': '게시', 'created_at': '2026-12-14T11:00:00Z'},
         {'id': 902, 'title': '[검수] 보통 공지', 'body': '', 'author': '[검수] 점검', 'kind': '공지', 'pinned': False, 'status': '게시', 'created_at': '2026-12-14T10:00:00Z'}]
async def page(b, notes, c=None):
    scn = {'slug': 'gw-qa-n', 'orders': []}
    if c is None:
        c = await ctx(b, 390, scn); base = mock(scn)
        async def h(route):
            if '/rest/v1/gw_notices' in route.request.url: return await route.fulfill(status=200, content_type='application/json', body=json.dumps(c._notes, ensure_ascii=False))
            return await base(route)
        await c.route('**/*supabase.co/**', h)
    c._notes = notes
    pg = await c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    await pg.goto(ROOT + FILE + '#/home'); await pg.wait_for_timeout(4500)
    return c, pg, errs
async def main2():
    async with async_playwright() as p:
        P = os.environ.get('HTTPS_PROXY')
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'] + ([f'--proxy-server={P}', '--proxy-bypass-list=127.0.0.1'] if P else []))
        c, pg, errs = await page(b, NOTES)
        t = await pg.evaluate("(document.querySelector('#dlg .dlg')||{}).innerText||''")
        check('N01 들어오면 고정 공지를 창으로 띄운다(제목·내용 줄바꿈 그대로)', '[검수] 고정 공지' in t and '첫 줄\n둘째 줄' in t and '보통 공지' not in t, t)
        await pg.click('#npok'); await pg.wait_for_timeout(300)
        gone = await pg.evaluate("!document.querySelector('#dlg .dlg')"); seen = await pg.evaluate("JSON.parse(localStorage.getItem('gw_nseen'))")
        check('N02 확인을 누르면 닫히고 이 기기에 본 것으로 남는다', gone and seen == [901], seen)
        await pg.close(); pg = await c.new_page(); await pg.goto(ROOT + FILE + '#/home'); await pg.wait_for_timeout(4500)
        check('N03 다시 들어와도 본 공지는 안 띄운다', await pg.evaluate("!document.querySelector('#dlg .dlg')"), '')
        await c.close()
        c, pg, errs2 = await page(b, [dict(NOTES[0], pinned=False), NOTES[1]])
        check('N04 고정 아닌 공지는 띄우지 않는다', await pg.evaluate("!document.querySelector('#dlg .dlg')"), '')
        check('N05 화면 오류 없음', not errs and not errs2, errs + errs2)
        await c.close(); await b.close()
    print(f'TOTAL {sum(R)} / {len(R)}'); sys.exit(0 if all(R) else 1)
asyncio.run(main2())
