"""Compose the 10 hero-carousel slides for the Housueioae sales page.

The carousel is built to sell on its own: a shopper who only swipes the images learns the
problem, the cause, what's in the bottle, how to use it, how it compares, what other dog
parents say about daily sprays, what vets agree on, what to expect, and the offer.

Each slide is a 1080x1080 HTML canvas (Poppins, brand colours) rendered by Chromium at 1.5x
to a 1620x1620 JPG. Photos are the new Kie.ai scenes listed in art/kie-prompts.json (slides
v2); the product in slides 4, 6 and 10 is the real pack cutout, never an AI redraw.

usage: python3 build/slides.py PHOTO_DIR PACK_RGBA OUT_DIR
  PHOTO_DIR  folder with the Kie photos (n1b_hero_sun_fix.jpg, n2b_flinch.jpg, n3_tea.jpg,
             n4_ferment.jpg, n5_mint.jpg, n6_lift.jpg, n7_spray_fix.jpg, n8_reward.jpg, n9_porch.jpg)
  PACK_RGBA  the official transparent pack photo (1312x1312, bottle left, carton right)
  OUT_DIR    where hsx-slide-01..10 *.jpg and the HTML sources go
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
import content as C  # noqa: E402

INK, SUN, RED, CREAM = "#1A1A1A", "#F5B400", "#E31C23", "#FFF8E8"

SLIDES = [(C.IMG[f"slide{i}"], C.ALT[f"slide{i}"]) for i in range(1, 11)]

CSS = f"""
@font-face{{font-family:P;src:local('Poppins')}}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1080px;height:1080px}}
body{{font-family:Poppins,sans-serif;color:{INK};-webkit-font-smoothing:antialiased;overflow:hidden}}
.s{{position:relative;width:1080px;height:1080px;overflow:hidden}}
.logo{{position:absolute;left:56px;top:50px;height:74px}}
.logo svg{{height:74px;width:auto;display:block}}
.mark{{position:absolute;left:56px;top:48px;width:84px;height:84px}}
.mark svg{{width:84px;height:84px;display:block}}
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
ARROW = '<svg width="34" height="34" viewBox="0 0 24 24" fill="none"><path d="M5 12h13M13 6l6 6-6 6" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>'


def svg_file(name):
    with open(os.path.join(ROOT, "logo", name), encoding="utf-8") as fh:
        s = fh.read()
    return s[s.index("<svg"):]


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


def compose(photos, cut):
    """The 10 slide documents (HTML strings) in carousel order. `cut` maps bottle/carton to PNG paths."""
    P = lambda n: url(os.path.join(photos, n))  # noqa: E731
    logo = svg_file("housueioae-logo.svg")
    logo_rev = svg_file("housueioae-logo-reverse.svg")
    mark = svg_file("housueioae-mark.svg")
    covers = os.path.join(ROOT, "bonuses", "covers")
    rv = {r["source"] + r["date"]: r for r in C.REVIEWS}
    pages = []

    # 1 Hero: kissable breath in 10 seconds
    pages.append(page(f"""
<img src="{P('n1b_hero_sun_fix.jpg')}" style="position:absolute;inset:0;width:1080px;height:1080px;object-fit:cover">
<div class="logo">{logo}</div>
<h1 style="position:absolute;left:56px;top:158px;width:980px;font-size:86px">Kissable breath in<br><span style="color:#fff;-webkit-text-stroke:0;background:{INK};padding:0 18px;border-radius:14px;display:inline-block;margin-top:10px">10 seconds a day.</span></h1>
<div style="position:absolute;left:40px;top:430px;display:flex;flex-direction:column;gap:16px">
  <span class="chip2"><i>🍃</i><span>Green tea<small>polyphenols</small></span></span>
  <span class="chip2"><i>🧪</i><span>Lactobacillus<small>ferment</small></span></span>
  <span class="chip2"><i>❄️</i><span>Fresh mint<small>menthol</small></span></span>
</div>
<div style="position:absolute;right:40px;top:452px;width:230px;height:230px;border-radius:50%;background:{RED};color:#fff;display:grid;place-items:center;text-align:center;transform:rotate(8deg);box-shadow:0 10px 30px rgba(0,0,0,.18)">
  <div style="font-weight:800;font-size:30px;line-height:1.1">NO BRUSH<br><span style="font-size:22px;font-weight:600;opacity:.9">no rinse<br>no fight</span></div>
</div>
<div style="position:absolute;left:0;right:0;bottom:0;height:86px;background:{INK};color:{CREAM};display:flex;align-items:center;justify-content:center;gap:26px;font-weight:700;font-size:30px;letter-spacing:.02em">
  <span>1–2 sprays a day</span><span style="color:{SUN}">●</span><span>100 ml ≈ 30 days</span><span style="color:{SUN}">●</span><span>Mint fresh</span>
</div>""", SUN))

    # 2 Problem: kiss distance
    pages.append(page(f"""
<div style="position:absolute;left:0;top:0;width:1080px;height:330px;background:{INK};color:#fff;padding:52px 56px 0">
  <div class="eyebrow" style="color:{SUN}">Sound familiar?</div>
  <h2 style="margin-top:18px;font-size:74px">Holding your breath when they <span style="color:{SUN}">lean in for a kiss?</span></h2>
</div>
<img src="{P('n2b_flinch.jpg')}" style="position:absolute;left:0;top:330px;width:1080px;height:750px;object-fit:cover;object-position:50% 24%">
<span class="tag" style="right:22px;bottom:22px">Illustrative photo</span>
<div style="position:absolute;left:40px;bottom:40px;background:{SUN};border:4px solid {INK};border-radius:24px;padding:22px 28px;max-width:560px;transform:rotate(-2deg);box-shadow:8px 8px 0 {INK}">
  <div style="font-weight:800;font-size:40px;line-height:1.08">It's not your dog's fault.</div>
  <div style="font-weight:600;font-size:30px;line-height:1.25;margin-top:6px;display:flex;align-items:center;gap:10px">It's the film on their teeth {ARROW}</div>
</div>""", INK))

    # 3 The Daily Film Gap
    steps3 = [
        ("1", "After every meal", "A soft, sticky film starts to form on the teeth soon after eating."),
        ("2", "It holds the smell", "Mouth bacteria live in that film. It's a big part of the breath you notice."),
        ("3", "The brush fight", "Brushing wipes it away. But if your dog fights the brush, it stays."),
        ("4", "It can harden", "Left alone, film can turn into tartar. Only your vet can remove that."),
    ]
    rows = "".join(f"""
  <div style="display:flex;gap:24px;align-items:flex-start">
    <div style="flex:0 0 66px;height:66px;border-radius:50%;background:{SUN if n != '4' else RED};color:{INK if n != '4' else '#fff'};display:grid;place-items:center;font-weight:800;font-size:34px;border:3px solid {INK}">{n}</div>
    <div><div style="font-weight:800;font-size:38px;line-height:1.1">{t}</div><div style="font-size:29px;line-height:1.3;margin-top:4px;font-weight:500">{d}</div></div>
  </div>""" for n, t, d in steps3)
    tooth = f"""<svg viewBox="0 0 330 560" width="330" height="560" style="position:absolute;right:36px;top:290px" font-family="Poppins">
  <path d="M8 300c40-16 80-22 120-22s80 6 120 22v260H8z" fill="#F4A9A3"/>
  <path d="M24 128c0-58 40-92 104-80 64-12 104 22 104 80 0 52-8 98-16 150H40c-8-52-16-98-16-150z" fill="#fff" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/>
  <path d="M30 214c26 14 60 20 98 20s72-6 98-20l-10 64H40z" fill="#F1DC8E"/>
  <path d="M40 278h176c-2 8-4 14-6 18-20 8-50 12-82 12s-62-4-82-12c-2-4-4-10-6-18z" fill="#C99A2E" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>
  <path d="M8 300c40-16 80-22 120-22s80 6 120 22" fill="none" stroke="#D9746C" stroke-width="7" stroke-linecap="round"/>
  <path d="M60 150c4-30 24-50 50-54" stroke="#fff" stroke-width="0" fill="none"/>
  <path d="M58 104c10-20 30-30 52-30" stroke="#E9E4DA" stroke-width="10" stroke-linecap="round" fill="none"/>
  <g font-weight="800" font-size="24" fill="{INK}">
    <circle cx="200" cy="244" r="8" fill="{INK}"/><path d="M200 244L270 186" stroke="{INK}" stroke-width="3.5"/>
    <text x="246" y="150">soft</text><text x="246" y="178">film</text>
    <circle cx="186" cy="294" r="8" fill="{RED}" stroke="#fff" stroke-width="3"/><path d="M186 294L270 362" stroke="{INK}" stroke-width="3.5"/>
    <text x="246" y="392">tartar</text><text x="246" y="418" font-weight="600" font-size="19">vet job</text>
    <text x="24" y="530" font-weight="700" font-size="22">gums</text>
  </g>
</svg>"""
    pages.append(page(f"""
<div class="mark">{mark}</div>
<div class="eyebrow" style="position:absolute;left:160px;top:76px;color:{RED}">Why it keeps coming back</div>
<h2 style="position:absolute;left:56px;top:158px;width:980px">Meet the <span class="hl">Daily Film Gap.</span></h2>
<div style="position:absolute;left:56px;top:300px;width:640px;display:flex;flex-direction:column;gap:30px">{rows}</div>
{tooth}
<div style="position:absolute;left:0;right:0;bottom:0;height:112px;background:{INK};color:#fff;display:flex;align-items:center;justify-content:space-between;padding:0 56px">
  <div style="font-weight:700;font-size:32px;line-height:1.2">The fix: a daily routine your<br>dog will <span style="color:{SUN}">actually allow.</span></div>
  <div style="font-size:20px;opacity:.75;text-align:right;line-height:1.3">Source: American Animal<br>Hospital Association (AAHA)</div>
</div>""", CREAM))

    # 4 What's inside
    ings = [
        ("n3_tea.jpg", "Green-tea leaf extract", "Camellia Sinensis Leaf Extract, a source of tea polyphenols"),
        ("n4_ferment.jpg", "Lactobacillus ferment", "Lactobacillus Ferment Lysate, from a probiotic family of bacteria"),
        ("n5_mint.jpg", "Menthol + mint", "The cool, fresh feel you notice at kiss distance"),
    ]
    cards = "".join(f"""
  <div style="width:308px;text-align:center">
    <div style="width:250px;height:250px;margin:0 auto;border-radius:50%;overflow:hidden;border:6px solid {INK};background:#fff;box-shadow:0 10px 0 rgba(26,26,26,.12)"><img src="{P(f)}" style="width:100%;height:100%;object-fit:cover;transform:scale(1.55)"></div>
    <div style="font-weight:800;font-size:34px;line-height:1.08;margin-top:20px">{t}</div>
    <div style="font-size:24px;line-height:1.3;margin-top:8px;font-weight:500">{d}</div>
  </div>""" for f, t, d in ings)
    pages.append(page(f"""
<div class="mark">{mark}</div>
<div class="eyebrow" style="position:absolute;left:160px;top:76px">How the daily spray works</div>
<h2 style="position:absolute;left:56px;top:158px;width:980px;font-size:74px">What's in <span style="background:#fff;border:4px solid {INK};border-radius:16px;padding:0 14px">every spray</span></h2>
<p style="position:absolute;left:56px;top:262px;width:960px;font-size:32px;line-height:1.3;font-weight:600">1–2 sprays leave a light, mint-fresh coat on teeth and gums. No brush, no rinse.</p>
<div style="position:absolute;left:38px;top:356px;width:1004px;display:flex;justify-content:space-between">{cards}</div>
<div style="position:absolute;left:0;right:0;bottom:0;height:150px;background:{INK};color:{CREAM};padding:22px 300px 0 56px">
  <div style="font-weight:700;font-size:22px;letter-spacing:.12em;color:{SUN}">FULL INGREDIENTS</div>
  <div style="font-size:19.5px;line-height:1.35;margin-top:6px;opacity:.92">{html.escape(C.INGREDIENTS)}</div>
</div>
<img src="{url(cut['bottle'])}" style="position:absolute;right:66px;bottom:24px;height:300px">""", SUN))

    # 5 Lift, spray, praise
    st = [("n6_lift.jpg", "1", "Lift the lip", "2 sec"), ("n7_spray_fix.jpg", "2", "1–2 sprays", "5 sec"), ("n8_reward.jpg", "3", "Praise & reward", "3 sec")]
    cols = "".join(f"""
  <div style="width:318px">
    <div style="position:relative;width:318px;height:420px;border-radius:26px;overflow:hidden;border:4px solid {CREAM}">
      <img src="{P(f)}" style="width:100%;height:100%;object-fit:cover;object-position:50% 40%">
      <span style="position:absolute;left:14px;top:14px;width:62px;height:62px;border-radius:50%;background:{SUN};border:3px solid {INK};display:grid;place-items:center;font-weight:800;font-size:32px">{n}</span>
      <span style="position:absolute;right:14px;top:20px;background:{INK};color:#fff;border-radius:999px;padding:6px 14px;font-weight:700;font-size:22px">{s}</span>
    </div>
    <div style="font-weight:800;font-size:36px;margin-top:18px;color:#fff;text-align:center">{t}</div>
  </div>""" for f, n, t, s in st)
    pages.append(page(f"""
<div class="logo" style="height:62px">{logo_rev}</div>
<h2 style="position:absolute;left:56px;top:150px;color:#fff;font-size:84px">Lift. Spray. <span style="color:{SUN}">Praise.</span></h2>
<p style="position:absolute;left:56px;top:250px;color:{CREAM};font-size:32px;font-weight:600">About 10 seconds, once a day. Do it at dinner and it sticks.</p>
<div style="position:absolute;left:46px;top:322px;width:988px;display:flex;justify-content:space-between">{cols}</div>
<div style="position:absolute;left:46px;right:46px;bottom:36px;background:{SUN};border-radius:22px;padding:20px 28px;display:flex;gap:20px;align-items:center">
  <div style="font-size:44px">🐾</div>
  <div style="font-size:27px;line-height:1.28;font-weight:600"><b style="font-weight:800">Fussy dog?</b> The No-Fight Spray Method (free with every order) takes you from first sniff to the 10-second ritual in 14 days.</div>
</div>""", INK))

    # 6 Us vs them
    cols6 = ["Housueioae spray", "Toothbrush", "Dental chews", "Water additives"]
    rows6 = [
        ("No wrestling match", [1, 0, 1, 1]),
        ("Reaches teeth & gumline", [1, 1, "Partly", "Partly"]),
        ("Done in about 10 seconds", [1, 0, 1, 1]),
        ("No extra calories", [1, 1, 0, 1]),
        ("Works for picky drinkers", [1, 1, 1, 0]),
    ]

    def cell(v):
        if v == 1:
            return TICK
        if v == 0:
            return CROSS
        return f'<span style="font-weight:700;font-size:24px;color:#6b6457">{v}</span>'
    head = "".join(f'<div style="flex:0 0 168px;text-align:center;font-weight:800;font-size:25px;line-height:1.12;padding:0 6px 18px">{c}</div>' for c in cols6)
    body6 = "".join(f"""
  <div style="display:flex;align-items:center;border-top:2px solid #e8e0cf;height:96px">
    <div style="flex:0 0 296px;font-weight:700;font-size:30px;line-height:1.12;padding-right:12px">{r}</div>
    {''.join(f'<div style="flex:0 0 168px;display:grid;place-items:center">{cell(v)}</div>' for v in vals)}
  </div>""" for r, vals in rows6)
    pages.append(page(f"""
<div class="mark">{mark}</div>
<div class="eyebrow" style="position:absolute;left:160px;top:76px;color:{RED}">Us vs. the usual fixes</div>
<h2 style="position:absolute;left:56px;top:150px;width:980px;font-size:66px">The routine your dog<br>will <span class="hl">actually allow.</span></h2>
<div style="position:absolute;left:352px;top:322px;width:168px;height:628px;background:{SUN};border:4px solid {INK};border-radius:26px"></div>
<div style="position:absolute;left:56px;top:350px;width:968px">
  <div style="display:flex;align-items:flex-end"><div style="flex:0 0 296px"></div>{head}</div>
  {body6}
</div>
<div style="position:absolute;left:0;right:0;bottom:0;height:118px;background:{INK};color:#fff;display:flex;align-items:center;padding:0 56px;gap:22px">
  <div style="font-weight:800;font-size:31px;line-height:1.2">Removes hard tartar? <span style="color:{SUN}">None of them.</span> That's a job for your vet. Brushing still wins when your dog allows it.</div>
</div>""", CREAM))

    # 7 Reviews (category, labelled, verbatim)
    picks = [
        (C.REVIEWS[0], "…my dog actually lets me spray it directly into his mouth without a fuss… I can finally enjoy close-up snuggles again without holding my breath!"),
        (C.REVIEWS[5], "Great support between dentals. I use it right before their dinner so they associate it with happiness…"),
        (C.REVIEWS[6], "My geriatric dog hates having his teeth brushed now… I use this spray nightly and he allows me to do this. It is not as good as brushing, but I do think it helps some."),
    ]
    for r, q in picks:  # every excerpt must be verbatim from the stored review
        for part in q.strip("…").split("…"):
            assert part.strip() in r["quote"], (part, r["quote"])
    cards7 = "".join(f"""
  <div style="background:#fff;border:4px solid {INK};border-radius:24px;padding:18px 26px;box-shadow:7px 7px 0 {INK}">
    <div style="display:flex;justify-content:space-between;align-items:center">{stars(r['stars'])}<span style="font-size:22px;font-weight:700;opacity:.7">{r['platform']} · {r['date'][-4:]}</span></div>
    <div style="font-size:26px;line-height:1.27;font-weight:600;margin-top:8px">“{html.escape(q)}”</div>
    <div style="font-size:20px;margin-top:6px;font-weight:600;opacity:.7">Review of {html.escape(r['product'])}, not Housueioae</div>
  </div>""" for r, q in picks)
    pages.append(page(f"""
<div class="mark">{mark}</div>
<div class="eyebrow" style="position:absolute;left:160px;top:76px">Dog parents on daily dental sprays</div>
<h2 style="position:absolute;left:56px;top:142px;width:980px;font-size:62px;line-height:1.08">Why dog parents switch<br>to <span class="hl">a daily spray.</span></h2>
<div style="position:absolute;left:56px;top:292px;width:956px;display:flex;flex-direction:column;gap:18px">{cards7}</div>
<div style="position:absolute;left:56px;right:56px;bottom:18px;font-size:20px;font-weight:600;line-height:1.3">Word-for-word Amazon and Chewy reviews of other brands' daily dental sprays, shortened where marked (…). They are not reviews of Housueioae.</div>""", SUN))

    # 8 What vets agree on
    facts = [
        ("AAHA", "Daily toothbrushing is the best way to help prevent plaque and tartar buildup. Plaque starts forming soon after eating."),
        ("AVMA", "By age 3, most pets will very likely show some early evidence of periodontal disease."),
        ("AAHA 2019 Guidelines", "Daily home care goes hand in hand with regular veterinary oral exams and professional cleanings."),
    ]
    f8 = "".join(f"""
  <div style="display:flex;gap:24px;align-items:flex-start;background:#fff;border-radius:24px;padding:20px 26px;border:3px solid #eadfc8">
    <div style="flex:0 0 auto;background:{INK};color:{SUN};font-weight:800;font-size:22px;border-radius:12px;padding:8px 14px;letter-spacing:.04em">{o}</div>
    <div style="font-size:27px;line-height:1.28;font-weight:600">{t}</div>
  </div>""" for o, t in facts)
    pages.append(page(f"""
<div class="mark">{mark}</div>
<div class="eyebrow" style="position:absolute;left:160px;top:76px;color:{RED}">Vet-informed daily care</div>
<h2 style="position:absolute;left:56px;top:140px;width:980px;font-size:66px;line-height:1.05">What vets agree on:<br><span class="hl">every day counts.</span></h2>
<div style="position:absolute;left:56px;top:322px;width:968px;display:flex;flex-direction:column;gap:14px">{f8}</div>
<div style="position:absolute;left:56px;right:56px;top:840px;background:{SUN};border:4px solid {INK};border-radius:24px;padding:20px 28px">
  <div style="font-weight:800;font-size:31px;line-height:1.2">Where the spray fits: the daily part.</div>
  <div style="font-size:25px;font-weight:600;line-height:1.3;margin-top:4px">On the days a brush never happens. Keep your vet checkups for everything else.</div>
</div>
<div style="position:absolute;left:56px;right:56px;bottom:20px;font-size:19px;font-weight:600;opacity:.75">AAHA: American Animal Hospital Association. AVMA: American Veterinary Medical Association. General pet dental education, not an endorsement of Housueioae.</div>""", CREAM))

    # 9 What to expect
    tl = [
        ("Right after the spray", "A mint-fresh mouth, right at kiss distance."),
        ("Days 1–14", "The No-Fight Method turns it into a calm 10-second habit."),
        ("Every day after", "Daily care on the days a brush never happens."),
        ("At checkups", "Your vet handles what no spray can, like hard tartar."),
    ]
    t9 = "".join(f"""
    <div style="display:flex;gap:20px;align-items:flex-start">
      <div style="flex:0 0 26px;height:26px;margin-top:8px;border-radius:50%;background:{SUN if i < 3 else RED};border:4px solid {INK}"></div>
      <div><div style="font-weight:800;font-size:31px;line-height:1.15">{a}</div><div style="font-size:26px;font-weight:500;line-height:1.3">{b}</div></div>
    </div>""" for i, (a, b) in enumerate(tl))
    pages.append(page(f"""
<img src="{P('n9_porch.jpg')}" style="position:absolute;left:0;top:0;width:1080px;height:590px;object-fit:cover;object-position:50% 30%">
<span class="tag" style="right:22px;top:540px">Illustrative photo</span>
<div style="position:absolute;left:40px;top:40px;background:{CREAM};border-radius:20px;padding:12px 22px 14px"><div class="eyebrow" style="font-size:22px;color:{RED}">What to expect</div><div style="font-weight:800;font-size:44px;line-height:1">Honestly.</div></div>
<div style="position:absolute;left:56px;top:630px;width:968px;display:grid;grid-template-columns:1fr 1fr;gap:30px 44px">{t9}</div>
<div style="position:absolute;left:56px;right:56px;bottom:40px;background:{INK};color:#fff;border-radius:22px;padding:20px 28px;font-size:26px;font-weight:600;line-height:1.3">Every dog is different. The spray helps freshen breath as a daily habit. It doesn't remove hard tartar or replace brushing or your vet.</div>""", CREAM))

    # 10 The kit
    cv = lambda n: url(os.path.join(covers, n))  # noqa: E731
    tiers = [
        ("1 bottle", "", "+ The No-Fight Spray Method"),
        ("3 bottles", "Buy 2, get 1 free", "+ Method, 30-Day Kiss Test Tracker, Vet-Visit Ready Card"),
        ("5 bottles", "Buy 3, get 2 free", "+ all 3 guides and a mystery bonus"),
    ]
    tr = "".join(f"""
  <div style="display:flex;align-items:center;gap:20px;background:{'#fff' if i != 1 else INK};color:{INK if i != 1 else '#fff'};border:4px solid {INK};border-radius:22px;padding:16px 22px">
    <div style="flex:0 0 170px"><div style="font-weight:800;font-size:34px;line-height:1">{a}</div>{f'<div style="font-weight:700;font-size:20px;color:{RED if i != 1 else SUN};margin-top:4px">{b}</div>' if b else ''}</div>
    <div style="font-size:25px;font-weight:600;line-height:1.25">{c}</div>
  </div>""" for i, (a, b, c) in enumerate(tiers))
    pages.append(page(f"""
<div class="mark">{mark}</div>
<div class="eyebrow" style="position:absolute;left:160px;top:76px">The offer</div>
<h2 style="position:absolute;left:56px;top:136px;width:980px;font-size:66px;line-height:1.12">The No-Fight<br><span style="display:inline-block;margin-top:8px;background:#fff;border:4px solid {INK};border-radius:16px;padding:0 16px 4px">Fresh Breath Kit</span></h2>
<div style="position:absolute;left:40px;top:300px;width:1000px;height:300px">
  <img src="{cv('housueioae-vet-visit-ready-card.png')}" style="position:absolute;left:590px;top:22px;height:262px;transform:rotate(7deg);border-radius:8px;box-shadow:0 14px 30px rgba(0,0,0,.25)">
  <img src="{cv('housueioae-30-day-kiss-test-tracker.png')}" style="position:absolute;left:424px;top:10px;height:270px;transform:rotate(-1deg);border-radius:8px;box-shadow:0 14px 30px rgba(0,0,0,.25)">
  <img src="{cv('housueioae-no-fight-spray-method.png')}" style="position:absolute;left:246px;top:4px;height:282px;transform:rotate(-7deg);border-radius:8px;box-shadow:0 14px 30px rgba(0,0,0,.28)">
  <img src="{url(cut['carton'])}" style="position:absolute;left:90px;top:0;height:290px">
  <img src="{url(cut['bottle'])}" style="position:absolute;left:12px;top:72px;height:220px">
  <div style="position:absolute;left:826px;top:60px;width:170px;height:190px">
    <svg viewBox="0 0 120 120" width="170" height="170"><rect x="14" y="48" width="92" height="64" rx="8" fill="{RED}" stroke="{INK}" stroke-width="5"/><rect x="8" y="34" width="104" height="22" rx="6" fill="{RED}" stroke="{INK}" stroke-width="5"/><rect x="52" y="34" width="16" height="78" fill="{SUN}" stroke="{INK}" stroke-width="4"/><path d="M60 34c-14-22-34-16-28-4 4 6 18 4 28 4zm0 0c14-22 34-16 28-4-4 6-18 4-28 4z" fill="{SUN}" stroke="{INK}" stroke-width="4"/><text x="60" y="94" text-anchor="middle" font-family="Poppins" font-weight="800" font-size="30" fill="#fff">?</text></svg>
    <div style="text-align:center;font-weight:800;font-size:22px;margin-top:-4px">Mystery bonus</div>
  </div>
</div>
<div style="position:absolute;left:56px;top:624px;width:968px;display:flex;flex-direction:column;gap:14px">{tr}</div>
<div style="position:absolute;left:56px;right:56px;bottom:22px;font-size:21px;font-weight:600;line-height:1.3">Guides and the mystery bonus are digital (PDF) and arrive by email. Damaged, leaking or wrong order? Send a photo within 7 days of delivery and we'll make it right.</div>""", SUN))

    assert len(pages) == len(SLIDES), (len(pages), len(SLIDES))
    return pages


def build(photos, pack, out):
    os.makedirs(out, exist_ok=True)
    src = os.path.join(out, "src")
    os.makedirs(src, exist_ok=True)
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
