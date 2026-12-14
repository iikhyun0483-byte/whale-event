# 16차(2026-12-13) 시험: 주문 이상 표시 · 아침 한 장 · 지역 날씨 홍보 · 에이전트 성과 · 환율 시세 · 사업자 상태 · 세 모양 바로 받기 · 주변 상권.
# 가짜 서버 답만 쓰고 운영 서버에는 아무것도 보내지 않는다. 서버 함수 자체는 실제 자료로 따로 확인했다(docs/gorae-ware-v2-evidence.md 19장).
# 사용: python3 harness/tests/t_16cha1213.py http://127.0.0.1:8790/
import asyncio, json, os, sys
src = open(os.path.join(os.path.dirname(__file__), 't_v2_1213.py'), encoding='utf-8').read().rsplit('\n', 2)[0]
exec(src)
R.clear()
FL = {'at': '12.13 20:37', 'checked': 38, 'rule': '[검수] 규칙 글', 'flags': [
    {'kind': 'big_total', 'event': '[검수] 12월 행사', 'store': '[검수] 강릉점', 'why': '주문 수량 50개 · 이 행사 보통(가운데 값) 6.5개의 7.7배', 'when': '12.05 20:43'},
    {'kind': 'same_twice', 'event': '[검수] 수량 취합', 'store': '[검수] 세종점', 'why': '같은 매장이 같은 내용의 주문을 2번 넣음', 'when': '12.10 20:24'}]}
MO = {'day': TD, 'dow': '월', 'since': '지난 토·일', 'at': '07:00', 'in': {'tasks_new': 3, 'tasks_done': 2, 'event_orders': 4, 'event_qty': 31, 'messages': 5, 'feedback': 1},
      'due_today': [{'id': 1, 'title': '[검수] 오늘 마감 일', 'owner': ME}], 'due_today_n': 1, 'late': [{'id': 2, 'title': '[검수] 늦은 일', 'owner': '', 'days': 3}], 'late_n': 1, 'stale_n': 2, 'no_owner_n': 1,
      'events': [{'title': '[검수] 본사 회의', 'time': '10:00', 'place': '회의실'}], 'inbox_wait': 1, 'order_flags': 2}
WR = {'at': '12.13 21:05', 'age_min': 3, 'src': '[검수] 날씨 출처', 'rule': '[검수] 날씨 규칙', 'regions': [
    {'cell': '38,129', 'region': '[검수] 강원', 'kind': '비', 'has': True, 't': 6, 'mx': 7, 'mn': 6, 'rain12': 17.1, 'n': 2, 'stores': ['[검수] 강릉점', '[검수] 속초점']},
    {'cell': '37.5,127', 'region': '[검수] 서울', 'kind': '', 'has': True, 't': 5, 'mx': 6, 'mn': 4, 'rain12': 0, 'n': 8, 'stores': ['[검수] %d호점' % i for i in range(1, 9)]},
    {'cell': '37.5,126.5', 'region': '[검수] 인천', 'kind': '', 'has': False, 't': None, 'mx': None, 'mn': None, 'rain12': None, 'n': 1, 'stores': ['[검수] 인천점']}]}
AK = {'total': 3, 'd7': 3, 'd30': 3, 'avg_min': 4.5, 'sum_min_30d': 14, 'by_agent': [{'agent': 'AI · [검수] 듀엣', 'n': 3, 'avg_min': 4.5, 'last': '12.13 21:00'}], 'recent': [], 'baseline': {'rows': 0, 'avg_min': None}}
FXL = {'usd': 1323.7, 'eur': 1428.1, 'jpy': 818.8, 'gbp': 1710.34, 'cny': 198.29, 'quote_at': '12.13 12:30', 'quote_age_min': 4, 'fetched_at': '12.13 12:34', 'fetched_age_min': 1, 'src': '야후 파이낸스'}
BZ = {'no': '123-45-67890', 'found': True, 'state': '계속사업자', 'tax_type': '부가가치세 일반과세자', 'closed_on': '', 'src': '국세청', 'at': '12.13 21:00'}
async def main16():
    async with async_playwright() as p:
        P = os.environ.get('HTTPS_PROXY') if '127.0.0.1' not in ROOT else None
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'] + ([f'--proxy-server={P}', '--proxy-bypass-list=127.0.0.1'] if P else []))
        RPC = {'gw_order_flags': FL, 'gw_morning': MO, 'gw_wx_regions': WR, 'gw_kpi_agent': AK, 'gw_fx_live': FXL, 'gw_biz_status': BZ}
        # ── 고래 AI 에이전트 화면 ──
        c, pg, errs, st = await page(b, 1440, 900, path='#/agent/manage', st={'rpc': dict(RPC)}, wx=True, fx=True); await pg.wait_for_timeout(1500)
        a = await pg.evaluate("({all:document.querySelector('#view').innerText,h:(document.querySelector('#view .h h2')||{}).innerText||'',p:!!document.querySelector('#view .h p'),k:(document.querySelector('#agk')||{}).innerText||''})")
        check('N01 고래 AI 에이전트 화면에서 "말로 시키면…" 문구가 없어졌다(제목은 그대로, 맡길 수 있는 일 목록도 그대로)', a['h'] == '고래 AI 에이전트' and '말로 시키면' not in a['all'] and '혼자 실행하는 일은 없어요' not in a['all'] and not a['p'] and '맡길 수 있는 일' in a['all'], {'제목': a['h'], '설명 줄': a['p']})
        check('N02 에이전트가 끝낸 일이 서버 기록대로 쌓여 보인다(누적·에이전트별 건수·평균 시간, 기준선이 없으면 없다고 적음)', '누적 3건' in a['k'] and 'AI · [검수] 듀엣' in a['k'] and '끝낸 일 3건' in a['k'] and '평균 4.5분' in a['k'] and '기준선이 아직 없어요' in a['k'], a['k'][:200])
        # ── 환율 시세 ──
        fxs = await pg.evaluate("({w:(document.querySelector('#fxWhen')||{}).innerText||'',n:(document.querySelector('#fxNote')||{}).innerText||'',t:(document.querySelector('#fx')||{}).innerText||''})")
        check('N03 환율 칸: 서버가 받아 둔 시세가 있으면 그 값과 시세 시각·출처를 적고, 기준환율(유럽중앙은행)도 같이 적는다', '12.13 12:30 시세' in fxs['w'] and '1,323.7원' in fxs['t'] and '818.8원' in fxs['t'] and '야후 파이낸스' in fxs['n'] and '참고용' in fxs['n'] and '유럽중앙은행' in fxs['n'], fxs)
        await pg.click('#fxBig'); await pg.wait_for_timeout(300); await pg.fill('#fbA', '1,200'); await pg.wait_for_timeout(200); r1 = await pg.evaluate("document.querySelector('#fbR').innerText")
        await pg.select_option('#fbC', 'jpy'); await pg.wait_for_timeout(200); r2 = await pg.evaluate("document.querySelector('#fbR').innerText"); big = await pg.evaluate("({n:document.querySelectorAll('.dlg .fxbig>div').length,t:document.querySelector('.dlg').innerText})")
        await pg.click('#fbX'); await pg.wait_for_timeout(200); closed = await pg.evaluate("!document.querySelector('.dlg')"); wl = await pg.evaluate("[...document.querySelectorAll('#right .wxl a')].map(a=>a.getAttribute('href'))")
        check('N03b 오른쪽 카드 크게 열기: 환율은 큰 창에서 5개 통화와 금액 계산(받은 시세로 곱한 값, 엔은 100엔 기준), 날씨 칸에는 지역 날씨 바로 가기', big['n'] == 5 and '1,200 미국 달러 = 1,588,440원' in r1 and '1,200 일본 엔 = 9,826원' in r2 and '12.13 12:30 시세' in big['t'] and closed and '#/wxpromo' in wl, {'달러': r1, '엔': r2, '닫힘': closed, '날씨 칸': wl})
        # ── 지금 현황: 살펴볼 행사 주문 ──
        await go(pg, '#/now', 1500)
        f1 = await pg.evaluate("({t:(document.querySelector('#nowFlag')||{}).innerText||'',rows:document.querySelectorAll('#nowFlag .arow').length,links:[...document.querySelectorAll('#nowFlag a')].map(a=>a.getAttribute('href'))})")
        check('N04 지금 현황에 "살펴볼 행사 주문": 서버가 고른 주문을 매장·행사·이유·주문 시각과 함께 보여 주고 주문 화면으로 간다', '· 2건' in f1['t'] and f1['rows'] == 2 and '[검수] 강릉점' in f1['t'] and '7.7배' in f1['t'] and '2번 넣음' in f1['t'] and f1['links'] == ['#/c/event', '#/c/event'] and '틀린 주문이라는 뜻은 아니에요' in f1['t'] and not errs, {**f1, 'errs': errs[:2]})
        ov = await pg.evaluate(OVER); await c.close()
        c, pg, errs, st = await page(b, 390, 844, path='#/now', st={'rpc': {**RPC, 'gw_order_flags': {**FL, 'flags': []}}}); await pg.wait_for_timeout(1800)
        f2 = await pg.evaluate("(document.querySelector('#nowFlag')||{}).innerText||''"); ov2 = await pg.evaluate(OVER)
        check('N05 이상한 주문이 없으면 없다고 적고 확인한 건수를 보여 준다(가짜 숫자 없음). 휴대폰 폭에서 옆으로 넘치지 않는다', '평소와 크게 다른 주문이 없어요' in f2 and '38건' in f2 and ov2[0] <= ov2[1] + 1 and ov[0] <= ov[1] + 1, {'글': f2[:80], '폭': ov2})
        await c.close()
        # ── 아침 한 장 ──
        c, pg, errs, st = await page(b, 1440, 900, st={'rpc': dict(RPC)}); await pg.wait_for_timeout(900)
        bl = await pg.evaluate("[...document.querySelectorAll('.sub1 a')].map(a=>a.getAttribute('href'))")
        await pg.fill('#q', '아침 한 장 보여줘'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(1500)
        m1 = await pg.evaluate("({h:location.hash,t:document.querySelector('#view').innerText,tiles:[...document.querySelectorAll('#mornIn b')].map(b=>b.innerText).join(','),more:[...document.querySelectorAll('#mornMore a')].map(a=>a.getAttribute('href')+':'+a.querySelector('b').innerText)})")
        check('N06 "아침 한 장 보여줘"라고 하면 AI를 부르지 않고 아침 한 장이 열린다. 첫 화면 인사 아래에도 바로 가기가 있다', m1['h'] == '#/morning' and len(st['asks']) == 0 and '#/morning' in bl and 'gw_morning' in [x[0] for x in st.get('rpcb', [])], {'주소': m1['h'], 'AI 부름': len(st['asks']), '바로 가기': bl})
        check('N07 아침 한 장: 서버가 센 값 그대로(들어온 것 6칸, 오늘 마감, 기한 지난 일과 며칠 지났는지, 오늘 일정, 살펴볼 주문·AI 제안)', m1['tiles'] == '3,2,4,31,5,1' and '지난 토·일 들어온 것' in m1['t'] and '[검수] 오늘 마감 일' in m1['t'] and '3일 지남' in m1['t'] and '담당 없음' in m1['t'] and '[검수] 본사 회의' in m1['t'] and '10:00 · 회의실' in m1['t'] and m1['more'] == ['#/now:2', '#/agent:1'] and not errs, {'칸': m1['tiles'], '아래': m1['more'], 'errs': errs[:2]})
        # ── 사업자 상태(국세청) ──
        await go(pg, '#/home', 500); n0 = len(st['asks'])
        await pg.fill('#q', '사업자 123-45-67890 상태 알려줘'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(1500)
        bz = await pg.evaluate("[...document.querySelectorAll('#view .msg.in .txt')].map(e=>e.innerText).pop()||''"); sent = [x[1] for x in st.get('rpcb', []) if x[0] == 'gw_biz_status']
        check('N08 "사업자 123-45-67890 상태"라고 하면 AI를 부르지 않고 국세청 조회 값으로 답한다(번호는 숫자 10자리만 서버로)', len(st['asks']) == n0 and '계속사업자' in bz and '123-45-67890' in bz and '부가가치세 일반과세자' in bz and sent == [{'p_no': '1234567890'}], {'답': bz[:90], '보낸 것': sent})
        await c.close()
        # ── 지역 날씨 홍보 ──
        c, pg, errs, st = await page(b, 390, 844, path='#/wxpromo', st={'rpc': dict(RPC)}); await pg.wait_for_timeout(1800)
        w1 = await pg.evaluate("({hot:(document.querySelector('#wxrHot')||{}).innerText||'',calm:(document.querySelector('#wxrCalm')||{}).innerText||'',all:document.querySelector('#view').innerText,btn:document.querySelectorAll('[data-act=wxrcopy]').length})"); ov3 = await pg.evaluate(OVER)
        check('N09 지역 날씨 홍보: 비·눈·더위·추위인 지역을 위에 모으고(매장 수·기온·비 양), 날씨를 못 받은 지역은 못 받았다고 적는다. 휴대폰에서 넘치지 않는다', '지역 1곳 · 매장 2곳' in w1['hot'] and '[검수] 강원 · 비' in w1['hot'] and '17.1mm' in w1['hot'] and '[검수] 서울 · 특별한 날씨 없음' in w1['calm'] and '외 2곳' in w1['calm'] and '받지 못한 지역 1곳' in w1['all'] and '[검수] 인천' in w1['all'] and w1['btn'] == 2 and ov3[0] <= ov3[1] + 1 and not errs, {'위': w1['hot'][:90], '폭': ov3, 'errs': errs[:2]})
        await pg.click('#wxrHot [data-act=wxrcopy]'); await pg.wait_for_timeout(1600)
        ask = json.dumps(st['asks'][-1], ensure_ascii=False) if st['asks'] else ''; h2 = await pg.evaluate("location.hash")
        check('N10 "문구 받기"를 누르면 그 지역 이름·매장·받은 날씨 값(기온·비 양·받은 시각)을 그대로 넣어 AI에게 묻는다(지어낸 값 없음)', len(st['asks']) == 1 and '[검수] 강원' in ask and '[검수] 강릉점' in ask and '지금 6도' in ask and '12시간 비 17.1mm' in ask and '12.13 21:05 받음' in ask and h2 in ('#/home', ''), {'물음': ask[:200], '주소': h2})
        await c.close()
        # ── 날씨 문구 답 → 세 모양 바로 받기 ──
        c, pg, errs, st = await page(b, 1440, 900, wx='rain'); await pg.wait_for_timeout(1200)
        await pg.evaluate("ACTS.wxpromo()"); await pg.wait_for_timeout(1800)
        sb = await pg.evaluate("[...document.querySelectorAll('#view .msg [data-act=promoseed][data-auto]')].map(b=>b.innerText.trim()+'|'+b.dataset.auto+'|'+b.dataset.j)")
        await pg.evaluate("(()=>{const o=Storage.prototype.setItem;window.__seed='';Storage.prototype.setItem=function(k,v){if(k==='gw_promo_seed')window.__seed=v;return o.call(this,k,v)}})()")
        if sb: await pg.click('#view .msg [data-act=promoseed][data-auto]'); await pg.wait_for_timeout(700)
        seed = await pg.evaluate("window.__seed"); h3 = await pg.evaluate("location.hash")
        check('N11 날씨 홍보 문구 답 아래 "첫 문구로 세 모양 바로 받기": 첫 문구와 바로 받기 표시를 들고 홍보엔진으로 넘어간다', len(sb) == 1 and '세 모양 바로 받기' in sb[0] and sb[0].endswith('|zip|0') and '"auto":"zip"' in (seed or '') and '"title"' in (seed or '') and h3 == '#/f/promo', {'단추': sb, '씨앗': (seed or '')[:120], '주소': h3})
        await c.close()
        # ── 가끔 멈추던 곳의 원인(틀이 아직 빈 문서일 때 기능 화면으로 가기)을 일부러 만들어 본다 ──
        c, pg, errs, st = await page(b, 390, 844); await pg.wait_for_timeout(1200)
        await pg.evaluate("(()=>{engineUp();nav('#/f/sales')})()"); await pg.wait_for_timeout(4000)
        rs = await pg.evaluate("({h:location.hash,ff:!!document.getElementById('fframe'),fp:(()=>{try{const w=document.getElementById('fframe').contentWindow;return w.location.pathname.split('/').pop()+w.location.hash}catch(e){return ''}})()})")
        check('N14 틀을 미리 불러오는 일과 기능 화면 열기가 겹쳐도(운영 화면 시험이 가끔 멈추던 원인) 주소가 그대로이고 그 기능 화면이 뜬다', rs['h'] == '#/f/sales' and rs['ff'] and rs['fp'] == 'gorae-ware.html#/sales', rs)
        await c.close()
        # ── 외부 에이전트의 홍보물 제안 ──
        seedst = {'rpc': dict(RPC), 'inbox': [{'id': 9, 'agent_name': '[검수] 듀엣', 'tool': 'gw_promo', 'args': {'title': '[검수] 비 오는 날 정종', 'sub': '어묵탕이 기다려요', 'why': '강원 12시간 비 17mm'}, 'note': '', 'status': '대기', 'created_at': TD + 'T00:00:00Z'}]}
        c, pg, errs, st = await page(b, 1440, 900, path='#/agent/manage', st=seedst); await pg.wait_for_timeout(1500)
        ib = await pg.evaluate("(()=>{const r=[...document.querySelectorAll('#view .arow')].find(e=>e.querySelector('[data-act=inboxopen]'));return r?{t:r.innerText,btn:r.querySelector('[data-act=inboxopen]').innerText}:{}})()")
        await pg.evaluate("(()=>{const o=Storage.prototype.setItem;window.__seed='';Storage.prototype.setItem=function(k,v){if(k==='gw_promo_seed')window.__seed=v;return o.call(this,k,v)}})()")
        await pg.click('#view [data-act=inboxopen]'); await pg.wait_for_timeout(900)
        ps = await pg.evaluate("({seed:window.__seed,h:location.hash})"); dec = [x for x in st.get('inbox', []) if x['id'] == 9]
        check('N11b 외부 에이전트가 올린 홍보물 제안: 문구와 이유가 보이고, 사람이 "홍보엔진에서 열기"를 눌러야 그 문구를 들고 홍보엔진이 열린다(제안은 완료로 바뀜)', '홍보물 제안' in ib.get('t', '') and '[검수] 비 오는 날 정종 | 어묵탕이 기다려요' in ib.get('t', '') and '강원 12시간 비 17mm' in ib.get('t', '') and ib.get('btn') == '홍보엔진에서 열기' and '"title":"[검수] 비 오는 날 정종"' in (ps['seed'] or '') and ps['h'] == '#/f/promo' and dec and dec[0]['status'] == '완료' and not errs, {'줄': ib, '씨앗': (ps['seed'] or '')[:90], '주소': ps['h'], '상태': dec[0]['status'] if dec else None, 'errs': errs[:2]})
        await c.close()
        # ── 기능 화면(예전 화면): 성과의 에이전트 칸, 매장 지도의 주변 상권 ──
        c, pg, errs, st = await page(b, 1440, 900, path='#/f/kpi', st={'rpc': {**RPC, 'gw_area_shops': {'store': '[검수] 가산점', 'radius': 300, 'total': 451, 'read': 451, 'pubs': 17, 'by_big': [['음식', 138]], 'by_mid': [['한식', 56], ['주점', 17]], 'src': '[검수] 상권 출처', 'at': '12.13 21:00'}}}, engine=True)
        await pg.wait_for_selector('#fframe'); await pg.wait_for_timeout(3500); f = frame_of(pg)
        kp = await f.evaluate("({ag:(document.getElementById('kpiAg')||{}).innerText||'',view:(document.getElementById('view')||{}).innerText.length})") if f else {}
        check('N12 성과 화면(도입 전·후 비교)에 에이전트가 끝낸 일이 서버 기록대로 붙는다. 성과 자료를 못 받은 때는 붙이지 않는다', ('누적 3건' in kp.get('ag', '') and 'AI · [검수] 듀엣 3건' in kp.get('ag', '')) or (kp.get('ag', '') == '' and kp.get('view', 0) > 0), kp)
        ar = await f.evaluate("""(async()=>{if(typeof popHtml!=='function')return {no:1};const d=document.createElement('div');d.id='qaPop';try{d.innerHTML=popHtml({id:7,name:'[검수] 가산점',addr:'서울',lat:37.48,lng:126.88,phone:'',hours:''})}catch(e){return {err:String(e)}}document.body.appendChild(d);const a=d.querySelector('[data-area]');if(!a)return {nolink:1};a.click();await new Promise(r=>setTimeout(r,900));return {t:d.innerText,left:!!d.querySelector('[data-area]')}})()""") if f else {}
        sent = [x[1] for x in st.get('rpcb', []) if x[0] == 'gw_area_shops']
        check('N13 매장 지도 말풍선의 "주변 300m 상권 보기": 그 매장 번호로 서버에 묻고, 받은 업소 수·주점 수·업종별 수와 출처를 그 자리에 적는다', '업소 451곳' in ar.get('t', '') and '주점 17곳' in ar.get('t', '') and '한식 56' in ar.get('t', '') and '[검수] 상권 출처' in ar.get('t', '') and ar.get('left') is False and sent == [{'p_store': 7, 'p_radius': 300}], {'화면': ar, '보낸 것': sent})
        await c.close(); await b.close()
    print(f'TOTAL {sum(R)} / {len(R)}')
asyncio.run(main16())
