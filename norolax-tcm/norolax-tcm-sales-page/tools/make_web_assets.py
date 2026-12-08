#!/usr/bin/env python3
"""make_web_assets.py: derive web-ready images from the kit's masters (needs Pillow).

1. Engravings (assets/engravings/src/*.png, generated with Kie.ai GPT Image 2.5 using the docs/06 look line)
   are turned into ONE transparent ink, like the herbs: charcoal (on paper) and cream (on walnut / indigo).
   Output: assets/engravings/{name}-{ink}.webp (800 px masters; the 3:2 village 1200 px) and web copies
   assets/web/engravings/{name}-{ink}-480.webp and -320.webp (page uses the smallest that is sharp at 2x).
2. Herbs (assets/herbs/*.webp, 800 px) get 480 and 320 px copies in assets/web/herbs/ (shown at 76 to 230 px).
3. The hero composition (packaging SVG + herbs, rendered by tools/raster_hero.mjs) and the Eleven Botanicals plate
   become WebP at three widths for the first screen (620 / 860 / 1240; LCP under 100 KB).

Re-run after adding or replacing a source: python3 tools/make_web_assets.py [sources] [engravings] [herbs] [hero]"""
import glob, os
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INKS = {'charcoal': (0x37, 0x34, 0x2A), 'cream': (0xF1, 0xE8, 0xD6), 'indigo': (0x1F, 0x35, 0x52)}


def percentile(values, p):
    values = sorted(values)
    return values[min(len(values) - 1, max(0, int(len(values) * p)))]


def to_alpha(src):
    """Luminance to ink coverage: paper -> 0, darkest ink -> 1."""
    im = Image.open(src).convert('L')
    small = im.resize((256, int(256 * im.height / im.width)))
    px = list(small.get_flattened_data() if hasattr(small, 'get_flattened_data') else small.getdata())
    paper = percentile(px, 0.90)   # the paper (vignettes fade into it)
    ink = percentile(px, 0.01)
    span = max(1, paper - 6 - ink)
    lut = [0 if v >= paper - 6 else min(255, int(round(255 * ((paper - 6 - v) / span) ** 0.92))) for v in range(256)]
    return im.point(lut)


def crop_square(alpha, pad=0.05, square=True):
    box = alpha.point(lambda v: 255 if v > 18 else 0).getbbox() or (0, 0, alpha.width, alpha.height)
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    side_w, side_h = (max(w, h),) * 2 if square else (w, h)
    side_w, side_h = int(side_w * (1 + 2 * pad)), int(side_h * (1 + 2 * pad))
    out = Image.new('L', (side_w, side_h), 0)
    out.paste(alpha.crop(box), ((side_w - w) // 2, (side_h - h) // 2))
    return out


def save_ink(alpha, ink, path, size, web=False):
    """One flat ink colour, coverage in the alpha channel. Web copies use a lighter alpha encoding
    (alpha_quality 60 halves the bytes of dense hatching with no visible change at display size)."""
    a = alpha.copy()
    a.thumbnail((size, size), Image.LANCZOS)
    rgba = Image.new('RGBA', a.size, INKS[ink] + (0,))
    rgba.putalpha(a)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    rgba.save(path, 'WEBP', quality=74 if web else 84, alpha_quality=60 if web else 90, method=4)
    return os.path.getsize(path)


def engravings():
    for src in sorted(glob.glob(os.path.join(ROOT, 'assets', 'engravings', 'src', '*.png'))):
        name = os.path.basename(src)[:-4]
        wide = name.startswith('01-')                     # the village is a 3:2 landscape
        alpha = crop_square(to_alpha(src), pad=0.03 if wide else 0.05, square=not wide)
        for ink in ('charcoal', 'cream'):
            big = save_ink(alpha, ink, os.path.join(ROOT, 'assets', 'engravings', f'{name}-{ink}.webp'), 1200 if wide else 800)
            web = save_ink(alpha, ink, os.path.join(ROOT, 'assets', 'web', 'engravings', f'{name}-{ink}-480.webp'), 720 if wide else 480, web=True)
            small = save_ink(alpha, ink, os.path.join(ROOT, 'assets', 'web', 'engravings', f'{name}-{ink}-320.webp'), 320, web=True)
            print(f'{name:28s} {ink:8s} {big // 1024:4d} KB  web {web // 1024:3d} KB  small {small // 1024:3d} KB')


def herbs():
    for src in sorted(glob.glob(os.path.join(ROOT, 'assets', 'herbs', '*.webp'))):
        for size in (480, 320):
            im = Image.open(src)
            im.thumbnail((size, size), Image.LANCZOS)
            out = os.path.join(ROOT, 'assets', 'web', 'herbs', os.path.basename(src).replace('.webp', f'-{size}.webp'))
            os.makedirs(os.path.dirname(out), exist_ok=True)
            im.save(out, 'WEBP', quality=74, alpha_quality=60, method=4)
    print('herbs: 480 and 320 px copies in assets/web/herbs/')


def shrink_sources():
    """Kie masters arrive as 1024 px RGB PNGs; the art is one ink, so keep them as optimised greyscale PNGs."""
    for src in sorted(glob.glob(os.path.join(ROOT, 'assets', 'engravings', 'src', '*.png'))):
        im = Image.open(src)
        if im.mode != 'L':
            im.convert('L').save(src, optimize=True)
    print('sources: greyscale PNG masters in assets/engravings/src/')


def hero():
    """Hero composition (rendered by tools/raster_hero.mjs) and the Eleven Botanicals plate, as WebP for the first screen."""
    src = os.path.join(ROOT, 'assets', 'web', 'hero', 'hero-composition.png')
    if os.path.exists(src):
        im = Image.open(src).convert('RGB')
        for w in (1240, 860, 620, 240):   # 240: gallery thumbnail
            out = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
            path = os.path.join(ROOT, 'assets', 'web', 'hero', f'hero-composition-{w}.webp')
            out.save(path, 'WEBP', quality=80 if w != 860 else 78, method=6)
            print(f'hero {w}: {os.path.getsize(path) // 1024} KB')
    thumb = os.path.join(ROOT, 'assets', 'web', 'hero', 'placement-map-thumb.png')
    if os.path.exists(thumb):
        path = os.path.join(ROOT, 'assets', 'web', 'hero', 'placement-map-240.webp')
        Image.open(thumb).convert('RGB').save(path, 'WEBP', quality=80, method=6)
        print(f'placement thumb: {os.path.getsize(path) // 1024} KB')
    plate = os.path.join(ROOT, 'assets', 'key-visual', 'norolax-eleven-botanicals-plate-1200x1600.jpg')
    for w in (900, 300):
        im = Image.open(plate).convert('RGB')
        im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        path = os.path.join(ROOT, 'assets', 'web', 'hero', f'botanicals-plate-{w}.webp')
        im.save(path, 'WEBP', quality=80, method=6)
        print(f'plate {w}: {os.path.getsize(path) // 1024} KB')


if __name__ == '__main__':
    import sys
    jobs = {'sources': shrink_sources, 'engravings': engravings, 'herbs': herbs, 'hero': hero}
    picked = [a for a in sys.argv[1:] if a in jobs] or list(jobs)
    for name in picked:
        jobs[name]()
