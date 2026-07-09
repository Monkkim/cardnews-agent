# 카드뉴스 JSON 데이터 가이드

## JSON 구조

```json
{
  "title": "카드뉴스 전체 제목",
  "theme": "주제 테마 (배경 이미지 생성에 영향)",
  "cards": [
    {
      "type": "cover",
      "category": "카테고리명",
      "title": "메인 타이틀\n{accent}강조 키워드{/accent} 포함",
      "subtitle": "서브 타이틀 또는 훅 문장"
    },
    {
      "type": "content",
      "point": "POINT 01",
      "headline": "단정조 헤드라인 (~한다, ~했다, ~다)",
      "body": "스토리텔링 문장형 본문.\n간접 전달체로 작성합니다.\n{accent}강조 키워드{/accent}는 이렇게 표시합니다.\n마지막에 권유/감탄 문장으로 마무리해보세요."
    },
    {
      "type": "content",
      "point": "POINT 02",
      "headline": "불릿형 헤드라인 (정리/비교 카드에만 사용)",
      "bullets": [
        "불릿 항목 1 — {accent}강조{/accent} 가능",
        "불릿 항목 2",
        "불릿 항목 3"
      ]
    },
    {
      "type": "cta",
      "summary": "전달체로 핵심 요약 2~3줄.\n마지막 줄은 질문 형태로 마무리.",
      "action": "저장하고 나중에 다시 보세요!",
      "source": "영상 제목 — 채널명"
    }
  ]
}
```

## 카드 타입별 필드

### cover (커버 카드)
| 필드 | 필수 | 설명 |
|------|------|------|
| type | O | `"cover"` 고정 |
| category | O | 카테고리 태그 (예: "AI 비즈니스", "마케팅") |
| title | O | 메인 타이틀. `{accent}...{/accent}`로 강조. `\n`으로 줄바꿈. |
| subtitle | O | 서브 타이틀 또는 훅 문장 |
| bg_image | △ | 로컬 이미지 경로 (절대경로 권장). 지정 시 글로우 배경 대신 해당 이미지 사용. |

### content (콘텐츠 카드)
| 필드 | 필수 | 설명 |
|------|------|------|
| type | O | `"content"` 고정 |
| point | O | 포인트 라벨 (예: "POINT 01", "핵심 정리") |
| headline | O | 헤드라인 15~20자. 스토리 도입 문장 형태 권장. |
| body | △ | 본문 텍스트 — 스토리텔링 문장형 (기본, 우선 사용) |
| bullets | △ | 불릿 리스트 배열 (정리/비교 카드에만 사용, 최대 4개) |
| text_align | △ | 텍스트 수평 정렬: `"left"` (기본), `"center"`, `"right"` |
| text_valign | △ | 텍스트 수직 위치: `"top"`, `"middle"` (기본), `"bottom"` |
| bg_image | △ | 로컬 이미지 경로 (절대경로 권장). 지정 시 Gemini 배경 대신 해당 이미지 사용. |
| photo | △ | 사진 프레임용 로컬 이미지 경로 (절대경로 권장). 둥근 모서리 + 드롭 쉐도우 프레임으로 빈 공간에 배치. |
| photo_hint | △ | Gemini 사진 생성 프롬프트 (영문). `photo` 미지정 시 자동 생성. |
| photo_position | △ | 사진 위치: `"auto"` (기본), `"top"`, `"bottom"`, `"left"`, `"right"` |
| quote | △ | 소셜 미디어 인용 위젯 (글래스모피즘 스타일). 아래 `quote 인용 위젯` 섹션 참고. |

### cta (마무리/CTA 카드)
| 필드 | 필수 | 설명 |
|------|------|------|
| type | O | `"cta"` 고정 |
| summary | O | 핵심 요약 2~3줄 (전달체). 마지막 줄은 **질문 형태**로 마무리 (예: ~준비되셨나요?, ~어떠신가요?) |
| action | O | 행동 유도 문구 |
| source | △ | 출처 (영상 제목 등) |
| bg_image | △ | 로컬 이미지 경로 (절대경로 권장). 지정 시 Gemini 배경 대신 해당 이미지 사용. |
| photo | △ | 사진 프레임용 로컬 이미지 경로. 콘텐츠 카드와 동일한 프레임 적용. |
| photo_hint | △ | Gemini 사진 생성 프롬프트 (영문). |
| photo_position | △ | 사진 위치: `"auto"` (기본), `"top"`, `"bottom"` |

## accent 마크업 규칙

- `{accent}강조할 텍스트{/accent}` → 레드(#BE2323 / #E64137)로 렌더링
- 한 줄 안에서 여러 번 사용 가능
- 줄바꿈(`\n`)을 넘어가는 accent는 사용하지 않는다

## 절대 금지

- 한 카드에 두 가지 이상의 메시지를 담는 것
- 카드 영역을 넘치는 장문 텍스트 (헤드라인 20자 초과, 본문 6줄 초과)
- 영문 그대로 노출 (반드시 한국어로 의역)
- 불릿 5개 이상 나열
- body와 bullets를 동시에 사용
- 타인의 의견을 직접 인용 ("OO가 말하길..." 금지)

## bg_image 사용 규칙

- `bg_image`는 **절대경로**를 사용한다 (예: `"D:/photos/cover.jpg"`)
- 지원 포맷: JPG, PNG, WebP 등 Pillow가 읽을 수 있는 모든 이미지
- 이미지는 자동으로 4:5 비율 크롭 → 1080x1350px 리사이즈 → 다크 오버레이 적용
- `bg_image`가 있으면 `bg_hint`(Gemini 배경 생성)와 `icon_hint`(3D 아이콘)는 무시됨
- 하나의 이미지를 여러 카드에 공유 가능 (같은 경로 지정)

## 사진 프레임 (photo / photo_hint)

콘텐츠 카드의 빈 공간에 둥근 모서리 + 드롭 쉐도우 사진 프레임을 배치한다.

### 사용 방법
- `photo`: 로컬 이미지 **절대경로** (예: `"D:/photos/dashboard.jpg"`)
- `photo_hint`: Gemini 사진 생성 프롬프트 (영문, `photo` 미지정 시 사용)
- `photo_position`: `"auto"` (기본), `"top"`, `"bottom"`, `"left"`, `"right"`

### 자동 배치 규칙 (photo_position: "auto")
텍스트 반대편 빈 공간에 자동 배치. 프레임 크기는 **930x480px 고정**, 가운데 정렬.
| text_valign | text_align | 사진 위치 | 기준점 |
|-------------|------------|----------|--------|
| top | * (무관) | 본문 아래 | 본문 마지막 줄 + 30px gap |
| bottom | * (무관) | 헤드라인 위 | 헤드라인 시작 Y - 30px gap |
| middle | left | (없음) | 텍스트만 표시 |
| middle | right | (없음) | 텍스트만 표시 |
| middle | center | top-center | 본문 아래 + 30px gap |

**핵심**: 텍스트가 위에 있으면 본문 아래에, 아래에 있으면 헤드라인 위에 동일한 30px 간격으로 **930x480 고정 프레임**이 배치된다.

### 규칙
- 사진 프레임은 1:1 세이프존 안에 배치된다
- 커버 카드에는 사진 프레임을 사용하지 않는다 (bg_image 사용)
- `photo`와 `bg_image`는 독립적: 둘 다 지정 가능 (bg_image=배경, photo=프레임)
- 사진이 없는 카드도 허용 (프레임 없이 텍스트만 표시)
- `photo_hint`는 영문으로 작성. 간결하고 구체적인 장면 묘사 권장
- CTA 카드에도 사진 프레임 사용 가능 (photo_position 기본값: "top")

## 인용 위젯 (quote)

콘텐츠 카드에 트위터/쓰레드 스타일의 소셜 미디어 인용 게시물을 글래스모피즘 카드로 배치한다.
`photo_hint` 대신 사용하며, 원본 발언자의 게시물을 시각적으로 강조할 때 활용한다.

### quote 필드 구조
```json
{
  "quote": {
    "name": "hormozi",
    "handle": "@hormozi",
    "text": "Like it or not, some people are just built for war.",
    "verified": true,
    "profile_image": "D:/photos/hormozi.jpg"
  }
}
```

| 서브필드 | 필수 | 설명 |
|---------|------|------|
| name | O | 표시 이름 (유저네임) |
| handle | O | @핸들 (회색 서브텍스트) |
| text | O | 인용 텍스트 (영문/한국어 모두 가능) |
| verified | △ | `true`이면 이름 옆에 파란 인증 배지 표시 (기본: false) |
| profile_image | △ | 프로필 이미지 경로 (절대경로). 미지정 시 이니셜 원형 아바타 자동 생성 |

### 배치 규칙
- `photo_hint`/`photo`와 동일한 위치 로직 사용 (text_valign 기반)
- `text_valign: "top"` → 본문 아래에 인용 위젯 배치
- `text_valign: "bottom"` → 헤드라인 위에 인용 위젯 배치
- 너비 860px, 높이는 텍스트 양에 따라 자동 조절, 가운데 정렬
- `quote`와 `photo_hint`가 동시에 있으면 `quote`가 우선

### 디자인
- 글래스모피즘: 반투명 검정 배경 + 미세한 흰색 테두리 + 상단 하이라이트
- 드롭 쉐도우 적용
- 프로필: 원형 이미지(52px) + 이름(Bold 28px) + 인증배지 + 핸들(Regular 22px)
- 인용 텍스트: SemiBold 32px, 흰색, 자동 줄바꿈

## 레이아웃 가이드 (text_align / text_valign)

카드마다 텍스트 위치를 다르게 배치하면 리듬감이 생긴다. 모든 카드를 같은 위치에 놓지 않는다.

### 추천 패턴 (10장 기준 예시)
| 카드 | text_align | text_valign | 효과 |
|------|------------|-------------|------|
| POINT 01 | left | top | 상단 좌측 — 읽기 시작점 |
| POINT 02 | right | middle | 우측 중앙 — 시선 전환 |
| POINT 03 | left | middle | 좌측 중앙 — 안정감 |
| POINT 04 | left | bottom | 하단 — 변화 |
| POINT 05 | right | top | 우상단 — 전환 |
| POINT 06 | left | middle | 좌측 — 안정 |
| POINT 07 | left | top | 상단 — 마무리 전환 |
| 핵심 정리 | left | middle | 좌측 — 정리 |

### 규칙
- 연속 2장 이상 같은 align+valign 조합을 쓰지 않는다
- 커버/CTA 카드에는 적용되지 않는다 (고정 레이아웃)
- 미지정 시 기본값: `text_align: "left"`, `text_valign: "middle"`
- `text_valign: "bottom"` 사용 시 하단 프로필 영역과 겹치지 않도록 자동 조정됨

## 핵심 원칙

- 커버 카드에서 **스크롤을 멈추게** 해야 한다 (훅이 되는 타이틀)
- 콘텐츠 카드는 **하나의 미니 스토리**처럼 읽혀야 한다
- 각 카드 끝에 **권유/감탄/질문**으로 마무리하여 다음 카드로 넘기게 유도
- 마지막 CTA 카드 summary는 **질문 형태로 마무리**한다 (예: ~준비되셨나요?)
- CTA 카드에서 **행동을 유도**한다 (저장, 팔로우, 공유)
- 출처는 마지막 카드에만 1회 표기한다

---

## 실제 예시 (10장 — 스토리텔링 전달체)

```json
{
  "title": "AI 운영 체제, 비즈니스를 통째로 바꾸다",
  "theme": "AI 비즈니스 자동화",
  "cards": [
    {
      "type": "cover",
      "category": "AI 비즈니스",
      "title": "AI 운영 체제,\n{accent}비즈니스를 통째로{/accent}\n바꾸다",
      "subtitle": "단순 챗봇이 아닙니다. 회사 전체를 움직이는 AI 시스템이 왔습니다."
    },
    {
      "type": "content",
      "point": "POINT 01",
      "headline": "스마트폰 하나로 사업을 돌린다",
      "text_align": "left",
      "text_valign": "top",
      "body": "Liam Ottley라는 AI 에이전시 운영자가\n{accent}'AIOS'{/accent}라는 프레임워크를 공개했는데요\n회의록 분석, 리드 관리, 재무 보고서까지\n전부 자동으로 돌아간다고 해요",
      "quote": {
        "name": "Liam Ottley",
        "handle": "@liamottley",
        "text": "Stop building AI tools. Start building AI operating systems.",
        "verified": true
      }
    },
    {
      "type": "content",
      "point": "POINT 02",
      "headline": "5단계 레이어로 쌓는다",
      "text_align": "right",
      "text_valign": "middle",
      "body": "Context → Data → Intelligence\n→ Automate → Build\n이 순서대로 {accent}비즈니스 데이터를 쌓으면{/accent}\nAI가 알아서 실행하는 구조라고 해요\n도구보다 데이터 설계가 먼저라는 게 포인트입니다",
      "photo_hint": "abstract layered data architecture visualization, glowing holographic layers, dark background"
    },
    {
      "type": "content",
      "point": "POINT 03",
      "headline": "7일 만에 100만 달러를 만들었다",
      "text_align": "left",
      "text_valign": "middle",
      "body": "유튜브 댓글 분석부터 웨비나 기획,\n이메일 시퀀스, 결제 시스템까지\n아이디어 단계에서 런칭까지 {accent}일주일{/accent}이었다고 합니다\n자동화의 속도가 이 정도라니 놀랍지 않나요?",
      "photo_hint": "rocket launching from laptop screen, digital art, vibrant colors, rapid business growth"
    },
    {
      "type": "content",
      "point": "POINT 04",
      "headline": "흩어진 데이터를 하나로 모은다",
      "text_align": "left",
      "text_valign": "bottom",
      "body": "CRM, 마케팅, 매출 등\n각각 다른 툴에 흩어져 있던 지표를\n{accent}하나의 실시간 대시보드{/accent}로 통합했다고 합니다\n데이터가 한 곳에 모이니까 판단이 빨라진다고 해요",
      "photo_hint": "sleek dark analytics dashboard on monitor screen, data charts glowing, modern workspace"
    },
    {
      "type": "content",
      "point": "POINT 05",
      "headline": "매일 아침 AI가 브리핑한다",
      "text_align": "right",
      "text_valign": "top",
      "body": "비즈니스 현황 요약과\n{accent}SWOT 분석{/accent}을 자동으로 받아본다고 해요\n사람이 리포트 만들 시간에\nAI가 이미 분석을 끝내놓는 구조입니다\n이런 시스템 하나쯤 갖고 싶지 않으신가요?",
      "photo_hint": "person reading AI report on tablet at morning coffee, warm lighting, modern office"
    },
    {
      "type": "content",
      "point": "POINT 06",
      "headline": "단순 챗봇과는 완전히 다르다",
      "text_align": "left",
      "text_valign": "middle",
      "body": "AIOS는 그냥 질문에 답하는 AI가 아니라\n기업의 {accent}모든 데이터와 맥락을 이해{/accent}하고\n자동으로 실행까지 하는 시스템이라고 해요\n챗봇을 넘어서 운영 체제 수준이라는 겁니다",
      "photo_hint": "futuristic AI brain neural network connected to business icons, holographic, dark moody"
    },
    {
      "type": "content",
      "point": "POINT 07",
      "headline": "우리도 할 수 있다",
      "text_align": "left",
      "text_valign": "top",
      "body": "거창하게 시작할 필요 없다고 해요\n매일 반복하는 업무 하나를 골라서\n{accent}AI에게 넘길 수 있는 형태{/accent}로 정리해보세요\n그게 나만의 AIOS의 시작이 된다고 합니다",
      "photo_hint": "person writing checklist on whiteboard, task automation workflow, bright modern office"
    },
    {
      "type": "content",
      "point": "핵심 정리",
      "headline": "AI 운영 체제의 핵심",
      "text_align": "left",
      "text_valign": "middle",
      "bullets": [
        "AI 도구보다 {accent}데이터 설계{/accent}가 먼저",
        "흩어진 지표를 하나로 모으는 게 핵심",
        "매일 반복하는 업무부터 자동화 시작",
        "챗봇이 아니라 {accent}운영 체제{/accent} 수준으로"
      ],
      "photo_hint": "connected data nodes forming a brain shape, minimalist infographic, clean design"
    },
    {
      "type": "cta",
      "summary": "AI를 단편적 도구로 쓰는 시대는 끝났다고 합니다.\n내 비즈니스 데이터를 하나로 연결하는\nAI 운영 체제, 준비되셨나요?",
      "action": "저장하고 나중에 다시 보세요!",
      "source": "Liam Ottley — AI Operating System (AIOS)"
    }
  ]
}
```

---

## 웹 편집기용 스타일 패밀리 (terminal / minimal / clean)

`python build_editor.py --input <JSON>` 으로 빌드하면 브라우저 편집기(editor.html)가 생성된다.
**표지 포함 전 카드를 편집기에서 렌더/편집/PNG 다운로드**한다 (표지는 mono 커버 룩을 HTML로 재현 — 글자·배경 사진 편집 가능).

문서 레벨 `style_family`로 패밀리를 정하고, 카드별 `layout`으로 배치를 고른다:

| `style_family` | 느낌 | 카드 `layout` |
|---|---|---|
| `"terminal"` | 테라코타 배경+배지+터미널 위젯 | `"standard"` `"terminal-top"` `"text-only"` `"terminal-hero"` |
| `"minimal"` | 크림 미니멀 (brodyautomates) | `"editorial"` `"list"` |
| `"clean"` | 상단 이미지+블랙 패널 (짐코딩풍) | `"clean"` |

```json
{
  "title": "카드뉴스 전체 제목",
  "handle_text": "AI TUSOL",
  "style_family": "terminal",
  "theme": { "preset": "claude" },
  "cards": [
    { "type": "cover", "style": "mono", "title": "커버 타이틀\n두 번째 줄", "bg_image": "assets/photo.jpg" },
    {
      "layout": "standard",
      "kicker": "FEATURE 01 / PROMPT CACHING",
      "headline": "일반 텍스트와 {accent}2톤 강조{/accent}를 섞는다.",
      "body": "본문 문단. {b}볼드 하이라이트{/b}도 지원.",
      "terminal": {
        "title": "api — prompt caching",
        "lines": [
          { "text": "$ 일반 라인" },
          { "text": "→ 액센트 라인", "accent": true }
        ]
      }
    },
    {
      "layout": "editorial",
      "kicker": "WHAT IT IS", "tag": "IN YOUR CHANNELS", "number": 1,
      "headline": "탭 속 챗봇이 아니라\n{accent}팀과 일하는 에이전트.{/accent}",
      "subtitle": "이탤릭 캡션 문장.",
      "image": "assets/mockup.png"
    },
    {
      "layout": "list",
      "tag": "SKILL 01", "copyright": "©2026", "number": 1,
      "title": "voice", "subtitle": "이탤릭 서브타이틀.",
      "label": "THE SKILL", "mono_label": "claude-skill / avoid-ai-writing",
      "heading": "이 스킬이 하는 일:",
      "bullets": ["항목 1", "항목 2", "항목 3"],
      "illustration": "assets/cli/notion_cli.png"
    },
    {
      "layout": "clean",
      "number": 1,
      "headline": "새 모델 맞아?\n{accent}이름만 바뀐 거{/accent} 아냐?",
      "body": "블랙 패널 본문. {accent}오렌지 강조{/accent}와 {b}볼드{/b} 지원.",
      "image": "assets/meme.jpg"
    },
    {
      "style": "cta_dark",
      "label": "SAVE THE POST",
      "title": "지금 저장하고\n{accent}하나씩 써보세요{/accent}",
      "body": "마무리 문장"
    }
  ]
}
```

- 한 덱은 한 패밀리로 구성 (위 JSON은 레이아웃 예시를 모은 것). 편집기 상단 [스타일] 버튼으로 전체 전환 가능
- CTA 카드는 `style: "cta_dark"`로 패밀리 공용. 레거시 `style:"feature"/"list"`도 자동 이관됨
- `theme.preset`: `"claude"`(테라코타 오렌지) / `"bw"`(블랙&화이트) / `"red"`(#BE2323)
- 이미지 경로는 JSON 파일 기준 상대경로 가능 — 빌드 시 base64로 임베드됨 (`bg_image`/`image`/`illustration`)
- 편집기 내부 `_ov` 필드(와이어프레임 이동/스케일/폭 오버라이드)는 JSON 내보내기에 포함 — 재빌드해도 유지
- 본문 카드 6~8장 + CTA 1장, 총 8~10장 구성 권장
