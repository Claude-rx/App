#!/usr/bin/env python3
"""Cut a tall full-page screenshot into review slices.

  python3 scripts/slices.py shot.png outdir [slice_px] [scale] [png|jpg]
"""
import sys
from pathlib import Path
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
src, out = Path(sys.argv[1]), Path(sys.argv[2])
step = int(sys.argv[3]) if len(sys.argv) > 3 else 4000
scale = float(sys.argv[4]) if len(sys.argv) > 4 else 0.5
fmt = sys.argv[5] if len(sys.argv) > 5 else "png"
out.mkdir(parents=True, exist_ok=True)
im = Image.open(src).convert("RGB")
n = 0
for y in range(0, im.height, step):
    part = im.crop((0, y, im.width, min(im.height, y + step)))
    part = part.resize((max(1, int(part.width * scale)), max(1, int(part.height * scale))), Image.LANCZOS)
    n += 1
    if fmt == "jpg":
        part.save(out / f"{src.stem}-{n:02d}.jpg", quality=86, optimize=True)
    else:
        part.save(out / f"{src.stem}-{n:02d}.png")
print(n, "slices", im.size)
