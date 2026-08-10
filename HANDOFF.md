# HANDOFF — Cardnews Agent

**작성일**: 2026-04-15 / **최종 갱신**: 2026-07-28
**상태**: 편집기 3기능(카드 순서조정·마크 제거·인스타 실시간 미리보기) 구현·검증·커밋 완료 (`feature/canva-upload-helpers`)

이 문서는 `/clear` 이후 새 세션에서 작업을 이어받기 위한 요약이다. CLAUDE.md는 **현재 상태의 스펙**, 이 파일은 **지금까지의 작업 흐름 + 다음에 할 일**을 담는다.

<!-- AUTO-CHECKPOINT:START -->
> **자동 체크포인트** — 2026-07-28 10:08 (트리거: compact) · 브랜치 `feature/canva-upload-helpers` · 최근 커밋 `d89618c HANDOFF.md 갱신: 2026-07-09 세션 이력(이미지 팬·텍스트 정렬·생성기 확장) 반영`
>
> 미커밋 변경:
> - `M CLAUDE.md`
> - `M HANDOFF.md`
> - `M editor/template.html`
> - `?? assets/fable5-now-showing.png`
> - `?? assets/hermes-agent-poster.png`
> - `?? assets/hermes-agent.png`
> - `?? sample_codex.json`
> 이 블록은 훅이 자동 갱신한다. 본문 이력이 이 시각보다 오래됐다면 문서 갱신을 고려할 것.
<!-- AUTO-CHECKPOINT:END -->

---

## 1. 프로젝트 요약

코드(Pillow) 기반 인스타 카드뉴스 PNG 생성기 + **브라우저 웹 편집기**. 외부 AI API는 일절 사용하지 않는다.

- 파이프라인 A (기존): JSON → `python cardnews_generator.py --input X.json` → PNG (glow/mono 스타일)
- 파이프라인 B (신규, 2026-07-08): JSON → `python build_editor.py --input X.json` → `editor.html` → 브라우저에서 직접 편집 → 카드별 1080×1350 PNG 다운로드
- 폰트: **Pretendard Variable** (`fonts/PretendardVariable.ttf`, v1.3.9)
- 출력: 1080×1350 (4:5) PNG

---

## 2. 작업 이력 (시간순)

### 2026-04-15 세션 (초기 구축)
1. `Monkkim/marketing-agent`에서 카드뉴스 파트만 추출·정리, Gemini 의존성 전부 제거
2. 폰트 NotoSansKR → Pretendard Variable 교체, 주요 키 ExtraBold 승격
3. **Mono 스타일(독백 포맷)** 추가 — 레퍼런스 `@ai_tusol` "세컨드 펭귄" (순검정 배경 + 문단, 커버는 줄별 레드 하이라이트 + 하단 그라데이션, 프로필 footer 없음)
4. 커버 타이틀 102px, 줄간격 1.18 / 문단 gap 0.75 등 미세조정

### 2026-04~06 (중간 세션들)
- accent_color 오버라이드(glow), output 날짜별 폴더, Threads 게시 시스템(이후 분리), mono 스타일 커밋, Canva 업로드 헬퍼 2종

### 2026-07-08 세션 1차 (웹 편집기)
사용자 요구: 표지는 기존 Pillow 유지, **본문 카드를 @brodyautomates 레퍼런스 스타일로 교체**하고, 웹에서 텍스트/이미지/글자 크기·굵기를 직접 수정 + 카드별 PNG 다운로드.

1. **폴더 정리**: 루트의 ad-hoc JSON 3개(`cards_recent_thoughts` 등) → `data/`로 이동, `.DS_Store`/`data/` gitignore 추가
2. **`editor/template.html`** (신규, 핵심 산출물): 서버 없는 단일 HTML 편집기
   - 카드 스타일 3종: `feature`(테라코타 배경+다크 배지+2톤 헤드라인+터미널 위젯+점선 코너), `list`(크림 배경+꽃모양 넘버 뱃지+대형 타이틀+세리프 이탤릭 서브+다크네이비 불릿카드+일러스트), `cta_dark`(다크 라디얼+중앙 대형 타이포)
   - 테마: `claude`/`bw`/`red`(#BE2323) 프리셋 + 배경/액센트/강조 커스텀 피커 (CSS 변수를 카드 요소 인라인으로 주입 — 내보내기에 테마 포함되게)
   - 편집: contenteditable 인라인 수정, 우측 패널(크기/굵기 100~900/자간/행간/색), 선택영역 강조·볼드, 이미지 업로드(FileReader dataURL), 터미널 라인·불릿 추가/삭제/액센트 토글, 카드 복제/삭제/스타일 전환/추가
   - 내보내기: SVG foreignObject → 캔버스 1080×1350 → PNG (카드당 ~1.1초). JSON 재내보내기(`{accent}`/`{b}` 마크업으로 역직렬화). localStorage 자동 저장 + "원본으로 초기화"
3. **`build_editor.py`** (신규): 커버는 `cardnews_generator.render_card` 재사용해 Pillow로 렌더 → base64 임베드. 폰트(6.7MB)·일러스트도 base64 임베드 → self-contained ~11MB HTML. 기본 출력 `output/YYYY-MM-DD-Editor/editor.html`
4. **`sample_feature.json`** (신규): 커버(mono) + feature 2장 + list 1장 + cta_dark 1장
5. **브라우저 실전 검증** (claude-in-chrome + localhost 서버): 3종 스타일 렌더 확인, 내보낸 PNG가 화면과 픽셀 일치, 실다운로드 1080×1350 확인, 텍스트 편집→상태 동기화/오버라이드/테마 전환/재렌더 유지 전부 통과
6. **문서 갱신**: CLAUDE.md(편집기 섹션+시행착오), `.claude/skills/cardnews/example.md`(새 스키마 예시)

**버그 2건 발견·수정** (CLAUDE.md 시행착오 섹션에도 기록):
- Chrome에서 **blob URL로 SVG 로드 시 캔버스 taint** → toBlob 실패. `data:image/svg+xml` URI로 교체해 해결
- 브라우저 폼 복원이 `<input type=color>`에 가짜 input 이벤트 발화 → 테마색 오염. `e.isTrusted` 가드로 해결

### 2026-07-08 세션 2차 (편집기 대개편: 커버 편집 + 와이어프레임 + 패밀리)
사용자 요구 5가지: ① 표지 룩 유지 + 글자 편집 가능 ② 와이어프레임 박스 조절(글자 연동, **Canva식 확정**) ③ 카드 안 모든 텍스트 편집 ④ 스타일 패밀리 3종(먼저 스타일 지정 후 제작, 카드별 배치 버튼) ⑤ 폰트는 **Pretendard 단일**(세리프 임베드 안 함, 사용자 확정).

1. **편집형 HTML 커버**: Pillow PNG 임베드 제거 → mono 커버 룩을 CSS로 재현 (left 76/top 851, 102px ExtraBold, `box-decoration-break: clone` 줄별 하이라이트, 그라데이션 top 720px부터 350px). 커버 `bg_image`는 data URL 임베드, 편집·와이어프레임·PNG 내보내기 전부 본문과 동일 파이프라인. 하이라이트 색은 `accent_color`(기본 #BE2323)
2. **와이어프레임(Canva식)**: 블록 클릭 → #wire 오버레이(✥ 이동 / 모서리 4개 / 좌우 엣지). 코너=텍스트 fontSize·컨테이너 zoom 비례 스케일, 엣지=폭만, 몸통=translate 이동. `_ov[key]`에 `x/y/w/fs/zm` 저장 → 인라인 스타일이라 PNG·JSON에 자동 반영. 드래그 delta는 줌 배율로 나눠 실좌표 환산
3. **스타일 패밀리**: 문서 `style_family`(terminal/minimal/clean) + 카드 `layout`. terminal=`standard/terminal-top/text-only/terminal-hero`, minimal=`editorial/list`, clean=단일(상단 이미지+블랙 패널+넘버 서클). 툴바 패밀리 픽커(전체 변환·필드 보존) + 카드별 레이아웃 셀렉트(+CTA 전환). 레거시 `style:"feature"/"list"` 자동 migrate
4. **전 텍스트 편집**: `swipe_text`/`page_label`/`follow_text` 등 고정 문구도 data-bind로 편집 가능. 이미지 교체는 **더블클릭**으로 변경(단일 클릭=와이어프레임 선택)
5. **build_editor.py**: 커버 Pillow 렌더 제거, 임베드 필드 `illustration/image/bg_image`. 결과물 9.2MB(이전 10.8)
6. **샘플 3종**: sample_feature(터미널)/sample_minimal/sample_clean + CLAUDE.md·example.md 갱신

**버그 2건 추가 발견·수정** (CLAUDE.md 시행착오에도 기록):
- **폼 복원이 `<select>`에도 가짜 change 발화** → 레이아웃/필드 통째 오염(미니멀 덱이 터미널 카드로 변조). change 핸들러 `e.isTrusted` 가드 + `autocomplete="off"`로 해결
- PNG 내보내기의 빈 이미지 슬롯 제거가 clean 카드 골격을 무너뜨림(넘버 서클 잘림) → clean 상단 미디어는 유지하고 안내 문구만 비움

**검증**(localhost + claude-in-chrome; 이번 세션은 확장 스크린샷이 불안정해 JS 검증 + PNG를 로컬 수신 서버(POST 8743)로 받아 시각 확인): 커버 편집/하이라이트 유지/픽셀 #BE2323 일치·Pillow 룩 동등, 와이어프레임 이동/코너/엣지 → 내보내기 반영, 패밀리 전환·레이아웃 렌더(standard/terminal-top/text-only/editorial/list/clean±이미지), 고정 텍스트 편집, JSON에 style_family/layout/_ov 포함 — 전부 통과.

### 2026-07-09 세션들 (병행 작업: 이미지 팬 + 텍스트 정렬 + 생성기 확장)
같은 저장소에서 두 세션이 병행 작업. 충돌 방지를 위해 텍스트 정렬은 **git worktree**(`feature/text-align` 브랜치)에서 개발·검증 후 본 저장소에 재적용하는 방식으로 통합.

1. **이미지 팬(Canva식)** (병행 세션): cover로 잘린 이미지(clean 상단 미디어, mono 커버 배경)를 드래그해 프레임 안에서 위치 이동 — `object-position` 조정, `_ov["__img:<필드>"]`에 `px/py`(%) 저장. contain 이미지는 팬 비활성
2. **텍스트 정렬 (좌/가운데/우)** (이 세션): 블록 선택 → 우측 패널 `[좌|중|우]` 버튼. `_ov[key].ta`에 저장(인라인 `text-align`) → PNG/JSON/localStorage/fReset 자동 연동. 활성 버튼 재클릭 시 기본 정렬 복귀. 설계 문서는 `feature/text-align` 브랜치의 `docs/superpowers/specs/2026-07-09-text-align-design.md`
   - 검증(localhost + chrome JS): 적용/토글/재렌더 유지/fReset/localStorage(400ms 디바운스 주의)/이미지 팬 `px/py`와 `applyOvTo` 공존 — 전부 통과
3. **생성기 mono 커버 파라미터화**: `mono_title_x/y/size`, `side_art`(+`side_art_size/x/y`), `load_font` 폰트 경로 인자 — 카드 JSON에서 커버 배치 오버라이드 가능
4. **AGENTS.md + `.agents/skills/`**: Codex용 프로젝트 가이드(CLAUDE.md 동등 맥락) 및 스킬 사본
5. **HANDOFF 자동화 훅**(`.claude/hooks/` + settings.json): SessionStart 자동 로드, PreCompact/SessionEnd 자동 체크포인트
6. **에셋 추가**: `assets/cli/`(CLI 로고·아트), `assets/skill-demos/`(디자인 스킬 데모 6종), jack-dorsey 사진 3장, `design_skills_cards.json`(clean 패밀리 실전 덱)

### 2026-07-28 세션 (편집기 3기능: 카드 순서조정 + 마크 제거 + 인스타 실시간 미리보기) ← 최신
"클로드 코드 안에서 코덱스 부르기" 6장 카드뉴스(terminal 패밀리, 소스 `sample_codex.json`)를 먼저 제작한 뒤, 사용자 요청으로 편집기 편의 기능 3종을 **순차 구현·개별 검증**. 전부 `editor/template.html` 단일 파일에서 완결.

1. **카드 순서 조정(캔바식 ↑/↓)**: 각 카드 우상단 `.reorder`(↑/↓) → `state.cards` 인접 스왑 후 `renderAll`. 표지는 버튼 미부여(맨 앞 고정), 첫 콘텐츠의 ↑·마지막의 ↓는 `disabled`(표지 자리 침범 방지). slot-tools(`.ui`, `.card-scale` 밖)이라 PNG 자동 제외
2. **AI TUSOL 마크 카드에서 전부 제거**: renderFeature(상단 크레딧)·renderClean(cl-chip)·renderEditorial(e-foot)·renderList(l-meta)·renderCta(c-foot)의 `__handle` span 삭제. 터미널 상단은 페이지번호(`01 OF 06`)만 유지. `state.handle_text`는 인스타 미리보기 계정명으로 존치
3. **우측 인스타 실시간 미리보기**: 패널(`#panel`) 상단에 인스타 게시물 UI 전체(상태바·프로필헤더·♡💬✈🔖·좋아요수·캡션·하단탭바; 아이콘 인라인 SVG). `updatePhone()`가 `phoneIdx` 카드를 `cloneNode`→`transform:scale(w/1080)`로 미러링. `saveState()`에 `schedulePhone()`(rAF 스로틀) 훅 → 모든 편집(input/슬라이더/와이어/정렬/색)이 실시간 반영. `focusin`에서 `phoneIdx=selCardIdx`로 편집 중 카드 자동 포커스. 하단 `‹ n/total ›` 스와이프(경계 disabled)

**검증**(localhost:8770 + claude-in-chrome JS/실클릭): ①스왑·경계·표지고정 ②전 카드 'TUSOL' 미표시(state엔 유지) ③실클릭 자동포커스·실타이핑 실시간 반영·스와이프 동작, PNG 내보내기 회귀 없음(내보내기 카드 안 UI 미포함, toBlob 미탁트, 1080×1350) — 전부 통과.
- 산출물: `output/2026-07-28-Codex-Editor/editor.html`(11MB), 소스 `sample_codex.json`
- 주의: 미리보기 갱신은 rAF 기반이라 **백그라운드 탭에선 지연**(포그라운드 정상) — 자동화에서 `await rAF`는 hang 가능

---

## 3. 현재 파일 상태

| 파일 | 용도 | 최근 상태 |
|---|---|---|
| `cardnews_generator.py` | Pillow 생성기 (mono + glow, CLI 전용 파이프라인) | 동작 확인 |
| `build_editor.py` | 웹 편집기 빌더 (커버 Pillow 렌더 제거, `bg_image/image/illustration` 임베드) | 2차 갱신, 검증 완료 |
| `editor/template.html` | 편집기 템플릿 (플레이스홀더: `__CARDS_JSON__`, `__FONT_B64__`, `__DOC_TITLE__`) — 패밀리 3종+편집형 커버+와이어프레임+**카드 순서조정+인스타 미리보기** | 3차: 순서조정·마크제거·인스타 미리보기 추가, 검증 완료 |
| `sample_feature.json` | terminal 패밀리 샘플 (standard/terminal-top/text-only) | 2차 갱신 |
| `sample_codex.json` | "코덱스 부르기" 6장 실전 덱 (terminal, 2026-07-28) | 신규 |
| `sample_minimal.json` / `sample_clean.json` | minimal / clean 패밀리 샘플 | 2차 신규 |
| `sample_mono.json` / `sample_cards.json` | 기존 스타일 샘플 | 유지 |
| `data/*.json` | 과거 생성 데이터 (gitignore) | 루트에서 이동됨 |
| `output/2026-07-08-Editor/editor.html` | 빌드된 편집기 (9.2MB, 2차 기준) | 사용자 확인 대기 |
| `.claude/hooks/` + `.claude/settings.json` | HANDOFF 자동 체크포인트(PreCompact/SessionEnd)·자동 로드(SessionStart) 훅 | 신규, 검증 완료 |
| `.claude/skills/cardnews/example.md` | JSON 가이드 | 새 스키마 섹션 추가됨 |
| `.claude/skills/cardnews/SKILL.md` | `/cardnews` 스킬 | **⚠ 편집기 워크플로우 미반영** — 갱신 필요 |
| `CLAUDE.md` | 프로젝트 가이드 | 갱신 완료 |

**커밋 상태**: 2026-07-09에 전부 커밋됨 (브랜치 `feature/canva-upload-helpers`, 논리 단위 4커밋: 편집기 / 생성기+에셋 / 훅+AGENTS / HANDOFF). 텍스트 정렬 개발 기록은 `feature/text-align` 브랜치에 별도 보존.

---

## 4. 새 JSON 스키마 (편집기용) 요약

```json
{
  "title": "...", "handle_text": "AI TUSOL",
  "style_family": "terminal | minimal | clean",
  "theme": { "preset": "claude | bw | red" },
  "cards": [
    { "type": "cover", "style": "mono", "title": "...", "bg_image": "...", "accent_color": "#BE2323" },
    { "layout": "standard", "kicker": "...", "headline": "{accent}2톤{/accent}", "body": "{b}볼드{/b}",
      "terminal": { "title": "...", "lines": [{ "text": "...", "accent": true }] } },
    { "layout": "editorial", "kicker": "...", "tag": "...", "number": 1, "headline": "...", "subtitle": "...", "image": "path" },
    { "layout": "list", "tag": "SKILL 01", "number": 1, "title": "...", "subtitle": "...",
      "label": "...", "mono_label": "...", "heading": "...", "bullets": ["..."], "illustration": "path" },
    { "layout": "clean", "number": 1, "headline": "...", "body": "...", "image": "path" },
    { "style": "cta_dark", "label": "...", "title": "...", "body": "..." }
  ]
}
```
- terminal 레이아웃: `standard`/`terminal-top`/`text-only`/`terminal-hero` · minimal: `editorial`/`list` · clean: `clean`
- 레거시 `style:"feature"/"list"`는 migrate()가 자동 이관. 이미지 경로는 JSON 기준 상대경로 OK (빌드 시 base64 임베드)
- 편집기 내부 필드 `_ov`(크기/굵기/색 + 와이어프레임 `x/y/w/fs/zm`)는 JSON 내보내기에 포함됨 — 재빌드해도 유지
- 고정 문구 오버라이드 필드: `page_label`, `swipe_text`, `follow_text`

## 5. 편집기 기술 결정 (변경 시 주의)

- **PNG 내보내기 = SVG foreignObject + data URI** (라이브러리 無). blob URL 금지 (taint)
- SVG-as-image는 외부 리소스 로딩 불가 → 폰트/이미지 전부 data URI 필수. file://에선 fetch/XHR도 막히므로 base64 임베드는 빌드 타임(Python)에 수행
- 카드 DOM은 실제 1080×1350px, 표시만 `transform: scale(var(--zoom))` — 내보내기 시 `transform:none`
- 테마 CSS 변수는 `:root`가 아니라 **각 `.card` 인라인 스타일**에 주입 (클론·내보내기에 따라가게)
- 폰트 임베딩이 무거우면(10.8MB): fonttools 서브셋팅이 다음 최적화 후보 (v1 미적용)

---

## 6. 다음 작업 후보 (우선순위)

### A. `/cardnews` SKILL.md에 편집기 분기 추가
- "편집 가능한 카드뉴스로 만들어줘" → 새 스키마 JSON 작성 → `build_editor.py` 실행 → editor.html 경로 안내
### B. 폰트 서브셋팅 (fonttools) — editor.html 9.2MB → ~3MB
### C. feature 카드 변형: 터미널 대신 이미지/인용 위젯 슬롯
### D. 기존 후보 유지: 픽토그램 지원, mono accent_color 오버라이드, 12장 풀 샘플

---

## 7. 자주 쓰는 명령

```bash
# 웹 편집기 빌드 + 열기
.venv/bin/python build_editor.py --input sample_feature.json
open "output/2026-07-08-Editor/editor.html"

# 기존 Pillow 파이프라인
python cardnews_generator.py --input sample_mono.json --output-dir output/mono

# 편집기 자동화 검증 (chrome 확장은 file:// 불가 → 임시 서버)
cd output/2026-07-08-Editor && python3 -m http.server 8742
```

---

## 8. 사용자 지시사항 누적 (중요 결정들)

- **외부 AI API 금지** — 코드만으로 렌더링
- **표지는 Pillow mono 커버 그대로** — 편집기에선 표시+다운로드만, 편집 불가
- **본문은 brodyautomates 스타일 3종** — 사용자가 레퍼런스 스크린샷 6장 제공함
- 색상은 오렌지 고정이 아니라 **프리셋+커스텀 피커로 선택 가능**해야 함 (사용자 명시)
- 글자 **크기·굵기 조절 필수** (가변폰트 슬라이더로 구현)
- Pretendard ExtraBold 우선, 레드 하이라이트는 줄별, 사진은 사용자 직접 제공

---

## 9. 알려진 이슈 / 한계

- editor.html 10.8MB (폰트 원본 임베드) — 열기/내보내기 체감 OK, 서브셋팅으로 개선 여지
- list 카드 서브타이틀의 세리프 이탤릭은 시스템 폰트 폴백 — 한글은 머신에 따라 다르게 보일 수 있음
- 편집기 localStorage는 `title` 키 기준 — 같은 제목으로 재빌드하면 이전 편집이 남아있음 ("원본으로 초기화"로 해제)
- claude-in-chrome 확장은 file:// 자동화 불가 (사용자 수동 사용에는 무관)
- **이 프로젝트에서 Explore/Plan 서브에이전트가 빈 응답 반환** (OMC 훅 간섭 추정) — 직접 Read/Bash로 탐색할 것
- 기존: `_count_wrapped_lines` 공백 워드랩 가정, mono `accent_color` 미지원

---

## 10. 세션 재개 체크리스트

1. `git status` — 깨끗해야 정상 (2026-07-09 전부 커밋됨). 미커밋이 보이면 병행 세션 잔여물일 수 있으니 내용 확인 후 처리
2. `.venv/bin/python build_editor.py --input sample_feature.json` → 브라우저에서 열려 편집·다운로드 되는지 스모크 테스트
3. 다음 작업은 §6 후보에서 사용자 선택 따라
