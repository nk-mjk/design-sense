<img src="images/title.png" alt="design-sense" width="100%">

# design-sense

**AI 디자인에 부족한 균형과 센스를 보강하는 스킬** — Claude 스킬(v0.2.1)

AI가 만든 디자인은 안정적입니다. 그래서 다 비슷합니다. design-sense 는 화면 · 슬라이드 · 카드를 만드는 다른 스킬과 함께 돌면서 네 가지를 거들어 줍니다.

0. **쓰이는 자리에서 형식을 꺼냅니다** — 인스타 피드인지, 가게 앞 입간판인지, 유튜브 썸네일인지. 그 자리의 사실(보는 거리 · 시간 · 옆에 붙는 캡션 · 보는 사람이 하는 일)에서 방향을 2 ~ 3개 만들어 보여 드리고, 고칠 데가 있는지 한 번 묻습니다.
1. **내용의 목소리로 폰트를 고릅니다** — 누가 누구에게 무슨 말을 하는지 읽고, 보는 사람이 기억할 한 자리에는 과감한 한글 폰트부터 앉혀 봅니다.
2. **스타일 그리드에서 짜임을 빌립니다** — 참조 이미지(미드저니 sref 그리드 등)의 색 톤 · 결 · 구성을 빌려 판을 다시 만듭니다. 그림 속 물건을 따라 그리지 않습니다.
3. **보이는 글자 끝으로 재고, 확대해서 다시 봅니다** — 화면에 실제로 찍힌 글자 · 그림으로 무게중심 · 상자 여백 · 붙음 · 축을 재고, 확대 시트로 한 번 더 확인합니다.

design-sense 는 판을 직접 만들지 않습니다. 판은 부른 스킬이 만들고, design-sense 는 **자리 · 방향 기록 · 폰트 결정 기록 · 그리드에서 받은 것 · 점검 표**를 돌려줍니다.

## 소개 카드

<p>
<img src="images/cards/c1.png" width="49%"> <img src="images/cards/c2.png" width="49%">
<img src="images/cards/c3.png" width="49%"> <img src="images/cards/c4.png" width="49%">
<img src="images/cards/c5.png" width="49%"> <img src="images/cards/c6.png" width="49%">
<img src="images/cards/c7.png" width="49%"> <img src="images/cards/c8.png" width="49%">
</p>

## 설치

1. [`release/design-sense-v0.2.1.skill`](release/design-sense-v0.2.1.skill) 을 받습니다.
2. Claude 에 다른 스킬처럼 .skill 파일로 설치합니다.
3. 소스를 직접 보고 싶으면 [`design-sense/`](design-sense/) 폴더를 열어 보세요.

필요한 것: python3 · Pillow · numpy · 균형 점검(html 판)은 playwright + chromium

## 쓰는 법

- 직접 부르기: `/design-sense` — 또는 "폰트 골라줘", "이 내용에 어울리는 폰트", "균형 봐줘", "디자인 점검해줘", "이 그리드로 톤 맞춰줘", "어디에 쓸 건데 어떻게 만들지"
- 직접 부르면 0(자리) → A(폰트) → A'(그리드가 있을 때) → B(점검) 순서로 돕니다.
- 다른 스킬을 거쳐: motion-studio 처럼 부르는 자리를 넣은 스킬은 화면을 만들 때 저절로 거쳐 갑니다. 그 밖의 스킬에서는 `/design-sense` 로 직접 부르세요.

| 단계 | 하는 일 |
|---|---|
| 0. 형식 정하기 전 | 쓰이는 자리(모르면 하나만 묻기) → 자리의 사실 · 내용의 모양 → 방향 2 ~ 3 → 보여 드리고 추천 하나 · 고칠 데 한 번 묻기 |
| A. 만들기 전 | 목소리 읽기(이름 붙이기) → 기억할 한 자리 · 후보 무난 / 중간 / 과감 → 진짜 글자로 찍어 보기 → 자리별 결정 |
| A'. 그리드가 있을 때 | 색 · 결 뽑기 → 그리드 칸 셋 이상에서 짜임 빌리기 → 장식 계획 |
| B. 만든 뒤 (고른 판만) | 원래 판과 나란히 → `check.py --zoom --at --sheet --png --md` 한 번 → 모음 · 작게 본 판 · 걸린 조각 보기 → 관계째 고치기 · "꼼꼼히"라고 하면 판 전체 확대 시트 + 다른 눈(서브 에이전트) |

## 예시 — 같은 과정, 다른 결과

> ⚠ 아래는 **스킬을 시험하려고 지어낸 가상 원고**입니다. 「모퉁이 서가」 · 「반달 카레」는 실제 서점 · 가게가 아니고, 강의 · 메뉴 · 가격 · 날짜도 모두 지어낸 것입니다.

0단계(쓰이는 자리)부터 같은 과정을 서로 다른 원고에 돌려 본 결과입니다. 원고마다 출발점이 다른 방향 셋을 만들고, 사람이 하나를 골랐습니다.

**가상 예시 ① 그림책 강의 모집 × 인스타 피드**

<img src="images/examples/ex1_lecture.jpg" width="100%" alt="가상 예시 1 — 그림책 강의 모집 공고 세 방향">

- 자리의 사실: 피드에서 1 ~ 2초 스침 · 격자에서 4:5 가 잘려 보임 · 넘기는 캐러셀이 됨 · **캡션이 따로 붙음**
- 캡션이 있으니 판에 다 넣지 않아도 됩니다. 그래서 "다 넣은 한 장" 대신 그림책처럼 넘기는 캐러셀(A)이 나왔습니다.

**가상 예시 ② 카레집 겨울 신메뉴 × 가게 앞 입간판**

<img src="images/examples/ex2_curry.jpg" width="100%" alt="가상 예시 2 — 카레집 신메뉴 입간판 세 방향">

- 자리의 사실: 걸어가며 3 ~ 5m 에서 2 ~ 3초 · 판이 무릎 ~ 허리 높이라 **내려다봄** · 바로 옆이 문 · 가게 사람이 판에 직접 쓸 수 있음
- 사람이 판을 내려다보니, 식탁 위 접시를 보는 시선 그대로 위에서 찍은 접시를 놓은 판(C)이 골라졌습니다. 글자 크기는 버릇이 아니라 읽는 거리에서 계산했습니다(A).

두 예시 모두 셋이 서로 닮지 않았고, 폰트도 달랐습니다. 고른 판은 둘 다 **그림이 빈 자리를 채운 판**이었습니다 — 글자를 키워 빈 곳을 채운 판보다 안정적이었습니다. (그림은 코드로 그리지 않고 GPT 로 받았습니다.)

## 폰트에 대해

이 저장소에는 **폰트 파일이 들어 있지 않습니다.** design-sense 는 사용자 컴퓨터에 파일이 있는 폰트만 후보로 쓰고, 인터넷에서 자동으로 받지 않습니다. 필요한 폰트가 없으면 이름과 받는 곳을 알려 드립니다.

- 결 표 · 받는 곳: [`design-sense/reference/fonts.md`](design-sense/reference/fonts.md) · 57종 표 [`fonts-table.md`](design-sense/reference/fonts-table.md)
- 구글 폰트(OFL)는 [fonts.google.com](https://fonts.google.com) 에서, 그 밖의 폰트는 각 배포처의 약관을 확인하고 받아 주세요.

## AI 에게 설명시키기

[`design-sense.4ai.md`](design-sense.4ai.md) 는 AI 가 읽고 사람에게 설명하도록 쓴 안내 문서입니다([.4ai.md 형식](https://github.com/nk-mjk/4ai-md)). 이 파일을 Claude 에게 주고 "design-sense 가 뭐야?"라고 물어보세요.

---

## English summary

**design-sense** is a Claude helper skill that adds the balance and design sense AI-made layouts often lack. It runs alongside skills that build screens, slides or cards, and does four things:

0. **Derives the form from where the piece will be used** — an Instagram feed, a sidewalk A-board, a YouTube thumbnail. From the facts of that place (viewing distance, time, captions shown beside it, what the viewer does) it proposes two or three directions, shows them, and asks once what to fix.
1. **Picks Korean fonts from the voice of the content** — who is saying what to whom — and tries a bold font first for the one spot viewers should remember.
2. **Borrows structure, not objects, from a style grid** (e.g. a Midjourney sref grid): color roles, texture and composition such as scale, cropping, empty space and color fields.
3. **Measures balance by the visible edges of rendered text and images** — center of weight, box padding, crowding, alignment — then double-checks with zoomed sheets.

See the two fictional examples above (the bookshop, curry shop, classes and prices are all made up for testing). It does not build the page itself; it returns a place-and-direction log, a font decision log, what was taken from the grid, and a check table. Install `release/design-sense-v0.2.1.skill` like any other Claude skill and call it with `/design-sense`. No font files are included. The skill documents are written in Korean.

## License

[MIT](LICENSE) — 저작권 표시만 남기면 누구나 쓰고 고치고 나눌 수 있습니다. Free to use, modify and share; keep the copyright notice. 폰트는 들어 있지 않으며, 각 폰트는 그 배포처의 약관을 따릅니다.

---

만든 사람: 조남경 (NK.Cho) · [github.com/nk-mjk](https://github.com/nk-mjk)
