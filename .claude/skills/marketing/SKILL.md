# /marketing 스킬

해외 유튜브 채널 모니터링 → 리서치 → 뉴스레터 + 쓰레드 자동 생성 파이프라인.

## 사용법

```
/marketing                    → 채널 목록에서 최신 영상 자동 체크 → 요약 → 콘텐츠 생성
/marketing [유튜브 링크]       → 해당 영상 바로 요약 → 콘텐츠 생성
/marketing [유튜브 링크] [유튜브 링크] ...  → 여러 영상 요약 → 콘텐츠 생성
```

## 동작 흐름

`$ARGUMENTS`의 내용에 따라 분기한다.

### 분기 A: 인자 없음 (채널 자동 체크)

`$ARGUMENTS`가 비어있거나 유튜브 링크가 아닌 경우:

#### 1단계: 채널 최신 영상 확인
- `youtube-researcher` 서브에이전트를 Task 도구로 실행한다.
  - subagent_type: `general-purpose`
  - 프롬프트: `.claude/agents/youtube-researcher.md`의 **모드 A** 지침을 따르도록 한다.
  - 채널 자동 체크(`python youtube_summarizer.py --check`)를 실행하고, 주요 영상을 선정하여 요약(`python youtube_summarizer.py --summarize <URLs>`)하도록 지시한다.
- 서브에이전트가 리서치 결과를 반환하면 2단계로 진행한다.

### 분기 B: 유튜브 링크 직접 입력

`$ARGUMENTS`에 유튜브 URL(youtube.com/watch 또는 youtu.be)이 포함된 경우:

#### 1단계: 영상 요약
- `youtube-researcher` 서브에이전트를 Task 도구로 실행한다.
  - subagent_type: `general-purpose`
  - 프롬프트: `.claude/agents/youtube-researcher.md`의 **모드 B** 지침을 따르도록 한다.
  - 전달받은 URL들로 바로 요약(`python youtube_summarizer.py --summarize <URLs>`)하도록 지시한다.
- 서브에이전트가 리서치 결과를 반환하면 2단계로 진행한다.

### 2단계: 콘텐츠 생성 (공통)

리서치 결과를 기반으로 두 가지 콘텐츠를 생성한다:

**뉴스레터 작성:**
- `.claude/skills/newsletter/example.md`의 형식을 참고하여 한국어 뉴스레터를 작성한다.
- 리서치에서 가장 중요한 3~5개 토픽을 선정한다.
- 각 토픽에 출처(영상 제목, 채널, URL)를 명확히 표기한다.
- 마지막에 액션 아이템을 포함한다.

**쓰레드 작성:**
- `.claude/skills/thread/example.md`의 형식을 참고하여 한국어 X 쓰레드를 작성한다.
- 8~12개 트윗으로 구성한다.
- 첫 트윗은 호기심을 유발하는 훅으로 시작한다.
- 마지막 트윗에 출처를 표기한다.

### 3단계: 결과 저장

- 모든 결과를 `output/YYYY-MM-DD.md` 파일로 저장한다.
- 파일 구조:
  ```
  # 마케팅 콘텐츠 — YYYY-MM-DD

  ---
  # 📧 뉴스레터
  [뉴스레터 내용]

  ---
  # 🧵 X 쓰레드
  [쓰레드 내용]

  ---
  # 📋 리서치 원본
  [리서치 요약 전문]
  ```

## 입력

- `$ARGUMENTS`: 유튜브 URL (하나 또는 여러 개) 또는 비어있음

## 출력

1. 화면에 뉴스레터와 쓰레드 내용 출력
2. `output/YYYY-MM-DD.md` 파일에 전체 결과 저장
