# 로그인 흐름 시험 (2026-12-13): 로그인 화면 → 틀린 비밀번호 → 맞는 비밀번호 → 새로고침 → 로그아웃 → 만료. 서버는 흉내(실제 계정·비밀번호를 쓰지 않는다).
import asyncio, json, os, sys
src = open(os.path.join(os.path.dirname(__file__), 't_v2_1213.py'), encoding='utf-8').read().rsplit('\n', 2)[0]
exec(src)
async def ctx(b, W, H, st, init=''):
    c = await b.new_context(viewport={'width': W, 'height': H})
    await c.add_init_script("localStorage.setItem('gw_me',JSON.stringify('%s'));localStorage.setItem('gw_noengine','true');" % ME + init)
    await c.route('**/*supabase.co/**', make(st)); await c.route('**/cdn.jsdelivr.net/**', lambda r: r.abort()); await c.route('**/api.met.no/**', lambda r: r.abort()); await c.route('**/api.frankfurter.dev/**', lambda r: r.abort())
    async def auth(route):
        u = route.request.url; body = json.loads(route.request.post_data or '{}'); st.setdefault('auth', []).append({'grant': u.split('grant_type=')[1], **{k: v for k, v in body.items() if k != 'password'}, 'pw_len': len(body.get('password', ''))})
        hd = {'access-control-allow-origin': '*'}
        if 'grant_type=password' in u and body.get('password') == 'qa-right-pass' and body.get('email') == 'qa@goraeware.kr':
            return await route.fulfill(status=200, content_type='application/json', headers=hd, body=json.dumps({'access_token': 't1', 'refresh_token': 'r1', 'expires_in': 3600, 'user': {'email': body['email']}}))
        if 'grant_type=refresh_token' in u and st.get('refresh_ok'):
            return await route.fulfill(status=200, content_type='application/json', headers=hd, body=json.dumps({'access_token': 't2', 'refresh_token': 'r2', 'expires_in': 3600, 'user': {'email': 'qa@goraeware.kr'}}))
        await route.fulfill(status=400, content_type='application/json', headers=hd, body=json.dumps({'error': 'invalid_grant', 'error_description': 'Invalid login credentials'}))
    await c.route('**/auth/v1/token**', auth)
    pg = await c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    return c, pg, errs
SEE = "({landing:!document.getElementById('landing').hidden,app:!document.getElementById('app').hidden,err:document.getElementById('lerr').innerText,btn:document.getElementById('lbtn').innerText,dis:document.getElementById('lbtn').disabled,pw:document.getElementById('lpw').value,sess:!!sessionStorage.getItem('gw_sess'),focus:document.activeElement&&document.activeElement.id})"
async def login_main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        st = {}; c, pg, errs = await ctx(b, 1440, 900, st)
        await pg.goto(ROOT + FILE); await pg.wait_for_timeout(1200)
        s0 = await pg.evaluate(SEE); txt = await pg.evaluate("document.getElementById('landing').innerText.replace(/\\s+/g,' ')")
        check('G01 로그인하지 않고 열면 로그인 화면만 보이고(업무 화면 숨김), 아이디 칸에 커서가 가 있다. 자료 요청을 보내지 않는다', s0['landing'] and not s0['app'] and s0['focus'] == 'lid' and '고래주류에이전트' in txt and '고주에' in txt and not st.get('calls') and not s0['sess'], {'화면': s0, '서버 요청': len(st.get('calls', []))})
        await pg.click('#lbtn'); e1 = (await pg.evaluate(SEE))['err']; await pg.fill('#lid', 'qa'); await pg.click('#lbtn'); e2 = (await pg.evaluate(SEE))['err']
        check('G02 아이디나 비밀번호를 비우면 무엇을 적어야 하는지 알려 주고 서버에 보내지 않는다', e1 == '아이디를 적어 주세요.' and e2 == '비밀번호를 적어 주세요.' and not st.get('auth'), [e1, e2])
        await pg.fill('#lpw', 'wrong-pass'); await pg.click('#lbtn'); await pg.wait_for_timeout(900); s3 = await pg.evaluate(SEE)
        check('G03 틀린 비밀번호: "아이디 또는 비밀번호가 맞지 않아요"라고 알리고 업무 화면은 열리지 않는다. 단추는 다시 눌린다', s3['err'] == '아이디 또는 비밀번호가 맞지 않아요.' and s3['landing'] and not s3['app'] and not s3['dis'] and not s3['sess'] and st['auth'][-1]['email'] == 'qa@goraeware.kr', {'화면': s3, '보낸 아이디': st['auth'][-1].get('email')})
        await pg.fill('#lpw', 'qa-right-pass'); await pg.keyboard.press('Enter'); await pg.wait_for_selector('#app:not([hidden])', timeout=20000); await pg.wait_for_timeout(1200); s4 = await pg.evaluate(SEE)
        h1 = await pg.evaluate("(document.querySelector('#view h1')||{}).innerText||''"); url = pg.url
        check('G04 맞는 비밀번호(Enter): 업무 화면이 열리고 인사말이 보인다. 비밀번호 칸은 비워지고, 주소에 아이디·비밀번호가 남지 않는다', s4['app'] and not s4['landing'] and s4['pw'] == '' and s4['sess'] and '무엇을 할까요' in h1 and 'qa-right-pass' not in url and 'qa@' not in url and not errs, {'화면': {k: s4[k] for k in ('app', 'landing', 'pw', 'sess')}, '인사': h1, '주소': url[-40:]})
        tok = await pg.evaluate("JSON.parse(sessionStorage.getItem('gw_sess')||'{}')"); ls = await pg.evaluate("Object.keys(localStorage).filter(k=>/sess|token|pass/i.test(k))")
        check('G05 로그인 표는 이 창(탭)에만 두고 기기에 오래 남기지 않는다. 비밀번호는 어디에도 저장하지 않는다', tok.get('access_token') == 't1' and 'password' not in json.dumps(tok) and ls == [], {'창에 둔 것': sorted(tok.keys()), '기기에 남은 것': ls})
        await pg.reload(); await pg.wait_for_selector('#app:not([hidden])', timeout=20000); await pg.wait_for_timeout(600); n_auth = len(st['auth'])
        check('G06 새로고침해도 다시 로그인하라고 하지 않는다', (await pg.evaluate(SEE))['app'] and n_auth == 2, {'로그인 요청 수': n_auth})
        await pg.click('[data-act=mem]'); await pg.wait_for_selector('#mm2'); await pg.click('#mm2'); await pg.wait_for_timeout(1500); s7 = await pg.evaluate(SEE)
        await pg.go_back(); await pg.wait_for_timeout(800)
        try: s7b = await pg.evaluate(SEE)
        except Exception: s7b = {'app': False, 'landing': True}
        check('G07 로그아웃하면 로그인 화면으로 돌아가고 로그인 표가 지워진다. 뒤로가기를 눌러도 업무 화면이 다시 보이지 않는다', s7['landing'] and not s7['app'] and not s7['sess'] and not s7b.get('app'), {'로그아웃 뒤': {k: s7[k] for k in ('landing', 'app', 'sess')}, '뒤로가기 뒤 업무 화면': s7b.get('app')}); await c.close()
        st = {}; c, pg, errs = await ctx(b, 1440, 900, st, init="if(!sessionStorage.getItem('qa_once')){sessionStorage.setItem('qa_once','1');sessionStorage.setItem('gw_sess',JSON.stringify({access_token:'old',refresh_token:'dead',expires_at:Date.now()+5000,email:'qa@goraeware.kr'}))}")  # 2026-12-14: 연장 실패 시 화면을 새로 여는 동작(3543ad4)이 생겨, 만료된 표는 처음 한 번만 넣는다(매번 넣으면 시험만 끝없이 새로 열림)
        await pg.goto(ROOT + FILE); await pg.wait_for_timeout(3000); s8 = await pg.evaluate(SEE)
        check('G08 로그인 표가 만료됐고 연장도 안 되면 업무 화면을 열지 않고 로그인 화면을 보여 준다', s8['landing'] and not s8['app'] and not s8['sess'] and st['auth'][-1]['grant'].startswith('refresh_token'), {'화면': {k: s8[k] for k in ('landing', 'app', 'sess')}, '연장 시도': st['auth'][-1]['grant'][:13]}); await c.close()
        st = {'refresh_ok': True}; c, pg, errs = await ctx(b, 1440, 900, st, init="if(!sessionStorage.getItem('gw_sess'))sessionStorage.setItem('gw_sess',JSON.stringify({access_token:'old',refresh_token:'r1',expires_at:Date.now()+5000,email:'qa@goraeware.kr'}));")
        await pg.goto(ROOT + FILE); await pg.wait_for_selector('#app:not([hidden])', timeout=20000); t9 = await pg.evaluate("JSON.parse(sessionStorage.getItem('gw_sess')).access_token")
        check('G09 곧 만료될 로그인 표는 스스로 연장하고 바로 업무 화면을 연다', t9 == 't2' and not errs, {'새 표': t9}); await c.close()
        st = {}; c, pg, errs = await ctx(b, 360, 740, st)
        await pg.goto(ROOT + FILE); await pg.wait_for_timeout(1000); ov = await pg.evaluate("[document.documentElement.scrollWidth,innerWidth,Math.round(document.getElementById('lbtn').getBoundingClientRect().height),parseFloat(getComputedStyle(document.getElementById('lid')).fontSize)]")
        await pg.fill('#lid', 'qa@goraeware.kr'); await pg.fill('#lpw', 'qa-right-pass'); await pg.click('#lbtn'); await pg.wait_for_selector('#app:not([hidden])', timeout=20000); await pg.wait_for_timeout(900)
        ov2 = await pg.evaluate("[document.documentElement.scrollWidth,innerWidth]")
        check('G10 휴대폰 폭 360: 로그인 화면이 옆으로 넘치지 않고(단추 44px 이상, 입력 글자 16px 이상), 이메일 전체를 적어도 로그인된다', ov[0] <= ov[1] and ov[2] >= 44 and ov[3] >= 16 and ov2[0] <= ov2[1] and st['auth'][-1]['email'] == 'qa@goraeware.kr' and not errs, {'로그인 화면': ov, '로그인 뒤': ov2}); await c.close()
        await b.close()
    print(f'TOTAL {sum(R)} / {len(R)}')
asyncio.run(login_main())
