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
# If nobody touches the card, the gift opens by itself after this many ms (0 = never).
AUTO_GIFT_MS = 6000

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
/* still renders (the JPG slot): freeze every animation in its resting state */
html.is-still *,html.is-still *:before,html.is-still *:after{animation:none!important;transition:none!important}
"""

# MRAID 2.0 click-out. Waits for `ready` when the container is still loading,
# opens the landing page with mraid.open(), falls back to window.open() when
# there is no MRAID container (desktop preview), and ignores double taps.
CLICK_JS = """
(function(){
  var URL=%(url)s, last=0, w=window;
  function M(){return (typeof w.mraid!=='undefined'&&w.mraid)?w.mraid:null}
  var isReady=false;
  function ready(){if(isReady){return} isReady=true; document.documentElement.classList.add('is-ready');
    try{document.dispatchEvent(new Event('hsx:ready'))}catch(e){}}
  function init(){
    var r=M();
    if(!r){ready();return}
    try{ if(r.getState&&r.getState()==='loading'){r.addEventListener('ready',ready)} else {ready()} }
    catch(e){ready()}
  }
  function go(e){
    if(e){
      // Interactive parts (the gift, the close button) never click out.
      if(e.target&&e.target.closest&&e.target.closest('[data-noclick]')){return}
      e.preventDefault();e.stopPropagation();
    }
    var t=Date.now();
    // A tap landing in the first moments after the gift sheet appears is not a choice: ignore it.
    if(t<(w.hsxLockUntil||0)){return}
    if(t-last<700){return} last=t;
    document.body.classList.add('is-pressed');
    setTimeout(function(){document.body.classList.remove('is-pressed')},180);
    var r=M();
    try{ if(r&&typeof r.open==='function'){r.open(URL);return} }catch(err){}
    w.open(URL,'_blank');
  }
  w.hsxEndcard={url:URL,open:go,isReady:function(){return isReady}};
  if(document.readyState==='loading'){document.addEventListener('DOMContentLoaded',bind)}else{bind()}
  function bind(){document.body.addEventListener('click',go,false); init()}
})();
"""

ARROW = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h13m-5-6 6 6-6 6" '
         'fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" '
         'stroke-linejoin="round"/></svg>')


def page(*, card_id: str, slug: str, title: str, css: str, body: str, js: str = "") -> str:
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
<script>{CLICK_JS % {"url": json.dumps(url)}}{js}</script>
</body>
</html>
"""


def gift_svg(cls: str = "") -> str:
    """Brand gift box (red box, yellow ribbon, ink outline), lid separate so it can pop."""
    return f"""<svg class="{cls}" viewBox="0 0 120 120" aria-hidden="true">
  <g class="g-base"><rect x="20" y="56" width="80" height="56" rx="5" fill="#E31C23" stroke="#1A1A1A" stroke-width="5"/>
    <rect x="52" y="56" width="16" height="56" fill="#F5B400" stroke="#1A1A1A" stroke-width="5"/></g>
  <g class="g-lid"><path d="M60 36C49 14 26 16 34 30c4 7 16 7 26 6zM60 36c11-22 34-20 26-6-4 7-16 7-26 6z" fill="#F5B400" stroke="#1A1A1A" stroke-width="5" stroke-linejoin="round"/>
    <rect x="13" y="36" width="94" height="22" rx="5" fill="#E31C23" stroke="#1A1A1A" stroke-width="5"/>
    <rect x="52" y="36" width="16" height="22" fill="#F5B400" stroke="#1A1A1A" stroke-width="5"/></g>
</svg>"""


HEART = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21s-7.5-4.6-9.6-9.3C.9 8.3 3 4.5 6.7 4.5c2.2 0 3.6 1.2 4.4 2.6.8-1.4 2.2-2.6 4.4-2.6 3.7 0 5.8 3.8 4.3 7.2C19.5 16.4 12 21 12 21z" '
         'fill="currentColor" stroke="#fff" stroke-width="1.6"/></svg>')


# ---------------------------------------------------------------- card 01
def card_01() -> dict:
    """Kiss distance. Pain (turning away from the kiss) -> dream (close again).

    Offer: Buy 2, Get 1 Free (the 3-month routine) with its 3 free guides.
    Design: full-bleed lifestyle photo on top, cream ticket panel below, white
    offer card with an ink offset shadow, yellow pill CTA.

    Interaction (v2, owner's brief "add some interaction and gift"):
      * a wiggling gift box on the photo; tapping it pops the lid, bursts brand
        confetti and slides up a sheet with the real gifts of this bundle
        (the free 3rd bottle + 3 digital guides). Tapping the gift never
        clicks out; the sheet's CTA (or anywhere on the sheet) does.
      * if nobody touches the card, the gift opens by itself after AUTO_GIFT_MS
      * hearts float up from the kiss, the photo slowly zooms, the 3 ritual
        steps light up in turn, and a shine sweeps the CTA.
    """
    hero = img_data_uri("hsx-v4-after-porch.jpg", crop=(0.0, 0.10, 1.0, 0.86), width=820, quality=78)
    pack = img_data_uri("hsx-pack-white.jpg", crop=(0.13, 0.10, 0.87, 0.84), width=360, quality=82)
    covers = [
        (img_data_uri("bonus-no-fight-spray-method.png", crop=(0, 0, 1, .62), width=260, quality=82),
         "The No-Fight Spray Method", "14-day plan for dogs who fight the brush"),
        (img_data_uri("bonus-30-day-kiss-test-tracker.png", crop=(0, 0, 1, .62), width=260, quality=82),
         "30-Day Kiss Test Tracker", "Printable fridge chart"),
        (img_data_uri("bonus-vet-visit-ready-card.png", crop=(0, 0, 1, .62), width=260, quality=82),
         "Vet-Visit Ready Card", "What to check, what to ask"),
    ]
    css = """
.photo{position:relative;flex:1 1 auto;min-height:0;overflow:hidden;background:#d9cbb3}
.photo>img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 38%;
  transform-origin:48% 30%;animation:hsx-zoom 14s ease-in-out infinite alternate}
@keyframes hsx-zoom{from{transform:scale(1)}to{transform:scale(1.09)}}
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
/* hearts rising from the kiss */
.hearts{position:absolute;left:47%;top:22%;width:0;height:0;z-index:1}
.hearts i{position:absolute;left:0;top:0;width:calc(var(--u)*5);height:calc(var(--u)*5);color:var(--r);opacity:0;
  animation:hsx-heart 3.6s ease-out infinite}
.hearts i svg{width:100%;height:100%;display:block;filter:drop-shadow(0 1px 2px rgba(0,0,0,.25))}
.hearts i:nth-child(2){animation-delay:1.2s;color:#ff7aa2;--dx:calc(var(--u)*-7)}
.hearts i:nth-child(3){animation-delay:2.4s;--dx:calc(var(--u)*6);width:calc(var(--u)*3.6);height:calc(var(--u)*3.6)}
@keyframes hsx-heart{0%{opacity:0;transform:translate(0,0) scale(.4)}15%{opacity:1}
  100%{opacity:0;transform:translate(var(--dx,calc(var(--u)*3)),calc(var(--u)*-22)) scale(1.15) rotate(-12deg)}}
/* the gift */
.gift{position:absolute;right:calc(var(--u)*4);bottom:calc(var(--u)*11);z-index:4;
  width:calc(var(--u)*24);height:calc(var(--u)*24);border:0;background:none;padding:0;cursor:pointer;
  -webkit-tap-highlight-color:transparent}
.gift .box{width:100%;height:100%;display:block;overflow:visible;filter:drop-shadow(calc(var(--u)*.8) calc(var(--u)*1) 0 rgba(26,26,26,.9));
  animation:hsx-wiggle 2.4s ease-in-out .8s infinite;transform-origin:50% 90%}
.gift .g-lid{transform-box:fill-box;transform-origin:50% 100%;transition:transform .45s cubic-bezier(.2,1.6,.4,1),opacity .45s}
.gift:before{content:'';position:absolute;inset:-12%;border-radius:50%;
  background:radial-gradient(circle,rgba(255,241,201,.95) 0%,rgba(245,180,0,.45) 45%,transparent 70%);
  animation:hsx-glow 2.4s ease-in-out infinite}
.bubble{position:absolute;right:calc(100% - var(--u)*1);top:calc(var(--u)*2);white-space:nowrap;
  background:var(--ink);color:#fff;border-radius:999px;padding:calc(var(--u)*1.6) calc(var(--u)*3);
  font:700 calc(var(--u)*3.5)/1 'Poppins';box-shadow:0 calc(var(--u)*.8) calc(var(--u)*2) rgba(0,0,0,.25);
  animation:hsx-bob 1.6s ease-in-out infinite}
.bubble b{color:var(--y);font-weight:800}
.bubble:after{content:'';position:absolute;right:calc(var(--u)*-1.8);top:50%;margin-top:calc(var(--u)*-1.6);
  border:calc(var(--u)*1.6) solid transparent;border-left-color:var(--ink);border-right:0}
.bubble .still{display:none}
html.is-still .bubble .live{display:none}html.is-still .bubble .still{display:inline}
.hand{position:absolute;right:calc(var(--u)*1);bottom:calc(var(--u)*-4);width:calc(var(--u)*9);height:calc(var(--u)*9);
  opacity:0;pointer-events:none;animation:hsx-tap 1.4s ease-in-out 2.2s infinite}
html.is-still .hand{display:none}
@keyframes hsx-wiggle{0%,62%,100%{transform:rotate(0)}68%{transform:rotate(-9deg) scale(1.05)}74%{transform:rotate(8deg) scale(1.05)}
  80%{transform:rotate(-6deg)}86%{transform:rotate(4deg)}92%{transform:rotate(-2deg)}}
@keyframes hsx-glow{0%,100%{opacity:.55;transform:scale(.9)}50%{opacity:1;transform:scale(1.08)}}
@keyframes hsx-bob{0%,100%{transform:translateY(0)}50%{transform:translateY(calc(var(--u)*-1))}}
@keyframes hsx-tap{0%{opacity:0;transform:translate(calc(var(--u)*3),calc(var(--u)*3))}30%{opacity:1;transform:none}
  45%{transform:scale(.85)}60%{transform:none;opacity:1}100%{opacity:0}}
html.gift-open .gift .g-lid{transform:translateY(-70%) rotate(-24deg);opacity:0}
html.gift-open .gift .box{animation:none}
html.gift-open .gift:before,html.gift-open .bubble,html.gift-open .hand{display:none}
/* panel */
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
  background:var(--ys);border:calc(var(--u)*.4) solid transparent;border-radius:999px;
  padding:calc(var(--u)*1) calc(var(--u)*2.2) calc(var(--u)*1) calc(var(--u)*1);
  font:700 calc(var(--u)*3.5)/1 'Poppins';animation:hsx-step 3.6s ease-in-out infinite}
.steps li:nth-child(2){animation-delay:1.2s}.steps li:nth-child(3){animation-delay:2.4s}
@keyframes hsx-step{0%,40%,100%{background:var(--ys);border-color:transparent;transform:none}
  8%,30%{background:var(--y);border-color:var(--ink);transform:translateY(calc(var(--u)*-.6))}}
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
.deal .gift-line{display:inline-flex;align-items:center;gap:calc(var(--u)*1.2);color:var(--ink);font-weight:700}
.deal .gift-line svg{width:calc(var(--u)*4.2);height:calc(var(--u)*4.2)}
.cta{position:relative;overflow:hidden}
.cta:after{content:'';position:absolute;top:-20%;bottom:-20%;width:28%;left:-40%;transform:skewX(-20deg);
  background:linear-gradient(90deg,transparent,rgba(255,255,255,.75),transparent);animation:hsx-shine 3.2s ease-in-out 1.6s infinite}
@keyframes hsx-shine{0%{left:-40%}35%,100%{left:120%}}
.cta .when-open{display:none}html.gift-open .cta .when-open{display:inline}html.gift-open .cta .when-closed{display:none}
.facts{display:flex;justify-content:center;flex-wrap:wrap;gap:0 calc(var(--u)*2.4);margin-top:calc(var(--u)*3.6);
  font:600 calc(var(--u)*3)/1.4 'Poppins';color:var(--muted)}
.facts span+span:before{content:'';display:inline-block;width:calc(var(--u)*1.2);height:calc(var(--u)*1.2);
  border-radius:50%;background:var(--y);margin-right:calc(var(--u)*2.4);vertical-align:middle}
/* confetti */
.confetti{position:absolute;inset:0;pointer-events:none;z-index:8;overflow:hidden}
.confetti i{position:absolute;width:calc(var(--u)*2);height:calc(var(--u)*3.2);border-radius:calc(var(--u)*.4);
  animation:hsx-confetti 1.5s cubic-bezier(.2,.7,.4,1) forwards}
@keyframes hsx-confetti{0%{transform:translate(0,0) rotate(0);opacity:1}
  100%{transform:translate(var(--x),var(--y)) rotate(var(--r));opacity:0}}
/* the gift sheet */
.sheet{position:absolute;left:0;right:0;bottom:0;z-index:7;background:var(--cream);
  border-top:calc(var(--u)*.6) solid var(--ink);border-radius:calc(var(--u)*7) calc(var(--u)*7) 0 0;
  padding:calc(var(--u)*6) calc(var(--u)*6) calc(var(--u)*5);
  padding-bottom:max(calc(var(--u)*5),env(safe-area-inset-bottom));
  box-shadow:0 calc(var(--u)*-3) calc(var(--u)*8) rgba(0,0,0,.22);
  transform:translateY(105%);visibility:hidden;transition:transform .5s cubic-bezier(.2,1.1,.3,1),visibility 0s .5s}
html.gift-open .sheet{transform:none;visibility:visible;transition:transform .5s cubic-bezier(.2,1.1,.3,1),visibility 0s}
.sheet .x{position:absolute;top:calc(var(--u)*3.4);right:calc(var(--u)*3.4);width:calc(var(--u)*9);height:calc(var(--u)*9);
  border-radius:50%;border:calc(var(--u)*.5) solid var(--ink);background:#fff;color:var(--ink);cursor:pointer;
  display:flex;align-items:center;justify-content:center}
.sheet .x svg{width:calc(var(--u)*4);height:calc(var(--u)*4)}
.sheet-k{display:inline-flex;align-items:center;gap:calc(var(--u)*1.6);background:var(--r);color:#fff;border-radius:999px;
  padding:calc(var(--u)*1.2) calc(var(--u)*3);font:800 calc(var(--u)*3)/1 'Poppins';letter-spacing:.06em;text-transform:uppercase}
.sheet h2{font:800 calc(var(--u)*7.6)/1.06 'Poppins';letter-spacing:-.025em;margin:calc(var(--u)*2.4) calc(var(--u)*10) calc(var(--u)*3.6) 0}
.free-bottle{display:flex;align-items:center;gap:calc(var(--u)*3);background:#fff;border:calc(var(--u)*.6) solid var(--ink);
  border-radius:calc(var(--u)*4);box-shadow:calc(var(--u)*1) calc(var(--u)*1) 0 var(--ink);padding:calc(var(--u)*2) calc(var(--u)*3.4) calc(var(--u)*2) calc(var(--u)*1.6)}
.free-bottle img{width:calc(var(--u)*17);height:calc(var(--u)*17);object-fit:contain;flex:none}
.free-bottle strong{display:block;font:800 calc(var(--u)*5.6)/1.05 'Poppins'}
.free-bottle strong em{color:var(--r)}
.free-bottle span{display:block;font:600 calc(var(--u)*3.3)/1.35 'Poppins';color:var(--muted);margin-top:calc(var(--u)*.8)}
.plus{text-align:center;font:800 calc(var(--u)*4)/1 'Poppins';margin:calc(var(--u)*2.6) 0}
.guides{display:grid;grid-template-columns:repeat(3,1fr);gap:calc(var(--u)*2.6);margin-bottom:calc(var(--u)*2.4)}
.guides li{list-style:none;min-width:0}
.guides img{width:100%;aspect-ratio:1200/963;object-fit:cover;object-position:top;border:calc(var(--u)*.5) solid var(--ink);
  border-radius:calc(var(--u)*2.4)}
.guides b{display:block;font:700 calc(var(--u)*3)/1.2 'Poppins';margin-top:calc(var(--u)*1.6)}
.guides small{display:block;font:500 calc(var(--u)*2.6)/1.3 'Poppins';color:var(--muted);margin-top:calc(var(--u)*.6)}
.sheet .note{text-align:center;font:600 calc(var(--u)*3)/1.4 'Poppins';color:var(--muted);margin-bottom:calc(var(--u)*3.6)}
.sheet .price{text-align:center;font:700 calc(var(--u)*3.6)/1.3 'Poppins';margin-bottom:calc(var(--u)*3.4)}
html.gift-open .guides li{animation:hsx-rise .4s ease-out both}
html.gift-open .guides li:nth-child(1){animation-delay:.25s}html.gift-open .guides li:nth-child(2){animation-delay:.35s}
html.gift-open .guides li:nth-child(3){animation-delay:.45s}
"""
    guides = "".join(f'<li><img src="{src}" alt="Cover of {name}"><b>{name}</b><small>{sub}</small></li>'
                     for src, name, sub in covers)
    body = f"""
<div class="photo">
  <img src="{hero}" alt="A woman laughing as her dog leans in for a kiss">
  <div class="hearts" aria-hidden="true"><i>{HEART}</i><i>{HEART}</i><i>{HEART}</i></div>
  <div class="logo" aria-label="Housueioae">{logo_svg()}</div>
  <div class="seal" aria-hidden="true"><b>NO BRUSH</b><span>no rinse<br>no fight</span></div>
  <button class="gift" type="button" data-noclick aria-label="Open your free gifts">
    {gift_svg("box")}
    <span class="bubble"><span class="live">Tap to open your <b>gift</b></span><span class="still"><b>Free gifts</b> inside</span></span>
    <svg class="hand" viewBox="0 0 48 48" aria-hidden="true"><path d="M18 26V9a3.5 3.5 0 0 1 7 0v11l11.5 2.2c2.6.5 4.2 3 3.6 5.5L38 38c-.7 3-3.3 5-6.4 5H24c-2 0-3.9-.9-5.1-2.5L10.6 30a3.3 3.3 0 0 1 5-4.3z" fill="#fff" stroke="#1A1A1A" stroke-width="3" stroke-linejoin="round"/></svg>
  </button>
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
      <small class="gift-line">{gift_svg()} + 3 free bonus guides</small>
    </div>
  </div>
  <button class="cta" type="button"><span class="when-closed">Get My Free Bottle</span><span class="when-open">Claim My Gifts</span> {ARROW}</button>
  <p class="facts"><span>Green tea + ferment</span><span>Xylitol-free</span><span>Mint fresh</span></p>
</section>
<div class="confetti" aria-hidden="true"></div>
<section class="sheet" aria-label="Your free gifts" aria-hidden="true">
  <button class="x" type="button" data-noclick aria-label="Back"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18" stroke="currentColor" stroke-width="3.4" stroke-linecap="round"/></svg></button>
  <span class="sheet-k">{gift_svg()} Unlocked</span>
  <h2>Your <em class="hl">free gifts</em> with the 3-month routine</h2>
  <div class="free-bottle">
    <img src="{pack}" alt="">
    <div><strong>3rd bottle <em>FREE</em></strong><span>Buy 2, get 1 free: a $29.99 bottle on us</span></div>
  </div>
  <p class="plus">+ 3 free guides</p>
  <ul class="guides">{guides}</ul>
  <p class="note">Digital PDFs, emailed with your order</p>
  <p class="price">3 bottles &middot; $59.98 &middot; about $0.67 a day</p>
  <button class="cta" type="button">Claim My Gifts {ARROW}</button>
</section>
"""
    js = """
(function(){
  var d=document, h=d.documentElement, AUTO_GIFT_MS=%d, touched=false, timer=null;
  var COLORS=['#F5B400','#E31C23','#1A1A1A','#FFF1C9','#ff7aa2'];
  function burst(){
    if(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches){return}
    var host=d.querySelector('.confetti'), g=d.querySelector('.gift').getBoundingClientRect(),
        s=d.querySelector('.stage').getBoundingClientRect(), cx=g.left-s.left+g.width/2, cy=g.top-s.top+g.height*.35;
    host.innerHTML='';
    for(var i=0;i<46;i++){
      var p=d.createElement('i'), a=Math.random()*Math.PI*2, r=60+Math.random()*s.width*.55;
      p.style.left=cx+'px'; p.style.top=cy+'px'; p.style.background=COLORS[i%%COLORS.length];
      p.style.setProperty('--x',Math.cos(a)*r+'px'); p.style.setProperty('--y',(Math.sin(a)*r+s.height*.25)+'px');
      p.style.setProperty('--r',(Math.random()*720-360)+'deg'); p.style.animationDelay=(Math.random()*.12)+'s';
      host.appendChild(p);
    }
    setTimeout(function(){host.innerHTML=''},1900);
  }
  function openGift(auto){
    if(h.classList.contains('gift-open')){return}
    clearTimeout(timer);
    window.hsxLockUntil=Date.now()+450;          // no accidental click-out as the sheet slides in
    h.classList.add('gift-open'); burst();
    d.querySelector('.sheet').setAttribute('aria-hidden','false');
    h.setAttribute('data-gift', auto?'auto':'tap');
  }
  function closeGift(){
    h.classList.remove('gift-open');
    d.querySelector('.sheet').setAttribute('aria-hidden','true');
  }
  d.addEventListener('click',function(e){
    touched=true; clearTimeout(timer);
    if(e.target.closest('.gift')){e.preventDefault();openGift(false)}
    else if(e.target.closest('.sheet .x')){e.preventDefault();closeGift()}
  },true);
  function arm(){ if(AUTO_GIFT_MS>0&&!touched){timer=setTimeout(function(){if(!touched){openGift(true)}},AUTO_GIFT_MS)} }
  if(window.hsxEndcard.isReady()){arm()}else{d.addEventListener('hsx:ready',arm)}
  window.hsxGift={open:openGift,close:closeGift};
})();
""" % AUTO_GIFT_MS
    return {
        "id": "01",
        "slug": "kiss-distance",
        "title": "Kissable breath in 10 seconds a day",
        "css": css,
        "body": body,
        "js": js,
    }


CARDS = {"01": card_01}


def render(c: dict) -> str:
    return page(card_id=c["id"], slug=c["slug"], title=c["title"], css=c["css"],
                body=c["body"], js=c.get("js", ""))


def build(card_id: str) -> Path:
    c = CARDS[card_id]()
    out_dir = HERE / f"{c['id']}-{c['slug']}"
    out_dir.mkdir(exist_ok=True)
    html = render(c)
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
