#!/usr/bin/env python3
"""stamp_sample.py: burn a small SAMPLE badge into a stand-in image, so it can never pass for the real thing (needs Pillow).

Every sample picture on the review builds (the doctor's stand-ins, the doctors in the USA, the sample review photos and
videos, the sample certificates) carries the mark in its pixels, not only a tag in the page. Since v10 (11 Dec 2026,
Zed: "just put a small title, don't cover the whole image so we can see the image; a small element with sample on it;
for all the disclaimers use the same thing") the mark is one small pill in a corner, deep indigo with a gold rule and
the word SAMPLE, the same look as the page's own "Sample photo · replace" tag (ph__tag--sample, docs/06). Until v9 it
was a large diagonal watermark and a band along the bottom.

  python3 tools/stamp_sample.py RAW OUT [--label SAMPLE] [--corner br|bl|tr|tl]

The page tag sits top left or top right, so the badge defaults to the bottom right corner. --band is still accepted
(older scripts pass it) and ignored: the words "AI stand-in, replace" now live in the page tag and the alt text.
"""
import argparse
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = os.path.join(ROOT, 'assets', 'fonts', 'nx-figtree-400-700-normal-latin.woff2')
DEEP = (15, 28, 51)          # --indigo-deep
GOLD = (226, 196, 140)       # --gold #E2C48C
CREAM = (241, 235, 226)


def font(size, weight=700):
    f = ImageFont.truetype(FONT, size)
    try:
        f.set_variation_by_axes([weight])
    except Exception:                      # a static build of the font: keep its weight
        pass
    return f


def stamp(im, label='SAMPLE', corner='br'):
    im = im.convert('RGBA')
    W, H = im.size
    m = min(W, H)
    size = max(14, round(m * 0.026))                    # 53 px on a 2048 master: about 11 px where it shows at 420 px
    f = font(size, 700)
    track = size * 0.16                                 # letter spacing, as the page's label type
    widths = [f.getlength(ch) for ch in label]
    tw = sum(widths) + track * (len(label) - 1)
    padx, pady = size * 0.9, size * 0.55
    bw, bh = round(tw + 2 * padx), round(size + 2 * pady)
    gap = round(m * 0.028)
    x = gap if 'l' in corner else W - gap - bw
    y = gap if 't' in corner else H - gap - bh
    layer = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    r = bh // 2
    d.rounded_rectangle((x + 2, y + 4, x + bw + 2, y + bh + 4), r, fill=(0, 0, 0, 70))      # a soft drop shadow
    layer = layer.resize((max(1, W // 8), max(1, H // 8))).resize(im.size, Image.BILINEAR)
    d = ImageDraw.Draw(layer)
    lw = max(2, round(size * 0.07))
    d.rounded_rectangle((x, y, x + bw, y + bh), r, fill=DEEP + (240,), outline=GOLD + (255,), width=lw)
    cx = x + padx
    ty = y + (bh - size) / 2 - size * 0.08
    for ch, w in zip(label, widths):
        d.text((cx, ty), ch, font=f, fill=GOLD + (255,))
        cx += w + track
    im.alpha_composite(layer)
    return im.convert('RGB')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('raw')
    ap.add_argument('out')
    ap.add_argument('--label', default='SAMPLE')
    ap.add_argument('--corner', default='br', choices=['br', 'bl', 'tr', 'tl'])
    ap.add_argument('--band', default=None, help='ignored since v10 (the badge is one word)')
    a = ap.parse_args()
    stamp(Image.open(a.raw), a.label, a.corner).save(a.out, quality=88)
    print('wrote', a.out)


if __name__ == '__main__':
    sys.exit(main())
