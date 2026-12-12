#!/usr/bin/env python3
"""Audit: can a buyer photo be tied to the written review it was posted with?  (D-59)

Source: the Drive library (D-38).  Each product folder has `3_Reviews*/` with
  - `<Platform>-<ListingID>_review_NNN.jpg`  buyer photos, numbered per listing, and
  - `*_REVIEWS_TEXT_*.xlsx`, sheet "Reviews": one row per review with a "Photos" count.
The files carry no review number.  If they followed the sheet order, review k with n photos would own the next n files.

Result on 12 Dec 2026: on most listings the file count matches neither the photo total nor the number of reviews
with photos, and on the big odor listing the predicted pairs contradict the words (review #15 says "dog" in the
Chinese original; its predicted photos show a cat litter box and a cat tree).  Only small listings line up (Folding
Litter Box: photos 004-007 carry the date stamp 2025/01/16 of review #31).  So the site never presents a buyer photo
as the photo of a particular review: a card labels the photo and the words separately (gailc-home-reviews).

  python3 -I scripts/audit_photo_reviews.py <library_root>          -> per-listing counts + predicted pairs that pass
                                                                       the text filters, with contact sheets in
                                                                       $GAILC_SCRATCH for checking by eye
"""
import glob
import json
import os
import re
import sys
from pathlib import Path

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_reviews import (CAT, CAT_ONLY, CLAIMS, DOG, DOG_ONLY, LISTINGS, MAX_LEN, MIN_LEN, NEG_HINT, NOTE,  # noqa: E402
                           SHOP, clean)

ROOT = Path(__file__).resolve().parent.parent
SCRATCH = Path(os.environ.get('GAILC_SCRATCH', '/tmp/gailc-photo-reviews'))


def library_pairs(lib_root):
    """{listing_id: [ {row, files:[paths]} ... ]} for every review that has its photo files on disk."""
    pairs = {}
    for d in sorted(glob.glob(os.path.join(lib_root, '*', '*', '*', '3_Reviews*'))):
        xl = [x for x in os.listdir(d) if x.endswith('.xlsx')]
        if not xl:
            continue
        rows = list(openpyxl.load_workbook(os.path.join(d, xl[0]), read_only=True)['Reviews'].iter_rows(values_only=True))
        ix = {h: i for i, h in enumerate(rows[0])}
        files = {}
        for f in os.listdir(d):
            m = re.match(r'(Tmall|1688)-(\d+)_review_(\d+)\.(jpe?g|png|webp)$', f, re.I)
            if m:
                files.setdefault(m.group(2), {})[int(m.group(3))] = os.path.join(d, f)
        cursor = {}
        for r in rows[1:]:
            lid = clean(r[ix['Listing ID']])
            try:
                n = int(r[ix['Photos']] or 0)
            except (TypeError, ValueError):
                n = 0
            if n <= 0:
                continue
            start = cursor.get(lid, 0)
            cursor[lid] = start + n
            got = [files.get(lid, {}).get(k) for k in range(start + 1, start + n + 1)]
            if not all(got):
                continue          # the download stopped before this review's photos
            pairs.setdefault(lid, []).append({
                'n': clean(r[ix['#']]), 'listing': lid, 'platform': clean(r[ix['Platform']]),
                'date': clean(r[ix['Date']])[:10], 'text': clean(r[ix['Review (English)']]),
                'variant': clean(r[ix['Purchased variant (English)']]), 'flag': clean(r[ix['Flag']]),
                'type': clean(r[ix['Review type']]), 'files': got, 'seq': start + 1})
    return pairs


def text_ok(handle, p):
    t = p['text']
    if not p['type'].lower().startswith('written') or not (MIN_LEN <= len(t) <= MAX_LEN):
        return False
    if NOTE.search(t) or CLAIMS.search(t) or SHOP.search(t):
        return False
    if handle in DOG_ONLY and (CAT.search(t) or CAT.search(p['variant'])):
        return False
    if handle in CAT_ONLY and (DOG.search(t) or DOG.search(p['variant'])):
        return False
    return True


def candidates(lib_root):
    from PIL import Image, ImageDraw, ImageOps
    pairs = library_pairs(lib_root)
    SCRATCH.mkdir(parents=True, exist_ok=True)
    out = {}
    for handle, listings in LISTINGS.items():
        c = [p for lid in listings for p in pairs.get(lid, []) if text_ok(handle, p)]
        c.sort(key=lambda p: p['seq'])
        out[handle] = c
        print(f'\n== {handle}: {len(c)} candidates')
        for i, p in enumerate(c[:8]):
            neg = 'NEG ' if (p['flag'] or NEG_HINT.search(p['text'])) else ''
            print(f"  [{i}] #{p['n']} {p['platform']}-{p['listing']} seq{p['seq']} {p['date']} {len(p['files'])}ph {neg}| {p['text'][:140]}")
        if not c:
            continue
        W, cols = 220, 6
        show = c[:8]
        sheet = Image.new('RGB', (cols * W, len(show) * (W + 6)), 'white')
        dr = ImageDraw.Draw(sheet)
        for row, p in enumerate(show):
            dr.text((4, row * (W + 6) + 4), f"[{row}] #{p['n']} {p['date']}", fill='red')
            for col, f in enumerate(p['files'][:cols - 1]):
                im = ImageOps.exif_transpose(Image.open(f)).convert('RGB')
                im.thumbnail((W - 8, W - 8))
                sheet.paste(im, ((col + 1) * W + 4, row * (W + 6) + 4))
            words = p['text'][:200]
            for k in range(0, len(words), 30):
                dr.text((4, row * (W + 6) + 22 + k // 30 * 13), words[k:k + 30], fill='black')
        sheet.save(SCRATCH / f'{handle}.jpg', quality=78)
    with open(SCRATCH / 'candidates.json', 'w') as f:
        json.dump({h: [{k: v for k, v in p.items()} for p in c[:12]] for h, c in out.items()}, f, ensure_ascii=False, indent=1)
    print('\ncontact sheets in', SCRATCH)


def counts(lib_root):
    """Files on disk per listing against the sheet's photo total and its number of reviews with photos."""
    print(f"{'folder':44} {'listing':20} files  photos  reviews-with-photos")
    for d in sorted(glob.glob(os.path.join(lib_root, '*', '*', '*', '3_Reviews*'))):
        xl = [x for x in os.listdir(d) if x.endswith('.xlsx')]
        if not xl:
            continue
        rows = list(openpyxl.load_workbook(os.path.join(d, xl[0]), read_only=True)['Reviews'].iter_rows(values_only=True))
        ix = {h: i for i, h in enumerate(rows[0])}
        files, photos, revs = {}, {}, {}
        for f in os.listdir(d):
            m = re.match(r'(Tmall|1688)-(\d+)_review_\d+\.', f)
            if m:
                files[m.group(2)] = files.get(m.group(2), 0) + 1
        for r in rows[1:]:
            lid = clean(r[ix['Listing ID']])
            try:
                n = int(r[ix['Photos']] or 0)
            except (TypeError, ValueError):
                n = 0
            photos[lid] = photos.get(lid, 0) + n
            revs[lid] = revs.get(lid, 0) + (n > 0)
        for lid in sorted(set(files) | set(photos)):
            if files.get(lid) or photos.get(lid):
                print(f"{os.path.basename(os.path.dirname(d))[:44]:44} {lid:20} {files.get(lid, 0):5} {photos.get(lid, 0):7} {revs.get(lid, 0):8}")


if __name__ == '__main__':
    counts(sys.argv[1])
    candidates(sys.argv[1])
