# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

마케팅 팀 에이전트 시스템 — 해외 유튜브 채널을 모니터링하고, Gemini API로 최신 영상을 분석·요약하여 뉴스레터와 X 쓰레드로 가공하는 마케팅 자동화 시스템.

## Project Structure

```
260302 research Agent/
├── youtube_summarizer.py             ← Gemini API 기반 채널 체크 & 영상 요약 스크립트
├── cardnews_generator.py             ← Gemini 배경 이미지 + Pillow 텍스트 합성 → PNG 생성
├── threads_poster.py                 ← Threads API 쓰레드 게시 스크립트
├── threads_token_manager.py          ← Threads 장기 토큰 교환/갱신 관리
├── refresh_threads_token.bat         ← Windows Task Scheduler용 토큰 갱신 배치
├── youtube-channels.md               ← 모니터링할 유튜브 채널 목록
├── .env                              ← GEMINI_API_KEY 등 환경변수
├── CLAUDE.md
├── fonts/NotoSansKR-Variable.ttf     ← 카드뉴스용 가변 폰트
├── assets/profile.jpg                ← 인스타 프로필 이미지
├── output/                           ← 날짜별 결과물 저장 (Ne/Th/Re/Cardnews 분리)
└── .claude/
    ├── agents/
    │   └── youtube-researcher.md     ← 리서치 서브에이전트 (youtube_summarizer.py 호출)
    ├── skills/
    │   ├── marketing/
    │   │   └── SKILL.md              ← 메인 오케스트레이터 스킬
    │   ├── newsletter/
    │   │   ├── SKILL.md              ← 뉴스레터 작성 스킬
    │   │   └── example.md            ← 뉴스레터 형식 예시
    │   ├── thread/
    │   │   ├── SKILL.md              ← 쓰레드 작성 스킬
    │   │   └── example.md            ← 쓰레드 형식 예시
    │   ├── cardnews/
    │   │   ├── SKILL.md              ← 카드뉴스 PNG 생성 스킬
    │   │   └── example.md            ← 카드뉴스 JSON 구조 + 예시
    │   └── post-th/
    │       └── SKILL.md              ← Threads 게시 스킬
    ├── settings.json
    └── settings.local.json
```

## 워크플로우

```
/marketing                              → 채널 자동 체크 → 최신 영상 요약 → 뉴스레터 + 쓰레드
/marketing [유튜브 링크]                 → 해당 영상 바로 요약 → 뉴스레터 + 쓰레드
/marketing [유튜브 링크] [유튜브 링크]    → 여러 영상 요약 → 뉴스레터 + 쓰레드
```

내부 흐름:
```
/marketing 실행
  → $ARGUMENTS 분기 판단
  → youtube-researcher 서브에이전트가 youtube_summarizer.py 실행
    → --check: 채널 HTML 파싱으로 최신 영상 목록 확인
    → --summarize: Gemini API로 영상 내용 직접 분석·요약
  → 뉴스레터 작성 (newsletter 스킬 형식)
  → X 쓰레드 작성 (thread 스킬 형식)
  → output/YYYY-MM-DD-Ne.md, YYYY-MM-DD-Th.md, YYYY-MM-DD-Re.md 파일로 분리 저장
```

## 사용 방법

```bash
# 전체 파이프라인 — 채널 자동 체크
/marketing

# 특정 영상 직접 지정
/marketing https://www.youtube.com/watch?v=xxxxx
/marketing https://www.youtube.com/watch?v=aaa https://www.youtube.com/watch?v=bbb

# 개별 스킬 실행
/newsletter [주제]        # 뉴스레터만 작성
/thread [주제]            # 쓰레드만 작성
/cardnews [주제]          # 텍스트 기반 카드뉴스 작성
/cardnews [유튜브 링크]   # 영상 요약 → 카드뉴스 작성
/post-th                 # 최근 Th.md를 Threads에 게시 (검수 후)
/post-th [날짜]           # 해당 날짜의 Th.md 게시
/post-th [파일경로]        # 지정 파일 게시

# 스크립트 직접 실행
python youtube_summarizer.py --check                    # 전체 채널 최신 영상 확인
python youtube_summarizer.py --summarize <URL> [URL...]  # 영상 요약
python cardnews_generator.py --input <JSON파일>           # 카드뉴스 PNG 생성
python threads_poster.py --parse <Th.md>                  # 쓰레드 미리보기
python threads_poster.py --post <Th.md>                   # 쓰레드 Threads 게시

# 토큰 관리
python threads_token_manager.py --exchange               # 단기→장기 토큰 교환 (최초 1회)
python threads_token_manager.py --refresh                # 장기 토큰 갱신 (50일마다)
python threads_token_manager.py --status                 # 토큰 상태 확인

# 채널 관리
# youtube-channels.md 파일을 직접 편집하여 채널 추가/제거
```

## 주요 컴포넌트

- **youtube_summarizer.py**: Gemini API(gemini-3-flash-preview) 기반 핵심 스크립트
  - `load_channels()` — youtube-channels.md에서 채널 URL 파싱
  - `check_latest_videos()` — 채널 페이지 HTML 파싱으로 최신 영상 목록 추출
  - `summarize_video()` — Gemini에 영상 URL을 넘겨 한국어 요약 생성
- **youtube-channels.md**: 모니터링 대상 채널 목록 (사용자가 직접 관리)
- **youtube-researcher 에이전트**: youtube_summarizer.py를 호출하여 리서치 수행
- **/marketing 스킬**: 전체 파이프라인 오케스트레이션 (인자 분기 포함)
- **/newsletter 스킬**: 리서치 결과를 투쏠 페르소나의 뉴스레터 형식으로 가공
  - `SKILL.md` — 작성 규칙 + 페르소나/톤 정의
  - `example.md` — 기본 구조 템플릿 + 실제 예시
  - **중요**: 보고서 형식(번호 섹션, 출처/시사점 라벨) 금지. 하나의 자연스러운 편지체 글로 작성.
- **/thread 스킬**: 리서치 결과를 X 알고리즘 친화적 쓰레드 형식으로 가공
  - `SKILL.md` — 작성 규칙 + X 알고리즘 최적화 규칙 + 페르소나/톤 정의
  - `example.md` — 기본 구조 템플릿 + 실제 예시 3개
- **cardnews_generator.py**: Gemini API(gemini-3-pro-image-preview) + Pillow 기반 카드뉴스 PNG 생성기
  - `create_glow_bg()` — 다크 배경 + 레드 라디얼 글로우 생성
  - `generate_photo_bg()` — Gemini로 시네마틱 사진 배경 생성
  - `render_card()` — 카드 타입별 분기 (cover/content/cta)
  - `render_content()` → `(img, text_end_y, headline_start_y)` 반환
  - `place_placeholder_frame()` — 빈 사진 프레임 배치 (930x480px 고정, 가운데 정렬)
    - `text_valign="top"`: 본문 아래 배치 (text_end_y + 30px gap)
    - `text_valign="bottom"`: 헤드라인 위 배치 (headline_start_y - 30px gap)
  - `render_quote_widget()` — 글래스모피즘 소셜 미디어 인용 위젯 (트위터/쓰레드 스타일)
    - 원형 프로필 + 유저네임 + 인증배지 + 인용 텍스트
    - `place_quote_widget()` — 인용 위젯을 텍스트 반대편에 자동 배치
  - `create_photo_frame()` — 둥근 모서리 + 드롭 쉐도우 사진 프레임
  - `{accent}텍스트{/accent}` 마크업 → 레드(#BE2323 / #E64137) 강조 렌더링
  - 1:1 세이프존 (Y: 135~1215px) — YouTube/LinkedIn 크롭 대응
- **/cardnews 스킬**: 리서치 결과를 인스타그램 캐러셀 카드뉴스 PNG로 가공
  - `SKILL.md` — 작성 규칙 + 디자인 스펙 + 카드 구조 정의
  - `example.md` — JSON 카드 데이터 구조 + 실제 예시
  - 독립 실행 전용 (`/marketing` 파이프라인에 포함되지 않음)
- **threads_poster.py**: Threads API 기반 쓰레드 게시 스크립트
  - `parse_thread_md()` — Th.md 파일을 포스트 단위로 파싱 (번호/마크다운 제거)
  - `post_thread()` — 첫 포스트 독립 게시 → 나머지 포스트 reply 체인 게시
  - `save_post_log()` — 게시 결과를 Th-posted.json으로 저장
  - `check_token_expiry()` — 게시 전 토큰 만료 임박 경고 (7일 이내)
  - 게시 전 필수 미리보기 (`--parse`) + 사용자 확인
- **threads_token_manager.py**: Threads 장기 실행 액세스 토큰 관리
  - `exchange_token()` — 단기 토큰(1시간) → 장기 토큰(60일) 교환
  - `refresh_token()` — 장기 토큰 갱신 (50일 주기, Task Scheduler 연동)
  - `update_env_token()` — .env 파일의 토큰 값 자동 교체
  - 토큰 메타데이터 `.threads_token.json`에 저장 (만료일, 갱신 이력)
- **/post-th 스킬**: Th.md 파일을 Threads 플랫폼에 게시
  - `SKILL.md` — 파일 탐색 + 미리보기 + 게시 오케스트레이션
  - 독립 실행 전용 (`/marketing` 파이프라인에 포함되지 않음)

## Dependencies

- `google-genai` — Gemini API 클라이언트 (영상 요약 + 이미지 생성)
- `python-dotenv` — .env 환경변수 로드
- `requests` — YouTube 채널 페이지 HTML 파싱
- `Pillow` — 카드뉴스 이미지 생성/합성 (가변 폰트 지원 필요)

## Notes

- 모든 출력물은 한국어로 작성된다.
- 결과물은 `output/YYYY-MM-DD-Ne.md`, `YYYY-MM-DD-Th.md`, `YYYY-MM-DD-Re.md`로 분리 저장된다.
- 카드뉴스 결과물은 `output/YYYY-MM-DD-Cardnews/01.png, 02.png, ...`로 저장된다.
- 같은 날 2회 이상 실행 시 `YYYY-MM-DD(2)-Ne.md` 식으로 번호를 붙인다.
- 채널 추가 시 `youtube-channels.md`의 테이블 형식을 따른다.
- `.env` 파일에 `GEMINI_API_KEY`가 필요하다.
- `.env` 파일에 `THREADS_ACCESS_TOKEN`, `THREADS_USER_ID`, `THREADS_APP_SECRET`가 필요하다 (Threads 게시/토큰 관리).
- Threads 토큰은 60일마다 만료 — `refresh_threads_token.bat`을 Task Scheduler에 등록하여 50일 주기로 자동 갱신.
