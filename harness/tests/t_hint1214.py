"""2026-12-14 할 일 안내 문구 점검 — '할 일 왼쪽 끝 누르면…'이 붙어 읽혀 뜻이 안 통한다는 지적.
H1 업무 화면 전부(카테고리 전체): 할 일이 0개면 안내 문구가 없다.
H2 할 일이 있으면 '할 일' 제목 아래 따로 한 줄로 '다 한 일은 맨 앞 끝 동그라미를 누르세요' 문구가 보인다.
H3 예전 문구('왼쪽 끝 누르면', ck-hint)는 어디에도 없다.
H4 동그라미를 누르면 그 일이 '끝난 일'로 옮겨진다(안내 문구와 실제 동작이 같다).
H5 휴대폰(360·412)에서 옆으로 넘침 없음, 문구 한 줄 이상 잘림 없음, 화면 오류 없음.
"""
import asyncio, os, sys, json
sys.argv = [sys.argv[0], sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8790/']
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 't_mobile1213.py'), encoding='utf-8').read().split('# 누르는 곳 크기')[0]
exec(compile(src, 't_mobile1213.py', 'exec'))
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for W in (360, 412):
            c, pg, errs, st = await mpage(b, '#/c/order', W=W, H=800)
            cats = await pg.evaluate("CATS.map(c=>c.id)")
            for cid in cats + ['etc']:
                await nav(pg, '#/c/' + cid, 500)
                r = await pg.evaluate("""cid=>{const v=document.getElementById('view');window.__T=window.__T||D.tasks.slice();D.tasks=window.__T.filter(t=>!(cid==='etc'?catOf(t)==='etc'&&!isUrgent(t):inCat(t,cid))||!isOpen(t));draw();
                  const empty={hint:!!v.querySelector('.task-hint'),old:/왼쪽\\s*끝|ck-hint/.test(v.innerHTML)};return empty}""", cid)
                check(f'H1/H3 {W} {cid} 빈 화면엔 안내 없음·예전 문구 없음', not r['hint'] and not r['old'], r)
            # 할 일이 있을 때: 각 카테고리에 시험 할 일 하나 넣는다(서버로 보내지 않음, 화면 자료에만)
            for cid in cats + ['etc']:
                if cid == 'etc': continue
                await nav(pg, '#/c/' + cid, 400)
                r = await pg.evaluate("""cid=>{const s={order:'발주',event:'행사',money:'정산'};
                  D.tasks=window.__T.slice();const c=CATS.find(x=>x.id===cid);
                  const t={id:'T14'+cid,title:(cid==='urgent'?'[긴급] ':'')+'[시험] '+cid,stage:cid==='urgent'?'발주':c.name,status:'할 일',due:today(),owner:ME};
                  D.tasks.push(t);draw();const v=document.getElementById('view');const h=v.querySelector('.task-hint');
                  const lbl=[...v.querySelectorAll('.lbl')].find(x=>x.textContent.trim()==='할 일');
                  return {hint:h?h.innerText:'',afterLbl:!!(lbl&&lbl.nextElementSibling===h),ov:document.documentElement.scrollWidth>innerWidth,
                    hintW:h?h.scrollWidth<=h.clientWidth+1:false}}""", cid)
                if r.get('skip'):
                    print('SKIP', W, cid, '이 업무의 할 일 견본이 없어 넣지 못함'); continue
                check(f'H2 {W} {cid} 할 일 있으면 제목 아래 안내 한 줄', '끝 동그라미' in r['hint'] and r['afterLbl'], r)
                check(f'H5 {W} {cid} 넘침 없음', not r['ov'] and r['hintW'], r)
            await pg.screenshot(path=f'/tmp/hint_{W}.png', full_page=True)
            check(f'H5 {W} 화면 오류 없음', not errs, errs)
            await c.close()
        # H4: 실제로 동그라미 누르면 끝난 일로 (가짜 서버)
        c, pg, errs, st = await mpage(b, '#/c/order', W=360, H=800)
        cid = await pg.evaluate("(CATS.find(c=>D.tasks.some(t=>inCat(t,c.id)&&isOpen(t)))||{}).id||''")
        if cid:
            await nav(pg, '#/c/' + cid, 500)
            before = await pg.evaluate("document.querySelectorAll('#view .row:not(.done) .ck').length")
            await pg.tap('#view .row:not(.done) .ck'); await pg.wait_for_timeout(1200)
            calls = st['calls'][-6:]
            check('H4 동그라미 누르면 끝내기 요청이 간다', any('task' in x for x in calls), calls)
        else:
            print('SKIP H4 열린 할 일 견본 없음')
        await c.close(); await b.close()
    print(f'\n결과 {sum(R)}/{len(R)}')
asyncio.run(main())
