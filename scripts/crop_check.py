#!/usr/bin/env python3
"""验图裁切：把原图按上/中/下三段裁切放大，拼成一张检查图。

用法: python3 crop_check.py 原图.png [输出.png]
依赖 Pillow。交付前在原始分辨率上看脸、手、脚和服装结构，不只看预览。
"""
import sys

from PIL import Image

SEGMENTS = [("上段(脸/上身)", 0.0, 0.38), ("中段(服装/手)", 0.31, 0.72), ("下段(腿/脚)", 0.65, 1.0)]
TARGET_W = 900


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    src = Image.open(sys.argv[1]).convert("RGB")
    out_path = sys.argv[2] if len(sys.argv) > 2 else "crop_check.png"
    w, h = src.size
    crops = []
    for _name, y0, y1 in SEGMENTS:
        crop = src.crop((0, int(h * y0), w, int(h * y1)))
        scale = TARGET_W / crop.width
        crops.append(crop.resize((TARGET_W, int(crop.height * scale)), Image.LANCZOS))
    sheet = Image.new("RGB", (TARGET_W, sum(c.height for c in crops)), "white")
    y = 0
    for c in crops:
        sheet.paste(c, (0, y))
        y += c.height
    sheet.save(out_path)
    print(f"原图 {w}x{h} -> 检查图 {out_path} {sheet.width}x{sheet.height}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
