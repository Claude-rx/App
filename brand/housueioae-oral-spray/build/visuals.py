"""Brand-universe images for the Housueioae sales page (v4).

Same design system as the hero carousel (build/slides.py: Poppins, charcoal ink, carton yellow,
cream, hard ink shadows, highlighter headlines) and the hand-drawn illustrations in build/art.py.
The product is always the real pack cutout, never an AI redraw.

usage: python3 build/visuals.py PHOTO_DIR PACK_RGBA OUT_DIR
  PHOTO_DIR  folder with the v4 Kie photos (v4_before.jpg, v4_after.jpg, v4_lift2.jpg,
             v4_spray2_fix.jpg, v4_reward.jpg); they are re-encoded under their Shopify names
  PACK_RGBA  the official transparent pack photo (1312x1312, bottle left, carton right)
  OUT_DIR    where every hsx-*.jpg (and the HTML sources, in OUT_DIR/src) go

Every output name is a key in content.IMG; tests/test_page.py checks the two stay in step.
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
import slides  # noqa: E402

INK, SUN, RED, CREAM = slides.INK, slides.SUN, slides.RED, slides.CREAM
url, svg_file = slides.url, slides.svg_file

# photo key -> source file in PHOTO_DIR (re-encoded, 1440 px wide)
PHOTOS = {
    "before": "v4_before.jpg",
    "after": "v4_after.jpg",
    "step1": "v4_lift2.jpg",
    "step2": "v4_spray2_fix.jpg",
    "step3": "v4_reward.jpg",
}


def doc(body, w, h, bg):
    css = slides.CSS + f"html,body,.s{{width:{w}px;height:{h}px}}"
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head>'
            f'<body><div class="s" style="background:{bg}">{body}</div></body></html>')


def sized(svg, w, h=None):
    return svg.replace("<svg", f'<svg width="{w}" height="{h or w}"', 1)


def mark():
    return f'<div class="mark">{svg_file("housueioae-mark.svg")}</div>'


def ink_bar(text, h=118):
    return (f'<div style="position:absolute;left:0;right:0;bottom:0;height:{h}px;background:{INK};color:#fff;display:flex;'
            f'align-items:center;padding:0 56px;font-weight:700;font-size:31px;line-height:1.22"><div>{text}</div></div>')


# ------------------------------------------------------------------ the root problem (4:5)
def root_cause():
    rows = [
        (art.bowl(), "Every meal leaves bits behind", "Food and saliva coat the teeth after your dog eats."),
        (art.tooth_film(), "A sticky film forms", "Plaque starts forming on teeth soon after eating."),
        (art.bacteria_gas(), "Bacteria give off sulfur gases", "Mouth bacteria in that film create smelly sulfur compounds."),
        (art.stinky_kiss(), "The brush gets skipped", "If your dog fights the brush, the film stays, and so does the smell."),
    ]
    r = "".join(f"""
  <div style="display:flex;align-items:center;gap:30px;height:196px">
    <div style="flex:0 0 184px;height:184px;border-radius:50%;border:5px solid {INK};background:{SUN};overflow:hidden;box-shadow:6px 6px 0 {INK}">{sized(svg, 174)}</div>
    <div style="flex:0 0 64px;height:64px;border-radius:50%;background:{INK if i < 3 else RED};color:{SUN if i < 3 else '#fff'};display:grid;place-items:center;font-weight:800;font-size:32px">{i + 1}</div>
    <div><div style="font-weight:800;font-size:40px;line-height:1.08">{t}</div><div style="font-size:28px;line-height:1.3;font-weight:500;margin-top:6px">{d}</div></div>
  </div>""" for i, (svg, t, d) in enumerate(rows))
    return doc(f"""{mark()}
<div class="eyebrow" style="position:absolute;left:160px;top:76px;color:{RED}">The root problem</div>
<h2 style="position:absolute;left:56px;top:158px;width:980px;font-size:74px">Bad breath starts<br><span class="hl">in the film.</span></h2>
<div style="position:absolute;left:150px;top:420px;width:6px;height:620px;background-image:linear-gradient({INK} 50%,transparent 50%);background-size:6px 22px"></div>
<div style="position:absolute;left:56px;top:338px;width:968px;display:flex;flex-direction:column;gap:22px">{r}</div>
{ink_bar(f'The film comes back after every meal.<br>So the fix has to happen <span style="color:{SUN}">every day.</span>', 150)}
<div style="position:absolute;right:56px;bottom:22px;color:#fff;opacity:.7;font-size:19px;text-align:right">Sources: AAHA · VCA Animal Hospitals</div>""", 1080, 1350, CREAM)


# ------------------------------------------------------------------ the solution (4:5)
def solution(cut):
    calls = [
        (60, 400, "leaf", "Green-tea", "polyphenols"),
        (60, 590, "flask", "Lactobacillus", "ferment"),
        (60, 780, "breath", "Menthol", "+ mint"),
        (700, 400, "mist", "Fine mist", "teeth + gumline"),
        (700, 590, "clock", "No brush", "no rinse"),
        (700, 780, "calendar", "100 ml", "≈ 30 days"),
    ]
    chips = "".join(f"""
<div style="position:absolute;left:{x}px;top:{y}px;width:320px;display:flex;align-items:center;gap:14px;background:#fff;border:4px solid {INK};border-radius:24px;padding:14px 16px;box-shadow:6px 6px 0 {INK}">
  {art.icon(ic, 62)}<div><div style="font-weight:800;font-size:30px;line-height:1.05">{a}</div><div style="font-weight:600;font-size:23px;opacity:.75">{b}</div></div>
</div>""" for x, y, ic, a, b in calls)
    return doc(f"""<div class="logo">{svg_file("housueioae-logo.svg")}</div>
<h2 style="position:absolute;left:56px;top:160px;width:980px;font-size:70px;line-height:1.08">Meet the 10-second<br><span style="display:inline-block;margin-top:8px;background:#fff;border:4px solid {INK};border-radius:16px;padding:0 16px 4px">daily spray.</span></h2>
<div style="position:absolute;left:390px;top:388px;width:300px;height:640px;border-radius:150px;background:{CREAM};border:4px solid {INK}"></div>
<img src="{url(cut['bottle'])}" style="position:absolute;left:430px;top:420px;height:560px">
{chips}
{ink_bar('1–2 sprays a day <span style="color:' + SUN + '">●</span> lift, spray, praise <span style="color:' + SUN + '">●</span> mint fresh', 120)}""", 1080, 1350, SUN)


# ------------------------------------------------------------------ what the experts say (4:5)
def experts():
    cards = [
        ("AAHA", "American Animal Hospital Association", "Plaque starts forming soon after eating. Daily toothbrushing is the best way to help prevent plaque and tartar buildup."),
        ("AVMA", "American Veterinary Medical Association", "By age 3, most pets will very likely show some early evidence of periodontal disease."),
        ("VCA", "VCA Animal Hospitals", "Bad breath comes from bacteria in the mouth that create smelly sulfur compounds."),
        ("STUDY", "Lodhia et al., 2008", "In a study of human breath, green tea gave the largest immediate drop in those sulfur compounds of the products tested."),
    ]
    c = "".join(f"""
  <div style="display:flex;gap:22px;align-items:flex-start;background:#fff;border:4px solid {INK};border-radius:24px;padding:20px 24px;box-shadow:6px 6px 0 {INK}">
    <div style="flex:0 0 118px;background:{INK};color:{SUN};font-weight:800;font-size:24px;border-radius:14px;padding:10px 0;text-align:center;letter-spacing:.04em">{o}</div>
    <div><div style="font-weight:700;font-size:21px;opacity:.65;text-transform:uppercase;letter-spacing:.06em">{html.escape(who)}</div>
    <div style="font-size:28px;line-height:1.28;font-weight:600;margin-top:4px">{html.escape(t)}</div></div>
  </div>""" for o, who, t in cards)
    return doc(f"""{mark()}
<div class="eyebrow" style="position:absolute;left:160px;top:76px;color:{RED}">What the experts say</div>
<h2 style="position:absolute;left:56px;top:158px;width:700px;font-size:74px">Daily care is<br><span class="hl">what counts.</span></h2>
<div style="position:absolute;right:40px;top:96px;width:270px;height:270px;border-radius:50%;border:5px solid {INK};background:{SUN};overflow:hidden;box-shadow:6px 6px 0 {INK}">{sized(art.stethoscope(), 260)}</div>
<div style="position:absolute;left:56px;top:400px;width:968px;display:flex;flex-direction:column;gap:20px">{c}</div>
{ink_bar(f'Our take: a routine your dog allows <span style="color:{SUN}">every day</span><br>beats a perfect one that never happens.', 140)}""", 1080, 1350, CREAM)


# ------------------------------------------------------------------ formula facts (1:1)
STAMPS = [("shield", "Xylitol-free"), ("breath", "Mint fresh"), ("mist", "No rinse"),
          ("drop", "No ethanol"), ("leaf", "Paraben-free"), ("calendar", "≈ 30 days / bottle")]


def formula_facts():
    st = "".join(f"""
  <div style="width:290px;height:250px;background:#fff;border:4px solid {INK};border-radius:28px;box-shadow:6px 6px 0 {INK};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px">
    {art.icon(ic, 110)}<div style="font-weight:800;font-size:31px;text-align:center;line-height:1.05;padding:0 10px">{t}</div>
  </div>""" for ic, t in STAMPS)
    return doc(f"""{mark()}
<div class="eyebrow" style="position:absolute;left:160px;top:76px">Formula facts</div>
<h2 style="position:absolute;left:56px;top:150px;width:980px;font-size:70px;line-height:1.1">What's in it,<br><span style="display:inline-block;margin-top:6px;background:#fff;border:4px solid {INK};border-radius:16px;padding:0 16px 4px">and what's not.</span></h2>
<div style="position:absolute;left:56px;top:372px;width:968px;display:grid;grid-template-columns:repeat(3,290px);justify-content:space-between;row-gap:30px">{st}</div>
{ink_bar('Every ingredient is listed on this page. <span style="color:' + SUN + '">Nothing hidden.</span>', 110)}""", 1080, 1080, SUN)


# ------------------------------------------------------------------ ingredient cards (1:1)
def ingredient(name):
    return doc(f'<div style="position:absolute;inset:0;display:grid;place-items:center">{sized(art.INGREDIENT_ART[name](), 760)}</div>', 800, 800, SUN)


# ------------------------------------------------------------------ hero picker thumbnails (1:1, read at ~70 px)
def bottles(cut, n, h, left, top, step):
    out = []
    for i in range(n):
        tilt = (i - (n - 1) / 2) * 5
        out.append(f'<img src="{url(cut["bottle"])}" style="position:absolute;left:{left + i * step}px;top:{top + abs(i - (n - 1) / 2) * 14}px;'
                   f'height:{h}px;transform:rotate({tilt}deg);filter:drop-shadow(4px 6px 0 rgba(26,26,26,.25))">')
    return "".join(out)


def tier_thumb(cut, n):
    lay = {1: (380, 150, 46, 0), 3: (300, 36, 96, 100), 5: (250, 24, 130, 72)}[n]
    h, left, top, step = lay
    gift = "" if n == 1 else f"""
<div style="position:absolute;right:12px;top:12px;width:146px;height:146px;border-radius:50%;background:{RED};border:5px solid {INK};color:#fff;display:grid;place-items:center;text-align:center;transform:rotate(10deg)">
  <div style="font-weight:800;font-size:54px;line-height:.9">+{n // 2}<div style="font-size:26px;letter-spacing:.04em">FREE</div></div></div>"""
    return doc(f"""<div style="position:absolute;inset:18px;border-radius:40px;background:{CREAM};border:5px solid {INK}"></div>
{bottles(cut, n, h, left, top, step)}{gift}
<div style="position:absolute;right:20px;bottom:20px">{art.gift_box(124, '')}</div>""", 480, 480, SUN)


# ------------------------------------------------------------------ offer cards (1:1)
def offer_kit(cut, n):
    covers = os.path.join(ROOT, "bonuses", "covers")
    cv = lambda f: url(os.path.join(covers, f))  # noqa: E731
    guides = ["housueioae-no-fight-spray-method.png"] + (["housueioae-30-day-kiss-test-tracker.png", "housueioae-vet-visit-ready-card.png"] if n > 1 else [])
    g = "".join(f'<img src="{cv(f)}" style="position:absolute;left:{440 + i * 72}px;top:{110 + i * 22}px;height:{310 - i * 14}px;'
                f'transform:rotate({-6 + i * 7}deg);border-radius:8px;box-shadow:0 12px 26px rgba(0,0,0,.25)">' for i, f in enumerate(guides))
    myst = f'<div style="position:absolute;right:52px;top:470px;transform:rotate(8deg)">{art.gift_box(170)}</div>' if n == 5 else ""
    lay = {1: (520, 150, 150, 0), 3: (430, 56, 230, 118), 5: (360, 40, 290, 86)}[n]
    h, left, top, step = lay
    label = {1: "+ free guide", 3: "1 bottle free + 3 guides", 5: "2 bottles free + guides + mystery"}[n]
    return doc(f"""<div style="position:absolute;inset:24px;border-radius:48px;background:{CREAM};border:5px solid {INK}"></div>
{g}{bottles(cut, n, h, left, top, step)}{myst}
<div style="position:absolute;left:40px;right:40px;bottom:44px;text-align:center"><span class="chip" style="font-size:34px;padding:16px 30px">{art.icon('gift', 46)}{label}</span></div>""", 900, 900, SUN)


# ------------------------------------------------------------------ build
def jobs(cut):
    j = {
        "root_cause": (root_cause(), 1080, 1350),
        "solution": (solution(cut), 1080, 1350),
        "experts": (experts(), 1080, 1350),
        "formula": (formula_facts(), 1080, 1080),
        "ing_tea": (ingredient("tea"), 800, 800),
        "ing_ferment": (ingredient("ferment"), 800, 800),
        "ing_mint": (ingredient("mint"), 800, 800),
        "ing_glycerin": (ingredient("glycerin"), 800, 800),
    }
    for n in (1, 3, 5):
        j[f"tier{n}"] = (tier_thumb(cut, n), 480, 480)
        j[f"offer{n}"] = (offer_kit(cut, n), 900, 900)
    return j


def build(photos, pack, out):
    src = os.path.join(out, "src")
    os.makedirs(src, exist_ok=True)
    cut = slides.cutouts(pack, src)
    files = []
    for key, (page, w, h) in jobs(cut).items():
        p = os.path.join(src, f"{key}.html")
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(page)
        files.append({"html": p, "out": os.path.join(out, C.IMG[key]), "w": w, "h": h})
    man = os.path.join(src, "manifest.json")
    with open(man, "w") as fh:
        json.dump(files, fh, indent=1)
    js = os.path.join(src, "render.js")
    with open(js, "w") as fh:
        fh.write("""const { chromium } = require('playwright');
const files = require(process.argv[2]);
(async () => {
  const b = await chromium.launch();
  for (const f of files) {
    const p = await b.newPage({ viewport: { width: f.w, height: f.h }, deviceScaleFactor: f.w <= 480 ? 1 : 1.5 });
    await p.goto('file://' + f.html, { waitUntil: 'load' });
    await p.evaluate(() => document.fonts.ready);
    const over = await p.evaluate(([w, h]) => [...document.querySelectorAll('.s *')].filter(e => { const r = e.getBoundingClientRect(); return r.width && (r.right > w + 1 || r.bottom > h + 1 || r.left < -1); }).map(e => e.tagName + ':' + (e.textContent || '').trim().slice(0, 30)).slice(0, 5), [f.w, f.h]);
    if (over.length) console.log('OVERFLOW', f.out, JSON.stringify(over));
    await p.screenshot({ path: f.out, type: 'jpeg', quality: 88 });
    await p.close();
    console.log('ok', f.out);
  }
  await b.close();
})();
""")
    subprocess.run(["node", js, man], check=True)
    for key, f in PHOTOS.items():
        im = Image.open(os.path.join(photos, f)).convert("RGB")
        w = 1440
        im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        im.save(os.path.join(out, C.IMG[key]), quality=86, optimize=True, progressive=True)
        print("ok", C.IMG[key])
    return files


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    build(*sys.argv[1:4])
