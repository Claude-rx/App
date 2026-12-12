#!/usr/bin/env python3
"""Shop-by-pet illustrations (home page) -> theme/assets/gailc-pet-{dog,cat}.webp

  ART_SRC=/path/to/masters python3 scripts/build_pet_art.py

The masters are two 2304x1856 drawings made with Kie AI (Nano Banana 2) in the style of the brand kit's
"FOR CATS / FOR DOGS" sticker (06_Brand_Elements/for-cats-for-dogs-sticker.png) and line illustration
(08_Illustrations_and_3D/illustration-man-with-dog.png). The cat was drawn first and the dog was then drawn as its
companion from the cat, so the two share the canvas, circle position, line weight and doodles (D-60).
Masters are kept locally in brand/source/pet-art/ (gitignored, like the rest of brand/source).

The generator's colours drift (its yellow came out #FEBB03, its ink #22030F). Each pixel is snapped to the nearest of
three classes at full size (background, yellow, ink) and repainted in the brand palette: background becomes
transparent, yellow becomes --g-color-yellow #FFCC00 and ink becomes --g-color-ink #0E050B. The image is then cropped
to the same square around the circle in both drawings and downscaled 2304 -> 720 in premultiplied alpha, which
anti-aliases the snapped edges again. The result sits on any card colour and keeps exact brand colours.
"""
import os
from pathlib import Path
import numpy as np
from PIL import Image

SRC = Path(os.environ.get("ART_SRC", Path(__file__).resolve().parent.parent / "brand" / "source" / "pet-art"))
OUT = Path(__file__).resolve().parent.parent / "theme" / "assets"

BG, YELLOW, INK = (239, 239, 237), (254, 188, 4), (30, 3, 14)        # as measured on the masters
BRAND_YELLOW, BRAND_INK = (0xFF, 0xCC, 0x00), (0x0E, 0x05, 0x0B)
CROP = (1110, 385, 2240, 1515)        # same 1130 px square in both masters: circle x 1215-2113, y 476-1450, doodles round it
SIZE = 720                            # shown at up to ~360 CSS px, so 2x


def build(src: Path, name: str):
    a = np.asarray(Image.open(src).convert("RGB")).astype(np.int32)
    centres = np.array([BG, YELLOW, INK], dtype=np.int32)
    dist = np.abs(a[:, :, None, :] - centres[None, None]).sum(-1)           # L1 distance to each class
    cls = dist.argmin(-1)
    out = np.zeros(a.shape[:2] + (4,), dtype=np.uint8)
    out[cls == 1] = BRAND_YELLOW + (255,)
    out[cls == 2] = BRAND_INK + (255,)
    im = Image.fromarray(out, "RGBA").crop(CROP)
    im = im.convert("RGBa").resize((SIZE, SIZE), Image.LANCZOS).convert("RGBA")   # premultiplied: no dark fringes
    im.save(OUT / f"{name}.webp", "WEBP", quality=90, method=6, exact=False)
    share = {k: float((cls == i).mean()) for i, k in enumerate(("bg", "yellow", "ink"))}
    print(name, im.size, (OUT / f"{name}.webp").stat().st_size, "bytes", {k: round(v, 3) for k, v in share.items()})


if __name__ == "__main__":
    build(SRC / "dog.png", "gailc-pet-dog")
    build(SRC / "cat.png", "gailc-pet-cat")
