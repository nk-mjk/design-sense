# 한글 폰트 — 어디서 쓰나 · 결 색인 · 기본값 주의

고를 때만 읽는다. 57종 표는 `fonts-table.md`(줄만 찾아 읽기). 값은 200px 로 찍어 잰 것(`scripts/measure.py`). 손글씨는 값이 거칠다 — 견본으로 본다.

## 0. 어디서 쓸 수 있나 — 파일이 가른다
- **아티팩트 페이지(캔버스 포함)**: 밖에서는 구글 폰트만 불러온다(jsDelivr · 눈누 CDN 막힘). 폰트 파일을 아티팩트에 같이 올리면 무엇이든 쓴다.
- **영상 굽기(motion-studio 등)**: 작업 폴더 `fonts/` 의 파일을 쓴다 — 구글 폰트도 파일이 있어야 한다.
- **문서 파일(docx · pptx · pdf)**: 받는 사람 컴퓨터에 없으면 바뀐다 — 넣을 수 있으면 넣고(pdf), 아니면 흔한 폰트로 짝을 정해 둔다.
- 없으면 인터넷에서 자동으로 받지 않는다 → 유저에게 이름 + 받는 곳을 말한다(TTF). 구글 폰트는 OFL(상업 · 동봉 가능), 나머지는 배포처 약관을 확인.
- 유저가 폰트를 모아 둔 폴더(공용 `fonts/` · 작업 폴더 `fonts/`)가 있으면 그게 1순위 — 어디인지는 유저 말 · 프로젝트 설정(CLAUDE.md 등)을 따른다(어비 손글씨는 그 안 `어비/` 에 모아 두는 경우가 많다).
- **어비 손글씨**는 한글이 약 2,450자(자주 쓰는 글자만 · ₩ 없음) — 드문 글자는 빠질 수 있으니 fontsheet 빠진 글자 경고를 꼭 본다. 한글 아래가 큰 것이 많다 → 상자 안에 넣으면 check.py 상자 여백을 꼭 잰다.

## 1. 칸 읽는 법
대비 = ㅣ두께 ÷ ㅡ두께(1.5 이상 큼) · 틀 = 가/각 높이 비(0.93 이상 네모틀 · 0.8 미만 탈네모) · 무게 = ㅣ두께 ÷ 크기 · 폭 = 한 자 폭 ÷ 크기 · **한글 아래** = 한글이 영문 바탕선 밑으로 내려간 정도(0.12 이상 ⚠ 상자 아래 여백이 모자라 보임) · **궁합** = 영문 대문자 / 숫자 높이가 한글의 몇 %(숫자 위끝이 0.12 이상 낮으면 ⚠).

## 2. 결 색인 — 목소리를 읽은 뒤 여기서 후보를 뽑는다 (★ = 기본값 주의)
| 목소리 · 결 | 가진 폰트 후보 |
|---|---|
| 둥글고 두툼함 · 귀여움 · 빵 · 반죽 | Bagel Fat One · Single Day · UhBee swit · UhBee Banynany · UhBee Rice · Gugi(기하) · BM HANNA Pro★ · Jua★ |
| 각지고 무거운 덩어리 · 압박 | Gasoek One · Sunflower · Black Han Sans★(숫자 ⚠) · Do Hyeon★ |
| 반듯한 기하 · 정갈 | Gothic A1 · Orbit · NanumGothicCoding(고정폭) · Gmarket Sans★ |
| 붓의 기세 · 거침 · 옛 간판 | East Sea Dokdo · Nanum Brush Script · Yeon Sung · BM 을지로체 · 을지로10년후체 · Stylish · Black And White Picture(질감) · UhBee HanByeol · UhBee namsoyoung · UhBee Wooyakeboong(거친 붓) |
| 굵은 사인펜 · 매직 · 큰 소리 손글씨 | UhBee Kang-Ja(반듯) · UhBee freakresearcherminani(넓은 매직 · 장난) · UhBee Banynany · UhBee swit |
| 펜 필기 · 손맛 · 장난 | Gaegu · Gamja Flower · Hi Melody · Poor Story · Nanum Pen · UhBee Namjieun · UhBee MiMi · UhBee Motomi(빠른 흘림) · Dongle |
| 가는 펜 · 조용한 메모 · 일기 | UhBee YanNeu · UhBee Rami · UhBee Ryuga · Poor Story |
| 아이 글씨 · 들쭉날쭉 개성 | UhBee baby(낱자 풀어 씀) · UhBee wockedwoman(크기 들쭉날쭉) — 큰 한 줄만 · 읽힘 먼저 |
| 명조 · 붓끝 · 우아함 | Song Myung(옛 활자) · Diphylleia · NanumMyeongjo · Noto Serif KR · Gowun Batang · Grandiflora One(헤어라인) · Hahmlet★ |
| 픽셀 · 디지털 · 게임 | Galmuri11 · Orbit |
| 외곽선 · 장식 | Moirai One |
| 조용한 본문 · 작은 글자 | Gowun Dodum · Gowun Batang · Gothic A1 Light~Medium · NanumGothicCoding · Pretendard★ · SUIT★ · Noto Sans KR★ · IBM Plex Sans KR★ |

## 3. 기본값 주의 — 손이 먼저 가는 폰트 (금지는 아님 · 쓰면 왜인지 한 줄)
| 폰트 | 쓰인 횟수 | 왜 조심하나 |
|---|---|---|
| Pretendard | 1400 | 표정 없는 UI 고딕 — 아무 결도 안 실림 |
| Black Han Sans | 726 | 숫자 위끝이 한글보다 0.14 낮음(숫자 키 = 한글의 84%) — 한글과 숫자를 섞으면 높이가 안 맞음 · 영문 대문자는 거의 맞음(96%) · 한글이 바탕선 위에 앉아 다른 폰트와 섞으면 아래선도 어긋남 |
| IBM Plex Sans KR | 608 | 한글 아래 0.14 — 상자 아래 여백 문제가 잘 생김 |
| Noto Sans KR | 506 | 표준 고딕 — 결 없음 |
| BM HANNA Pro | 436 | 배지 · 버튼 스테레오타입의 단골 |
| SUIT | 367 | Pretendard와 같은 역할 |
| Jua | 333 | 둥근 귀여움 기본값 |
| Do Hyeon | 307 | 각진 간판 기본값 |
| Gmarket Sans | 296 | 쇼핑 배너 기본값 |
| Hahmlet | — | 크림 바탕 + 회색 고딕 + 얇은 선과 묶이면 크림 세리프 클로드 룩 |

## 3-B. 쓰지 않는 폰트 (파일이 있어도 후보에 넣지 않는다)
| 폰트 | 왜 |
|---|---|
| BM 꾸불림체 | 손글씨 · 장난 목소리마다 손이 가 스테레오타입처럼 쓰임 |

## 4. 표 — 가진 폰트 57종 → `fonts-table.md`
후보를 뽑은 뒤 그 폰트 줄만 찾아 읽는다: `grep -E "Gasoek|Gothic A1" reference/fonts-table.md` (칸 읽는 법은 위 §1).

## 5. 받을 목록 — 비는 결
| 순서 | 폰트 | 채울 결 | 배포 · 받는 곳 | 약관 |
|---|---|---|---|---|
| 2 | 야놀자야체 | 탈네모 고딕 · 자유로운 에너지 | 야놀자 (눈누) | 받을 때 확인 |
| 3 | 조선100년체 · 조선궁서체 | 전통 붓 세리프 · 궁서 | 조선일보 (눈누) | 받을 때 확인 |
| 4 | KCC간판체 | 동네 간판 손글씨 고딕 | 한국저작권위원회 KCC (눈누) | 받을 때 확인 |
| 5 | 마포마포나루 | 마카로 쓴 각진 손글씨 | 마포구 (눈누) | 받을 때 확인 |
| 6 | 둥근모꼴 · 도스고딕 | 둥근 픽셀 · 옛 PC 화면 | 눈누 | 받을 때 확인 |
| 7 | KoPubWorld 바탕 · 돋움 | 출판 본문 짝 (Gowun 말고 다른 본문 결) | 한국출판인회의 | 받을 때 확인 |
| 8 | 교보손글씨2024 박서우 | 자연스러운 사람 필체 | 교보문고 | 받을 때 확인 |
| 9 | KCC김훈체 | 문학적인 강한 필체 | 한국저작권위원회 KCC (눈누) | 받을 때 확인 |
| 10 | 빙그레 싸만코체 | 눌린 레트로 손글씨 | 빙그레 (눈누) | 받을 때 확인 |
| 11 | Cute Font · Kirang Haerang · Jeju Hallasan | 장난스러운 장식 · 수작업 질감 | 구글 폰트 | OFL |
| 12 | D2Coding | 고정폭 둘째 후보 | 네이버 (GitHub) | 받을 때 확인 |

받은 폰트는 `scripts/measure.py` · `scripts/fontsheet.py` 로 재고 찍어 `fonts-table.md` 에 한 줄씩 더한다.
