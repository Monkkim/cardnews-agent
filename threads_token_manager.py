"""Threads 장기 실행 액세스 토큰 관리 도구"""

import os
import sys
import json
import argparse
import requests
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Windows 콘솔 UTF-8 출력 설정
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ENV_PATH = os.path.join(SCRIPT_DIR, ".env")
TOKEN_META_PATH = os.path.join(SCRIPT_DIR, ".threads_token.json")
THREADS_API_BASE = "https://graph.threads.net"


def load_env():
    """Load .env and return relevant values."""
    load_dotenv(ENV_PATH)
    return {
        "token": os.getenv("THREADS_ACCESS_TOKEN"),
        "app_secret": os.getenv("THREADS_APP_SECRET"),
        "user_id": os.getenv("THREADS_USER_ID"),
    }


def update_env_token(new_token):
    """Replace THREADS_ACCESS_TOKEN value in .env file."""
    if not os.path.exists(ENV_PATH):
        print(f"오류: .env 파일을 찾을 수 없습니다 -- {ENV_PATH}")
        sys.exit(1)

    with open(ENV_PATH, "r", encoding="utf-8") as f:
        lines = f.readlines()

    updated = False
    for i, line in enumerate(lines):
        if line.startswith("THREADS_ACCESS_TOKEN="):
            lines[i] = f"THREADS_ACCESS_TOKEN={new_token}\n"
            updated = True
            break

    if not updated:
        lines.append(f"THREADS_ACCESS_TOKEN={new_token}\n")

    with open(ENV_PATH, "w", encoding="utf-8") as f:
        f.writelines(lines)

    print(f".env 토큰 업데이트 완료")


def save_token_metadata(action, expires_in):
    """Save token metadata to .threads_token.json."""
    now = datetime.now()
    expires_at = now + timedelta(seconds=expires_in)

    # Load existing metadata if refreshing
    meta = {}
    if os.path.exists(TOKEN_META_PATH):
        with open(TOKEN_META_PATH, "r", encoding="utf-8") as f:
            meta = json.load(f)

    if action == "exchange":
        meta["token_type"] = "long_lived"
        meta["exchanged_at"] = now.isoformat()
        meta["last_refreshed_at"] = None
    elif action == "refresh":
        meta["last_refreshed_at"] = now.isoformat()

    meta["expires_in"] = expires_in
    meta["expires_at"] = expires_at.isoformat()

    with open(TOKEN_META_PATH, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)

    print(f"토큰 메타데이터 저장: {TOKEN_META_PATH}")


def exchange_token():
    """Exchange short-lived token for long-lived token."""
    env = load_env()

    if not env["token"]:
        print("오류: THREADS_ACCESS_TOKEN이 .env에 설정되지 않았습니다.")
        sys.exit(1)
    if not env["app_secret"]:
        print("오류: THREADS_APP_SECRET이 .env에 설정되지 않았습니다.")
        sys.exit(1)

    print("단기 토큰 -> 장기 토큰 교환 중...")

    resp = requests.get(
        f"{THREADS_API_BASE}/access_token",
        params={
            "grant_type": "th_exchange_token",
            "client_secret": env["app_secret"],
            "access_token": env["token"],
        },
        timeout=30,
    )

    if resp.status_code != 200:
        error_data = resp.json() if resp.text else {}
        error_msg = error_data.get("error", {}).get("message", resp.text)
        print(f"오류: 토큰 교환 실패 (HTTP {resp.status_code}): {error_msg}")
        if "expired" in str(error_msg).lower() or "invalid" in str(error_msg).lower():
            print("단기 토큰이 만료되었거나 유효하지 않습니다.")
            print("Meta 앱 대시보드에서 새 단기 토큰을 발급받아 .env에 업데이트해주세요.")
        sys.exit(1)

    data = resp.json()
    new_token = data.get("access_token")
    expires_in = data.get("expires_in", 5184000)  # default 60 days

    if not new_token:
        print(f"오류: 응답에 access_token이 없습니다 -- {data}")
        sys.exit(1)

    # Update .env and save metadata
    update_env_token(new_token)
    save_token_metadata("exchange", expires_in)

    expires_days = expires_in // 86400
    print(f"\n교환 완료!")
    print(f"  장기 토큰 유효 기간: {expires_days}일 ({expires_in}초)")
    print(f"  만료 예정: {(datetime.now() + timedelta(seconds=expires_in)).strftime('%Y-%m-%d %H:%M')}")


def refresh_token():
    """Refresh long-lived token."""
    env = load_env()

    if not env["token"]:
        print("오류: THREADS_ACCESS_TOKEN이 .env에 설정되지 않았습니다.")
        sys.exit(1)

    print("장기 토큰 갱신 중...")

    resp = requests.get(
        f"{THREADS_API_BASE}/refresh_access_token",
        params={
            "grant_type": "th_refresh_token",
            "access_token": env["token"],
        },
        timeout=30,
    )

    if resp.status_code != 200:
        error_data = resp.json() if resp.text else {}
        error_msg = error_data.get("error", {}).get("message", resp.text)
        print(f"오류: 토큰 갱신 실패 (HTTP {resp.status_code}): {error_msg}")
        if "24" in str(error_msg):
            print("토큰 생성 후 24시간이 경과하지 않았습니다. 나중에 다시 시도하세요.")
        elif "expired" in str(error_msg).lower():
            print("토큰이 만료되었습니다. --exchange로 새 장기 토큰을 발급받으세요.")
        sys.exit(1)

    data = resp.json()
    new_token = data.get("access_token")
    expires_in = data.get("expires_in", 5184000)

    if not new_token:
        print(f"오류: 응답에 access_token이 없습니다 -- {data}")
        sys.exit(1)

    # Update .env and save metadata
    update_env_token(new_token)
    save_token_metadata("refresh", expires_in)

    expires_days = expires_in // 86400
    print(f"\n갱신 완료!")
    print(f"  새 토큰 유효 기간: {expires_days}일 ({expires_in}초)")
    print(f"  만료 예정: {(datetime.now() + timedelta(seconds=expires_in)).strftime('%Y-%m-%d %H:%M')}")


def show_status():
    """Show current token status."""
    if not os.path.exists(TOKEN_META_PATH):
        print("토큰 메타데이터 파일이 없습니다.")
        print("--exchange 또는 --refresh를 먼저 실행하세요.")
        return

    with open(TOKEN_META_PATH, "r", encoding="utf-8") as f:
        meta = json.load(f)

    print(f"\n{'='*50}")
    print(f"  Threads 토큰 상태")
    print(f"{'='*50}")
    print(f"  토큰 타입: {meta.get('token_type', '알 수 없음')}")

    if meta.get("exchanged_at"):
        print(f"  최초 교환: {meta['exchanged_at'][:19]}")
    if meta.get("last_refreshed_at"):
        print(f"  마지막 갱신: {meta['last_refreshed_at'][:19]}")

    expires_at_str = meta.get("expires_at")
    if expires_at_str:
        expires_at = datetime.fromisoformat(expires_at_str)
        remaining = expires_at - datetime.now()
        remaining_days = remaining.days

        print(f"  만료 예정: {expires_at.strftime('%Y-%m-%d %H:%M')}")

        if remaining_days < 0:
            print(f"  상태: 만료됨 ({abs(remaining_days)}일 전)")
        elif remaining_days <= 7:
            print(f"  상태: 만료 임박 ({remaining_days}일 남음) -- 즉시 갱신 필요!")
        elif remaining_days <= 14:
            print(f"  상태: 갱신 권장 ({remaining_days}일 남음)")
        else:
            print(f"  상태: 정상 ({remaining_days}일 남음)")

    print(f"{'='*50}\n")


def main():
    parser = argparse.ArgumentParser(description="Threads 장기 실행 액세스 토큰 관리")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--exchange", action="store_true", help="단기 토큰을 장기 토큰으로 교환 (최초 1회)")
    group.add_argument("--refresh", action="store_true", help="장기 토큰 갱신 (주기적)")
    group.add_argument("--status", action="store_true", help="토큰 상태 확인")

    args = parser.parse_args()

    if args.exchange:
        exchange_token()
    elif args.refresh:
        refresh_token()
    elif args.status:
        show_status()


if __name__ == "__main__":
    main()
