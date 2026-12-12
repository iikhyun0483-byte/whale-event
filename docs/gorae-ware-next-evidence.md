# 고래웨어 새 화면: 화면 요소별 디자인 근거

대상 파일: `gorae-ware-next.html` · 확인일 2026.12.12
기본 원칙은 제이콥의 법칙이다. 제이콥의 법칙이 다루지 않는 부분만 다른 원칙으로 채웠다.

## 1. 쓰는 법(UX) 근거

| 화면 요소 | 따른 원칙 | 근거 | 출처 |
|---|---|---|---|
| 3단 화면(왼쪽 메뉴 · 가운데 대화 · 오른쪽 패널) | 제이콥의 법칙 | 사람들은 대부분의 시간을 다른 서비스에서 보내므로 새 서비스도 이미 아는 서비스처럼 움직이기를 기대한다. ChatGPT 캔버스도 채팅 옆에 별도 창을 둔다. | https://www.nngroup.com/videos/jakobs-law-internet-ux/ · https://openai.com/index/introducing-canvas/ |
| 왼쪽 업무 8개, 누르면 그 업무만 | 제이콥의 법칙 | ChatGPT 프로젝트는 사이드바에서 고르고, 그 안의 대화는 프로젝트 맥락을 이어받는다. | https://help.openai.com/en/articles/10169521-chatgpt-projects |
| 맨 아래 입력창 하나 | 제이콥의 법칙 | ChatGPT·Claude·Gemini가 모두 같은 자리에 둔다(직접 관찰, 문서 출처 없음). | 직접 관찰 |
| 왼쪽 위 이름과 얼굴, 세 줄 메뉴 | 제이콥의 법칙 | 닐슨은 로고를 왼쪽 위에 두는 것을 이 법칙을 지킨 예로 든다. | https://jakobnielsenphd.substack.com/p/jakobs-law |
| 기존 기능 46개를 "전체 기능" 뒤로, 끝난 일·연락처 넣기는 접어 둠 | 제이콥의 법칙 + 점진적 공개 | 토스는 홈에서 뺀 서비스를 "전체" 탭에 모은다. 드물게 쓰는 기능을 두 번째 화면으로 미루면 처음 쓰는 사람은 실수가 줄고 숙련자는 훑는 시간이 준다. | https://toss.im/tossfeed/article/new-home · https://www.nngroup.com/articles/progressive-disclosure/ |
| 고래가 업무를 나누고 빈칸을 채움 | 테슬러의 법칙 | 줄일 수 없는 복잡함은 사용자 대신 시스템이 떠안는다. | https://www.fastcompany.com/90157775/10-laws-of-ux-illustrated |
| 확인 카드를 눌러야 실행, 끝내기 뒤 5초 되돌리기 | 닐슨 원칙 5(실수 예방) · 3(되돌리기) | 실행 전에 확인할 기회를 주고, 쉽게 되돌릴 수 있어야 한다. | https://www.nngroup.com/articles/ten-usability-heuristics/ |
| 오른쪽 실시간 기록, 접속 중 표시, "저장했어요" | 닐슨 원칙 1(상태 보이기) | 시스템은 지금 무슨 일이 일어나는지 제때 알려야 한다. | https://www.nngroup.com/articles/ten-usability-heuristics/ |
| 예시 명령, 담당자 고르기 목록 | 닐슨 원칙 6(외우지 않고 알아보기) | 선택지를 화면에 보여 기억할 양을 줄인다. | https://www.nngroup.com/articles/ten-usability-heuristics/ |
| "품절", "취합", "도움 요청" 같은 현장 말 | 닐슨 원칙 2(사용자의 말) | 내부 용어 대신 사용자가 쓰는 말을 쓴다. | https://www.nngroup.com/articles/ten-usability-heuristics/ |
| ☰로 왼쪽 메뉴 접기·펴기(PC도), 접은 상태 기억 | 제이콥의 법칙 | ChatGPT·Claude는 왼쪽 위 버튼으로 사이드바를 통째로 접고 편다(직접 관찰, 문서 출처 없음). | 직접 관찰 |
| 입력창: 여러 줄, Enter 보내기, Shift+Enter 줄바꿈 | 제이콥의 법칙 | ChatGPT·Claude 입력창과 같은 키(직접 관찰). 카톡을 붙여 넣으면 줄이 살아 있어야 규칙이 알아듣는다. | 직접 관찰 |
| 일마다 다른 확인 카드(품절·가격·송금/환불·입금 확인·취합·긴급), 빈 칸이면 보내지 않음 | 닐슨 원칙 5(실수 예방) | 12.02 한가람 방에서 상품명이 빠져 메시지가 6번 오갔다. 필요한 칸을 처음부터 보여 주고 비면 막는다. 고래몰 상품 2,352개에서 골라 넣는다. | https://www.nngroup.com/articles/ten-usability-heuristics/ |
| 거래처 문장을 규칙으로 먼저 알아들음, 못 알아들으면 AI | 도허티 한계 · 닐슨 원칙 7(숙련자 지름길) | 규칙은 기다림 없이 카드가 뜨고, AI가 멈춰도 일이 된다. | https://lawsofux.com/ · https://www.nngroup.com/articles/ten-usability-heuristics/ |
| 행사 단계(받는 중 → 마감 → 거래처 전달 → 끝) | 목표 가속 효과 · 닐슨 원칙 1 | 어디까지 왔는지 보이면 끝까지 가게 된다. 9월 북극곰 취합이 중간에 끊긴 일을 막는다. | https://lawsofux.com/ |
| 오른쪽 "오늘 마감 · 나에게 온 일 · 내가 요청한 일" | 자이가르닉 효과 · 닐슨 원칙 6 | 끝나지 않은 일이 눈앞에 남아 있어야 잊지 않는다. 맡긴 일은 끝나면 줄이 그어진 채 그날까지 남는다. | https://lawsofux.com/zeigarnik-effect/ |
| 도움 요청 4단계(알리기 → 원인 찾기 → 풀었어요 → 다시 안 막히게), 단계마다 꼭 적을 칸 | 목표 가속 효과 · 닐슨 원칙 1·2 | 지금 고래웨어 막힘 보드와 같은 자료·단계. 화면 말만 쉬운 말로 바꿨다(블로커·트러블슈팅 → 알리기·원인 찾기). | https://lawsofux.com/ · https://www.nngroup.com/articles/ten-usability-heuristics/ |
| 디자인 근거는 직원 메뉴에서 뺌 | 점진적 공개 | 일하는 기능이 아니라서 메뉴에 두지 않는다. 문서로만 남긴다. | https://www.nngroup.com/articles/progressive-disclosure/ |
| 반복 할 일·담당 정하기·끝난 일은 접어 둠 | 점진적 공개 | 자주 안 쓰는 설정은 펼쳐야 보인다. | https://www.nngroup.com/articles/progressive-disclosure/ |
| 마감·반복 그만하기는 한 번 더 물음 | 닐슨 원칙 5 | 되돌리기 어려운 일은 실행 전에 확인한다. | https://www.nngroup.com/articles/ten-usability-heuristics/ |
| 버튼·줄 높이 44px 이상, 입력창은 엄지가 닿는 아래 | 피츠의 법칙 | 목표가 크고 가까울수록 빨리, 덜 틀리게 누른다. 터치 목표는 최소 1cm. | https://www.nngroup.com/articles/touch-target-size/ · https://lawsofux.com/fittss-law/ |
| 누르면 바로 눌린 모양, 저장은 0.7초 안 | 도허티 한계 | 0.4초 안에 반응하면 일의 흐름이 끊기지 않는다. | https://lawsofux.com/ |
| 내 할 일 "오늘 n / m 끝" 막대, 만다라트 칸별 진행 막대 | 목표 가속 효과 · 자이가르닉 효과 | 목표에 가까울수록 더 하게 되고, 끝내지 않은 일이 더 잘 기억난다. 진행을 보여 준다. | https://lawsofux.com/ · https://lawsofux.com/zeigarnik-effect/ |
| 일을 넣으면 기뻐하는 고래 | 피크엔드 법칙 | 경험은 가장 강한 순간과 끝으로 기억된다. | https://lawsofux.com/ |

## 2. 보이는 법(시각) 근거

| 화면 요소 | 따른 원칙 | 근거 | 출처 |
|---|---|---|---|
| 글자와 바탕 대비 | WCAG 1.4.3 | 본문 4.5:1 이상. 이 화면: 본문 15.7, 보조 글자 4.9 이상, 주 버튼 7.2, 긴급 5.6, 완료 5.3 (디자인 토큰 계산값). | https://www.w3.org/WAI/WCAG21/Understanding/contrast-minimum |
| 상태는 색 + 글자("기한 지남", "끝")로 함께 | WCAG 1.4.1 | 색만으로 뜻을 전하지 않는다. | https://www.section508.gov/create/making-color-usage-accessible/ |
| 흰·회색 바탕 / 남색 글자·강조 / 앰버 주 버튼 하나 | 60-30-10 규칙 | 바탕 60, 보조 30, 강조 10. 인테리어에서 온 실무 규칙이며 실험 연구로 검증된 법칙은 아니다. 강조색을 한 곳에만 써서 눈이 갈 곳을 하나로 만든다. | https://visionaustralia.org/business-consulting/digital-access/Creating-accessible-digital-colour-palettes-60-30-10-design-rule |
| 긴급만 빨간 카드 | 폰 레스토프 효과 | 비슷한 것들 사이에서 다른 하나가 가장 잘 기억된다. | https://lawsofux.com/ |
| 가까운 것끼리 묶기(업무 / 함께 쓰는 곳), 카드 테두리 | 근접성 · 공통 영역의 법칙 | 가까이 있거나 같은 테두리 안에 있으면 한 묶음으로 본다. | https://lawsofux.com/ |
| 가운데 글 폭 720px | 줄 길이 | 본문은 한 줄 50~75자가 읽기 좋다(한글은 글자가 넓어 더 짧게). | https://baymard.com/blog/line-length-readability |
| 정돈된 화면과 고래 캐릭터 | 심미적 사용성 효과 | 보기 좋은 화면을 더 쓰기 쉽다고 느낀다. 다만 큰 불편은 가려 주지 못한다. | https://lawsofux.com/ |
| 움직임 줄이기 설정이면 움직임 끔 | WCAG · 고래 DS 5절 | 움직임에 민감한 사람을 위한 설정을 따른다. | docs/design 규칙 |

## 3. 검토했지만 넣지 않은 것
- 힉의 법칙: 화면 설계 효과가 약하다는 반론 연구가 있어 점진적 공개로 대신했다.
- 밀러의 법칙(7±2): 단기 기억 연구라 메뉴 개수 근거로 쓰지 않았다. 업무 8개는 실제 카톡에서 반복된 일로 정했다.

## 4. 자료 원칙
- 화면의 모든 숫자와 목록은 서버에서 읽는다. 자료가 없으면 "없어요"라고 보여 준다.
- 날씨는 지금 고래웨어와 같은 공개 자료(노르웨이 기상청)를 이 기기 위치로 받는다.
- "전체 기능" 목록은 지금 고래웨어 파일에서 읽어 온다.
- 고래몰 품절·가격은 고래웨어에서 직접 바꿀 수 없다(카페24). 카드는 담당자에게 정확한 요청을 보내고, 반영하면 담당자가 끝냈다고 표시한다.
- 이중발주 자동 표시는 점주 발주 자료가 고래웨어에 없어(0건) 만들지 않았다.
