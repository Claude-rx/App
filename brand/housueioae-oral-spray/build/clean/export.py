#!/usr/bin/env python3
"""Export the approved Kie photos for the 7 store sales pages as web JPGs.

Picks, for every product and shot, the latest take the review approved in kie-ledger.json
(two shots come from the model bake-off instead: see OVERRIDES), and writes:

  OUT/hsc-<slug>-<key>.jpg      the full photo, at most 1600 px wide (3:4 or 1:1 as generated)
  OUT/hsc-<slug>-<key>-sq.jpg   a 1:1 crop for the gallery, for the 3:4 shots listed in SQUARE

usage: python3 build/clean/export.py GEN_DIR OUT_DIR
  GEN_DIR  the folder fetch.py downloaded into (slug__key__tN.png, bakeoff__*.png)
  OUT_DIR  where the JPGs go (they are uploaded to Shopify Files as they are named here)
"""
import json
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
KEYS = ["hero", "inuse", "problem", "macro", "before", "after", "step1", "step2", "step3", "dream", "plinth", "detail"]
# Shots picked in the model bake-off (logged as bakeoff entries in kie-ledger.json and art/kie-prompts.json).
OVERRIDES = {("drain-cleaner", "hero"): "bakeoff__drain-sink__t2.png",
             ("pink-paste", "inuse"): "bakeoff__paste-stove__t2.png"}
# 3:4 shots that also go in the 1:1 gallery; the crop keeps the upper part, where hands and product sit.
SQUARE = {"hero": 0.35, "inuse": 0.42, "macro": 0.5, "detail": 0.45, "step2": 0.5, "dream": 0.4}
MAX_W = 1600


def approved():
    best = {}
    for e in json.load(open(os.path.join(HERE, "kie-ledger.json"))):
        if e.get("verdict") == "approved" and e["key"] in KEYS:
            k = (e["slug"], e["key"])
            if k not in best or e["take"] > best[k]["take"]:
                best[k] = e
    return {k: f"{k[0]}__{k[1]}__t{e['take']}.png" for k, e in best.items()}


def selection():
    sel = approved()
    sel.update(OVERRIDES)
    return sel


def save(im, path):
    im.save(path, "JPEG", quality=84, optimize=True, progressive=True)


def main(gen, out):
    os.makedirs(out, exist_ok=True)
    sel = selection()
    slugs = sorted({s for s, _ in sel})
    missing = [(s, k) for s in slugs for k in KEYS if (s, k) not in sel]
    if missing:
        sys.exit(f"missing approved shots: {missing}")
    n = 0
    for (slug, key), fn in sorted(sel.items()):
        im = Image.open(os.path.join(gen, fn)).convert("RGB")
        if im.width > MAX_W:
            im = im.resize((MAX_W, round(im.height * MAX_W / im.width)), Image.LANCZOS)
        save(im, os.path.join(out, f"hsc-{slug}-{key}.jpg"))
        n += 1
        if key in SQUARE and im.height > im.width:
            top = round((im.height - im.width) * SQUARE[key])
            save(im.crop((0, top, im.width, top + im.width)), os.path.join(out, f"hsc-{slug}-{key}-sq.jpg"))
            n += 1
    print(f"{n} files for {len(slugs)} products in {out}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
