# HANDOFF — Cardnews Agent

**작성일**: 2026-04-15
**상태**: mono 스타일 1차 구현 완료, 다음 작업 대기

이 문서는 `/clear` 이후 새 세션에서 작업을 이어받기 위한 요약이다. CLAUDE.md는 **현재 상태의 스펙**, 이 파일은 **지금까지의 작업 흐름 + 다음에 할 일**을 담는다.

---

## 1. 프로젝트 요약

코드(Pillow) 기반 인스타 카드뉴스 PNG 생성기. Gemini/Anthropic 등 **외부 AI API는 일절 사용하지 않는다**. 사용자가 JSON으로 카드 데이터와 사진 경로를 넣으면 `python cardnews_generator.py --input X.json`으로 PNG가 출력된다.

- 원본: `Monkkim/marketing-agent`(private) 레포에서 카드뉴스 파트만 추출
- 폰트: **Pretendard Variable** (`fonts/PretendardVariable.ttf`, v1.3.9) — ExtraBold 중심
- 출력: 1080×1350 (4:5) PNG

---

## 2. 지금까지 한 일 (시간순)

1. **레포 클론·정리**
   - `Monkkim/marketing-agent` 클론 후 카드뉴스 관련 파일만 남기고 정리
   - 삭제: Threads 게시 스크립트 3개, `marketing/newsletter/thread/post-th` 스킬, `youtube_summarizer.py`, `test_photo.py`, `.claude/agents/youtube-researcher.md`, 과거 `output/*`, `youtube-channels.md`
   - 유지: `cardnews_generator.py`, `.claude/skills/cardnews/`, `fonts/`, `assets/profile.jpg`, `.claude/settings*.json`

2. **Gemini 제거** (`cardnews_generator.py`)
   - 삭제 함수: `generate_photo_bg`, `generate_content_photo`, `generate_3d_icon`
   - 삭제 import: `google.genai`, `dotenv`, `io`
   - `main()`에서 `load_dotenv` / `GEMINI_API_KEY` 체크 / `client = genai.Client(...)` 제거
   - asset 생성 루프에서 `icon_hint` / `bg_hint` / `photo_hint`의 AI 생성 분기 제거 (빈 프레임 또는 글로우 폴백)

3. **폰트 교체**
   - `NotoSansKR-Variable` → `PretendardVariable`
   - `orioncactus/pretendard` v1.3.9 공식 릴리스에서 다운로드
   - `load_fonts()`에서 title/headline/summary/action/category/brand/point/quote_name을 **ExtraBold**로 승격

4. **Mono 스타일(독백 포맷) 추가** ← **핵심 디자인 오버홀**
   - 레퍼런스: `@ai_tusol` "세컨드 펭귄이 되기로 했다" 12장 캐러셀
   - 기존 glow 스타일은 그대로 유지, `style: "mono"` 분기 추가(하위호환)
   - 신규 함수:
     - `create_black_bg()` — 순검정 배경
     - `render_mono_cover(img, card, fonts)` — 하단 그라데이션 + 줄별 레드 하이라이트
     - `render_mono_content(img, card, fonts)` — 문단 단위 본문(`\n\n` 구분)
     - `_count_wrapped_lines()` — 래핑된 줄 수 계산 헬퍼
   - 신규 폰트 키: `mono_title`(102 ExtraBold), `mono_body`(34 SemiBold), `mono_caption`(22 Medium)
   - `render_card`에 `if style == "mono":` 분기 삽입

5. **커버 디자인 세부 조정** (사용자 피드백 반복)
   - 초기: 좌하단 솔리드 레드 박스 → **줄별 하이라이트**로 변경
   - 박스 통짜 X, 각 줄 텍스트 폭에 맞춰 레드 사각형만 그림
   - 위치: x=76 (좌측 7%), y=870 (하단 1/3 라인)
   - 폰트: 44 → 51 → 102 (점진적 확대, 최종 102px)
   - 하단 그라데이션 추가 (글로우 스타일에서 차용, `MONO_TITLE_Y - 150`부터 350px 페이드)
   - 상단 오버레이 제거 — 배경 사진 원본 밝기 유지
   - 커버에서 **프로필 footer 생략** (풀블리드)

6. **본문 카드 간격 미세조정**
   - 줄간격(문단 내): `line_h × 1.22` → **1.18**
   - 문단 사이 gap: `line_h × 1.10` → **0.75**

7. **샘플 5장 생성** (`sample_mono.json`, `output/mono/`)
   - 1: 커버 (배경 사진 `/Users/user/Desktop/46af6a94-c374-468f-9dfb-e82526e40ab7.png`)
   - 2~5: 독백 본문 (펭귄 비유, 퍼스트/세컨드 펭귄 스토리)

---

## 3. 현재 파일 상태

| 파일 | 용도 | 최근 상태 |
|---|---|---|
| `cardnews_generator.py` | 메인 생성기 (mono + glow) | 동작 확인 완료 |
| `sample_mono.json` | mono 5장 샘플 | 커버에 실제 사진 경로 포함 |
| `sample_cards.json` | glow 샘플 (하위호환 테스트용) | 동작 확인 완료 |
| `fonts/PretendardVariable.ttf` | 메인 폰트 | ✓ |
| `fonts/NotoSansKR-Variable.ttf` | 폴백 | ✓ |
| `assets/profile.jpg` | 프로필 원형 이미지 | ✓ |
| `.claude/skills/cardnews/SKILL.md` | `/cardnews` 스킬 | **⚠ mono 미반영** — 갱신 필요 |
| `.claude/skills/cardnews/example.md` | JSON 구조 가이드 | **⚠ mono 미반영** — 갱신 필요 |
| `CLAUDE.md` | 프로젝트 가이드 | 이번 세션에서 갱신 완료 |
| `HANDOFF.md` | 이 파일 | 이번 세션에서 생성 |

⚠ = 다음 세션에서 업데이트해야 할 항목

---

## 4. 핵심 디자인 상수 (튜닝 포인트)

`cardnews_generator.py` 상단부에 정의됨.

```python
# 캔버스
W, H = 1080, 1350              # 4:5 인스타 세로
SAFE_TOP, SAFE_BOTTOM = 135, 1215  # 1:1 세이프존

# Mono 커버 타이틀
MONO_TITLE_X = 76              # 좌측 ~7% (= 108 - 3% of W)
MONO_TITLE_Y = 870             # 하단 1/3 라인
MONO_HL_PAD_X = 14             # 줄별 하이라이트 좌우 패딩
MONO_HL_PAD_Y_TOP = 2
MONO_HL_PAD_Y_BOT = 4
# → 하단 그라데이션: MONO_TITLE_Y - 150 부터 350px 페이드, max alpha 200

# Mono 본문 (render_mono_content 안)
body_sp = int(line_h × 1.18)   # 문단 내 줄간격
para_gap = int(line_h × 0.75)  # 문단 사이 gap

# 폰트 크기 (load_fonts)
mono_title    = 102 ExtraBold
mono_body     =  34 SemiBold
mono_caption  =  22 Medium
```

---

## 5. 다음 작업 후보 (우선순위)

### A. 픽토그램/인포그래픽 지원 🚀 (사용자가 다음으로 하겠다고 명시함)
레퍼런스 카드에 나온 다리 라인아트, 펭귄 실루엣, 음식→펭귄 화살표 도식 등을 코드로 표현.

**접근 옵션**:
1. **Pillow `ImageDraw` 기본 도형** — 선/원/사각형 조합으로 간단한 픽토그램. 의존성 추가 없음. 한계: 복잡한 실루엣은 힘듦.
2. **SVG 에셋 라이브러리** — `assets/pictograms/`에 미리 준비한 PNG/SVG 아이콘을 로드해서 배치. Pillow로 PNG 얹으면 됨. 권장.
3. **`cairosvg` 도입** — SVG를 PNG로 런타임 변환. 의존성 1개 추가. 대량 아이콘 사용 시 유리.

**추천 구현 순서**:
1. `.claude/skills/cardnews/pictograms/` 폴더에 투명 배경 PNG 10~20개 모음(펭귄 실루엣/다리/화살표/물고기/체크마크 등)
2. JSON에 `"pictogram": "penguin_silhouette"` 필드 추가 → 카드 렌더 시 해당 PNG를 지정 위치에 `.paste()`
3. 위치/크기 옵션: `"pictogram_position": "top-right" / "bottom-right" / ...`, `"pictogram_size": 320`

### B. Mono 스킬 문서 갱신
- `.claude/skills/cardnews/SKILL.md`: 현재 glow 기준만 설명됨 → `style: "mono"` 설명 + 독백 포맷 작성 가이드 추가
- `.claude/skills/cardnews/example.md`: JSON 구조 테이블에 `style` 필드 추가, mono 예시 블록 추가

### C. Full 12장 샘플 JSON
레퍼런스 12장을 그대로 구현해서 `sample_mono_full.json`으로 저장 → 재사용 가능한 레이아웃 템플릿 확보.

### D. Mono accent_color 오버라이드
glow에는 이미 `card["accent_color"]` 지원됨 → `render_mono_cover`와 `render_mono_content`에도 동일 파싱 로직 적용.

### E. 저장/공유 편의
- CLI 플래그 `--open` — 생성 후 Finder/이미지뷰어로 바로 열기
- `--preview` — 첫 장만 생성해서 빠른 확인

---

## 6. 자주 쓰는 명령

```bash
# mono 샘플 재생성
python cardnews_generator.py --input sample_mono.json --output-dir output/mono

# glow 하위호환 테스트
python cardnews_generator.py --input sample_cards.json --output-dir output/sample

# 결과 Finder에서 열기
open "/Users/user/My Agent/Cardnews Agent/output/mono"

# 구문 체크만
python3 -c "import ast; ast.parse(open('cardnews_generator.py').read())"
```

---

## 7. 사용자 지시사항 누적 (중요 결정들)

- **외부 AI API 금지** — 코드만으로 렌더링 (처음 제거함)
- **Pretendard ExtraBold 우선** — 모든 타이틀/헤드라인/본문 강조는 ExtraBold
- **레드 하이라이트는 줄별** — 통짜 박스 X, 각 줄 텍스트 폭에 맞춤
- **mono 커버는 프로필 footer 없음** — 풀블리드 유지
- **사진은 사용자가 직접 제공** — `bg_image` / `photo` 필드 경로 주입
- **인포그래픽은 다음 단계** — 이번 세션에서는 미구현

---

## 8. 알려진 이슈 / 한계

- `_count_wrapped_lines`는 공백 기반 워드랩 가정 — 한국어는 줄바꿈(`\n`)을 직접 넣는 게 안전
- mono 본문에 사진(`photo`) 넣으면 `place_content_photo`가 glow 기준 위치로 배치 — mono 전용 포토 슬롯 튜닝 필요 시 별도 함수화
- `render_mono_content`에서 `accent_color` 오버라이드 미지원 (glow만 지원)
- 샘플 1장의 절대 경로(`/Users/user/Desktop/...`)가 `sample_mono.json`에 박혀있음 — 다른 머신에서 재현 시 경로 교체 필요

---

## 9. 세션 재개 체크리스트

1. `ls output/mono/` — 마지막으로 만든 PNG 5장 있는지
2. `python cardnews_generator.py --input sample_mono.json --output-dir /tmp/test` — 재생성 동작 확인
3. 위 "다음 작업 후보"에서 사용자가 선택한 항목부터 진행
4. 디자인 미세조정 요청이면 §4 상수 기준으로 튜닝
