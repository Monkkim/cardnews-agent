#!/usr/bin/env python3
"""PNG 폴더를 단일 다중 페이지 PDF로 묶는다.

Canva는 PDF를 업로드하면 페이지별로 분할해 하나의 디자인으로 열어준다.
(PNG를 여러 장 업로드하면 개별 에셋이 되므로 이 방법이 필요.)

사용법:
    python3 pdf_bundler.py --folder output/2026-04-16-Cardnews
    python3 pdf_bundler.py --folder output/2026-04-16-Cardnews --output bundle.pdf
"""

import argparse
import sys
from pathlib import Path

from PIL import Image


def bundle(folder: Path, output: Path) -> int:
    pngs = sorted(folder.glob("*.png"))
    if not pngs:
        print(f"ERROR: {folder}에 PNG가 없습니다.", file=sys.stderr)
        return 1

    images = []
    for p in pngs:
        img = Image.open(p)
        if img.mode != "RGB":
            img = img.convert("RGB")
        images.append(img)

    images[0].save(
        output,
        save_all=True,
        append_images=images[1:],
        resolution=300.0,
    )
    size_mb = output.stat().st_size / 1024 / 1024
    print(f"✓ {len(pngs)}페이지 PDF 생성: {output} ({size_mb:.1f} MB)")
    print("\nCanva 업로드 방법:")
    print("  1. canva.com 접속 → '업로드' → PDF 드래그&드롭")
    print("  2. 업로드된 PDF를 클릭하면 자동으로 12페이지 디자인으로 열림")
    return 0


def main():
    parser = argparse.ArgumentParser(description="PNG 폴더를 단일 다중 페이지 PDF로 묶음")
    parser.add_argument("--folder", required=True, help="PNG가 있는 폴더")
    parser.add_argument("--output", help="출력 PDF 경로 (기본: <folder>/bundle.pdf)")
    args = parser.parse_args()

    folder = Path(args.folder)
    if not folder.is_dir():
        print(f"ERROR: 폴더 없음 — {folder}", file=sys.stderr)
        sys.exit(1)

    output = Path(args.output) if args.output else folder / "bundle.pdf"
    sys.exit(bundle(folder, output))


if __name__ == "__main__":
    main()
