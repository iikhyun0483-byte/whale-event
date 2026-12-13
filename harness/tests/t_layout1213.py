# 기능 46개 화면의 안쪽 배치 규칙 시험(2026-12-13 16차). 가짜 서버 응답만 쓴다. 실행: python3 harness/tests/t_layout1213.py <주소>
# 규칙: ① 어느 상태에서도 화면 제목(h1)이 하나, 크기는 26px 한 가지 ② 누름 자리 36px 이상 ③ 글자 12px 이상 ④ 넓은 화면에서 한 줄이 너무 길지 않게
# 예외(이유): 매출·정산·매출 인사이트·전국 재고는 안에 다른 문서를 넣는 화면(그 문서가 제목을 가짐), 메신저는 PC에서 두 칸 화면, 경영 현황의 9×9 목표판은 누르면 크게 보이는 설계
import asyncio, json, os, sys
ROOT_ARG = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8790/'
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 't_audit1213.py'), encoding='utf-8').read(); src = src[:src.find('async def run():')]
sys.argv = ['x', ROOT_ARG]; exec(src)
RR = []
def chk(name, ok, info=''):
    RR.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name + ' ' + json.dumps(info, ensure_ascii=False)[:400], flush=True)
LAY = r"""(()=>{const vis=e=>{const r=e.getBoundingClientRect(),cs=getComputedStyle(e);return r.width>0&&r.height>0&&cs.visibility!=='hidden'&&cs.display!=='none'};
 const v=document.getElementById('view')||document.body,q=s=>[...v.querySelectorAll(s)].filter(vis),h1=q('h1'),head=q('.head')[0];
 const fs=e=>Math.round(parseFloat(getComputedStyle(e).fontSize));
 const taps=q('button,a[href],input:not([type=hidden]),select,textarea,[role=button],[role=radio],[role=tab]').filter(e=>{const r=e.getBoundingClientRect();if(e.matches('input[type=checkbox],input[type=radio]')){const l=e.closest('label');return l?l.getBoundingClientRect().height<36:true}if(e.tagName==='A'&&getComputedStyle(e).display==='inline')return false;return r.height<36||r.width<36});
 const small=[...v.querySelectorAll('*')].filter(vis).filter(e=>[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim())&&parseFloat(getComputedStyle(e).fontSize)<12);
 const d=e=>(e.tagName.toLowerCase()+(e.id?'#'+e.id:'')+(typeof e.className==='string'&&e.className?'.'+e.className.trim().split(/\s+/).slice(0,2).join('.'):'')+' "'+(e.innerText||e.getAttribute('aria-label')||'').toString().trim().replace(/\s+/g,' ').slice(0,10)+'" '+Math.round(e.getBoundingClientRect().width)+'x'+Math.round(e.getBoundingClientRect().height));
 const longp=q('p,li,td,small,.sub').filter(e=>e.children.length===0&&e.innerText.trim().length>110&&e.getBoundingClientRect().width>980).length;
 const prim=q('.btn.primary');
 return {h1:h1.length,h1fs:h1[0]?fs(h1[0]):0,head:!!head,desc:!!(head&&head.querySelector('p')&&vis(head.querySelector('p'))),prim:prim.length,primHead:head?prim.filter(b=>head.contains(b)).length:0,h2fs:[...new Set(q('h2').map(fs))],tap:taps.length,tapEx:taps.slice(0,2).map(d),small:small.length,smallEx:small.slice(0,2).map(d),longp,empty:q('.empty-s,.empty').length,txt:v.innerText.trim().length}})()"""
async def run2():
    out = {}
    async with async_playwright() as p:
        P = os.environ.get('HTTPS_PROXY') if '127.0.0.1' not in ROOT_ARG else None
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'] + ([f'--proxy-server={P}', '--proxy-bypass-list=127.0.0.1'] if P else []))
        for name, W, H, touch in (('m360', 360, 700, True), ('pc1440', 1440, 900, False)):
            c, pg, errs, st = await mpage(b, '#/all', W=W, H=H, touch=touch); await pg.wait_for_timeout(1500)
            ids = await pg.evaluate("(Array.isArray(D.menu)?D.menu:[]).flatMap(g=>g[1].map(it=>it[0]))"); res = {}
            for i in ids:
                try:
                    await pg.evaluate("h=>nav(h)", '#/f/' + i); await pg.wait_for_selector('#fframe', timeout=20000); await pg.wait_for_timeout(1000 if res else 3200)
                    f = frame_of(pg); res[i] = await f.evaluate(LAY)
                except Exception as e: res[i] = {'fail': str(e)[:100]}
            out[name] = res; await c.close()
        await b.close()
    NEST = {'stock', 'sales', 'settle', 'insight'}
    for name, lab, extra in (('m360', '휴대폰 360', set()), ('pc1440', 'PC 1440', {'chat'})):
        res = out[name]; ok = [k for k, r in res.items() if 'fail' not in r]
        noh1 = {k: res[k]['h1'] for k in ok if res[k]['h1'] != 1}; sizes = sorted(set(res[k]['h1fs'] for k in ok if res[k]['h1']))
        chk(f'L1 {lab}: 기능 화면 {len(res)}개가 모두 열리고, 화면 제목이 하나씩 있다(크기 26px 한 가지). 예외는 다른 문서를 넣는 화면{"과 두 칸 메신저" if extra else ""}뿐', len(res) >= 40 and len(ok) == len(res) and set(noh1) <= (NEST | extra) and sizes == [26], {'제목 없는 화면': noh1, '제목 크기': sizes})
        tap = {k: res[k]['tap'] for k in ok if res[k]['tap']}; small = {k: res[k]['small'] for k in ok if res[k]['small']}; longp = {k: res[k]['longp'] for k in ok if res[k]['longp']}
        chk(f'L2 {lab}: 36px보다 작은 누름 자리와 12px보다 작은 글자는 경영 현황의 9×9 목표판에만 있다(예전 첫 화면의 글자 단추 1개 제외), 너무 긴 줄 없음', set(tap) <= {'ceo', 'home'} and set(small) <= {'ceo'} and not longp, {'누름': tap, '글자': small, '긴 줄': longp})
    print(f'TOTAL {sum(RR)} / {len(RR)}')
asyncio.run(run2())
