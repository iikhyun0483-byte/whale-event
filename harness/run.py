#!/usr/bin/env python3
"""고래웨어 회귀 테스트 묶음 실행기.
사용: python3 harness/run.py [local|live] [테스트이름 ...]
 - local: 저장소 폴더를 127.0.0.1:8790으로 띄워 시험 (배포 전)
 - live : 실사이트(GitHub Pages)에서 시험 (배포 후)
결과: /tmp/gw-harness/report.json, 하나라도 실패하면 종료 코드 1
"""
import subprocess,sys,os,re,json,time,socket,pathlib
ROOT_DIR=pathlib.Path(__file__).resolve().parent.parent
OUT=pathlib.Path('/tmp/gw-harness');OUT.mkdir(parents=True,exist_ok=True);(OUT/'shots').mkdir(exist_ok=True)
LIVE='https://iikhyun0483-byte.github.io/whale-event/'
# 실행 순서: 빠르고 기본적인 것부터. scan은 전체 화면 훑기(오래 걸림)
ALL=['t_push','t_ai','t_color','t_arrow','t_md2','t_trend','t_sms','t_sc','scan']  # t_blk는 지울 수 없는 시험 막힘 기록을 남겨서 필요할 때만
def up():
    s=socket.socket()
    if s.connect_ex(('127.0.0.1',8790))!=0:
        subprocess.Popen([sys.executable,'-m','http.server','8790'],cwd=ROOT_DIR,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True);time.sleep(1.5)
    s.close()
def main():
    mode=sys.argv[1] if len(sys.argv)>1 else 'local';names=sys.argv[2:] or ALL
    url=LIVE if mode=='live' else 'http://127.0.0.1:8790/'
    if mode!='live':up()
    rep=[];bad=0
    for n in names:
        f=ROOT_DIR/'harness'/'tests'/(n+'.py')
        if not f.exists():rep.append({'test':n,'ok':False,'note':'파일 없음'});bad+=1;continue
        t0=time.time()
        try:p=subprocess.run([sys.executable,str(f),url],capture_output=True,text=True,timeout=900);out=p.stdout+p.stderr
        except subprocess.TimeoutExpired:out='시간 초과(15분)'
        m=re.search(r'TOTAL\s+(\d+)\s*/\s*(\d+)',out)
        ok=bool(m) and m.group(1)==m.group(2)
        fails=[l for l in out.splitlines() if l.startswith('FAIL')][:10]
        rep.append({'test':n,'ok':ok,'score':f'{m.group(1)}/{m.group(2)}' if m else None,'sec':round(time.time()-t0),'fails':fails,'tail':out.strip().splitlines()[-3:] if out.strip() else []})
        print(('통과' if ok else '실패'),n,rep[-1]['score'] or '',*fails,sep='  ',flush=True)
        bad+=0 if ok else 1
    (OUT/'report.json').write_text(json.dumps({'mode':mode,'url':url,'at':time.strftime('%Y-%m-%d %H:%M'),'results':rep},ensure_ascii=False,indent=1))
    print(f'합계: {len(rep)-bad}/{len(rep)} 묶음 통과 · 보고서 {OUT/"report.json"}')
    sys.exit(1 if bad else 0)
if __name__=='__main__':main()
