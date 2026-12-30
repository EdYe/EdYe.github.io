#!/usr/bin/env python3
"""把 WebP 圖片轉換成 JPG（需要 Pillow：pip install Pillow）。

用法：
    python3 convert_webp_to_jpg.py <input.webp> [output.jpg]
    python3 convert_webp_to_jpg.py <directory> [--recursive]

保留原始 .webp；輸出檔已存在時略過，加上 --force 才覆寫。
"""

import argparse
import sys
from pathlib import Path

try:
    from PIL import Image, ImageOps
except ImportError:
    sys.exit("Error: 找不到 Pillow，請先執行 pip install Pillow")


def convert_webp_to_jpg(input_path: Path, output_path: Path, quality: int = 90) -> None:
    with Image.open(input_path) as img:
        icc_profile = img.info.get("icc_profile")
        # 輸出不帶 EXIF，先把旋轉方向套用到像素
        img = ImageOps.exif_transpose(img)
        if img.has_transparency_data:
            # JPG 不支援透明，墊白底避免透明區域變黑
            rgba = img.convert("RGBA")
            img = Image.new("RGB", rgba.size, "white")
            img.paste(rgba, mask=rgba.getchannel("A"))
        else:
            img = img.convert("RGB")
        img.save(output_path, "JPEG", quality=quality, icc_profile=icc_profile)


def find_webp_files(directory: Path, recursive: bool) -> list[Path]:
    paths = directory.rglob("*") if recursive else directory.iterdir()
    return sorted(p for p in paths if p.is_file() and p.suffix.lower() == ".webp")


def quality_value(value: str) -> int:
    quality = int(value)
    if not 1 <= quality <= 100:
        raise argparse.ArgumentTypeError("必須介於 1 到 100")
    return quality


def main() -> None:
    parser = argparse.ArgumentParser(description="把 WebP 圖片轉換成 JPG。")
    parser.add_argument("input", type=Path, help="WebP 檔案，或包含 WebP 的目錄")
    parser.add_argument("output", type=Path, nargs="?", help="輸出路徑（僅限單檔輸入）")
    parser.add_argument("-r", "--recursive", action="store_true", help="遞迴處理子目錄")
    parser.add_argument("-q", "--quality", type=quality_value, default=90, help="JPG 品質 1-100（預設 90）")
    parser.add_argument("-f", "--force", action="store_true", help="覆寫已存在的輸出檔")
    args = parser.parse_args()

    if not args.input.exists():
        sys.exit(f"Error: {args.input} 不存在")

    if args.input.is_dir():
        if args.output is not None:
            parser.error("輸入為目錄時不能指定輸出路徑")
        files = find_webp_files(args.input, args.recursive)
        if not files:
            print(f"{args.input} 內沒有 WebP 檔案")
            return
    else:
        files = [args.input]

    failed = 0
    for src in files:
        dst = args.output or src.with_suffix(".jpg")
        if dst.exists() and not args.force:
            print(f"略過（已存在）：{dst}")
            continue
        try:
            convert_webp_to_jpg(src, dst, args.quality)
        except (OSError, ValueError) as e:
            print(f"失敗：{src}（{e}）", file=sys.stderr)
            failed += 1
        else:
            print(f"已轉換：{src} -> {dst}")

    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
