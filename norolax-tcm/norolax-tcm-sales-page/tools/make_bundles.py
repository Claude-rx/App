#!/usr/bin/env python3
"""make_bundles.py: the offer pictures, 1 to 6 book boxes on the walnut table (needs Pillow and numpy).

Nothing here is generated: every box is the same book box cut from assets/photo/src/nx-box-trio.jpg (the packaging
render with the real Norolax logo composited on, see photos.json), set on an empty copy of that scene
(assets/photo/bundle-bg.jpg: the same wall and table with the boxes and props taken out). Each box gets a soft contact
shadow and a faint reflection in the polished table, so the set reads as one photograph.

Output: assets/photo/src/nx-bundle-{n}.jpg, 2048 x 2048, n = 1..6 (the offer cards pick one by the number of boxes
in the pack: Buy 1 Get 1 Free shows 2, Buy 3 Get 2 Free shows 5). Then run tools/make_photos.py for the web sizes.
Run: python3 tools/make_bundles.py
"""
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'assets', 'photo', 'src')
BOX_RECT = (727, 488, 1307, 1449)          # the middle box of nx-box-trio.jpg (2048 x 2048), edges measured
TABLE_BACK, NEAR_BOTTOM = 1178, 1449       # y of the table's back edge, y of a box bottom at full size
SIZE = 2048

# boxes per picture -> (scale, gap in px at that scale, overlap rows). Smaller boxes stand further back.
LAYOUT = {1: (1.00, 0), 2: (0.92, 44), 3: (0.80, 36), 4: (0.66, 30), 5: (0.56, 24), 6: (0.48, 20)}


def box_image():
    trio = Image.open(os.path.join(SRC, 'nx-box-trio.jpg')).convert('RGB')
    return trio.crop(BOX_RECT)


def paste_box(canvas, box, x, bottom, s):
    w, h = round(box.width * s), round(box.height * s)
    b = box.resize((w, h), Image.LANCZOS)
    top = bottom - h
    # contact shadow: a soft dark ellipse under the box, then a longer, fainter one to the right (window light left)
    sh = Image.new('L', canvas.size, 0)
    sa = np.zeros((canvas.height, canvas.width), np.float32)
    yy, xx = np.ogrid[:canvas.height, :canvas.width]
    cx, cy = x + w / 2, bottom + 4
    sa += 0.55 * np.exp(-(((xx - cx) / (w * 0.56)) ** 2 + ((yy - cy) / (h * 0.018 + 6)) ** 2))
    sa += 0.22 * np.exp(-(((xx - (cx + w * 0.18)) / (w * 0.75)) ** 2 + ((yy - (cy + 10)) / (h * 0.05 + 10)) ** 2))
    sh = Image.fromarray(np.clip(sa * 255, 0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(6))
    dark = Image.new('RGB', canvas.size, (38, 22, 12))
    canvas.paste(dark, (0, 0), sh)
    # reflection in the polished walnut: flipped, faded to nothing over a quarter of the box height
    ref = b.transpose(Image.FLIP_TOP_BOTTOM).crop((0, 0, w, max(1, h // 4)))
    grad = np.linspace(0.16, 0, ref.height, dtype=np.float32)[:, None] * np.ones((1, w), np.float32)
    mask = Image.fromarray((grad * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(2))
    canvas.paste(ref.filter(ImageFilter.GaussianBlur(3)), (x, bottom + 2), mask)
    canvas.paste(b, (x, top))


def make(n, bg, box):
    s, gap = LAYOUT[n]
    canvas = bg.copy()
    w = round(box.width * s)
    total = n * w + (n - 1) * gap
    x0 = (SIZE - total) // 2
    bottom = round(TABLE_BACK + (NEAR_BOTTOM - TABLE_BACK) * s)
    for i in range(n):
        paste_box(canvas, box, x0 + i * (w + gap), bottom, s)
    return canvas


def main():
    bg = Image.open(os.path.join(ROOT, 'assets', 'photo', 'bundle-bg.jpg')).convert('RGB').resize((SIZE, SIZE))
    box = box_image()
    for n in LAYOUT:
        out = os.path.join(SRC, f'nx-bundle-{n}.jpg')
        make(n, bg, box).save(out, quality=90)
        print('wrote', os.path.relpath(out, ROOT))


if __name__ == '__main__':
    sys.exit(main())
