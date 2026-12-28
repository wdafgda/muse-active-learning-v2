#!/usr/bin/env python3
"""本地修图工具箱:抠图换背景 / 放大锐化 / 修脸增强 / 去码修复(纹理重建)。

用法(用 ~/workspace/imgtools-venv/bin/python 运行):
    imgtools.py cutout 输入.jpg 输出.png [背景色RRGGBB]
    imgtools.py upscale 输入.jpg 输出.jpg [倍数2]
    imgtools.py face 输入.jpg 输出.jpg
    imgtools.py inpaint 输入.jpg 输出.jpg x y w h

说明:放大是高质量插值+锐化,不是 AI 超分;去码是按周围纹理重建,
不是恢复被码掉的原内容。
"""
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageFilter


def cutout(src, dst, bg=None):
    from rembg import remove, new_session
    img = Image.open(src).convert("RGB")
    if img.width > 900:  # 大模型在本地会 OOM,先缩到 900 宽再抠
        img = img.resize((900, int(900 * img.height / img.width)), Image.LANCZOS)
    out = remove(img, session=new_session("u2netp"))  # 小模型,本地跑得动
    if bg:
        color = tuple(int(bg[i:i + 2], 16) for i in (0, 2, 4))
        base = Image.new("RGB", out.size, color)
        base.paste(out, mask=out.split()[3])
        base.save(dst)
    else:
        out.save(dst)
    print(f"抠图完成 {src} -> {dst} {out.size}")


def upscale(src, dst, scale=2.0):
    img = Image.open(src).convert("RGB")
    w, h = int(img.width * scale), int(img.height * scale)
    out = img.resize((w, h), Image.LANCZOS)
    out = out.filter(ImageFilter.UnsharpMask(radius=2, percent=80, threshold=2))
    out.save(dst, quality=92)
    print(f"放大完成 {img.size} -> {out.size} (插值+锐化,非AI超分)")


def face(src, dst):
    img = cv2.imread(src)
    if img is None:
        raise SystemExit(f"读不到图片: {src}")
    model = Path(__file__).with_name("yunet.onnx")
    det = cv2.FaceDetectorYN.create(str(model), "", (img.shape[1], img.shape[0]))
    _, found = det.detect(img)
    faces = []
    if found is not None:
        for f in found:
            faces.append(tuple(int(v) for v in f[:4]))
    print(f"检出人脸 {len(faces)} 张")
    out = img.copy()
    for (x, y, w, h) in faces:
        roi = out[y:y + h, x:x + w]
        lab = cv2.cvtColor(roi, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        l = cv2.createCLAHE(clipLimit=2.0).apply(l)
        roi = cv2.cvtColor(cv2.merge((l, a, b)), cv2.COLOR_LAB2BGR)
        blur = cv2.GaussianBlur(roi, (0, 0), 3)
        roi = cv2.addWeighted(roi, 1.5, blur, -0.5, 0)
        out[y:y + h, x:x + w] = roi
    cv2.imwrite(dst, out)
    print(f"修脸完成 -> {dst}")


def inpaint(src, dst, x, y, w, h):
    img = cv2.imread(src)
    if img is None:
        raise SystemExit(f"读不到图片: {src}")
    mask = np.zeros(img.shape[:2], np.uint8)
    mask[y:y + h, x:x + w] = 255
    out = cv2.inpaint(img, mask, 7, cv2.INPAINT_TELEA)
    cv2.imwrite(dst, out)
    print(f"去码修复完成(纹理重建) -> {dst}")


def main(argv):
    if len(argv) < 4:
        print(__doc__)
        return 2
    cmd, src, dst = argv[1], argv[2], argv[3]
    if cmd == "cutout":
        cutout(src, dst, argv[4] if len(argv) > 4 else None)
    elif cmd == "upscale":
        upscale(src, dst, float(argv[4]) if len(argv) > 4 else 2.0)
    elif cmd == "face":
        face(src, dst)
    elif cmd == "inpaint":
        x, y, w, h = (int(v) for v in argv[4:8])
        inpaint(src, dst, x, y, w, h)
    else:
        print(f"未知命令: {cmd}")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
