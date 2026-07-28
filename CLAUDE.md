# CLAUDE.md

Claude Code가 이 저장소에서 작업할 때 참고할 가이드.

## Project Overview

코드 기반 인스타그램 카드뉴스 PNG 생성기. **Pillow 단독**으로 다크 배경·타이포그래피·사진 합성·인용 위젯·줄별 하이라이트를 렌더링한다. **외부 AI API(Gemini 등) 사용 안 함** — 모든 렌더링은 로컬 코드로만 수행.

두 가지 스타일을 지원:
- `"glow"` — 다크레드 라디얼 글로우 배경 + POINT/헤드라인/본문 구조 (정보형)
- `"mono"` — **독백/에세이 포맷** (레퍼런스: `@ai_tusol` "세컨드 펭귄이 되기로 했다"). 순검정 배경 + 문단 단위 텍스트 + 레드 accent. 커버는 사진 배경 + 좌하단 줄별 레드 하이라이트 타이틀.

## Project Structure

```
Cardnews Agent/
├── cardnews_generator.py            ← Pillow 기반 PNG 생성기
├── build_editor.py                  ← 웹 편집기 빌더 (JSON → editor.html)
├── editor/template.html             ← 편집기 템플릿 (스타일 패밀리 3종 + 편집형 커버 + 와이어프레임)
├── sample_feature.json              ← terminal 패밀리 샘플 (standard/terminal-top/text-only)
├── sample_minimal.json              ← minimal 패밀리 샘플 (editorial/list)
├── sample_clean.json                ← clean 패밀리 샘플 (상단 이미지+블랙 패널)
├── sample_mono.json                 ← mono 스타일 5장 샘플 데이터
├── sample_cards.json                ← glow 스타일 샘플
├── HANDOFF.md                       ← 세션 핸드오프 문서 (다음 작업 참고용)
├── CLAUDE.md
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

# 웹 편집기 빌드 (스타일 패밀리 3종: terminal / minimal / clean)
python build_editor.py --input sample_feature.json
# → output/YYYY-MM-DD-Editor/editor.html 생성 → 브라우저로 열어 편집/PNG 다운로드
```

## 웹 편집기 (build_editor.py + editor/template.html)

카드뉴스 전체(표지 포함)를 브라우저에서 직접 편집하는 도구.

**스타일 패밀리 체계** — 문서 레벨 `style_family` + 카드별 `layout`. 상단 툴바 [스타일] 버튼으로 전체 전환(텍스트 보존, 렌더만 교체), 카드별 셀렉트로 레이아웃 변경:
| 패밀리 | 배경 | 레이아웃 |
|---|---|---|
| `terminal` (스타일 1) | 테라코타+배지+터미널 위젯 | `standard` / `terminal-top` / `text-only` / `terminal-hero` |
| `minimal` (스타일 2) | 크림 미니멀 | `editorial`(2톤 세리프풍 헤드라인+목업 슬롯) / `list`(꽃뱃지+불릿카드) |
| `clean` (스타일 3, 짐코딩풍) | 상단 이미지+블랙 패널 | `clean` (2톤 헤드라인 + 흰색(#FFFFFF) 본문, 이미지 없으면 그라데이션 폴백) |

- CTA(`style: "cta_dark"`)는 패밀리 공용 마무리 카드. 레거시 `style:"feature"/"list"`는 자동 이관(migrate)
- **표지도 HTML로 렌더·편집 가능** — mono 커버 룩(사진+하단 그라데이션+줄별 레드 하이라이트)을 CSS로 재현. 줄별 하이라이트는 `box-decoration-break: clone`이라 편집·줄바꿈에도 유지. 하이라이트 색은 카드 `accent_color`(기본 #BE2323)
- **와이어프레임 편집(Canva식)**: 블록 클릭 → 파란 박스+핸들. ✥=이동, 모서리=글자까지 스케일(텍스트는 fontSize, 터미널 등 컨테이너는 zoom), 좌우 엣지=폭만. `_ov[key]`에 `x/y/w/fs/zm` 저장 → 인라인 스타일이라 PNG·JSON에 그대로 반영
- **이미지 팬(Canva식)**: cover로 잘린 이미지(clean 상단 미디어, mono 커버 배경)를 **직접 드래그**하면 프레임 안에서 사진 위치 이동 — `object-position` 조정, `_ov["__img:<필드>"]`에 `px/py`(%) 저장. contain 이미지(에디토리얼 목업 등)는 잘림 여분이 없어 팬 비활성
- 카드 안 모든 텍스트 편집 가능 (SWIPE →, 페이지 라벨, Follow → 등 고정 텍스트 포함 — `swipe_text`/`page_label`/`follow_text` 필드)
- **텍스트 정렬**: 블록 선택 → 우측 패널 [좌|중|우] 버튼. `_ov[key].ta`에 저장(인라인 `text-align`)돼 PNG·JSON·localStorage·초기화 자동 연동. 활성 버튼 재클릭 시 기본 정렬 복귀
- **카드 순서 조정(Canva식)**: 각 카드 우상단 `.reorder`(↑/↓)로 `state.cards` 인접 스왑 후 `renderAll`. 표지는 버튼 미부여(맨 앞 고정), 첫 콘텐츠의 ↑·마지막의 ↓는 `disabled`(표지 자리 침범 방지). slot-tools는 `.card-scale` 밖 `.ui`라 PNG에 미포함
- **핸들 마크(AI TUSOL) 비표시**: 모든 카드 렌더(터미널 크레딧·클린 알약·에디토리얼/리스트/CTA)에서 `__handle` span 제거 — 카드 위엔 계정 마크가 찍히지 않는다(터미널 상단은 페이지번호만). `state.handle_text`는 인스타 미리보기 계정명으로만 사용
- **인스타 실시간 미리보기**: 우측 패널 상단에 인스타 게시물 목업(상태바·프로필헤더·♡💬✈🔖·좋아요수·캡션·하단탭바, 아이콘 인라인 SVG). `updatePhone()`가 `phoneIdx` 카드를 `cloneNode`→`scale(w/1080)`로 미러링, `saveState()`의 `schedulePhone()`(rAF 스로틀)로 모든 편집이 실시간 반영. `focusin` 시 편집 중 카드로 자동 포커스, 하단 `‹ n/total ›`로 스와이프. 폰은 편집 UI라 PNG/JSON과 무관
- 마크업: `{accent}...{/accent}` 2톤 강조, `{b}...{/b}` 볼드
- 테마: `theme.preset` = `"claude"`(테라코타) / `"bw"` / `"red"`(#BE2323) + 배경/액센트/강조색 커스텀 피커
  - **액센트는 프리셋 3종 모두 `#E72323` 고정** — 어떤 프리셋을 골라도 강조색이 흔들리지 않게 통일한 값. 카드별 커스텀 피커로만 덮어쓸 수 있다
- 이미지 교체는 **더블클릭** (단일 클릭은 와이어프레임 선택), 글자 크기/굵기(가변폰트 100~900)/자간/행간/색상 슬라이더, 카드 복제/삭제/추가, 카드별 1080×1350 PNG 다운로드, JSON 재내보내기, localStorage 자동 저장
- editor.html은 폰트+이미지 base64 임베드로 self-contained (~9MB) — file:// 더블클릭으로 동작

### 편집기 시행착오 (중요)
- PNG 내보내기는 SVG `foreignObject` 방식. **blob URL로 SVG를 로드하면 Chrome이 캔버스를 taint시켜 toBlob이 실패** → 반드시 `data:image/svg+xml` URI 사용
- SVG-as-image 안에서는 외부 리소스 로딩 금지 → 폰트/이미지 전부 data URI 임베드 필수 (file://에선 fetch도 막힘)
- 색상 입력(`<input type=color>`)에 브라우저 폼 복원이 가짜 input 이벤트를 발화할 수 있음 → `e.isTrusted` 체크 필수
- **`<select>`(레이아웃 셀렉트)도 동일** — 폼 복원발 가짜 change가 카드 레이아웃/필드를 통째로 오염시킴. change 핸들러에 `e.isTrusted` 가드 + `autocomplete="off"` 필수
- PNG 내보내기 시 빈 이미지 슬롯은 제거하되, **clean 상단 미디어는 레이아웃 골격이라 유지**(안내 문구만 비움) — 제거하면 블랙 패널이 위로 밀려 상단 여백이 무너짐

기본 출력: `output/YYYY-MM-DD-Cardnews/01.png, 02.png, ...`
같은 날 2회 이상 실행 시: `YYYY-MM-DD-Cardnews(2)/` 형식으로 번호 부여.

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
