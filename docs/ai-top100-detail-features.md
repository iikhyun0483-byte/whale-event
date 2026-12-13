# AI 제품 100위 조사와 고래웨어에 넣은 세부 기능 (2026-12-13)

## 무엇을 기준으로 봤나
- 기준 목록: a16z "The Top 100 Gen AI Consumer Apps — 7th Edition" (2026-10-05 게시). 웹 50개는 월 방문 수(Similarweb, 2026년 8월), 휴대폰 앱 50개는 월 사용자 수(Sensor Tower) 순위. https://a16z.com/100-gen-ai-apps-7/
- 100칸 가운데 웹·앱 양쪽에 다 있는 제품이 19개라, 서로 다른 제품은 81개.
- 한 일: 100칸의 제품 이름을 전부 확인하고 쓰임새로 나눔 → 고래웨어(본사 업무 + AI 비서 + 홍보물)와 겹치는 갈래의 제품 8개는 공식 기능·변경 기록 페이지를 직접 읽음 → 근거가 있는 세부 기능을 고래웨어와 하나씩 견줌.
- 못 한 것: 81개를 하나하나 깊게 읽지는 않음. ChatGPT·Perplexity 공식 변경 기록 페이지는 열리지 않아 읽지 못함(두 제품은 NN/g 사용자 조사 글에 나온 내용만 씀).

## 100칸 (순위는 그림으로만 공개되어 가나다순)
웹 50: Adot, Arena, Base44, Canva, CapCut, Character.ai, ChatGPT, Claude, Copilot, Cursor, DeepSeek, Doubao, Duck.ai, ElevenLabs, Emochi, Figma, Freepik, Gamma, Gemini, Gemini Notebook, Genspark, Google AI Studio, Google Antigravity, Google Labs, Grok, Higgsfield, Hugging Face, Kimi, Kling AI, Lovable, Manus, Meta AI, Notion, OpenEvidence, OpenRouter, Perplexity, Photoroom, Picsart, Quark, QuillBot, Qwen, Remove.bg, Replit, SeaArt, Suno, Superhuman, TurboScribe, Venice, Z.ai, ZeroGPT

앱 50: Adobe Express, Adobe Lightroom, AI Gallery, Baidu AI Search, BeautyCam, BeautyPlus, Canva, CapCut, Character.ai, ChatGPT, Claude, Copilot, DeepSeek, Dola, Doubao, Edits, Emochi, FaceApp, Facemoji, Faceu, Gauth, Gemini, Gemini Notebook, Goodnotes, Grok, Hi Translate, Hypic, Meitu, Meituan, Meta AI, Microsoft Bing, Microsoft Edge, Notion, Nova, Papago, Perplexity, Photomath, Photoroom, Picsart, Polish, QQ Browser, Qwen, Remini, Seekee, SNOW, Suno, VN, Wink, Yandex, YouCut

## 쓰임새로 나누기 (81개)
| 갈래 | 제품 | 고래웨어와 겹치는 곳 |
|---|---|---|
| 묻고 답하는 비서·검색 (27) | ChatGPT, Gemini, Claude, Copilot, DeepSeek, Doubao, Grok, Meta AI, Perplexity, Kimi, Qwen, Quark, Z.ai, Genspark, Manus, Duck.ai, Venice, Dola, Nova, Baidu AI Search, Yandex, Microsoft Bing, Microsoft Edge, QQ Browser, Arena, Adot, Seekee | 고래와 대화 |
| 문서·업무 (9) | Notion, Gemini Notebook, Goodnotes, Superhuman, Gamma, TurboScribe, QuillBot, ZeroGPT, Polish | 할 일·공지·노트·자료 |
| 디자인·사진 (19) | Canva, Figma, Freepik, Photoroom, Picsart, Remove.bg, SeaArt, Adobe Express, Adobe Lightroom, Meitu, BeautyCam, BeautyPlus, FaceApp, Faceu, Remini, SNOW, Hypic, AI Gallery, Wink | 홍보엔진(이미지) |
| 영상 (6) | CapCut, Kling AI, Higgsfield, Edits, VN, YouCut | 홍보엔진(영상) |
| 소리·음악 (2) | ElevenLabs, Suno | 소리로 듣기·배경음악 |
| 코드·앱 만들기 (9) | Cursor, Lovable, Replit, Base44, Google AI Studio, Google Antigravity, Google Labs, Hugging Face, OpenRouter | 겹치지 않음 |
| 말동무 (2) | Character.ai, Emochi | 겹치지 않음 |
| 공부 (2) | Gauth, Photomath | 겹치지 않음 |
| 번역·자판 (3) | Papago, Hi Translate, Facemoji | 겹치지 않음 |
| 전문 분야 (2) | OpenEvidence, Meituan | 겹치지 않음 |

## 직접 읽은 페이지
| 제품 | 읽은 곳 |
|---|---|
| Gemini | https://gemini.google/release-notes/ |
| Notion | https://www.notion.com/releases |
| Gemini Notebook(NotebookLM) | https://notebook.google/ |
| Canva | https://www.canva.com/magic/ |
| Photoroom | https://www.photoroom.com/ |
| CapCut | https://www.capcut.com/ |
| Superhuman | https://superhuman.com/products/mail |
| Claude | https://claude.com/changelog |
| 사용자 조사(NN/g) | https://www.nngroup.com/articles/prompt-controls-genai/ · https://www.nngroup.com/articles/accordion-editing-apple-picking/ · https://www.nngroup.com/articles/prompt-suggestions/ |

## 세부 기능과 고래웨어
| 세부 기능 | 어느 제품에 있나 | 고래웨어 |
|---|---|---|
| 저장해 둔 말을 한 번에 실행 | Gemini "Skills"(2026-09-30), Notion "/"로 저장한 기능 실행(2026-09-15), Superhuman "Snippets" | **넣음**: 자주 쓰는 말(13차), 입력 칸 "/" 메뉴(14차) |
| 오늘 할 일·우선순위 요약 | Gemini "Daily Brief"(2026-05-19), Notion "Inbox catch-up"(2026-09-15) | 있음 + **넣음**: 오늘 브리핑, 지금 현황, 아침 한 장(16차: 화면과 매일 07:00 게시판 글) |
| 말하기와 글쓰기를 한 대화에서 오가기 | Gemini "Live in chat"(2026-05-19) | 있음: 말로 주고받기(6차) |
| 어디서든 부르는 단축키·받아쓰기 | Gemini Alt+Space·Option+Space·Fn 받아쓰기 | 있음: Ctrl+K 찾기, 단축키 안내(12차), 마이크 입력 |
| AI가 제안하고 사람이 하나씩 승인 | Notion "Suggest edits"(2026-08-28) | 있음: 확인 카드(사람이 눌러야 실행) |
| 받은 자료만으로 답하고 출처를 밝힘 | NotebookLM "Source-grounded answers" | 있음 + **넣음**: 읽은 자료 표시, 뜻으로 찾기(12차), 읽은 자료를 누르면 그 화면 열림(14차) |
| 답을 늘였다 줄였다 다듬기, 답의 한 부분을 따와 이어 묻기, 예시 문장 | NN/g 사용자 조사(ChatGPT·Perplexity·ChatGLM 등 관찰) | **넣음**: 더 짧게·더 자세히(12차), 선택한 부분 더 물어보기(13차), 첫 화면 단추 |
| 이미지 한 장을 여러 규격으로 | Photoroom "Instant Resize", Canva "Resize & Magic Switch" | **넣음**: 세 모양 한꺼번에(zip, 14차) |
| 원클릭으로 시작하는 틀 | CapCut "Templates", Canva "Magic Design" | **넣음**: 날씨 문구 → 문구·사진이 채워진 홍보엔진(11차), 첫 문구로 세 모양 바로 받기(16차), 지역 날씨별 문구(16차) |
| 자동 자막, 글을 목소리로 | CapCut "Auto captions"·"Text to Speech" | **넣음**: 영상 위 문구 층, 문구를 AI 목소리로 읽어 영상 소리에 섞기(16차, 서버 함수 gw-tts) |
| 배경 지우기·상품 연출 | Photoroom "Background Remover"·"Product Staging", Canva "Background Remover" | 안 넣음: 브라우저 안에서 쓸 만한 품질을 내려면 큰 모델 파일이나 유료 API 가 필요 |
| 브랜드 색·로고·글꼴 보관 | Photoroom "Brand Library" | 있음(고정): 홍보물에 고래맥주창고 이름과 색 규칙이 자동으로 들어감 |
| 바뀐 내용·누가 했는지·한 번에 되돌리기 | Notion "Version history upgrade"(2026-10-13) | 일부: 실시간 기록, 단가·광선비 변경 기록(10차). 한 번에 되돌리기는 없음 |
| 답 없으면 다시 알림·미루기·예약 보내기 | Superhuman "Follow-up reminders"·"Snooze"·"Send Later" | 일부: 할 일 마감·반복 할 일. 예약 공지는 없음 |
| 상대가 읽었는지 | Superhuman "Read statuses" | 있음: 공지 "확인했어요" 수 |
| 먼저 일하는 에이전트 | Claude "Duet"(2026-12-10 정식) | 연결됨(12월 13일 20:04): 듀엣이 일하는 주소(도구 13개), 끝낸 일 누적, 홍보물 제안(16차) |
| 통화 받아적기 | Notion "Notetaker"(2026-12-01) | 안 넣음: 본사 업무 범위 밖 |

## 이 조사로 고래웨어에 넣은 것 (시험 번호)
- 12차: 더 짧게·더 자세히, 빈 칸에서 ↑로 방금 질문, 단축키 안내, 맨 아래로 (t_v2 T01~T04)
- 13차: 자주 쓰는 말, 고쳐 쓰기, 대화 전체 복사, 선택한 부분 더 물어보기 (t_v2 U01~U04)
- 14차: "/" 메뉴(t_v2 W01·W02, t_mobile M01), 읽은 자료를 누르면 그 화면(t_v2 S01), 세 모양 한꺼번에(t_video V16)
- 16차: 아침 한 장(t_16cha N06·N07), 세 모양 바로 받기(N11, t_video V21), 영상에 목소리(t_video V20, gw-tts 16/16), 에이전트 성과 누적(N02), 홍보물 제안(N11b, gw-mcp 16/16)
