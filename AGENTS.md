# AGENTS.md

Codex가 이 저장소에서 작업할 때 참고할 가이드.

> 새 Codex 채팅은 이 저장소 루트의 `AGENTS.md`를 우선 읽는다. 별도 `Codex.md`를 만들 필요 없이, Claude Code용 `CLAUDE.md`와 동일한 프로젝트 맥락을 이 파일에 유지한다.

## Project Overview

코드 기반 인스타그램 카드뉴스 PNG 생성기. **Pillow 단독**으로 다크 배경·타이포그래피·사진 합성·인용 위젯·줄별 하이라이트를 렌더링한다. **외부 AI API(Gemini 등) 사용 안 함** — 모든 렌더링은 로컬 코드로만 수행.

두 가지 스타일을 지원:
- `"glow"` — 다크레드 라디얼 글로우 배경 + POINT/헤드라인/본문 구조 (정보형)
- `"mono"` — **독백/에세이 포맷** (레퍼런스: `@ai_tusol` "세컨드 펭귄이 되기로 했다"). 순검정 배경 + 문단 단위 텍스트 + 레드 accent. 커버는 사진 배경 + 좌하단 줄별 레드 하이라이트 타이틀.

## Project Structure

```
Cardnews Agent/
├── cardnews_generator.py            ← Pillow 기반 PNG 생성기 (유일한 엔트리)
├── sample_mono.json                 ← mono 스타일 5장 샘플 데이터
├── sample_cards.json                ← glow 스타일 샘플
├── HANDOFF.md                       ← 세션 핸드오프 문서 (다음 작업 참고용)
├── AGENTS.md                       ← Codex용 작업 가이드 (새 채팅에서 자동 참고)
├── CLAUDE.md                       ← Claude Code용 작업 가이드
├── .gitignore
├── fonts/
│   ├── PretendardVariable.ttf       ← 메인 폰트 (ExtraBold 중심)
│   └── NotoSansKR-Variable.ttf      ← 폴백/기존 호환용
├── assets/profile.jpg               ← 인스타 프로필 이미지 (하단 좌측)
├── output/                          ← 생성된 PNG 저장 위치
└── .claude/
    ├── settings.json, settings.local.json
    └── skills/cardnews/
        ├── SKILL.md                 ← /cardnews 스킬 정의
        └── example.md               ← JSON 구조 + 예시
```

## 사용 방법

```bash
# 카드뉴스 생성 (JSON 입력 → PNG 출력)
python cardnews_generator.py --input <JSON파일>

# 출력 폴더 지정
python cardnews_generator.py --input sample_mono.json --output-dir output/mono
```

기본 출력: `output/YYYY-MM-DD-Cardnews/01.png, 02.png, ...`
같은 날 2회 이상 실행 시: `YYYY-MM-DD-Cardnews(2)/` 형식으로 번호 부여.

## Codex 작업 규칙

- 이 저장소에서는 **외부 AI API를 호출하지 않는다.** 이미지 생성, Gemini, Anthropic API 없이 로컬 JSON + Pillow 렌더링만 사용한다.
- 카드뉴스 요청이 오면 먼저 이 파일과 `.claude/skills/cardnews/SKILL.md`, `.claude/skills/cardnews/example.md`를 참고한다.
- 사용자가 긴 원고를 주면 임의 요약/삭제하지 말고, 요청한 최대 장수 안에서 글자 크기와 카드 병합으로 조절한다.
- JSON은 지침대로 `output/`에 임시 파일로 만들고, 렌더 후 임시 JSON은 삭제한다.
- 최종 PNG는 기본 규칙인 `output/YYYY-MM-DD-Cardnews/01.png ...` 형태로 남긴다.
- 같은 작업의 중간 출력 폴더가 여러 개 생기면, 사용자가 별도로 보존 요청하지 않는 한 **최신 결과만 남기고 정리**한다.
- 로컬에서 `python`이 없으면 `python3 cardnews_generator.py --input ...`로 실행한다.
- 렌더 후 대표 카드 PNG를 직접 열어 텍스트 넘침, 폰트 깨짐, 커버 크롭, 문단 간격을 확인한다.

## Mono 독백 카드 작성 규칙

- 독백형 카드뉴스는 기본적으로 `style: "mono"`를 사용한다.
- 본문은 문단 단위로 구성한다. `\n\n`은 문단 사이 큰 간격, `\n`은 같은 문단 안의 단순 줄바꿈이다.
- 사용자가 “문단 만들지 말고 줄바꿈만”이라고 하면 `\n`만 넣고 `\n\n`은 넣지 않는다.
- 사용자가 “문장 끝 마침표 빼”라고 하면 일반 문장 끝의 `.`은 제거하되, `Q.` 같은 질문 라벨 표기는 유지한다.
- Q&A 독백 카드에서는 질문 문단을 `{accent}Q. ...{/accent}`로 감싸 빨간색으로 강조한다.
- Q 문단을 본문보다 크게 보이게 할 때는 해당 카드 첫 문단에 `mono_heading_size`를 지정한다. 예: 본문 `mono_body_size: 40`, 질문 `mono_heading_size: 48`.
- 한자가 포함되어 Pretendard에서 네모로 깨지면 해당 카드에 `"mono_body_font": "noto"`를 지정해 `NotoSansKR-Variable.ttf`로 본문을 렌더한다.
- 커버 이미지는 `bg_image`에 절대경로를 넣는다. mono 커버는 프로필 footer 없이 풀블리드로 렌더된다.
- 커버용 이미지가 이미 1080×1350이면 그대로 쓰고, 아니면 `load_local_image()`가 4:5 크롭/리사이즈한다.

## 카드 JSON 구조 (요약)

```json
{
  "title": "카드뉴스 전체 제목",
  "cards": [
    {
      "type": "cover",
      "style": "mono",                         // "mono" 또는 "glow" (기본)
      "title": "세컨드 펭귄이\n되기로 했다",
      "bg_image": "/abs/path/to/photo.jpg"     // 선택: 배경 사진
    },
    {
      "type": "content",
      "style": "mono",
      "text_valign": "middle",                  // top | middle(기본) | bottom
      "mono_heading_size": 48,                   // 선택: 첫 문단(Q 등)을 크게
      "mono_body_size": 40,                      // 선택: 본문 크기 오버라이드
      "mono_body_font": "noto",                  // 선택: 한자 깨짐 방지용 Noto 본문 폰트
      "body": "문단 1\n\n문단 2 — {accent}강조{/accent}\n\n문단 3"
    },
    {
      "type": "content",
      "style": "glow",
      "point": "POINT 01",
      "headline": "단정조 헤드라인",
      "body": "본문\n{accent}키워드{/accent}",
      "photo": "/abs/path/to/photo.jpg"
    },
    {
      "type": "cta",
      "style": "mono",
      "body": "마지막 문단\n\n끝까지 읽어주셔서 감사합니다:)",
      "source": "출처 텍스트"
    }
  ]
}
```

### `style` 필드 동작
| 값 | 배경 | 구조 |
|---|---|---|
| `"glow"` (기본) | 다크레드 글로우 or `bg_image` | POINT + headline + body (정보형) |
| `"mono"` | 순검정 or `bg_image` | 문단(`\n\n`)만 (독백형) |

- `style` 필드를 생략하면 `glow`로 동작 — **기존 카드 하위호환 보장**.
- `\n\n`(빈 줄)이 문단 구분자, `\n`은 단순 줄바꿈.
- `{accent}...{/accent}` 마크업 → 레드(#BE2323/#E64137) 렌더링.
- `mono_body_size`, `mono_heading_size`, `mono_body_weight`, `mono_heading_weight`로 카드별 글자 크기/굵기를 조절할 수 있다.
- `mono_body_font: "noto"`를 지정하면 해당 mono 본문 카드의 body 폰트가 Noto Sans KR로 바뀐다.

## 주요 컴포넌트 — `cardnews_generator.py`

### 배경
- `create_glow_bg(idx)` — 다크 배경 + 레드 라디얼 글로우 (glow 스타일용)
- `create_black_bg()` — 순검정 (#000) (mono 스타일용)
- `load_local_image(path)` — 로컬 이미지 4:5 비율 크롭 + 1080×1350 리사이즈
- `apply_dark_overlay(img, opacity)` — 다크 오버레이

### Mono 스타일 렌더러
- `render_mono_cover(img, card, fonts)` — 하단 그라데이션 + **줄별 레드 하이라이트** 타이틀
  - 하이라이트는 각 줄의 텍스트 폭만큼만 (통짜 박스 X)
  - 하단 글로우: `grad_start = MONO_TITLE_Y - 150`, 350px에 걸쳐 alpha 0→200
- `render_mono_content(img, card, fonts)` — 순검정 위에 문단 단위 본문
  - `\n\n`으로 문단 분리, 문단 사이 `line_h × 0.75` gap, 문단 내 `line_h × 1.18`
  - `text_valign` 지원 (top/middle/bottom)
  - `source` 필드 있으면 마지막 문단 아래 회색 캡션
  - `mono_body_size`, `mono_heading_size`, `text_y_offset`, `mono_body_font` 지원

### Mono 스타일 상수 (조정 가능)
```python
MONO_TITLE_X = 76           # 타이틀 X — 카드 좌측에서 ~7%
MONO_TITLE_Y = 870          # 타이틀 Y — 하단 1/3 라인
MONO_HL_PAD_X = 14          # 줄별 하이라이트 좌우 패딩
MONO_HL_PAD_Y_TOP = 2       # 상단 패딩
MONO_HL_PAD_Y_BOT = 4       # 하단 패딩
```

### Glow 스타일 렌더러 (기존)
- `render_cover` / `render_content` / `render_cta` — POINT·헤드라인·본문·디바이더
- `place_content_photo`, `place_placeholder_frame` — 사진 프레임
- `render_quote_widget`, `place_quote_widget` — 글래스모피즘 인용 위젯

### 공통
- `render_card(card, idx, total, fonts, assets)` — style 분기 + 공통 프로필 footer 호출
  - mono 커버는 **프로필 footer 없이 풀블리드** (레퍼런스 일치)
- `draw_common` — 하단 좌측 프로필 (이름 + 핸들)
- `load_fonts()` — 모든 폰트 weight를 한 번에 로드

### 폰트 (Pretendard Variable, ExtraBold 중심)
```python
"title":        80px ExtraBold     # glow 커버 타이틀
"headline":     56px ExtraBold     # glow 콘텐츠 헤드라인
"summary":      36px ExtraBold     # glow CTA 요약
"body":         26px SemiBold      # glow 본문
"action":       28px ExtraBold     # glow CTA 액션
"subtitle":     28px SemiBold
"category":     22px ExtraBold     # glow POINT/카테고리
"brand":        18px ExtraBold     # 프로필 이름
"handle":       15px Medium        # 프로필 핸들
"source":       18px Medium
"point":        22px ExtraBold
"counter":      16px SemiBold
"quote_name":   28px ExtraBold
"quote_handle": 22px Medium
"quote_text":   32px Bold
"mono_title":   102px ExtraBold    # mono 커버 타이틀 (줄별 하이라이트)
"mono_body":    34px SemiBold      # mono 본문
"mono_caption": 22px Medium        # mono 출처 캡션
```

## Dependencies

- `Pillow` — 이미지 합성 (가변 폰트 지원 필요)

설치:
```bash
pip install Pillow
```

## Notes

- 출력 사이즈: **1080×1350px (4:5 세로형)** — 인스타그램 세로 피드 표준
- 1:1 세이프존: Y 135~1215 (YouTube/LinkedIn 정사각 크롭 대응)
- 모든 텍스트는 한국어
- `.env` / `GEMINI_API_KEY` 불필요 — 코드 전용
- 기본 카드 수: 8~10장 (최소 5장, 최대 12장)
- mono 스타일 레퍼런스: `@ai_tusol` "세컨드 펭귄이 되기로 했다" 12장
- mono 커버는 사진(`bg_image`)과 하단 그라데이션으로 임팩트 생성, 본문은 순검정에 텍스트만

## 다음 작업 후보 (HANDOFF.md 참고)

1. **픽토그램/인포그래픽** 지원 — Pillow 도형 or SVG 에셋
2. mono 스타일용 **10~12장 풀 샘플 JSON**
3. SKILL.md/example.md를 mono 구조 기준으로 갱신
4. 카드별 `accent_color` 오버라이드(이미 glow 지원) → mono에도 확장
