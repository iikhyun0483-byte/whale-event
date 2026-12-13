# 기능 화면 전부를 휴대폰(360)·PC(1440) 크기로 열어 안쪽 상태를 잰다: 옆으로 넘침, 작은 누름 자리, 작은 글자, 큰 제목 수, 이름표 없는 입력 칸, 설명 없는 그림, 화면 오류.
# 가짜 서버 응답만 쓴다. 실행: python3 harness/tests/audit_screens.py <주소> [결과.json]
import asyncio, json, os, sys
OUTF = sys.argv[2] if len(sys.argv) > 2 else '/tmp/mob/audit.json'
sys.argv = sys.argv[:2]
src = open(os.path.join(os.path.dirname(__file__), 't_mobile1213.py'), encoding='utf-8').read()
exec(src[:src.index('async def main')])
AUDIT = r"""(()=>{const W=document.documentElement.clientWidth,vis=e=>{const r=e.getBoundingClientRect(),cs=getComputedStyle(e);return r.width>0&&r.height>0&&cs.visibility!=='hidden'&&cs.display!=='none'&&r.bottom>0};
 const root=document.body,all=[...root.querySelectorAll('*')].filter(vis);
 const scrollP=e=>{for(let p=e.parentElement;p&&p!==document.body;p=p.parentElement){const o=getComputedStyle(p).overflowX;if(o==='auto'||o==='scroll'||o==='hidden')return true}return false};
 const over=all.filter(e=>e.getBoundingClientRect().right>W+2&&!scrollP(e));
 const taps=[...root.querySelectorAll('button,a[href],input:not([type=hidden]),select,textarea,[role=button],[role=radio],[role=tab]')].filter(vis).filter(e=>{const r=e.getBoundingClientRect();if(e.matches('input[type=checkbox],input[type=radio]')){const l=e.closest('label');if(l){const q=l.getBoundingClientRect();return q.height<36}}if(e.tagName==='A'&&getComputedStyle(e).display==='inline')return false;return r.height<36||r.width<36});
 const small=all.filter(e=>[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim())&&parseFloat(getComputedStyle(e).fontSize)<12);
 const nolabel=[...root.querySelectorAll('input:not([type=hidden]):not([type=checkbox]):not([type=radio]):not([type=file]),select,textarea')].filter(vis).filter(e=>!(e.getAttribute('aria-label')||e.closest('label')||(e.id&&document.querySelector('label[for="'+e.id+'"]'))||e.title));
 const d=e=>(e.tagName.toLowerCase()+(e.id?'#'+e.id:'')+(typeof e.className==='string'&&e.className?'.'+e.className.trim().split(/\s+/).slice(0,2).join('.'):'')+' "'+(e.innerText||e.getAttribute('aria-label')||e.getAttribute('placeholder')||'').toString().trim().replace(/\s+/g,' ').slice(0,14)+'" '+Math.round(e.getBoundingClientRect().width)+'x'+Math.round(e.getBoundingClientRect().height));
 return {sx:Math.max(0,document.documentElement.scrollWidth-W),over:over.length,overEx:over.slice(0,2).map(d),tap:taps.length,tapEx:taps.slice(0,3).map(d),small:small.length,smallEx:small.slice(0,2).map(d),h1:root.querySelectorAll('h1').length,nolabel:nolabel.length,nolabelEx:nolabel.slice(0,2).map(d),noalt:[...root.querySelectorAll('img')].filter(e=>!e.hasAttribute('alt')).length}})()"""
async def run():
    out = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        for name, W, H, touch in (('m360', 360, 700, True), ('pc1440', 1440, 900, False)):
            c, pg, errs, st = await mpage(b, '#/all', W=W, H=H, touch=touch)
            await pg.wait_for_timeout(1500)
            ids = await pg.evaluate("(Array.isArray(D.menu)?D.menu:[]).flatMap(g=>g[1].map(it=>it[0]))")
            res = {}
            for i in ids:
                n0 = len(errs)
                try:
                    await pg.evaluate("h=>nav(h)", '#/f/' + i); await pg.wait_for_selector('#fframe', timeout=20000); await pg.wait_for_timeout(1100 if res else 3200)
                    f = frame_of(pg); res[i] = await f.evaluate(AUDIT); res[i]['errs'] = errs[n0:][:2]
                except Exception as e: res[i] = {'fail': str(e)[:160]}
            out[name] = res; await c.close()
        await b.close()
    json.dump(out, open(OUTF, 'w', encoding='utf-8'), ensure_ascii=False)
    for name, res in out.items():
        tot = {k: sum(int(v.get(k, 0) or 0) for v in res.values()) for k in ('sx', 'over', 'tap', 'small', 'nolabel', 'noalt')}
        scr = {k: sum(1 for v in res.values() if (v.get(k, 0) or 0) > 0) for k in ('sx', 'over', 'tap', 'small', 'nolabel', 'noalt')}
        print(name, '화면', len(res), '실패', sum(1 for v in res.values() if 'fail' in v), '오류난 화면', sum(1 for v in res.values() if v.get('errs')), 'h1≠1', sum(1 for v in res.values() if v.get('h1', 1) != 1), '합계', tot, '해당 화면 수', scr)
R = []
def acheck(name, ok, info=''):
    R.append(bool(ok)); print(('PASS' if ok else 'FAIL'), name, json.dumps(info, ensure_ascii=False)[:500], flush=True)
def verdict():
    out = json.load(open(OUTF, encoding='utf-8'))
    for name, label in (('m360', '휴대폰 360'), ('pc1440', 'PC 1440')):
        res = out[name]; bad = lambda k: {i: v.get(k) for i, v in res.items() if v.get(k)}
        acheck(f'A1 {label}: 기능 화면 46개가 모두 열리고 화면 오류가 없다', len(res) == 46 and not bad('fail') and not bad('errs'), {'화면': len(res), '실패': bad('fail'), '오류': bad('errs')})
        acheck(f'A2 {label}: 옆으로 넘치는 화면이 없다', not bad('sx') and not bad('over'), {'넘침': bad('sx'), '넘친 요소': bad('over')})
        acheck(f'A3 {label}: 이름표 없는 입력 칸과 설명 없는 그림이 없다', not bad('nolabel') and not bad('noalt'), {'입력 칸': {i: res[i].get('nolabelEx') for i in bad('nolabel')}, '그림': bad('noalt')})
    m = out['m360']; taps = {i: v.get('tap') for i, v in m.items() if v.get('tap') and i != 'ceo'}
    acheck('A4 휴대폰 360: 36px보다 작은 누름 자리가 없다(경영 현황의 9×9 목표판은 누르면 크게 보이는 설계라 뺌)', not taps, {i: m[i].get('tapEx') for i in taps})
    print(f'TOTAL {sum(R)} / {len(R)}')
asyncio.run(run()); verdict()
