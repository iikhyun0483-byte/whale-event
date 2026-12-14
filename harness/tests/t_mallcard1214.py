"""2026-12-14 고래웨어(새 화면) 주문 모으기 카드: 고래몰 주문 완료·담기만 숫자, 본사 현황 링크(본사 열쇠), 새 주문 모으기 → 고래몰 담기 켜기·자동 연결
가짜 서버만 씀. 사용: python3 harness/tests/t_mallcard1214.py http://127.0.0.1:8790/
"""
import asyncio, json, os, sys
SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 't_hold1212.py'), encoding='utf-8').read()
exec(SRC.split('\nasync def main')[0])  # ctx·mock·check·camp 재사용
from playwright.async_api import async_playwright
async def main2():
    async with async_playwright() as p:
        P = os.environ.get('HTTPS_PROXY')
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'] + ([f'--proxy-server={P}', '--proxy-bypass-list=127.0.0.1'] if P else []))
        scn = {'slug': 'gw-qa-m1', 'orders': [], 'list': {'responded': 3, 'qty': 9, 'mall_order': True, 'qty_mode': 'two', 'mall_cart': 3, 'mall_done': 1, 'token': 'hqtok123', 'extra': 2, 'extra_qty': 12, 'partner': 'b'*32}}
        c = await ctx(b, 390, scn); pg = await c.new_page()
        await pg.goto(ROOT + FILE + '#/c/event'); await pg.wait_for_timeout(4000)
        t = await pg.evaluate("(()=>{const e=[...document.querySelectorAll('.card2 .sub')].find(x=>x.innerText.includes('응답'));return e?e.innerText:''})()")
        href = await pg.evaluate("(()=>{const a=[...document.querySelectorAll('.card2 a')].find(x=>x.innerText.trim()==='본사 현황');return a?a.href:''})()")
        check('M01 카드에 고래몰 주문 완료·담기만 숫자', '고래몰 주문 완료 1곳' in t and '담기만 2곳' in t, t)
        check('M04 카드에 가맹점 외(한가람·본사) 따로', '가맹점 외(한가람·본사) 2곳 12병' in t, t)
        check('M02 본사 현황 링크가 본사 열쇠를 달고 주문 모으기 본사 화면으로', href.endswith('collect.html?e=gw-qa-m1#hq=hqtok123'), href)
        hg = await pg.evaluate("(()=>{const a=[...document.querySelectorAll('.card2 button')].find(x=>x.innerText.trim()==='한가람 링크 복사');return a?a.dataset.v:''})()")
        check('M05 카드에 한가람 링크 복사(한가람 열쇠, 본사 열쇠 아님)', hg.endswith('collect.html?e=gw-qa-m1#hg=' + 'b'*32), hg)
        await c.close()
        scn = {'slug': 'gw-qa-m2', 'orders': [], 'list': {'mall_order': False}}
        c = await ctx(b, 390, scn); pg = await c.new_page()
        await pg.goto(ROOT + FILE + '#/c/event'); await pg.wait_for_timeout(4000)
        t = await pg.evaluate("(()=>{const e=[...document.querySelectorAll('.card2 .sub')].find(x=>x.innerText.includes('응답'));return e?e.innerText:''})()")
        check('M03 고래몰 담기를 안 켠 행사는 카드에 고래몰 숫자가 없다', '고래몰' not in t, t)
        await c.close(); await b.close()
    print(f'TOTAL {sum(R)} / {len(R)}'); sys.exit(0 if all(R) else 1)
asyncio.run(main2())
