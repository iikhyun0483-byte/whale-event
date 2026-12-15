"""2026-12-13 점주에게 보내는 화면(주문·수량 모으기 5종 + 본사 현황 4종 + 오픈 지원) 옷 갈아입히기 시험. 10월 정산 화면(settlement-2026-10-store.html)은 지난 달 한 번 쓴 문서 화면이라 그대로 둔다.
가짜 서버 응답만 쓰고 운영 서버에는 아무것도 보내지 않는다.
- 같은 조작(매장 고르기 → 이름·전화 뒷자리 → 수량 + → 보내기)을 옷 입히기 전(커밋 5f2a951)과 후에 하고 서버 요청이 같은지 본다(local 에서만).
- 옷: 고래웨어와 같은 글꼴·색 이름·초점 표시·작은 고래, 휴대폰(360px)에서 넘침 없음, 보내기 단추가 화면 안에 있음.
사용: python3 harness/tests/t_owner1213.py http://127.0.0.1:8790/
"""
import asyncio, json, os, sys, subprocess
from playwright.async_api import async_playwright
ROOT = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8790/'
LOCAL = '127.0.0.1' in ROOT or 'localhost' in ROOT
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ORDER = ['index.html', 'collect.html', 'hwayo.html', 'polar-quantity.html', 'talbot-quantity.html']
OTHER = ['hq.html', 'hwayo-hq.html', 'polar-quantity-hq.html', 'talbot-quantity-hq.html', 'opening-support.html']
E = {'open': True, 'title': '[검수] 12월 행사 발주', 'period': '12월 1일 ~ 12월 31일', 'deadline': None, 'stores': ['[검수] 1호점', '[검수] 2호점', '[검수] 띄어쓰기없이아주긴매장이름' * 3],
     'items': [{'id': 'a1', 'name': '[검수] 맥주 A', 'ml': 500, 'pack': 24, 'price': 2500, 'ad': 0}, {'id': 'a2', 'name': '[검수] 위스키 B 아주 긴 상품 이름이 들어와도 줄이 바뀌어야 한다', 'ml': 700, 'pack': 6, 'price': 32000, 'ad': 1}, {'id': 'a3', 'name': '[검수] 와인 C', 'ml': 750, 'pack': 12, 'price': 9900, 'ad': 0}]}
R = []
def check(name, ok, info=''):
    R.append(bool(ok)); print(('PASS' if ok else 'FAIL'), name, json.dumps(info, ensure_ascii=False)[:420], flush=True)
async def run(b, path, W=360, H=740):
    c = await b.new_context(viewport={'width': W, 'height': H}); log = []; errs = []
    async def h(route):
        u = route.request.url
        if '/rest/v1/rpc/' in u:
            fn = u.split('/rest/v1/rpc/')[1].split('?')[0]
            try: body = json.loads(route.request.post_data or '{}')
            except Exception: body = {}
            log.append([fn, body])
            out = E if fn == 'event_get' else 'ok' if fn.startswith('event_submit') else None
            return await route.fulfill(status=200, content_type='application/json', body=json.dumps(out, ensure_ascii=False))
        await route.fulfill(status=200, content_type='application/json', body='null')
    await c.route('**/*supabase.co/**', h); await c.route('**/cdn.jsdelivr.net/**', lambda r: r.abort())
    pg = await c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
    await pg.goto(ROOT + path); await pg.wait_for_timeout(1200)
    return c, pg, log, errs
FLOW = """(async()=>{const w=ms=>new Promise(r=>setTimeout(r,ms)),ev=(e,t)=>e.dispatchEvent(new Event(t,{bubbles:true}));
 const so=document.querySelector('select');if(so&&so.options&&so.options.length>1){so.selectedIndex=1;ev(so,'change');ev(so,'input')}await w(500);
 for(const [id,v] of [['#nm','[검수] 점주'],['#tl','1234']]){const e=document.querySelector(id);if(e){e.value=v;ev(e,'input');ev(e,'change')}}
 const plus=[...document.querySelectorAll('.st')].slice(0,2).map(s=>[...s.querySelectorAll('button')].pop());for(const p of plus){if(p){p.click();await w(80);p.click();await w(80)}}
 const op=document.querySelector('#ownerOpinion');if(op){op.value='[검수] 의견';ev(op,'input')}
 for(let i=0;i<2;i++){const b=document.querySelector('.bar .btn');if(b){b.click();await w(700)}}
 return{store:so?so.value:'',sent:!!document.body.innerText.match(/보냈|접수|완료|받았/)}})()"""
LOOK = """(()=>{const cs=getComputedStyle(document.body),hd=document.querySelector('.head'),b=document.querySelector('.bar .btn'),br=b?b.getBoundingClientRect():null;
 return{font:cs.fontFamily.slice(0,26),owner:document.body.classList.contains('gw-owner'),whale:hd?getComputedStyle(hd,'::before').backgroundImage.includes('face.webp'):null,sw:document.documentElement.scrollWidth,w:innerWidth,
  btn:br?[Math.round(br.height),br.bottom<=innerHeight+1&&br.right<=innerWidth+1]:null,ink:cs.color,small:[...document.querySelectorAll('input,select,textarea')].filter(e=>e.getBoundingClientRect().width>0&&parseFloat(getComputedStyle(e).fontSize)<16).length,
  focus:(()=>{const i=document.querySelector('input,select,button');if(!i)return '';i.focus();return getComputedStyle(i).outlineColor})()}})()"""
async def main():
    async with async_playwright() as p:
        P = os.environ.get('HTTPS_PROXY')
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'] + ([f'--proxy-server={P}', '--proxy-bypass-list=127.0.0.1'] if P else []))
        for f in ORDER:
            c, pg, log, errs = await run(b, f + '?e=test-slug'); n0 = len(log)
            look = await pg.evaluate(LOOK); flow = await pg.evaluate(FLOW); after = log[n0:]; await c.close()
            sub = [x for x in after if x[0].startswith('event_submit')]
            check(f'P01 {f} 주문 흐름이 끝까지 된다(매장·이름·수량 2가지 → 보내기 요청 1번)', len(sub) == 1 and sub[0][1].get('p_store') and len(sub[0][1].get('p_lines') or {}) == 2 and not errs, {'요청': [x[0] for x in after], '수량': (sub[0][1].get('p_lines') if sub else None), 'errs': errs[:2]})
            check(f'P02 {f} 옷: 고래웨어 글꼴·작은 고래·넘침 없음·보내기 단추가 화면 안(44px 이상)·입력칸 16px 이상', look['font'].startswith('"Pretendard Variable"') and look['owner'] and look['whale'] and look['sw'] <= look['w'] + 1 and look['btn'] and look['btn'][0] >= 44 and look['btn'][1] and look['small'] == 0, look)
            if LOCAL:
                old = '_before_' + f; op = os.path.join(REPO, old)
                if not os.path.exists(op): open(op, 'wb').write(subprocess.run(['git', '-C', REPO, 'show', '5f2a951:' + f], capture_output=True).stdout)
                c, pg, log2, errs2 = await run(b, old + '?e=test-slug'); m0 = len(log2); await pg.evaluate(FLOW); before = log2[m0:]; await c.close()
                if f == 'collect.html':  # 12.16: collect.html 은 그 뒤 기능(고래몰 담기·두 칸 수량)이 늘어 요청 순서가 달라짐 → 주문 보내기 요청의 핵심(매장·수량)이 같은지만 본다
                    k = lambda L: [{x: (y[1] or {}).get(x) for x in ('p_slug', 'p_store', 'p_lines')} for y in L if y[0].startswith('event_submit')]
                    before, after = k(before), k(after)
                check(f'P03 {f} 옷 입히기 전과 후에 서버로 가는 요청(이름·내용)이 똑같다', json.dumps(before, ensure_ascii=False, sort_keys=True) == json.dumps(after, ensure_ascii=False, sort_keys=True) and len(before) >= 1, {'전': [x[0] if isinstance(x,list) else x for x in before], '후': [x[0] if isinstance(x,list) else x for x in after]})
        for f in OTHER:
            c, pg, log, errs = await run(b, f + ('?e=test-slug' if 'quantity' in f else ''))
            look = await pg.evaluate("(()=>({font:getComputedStyle(document.body).fontFamily.slice(0,26),sw:document.documentElement.scrollWidth,w:innerWidth,txt:document.body.innerText.trim().length}))()"); await c.close()
            check(f'P04 {f} 같은 글꼴로 열리고 휴대폰에서 넘치지 않는다(오류 없음)', look['font'].startswith('"Pretendard Variable"') and look['sw'] <= look['w'] + 1 and look['txt'] > 3 and not errs, {**look, 'errs': errs[:2]})
        await b.close()
    print(f'TOTAL {sum(R)} / {len(R)}')
asyncio.run(main())
