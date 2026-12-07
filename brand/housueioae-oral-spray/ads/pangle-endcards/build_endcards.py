#!/usr/bin/env python3
"""Build the Housueioae Pangle end cards.

Each end card is ONE self-contained .html file (every image, font and script
inlined, no external request except the `mraid.js` tag the ad SDK serves) plus
a 640x1138 JPG render of the same design for the image slot.

    python3 ads/pangle-endcards/build_endcards.py          # build every card
    python3 ads/pangle-endcards/build_endcards.py 01       # build one card
    node ads/pangle-endcards/render_and_verify.js          # JPG + click checks

Specs (Pangle, from the owner's brief):
  HTML  .html, <= 5 MB, click-to-landing-page must call mraid.open()
  Image .jpg/.jpeg/.png, <= 10 MB, 9:16, min 270x480, recommended 640x1138
"""
from __future__ import annotations

import base64
import io
import json
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "assets"
LOGO = HERE.parent.parent / "logo" / "housueioae-logo.svg"

PRODUCT_URL = "https://housueioae.com/products/clean-pet-oral-care-spray"
HTML_LIMIT = 5 * 1024 * 1024
IMAGE_LIMIT = 10 * 1024 * 1024

# Brand tokens, copied from theme/assets/hsx-pdp.css (:root --hsx-*).
TOKENS = {
    "y": "#F5B400",
    "ink": "#1A1A1A",
    "cream": "#FFF8E8",
    "ys": "#FFF1C9",
    "paper": "#FFFCFA",
    "r": "#E31C23",
    "muted": "#5E574E",
}


# ---------------------------------------------------------------- helpers
def img_data_uri(name: str, *, crop: tuple[float, float, float, float] | None = None,
                 width: int = 900, quality: int = 80) -> str:
    """Load an asset, optionally crop (fractions l,t,r,b), resize, return a JPEG data URI."""
    im = Image.open(ASSETS / name).convert("RGB")
    if crop:
        w, h = im.size
        l, t, r, b = crop
        im = im.crop((int(l * w), int(t * h), int(r * w), int(b * h)))
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=quality, optimize=True, progressive=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def font_faces(weights=(500, 600, 700, 800)) -> str:
    out = []
    for w in weights:
        b64 = base64.b64encode((ASSETS / "fonts" / f"poppins-{w}.woff2").read_bytes()).decode()
        out.append(
            "@font-face{font-family:'Poppins';font-style:normal;font-display:block;"
            f"font-weight:{w};src:url(data:font/woff2;base64,{b64}) format('woff2')}}"
        )
    return "".join(out)


def logo_svg() -> str:
    svg = LOGO.read_text()
    # Drop the XML title so it isn't read twice; the wrapper carries the label.
    start = svg.index("<svg")
    return svg[start:].replace("<title>Housueioae, fresh breath pet oral care</title>", "")


def landing_url(card_id: str, slug: str) -> str:
    return (f"{PRODUCT_URL}?utm_source=pangle&utm_medium=endcard"
            f"&utm_campaign=pangle-endcards&utm_content=ec{card_id}-{slug}")


BASE_CSS = """
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:100%;height:100%;overflow:hidden;background:var(--cream);
  -webkit-text-size-adjust:100%;-webkit-tap-highlight-color:transparent;
  -webkit-user-select:none;user-select:none;-webkit-touch-callout:none}
body{font-family:'Poppins',system-ui,-apple-system,'Segoe UI',Roboto,Arial,sans-serif;
  color:var(--ink);cursor:pointer}
/* 1u = 1% of the 9:16 stage width, so the whole card scales on any screen */
:root{--u:min(1vw,.5625vh)}
.stage{position:relative;width:calc(var(--u)*100);height:100%;margin:0 auto;
  display:flex;flex-direction:column;overflow:hidden;background:var(--cream)}
img{display:block;max-width:100%;-webkit-user-drag:none;pointer-events:none}
em{font-style:normal}
.hl{background:linear-gradient(transparent 60%,var(--y) 60%,var(--y) 92%,transparent 92%);
  padding:0 .08em;-webkit-box-decoration-break:clone;box-decoration-break:clone}
.cta{display:flex;align-items:center;justify-content:center;gap:calc(var(--u)*2.4);
  width:100%;min-height:calc(var(--u)*14.5);padding:0 calc(var(--u)*4);
  background:var(--y);color:var(--ink);border:calc(var(--u)*.6) solid var(--ink);
  border-radius:999px;box-shadow:calc(var(--u)*1) calc(var(--u)*1) 0 var(--ink);
  font:800 calc(var(--u)*5.6)/1 'Poppins',system-ui,sans-serif;letter-spacing:-.01em;
  cursor:pointer;transition:transform .12s ease,box-shadow .12s ease;
  animation:hsx-pulse 2.2s ease-in-out 1.2s infinite}
.cta svg{width:calc(var(--u)*6);height:calc(var(--u)*6);flex:none}
body.is-pressed .cta,.cta:active{transform:translate(calc(var(--u)*1),calc(var(--u)*1));
  box-shadow:0 0 0 var(--ink)}
@keyframes hsx-pulse{0%,100%{transform:scale(1)}50%{transform:scale(1.035)}}
@keyframes hsx-rise{from{opacity:0;transform:translateY(calc(var(--u)*6))}to{opacity:1;transform:none}}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
"""

# MRAID 2.0 click-out. Waits for `ready` when the container is still loading,
# opens the landing page with mraid.open(), falls back to window.open() when
# there is no MRAID container (desktop preview), and ignores double taps.
CLICK_JS = """
(function(){
  var URL=%(url)s, last=0, w=window;
  function M(){return (typeof w.mraid!=='undefined'&&w.mraid)?w.mraid:null}
  function ready(){document.documentElement.classList.add('is-ready')}
  function init(){
    var r=M();
    if(!r){ready();return}
    try{ if(r.getState&&r.getState()==='loading'){r.addEventListener('ready',ready)} else {ready()} }
    catch(e){ready()}
  }
  function go(e){
    if(e){e.preventDefault();e.stopPropagation()}
    var t=Date.now(); if(t-last<700){return} last=t;
    document.body.classList.add('is-pressed');
    setTimeout(function(){document.body.classList.remove('is-pressed')},180);
    var r=M();
    try{ if(r&&typeof r.open==='function'){r.open(URL);return} }catch(err){}
    w.open(URL,'_blank');
  }
  w.hsxEndcard={url:URL,open:go};
  if(document.readyState==='loading'){document.addEventListener('DOMContentLoaded',bind)}else{bind()}
  function bind(){document.body.addEventListener('click',go,false); init()}
})();
"""

ARROW = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h13m-5-6 6 6-6 6" '
         'fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" '
         'stroke-linejoin="round"/></svg>')


def page(*, card_id: str, slug: str, title: str, css: str, body: str) -> str:
    tokens = ";".join(f"--{k}:{v}" for k, v in TOKENS.items())
    url = landing_url(card_id, slug)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover">
<meta name="ad.size" content="width=640,height=1138">
<title>{title}</title>
<script src="mraid.js"></script>
<style>:root{{{tokens}}}{font_faces()}{BASE_CSS}{css}</style>
</head>
<body>
<main class="stage" role="link" aria-label="{title}. Opens the Housueioae product page." data-card="{card_id}">
{body}
</main>
<script>{CLICK_JS % {"url": json.dumps(url)}}</script>
</body>
</html>
"""


# ---------------------------------------------------------------- card 01
def card_01() -> dict:
    """Kiss distance. Pain (turning away from the kiss) -> dream (close again).

    Offer: Buy 2, Get 1 Free (the 3-month routine) with its 3 free guides.
    Design: full-bleed lifestyle photo on top, cream ticket panel below, white
    offer card with an ink offset shadow, yellow pill CTA.
    """
    hero = img_data_uri("hsx-v4-after-porch.jpg", crop=(0.0, 0.10, 1.0, 0.86), width=820, quality=78)
    pack = img_data_uri("hsx-pack-white.jpg", crop=(0.13, 0.10, 0.87, 0.84), width=360, quality=82)
    css = """
.photo{position:relative;flex:1 1 auto;min-height:0;overflow:hidden;background:#d9cbb3}
.photo>img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 38%}
.logo{position:absolute;top:calc(var(--u)*4.4);left:calc(var(--u)*4.4);z-index:2;
  background:var(--paper);border:calc(var(--u)*.5) solid var(--ink);border-radius:999px;
  padding:calc(var(--u)*1.6) calc(var(--u)*3.4);box-shadow:calc(var(--u)*.8) calc(var(--u)*.8) 0 var(--ink)}
.logo svg{display:block;height:calc(var(--u)*6.2);width:auto}
.seal{position:absolute;top:calc(var(--u)*3.6);right:calc(var(--u)*4);z-index:2;
  width:calc(var(--u)*25);height:calc(var(--u)*25);border-radius:50%;background:var(--r);color:#fff;
  border:calc(var(--u)*.6) solid #fff;box-shadow:0 calc(var(--u)*1) calc(var(--u)*3) rgba(0,0,0,.25);
  display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;
  transform:rotate(9deg);animation:hsx-rise .5s .15s both}
.seal b{font:800 calc(var(--u)*3.9)/1 'Poppins';letter-spacing:-.01em}
.seal span{font:600 calc(var(--u)*3)/1.15 'Poppins';margin-top:calc(var(--u)*.8)}
.panel{position:relative;flex:none;margin-top:calc(var(--u)*-7);z-index:3;background:var(--cream);
  border-top:calc(var(--u)*.6) solid var(--ink);border-radius:calc(var(--u)*7) calc(var(--u)*7) 0 0;
  padding:calc(var(--u)*5.6) calc(var(--u)*6) calc(var(--u)*5);
  padding-bottom:max(calc(var(--u)*5),env(safe-area-inset-bottom));
  animation:hsx-rise .45s ease-out both}
.eyebrow{display:inline-flex;align-items:center;gap:calc(var(--u)*1.6);
  font:600 calc(var(--u)*3.5)/1.2 'Poppins';color:var(--muted)}
.eyebrow i{display:block;width:calc(var(--u)*2.2);height:calc(var(--u)*2.2);border-radius:50%;background:var(--r)}
h1{font:800 calc(var(--u)*8.4)/1.06 'Poppins';letter-spacing:-.025em;margin:calc(var(--u)*1.6) 0 calc(var(--u)*3)}
.steps{display:flex;gap:calc(var(--u)*2);margin-bottom:calc(var(--u)*4.4)}
.steps li{list-style:none;flex:1;display:flex;align-items:center;gap:calc(var(--u)*1.6);
  background:var(--ys);border-radius:999px;padding:calc(var(--u)*1.2) calc(var(--u)*2.2) calc(var(--u)*1.2) calc(var(--u)*1.2);
  font:700 calc(var(--u)*3.5)/1 'Poppins'}
.steps b{display:flex;align-items:center;justify-content:center;flex:none;width:calc(var(--u)*5.4);height:calc(var(--u)*5.4);
  border-radius:50%;background:var(--ink);color:var(--y);font:800 calc(var(--u)*3)/1 'Poppins'}
.offer{position:relative;display:flex;align-items:center;gap:calc(var(--u)*3.6);background:#fff;
  border:calc(var(--u)*.6) solid var(--ink);border-radius:calc(var(--u)*4.4);
  box-shadow:calc(var(--u)*1) calc(var(--u)*1) 0 var(--ink);
  padding:calc(var(--u)*3.2) calc(var(--u)*4) calc(var(--u)*3.2) calc(var(--u)*2.4);margin-bottom:calc(var(--u)*5.2)}
.tag{position:absolute;top:0;left:calc(var(--u)*5);transform:translateY(-55%);
  background:var(--ink);color:var(--y);border-radius:999px;padding:calc(var(--u)*1.1) calc(var(--u)*3);
  font:800 calc(var(--u)*2.9)/1 'Poppins';letter-spacing:.06em;text-transform:uppercase}
.offer img{width:calc(var(--u)*26);height:calc(var(--u)*26);object-fit:contain;flex:none}
.deal{min-width:0}
.deal strong{display:block;font:800 calc(var(--u)*7.2)/1.02 'Poppins';letter-spacing:-.02em}
.deal strong em{color:var(--r)}
.deal p{font:600 calc(var(--u)*3.5)/1.35 'Poppins';margin-top:calc(var(--u)*1.4)}
.deal small{display:block;font:500 calc(var(--u)*3.1)/1.35 'Poppins';color:var(--muted);margin-top:calc(var(--u)*.6)}
.deal .gift{color:var(--ink);font-weight:700;margin-top:calc(var(--u)*.2)}
.facts{display:flex;justify-content:center;flex-wrap:wrap;gap:0 calc(var(--u)*2.4);margin-top:calc(var(--u)*3.6);
  font:600 calc(var(--u)*3)/1.4 'Poppins';color:var(--muted)}
.facts span+span:before{content:'';display:inline-block;width:calc(var(--u)*1.2);height:calc(var(--u)*1.2);
  border-radius:50%;background:var(--y);margin-right:calc(var(--u)*2.4);vertical-align:middle}
"""
    body = f"""
<div class="photo">
  <img src="{hero}" alt="A woman laughing as her dog leans in for a kiss">
  <div class="logo" aria-label="Housueioae">{logo_svg()}</div>
  <div class="seal" aria-hidden="true"><b>NO BRUSH</b><span>no rinse<br>no fight</span></div>
</div>
<section class="panel">
  <p class="eyebrow"><i></i>Still turning away from the kiss?</p>
  <h1>Kissable breath in <em class="hl">10&nbsp;seconds</em> a&nbsp;day.</h1>
  <ol class="steps" aria-label="How it works">
    <li><b>1</b>Lift</li><li><b>2</b>Spray</li><li><b>3</b>Praise</li>
  </ol>
  <div class="offer">
    <span class="tag">3-month routine</span>
    <img src="{pack}" alt="Housueioae Pet Tooth Cleaning Spray, bottle and box">
    <div class="deal">
      <strong>Buy 2, Get 1 <em>FREE</em></strong>
      <p>3 bottles &middot; $59.98</p>
      <small>About $0.67 a day</small>
      <small class="gift">+ 3 free bonus guides</small>
    </div>
  </div>
  <button class="cta" type="button">Get My Free Bottle {ARROW}</button>
  <p class="facts"><span>Green tea + ferment</span><span>Xylitol-free</span><span>Mint fresh</span></p>
</section>
"""
    return {
        "id": "01",
        "slug": "kiss-distance",
        "title": "Kissable breath in 10 seconds a day",
        "css": css,
        "body": body,
    }


CARDS = {"01": card_01}


def build(card_id: str) -> Path:
    c = CARDS[card_id]()
    out_dir = HERE / f"{c['id']}-{c['slug']}"
    out_dir.mkdir(exist_ok=True)
    html = page(card_id=c["id"], slug=c["slug"], title=c["title"], css=c["css"], body=c["body"])
    out = out_dir / f"housueioae-endcard-{c['id']}-{c['slug']}.html"
    out.write_text(html)
    size = out.stat().st_size
    assert size <= HTML_LIMIT, f"{out.name} is {size} bytes, over the 5 MB limit"
    print(f"{out.relative_to(HERE)}  {size / 1024:.0f} KB")
    return out


if __name__ == "__main__":
    ids = sys.argv[1:] or list(CARDS)
    for i in ids:
        build(i.zfill(2))
