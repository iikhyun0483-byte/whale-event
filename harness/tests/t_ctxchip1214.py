"""2026-12-14 '발주 화면에서 묻는 중' 칩 — 평소에 늘 떠서 입력창을 키우고 화면을 가린다는 지적.
C1 업무 화면에서 입력창을 안 누르면 칩이 안 보이고 입력창 높이가 칩 없는 높이
C2 입력창을 누르면 칩이 보인다(어느 화면에서 묻는지 확인 가능)
C3 글을 쓴 채 입력창 밖을 눌러도 칩이 남는다(화면 정보가 붙어 나간다는 표시)
C4 칩의 ✕ 를 누르면 화면 정보가 빠지고(UI.noctx) 칩이 사라진다 — 입력창 포커스 유지
C5 보내면 질문에 화면 정보가 붙는다(✕ 안 눌렀을 때) — 기존 기능 유지
C6 홈 화면엔 칩 없음, 화면 오류 없음
"""
import asyncio, os, sys, json
sys.argv = [sys.argv[0], sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8790/']
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 't_mobile1213.py'), encoding='utf-8').read().split('# 누르는 곳 크기')[0]
exec(compile(src, os.path.join(HERE, 't_mobile1213.py'), 'exec'))
VIS = "(()=>{const e=document.getElementById('ctx');return !!e&&!e.hidden&&getComputedStyle(e).display!=='none'&&e.getBoundingClientRect().height>0})()"
FH = "document.querySelector('#composer form').getBoundingClientRect().height"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for W in (360, 412):
            c, pg, errs, st = await mpage(b, '#/c/order', W=W, H=800)
            await pg.wait_for_timeout(600)
            v = await pg.evaluate(VIS); h0 = await pg.evaluate(FH)
            check(f'C1 {W} 평소엔 칩 안 보임', not v, {'h': h0})
            await pg.tap('#q'); await pg.wait_for_timeout(300)
            v2 = await pg.evaluate(VIS); txt = await pg.evaluate("document.getElementById('ctx').innerText")
            check(f'C2 {W} 입력창 누르면 칩 보임', v2 and '발주' in txt, txt)
            await pg.fill('#q', '오늘 발주 몇 건이야'); await pg.evaluate("document.activeElement.blur()"); await pg.wait_for_timeout(300)
            check(f'C3 {W} 글 쓴 채 밖을 눌러도 칩 남음', await pg.evaluate(VIS), '')
            await pg.tap('#q'); await pg.wait_for_timeout(200)
            await pg.tap('#ctx button'); await pg.wait_for_timeout(300)
            r = await pg.evaluate("({noctx:UI.noctx, vis:" + VIS + ", foc:document.activeElement&&document.activeElement.id})")
            check(f'C4 {W} ✕ 누르면 화면 정보 빠지고 칩 사라짐·입력창 포커스 유지', r['noctx'] and not r['vis'] and r['foc'] == 'q', r)
            await nav(pg, '#/c/order', 500); await pg.evaluate("UI.noctx=false;ctxSync()")
            check(f'C5 {W} 보낼 때 붙는 화면 정보(ctxNow)는 그대로', (await pg.evaluate("ctxNow()")) == '발주', await pg.evaluate("ctxNow()"))
            await nav(pg, '#/home', 500); await pg.tap('#q'); await pg.wait_for_timeout(200)
            check(f'C6 {W} 홈 화면엔 칩 없음·오류 없음', not await pg.evaluate(VIS) and not errs, errs)
            if W == 412:
                await nav(pg, '#/c/order', 600); await pg.evaluate("document.activeElement&&document.activeElement.blur()"); await pg.wait_for_timeout(300)
                await pg.screenshot(path='/tmp/ctx_idle.png')
            await c.close()
        await b.close()
    print(f'\n결과 {sum(R)}/{len(R)}')
asyncio.run(main())
