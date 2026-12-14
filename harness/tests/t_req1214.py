# 요청자·요청 경로 보이기 시험 (2026-12-14, 할 일 7102 관련 김익현 이사 요청: "누가, 어느 루트로 요청했는지 볼 수 있어야").
# 브라우저 없이 돈다: 화면 파일에서 reqFrom·reqLine 함수를 꺼내 node 로 실제 할 일 자료 모양을 넣어 본다. 실사이트(live)면 배포된 파일을 받아 같은 시험을 한다.
import json, os, re, subprocess, sys, urllib.request
ROOT = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8790/'
FILE = 'gorae-ware-next.html'
if ROOT.startswith('http://127.0.0.1'):
    src = open(os.path.join(os.path.dirname(__file__), '..', '..', FILE), encoding='utf-8').read()
else:
    src = urllib.request.urlopen(ROOT + FILE + '?t=' + str(os.getpid()), timeout=30).read().decode('utf-8')
R = []
def check(n, c, v=''):
    R.append(bool(c)); print(('PASS ' if c else 'FAIL ') + n + ('' if c else ' => ' + json.dumps(v, ensure_ascii=False)[:300]))
check('Q01 할 일 자료를 받을 때 요청 경로(src)와 요청한 때(created_at)도 받는다', re.search(r"gw_tasks\?select=[^'&]*\bcreated_at\b[^'&]*\bsrc\b", src))
check('Q02 할 일 줄이 요청자 줄(reqLine)을 쓴다', '${reqLine(t)}' in src and 'function reqLine(' in src and 'function reqFrom(' in src)
JS = r'''
const s=require('fs').readFileSync(0,'utf8');
const grab=n=>{const i=s.indexOf('function '+n+'(');let d=0,j=s.indexOf('{',i);for(let k=j;k<s.length;k++){if(s[k]=='{')d++;else if(s[k]=='}'){d--;if(!d)return s.slice(i,k+1)}}};
const esc=x=>String(x).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
eval(grab('reqFrom'));eval(grab('reqLine'));
const T=[
 ['담당과 요청자가 같아도 요청자가 보이고, 고래 대화에서 넘어온 길이 보인다',{requester:'김익현',owner:'김익현',src:'req',memo:'자료보관함에 ...\n(고래가 직접 처리할 수 없는 일이라 사람에게 넘겼어요)',created_at:'2026-12-14 01:57:02+00'},' · 요청 김익현 · 고래 대화 · 12.14'],
 ['고래가 못 한 일 목록에서 보낸 일은 그 목록과 물어본 화면이 보인다',{requester:'김익현',owner:'김익현',src:'req',memo:'처음 요청: (자료보관함 화면에서 물음) 자료를\n요청한 사람: 김익현\n(고래가 못 한 일 목록에서 보냄)',created_at:'2026-12-14T03:18:58Z'},' · 요청 김익현 · 고래가 못 한 일 목록 · 자료보관함 화면 · 12.14'],
 ['바깥 에이전트가 만든 일',{requester:'AI · Duet',src:'에이전트',memo:'x',created_at:'2026-12-14T04:19:29Z'},' · 요청 AI · Duet · 에이전트 · 12.14'],
 ['반복 업무는 같은 말을 두 번 쓰지 않는다',{requester:'반복 업무',src:'routine:102',memo:'',created_at:'2026-12-13T23:40:09Z'},' · 요청 반복 업무 · 12.14'],
 ['화면에서 직접 넣은 일',{requester:'김익현',src:null,memo:'',created_at:'2026-12-13T10:35:26Z'},' · 요청 김익현 · 직접 넣음 · 12.13'],
 ['카톡방에서 온 일',{requester:'최인식',src:'kakao:본사 임직원전체방 2026-12-11 13:43',memo:'',created_at:'2026-12-10T20:12:47Z'},' · 요청 최인식 · 카톡방 · 12.11'],
 ['메신저에서 온 일',{requester:'손인석',src:'msg:46',memo:'',created_at:'2026-12-10T09:35:33Z'},' · 요청 손인석 · 메신저 · 12.10'],
 ['요청자가 없으면 아무것도 붙이지 않는다',{requester:'',created_by:'',src:null},''],
 ['이름 속 꺾쇠는 글자로만 보이고(화면 깨짐 없음), 날짜가 이상하면 날짜를 뺀다',{requester:'<b>x</b>',src:null,created_at:'bad'},' · 요청 &lt;b&gt;x&lt;/b&gt; · 직접 넣음'],
 ['요청자가 비면 만든 사람으로 보이고, 모르는 경로는 뺀다',{created_by:'손인석',src:'unknown',created_at:null},' · 요청 손인석'],
];
console.log(JSON.stringify(T.map(([n,t,w])=>[n,reqLine(t),w])));
'''
try:
    p = subprocess.run(['node', '-e', JS], input=src, capture_output=True, text=True, timeout=60, env={**os.environ, 'TZ': 'Asia/Seoul'})
    rows = json.loads(p.stdout.strip().splitlines()[-1])
except Exception as e:
    rows = []; check('Q03 node 로 함수 실행', False, str(e)[:200])
for i, (n, got, want) in enumerate(rows):
    check(f'Q{i+3:02d} {n}', got == want, {'나옴': got, '기대': want})
print(f'TOTAL {sum(R)} / {len(R)}')
