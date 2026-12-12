#!/usr/bin/env python3
"""Convert media/ (PNG cutouts with alpha, JPG photos) to WebP theme assets: theme/assets/<name>.webp.

  python3 scripts/media_to_theme.py            # all files listed in media/manifest.json
Photos are capped at 1200 px (buyer photos 800 px) on the long side; cutouts keep their size.
Writes theme/assets/gailc-media.json too: name -> [width, height], so Liquid can set width/height and avoid layout shift.
"""
import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC, DST = ROOT / "media", ROOT / "theme" / "assets"
man = json.loads((SRC / "manifest.json").read_text())
dims = {}
for name in sorted(man):
    im = Image.open(SRC / name)
    stem = Path(name).stem
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA"); im.save(DST / f"{stem}.webp", "WEBP", quality=88, method=6)
    else:
        cap = 800 if "-ugc" in stem else 1200          # buyer photos render as small gallery tiles
        im = im.convert("RGB"); im.thumbnail((cap, cap), Image.LANCZOS)
        im.save(DST / f"{stem}.webp", "WEBP", quality=80, method=6)
    dims[stem] = list(im.size)
(DST / "gailc-media.json").write_text(json.dumps(dims, separators=(",", ":"), sort_keys=True))
print(len(dims), "images")
