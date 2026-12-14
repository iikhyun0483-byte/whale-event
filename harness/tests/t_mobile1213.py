import json
"""2026-12-13 휴대폰 전수 점검 — 뒤로가기·닫기 단추·누르는 크기·손가락 화면용 말·자판에 가리지 않기.
가짜 서버 응답만 쓰고 운영 서버에는 아무것도 보내지 않는다. 휴대폰 크기 + 터치 + 휴대폰 브라우저 이름표(안드로이드 삼성 인터넷 / 아이폰 사파리)로 연다.
사용: python3 harness/tests/t_mobile1213.py http://127.0.0.1:8790/
K 뒤로가기 : 열린 창(왼쪽 메뉴·오른쪽 패널·찾기·물음 창·+ 메뉴·예전 화면의 창)은 뒤로가기 한 번에 그 창만 닫힌다. 화면이 뒤에서 바뀌거나 앱을 나가지 않는다.
             화면에서 닫은 뒤에는 뒤로가기 한 번에 이전 화면. 머리줄 뒤로 단추. 대화는 다녀와도 남는다.
X 닫기     : 모든 창에 눈에 보이는 닫기·그만두기 단추. 바깥을 눌러도 닫힌다(주소를 한 번만 보여 주는 창은 예외).
T 터치     : 누르는 곳 44px 이상, 키보드·마우스 전용 말 없음, 입력 칸 글자 16px 이상(아이폰 확대 방지), 옆으로 넘침 없음.
V 화면     : 자판이 올라온 높이에서도 입력창·찾기 창·물음 창이 화면 안.
L 예전 화면: 틀 안 기능 46개를 하나씩 열어 같은 기준으로 본다.
D PC       : PC 화면은 그대로(닫기 단추·뒤로 단추 안 보임, 키보드 안내 그대로, 패널 접기는 기록에 칸을 만들지 않음).
"""
import asyncio, json, os, sys, types
from playwright.async_api import async_playwright
ROOT = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8790/'
HERE = os.path.dirname(os.path.abspath(__file__))
def load_tv():
    src = open(os.path.join(HERE, 't_v2_1213.py'), encoding='utf-8').read().rsplit('asyncio.run(main())', 1)[0]
    m = types.ModuleType('tv'); old = sys.argv; sys.argv = [old[0], ROOT]; exec(compile(src, 't_v2_1213.py', 'exec'), m.__dict__); sys.argv = old; return m
tv = load_tv(); FILE = tv.FILE; TD = tv.TD
UA_A = 'Mozilla/5.0 (Linux; Android 14; SM-S911N) AppleWebKit/537.36 (KHTML, like Gecko) SamsungBrowser/27.0 Chrome/125.0.0.0 Mobile Safari/537.36'
UA_I = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1'
R = []
def check(name, ok, info=''):
    R.append(bool(ok)); print(('PASS' if ok else 'FAIL'), name, json.dumps(info, ensure_ascii=False)[:520], flush=True)
async def mpage(b, path='#/home', W=360, H=700, st=None, extra='', ua=UA_A, touch=True):
    st = {} if st is None else st
    kw = dict(viewport={'width': W, 'height': H}, device_scale_factor=2, is_mobile=True, has_touch=True, user_agent=ua) if touch else dict(viewport={'width': W, 'height': H})
    c = await b.new_context(**kw)
    await c.add_init_script(tv.SESS + ";localStorage.setItem('gw_me',JSON.stringify('%s'));localStorage.setItem('gw_noengine','true');" % tv.ME + extra)
    await c.route('**/*supabase.co/**', tv.make(st))
    await c.route('**/cdn.jsdelivr.net/**', lambda r: r.abort())
    await c.route('**/api.met.no/**', lambda r: r.abort())
    await c.route('**/api.frankfurter.dev/**', lambda r: r.abort())
    pg = await c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    await pg.goto(ROOT + FILE + path); await pg.wait_for_selector('#app:not([hidden])', timeout=30000); await pg.wait_for_timeout(900)
    return c, pg, errs, st
ST = "({side:$('side').classList.contains('open'),right:$('right').classList.contains('open'),pal:!$('pal').hidden,dlg:!!$('dlg').querySelector('.dlg'),pm:!$('pmenu').hidden,scrim:!$('scrim').hidden,h:location.hash||'#/home',ov:OV.map(o=>o.name),top:ovTop(),pend:OV_PEND})"
async def S(pg): return await pg.evaluate(ST)
async def back(pg, ms=380):
    try: await pg.go_back(timeout=5000)
    except Exception: pass
    await pg.wait_for_timeout(ms)
async def fwd(pg, ms=380):
    try: await pg.go_forward(timeout=5000)
    except Exception: pass
    await pg.wait_for_timeout(ms)
def alive(pg): return FILE in pg.url
async def nav(pg, h, ms=450): await pg.evaluate("h=>nav(h)", h); await pg.wait_for_timeout(ms)
async def tap(pg, sel, ms=350): await pg.tap(sel); await pg.wait_for_timeout(ms)
def frame_of(pg): return tv.frame_of(pg)
async def wait_frame(pg, ms=2600):
    try: await pg.wait_for_selector('#fframe')
    except Exception:  # 기능 화면이 안 뜨면 그때 화면 상태를 적어 두고 멈춘다(원인 찾기용)
        try: d = await pg.evaluate("({h:location.hash,cls:document.body.className,app:document.getElementById('app').hidden,land:document.getElementById('landing').hidden,view:document.getElementById('view').innerText.slice(0,200),dlg:document.getElementById('dlg').innerText.slice(0,160),ff:!!document.getElementById('fframe'),rs:document.readyState,sess:!!sessionStorage.getItem('gw_sess'),me:localStorage.getItem('gw_me'),members:(typeof D!=='undefined'&&D.members?D.members.length:-1),tasks:(typeof D!=='undefined'&&D.tasks?D.tasks.length:-1),skel:!!document.querySelector('#view .skeleton'),route:(typeof route!=='undefined'?JSON.stringify(route):'?'),ov:(typeof OV!=='undefined'?OV.length:-1),pend:(typeof OV_PEND!=='undefined'?OV_PEND:-1),hl:history.length})")
        except Exception as e2: d = 'evaluate 실패: ' + str(e2)[:200]
        print('STALL ' + json.dumps(d, ensure_ascii=False)); raise
    await pg.wait_for_timeout(ms); return frame_of(pg)
FH = "(()=>{try{return document.querySelector('#fframe').contentWindow.location.hash}catch(e){return 'x'}})()"
# 누르는 곳 크기(가짜 요소로 넓힌 누르는 영역 포함)·키보드 전용 말·보내기 없는 칸·작은 글자 칸·넘침
SCAN = r"""(min)=>{const vis=e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>0&&r.height>0&&s.visibility!=='hidden'&&s.display!=='none'&&+s.opacity>0.05&&r.bottom>0&&r.top<innerHeight*8&&r.right>1&&r.left<innerWidth-1&&!e.closest('#right:not(.open),#side:not(.open)')};
 const lab=e=>((e.getAttribute('aria-label')||e.innerText||e.value||e.placeholder||e.id||e.className||'')+'').trim().replace(/\s+/g,' ').slice(0,24);
 const hit=e=>{const r=e.getBoundingClientRect();let w=r.width,h=r.height;const a=getComputedStyle(e,'::after');if(a&&a.content!=='none'&&a.position==='absolute'){const t=parseFloat(a.top),l=parseFloat(a.left),rr=parseFloat(a.right),b=parseFloat(a.bottom);if([t,l,rr,b].every(x=>x<=0)&&[t,l,rr,b].some(x=>x<0)){w-=l+rr;h-=t+b}}return [w,h]};
 const small=[];document.querySelectorAll('a[href],button,summary,[role=button],input:not([type=hidden]):not([type=file]),select,textarea,[data-act]').forEach(e=>{if(!vis(e)||e.disabled)return;
   if(e.matches('input[type=checkbox],input[type=radio]')){const l=e.closest('label');if(l&&l.getBoundingClientRect().height>=min-4)return}
   if(e.tagName==='A'&&getComputedStyle(e).display==='inline'&&!e.dataset.act){const p=e.parentElement;if(p&&p.innerText.trim().length>e.innerText.trim().length+8)return} // 문장 속 링크
   const [w,h]=hit(e);if(Math.min(w,h)<min-0.5)small.push([lab(e),Math.round(w),Math.round(h),e.tagName.toLowerCase()+(e.id?'#'+e.id:(typeof e.className==='string'&&e.className?'.'+e.className.split(' ')[0]:''))])});
 const hints=[];const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){const t=n.nodeValue;if(!/Ctrl|Esc\b|Enter|↑↓|끌어다|마우스|우클릭|더블 ?클릭|Shift|방향키/.test(t))continue;const p=n.parentElement;if(!p||p.closest('script,style,noscript')||!vis(p))continue;hints.push(t.trim().slice(0,50))}
 const forms=[...document.querySelectorAll('form')].filter(vis).filter(f=>![...f.querySelectorAll('button:not([type=button]),input[type=submit]')].some(vis)).map(f=>f.dataset.form||f.id||f.className);
 const tiny=[...document.querySelectorAll('input:not([type=checkbox]):not([type=radio]):not([type=file]):not([type=hidden]):not([type=range]),select,textarea')].filter(vis).filter(e=>parseFloat(getComputedStyle(e).fontSize)<16).map(lab);
 return {small,hints,forms,tiny,over:document.documentElement.scrollWidth-innerWidth}}"""
ROUTES = ['#/home', '#/c/order', '#/c/event', '#/c/product', '#/c/store', '#/c/money', '#/c/dev', '#/c/notice', '#/c/urgent', '#/c/etc', '#/cal', '#/day/' + TD, '#/all', '#/agent', '#/agent/manage', '#/board', '#/files', '#/contacts', '#/help', '#/notes']

async def main():
    async with async_playwright() as p:
        P = os.environ.get('HTTPS_PROXY')
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'] + ([f'--proxy-server={P}', '--proxy-bypass-list=127.0.0.1'] if P else []))

        # ── K 왼쪽 메뉴 ──
        c, pg, errs, st = await mpage(b)
        await tap(pg, '#mbtn'); s1 = await S(pg); xv = await pg.is_visible('.side .sidex'); xb = await pg.evaluate("(()=>{const r=document.querySelector('.side .sidex').getBoundingClientRect();return [Math.round(r.width),Math.round(r.height)]})()")
        await back(pg); s2 = await S(pg)
        check('K01 왼쪽 메뉴를 열고 뒤로가기: 메뉴만 닫히고 화면은 그대로, 앱을 나가지 않는다', s1['side'] and s1['top'] and alive(pg) and not s2['side'] and not s2['scrim'] and s2['h'] == '#/home' and not s2['top'] and not s2['ov'], {'열림': s1, '뒤로 뒤': s2, '주소': pg.url[-28:]})
        check('X01 왼쪽 메뉴에 닫기 단추가 보이고 44px 이상', xv and min(xb) >= 44, {'보임': xv, '크기': xb})
        await nav(pg, '#/c/order'); await tap(pg, '#mbtn'); await tap(pg, '.side .sidex'); s3 = await S(pg); await back(pg); s4 = await S(pg)
        check('K02 닫기 단추로 닫은 뒤 뒤로가기 한 번이면 이전 화면(헛도는 뒤로가기 없음)', not s3['side'] and not s3['top'] and s3['h'] == '#/c/order' and s4['h'] == '#/home' and alive(pg), {'닫은 뒤': s3, '뒤로 뒤': s4})
        await nav(pg, '#/c/order'); await tap(pg, '#mbtn'); await pg.touchscreen.tap(345, 400); await pg.wait_for_timeout(350); s5 = await S(pg); await back(pg); s6 = await S(pg)
        check('K03 바깥(어두운 곳)을 눌러 닫은 뒤에도 뒤로가기 한 번이면 이전 화면', not s5['side'] and not s5['top'] and s6['h'] == '#/home', {'닫은 뒤': s5, '뒤로 뒤': s6})
        await nav(pg, '#/c/order'); await tap(pg, '#mbtn'); await tap(pg, '.side a.nav[href="#/c/event"]', 500); s7 = await S(pg); await back(pg); s8 = await S(pg); await back(pg); s9 = await S(pg); await fwd(pg); await fwd(pg); s10 = await S(pg)
        check('K04 메뉴에서 다른 화면으로 간 뒤: 뒤로 한 번에 바로 전 화면, 또 한 번에 그 전 화면, 앞으로도 제대로', s7['h'] == '#/c/event' and not s7['side'] and not s7['ov'] and s8['h'] == '#/c/order' and not s8['side'] and s9['h'] == '#/home' and s10['h'] == '#/c/event' and not s10['side'] and not s10['top'], {'이동': s7['h'], '뒤로1': s8['h'], '뒤로2': s9['h'], '앞으로2': s10})
        await tap(pg, '#mbtn'); await tap(pg, '.side a.nav[href="#/c/event"]', 500); s11 = await S(pg); await back(pg); s12 = await S(pg)
        check('K05 메뉴에서 지금 화면과 같은 곳을 누르면 메뉴가 닫히고, 뒤로 한 번이면 이전 화면', s11['h'] == '#/c/event' and not s11['side'] and not s11['top'] and s12['h'] == '#/c/order' and not errs, {'누른 뒤': s11, '뒤로 뒤': s12['h'], 'errs': errs[:2]})

        # ── K 오른쪽 패널 ──
        await nav(pg, '#/home'); await nav(pg, '#/c/order')
        await tap(pg, '.top [data-act=panel]'); r1 = await S(pg); rv = await pg.is_visible('.right [data-act=rhide]'); await back(pg); r2 = await S(pg)
        await tap(pg, '.top [data-act=panel]'); await tap(pg, '.right [data-act=rhide]'); r3 = await S(pg)
        await tap(pg, '.top [data-act=panel]'); rtop = await pg.evaluate("Math.round(document.querySelector('#right').getBoundingClientRect().top)"); await pg.touchscreen.tap(180, max(70, rtop // 2)); await pg.wait_for_timeout(350); r4 = await S(pg); await back(pg); r5 = await S(pg)
        check('K06 오른쪽 패널: 뒤로가기로 패널만 닫힘 · 닫기 단추 보임 · 바깥 눌러 닫힘 · 닫은 뒤 뒤로 한 번에 이전 화면', r1['right'] and r1['top'] and rv and not r2['right'] and r2['h'] == '#/c/order' and not r3['right'] and not r3['top'] and not r4['right'] and r5['h'] == '#/home' and alive(pg), {'열림': r1['right'], '닫기 단추': rv, '뒤로 뒤': r2, '패널 위쪽 끝': rtop, '바깥': r4['right'], '마지막': r5['h']})
        await nav(pg, '#/c/order'); await tap(pg, '.top [data-act=panel]'); dl = await pg.query_selector('.right [data-act=day], .right a[href^="#/day/"], .right .cd[data-d]')
        if dl:
            await dl.tap(); await pg.wait_for_timeout(500); r6 = await S(pg); await back(pg); r7 = await S(pg)
            check('K07 오른쪽 패널의 날짜를 눌러 이동한 뒤 뒤로 한 번이면 원래 화면', r6['h'].startswith('#/day/') and not r6['right'] and not r6['ov'] and r7['h'] == '#/c/order' and not r7['right'], {'이동': r6, '뒤로': r7['h']})
        else: check('K07 오른쪽 패널의 날짜를 눌러 이동', False, '날짜 칸을 찾지 못함')
        await c.close()

        # ── K 찾기 창 ──
        c, pg, errs, st = await mpage(b); await nav(pg, '#/c/order')
        await tap(pg, '.top [data-act=pal]'); p1 = await S(pg)
        g = await pg.evaluate("(()=>{const q=document.querySelector('#palq').getBoundingClientRect(),x=document.querySelector('.palx'),xr=x.getBoundingClientRect(),d=document.querySelector('#pal>div').getBoundingClientRect(),f=document.querySelector('#palf');return {inputH:Math.round(q.height),x:[Math.round(xr.width),Math.round(xr.height)],xText:x.innerText.trim(),xVis:getComputedStyle(x).display!=='none',box:[Math.round(d.left),Math.round(d.top),Math.round(d.width),Math.round(d.height)],vw:[innerWidth,innerHeight],hint:getComputedStyle(f).display!=='none',n:document.querySelectorAll('#pall button').length}})()")
        await back(pg); p2 = await S(pg)
        check('K08 찾기 창을 열고 뒤로가기: 찾기 창만 닫히고 뒤 화면은 그대로', p1['pal'] and p1['top'] and not p2['pal'] and p2['h'] == '#/c/order' and alive(pg), {'열림': p1, '뒤로 뒤': p2})
        check('X02 찾기 창: "닫기" 단추가 보이고 44px 이상, 키보드 안내(↑↓·Enter·Esc)는 안 보임, 입력 칸이 눌리지 않음(44px 이상), 화면 가득', g['xVis'] and g['xText'] == '닫기' and g['x'][1] >= 44 and not g['hint'] and g['inputH'] >= 44 and g['box'][0] == 0 and g['box'][1] == 0 and g['box'][2] == g['vw'][0] and abs(g['box'][3] - g['vw'][1]) <= 1 and g['n'] > 5, g)
        await tap(pg, '.top [data-act=pal]'); await tap(pg, '.palx'); p3 = await S(pg); await back(pg); p4 = await S(pg)
        check('K09 찾기 창을 "닫기"로 닫은 뒤 뒤로 한 번이면 이전 화면', not p3['pal'] and not p3['top'] and p3['h'] == '#/c/order' and p4['h'] == '#/home', {'닫은 뒤': p3, '뒤로 뒤': p4['h']})
        await nav(pg, '#/c/order'); await tap(pg, '.top [data-act=pal]'); await pg.fill('#palq', '일정표'); await pg.wait_for_timeout(250); await tap(pg, '#pall button[data-pi]', 600); p5 = await S(pg); await back(pg); p6 = await S(pg)
        check('K10 찾기 창에서 고른 화면으로 간 뒤 뒤로 한 번이면 원래 화면', p5['h'] != '#/c/order' and not p5['pal'] and not p5['ov'] and p6['h'] == '#/c/order' and not p6['pal'] and not errs, {'이동': p5, '뒤로': p6['h'], 'errs': errs[:2]})
        await tap(pg, '#mbtn'); await tap(pg, '.side [data-act=pal]'); p7 = await S(pg); await back(pg); p8 = await S(pg); await back(pg); p9 = await S(pg)
        check('K11 메뉴의 "검색"으로 열면 메뉴는 닫히고 찾기 창만 남는다. 뒤로 한 번에 닫히고, 또 한 번이면 이전 화면', p7['pal'] and not p7['side'] and not p8['pal'] and p8['h'] == '#/c/order' and p9['h'] == '#/home', {'열림': p7, '뒤로1': p8, '뒤로2': p9['h']})
        await c.close()

        # ── K 물음 창 ──
        c, pg, errs, st = await mpage(b); await nav(pg, '#/c/order')
        await tap(pg, '#mbtn'); await tap(pg, '.side .me'); d1 = await S(pg); dv = await pg.is_visible('#mm3'); await back(pg); d2 = await S(pg)
        await tap(pg, '#mbtn'); await tap(pg, '.side .me'); await pg.touchscreen.tap(8, 8); await pg.wait_for_timeout(350); d3 = await S(pg)
        await tap(pg, '#mbtn'); await tap(pg, '.side .me'); await tap(pg, '#mm3'); d4 = await S(pg); await back(pg); d5 = await S(pg)
        check('K12 내 정보 창: 메뉴는 닫히고 창만 뜬다 · 뒤로가기로 닫힘 · 바깥 눌러 닫힘 · "닫기"로 닫은 뒤 뒤로 한 번에 이전 화면', d1['dlg'] and not d1['side'] and dv and not d2['dlg'] and d2['h'] == '#/c/order' and not d3['dlg'] and not d4['dlg'] and not d4['top'] and d5['h'] == '#/home', {'열림': d1, '뒤로': d2, '바깥': d3['dlg'], '닫기 뒤': d4, '마지막': d5['h']})
        await nav(pg, '#/day/' + TD, 700); n0 = len([x for x in st['calls'] if x == 'gw_event_hide'])
        eb = await pg.query_selector('#view [data-act=evdel]')
        if eb:
            await eb.tap(); await pg.wait_for_timeout(350); e1 = await S(pg); ev = await pg.is_visible('#a2n'); await back(pg); e2 = await S(pg); n1 = len([x for x in st['calls'] if x == 'gw_event_hide'])
            await (await pg.query_selector('#view [data-act=evdel]')).tap(); await pg.wait_for_timeout(350); await pg.touchscreen.tap(8, 8); await pg.wait_for_timeout(350); e3 = await S(pg); n2 = len([x for x in st['calls'] if x == 'gw_event_hide'])
            check('K13 지울까요 창: 뒤로가기·바깥 누르기는 "그만두기"와 같다(지우지 않음). 화면은 그대로', e1['dlg'] and ev and not e2['dlg'] and e2['h'] == '#/day/' + TD and n1 == n0 and not e3['dlg'] and n2 == n0, {'열림': e1['dlg'], '그만두기 보임': ev, '뒤로 뒤': e2, '지우기 요청 수': [n0, n1, n2]})
        else: check('K13 지울까요 창', False, '일정 지우기 단추를 찾지 못함')
        await nav(pg, '#/agent/manage', 700); await pg.fill('#agN', '[검수] 휴대폰 점검'); await tap(pg, '#view form[data-form=agentnew] button', 600); a1 = await S(pg); await pg.touchscreen.tap(8, 8); await pg.wait_for_timeout(350); a2 = await S(pg); av = await pg.is_visible('#ag2'); await back(pg); a3 = await S(pg)
        check('K14 연결 주소 창(한 번만 보여 줌): 바깥을 눌러도 닫히지 않고, "닫기" 단추와 뒤로가기로만 닫힌다', a1['dlg'] and a2['dlg'] and av and not a3['dlg'] and a3['h'] == '#/agent/manage', {'열림': a1['dlg'], '바깥 뒤': a2['dlg'], '닫기 보임': av, '뒤로 뒤': a3})
        await pg.evaluate("void pickMe()"); await pg.wait_for_timeout(350); k1 = await S(pg); await back(pg); k2 = await S(pg); ok_alive = alive(pg)
        await tap(pg, '#dlg [data-pm]', 500); k3 = await S(pg); await back(pg); k4 = await S(pg)
        check('K15 이름 고르기 창(꼭 골라야 함): 뒤로가기를 눌러도 창이 남고 앱을 나가지 않는다. 고른 뒤에는 뒤로 한 번에 이전 화면', k1['dlg'] and k2['dlg'] and ok_alive and k2['h'] == '#/agent/manage' and not k3['dlg'] and not k3['top'] and k4['h'] == '#/day/' + TD and not errs, {'뒤로 뒤': k2, '고른 뒤': k3, '마지막': k4['h'], 'errs': errs[:2]})
        await nav(pg, '#/home'); await tap(pg, '#plusBtn'); m1 = await S(pg); await back(pg); m2 = await S(pg)
        check('K16 + 메뉴(파일·사진): 뒤로가기로 메뉴만 닫힌다', m1['pm'] and not m2['pm'] and m2['h'] == '#/home' and alive(pg), {'열림': m1, '뒤로 뒤': m2})
        await c.close()

        # ── K 화면 사이 뒤로가기 + 머리줄 뒤로 단추 + 틀 안 예전 화면 ──
        c, pg, errs, st = await mpage(b)
        bb0 = await pg.is_visible('#bbtn')
        await tap(pg, '#mbtn'); await tap(pg, '.side a[href="#/all"]', 900); await pg.wait_for_selector('#view .fcard'); await tap(pg, '#view .fcard[href="#/f/tasks"]', 400); f = await wait_frame(pg)
        h1 = await S(pg); fh1 = await pg.evaluate(FH)
        await f.evaluate("go('orders')"); await pg.wait_for_timeout(700); h2 = await S(pg); fh2 = await pg.evaluate(FH); t2 = await pg.evaluate("document.querySelector('#fframe').title")
        await back(pg, 700); h3 = await S(pg); fh3 = await pg.evaluate(FH)
        await back(pg, 700); h4 = await S(pg); await back(pg, 600); h5 = await S(pg)
        check('K17 처음 → 전체 기능 → 할 일 → (틀 안에서) 점주 발주, 뒤로 세 번: 온 길을 그대로 되짚는다', h1['h'] == '#/f/tasks' and fh1 == '#/tasks' and h2['h'] == '#/f/orders' and fh2 == '#/orders' and h3['h'] == '#/f/tasks' and fh3 == '#/tasks' and h4['h'] == '#/all' and h5['h'] == '#/home' and alive(pg) and not errs, {'길': [h1['h'], h2['h'], h3['h'], h4['h'], h5['h']], '틀': [fh1, fh2, fh3], 'errs': errs[:2]})
        # 틀 안 화면의 링크·직접 주소 바꾸기도 바깥 기록으로 옮겨져서 뒤로 한 번에 돌아온다
        await nav(pg, '#/f/home', 1200); f = frame_of(pg); await pg.wait_for_timeout(800)
        la = await f.evaluate("(()=>{const a=[...document.querySelectorAll('#view a[href^=\"#/\"]')].find(e=>{const r=e.getBoundingClientRect();return r.width>0&&r.height>0&&!/^#.(home|ceo|promo|kpi|stock|photos)(?![a-z])/.test(e.getAttribute('href'))});if(!a)return null;a.scrollIntoView({block:'center'});return a.getAttribute('href')})()")
        if la:
            await f.tap('#view a[href="%s"]' % la); await pg.wait_for_timeout(800); x1 = await S(pg); xf1 = await pg.evaluate(FH); await back(pg, 700); x2 = await S(pg); xf2 = await pg.evaluate(FH)
        else: x1 = x2 = {'h': '링크 없음'}; xf1 = xf2 = ''
        await f.evaluate("location.hash='#/collect'"); await pg.wait_for_timeout(800); x3 = await S(pg); xf3 = await pg.evaluate(FH); await back(pg, 700); x4 = await S(pg); xf4 = await pg.evaluate(FH)
        check('K17b 틀 안 화면의 링크를 누르거나 화면이 스스로 주소를 바꿔도: 바깥 주소가 따라가고 뒤로 한 번이면 원래 기능 화면', bool(la) and x1['h'] == '#/f/' + la[2:] and xf1 == la and x2['h'] == '#/f/home' and xf2 == '#/home' and x3['h'] == '#/f/collect' and xf3 == '#/collect' and x4['h'] == '#/f/home' and xf4 == '#/home' and not errs, {'누른 링크': la, '이동': [x1['h'], xf1], '뒤로': [x2['h'], xf2], '직접 바꿈': [x3['h'], xf3], '뒤로 ': [x4['h'], xf4], 'errs': errs[:2]})
        await nav(pg, '#/home'); await nav(pg, '#/c/order'); bb1 = await pg.is_visible('#bbtn'); bs = await pg.evaluate("(()=>{const r=document.querySelector('#bbtn').getBoundingClientRect();return [Math.round(r.width),Math.round(r.height)]})()"); await tap(pg, '#bbtn', 500); h6 = await S(pg); bb2 = await pg.is_visible('#bbtn')
        check('K18 머리줄 뒤로 단추: 처음 화면에는 없고 다른 화면에는 있다(44px). 누르면 이전 화면', not bb0 and bb1 and min(bs) >= 44 and h6['h'] == '#/home' and not bb2, {'처음': bb0, '발주': bb1, '크기': bs, '누른 뒤': h6['h']})
        await tap(pg, '#mbtn'); await tap(pg, '.side a[href="#/all"]', 900); await tap(pg, '#view .fcard[href="#/f/tasks"]', 1200); f = frame_of(pg)
        fb = await f.evaluate("(()=>{const b=document.querySelector('#back');const r=b.getBoundingClientRect();return [Math.round(r.width),Math.round(r.height)]})()")
        await f.tap('#back'); await pg.wait_for_timeout(700); h7 = await S(pg)
        await tap(pg, '#view .fcard[href="#/f/tasks"]', 1200); f = frame_of(pg); await f.evaluate("go('orders')"); await pg.wait_for_timeout(700); await f.tap('#back'); await pg.wait_for_timeout(700); h8 = await S(pg); fh8 = await pg.evaluate(FH)
        check('K19 기능 화면(틀 안) 머리줄의 뒤로 단추: 온 화면으로 돌아간다(전체 기능 → 할 일 → 뒤로 = 전체 기능, 틀 안 이동 뒤에는 그 전 기능 화면)', min(fb) >= 44 and h7['h'] == '#/all' and h8['h'] == '#/f/tasks' and fh8 == '#/tasks' and not errs, {'단추': fb, '뒤로': h7['h'], '틀 안 이동 뒤 뒤로': [h8['h'], fh8], 'errs': errs[:2]})
        await c.close()
        c, pg, errs, st = await mpage(b, '#/c/order'); bb = await pg.is_visible('#bbtn'); await tap(pg, '#bbtn', 600); q1 = await S(pg); ok1 = alive(pg); await c.close()
        c, pg, errs, st = await mpage(b, '#/f/tasks'); f = await wait_frame(pg); await f.tap('#back'); await pg.wait_for_timeout(700); q2 = await S(pg); ok2 = alive(pg)
        check('K20 주소로 바로 들어온 첫 화면에서 뒤로 단추: 앱을 나가지 않고 처음 화면으로 간다(일반 화면 · 틀 안 기능 화면)', bb and ok1 and q1['h'] == '#/home' and ok2 and q2['h'] == '#/home' and not errs, {'일반': [ok1, q1['h']], '기능': [ok2, q2['h']], 'errs': errs[:2]})
        await c.close()

        # ── K 틀 안 예전 화면의 창 ──
        c, pg, errs, st = await mpage(b); await nav(pg, '#/f/tasks'); f = await wait_frame(pg)
        await f.evaluate("openTask(1)"); await pg.wait_for_timeout(500); l1 = await f.evaluate("!!document.querySelector('.drawer')"); lx = await f.evaluate("(()=>{const x=document.querySelector('.drawer [data-dx]');if(!x)return null;const r=x.getBoundingClientRect();return [Math.round(r.width),Math.round(r.height)]})()")
        await back(pg, 600); l2 = await f.evaluate("!!document.querySelector('.drawer')"); s1 = await S(pg)
        check('K21 예전 화면의 상세 창(할 일 열기): 닫기 단추가 있고, 뒤로가기로 그 창만 닫힌다', l1 and lx and min(lx) >= 40 and not l2 and s1['h'] == '#/f/tasks' and alive(pg), {'열림': l1, '닫기 단추': lx, '뒤로 뒤 열림': l2, '주소': s1['h']})
        await f.evaluate("void confirmBox('[검수] 지울까요?','시험 내용','지우기')"); await pg.wait_for_timeout(350); o1 = await f.evaluate("document.querySelectorAll('.modal').length"); s2 = await S(pg); cb = await f.evaluate("[...document.querySelectorAll('.modal [data-r]')].map(b=>b.innerText.trim())")
        await back(pg, 500); o2 = await f.evaluate("document.querySelectorAll('.modal').length"); s3 = await S(pg)
        await f.evaluate("void confirmBox('[검수] 지울까요?','시험 내용','지우기')"); await pg.wait_for_timeout(350); await f.tap('.modal [data-r=no]'); await pg.wait_for_timeout(400); o3 = await f.evaluate("document.querySelectorAll('.modal').length"); s4 = await S(pg); await back(pg, 600); s5 = await S(pg)
        check('K22 예전 화면의 물음 창: "취소" 단추가 있고 뒤로가기로 그 창만 닫힌다. 취소로 닫은 뒤 뒤로 한 번이면 이전 화면', o1 == 1 and 'fmodal' in s2['ov'] and '취소' in cb and o2 == 0 and s3['h'] == '#/f/tasks' and o3 == 0 and not s4['top'] and s5['h'] == '#/home' and alive(pg), {'열림': o1, '단추': cb, '뒤로 뒤': [o2, s3['h']], '취소 뒤': [o3, s4['top']], '마지막': s5['h']})
        await nav(pg, '#/f/tasks', 900); f = frame_of(pg)
        await pg.evaluate("openCC()"); await pg.wait_for_timeout(500); c1 = await f.evaluate("!!document.querySelector('.modal #ccOk')"); await back(pg, 500); c2 = await f.evaluate("!!document.querySelector('.modal')"); s6 = await S(pg)
        await f.tap('#bell'); await pg.wait_for_timeout(400); b1 = await f.evaluate("!document.querySelector('#notiPanel').hidden"); await back(pg, 500); b2 = await f.evaluate("!document.querySelector('#notiPanel').hidden"); s7 = await S(pg)
        check('K23 화면 설정(내 메뉴 고치기) 창과 알림 창: 뒤로가기로 그 창만 닫힌다', c1 and not c2 and s6['h'] == '#/f/tasks' and b1 and not b2 and s7['h'] == '#/f/tasks' and not s7['ov'], {'설정': [c1, c2], '알림': [b1, b2], '주소': s7['h']})
        await f.evaluate("openTask(1)"); await pg.wait_for_timeout(400); await f.evaluate("void confirmBox('[검수] 겹친 창','내용','확인')"); await pg.wait_for_timeout(350)
        await back(pg, 500); z1 = await f.evaluate("[!!document.querySelector('.drawer'),document.querySelectorAll('.modal').length]"); await back(pg, 600); z2 = await f.evaluate("[!!document.querySelector('.drawer'),document.querySelectorAll('.modal').length]"); s8 = await S(pg); await back(pg, 600); s9 = await S(pg)
        check('K24 예전 화면에서 창이 두 겹일 때: 뒤로 한 번에 위 창, 또 한 번에 아래 창, 그다음에 이전 화면', z1 == [True, 0] and z2 == [False, 0] and s8['h'] == '#/f/tasks' and s9['h'] == '#/home' and not errs, {'뒤로1': z1, '뒤로2': z2, '뒤로3': s9['h'], 'errs': errs[:2]})
        await nav(pg, '#/f/tasks', 900); f = frame_of(pg); await f.evaluate("openTask(1)"); await pg.wait_for_timeout(400); y0 = await S(pg)
        await f.evaluate("(()=>{closeDrawer(true);history.replaceState(null,'','#/partners');route=parse();render()})()"); await pg.wait_for_timeout(700); y1 = await S(pg); yf1 = await pg.evaluate(FH); yd = await f.evaluate("!!document.querySelector('.drawer')")
        await back(pg, 700); y2 = await S(pg); yf2 = await pg.evaluate(FH)
        await f.evaluate("openTask(1)"); await pg.wait_for_timeout(400); await f.tap('.drawer [data-dx]'); await pg.wait_for_timeout(500); y3 = await S(pg); yd3 = await f.evaluate("!!document.querySelector('.drawer')"); await back(pg, 600); y4 = await S(pg)
        check('K24b 예전 화면 상세 창 안의 링크로 다른 기능에 가면 뒤로 한 번에 원래 화면 · 상세 창을 닫기 단추로 닫은 뒤 뒤로 한 번이면 이전 화면', 'fdr' in y0['ov'] and y1['h'] == '#/f/partners' and yf1 == '#/partners' and not yd and not y1['ov'] and not y1['top'] and y2['h'] == '#/f/tasks' and yf2 == '#/tasks' and not yd3 and not y3['top'] and y3['h'] == '#/f/tasks' and y4['h'] == '#/home' and not errs, {'열림': y0['ov'], '링크 뒤': [y1['h'], yf1, y1['ov']], '뒤로': [y2['h'], yf2], '닫기 뒤': [yd3, y3['top']], '마지막': y4['h'], 'errs': errs[:2]})
        await c.close()

        # ── K 대화 보존·빠른 조작·새로 고침 ──
        c, pg, errs, st = await mpage(b)
        await pg.fill('#q', '오늘 뭐 해요?'); await tap(pg, '#goBtn', 1500); n1 = await pg.evaluate(tv.NMSG)
        await tap(pg, '#mbtn'); await tap(pg, '.side a.nav[href="#/c/order"]', 500); await back(pg, 600); n2 = await pg.evaluate(tv.NMSG); s1 = await S(pg)
        check('K25 대화하다가 다른 화면에 다녀와도(뒤로가기) 대화가 그대로 남는다', n1 >= 2 and n2 == n1 and s1['h'] == '#/home', {'말풍선': [n1, n2]})
        await nav(pg, '#/c/order')
        for _ in range(4): await pg.tap('#mbtn'); await pg.wait_for_timeout(70); await pg.tap('.side .sidex'); await pg.wait_for_timeout(70)
        for _ in range(3): await pg.tap('.top [data-act=pal]'); await pg.wait_for_timeout(60); await pg.tap('.palx'); await pg.wait_for_timeout(60)
        await pg.wait_for_timeout(500); v1 = await S(pg); await back(pg); v2 = await S(pg)
        await nav(pg, '#/c/order'); await tap(pg, '.top [data-act=pal]'); await pg.evaluate("palClose();nav('#/cal')"); await pg.wait_for_timeout(500); v3 = await S(pg); await back(pg); v4 = await S(pg)
        await tap(pg, '.top [data-act=pal]'); await pg.evaluate("palClose();setTimeout(()=>nav('#/cal'),1)"); await pg.wait_for_timeout(600); v5 = await S(pg); await back(pg); v6 = await S(pg)
        check('K26 빠르게 열고 닫기를 되풀이해도 기록이 꼬이지 않는다. 닫자마자 이동해도 이동이 취소되지 않는다', not v1['ov'] and not v1['top'] and v1['h'] == '#/c/order' and v2['h'] == '#/home' and v3['h'] == '#/cal' and v4['h'] == '#/c/order' and v5['h'] == '#/cal' and not v5['top'] and v6['h'] == '#/c/order' and not errs, {'되풀이 뒤': v1, '뒤로': v2['h'], '닫자마자 이동': [v3['h'], v4['h']], '닫고 1ms 뒤 이동': [v5['h'], v6['h']], 'errs': errs[:2]})
        await tap(pg, '#mbtn'); await pg.reload(); await pg.wait_for_selector('#app:not([hidden])'); await pg.wait_for_timeout(900); w1 = await S(pg); await tap(pg, '#mbtn'); await back(pg); w2 = await S(pg)
        check('K27 메뉴를 연 채 새로 고침해도 뒤로가기가 그대로 된다(메뉴만 닫힘)', not w1['side'] and not w1['top'] and not w2['side'] and w2['h'] == '#/c/order' and alive(pg), {'새로 고침 뒤': w1, '뒤로 뒤': w2})
        await c.close()

        # ── T 터치 ──
        c, pg, errs, st = await mpage(b); await pg.wait_for_function("Array.isArray(D.menu)", timeout=20000)
        bad = {}; hint = {}; forms = {}; tiny = {}; over = {}; comp = {}
        async def scan(key):
            r = await pg.evaluate(SCAN, 44)
            if r['small']: bad[key] = r['small'][:6]
            if r['hints']: hint[key] = r['hints'][:3]
            if r['forms']: forms[key] = r['forms']
            if r['tiny']: tiny[key] = r['tiny']
            if r['over'] > 1: over[key] = r['over']
        for r_ in ROUTES:
            await nav(pg, r_, 550); await scan(r_)
            cb = await pg.evaluate("(()=>{const c=document.querySelector('#composer');if(!c||getComputedStyle(c).display==='none')return null;const r=c.getBoundingClientRect();return [Math.round(r.bottom),innerHeight]})()")
            if cb and cb[0] > cb[1] + 1: comp[r_] = cb
        await nav(pg, '#/home'); await tap(pg, '#mbtn'); await scan('(왼쪽 메뉴)'); await pg.evaluate("document.querySelector('#side .sscroll').scrollTop=9999"); await pg.wait_for_timeout(150); await scan('(왼쪽 메뉴 아래)'); await tap(pg, '.side .sidex')
        await tap(pg, '.top [data-act=panel]'); await scan('(오른쪽 패널)'); await tap(pg, '.right [data-act=rhide]')
        await tap(pg, '.top [data-act=pal]'); await scan('(찾기 창)'); await tap(pg, '.palx')
        await tap(pg, '#mbtn'); await tap(pg, '.side .me'); await scan('(내 정보 창)'); await tap(pg, '#mm3')
        await tap(pg, '#plusBtn'); await scan('(+ 메뉴)'); await back(pg)
        await pg.fill('#q', '오늘 뭐 해요?'); await tap(pg, '#goBtn', 1500); await scan('(대화 중)')
        check(f'T01 새 화면 {len(ROUTES)}곳과 열린 창 6가지: 누르는 곳이 모두 44px 이상', not bad, bad)
        check('T02 키보드·마우스 전용 말(Ctrl·Esc·Enter·끌어다 놓기)이 휴대폰에 보이지 않는다', not hint, hint)
        check('T03 글 넣는 칸마다 보내기 단추가 있고, 입력 칸 글자는 16px 이상(아이폰이 화면을 확대하지 않음), 옆으로 넘치지 않는다', not forms and not tiny and not over and not errs, {'보내기 없음': forms, '작은 글자': tiny, '넘침': over, 'errs': errs[:2]})
        check('V01 입력창이 모든 화면에서 화면 안에 있다', not comp, comp)
        cm = await pg.evaluate("(()=>{const e=document.querySelector('.cmore');return e?getComputedStyle(e).opacity:'없음'})()")
        check('T04 마우스를 올려야 보이던 단추(대화 정리)가 휴대폰에서는 늘 보인다', cm in ('1', '없음'), cm)
        await c.close()
        c, pg, errs, st = await mpage(b, W=320, H=568); over = {}
        for r_ in ROUTES:
            await nav(pg, r_, 420); o = await pg.evaluate("document.documentElement.scrollWidth-innerWidth")
            if o > 1: over[r_] = o
        await tap(pg, '.top [data-act=pal]'); o = await pg.evaluate("document.documentElement.scrollWidth-innerWidth"); px = await pg.is_visible('.palx')
        check('T05 가장 좁은 휴대폰(320px)에서도 옆으로 넘치지 않고 찾기 창 닫기 단추가 보인다', not over and o <= 1 and px and not errs, {'넘침': over, '찾기 창': o, '닫기': px})
        await c.close()

        # ── V 자판이 올라온 높이 ──
        src = await (await b.new_context()).request.get(ROOT + FILE); html = await src.text()
        check('V02 자판이 올라오면 화면이 줄어들게 알림(안드로이드) · 두 번 누르기 확대 끔', 'interactive-widget=resizes-content' in html and 'html{touch-action:manipulation}' in html, {})
        c, pg, errs, st = await mpage(b); await pg.set_viewport_size({'width': 360, 'height': 330}); await pg.wait_for_timeout(400)
        await tap(pg, '.top [data-act=pal]'); k1 = await pg.evaluate("(()=>{const d=document.querySelector('#pal>div').getBoundingClientRect(),q=document.querySelector('#palq').getBoundingClientRect(),l=document.querySelector('#pall');return {box:[Math.round(d.top),Math.round(d.bottom)],q:[Math.round(q.top),Math.round(q.bottom)],scroll:l.scrollHeight>l.clientHeight,vh:innerHeight,vvh:getComputedStyle(document.documentElement).getPropertyValue('--vvh')}})()"); await tap(pg, '.palx')
        cb = await pg.evaluate("(()=>{const r=document.querySelector('#composer').getBoundingClientRect(),q=document.querySelector('#q').getBoundingClientRect();return [Math.round(q.top),Math.round(r.bottom),innerHeight]})()")
        await pg.evaluate("D.members=[...D.members,...Array.from({length:14},(_,i)=>({name:'[검수] 사람'+i,role:'직원',active:true}))];void pickMe()"); await pg.wait_for_timeout(400)
        dg = await pg.evaluate("(()=>{const d=document.querySelector('.dlg>div'),r=d.getBoundingClientRect();return {box:[Math.round(r.top),Math.round(r.bottom)],scroll:d.scrollHeight>d.clientHeight+1,vh:innerHeight}})()")
        await pg.evaluate("document.querySelector('.dlg>div').scrollTop=99999"); lastv = await pg.evaluate("(()=>{const b=[...document.querySelectorAll('#dlg [data-pm]')].pop().getBoundingClientRect();return b.bottom<=innerHeight+1})()")
        check('V03 자판이 올라온 높이(330px): 찾기 창이 화면 안에서 스크롤되고, 입력창이 화면 안에 있고, 사람이 많은 이름 고르기 창도 화면 안에서 끝까지 스크롤된다', k1['box'][0] >= 0 and k1['box'][1] <= k1['vh'] + 1 and k1['q'][0] >= 0 and k1['scroll'] and k1['vvh'].strip() == '330px' and cb[0] >= 0 and cb[1] <= cb[2] + 1 and dg['box'][0] >= 0 and dg['box'][1] <= dg['vh'] + 1 and dg['scroll'] and lastv and not errs, {'찾기': k1, '입력창': cb, '창': dg, '마지막 이름 보임': lastv, 'errs': errs[:2]})
        await c.close()

        # ── L 틀 안 기능 46개 ──
        c, pg, errs, st = await mpage(b, '#/f/tasks'); f = await wait_frame(pg); await pg.wait_for_function("Array.isArray(D.menu)", timeout=20000)
        keys = await pg.evaluate("D.menu.flatMap(g=>g[1].map(m=>m[0]))"); small = {}; tiny = {}; hints = {}; n = 0; noback = []; twohead = []
        for k in keys:
            await nav(pg, '#/f/' + k, 520); f = frame_of(pg)
            if not f: continue
            try: r = await f.evaluate(SCAN, 40)
            except Exception: continue
            n += 1
            if r['small']: small[k] = r['small'][:4]
            if r['tiny']: tiny[k] = r['tiny'][:3]
            if r['hints']: hints[k] = r['hints'][:2]
            hb = await f.evaluate("(()=>{const b=document.querySelector('#back'),m=document.querySelector('#gwMenu');const v=e=>e&&e.getBoundingClientRect().width>=44;return [v(b),v(m)]})()")
            if not (hb[0] and hb[1]): noback.append(k)
            if await pg.evaluate("(()=>{const t=document.querySelector('.top');return t&&getComputedStyle(t).display!=='none'&&t.getBoundingClientRect().height>0})()"): twohead.append(k)
        ns = sum(len([x for x in v if x[3] != 'button.md-c']) for v in small.values())  # 경영 현황의 9×9 목표판 칸(36×77)은 사용자가 정한 설계라 세지 않는다(누르는 높이는 77px)
        print('INFO 예전 화면 안의 40px보다 작은 누르는 곳:', json.dumps(small, ensure_ascii=False)[:700], flush=True)
        print('INFO 예전 화면 안에 남은 키보드·마우스 말(손대지 않음):', json.dumps(hints, ensure_ascii=False)[:400], flush=True)
        check(f'L01 틀 안 기능 {n}개: 입력 칸 글자 16px 이상(작은 칸 0), 머리줄에 메뉴·뒤로 단추(44px)가 있고 머리줄은 하나, 40px보다 작은 누르는 곳은 4개 이하', n >= 40 and not tiny and not noback and not twohead and ns <= 4, {'연 수': n, '작은 글자 칸': tiny, '단추 없는 화면': noback, '머리줄 둘': twohead, '작은 누르는 곳': ns})
        print('INFO 가짜 자료 때문에 예전 화면에서 나는 오류(틀과 무관한지는 t_v2_1213 S01이 예전 화면 그대로와 견주어 본다):', sorted(set(errs))[:4], flush=True)
        await c.close()

        # ── 아이폰 이름표로 핵심 다시 ──
        c, pg, errs, st = await mpage(b, W=390, H=664, ua=UA_I); await nav(pg, '#/c/order')
        await tap(pg, '#mbtn'); await back(pg); i1 = await S(pg); await tap(pg, '.top [data-act=pal]'); iv = await pg.is_visible('.palx'); await back(pg); i2 = await S(pg); await tap(pg, '#bbtn', 500); i3 = await S(pg)
        check('I01 아이폰 크기·이름표: 메뉴·찾기 창이 뒤로가기로 닫히고, 닫기 단추가 보이고, 머리줄 뒤로 단추로 이전 화면', not i1['side'] and i1['h'] == '#/c/order' and iv and not i2['pal'] and i2['h'] == '#/c/order' and i3['h'] == '#/home' and not errs, {'메뉴': i1, '찾기': i2, '뒤로 단추': i3['h'], 'errs': errs[:2]})
        await c.close()

        # ── D PC는 그대로 ──
        c, pg, errs, st = await mpage(b, W=1440, H=900, touch=False); await nav(pg, '#/c/order')
        hl0 = await pg.evaluate("history.length"); await pg.keyboard.press('Control+k'); await pg.wait_for_timeout(300)
        g = await pg.evaluate("({x:getComputedStyle(document.querySelector('.palx')).display,f:getComputedStyle(document.querySelector('#palf')).display,ft:document.querySelector('#palf').innerText,box:Math.round(document.querySelector('#pal>div').getBoundingClientRect().width),qh:Math.round(document.querySelector('#palq').getBoundingClientRect().height)})")
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(350); d1 = await S(pg)
        await pg.click('.right [data-act=rhide]'); await pg.wait_for_timeout(250); d2 = await S(pg); await pg.click('#rtab'); await pg.wait_for_timeout(250); d3 = await S(pg); hl1 = await pg.evaluate("history.length")
        bx = await pg.evaluate("[getComputedStyle(document.querySelector('#bbtn')).display,getComputedStyle(document.querySelector('.side .sidex')).display]")
        await back(pg); d4 = await S(pg)
        check('D01 PC: 찾기 창은 가운데 상자 그대로(닫기 단추 없음, 키보드 안내 있음, Esc로 닫힘), 뒤로·메뉴 닫기 단추 안 보임, 오른쪽 패널 접기는 기록에 칸을 만들지 않음, 뒤로 한 번에 이전 화면', g['x'] == 'none' and g['f'] != 'none' and 'Esc' in g['ft'] and g['box'] <= 640 and g['qh'] == 56 and not d1['pal'] and not d1['top'] and not d2['ov'] and not d3['ov'] and hl1 == hl0 + 1 and bx == ['none', 'none'] and d4['h'] == '#/home' and not errs, {'찾기 창': g, 'Esc 뒤': d1, '기록 길이': [hl0, hl1], '단추': bx, '뒤로': d4['h'], 'errs': errs[:2]})
        await c.close()
        # 휴대폰에서 "/" 메뉴: 화면 안에 뜨고, 입력 칸을 가리지 않고, 줄마다 손가락으로 누를 만큼 크다
        c, pg, errs, st = await mpage(b, '#/home'); await pg.tap('#q'); await pg.keyboard.type('/'); await pg.wait_for_timeout(400)
        sm = await pg.evaluate("(()=>{const e=document.getElementById('slash'),r=e.getBoundingClientRect(),a=document.getElementById('ask').getBoundingClientRect(),bs=[...e.querySelectorAll('button')].map(b=>Math.round(b.getBoundingClientRect().height));return {hid:e.hidden,in:r.top>=0&&r.bottom<=innerHeight&&r.left>=0&&r.right<=innerWidth,cover:!(r.bottom<=a.top+1||r.top>=a.bottom-1),n:bs.length,minH:Math.min(...bs)}})()")
        await pg.tap('#slash button >> nth=3'); await pg.wait_for_timeout(700); sm2 = await pg.evaluate("({h:location.hash,hid:document.getElementById('slash').hidden,q:document.getElementById('q').value})")
        check('M01 휴대폰에서 입력 칸에 / 를 치면 바로 하기 목록이 화면 안에(입력 칸을 가리지 않고) 뜨고 줄 높이가 44px 이상이다. 눌러서 고르면 그 일이 된다(지금 현황 열림)', sm['hid'] is False and sm['in'] and not sm['cover'] and sm['n'] == 8 and sm['minH'] >= 44 and sm2 == {'h': '#/now', 'hid': True, 'q': ''} and not errs, {'목록': sm, '고른 뒤': sm2, 'errs': errs[:2]})
        await c.close()
        await b.close()
    print(f'TOTAL {sum(R)} / {len(R)}')
asyncio.run(main())
