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
        await b.close()
    print(f'TOTAL {sum(R)} / {len(R)}')
asyncio.run(video_main())
