"""Threads 쓰레드 게시 도구 -- Th.md 파싱 + Threads API 게시"""

import os
import re
import sys
import time
import json
import argparse
import requests
from datetime import datetime
from dotenv import load_dotenv

# Windows 콘솔 UTF-8 출력 설정
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

load_dotenv()

THREADS_API_BASE = "https://graph.threads.net/v1.0"
MAX_TEXT_LENGTH = 500
MAX_LINKS_PER_POST = 5
POST_DELAY_SECONDS = 31


def check_token_expiry():
    """Check token expiry from metadata and warn if near expiration."""
    token_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".threads_token.json")
    if not os.path.exists(token_file):
        return
    with open(token_file, "r", encoding="utf-8") as f:
        meta = json.load(f)
    expires_at_str = meta.get("expires_at")
    if not expires_at_str:
        return
    expires_at = datetime.fromisoformat(expires_at_str)
    remaining = (expires_at - datetime.now()).days
    if remaining <= 0:
        print("오류: 토큰이 만료되었습니다. python threads_token_manager.py --refresh 를 실행하세요.")
        sys.exit(1)
    elif remaining <= 7:
        print(f"경고: 토큰 만료 {remaining}일 전입니다! python threads_token_manager.py --refresh 실행을 권장합니다.")


def load_config():
    """Load THREADS_ACCESS_TOKEN and THREADS_USER_ID from .env"""
    token = os.getenv("THREADS_ACCESS_TOKEN")
    user_id = os.getenv("THREADS_USER_ID")

    if not token:
        print("오류: THREADS_ACCESS_TOKEN이 .env에 설정되지 않았습니다.")
        sys.exit(1)
    if not user_id:
        print("오류: THREADS_USER_ID가 .env에 설정되지 않았습니다.")
        sys.exit(1)

    return {"token": token, "user_id": user_id}


def parse_thread_md(filepath):
    """Parse Th.md file into list of tweet dicts.

    Returns list of:
    {
        "index": 1,
        "total": 10,
        "text": "...",         # cleaned text (numbering stripped, markdown removed)
        "char_count": 245,
        "link_count": 2,
        "warnings": []
    }
    """
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read().strip()

    # Split by --- separator
    chunks = re.split(r"\n---\n", content)
    tweets = []

    for chunk in chunks:
        chunk = chunk.strip()
        if not chunk:
            continue

        lines = chunk.split("\n")
        first_line = lines[0].strip()

        # Extract N/M numbering from first line
        numbering_match = re.match(r"^(\d+)/(\d+)$", first_line)
        if numbering_match:
            index = int(numbering_match.group(1))
            total = int(numbering_match.group(2))
            text = "\n".join(lines[1:]).strip()
        else:
            # No separate numbering line — try inline pattern
            inline_match = re.match(r"^(\d+)/(\d+)\s+(.+)", first_line)
            if inline_match:
                index = int(inline_match.group(1))
                total = int(inline_match.group(2))
                remaining = inline_match.group(3)
                text = remaining + "\n" + "\n".join(lines[1:])
                text = text.strip()
            else:
                index = len(tweets) + 1
                total = 0  # unknown
                text = chunk

        # Strip markdown: **bold** → bold
        text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)

        # Convert markdown links: [text](url) → text\nurl
        text = re.sub(r"\[([^\]]+)\]\((https?://[^\)]+)\)", r"\1\n\2", text)

        # Count links
        links = re.findall(r"https?://\S+", text)
        link_count = len(links)

        # Character count
        char_count = len(text)

        # Warnings
        warnings = []
        if char_count > MAX_TEXT_LENGTH:
            warnings.append(f"글자 수 초과: {char_count}자 (최대 {MAX_TEXT_LENGTH}자)")
        if link_count > MAX_LINKS_PER_POST:
            warnings.append(f"링크 초과: {link_count}개 (최대 {MAX_LINKS_PER_POST}개)")

        tweets.append({
            "index": index,
            "total": total,
            "text": text,
            "char_count": char_count,
            "link_count": link_count,
            "warnings": warnings,
        })

    # Fix total count if it was unknown
    total_count = len(tweets)
    for t in tweets:
        if t["total"] == 0:
            t["total"] = total_count

    return tweets


def validate_tweets(tweets):
    """Validate all tweets. Returns (all_valid, list_of_issues)."""
    issues = []
    for t in tweets:
        for w in t["warnings"]:
            issues.append(f"[{t['index']}/{t['total']}] {w}")
    return len(issues) == 0, issues


def preview_thread(tweets):
    """Print formatted preview of parsed thread to stdout."""
    print(f"\n{'='*50}")
    print(f"  쓰레드 미리보기 — 전체 {len(tweets)}개 포스트")
    print(f"{'='*50}\n")

    for t in tweets:
        status = "OK" if not t["warnings"] else "경고"
        print(f"[{t['index']}/{t['total']}] ({t['char_count']}자) {status}")
        print("-" * 40)
        # Show text with indentation
        for line in t["text"].split("\n"):
            print(f"  {line}")
        if t["warnings"]:
            for w in t["warnings"]:
                print(f"  ⚠ {w}")
        print()

    # Summary
    all_valid, issues = validate_tweets(tweets)
    print(f"{'='*50}")
    if all_valid:
        print("  검증 결과: 모든 포스트 OK")
    else:
        print("  검증 결과: 문제 발견")
        for issue in issues:
            print(f"  ⚠ {issue}")

    est_seconds = len(tweets) * POST_DELAY_SECONDS
    est_minutes = est_seconds // 60
    est_remaining = est_seconds % 60
    print(f"  예상 소요 시간: 약 {est_minutes}분 {est_remaining}초 ({len(tweets)} x {POST_DELAY_SECONDS}초)")
    print(f"{'='*50}\n")


def create_container(user_id, token, text, reply_to_id=None):
    """Create a Threads media container. Returns container_id."""
    url = f"{THREADS_API_BASE}/{user_id}/threads"
    params = {
        "media_type": "TEXT",
        "text": text,
        "access_token": token,
    }
    if reply_to_id:
        params["reply_to_id"] = reply_to_id

    resp = requests.post(url, params=params, timeout=30)

    if resp.status_code != 200:
        error_data = resp.json() if resp.text else {}
        error_msg = error_data.get("error", {}).get("message", resp.text)
        error_code = error_data.get("error", {}).get("code", "")

        if error_code == 190:
            raise Exception(f"토큰 만료: 새 토큰을 발급받아 .env에 업데이트해주세요. ({error_msg})")
        raise Exception(f"컨테이너 생성 실패 (HTTP {resp.status_code}): {error_msg}")

    data = resp.json()
    if "id" not in data:
        raise Exception(f"컨테이너 생성 실패: 응답에 id 없음 — {data}")
    return data["id"]


def publish_container(user_id, token, container_id):
    """Publish a container. Returns published thread_id."""
    url = f"{THREADS_API_BASE}/{user_id}/threads_publish"
    params = {
        "creation_id": container_id,
        "access_token": token,
    }

    resp = requests.post(url, params=params, timeout=30)

    if resp.status_code != 200:
        error_data = resp.json() if resp.text else {}
        error_msg = error_data.get("error", {}).get("message", resp.text)
        raise Exception(f"게시 실패 (HTTP {resp.status_code}): {error_msg}")

    data = resp.json()
    if "id" not in data:
        raise Exception(f"게시 실패: 응답에 id 없음 — {data}")
    return data["id"]


def post_thread(tweets, config, dry_run=False):
    """Post entire thread chain. Returns list of results with IDs."""
    user_id = config["user_id"]
    token = config["token"]
    results = []
    parent_id = None  # published ID of the first post

    for i, tweet in enumerate(tweets):
        tweet_num = tweet["index"]
        total = tweet["total"]
        text = tweet["text"]

        print(f"\n[{tweet_num}/{total}] 게시 중...")

        if dry_run:
            print(f"  [DRY RUN] 텍스트: {text[:80]}...")
            results.append({"index": tweet_num, "status": "dry_run"})
            continue

        try:
            # Step 1: Create container
            reply_to = parent_id if i > 0 else None
            container_id = create_container(user_id, token, text, reply_to_id=reply_to)
            print(f"  컨테이너 생성: {container_id}")

            # Step 2: Wait
            print(f"  {POST_DELAY_SECONDS}초 대기 중...")
            time.sleep(POST_DELAY_SECONDS)

            # Step 3: Publish
            published_id = publish_container(user_id, token, container_id)
            print(f"  게시 완료: {published_id}")

            results.append({
                "index": tweet_num,
                "status": "published",
                "thread_id": published_id,
                "container_id": container_id,
            })

            # First post becomes parent for all replies
            if i == 0:
                parent_id = published_id

        except Exception as e:
            print(f"  오류 발생: {e}")
            results.append({
                "index": tweet_num,
                "status": "failed",
                "error": str(e),
            })
            print(f"\n게시 중단: {tweet_num}번 포스트에서 오류 발생")
            print("이미 게시된 포스트는 Threads 앱에서 확인/삭제하세요.")
            break

    return results


def save_post_log(th_filepath, results):
    """Save posting results as JSON next to the Th.md."""
    log_path = th_filepath.replace("Th.md", "Th-posted.json")
    log_data = {
        "posted_at": datetime.now().isoformat(),
        "source_file": th_filepath,
        "results": results,
    }
    with open(log_path, "w", encoding="utf-8") as f:
        json.dump(log_data, f, ensure_ascii=False, indent=2)
    print(f"\n게시 로그 저장: {log_path}")


def main():
    parser = argparse.ArgumentParser(description="Threads 쓰레드 게시 도구")
    parser.add_argument("--parse", metavar="FILE", help="Th.md 파일을 파싱하여 미리보기 표시")
    parser.add_argument("--post", metavar="FILE", help="Th.md 파일을 파싱하여 Threads에 게시")
    parser.add_argument("--dry-run", action="store_true", help="실제 API 호출 없이 게시 시뮬레이션")

    args = parser.parse_args()

    if not args.parse and not args.post:
        parser.print_help()
        sys.exit(1)

    filepath = args.parse or args.post

    if not os.path.exists(filepath):
        print(f"오류: 파일을 찾을 수 없습니다 — {filepath}")
        sys.exit(1)

    # Parse
    tweets = parse_thread_md(filepath)
    if not tweets:
        print("오류: 파싱된 트윗이 없습니다.")
        sys.exit(1)

    # Preview mode
    if args.parse:
        preview_thread(tweets)
        return

    # Post mode
    config = load_config()
    check_token_expiry()

    # Check for existing post log
    log_path = filepath.replace("Th.md", "Th-posted.json")
    if os.path.exists(log_path):
        print(f"⚠ 경고: 이 쓰레드는 이미 게시된 기록이 있습니다 ({log_path})")
        print("계속하면 중복 게시될 수 있습니다.")
        resp = input("계속하시겠습니까? (y/N): ").strip().lower()
        if resp != "y":
            print("게시 취소.")
            return

    # Validate
    all_valid, issues = validate_tweets(tweets)
    if not all_valid:
        print("\n⚠ 검증 문제 발견:")
        for issue in issues:
            print(f"  {issue}")
        print("\n500자를 초과하는 포스트는 API에서 거부됩니다.")
        print("Th.md를 수정한 후 다시 시도해주세요.")
        sys.exit(1)

    # Show preview before posting
    preview_thread(tweets)

    if not args.dry_run:
        print("Threads에 게시를 시작합니다...")
        print(f"전체 {len(tweets)}개 포스트, 예상 소요 시간: 약 {len(tweets) * POST_DELAY_SECONDS // 60}분\n")

    # Post
    results = post_thread(tweets, config, dry_run=args.dry_run)

    # Summary
    published = sum(1 for r in results if r["status"] == "published")
    failed = sum(1 for r in results if r["status"] == "failed")
    dry = sum(1 for r in results if r["status"] == "dry_run")

    print(f"\n{'='*50}")
    if dry:
        print(f"  [DRY RUN] 시뮬레이션 완료: {dry}개 포스트")
    else:
        print(f"  게시 결과: 성공 {published}개 / 실패 {failed}개")
        if published > 0 and results[0].get("thread_id"):
            print(f"  첫 포스트 ID: {results[0]['thread_id']}")
    print(f"{'='*50}")

    # Save log
    if not args.dry_run:
        save_post_log(filepath, results)


if __name__ == "__main__":
    main()
