"""Compose the 12 hero-carousel slides for the Housueioae sales page (v5).

The carousel sells on its own, in the page's story order: hook, the problem, the root problem,
the solution, why it works, the benefits, how to use (three different close-ups), before and
after, us vs them, what the experts say, verbatim reviews, and the offer with Subscribe & save
and the free gifts.

v5: no logo on the slides. The top-left corner carries a laurel badge with a true formula fact
("Xylitol-free formula", from the label), never a clinical or vet endorsement the brand doesn't hold.
v8: slide 1 leaves its top-left corner to the page's coded vet-guidance card (hsx-gallery), so it has no laurel.

Each slide is a 1080x1080 HTML canvas (Poppins, brand colours, hand-drawn art from build/art.py)
rendered by Chromium at 1.5x to a 1620x1620 JPG. Photos are the Kie.ai scenes logged in
art/kie-prompts.json; the product is always the real pack cutout, never an AI redraw.

usage: python3 build/slides.py PHOTO_DIRS PACK_RGBA OUT_DIR
  PHOTO_DIRS  one or more folders joined by ':' holding the photos: n1b_hero_sun_fix.jpg and
              n2b_flinch.jpg (slides v2), v4_lift2.jpg, v4_spray2_fix.jpg, v4_reward.jpg,
              v4_after.jpg (v4), v5_before_pinch.jpg (v5)
  PACK_RGBA   the official transparent pack photo (1312x1312, bottle left, carton right)
  OUT_DIR     where hsx-v5-slide-01..12 *.jpg and the HTML sources go
"""
import html
import json
import os
import subprocess
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import art  # noqa: E402
import content as C  # noqa: E402
import laurel  # noqa: E402

INK, SUN, RED, CREAM = "#1A1A1A", "#F5B400", "#E31C23", "#FFF8E8"

SLIDES = [(C.IMG[f"slide{i}"], C.ALT[f"slide{i}"]) for i in range(1, 13)]
EYEBROW_LEFT = 340  # the eyebrow sits to the right of the laurel badge

CSS = f"""
@font-face{{font-family:P;src:local('Poppins')}}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1080px;height:1080px}}
body{{font-family:Poppins,sans-serif;color:{INK};-webkit-font-smoothing:antialiased;overflow:hidden}}
.s{{position:relative;width:1080px;height:1080px;overflow:hidden}}
.laurel{{position:absolute;left:44px;top:38px;display:flex;align-items:center;gap:4px;color:{INK}}}
.laurel .b{{display:block;flex:none;width:36px}}
.laurel .b svg{{display:block;width:100%;height:auto}}
.laurel .r{{transform:scaleX(-1)}}
.laurel .t{{font-weight:800;font-size:21px;line-height:1.12;letter-spacing:.07em;text-transform:uppercase;text-align:center}}
h1,h2{{font-weight:800;letter-spacing:-.025em;line-height:1.02}}
h1{{font-size:92px}} h2{{font-size:78px}}
.hl{{background:linear-gradient(transparent 58%,{SUN} 58%,{SUN} 92%,transparent 92%);padding:0 .06em}}
.hl-r{{color:{RED}}}
.eyebrow{{font-weight:700;font-size:28px;letter-spacing:.16em;text-transform:uppercase}}
.chip{{display:inline-flex;align-items:center;gap:14px;background:#fff;border:3px solid {INK};border-radius:999px;padding:14px 26px;font-weight:700;font-size:32px;line-height:1}}
.chip i{{display:inline-grid;place-items:center;width:38px;height:38px;border-radius:50%;background:{SUN};font-style:normal}}
.chip2{{display:flex;align-items:center;gap:14px;width:290px;background:#fff;border:3px solid {INK};border-radius:22px;padding:12px 16px;box-shadow:5px 5px 0 {INK}}}
.chip2 i{{flex:0 0 50px;height:50px;border-radius:50%;background:{SUN};display:grid;place-items:center;font-style:normal;font-size:28px}}
.chip2 span{{font-weight:800;font-size:28px;line-height:1.05}}
.chip2 small{{display:block;font-weight:600;font-size:21px;opacity:.75;margin-top:2px}}
.tag{{position:absolute;font-weight:600;font-size:24px;padding:8px 16px;border-radius:999px;background:rgba(26,26,26,.72);color:#fff}}
.note{{font-size:26px;font-weight:500;line-height:1.3;opacity:.8}}
.tick,.cross{{display:inline-grid;place-items:center;width:52px;height:52px;border-radius:50%}}
.tick{{background:{INK}}} .cross{{background:#fff;border:3px solid #d6d0c4}}
.stars{{color:{SUN};font-size:38px;letter-spacing:4px;line-height:1}}
.stars b{{color:#d9d2c3;font-weight:400}}
"""

TICK = f'<span class="tick"><svg width="28" height="28" viewBox="0 0 24 24" fill="none"><path d="M5 12.5l4.5 4.5L19 7.5" stroke="{SUN}" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/></svg></span>'
CROSS = '<span class="cross"><svg width="22" height="22" viewBox="0 0 24 24" fill="none"><path d="M6 6l12 12M18 6L6 18" stroke="#9b9384" stroke-width="3.4" stroke-linecap="round"/></svg></span>'
BADGE = "Xylitol-free|formula"  # a label fact (xylitol-free), not an endorsement: see CLAIMS-CHECKLIST


def badge(color=INK, style=""):
    """The laurel badge that replaced the logo on every slide (top-left unless `style` moves it)."""
    t = "<br>".join(html.escape(x) for x in BADGE.split("|"))
    b = laurel.svg()
    return (f'<div class="laurel" style="color:{color};{style}"><span class="b">{b}</span>'
            f'<span class="t">{t}</span><span class="b r">{b}</span></div>')


ARROW = '<svg width="34" height="34" viewBox="0 0 24 24" fill="none"><path d="M5 12h13M13 6l6 6-6 6" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>'


def url(path):
    return "file://" + os.path.abspath(path)


def stars(n):
    return '<span class="stars" aria-label="%d out of 5 stars">%s<b>%s</b></span>' % (n, "★" * n, "★" * (5 - n))


def page(body, bg):
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head>'
            f'<body><div class="s" style="background:{bg}">{body}</div></body></html>')


def cutouts(pack, out_dir):
    """Split the official pack photo into bottle and carton PNGs (trimmed to their alpha)."""
    im = Image.open(pack).convert("RGBA")
    bottle = im.crop((240, 120, 588, 1210))
    carton = im.crop((614, 120, 1090, 1210))
    paths = {}
    for name, part in (("bottle", bottle), ("carton", carton)):
        part = part.crop(part.getbbox())
        p = os.path.join(out_dir, f"pack-{name}.png")
        part.save(p)
        paths[name] = p
    return paths


def sized(svg, w, h=None):
    return svg.replace("<svg", f'<svg width="{w}" height="{h or w}"', 1)


def photo_finder(photos):
    """PHOTO_DIR may list several folders (os.pathsep-separated); the first one holding a file wins."""
    dirs = photos.split(os.pathsep)

    def find(name):
        for d in dirs:
            p = os.path.join(d, name)
            if os.path.exists(p):
                return url(p)
        return url(os.path.join(dirs[0], name))  # build() checks REQUIRED_PHOTOS before rendering
    return find


# every photo the carousel uses, once each (how-to and after: v4 scenes; before: the v5 nose-pinch)
REQUIRED_PHOTOS = ["n1b_hero_sun_fix.jpg", "n2b_flinch.jpg", "v4_lift2.jpg", "v4_spray2_fix.jpg", "v4_reward.jpg",
                   "v5_before_pinch.jpg", "v4_after.jpg"]


def ink_bar(text, h=112, size=31):
    return (f'<div style="position:absolute;left:0;right:0;bottom:0;height:{h}px;background:{INK};color:#fff;display:flex;'
            f'align-items:center;padding:0 56px;font-weight:700;font-size:{size}px;line-height:1.22"><div>{text}</div></div>')


def boxed(text):
    return (f'<span style="display:inline-block;margin-top:8px;background:#fff;border:4px solid {INK};border-radius:16px;'
            f'padding:0 16px 4px">{text}</span>')


def compose(photos, cut):
    """The 12 slide documents (HTML strings) in carousel order. `cut` maps bottle/carton to PNG paths.

    The order tells the whole story on its own: hook, problem, root problem, solution, why it works,
    benefits, how to use, before/after, us vs them, what experts say, reviews, offer.
    """
    P = photo_finder(photos)
    mark = badge()
    covers = os.path.join(ROOT, "bonuses", "covers")
    cv = lambda n: url(os.path.join(covers, n))  # noqa: E731
    pages = []

    def eyebrow(text, color=INK, left=EYEBROW_LEFT, extra=""):
        return f'<div class="eyebrow" style="position:absolute;left:{left}px;top:70px;color:{color};{extra}">{text}</div>'

    def ichip(ic, a, b, width=290):
        return (f'<span class="chip2" style="width:{width}px"><span style="flex:0 0 54px;display:grid">{art.icon(ic, 54)}</span>'
                f'<span>{a}<small>{b}</small></span></span>')

    # 1 Hook: kissable breath in 10 seconds. v8: no laurel here and the copy sits lower, because the page lays its
    # coded vet-guidance card over this slide's top-left corner (the card shows on slide 1 only). The photo moves down
    # 30px; a second copy under it fills the strip above with the photo's own plain backdrop, so there is no seam.
    pages.append(page(f"""
<img src="{P('n1b_hero_sun_fix.jpg')}" style="position:absolute;left:0;top:0;width:1080px;height:1080px;object-fit:cover">
<img src="{P('n1b_hero_sun_fix.jpg')}" style="position:absolute;left:0;top:30px;width:1080px;height:1080px;object-fit:cover">
<h1 style="position:absolute;left:56px;top:204px;width:980px;font-size:74px">Kissable breath in<br><span style="color:#fff;background:{INK};padding:0 18px;border-radius:14px;display:inline-block;margin-top:10px">10 seconds a day.</span></h1>
<div style="position:absolute;left:40px;top:490px;display:flex;flex-direction:column;gap:16px">
  {ichip('leaf', 'Green tea', 'polyphenols')}
  {ichip('flask', 'Lactobacillus', 'ferment')}
  {ichip('breath', 'Fresh mint', 'menthol')}
</div>
<div style="position:absolute;right:40px;top:512px;width:230px;height:230px;border-radius:50%;background:{RED};color:#fff;display:grid;place-items:center;text-align:center;transform:rotate(8deg);border:5px solid {INK};box-shadow:6px 6px 0 {INK}">
  <div style="font-weight:800;font-size:30px;line-height:1.1">NO BRUSH<br><span style="font-size:22px;font-weight:600;opacity:.9">no rinse<br>no fight</span></div>
</div>
<div style="position:absolute;left:0;right:0;bottom:0;height:86px;background:{INK};color:{CREAM};display:flex;align-items:center;justify-content:center;gap:26px;font-weight:700;font-size:30px;letter-spacing:.02em">
  <span>1–2 sprays a day</span><span style="color:{SUN}">●</span><span>100 ml ≈ 30 days</span><span style="color:{SUN}">●</span><span>Mint fresh</span>
</div>""", SUN))

    # 2 The problem: kiss distance
    pages.append(page(f"""
<div style="position:absolute;left:0;top:0;width:1080px;height:330px;background:{INK};color:#fff;padding:52px 56px 0">
  <div class="eyebrow" style="color:{SUN}">Sound familiar?</div>
  <h2 style="margin-top:18px;font-size:74px">Holding your breath when they <span style="color:{SUN}">lean in for a kiss?</span></h2>
</div>
<img src="{P('n2b_flinch.jpg')}" style="position:absolute;left:0;top:330px;width:1080px;height:750px;object-fit:cover;object-position:50% 24%">
<div style="position:absolute;left:40px;bottom:40px;background:{SUN};border:4px solid {INK};border-radius:24px;padding:22px 28px;max-width:720px;transform:rotate(-2deg);box-shadow:8px 8px 0 {INK}">
  <div style="font-weight:800;font-size:40px;line-height:1.08">It's not your dog's fault.</div>
  <div style="font-weight:600;font-size:30px;line-height:1.25;margin-top:6px;display:flex;align-items:center;gap:10px">It starts with the film on their teeth {ARROW}</div>
</div>""", INK))

    # 3 The root problem
    rows3 = [
        (art.bowl(), "After every meal", "Food and saliva coat the teeth."),
        (art.tooth_film(), "A sticky film forms", "Plaque starts soon after eating."),
        (art.bacteria_gas(), "Bacteria make the smell", "They give off smelly sulfur compounds."),
        (art.stinky_kiss(), "The brush gets skipped", "So the film, and the smell, stay."),
    ]
    g3 = "".join(f"""
  <div style="position:relative;background:#fff;border:4px solid {INK};border-radius:26px;box-shadow:6px 6px 0 {INK};padding:26px 22px;height:292px;display:flex;gap:20px;align-items:center">
    <div style="flex:0 0 178px;height:178px;border-radius:50%;border:4px solid {INK};background:{SUN};overflow:hidden">{sized(svg, 170)}</div>
    <div><div style="width:46px;height:46px;border-radius:50%;background:{INK if i < 3 else RED};color:{SUN if i < 3 else '#fff'};display:grid;place-items:center;font-weight:800;font-size:24px">{i + 1}</div>
    <div style="font-weight:800;font-size:32px;line-height:1.08;margin-top:10px">{t}</div><div style="font-size:24px;line-height:1.3;font-weight:500;margin-top:6px">{d}</div></div>
  </div>""" for i, (svg, t, d) in enumerate(rows3))
    pages.append(page(f"""
{mark}{eyebrow('The root problem', RED)}
<h2 style="position:absolute;left:56px;top:154px;width:980px;font-size:62px">Bad breath starts <span class="hl">in the film.</span></h2>
<div style="position:absolute;left:56px;top:276px;width:968px;display:grid;grid-template-columns:1fr 1fr;gap:26px">{g3}</div>
{ink_bar(f'The film comes back after every meal. So the fix<br>has to happen <span style="color:{SUN}">every day.</span>', 140)}
<div style="position:absolute;right:56px;bottom:16px;color:#fff;opacity:.7;font-size:18px">Sources: AAHA · VCA Animal Hospitals</div>""", CREAM))

    # 4 The solution: meet the spray
    calls = [
        (56, 360, "leaf", "Green-tea", "polyphenols"), (56, 500, "flask", "Lactobacillus", "ferment"),
        (56, 640, "breath", "Menthol", "+ mint"), (734, 360, "mist", "Fine mist", "teeth + gumline"),
        (734, 500, "clock", "No brush", "no rinse"), (734, 640, "calendar", "100 ml", "≈ 30 days"),
    ]
    chips4 = "".join(f'<div style="position:absolute;left:{x}px;top:{y}px">{ichip(ic, a, b)}</div>' for x, y, ic, a, b in calls)
    pages.append(page(f"""
{mark}
<div class="eyebrow" style="position:absolute;right:56px;top:70px;color:{INK}">The solution</div>
<h2 style="position:absolute;left:56px;top:150px;width:980px;font-size:70px;line-height:1.06">Meet the 10-second {boxed('daily spray.')}</h2>
<div style="position:absolute;left:400px;top:330px;width:280px;height:620px;border-radius:140px;background:{CREAM};border:4px solid {INK}"></div>
<img src="{url(cut['bottle'])}" style="position:absolute;left:432px;top:356px;height:560px">
{chips4}
{ink_bar(f'1–2 sprays a day <span style="color:{SUN}">●</span> lift, spray, praise <span style="color:{SUN}">●</span> mint fresh', 104)}""", SUN))

    # 5 Why it works: what each ingredient does
    ing5 = [
        ("tea", "Tea polyphenols", "Studied for their effect on the sulfur smell in breath."),
        ("ferment", "Lactobacillus ferment", "A ferment lysate. No live bacteria."),
        ("mint", "Menthol + mint", "The cool, fresh feel at kiss distance."),
        ("glycerin", "Glycerin + sorbitol", "Give the mist body so it coats the teeth."),
    ]
    c5 = "".join(f"""
  <div style="width:240px;text-align:center">
    <div style="width:226px;height:226px;margin:0 auto;border-radius:50%;border:5px solid {INK};background:{SUN};overflow:hidden;box-shadow:6px 6px 0 {INK}">{sized(art.INGREDIENT_ART[k](), 216)}</div>
    <div style="font-weight:800;font-size:30px;line-height:1.08;margin-top:24px">{t}</div>
    <div style="font-size:23px;line-height:1.32;margin-top:8px;font-weight:500">{d}</div>
  </div>""" for k, t, d in ing5)
    facts5 = "".join(f'<span style="display:inline-flex;align-items:center;gap:10px">{art.icon(ic, 44)}{t}</span>'
                     for ic, t in (("shield", "Xylitol-free"), ("drop", "No ethanol"), ("leaf", "Paraben-free"), ("mist", "No rinse")))
    pages.append(page(f"""
{mark}{eyebrow('Why it works')}
<h2 style="position:absolute;left:56px;top:150px;width:980px;font-size:70px;line-height:1.08">What's in <span class="hl">every spray.</span></h2>
<p style="position:absolute;left:56px;top:250px;width:968px;font-size:28px;line-height:1.32;font-weight:600">The film comes back daily, so the spray works daily: 1–2 mists leave a light, mint-fresh coat on teeth and gums.</p>
<div style="position:absolute;left:36px;top:380px;width:1008px;display:flex;justify-content:space-between">{c5}</div>
<div style="position:absolute;left:0;right:0;bottom:0;height:150px;background:{INK};color:#fff;padding:22px 56px 0">
  <div style="display:flex;gap:34px;font-weight:700;font-size:27px">{facts5}</div>
  <div style="font-size:18px;opacity:.72;margin-top:14px">Green tea and breath: Lodhia et al., 2008 (PubMed 18388413). Every ingredient is listed on the product page.</div>
</div>""", CREAM))

    # 6 Benefits
    b6 = "".join(f"""
  <div style="background:#fff;border:4px solid {INK};border-radius:24px;box-shadow:6px 6px 0 {INK};padding:20px 20px 18px">
    {art.icon(ic, 76)}
    <div style="font-weight:800;font-size:29px;line-height:1.08;margin-top:12px">{html.escape(t)}</div>
    <div style="font-size:21px;line-height:1.3;font-weight:500;margin-top:6px">{html.escape(d)}</div>
  </div>""" for ic, t, d in C.BENEFITS["items"])
    pages.append(page(f"""
{mark}{eyebrow('The benefits')}
<h2 style="position:absolute;left:56px;top:150px;width:980px;font-size:70px">What you'll <span class="hl">actually notice.</span></h2>
<div style="position:absolute;left:56px;top:276px;width:968px;display:grid;grid-template-columns:repeat(3,1fr);gap:22px">{b6}</div>""", SUN))

    # 7 How to use: three different close-ups
    st = [("v4_lift2.jpg", "1", "Lift the lip", "2 sec", "50% 50%"), ("v4_spray2_fix.jpg", "2", "1–2 sprays", "5 sec", "50% 45%"),
          ("v4_reward.jpg", "3", "Praise & reward", "3 sec", "50% 45%")]
    cols7 = "".join(f"""
  <div style="width:318px">
    <div style="position:relative;width:318px;height:430px;border-radius:26px;overflow:hidden;border:4px solid {CREAM}">
      <img src="{P(f)}" style="width:100%;height:100%;object-fit:cover;object-position:{pos}">
      <span style="position:absolute;left:14px;top:14px;width:62px;height:62px;border-radius:50%;background:{SUN};border:3px solid {INK};display:grid;place-items:center;font-weight:800;font-size:32px">{n}</span>
      <span style="position:absolute;right:14px;top:20px;background:{INK};color:#fff;border-radius:999px;padding:6px 14px;font-weight:700;font-size:22px">{s}</span>
    </div>
    <div style="font-weight:800;font-size:36px;margin-top:16px;color:#fff;text-align:center">{t}</div>
  </div>""" for f, n, t, s, pos in st)
    pages.append(page(f"""
{badge(SUN)}
<h2 style="position:absolute;left:56px;top:150px;color:#fff;font-size:84px">Lift. Spray. <span style="color:{SUN}">Praise.</span></h2>
<p style="position:absolute;left:56px;top:250px;color:{CREAM};font-size:32px;font-weight:600">About 10 seconds, once a day. Do it at dinner and it sticks.</p>
<div style="position:absolute;left:46px;top:318px;width:988px;display:flex;justify-content:space-between">{cols7}</div>
<div style="position:absolute;left:46px;right:46px;bottom:30px;background:{SUN};border-radius:22px;padding:16px 24px;display:flex;gap:18px;align-items:center">
  <span style="flex:0 0 56px;display:grid">{art.icon('heart', 56)}</span>
  <div style="font-size:25px;line-height:1.28;font-weight:600"><b style="font-weight:800">Fussy dog?</b> The free No-Fight Spray Method takes you from first sniff to the 10-second ritual in 14 days.</div>
</div>""", INK))

    # 8 Before and after
    ba = C.BEFORE_AFTER
    half = lambda f, x, tag, bg, fg, title, pos: f"""
<div style="position:absolute;left:{x}px;top:250px;width:520px;height:794px;border-radius:28px;overflow:hidden;border:5px solid {INK};box-shadow:6px 6px 0 {INK}">
  <img src="{P(f)}" style="width:100%;height:100%;object-fit:cover;object-position:{pos}">
  <span style="position:absolute;left:18px;top:18px;background:{bg};color:{fg};border:3px solid {INK};border-radius:999px;padding:8px 20px;font-weight:800;font-size:26px;letter-spacing:.12em">{tag}</span>
  <div style="position:absolute;left:18px;right:18px;bottom:18px;background:#fff;border:4px solid {INK};border-radius:20px;padding:14px 18px;font-weight:800;font-size:30px;line-height:1.1">{title}</div>
</div>"""  # noqa: E731
    pages.append(page(f"""
{mark}{eyebrow('Before and after', RED)}
<h2 style="position:absolute;left:56px;top:146px;width:980px;font-size:66px">From flinch <span class="hl">to lean-in.</span></h2>
{half('v5_before_pinch.jpg', 18, 'BEFORE', '#fff', INK, ba['before'][1], '50% 30%')}
{half('v4_after.jpg', 542, 'AFTER', SUN, INK, ba['after'][1], '50% 35%')}
<div style="position:absolute;left:458px;top:560px;width:164px;height:164px;border-radius:50%;background:{RED};color:#fff;border:5px solid {INK};display:grid;place-items:center;text-align:center;font-weight:800;font-size:26px;line-height:1.05;transform:rotate(-6deg);box-shadow:5px 5px 0 {INK}">10 sec<br><span style="font-size:20px;font-weight:600">a day</span></div>""", CREAM))

    # 9 Us vs them (same rows as the page's compare table; our column first)
    cmp = C.COMPARE
    order = [len(cmp["cols"]) - 1] + list(range(len(cmp["cols"]) - 1))
    cols9 = ["Housueioae spray" if i == order[0] else cmp["cols"][i] for i in order]

    def cell(v):
        v = v.lower() if v in ("yes", "no") else v
        if v == "yes":
            return TICK
        if v == "no":
            return CROSS
        return f'<span style="font-weight:700;font-size:23px;color:#6b6457">{html.escape(v)}</span>'
    head9 = "".join(f'<div style="flex:0 0 168px;text-align:center;font-weight:800;font-size:24px;line-height:1.12;padding:0 6px 16px">{html.escape(c)}</div>' for c in cols9)
    body9 = "".join(f"""
  <div style="display:flex;align-items:center;border-top:2px solid #e8e0cf;height:86px">
    <div style="flex:0 0 296px;font-weight:700;font-size:28px;line-height:1.12;padding-right:12px">{html.escape(r[0])}</div>
    {''.join(f'<div style="flex:0 0 168px;display:grid;place-items:center">{cell(r[1 + i])}</div>' for i in order)}
  </div>""" for r in cmp["rows"])
    pages.append(page(f"""
{mark}{eyebrow('Us vs. the usual fixes', RED)}
<h2 style="position:absolute;left:56px;top:142px;width:980px;font-size:64px">The routine your dog<br>will <span class="hl">actually allow.</span></h2>
<div style="position:absolute;left:352px;top:300px;width:168px;height:{94 + 86 * len(cmp['rows'])}px;background:{SUN};border:4px solid {INK};border-radius:26px"></div>
<div style="position:absolute;left:56px;top:318px;width:968px">
  <div style="display:flex;align-items:flex-end"><div style="flex:0 0 296px"></div>{head9}</div>
  {body9}
</div>
{ink_bar(f'Already brushing? Keep it up, and spray on the nights you can\'t.<br><span style="color:{SUN}">Can\'t brush at all?</span> This is the daily care they\'ll allow.', 104, 27)}""", CREAM))

    # 10 What the experts say
    ex = [(o if o != "AAHA 2019 guidelines" else "AAHA 2019", t) for _, t, o, _u in C.EXPERTS["points"]]
    short = {
        "AAHA": "Plaque starts forming soon after eating. Daily toothbrushing is the best way to help prevent plaque and tartar buildup.",
        "AVMA": "By age 3, most pets will very likely show some early evidence of periodontal disease.",
        "VCA": "Bad breath comes from bacteria in the mouth that create smelly sulfur compounds.",
        "AAHA 2019": "Daily home care goes hand in hand with regular veterinary oral exams and professional cleanings.",
    }
    f10 = "".join(f"""
  <div style="display:flex;gap:20px;align-items:flex-start;background:#fff;border:4px solid {INK};border-radius:22px;padding:16px 22px;box-shadow:5px 5px 0 {INK}">
    <div style="flex:0 0 128px;background:{INK};color:{SUN};font-weight:800;font-size:22px;border-radius:12px;padding:8px 0;text-align:center;letter-spacing:.04em">{o}</div>
    <div style="font-size:25px;line-height:1.28;font-weight:600">{short[o]}</div>
  </div>""" for o, _t in ex)
    pages.append(page(f"""
{mark}{eyebrow('What the experts say', RED)}
<h2 style="position:absolute;left:56px;top:150px;width:700px;font-size:68px;line-height:1.05">Daily care is<br><span class="hl">what counts.</span></h2>
<div style="position:absolute;right:46px;top:104px;width:196px;height:196px;border-radius:50%;border:5px solid {INK};background:{SUN};overflow:hidden;box-shadow:6px 6px 0 {INK}">{sized(art.stethoscope(), 186)}</div>
<div style="position:absolute;left:56px;top:318px;width:968px;display:flex;flex-direction:column;gap:16px">{f10}</div>
{ink_bar(f'Where the spray fits: <span style="color:{SUN}">the daily part,</span> on the days a<br>brush never happens. Keep your vet checkups.', 112, 28)}""", CREAM))

    # 11 Reviews: verbatim, every card names its platform and product
    picks = [
        (C.REVIEWS[0], "…my dog actually lets me spray it directly into his mouth without a fuss… I can finally enjoy close-up snuggles again without holding my breath!"),
        (C.REVIEWS[3], "Took my dog about 3 days to get used to this spray. Now she let's me spray her teeth no problem. She likes the taste and it helps her bad breath."),
        (C.REVIEWS[8], "Great support between dentals. I use it right before their dinner so they associate it with happiness…"),
    ]
    for r, q in picks:  # every excerpt must be verbatim from the stored review
        for part in q.strip("…").split("…"):
            assert part.strip() in r["quote"], (part, r["quote"])
    cards11 = "".join(f"""
  <div style="background:#fff;border:4px solid {INK};border-radius:24px;padding:18px 26px;box-shadow:7px 7px 0 {INK}">
    <div style="display:flex;justify-content:space-between;align-items:center">{stars(r['stars'])}<span style="font-size:21px;font-weight:700;opacity:.7">{r['platform']} · {r['date'][-4:]}</span></div>
    <div style="font-size:26px;line-height:1.27;font-weight:600;margin-top:8px">“{html.escape(q)}”</div>
    <div style="font-size:20px;margin-top:6px;font-weight:700;opacity:.7">{r['platform']} review of {html.escape(r['product'])}</div>
  </div>""" for r, q in picks)
    pages.append(page(f"""
{badge(style='left:auto;right:44px')}{eyebrow('Real reviews of daily dental sprays', left=56, extra='letter-spacing:.09em')}
<h2 style="position:absolute;left:56px;top:142px;width:980px;font-size:62px;line-height:1.08">Why dog parents switch<br>to <span class="hl">a daily spray.</span></h2>
<div style="position:absolute;left:56px;top:300px;width:956px;display:flex;flex-direction:column;gap:20px">{cards11}</div>""", SUN))

    # 12 The offer: Subscribe & save + free gifts
    gifts = {1: ["housueioae-no-fight-spray-method.png"],
             3: ["housueioae-no-fight-spray-method.png", "housueioae-30-day-kiss-test-tracker.png", "housueioae-vet-visit-ready-card.png"],
             5: ["housueioae-no-fight-spray-method.png", "housueioae-30-day-kiss-test-tracker.png", "housueioae-vet-visit-ready-card.png", "mystery"]}

    def thumbs(n):
        out = []
        for i, g in enumerate(gifts[n]):
            if g == "mystery":
                out.append(f'<span style="display:inline-block;margin-left:-14px;transform:rotate(6deg)">{art.gift_box(84)}</span>')
            else:
                out.append(f'<img src="{cv(g)}" style="height:92px;border-radius:5px;border:2px solid {INK};margin-left:{0 if i == 0 else -22}px;transform:rotate({(-6, 3, 8)[i % 3]}deg);box-shadow:0 6px 12px rgba(0,0,0,.2)">')
        return "".join(out)

    # the same tier names and badges as the hero picker: Buy 1 / Buy 2 + Get 1 Free / Buy 3 + Get 2 Free
    labels = C.OFFER_PICKER["labels"].split(", ")
    tags = [("" if b == "[empty]" else b) for b in C.OFFER_PICKER["badges"].split(", ")]
    rows12 = ""
    for k, n in enumerate((1, 3, 5)):
        v = C.VARIANTS[n]
        sub = round(v["price"] * (1 - C.SUB_DISCOUNT), 2)
        per = sub / (30 * n)
        hot = n == 3
        main, _, extra = labels[k].partition(" + ")
        tag12 = (f'<span style="position:absolute;right:20px;top:-16px;background:{RED};color:#fff;border:3px solid {INK};border-radius:999px;'
                 f'padding:4px 14px;font-weight:800;font-size:18px;letter-spacing:.08em">{html.escape(tags[k])}</span>') if tags[k] else ""
        more = (f'<div style="font-weight:800;font-size:27px;line-height:1.05;margin-top:4px;color:{SUN if hot else RED}">+ {html.escape(extra)}</div>'
                if extra else "")
        rows12 += f"""
  <div style="position:relative;display:flex;align-items:center;gap:18px;background:{INK if hot else '#fff'};color:{'#fff' if hot else INK};border:4px solid {INK};border-radius:24px;padding:14px 22px;height:142px;box-shadow:6px 6px 0 {INK}">{tag12}
    <div style="flex:0 0 286px"><div style="font-weight:800;font-size:36px;line-height:1">{html.escape(main)}</div>{more}
      <div style="font-weight:600;font-size:19px;margin-top:6px;opacity:.8;white-space:nowrap">{n} bottle{'s' if n > 1 else ''} · ${per:.2f}/day</div></div>
    <div style="flex:0 0 214px"><div style="font-weight:800;font-size:36px;line-height:1">${sub:.2f}</div>
      <div style="font-size:18px;font-weight:600;opacity:.7;margin-top:6px;white-space:nowrap"><s>${v['compare']:.2f}</s> · every 30 days</div></div>
    <div style="flex:1;display:flex;align-items:center;justify-content:flex-end;gap:12px">
      <div style="display:flex;align-items:center">{thumbs(n)}</div>
      <div style="font-weight:800;font-size:21px;line-height:1.1;width:88px">{len(gifts[n])} free gift{'s' if len(gifts[n]) > 1 else ''}</div>
    </div>
  </div>"""
    pages.append(page(f"""
{mark}{eyebrow('The offer')}
<h2 style="position:absolute;left:56px;top:142px;width:980px;font-size:64px;line-height:1.1">Pick your routine. {boxed('Gifts included.')}</h2>
<div style="position:absolute;left:56px;top:316px;width:968px;display:flex;flex-direction:column;gap:22px">{rows12}</div>
<img src="{url(cut['bottle'])}" style="position:absolute;right:64px;top:84px;height:200px;transform:rotate(8deg)">
{ink_bar(f'<span style="color:{SUN}">Subscribe &amp; save 20%.</span> Skip or cancel anytime.<br><span style="font-weight:600;font-size:25px;opacity:.85">Or buy once from ${C.VARIANTS[1]["price"]:.2f}. Gifts are digital and arrive by email.</span>', 136)}""", SUN))

    assert len(pages) == len(SLIDES), (len(pages), len(SLIDES))
    return pages


def build(photos, pack, out):
    os.makedirs(out, exist_ok=True)
    src = os.path.join(out, "src")
    os.makedirs(src, exist_ok=True)
    missing = [n for n in REQUIRED_PHOTOS if not any(os.path.exists(os.path.join(d, n)) for d in photos.split(os.pathsep))]
    if missing:
        sys.exit(f"missing photos: {missing}")
    pages = compose(photos, cutouts(pack, src))
    files = []
    for i, ((name, alt), doc) in enumerate(zip(SLIDES, pages), 1):
        p = os.path.join(src, f"slide-{i:02d}.html")
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(doc)
        files.append({"html": p, "out": os.path.join(out, name), "alt": alt})
    with open(os.path.join(src, "manifest.json"), "w") as fh:
        json.dump(files, fh, indent=1)
    js = os.path.join(src, "render.js")
    with open(js, "w") as fh:
        fh.write("""const { chromium } = require('playwright');
const files = require(process.argv[2]);
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1080 }, deviceScaleFactor: 1.5 });
  for (const f of files) {
    await p.goto('file://' + f.html, { waitUntil: 'load' });
    await p.evaluate(() => document.fonts.ready);
    const over = await p.evaluate(() => [...document.querySelectorAll('.s *')].filter(e => { const r = e.getBoundingClientRect(); return r.width && (r.right > 1081 || r.bottom > 1081 || r.left < -1); }).map(e => e.tagName + ':' + (e.textContent || '').trim().slice(0, 30)).slice(0, 5));
    if (over.length) console.log('OVERFLOW', f.out, JSON.stringify(over));
    await p.screenshot({ path: f.out, type: 'jpeg', quality: 88 });
    console.log('ok', f.out);
  }
  await b.close();
})();
""")
    subprocess.run(["node", js, os.path.join(src, "manifest.json")], check=True)
    return files


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    build(*sys.argv[1:4])
