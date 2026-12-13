# 홍보엔진 "영상 받기" 시험 (2026-12-13). 새 첫 화면 틀 안에서 홍보엔진을 열고, 실제로 영상을 받아 ffprobe·ffmpeg 로 내용을 확인한다.
import asyncio, json, os, subprocess, sys
src = open(os.path.join(os.path.dirname(__file__), 't_v2_1213.py'), encoding='utf-8').read().rsplit('\n', 2)[0]
exec(src)
OUT = '/tmp/mob/vid'; PHOTO = OUT + '/photo.jpg'; BGM = OUT + '/bgm.wav'
def probe(f):
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', f], capture_output=True, text=True).stdout or '{}')
    st = j.get('streams', []); v = [x for x in st if x.get('codec_type') == 'video']; a = [x for x in st if x.get('codec_type') == 'audio']
    dur = float(j.get('format', {}).get('duration') or 0)
    if not dur:  # webm 등 길이가 머리에 없을 때: 끝까지 읽어 잰다
        r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'null', '-', '-stats'], capture_output=True, text=True).stderr
    return {'dur': dur, 'v': (v[0]['codec_name'], v[0]['width'], v[0]['height']) if v else None, 'a': a[0]['codec_name'] if a else None, 'size': os.path.getsize(f)}
def gray(f, t):
    return subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', f, '-frames:v', '1', '-vf', 'scale=54:96,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
async def video_main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--autoplay-policy=no-user-gesture-required'])
        c, pg, errs, st = await page(b, 1440, 1000)
        async def photos(route): await route.fulfill(status=200, content_type='application/json', headers={'access-control-allow-origin': '*'}, body=json.dumps({'total': 1, 'rows': [{'id': 7, 'kind': '매장', 'store': None, 'item': '', 'bucket': 'gw-photos', 'path': 'qa/photo.jpg', 'thumb': 'qa/photo.jpg', 'people': False, 'use_ok': True}]}))
        async def img(route): await route.fulfill(status=200, content_type='image/jpeg', headers={'access-control-allow-origin': '*'}, body=open(PHOTO, 'rb').read())
        await c.route('**/rest/v1/rpc/gw_photos_list*', photos); await c.route('**/storage/v1/object/public/**', img)
        await go(pg, '#/f/promo', 2500); f = frame_of(pg)
        await f.wait_for_selector('[data-prp]', timeout=20000)
        d0 = await f.evaluate("[document.getElementById('prVd').disabled,document.getElementById('prDl').disabled,[...document.querySelectorAll('[data-prs]')].map(b=>b.innerText+':'+b.getAttribute('aria-checked')).join(' ')]")
        await f.click('[data-prp]'); await f.fill('#prT', '[검수] 이번 주 위스키 특가'); await f.fill('#prS', '2병 사면 전용 잔을 드려요'); await f.fill('#prP', '39,900원'); await f.click('[data-prf=st]'); await f.wait_for_timeout(900)
        d1 = await f.evaluate("[document.getElementById('prVd').disabled,document.getElementById('prC').width,document.getElementById('prC').height]")
        check('V01 홍보엔진에 "영상 받기"와 길이 6·10·15초, 배경음악 칸이 있다. 사진을 고르기 전에는 못 누르고, 고르면 눌린다', d0[0] is True and d0[1] is True and d0[2] == '6초:true 10초:false 15초:false' and d1[0] is False and d1[1:] == [1080, 1920] and await f.locator('#prBg').count() == 1, {'전': d0, '후': d1})
        async with pg.expect_download(timeout=60000) as di: await f.click('#prVd')
        dl = await di.value; f1 = OUT + '/v1_' + dl.suggested_filename; await dl.save_as(f1); info1 = await f.evaluate("document.getElementById('prVi').innerText"); pr = probe(f1)
        check('V02 스토리 모양 6초 영상을 실제로 받는다(1080×1920, 5.5~7초, 100KB 이상, 소리 없음). 화면에 길이·크기·형식을 적는다', pr['v'] and pr['v'][1:] == (1080, 1920) and 5.5 <= pr['dur'] <= 7.0 and pr['size'] > 100_000 and pr['a'] is None and '영상 6초' in info1 and '1080×1920' in info1 and dl.suggested_filename.startswith('고래홍보_영상_'), {'파일': dl.suggested_filename, **pr, '화면': info1})
        g0, g1, g2 = gray(f1, 0.15), gray(f1, 1.9), gray(f1, 5.2); low = lambda g: g[54 * 60:]  # 아래 3분의 1쯤(글이 놓이는 곳)
        dif = lambda x, y: sum(abs(a - b) for a, b in zip(x, y)) / max(1, len(x))
        spread = max(g2) - min(g2) if g2 else 0
        check('V03 영상 안에서 움직인다: 처음에는 사진만 보이고 2초쯤 글이 떠오른 뒤에도 화면이 천천히 다가온다(검은 화면이 아님)', len(g0) == 54 * 96 and dif(low(g0), low(g1)) > 6 and dif(g1, g2) > 0.4 and spread > 60, {'처음↔2초(글 자리)': round(dif(low(g0), low(g1)), 1), '2초↔5초(전체)': round(dif(g1, g2), 2), '밝기 폭': spread})
        badge = await f.evaluate("(()=>{const c=document.getElementById('prC'),d=c.getContext('2d').getImageData(0,0,c.width,c.height).data,W=c.width;let x0=1e9,x1=-1,y0=1e9,y1=-1;for(let i=0;i<d.length;i+=4){if(d[i]===31&&d[i+1]===30&&d[i+2]===29){const p=i/4,x=p%W,y=(p-x)/W;if(x<x0)x0=x;if(x>x1)x1=x;if(y<y0)y0=y;if(y>y1)y1=y}}let white=0;if(x1>0)for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){const i=(y*W+x)*4;if(d[i]>235&&d[i+1]>235&&d[i+2]>235)white++}return {box:[x0,y0,x1-x0,y1-y0],white}})()")
        check('V06 홍보 이미지의 가격 배지 글자가 보인다(어두운 배지 위 흰 글자. 전에는 바탕과 글자가 같은 색이라 안 보였음)', badge['box'][2] > 150 and badge['white'] > 300, badge)
        await f.click('[data-prs="10"]'); await f.click('[data-prf=sq]'); await f.set_input_files('#prBg', BGM); await f.wait_for_timeout(700)
        async with pg.expect_download(timeout=80000) as di: await f.click('#prVd')
        dl2 = await di.value; f2 = OUT + '/v2_' + dl2.suggested_filename; await dl2.save_as(f2); info2 = await f.evaluate("document.getElementById('prVi').innerText"); pr2 = probe(f2)
        check('V04 정사각 10초 + 배경음악: 1080×1080, 9.5~11초, 소리 줄기가 들어 있다', pr2['v'] and pr2['v'][1:] == (1080, 1080) and 9.5 <= pr2['dur'] <= 11.0 and pr2['a'] is not None and '배경음악 포함' in info2, {'파일': dl2.suggested_filename, **pr2, '화면': info2})
        await f.click('[data-prf=pop]'); await f.wait_for_timeout(500)
        dis = await f.evaluate("document.getElementById('prVd').disabled")
        async with pg.expect_download(timeout=30000) as di: await f.click('#prDl')
        dl3 = await di.value
        check('V05 인쇄용(POP) 모양에서는 영상 단추가 꺼지고, 이미지 받기는 예전대로 된다. 화면 오류 없음', dis is True and dl3.suggested_filename.endswith('.png') and not errs, {'영상 단추 꺼짐': dis, '이미지': dl3.suggested_filename, 'errs': errs[:2]})
        await c.close()
        c, pg, errs, st = await page(b, 1440, 1000)
        await c.route('**/rest/v1/rpc/gw_photos_list*', photos); await c.route('**/storage/v1/object/public/**', img)
        await pg.evaluate("sessionStorage.setItem('gw_promo_seed',JSON.stringify({title:'[검수] 비 오는 날엔 정종',sub:'우산 쓰고 오시면 어묵탕이 기다려요'}))")
        await go(pg, '#/f/promo', 2500); f = frame_of(pg); await f.wait_for_selector('#prC', timeout=20000); await f.wait_for_timeout(1500)
        sv = await f.evaluate("({t:document.getElementById('prT').value,s:document.getElementById('prS').value,vd:document.getElementById('prVd').disabled,dl:document.getElementById('prDl').disabled,pick:[...document.querySelectorAll('[data-prp]')].map(b=>b.getAttribute('aria-pressed')).join(),w:document.getElementById('prC').width,seed:sessionStorage.getItem('gw_promo_seed'),toast:(document.getElementById('toast')||{}).innerText||''})")
        async with pg.expect_download(timeout=30000) as di: await f.click('#prDl')
        d7 = await di.value
        check('V07 고래가 써 준 문구를 넘겨받으면: 제목·설명이 채워지고 가장 최근 사진이 골라져 있어 바로 이미지·영상을 받을 수 있다(넘겨받은 문구는 한 번만 쓰고 지움)', sv['t'] == '[검수] 비 오는 날엔 정종' and sv['s'] == '우산 쓰고 오시면 어묵탕이 기다려요' and not sv['vd'] and not sv['dl'] and sv['pick'] == 'true' and sv['w'] == 1080 and sv['seed'] is None and d7.suggested_filename.endswith('.png') and not errs, {k: sv[k] for k in ('t', 's', 'vd', 'pick', 'seed')})
        await c.close()
        # ── AI 영상(영상 AI 연결): 서버 함수 gw-video 를 흉내 내는 가짜 응답으로 화면 쪽 흐름을 끝까지 확인한다 ──
        AIV = {'ready': False, 'used': 0, 'max': 5, 'calls': [], 'seq': [], 'file': OUT + '/ai_sq.mp4'}
        async def aiv(route):
            cors = {'access-control-allow-origin': '*', 'access-control-allow-headers': '*'}
            if route.request.method == 'OPTIONS': return await route.fulfill(status=200, headers=cors, body='ok')
            body = json.loads(route.request.post_data or '{}'); AIV['calls'].append(body); do = body.get('do')
            J = lambda o: route.fulfill(status=200, content_type='application/json', headers=cors, body=json.dumps(o))
            if do == 'info': return await J({'ok': True, 'ready': AIV['ready'], 'why': '' if AIV['ready'] else 'nokey', 'model': 'gen4_turbo', 'per': 5, 'max': AIV['max'], 'used': AIV['used'], 'month': {'n': AIV['used'], 'credits': AIV['used'] * 25}})
            if do == 'start': AIV['used'] += 1; return await J({'ok': True, 'id': '11111111-2222-3333-4444-000000000001', 'credits': 25, 'used': AIV['used'], 'max': AIV['max']})
            if do == 'status': return await J(AIV['seq'].pop(0) if AIV['seq'] else {'ok': True, 'state': 'done', 'progress': None, 'why': ''})
            if do == 'file': return await route.fulfill(status=200, content_type='video/mp4', headers=cors, body=open(AIV['file'], 'rb').read())
            return await J({'ok': False, 'why': '모르는 요청이에요'})
        c, pg, errs, st = await page(b, 1440, 1000)
        await c.route('**/rest/v1/rpc/gw_photos_list*', photos); await c.route('**/storage/v1/object/public/**', img); await c.route('**/functions/v1/gw-video', aiv)
        await go(pg, '#/f/promo', 2500); f = frame_of(pg); await f.wait_for_selector('[data-prp]', timeout=20000)
        await f.click('[data-prp]'); await f.fill('#prT', '[검수] 생맥주가 살아 있다'); await f.fill('#prS', '거품까지 움직이는 영상'); await f.wait_for_timeout(1200)
        a8 = await f.evaluate("({dis:document.getElementById('prAi').disabled,t:document.getElementById('prAiI').innerText,vd:document.getElementById('prVd').disabled})")
        check('V08 영상 AI 키가 없으면: "AI 영상 만들기" 단추가 꺼져 있고 까닭을 적는다. 시작 요청은 안 나가고, 무료 "영상 받기"는 그대로 켜져 있다', a8['dis'] is True and '키가 아직 등록되지 않았어요' in a8['t'] and a8['vd'] is False and [x.get('do') for x in AIV['calls']] == ['info'], {**a8, '요청': [x.get('do') for x in AIV['calls']]})
        AIV['ready'] = True; AIV['calls'].clear(); await f.evaluate("PRA.poll=250;prAiInfo()"); await f.wait_for_timeout(900)
        a9 = await f.evaluate("({dis:document.getElementById('prAi').disabled,t:document.getElementById('prAiI').innerText})")
        await f.click('#prAi'); await f.wait_for_selector('.modal [data-r=ok]', timeout=5000)
        m9 = await f.evaluate("document.querySelector('.modal').innerText"); await f.click('.modal [data-r=no]'); await f.wait_for_timeout(400)
        check('V09 키가 있으면: 단추가 켜지고 값(5초 25크레딧·약 0.25달러)과 오늘 쓴 수를 미리 적는다. 누르면 값과 걸리는 시간을 다시 묻고, 취소하면 아무것도 안 보낸다', a9['dis'] is False and '25크레딧' in a9['t'] and '0.25달러' in a9['t'] and '오늘 0/5개' in a9['t'] and '25크레딧 쓰고 만들기' in m9 and '1~3분' in m9 and 'start' not in [x.get('do') for x in AIV['calls']], {'안내': a9['t'], '확인 창': m9[:120], '요청': [x.get('do') for x in AIV['calls']]})
        AIV['calls'].clear(); AIV['seq'] = [{'ok': True, 'state': 'wait', 'progress': None, 'why': ''}, {'ok': True, 'state': 'run', 'progress': 0.5, 'why': ''}]
        await f.click('#prAi'); await f.wait_for_selector('.modal input', timeout=5000); await f.fill('.modal input', '거품이 천천히 올라온다')
        async with pg.expect_download(timeout=90000) as di: await f.click('.modal [data-r=ok]')
        dA = await di.value; fA = OUT + '/ai_' + dA.suggested_filename; await dA.save_as(fA); await f.wait_for_timeout(900)
        iA = await f.evaluate("({t:document.getElementById('prAiI').innerText,dis:document.getElementById('prAi').disabled,vd:document.getElementById('prVd').disabled})"); prA = probe(fA)
        stA = next((x for x in AIV['calls'] if x.get('do') == 'start'), {}); order = [x.get('do') for x in AIV['calls']]
        import base64
        open(OUT + '/ai_sent.jpg', 'wb').write(base64.b64decode(stA.get('image', ',').split(',', 1)[1] or b'')); sent = probe(OUT + '/ai_sent.jpg')
        check('V10 만들기를 누르면: 글자 없는 사진(정사각 960×960 JPEG)·5초·모양·움직임 설명을 보내고, 될 때까지 상태를 묻고, 다 되면 영상을 받아 온다', stA.get('image', '').startswith('data:image/jpeg;base64,') and sent['v'] and sent['v'][1:] == (960, 960) and stA.get('seconds') == 5 and stA.get('ratio') == '960:960' and stA.get('prompt', '').startswith('거품이 천천히 올라온다') and '글자나 로고는 새로 만들지 않는다' in stA.get('prompt', '') and order[:1] == ['start'] and order.count('status') == 3 and order.index('file') > order.index('status') and order[-1] == 'info', {'보낸 사진': sent['v'], '초': stA.get('seconds'), '모양': stA.get('ratio'), '설명': stA.get('prompt'), '요청 순서': order})
        def rgb(fpath, t): return subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', fpath, '-frames:v', '1', '-vf', 'scale=108:108', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'], capture_output=True).stdout
        fr1 = rgb(fA, 1.5); px = lambda d, x, y: tuple(d[(y * 108 + x) * 3:(y * 108 + x) * 3 + 3]); top = px(fr1, 80, 60) if len(fr1) == 108 * 108 * 3 else (0, 0, 0)
        white = sum(1 for y in range(60, 108) for x in range(0, 108) if all(v > 215 for v in px(fr1, x, y))) if len(fr1) == 108 * 108 * 3 else 0
        fr0 = rgb(fA, 0.2); moved = sum(abs(a - b2) for a, b2 in zip(fr0[:108 * 40 * 3], fr1[:108 * 40 * 3])) / (108 * 40 * 3) if len(fr0) == len(fr1) and fr1 else 0
        check('V11 받은 AI 영상 위에 우리 문구를 얹은 파일을 실제로 받는다: 1080×1080, 바탕은 영상 AI가 준 영상(파란 화면·움직이는 상자), 아래쪽에 흰 글자, 화면에 쓴 크레딧을 적는다', dA.suggested_filename.startswith('고래홍보_AI영상_인스타_') and prA['v'] and prA['v'][1:] == (1080, 1080) and 1.6 <= prA['dur'] <= 3.2 and top[2] > 130 and top[0] < 90 and white > 40 and moved > 1.0 and '25크레딧 씀' in iA['t'] and 'AI 영상 2초' in iA['t'] and '오늘 1/5개' in iA['t'] and iA['dis'] is False and iA['vd'] is False and not errs, {'파일': dA.suggested_filename, **prA, '위쪽 색': top, '아래 흰 점': white, '위쪽 움직임': round(moved, 1), '화면': iA['t'], 'errs': errs[:2]})
        AIV['calls'].clear(); AIV['seq'] = [{'ok': True, 'state': 'fail', 'progress': None, 'why': '사진이 심사에서 걸렸어요'}]; AIV['file'] = OUT + '/ai_st.mp4'
        await f.click('[data-prf=st]'); await f.wait_for_timeout(700); await f.click('#prAi'); await f.wait_for_selector('.modal [data-r=ok]', timeout=5000); await f.click('.modal [data-r=ok]'); await f.wait_for_timeout(2500)
        iF = await f.evaluate("({t:document.getElementById('prAiI').innerText,dis:document.getElementById('prAi').disabled,vd:document.getElementById('prVd').disabled})"); stF = next((x for x in AIV['calls'] if x.get('do') == 'start'), {})
        open(OUT + '/ai_sent2.jpg', 'wb').write(base64.b64decode(stF.get('image', ',').split(',', 1)[1] or b'')); sent2 = probe(OUT + '/ai_sent2.jpg')
        check('V12 스토리 모양은 세로(720×1280)로 보낸다. 영상 AI가 실패하면 까닭을 화면에 남기고(꾸며낸 영상 없음) 단추가 다시 켜진다', stF.get('ratio') == '720:1280' and sent2['v'] and sent2['v'][1:] == (720, 1280) and '만들지 못했어요' in iF['t'] and '심사에서 걸렸어요' in iF['t'] and 'file' not in [x.get('do') for x in AIV['calls']] and iF['dis'] is False and iF['vd'] is False, {'보낸 사진': sent2['v'], '모양': stF.get('ratio'), '화면': iF['t'], '요청': [x.get('do') for x in AIV['calls']]})
        AIV['used'] = 5; await f.evaluate("PRA.msg='';prAiInfo()"); await f.wait_for_timeout(800)
        iM = await f.evaluate("({t:document.getElementById('prAiI').innerText,dis:document.getElementById('prAi').disabled})")
        await f.click('[data-prf=pop]'); await f.wait_for_timeout(400); AIV['used'] = 0; await f.evaluate("prAiInfo()"); await f.wait_for_timeout(800); iP = await f.evaluate("document.getElementById('prAi').disabled")
        check('V13 하루 한도를 다 쓰면 단추가 꺼지고 그렇게 적는다. 인쇄용(POP) 모양에서도 꺼진다', iM['dis'] is True and '한도 5개를 다 썼어요' in iM['t'] and iP is True and not errs, {**iM, 'POP에서 꺼짐': iP, 'errs': errs[:2]})
        await c.close()
        # ── 사진 여러 장 영상 ──
        c, pg, errs, st = await page(b, 1440, 1000)
        rows3 = [{'id': i, 'kind': '매장', 'store': None, 'item': '', 'bucket': 'gw-photos', 'path': f'qa/m{i}.jpg', 'thumb': f'qa/m{i}.jpg', 'people': False, 'use_ok': True, 'at': '2026-12-13T00:00:00Z'} for i in (1, 2, 3)]
        async def photos3(route): await route.fulfill(status=200, content_type='application/json', headers={'access-control-allow-origin': '*'}, body=json.dumps({'total': 3, 'rows': rows3}))
        async def img3(route):
            u = route.request.url; fpath = OUT + ('/p2.jpg' if 'm2.jpg' in u else '/p3.jpg' if 'm3.jpg' in u else '/photo.jpg')
            await route.fulfill(status=200, content_type='image/jpeg', headers={'access-control-allow-origin': '*'}, body=open(fpath, 'rb').read())
        await c.route('**/rest/v1/rpc/gw_photos_list*', photos3); await c.route('**/storage/v1/object/public/**', img3)
        await go(pg, '#/f/promo', 2500); f = frame_of(pg); await f.wait_for_selector('[data-prp]', timeout=20000)
        await f.click('[data-prp="1"]'); await f.check('#prMulti'); await f.click('[data-prp="2"]'); await f.click('[data-prp="3"]'); await f.fill('#prT', '[검수] 세 장 이어 붙이기'); await f.wait_for_timeout(900)
        mk = await f.evaluate("[...document.querySelectorAll('[data-prp]')].map(b=>b.getAttribute('aria-pressed')+':'+(b.querySelector('[data-prn]').hidden?'':b.querySelector('[data-prn]').textContent)).join(' ')")
        async with pg.expect_download(timeout=60000) as di: await f.click('#prVd')
        dM = await di.value; fM = OUT + '/multi_' + dM.suggested_filename; await dM.save_as(fM); iM2 = await f.evaluate("document.getElementById('prVi').innerText"); prM = probe(fM)
        def rgbm(fpath, t): return subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', fpath, '-frames:v', '1', '-vf', 'scale=54:54', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'], capture_output=True).stdout
        def topc(d): return tuple(d[(8 * 54 + 27) * 3:(8 * 54 + 27) * 3 + 3]) if len(d) == 54 * 54 * 3 else (0, 0, 0)
        c1, c2, c3 = topc(rgbm(fM, 0.8)), topc(rgbm(fM, 3.0)), topc(rgbm(fM, 5.2))
        check('V14 사진 여러 장 영상: 1번에서 "여러 장 고르기"를 켜고 3장을 누르면 순서 번호(1·2·3)가 붙고, 6초 영상에 고른 순서대로 이어진다(가운데는 빨강 사진, 끝은 초록 사진). 화면에 "사진 3장"을 적는다', mk == 'true:1 true:2 true:3' and prM['v'] and prM['v'][1:] == (1080, 1080) and 5.5 <= prM['dur'] <= 7.0 and c2[0] > 140 and c2[1] < 90 and c3[1] > 110 and c3[0] < 90 and c1 != c2 and '사진 3장' in iM2 and not errs, {'표시': mk, **prM, '0.8초': c1, '3초': c2, '5.2초': c3, '화면': iM2, 'errs': errs[:2]})
        await f.click('[data-prp="2"]'); await f.wait_for_timeout(300); mk2 = await f.evaluate("[...document.querySelectorAll('[data-prp]')].map(b=>b.getAttribute('aria-pressed')+':'+(b.querySelector('[data-prn]').hidden?'':b.querySelector('[data-prn]').textContent)).join(' ')")
        await f.uncheck('#prMulti'); await f.wait_for_timeout(300); mk3 = await f.evaluate("[...document.querySelectorAll('[data-prp]')].map(b=>b.getAttribute('aria-pressed')+':'+(b.querySelector('[data-prn]').hidden?'':b.querySelector('[data-prn]').textContent)).join(' ')")
        check('V15 고른 사진을 다시 누르면 빠지고 번호가 당겨진다. "여러 장 고르기"를 끄면 첫 장 하나만 남는다(예전처럼 한 장 영상)', mk2 == 'true:1 false: true:2' and mk3 == 'true: false: false:' and not errs, {'하나 뺀 뒤': mk2, '끈 뒤': mk3})
        # ── 세 모양 한꺼번에(zip) ──
        await f.fill('#prS', '세 모양을 한 번에 받아요'); await f.wait_for_timeout(400)
        async with pg.expect_download(timeout=60000) as di: await f.click('#prAll')
        dZ = await di.value; fZ = OUT + '/' + dZ.suggested_filename; await dZ.save_as(fZ)
        import zipfile, struct
        zf = zipfile.ZipFile(fZ); bad = zf.testzip(); names = zf.namelist(); dims = {}
        for nm in names:
            d = zf.read(nm); dims[nm] = struct.unpack('>II', d[16:24]) if d[:8] == b'\x89PNG\r\n\x1a\n' else None
        keepfmt = await f.evaluate("[PR.fmt,document.getElementById('prC').width,document.getElementById('prAll').disabled]")
        check('V16 "세 모양 한꺼번에": 정사각(1080×1080)·스토리(1080×1920)·매장 POP(1240×1754) PNG 세 장이 든 zip 한 파일을 받는다. 파일이 깨지지 않았고(검사값 일치) 한글 이름 그대로이며, 받은 뒤 화면은 고르던 모양 그대로다', dZ.suggested_filename.startswith('고래홍보_세모양_') and dZ.suggested_filename.endswith('.zip') and bad is None and sorted(dims.values()) == [(1080, 1080), (1080, 1920), (1240, 1754)] and all(n.startswith('고래홍보_') and n.endswith('.png') for n in names) and keepfmt[2] is False and not errs, {'파일': dZ.suggested_filename, '안에 든 것': {k: list(v) if v else None for k, v in dims.items()}, '깨진 파일': bad, '받은 뒤': keepfmt, 'errs': errs[:2]})
        # ── 기본 배경음악(고래웨어가 그 자리에서 만드는 소리) ──
        b0 = await f.evaluate("[...document.querySelectorAll('[data-prb]')].map(b=>b.innerText.trim()+':'+b.getAttribute('aria-checked')).join(' | ')")
        await f.click('[data-prf=sq]'); await f.click('[data-prs="6"]'); await f.click('[data-prb=up]'); await f.wait_for_timeout(400)
        async with pg.expect_download(timeout=60000) as di: await f.click('#prVd')
        dB = await di.value; fB = OUT + '/bgm_' + dB.suggested_filename; await dB.save_as(fB); iB = await f.evaluate("document.getElementById('prVi').innerText"); prB = probe(fB)
        vol = subprocess.run(['ffmpeg', '-v', 'info', '-i', fB, '-af', 'volumedetect', '-vn', '-f', 'null', '-'], capture_output=True, text=True).stderr
        import re as _re
        mv = _re.search(r'mean_volume:\s*(-?[\d.]+) dB', vol); mx = _re.search(r'max_volume:\s*(-?[\d.]+) dB', vol); mean = float(mv.group(1)) if mv else -99.0; peak = float(mx.group(1)) if mx else -99.0
        await f.click('[data-prb=""]'); await f.wait_for_timeout(200)
        check('V17 기본 배경음악: "없음·잔잔한·경쾌한"에서 고르면 파일 없이도 소리가 든 영상을 받는다(소리 줄기가 있고 조용하지 않음: 평균 -45dB보다 큼, 최대 0dB 이하로 깨지지 않음)', b0 == '없음:true | 잔잔한 기본 음악:false | 경쾌한 기본 음악:false' and prB['v'] and prB['a'] is not None and 5.5 <= prB['dur'] <= 7.2 and mean > -45 and peak <= 0.0 and '배경음악 포함' in iB and not errs, {'고르기': b0, **prB, '평균 dB': mean, '최대 dB': peak, '화면': iB, 'errs': errs[:2]})
        # ── AI로 문구 받기(상황을 적으면 문구 세 개를 받아 고른다) ──
        aiq = []; pg.on('request', lambda r: aiq.append(json.loads(r.post_data or '{}').get('q', '')) if '/functions/v1/gw-gorae' in r.url and r.method == 'POST' else None)
        pl = await f.evaluate("document.body.innerText.includes('AI 홍보 문구 자동 쓰기')")
        await f.click('#prAiC'); await f.wait_for_timeout(300); n0 = len(aiq)
        await f.fill('#prSit', '[검수] 비 오는 날 따뜻한 정종'); await f.click('#prAiC'); await f.wait_for_selector('[data-prc]', timeout=15000)
        ch = await f.evaluate("[...document.querySelectorAll('[data-prc]')].map(b=>b.innerText.replace(/\\s+/g,' ').trim())")
        await f.click('[data-prc="1"]'); await f.wait_for_timeout(500)
        cv = await f.evaluate("({t:document.getElementById('prT').value,s:document.getElementById('prS').value,tc:document.getElementById('prTc').innerText,info:document.getElementById('prAiCI').innerText,btn:document.getElementById('prAiC').disabled})")
        q18 = next((x for x in aiq if '[검수] 비 오는 날 따뜻한 정종' in x), '')
        check('V18 "AI로 문구 받기": 상황을 안 적으면 보내지 않는다. 적고 누르면 그 상황과 "지어내지 말 것" 조건이 AI에게 가고, 받은 "제목 | 설명" 줄이 고르는 단추로 뜬다. 누르면 제목·설명 칸에 들어간다(별표·따옴표는 떼고). "개발 예정" 안내는 없어졌다', pl is False and n0 == 0 and '지어내지 말 것' in q18 and '제목 | 설명' in q18 and len(ch) >= 2 and cv['t'] == '빗소리와 생맥주 한 잔' and len(cv['s']) > 3 and cv['tc'].startswith(str(len(cv['t']))) and '확인해 주세요' in cv['info'] and cv['btn'] is False and not errs, {'상황 없이 누름': n0, '고르는 단추': ch, '넣은 뒤': cv, 'errs': errs[:2]})
        wx0 = await f.evaluate("document.getElementById('prWx').hidden"); await c.close()
        # ── 오늘 날씨 넣기(새 첫 화면이 날씨를 받아 둔 때만 보임) ──
        c, pg, errs, st = await page(b, 1440, 1000, wx='rain')
        await c.route('**/rest/v1/rpc/gw_photos_list*', photos); await c.route('**/storage/v1/object/public/**', img)
        await pg.wait_for_timeout(1500); await go(pg, '#/f/promo', 2500); f = frame_of(pg); await f.wait_for_selector('#prAiC', timeout=20000)
        wx1 = await f.evaluate("document.getElementById('prWx').hidden"); await f.click('#prWx'); await f.wait_for_timeout(300); sit = await f.input_value('#prSit')
        await f.click('#prAiC'); await f.wait_for_selector('[data-prc]', timeout=15000); nchoice = await f.evaluate("document.querySelectorAll('[data-prc]').length")
        check('V19 "오늘 날씨 넣기": 날씨를 못 받은 때는 단추가 안 보이고, 받은 때는 누르면 상황 칸에 오늘 날씨(기온·날씨)가 들어가 바로 AI 문구를 받을 수 있다', wx0 is True and wx1 is False and '날씨:' in sit and '도' in sit and '비' in sit and nchoice >= 2 and not errs, {'날씨 없을 때 숨김': wx0, '있을 때 숨김': wx1, '상황 칸': sit, '고르는 단추': nchoice, 'errs': errs[:2]})
        # ── 목소리 넣기(AI 목소리): 서버 함수 gw-tts 를 흉내 낸 답(1.5초 소리)으로 화면 쪽 흐름을 끝까지 확인한다 ──
        import math, base64, struct
        pcm = b''.join(struct.pack('<h', int(12000 * math.sin(2 * math.pi * 440 * i / 24000))) for i in range(36000)); ttsq = []
        async def tts(route):
            ttsq.append(json.loads(route.request.post_data or '{}'))
            await route.fulfill(status=200, content_type='application/json', headers={'access-control-allow-origin': '*'}, body=json.dumps({'ok': True, 'rate': 24000, 'pcm16': base64.b64encode(pcm).decode(), 'seconds': 1.5, 'voice': 'Kore', 'used': 1, 'max': 30}))
        await c.route('**/functions/v1/gw-tts', tts)
        await f.click('[data-prp]'); await f.fill('#prT', '[검수] 목소리 시험'); await f.fill('#prS', '비 오는 날 한 잔'); await f.click('[data-prf=sq]'); await f.click('[data-prs="6"]'); await f.click('[data-prb=""]'); await f.wait_for_timeout(500)
        v0 = await f.evaluate("document.getElementById('prVo').innerText+'|'+document.getElementById('prVoS').innerText")
        await f.click('#prVo'); await f.wait_for_function("document.getElementById('prVo')&&document.getElementById('prVo').innerText.includes('빼기')", timeout=15000)
        v1 = await f.evaluate("document.getElementById('prVoS').innerText")
        async with pg.expect_download(timeout=60000) as di: await f.click('#prVd')
        dV = await di.value; fV = OUT + '/voice_' + dV.suggested_filename; await dV.save_as(fV); prV = probe(fV)
        volv = subprocess.run(['ffmpeg', '-v', 'info', '-i', fV, '-af', 'volumedetect', '-vn', '-f', 'null', '-'], capture_output=True, text=True).stderr
        mvv = _re.search(r'mean_volume:\s*(-?[\d.]+) dB', volv); meanv = float(mvv.group(1)) if mvv else -99.0
        await f.click('#prVo'); await f.wait_for_timeout(600); v2 = await f.evaluate("document.getElementById('prVo').innerText")
        check('V20 "문구를 목소리로 넣기": 문구를 서버에 보내 받은 목소리가 영상의 소리 줄기로 들어간다(배경음악 없이도 소리가 있고 조용하지 않음). 다시 누르면 빠진다', '목소리로 넣기' in v0 and len(ttsq) == 1 and ttsq[0].get('do') == 'say' and '목소리 시험' in ttsq[0].get('text', '') and '1.5초' in v1 and prV['a'] is not None and meanv > -45 and '목소리로 넣기' in v2, {'전': v0[:40], '보낸 것': ttsq[:1], '뒤': v1[:40], '영상': prV, '평균 소리': meanv, '뺀 뒤': v2})
        # ── 날씨 문구에서 "세 모양 바로 받기"로 넘어온 경우 ──
        await f.evaluate("sessionStorage.setItem('gw_promo_seed',JSON.stringify({title:'[검수] 바로 받기',sub:'세 모양 자동',auto:'zip'}))")
        async with pg.expect_download(timeout=60000) as di: await f.evaluate("promo()")
        dZ = await di.value; zt = await f.input_value('#prT')
        check('V21 날씨 문구에서 "세 모양 바로 받기"로 넘어오면 문구와 사진을 넣고, 더 누르지 않아도 세 모양 zip 한 파일을 받는다', dZ.suggested_filename.startswith('고래홍보_세모양_') and dZ.suggested_filename.endswith('.zip') and zt == '[검수] 바로 받기', {'파일': dZ.suggested_filename, '제목': zt})
        await b.close()
    print(f'TOTAL {sum(R)} / {len(R)}')
asyncio.run(video_main())
