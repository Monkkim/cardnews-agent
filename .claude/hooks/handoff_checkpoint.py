#!/usr/bin/env python3
"""PreCompact / SessionEnd(clear) 훅 — HANDOFF.md에 자동 체크포인트 블록을 기록.

모델이 개입할 수 없는 시점(compact/clear)에 실행되므로, 지능적 요약 대신
git 브랜치·미커밋 파일·최근 커밋·타임스탬프 스냅샷을 마커 블록으로 남긴다.
다음 세션이 SessionStart 훅으로 HANDOFF.md를 읽을 때 이 블록으로
"문서 본문이 얼마나 최신인지"를 판단할 수 있다.
"""

import json
import os
import subprocess
import sys
from datetime import datetime

MARKER_START = "<!-- AUTO-CHECKPOINT:START -->"
MARKER_END = "<!-- AUTO-CHECKPOINT:END -->"


def git(args, cwd):
    try:
        out = subprocess.run(
            ["git"] + args, cwd=cwd, capture_output=True, text=True, timeout=10
        )
        return out.stdout.strip()
    except Exception:
        return ""


def main():
    try:
        payload = json.load(sys.stdin)
    except Exception:
        payload = {}

    event = payload.get("hook_event_name", "")
    # SessionEnd는 clear로 끝난 경우만 기록 (logout/종료 때마다 건드리지 않음)
    if event == "SessionEnd" and payload.get("reason") != "clear":
        return

    project_dir = os.environ.get("CLAUDE_PROJECT_DIR") or payload.get("cwd") or os.getcwd()
    handoff = os.path.join(project_dir, "HANDOFF.md")
    if not os.path.exists(handoff):
        return

    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    trigger = {"PreCompact": "compact", "SessionEnd": "clear"}.get(event, event or "?")
    branch = git(["branch", "--show-current"], project_dir) or "(detached)"
    status = git(["status", "--short"], project_dir)
    status_lines = status.splitlines()
    if len(status_lines) > 15:
        status_lines = status_lines[:15] + [f"... 외 {len(status_lines) - 15}개"]
    last_commit = git(["log", "-1", "--oneline"], project_dir)

    block_lines = [
        MARKER_START,
        f"> **자동 체크포인트** — {now} (트리거: {trigger}) · 브랜치 `{branch}` · 최근 커밋 `{last_commit}`",
        ">",
    ]
    if status_lines:
        block_lines.append("> 미커밋 변경:")
        block_lines += [f"> - `{l.strip()}`" for l in status_lines]
    else:
        block_lines.append("> 미커밋 변경 없음 (워킹트리 클린)")
    block_lines.append("> 이 블록은 훅이 자동 갱신한다. 본문 이력이 이 시각보다 오래됐다면 문서 갱신을 고려할 것.")
    block_lines.append(MARKER_END)
    block = "\n".join(block_lines)

    with open(handoff, "r", encoding="utf-8") as f:
        content = f.read()

    if MARKER_START in content and MARKER_END in content:
        pre = content.split(MARKER_START)[0]
        post = content.split(MARKER_END, 1)[1]
        content = pre + block + post
    else:
        # 첫 번째 "---" 구분선 앞(헤더 직후)에 삽입
        idx = content.find("\n---")
        if idx == -1:
            content = block + "\n\n" + content
        else:
            content = content[:idx] + "\n" + block + "\n" + content[idx:]

    with open(handoff, "w", encoding="utf-8") as f:
        f.write(content)


if __name__ == "__main__":
    main()
