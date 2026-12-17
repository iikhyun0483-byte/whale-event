"""2026-12-17 상품 목록에 사진 파일이 없을 때 고래몰 대표 사진으로 채우기 시험 (가짜 서버)
M01 공통 사진 창: gw_prod_photos 에 없으면 gw_prod_info 의 고래몰 사진(whalebeermall.com)을 보여 줌
M02 고래몰 주소가 아닌 사진은 쓰지 않음 → "아직 찾지 못했어요"
M03 옛 화면 thumb(): 사진 파일 없는 코드는 빈 칸 → 고래몰 사진으로 바뀜, 같은 코드는 서버에 한 번만 물음
사용: python3 harness/tests/t_mallimg1217.py http://127.0.0.1:8790/
"""
import asyncio, json, os
SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 't_1217.py'), encoding='utf-8').read()
exec(SRC.split('\nasync def main3')[0])
from playwright.async_api import async_playwright
MI = 'https://whalebeermall.com/web/product/big/qa_9923.jpg'

def info(code, name):
    if code == 'WH09999' or (name or '').endswith('글렌리벳 15년'):
        return {'code': 'WH09999', 'name': '글렌리벳 15년 700ml', 'pno': '9923', 'imgs': ['https://evil.example/x.jpg', MI]}
    if (name or '').endswith('나쁜 사진'):
        return {'code': 'WH09998', 'name': '나쁜 사진', 'imgs': ['https://evil.example/x.jpg']}
    return None

async def main():
    allerr = []; calls = []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        st = {'role': 'admin', 'users': json.loads(json.dumps(U3))}; c, pg, errs = await gojue(b, st, w=1280, hash_='#/home')
        async def hi(route):
            u = route.request.url
            if u.startswith('https://whalebeermall.com/'): return await route.fulfill(status=200, content_type='image/png', body=PIX)
            if '/rest/v1/rpc/gw_prod_info' in u:
                bd = json.loads(route.request.post_data or '{}'); calls.append(bd)
                return await route.fulfill(status=200, content_type='application/json', body=json.dumps(info(bd.get('p_code'), bd.get('p_name')), ensure_ascii=False))
            if '/rest/v1/rpc/gw_prod_photos' in u: return await route.fulfill(status=200, content_type='application/json', body='[]')
            return await route.fallback()
        await c.route('**/*', hi)
        await pg.evaluate("ProdPhoto.open('[검수] 글렌리벳 15년')"); await pg.wait_for_timeout(900)
        r = await pg.evaluate("(()=>{const b=document.getElementById('ppBox');const i=b&&b.querySelector('img.pp-img');return {src:i?i.getAttribute('src'):'',t:b?b.innerText:''}})()")
        check('M01 사진 파일 없으면 고래몰 사진(고래몰 주소만) · 출처 표시', r['src'] == MI and '고래몰 상품 사진' in r['t'] and '9923' in r['t'], r)
        await pg.evaluate("ProdPhoto.close()")
        await pg.evaluate("ProdPhoto.open('[검수] 나쁜 사진')"); await pg.wait_for_timeout(900)
        t = await pg.evaluate("(document.getElementById('ppBox')||{}).innerText||''")
        check('M02 고래몰 아닌 주소 사진은 안 씀 → 못 찾았다고 말함', '아직 찾지 못했어요' in t, t)
        allerr += errs; await c.close()

        scn = {'slug': 'gw-qa-p', 'orders': []}
        c = await ctx(b, 1280, scn); base = mock(scn)
        async def h2(route):
            u = route.request.url
            if u.startswith('https://whalebeermall.com/'): return await route.fulfill(status=200, content_type='image/png', body=PIX)
            if '/storage/v1/object/public/' in u: return await route.fulfill(status=200, content_type='image/png', body=PIX)
            if '/rest/v1/rpc/gw_photo_names' in u: return await route.fulfill(status=200, content_type='application/json', body='["WH00366.png"]')
            if '/rest/v1/rpc/gw_prod_info' in u:
                bd = json.loads(route.request.post_data or '{}'); calls.append(bd)
                return await route.fulfill(status=200, content_type='application/json', body=json.dumps(info(bd.get('p_code'), bd.get('p_name')), ensure_ascii=False))
            if u.startswith('https://') and 'supabase.co' in u: return await base(route)
            return await route.fallback()
        await c.route('**/*', h2)
        pg = await c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto(ROOT + 'gorae-ware.html#/home'); await pg.wait_for_timeout(2500)
        calls.clear()
        await pg.evaluate("photoLoad().then(()=>{document.body.insertAdjacentHTML('beforeend','<div id=qa>'+thumb('WH00366',40)+thumb('WH09999',40)+thumb('WH09999',48)+thumb('WH09997',40)+'</div>')})")
        await pg.wait_for_timeout(1500)
        r = await pg.evaluate("[...document.querySelectorAll('#qa > *')].map(e=>e.tagName+':'+(e.getAttribute('src')||e.dataset.mthumb||''))")
        n = [x.get('p_code') for x in calls]
        check('M03 사진 파일 있는 코드는 그대로, 없는 코드는 고래몰 사진, 고래몰에도 없으면 빈 칸', r[0].startswith('IMG:') and 'catalog-photos/WH00366' in r[0] and r[1] == 'IMG:' + MI and r[2] == 'IMG:' + MI and r[3] == 'SPAN:WH09997', r)
        check('M04 같은 코드는 서버에 한 번만 · 사진 파일 있는 코드는 묻지 않음', sorted(n) == ['WH09997', 'WH09999'], n)
        allerr += errs; await c.close()
        check('E01 화면 오류 없음', not allerr, allerr)
        await b.close()
    print(f'TOTAL {sum(R)} / {len(R)}')

asyncio.run(main())
