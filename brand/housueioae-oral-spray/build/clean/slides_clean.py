#!/usr/bin/env python3
"""Gallery slides and quantity images for the 7 store sales pages (v7).

For every product in build/clean/products it writes, into OUT_DIR:

  hsc-<slug>-slide-why.jpg    the product on a white card, the promise and four label facts
  hsc-<slug>-slide-ba.jpg     the before/after pair, captioned as illustrative
  hsc-<slug>-slide-how.jpg    the three how-to photos, numbered
  hsc-<slug>-slide-specs.jpg  the product facts and the one safety line that matters most
  hsc-<slug>-qty1/2/3.jpg     1, 2 or 3 of the product side by side on white, for the quantity cards

Slides use the spray page's look (build/slides.py): 1080x1080 HTML canvases in Poppins and the brand
colours, rendered by Chromium at 1.5x. The top-left laurel badge carries a label fact (P["badge"]),
never an endorsement. The product is always the store's own white-background photo, never an AI redraw.

usage: python3 build/clean/slides_clean.py REF_DIR PHOTO_DIR OUT_DIR
  REF_DIR    the store's white-background product photos (clean-NN-white.png)
  PHOTO_DIR  the exported page photos (hsc-<slug>-<key>.jpg, from export.py)
  OUT_DIR    where the JPGs go (often the same folder as PHOTO_DIR)
"""
import html
import json
import os
import subprocess
import sys

from PIL import Image, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import laurel  # noqa: E402
from products import ALL  # noqa: E402

INK, SUN, CREAM, PAPER, MUTED = "#1A1A1A", "#F5B400", "#FFF8E8", "#FFFCFA", "#5E574E"
SLIDE_KEYS = ("why", "ba", "how", "specs")

CSS = f"""
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1080px;height:1080px}}
body{{font-family:Poppins,sans-serif;color:{INK};-webkit-font-smoothing:antialiased;overflow:hidden}}
.s{{position:relative;width:1080px;height:1080px;overflow:hidden}}
.laurel{{position:absolute;left:44px;top:38px;display:flex;align-items:center;gap:4px;color:{INK}}}
.laurel .b{{display:block;flex:none;width:36px}}
.laurel .b svg{{display:block;width:100%;height:auto}}
.laurel .r{{transform:scaleX(-1)}}
.laurel .t{{font-weight:800;font-size:21px;line-height:1.12;letter-spacing:.07em;text-transform:uppercase;text-align:center}}
h2{{font-weight:800;letter-spacing:-.025em;line-height:1.04;text-wrap:balance}}
.hl{{background:linear-gradient(transparent 58%,{SUN} 58%,{SUN} 92%,transparent 92%);padding:0 .06em}}
.eyebrow{{position:absolute;left:340px;top:58px;font-weight:700;font-size:26px;letter-spacing:.16em;text-transform:uppercase}}
.card{{background:#fff;border:4px solid {INK};border-radius:32px;box-shadow:10px 10px 0 {INK};overflow:hidden}}
.chip2{{display:flex;align-items:center;gap:16px;background:#fff;border:3px solid {INK};border-radius:22px;padding:16px 20px;box-shadow:5px 5px 0 {INK}}}
.chip2 i{{flex:0 0 46px;height:46px;border-radius:50%;background:{SUN};display:grid;place-items:center}}
.chip2 span{{font-weight:800;font-size:29px;line-height:1.1}}
.tag{{position:absolute;font-weight:700;font-size:26px;padding:10px 22px;border-radius:999px}}
.num{{display:grid;place-items:center;width:64px;height:64px;border-radius:50%;background:{SUN};border:4px solid {INK};font-weight:800;font-size:32px}}
"""

TICK = (f'<svg width="26" height="26" viewBox="0 0 24 24" fill="none"><path d="M5 12.5l4.5 4.5L19 7.5" stroke="{INK}" '
        'stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/></svg>')


def e(s):
    return html.escape(s, quote=False)


def url(path):
    return "file://" + os.path.abspath(path)


def badge(text, color=INK):
    t = "<br>".join(e(x) for x in text.split("|"))
    b = laurel.svg()
    return (f'<div class="laurel" style="color:{color}"><span class="b">{b}</span>'
            f'<span class="t">{t}</span><span class="b r">{b}</span></div>')


def page(body, bg):
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head>'
            f'<body><div class="s" style="background:{bg}">{body}</div></body></html>')


def ink_bar(text, h=112, size=30):
    return (f'<div style="position:absolute;left:0;right:0;bottom:0;height:{h}px;background:{INK};color:#fff;display:flex;'
            f'align-items:center;padding:0 56px;font-weight:700;font-size:{size}px;line-height:1.25"><div>{text}</div></div>')


def highlight_last(title):
    """'A floating net for loose lint' -> the last two words get the yellow marker."""
    w = title.split()
    return e(" ".join(w[:-2])) + ' <span class="hl">' + e(" ".join(w[-2:])) + "</span>"


def trimmed(ref):
    """The product photo trimmed to the product, with a little white margin kept."""
    im = Image.open(ref).convert("RGB")
    diff = ImageChops.difference(im, Image.new("RGB", im.size, (255, 255, 255)))
    box = diff.point(lambda v: 255 if v > 18 else 0).getbbox() or (0, 0, im.width, im.height)
    pad = 12
    box = (max(box[0] - pad, 0), max(box[1] - pad, 0), min(box[2] + pad, im.width), min(box[3] + pad, im.height))
    return im.crop(box)


def quantity_image(ref, n, out, size=1200):
    """n copies of the product side by side on white, centred, as large as fits."""
    prod = trimmed(ref)
    gap = 0.04 * size
    max_w, max_h = 0.9 * size, 0.78 * size
    scale = min(max_h / prod.height, (max_w - gap * (n - 1)) / (n * prod.width))
    w, h = round(prod.width * scale), round(prod.height * scale)
    one = prod.resize((w, h), Image.LANCZOS)
    canvas = Image.new("RGB", (size, size), (255, 255, 255))
    total = n * w + (n - 1) * gap
    x0, y = (size - total) / 2, (size - h) / 2
    for i in range(n):
        canvas.paste(one, (round(x0 + i * (w + gap)), round(y)))
    canvas.save(out, "JPEG", quality=88, optimize=True, progressive=True)


def slides(p, ref, photo):
    """The four slide documents for one product, keyed like SLIDE_KEYS."""
    s = p["slug"]
    title, points = p["slides"]["why"]
    chips = "".join(f'<div class="chip2"><i>{TICK}</i><span>{e(x)}</span></div>' for x in points)
    why = page(f"""
{badge(p['badge'])}<p class="eyebrow">{e(p['title'])}</p>
<h2 style="position:absolute;left:56px;top:150px;width:968px;font-size:74px">{highlight_last(title)}</h2>
<div class="card" style="position:absolute;left:56px;top:352px;width:500px;height:560px;display:grid;place-items:center">
  <img src="{url(ref)}" style="width:100%;height:100%;object-fit:contain">
</div>
<div style="position:absolute;left:600px;top:372px;width:424px;display:flex;flex-direction:column;gap:22px">{chips}</div>
{ink_bar(e(p['hero']['benefits'][-1].replace('<strong>', '').replace('</strong>', '')), 112, 27)}""", CREAM)

    b = p["ba"]
    ba = page(f"""
{badge(p['badge'])}<p class="eyebrow">Before &amp; after</p>
<h2 style="position:absolute;left:56px;top:150px;width:968px;font-size:64px">{b['heading'].replace('<em>', '<span class="hl">').replace('</em>', '</span>')}</h2>
<div class="card" style="position:absolute;left:56px;top:340px;width:466px;height:560px">
  <img src="{url(os.path.join(photo, f'hsc-{s}-before.jpg'))}" style="width:100%;height:100%;object-fit:cover">
  <span class="tag" style="left:20px;top:20px;background:#fff;color:{INK};border:3px solid {INK}">Before</span>
</div>
<div class="card" style="position:absolute;left:558px;top:340px;width:466px;height:560px">
  <img src="{url(os.path.join(photo, f'hsc-{s}-after.jpg'))}" style="width:100%;height:100%;object-fit:cover">
  <span class="tag" style="left:20px;top:20px;background:{SUN};color:{INK};border:3px solid {INK}">After</span>
</div>
{ink_bar('Illustrative photos. Results vary with the surface, the item and how the directions are followed.', 112, 26)}""", PAPER)

    steps = p["steps"]["steps"]
    cols = ""
    for i, (when, t, _d) in enumerate(steps, 1):
        cols += f"""
<div style="position:absolute;left:{56 + (i - 1) * 330}px;top:330px;width:308px">
  <div class="card" style="height:410px"><img src="{url(os.path.join(photo, f'hsc-{s}-step{i}.jpg'))}" style="width:100%;height:100%;object-fit:cover"></div>
  <div style="display:flex;align-items:center;gap:14px;margin-top:26px"><span class="num">{i}</span>
    <div><div style="font-weight:600;font-size:20px;letter-spacing:.1em;text-transform:uppercase;color:{MUTED}">{e(when)}</div>
    <div style="font-weight:800;font-size:28px;line-height:1.1">{e(t)}</div></div></div>
</div>"""
    how = page(f"""
{badge(p['badge'])}<p class="eyebrow">How to use</p>
<h2 style="position:absolute;left:56px;top:150px;width:968px;font-size:74px">{highlight_last(p['slides']['how'])}</h2>
{cols}
{ink_bar(e(p['steps']['lead']), 112, 27)}""", SUN)

    facts = [f for f in p["facts"]["facts"] if f[0] not in ("Shipping", "Who we are")][:6]
    rows = "".join(
        f'<div style="display:flex;gap:18px;padding:16px 0;border-bottom:2px solid #e6dfd2">'
        f'<div style="flex:0 0 180px;font-weight:700;font-size:22px;letter-spacing:.08em;text-transform:uppercase;color:{MUTED};padding-top:4px">{e(k)}</div>'
        f'<div style="font-weight:700;font-size:27px;line-height:1.25">{e(v)}</div></div>' for k, v in facts)
    specs = page(f"""
{badge(p['badge'])}<p class="eyebrow">Product facts</p>
<h2 style="position:absolute;left:56px;top:150px;width:968px;font-size:68px">Nothing hidden. <span class="hl">What you get.</span></h2>
<div style="position:absolute;left:56px;top:300px;width:600px">{rows}</div>
<div class="card" style="position:absolute;left:700px;top:330px;width:324px;height:420px;display:grid;place-items:center">
  <img src="{url(ref)}" style="width:100%;height:100%;object-fit:contain">
</div>
{ink_bar(f'<span style="color:{SUN}">Please note:</span> ' + e(p['slides']['specs_note']), 112, 27)}""", CREAM)
    return dict(zip(SLIDE_KEYS, (why, ba, how, specs)))


RENDER_JS = """const { chromium } = require('playwright');
const files = require(process.argv[2]);
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1080 }, deviceScaleFactor: 1.5 });
  let bad = 0;
  for (const f of files) {
    await p.goto('file://' + f.html, { waitUntil: 'load' });
    await p.evaluate(() => document.fonts.ready);
    const over = await p.evaluate(() => [...document.querySelectorAll('.s *')].filter(e => { const r = e.getBoundingClientRect(); return r.width && (r.right > 1081 || r.bottom > 1081 || r.left < -1); }).map(e => e.tagName + ':' + (e.textContent || '').trim().slice(0, 30)).slice(0, 5));
    const broken = await p.evaluate(() => [...document.images].filter(i => !i.naturalWidth).map(i => i.src));
    if (over.length) { bad++; console.log('OVERFLOW', f.out, JSON.stringify(over)); }
    if (broken.length) { bad++; console.log('BROKEN', f.out, JSON.stringify(broken)); }
    await p.screenshot({ path: f.out, type: 'jpeg', quality: 86 });
  }
  await b.close();
  console.log(files.length + ' slides rendered');
  process.exit(bad ? 1 : 0);
})();
"""


def main(refs, photo, out):
    os.makedirs(out, exist_ok=True)
    src = os.path.join(out, "slides-src")
    os.makedirs(src, exist_ok=True)
    files = []
    for p in ALL:
        ref = os.path.join(refs, p["white"])
        for n in (1, 2, 3):
            quantity_image(ref, n, os.path.join(out, f"hsc-{p['slug']}-qty{n}.jpg"))
        for key, doc in slides(p, ref, photo).items():
            h = os.path.join(src, f"{p['slug']}-{key}.html")
            with open(h, "w", encoding="utf-8") as fh:
                fh.write(doc)
            files.append({"html": os.path.abspath(h), "out": os.path.abspath(os.path.join(out, f"hsc-{p['slug']}-slide-{key}.jpg"))})
    man = os.path.join(src, "manifest.json")
    with open(man, "w") as fh:
        json.dump(files, fh, indent=1)
    js = os.path.join(src, "render.js")
    with open(js, "w") as fh:
        fh.write(RENDER_JS)
    subprocess.run(["node", js, man], check=True)
    print(f"{len(ALL) * 3} quantity images and {len(files)} slides in {out}")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:4])
