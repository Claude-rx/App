#!/usr/bin/env python3
"""make_photos.py: turn the photography masters (assets/photo/src/*.jpg) into responsive WebP (needs Pillow).

The masters are AI product photography made with Kie.ai (GPT Image 2.5) from the real Contour patch photos as
references (Zed chose "full AI product shots", 8 Dec 2026). Every photo with a person is labelled "Model" on the page.
assets/photo/photos.json lists each photo: file, what it shows, whether it shows a person (needs the Model label).

Output: assets/web/photo/{name}-{w}.webp at 480, 800, 1200 and 1600 px wide (never wider than the master),
plus {name}-240.webp for thumbnails (quality 68), and {name}-160.webp for the photos marked "thumb": true
(the gallery strip, where a thumb shows 57 to 88 px wide: a phone at 2x and a desktop pick 160, a phone at 3x 240). A photo can lower the quality of
some widths with "quality": {"800": 70} in photos.json: the three hero frames do, so the first screen stays light.
A photo with fine film grain can take "soften": 0.8 (a Gaussian radius in master pixels, applied before the resize):
the grain costs bytes, not detail (v10: the remade hero, nx-use-peel, 143 KB at 800 px without it, 122 KB with it).
Run: python3 tools/make_photos.py [name ...]   (names: only those photos; none: all)
"""
import json, os, sys
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'assets', 'photo', 'src')
OUT = os.path.join(ROOT, 'assets', 'web', 'photo')
WIDTHS = (240, 480, 800, 1200, 1600)
THUMB = 160                                                   # the gallery strip only ("thumb": true)
QUALITY = {160: 66, 240: 68, 480: 80, 800: 78, 1200: 78, 1600: 78}   # thumbnails show at 64 to 110 px: lighter, still sharp


def main():
    os.makedirs(OUT, exist_ok=True)
    meta = json.load(open(os.path.join(ROOT, 'assets', 'photo', 'photos.json'), encoding='utf-8'))
    total = 0
    only = set(sys.argv[1:])
    for p in meta['photos']:
        if only and p['name'] not in only:
            continue
        im = Image.open(os.path.join(SRC, p['file'])).convert('RGB')
        if p.get('soften'):
            im = im.filter(ImageFilter.GaussianBlur(p['soften']))
        q = {**QUALITY, **{int(k): v for k, v in p.get('quality', {}).items()}}
        for w in ((THUMB,) if p.get('thumb') else ()) + WIDTHS:
            if w > im.width:
                continue
            h = round(im.height * w / im.width)
            out = os.path.join(OUT, f"{p['name']}-{w}.webp")
            im.resize((w, h), Image.LANCZOS).save(out, 'WEBP', quality=q[w], method=6)
            total += os.path.getsize(out)
        print(f"{p['name']:22s} {im.width}x{im.height}  person: {p['person']}")
    print(f'wrote {OUT} ({total // 1024} KB)')


if __name__ == '__main__':
    sys.exit(main())
