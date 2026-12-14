"""2026-12-14 알림 창 닫기 — '알림 설정 누르고 다시 닫기 기능은 어디 있어?' 지적.
N1 알림 창 오른쪽 위에 닫기(✕) 단추가 보이고 누르는 크기 44px 이상
N2 ✕ 를 누르면 창이 닫힌다 / N3 Esc 로도 닫힌다 / N4 바깥 누르기·종 다시 누르기 기존 동작 유지
N5 '알림 설정' 누르면 설정 화면으로 가고 창은 닫힌다, 뒤로 가면 원래 화면
N6 휴대폰 360·412 에서 머리줄 넘침 없음, 화면 오류 없음
"""
import asyncio, os, sys, json
sys.argv = [sys.argv[0], sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8790/']
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 't_mobile1213.py'), encoding='utf-8').read().split('# 누르는 곳 크기')[0]
exec(compile(src, os.path.join(HERE, 't_mobile1213.py'), 'exec'))
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for W in (360, 412):
            c, pg, errs, st = await mpage(b, '#/home', W=W, H=800)
            await pg.goto(ROOT + 'gorae-ware.html#/tasks'); await pg.wait_for_timeout(2500)
            hid = "document.getElementById('notiPanel').hidden"
            await pg.tap('#bell'); await pg.wait_for_timeout(400)
            r = await pg.evaluate("""()=>{const x=document.getElementById('npX');if(!x)return null;const b=x.getBoundingClientRect(),h=document.querySelector('.np-head');return {w:b.width,h:b.height,vis:b.width>0&&b.right<=innerWidth,ov:h.scrollWidth>h.clientWidth+1}}""")
            check(f'N1 {W} ✕ 단추 보임·44px 이상', r and r['vis'] and r['w'] >= 44 and r['h'] >= 44, r)
            check(f'N6 {W} 머리줄 넘침 없음', r and not r['ov'], r)
            await pg.tap('#npX'); await pg.wait_for_timeout(300)
            check(f'N2 {W} ✕ 누르면 닫힘', await pg.evaluate(hid), '')
            await pg.tap('#bell'); await pg.wait_for_timeout(300); await pg.keyboard.press('Escape'); await pg.wait_for_timeout(300)
            check(f'N3 {W} Esc 로 닫힘', await pg.evaluate(hid), '')
            await pg.tap('#bell'); await pg.wait_for_timeout(300); await pg.tap('#bell'); await pg.wait_for_timeout(300)
            a = await pg.evaluate(hid)
            await pg.tap('#bell'); await pg.wait_for_timeout(300); await pg.mouse.click(20, 700); await pg.wait_for_timeout(300)
            check(f'N4 {W} 종 다시 누르기·바깥 누르기로도 닫힘', a and await pg.evaluate(hid), '')
            await pg.tap('#bell'); await pg.wait_for_timeout(300)
            if W == 412: await pg.screenshot(path='/tmp/np_open.png')
            await pg.click('.np-head a[href="#/notify"]'); await pg.wait_for_timeout(900)
            ok5 = (await pg.evaluate('location.hash')) == '#/notify' and await pg.evaluate(hid)
            await pg.go_back(); await pg.wait_for_timeout(900)
            check(f'N5 {W} 알림 설정으로 가고 창 닫힘, 뒤로 가면 원래 화면', ok5 and (await pg.evaluate('location.hash')) == '#/tasks', await pg.evaluate('location.hash'))
            check(f'N6 {W} 화면 오류 없음', not errs, errs)
            await c.close()
        await b.close()
    print(f'\n결과 {sum(R)}/{len(R)}')
asyncio.run(main())
