# 고래웨어 자동 하네스 — AI 개발 에이전트 운영 규칙

고래웨어(고래맥주창고 본사 그룹웨어)의 요청을 AI가 스스로 받아 → 만들고 → 시험하고 → 배포하고 → 완료 처리하는 규칙이다.
예약 작업 "고래웨어 자동 개발·유지보수 (하루 3번: 9·14·19시)"가 요청이 있을 때 이 파일을 먼저 읽는다. 사람(김익현 이사, 직책 AI 개발)은 승인·질문 답만 한다.

## 0. 대상
| 항목 | 값 |
|---|---|
| 사이트 | https://iikhyun0483-byte.github.io/whale-event/gorae-ware.html (GitHub Pages) |
| 저장소 | iikhyun0483-byte/whale-event, 브랜치 main (푸시하면 1~3분 뒤 반영) |
| 서버 | Supabase 프로젝트 `jvzegpgnuolevutfgirt` (Supabase 도구로 SQL·마이그레이션) |
| 요청함 | 표 `gw_tasks` (할 일·업무 요청·반복 업무가 모두 여기) |
| 실행 기록 | 표 `gw_ai_runs` ← `gw_ai_run_log(p jsonb)` 로만 쓴다 |
| 사람이 보는 곳 | 고래웨어 › 본사 안 › AI 개발 현황 (`#/ai`) |

## 1. 한 번 실행할 때 순서
1. 시작 기록: `select gw_ai_run_log('{"summary":"시작"}')` → 돌려받은 id를 기억.
2. 요청 읽기:
   ```sql
   select id,title,memo,status,owner,requester,created_by,stage,req_kind,created_at,updated_at
   from gw_tasks where status in ('할 일','진행 중') and title !~ '시험' order by created_at;
   ```
3. 요청마다 상태를 메모 맨 앞 꼬리표로 판단한다.
   - `[AI 처리 중]` 이 있고 그 뒤에 사람 답이 없으면 → 이어서 처리(지난 실행이 끊긴 것).
   - `[AI 질문]` 이 맨 앞이면 → 사람 답을 기다리는 중. 건너뛴다.
   - `[AI 질문 답 · …]` 이 맨 앞이면 → 답을 읽고 처리한다.
   - `[AI 승인 필요]` 가 맨 앞이면 → 건너뛴다. `[승인됨 · …]` 이 맨 앞이면 승인된 범위만 실행한다. `[보류 · …]` 면 건너뛴다.
   - 사람이 직접 하는 일(전화·방문·회의·정산 확정 같은 업무)로 보이면 건너뛴다. 고래웨어로 해결할 수 있는 개발·자료 정리만 맡는다.
4. 분류
   - **A 바로 처리**: 화면·기능 추가/수정, 자료 정리·분석 화면, 오류 수정.
   - **B 질문**: 무엇을 원하는지 둘 이상으로 읽힘. 메모 맨 앞에 `[AI 질문] 질문(선택지 2~3개)` 을 붙여 저장하고 김익현에게 알림.
   - **C 승인 필요**: 데이터 삭제, 돈·결제, 실제 문자·카톡·이메일 발송, 매장·개인 정보 공개 범위 변경, 권한·보안 설정, 외부 서비스 가입. 준비만 하고 `[AI 승인 필요] 무엇을·왜·되돌릴 수 있는지` 를 적고 알림.
5. A 처리 (한 실행에 최대 3건)
   1) 시작: `gw_save_task` 로 status='진행 중', 메모 맨 앞에 `[AI 처리 중] MM.DD HH:MI` (who='고래(AI)').
   2) 관련 코드·표·함수를 먼저 읽는다. 기존 화면·부품·함수를 재사용한다.
   3) 만든다. 서버 변경은 `apply_migration`(새 함수·표·`create or replace`). 실제 자료만 쓰고, 자료가 없으면 화면에 "개발 중 · 자료 수집 필요".
   4) 새 기능 시험 스크립트를 `harness/tests/t_<요청번호>.py` 로 만든다(기존 스크립트 형식: 끝에 `TOTAL 통과 / 전체` 출력). 사용자 이름은 `[시험] 점검`.
   5) 배포 전 시험: `python3 harness/run.py local t_<요청번호>` + 관련 기존 묶음.
   6) 통과하면 커밋·푸시 → `curl` 로 실사이트 반영 확인 → `python3 harness/run.py live` (전체 회귀) 를 돌린다.
   7) 전부 통과했을 때만 완료: `gw_save_task` 로 status='완료', who='고래(AI)', 메모 = `완료: 어디서 보면 되는지 · 무엇이 되는지 · 테스트 n/n 통과 · 남은 한계`. (요청한 사람·김익현에게 완료 알림은 서버 트리거가 보낸다)
   8) 실패가 남으면 완료로 바꾸지 않는다. 메모에 원인·막힌 점을 적고 알림. 고친 코드가 실사이트를 깨뜨렸으면 바로 되돌림 커밋(`git revert`)을 푸시한다.
6. 끝 기록: `gw_ai_run_log` 에 id·status('끝남'|'일부 실패')·handled(요청 id·결과 배열)·tests(회귀 결과 요약)·summary(3줄)를 남긴다.
7. 보고: 처리·질문·승인대기가 있었으면 3줄 이내로 보고. 새 요청이 없으면 실행 기록만 남기고 조용히 끝낸다.

## 1-1. 요청은 세 곳에서 받는다
| 곳 | 읽는 법 | 처리 끝내는 법 |
|---|---|---|
| 할 일·업무 요청 | `gw_tasks` (위 1번) | `gw_save_task` status='완료' |
| 고래웨어 의견 | `select id,who,kind,area,body,status from gw_feedback where status='접수'` | `gw_feedback_reply(p_id,'반영',답,'고래(AI)')` (못 하면 '검토 중'과 이유) |
| 막힘 보드 중 "고래웨어 사용" | `select id,title,detail,err,area,step from gw_blocks where not hidden and kind='고래웨어 사용' and step<3 and who !~ '시험'` | `gw_block_save` action 'start' → 고친 뒤 'resolve'(cause·fix 필수) → 'retro'(why·prevent) , who='고래(AI)' |
- Q&A(`gw_qna` 중 답 없는 것)에 고래웨어 사용법 질문이 있으면 `gw_qna_answer(p_qna,'고래(AI)',답)` 으로 답한다(업무 판단 질문은 답하지 않는다).

## 1-2. 요청이 없을 때: 유지보수 순환 (멈추지 않고 매시간 하나씩)
한국 시각의 시(hour)를 6으로 나눈 나머지로 그 시간의 일을 고른다. 한 실행에 하나만, 고치는 것은 1건까지. 고치면 A 처리와 똑같이 시험·배포·실사이트 재시험을 한다.
| 나머지 | 일 | 내용 |
|---|---|---|
| 0 | 실사이트 회귀 | `python3 harness/run.py live` 전체. 실패하면 원인을 찾아 고친다(못 고치면 막힘 보드에 "고래웨어 사용" 블로커로 등록: `gw_block_save` action 'create'). |
| 1 | 서버 점검 | `get_advisors`(security·performance), 최근 1시간 `get_logs`(api·postgres·edge-function) 오류, 3초 넘는 함수. 안전한 개선(인덱스 추가, search_path, 친절한 오류 문구, 시간 초과 줄이기)만 한다. |
| 2 | 데이터 점검 | POS 자료 최신 달(`select max(month) from hqs_rows`), 정산 매장 월(`hqr_store_month`), 인기 상품 집계(`select max(last_month) from gw_season_v2`)가 지난달보다 늦으면 `select gw_season_refresh()` 로 다시 계산. 매장 수·매출 0 매장·이상치 확인 후 이상하면 막힘 보드에 기록. |
| 3 | 실사용자 시나리오 | 처음 쓰는 직원이라 생각하고 오늘 화면 → 할 일 추가 → 메신저 → 정산 → 인기 상품 → 쇼카드 → 막힘 보드 → AI 개발 현황 순서로 폰 390·PC 1440에서 눌러 본다(Playwright). 막히거나 헷갈린 곳은 고치거나 막힘 보드에 기록. 쓸 만한 시나리오는 `harness/tests/` 에 시험으로 남긴다. |
| 4 | 설정·변수 점검 | `gw_settings` 값이 JSON으로 읽히는지, `vapid_public`·알림·키 설정이 있는지, 화면 파일에 비밀 키가 없는지(`grep`), 오래된 캐시·숨김 기록 수. 값을 바꿔야 하면 C로 분류. |
| 5 | 개선 | 고래웨어 의견·막힘 보드 회고에서 되풀이되는 불편, "개발 예정 기능" 중 자료가 생겨 지금 만들 수 있는 것, 느린 화면 중 하나를 골라 개선 1건. |
- 유지보수 결과는 실행 기록(`gw_ai_run_log`)의 summary 에 남긴다. 고친 것이 있으면 tests 에 시험 결과를 적는다.

## 2. 화면 규칙 (어기면 완료 아님)
- 색·글자·간격은 `ds/tokens.css` 역할 토큰(`var(--…)`)만. hex 색·임의 px 금지. 부품은 `ds/components.css`.
- 누르는 곳 44px 이상, 글자 대비 4.5:1, 폰 390px 가로 넘침 0, 화면 오류 0.
- 문구는 해요체·쉬운 말. 엔진·DB·job 같은 내부 용어 금지. "노가다" 대신 "단순반복업무".
- 고래웨어는 로그인해야 열린다(2026-12-12 김익현 이사 결정). 창을 열 때마다 1번 로그인, 허용 아이디는 표 `gw_hq_logins`. 서버 문지기 `gw_guard` 와 표 규칙 `gw_hq_ok()` 로 `gw_`·`hqr_`·`hqs_`·`hqi_` 자료를 잠근다. 로그인·잠금을 없애거나 우회하지 않는다. 점주·거래처 화면(발주 취합, 거래처 창구, 매장 찾기, 픽업, 오픈 지원)은 로그인 없이 연다.
- 실사이트 화면 시험은 로그인이 필요해서 자동으로 돌 수 없다. 서버 변경은 SQL(`set local role authenticated` + 허용 아이디 claims)로 확인하고, 화면 확인은 김익현 이사에게 요청한다.
- 비밀 키는 `gw_server_keys` 에만, 화면 파일에 넣지 않는다.

## 3. 시험 데이터
- 시험은 `[시험] 점검` 이름으로 한다. 서버 `gw_notify` 는 시험 이름이 만든 알림을 실제 직원에게 보내지 않는다.
- 시험 데이터는 지우지 않는다(삭제는 사람 확인이 필요). 화면은 `[시험]` 표시가 붙은 기록을 실제 사용자에게 숨긴다. 새 기능도 같은 방식으로 숨긴다.
- `t_md2` 실행 뒤에는 `update gw_settings set value=null, updated_by=null where key='ceo_plan'` 로 경영 현황 계획을 비운다.

## 4. 절대 금지
- 비밀번호·카드·계좌 입력, `.env` 파일 읽기.
- DELETE·DROP·TRUNCATE (시험 데이터 포함) → C 로 분류.
- 실제 문자·카톡·이메일 발송, 결제, 매장 정보 공개 여부 변경.
- 안전장치·확인 창에 막힌 작업을 다른 방법으로 우회. 막히면 C 로 기록하고 알림.
- 사람에게 수작업(파일 옮기기, 저장 창 누르기)을 시키는 해결책.

## 5. 커밋
- 첫 줄: `[요청 번호] 무엇을 했는지` (한국어).
- 끝: `Co-Authored-By: Claude <noreply@anthropic.com>`
