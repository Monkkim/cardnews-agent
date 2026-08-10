#!/usr/bin/env python3
"""카드뉴스 웹 편집기 빌더
- 카드 JSON + 폰트 + 커버 PNG(기존 Pillow 렌더 재사용)를 base64로 임베드해
  서버 없이 브라우저에서 바로 열리는 self-contained editor.html을 생성한다.

사용법:
    python build_editor.py --input sample_feature.json
    python build_editor.py --input cards.json --output output/my-editor.html
"""

import argparse
import base64
import json
import os
from datetime import date

import cardnews_generator as cg

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_PATH = os.path.join(SCRIPT_DIR, "editor", "template.html")

MIME = {
    ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
    ".gif": "image/gif", ".webp": "image/webp", ".svg": "image/svg+xml",
}


def file_to_data_url(path):
    ext = os.path.splitext(path)[1].lower()
    mime = MIME.get(ext, "application/octet-stream")
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def resolve_path(path, json_dir):
    if not path or path.startswith("data:"):
        return path
    return path if os.path.isabs(path) else os.path.join(json_dir, path)


def embed_card_images(data, json_dir):
    """카드 내 이미지 경로(illustration/image/bg_image)를 base64 data URL로 치환."""
    for card in data["cards"]:
        for field in ("illustration", "image", "bg_image", "cta_image"):
            val = card.get(field)
            if val and not val.startswith("data:"):
                path = resolve_path(val, json_dir)
                if os.path.exists(path):
                    card[field] = file_to_data_url(path)
                    print(f"이미지 임베드: {path}")
                else:
                    print(f"  경고: 이미지 없음 ({path}) — 빈 슬롯으로 표시")
                    card[field] = None


def main():
    parser = argparse.ArgumentParser(description="카드뉴스 웹 편집기 빌더")
    parser.add_argument("--input", required=True, help="카드 데이터 JSON 파일 경로")
    parser.add_argument("--output", help="출력 HTML 경로 (기본: output/YYYY-MM-DD-Editor/editor.html)")
    args = parser.parse_args()

    with open(args.input, "r", encoding="utf-8") as f:
        data = json.load(f)
    json_dir = os.path.dirname(os.path.abspath(args.input))

    # 출력 경로
    if args.output:
        out_path = args.output
    else:
        today = date.today().isoformat()
        out_dir = os.path.join("output", f"{today}-Editor")
        if os.path.exists(out_dir):
            i = 2
            while os.path.exists(f"{out_dir}({i})"):
                i += 1
            out_dir = f"{out_dir}({i})"
        out_path = os.path.join(out_dir, "editor.html")
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)

    # 이미지/폰트 임베드 (커버 배경 포함 — 커버도 HTML로 렌더·편집)
    embed_card_images(data, json_dir)

    print("폰트 임베드 중 (PretendardVariable.ttf)...")
    with open(cg.FONT_PATH, "rb") as f:
        font_b64 = base64.b64encode(f.read()).decode("ascii")
    profile_path = os.path.join(SCRIPT_DIR, "assets", "profile.jpg")
    with open(profile_path, "rb") as f:
        profile_b64 = base64.b64encode(f.read()).decode("ascii")
    cta_profile_path = os.path.join(SCRIPT_DIR, "assets", "cta-profile-screen.jpg")
    with open(cta_profile_path, "rb") as f:
        cta_profile_b64 = base64.b64encode(f.read()).decode("ascii")
    cta_bg_path = os.path.join(SCRIPT_DIR, "assets", "cta-background-fixed.png")
    with open(cta_bg_path, "rb") as f:
        cta_bg_b64 = base64.b64encode(f.read()).decode("ascii")

    with open(TEMPLATE_PATH, "r", encoding="utf-8") as f:
        html = f.read()

    cards_js = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    html = html.replace("__CARDS_JSON__", cards_js)
    html = html.replace("__FONT_B64__", font_b64)
    html = html.replace("__PROFILE_B64__", profile_b64)
    html = html.replace("__CTA_PROFILE_B64__", cta_profile_b64)
    html = html.replace("__CTA_BG_B64__", cta_bg_b64)
    html = html.replace("__DOC_TITLE__", data.get("title", "카드뉴스"))

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)

    size_mb = os.path.getsize(out_path) / 1024 / 1024
    print(f"\n완료! 편집기 생성: {out_path} ({size_mb:.1f}MB)")
    print(f"브라우저로 열기: open \"{os.path.abspath(out_path)}\"")


if __name__ == "__main__":
    main()
