#!/usr/bin/env python3
"""stamp_sample.py: burn SAMPLE into a stand-in image, so it can never pass for the real thing (needs Pillow).

Every sample picture on the review builds (the doctor's stand-ins, the sample review photos) carries two marks in its
pixels, not only a tag in the page: a large diagonal SAMPLE across the middle and an indigo band along the bottom
that says what it is. The page adds a "Sample photo · replace" tag on top (docs/06).

  python3 tools/stamp_sample.py RAW OUT [--band "SAMPLE · AI stand-in, not a real doctor · replace with a real photo"]

The band text defaults to the doctor wording above; sample reviews pass their own.
"""
import argparse
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = os.path.join(ROOT, 'assets', 'fonts', 'nx-figtree-400-700-normal-latin.woff2')
DEEP = (15, 28, 51)
DOCTOR_BAND = 'SAMPLE  ·  AI stand-in, not a real doctor  ·  replace with a real photo'


def font(size, weight=650):
    f = ImageFont.truetype(FONT, size)
    try:
        f.set_variation_by_axes([weight])
    except Exception:                      # a static build of the font: keep its weight
        pass
    return f


def stamp(im, band=DOCTOR_BAND):
    im = im.convert('RGB')
    W, H = im.size
    # 1 · the diagonal watermark: outlined white letters at 55%, rotated along the diagonal
    side = int(math.hypot(W, H))
    layer = Image.new('RGBA', (side, side), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    f = font(int(min(W, H) * 0.2), 700)
    tw = d.textlength('SAMPLE', font=f)
    d.text(((side - tw) / 2, side / 2 - f.size * 0.62), 'SAMPLE', font=f, fill=(255, 255, 255, 60),
           stroke_width=max(3, f.size // 40), stroke_fill=(255, 255, 255, 150))
    layer = layer.rotate(math.degrees(math.atan2(H, W)), resample=Image.BICUBIC)
    im = im.convert('RGBA')
    im.alpha_composite(layer, ((W - side) // 2, (H - side) // 2))
    # 2 · the band along the bottom
    bh = max(44, int(H * 0.056))
    d = ImageDraw.Draw(im)
    d.rectangle((0, H - bh, W, H), fill=DEEP + (255,))
    size = int(bh * 0.42)
    bf = font(size, 600)
    while d.textlength(band, font=bf) > W * 0.94 and size > 10:
        size -= 1
        bf = font(size, 600)
    tw = d.textlength(band, font=bf)
    d.text(((W - tw) / 2, H - bh / 2 - size * 0.62), band, font=bf, fill=(241, 235, 226, 255))
    return im.convert('RGB')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('raw')
    ap.add_argument('out')
    ap.add_argument('--band', default=DOCTOR_BAND)
    a = ap.parse_args()
    stamp(Image.open(a.raw), a.band).save(a.out, quality=88)
    print('wrote', a.out)


if __name__ == '__main__':
    sys.exit(main())
