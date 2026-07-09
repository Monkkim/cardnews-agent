#!/bin/bash
# SessionStart(startup|clear) 훅 — HANDOFF.md 전문을 새 세션 컨텍스트로 주입
HANDOFF="${CLAUDE_PROJECT_DIR:-.}/HANDOFF.md"
if [ -f "$HANDOFF" ]; then
  echo "[HANDOFF 자동 로드] 아래는 이 프로젝트의 HANDOFF.md 전문이다. 이전 세션의 작업 흐름·미커밋 상태·다음 작업 후보가 담겨 있으니 작업 시작 전 반드시 참고할 것."
  echo
  cat "$HANDOFF"
fi
