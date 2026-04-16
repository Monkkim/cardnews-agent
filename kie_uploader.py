#!/usr/bin/env python3
"""kie.ai 이미지 업로드 헬퍼.

로컬 PNG 폴더를 받아서 kie.ai file-stream-upload 엔드포인트로 올리고,
각 파일의 공개 URL을 JSON으로 저장한다.

환경변수:
    KIE_API_KEY — kie.ai 관리 페이지에서 발급받은 API 키 (필수)

사용법:
    KIE_API_KEY=xxx python3 kie_uploader.py \\
        --folder output/2026-04-16-Cardnews \\
        --upload-path cardnews/2026-04-16 \\
        --output urls.json

주의:
- 업로드된 파일은 3일 후 자동 삭제됨 (kie.ai 정책)
- 권장 최대 용량: 100MB / 파일
"""

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Optional

import requests

KIE_ENDPOINT = "https://api.kie.ai/api/file-stream-upload"


def upload_file(path: Path, api_key: str, upload_path: str, file_name: Optional[str] = None) -> dict:
    headers = {"Authorization": f"Bearer {api_key}"}
    with open(path, "rb") as f:
        files = {"file": (file_name or path.name, f, "image/png")}
        data = {"uploadPath": upload_path}
        if file_name:
            data["fileName"] = file_name
        resp = requests.post(KIE_ENDPOINT, headers=headers, files=files, data=data, timeout=60)
    resp.raise_for_status()
    return resp.json()


def main():
    parser = argparse.ArgumentParser(description="kie.ai에 PNG 폴더 업로드")
    parser.add_argument("--folder", required=True, help="PNG가 있는 폴더 경로")
    parser.add_argument("--upload-path", default="cardnews", help="kie.ai 업로드 경로 (앞뒤 슬래시 없이)")
    parser.add_argument("--output", default="urls.json", help="결과 URL 저장 JSON 경로")
    parser.add_argument("--prefix", default="", help="파일명 앞에 붙일 prefix (선택)")
    args = parser.parse_args()

    api_key = os.environ.get("KIE_API_KEY")
    if not api_key:
        print("ERROR: 환경변수 KIE_API_KEY가 설정되지 않았습니다.", file=sys.stderr)
        print("       발급: https://kie.ai (관리 페이지)", file=sys.stderr)
        sys.exit(1)

    folder = Path(args.folder)
    if not folder.is_dir():
        print(f"ERROR: 폴더가 없습니다 — {folder}", file=sys.stderr)
        sys.exit(1)

    pngs = sorted(folder.glob("*.png"))
    if not pngs:
        print(f"ERROR: {folder}에 PNG가 없습니다.", file=sys.stderr)
        sys.exit(1)

    print(f"{len(pngs)}장을 {args.upload_path}에 업로드합니다...\n")
    results = []
    for i, p in enumerate(pngs, 1):
        file_name = f"{args.prefix}{p.name}" if args.prefix else p.name
        print(f"[{i:02d}/{len(pngs)}] {p.name} → {file_name}")
        try:
            r = upload_file(p, api_key, args.upload_path, file_name)
            if r.get("success") or r.get("code") == 200:
                d = r["data"]
                results.append({
                    "file": p.name,
                    "url": d["downloadUrl"],
                    "size": d.get("fileSize"),
                    "mime": d.get("mimeType"),
                })
                print(f"         ✓ {d['downloadUrl']}")
            else:
                print(f"         ✗ {r.get('msg', 'unknown error')}")
        except requests.HTTPError as e:
            print(f"         ✗ HTTP {e.response.status_code}: {e.response.text[:200]}")
        except Exception as e:
            print(f"         ✗ {type(e).__name__}: {e}")

    out_path = Path(args.output)
    out_path.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"\n완료: {len(results)}/{len(pngs)} 성공")
    print(f"URL 목록 저장: {out_path.resolve()}")
    print("\n다음 단계 (Canva 업로드):")
    print("  1. Claude Code 재시작 후 Canva MCP OAuth 인증")
    print("  2. 이 JSON의 URL들을 Canva Asset Upload (URL 방식)으로 등록")
    print("  3. 또는 Canva Connect API: POST /v1/asset-uploads (with name + tags)")


if __name__ == "__main__":
    main()
