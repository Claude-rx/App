#!/usr/bin/env python3
"""Brand elements from GAILC_Brand_Kit_v1 -> theme/assets (English-only versions for the US store).

  KIT=/path/to/GAILC_Brand_Kit_v1 python3 scripts/build_brand_elements.py

  gailc-tape.webp                 iridescent tape strip (top edge of pages and PDP images)
  gailc-badge-{environment,skin,stomach}.webp   Probiotic System badges, Chinese line removed
  gailc-sticker-discs.webp        cat & dog sticker discs only (ring text is redrawn in English as SVG)
  gailc-smile-tray.webp           smile tray with its printed lines removed (the page sets the manifesto in type)
  gailc-topo.webp                 topographic contour pattern (corner accents, max 3 per page)
  gailc-botanical-0N.webp         botanical engravings (plant-extract products only)
  gailc-marquee.mp4, gailc-symbol-spin.mp4      motion #3 and #2, copied as-is
"""
import os, shutil, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
import media_ops as M

KIT = Path(os.environ["KIT"]); EL = KIT / "06_Brand_Elements"
OUT = Path(__file__).resolve().parent.parent / "theme" / "assets"

def save(im, name, q=88):
    im.save(OUT / name, "WEBP", quality=q, method=6); print(name, im.size)

# tape strip: 3840x60 -> 1920x30
t = Image.open(EL / "iridescent-tape-strip.jpg").convert("RGB"); save(t.resize((1920, 30), Image.LANCZOS), "gailc-tape.webp", 82)

# probiotic system badges: white-out the Chinese line (between the emblem and the English label)
for k in ("environment", "skin", "stomach"):
    b = Image.open(EL / f"probiotic-badge-{k}.png").convert("RGBA"); w, h = b.size
    a = np.array(b); y0, y1, x0, x1 = int(h * .655), int(h * .748), int(w * .2), int(w * .8)
    a[y0:y1, x0:x1, 3] = 0          # badge interior is transparent: clear the Chinese line entirely
    save(Image.fromarray(a), f"gailc-badge-{k}.webp")

# cat & dog sticker: keep the two yellow discs (and the line drawings inside), drop the bilingual ring text
from scipy import ndimage
s = Image.open(EL / "for-cats-for-dogs-sticker.png").convert("RGB"); a = np.array(s).astype(int)
yel = (a[..., 0] > 200) & (a[..., 1] > 160) & (a[..., 2] < 120)
lab, n = ndimage.label(yel); sizes = ndimage.sum(yel, lab, range(1, n + 1))
keep = np.isin(lab, [i + 1 for i, v in enumerate(sizes) if v > sizes.max() * 0.15])
mask = ndimage.binary_fill_holes(ndimage.binary_closing(keep, iterations=6))
rgba = np.dstack([np.array(s), (mask * 255).astype(np.uint8)])
im = Image.fromarray(rgba); im = im.crop(im.getbbox()); save(im, "gailc-sticker-discs.webp")

# smile tray: blend the printed lines into the tray green
tr = Image.open(EL / "smile-tray.png").convert("RGB")
tr = M.patch(tr, [(0.12, 0.735, 0.88, 0.835)]); save(tr, "gailc-smile-tray.webp", 85)   # both lines go: the English one has typos; the page sets the manifesto in type

# topographic pattern
tp = Image.open(EL / "topographic-line-pattern.png").convert("RGBA"); save(tp, "gailc-topo.webp", 85)

# botanical engravings
for i in (1, 2):   # 03 and 04 read as cannabis leaves to US eyes; 04 and 05 carry Chinese type
    p = KIT / "08_Illustrations_and_3D" / f"botanical-engraving-0{i}.png"
    if p.exists():
        e = Image.open(p).convert("RGBA"); a = np.array(e).astype(int)
        # drop the supplier tape band (iridescent, carries Chinese type) at the top: rows with strong colour
        sat = (a[..., :3].max(-1) - a[..., :3].min(-1)) * (a[..., 3] > 0)
        top = 0
        for y in range(int(a.shape[0] * .25)):
            if (sat[y] > 40).mean() > .25: top = y + 1
        e = e.crop((0, top + (4 if top else 0), e.width, e.height))
        e.thumbnail((900, 900), Image.LANCZOS); save(e, f"gailc-botanical-0{i}.webp", 82)

for src, dst in (("gailc-dotted-wordmark-marquee_tmall-header.mp4", "gailc-marquee.mp4"), ("gailc-3d-symbol-spin_tmall.mp4", "gailc-symbol-spin.mp4")):
    shutil.copy(KIT / "05_Animations" / src, OUT / dst); print(dst)
