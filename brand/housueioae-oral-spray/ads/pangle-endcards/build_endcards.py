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


def page(*, card_id: str, slug: str, title: str, css: str, body: str, js: str = "", stills: str = "base") -> str:
    tokens = ";".join(f"--{k}:{v}" for k, v in TOKENS.items())
    url = landing_url(card_id, slug)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover">
<meta name="ad.size" content="width=640,height=1138">
<meta name="hsx:stills" content="{stills}">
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
<section class="sheet" data-parked aria-label="Your free gifts" aria-hidden="true">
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
  window.hsxReveal=function(){openGift(false)};
})();
""" % AUTO_GIFT_MS
    return {
        "id": "01",
        "slug": "kiss-distance",
        "bundle": 3,
        "stills": "base,reveal:gifts",
        "title": "Kissable breath in 10 seconds a day",
        "css": css,
        "body": body,
        "js": js,
    }


# ---------------------------------------------------------------- card 02
AUTO_SPIN_MS = 0      # 0 = the player spins (owner: "like a game, when I click"); >0 = auto-spin after ms
NUDGE_MS = 3500       # no tap yet: the wheel starts wobbling and the hand presses harder
NUDGE_SPRAY_MS = 2600  # card 03: no tap yet -> the bottle wiggles and the hand presses the pump
SPIN_MS = 2600        # main spin; + 0.28 s wind-back + 0.36 s settle, prize card 0.65 s after landing

# Every segment is a real offer anyone can pick on the store today, so "every
# spin wins" is true. The wheel always lands on segment 0, the 5-bottle bundle.
WHEEL = [
    ("2 FREE", "bottles", "#E31C23", "#fff"),       # Buy 3, Get 2 Free (5 bottles)  <- the win
    ("20% OFF", "subscribe", "#FFF8E8", "#1A1A1A"),  # Subscribe & save 20%
    ("FREE", "guide", "#1A1A1A", "#F5B400"),         # No-Fight Spray Method, every order
    ("1 FREE", "bottle", "#F5B400", "#1A1A1A"),      # Buy 2, Get 1 Free (3 bottles)
    ("3 FREE", "guides", "#FFF8E8", "#1A1A1A"),      # 3 and 5 bottles
    ("MYSTERY", "gift", "#1A1A1A", "#F5B400"),       # 5 bottles
]


def wheel_svg() -> str:
    import math
    segs = []
    r = 88
    for k, (big, small, bg, fg) in enumerate(WHEEL):
        a0, a1 = math.radians(k * 60 - 90), math.radians(k * 60 - 30)
        x0, y0, x1, y1 = r * math.cos(a0), r * math.sin(a0), r * math.cos(a1), r * math.sin(a1)
        size = 13 if len(big) <= 6 else 11.2
        segs.append(
            f'<path d="M0 0L{x0:.2f} {y0:.2f}A{r} {r} 0 0 1 {x1:.2f} {y1:.2f}Z" fill="{bg}" stroke="#1A1A1A" stroke-width="2.4"/>'
            f'<g transform="rotate({k * 60 + 30})" fill="{fg}" text-anchor="middle" font-family="Poppins,system-ui,sans-serif">'
            f'<text y="-55" font-size="{size}" font-weight="800" letter-spacing="-.3">{big}</text>'
            f'<text y="-42" font-size="8.6" font-weight="600">{small}</text></g>')
    a0, a1 = math.radians(-90), math.radians(-30)
    glow = (f'<path class="win-glow" d="M0 0L{r * math.cos(a0):.2f} {r * math.sin(a0):.2f}'
            f'A{r} {r} 0 0 1 {r * math.cos(a1):.2f} {r * math.sin(a1):.2f}Z" fill="#fff"/>')
    return ('<svg class="wheel-face" viewBox="-100 -100 200 200" aria-hidden="true">'
            + "".join(segs) + glow + '<circle r="88" fill="none" stroke="#1A1A1A" stroke-width="3"/></svg>')


def wheel_ring_svg() -> str:
    import math
    bulbs = "".join(
        f'<circle class="bulb b{i % 2}" cx="{94 * math.cos(math.radians(i * 20)):.2f}" '
        f'cy="{94 * math.sin(math.radians(i * 20)):.2f}" r="3.1"/>' for i in range(18))
    return ('<svg class="wheel-ring" viewBox="-100 -100 200 200" aria-hidden="true">'
            '<circle r="99" fill="#1A1A1A"/><circle r="90.5" fill="#fff"/>' + bulbs + "</svg>")


def card_02() -> dict:
    """No brush, no fight, and a wheel that always wins.

    Format: spin-to-win, after the owner's reference end card (2freetea_v3):
    logo drops in, an idling prize wheel with a SPIN hub and a pulsing hand.
    v2 (owner: "make the spin like a game when I click, always win"): the
    player spins it. Tap -> wind-back, a fast blurred 6-turn whip with pin
    ticks and clicks, a suspenseful slow-down, a small overshoot and settle on
    2 FREE bottles every time -> YOU WIN! banner, glowing segment, confetti,
    chime -> the prize card 0.65 s later (the reference waits 2 s). No tap
    after 3.5 s: the wheel wobbles to invite a play (it never auto-spins).

    Offer: the wheel lands on 2 FREE bottles = Buy 3, Get 2 Free, 5 bottles
    $89.97, about $0.60 a day, plus the 3 guides and the mystery gift. Every
    other segment is also a real store offer, and the card says so.
    """
    kit = img_data_uri("hsx-offer-kit-5-bottles.jpg", crop=(0.05, 0.06, 0.95, 0.80), width=560, quality=80)
    css = """
.stage{background:var(--y);justify-content:space-between;align-items:center;text-align:center;
  padding:calc(var(--u)*4.6) calc(var(--u)*5) max(calc(var(--u)*5),env(safe-area-inset-bottom))}
.rays{position:absolute;left:50%;top:52%;width:calc(var(--u)*260);height:calc(var(--u)*260);margin:calc(var(--u)*-130) 0 0 calc(var(--u)*-130);
  background:repeating-conic-gradient(from 0deg,rgba(255,255,255,.22) 0 9deg,transparent 9deg 22.5deg);
  border-radius:50%;animation:hsx-spin 40s linear infinite;pointer-events:none}
.rays:after{content:'';position:absolute;inset:0;border-radius:50%;
  background:radial-gradient(circle,transparent 18%,var(--y) 62%)}
@keyframes hsx-spin{to{transform:rotate(360deg)}}
.top,.mid,.bot{position:relative;z-index:2;width:100%}
.logo{display:inline-block;background:var(--paper);border:calc(var(--u)*.5) solid var(--ink);border-radius:999px;
  padding:calc(var(--u)*1.5) calc(var(--u)*3.6);box-shadow:calc(var(--u)*.8) calc(var(--u)*.8) 0 var(--ink);
  animation:hsx-drop .6s cubic-bezier(.2,1.5,.4,1) both}
.logo svg{display:block;height:calc(var(--u)*5.6);width:auto}
@keyframes hsx-drop{from{transform:translateY(calc(var(--u)*-18));opacity:0}to{transform:none;opacity:1}}
.kicker{display:block;width:max-content;margin:calc(var(--u)*3.4) auto 0;background:var(--ink);color:var(--y);border-radius:999px;
  padding:calc(var(--u)*1.3) calc(var(--u)*3.4);font:800 calc(var(--u)*3.1)/1 'Poppins';letter-spacing:.08em}
h1{font:800 calc(var(--u)*8.8)/1.04 'Poppins';letter-spacing:-.03em;margin-top:calc(var(--u)*2.6);
  animation:hsx-pop .55s .12s cubic-bezier(.2,1.6,.4,1) both}
h1 .won{display:none}
html.is-won h1 .pre{display:none}html.is-won h1 .won{display:inline}
html.is-won h1{animation:hsx-pop .5s cubic-bezier(.2,1.6,.4,1) both}
h1 .won em{color:var(--r)}
.hl-w{background:linear-gradient(transparent 58%,#fff 58%,#fff 92%,transparent 92%);padding:0 .06em}
@keyframes hsx-pop{from{transform:translateY(calc(var(--u)*8)) scale(.9);opacity:0}to{transform:none;opacity:1}}
.mid{flex:1 1 auto;display:flex;flex-direction:column;align-items:center;justify-content:center;min-height:0}
.wheel{position:relative;width:calc(var(--u)*88);height:calc(var(--u)*88);max-height:100%;aspect-ratio:1;flex:none;
  -webkit-tap-highlight-color:transparent;animation:hsx-grow .6s .2s cubic-bezier(.2,1.4,.4,1) both;cursor:pointer}
@keyframes hsx-grow{from{transform:scale(0)}70%{transform:scale(1.05)}to{transform:scale(1)}}
.wheel>.wheel-ring,.wheel-rot,.wheel-face{position:absolute;inset:0;width:100%;height:100%}
.wheel-ring{filter:drop-shadow(calc(var(--u)*1.2) calc(var(--u)*1.4) 0 rgba(26,26,26,.9))}
.bulb{fill:#FFF1C9}.bulb.b0{animation:hsx-bulb .5s steps(1) infinite}.bulb.b1{animation:hsx-bulb .5s .25s steps(1) infinite}
@keyframes hsx-bulb{0%{fill:#FFF1C9}50%{fill:var(--y)}}
html.is-won .bulb{animation-duration:.18s}
.wheel-rot{will-change:transform}
html.is-fast .wheel-face{filter:blur(1.3px)}
html.is-spinning .bulb{animation-duration:.14s}
.win-glow{opacity:0}html.is-won .win-glow{animation:hsx-glowseg .5s ease-in-out 4 alternate both}
@keyframes hsx-glowseg{from{opacity:0}to{opacity:.55}}
html.nudge .wheel{animation:hsx-wobble 1.8s ease-in-out infinite}
@keyframes hsx-wobble{0%,70%,100%{transform:rotate(0)}76%{transform:rotate(-5deg) scale(1.03)}84%{transform:rotate(4deg) scale(1.03)}92%{transform:rotate(-2deg)}}
html.nudge .hand{animation-duration:.7s}
.banner{position:absolute;left:50%;top:50%;z-index:6;transform:translate(-50%,-50%) rotate(-7deg) scale(0);white-space:nowrap;
  background:var(--r);color:#fff;border:calc(var(--u)*.8) solid var(--ink);border-radius:calc(var(--u)*3);pointer-events:none;
  padding:calc(var(--u)*2) calc(var(--u)*6);font:800 calc(var(--u)*9)/1 'Poppins';letter-spacing:-.01em;
  box-shadow:calc(var(--u)*1.2) calc(var(--u)*1.2) 0 var(--ink);text-shadow:0 calc(var(--u)*.5) 0 rgba(0,0,0,.25)}
html.is-won .banner{animation:hsx-stamp .55s cubic-bezier(.2,1.8,.4,1) forwards}
@keyframes hsx-stamp{0%{transform:translate(-50%,-50%) rotate(-20deg) scale(2.4);opacity:0}100%{transform:translate(-50%,-50%) rotate(-7deg) scale(1);opacity:1}}
html.is-still.is-won .banner{transform:translate(-50%,-50%) rotate(-7deg) scale(1)}
.wheel-pin{position:absolute;left:50%;top:calc(var(--u)*-3.2);width:calc(var(--u)*11);height:calc(var(--u)*13.5);margin-left:calc(var(--u)*-5.5);
  z-index:3;transform-origin:50% 30%}
.wheel-pin.tick{animation:hsx-tick .12s ease-out}
@keyframes hsx-tick{50%{transform:rotate(-14deg)}}
.wheel-btn{position:absolute;left:50%;top:50%;width:calc(var(--u)*25);height:calc(var(--u)*25);margin:calc(var(--u)*-12.5) 0 0 calc(var(--u)*-12.5);
  border-radius:50%;border:calc(var(--u)*.8) solid var(--ink);background:var(--ink);color:var(--y);z-index:4;cursor:pointer;
  box-shadow:0 0 0 calc(var(--u)*1.4) var(--y),0 0 0 calc(var(--u)*2.2) var(--ink),0 calc(var(--u)*1.6) calc(var(--u)*3) rgba(0,0,0,.35);
  font:800 calc(var(--u)*5.6)/1 'Poppins';letter-spacing:.02em;display:flex;flex-direction:column;align-items:center;justify-content:center;
  animation:hsx-beat 1.1s ease-in-out infinite;transition:transform .12s}
.wheel-btn .won,.wheel-btn .go{display:none}html.is-won .wheel-btn .won{display:block}html.is-won .wheel-btn .pre{display:none}
html.is-spinning .wheel-btn .go{display:block}html.is-spinning .wheel-btn .pre{display:none}
.wheel-btn small{font:700 calc(var(--u)*2.4)/1 'Poppins';color:#fff;letter-spacing:.1em;margin-top:calc(var(--u)*.8)}
.wheel-btn:active{transform:scale(.9)}
@keyframes hsx-beat{0%,100%{transform:scale(1)}50%{transform:scale(1.07)}}
html.is-spinning .wheel-btn,html.is-won .wheel-btn{animation:none}
.hand{position:absolute;left:55%;top:57%;width:calc(var(--u)*19);height:calc(var(--u)*19);z-index:5;pointer-events:none;
  animation:hsx-press 1.1s ease-in-out infinite}
@keyframes hsx-press{0%,100%{transform:none}50%{transform:translate(calc(var(--u)*-1.6),calc(var(--u)*-1.6)) scale(.86)}}
html.is-spinning .hand,html.is-won .hand,html.is-still .hand{display:none}
.honest{font:600 calc(var(--u)*3)/1.3 'Poppins';margin-top:calc(var(--u)*3.2);color:var(--ink)}
.honest b{font-weight:800}html.is-spinning .honest .play,html.is-won .honest .play{display:none}
.bot .cta{background:#fff}
.bot .facts{font:600 calc(var(--u)*3)/1.4 'Poppins';margin-top:calc(var(--u)*3);color:var(--ink)}
.cta .when-won{display:none}html.is-won .cta .when-won{display:inline}html.is-won .cta .when-pre{display:none}
.confetti{position:absolute;inset:0;pointer-events:none;z-index:8;overflow:hidden}
.confetti i{position:absolute;top:calc(var(--u)*-4);width:calc(var(--u)*2.2);height:calc(var(--u)*1.3);
  animation:hsx-fall var(--d) cubic-bezier(.16,.8,.25,1) var(--w) forwards;opacity:0}
@keyframes hsx-fall{0%{opacity:0;transform:translate(0,0) rotate(0) scale(0)}8%{opacity:1;transform:translate(0,0) scale(1.2)}
  85%{opacity:1}100%{opacity:0;transform:translate(var(--x),var(--y)) rotate(var(--r)) scale(1)}}
.sparkle{position:absolute;width:calc(var(--u)*6);height:calc(var(--u)*6);display:none;z-index:3}
html.is-won .sparkle{display:block;animation:hsx-twinkle 1.2s ease-in-out infinite}
.sparkle.s1{left:calc(var(--u)*6);top:calc(var(--u)*25)}.sparkle.s2{right:calc(var(--u)*7);top:calc(var(--u)*31);animation-delay:.4s}
@keyframes hsx-twinkle{50%{transform:scale(.55) rotate(30deg)}}
/* the prize */
.result{position:absolute;left:0;right:0;bottom:0;z-index:7;background:var(--cream);text-align:left;
  border-top:calc(var(--u)*.7) solid var(--ink);border-radius:calc(var(--u)*7) calc(var(--u)*7) 0 0;
  padding:calc(var(--u)*6.4) calc(var(--u)*5.6) max(calc(var(--u)*5),env(safe-area-inset-bottom));
  box-shadow:0 calc(var(--u)*-3) calc(var(--u)*8) rgba(0,0,0,.25);
  transform:translateY(105%);visibility:hidden;transition:transform .55s cubic-bezier(.2,1.25,.35,1),visibility 0s .55s}
html.is-prize .result{transform:none;visibility:visible;transition:transform .55s cubic-bezier(.2,1.25,.35,1),visibility 0s}
.res-k{position:absolute;top:0;left:50%;transform:translate(-50%,-55%);display:inline-flex;align-items:center;gap:calc(var(--u)*1.6);
  background:var(--r);color:#fff;border:calc(var(--u)*.6) solid var(--ink);border-radius:999px;white-space:nowrap;
  padding:calc(var(--u)*1.4) calc(var(--u)*3.6);font:800 calc(var(--u)*3.4)/1 'Poppins';letter-spacing:.06em;text-transform:uppercase}
.res-k svg{width:calc(var(--u)*4.6);height:calc(var(--u)*4.6)}
.res-row{display:flex;align-items:center;gap:calc(var(--u)*3.4);margin-bottom:calc(var(--u)*4.4)}
.res-row img{width:calc(var(--u)*40);height:auto;aspect-ratio:1080/888;object-fit:cover;flex:none;
  border:calc(var(--u)*.6) solid var(--ink);border-radius:calc(var(--u)*3.6);box-shadow:calc(var(--u)*1) calc(var(--u)*1) 0 var(--ink)}
.res-row strong{display:block;font:800 calc(var(--u)*7)/1.02 'Poppins';letter-spacing:-.02em}
.res-row strong em{color:var(--r)}
.res-row p{font:700 calc(var(--u)*3.6)/1.3 'Poppins';margin-top:calc(var(--u)*1.6)}
.res-row small{display:block;font:500 calc(var(--u)*3.1)/1.35 'Poppins';color:var(--muted);margin-top:calc(var(--u)*.6)}
.res-row .gift-line{color:var(--ink);font-weight:700}
.result .note{text-align:center;font:600 calc(var(--u)*2.9)/1.4 'Poppins';color:var(--muted);margin-top:calc(var(--u)*3)}
"""
    sparkle = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 0l2.6 9.4L24 12l-9.4 2.6L12 24l-2.6-9.4L0 12l9.4-2.6z" '
               'fill="#fff" stroke="#1A1A1A" stroke-width="1.4" stroke-linejoin="round"/></svg>')
    body = f"""
<div class="rays" data-deco aria-hidden="true"></div>
<span class="sparkle s1">{sparkle}</span><span class="sparkle s2">{sparkle}</span>
<header class="top">
  <div class="logo" aria-label="Housueioae">{logo_svg()}</div>
  <span class="kicker">NO BRUSH &middot; NO RINSE &middot; NO FIGHT</span>
  <h1><span class="pre">Spin to unlock your <span class="hl-w">fresh-breath bonus</span></span><span class="won">You won <em>2&nbsp;FREE</em> bottles!</span></h1>
</header>
<div class="mid">
  <div class="wheel" data-noclick data-auto-spin="{AUTO_SPIN_MS}" role="button" aria-label="Spin the wheel">
    {wheel_ring_svg()}
    <div class="wheel-rot" data-deco>{wheel_svg()}</div>
    <svg class="wheel-pin" viewBox="0 0 44 54" aria-hidden="true"><path d="M22 52 5 20a17 17 0 1 1 34 0z" fill="#E31C23" stroke="#1A1A1A" stroke-width="4" stroke-linejoin="round"/><circle cx="22" cy="18" r="6" fill="#fff" stroke="#1A1A1A" stroke-width="3"/></svg>
    <button class="wheel-btn" type="button" data-noclick aria-label="Spin"><span class="pre">SPIN</span><span class="go">&middot;&middot;&middot;</span><span class="won">WON!</span><small class="pre">TAP TO PLAY</small><small class="go">GOOD LUCK</small><small class="won">2 FREE</small></button>
    <div class="banner" aria-hidden="true">YOU WIN!</div>
    <svg class="hand" viewBox="0 0 48 48" aria-hidden="true"><path d="M18 26V9a3.5 3.5 0 0 1 7 0v11l11.5 2.2c2.6.5 4.2 3 3.6 5.5L38 38c-.7 3-3.3 5-6.4 5H24c-2 0-3.9-.9-5.1-2.5L10.6 30a3.3 3.3 0 0 1 5-4.3z" fill="#fff" stroke="#1A1A1A" stroke-width="3" stroke-linejoin="round"/></svg>
  </div>
  <p class="honest"><b class="play">Tap SPIN to play. </b>Every spin wins a real store offer</p>
</div>
<footer class="bot">
  <button class="cta" type="button"><span class="when-pre">Shop Fresh Breath</span><span class="when-won">Claim 2 Free Bottles</span> {ARROW}</button>
  <p class="facts">10 seconds a day &middot; Xylitol-free &middot; Mint fresh</p>
</footer>
<div class="confetti" aria-hidden="true"></div>
<section class="result" data-parked aria-label="Your prize" aria-hidden="true">
  <span class="res-k">{gift_svg()} You unlocked</span>
  <div class="res-row">
    <img src="{kit}" alt="Five Housueioae spray bottles with three free guides and a mystery gift">
    <div>
      <strong>Buy 3, Get <em>2&nbsp;FREE</em></strong>
      <p>5 bottles &middot; $89.97</p>
      <small>About $0.60 a day</small>
      <small class="gift-line">+ 3 free guides + a mystery gift</small>
    </div>
  </div>
  <button class="cta" type="button">Claim My 2 Free Bottles {ARROW}</button>
  <p class="note">Guides and mystery gift are digital, emailed with your order</p>
</section>
"""
    js = """
(function(){
  // A real little game: the player taps, the wheel winds back, whips round,
  // slows down with suspense, overshoots a hair and settles on the prize.
  // It always lands on segment 0 (2 FREE bottles). Driven by requestAnimationFrame,
  // not a CSS transition, so it behaves the same in every ad WebView.
  var d=document, h=d.documentElement, AUTO=%d, SPIN=%d, NUDGE=%d;
  var angle=0, idle=true, spun=false, timer=null, nudger=null, last=0;
  var rot=d.querySelector('.wheel-rot'), pin=d.querySelector('.wheel-pin'), ac=null;
  var COLORS=['#F5B400','#E31C23','#1A1A1A','#ffffff','#ff7aa2','#FFF1C9'];
  var raf=window.requestAnimationFrame||function(f){return setTimeout(function(){f(Date.now())},16)};
  function now(){return (window.performance&&performance.now)?performance.now():Date.now()}
  function set(a){var v='rotate('+a.toFixed(2)+'deg)'; rot.style.webkitTransform=v; rot.style.transform=v}
  function idleLoop(t){ if(!idle){return} if(last){angle=(angle+(t-last)*0.02)%%360} last=t; set(angle); raf(idleLoop) }
  raf(idleLoop);
  function audio(){
    if(!ac){try{ac=new (window.AudioContext||window.webkitAudioContext)()}catch(e){ac=null}}
    if(ac&&ac.state==='suspended'){try{ac.resume()}catch(e){}}
  }
  function beep(f,dur,vol,type){ if(!ac){return} try{ var o=ac.createOscillator(), g=ac.createGain(), n=ac.currentTime;
    o.type=type||'square'; o.frequency.value=f; g.gain.setValueAtTime(vol,n); g.gain.exponentialRampToValueAtTime(.0001,n+dur);
    o.connect(g); g.connect(ac.destination); o.start(n); o.stop(n+dur+.02);}catch(e){} }
  function flick(){ pin.classList.remove('tick'); void pin.offsetWidth; pin.classList.add('tick'); beep(1500,.025,.04) }
  function easeOut(t){return 1-Math.pow(1-t,4)}
  function confetti(){
    if(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches){return}
    var host=d.querySelector('.confetti'), W=host.clientWidth, H=host.clientHeight; host.innerHTML='';
    for(var i=0;i<120;i++){ var p=d.createElement('i');
      p.style.left=((i*37)%%100)+'%%'; p.style.background=COLORS[i%%COLORS.length];
      p.style.borderRadius=(i%%3===0)?'50%%':'2px';
      p.style.setProperty('--x',((i*17)%%120-60)*W/400+'px'); p.style.setProperty('--y',H*(.55+(i%%8)*.07)+'px');
      p.style.setProperty('--r',(i%%2?720:-720)+'deg'); p.style.setProperty('--d',(1.6+(i%%5)*.15)+'s'); p.style.setProperty('--w',((i%%15)*.03)+'s');
      host.appendChild(p) }
    setTimeout(function(){host.innerHTML=''},2800);
  }
  function win(still){
    h.classList.remove('is-spinning'); h.classList.remove('is-fast'); h.classList.add('is-won');
    d.querySelector('.wheel').removeAttribute('data-noclick');       // after the win, the wheel clicks out too
    d.querySelector('.wheel-btn').removeAttribute('data-noclick');
    if(!still){
      confetti();
      [523,659,784,1047].forEach(function(f,i){setTimeout(function(){beep(f,i===3?.32:.12,.08,'triangle')},i*110)});
      try{ if(navigator.vibrate&&h.getAttribute('data-spin')==='tap'){navigator.vibrate([25,40,25])} }catch(e){}
    }
    setTimeout(function(){
      h.classList.add('is-prize');
      d.querySelector('.result').setAttribute('aria-hidden','false');
      window.hsxLockUntil=Date.now()+450;                           // no accidental click-out as the prize rises
    }, still?0:650);
  }
  function spin(auto){
    if(spun){return} spun=true; clearTimeout(timer); clearInterval(nudger); idle=false;
    h.classList.remove('nudge');
    h.setAttribute('data-spin',auto?'auto':'tap'); h.classList.add('is-spinning');
    var still=h.classList.contains('is-still');
    var jitter=still?0:(Math.random()*30-15), target=-30+jitter; // segment 0 (2 FREE bottles) under the pin
    var start=angle, back=start-16;                                 // wind-back
    var delta=((target-back)%%360+360)%%360, end=back+360*6+delta, over=6;
    if(still){ angle=end; set(end); win(true); return }
    var A=280, O=360, t0=now(), prevSeg=Math.floor((((start%%360)+360)%%360)/60);
    (function frame(){
      var t=now()-t0, a;
      if(t<A){ a=start+(back-start)*Math.sin((t/A)*Math.PI/2) }
      else if(t<A+SPIN){ a=back+(end+over-back)*easeOut((t-A)/SPIN) }
      else if(t<A+SPIN+O){ var k=(t-A-SPIN)/O; a=end+over*(1-(1-Math.pow(1-k,2))) }
      else { a=end }
      set(a); angle=a;
      var seg=Math.floor((((a%%360)+360)%%360)/60); if(seg!==prevSeg){flick(); prevSeg=seg}
      if(t>A&&t<A+SPIN*.42){h.classList.add('is-fast')}else{h.classList.remove('is-fast')}
      if(t<A+SPIN+O){raf(frame)} else {angle=end; win(false)}
    })();
  }
  d.addEventListener('click',function(e){
    clearTimeout(timer);
    if(spun){return}
    if(e.target.closest&&e.target.closest('.wheel')){ e.preventDefault(); audio(); spin(false) }
  },true);
  function arm(){
    if(AUTO>0&&!spun){timer=setTimeout(function(){spin(true)},AUTO)}
    if(NUDGE>0){ setTimeout(function(){ if(!spun){h.classList.add('nudge')} },NUDGE) }  // "come on, play"
  }
  if(window.hsxEndcard.isReady()){arm()}else{d.addEventListener('hsx:ready',arm)}
  window.hsxReveal=function(){spin(false)};
})();
""" % (AUTO_SPIN_MS, SPIN_MS, NUDGE_MS)
    return {
        "id": "02",
        "slug": "spin-to-win",
        "title": "Spin to unlock your fresh-breath bonus",
        "bundle": 5,
        "stills": "reveal",
        "css": css,
        "body": body,
        "js": js,
    }


# ---------------------------------------------------------------- card 03
def img_rgba(name: str, *, width: int, quality: int = 86) -> str:
    """Transparent cutout -> lossy WebP with alpha (Android WebView and iOS 14+ show it)."""
    im = Image.open(ASSETS / name).convert("RGBA")
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=quality, method=6)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()


ICON_LEAF = ('<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M6 26C6 13 14 6 27 5c0 13-7 21-19 21z" fill="#3E9B4F" stroke="#1A1A1A" stroke-width="2.4" stroke-linejoin="round"/>'
             '<path d="M8 24c5-6 10-10 15-13" stroke="#1A1A1A" stroke-width="2" fill="none" stroke-linecap="round"/></svg>')
ICON_FLASK = ('<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M12 4h8M13 4v8L6 25a2.4 2.4 0 0 0 2 3.6h16a2.4 2.4 0 0 0 2-3.6l-7-13V4" fill="#fff" stroke="#1A1A1A" stroke-width="2.4" stroke-linejoin="round"/>'
              '<path d="M9 21h14l2.4 4.4a1 1 0 0 1-.9 1.6H7.5a1 1 0 0 1-.9-1.6z" fill="#F5B400"/><circle cx="14" cy="23.6" r="1.3" fill="#1A1A1A"/><circle cx="19" cy="22.6" r="1" fill="#1A1A1A"/></svg>')
ICON_MINT = ('<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M16 28V14" stroke="#1A1A1A" stroke-width="2.2" stroke-linecap="round"/>'
             '<path d="M16 15C10 15 6 11 6 5c6 0 10 4 10 10zM16 15c6 0 10-4 10-10-6 0-10 4-10 10z" fill="#5CC08A" stroke="#1A1A1A" stroke-width="2.2" stroke-linejoin="round"/>'
             '<path d="M16 23c-4 0-7-2-8-6 4 0 7 2 8 6zM16 23c4 0 7-2 8-6-4 0-7 2-8 6z" fill="#8FDDB0" stroke="#1A1A1A" stroke-width="2" stroke-linejoin="round"/></svg>')
ICON_LOCK = ('<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="4.5" y="10.5" width="15" height="10" rx="2.5" fill="#F5B400" stroke="#1A1A1A" stroke-width="2"/>'
             '<path d="M8 10.5V8a4 4 0 0 1 8 0v2.5" fill="none" stroke="#1A1A1A" stroke-width="2"/></svg>')

INGREDIENTS = [  # straight from the label / content.py ingredient section
    (ICON_LEAF, "Green tea", "polyphenols"),
    (ICON_FLASK, "Lactobacillus", "ferment"),
    (ICON_MINT, "Fresh mint", "menthol"),
]


def card_03() -> dict:
    """The product, hands on. Tap the bottle to spray it.

    Owner's brief: "product and offer, with interactive animation of the
    product and the CTA". Dark ink stage, yellow spotlight, the real pack
    (cut out of the store photo). Every tap presses the pump, puffs a mint
    mist with a soft "psst", shrinks the bad-breath cloud and reveals one
    ingredient. After 3 sprays the cloud is gone, "Kissable!" pops, and the
    bonus in the offer card unlocks: the free No-Fight Spray Method guide
    (included with every order). The offer (1 bottle, $29.99) and the CTA are
    on screen from the first frame, so the card sells even if nobody plays.
    The CTA is alive too: a mini bottle inside it puffs mist, and it squashes
    when pressed. It never auto-plays (owner: the player plays).
    """
    head = img_rgba("cut-bottle-head.png", width=240)
    body = img_rgba("cut-bottle-body.png", width=240)
    carton = img_rgba("cut-carton.png", width=300)
    cover = img_data_uri("bonus-no-fight-spray-method.png", crop=(0, 0, 1, .62), width=160, quality=80)
    css = """
.stage{background:var(--ink);color:#fff;padding:calc(var(--u)*4.4) calc(var(--u)*5) max(calc(var(--u)*4.4),env(safe-area-inset-bottom))}
.bg{position:absolute;inset:0;pointer-events:none;
  background:radial-gradient(circle at 50% 44%,rgba(245,180,0,.34) 0,rgba(245,180,0,.12) 30%,transparent 58%),
             radial-gradient(rgba(255,255,255,.07) 1px,transparent 1.4px) 0 0/calc(var(--u)*4) calc(var(--u)*4)}
.top,.scene,.slots,.offer{position:relative;z-index:2}
.top{text-align:center}
.logo{display:inline-block;background:var(--paper);border:calc(var(--u)*.5) solid var(--y);border-radius:999px;
  padding:calc(var(--u)*1.3) calc(var(--u)*3.2);animation:hsx-drop .6s cubic-bezier(.2,1.5,.4,1) both}
.logo svg{display:block;height:calc(var(--u)*5.2);width:auto}
@keyframes hsx-drop{from{transform:translateY(calc(var(--u)*-16));opacity:0}to{transform:none;opacity:1}}
h1{font:800 calc(var(--u)*8.2)/1.04 'Poppins';letter-spacing:-.03em;margin-top:calc(var(--u)*2.8);
  animation:hsx-pop .55s .1s cubic-bezier(.2,1.6,.4,1) both}
h1 em{color:var(--ink);background:var(--y);border-radius:calc(var(--u)*1.6);padding:0 calc(var(--u)*1.6);
  -webkit-box-decoration-break:clone;box-decoration-break:clone}
.sub{font:600 calc(var(--u)*3.4)/1.3 'Poppins';color:#d9d2c3;margin-top:calc(var(--u)*1.8)}
.won{display:none}html.is-won .won{display:inline}html.is-won .pre{display:none}
html.is-won h1{animation:hsx-pop .5s cubic-bezier(.2,1.6,.4,1) both}
@keyframes hsx-pop{from{transform:translateY(calc(var(--u)*6)) scale(.92);opacity:0}to{transform:none;opacity:1}}
/* the product scene */
.scene{flex:1 1 auto;min-height:calc(var(--u)*52);margin:calc(var(--u)*1) calc(var(--u)*-5) 0;cursor:pointer;-webkit-tap-highlight-color:transparent}
.spot{position:absolute;left:50%;bottom:4%;width:calc(var(--u)*78);height:calc(var(--u)*14);margin-left:calc(var(--u)*-39);
  border-radius:50%;background:radial-gradient(closest-side,rgba(245,180,0,.55),rgba(245,180,0,0));pointer-events:none}
.carton{position:absolute;bottom:6%;left:57%;height:72%;width:auto;filter:drop-shadow(0 calc(var(--u)*1.6) calc(var(--u)*2) rgba(0,0,0,.45));
  animation:hsx-in-r .6s .25s cubic-bezier(.2,1.3,.4,1) both;pointer-events:none}
.bottle{position:absolute;bottom:5%;left:32%;height:88%;aspect-ratio:312/951;
  filter:drop-shadow(0 calc(var(--u)*1.6) calc(var(--u)*2.4) rgba(0,0,0,.5));animation:hsx-in-l .6s .15s cubic-bezier(.2,1.3,.4,1) both;
  transform-origin:50% 100%}
.bottle img{position:absolute;left:0;width:100%;height:auto;pointer-events:none}
.bottle .body{top:21.14%;z-index:1}.bottle .head{top:0;z-index:2;transition:transform .09s ease-out}
html.pressing .bottle .head{transform:translateY(7%)}
html.pressing .bottle{transform:scale(.985,.975)}
html.nudge:not(.is-won) .bottle{animation:hsx-wiggle 1.6s ease-in-out infinite}
@keyframes hsx-wiggle{0%,66%,100%{transform:rotate(0)}72%{transform:rotate(-3deg)}80%{transform:rotate(3deg)}88%{transform:rotate(-1.5deg)}}
@keyframes hsx-in-l{from{transform:translateX(calc(var(--u)*-30)) rotate(-8deg);opacity:0}to{transform:none;opacity:1}}
@keyframes hsx-in-r{from{transform:translateX(calc(var(--u)*30)) rotate(8deg);opacity:0}to{transform:none;opacity:1}}
.mist{position:absolute;left:50%;top:6.7%;width:0;height:0;z-index:4}
.mist i{position:absolute;left:0;top:0;border-radius:50%;background:radial-gradient(circle,#fff 0,rgba(220,255,236,.85) 45%,rgba(220,255,236,0) 72%);
  animation:hsx-mist var(--d) ease-out forwards;opacity:0}
@keyframes hsx-mist{0%{opacity:.95;transform:translate(-50%,-50%) scale(.3)}100%{opacity:0;transform:translate(calc(-50% + var(--x)),calc(-50% + var(--y))) scale(1.6)}}
.mist b{position:absolute;left:0;top:0;width:calc(var(--u)*44);height:calc(var(--u)*22);transform-origin:0 50%;
  transform:translate(0,-50%) rotate(195deg);background:radial-gradient(ellipse at 0 50%,rgba(255,255,255,.75),rgba(200,255,225,.25) 45%,transparent 72%);
  animation:hsx-cone .45s ease-out forwards;opacity:0}
@keyframes hsx-cone{0%{opacity:.9}100%{opacity:0;transform:translate(0,-50%) rotate(195deg) scale(1.35,1.6)}}
.cloud{position:absolute;left:4%;top:4%;width:calc(var(--u)*34);z-index:3;transform-origin:70% 60%;
  transition:transform .35s cubic-bezier(.2,1.6,.4,1),opacity .35s;pointer-events:none}
.cloud svg{width:100%;height:auto;display:block;animation:hsx-float 2.6s ease-in-out infinite}
.cloud span{position:absolute;left:50%;bottom:-8%;transform:translateX(-50%);white-space:nowrap;background:#fff;color:var(--ink);
  border:calc(var(--u)*.4) solid var(--ink);border-radius:999px;padding:calc(var(--u)*.8) calc(var(--u)*2.2);font:800 calc(var(--u)*2.8)/1 'Poppins'}
@keyframes hsx-float{0%,100%{transform:translateY(0)}50%{transform:translateY(calc(var(--u)*-1.6))}}
html[data-sprays="1"] .cloud{transform:scale(.74) translateX(-8%)}
html[data-sprays="2"] .cloud{transform:scale(.46) translateX(-16%)}
html.is-won .cloud{transform:scale(0) rotate(-30deg);opacity:0}
.cloud.hit svg{animation:hsx-hit .3s ease-out}
@keyframes hsx-hit{30%{transform:translateX(calc(var(--u)*-2)) rotate(-6deg)}}
.fresh{position:absolute;left:3%;top:4%;z-index:3;transform:scale(0) rotate(-12deg);pointer-events:none}
.fresh b{display:block;background:var(--y);color:var(--ink);border:calc(var(--u)*.6) solid #fff;border-radius:calc(var(--u)*3);
  padding:calc(var(--u)*2) calc(var(--u)*3.6);font:800 calc(var(--u)*6.4)/1 'Poppins';letter-spacing:-.02em;
  box-shadow:0 calc(var(--u)*1.2) calc(var(--u)*3) rgba(0,0,0,.4)}
.fresh small{display:block;margin-top:calc(var(--u)*1.4);text-align:left;padding-left:calc(var(--u)*2);font:700 calc(var(--u)*3)/1.2 'Poppins';color:#fff}
html.is-won .fresh{animation:hsx-stamp .55s cubic-bezier(.2,1.8,.4,1) forwards}
html.is-still.is-won .fresh{transform:rotate(-8deg)}
@keyframes hsx-stamp{0%{transform:scale(2.2) rotate(-24deg);opacity:0}100%{transform:scale(1) rotate(-8deg);opacity:1}}
.sparks{position:absolute;inset:0;pointer-events:none;z-index:5}
.sparks i{position:absolute;width:calc(var(--u)*4);height:calc(var(--u)*4);animation:hsx-spark .9s ease-out forwards}
.sparks i svg{width:100%;height:100%}
@keyframes hsx-spark{0%{opacity:0;transform:translate(0,0) scale(.2)}30%{opacity:1}100%{opacity:0;transform:translate(var(--x),var(--y)) scale(1.1) rotate(90deg)}}
.taps{position:absolute;right:6%;top:8%;z-index:3;text-align:center;font:800 calc(var(--u)*3)/1 'Poppins';color:var(--y);pointer-events:none}
.taps span{display:flex;gap:calc(var(--u)*1.4);justify-content:center;margin-top:calc(var(--u)*1.4)}
.taps i{width:calc(var(--u)*3.2);height:calc(var(--u)*3.2);border-radius:50%;border:calc(var(--u)*.5) solid var(--y);transition:background .2s,transform .2s}
html[data-sprays="1"] .taps i:nth-child(1),html[data-sprays="2"] .taps i:nth-child(-n+2),html.is-won .taps i{background:var(--y);transform:scale(1.15)}
html.is-won .taps{opacity:0}
.hand{position:absolute;left:44%;top:3%;width:calc(var(--u)*15);height:calc(var(--u)*15);z-index:6;pointer-events:none;opacity:0;
  animation:hsx-press 1.1s ease-in-out 1.1s infinite}
@keyframes hsx-press{0%{opacity:0;transform:translate(calc(var(--u)*3),calc(var(--u)*3))}25%{opacity:1;transform:none}45%{transform:translate(calc(var(--u)*-1),calc(var(--u)*-1)) scale(.86)}65%{transform:none;opacity:1}100%{opacity:0}}
html.played .hand{display:none}html.nudge.played:not(.is-won) .hand{display:block}html.is-won .hand,html.is-still .hand{display:none}
/* ingredient slots */
.slots{display:grid;grid-template-columns:repeat(3,1fr);gap:calc(var(--u)*2.4);margin:calc(var(--u)*1.4) 0 calc(var(--u)*3.4)}
.slots li{list-style:none;position:relative;height:calc(var(--u)*17);perspective:calc(var(--u)*60)}
.slots .face{position:absolute;inset:0;border-radius:calc(var(--u)*3);display:flex;flex-direction:column;align-items:center;justify-content:center;
  text-align:center;-webkit-backface-visibility:hidden;backface-visibility:hidden;transition:transform .5s cubic-bezier(.2,1.4,.4,1)}
.slots .lock{background:#2b2926;border:calc(var(--u)*.4) dashed #6b655b;color:#a49d90;font:700 calc(var(--u)*2.7)/1.2 'Poppins'}
.slots .lock b{display:block;font:800 calc(var(--u)*6)/1 'Poppins';color:#6b655b;margin-bottom:calc(var(--u)*.6)}
.slots .open{background:var(--cream);color:var(--ink);border:calc(var(--u)*.5) solid var(--y);transform:rotateY(180deg)}
.slots .open svg{width:calc(var(--u)*7);height:calc(var(--u)*7);margin-bottom:calc(var(--u)*.6)}
.slots .open strong{font:800 calc(var(--u)*3.1)/1.1 'Poppins'}
.slots .open small{font:600 calc(var(--u)*2.5)/1.2 'Poppins';color:var(--muted)}
.slots li.on .lock{transform:rotateY(-180deg)}.slots li.on .open{transform:none}
/* offer + CTA */
.offer-card{position:relative;background:#fff;color:var(--ink);border:calc(var(--u)*.6) solid var(--y);border-radius:calc(var(--u)*4);
  padding:calc(var(--u)*3) calc(var(--u)*3.6) calc(var(--u)*2.6);margin-bottom:calc(var(--u)*3.6)}
.offer-card .tag{position:absolute;top:0;left:calc(var(--u)*4);transform:translateY(-55%);background:var(--y);color:var(--ink);
  border-radius:999px;padding:calc(var(--u)*1) calc(var(--u)*2.8);font:800 calc(var(--u)*2.8)/1 'Poppins';letter-spacing:.06em;text-transform:uppercase}
.o-row{display:flex;align-items:baseline;justify-content:space-between;gap:calc(var(--u)*2)}
.o-row strong{font:800 calc(var(--u)*6)/1.05 'Poppins';letter-spacing:-.02em}
.o-row .price{font:800 calc(var(--u)*7.4)/1 'Poppins';color:var(--r);letter-spacing:-.02em}
.offer-card small{display:block;font:600 calc(var(--u)*3)/1.35 'Poppins';color:var(--muted);margin-top:calc(var(--u)*.8)}
.bonus{display:flex;align-items:center;gap:calc(var(--u)*2.2);margin-top:calc(var(--u)*2);padding-top:calc(var(--u)*2);
  border-top:calc(var(--u)*.4) dashed #e4dccb;min-height:calc(var(--u)*11)}
.bonus .ic{flex:none;width:calc(var(--u)*9);height:calc(var(--u)*9);display:flex;align-items:center;justify-content:center}
.bonus .ic svg{width:calc(var(--u)*6.4);height:calc(var(--u)*6.4)}
.bonus .ic img{width:100%;height:100%;object-fit:cover;object-position:top;border:calc(var(--u)*.4) solid var(--ink);border-radius:calc(var(--u)*1.6)}
.bonus p{font:700 calc(var(--u)*3.2)/1.25 'Poppins'}
.bonus p em{color:var(--r)}
.bonus .b-won{display:none}html.is-won .bonus .b-won{display:flex}html.is-won .bonus .b-pre{display:none}
html.is-won .bonus{animation:hsx-pop .45s cubic-bezier(.2,1.6,.4,1) both}
.bonus>span{display:flex;align-items:center;gap:calc(var(--u)*2.2);width:100%}
.cta{position:relative;overflow:hidden}
.cta:after{content:'';position:absolute;top:-20%;bottom:-20%;width:28%;left:-40%;transform:skewX(-20deg);
  background:linear-gradient(90deg,transparent,rgba(255,255,255,.75),transparent);animation:hsx-shine 2.6s ease-in-out 1.2s infinite}
@keyframes hsx-shine{0%{left:-40%}35%,100%{left:120%}}
.cta .mini{position:relative;flex:none;width:calc(var(--u)*5.4);height:calc(var(--u)*8.4)}
.cta .mini svg{width:100%;height:100%}
.cta .mini i{position:absolute;left:8%;top:6%;width:calc(var(--u)*1.3);height:calc(var(--u)*1.3);border-radius:50%;background:#fff;
  border:1px solid rgba(26,26,26,.25);opacity:0;animation:hsx-puff 2s ease-out infinite}
.cta .mini i:nth-child(2){animation-delay:.08s;--py:calc(var(--u)*-2)}.cta .mini i:nth-child(3){animation-delay:.16s;--py:calc(var(--u)*1.2)}
@keyframes hsx-puff{0%,55%{opacity:0;transform:translate(0,0) scale(.4)}62%{opacity:1}100%{opacity:0;transform:translate(calc(var(--u)*-5),var(--py,calc(var(--u)*-.6))) scale(1.4)}}
.cta .when-won{display:none}html.is-won .cta .when-won{display:inline}html.is-won .cta .when-pre{display:none}
html.is-won .offer .cta{animation:hsx-bounce .6s cubic-bezier(.2,1.8,.4,1),hsx-pulse 2.2s ease-in-out .8s infinite}
@keyframes hsx-bounce{0%{transform:scale(.9)}60%{transform:scale(1.06)}100%{transform:scale(1)}}
.facts{text-align:center;font:600 calc(var(--u)*2.9)/1.4 'Poppins';color:#bdb5a6;margin-top:calc(var(--u)*2.8)}
"""
    slots = "".join(
        f'<li><div class="face lock"><b>?</b>Spray {i + 1}</div>'
        f'<div class="face open">{icon}<strong>{name}</strong><small>{sub}</small></div></li>'
        for i, (icon, name, sub) in enumerate(INGREDIENTS))
    cloud = ('<svg viewBox="0 0 120 80" aria-hidden="true">'
             '<path d="M24 66c-12 0-18-8-16-17 2-8 9-11 15-10 1-11 11-19 23-17 5-9 17-13 27-8 8 4 12 11 12 18 11 0 19 8 18 18 0 9-8 16-17 16z" '
             'fill="#9DBE3C" stroke="#1A1A1A" stroke-width="3.6" stroke-linejoin="round"/>'
             '<path d="M40 44c3-3 6 3 9 0M62 40c3-3 6 3 9 0" stroke="#1A1A1A" stroke-width="3" fill="none" stroke-linecap="round"/>'
             '<path d="M50 56c4-3 10-3 14 0" stroke="#1A1A1A" stroke-width="3" fill="none" stroke-linecap="round"/>'
             '<path d="M30 14c-4-4 4-6 0-10M98 22c4-4-4-6 0-10M110 46c5-1 3-7 8-8" stroke="#9DBE3C" stroke-width="3" fill="none" stroke-linecap="round"/></svg>')
    mini = ('<svg viewBox="0 0 22 34" aria-hidden="true"><rect x="5" y="1.5" width="12" height="9" rx="2" fill="#fff" stroke="#1A1A1A" stroke-width="2"/>'
            '<rect x="3" y="10.5" width="16" height="4" rx="1" fill="#fff" stroke="#1A1A1A" stroke-width="2"/>'
            '<rect x="2" y="14.5" width="18" height="18" rx="4" fill="#F5B400" stroke="#1A1A1A" stroke-width="2"/>'
            '<rect x="6" y="19" width="10" height="8" rx="2" fill="#fff"/></svg>')
    body_html = f"""
<div class="bg" data-deco aria-hidden="true"></div>
<header class="top">
  <div class="logo" aria-label="Housueioae">{logo_svg()}</div>
  <h1><span class="pre">Tap the bottle.<br><em>Spray</em> the stink away.</span><span class="won">Kissable breath in <em>10&nbsp;seconds.</em></span></h1>
  <p class="sub"><span class="pre">3 sprays show you what's inside</span><span class="won">No brush. No rinse. No fight.</span></p>
</header>
<div class="scene" data-noclick role="button" aria-label="Tap the bottle to spray">
  <div class="spot" aria-hidden="true"></div>
  <img class="carton" src="{carton}" alt="">
  <div class="bottle">
    <img class="body" src="{body}" alt="Housueioae Pet Tooth Cleaning Spray, 100 ml">
    <img class="head" src="{head}" alt="">
    <div class="mist" aria-hidden="true"></div>
  </div>
  <div class="cloud" aria-hidden="true">{cloud}<span>Bad breath</span></div>
  <div class="fresh" aria-hidden="true"><b>Kissable!</b><small>Fresh mint breath</small></div>
  <div class="taps" aria-hidden="true">TAP 3&times;<span><i></i><i></i><i></i></span></div>
  <div class="sparks" aria-hidden="true"></div>
  <svg class="hand" viewBox="0 0 48 48" aria-hidden="true"><path d="M18 26V9a3.5 3.5 0 0 1 7 0v11l11.5 2.2c2.6.5 4.2 3 3.6 5.5L38 38c-.7 3-3.3 5-6.4 5H24c-2 0-3.9-.9-5.1-2.5L10.6 30a3.3 3.3 0 0 1 5-4.3z" fill="#fff" stroke="#1A1A1A" stroke-width="3" stroke-linejoin="round"/></svg>
</div>
<ul class="slots" aria-label="What's inside">{slots}</ul>
<section class="offer">
  <div class="offer-card">
    <span class="tag">Start today</span>
    <div class="o-row"><strong>1 bottle</strong><b class="price">$29.99</b></div>
    <small>100 ml &asymp; 30 days &middot; about $1.00 a day</small>
    <div class="bonus">
      <span class="b-pre"><span class="ic">{ICON_LOCK}</span><p>Spray 3&times; to reveal your bonus</p></span>
      <span class="b-won"><span class="ic"><img src="{cover}" alt="Cover of The No-Fight Spray Method"></span><p><em>FREE</em> guide included: The No-Fight Spray Method</p></span>
    </div>
  </div>
  <button class="cta" type="button"><span class="mini" aria-hidden="true">{mini}<i></i><i></i><i></i></span><span class="when-pre">Get My Bottle</span><span class="when-won">Get It + Free Guide</span> {ARROW}</button>
  <p class="facts">Xylitol-free &middot; Guide is a PDF, emailed with your order</p>
</section>
"""
    js = """
(function(){
  var d=document, h=d.documentElement, n=0, last=0, ac=null, idleT=null, NUDGE=%d;
  var mist=d.querySelector('.mist'), cloud=d.querySelector('.cloud'), sparks=d.querySelector('.sparks'), slots=d.querySelectorAll('.slots li');
  var STAR='<svg viewBox="0 0 24 24"><path d="M12 0l2.6 9.4L24 12l-9.4 2.6L12 24l-2.6-9.4L0 12l9.4-2.6z" fill="#F5B400" stroke="#fff" stroke-width="1.2"/></svg>';
  function calm(){return h.classList.contains('is-still')||(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches)}
  function audio(){ if(!ac){try{ac=new (window.AudioContext||window.webkitAudioContext)()}catch(e){ac=null}} if(ac&&ac.state==='suspended'){try{ac.resume()}catch(e){}} }
  function psst(){ if(!ac){return} try{ var len=ac.sampleRate*.28, buf=ac.createBuffer(1,len,ac.sampleRate), ch=buf.getChannelData(0);
      for(var i=0;i<len;i++){ch[i]=(Math.random()*2-1)*Math.pow(1-i/len,2.2)}
      var src=ac.createBufferSource(), f=ac.createBiquadFilter(), g=ac.createGain(); src.buffer=buf; f.type='bandpass'; f.frequency.value=4200; f.Q.value=.7;
      g.gain.value=.12; src.connect(f); f.connect(g); g.connect(ac.destination); src.start() }catch(e){} }
  function chime(){ if(!ac){return} [784,988,1319].forEach(function(fr,i){ setTimeout(function(){ try{ var o=ac.createOscillator(), g=ac.createGain(), t=ac.currentTime;
      o.type='triangle'; o.frequency.value=fr; g.gain.setValueAtTime(.07,t); g.gain.exponentialRampToValueAtTime(.0001,t+.3); o.connect(g); g.connect(ac.destination); o.start(t); o.stop(t+.32) }catch(e){} },i*90) }) }
  function puff(){
    if(calm()){return}
    var cone=d.createElement('b'); mist.appendChild(cone); setTimeout(function(){cone.remove()},500);
    var U=d.querySelector('.stage').clientWidth/100;
    for(var i=0;i<32;i++){ var p=d.createElement('i'), a=(197+(Math.random()*46-23))*Math.PI/180, r=U*(14+Math.random()*30), s=U*(1.8+Math.random()*4.4);
      p.style.width=s+'px'; p.style.height=s+'px'; p.style.setProperty('--x',Math.cos(a)*r+'px'); p.style.setProperty('--y',Math.sin(a)*r+'px');
      p.style.setProperty('--d',(.45+Math.random()*.45)+'s'); p.style.animationDelay=(Math.random()*.08)+'s'; mist.appendChild(p);
      (function(q){setTimeout(function(){q.remove()},1000)})(p) }
  }
  function burst(){
    if(calm()){return}
    var c=cloud.getBoundingClientRect(), s=d.querySelector('.scene').getBoundingClientRect(), cx=c.left-s.left+c.width/2, cy=c.top-s.top+c.height/2;
    for(var i=0;i<10;i++){ var p=d.createElement('i'), a=i*36*Math.PI/180, r=40+Math.random()*50; p.innerHTML=STAR;
      p.style.left=cx+'px'; p.style.top=cy+'px'; p.style.setProperty('--x',Math.cos(a)*r+'px'); p.style.setProperty('--y',Math.sin(a)*r+'px'); sparks.appendChild(p);
      (function(q){setTimeout(function(){q.remove()},950)})(p) }
  }
  function done(){
    h.classList.add('is-won'); burst(); chime();
    window.hsxLockUntil=Date.now()+450;                    // the offer card changes: no accidental click-out
    try{ if(navigator.vibrate&&!calm()){navigator.vibrate([20,40,20])} }catch(e){}
  }
  function spray(){
    var t=Date.now(); if(t-last<160){return} last=t;
    n++; h.classList.add('played'); h.classList.remove('nudge'); clearTimeout(idleT);
    h.classList.add('pressing'); setTimeout(function(){h.classList.remove('pressing')},150);
    puff(); psst(); try{ if(navigator.vibrate&&!calm()){navigator.vibrate(12)} }catch(e){}
    if(n<=3){
      h.setAttribute('data-sprays',String(n)); slots[n-1].classList.add('on');
      cloud.classList.remove('hit'); void cloud.offsetWidth; cloud.classList.add('hit');
      if(n===3){ if(calm()){done()} else {setTimeout(done,380)} }
      else { idleT=setTimeout(function(){h.classList.add('nudge')},NUDGE) }
    }
  }
  d.addEventListener('click',function(e){
    if(e.target.closest&&e.target.closest('.scene')){ e.preventDefault(); audio(); spray() }
  },true);
  function arm(){ idleT=setTimeout(function(){ if(!n){h.classList.add('nudge')} },NUDGE) }
  if(window.hsxEndcard.isReady()){arm()}else{d.addEventListener('hsx:ready',arm)}
  window.hsxReveal=function(){ while(n<3){ last=0; spray() } };
})();
""" % NUDGE_SPRAY_MS
    return {
        "id": "03",
        "slug": "tap-to-spray",
        "title": "Tap the bottle. Spray the stink away.",
        "bundle": 1,
        "stills": "reveal",
        "css": css,
        "body": body_html,
        "js": js,
    }


VS_START = 82          # card 04: where the divider rests (% from the left): mostly the brush fight
VS_FINISH_BELOW = 75   # release the divider left of this (or just tap the photo) and the switch completes
VS_FLIPS = (72, 52, 32)  # the scoreboard rows flip from brush to spray as the divider passes these
NUDGE_DRAG_MS = 1400   # no touch yet: the hand demonstrates the drag (a ghost drag that never completes)
VS_STILL = 60          # the main JPG shows the split at this position

SCORE = [  # (row, the brush, the spray): wording from the product page's comparison table
    ("Fight", "Lips clamped, head twisting", "No wrestling match"),
    ("Steps", "Brush + paste, every night", "Lift, spray, praise"),
    ("Time", "A nightly wrestling match", "About 10 seconds"),
]
ICON_X = ('<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10.5" fill="#E31C23" stroke="#1A1A1A" stroke-width="2"/>'
          '<path d="M8.2 8.2l7.6 7.6M15.8 8.2l-7.6 7.6" stroke="#fff" stroke-width="2.8" stroke-linecap="round"/></svg>')
ICON_OK = ('<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10.5" fill="#3E9B4F" stroke="#1A1A1A" stroke-width="2"/>'
           '<path d="M7 12.4l3.4 3.4L17.2 9" fill="none" stroke="#fff" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/></svg>')


def card_04() -> dict:
    """The brush fight vs the 10-second spray. Drag to switch.

    The persona's core pain (the nightly toothbrush wrestling match) against
    the product's promise, as a fight-poster versus slider over the store's
    own photos: a shih tzu shoving the toothbrush away, and a labrador
    calmly getting the spray. Drag the VS divider (or just tap the photo) and
    the scoreboard flips row by row from brush to spray; at the end a
    "FIGHT'S OVER!" stamp lands and the Autopilot toggle switches on.
    The offer is the store's live Subscribe & save plan: 1 bottle $23.99,
    delivered every 30 days, skip or cancel anytime (or $29.99 one time), and
    the free No-Fight Spray Method guide that comes with every order. The
    landing page opens with Subscribe & save already selected, so the click
    lands on the same offer. It never plays by itself: idle, the hand only
    demonstrates the drag.
    """
    brush = img_data_uri("hsx-brushing-fight.jpg", crop=(0, .06, 1, .78), width=720, quality=78)
    spray = img_data_uri("hsx-v4-step-2-spray.jpg", crop=(0, .08, 1, .80), width=720, quality=78)
    cover = img_data_uri("bonus-no-fight-spray-method.png", crop=(0, 0, 1, .62), width=140, quality=80)
    css = """
.stage{background:var(--cream);padding:0 calc(var(--u)*5) max(calc(var(--u)*3.6),env(safe-area-inset-bottom))}
.bg{position:absolute;inset:0;pointer-events:none;
  background:repeating-linear-gradient(-45deg,rgba(245,180,0,.10) 0 calc(var(--u)*2),transparent calc(var(--u)*2) calc(var(--u)*4))}
.top,.vs,.score,.offer{position:relative;z-index:2}
/* fight-poster header */
.top{margin:0 calc(var(--u)*-5);background:var(--ink);color:#fff;text-align:center;
  padding:calc(var(--u)*3.2) calc(var(--u)*5) calc(var(--u)*6.6);clip-path:polygon(0 0,100% 0,100% 88%,50% 100%,0 88%);
  -webkit-clip-path:polygon(0 0,100% 0,100% 88%,50% 100%,0 88%)}
.bar1{display:flex;align-items:center;justify-content:space-between}
.logo{display:inline-block;background:var(--paper);border-radius:999px;padding:calc(var(--u)*1.1) calc(var(--u)*2.8);
  animation:hsx-drop .6s cubic-bezier(.2,1.5,.4,1) both}
.logo svg{display:block;height:calc(var(--u)*4.6);width:auto}
.kick{font:800 calc(var(--u)*2.7)/1 'Poppins';letter-spacing:.14em;text-transform:uppercase;color:var(--y);
  border:calc(var(--u)*.4) solid var(--y);border-radius:999px;padding:calc(var(--u)*1.2) calc(var(--u)*2.2)}
@keyframes hsx-drop{from{transform:translateY(calc(var(--u)*-16));opacity:0}to{transform:none;opacity:1}}
h1{font:800 calc(var(--u)*7.4)/1.02 'Poppins';letter-spacing:-.03em;margin-top:calc(var(--u)*2.4);
  animation:hsx-pop .55s .1s cubic-bezier(.2,1.6,.4,1) both}
h1 em{color:var(--y)}
.sub{font:600 calc(var(--u)*3.2)/1.3 'Poppins';color:#d9d2c3;margin-top:calc(var(--u)*1.3)}
.won{display:none}html.is-won .won{display:inline}html.is-won .pre{display:none}
html.is-won h1{animation:hsx-pop .5s cubic-bezier(.2,1.6,.4,1) both}
@keyframes hsx-pop{from{transform:translateY(calc(var(--u)*6)) scale(.92);opacity:0}to{transform:none;opacity:1}}
/* the versus slider */
.vs{--pos:__START__;flex:1 1 auto;min-height:calc(var(--u)*44);margin-top:calc(var(--u)*-4.4);
  border:calc(var(--u)*.7) solid var(--ink);border-radius:calc(var(--u)*4);overflow:hidden;background:#ddd;
  box-shadow:calc(var(--u)*1.2) calc(var(--u)*1.2) 0 var(--ink);touch-action:none;cursor:ew-resize;
  animation:hsx-rise .5s .15s cubic-bezier(.2,1.3,.4,1) both}
.ly{position:absolute;inset:0}
.ly img{width:100%;height:100%;object-fit:cover;pointer-events:none}
.ly.spray img{object-position:50% 45%}
.ly.brush img{object-position:50% 30%;transform:scaleX(-1)}  /* mirrored: the dog sits on the side the split keeps */
.ly.brush{clip-path:inset(0 calc((100 - var(--pos)) * 1%) 0 0);-webkit-clip-path:inset(0 calc((100 - var(--pos)) * 1%) 0 0)}
.chip{position:absolute;top:calc(var(--u)*2.6);font:800 calc(var(--u)*2.9)/1 'Poppins';letter-spacing:.06em;text-transform:uppercase;
  padding:calc(var(--u)*1.3) calc(var(--u)*2.2);border:calc(var(--u)*.5) solid var(--ink);border-radius:999px;white-space:nowrap}
.brush .chip{left:calc(var(--u)*2.6);background:var(--r);color:#fff}
.spray .chip{right:calc(var(--u)*2.6);background:var(--y);color:var(--ink)}
.divider{position:absolute;top:0;bottom:0;left:calc(var(--pos) * 1%);width:0;z-index:3;pointer-events:none}
.divider:before{content:'';position:absolute;top:0;bottom:0;left:calc(var(--u)*-.7);width:calc(var(--u)*1.4);background:#fff;
  box-shadow:0 0 0 calc(var(--u)*.4) var(--ink)}
.knob{position:absolute;left:0;top:50%;width:calc(var(--u)*14);height:calc(var(--u)*14);margin:calc(var(--u)*-7) 0 0 calc(var(--u)*-7);
  border-radius:50%;background:var(--r);border:calc(var(--u)*.7) solid var(--ink);box-shadow:0 0 0 calc(var(--u)*1.2) var(--y);
  display:flex;align-items:center;justify-content:center;color:#fff;font:800 calc(var(--u)*5)/1 'Poppins';letter-spacing:-.02em;
  animation:hsx-beat 1.4s ease-in-out 1s infinite}
@keyframes hsx-beat{0%,100%{transform:scale(1)}50%{transform:scale(1.08)}}
.drag{position:absolute;left:0;top:50%;transform:translate(calc(-100% - var(--u)*9),-50%);white-space:nowrap;background:#fff;color:var(--ink);
  border:calc(var(--u)*.45) solid var(--ink);border-radius:999px;padding:calc(var(--u)*1.1) calc(var(--u)*2.4);
  font:800 calc(var(--u)*2.8)/1 'Poppins';letter-spacing:.06em}
html.dragging .knob{animation:none;transform:scale(1.12)}
html.played .drag{opacity:0;transition:opacity .2s}
html.is-won .divider{opacity:0;transition:opacity .25s}
.hand{position:absolute;left:calc(var(--pos) * 1% - var(--u)*2);top:calc(50% + var(--u)*1.6);width:calc(var(--u)*13);height:calc(var(--u)*13);
  z-index:4;pointer-events:none;animation:hsx-bob 1.2s ease-in-out infinite}
@keyframes hsx-bob{0%,100%{transform:translate(0,0)}50%{transform:translate(calc(var(--u)*-2.2),calc(var(--u)*-.6))}}
html.played .hand,html.is-won .hand,html.is-still .hand,html.is-still .drag{display:none}
html.nudge:not(.played) .hand{animation:none}
.stamp{position:absolute;left:50%;top:56%;z-index:5;transform:translate(-50%,-50%) scale(0) rotate(-10deg);pointer-events:none;text-align:center;
  background:#fff;color:var(--r);border:calc(var(--u)*.8) solid var(--r);outline:calc(var(--u)*.5) solid #fff;border-radius:calc(var(--u)*2.4);
  padding:calc(var(--u)*1.8) calc(var(--u)*3.6);box-shadow:0 calc(var(--u)*1.2) calc(var(--u)*3) rgba(0,0,0,.35);white-space:nowrap}
.stamp b{display:block;font:800 calc(var(--u)*7.4)/1 'Poppins';letter-spacing:-.02em}
.stamp small{display:block;font:700 calc(var(--u)*2.8)/1.2 'Poppins';color:var(--ink);margin-top:calc(var(--u)*.8)}
html.is-won .stamp{animation:hsx-stamp .55s cubic-bezier(.2,1.8,.4,1) forwards}
html.is-still.is-won .stamp{transform:translate(-50%,-50%) rotate(-8deg)}
@keyframes hsx-stamp{0%{transform:translate(-50%,-50%) scale(2.4) rotate(-26deg);opacity:0}100%{transform:translate(-50%,-50%) scale(1) rotate(-8deg);opacity:1}}
.sparks{position:absolute;inset:0;pointer-events:none;z-index:6}
.sparks i{position:absolute;width:calc(var(--u)*4.4);height:calc(var(--u)*4.4);animation:hsx-spark .9s ease-out forwards}
.sparks i svg{width:100%;height:100%}
@keyframes hsx-spark{0%{opacity:0;transform:translate(0,0) scale(.2)}30%{opacity:1}100%{opacity:0;transform:translate(var(--x),var(--y)) scale(1.1) rotate(90deg)}}
/* the scoreboard */
.score{margin:calc(var(--u)*3.4) 0 calc(var(--u)*2.8);display:grid;gap:calc(var(--u)*1.2)}
.score li{list-style:none;display:grid;grid-template-columns:calc(var(--u)*14) 1fr;align-items:center;gap:calc(var(--u)*2)}
.score .k{font:800 calc(var(--u)*2.7)/1 'Poppins';letter-spacing:.1em;text-transform:uppercase;color:var(--muted);text-align:right}
.score .v{position:relative;height:calc(var(--u)*6.6);perspective:calc(var(--u)*60)}
.score .f{position:absolute;inset:0;display:flex;align-items:center;gap:calc(var(--u)*1.8);padding:0 calc(var(--u)*2.2);
  border-radius:calc(var(--u)*2.2);border:calc(var(--u)*.45) solid var(--ink);font:700 calc(var(--u)*3.2)/1.1 'Poppins';white-space:nowrap;
  -webkit-backface-visibility:hidden;backface-visibility:hidden;transition:transform .45s cubic-bezier(.2,1.4,.4,1)}
.score .f svg{flex:none;width:calc(var(--u)*4.6);height:calc(var(--u)*4.6)}
.score .bad{background:#FBE3E1;color:#7a1a16}
.score .good{background:var(--ys);color:var(--ink);transform:rotateX(180deg)}
.score li.on .bad{transform:rotateX(-180deg)}.score li.on .good{transform:none}
/* the offer ticket */
.ticket{position:relative;background:#fff;border:calc(var(--u)*.6) solid var(--ink);border-radius:calc(var(--u)*3.4);
  box-shadow:calc(var(--u)*1) calc(var(--u)*1) 0 var(--ink);padding:calc(var(--u)*2.4) calc(var(--u)*3.2) calc(var(--u)*2.2);margin-bottom:calc(var(--u)*3.2)}
.t-row{display:flex;align-items:center;justify-content:space-between;gap:calc(var(--u)*2)}
.tag{background:var(--y);color:var(--ink);border-radius:999px;padding:calc(var(--u)*1.1) calc(var(--u)*2.4);
  font:800 calc(var(--u)*2.9)/1 'Poppins';letter-spacing:.02em;white-space:nowrap}
.auto{display:flex;align-items:center;gap:calc(var(--u)*1.4);font:800 calc(var(--u)*2.8)/1 'Poppins'}
.toggle{position:relative;width:calc(var(--u)*11);height:calc(var(--u)*6);border-radius:999px;background:#e4dccb;
  border:calc(var(--u)*.45) solid var(--ink);transition:background .3s}
.toggle:after{content:'';position:absolute;top:calc(var(--u)*.5);left:calc(var(--u)*.5);width:calc(var(--u)*4.1);height:calc(var(--u)*4.1);
  border-radius:50%;background:#fff;border:calc(var(--u)*.45) solid var(--ink);transition:transform .35s cubic-bezier(.2,1.6,.4,1)}
html.is-won .toggle{background:var(--y)}html.is-won .toggle:after{transform:translateX(calc(var(--u)*4.9))}
.auto .st:after{content:'OFF';color:var(--muted)}html.is-won .auto .st:after{content:'ON';color:#3E9B4F}
.price-row{display:flex;align-items:center;gap:calc(var(--u)*1.6);margin-top:calc(var(--u)*1.6)}
.price{font:800 calc(var(--u)*8.4)/1 'Poppins';color:var(--r);letter-spacing:-.03em}
.per{font:700 calc(var(--u)*3.2)/1.2 'Poppins';white-space:nowrap}
.per small{display:block;font:600 calc(var(--u)*2.8)/1.2 'Poppins';color:var(--muted)}
.terms{font:600 calc(var(--u)*2.7)/1.4 'Poppins';color:var(--muted);margin-top:calc(var(--u)*1.4);padding-top:calc(var(--u)*1.3);border-top:calc(var(--u)*.4) dashed #e4dccb}
.terms b{color:var(--ink)}
.bonus{display:flex;align-items:center;gap:calc(var(--u)*1.6);margin-left:auto;max-width:calc(var(--u)*31)}
.bonus img{flex:none;width:calc(var(--u)*7.4);height:calc(var(--u)*7.4);object-fit:cover;object-position:top;
  border:calc(var(--u)*.4) solid var(--ink);border-radius:calc(var(--u)*1.4)}
.bonus p{font:700 calc(var(--u)*2.7)/1.22 'Poppins'}.bonus p em{color:var(--r)}
.cta .when-won{display:none}html.is-won .cta .when-won{display:inline}html.is-won .cta .when-pre{display:none}
html.is-won .offer .cta{animation:hsx-bounce .6s cubic-bezier(.2,1.8,.4,1),hsx-pulse 2.2s ease-in-out .8s infinite}
@keyframes hsx-bounce{0%{transform:scale(.9)}60%{transform:scale(1.06)}100%{transform:scale(1)}}
.facts{text-align:center;font:600 calc(var(--u)*2.8)/1.4 'Poppins';color:var(--muted);margin-top:calc(var(--u)*2.4)}
""".replace("__START__", str(VS_START))
    rows = "".join(
        f'<li><span class="k">{k}</span><span class="v"><span class="f bad">{ICON_X}{bad}</span>'
        f'<span class="f good">{ICON_OK}{good}</span></span></li>'
        for k, bad, good in SCORE)
    body_html = f"""
<div class="bg" data-deco aria-hidden="true"></div>
<header class="top">
  <div class="bar1"><div class="logo" aria-label="Housueioae">{logo_svg()}</div><span class="kick">Brush vs Spray</span></div>
  <h1><span class="pre">Still <em>wrestling</em> a toothbrush every night?</span><span class="won">The brush fight is <em>over.</em></span></h1>
  <p class="sub"><span class="pre">Drag to make the 10-second switch</span><span class="won">Lift, spray, praise. About 10 seconds a day.</span></p>
</header>
<div class="vs" data-noclick role="slider" aria-label="Drag from the brush fight to the spray" aria-valuemin="0" aria-valuemax="100" aria-valuenow="{VS_START}">
  <div class="ly spray"><img src="{spray}" alt="A hand misting Housueioae spray onto a calm labrador's side teeth"><span class="chip">The 10-sec spray</span></div>
  <div class="ly brush"><img src="{brush}" alt="Shih tzu pushing away a toothbrush while its owner kneels on a bathroom floor"><span class="chip">The brush fight</span></div>
  <div class="divider" aria-hidden="true"><span class="knob">VS</span><span class="drag">&larr; DRAG</span></div>
  <svg class="hand" viewBox="0 0 48 48" aria-hidden="true"><path d="M18 26V9a3.5 3.5 0 0 1 7 0v11l11.5 2.2c2.6.5 4.2 3 3.6 5.5L38 38c-.7 3-3.3 5-6.4 5H24c-2 0-3.9-.9-5.1-2.5L10.6 30a3.3 3.3 0 0 1 5-4.3z" fill="#fff" stroke="#1A1A1A" stroke-width="3" stroke-linejoin="round"/></svg>
  <div class="stamp" aria-hidden="true"><b>FIGHT'S OVER!</b><small>No brush. No paste. No rinse.</small></div>
  <div class="sparks" aria-hidden="true"></div>
</div>
<ul class="score" aria-label="The brush versus the spray">{rows}</ul>
<section class="offer">
  <div class="ticket">
    <div class="t-row"><span class="tag">Subscribe &amp; save 20%</span><span class="auto">Autopilot <span class="toggle" aria-hidden="true"></span><span class="st"></span></span></div>
    <div class="price-row"><b class="price">$23.99</b><span class="per">a bottle<small>about $0.80 a day</small></span>
      <span class="bonus"><img src="{cover}" alt="Cover of The No-Fight Spray Method"><p><em>+ FREE</em> guide: No-Fight Spray Method</p></span></div>
    <p class="terms"><b>Delivered every 30 days.</b> Skip or cancel anytime. Or $29.99 one time.</p>
  </div>
  <button class="cta" type="button"><span class="when-pre">Switch &amp; Save 20%</span><span class="when-won">End the Brush Fight</span> {ARROW}</button>
  <p class="facts">Xylitol-free &middot; Guide is a PDF, emailed with your order</p>
</section>
"""
    js = """
(function(){
  var d=document, h=d.documentElement, vs=d.querySelector('.vs'), sparks=d.querySelector('.sparks'), rows=d.querySelectorAll('.score li');
  var START=%(start)d, FINISH=%(finish)d, TH=%(flips)s, NUDGE=%(nudge)d, STILL=%(still)d;
  var pos=START, done=false, touched=false, drag=null, raf=0, ghostT=null, ac=null;
  var STAR='<svg viewBox="0 0 24 24"><path d="M12 0l2.6 9.4L24 12l-9.4 2.6L12 24l-2.6-9.4L0 12l9.4-2.6z" fill="#F5B400" stroke="#fff" stroke-width="1.2"/></svg>';
  function calm(){return h.classList.contains('is-still')||(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches)}
  function audio(){ if(!ac){try{ac=new (window.AudioContext||window.webkitAudioContext)()}catch(e){ac=null}} if(ac&&ac.state==='suspended'){try{ac.resume()}catch(e){}} }
  function tone(fr,dur,vol,type){ if(!ac){return} try{ var o=ac.createOscillator(), g=ac.createGain(), t=ac.currentTime; o.type=type||'triangle'; o.frequency.value=fr;
      g.gain.setValueAtTime(vol,t); g.gain.exponentialRampToValueAtTime(.0001,t+dur); o.connect(g); g.connect(ac.destination); o.start(t); o.stop(t+dur+.02) }catch(e){} }
  function tick(i){ tone(520+i*180,.09,.06,'square'); try{ if(navigator.vibrate&&!calm()){navigator.vibrate(10)} }catch(e){} }
  function chime(){ [659,784,988,1319].forEach(function(fr,i){ setTimeout(function(){tone(fr,.3,.07)},i*90) }) }
  function set(p){
    pos=Math.max(0,Math.min(100,p)); vs.style.setProperty('--pos',pos.toFixed(2)); vs.setAttribute('aria-valuenow',String(Math.round(pos)));
    var n=0;
    for(var i=0;i<rows.length;i++){ var on=done||pos<TH[i]; if(on){n++}
      if(on!==rows[i].classList.contains('on')){ rows[i].classList.toggle('on',on); if(on&&touched&&!done){tick(i)} } }
    h.setAttribute('data-flips',String(n));
  }
  function tween(to,ms,cb){
    cancelAnimationFrame(raf);
    if(calm()||!ms){ set(to); if(cb){cb()} return }
    var from=pos, t0=0;
    raf=requestAnimationFrame(function step(now){ if(!t0){t0=now} var k=Math.min(1,(now-t0)/ms), e=1-Math.pow(1-k,3);
      set(from+(to-from)*e); if(k<1){raf=requestAnimationFrame(step)} else if(cb){cb()} });
  }
  function burst(){
    if(calm()){return}
    var r=vs.getBoundingClientRect(), cx=r.width/2, cy=r.height*.56;
    for(var i=0;i<14;i++){ var p=d.createElement('i'), a=i*(360/14)*Math.PI/180, R=r.width*(.22+Math.random()*.2); p.innerHTML=STAR;
      p.style.left=cx+'px'; p.style.top=cy+'px'; p.style.setProperty('--x',Math.cos(a)*R+'px'); p.style.setProperty('--y',Math.sin(a)*R+'px'); sparks.appendChild(p);
      (function(q){setTimeout(function(){q.remove()},950)})(p) }
  }
  function win(){
    h.classList.add('is-won'); set(0); burst(); chime();
    window.hsxLockUntil=Date.now()+450;                     // the offer changes: no accidental click-out
    setTimeout(function(){vs.removeAttribute('data-noclick')},500);  // after the switch the photo is a link too
    try{ if(navigator.vibrate&&!calm()){navigator.vibrate([20,40,20])} }catch(e){}
  }
  function finish(){ if(done){return} done=true; stopGhost(); h.classList.add('played'); tween(0,420,win) }
  function stopGhost(){ clearTimeout(ghostT); ghostT=null; h.classList.remove('nudge') }
  function ghost(){                                          // the hand shows the drag; it never completes it
    if(touched||done){return}
    h.classList.add('nudge');
    tween(START-18,650,function(){ setTimeout(function(){ if(!touched&&!done){tween(START,520)} },260) });
    ghostT=setTimeout(ghost,3600);
  }
  function arm(){ ghostT=setTimeout(ghost,NUDGE) }
  function take(){ touched=true; stopGhost(); cancelAnimationFrame(raf); h.classList.add('played') }
  function at(e){ var r=vs.getBoundingClientRect(); return (e.clientX-r.left)/r.width*100 }
  if(window.PointerEvent){
    vs.addEventListener('pointerdown',function(e){ if(done){return} audio(); take(); drag={x:e.clientX,moved:false};
      try{vs.setPointerCapture(e.pointerId)}catch(_){} h.classList.add('dragging'); e.preventDefault() });
    vs.addEventListener('pointermove',function(e){ if(!drag||done){return} if(Math.abs(e.clientX-drag.x)>6){drag.moved=true} if(drag.moved){set(at(e))} });
    var up=function(){ if(!drag){return} var moved=drag.moved; drag=null; h.classList.remove('dragging');
      if(done){return}
      if(moved){window.hsxLockUntil=Date.now()+350}           // the click that ends a drag is not a choice
      if(!moved||pos<FINISH){finish()} else {tween(START,320)} };
    vs.addEventListener('pointerup',up); vs.addEventListener('pointercancel',function(){ drag=null; h.classList.remove('dragging'); if(!done){tween(START,320)} });
  } else {
    vs.addEventListener('click',function(){ if(!done){audio(); take(); finish()} });
  }
  set(START);
  if(window.hsxEndcard.isReady()){arm()}else{d.addEventListener('hsx:ready',arm)}
  window.hsxReveal=function(){ take(); finish() };
  window.hsxSplit=function(){ take(); h.classList.remove('played'); set(STILL) };   // the main JPG: the split itself
})();
""" % {"start": VS_START, "finish": VS_FINISH_BELOW, "flips": json.dumps(list(VS_FLIPS)),
       "nudge": NUDGE_DRAG_MS, "still": VS_STILL}
    return {
        "id": "04",
        "slug": "brush-vs-spray",
        "title": "Still wrestling a toothbrush every night?",
        "bundle": 1,
        "plan": "subscribe",
        "stills": "hsxSplit:split,reveal:switched",
        "css": css,
        "body": body_html,
        "js": js,
    }


def seal_svg() -> str:
    """Round guarantee seal: a rotating text ring around a fixed centre."""
    ring = "90-DAY MONEY-BACK GUARANTEE • "  # a bullet, not a star: stars read as a rating
    return f"""<svg viewBox="0 0 120 120" aria-hidden="true">
  <circle cx="60" cy="60" r="57" fill="#E31C23" stroke="#1A1A1A" stroke-width="3"/>
  <circle cx="60" cy="60" r="40" fill="#FFF8E8" stroke="#1A1A1A" stroke-width="2.6"/>
  <defs><path id="sealring" d="M60 60m-48 0a48 48 0 1 1 96 0a48 48 0 1 1-96 0"/></defs>
  <g class="seal-ring"><text font-family="Poppins" font-weight="800" font-size="11" fill="#fff">
    <textPath href="#sealring" textLength="300" lengthAdjust="spacing">{ring}</textPath></text></g>
  <text x="60" y="58" text-anchor="middle" font-family="Poppins" font-weight="800" font-size="27" fill="#1A1A1A" letter-spacing="-1">90</text>
  <text x="60" y="73" text-anchor="middle" font-family="Poppins" font-weight="800" font-size="10.5" fill="#E31C23" letter-spacing=".6">DAYS</text>
  <path d="M60 87.5s-5.6-3.4-7.2-7c-1.1-2.6.5-5.4 3.3-5.4 1.7 0 2.7.9 3.3 1.9.6-1 1.6-1.9 3.3-1.9 2.8 0 4.4 2.8 3.3 5.4-1.6 3.6-6 7-6 7z" fill="#E31C23"/>
</svg>"""


SPARKLE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 0l2.6 9.4L24 12l-9.4 2.6L12 24l-2.6-9.4L0 12l9.4-2.6z" fill="currentColor"/></svg>'
TRUCK = ('<svg viewBox="0 0 40 26" aria-hidden="true"><path d="M2 4h22v15H2zM24 9h8l6 6v4H24z" fill="#fff" stroke="#1A1A1A" stroke-width="2.4" stroke-linejoin="round"/>'
         '<circle cx="10" cy="21" r="3.6" fill="#1A1A1A"/><circle cx="31" cy="21" r="3.6" fill="#1A1A1A"/></svg>')


def card_05() -> dict:
    """Simple promise, premium look, more perceived value. No price.

    Owner's briefs: (1) "a simple one with just the product and the CTA, no
    price, just free shipping and 90 days guarantee, under our branding"
    (reference `theloadedteashop_mermaid_..._v4`); (2) "make this one with
    better bg and more perceived value".

    v2: the store's own studio shot (bottle and carton on a travertine
    plinth, leaf shadows, mint and green tea) is the hero, feathered into a
    warm sand background with a slow light sweep and drifting leaf shadow.
    Perceived value without a price: an "In every order" card stacks what
    each order really includes: the 100 ml bottle (about 30 days of daily
    use, as the product page says), the free No-Fight Spray Method guide
    (PDF, with its real cover), free standard shipping and the 90-day
    money-back guarantee, each row ticking in. The rotating guarantee seal
    stays; a shining Shop Now. The whole card is one link.

    Claims: free standard shipping is live (delivery profile: Standard
    $0.00, checked 2026-12-07). The guide comes with every order
    (content.py, "Every order: The No-Fight Spray Method"). The 90-day
    money-back guarantee is the store's planned policy (build/policies.py):
    this card must not run until that refund policy is published
    (check_live_claims.py).
    """
    hero = img_data_uri("hsx-pack-plinth.jpg", width=900, quality=82)
    cover = img_data_uri("bonus-no-fight-spray-method.png", width=160, quality=84)
    css = """
.stage{background:radial-gradient(120% 70% at 50% 46%,#f7ead8 0,#f0dcc0 55%,#e6c9a3 100%);padding:0}
.bg{position:absolute;inset:0;overflow:hidden;pointer-events:none}
.bg .shade{position:absolute;left:-30%;top:-8%;width:160%;height:60%;opacity:.16;
  background:radial-gradient(closest-side at 30% 40%,#6b4a22,transparent),radial-gradient(closest-side at 62% 30%,#6b4a22,transparent 80%);
  filter:blur(calc(var(--u)*5));animation:hsx-drift 9s ease-in-out infinite alternate}
@keyframes hsx-drift{from{transform:translateX(-4%) rotate(-3deg)}to{transform:translateX(5%) rotate(2deg)}}
.bg .sun{position:absolute;right:-20%;top:-14%;width:90%;aspect-ratio:1;border-radius:50%;background:radial-gradient(closest-side,rgba(255,255,255,.75),rgba(255,255,255,0))}
.sp{position:absolute;color:#fff;opacity:.9;animation:hsx-twinkle 2.4s ease-in-out infinite;filter:drop-shadow(0 0 calc(var(--u)*.8) rgba(255,190,60,.8))}
.sp svg{width:100%;height:100%;display:block}
@keyframes hsx-twinkle{0%,100%{transform:scale(.5) rotate(0);opacity:.2}50%{transform:scale(1) rotate(45deg);opacity:1}}
.top{position:relative;z-index:3;display:flex;flex-direction:column;align-items:center;text-align:center;padding:calc(var(--u)*4.4) calc(var(--u)*5) 0}
.logo{width:calc(var(--u)*36);background:#fff;border:calc(var(--u)*.6) solid var(--ink);border-radius:999px;padding:calc(var(--u)*1.6) calc(var(--u)*4);
  box-shadow:calc(var(--u)*.8) calc(var(--u)*.8) 0 var(--ink)}
.logo svg{width:100%;height:auto;display:block}
h1{margin-top:calc(var(--u)*2.8);font:800 calc(var(--u)*9.4)/.98 'Poppins';letter-spacing:-.045em;animation:hsx-pop .6s .1s cubic-bezier(.2,1.6,.4,1) both}
h1 em{display:block;color:var(--r)}
.sub{margin-top:calc(var(--u)*2);display:inline-block;background:var(--ink);color:#fff;border-radius:999px;padding:calc(var(--u)*1.5) calc(var(--u)*4);
  font:700 calc(var(--u)*3.6)/1 'Poppins';animation:hsx-pop .6s .25s cubic-bezier(.2,1.6,.4,1) both}
.sub b{color:var(--y)}
@keyframes hsx-pop{from{transform:translateY(calc(var(--u)*5)) scale(.9);opacity:0}to{transform:none;opacity:1}}
.hero{position:absolute;left:50%;top:calc(var(--u)*37);width:calc(var(--u)*84);aspect-ratio:1;transform:translateX(-50%);z-index:1}
.hero .ph{position:absolute;inset:0;overflow:hidden;
  -webkit-mask-image:radial-gradient(closest-side,#000 70%,transparent 100%);mask-image:radial-gradient(closest-side,#000 70%,transparent 100%)}
.hero .ph img{width:100%;height:100%;object-fit:cover;animation:hsx-breathe 6s ease-in-out infinite}
@keyframes hsx-breathe{0%,100%{transform:scale(1)}50%{transform:scale(1.03)}}
.hero .ph:after{content:'';position:absolute;top:-10%;bottom:-10%;width:26%;left:-40%;transform:skewX(-18deg);
  background:linear-gradient(90deg,transparent,rgba(255,255,255,.5),transparent);animation:hsx-sweep 4.5s ease-in-out 1.4s infinite}
@keyframes hsx-sweep{0%{left:-40%}35%,100%{left:130%}}
.seal{position:absolute;left:calc(var(--u)*-3);top:calc(var(--u)*6);width:calc(var(--u)*25);height:calc(var(--u)*25);z-index:4;
  animation:hsx-stampin .6s .7s cubic-bezier(.2,1.8,.4,1) both}
.seal svg{width:100%;height:100%;display:block;filter:drop-shadow(calc(var(--u)*.8) calc(var(--u)*.8) 0 rgba(26,26,26,.9))}
.seal-ring{transform-origin:60px 60px;animation:hsx-turn 18s linear infinite}
@keyframes hsx-turn{to{transform:rotate(360deg)}}
@keyframes hsx-stampin{from{transform:scale(1.8) rotate(-30deg);opacity:0}to{transform:rotate(8deg);opacity:1}}
.bottom{position:absolute;left:calc(var(--u)*5);right:calc(var(--u)*5);bottom:max(calc(var(--u)*4.5),env(safe-area-inset-bottom));z-index:3}
.value{position:relative;animation:hsx-pop .6s .4s cubic-bezier(.2,1.4,.4,1) both}
.value h2{display:table;margin:0 auto calc(var(--u)*-2.2);position:relative;z-index:2;background:var(--ink);color:var(--y);
  border-radius:999px;padding:calc(var(--u)*1.2) calc(var(--u)*3.6);font:800 calc(var(--u)*3)/1 'Poppins';letter-spacing:.1em;text-transform:uppercase}
.value ul{display:grid;grid-template-columns:1fr 1fr;gap:calc(var(--u)*2);background:rgba(255,255,255,.55);border:calc(var(--u)*.5) solid var(--ink);
  border-radius:calc(var(--u)*4.4);padding:calc(var(--u)*4) calc(var(--u)*2.2) calc(var(--u)*2.2);box-shadow:calc(var(--u)*1.1) calc(var(--u)*1.1) 0 var(--ink);
  -webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px)}
.value li{list-style:none;position:relative;display:grid;grid-template-columns:calc(var(--u)*8.4) 1fr;align-items:center;gap:calc(var(--u)*1.8);
  background:#fff;border:calc(var(--u)*.45) solid var(--ink);border-radius:calc(var(--u)*3);padding:calc(var(--u)*1.6) calc(var(--u)*1.8);
  font:800 calc(var(--u)*3.6)/1.05 'Poppins';letter-spacing:-.01em;opacity:0;animation:hsx-row .45s cubic-bezier(.2,1.5,.4,1) forwards}
.value li:nth-child(1){animation-delay:1s}.value li:nth-child(2){animation-delay:1.2s}.value li:nth-child(3){animation-delay:1.4s}.value li:nth-child(4){animation-delay:1.6s}
html.is-still .value li{opacity:1}
@keyframes hsx-row{from{opacity:0;transform:scale(.7)}to{opacity:1;transform:none}}
.value li small{display:block;margin-top:calc(var(--u)*.6);font:600 calc(var(--u)*2.45)/1.15 'Poppins';color:var(--muted);letter-spacing:0}
.ic{width:calc(var(--u)*8.4);height:calc(var(--u)*8.4);border-radius:calc(var(--u)*2.2);background:var(--ys);border:calc(var(--u)*.4) solid var(--ink);
  display:flex;align-items:center;justify-content:center;overflow:hidden}
.ic svg{width:68%;height:auto}
.ic.cv{background:#fff}.ic.cv img{height:92%;width:auto;transform:rotate(-6deg);box-shadow:0 calc(var(--u)*.4) calc(var(--u)*.8) rgba(0,0,0,.3)}
.tag{position:absolute;right:calc(var(--u)*-1.2);top:calc(var(--u)*-1.8);font:800 calc(var(--u)*2.4)/1 'Poppins';letter-spacing:.05em;
  padding:calc(var(--u)*.9) calc(var(--u)*1.6);border-radius:999px;background:var(--r);color:#fff;border:calc(var(--u)*.35) solid var(--ink);transform:rotate(6deg)}
.bottom .cta{margin-top:calc(var(--u)*3.4);position:relative;overflow:hidden;min-height:calc(var(--u)*15);font-size:calc(var(--u)*6.6);
  animation:hsx-pulse 2.2s ease-in-out 2.4s infinite,hsx-pop .6s .55s cubic-bezier(.2,1.6,.4,1) both}
.cta:after{content:'';position:absolute;top:-20%;bottom:-20%;width:30%;left:-40%;transform:skewX(-20deg);
  background:linear-gradient(90deg,transparent,rgba(255,255,255,.85),transparent);animation:hsx-shine 2.4s ease-in-out 1s infinite}
@keyframes hsx-shine{0%{left:-40%}40%,100%{left:120%}}
.fine{margin-top:calc(var(--u)*2.2);text-align:center;font:600 calc(var(--u)*2.5)/1.35 'Poppins';color:#5b4a35}
.fine b{color:var(--ink)}
"""
    bottle_ic = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M10 2h4v3h-4zM9 5h6v3l2 2v11a1 1 0 0 1-1 1H8a1 1 0 0 1-1-1V10l2-2z" fill="#F5B400" '
                 'stroke="#1A1A1A" stroke-width="1.8" stroke-linejoin="round"/><path d="M9.5 13h5v4h-5z" fill="#fff" stroke="#1A1A1A" stroke-width="1.4"/></svg>')
    shield_ic = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2l8 3v6c0 5-3.5 9-8 11-4.5-2-8-6-8-11V5z" fill="#E31C23" stroke="#1A1A1A" stroke-width="1.8" '
                 'stroke-linejoin="round"/><path d="M8 12l3 3 5-6" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>')
    rows = [
        (f'<span class="ic">{bottle_ic}</span>', "100 ml", "about 30 days of daily use", ""),
        (f'<span class="ic cv"><img src="{cover}" alt="Cover of The No-Fight Spray Method guide"></span>', "Bonus guide", "No-Fight Spray Method (PDF)", '<span class="tag">FREE</span>'),
        (f'<span class="ic">{TRUCK}</span>', "Shipping", "standard, every order", '<span class="tag">FREE</span>'),
        (f'<span class="ic">{shield_ic}</span>', "90 days", "money-back guarantee", ""),
    ]
    value_rows = "".join(f"<li>{tag}{ic}<span>{t}<small>{sub}</small></span></li>" for ic, t, sub, tag in rows)
    sparkles = "".join(f'<span class="sp" style="left:{l}%;top:{t}%;animation-delay:{d}s;width:calc(var(--u)*{w});height:calc(var(--u)*{w})">{SPARKLE}</span>'
                       for l, t, d, w in [(8, 30, 0, 4.6), (90, 27, .8, 3.6), (14, 58, 1.4, 3.2), (86, 54, .4, 4.2), (50, 23, 1.9, 2.8)])
    body_html = f"""
<div class="bg" data-deco aria-hidden="true"><span class="sun"></span><span class="shade"></span>{sparkles}</div>
<header class="top">
  <div class="logo" aria-label="Housueioae">{logo_svg()}</div>
  <h1>Fresh Breath, <em>No Brushing</em></h1>
  <p class="sub">The <b>10-second</b> daily spray for dogs</p>
</header>
<div class="hero">
  <div class="ph"><img src="{hero}" alt="Housueioae Pet Tooth Cleaning Spray, 100 ml bottle and carton on a stone plinth with mint and green tea"></div>
  <div class="seal" role="img" aria-label="90-day money-back guarantee">{seal_svg()}</div>
</div>
<footer class="bottom">
  <section class="value" aria-label="In every order"><h2>In every order</h2><ul>{value_rows}</ul></section>
  <button class="cta" type="button">Shop Now {ARROW}</button>
  <p class="fine"><b>Free standard shipping</b> on every order &middot; <b>90-day money-back guarantee</b>: email us within 90 days of delivery for a full refund &middot; Guide emailed with your order</p>
</footer>
"""
    return {
        "id": "05",
        "slug": "simple-promise",
        "title": "Fresh Breath, No Brushing",
        "bundle": None,
        "no_price": True,
        "claims": ("free_shipping", "guarantee_90"),
        "stills": "base",
        "css": css,
        "body": body_html,
        "js": "",
    }


VIDEO_06 = "vid-06-spray-clip-576.mp4"   # the owner's clip, re-encoded 576x1024 H.264 main, no audio (see README)
POSTER_06 = "vid-06-poster.jpg"           # its frame at 1.3 s (foam, no bottle): the still, and reduced motion
LOOP_06 = "vid-06-spray-loop.webp"        # the same clip as a looping animated WebP (504x896, 20 fps): plays wherever the video can't


def card_06() -> dict:
    """The owner's video, with our brand, animation and CTA on top.

    Owner's brief: "use this one with animation and CTA" (a 3.8 s 9:16 clip:
    a golden retriever's lip lifted, the spray, foam on the teeth). The clip
    loops full-bleed and muted (autoplay-safe in every WebView), with a story
    progress bar on top. Over it: the logo, a headline, and at the bottom
    three benefit chips popping in turn (No brush / No rinse / Mint fresh,
    the product page's own wording), a shining "Get Fresh Breath" CTA and a
    tapping hand. The whole card is one
    link. No price; free standard shipping (live) is the only promise.

    Owner's decisions (2026-12-07): no product image on this card, the
    clip carries it. The clip is used as supplied, with its
    white/orange "PET ORAL CARE SPRAY" bottle and the foam effect. Our copy
    makes no cleaning, plaque or tartar claim (the banned-claims test runs on
    it like every card).
    """
    import base64 as _b64
    clip = _b64.b64encode((ASSETS / VIDEO_06).read_bytes()).decode()
    poster = "data:image/jpeg;base64," + _b64.b64encode((ASSETS / POSTER_06).read_bytes()).decode()
    loop_img = "data:image/webp;base64," + _b64.b64encode((ASSETS / LOOP_06).read_bytes()).decode()
    css = """
.stage{background:var(--ink);color:#fff;padding:0}
.vid{position:absolute;inset:0;overflow:hidden;background:#2b2520}
.vid video,.vid .poster,.vid .anim{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;pointer-events:none}
.vid .poster{z-index:0}.vid .anim{z-index:1}.vid video{z-index:2;opacity:0}
html.is-playing .vid video{opacity:1}   /* shown only once it really plays: a blocked video would paint black over the loop */
html.is-still .vid .anim{display:none}
@media (prefers-reduced-motion: reduce){.vid .anim{display:none}}
.scrim-t{position:absolute;left:0;right:0;top:0;height:34%;background:linear-gradient(rgba(26,26,26,.82),rgba(26,26,26,.45) 55%,transparent);z-index:2;pointer-events:none}
.scrim-b{position:absolute;left:0;right:0;bottom:0;height:46%;background:linear-gradient(transparent,rgba(26,26,26,.55) 30%,rgba(26,26,26,.92) 72%);z-index:2;pointer-events:none}
.top,.bottom,.bar{position:absolute;left:calc(var(--u)*5);right:calc(var(--u)*5);z-index:3}
.bar{top:calc(var(--u)*3);height:calc(var(--u)*1);border-radius:999px;background:rgba(255,255,255,.3);overflow:hidden}
.bar i{display:block;height:100%;width:0;background:var(--y);border-radius:999px}
.top{top:calc(var(--u)*7);text-align:center}
.t-row{display:flex;align-items:center;justify-content:space-between}
.logo{display:inline-block;background:var(--paper);border-radius:999px;padding:calc(var(--u)*1.2) calc(var(--u)*3);
  animation:hsx-drop .6s cubic-bezier(.2,1.5,.4,1) both}
.logo svg{display:block;height:calc(var(--u)*5);width:auto}
.live{display:flex;align-items:center;gap:calc(var(--u)*1.4);background:rgba(26,26,26,.6);border:calc(var(--u)*.4) solid rgba(255,255,255,.5);
  border-radius:999px;padding:calc(var(--u)*1.1) calc(var(--u)*2.4);font:800 calc(var(--u)*2.7)/1 'Poppins';letter-spacing:.08em;text-transform:uppercase}
.live b{width:calc(var(--u)*2);height:calc(var(--u)*2);border-radius:50%;background:var(--r);animation:hsx-blink 1.2s ease-in-out infinite}
@keyframes hsx-blink{50%{opacity:.25}}
@keyframes hsx-drop{from{transform:translateY(calc(var(--u)*-16));opacity:0}to{transform:none;opacity:1}}
h1{font:800 calc(var(--u)*10.4)/1 'Poppins';letter-spacing:-.04em;margin-top:calc(var(--u)*4);
  text-shadow:0 calc(var(--u)*.5) calc(var(--u)*2.4) rgba(0,0,0,.55);animation:hsx-pop .6s .15s cubic-bezier(.2,1.6,.4,1) both}
h1 em{color:var(--y);display:block}
.sub{margin-top:calc(var(--u)*2);font:700 calc(var(--u)*3.5)/1.3 'Poppins';text-shadow:0 calc(var(--u)*.3) calc(var(--u)*1.6) rgba(0,0,0,.7);
  animation:hsx-pop .6s .3s cubic-bezier(.2,1.6,.4,1) both}
@keyframes hsx-pop{from{transform:translateY(calc(var(--u)*6)) scale(.92);opacity:0}to{transform:none;opacity:1}}
.bottom{bottom:max(calc(var(--u)*5),env(safe-area-inset-bottom))}
.chips{display:flex;flex-wrap:wrap;justify-content:center;gap:calc(var(--u)*1.8);margin-bottom:calc(var(--u)*5)}
.chips li{list-style:none;display:flex;align-items:center;gap:calc(var(--u)*1.6);background:#fff;color:var(--ink);border:calc(var(--u)*.5) solid var(--ink);
  border-radius:999px;padding:calc(var(--u)*1.2) calc(var(--u)*2.4) calc(var(--u)*1.2) calc(var(--u)*1.2);font:800 calc(var(--u)*3.3)/1 'Poppins';
  box-shadow:calc(var(--u)*.7) calc(var(--u)*.7) 0 var(--y);opacity:0;animation:hsx-chip .5s cubic-bezier(.2,1.7,.4,1) forwards}
.chips li:nth-child(1){animation-delay:.9s}.chips li:nth-child(2){animation-delay:1.3s}.chips li:nth-child(3){animation-delay:1.7s}
.chips svg{width:calc(var(--u)*5);height:calc(var(--u)*5);flex:none}
html.is-still .chips li{opacity:1}
@keyframes hsx-chip{from{opacity:0;transform:translateY(calc(var(--u)*6)) scale(.8)}to{opacity:1;transform:none}}
.cta{position:relative;overflow:visible;animation:hsx-pulse 2.2s ease-in-out 2.4s infinite,hsx-pop .6s .5s cubic-bezier(.2,1.6,.4,1) both}
.cta .shine{position:absolute;inset:0;border-radius:999px;overflow:hidden;pointer-events:none}
.cta .shine:after{content:'';position:absolute;top:-20%;bottom:-20%;width:30%;left:-40%;transform:skewX(-20deg);
  background:linear-gradient(90deg,transparent,rgba(255,255,255,.85),transparent);animation:hsx-shine 2.4s ease-in-out 1.2s infinite}
@keyframes hsx-shine{0%{left:-40%}40%,100%{left:120%}}
.cta .hand{position:absolute;right:calc(var(--u)*8);top:calc(var(--u)*5);width:calc(var(--u)*13);height:calc(var(--u)*13);pointer-events:none;
  opacity:0;animation:hsx-tap 1.6s ease-in-out 3s infinite}
@keyframes hsx-tap{0%{opacity:0;transform:translate(calc(var(--u)*4),calc(var(--u)*4))}25%{opacity:1;transform:none}40%{transform:scale(.85)}55%{transform:none;opacity:1}100%{opacity:0}}
html.is-still .hand{display:none}
.fine{margin-top:calc(var(--u)*2.6);text-align:center;font:600 calc(var(--u)*2.9)/1.4 'Poppins';color:#e8e1d3}
.fine b{color:var(--y)}
"""
    chips = "".join(f"<li>{ICON_OK}{t}</li>" for t in ("No brush", "No rinse", "Mint fresh"))
    body_html = f"""
<div class="vid" aria-hidden="true">
  <img class="poster" src="{poster}" alt="">
  <img class="anim" src="{loop_img}" alt="">
  <video muted playsinline webkit-playsinline autoplay loop preload="auto" disablepictureinpicture
    src="data:video/mp4;base64,{clip}"></video>
</div>
<div class="scrim-t" aria-hidden="true"></div><div class="scrim-b" aria-hidden="true"></div>
<div class="bar" aria-hidden="true"><i></i></div>
<header class="top">
  <div class="t-row"><div class="logo" aria-label="Housueioae">{logo_svg()}</div><span class="live"><b></b>10-sec routine</span></div>
  <h1>No brush. <em>Just spray.</em></h1>
  <p class="sub">Helps freshen dog breath<br>in about 10 seconds a day</p>
</header>
<footer class="bottom">
  <ul class="chips" aria-label="Why dog parents switch">{chips}</ul>
  <button class="cta" type="button"><span class="shine" aria-hidden="true"></span>Get Fresh Breath {ARROW}
    <svg class="hand" viewBox="0 0 48 48" aria-hidden="true"><path d="M18 26V9a3.5 3.5 0 0 1 7 0v11l11.5 2.2c2.6.5 4.2 3 3.6 5.5L38 38c-.7 3-3.3 5-6.4 5H24c-2 0-3.9-.9-5.1-2.5L10.6 30a3.3 3.3 0 0 1 5-4.3z" fill="#fff" stroke="#1A1A1A" stroke-width="3" stroke-linejoin="round"/></svg></button>
  <p class="fine"><b>Free standard shipping</b> on every order &middot; Xylitol-free</p>
</footer>
"""
    js = """
(function(){
  var d=document, h=d.documentElement, v=d.querySelector('.vid video'), bar=d.querySelector('.bar i'), raf=0;
  function calm(){return h.classList.contains('is-still')||(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches)}
  // The clip is the <video>'s own src (a data: URL), so it autoplays and loops even where scripts never run.
  // A WebView that refuses data: video (some older iOS) gets the same bytes again as a Blob URL.
  var DATA=v.getAttribute('src')||'', swapped=false;
  function blobURL(){
    var b64=DATA.slice(DATA.indexOf(',')+1), bin=atob(b64), n=bin.length, u8=new Uint8Array(n);
    for(var i=0;i<n;i++){u8[i]=bin.charCodeAt(i)}
    return URL.createObjectURL(new Blob([u8],{type:'video/mp4'}));
  }
  function play(){ var p=v.play(); if(p&&p.catch){p.catch(function(){})} }   // autoplay refused: the looping image underneath keeps playing
  v.addEventListener('error',function(){ if(swapped||calm()||!DATA){return} swapped=true; try{v.src=blobURL(); play()}catch(e){} });
  function tick(){ if(v.duration){bar.style.width=(v.currentTime/v.duration*100).toFixed(1)+'%'} raf=requestAnimationFrame(tick) }
  function start(){
    if(calm()){ v.pause(); v.removeAttribute('src'); v.load(); return }   // reduced motion / still render: the still frame stays
    v.muted=true; play();
    v.addEventListener('playing',function(){h.classList.add('is-playing')});
    cancelAnimationFrame(raf); tick();
  }
  if(window.hsxEndcard.isReady()){start()}else{d.addEventListener('hsx:ready',start)}
  // Pangle may hide and show the card: pause off-screen, resume on return.
  d.addEventListener('visibilitychange',function(){ if(!v.src){return} if(d.hidden){v.pause()}else{play()} });
})();
"""
    return {
        "id": "06",
        "slug": "video-spray",
        "title": "No brush. Just spray.",
        "bundle": None,
        "no_price": True,
        "claims": ("free_shipping",),
        "stills": "base",
        "css": css,
        "body": body_html,
        "js": js,
    }


PAIRS_07 = (("hsx-07-pair1-before.jpg", "hsx-07-pair1-goal.jpg"), ("hsx-07-pair2-before.jpg", "hsx-07-pair2-goal.jpg"))


def card_07() -> dict:
    """Before / the goal: the owner's teeth photos, framed the way the sales page frames them.

    Owner's brief (with `pet-oral-comparison-collage.avif`): "make a new one
    with before and after". The collage's two pairs are the supplier's photos
    already on the product page (`hsx-goal`, v8). Each "after" is the same
    photo cleaned up, and a spray can't take off hardened tartar, so showing
    them as the spray's results would be a false performance claim (FTC Act
    §5). The card keeps the product page's framing: "Before" / "The goal",
    "Get there with your vet. Stay there with 10 seconds a day.", and a
    fine-print line that says whose photos they are and what the spray can't do.

    Motion: in each frame a divider sweeps across, wiping between Before and
    The goal (the second frame half a beat later), then rests at the middle,
    which is also the still. No price; free standard shipping (live).
    """
    imgs = [(img_data_uri(b, width=640, quality=82), img_data_uri(g, width=640, quality=82)) for b, g in PAIRS_07]
    css = """
.stage{background:var(--cream);padding:calc(var(--u)*5) calc(var(--u)*6) 0}
.top{display:flex;align-items:center;justify-content:space-between}
.logo{width:calc(var(--u)*34)}.logo svg{width:100%;height:auto;display:block}
.eb{font:800 calc(var(--u)*2.8)/1 'Poppins';letter-spacing:.08em;text-transform:uppercase;background:var(--ink);color:var(--y);
  padding:calc(var(--u)*1.5) calc(var(--u)*2.4);border-radius:999px}
h1{margin-top:calc(var(--u)*4);font:800 calc(var(--u)*7.4)/1.06 'Poppins';letter-spacing:-.035em;animation:hsx-rise .6s .1s both}
h1 em{display:block;font-size:.74em;margin-top:calc(var(--u)*1.2)}
h1 em b{font-weight:800}
.pairs{margin-top:calc(var(--u)*4);display:grid;gap:calc(var(--u)*3.4)}
.ba{position:relative;height:calc(var(--u)*50);border:calc(var(--u)*.7) solid var(--ink);border-radius:calc(var(--u)*4);overflow:hidden;
  box-shadow:calc(var(--u)*1.2) calc(var(--u)*1.2) 0 var(--y);animation:hsx-rise .6s .3s both;background:#ddd}
.ba+.ba{animation-delay:.45s}
.ba img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.ba .goal{clip-path:inset(0 0 0 50%);-webkit-clip-path:inset(0 0 0 50%);animation:hsx-wipe 5s ease-in-out 1.2s infinite}
.ba .line{position:absolute;top:0;bottom:0;left:50%;width:calc(var(--u)*.9);margin-left:calc(var(--u)*-.45);background:#fff;
  box-shadow:0 0 calc(var(--u)*1.6) rgba(0,0,0,.35);animation:hsx-line 5s ease-in-out 1.2s infinite}
.ba .knob{position:absolute;top:50%;left:50%;width:calc(var(--u)*9);height:calc(var(--u)*9);margin:calc(var(--u)*-4.5) 0 0 calc(var(--u)*-4.05);
  border-radius:50%;background:var(--y);border:calc(var(--u)*.6) solid var(--ink);display:flex;align-items:center;justify-content:center}
.ba .knob svg{width:68%;height:auto}
.ba+.ba .goal,.ba+.ba .line{animation-delay:1.8s}
@keyframes hsx-wipe{0%,12%{clip-path:inset(0 0 0 50%);-webkit-clip-path:inset(0 0 0 50%)}35%,47%{clip-path:inset(0 0 0 4%);-webkit-clip-path:inset(0 0 0 4%)}
  70%,80%{clip-path:inset(0 0 0 96%);-webkit-clip-path:inset(0 0 0 96%)}100%{clip-path:inset(0 0 0 50%);-webkit-clip-path:inset(0 0 0 50%)}}
@keyframes hsx-line{0%,12%{left:50%}35%,47%{left:4%}70%,80%{left:96%}100%{left:50%}}
.tag{position:absolute;bottom:calc(var(--u)*2.4);font:800 calc(var(--u)*3.4)/1 'Poppins';padding:calc(var(--u)*1.4) calc(var(--u)*2.6);
  border-radius:999px;border:calc(var(--u)*.5) solid var(--ink);z-index:3}
.tag.b{left:calc(var(--u)*2.4);background:#fff;color:var(--ink)}
.tag.g{right:calc(var(--u)*2.4);background:var(--y);color:var(--ink)}
.bottom{margin-top:auto;padding-bottom:max(calc(var(--u)*5),env(safe-area-inset-bottom))}
.cta{position:relative;overflow:hidden;animation:hsx-pulse 2.2s ease-in-out 1.2s infinite,hsx-rise .6s .55s both}
.cta:after{content:'';position:absolute;top:-20%;bottom:-20%;width:30%;left:-40%;transform:skewX(-20deg);
  background:linear-gradient(90deg,transparent,rgba(255,255,255,.85),transparent);animation:hsx-shine 2.4s ease-in-out 1s infinite}
@keyframes hsx-shine{0%{left:-40%}40%,100%{left:120%}}
.fine{margin-top:calc(var(--u)*2.6);font:600 calc(var(--u)*2.7)/1.4 'Poppins';color:var(--muted);text-align:center}
.fine b{color:var(--ink)}
"""
    knob = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 6 3 12l6 6M15 6l6 6-6 6" fill="none" stroke="#1A1A1A" '
            'stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>')
    frames = "".join(
        f'<div class="ba"><img src="{b}" alt="Before: a dog\'s teeth with yellow-brown tartar and red gums (supplier photo)">'
        f'<img class="goal" src="{g}" alt="The goal: the same mouth with clean teeth and pink gums (supplier photo)">'
        f'<span class="line" aria-hidden="true"><span class="knob">{knob}</span></span>'
        f'<span class="tag b">Before</span><span class="tag g">The goal</span></div>'
        for b, g in imgs)
    body_html = f"""
<header class="top">
  <div class="logo" aria-label="Housueioae">{logo_svg()}</div>
  <span class="eb">The goal for their teeth</span>
</header>
<h1>Get there with your vet. <em>Stay there with <span class="hl">10 seconds a day.</span></em></h1>
<div class="pairs">{frames}</div>
<footer class="bottom">
  <button class="cta" type="button">Start the Daily Spray {ARROW}</button>
  <p class="fine">Supplier photos, not results of this spray. Hardened tartar needs a professional cleaning; the spray is the daily part. &middot; <b>Free standard shipping</b></p>
</footer>
"""
    return {
        "id": "07",
        "slug": "before-goal",
        "title": "Get there with your vet. Stay there with 10 seconds a day.",
        "bundle": None,
        "no_price": True,
        "claims": ("free_shipping",),
        "stills": "base",
        "css": css,
        "body": body_html,
        "js": "",
    }


PHOTO_08 = "hsx-08-beagle-spray.jpg"  # AI scene (Nano Banana 2 via Kie.ai, the real pack photo as reference), 1080x1935


def card_08() -> dict:
    """Lift. Spray. Done.: a dog getting the spray, the routine in three beats.

    Owner's brief: "now with an image of a dog using the spray". A new scene:
    a calm beagle on a sofa, the owner's hand lifting its lip and spraying
    with the yellow Housueioae bottle (AI image generated from the store's
    pack photo). The card loops the routine over the photo, 3.6 s a beat:
    step 1 "Lift the lip" lights up, step 2 "Spray" lights up while a mint
    mist puffs from the nozzle toward the teeth, step 3 "Praise" lights up
    and a heart pops by the dog's head. No price; free standard shipping
    (live). Copy is the product page's ("Lift, spray, praise", "No wrestling
    match", "about 10 seconds").
    """
    photo = img_data_uri(PHOTO_08, width=900, quality=80)
    css = """
.stage{background:#efe7dc;color:var(--ink);padding:0}
.photo{position:absolute;top:0;bottom:0;left:50%;height:100%;aspect-ratio:1080/1935;transform:translateX(-50%)}
.photo>img{width:100%;height:100%;object-fit:cover}
.scrim-t{position:absolute;left:0;right:0;top:0;height:48%;background:linear-gradient(rgba(255,248,232,.97),rgba(255,248,232,.9) 55%,rgba(255,248,232,0));pointer-events:none}
.scrim-b{position:absolute;left:0;right:0;bottom:0;height:30%;background:linear-gradient(rgba(26,26,26,0),rgba(26,26,26,.55) 45%,rgba(26,26,26,.85));pointer-events:none}
.top,.bottom{position:absolute;left:calc(var(--u)*6);right:calc(var(--u)*6);z-index:3}
.top{top:calc(var(--u)*5)}
.logo{width:calc(var(--u)*34)}.logo svg{width:100%;height:auto;display:block}
h1{margin-top:calc(var(--u)*4);font:800 calc(var(--u)*11.5)/.98 'Poppins';letter-spacing:-.045em;animation:hsx-rise .6s .1s both}
h1 em{color:var(--r)}
.sub{margin-top:calc(var(--u)*2.4);font:600 calc(var(--u)*3.9)/1.3 'Poppins';color:var(--ink);animation:hsx-rise .6s .25s both}
.steps{margin-top:calc(var(--u)*4);display:flex;gap:calc(var(--u)*1.8);animation:hsx-rise .6s .4s both}
.steps li{list-style:none;display:flex;align-items:center;gap:calc(var(--u)*1.3);padding:calc(var(--u)*1.2) calc(var(--u)*2.4) calc(var(--u)*1.2) calc(var(--u)*1.2);
  background:#fff;border:calc(var(--u)*.5) solid var(--ink);border-radius:999px;font:800 calc(var(--u)*3.3)/1 'Poppins';white-space:nowrap;
  animation:hsx-step 10.8s linear 1.2s infinite}
.steps li:nth-child(2){animation-delay:4.8s}.steps li:nth-child(3){animation-delay:8.4s}
.steps b{display:flex;align-items:center;justify-content:center;width:calc(var(--u)*5.4);height:calc(var(--u)*5.4);border-radius:50%;background:var(--ink);color:var(--y);font-size:calc(var(--u)*3)}
@keyframes hsx-step{0%{background:var(--y);transform:scale(1.08);box-shadow:calc(var(--u)*.8) calc(var(--u)*.8) 0 var(--ink)}30%{background:var(--y);transform:scale(1.08);box-shadow:calc(var(--u)*.8) calc(var(--u)*.8) 0 var(--ink)}
  33.4%,100%{background:#fff;transform:none;box-shadow:none}}
.mist{position:absolute;left:34%;top:58.8%;width:0;height:0;z-index:2;filter:blur(calc(var(--u)*.2)) drop-shadow(0 0 calc(var(--u)*.8) rgba(60,140,100,.35))}
.mist i{position:absolute;left:0;top:0;border-radius:50%;background:radial-gradient(circle,#fff 0,rgba(190,238,212,.85) 42%,rgba(150,224,184,0) 72%);
  width:var(--s);height:var(--s);opacity:0;animation:hsx-mist 10.8s ease-out 4.8s infinite}
@keyframes hsx-mist{0%{opacity:0;transform:translate(-50%,-50%) scale(.3)}1.5%{opacity:.95}14%,100%{opacity:0;transform:translate(calc(-50% + var(--x)),calc(-50% + var(--y))) scale(2.2)}}
.heart{position:absolute;left:66%;top:44%;width:calc(var(--u)*11);color:var(--r);z-index:2;opacity:0;animation:hsx-heart 10.8s ease-out 8.4s infinite}
.heart svg{width:100%;height:auto;display:block;filter:drop-shadow(0 calc(var(--u)*.6) calc(var(--u)*1) rgba(0,0,0,.3))}
@keyframes hsx-heart{0%{opacity:0;transform:translateY(calc(var(--u)*4)) scale(.4)}4%{opacity:1;transform:scale(1.15)}8%{transform:scale(1)}26%{opacity:1;transform:translateY(calc(var(--u)*-5))}32%,100%{opacity:0;transform:translateY(calc(var(--u)*-7))}}
.timer{position:absolute;left:44%;top:66%;z-index:2;display:flex;align-items:center;gap:calc(var(--u)*1);padding:calc(var(--u)*1.1) calc(var(--u)*2.2);
  background:var(--ink);color:#fff;border-radius:999px;font:800 calc(var(--u)*3.2)/1 'Poppins';animation:hsx-rise .6s 1s both}
.timer svg{width:calc(var(--u)*4.4);height:calc(var(--u)*4.4)}
.bottom{bottom:max(calc(var(--u)*5),env(safe-area-inset-bottom))}
.cta{position:relative;overflow:hidden;animation:hsx-pulse 2.2s ease-in-out 1.2s infinite,hsx-rise .6s .55s both}
.cta:after{content:'';position:absolute;top:-20%;bottom:-20%;width:30%;left:-40%;transform:skewX(-20deg);
  background:linear-gradient(90deg,transparent,rgba(255,255,255,.85),transparent);animation:hsx-shine 2.4s ease-in-out 1s infinite}
@keyframes hsx-shine{0%{left:-40%}40%,100%{left:120%}}
.fine{margin-top:calc(var(--u)*2.6);text-align:center;font:600 calc(var(--u)*2.9)/1.4 'Poppins';color:#f1ead9}
.fine b{color:var(--y)}
html.is-still .steps li:nth-child(2){background:var(--y);transform:scale(1.08);box-shadow:calc(var(--u)*.8) calc(var(--u)*.8) 0 var(--ink)}
"""
    rnd = [(14, -2, 2.4), (22, -6, 3), (30, -1, 3.4), (18, 3, 2.6), (36, -5, 3.8), (26, 4, 2.8), (40, 0, 3.2), (12, -6, 2.2), (33, 6, 2.6), (44, -3, 3.6)]
    mist = "".join(f'<i style="--x:calc(var(--u)*{x});--y:calc(var(--u)*{y});--s:calc(var(--u)*{s * 1.5});animation-delay:{4.8 + (k % 4) * .03:.2f}s"></i>'
                   for k, (x, y, s) in enumerate(rnd))
    clock = ('<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="13" r="8" fill="none" stroke="#F5B400" stroke-width="2.6"/>'
             '<path d="M12 9v4l2.5 2M9.5 2.5h5" fill="none" stroke="#F5B400" stroke-width="2.6" stroke-linecap="round"/></svg>')
    steps = "".join(f"<li><b>{i}</b>{t}</li>" for i, t in ((1, "Lift the lip"), (2, "Spray"), (3, "Praise")))
    body_html = f"""
<div class="photo" aria-hidden="true"><img src="{photo}" alt="">
  <div class="mist">{mist}</div>
  <span class="heart">{HEART}</span>
  <span class="timer">{clock}About 10 sec</span>
</div>
<div class="scrim-t" aria-hidden="true"></div><div class="scrim-b" aria-hidden="true"></div>
<header class="top">
  <div class="logo" aria-label="Housueioae">{logo_svg()}</div>
  <h1>Lift. Spray. <em>Done.</em></h1>
  <p class="sub">No brush, no wrestling match.<br>Fresher breath in about <b>10 seconds a day</b>.</p>
  <ol class="steps" aria-label="How it works">{steps}</ol>
</header>
<footer class="bottom">
  <button class="cta" type="button">Try the 10-Second Spray {ARROW}</button>
  <p class="fine"><b>Free standard shipping</b> on every order &middot; Xylitol-free</p>
</footer>
"""
    return {
        "id": "08",
        "slug": "lift-spray-done",
        "title": "Lift. Spray. Done.",
        "bundle": None,
        "no_price": True,
        "claims": ("free_shipping",),
        "stills": "base",
        "css": css,
        "body": body_html,
        "js": "",
    }


def _store_content():
    """build/content.py: the product page's own copy and its category-review bank (one source of truth)."""
    import importlib.util as _iu
    spec = _iu.spec_from_file_location("hsx_content", HERE.parent.parent / "build" / "content.py")
    mod = _iu.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# The product page's slide 11 picks: index into content.REVIEWS and a word-for-word excerpt ("…" marks a cut).
REVIEW_PICKS_09 = (
    (0, "…my dog actually lets me spray it directly into his mouth without a fuss… I can finally enjoy close-up snuggles again without holding my breath!",
     "without a fuss"),
    (3, "Took my dog about 3 days to get used to this spray. Now she let's me spray her teeth no problem. She likes the taste and it helps her bad breath.",
     "no problem"),
    (8, "Great support between dentals. I use it right before their dinner so they associate it with happiness…",
     "associate it with happiness"),
)


def review_picks_09():
    C = _store_content()
    out = []
    for i, excerpt, mark in REVIEW_PICKS_09:
        r = C.REVIEWS[i]
        for part in excerpt.strip("…").split("…"):  # every excerpt is verbatim from the stored review
            assert part.strip() in r["quote"], (part, r["quote"])
        assert mark in excerpt
        out.append((r, excerpt, mark))
    return out


def stars_svg(n: int) -> str:
    star = "M12 2.6l2.9 6 6.6.9-4.8 4.6 1.2 6.5L12 17.5l-5.9 3.1 1.2-6.5L2.5 9.5l6.6-.9z"
    return "".join(f'<svg viewBox="0 0 24 24" class="st{"" if k < n else " off"}" aria-hidden="true"><path d="{star}"/></svg>' for k in range(5))


LAUREL = ('<svg viewBox="0 0 40 80" aria-hidden="true"><g fill="none" stroke="#1A1A1A" stroke-width="3" stroke-linecap="round">'
          '<path d="M30 76C12 62 8 38 18 8"/><path d="M14 22c-6-2-9-7-8-12 6 1 9 6 8 12zM12 36c-7-1-10-6-10-11 6 0 10 5 10 11zM13 50c-7 0-11-4-12-10 7-1 11 4 12 10zM18 63c-6 1-11-2-13-8 6-2 11 2 13 8z"/>'
          '<path d="M18 22c4-4 9-5 12-3-2 5-7 6-12 3zM17 37c4-4 9-5 12-2-3 5-8 5-12 2zM19 51c4-3 9-3 12 0-3 4-8 4-12 0z"/></g></svg>')


HIDE_PLATFORMS_09 = {"Amazon"}  # owner, 2026-12-07: "remove amazon from the image"


def review_src_09(r: dict) -> str:
    year = r["date"][-4:]
    return year if r["platform"] in HIDE_PLATFORMS_09 else f'{r["platform"]} &middot; {year}'


def review_who_09(r: dict) -> str:
    import html as _h
    lead = "Review" if r["platform"] in HIDE_PLATFORMS_09 else f'{r["platform"]} review'
    return f'{lead} of {_h.escape(r["product"])}'


def card_09() -> dict:
    """Why dog parents switch: real category reviews, word for word, each naming its product.

    Owner's brief: "another one with review concept", with the product page's
    slide 11 as the reference. Housueioae has no reviews of its own yet (0
    orders), so, like the slide and section 16 of the product page, the card
    quotes real Amazon and Chewy reviews of OTHER brands' daily sprays, word
    for word ("…" marks a cut), each with its reviewer's real stars, platform,
    year and the product it reviews, under the eyebrow "Real reviews of
    daily dental sprays", and the fine print says they're not of Housueioae.
    Quotes come from build/content.py REVIEWS (sources in
    research/review-sources.csv); a test checks every excerpt.

    Motion: the three cards drop in one after another, a yellow highlighter
    sweeps the key phrase in each, then the cards glow in turn (loop).
    No price; free standard shipping (live).
    """
    picks = review_picks_09()
    css = """
.stage{background:var(--y);padding:calc(var(--u)*5) calc(var(--u)*5.5) 0}
.top{display:flex;align-items:center;justify-content:space-between;gap:calc(var(--u)*3)}
.logo{width:calc(var(--u)*30);background:var(--cream);border:calc(var(--u)*.5) solid var(--ink);border-radius:999px;padding:calc(var(--u)*1.2) calc(var(--u)*2.4)}
.logo svg{width:100%;height:auto;display:block}
.laurel{display:flex;align-items:center;gap:calc(var(--u)*.6)}
.laurel svg{width:calc(var(--u)*4.6);height:auto}.laurel svg+span+svg{transform:scaleX(-1)}
.laurel span{font:800 calc(var(--u)*2.7)/1.15 'Poppins';letter-spacing:.08em;text-align:center}
.eb{margin-top:calc(var(--u)*3.2);font:800 calc(var(--u)*3.2)/1 'Poppins';letter-spacing:.12em;text-transform:uppercase}
h1{margin-top:calc(var(--u)*1.8);font:800 calc(var(--u)*7.4)/1.02 'Poppins';letter-spacing:-.04em;animation:hsx-rise .6s .1s both}
.revs{margin-top:calc(var(--u)*3);display:grid;gap:calc(var(--u)*2.4)}
.rev{background:#fff;border:calc(var(--u)*.6) solid var(--ink);border-radius:calc(var(--u)*4);padding:calc(var(--u)*2.4) calc(var(--u)*3.4);
  box-shadow:calc(var(--u)*1.1) calc(var(--u)*1.1) 0 var(--ink);animation:hsx-drop .55s cubic-bezier(.2,1.5,.4,1) both,hsx-glow 7.2s ease-in-out infinite}
.rev:nth-child(1){animation-delay:.5s,3.2s}.rev:nth-child(2){animation-delay:1.1s,5.6s}.rev:nth-child(3){animation-delay:1.7s,8s}
@keyframes hsx-drop{from{opacity:0;transform:translateY(calc(var(--u)*-8)) rotate(-2deg)}to{opacity:1;transform:none}}
@keyframes hsx-glow{0%,100%{box-shadow:calc(var(--u)*1.1) calc(var(--u)*1.1) 0 var(--ink)}8%,24%{box-shadow:calc(var(--u)*1.1) calc(var(--u)*1.1) 0 var(--ink),0 0 0 calc(var(--u)*1.4) rgba(255,255,255,.7)}33%{box-shadow:calc(var(--u)*1.1) calc(var(--u)*1.1) 0 var(--ink)}}
.rev .meta{display:flex;align-items:center;justify-content:space-between}
.stars{display:flex;gap:calc(var(--u)*.6)}
.st{width:calc(var(--u)*4);height:calc(var(--u)*4);fill:var(--y)}.st.off{fill:#ddd6c7}
.rev .src{font:700 calc(var(--u)*2.8)/1 'Poppins';color:var(--muted)}
.rev q{display:block;margin-top:calc(var(--u)*1.3);font:700 calc(var(--u)*3.3)/1.25 'Poppins';letter-spacing:-.01em;quotes:'\\201C' '\\201D'}
.rev mark{background:linear-gradient(transparent 58%,var(--y) 58%,var(--y) 92%,transparent 92%) no-repeat 0 0/0 100%;color:inherit;
  animation:hsx-mark .7s ease-out both}
.rev:nth-child(1) mark{animation-delay:1.2s}.rev:nth-child(2) mark{animation-delay:1.8s}.rev:nth-child(3) mark{animation-delay:2.4s}
@keyframes hsx-mark{to{background-size:100% 100%}}
html.is-still .rev mark{background-size:100% 100%}
.rev .who{margin-top:calc(var(--u)*1);font:700 calc(var(--u)*2.6)/1.25 'Poppins';color:var(--muted)}
.bottom{margin-top:auto;padding-top:calc(var(--u)*2.4);padding-bottom:max(calc(var(--u)*4),env(safe-area-inset-bottom))}
.cta{background:var(--ink);color:var(--y);border-color:var(--ink);box-shadow:calc(var(--u)*1) calc(var(--u)*1) 0 #fff;position:relative;overflow:hidden;
  animation:hsx-pulse 2.2s ease-in-out 2.6s infinite,hsx-rise .6s .4s both}
.cta:after{content:'';position:absolute;top:-20%;bottom:-20%;width:30%;left:-40%;transform:skewX(-20deg);
  background:linear-gradient(90deg,transparent,rgba(255,255,255,.4),transparent);animation:hsx-shine 2.4s ease-in-out 2.2s infinite}
@keyframes hsx-shine{0%{left:-40%}40%,100%{left:120%}}
.fine{margin-top:calc(var(--u)*2);text-align:center;font:600 calc(var(--u)*2.5)/1.35 'Poppins';color:var(--ink)}
"""
    import html as _h
    cards = []
    for r, excerpt, mark in picks:
        q = _h.escape(excerpt).replace(_h.escape(mark), f"<mark>{_h.escape(mark)}</mark>", 1)
        cards.append(
            f'<article class="rev"><div class="meta"><span class="stars" role="img" aria-label="{r["stars"]} out of 5 stars from this reviewer">{stars_svg(r["stars"])}</span>'
            f'<span class="src">{review_src_09(r)}</span></div>'
            f'<q>{q}</q><p class="who">{review_who_09(r)}</p></article>')
    body_html = f"""
<header class="top">
  <div class="logo" aria-label="Housueioae">{logo_svg()}</div>
  <div class="laurel">{LAUREL}<span>XYLITOL-FREE<br>FORMULA</span>{LAUREL}</div>
</header>
<p class="eb">Real reviews of daily dental sprays</p>
<h1>Why dog parents switch<br>to a daily spray.</h1>
<div class="revs">{"".join(cards)}</div>
<footer class="bottom">
  <button class="cta" type="button">Try the Daily Spray {ARROW}</button>
  <p class="fine">Word-for-word reviews of other brands&rsquo; sprays, not of Housueioae. &middot; <b>Free standard shipping</b></p>
</footer>
"""
    return {
        "id": "09",
        "slug": "why-they-switch",
        "title": "Why dog parents switch to a daily spray.",
        "bundle": None,
        "no_price": True,
        "claims": ("free_shipping", "category_reviews"),
        "stills": "base",
        "css": css,
        "body": body_html,
        "js": "",
    }


PHOTO_10 = "hsx-10-owner-retriever.jpg"  # AI scene (Nano Banana 2 via Kie.ai, the real pack photo as reference), 1080x1935


def card_10() -> dict:
    """Kissable breath at home: a dog parent, her golden retriever and the bottle, plus the three ingredients.

    Owner's brief: "generate another one with this image" (an AI image of a
    woman in vet scrubs, in a "Veterinary Care" clinic, holding the bottle by
    a golden retriever, with "Keep your pet's smile healthy!" and three
    ingredient icons). A person in scrubs holding the product in a clinic
    reads as a veterinary endorsement nobody has given (FTC Endorsement
    Guides, 16 CFR 255; CLAIMS-CHECKLIST "Vet authority": keep the product
    out of a vet's hands), and its baked-in text misspells the brand. So the
    scene was regenerated at home: the same idea (a smiling woman, a happy
    golden retriever, the real yellow bottle held up to camera) with a dog
    parent in a sweater, no clinic, no text. The layout keeps the
    reference's structure: brand, a bold name, a hand-written line with a
    yellow swoosh, and the three ingredients with round yellow icons
    (green tea polyphenols, Lactobacillus ferment, fresh mint/menthol: the
    label's own). Motion: the ingredients pop in, yellow burst strokes and a
    light glint at the bottle, a heart floats up from the dog. No price;
    free standard shipping (live).
    """
    photo = img_data_uri(PHOTO_10, width=900, quality=80)
    css = """
.stage{background:#f3f1ec;color:var(--ink);padding:0}
.photo{position:absolute;top:0;bottom:0;left:50%;height:100%;aspect-ratio:1080/1935;transform:translateX(-50%)}
.photo>img{width:100%;height:100%;object-fit:cover}
.scrim-t{position:absolute;left:0;right:0;top:0;height:46%;background:linear-gradient(rgba(250,248,243,.92),rgba(250,248,243,.78) 55%,rgba(250,248,243,0));pointer-events:none}
.scrim-b{position:absolute;left:0;right:0;bottom:0;height:24%;background:linear-gradient(rgba(26,26,26,0),rgba(26,26,26,.6) 50%,rgba(26,26,26,.85));pointer-events:none}
.top,.bottom{position:absolute;left:calc(var(--u)*6);right:calc(var(--u)*6);z-index:3}
.top{top:calc(var(--u)*5)}
.logo{width:calc(var(--u)*36)}.logo svg{width:100%;height:auto;display:block}
h1{margin-top:calc(var(--u)*3.4);font:800 calc(var(--u)*9.6)/1 'Poppins';letter-spacing:-.04em;animation:hsx-rise .6s .1s both}
.script{position:relative;display:inline-block;margin-top:calc(var(--u)*2.4);font:italic 700 calc(var(--u)*5.2)/1.1 'Poppins';letter-spacing:-.02em;
  transform:rotate(-3deg);transform-origin:left;animation:hsx-rise .6s .25s both}
.script svg{position:absolute;left:0;bottom:calc(var(--u)*-3);width:100%;height:calc(var(--u)*3.2);overflow:visible}
.script path{stroke-dasharray:120;stroke-dashoffset:120;animation:hsx-draw .7s .7s ease-out forwards}
html.is-still .script path{stroke-dashoffset:0}
@keyframes hsx-draw{to{stroke-dashoffset:0}}
.ingr{margin-top:calc(var(--u)*5.4);display:grid;gap:calc(var(--u)*1.8);width:max-content}
.ingr li{list-style:none;display:flex;align-items:center;gap:calc(var(--u)*2.2);font:700 calc(var(--u)*3.4)/1.12 'Poppins';
  opacity:0;animation:hsx-in .5s cubic-bezier(.2,1.6,.4,1) forwards}
.ingr li:nth-child(1){animation-delay:.9s}.ingr li:nth-child(2){animation-delay:1.15s}.ingr li:nth-child(3){animation-delay:1.4s}
html.is-still .ingr li{opacity:1}
@keyframes hsx-in{from{opacity:0;transform:translateX(calc(var(--u)*-8)) scale(.8)}to{opacity:1;transform:none}}
.ingr .ic{flex:none;width:calc(var(--u)*10);height:calc(var(--u)*10);border-radius:50%;background:var(--y);border:calc(var(--u)*.55) solid var(--ink);
  display:flex;align-items:center;justify-content:center;box-shadow:0 calc(var(--u)*.6) calc(var(--u)*1.4) rgba(0,0,0,.18)}
.ingr .ic svg{width:58%;height:auto}
.ingr span small{display:block;font-weight:600;font-size:.86em;color:var(--muted)}
.burst{position:absolute;left:70%;top:45.5%;width:calc(var(--u)*10);z-index:2;animation:hsx-burst 1.6s ease-in-out 1.6s infinite}
.burst svg{width:100%;height:auto;display:block}
@keyframes hsx-burst{0%,100%{transform:scale(1);opacity:1}50%{transform:scale(1.25) rotate(-6deg);opacity:.75}}
.glint{position:absolute;left:84.5%;top:50.5%;width:calc(var(--u)*7);height:calc(var(--u)*7);z-index:2;color:#fff;
  filter:drop-shadow(0 0 calc(var(--u)*1) rgba(255,200,60,.9));animation:hsx-glint 2.8s ease-in-out 2s infinite}
.glint svg{width:100%;height:100%;display:block}
@keyframes hsx-glint{0%,60%,100%{transform:scale(0) rotate(0);opacity:0}75%{transform:scale(1) rotate(60deg);opacity:1}}
.heart{position:absolute;left:44%;top:44%;width:calc(var(--u)*9);color:var(--r);z-index:2;opacity:0;animation:hsx-heart 3.6s ease-out 2.4s infinite}
.heart svg{width:100%;height:auto;display:block;filter:drop-shadow(0 calc(var(--u)*.5) calc(var(--u)*1) rgba(0,0,0,.25))}
@keyframes hsx-heart{0%{opacity:0;transform:translateY(calc(var(--u)*3)) scale(.4)}12%{opacity:1;transform:scale(1.1)}60%{opacity:1;transform:translateY(calc(var(--u)*-6)) scale(1)}80%,100%{opacity:0;transform:translateY(calc(var(--u)*-9))}}
.bottom{bottom:max(calc(var(--u)*5),env(safe-area-inset-bottom))}
.cta{position:relative;overflow:hidden;animation:hsx-pulse 2.2s ease-in-out 1.6s infinite,hsx-rise .6s .5s both}
.cta:after{content:'';position:absolute;top:-20%;bottom:-20%;width:30%;left:-40%;transform:skewX(-20deg);
  background:linear-gradient(90deg,transparent,rgba(255,255,255,.85),transparent);animation:hsx-shine 2.4s ease-in-out 1s infinite}
@keyframes hsx-shine{0%{left:-40%}40%,100%{left:120%}}
.fine{margin-top:calc(var(--u)*2.6);text-align:center;font:600 calc(var(--u)*2.9)/1.4 'Poppins';color:#f1ead9}
.fine b{color:var(--y)}
"""
    swoosh = ('<svg viewBox="0 0 100 10" preserveAspectRatio="none" aria-hidden="true"><path d="M2 7C30 2 62 1 98 5" fill="none" stroke="#F5B400" '
              'stroke-width="3.4" stroke-linecap="round" pathLength="120"/></svg>')
    burst = ('<svg viewBox="0 0 40 40" aria-hidden="true"><g stroke="#F5B400" stroke-width="4.2" stroke-linecap="round">'
             '<path d="M6 30 15 22"/><path d="M14 8l5 11"/><path d="M30 4l-3 13"/></g></svg>')
    ingr = "".join(f'<li><span class="ic">{icon}</span><span>{name}<small>{sub}</small></span></li>' for icon, name, sub in INGREDIENTS)
    body_html = f"""
<div class="photo" aria-hidden="true"><img src="{photo}" alt="">
  <span class="burst">{burst}</span><span class="glint">{SPARKLE}</span><span class="heart">{HEART}</span>
</div>
<div class="scrim-t" aria-hidden="true"></div><div class="scrim-b" aria-hidden="true"></div>
<header class="top">
  <div class="logo" aria-label="Housueioae">{logo_svg()}</div>
  <h1>Pet Tooth Spray<br>for Fresh Breath</h1>
  <p class="script">Closer kisses, no brushing!{swoosh}</p>
  <ul class="ingr" aria-label="What's inside">{ingr}</ul>
</header>
<footer class="bottom">
  <button class="cta" type="button">Get Kissable Breath {ARROW}</button>
  <p class="fine"><b>Free standard shipping</b> on every order &middot; Xylitol-free</p>
</footer>
"""
    return {
        "id": "10",
        "slug": "kissable-at-home",
        "title": "Pet Tooth Spray for Fresh Breath",
        "bundle": None,
        "no_price": True,
        "claims": ("free_shipping",),
        "stills": "base",
        "css": css,
        "body": body_html,
        "js": "",
    }


CARDS = {"01": card_01, "02": card_02, "03": card_03, "04": card_04, "05": card_05, "06": card_06, "07": card_07, "08": card_08, "09": card_09, "10": card_10}


def render(c: dict) -> str:
    return page(card_id=c["id"], slug=c["slug"], title=c["title"], css=c["css"],
                body=c["body"], js=c.get("js", ""), stills=c.get("stills", "base"))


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
