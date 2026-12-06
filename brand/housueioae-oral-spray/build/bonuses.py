#!/usr/bin/env python3
"""Build the four Housueioae bonus PDFs and their cover images.

Outputs (paths relative to brand/housueioae-oral-spray/):
  bonuses/src/<name>.html     self-contained HTML (fonts, logo and art inlined)
  bonuses/src/render.js       Playwright renderer called by this script
  bonuses/<name>.pdf          US Letter PDFs
  bonuses/covers/<name>.png   1200x1553 cover images for sales-page mockups

Usage:  python3 build/bonuses.py
Needs:  Node with Playwright + Chromium, the Poppins TTFs in ~/.fonts.
Optional: pypdf (page-count check), Pillow (cover size check).
"""
import base64
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "bonuses")
SRC = os.path.join(OUT, "src")
COVERS = os.path.join(OUT, "covers")
LOGO_DIR = os.path.join(ROOT, "logo")
FONT_DIR = os.path.expanduser("~/.fonts")

SUN, INK, RED, CREAM, WHITE = "#F5B400", "#1A1A1A", "#E31C23", "#FFF8E8", "#FFFFFF"

EMAIL = "support@housueioae.com"
PHONE = "+1 (507) 650-6299"
COMPANY = "HONGKONG CLOUDSAIL TECHNOLOGY CO., LIMITED"
FOOTER_LEFT = "Housueioae · support@housueioae.com"
SAFETY = ("Stop using the spray and call your vet if your dog vomits, has diarrhea, "
          "drools a lot, paws at the mouth, or seems unwell.")
DISCLAIMER = ("General information for dog parents, not veterinary advice. Housueioae Pet Tooth "
              "Cleaning Spray is a daily oral care product, not a medicine. Ask your vet about your own pet.")
CATS = ("The spray is made with dogs in mind. Ask your vet before using it on a cat; "
        "cats can be sensitive to strong scents like mint.")
TARTAR = "It cannot remove hard tartar; only a professional cleaning at the vet can."
INGREDIENTS = ("Camellia Sinensis Leaf Extract (tea polyphenols), Lactobacillus Ferment Lysate, menthol, "
               "water, glycerin, sorbitol, PEG-40 Hydrogenated Castor Oil, erythritol, sodium benzoate, "
               "flavor, sodium saccharin, disodium EDTA")

SOURCES = {
    "avma": ("AVMA, Pet dental care",
             "https://www.avma.org/resources-tools/pet-owners/petcare/pet-dental-care"),
    "aaha": ("AAHA, Healthy mouth, healthy pet: why dental care matters",
             "https://www.aaha.org/resources/healthy-mouth-healthy-pet-why-dental-care-matters/"),
    "aaha2019": ("AAHA, 2019 AAHA Dental Care Guidelines for Dogs and Cats",
                 "https://www.aaha.org/wp-content/uploads/globalassets/02-guidelines/dental/aaha_dental_guidelines.pdf"),
    "aspca": ("ASPCA Animal Poison Control, People foods to avoid feeding your pets",
              "https://www.aspca.org/pet-care/aspca-poison-control/people-foods-avoid-feeding-your-pets"),
}

# AVMA, Pet dental care: signs of dental problems that need a vet visit (paraphrased faithfully).
AVMA_SIGNS = [
    ("nose", "Bad breath"),
    ("tooth", "Broken or loose teeth"),
    ("tooth", "Extra teeth or retained baby teeth"),
    ("eye", "Teeth that are discolored or covered in tartar"),
    ("bowl", "Abnormal chewing, drooling, or dropping food from the mouth"),
    ("bowl", "Reduced appetite or refusal to eat"),
    ("alert", "Pain in or around the mouth"),
    ("drop", "Bleeding from the mouth"),
    ("alert", "Swelling in the areas around the mouth"),
]


# --------------------------------------------------------------------------- assets
def font_faces():
    css = []
    for w in (400, 500, 600, 700, 800, 900):
        path = os.path.join(FONT_DIR, f"Poppins-{w}.ttf")
        if os.path.exists(path):
            with open(path, "rb") as fh:
                b64 = base64.b64encode(fh.read()).decode("ascii")
            src = f"url(data:font/ttf;base64,{b64}) format('truetype')"
        else:  # fall back to the installed font by name
            src = "local('Poppins')"
        css.append(f"@font-face{{font-family:'Poppins';font-style:normal;font-weight:{w};src:{src}}}")
    return "\n".join(css)


def logo(name, cls="", height=None):
    with open(os.path.join(LOGO_DIR, name), encoding="utf-8") as fh:
        svg = fh.read().strip()
    svg = re.sub(r"<title>.*?</title>", "", svg, flags=re.S)
    svg = re.sub(r'(<svg[^>]*?)\s+width="[^"]*"\s+height="[^"]*"', r"\1", svg, count=1)
    style = f' style="height:{height}px;width:auto"' if height else ""
    return svg.replace("<svg ", f'<svg class="{cls}" aria-hidden="true"{style} ', 1)


ICONS = {
    "hand": f'<path d="M17 42C12 38 9 31 9 26V19a3 3 0 0 1 6 0v5V11a3 3 0 0 1 6 0v11V8a3 3 0 0 1 6 0v14V10a3 3 0 0 1 6 0v14v-8a3 3 0 0 1 6 0v12c0 8-5 14-11 14z" fill="{SUN}"/>',
    "sound": f'<path d="M7 19h7l10-8v26l-10-8H7z" fill="{SUN}"/><path d="M30 18c3 4 3 8 0 12M35 13c6 7 6 15 0 22"/>',
    "nose": f'<path d="M10 29c0-8 28-8 28 0 0 8-8 13-14 13s-14-5-14-13z" fill="{INK}"/><path d="M16 17c-3-3 3-5 0-9M24 15c-3-3 3-5 0-9M32 17c-3-3 3-5 0-9"/>',
    "brush": f'<g transform="rotate(-40 24 24)"><rect x="2" y="25" width="27" height="6" rx="3" fill="{SUN}"/><rect x="29" y="23" width="16" height="10" rx="3" fill="#fff"/><path d="M33 23v-7M37 23v-7M41 23v-7"/></g>',
    "clock": f'<circle cx="24" cy="27" r="16" fill="{SUN}"/><path d="M24 18v9l6 4M19 5h10M24 5v6"/>',
    "bowl": f'<circle cx="17" cy="19" r="4" fill="#fff"/><circle cx="25.5" cy="16" r="4" fill="#fff"/><circle cx="33" cy="20" r="3.5" fill="#fff"/><path d="M5 24h38c0 9-8 16-19 16S5 33 5 24z" fill="{SUN}"/>',
    "heart": f'<path d="M24 41C11 32 6 25 6 18a9 9 0 0 1 18-3 9 9 0 0 1 18 3c0 7-5 14-18 23z" fill="{SUN}"/>',
    "star": f'<path d="M24 5l5.6 11.6 12.6 1.7-9.2 8.8 2.3 12.6L24 33.6l-11.3 6.1 2.3-12.6-9.2-8.8 12.6-1.7z" fill="{SUN}"/>',
    "check": f'<circle cx="24" cy="24" r="18" fill="{SUN}"/><path d="M16 24.5l5.5 5.5L32 19" stroke-width="3.6"/>',
    "cross": f'<circle cx="24" cy="24" r="18" fill="#fff"/><path d="M17.5 17.5l13 13M30.5 17.5l-13 13" stroke-width="3.6"/>',
    "alert": f'<path d="M24 6L43 39H5z" fill="{SUN}"/><path d="M24 18v10M24 33.5v.5" stroke-width="3.6"/>',
    "mail": f'<rect x="5" y="11" width="38" height="27" rx="5" fill="{SUN}"/><path d="M7 14l17 13 17-13"/>',
    "phone": f'<rect x="14" y="5" width="20" height="38" rx="5" fill="{SUN}"/><path d="M21 37h6"/>',
    "snow": '<path d="M24 5v38M7.5 14.5l33 19M7.5 33.5l33-19M19 8l5 4 5-4M19 40l5-4 5 4"/>',
    "fridge": f'<rect x="11" y="4" width="26" height="40" rx="5" fill="#fff"/><path d="M11 19h26M16 10v4M16 24v7"/>',
    "calendar": f'<rect x="6" y="10" width="36" height="32" rx="5" fill="#fff"/><path d="M6 15a5 5 0 0 1 5-5h26a5 5 0 0 1 5 5v5H6z" fill="{SUN}"/><path d="M15 5v9M33 5v9M14 28h4M22 28h4M30 28h4M14 35h4M22 35h4"/>',
    "search": '<circle cx="20" cy="20" r="12" fill="#fff"/><path d="M29 29l12 12" stroke-width="5"/>',
    "tooth": '<path d="M15 7c-6 0-9 5-8 11 1 6 3 9 4 15 1 5 2 9 5 9 3 0 3-6 5-10 1-2 5-2 6 0 2 4 2 10 5 10 3 0 4-4 5-9 1-6 3-9 4-15 1-6-2-11-8-11-4 0-6 2-9 2s-5-2-9-2z" fill="#fff"/>',
    "sun": f'<circle cx="24" cy="24" r="8" fill="{SUN}"/><path d="M24 4v6M24 38v6M4 24h6M38 24h6M9.9 9.9l4.2 4.2M33.9 33.9l4.2 4.2M9.9 38.1l4.2-4.2M33.9 14.1l4.2-4.2"/>',
    "paw": f'<g stroke="none" fill="{INK}"><ellipse cx="24" cy="32" rx="10" ry="8"/><circle cx="11.5" cy="21" r="4.2"/><circle cx="19" cy="12.5" r="4.2"/><circle cx="29" cy="12.5" r="4.2"/><circle cx="36.5" cy="21" r="4.2"/></g>',
    "spray": f'<rect x="11" y="21" width="19" height="23" rx="5" fill="#fff"/><rect x="11" y="28" width="19" height="9" fill="{SUN}" stroke="none"/><rect x="11" y="21" width="19" height="23" rx="5"/><path d="M15 21v-5h11v5M14 10h12v6H14zM26 12h4"/><g fill="{INK}" stroke="none"><circle cx="35" cy="9" r="1.8"/><circle cx="39.5" cy="13.5" r="1.8"/><circle cx="35" cy="17" r="1.5"/><circle cx="43" cy="8" r="1.4"/></g>',
    "eye": f'<path d="M4 24s7-12 20-12 20 12 20 12-7 12-20 12S4 24 4 24z" fill="#fff"/><circle cx="24" cy="24" r="6" fill="{INK}"/>',
    "leaf": f'<path d="M9 39C9 21 21 9 40 8c0 18-11 31-31 31z" fill="{SUN}"/><path d="M9 39L28 20"/>',
    "scissors": '<circle cx="11" cy="34" r="6" fill="#fff"/><circle cx="11" cy="14" r="6" fill="#fff"/><path d="M16 31L43 12M16 17l27 19"/>',
    "pencil": f'<path d="M8 40l3-10L33 8l7 7-22 22z" fill="{SUN}"/><path d="M29 12l7 7M11 30l7 7"/>',
    "oven": f'<rect x="6" y="6" width="36" height="36" rx="5" fill="#fff"/><rect x="12" y="18" width="24" height="18" rx="3" fill="{SUN}"/><path d="M13 12h4M22 12h4M31 12h4"/>',
    "drop": f'<path d="M24 5C18 15 11 22 11 30a13 13 0 0 0 26 0c0-8-7-15-13-25z" fill="{SUN}"/>',
    "smile": f'<circle cx="24" cy="24" r="18" fill="{SUN}"/><circle cx="18" cy="20" r="2.2" fill="{INK}" stroke="none"/><circle cx="30" cy="20" r="2.2" fill="{INK}" stroke="none"/><path d="M16 28c4 5 12 5 16 0"/>',
    "turn": '<path d="M14 15h15a10 10 0 0 1 0 20H12"/><path d="M19 9l-6 6 6 6"/>',
    "kiss": f'<circle cx="16" cy="29" r="11" fill="{SUN}"/><circle cx="32" cy="29" r="11" fill="#fff"/><path d="M24 15c-2-3-7-2-7 2 0 3 7 7 7 7s7-4 7-7c0-4-5-5-7-2z" fill="{RED}" stroke-width="2"/>',
    "gift": f'<rect x="7" y="19" width="34" height="23" rx="3" fill="{SUN}"/><rect x="5" y="13" width="38" height="8" rx="2" fill="#fff"/><path d="M24 13v29M24 13c-4-7-12-6-10-1 1 2 6 1 10 1zM24 13c4-7 12-6 10-1-1 2-6 1-10 1z"/>',
    "chat": f'<path d="M8 9h32a4 4 0 0 1 4 4v17a4 4 0 0 1-4 4H22l-9 7v-7H8a4 4 0 0 1-4-4V13a4 4 0 0 1 4-4z" fill="{SUN}"/>',
    "stop": f'<path d="M17 5h14l12 12v14L31 43H17L5 31V17z" fill="{RED}"/><path d="M15 24h18" stroke="#fff" stroke-width="5"/>',
    "cat": f'<path d="M9 41c0-7 1-14 2-20L9 7l10 6c3-1 7-1 10 0l10-6-2 14c1 6 2 13 2 20z" fill="#fff"/><circle cx="19" cy="27" r="2.2" fill="{INK}" stroke="none"/><circle cx="29" cy="27" r="2.2" fill="{INK}" stroke="none"/><path d="M22 32l2 2 2-2"/>',
    "dog2": f'<g stroke="none" fill="{INK}"><ellipse cx="14" cy="34" rx="7" ry="5.5"/><circle cx="6.5" cy="27" r="2.8"/><circle cx="11.5" cy="22" r="2.8"/><circle cx="17.5" cy="22" r="2.8"/><circle cx="22" cy="27" r="2.8"/><ellipse cx="34" cy="20" rx="7" ry="5.5"/><circle cx="26.5" cy="13" r="2.8"/><circle cx="31.5" cy="8" r="2.8"/><circle cx="37.5" cy="8" r="2.8"/><circle cx="42" cy="13" r="2.8"/></g>',
    "lip": f'<path d="M5 18c8-4 30-4 38 0-3 12-11 20-19 20S8 30 5 18z" fill="#fff"/><path d="M5 18c8-4 30-4 38 0"/><path d="M11 20.5v5M17 21.5v6M24 22v6M31 21.5v6M37 20.5v5"/><path d="M9 10c5 3 25 3 30 0" stroke="{SUN}" stroke-width="5"/>',
}


def icon(name, size=28, cls=""):
    return (f'<svg class="ic {cls}" viewBox="0 0 48 48" width="{size}" height="{size}" fill="none" '
            f'stroke="{INK}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            f'{ICONS[name]}</svg>')


def star4(cx, cy, r, fill=WHITE, stroke=INK, sw=4):
    k = 0.3 * r
    pts = [(cx, cy - r), (cx + k, cy - k), (cx + r, cy), (cx + k, cy + k),
           (cx, cy + r), (cx - k, cy + k), (cx - r, cy), (cx - k, cy - k)]
    d = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z"
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>'


def dog_face(x=0, y=0, s=1.0, patch=True):
    """Friendly front-facing dog head. Local box roughly 34..326 x 62..292."""
    patch_svg = (f'<path d="M204 116C232 104 262 122 264 150C266 178 244 192 222 188C198 184 186 164 188 144C189 130 194 120 204 116Z" fill="{SUN}"/>'
                 if patch else "")
    return f"""<g transform="translate({x} {y}) scale({s})">
<path d="M128 74C92 66 52 84 40 130C28 176 36 226 66 244C92 258 112 236 112 206L112 120Z" fill="{INK}"/>
<path d="M232 74C268 66 308 84 320 130C332 176 324 226 294 244C268 258 248 236 248 206L248 120Z" fill="{INK}"/>
<path d="M180 62C250 62 288 110 288 172C288 240 240 292 180 292C120 292 72 240 72 172C72 110 110 62 180 62Z" fill="{CREAM}" stroke="{INK}" stroke-width="7"/>
{patch_svg}
<path d="M118 126q18-11 36 0M206 126q18-11 36 0" fill="none" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>
<circle cx="138" cy="154" r="13" fill="{INK}"/><circle cx="142.5" cy="149" r="4.5" fill="#fff"/>
<circle cx="222" cy="154" r="13" fill="{INK}"/><circle cx="226.5" cy="149" r="4.5" fill="#fff"/>
<ellipse cx="180" cy="224" rx="66" ry="50" fill="#fff" stroke="{INK}" stroke-width="6"/>
<path d="M169 238c0 26 22 26 22 0z" fill="{RED}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>
<path d="M154 198c0-14 52-14 52 0 0 14-15 25-26 25s-26-11-26-25z" fill="{INK}"/>
<ellipse cx="168" cy="196" rx="7" ry="3.5" fill="#fff" opacity=".85"/>
<path d="M180 222v10M152 232c7 11 20 11 28 4 8 7 21 7 28-4" fill="none" stroke="{INK}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>
</g>"""


def bottle(x=0, y=0, s=1.0, mist=True, rot=0):
    """Pump-spray bottle. Local box roughly 20..126 x 40..290, nozzle at (126, 60)."""
    mist_svg = ""
    if mist:
        dots = [(138, 52, 4), (147, 63, 5.5), (141, 75, 3.5), (159, 48, 3.5), (164, 62, 4.5),
                (159, 77, 3), (177, 55, 3), (181, 69, 3.5), (193, 62, 2.5)]
        mist_svg = "".join(f'<circle cx="{a}" cy="{b}" r="{r}" fill="#fff" stroke="{INK}" stroke-width="2.5"/>'
                           for a, b, r in dots)
    return f"""<g transform="translate({x} {y}) rotate({rot}) scale({s})">
<rect x="96" y="54" width="30" height="13" rx="5" fill="{INK}"/>
<path d="M40 40h50a10 10 0 0 1 10 10v32H30V50a10 10 0 0 1 10-10z" fill="{INK}"/>
<rect x="42" y="80" width="56" height="24" rx="5" fill="{INK}"/>
<rect x="20" y="102" width="100" height="188" rx="28" fill="#fff"/>
<path d="M20 150h100v100H20z" fill="{SUN}"/>
<circle cx="70" cy="190" r="22" fill="{CREAM}" stroke="{INK}" stroke-width="4"/>
<path d="M59 186c0-6 22-6 22 0 0 6-6 10-11 10s-11-4-11-10z" fill="{INK}"/>
<rect x="44" y="224" width="52" height="6" rx="3" fill="{INK}"/>
<rect x="54" y="235" width="32" height="5" rx="2.5" fill="{INK}" opacity=".55"/>
<rect x="20" y="102" width="100" height="188" rx="28" fill="none" stroke="{INK}" stroke-width="6"/>
<rect x="31" y="114" width="9" height="26" rx="4.5" fill="{SUN}" opacity=".55"/>
{mist_svg}
</g>"""


def svg(viewbox, body, cls="", style=""):
    st = f' style="{style}"' if style else ""
    return (f'<svg class="{cls}" viewBox="{viewbox}" preserveAspectRatio="xMidYMax meet" '
            f'xmlns="http://www.w3.org/2000/svg" aria-hidden="true"{st}>{body}</svg>')


# --------------------------------------------------------------------------- cover art
def art_method():
    body = (f'<circle cx="345" cy="272" r="196" fill="{CREAM}" opacity=".4"/>'
            + dog_face(95, 128, 1.0)
            + f'<ellipse cx="532" cy="474" rx="74" ry="9" fill="{INK}" opacity=".16"/>'
            + bottle(455, 168, 1.05)
            + f'<circle cx="628" cy="104" r="56" fill="{INK}"/>'
            + f'<text x="628" y="113" text-anchor="middle" font-family="Poppins" font-weight="900" font-size="48" fill="{SUN}">10</text>'
            + f'<text x="628" y="137" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="12.5" letter-spacing="2" fill="{CREAM}">SECONDS</text>'
            + star4(420, 322, 17) + star4(112, 140, 13) + star4(688, 250, 11) + star4(452, 120, 9))
    return svg("0 0 720 480", body)


def art_tracker():
    cells = []
    x0, y0, cw, ch, gx, gy = 122, 170, 52, 48, 6.8, 8
    for d in range(1, 31):
        i, j = (d - 1) % 6, (d - 1) // 6
        cx, cy = x0 + i * (cw + gx), y0 + j * (ch + gy)
        if d <= 19:
            cells.append(f'<rect x="{cx:.1f}" y="{cy}" width="{cw}" height="{ch}" rx="10" fill="{CREAM}"/>'
                         f'<circle cx="{cx + 26:.1f}" cy="{cy + 24}" r="15" fill="{SUN}" stroke="{INK}" stroke-width="3"/>'
                         f'<path d="M{cx + 19:.1f} {cy + 24.5}l5 5 9-10" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>')
        elif d == 20:
            cells.append(f'<rect x="{cx:.1f}" y="{cy}" width="{cw}" height="{ch}" rx="10" fill="#fff" stroke="{INK}" stroke-width="3.5" stroke-dasharray="7 5"/>'
                         f'<text x="{cx + 26:.1f}" y="{cy + 31}" text-anchor="middle" font-family="Poppins" font-weight="800" font-size="19" fill="{INK}">20</text>')
        else:
            cells.append(f'<rect x="{cx:.1f}" y="{cy}" width="{cw}" height="{ch}" rx="10" fill="#fff" stroke="#CFCFCF" stroke-width="2.5"/>'
                         f'<text x="{cx + 26:.1f}" y="{cy + 31}" text-anchor="middle" font-family="Poppins" font-weight="600" font-size="17" fill="#9A9A9A">{d}</text>')
    score = []
    for k in range(1, 6):
        cx = 522 + (k - 1) * 40
        if k == 5:
            score.append(f'<circle cx="{cx}" cy="86" r="17" fill="{SUN}"/>'
                         f'<text x="{cx}" y="93" text-anchor="middle" font-family="Poppins" font-weight="800" font-size="19" fill="{INK}">5</text>')
        else:
            score.append(f'<circle cx="{cx}" cy="86" r="16" fill="none" stroke="{CREAM}" stroke-width="3"/>'
                         f'<text x="{cx}" y="93" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="17" fill="{CREAM}">{k}</text>')
    body = (f'<circle cx="360" cy="270" r="200" fill="{SUN}" opacity=".13"/>'
            f'<g transform="rotate(-5 300 270)">'
            f'<rect x="100" y="80" width="390" height="380" rx="28" fill="#fff"/>'
            f'<path d="M100 150V108a28 28 0 0 1 28-28h334a28 28 0 0 1 28 28v42z" fill="{SUN}"/>'
            f'<rect x="160" y="60" width="16" height="44" rx="8" fill="{CREAM}" stroke="{INK}" stroke-width="4"/>'
            f'<rect x="414" y="60" width="16" height="44" rx="8" fill="{CREAM}" stroke="{INK}" stroke-width="4"/>'
            f'<text x="295" y="130" text-anchor="middle" font-family="Poppins" font-weight="900" font-size="30" letter-spacing="1" fill="{INK}">30 DAYS</text>'
            + "".join(cells) + "</g>"
            + f'<text x="502" y="52" font-family="Poppins" font-weight="700" font-size="13" letter-spacing="2.5" fill="{CREAM}">KISS TEST</text>'
            + "".join(score)
            + dog_face(452, 200, .68)
            + f'<path d="M640 246C622 233 615 224 615 215a11 11 0 0 1 25-4 11 11 0 0 1 25 4c0 9-7 18-25 31z" fill="{RED}" stroke="{CREAM}" stroke-width="4" stroke-linejoin="round"/>'
            + star4(690, 330, 12, CREAM, CREAM, 2) + star4(62, 180, 10, SUN, SUN, 2) + star4(70, 400, 7, CREAM, CREAM, 2))
    return svg("0 0 720 480", body)


def art_vet():
    rows = []
    widths = [150, 128, 158, 118, 140]
    for r in range(5):
        y = 210 + r * 46
        done = r < 3
        rows.append(f'<rect x="257" y="{y}" width="28" height="28" rx="7" fill="{SUN if done else "#fff"}" stroke="{INK}" stroke-width="4"/>')
        if done:
            rows.append(f'<path d="M263 {y + 14}l6 6 11-12" fill="none" stroke="{INK}" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>')
        rows.append(f'<rect x="300" y="{y + 4}" width="{widths[r]}" height="9" rx="4.5" fill="{INK}" opacity=".85"/>'
                    f'<rect x="300" y="{y + 18}" width="{widths[r] - 50}" height="7" rx="3.5" fill="{INK}" opacity=".25"/>')
    tooth_big = ('<path d="M15 7c-6 0-9 5-8 11 1 6 3 9 4 15 1 5 2 9 5 9 3 0 3-6 5-10 1-2 5-2 6 0 2 4 2 10 5 10 3 0 4-4 5-9 1-6 3-9 4-15 1-6-2-11-8-11-4 0-6 2-9 2s-5-2-9-2z" '
                 f'fill="#fff" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>')
    body = (f'<circle cx="360" cy="268" r="198" fill="{CREAM}" opacity=".4"/>'
            f'<ellipse cx="370" cy="468" rx="190" ry="10" fill="{INK}" opacity=".16"/>'
            f'<rect x="215" y="72" width="290" height="392" rx="26" fill="{INK}"/>'
            f'<rect x="237" y="112" width="246" height="332" rx="12" fill="#fff"/>'
            f'<rect x="295" y="50" width="130" height="52" rx="16" fill="{SUN}" stroke="{INK}" stroke-width="6"/>'
            f'<circle cx="360" cy="68" r="9" fill="{INK}"/>'
            f'<g transform="translate(252 128) scale(1.0)">{tooth_big}</g>'
            f'<rect x="312" y="136" width="150" height="13" rx="6.5" fill="{INK}"/>'
            f'<rect x="312" y="157" width="96" height="9" rx="4.5" fill="{INK}" opacity=".35"/>'
            f'<path d="M257 190h206" stroke="{INK}" stroke-width="3" stroke-dasharray="2 7" stroke-linecap="round"/>'
            + "".join(rows)
            + f'<g transform="translate(478 330)"><path d="M40 40l52 52" stroke="{INK}" stroke-width="24" stroke-linecap="round"/>'
            f'<circle r="64" fill="{CREAM}" stroke="{INK}" stroke-width="11"/>'
            f'<g transform="translate(-36 -38) scale(1.5)">{tooth_big}</g>'
            f'<path d="M-40 -22a46 46 0 0 1 22-20" stroke="#fff" stroke-width="7" fill="none" stroke-linecap="round"/></g>'
            + dog_face(8, 222, .6)
            + star4(548, 168, 15) + star4(190, 96, 12) + star4(620, 250, 9) + star4(84, 196, 8))
    return svg("0 0 720 480", body)


def art_kitchen():
    def berry(cx, cy, r):
        return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{INK}" stroke="{INK}" stroke-width="4"/>'
                f'<circle cx="{cx - r * .35:.1f}" cy="{cy - r * .35:.1f}" r="{r * .28:.1f}" fill="{CREAM}"/>')

    def coin(cx, cy, r):
        return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{SUN}" stroke="{INK}" stroke-width="5"/>'
                f'<circle cx="{cx}" cy="{cy}" r="{r * .48:.1f}" fill="none" stroke="{INK}" stroke-width="3" opacity=".45"/>')

    heap = (
        f'<rect x="440" y="176" width="84" height="34" rx="16" fill="{SUN}" stroke="{INK}" stroke-width="5" transform="rotate(22 482 193)"/>'
        f'<rect x="214" y="178" width="58" height="58" rx="11" fill="{RED}" stroke="{INK}" stroke-width="5" transform="rotate(-14 243 207)"/>'
        + coin(400, 198, 34)
        + f'<path d="M270 252c-9-34 18-64 42-78 5 20 45 38 34 78z" fill="{CREAM}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        f'<path d="M296 208c6-8 12-14 18-18" stroke="#fff" stroke-width="5" stroke-linecap="round" fill="none"/>'
        f'<path d="M352 150c-5-10-22-8-22 5 0 12 22 25 22 25s22-13 22-25c0-13-17-15-22-5z" fill="#fff" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        + berry(462, 228, 17) + berry(362, 236, 15) + berry(240, 240, 14)
    )
    paw = (f'<g transform="translate(330 300) scale(1.25)" fill="{INK}"><ellipse cx="24" cy="32" rx="10" ry="8"/>'
           '<circle cx="11.5" cy="21" r="4.2"/><circle cx="19" cy="12.5" r="4.2"/><circle cx="29" cy="12.5" r="4.2"/><circle cx="36.5" cy="21" r="4.2"/></g>')
    body = (f'<circle cx="360" cy="268" r="200" fill="{CREAM}"/>'
            f'<circle cx="360" cy="268" r="172" fill="none" stroke="{INK}" stroke-width="3" opacity=".12"/>'
            f'<ellipse cx="360" cy="252" rx="168" ry="34" fill="#C99300" stroke="{INK}" stroke-width="7"/>'
            + heap
            + f'<path d="M192 252A168 34 0 0 0 528 252C523 352 450 408 360 408C270 408 197 352 192 252Z" fill="{SUN}" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/>'
            f'<path d="M206 270A156 30 0 0 0 514 270" stroke="{INK}" stroke-width="3" fill="none" opacity=".25"/>'
            + paw
            + f'<path d="M574 128C566 170 548 196 520 222" stroke="{CREAM}" stroke-width="3" fill="none" stroke-dasharray="3 7" stroke-linecap="round"/>'
            f'<g transform="translate(556 44) rotate(14)"><path d="M0 0h84l30 34-30 34H0a12 12 0 0 1-12-12V12A12 12 0 0 1 0 0z" fill="{SUN}" stroke="{CREAM}" stroke-width="4" stroke-linejoin="round"/>'
            f'<circle cx="88" cy="34" r="6.5" fill="{INK}"/>'
            f'<text x="38" y="52" text-anchor="middle" font-family="Poppins" font-weight="900" font-size="46" fill="{INK}">?</text></g>'
            f'<path d="M146 410c-4-14 8-26 16-32 2 8 20 16 16 32z" fill="{CREAM}"/>'
            f'<circle cx="566" cy="392" r="18" fill="{SUN}"/><circle cx="566" cy="392" r="8" fill="none" stroke="{INK}" stroke-width="2.5" opacity=".45"/>'
            + star4(128, 176, 15, SUN, SUN, 2) + star4(612, 286, 12, CREAM, CREAM, 2)
            + star4(176, 84, 8, CREAM, CREAM, 2) + star4(640, 440, 8, SUN, SUN, 2))
    return svg("0 0 720 480", body)


def art_sealed():
    """The mystery bonus, still wrapped: the sales page shows this so the surprise stays sealed."""
    bow = (f'<path d="M360 190c-30-62-112-62-102-14 6 26 60 18 102 14z" fill="{SUN}" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/>'
           f'<path d="M360 190c30-62 112-62 102-14-6 26-60 18-102 14z" fill="{SUN}" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/>'
           f'<path d="M360 190l-34 52M360 190l34 52" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>')
    q = lambda x: (f'<text x="{x}" y="372" text-anchor="middle" font-family="Poppins" font-weight="900" font-size="74" '  # noqa: E731
                   f'fill="{CREAM}" stroke="{INK}" stroke-width="3" paint-order="stroke">?</text>')
    body = (f'<circle cx="360" cy="268" r="200" fill="{CREAM}"/>'
            f'<circle cx="360" cy="268" r="172" fill="none" stroke="{INK}" stroke-width="3" opacity=".12"/>'
            f'<ellipse cx="360" cy="430" rx="150" ry="12" fill="{INK}" opacity=".18"/>'
            f'<rect x="232" y="238" width="256" height="186" rx="14" fill="{RED}" stroke="{INK}" stroke-width="7"/>'
            f'<path d="M244 262h232" stroke="{INK}" stroke-width="3" opacity=".25"/>'
            f'<rect x="212" y="192" width="296" height="60" rx="12" fill="{RED}" stroke="{INK}" stroke-width="7"/>'
            f'<rect x="341" y="192" width="38" height="232" fill="{SUN}" stroke="{INK}" stroke-width="6"/>'
            + q(290) + q(432) + bow
            + f'<path d="M574 128C566 170 548 196 512 214" stroke="{CREAM}" stroke-width="3" fill="none" stroke-dasharray="3 7" stroke-linecap="round"/>'
            f'<g transform="translate(556 44) rotate(14)"><path d="M0 0h84l30 34-30 34H0a12 12 0 0 1-12-12V12A12 12 0 0 1 0 0z" fill="{SUN}" stroke="{CREAM}" stroke-width="4" stroke-linejoin="round"/>'
            f'<circle cx="88" cy="34" r="6.5" fill="{INK}"/>'
            f'<text x="38" y="52" text-anchor="middle" font-family="Poppins" font-weight="900" font-size="46" fill="{INK}">?</text></g>'
            + star4(128, 176, 15, SUN, SUN, 2) + star4(612, 286, 12, CREAM, CREAM, 2)
            + star4(176, 84, 8, CREAM, CREAM, 2) + star4(640, 440, 8, SUN, SUN, 2) + star4(150, 380, 10, CREAM, CREAM, 2))
    return svg("0 0 720 480", body)


# --------------------------------------------------------------------------- inner art
def art_side_spray(good=True):
    if good:
        body = (f'<rect x="0" y="0" width="320" height="230" rx="20" fill="{CREAM}"/>'
                + dog_face(138, 18, .5)
                + bottle(6, 96, .42, mist=False)
                + f'<path d="M66 125Q130 118 196 138" fill="none" stroke="{INK}" stroke-width="3.5" stroke-dasharray="3 8" stroke-linecap="round"/>'
                f'<path d="M184 128l14 10-16 6" fill="none" stroke="{INK}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<g fill="#fff" stroke="{INK}" stroke-width="2"><circle cx="78" cy="118" r="3.5"/><circle cx="88" cy="128" r="4.5"/><circle cx="98" cy="118" r="3"/></g>'
                f'<path d="M66 168h124M66 162v12M190 162v12" stroke="{INK}" stroke-width="2.5" stroke-linecap="round"/>'
                f'<text x="128" y="192" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="14" fill="{INK}">about 10 cm</text>'
                f'<text x="128" y="210" text-anchor="middle" font-family="Poppins" font-weight="500" font-size="12.5" fill="{INK}">(4 inches)</text>')
    else:
        dots = [(160, 74, 3.5), (176, 66, 4), (192, 76, 3), (150, 92, 3), (200, 94, 3.5), (168, 98, 2.5), (186, 58, 2.5)]
        body = (f'<rect x="0" y="0" width="320" height="230" rx="20" fill="#F3F3F3"/>'
                + dog_face(85, 22, .5)
                + bottle(126, 108, .42, mist=False)
                + "".join(f'<circle cx="{a}" cy="{b}" r="{r}" fill="#fff" stroke="{INK}" stroke-width="2"/>' for a, b, r in dots)
                + f'<g transform="translate(250 22)"><circle cx="24" cy="24" r="22" fill="{RED}" stroke="{INK}" stroke-width="3.5"/>'
                f'<path d="M16 16l16 16M32 16L16 32" stroke="#fff" stroke-width="5" stroke-linecap="round"/></g>')
    return svg("0 0 320 230", body, cls="diag")


def art_mouth():
    spec = [(36, 24, 54, "i"), (64, 24, 56, "i"), (94, 34, 86, "c"), (136, 46, 60, "p"),
            (190, 52, 62, "b"), (250, 60, 64, "p"), (318, 84, 66, "m"), (410, 90, 62, "m"), (508, 80, 56, "m")]
    teeth = []
    for x, w, h, k in spec:
        top, bot = 70, 70 + h
        if k == "c":
            d = f"M{x} {top}V{top + h * .55}Q{x + w / 2} {bot + 6} {x + w} {top + h * .55}V{top}Z"
        elif k == "m":
            d = (f"M{x} {top}V{bot - 12}Q{x + w * .25} {bot + 6} {x + w * .5} {bot - 8}"
                 f"Q{x + w * .75} {bot + 6} {x + w} {bot - 12}V{top}Z")
        elif k == "b":  # broken premolar: a chip out of the lower right corner
            d = (f"M{x} {top}V{bot - 10}Q{x} {bot} {x + 10} {bot}H{x + w * .55}"
                 f"L{x + w * .7} {bot - 16}L{x + w} {bot - 22}V{top}Z")
        else:
            d = f"M{x} {top}V{bot - 10}Q{x} {bot} {x + 10} {bot}H{x + w - 10}Q{x + w} {bot} {x + w} {bot - 10}V{top}Z"
        teeth.append(f'<path d="{d}" fill="#fff" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>')
    # tartar crescents on the back teeth, just under the gum margin
    tartar = "".join(
        f'<path d="M{x + 3} 90Q{x + w / 2} 66 {x + w - 3} 90L{x + w - 6} 103Q{x + w / 2} 85 {x + 6} 103Z" '
        f'fill="{SUN}" stroke="{INK}" stroke-width="2" stroke-dasharray="3 3"/>' for x, w, _, k in spec if k == "m")
    # gum with a scalloped margin: arches over each tooth, points between them
    gum = "M46 28H594Q620 28 620 54V90"
    prev = None
    for x, w, _, _ in reversed(spec):
        gum += f"L{x + w} 90Q{x + w / 2} 66 {x} 90"
    gum += "L20 90V54Q20 28 46 28Z"
    red = "".join(f'<path d="M{x} 93Q{x + w / 2} 69 {x + w} 93" fill="none" stroke="{RED}" stroke-width="5" stroke-linecap="round"/>'
                  for x, w, _, _ in spec[3:6])
    lab = 'font-family="Poppins" font-size="13" font-weight="600"'
    body = ("".join(teeth) + tartar
            + f'<path d="{gum}" fill="#F7CFCB" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>'
            + red
            + f'<path d="M76 20V78M216 20V80M230 196V124M455 196V96" stroke="{INK}" stroke-width="2"/>'
            f'<circle cx="76" cy="78" r="4" fill="{INK}"/><circle cx="216" cy="80" r="4" fill="{INK}"/>'
            f'<circle cx="230" cy="124" r="4" fill="{INK}"/><circle cx="455" cy="96" r="4" fill="{INK}"/>'
            f'<text x="82" y="16" {lab} fill="{INK}">Gumline</text>'
            f'<text x="222" y="16" {lab} fill="{INK}">Redness along the gumline</text>'
            f'<text x="236" y="210" {lab} fill="{INK}">Broken or chipped tooth</text>'
            f'<text x="461" y="210" {lab} fill="{INK}">Brown or yellow build-up</text>'
            f'<text x="30" y="172" font-family="Poppins" font-size="11" font-weight="700" letter-spacing="1.5" fill="#6A6A6A">FRONT</text>'
            f'<text x="612" y="172" text-anchor="end" font-family="Poppins" font-size="11" font-weight="700" letter-spacing="1.5" fill="#6A6A6A">BACK TEETH</text>')
    return svg("0 0 640 220", body, cls="diag")


RECIPE_ART = {
    "drops": (f'<rect x="6" y="68" width="84" height="10" rx="5" fill="{CREAM}" stroke="{INK}" stroke-width="3"/>'
              + "".join(f'<path d="M{c - 14} 68a14 14 0 0 1 28 0z" fill="{f}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>'
                        f'<path d="M{c} 54c0-5 3-7 6-9" fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>'
                        for c, f in ((20, SUN), (48, CREAM), (76, SUN)))
              + star4(48, 22, 9, SUN, INK, 2.5)),
    "lickmat": (f'<circle cx="48" cy="56" r="34" fill="{SUN}" stroke="{INK}" stroke-width="3"/>'
                f'<circle cx="48" cy="56" r="23" fill="none" stroke="{INK}" stroke-width="2" opacity=".35"/>'
                f'<circle cx="48" cy="56" r="12" fill="none" stroke="{INK}" stroke-width="2" opacity=".35"/>'
                f'<path d="M14 20c12 16 42 18 60 4 3 4 1 9-3 11-20 14-48 6-57-15z" fill="{CREAM}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>'),
    "cubes": (f'<rect x="8" y="34" width="42" height="42" rx="9" fill="{CREAM}" stroke="{INK}" stroke-width="3"/>'
              f'<rect x="46" y="46" width="42" height="42" rx="9" fill="{CREAM}" stroke="{INK}" stroke-width="3"/>'
              f'<circle cx="29" cy="56" r="11" fill="{INK}"/><path d="M25 50l4 3 4-3M29 53v-5" stroke="{CREAM}" stroke-width="2" stroke-linecap="round" fill="none"/>'
              f'<circle cx="67" cy="68" r="11" fill="{INK}"/><path d="M63 62l4 3 4-3M67 65v-5" stroke="{CREAM}" stroke-width="2" stroke-linecap="round" fill="none"/>'
              f'<g stroke="#fff" stroke-width="3" stroke-linecap="round"><path d="M14 42l6-4M52 54l6-4"/></g>'
              f'<circle cx="74" cy="22" r="12" fill="{INK}"/><path d="M70 16l4 3 4-3M74 19v-5" stroke="{CREAM}" stroke-width="2" stroke-linecap="round" fill="none"/>'),
    "melon": (f'<rect x="12" y="44" width="32" height="32" rx="6" fill="{RED}" stroke="{INK}" stroke-width="3" transform="rotate(-10 28 60)"/>'
              f'<rect x="50" y="50" width="32" height="32" rx="6" fill="{RED}" stroke="{INK}" stroke-width="3" transform="rotate(8 66 66)"/>'
              f'<rect x="32" y="14" width="32" height="32" rx="6" fill="{RED}" stroke="{INK}" stroke-width="3" transform="rotate(14 48 30)"/>'),
    "carrot": "".join(f'<circle cx="{a}" cy="{b}" r="16" fill="{SUN}" stroke="{INK}" stroke-width="3"/>'
                      f'<circle cx="{a}" cy="{b}" r="7" fill="none" stroke="{INK}" stroke-width="2" opacity=".45"/>'
                      for a, b in ((28, 62), (64, 58), (46, 30))),
    "sweetpotato": (f'<ellipse cx="38" cy="58" rx="28" ry="17" fill="{SUN}" stroke="{INK}" stroke-width="3" transform="rotate(-18 38 58)"/>'
                    f'<ellipse cx="38" cy="58" rx="16" ry="8" fill="none" stroke="{INK}" stroke-width="2" opacity=".4" transform="rotate(-18 38 58)"/>'
                    f'<ellipse cx="62" cy="34" rx="24" ry="14" fill="{SUN}" stroke="{INK}" stroke-width="3" transform="rotate(20 62 34)"/>'
                    f'<ellipse cx="62" cy="34" rx="13" ry="6" fill="none" stroke="{INK}" stroke-width="2" opacity=".4" transform="rotate(20 62 34)"/>'),
    "beans": "".join(f'<g transform="rotate({r} 48 48)"><path d="M14 {y}c10-7 58-7 68 0 0 7-58 7-68 0z" fill="#fff" stroke="{INK}" stroke-width="3"/>'
                     f'<g fill="{INK}" opacity=".35"><circle cx="34" cy="{y}" r="2.5"/><circle cx="48" cy="{y}" r="2.5"/><circle cx="62" cy="{y}" r="2.5"/></g></g>'
                     for r, y in ((-16, 34), (-6, 54), (6, 74))),
    "apple": (f'<path d="M12 62a32 32 0 0 1 64 0z" fill="{CREAM}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>'
              f'<path d="M15 56a29 29 0 0 1 58 0" fill="none" stroke="{RED}" stroke-width="5"/>'
              f'<path d="M34 40a24 24 0 0 1 48 0z" fill="{CREAM}" stroke="{INK}" stroke-width="3" stroke-linejoin="round" transform="translate(4 38) rotate(-8 58 40)"/>'
              f'<path d="M37 35a21 21 0 0 1 42 0" fill="none" stroke="{RED}" stroke-width="4.5" transform="translate(4 38) rotate(-8 58 40)"/>'),
    "broth": (f'<rect x="10" y="34" width="38" height="38" rx="8" fill="{SUN}" stroke="{INK}" stroke-width="3"/>'
              f'<rect x="50" y="46" width="38" height="38" rx="8" fill="{SUN}" stroke="{INK}" stroke-width="3"/>'
              f'<g stroke="{CREAM}" stroke-width="3.5" stroke-linecap="round"><path d="M20 48l10 4M26 60l12-2M60 60l12 3M64 72l10-2"/></g>'
              + star4(80, 22, 9, "#fff", INK, 2.5)),
    "cucumber": (f'<path d="M8 86a38 38 0 0 1 38-38v38z" fill="{CREAM}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>'
                 f'<path d="M52 72V34a38 38 0 0 1 38 38z" fill="{CREAM}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>'
                 f'<g fill="{INK}" opacity=".4"><circle cx="34" cy="74" r="2.4"/><circle cx="26" cy="79" r="2.4"/><circle cx="38" cy="64" r="2.4"/>'
                 f'<circle cx="64" cy="60" r="2.4"/><circle cx="70" cy="66" r="2.4"/><circle cx="60" cy="50" r="2.4"/></g>'
                 + star4(30, 24, 9, SUN, INK, 2.5)),
}


def recipe_art(key):
    return (f'<svg class="rart" viewBox="0 0 96 96" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
            f'{RECIPE_ART[key]}</svg>')


# --------------------------------------------------------------------------- css
CSS = r"""
:root{--sun:#F5B400;--ink:#1A1A1A;--red:#E31C23;--cream:#FFF8E8;--mute:#4A4A4A}
*{box-sizing:border-box}
@page{size:Letter;margin:0}
html,body{margin:0;padding:0;background:#fff}
body{font-family:Poppins,sans-serif;color:var(--ink);font-size:11pt;line-height:1.5;-webkit-print-color-adjust:exact;print-color-adjust:exact;text-rendering:geometricPrecision}
.page{position:relative;width:8.5in;height:11in;overflow:hidden;break-after:page;page-break-after:always;background:#fff}
.page:last-child{break-after:auto;page-break-after:auto}
p{margin:0}
ul,ol{margin:0;padding:0;list-style:none}
a{color:inherit;text-decoration:none}
b,strong{font-weight:700}

/* running header and footer */
.ph{position:absolute;top:.42in;left:.65in;right:.65in;display:flex;align-items:center;justify-content:space-between;padding-bottom:9px;border-bottom:2px solid var(--ink)}
.ph .doc{display:flex;align-items:center;gap:10px;font-size:7.5pt;font-weight:700;letter-spacing:.16em;text-transform:uppercase}
.ph .doc svg{width:24px;height:24px;display:block}
.ph .sec{display:flex;align-items:center;gap:8px;font-size:7.5pt;font-weight:600;letter-spacing:.14em;text-transform:uppercase}
.ph .sec i,.pf .pn i{width:9px;height:9px;border-radius:50%;background:var(--sun);border:2px solid var(--ink);display:block}
.pb{position:absolute;top:1.08in;bottom:.9in;left:.65in;right:.65in;display:flex;flex-direction:column;gap:14px;overflow:hidden}
.pb>*{flex-shrink:0}
.pf{position:absolute;bottom:.4in;left:.65in;right:.65in;display:flex;justify-content:space-between;align-items:center;padding-top:8px;border-top:1.5px solid var(--ink);font-size:8pt;font-weight:500}
.pf .pn{display:flex;align-items:center;gap:8px;font-weight:600}

/* type */
.ttl{display:flex;flex-direction:column;align-items:flex-start;gap:9px}
.eyebrow{display:inline-block;background:var(--sun);color:var(--ink);font-size:7.5pt;font-weight:700;letter-spacing:.16em;text-transform:uppercase;padding:5px 12px 4px;border-radius:999px;line-height:1.3}
h1{font-size:28pt;line-height:1.07;font-weight:900;letter-spacing:-.025em;margin:0}
.hl{background:linear-gradient(180deg,transparent 60%,var(--sun) 60%,var(--sun) 93%,transparent 93%);-webkit-box-decoration-break:clone;box-decoration-break:clone;padding:0 .05em}
.lead{font-size:12.5pt;line-height:1.5;font-weight:500;max-width:6.8in}
h2{font-size:15pt;line-height:1.2;font-weight:800;letter-spacing:-.01em;margin:0}
h3{font-size:11.5pt;line-height:1.3;font-weight:700;margin:0}
.small{font-size:9.5pt;line-height:1.5}
.xs{font-size:8.5pt;line-height:1.45}
.mute{color:var(--mute)}
.kicker{font-size:7.5pt;font-weight:700;letter-spacing:.16em;text-transform:uppercase}

/* blocks */
.card{background:var(--cream);border-radius:18px;padding:15px 18px}
.card.line{background:#fff;border:2px solid var(--ink)}
.card.sun{background:var(--sun)}
.card.ink{background:var(--ink);color:#fff}
.card h3{margin-bottom:5px}
.g2{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.g3{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
.g4{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}
.g5{display:grid;grid-template-columns:repeat(5,1fr);gap:8px}
.ic{display:block;flex:none}
.ihead{display:flex;align-items:center;gap:10px;margin-bottom:6px}
.bul li{position:relative;padding-left:18px;margin:3px 0}
.bul li::before{content:'';position:absolute;left:1px;top:.6em;width:7px;height:7px;border-radius:50%;background:var(--sun);border:1.5px solid var(--ink)}
.card.sun .bul li::before,.card.ink .bul li::before{background:#fff}
.num{width:30px;height:30px;border-radius:50%;background:var(--sun);border:2px solid var(--ink);display:flex;align-items:center;justify-content:center;font-weight:800;font-size:11pt;flex:none;line-height:1}
.card.sun .num{background:#fff}
.card.ink .num{border-color:var(--sun)}
.steps li{display:flex;gap:12px;align-items:flex-start;margin:0 0 9px}
.steps li:last-child{margin-bottom:0}
.steps li>div{padding-top:3px}
.spacer{flex:1 1 auto}
.diag{display:block;width:100%;height:auto}

/* safety and end matter */
.safety{border:2.5px solid var(--ink);border-radius:18px;overflow:hidden;background:#fff}
.safety .sh{background:var(--ink);color:#fff;display:flex;align-items:center;gap:10px;padding:9px 16px;font-weight:800;font-size:11.5pt}
.safety .sb{padding:12px 18px 14px}
.safety .must{font-weight:700;font-size:11pt;line-height:1.45}
.sources{font-size:7.8pt;line-height:1.45;border-top:2px solid var(--ink);padding-top:8px}
.sources .kicker{display:block;margin-bottom:3px}
.sources li{margin:2px 0;overflow-wrap:anywhere}
.sources a{text-decoration:underline;text-underline-offset:2px}
.disc{font-size:8pt;line-height:1.45;font-weight:500;color:var(--mute);border-top:1.5px solid var(--ink);padding-top:8px}
.disc b{color:var(--ink)}

/* tables */
table{width:100%;border-collapse:separate;border-spacing:0}
.tt{border:2px solid var(--ink);border-radius:16px;overflow:hidden;font-size:9.4pt;line-height:1.42}
.tt th{background:var(--ink);color:#fff;text-align:left;padding:8px 14px;font-weight:700;font-size:7.5pt;letter-spacing:.14em;text-transform:uppercase}
.tt td{padding:7px 14px;vertical-align:top;border-top:1.5px solid var(--ink)}
.tt tr:nth-child(even) td{background:var(--cream)}
.tt td.k{width:31%;font-weight:700}
.tt td.k span{display:flex;gap:9px;align-items:flex-start}
.box{display:inline-block;width:17px;height:17px;border:2px solid var(--ink);border-radius:5px;background:#fff;vertical-align:middle;flex:none}
.wl{border-bottom:1.5px solid var(--ink);display:inline-block;min-width:1.6in;height:1.1em;vertical-align:bottom}

/* cover */
.cover .cv{position:absolute;top:0;left:0;right:0;bottom:.6in;padding:.55in .65in .3in;display:flex;flex-direction:column;overflow:hidden}
.cover.sunbg{background:var(--sun);color:var(--ink)}
.cover.inkbg{background:var(--ink);color:var(--cream)}
.cv-top{display:flex;justify-content:space-between;align-items:center}
.cv-top .logo{height:46px;width:auto;display:block}
.cv-tag{font-size:8.5pt;font-weight:700;letter-spacing:.16em;text-transform:uppercase;border:2px solid currentColor;border-radius:999px;padding:6px 14px 5px;line-height:1.2}
.cv-main{margin-top:.48in}
.cv-pill{display:inline-flex;align-items:center;gap:9px;font-weight:700;font-size:11.5pt;padding:8px 18px 7px;border-radius:999px;background:var(--ink);color:var(--cream);line-height:1.2}
.cv-pill svg{width:18px;height:18px}
.inkbg .cv-pill{background:var(--sun);color:var(--ink)}
.cv-title{font-size:86px;line-height:.95;font-weight:900;letter-spacing:-.035em;margin:22px 0 18px}
.cv-title em{font-style:normal}
.inkbg .cv-title em{color:var(--sun)}
.cv-sub{font-size:19px;line-height:1.4;font-weight:500;max-width:5.9in}
.cv-art{flex:1 1 auto;min-height:0;display:flex;align-items:flex-end;justify-content:center;margin:10px -.65in 0}
.cv-art svg{width:100%;height:100%;display:block}
.cv-foot{position:absolute;left:0;right:0;bottom:0;height:.6in;display:flex;align-items:center;justify-content:space-between;padding:0 .65in;font-size:8pt;font-weight:500;background:var(--ink);color:var(--cream)}
.cv-foot .pn{display:flex;align-items:center;gap:8px;font-weight:600}
.cv-foot .pn i{width:9px;height:9px;border-radius:50%;background:var(--sun);display:block}
.inkbg .cv-foot{background:var(--sun);color:var(--ink)}
.inkbg .cv-foot .pn i{background:var(--ink)}
.cv-foot .mid{font-weight:700;letter-spacing:.14em;text-transform:uppercase;font-size:7.5pt}

/* doc-specific */
.ritual{display:grid;grid-template-columns:repeat(4,1fr);gap:0;border:2px solid var(--ink);border-radius:18px;overflow:hidden}
.ritual>div{padding:12px 14px;border-left:2px solid var(--ink);background:#fff}
.ritual>div:first-child{border-left:0}
.ritual .n{font-size:22pt;font-weight:900;line-height:1;margin-bottom:4px;display:flex;align-items:center;justify-content:space-between}
.ritual h3{font-size:11pt}
.ritual p{font-size:9pt;line-height:1.4}
.ritual.ink{border-color:var(--ink)}
.ritual.ink>div{background:var(--ink);color:#fff;border-left-color:#555}
.ritual.ink .n{color:var(--sun)}
.stagehead{display:flex;align-items:center;gap:14px;background:var(--ink);color:#fff;border-radius:16px;padding:10px 16px}
.stagehead .sn{background:var(--sun);color:var(--ink);font-weight:900;font-size:10pt;border-radius:999px;padding:4px 12px 3px;letter-spacing:.06em;white-space:nowrap}
.stagehead h2{color:#fff;font-size:14pt}
.stagehead .days{margin-left:auto;font-weight:600;font-size:9pt;letter-spacing:.1em;text-transform:uppercase;color:var(--sun);white-space:nowrap}
.days-list{display:flex;flex-direction:column;gap:8px}
.day{display:grid;grid-template-columns:64px 1fr;gap:14px;align-items:start;padding:10px 14px;border-radius:14px;background:var(--cream)}
.day .dn{font-weight:900;font-size:9pt;letter-spacing:.08em;text-transform:uppercase;line-height:1.1;text-align:center;border:2px solid var(--ink);border-radius:12px;padding:6px 0;background:#fff}
.day .dn b{display:block;font-size:19pt;letter-spacing:0;line-height:1}
.day h3{font-size:11pt;margin-bottom:2px}
.day p{font-size:9.8pt;line-height:1.48}
.goal{display:flex;gap:10px;align-items:center;border:2px dashed var(--ink);border-radius:14px;padding:8px 14px;font-size:9.8pt;font-weight:500}
.goal b{font-weight:800}
.timeline{display:flex;flex-direction:column;gap:10px;position:relative}
.tl{display:grid;grid-template-columns:132px 1fr 170px;gap:16px;align-items:center;border:2px solid var(--ink);border-radius:18px;padding:12px 16px;background:#fff}
.tl .st{font-weight:900;font-size:8pt;letter-spacing:.14em;text-transform:uppercase}
.tl .st b{display:block;font-size:16pt;letter-spacing:-.01em;line-height:1.1;text-transform:none}
.tl h3{font-size:12.5pt;margin-bottom:2px}
.tl p{font-size:9.6pt;line-height:1.45}
.tl .gl{background:var(--sun);border-radius:12px;padding:8px 12px;font-size:9pt;line-height:1.35;font-weight:500}
.tl .gl b{display:block;font-size:7pt;letter-spacing:.16em;text-transform:uppercase}
.rules{display:flex;flex-direction:column;gap:0;border-top:2px solid var(--ink)}
.rule{display:grid;grid-template-columns:54px 1fr;gap:20px;padding:15px 0;border-bottom:2px solid var(--ink);align-items:start}
.rule .rn{width:54px;height:54px;border-radius:16px;background:var(--sun);border:2px solid var(--ink);display:flex;align-items:center;justify-content:center;font-size:24pt;font-weight:900;line-height:1}
.rule h2{font-size:15pt;margin-bottom:2px}
.rule p{font-size:10.4pt}
.resist{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.resist .card{display:flex;gap:14px;align-items:flex-start}
.resist .card p{font-size:9.8pt}
.read{display:grid;grid-template-columns:1fr 1fr;gap:0;border:2px solid var(--ink);border-radius:18px;overflow:hidden}
.read>div{padding:12px 16px}
.read>div+div{border-left:2px solid var(--ink);background:var(--cream)}
.read .bul li{font-size:9.6pt;margin:2px 0}
.check-tbl{border:2px solid var(--ink);border-radius:14px;overflow:hidden;font-size:9.4pt}
.check-tbl th{background:var(--sun);color:var(--ink);text-align:left;padding:7px 10px;font-size:7pt;font-weight:800;letter-spacing:.14em;text-transform:uppercase;border-bottom:2px solid var(--ink)}
.check-tbl td{padding:0 10px;height:33px;border-top:1.2px solid #9A9A9A;vertical-align:middle}
.check-tbl tr:nth-child(2) td{border-top:0}
.check-tbl tr.sb td{border-top:2px solid var(--ink)}
.check-tbl td.d{font-weight:900;font-size:12pt;width:44px;text-align:center}
.check-tbl td.s{font-weight:700;font-size:7.5pt;letter-spacing:.1em;text-transform:uppercase;width:92px}
.check-tbl td.b{width:52px;text-align:center}
.check-tbl td.n{width:2.05in}
.check-tbl td.n span{display:block;border-bottom:1.2px dotted var(--ink);height:16px}
.fields{display:flex;gap:22px;align-items:flex-end;font-size:9.5pt;font-weight:600;flex-wrap:wrap}
.fields .f{display:flex;align-items:flex-end;gap:8px}
.fields .opt{display:flex;align-items:center;gap:6px;font-weight:500}
.fields .opt .box{width:14px;height:14px;border-radius:4px}
.help{display:grid;grid-template-columns:64px 1fr;gap:16px;align-items:start}
.help .big{width:64px;height:64px;border-radius:50%;background:#fff;border:2px solid var(--ink);display:flex;align-items:center;justify-content:center}

/* tracker */
.scale{display:grid;grid-template-columns:repeat(5,1fr);gap:8px}
.scale>div{border:2px solid var(--ink);border-radius:16px;padding:10px 8px 10px;text-align:center;background:#fff;display:flex;flex-direction:column;align-items:center;gap:5px}
.scale>div:nth-child(5){background:var(--sun)}
.scale .sn{font-size:24pt;font-weight:900;line-height:1}
.scale .sl{font-size:9pt;font-weight:700;line-height:1.25}
.trk{display:grid;grid-template-columns:1fr 1fr;gap:18px}
.trk-col{border:2px solid var(--ink);border-radius:14px;overflow:hidden}
.trk-row{display:grid;grid-template-columns:38px 44px 128px 1fr;align-items:center;height:31px;border-top:1.2px solid #8C8C8C;padding:0 8px 0 0}
.trk-row.w{border-top:2px solid var(--ink)}
.trk-h{display:grid;grid-template-columns:38px 44px 128px 1fr;align-items:center;height:30px;background:var(--sun);border-bottom:2px solid var(--ink);font-size:6.8pt;font-weight:800;letter-spacing:.12em;text-transform:uppercase;padding:0 8px 0 0}
.trk-h span,.trk-row>span{text-align:center}
.trk-h span:last-child{text-align:left;padding-left:4px}
.trk-row .d{font-weight:900;font-size:12pt}
.trk-row .sp{display:flex;justify-content:center}
.trk-row .sp i{width:19px;height:19px;border:2px solid var(--ink);border-radius:5px;display:block}
.trk-row .ks{display:flex;gap:4px;justify-content:center}
.trk-row .ks i{width:20px;height:20px;border:1.6px solid var(--ink);border-radius:50%;display:flex;align-items:center;justify-content:center;font-style:normal;font-size:7.5pt;font-weight:600;line-height:1}
.trk-row .nl{border-bottom:1.2px dotted var(--ink);height:18px;margin-left:4px}
.legend{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:8.5pt;font-weight:500;align-items:center}
.legend b{font-weight:800}
.legend .k{display:inline-flex;align-items:center;gap:6px}
.legend .k i{width:18px;height:18px;border:1.6px solid var(--ink);border-radius:50%;display:inline-flex;align-items:center;justify-content:center;font-style:normal;font-size:7.5pt;font-weight:700}
.signs{display:grid;grid-template-columns:1fr 1fr 1fr;gap:6px 14px}
.signs li{display:flex;gap:8px;align-items:flex-start;font-size:8.8pt;line-height:1.32}
.signs li svg{margin-top:1px}

/* vet card */
.lift{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}
.lift .card{padding:12px 14px}
.lift .card p{font-size:9.3pt;line-height:1.45}
.lift .card .ihead{justify-content:space-between}
.note5{display:grid;grid-template-columns:repeat(5,1fr);gap:8px}
.note5>div{border:2px solid var(--ink);border-radius:14px;padding:10px 11px;background:#fff}
.note5 h3{font-size:10pt;margin-bottom:3px}
.note5 p{font-size:8.6pt;line-height:1.42}
.avma{display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px}
.avma>div{display:flex;gap:10px;align-items:center;border:2px solid var(--ink);border-radius:14px;padding:7px 12px;font-size:9.3pt;font-weight:600;line-height:1.3;background:#fff;min-height:50px}
.qs li{display:flex;gap:12px;align-items:flex-start;padding:5px 0;border-bottom:1.2px solid #B5B5B5;font-size:10pt;line-height:1.4}
.qs li:last-child{border-bottom:0}
.qs li .box{margin-top:2px}
.cut{border:2.5px dashed var(--ink);border-radius:18px;padding:12px 18px 10px;position:relative;background:#fff}
.cut .sc{position:absolute;top:-15px;left:24px;background:#fff;padding:0 6px}
.log{border:2px solid var(--ink);border-radius:12px;overflow:hidden;font-size:9pt}
.log th{background:var(--cream);text-align:left;padding:6px 10px;font-size:7pt;font-weight:800;letter-spacing:.14em;text-transform:uppercase;border-bottom:2px solid var(--ink)}
.log td{height:28px;border-top:1.2px solid #9A9A9A;padding:0 10px}
.log tr:nth-child(2) td{border-top:0}
.log td+td,.log th+th{border-left:1.2px solid #9A9A9A}

/* kitchen */
.pair{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}
.pair .card{padding:12px 14px;position:relative}
.pair .card p{font-size:9.3pt;line-height:1.42}
.krules{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.krules .card{display:flex;gap:12px;align-items:flex-start;padding:12px 15px}
.krules .card p{font-size:9.4pt;line-height:1.45}
.dnf{display:grid;grid-template-columns:1fr 1fr;gap:6px 18px}
.dnf li{display:flex;gap:9px;align-items:flex-start;font-size:9.6pt;line-height:1.35;padding:5px 0;border-bottom:1.2px solid #C9C9C9}
.dnf li b{font-weight:700}
.dnf li svg{margin-top:1px}
.pb>.recipe{flex:1 1 auto}
.recipe{min-height:0;border:2px solid var(--ink);border-radius:22px;padding:16px 20px 14px;display:flex;flex-direction:column;gap:10px;background:#fff}
.rhead{display:flex;align-items:center;gap:14px}
.rno{width:48px;height:48px;border-radius:50%;background:var(--sun);border:2px solid var(--ink);display:flex;align-items:center;justify-content:center;font-weight:900;font-size:14pt;flex:none}
.rhead h2{font-size:19pt;line-height:1.1}
.rhead p{font-size:10.2pt;color:var(--mute);font-weight:500;margin-top:2px}
.rart{width:100px;height:100px;margin-left:auto;flex:none}
.rbody{display:grid;grid-template-columns:1fr 1.35fr;gap:22px}
.rbody .kicker{display:block;margin-bottom:4px}
.rbody .bul li{font-size:10.6pt;line-height:1.45}
.rsteps li{display:flex;gap:10px;align-items:flex-start;font-size:10.6pt;line-height:1.45;margin-bottom:8px}
.rsteps li .num{width:22px;height:22px;font-size:8.5pt;border-width:1.6px}
.portion{background:var(--cream);border-radius:12px;padding:10px 13px;margin-top:12px;font-size:10pt;line-height:1.4}
.portion p{display:flex;gap:9px;align-items:flex-start;margin-top:5px}
.rfoot{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:auto}
.rfoot>div{display:flex;gap:10px;align-items:flex-start;border-radius:12px;padding:9px 12px;font-size:9.4pt;line-height:1.42}
.rfoot .st{border:1.5px solid var(--ink)}
.rfoot .tp{background:var(--sun)}
.rnote{font-size:9.2pt;line-height:1.4;font-weight:600;display:flex;gap:8px;align-items:flex-start;margin-top:4px}
.pantry{columns:2;column-gap:24px}
.pantry li{break-inside:avoid;display:grid;grid-template-columns:1.15in 1fr;gap:10px;padding:5px 0;border-bottom:1.2px solid #C9C9C9;font-size:9.4pt;line-height:1.32}
.pantry li b{font-weight:700}
.sizes{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.sizes .card{display:flex;gap:14px;align-items:center}
"""


# --------------------------------------------------------------------------- page shells
def smarten(fragment):
    """Typographic quotes in text nodes only (never inside tags or attributes)."""
    def fix(text):
        text = re.sub(r'(^|[\s(\[—–/])"', lambda m: m.group(1) + "“", text)
        text = text.replace('"', "”")
        text = re.sub(r"(^|[\s(\[—–/])'", lambda m: m.group(1) + "‘", text)
        return text.replace("'", "’")
    return re.sub(r">([^<]+)<", lambda m: ">" + fix(m.group(1)) + "<", fragment)


def inner(doc, section, body, n, total):
    return f"""<section class="page inner">
<header class="ph"><div class="doc">{logo("housueioae-mark.svg")}<span>{doc["short"]}</span></div><div class="sec"><i></i>{section}</div></header>
<main class="pb">{body}</main>
<footer class="pf"><span>{FOOTER_LEFT}</span><span class="pn"><i></i>Page {n} of {total}</span></footer>
</section>"""


def cover(doc, total):
    theme = doc["theme"]
    lg = logo("housueioae-logo-reverse.svg" if theme == "inkbg" else "housueioae-logo.svg", "logo")
    pill_icon = icon("gift", 18) if doc.get("mystery") else icon("star", 18)
    return f"""<section class="page cover {theme}">
<div class="cv">
  <div class="cv-top">{lg}<span class="cv-tag">{doc["tag"]}</span></div>
  <div class="cv-main">
    <span class="cv-pill">{pill_icon}{doc["pill"]}</span>
    <div class="cv-title">{doc["cover_title"]}</div>
    <p class="cv-sub">{doc["subtitle"]}</p>
  </div>
  <div class="cv-art">{doc["art"]()}</div>
</div>
<footer class="cv-foot"><span>{FOOTER_LEFT}</span><span class="mid">For Housueioae Pet Tooth Cleaning Spray</span><span class="pn"><i></i>{f"Page 1 of {total}" if total else "Digital PDF"}</span></footer>
</section>"""


def title(eyebrow, h1, lead=None):
    lead_html = f'<p class="lead">{lead}</p>' if lead else ""
    return f'<div class="ttl"><span class="eyebrow">{eyebrow}</span><h1>{h1}</h1>{lead_html}</div>'


def bullets(items, cls="bul"):
    return f'<ul class="{cls}">' + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def numbered(items):
    out = []
    for k, (h, p) in enumerate(items, 1):
        head = f"<h3>{h}</h3>" if h else ""
        out.append(f'<li><span class="num">{k}</span><div>{head}<p>{p}</p></div></li>')
    return '<ol class="steps">' + "".join(out) + "</ol>"


def sources(keys):
    items = "".join(f'<li>{SOURCES[k][0]}. <a href="{SOURCES[k][1]}">{SOURCES[k][1]}</a></li>' for k in keys)
    return f'<div class="sources"><span class="kicker">Sources</span><ul>{items}</ul></div>'


def disclaimer():
    return (f'<p class="disc"><b>Please note.</b> {DISCLAIMER} '
            f'Housueioae · {COMPANY} · {EMAIL} · {PHONE}</p>')


def safety_box(extra_items, head="When to stop"):
    extra = bullets(extra_items) if extra_items else ""
    return (f'<div class="safety"><div class="sh">{icon("stop", 24)}{head}</div>'
            f'<div class="sb"><p class="must">{SAFETY}</p>{extra}</div></div>')


def render_doc(doc):
    pages = doc["pages"]()
    total = len(pages) + 1
    html_pages = [cover(doc, total)]
    for i, (section, body) in enumerate(pages, start=2):
        html_pages.append(inner(doc, section, body, i, total))
    body = smarten("\n".join(html_pages))
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{doc["title"]}</title>
<meta name="author" content="Housueioae">
<meta name="description" content="{doc["subtitle_plain"]}">
<style>
{font_faces()}
{CSS}
</style>
</head>
<body>
{body}
</body>
</html>
"""


# --------------------------------------------------------------------------- 1. No-Fight Spray Method
def method_pages():
    p = []

    # 2. Start here
    p.append(("Start here", title(
        "Start here",
        "Your dog isn't being difficult. <span class='hl'>They're being a dog.</span>",
        "If the toothbrush turned into a wrestling match, you're not alone. A spray is a much smaller ask, but anything "
        "new near the face still needs a proper introduction. Over 14 days, this plan takes your dog from a first sniff "
        "to a calm, 10-second ritual at dinner.")
        + f"""<div class="card ink"><div class="ihead">{icon("clock", 30)}<h2 style="color:#fff">The 10-second ritual you're working toward</h2></div>
<div class="ritual ink" style="border:0;border-radius:12px;margin-top:4px">
<div><div class="n">1</div><h3>Lift</h3><p>Gently lift the lip at the side.</p></div>
<div><div class="n">2</div><h3>Spray</h3><p>1–2 sprays along the teeth and gumline.</p></div>
<div><div class="n">3</div><h3>Praise</h3><p>Happy voice and a tiny reward.</p></div>
<div><div class="n">4</div><h3>Dinner</h3><p>Bowl down. The best part of the day.</p></div>
</div>
<p class="small" style="margin-top:10px;color:#E9E9E9">Once a day. About 10 seconds. One 100 ml (3.38 fl oz) bottle lasts about a month for one dog.</p></div>"""
        + f"""<div class="g2">
<div class="card"><div class="ihead">{icon("bowl", 30)}<h3>What you'll need</h3></div>{bullets([
            "Your Housueioae spray (mint)",
            "Tiny, soft rewards, cut pea-size",
            "A calm spot near the food bowl",
            "1–2 minutes a day, at one meal",
            "A pencil for the checklist"])}</div>
<div class="card"><div class="ihead">{icon("pencil", 30)}<h3>How to use this guide</h3></div>{bullets([
            "Why dogs resist, golden rules: pages 3–4",
            "The 14-day plan, stage by stage: pages 5–8",
            "Troubleshooting: page 9. Help: page 10",
            "Printable checklist: page 11"])}</div>
</div>"""
        + f"""<div class="card line"><div class="ihead">{icon("tooth", 30)}<h3>Honest about what a spray does</h3></div>
<p class="small">Housueioae Pet Tooth Cleaning Spray helps freshen breath and supports daily oral care. It is not a medicine,
and it doesn't replace brushing or your vet. <b>{TARTAR}</b> If your dog lets you brush, keep brushing.</p></div>"""))

    # 3. Why dogs resist
    resist = [
        ("hand", "A hand in the face",
         "A hand coming straight at the face can feel like a grab. Many dogs don't love having their mouth handled, "
         "especially by surprise. That's why this plan starts with touch, not spray."),
        ("sound", "A hissing sound",
         "The pump makes a short hiss close to sensitive ears. A sudden sound near the face can make any dog flinch. "
         "You'll pair that sound with rewards, from a distance first."),
        ("nose", "A new smell",
         "Dogs explore the world nose-first. A bright mint scent can feel like a lot when it arrives right under the "
         "nose. Your dog meets it on your fingertip first, on their terms."),
        ("brush", "Old brushing fights",
         "If brushing has been a battle, your dog may brace for a struggle the moment you reach for their mouth. That "
         "memory is real. Short, easy, rewarding sessions slowly rewrite it."),
    ]
    cards = "".join(f'<div class="card">{icon(i, 40)}<div><h3>{h}</h3><p>{t}</p></div></div>' for i, h, t in resist)
    p.append(("Why dogs resist", title(
        "Understand the no",
        "Why dogs <span class='hl'>push back</span>",
        "Most dogs who dodge a spray aren't stubborn. They're reacting to four very normal things. Once you know "
        "which ones bother your dog, you know where to go slow.")
        + f'<div class="resist">{cards}</div>'
        + f"""<div class="card sun"><div class="ihead">{icon("heart", 30)}<h2>The big idea: make the bottle predict good things</h2></div>
<p>Dogs learn from what happens next. If the bottle always comes right before a reward, praise and dinner, it stops
being a threat and starts being a signal. Every step in this plan is built on that one idea.</p></div>"""
        + f"""<div class="read">
<div><div class="ihead">{icon("check", 28)}<h3>Relaxed: ready for the next step</h3></div>{bullets([
            "Soft eyes and a loose, wiggly body",
            "Takes rewards gently",
            "Stays close or comes back for more",
            "Ears and tail in their usual, easy position"])}</div>
<div><div class="ihead">{icon("alert", 28)}<h3>Worried: slow down, go back a step</h3></div>{bullets([
            "Lip licking or yawning",
            "Turning the head away, or showing the whites of the eyes",
            "Ears pinned back or tail tucked",
            "Walking away or refusing rewards"])}</div>
</div>"""))

    # 4. Golden rules
    rules = [
        ("Keep it short.", "One to two minutes is plenty. Three easy tries beat ten pushy ones."),
        ("Stop before they want to.", "End while your dog is still relaxed and interested. Leave them wanting more, not wanting out."),
        ("Always end with a reward.", "A tiny reward, warm praise, a chin scratch. The last thing your dog remembers should be the best thing."),
        ("Same time every day.", "Tie it to dinner, or breakfast if that suits your home better. Spray, praise, bowl down. Mealtime becomes the cue and the payoff."),
        ("Never force it.", "No holding down, no chasing, no cornering. If your dog pulls away, you went a little too fast. Go back one step tomorrow."),
    ]
    rules_html = "".join(f'<div class="rule"><div class="rn">{k}</div><div><h2>{h}</h2><p>{t}</p></div></div>'
                         for k, (h, t) in enumerate(rules, 1))
    p.append(("The golden rules", title(
        "The golden rules",
        "Five rules that keep it <span class='hl'>fight-free</span>",
        "Follow these in every session and the plan almost runs itself.")
        + f'<div class="rules">{rules_html}</div>'
        + f"""<div class="g2">
<div class="card"><div class="ihead">{icon("smile", 30)}<h3>Your calm counts</h3></div>
<p class="small">Sit or kneel at your dog's level. Come in from the side, not over the head. Talk in a soft, happy voice.
Rushed or stressed? Skip the session and try tomorrow.</p></div>
<div class="card"><div class="ihead">{icon("star", 30)}<h3>Keep rewards tiny</h3></div>
<p class="small">Pea-size is plenty. A common rule of thumb vets use: treats should make up no more than about 10 percent
of your dog's daily calories. Pieces of their usual kibble count too.</p></div>
</div>"""))

    # 5. Plan at a glance
    stages = [
        ("1", "Days 1–3", "Meet the bottle", "Sniff and reward. Hear the pump from a distance. Taste one spray from your fingertip.", "The bottle means rewards."),
        ("2", "Days 4–6", "Touch and lip", "Touch the muzzle. Lift the lip for one second. Reward every time.", "Calm with a lifted lip."),
        ("3", "Days 7–9", "The side spray", "One spray from the side, toward the back teeth, from about 10 cm (4 inches).", "One spray, no fuss."),
        ("4", "Days 10–14", "The 10-second ritual", "Lift, 1–2 sprays along the teeth and gumline, praise, then dinner.", "A daily habit."),
    ]
    tl = "".join(f'<div class="tl"><div class="st">Stage {n}<b>{d}</b></div><div><h3>{h}</h3><p>{t}</p></div>'
                 f'<div class="gl"><b>Goal</b>{g}</div></div>' for n, d, h, t, g in stages)
    every = [("bowl", "Same meal", "Same time and place, every day."), ("clock", "1–2 minutes", "Short sessions only."),
             ("star", "End on a win", "Stop while it's going well."), ("heart", "Then dinner", "The bowl is the big reward.")]
    every_html = "".join(f'<div class="card" style="padding:12px 14px">{icon(i, 30)}<h3 style="margin-top:6px">{h}</h3><p class="small">{t}</p></div>'
                         for i, h, t in every)
    p.append(("The 14-day plan", title(
        "The 14-day plan",
        "From first sniff to <span class='hl'>10 seconds</span>",
        "Four short stages. Move up only when your dog is relaxed at the current one. If a stage takes longer, "
        "that's fine. The days are a guide, not a deadline.")
        + f'<div class="timeline">{tl}</div>'
        + '<p class="kicker" style="margin-top:4px">Every session, every stage</p>'
        + f'<div class="g4">{every_html}</div>'
        + f"""<div class="card line" style="display:flex;gap:14px;align-items:center">{icon("spray", 40)}
<p class="small"><b>Tip:</b> keep the bottle near your dog's feeding area, up out of reach. Seeing it every day turns it
into part of the furniture instead of a surprise.</p></div>"""))

    # 6. Stages 1 and 2
    def stage(n, name, days, items, goal):
        rows = "".join(f'<div class="day"><div class="dn">Day<b>{d}</b></div><div><h3>{h}</h3><p>{t}</p></div></div>'
                       for d, h, t in items)
        return (f'<div class="stagehead"><span class="sn">Stage {n}</span><h2>{name}</h2><span class="days">{days}</span></div>'
                f'<div class="days-list">{rows}</div>'
                f'<div class="goal">{icon("check", 24)}<span><b>Ready to move on when:</b> {goal}</span></div>')

    p.append(("Stages 1 and 2", stage(1, "Meet the bottle", "Days 1–3", [
        (1, "Say hello", "Before dinner, set the bottle on the floor near your dog. Let them sniff it, and reward the moment "
                         "they do. Pick it up, reward again. That's it. No spraying today."),
        (2, "The pump sound, far away", "Stand a few steps away. Point the bottle away from your dog, into the sink or a "
                                        "cloth, and press once. Reward right after the hiss. Repeat 3 to 5 times. If your "
                                        "dog startles, add more distance."),
        (3, "A fingertip taste", "Spray once onto your fingertip, or onto a treat. Offer it and let your dog lick. Praise, "
                                 "then put dinner down."),
    ], "your dog sees the bottle and looks at you for a reward.")
        + '<div style="height:6px"></div>'
        + stage(2, "Touch and lip", "Days 4–6", [
            (4, "Touch the muzzle", "With a relaxed hand, touch the side of your dog's muzzle for one second. Reward. "
                                    "Repeat 3 to 5 times. Come in from the side, low and slow."),
            (5, "Lift the lip for one second", "Gently lift the upper lip at the side with your thumb. Count one. Let go "
                                               "and reward. Do both sides."),
            (6, "Lip lift, bottle in hand", "Hold the bottle in your other hand, but don't spray. Lift the lip for one to "
                                            "two seconds, let go, reward. The bottle is now part of the routine."),
        ], "your dog stays relaxed while you lift the lip with the bottle nearby.")))

    # 7. Stage 3
    p.append(("Stage 3", stage(3, "The side spray", "Days 7–9", [
        (7, "One side spray", "Lift the lip at the side. Hold the bottle beside the mouth, about 10 cm (4 inches) away, and "
                              "give one spray toward the back teeth. Not at the nose, not near the eyes. Let go, praise, reward."),
        (8, "The other side", "Same again: one spray, on the other side of the mouth. Keep it calm and quick. Reward, then dinner."),
        (9, "One spray, no fuss", "One spray on whichever side your dog prefers. If they barely notice, you're ready for "
                                  "Stage 4. If they pulled away, stay here a day or two longer."),
    ], "one spray from the side gets little more than a lick and a look at the bowl.")
        + f"""<div class="g2">
<div><div class="ihead">{icon("check", 26)}<h3>Do: from the side</h3></div>{art_side_spray(True)}</div>
<div><div class="ihead">{icon("cross", 26)}<h3>Don't: straight at the face</h3></div>{art_side_spray(False)}</div>
</div>"""
        + f"""<div class="card sun" style="display:flex;gap:14px;align-items:flex-start">{icon("nose", 34)}
<p class="small"><b>Sneezed or shook their head?</b> You were probably a little close, or aimed too far forward. Back off
slightly and aim along the teeth toward the back of the mouth. One spray is enough while you're learning.</p></div>"""))

    # 8. Stage 4
    p.append(("Stage 4", f"""<div class="stagehead"><span class="sn">Stage 4</span><h2>The 10-second ritual</h2><span class="days">Days 10–14</span></div>
<p class="lead" style="font-size:11.5pt">This is the routine you'll keep. Same meal, same spot, same order, every day.</p>
<div class="ritual">
<div><div class="n">1 {icon("lip", 30)}</div><h3>Lift</h3><p>Gently lift the lip at the side.</p></div>
<div><div class="n">2 {icon("spray", 30)}</div><h3>Spray</h3><p>1–2 sprays along the teeth and gumline.</p></div>
<div><div class="n">3 {icon("star", 30)}</div><h3>Praise</h3><p>Happy voice, a tiny reward.</p></div>
<div><div class="n">4 {icon("bowl", 30)}</div><h3>Dinner</h3><p>Bowl down. Job done.</p></div>
</div>"""
        + '<div class="days-list">' + "".join(
            f'<div class="day"><div class="dn">Day<b>{d}</b></div><div><h3>{h}</h3><p>{t}</p></div></div>' for d, h, t in [
                (10, "Full ritual, one side", "Lift, then one or two sprays along the teeth and gumline on one side. Praise and reward. Then dinner."),
                (11, "Full ritual, other side", "Same routine on the other side. Notice how much faster your dog settles now."),
                (12, "One spray each side", "One spray on each side, along the teeth and gumline. That's your 1–2 sprays for the day."),
                (13, "Drop the warm-up", "No extra steps. Lift, spray, praise, dinner. About 10 seconds from start to bowl."),
                (14, "It's a habit", "Same meal again. Tick the last box on your checklist. From here on: once a day, every day."),
            ]) + "</div>"
        + f"""<div class="card ink" style="display:flex;gap:16px;align-items:flex-start">{icon("calendar", 40)}
<div><h3 style="color:#fff">After day 14</h3><p class="small">Keep going once a day at the same meal: 1–2 sprays, no more.
One bottle lasts about a month for one dog. Keep brushing too if your dog allows it, and keep up with regular checkups at your vet.</p></div></div>"""))

    # 9. Troubleshooting
    trouble = [
        ("nose", "Sneezes or shakes their head", "The scent arrived too close to the nose. Spray from the side and aim toward the back teeth, from about 10 cm (4 inches). Use one spray instead of two for a few days. If it keeps happening, pause and ask your vet."),
        ("turn", "Runs off when the bottle appears", "The bottle has become a warning. Go back to Stage 1 for two or three days: bottle out, sniff, reward, no spraying. Leave it near the feeding area, out of reach, so it's just part of the room."),
        ("lip", "Clamps their mouth shut", "Good news: you don't need the mouth open. Lift the lip at the side. The spray goes along the outside of the teeth and the gumline. Build up from a one-second lift."),
        ("drop", "Licks it off or foams", "Some licking afterward is just what dogs do. Have the reward and dinner ready right after the spray so there's something better to focus on. If you notice drooling or foaming that doesn't settle quickly, stop and ask your vet."),
        ("leaf", "Hates the mint", "Try the palm method: spray once into your palm, or onto a lick of a treat, and let your dog lick it. Do this for a few days, then go back to one side spray."),
        ("dog2", "Lives in a two-dog home", "One dog at a time, in separate spots, so nobody competes for rewards. The waiting dog can earn a reward for waiting. Each dog moves at their own pace. Shared between two dogs, a bottle lasts about half as long."),
        ("paw", "Is small or flat-faced", "Small mouths and flat-faced breeds, like pugs, bulldogs and French bulldogs, need an extra-gentle touch. Go slowly, keep the spray well away from the nose, and one spray may be plenty."),
        ("heart", "Is a senior", "Be gentle. Older mouths can be tender. Keep sessions very short, and talk to your vet about your dog's mouth, especially if it's been a while since their last dental check."),
        ("alert", "Growls, snaps or guards their mouth", "Stop. Don't push through a warning. Go back several steps and book a vet visit, because mouth pain can make a dog protective of their face. AVMA notes that some pets become irritable when they have dental problems."),
    ]
    rows = "".join(f'<tr><td class="k"><span>{icon(i, 22)}{k}</span></td><td>{t}</td></tr>' for i, k, t in trouble)
    p.append(("Troubleshooting", title(
        "Troubleshooting",
        "Stuck? <span class='hl'>Try this.</span>",
        "Every dog hits a bump. Go back a step, go slower, make the reward better.")
        + f'<table class="tt"><tr><th>If your dog…</th><th>Try this</th></tr>{rows}</table>'))

    # 10. Safety and help
    p.append(("Safety and support", title(
        "Safety and support",
        "When to stop, and <span class='hl'>where to get help</span>")
        + safety_box([
            "Also call your vet if you notice bleeding from the mouth, swelling around the mouth, loose or broken teeth, "
            "or if your dog stops eating or seems to be in pain. These are among the signs AVMA lists for a dental visit.",
            "Bad breath that suddenly gets worse is a reason to call your vet, not to spray more.",
            "Use 1–2 sprays once a day. No more.",
            "Keep the bottle out of your dog's reach between sessions."])
        + f"""<div class="g2">
<div class="card" style="display:flex;gap:14px;align-items:flex-start">{icon("cat", 40)}<div><h3>Have a cat?</h3><p class="small">{CATS}</p></div></div>
<div class="card" style="display:flex;gap:14px;align-items:flex-start">{icon("brush", 40)}<div><h3>Keep brushing if you can</h3><p class="small">AAHA calls daily
toothbrushing the best way to help keep plaque and tartar from building up. The spray fits alongside brushing, not instead of it.</p></div></div>
</div>"""
        + f"""<div class="card sun help"><div class="big">{icon("mail", 38)}</div><div>
<span class="kicker">Our No-Fight Help promise</span>
<h2 style="margin:4px 0 6px">Still stuck after the 14 days?</h2>
<p>Email <b>{EMAIL}</b> with your dog's name, age and what happens at spray time, and we'll help you work out a plan.</p>
<p class="small" style="margin-top:6px">Prefer to talk? Call <b>{PHONE}</b>.</p></div></div>"""
        + '<div class="spacer"></div>'
        + sources(["avma", "aaha"])))

    # 11. Printable checklist
    plan = [(1, "Meet", "Sniff the bottle, reward"), (2, "Meet", "Pump sound from a distance, reward"),
            (3, "Meet", "Fingertip taste, then dinner"), (4, "Touch", "Touch the muzzle, reward"),
            (5, "Touch", "Lift the lip for one second, both sides"), (6, "Touch", "Lip lift with the bottle in hand"),
            (7, "Side spray", "One side spray, about 10 cm (4 in) away"), (8, "Side spray", "One spray, other side"),
            (9, "Side spray", "One spray, no fuss"), (10, "Ritual", "Lift, 1–2 sprays, praise, dinner"),
            (11, "Ritual", "Full ritual, other side"), (12, "Ritual", "One spray each side"),
            (13, "Ritual", "Lift, spray, praise, dinner"), (14, "Ritual", "Same meal. It's a habit!")]
    trs = "".join(f'<tr class="{"sb" if d in (4, 7, 10) else ""}"><td class="d">{d}</td><td class="s">{s}</td><td>{t}</td>'
                  f'<td class="b"><span class="box"></span></td><td class="n"><span></span></td></tr>' for d, s, t in plan)
    p.append(("Printable checklist", title(
        "Print me · stick it on the fridge",
        "My 14-day <span class='hl'>No-Fight checklist</span>")
        + f"""<div class="fields">
<span class="f">Dog's name <span class="wl"></span></span>
<span class="f">Start date <span class="wl" style="min-width:1.1in"></span></span>
<span class="f">Spray meal <span class="opt"><span class="box"></span>Breakfast</span><span class="opt"><span class="box"></span>Dinner</span></span>
</div>"""
        + f'<table class="check-tbl"><tr><th>Day</th><th>Stage</th><th>Today\'s step</th><th>Done</th><th>How did it go?</th></tr>{trs}</table>'
        + f"""<div class="card" style="display:flex;gap:12px;align-items:center;padding:10px 16px">{icon("heart", 28)}
<p class="small">Missed a day? No problem. Pick up where you left off. Had a wobble? Go back one step. Calm beats fast, every time.</p></div>"""
        + '<div class="spacer"></div>' + disclaimer()))
    return p


# --------------------------------------------------------------------------- 2. Kiss Test Tracker
def tracker_pages():
    p = []
    scale = [(1, "turn", "I turn away"), (2, "hand", "Quick pat only"), (3, "smile", "Cheek is fine"),
             (4, "heart", "Happy to snuggle"), (5, "kiss", "Nose to nose")]
    scale_html = "".join(f'<div><span class="sn">{n}</span>{icon(i, 30)}<span class="sl">{t}</span></div>' for n, i, t in scale)
    signs = "".join(f"<li>{icon(i, 20)}<span>{t}</span></li>" for i, t in AVMA_SIGNS)
    p.append(("How to use", title(
        "How to use your tracker",
        "Tick the spray. <span class='hl'>Score the kiss.</span>",
        "Habits stick when you can see them. This tracker takes five seconds a day: one tick for the spray, one circle for the Kiss Test.")
        + f"""<div class="g3">
<div class="card"><div class="ihead"><span class="num">1</span><h3>Pick one meal</h3></div><p class="small">Tie the spray to the same meal every day. Lift, 1–2 sprays along the teeth and gumline, praise, bowl down.</p></div>
<div class="card"><div class="ihead"><span class="num">2</span><h3>Tick the spray</h3></div><p class="small">Keep the sheet on the fridge with a pencil. Tick the box right after the spray. Missed a day? Just carry on.</p></div>
<div class="card"><div class="ihead"><span class="num">3</span><h3>Score the kiss</h3></div><p class="small">Later, when your dog leans in, notice how close you're happy to be. Circle 1 to 5.</p></div>
</div>"""
        + f"""<div><p class="kicker" style="margin-bottom:8px">The Kiss Test: how close are you happy to be?</p><div class="scale">{scale_html}</div>
<p class="xs mute" style="margin-top:8px">The Kiss Test is a personal comfort score, not a medical measure. It helps you notice how daily care feels at home.
It can't tell you what's going on inside your dog's mouth; only your vet can.</p></div>"""
        + f"""<div class="safety"><div class="sh">{icon("alert", 24)}Notice anything? Call your vet.</div><div class="sb">
<p class="small" style="margin-bottom:8px">AVMA lists these as signs of dental problems that need a vet visit:</p>
<ul class="signs">{signs}</ul>
<p class="small" style="margin-top:9px"><b>Bad breath is on that list too.</b> Bad breath that suddenly gets worse, or comes with any of these signs, is a reason to call your vet, not to spray more.</p></div></div>"""
        + '<div class="spacer"></div>' + sources(["avma"])))

    def col(start):
        rows = []
        for d in range(start, start + 15):
            circles = "".join(f"<i>{k}</i>" for k in range(1, 6))
            cls = "trk-row w" if d in (8, 15, 22, 29) else "trk-row"
            rows.append(f'<div class="{cls}"><span class="d">{d}</span><span class="sp"><i></i></span>'
                        f'<span class="ks">{circles}</span><span class="nl"></span></div>')
        head = '<div class="trk-h"><span>Day</span><span>Spray</span><span>Kiss Test</span><span>Notes</span></div>'
        return f'<div class="trk-col">{head}{"".join(rows)}</div>'

    legend = "".join(f'<span class="k"><i>{n}</i>{t}</span>' for n, _, t in scale)
    p.append(("30-day tracker", title(
        "Print me · stick it on the fridge",
        "My 30-day <span class='hl'>Kiss Test</span>")
        + f"""<div class="fields">
<span class="f">Dog's name <span class="wl" style="min-width:1.35in"></span></span>
<span class="f">Start date <span class="wl" style="min-width:.95in"></span></span>
<span class="f">Spray meal <span class="opt"><span class="box"></span>Breakfast</span><span class="opt"><span class="box"></span>Lunch</span><span class="opt"><span class="box"></span>Dinner</span></span>
</div>"""
        + f'<div class="trk">{col(1)}{col(16)}</div>'
        + f'<div class="legend"><b>Kiss Test:</b>{legend}</div>'
        + f"""<div class="xs" style="display:flex;gap:10px;align-items:flex-start;border:2px solid var(--ink);border-radius:12px;padding:8px 14px">{icon("stop", 20)}<span><b>{SAFETY}</b> Cats: {CATS}</span></div>"""
        + '<div class="spacer"></div>' + disclaimer()))
    return p


# --------------------------------------------------------------------------- 3. Vet-Visit Ready Card
def vet_pages():
    p = []
    lift = [("sun", "Good light", "A bright window or lamp. Sit beside your calm dog, reward ready."),
            ("lip", "Lift one side", "Gently lift the upper lip at the side with your thumb."),
            ("eye", "Look along", "Check the gumline and the big back teeth. Let go, reward, swap sides."),
            ("pencil", "Sniff and note", "Notice the breath. Jot anything new on the log card on page 4.")]
    lift_html = "".join(f'<div class="card"><div class="ihead"><span class="num">{k}</span>{icon(i, 28)}</div><h3>{h}</h3><p>{t}</p></div>'
                        for k, (i, h, t) in enumerate(lift, 1))
    note = [("Gum colour", "What colour are the gums? Note any change from what's normal for your dog."),
            ("Redness", "A red line along the gumline, where tooth meets gum."),
            ("Build-up", "Brown or yellow crust on the teeth, often the back ones."),
            ("Broken teeth", "Chips, cracks, or a tooth that looks loose or out of place."),
            ("Smell", "Same as usual, or suddenly worse?")]
    note_html = "".join(f"<div><h3>{h}</h3><p>{t}</p></div>" for h, t in note)
    p.append(("At home", title(
        "At home",
        "The 30-second <span class='hl'>lip-lift check</span>",
        "Every week or so, take half a minute to look. You're not diagnosing anything, just noticing, so you have something useful to tell your vet.")
        + f'<div class="lift">{lift_html}</div>'
        + f'<div class="card line" style="padding:14px 18px 10px">{art_mouth()}</div>'
        + '<p class="kicker">What to note</p>'
        + f'<div class="note5">{note_html}</div>'
        + f"""<div class="card sun" style="display:flex;gap:14px;align-items:flex-start">{icon("hand", 36)}
<div><h3>Look, don't poke</h3><p class="small">Don't poke, pick or scrape at the teeth or gums. If something looks wrong, leave it for your vet.
If your dog pulls away, stop and try another day. Never force the mouth open.</p></div></div>"""))

    avma = "".join(f'<div>{icon(i, 28)}<span>{t}</span></div>' for i, t in AVMA_SIGNS)
    p.append(("When to call", title(
        "When to call",
        "Signs it's time to <span class='hl'>see your vet</span>",
        "The American Veterinary Medical Association (AVMA) lists these signs of dental problems to have checked by your veterinarian.")
        + f'<div class="avma">{avma}</div>'
        + f"""<div class="card ink" style="display:flex;gap:16px;align-items:center">{icon("alert", 40)}
<p style="font-weight:600;font-size:11.5pt;line-height:1.45">Bad breath that suddenly gets worse, or comes with any of these signs, is a reason to call your vet. A spray is not the answer to that.</p></div>"""
        + f"""<div class="g2">
<div class="card"><h3>Earlier than you'd think</h3><p class="small">AVMA notes that by age 3, most dogs and cats will very likely have some early evidence of periodontal disease.</p></div>
<div class="card"><h3>Grumpy can be a clue</h3><p class="small">AVMA also notes that some pets become irritable when they have dental problems.</p></div>
</div>"""
        + f"""<div class="card sun"><div class="ihead">{icon("spray", 32)}<h2>Where the spray fits</h2></div>
<ul class="bul small">
<li><b>Daily care between brushing and vet visits.</b> Housueioae Pet Tooth Cleaning Spray helps freshen breath and supports daily oral care.</li>
<li><b>It can't remove hard tartar.</b> Only a professional cleaning at the vet can.</li>
<li><b>Keep brushing if your dog allows it.</b> AAHA calls daily toothbrushing the best way to help keep plaque and tartar from building up, because plaque starts forming soon after eating.</li>
<li><b>Home care is one half.</b> AAHA's 2019 Dental Care Guidelines pair home care with regular veterinary oral exams and professional dental cleanings under anesthesia.</li>
</ul></div>"""
        + f'<p class="small" style="display:flex;gap:10px;align-items:flex-start">{icon("stop", 22)}<span><b>{SAFETY}</b></span></p>'))

    qs = ["Is there tartar that needs a professional cleaning?",
          "Are there any loose or broken teeth?",
          "What home care do you suggest for my dog?",
          "How often should we schedule dental checkups?",
          "If a cleaning is needed, what does anesthesia involve for a dog my dog's age, and what pre-anesthetic tests do you run?",
          "Is there anything I should stop doing at home?",
          "Is a daily oral care spray fine alongside that? (Show the ingredients below.)"]
    qs_html = "".join(f'<li><span class="box"></span><span>{q}</span></li>' for q in qs)
    logrows = "".join("<tr><td></td><td></td><td></td></tr>" for _ in range(4))
    p.append(("At the vet", title(
        "Questions for your vet",
        "Ask at your <span class='hl'>next dental exam</span>")
        + f'<ul class="qs">{qs_html}</ul>'
        + f"""<div class="card" style="padding:10px 16px"><p class="xs"><b>Spray ingredients (from the label):</b> {INGREDIENTS}.</p></div>"""
        + f"""<div class="cut"><span class="sc">{icon("scissors", 24)}</span>
<div style="display:flex;justify-content:space-between;align-items:flex-end;margin-bottom:8px"><h2>My dog's mouth</h2>
<div class="fields" style="gap:16px"><span class="f">Name <span class="wl" style="min-width:1.2in"></span></span><span class="f">Age <span class="wl" style="min-width:.6in"></span></span></div></div>
<table class="log"><tr><th style="width:1.05in">Date</th><th>What I noticed</th><th>Vet's advice</th></tr>{logrows}</table></div>"""
        + f'<p class="xs" style="display:flex;gap:8px;align-items:flex-start">{icon("cat", 18)}<span><b>Cats:</b> {CATS}</span></p>'
        + '<div class="spacer"></div>'
        + sources(["avma", "aaha", "aaha2019"]) + disclaimer()))
    return p


# --------------------------------------------------------------------------- 4. Reward Kitchen
RECIPES = [
    dict(key="drops", name="Frozen pumpkin-yogurt drops", tag="Cool, creamy, and waiting in the freezer.",
         need=["½ cup plain unsweetened pumpkin purée (not pie filling)", "½ cup plain unsweetened yogurt"],
         steps=["Stir the pumpkin and yogurt together until smooth.",
                "Spoon small dots onto a parchment-lined tray, or into a mini silicone mold.",
                "Freeze for at least 2 hours, then pop them off."],
         portion=("One fingertip-size drop.", "One thumb-size drop."),
         store="Lidded box or freezer bag in the freezer. Use within a month.",
         note="Some dogs don't tolerate dairy. If yogurt upsets your dog's stomach, skip it and freeze pumpkin on its own.",
         tip="Keep a few drops in a cup at the front of the freezer, so one is ready the second the spray is done."),
    dict(key="lickmat", name="Banana-PB lick mat", tag="A slow, happy lick that keeps the good feeling going.",
         need=["A small piece of ripe banana", "A thin smear of peanut butter that says xylitol-free"],
         steps=["Mash the banana with a fork.",
                "Stir in the peanut butter.",
                "Spread it thinly over a lick mat or a flat plate. Freeze for 30 minutes if you'd like it to last longer."],
         portion=("About a teaspoon of the mix.", "Up to a tablespoon."),
         store="Leftover mix: covered, in the fridge, for up to a day. Wash the mat after each use.",
         note="Check the peanut butter label every time: no xylitol and no \"birch sugar\". Recipes change.",
         tip="Put the mat down right after the spray and let your dog lick for a minute while you get dinner ready."),
    dict(key="cubes", name="Blueberry pup-cubes", tag="A tiny frozen surprise in every cube.",
         need=["A handful of fresh or frozen blueberries", "Water"],
         steps=["Wash the blueberries.",
                "Drop one or two into each section of a mini ice cube tray.",
                "Top up with water and freeze until solid."],
         portion=("One mini cube, or one or two berries.", "Two mini cubes, or five or six berries."),
         store="Freezer, in a lidded box. Use within a month.",
         tip="On hot evenings, a cold cube right after the spray is a big win."),
    dict(key="melon", name="Watermelon ice bites", tag="Juicy, cold and summer-ready.",
         need=["Seedless watermelon, rind cut off"],
         steps=["Cut the red flesh into small cubes and pick out any stray seeds.",
                "Spread the cubes on a parchment-lined tray.",
                "Freeze for about an hour, then bag them up."],
         portion=("A fingertip-size cube.", "A thumb-size cube."),
         store="Fresh cubes: fridge, 2 to 3 days. Frozen: freezer bag, within a month.",
         tip="Serve one straight from the freezer, flat on your open palm."),
    dict(key="carrot", name="Carrot coins", tag="Crunchy, bright and zero effort.",
         need=["1 carrot"],
         steps=["Wash and peel the carrot.",
                "Slice it into thin coins.",
                "For small or senior dogs, steam the coins for a few minutes until soft, then let them cool."],
         portion=("Half a thin coin.", "One or two coins."),
         store="Raw or steamed: lidded box in the fridge, up to 4 days.",
         note="Cut coins in half for small dogs, and watch while your dog eats crunchy pieces.",
         tip="Keep a box of coins at the front of the fridge so spray time takes zero prep."),
    dict(key="sweetpotato", name="Baked sweet potato chews", tag="Slow-baked, chewy and naturally sweet.",
         need=["1 sweet potato"],
         steps=["Heat the oven to 250°F. Wash the sweet potato and cut it into slices about ¼ inch thick.",
                "Lay the slices on a parchment-lined tray. No oil, salt or spice.",
                "Bake for about 2 to 3 hours, turning once, until dry and chewy. Cool completely."],
         portion=("A fingertip-size piece.", "A thumb-size piece."),
         store="Lidded box in the fridge, up to a week.",
         tip="Snap the chews into reward-size pieces before spray time, so you can reward fast."),
    dict(key="beans", name="Green bean crunchers", tag="Light, crunchy and easy on the daily calories.",
         need=["Green beans, fresh or frozen, plain with no salt"],
         steps=["Wash fresh beans and trim the ends.",
                "Cut them into short pieces.",
                "Serve raw, lightly steamed and cooled, or straight from a bag of plain frozen beans."],
         portion=("A fingertip-length piece.", "A thumb-length piece."),
         store="Fresh or steamed: fridge, up to 4 days. Frozen: in the freezer, as bought.",
         note="Skip canned beans unless the label says no salt added.",
         tip="A frozen piece makes a satisfying crunch straight after the spray."),
    dict(key="apple", name="Apple crisp slices", tag="Thin, crisp and a little sweet.",
         need=["1 apple"],
         steps=["Wash the apple. Core it and cut away every seed.",
                "Slice it thin and serve fresh, or make crisps:",
                "Bake the slices on parchment at 200°F for about 2 hours, turning once. Cool completely. No sugar or spice."],
         portion=("A fingertip-size piece.", "A thumb-size piece."),
         store="Fresh slices: fridge, 1 to 2 days. Baked crisps: lidded box, up to a week.",
         tip="Break the crisps into small bits so one apple lasts all week."),
    dict(key="broth", name="Chicken broth ice cubes", tag="Savory, cold and very hard to ignore.",
         need=["Low-sodium chicken broth with no onion or garlic", "Optional: a little plain cooked chicken, no skin, bones or seasoning"],
         steps=["Check the label: low-sodium, and no onion or garlic, including their powders.",
                "Pour into a mini ice cube tray. Add a few small shreds of chicken if you like.",
                "Freeze until solid."],
         portion=("One mini cube.", "Two mini cubes."),
         store="Freezer, lidded box, within a month. Cooked chicken on its own: fridge, 3 to 4 days.",
         tip="Set a cube down by the bowl right after the spray. It buys you a calm few seconds to serve dinner."),
    dict(key="cucumber", name="Cucumber coolers", tag="Crisp, cool and mostly water.",
         need=["1 cucumber, peeled"],
         steps=["Wash and peel the cucumber.",
                "Slice it into thin rounds, then cut each round into quarters.",
                "Chill in the fridge before serving."],
         portion=("One quarter.", "Two or three quarters."),
         store="Lidded box in the fridge, 1 to 2 days.",
         tip="Straight from the fridge, it's a cool reward on warm evenings."),
]


def recipe_card(k, r):
    need = bullets(r["need"])
    steps = "".join(f'<li><span class="num">{i}</span><span>{s}</span></li>' for i, s in enumerate(r["steps"], 1))
    note = (f'<p class="rnote">{icon("alert", 18)}<span>{r["note"]}</span></p>' if r.get("note") else "")
    return f"""<div class="recipe">
<div class="rhead"><span class="rno">{k:02d}</span><div><h2>{r["name"]}</h2><p>{r["tag"]}</p></div>{recipe_art(r["key"])}</div>
<div class="rbody">
<div><span class="kicker">You need</span>{need}<div class="portion"><span class="kicker">How much</span>
<p>{icon("paw", 20)}<span><b>Small dogs:</b> {r["portion"][0]}</span></p>
<p>{icon("dog2", 20)}<span><b>Big dogs:</b> {r["portion"][1]}</span></p></div></div>
<div><span class="kicker">Steps</span><ol class="rsteps">{steps}</ol>{note}</div>
</div>
<div class="rfoot"><div class="st">{icon("snow", 20)}<span><b>Store it:</b> {r["store"]}</span></div>
<div class="tp">{icon("spray", 20)}<span><b>Spray-time tip:</b> {r["tip"]}</span></div></div>
</div>"""


def kitchen_pages():
    p = []
    pair = [("spray", "Have it ready", "Reward in reach before you pick up the bottle."),
            ("lip", "Lift and spray", "Lift the lip, 1–2 sprays along the teeth and gumline."),
            ("star", "Reward right away", "Within a couple of seconds. The spray predicts the good stuff."),
            ("bowl", "Then dinner", "Bowl down. The best part of the day.")]
    pair_html = "".join(f'<div class="card"><div class="ihead"><span class="num">{k}</span>{icon(i, 28)}</div><h3>{h}</h3><p>{t}</p></div>'
                        for k, (i, h, t) in enumerate(pair, 1))
    rules = [("star", "Keep it tiny", "A common rule of thumb vets use: treats should make up no more than about 10 percent of your dog's daily calories. Busy reward day? Trim a little from dinner."),
             ("search", "New food? Start tiny", "Offer one small piece and watch for 24 hours. Skip that food if you see vomiting, diarrhea, itching or an upset stomach."),
             ("chat", "Ask your vet first", "If your dog has diabetes, pancreatitis, kidney disease or allergies, or eats a prescription diet, ask your vet before adding any new food."),
             ("eye", "Read the label", "Peanut butter only if it says xylitol-free and doesn't list \"birch sugar\". Check every time. Broth only if it's low-sodium with no onion or garlic."),
             ("leaf", "Plain means plain", "No salt, sugar, butter, oil, spices or seasoning. Wash produce. Cut food small enough that your dog can't gulp it whole."),
             ("tooth", "Rewards, not dental care", "None of these foods cleans teeth or freshens breath. Their only job is to make spray time something your dog looks forward to.")]
    rules_html = "".join(f'<div class="card">{icon(i, 30)}<div><h3>{h}</h3><p>{t}</p></div></div>' for i, h, t in rules)
    p.append(("How it works", title(
        "Welcome to the kitchen",
        "Spray, then <span class='hl'>something great</span>",
        "Dogs repeat what pays off. When a tiny, tasty reward lands right after the spray, every day, the bottle starts to mean "
        "\"something good is coming\". These 10 simple rewards use one to three everyday ingredients.")
        + '<p class="kicker">How to pair a reward with the spray</p>'
        + f'<div class="pair">{pair_html}</div>'
        + '<p class="kicker" style="margin-top:2px">Kitchen rules</p>'
        + f'<div class="krules">{rules_html}</div>'))

    dnf = [("Xylitol", "a sweetener in some gum, candy, baked goods and toothpaste. Check peanut butter labels too."),
           ("Grapes and raisins", ""), ("Onions, garlic and chives", ""), ("Chocolate, coffee and caffeine", ""),
           ("Macadamia nuts", ""), ("Other nuts", "such as almonds, pecans and walnuts"), ("Alcohol", ""),
           ("Raw yeast dough", ""), ("Avocado", ""), ("Citrus", "stems, leaves, peels and seeds"),
           ("Milk and dairy", "can cause digestive upset"), ("Salt and salty snack foods", ""),
           ("Raw or undercooked meat and eggs", ""), ("Bones", "they can splinter")]
    dnf_html = "".join(f'<li>{icon("cross", 20)}<span><b>{h}</b>{(", " + t) if t else ""}</span></li>' for h, t in dnf)
    p.append(("Safety first", title(
        "Safety first",
        "Keep these <span class='hl'>out of the bowl</span>",
        "ASPCA Animal Poison Control lists these people foods to avoid feeding your pets. Apart from a little optional "
        "plain yogurt (see below), none of them are in this book. Keep them out of reach, and read labels for hidden ones.")
        + f'<div class="card line" style="padding:12px 20px"><ul class="dnf">{dnf_html}</ul></div>'
        + f"""<div class="card ink" style="display:flex;gap:16px;align-items:center">{icon("phone", 40)}
<p style="font-weight:600;font-size:11.5pt;line-height:1.45">Think your dog ate something on this list? Call your vet or the ASPCA Animal Poison Control Center at (888) 426-4435 right away.</p></div>"""
        + f"""<div class="g2">
<div class="card"><div class="ihead">{icon("drop", 28)}<h3>About the yogurt</h3></div><p class="small">ASPCA lists milk and dairy because they can cause digestive upset. One recipe uses a little plain, unsweetened yogurt. Some dogs don't tolerate dairy, so skip it if your dog gets an upset stomach.</p></div>
<div class="card"><div class="ihead">{icon("eye", 28)}<h3>About the peanut butter</h3></div><p class="small">Peanut butter is rich, so a thin smear is plenty. Use it only if the label says xylitol-free and doesn't list "birch sugar". Unsalted is best.</p></div>
</div>"""))

    for i in range(0, 10, 2):
        a, b = RECIPES[i], RECIPES[i + 1]
        p.append((f"Recipes {i + 1}–{i + 2}", recipe_card(i + 1, a) + recipe_card(i + 2, b)))

    pantry = [("Pumpkin purée", "Plain and unsweetened. Not pie filling."),
              ("Plain yogurt", "Unsweetened. Skip it if dairy upsets your dog."),
              ("Peanut butter", "Xylitol-free, no \"birch sugar\". Check every time."),
              ("Banana", "Ripe and peeled."), ("Blueberries", "Fresh or frozen, washed."),
              ("Watermelon", "Seedless, with the rind cut off."), ("Cucumber", "Peeled."),
              ("Carrot", "Washed and peeled."), ("Sweet potato", "Plain and cooked."),
              ("Green beans", "Plain, with no salt."), ("Apple", "No seeds and no core."),
              ("Chicken", "Plain and cooked. No skin, bones or seasoning."),
              ("Broth", "Low-sodium, with no onion or garlic.")]
    pantry_html = "".join(f"<li><b>{h}</b><span>{t}</span></li>" for h, t in pantry)
    p.append(("Pantry and safety", title(
        "Shopping list",
        "Your Reward Kitchen <span class='hl'>pantry</span>",
        "Thirteen everyday ingredients, kept plain and dog-friendly.")
        + f'<ul class="pantry">{pantry_html}</ul>'
        + f"""<div class="card" style="display:flex;gap:14px;align-items:center;padding:11px 16px">{icon("paw", 30)}
<p class="small"><b>Sizes in this book:</b> small dogs get a fingertip-size piece, big dogs a thumb-size piece. A reward is a taste, not a snack, and it still counts toward the day's calories.</p></div>"""
        + safety_box(["New food? Start tiny and watch for 24 hours. If your dog seems unwell after trying something new, stop it and call your vet.",
                      f"<b>Cats:</b> {CATS} These recipes are written for dogs too."], head="Safety")
        + '<div class="spacer"></div>'
        + sources(["aspca"]) + disclaimer()))
    return p


# --------------------------------------------------------------------------- documents
DOCS = [
    dict(slug="housueioae-no-fight-spray-method", title="The No-Fight Spray Method",
         short="The No-Fight Spray Method", theme="sunbg", tag="Bonus guide",
         pill="Free with your Housueioae order",
         cover_title="The <em>No-Fight</em><br>Spray Method",
         subtitle="From first sniff to a 10-second ritual in 14 days. A gentle, step-by-step plan for dogs who fight the toothbrush.",
         subtitle_plain="From first sniff to a 10-second ritual in 14 days.",
         art=art_method, pages=method_pages),
    dict(slug="housueioae-30-day-kiss-test-tracker", title="The 30-Day Kiss Test Tracker",
         short="The 30-Day Kiss Test Tracker", theme="inkbg", tag="Printable tracker",
         pill="Free with your Housueioae order",
         cover_title="The 30-Day<br><em>Kiss Test</em><br>Tracker",
         subtitle="Tick the spray. Score the kiss. Watch the habit stick.",
         subtitle_plain="Tick the spray. Score the kiss. Watch the habit stick.",
         art=art_tracker, pages=tracker_pages),
    dict(slug="housueioae-vet-visit-ready-card", title="The Vet-Visit Ready Card",
         short="The Vet-Visit Ready Card", theme="sunbg", tag="Printable card",
         pill="Free with your Housueioae order",
         cover_title="The <em>Vet-Visit</em><br>Ready Card",
         subtitle="Know what to look for. Know what to ask.",
         subtitle_plain="Know what to look for. Know what to ask.",
         art=art_vet, pages=vet_pages),
    dict(slug="housueioae-reward-kitchen", title="The Reward Kitchen",
         short="The Reward Kitchen", theme="inkbg", tag="Mystery bonus", mystery=True,
         pill="Your mystery bonus",
         cover_title="The <em>Reward</em><br>Kitchen",
         subtitle="10 simple dog-safe rewards that make spray time the best part of dinner.",
         subtitle_plain="10 simple dog-safe rewards that make spray time the best part of dinner.",
         art=art_kitchen, pages=kitchen_pages),
]

# The sales page shows the mystery bonus sealed, so its cover is drawn separately and never names the guide.
SEALED = dict(slug="housueioae-mystery-bonus-sealed", title="The mystery bonus", theme="inkbg", tag="Mystery bonus", mystery=True,
              pill="With the 5-bottle routine",
              cover_title="The <em>Mystery</em><br>Bonus",
              subtitle="Sealed until you order. Revealed in your order email, as a digital PDF.",
              subtitle_plain="Sealed until you order. Revealed in your order email, as a digital PDF.",
              art=art_sealed)


def render_sealed():
    body = smarten(cover(SEALED, None))
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{SEALED["title"]}</title>
<style>
{font_faces()}
{CSS}
</style>
</head>
<body>
{body}
</body>
</html>
"""


RENDER_JS = r"""// Renders the Housueioae bonus HTML files to PDF and cover PNG.
// Called by build/bonuses.py with a JSON job list as the only argument.
const { chromium } = require('playwright');

(async () => {
  const jobs = JSON.parse(process.argv[2]);
  const browser = await chromium.launch();
  // 816x1056 CSS px = 8.5x11 in. Scale 1553/1056 gives a 1200x1553 cover image.
  const context = await browser.newContext({
    viewport: { width: 816, height: 1056 },
    deviceScaleFactor: 1553 / 1056,
  });
  let problems = 0;
  for (const job of jobs) {
    const page = await context.newPage();
    await page.goto('file://' + job.html, { waitUntil: 'load' });
    await page.evaluate(() => document.fonts.ready);
    const report = await page.evaluate(() => {
      const out = { pages: 0, issues: [], fill: [], font: document.fonts.check('900 40px Poppins') };
      const pages = [...document.querySelectorAll('.page')];
      out.pages = pages.length;
      pages.forEach((pg, i) => {
        const r = pg.getBoundingClientRect();
        if (Math.abs(r.width - 816) > 0.5 || Math.abs(r.height - 1056) > 0.5) {
          out.issues.push(`page ${i + 1}: size ${r.width}x${r.height}`);
        }
        pg.querySelectorAll('.pb, .cv').forEach((b) => {
          if (b.scrollHeight > b.clientHeight + 1) out.issues.push(`page ${i + 1}: content overflows by ${b.scrollHeight - b.clientHeight}px`);
          if (b.scrollWidth > b.clientWidth + 1) out.issues.push(`page ${i + 1}: content too wide by ${b.scrollWidth - b.clientWidth}px`);
          let used = 0;
          [...b.children].forEach((c) => {
            if (c.classList.contains('spacer')) return;
            used = Math.max(used, c.getBoundingClientRect().bottom - b.getBoundingClientRect().top);
          });
          out.fill.push(`${i + 1}:${Math.round(used)}/${b.clientHeight}`);
        });
        pg.querySelectorAll('.recipe, .safety, .card').forEach((c) => {
          if (c.scrollHeight > c.clientHeight + 1) out.issues.push(`page ${i + 1}: ${c.className} overflows by ${c.scrollHeight - c.clientHeight}px`);
        });
        const art = pg.querySelector('.cv-art');
        if (art && art.getBoundingClientRect().height < 330) out.issues.push(`page ${i + 1}: cover art squeezed to ${Math.round(art.getBoundingClientRect().height)}px`);
        pg.querySelectorAll('.pb *').forEach((el) => {
          if (el.scrollWidth > el.clientWidth + 2 && getComputedStyle(el).overflow === 'hidden' && el.clientWidth > 0) {
            out.issues.push(`page ${i + 1}: clipped <${el.tagName.toLowerCase()} class="${el.className}">`);
          }
        });
      });
      return out;
    });
    if (!report.font) { report.issues.push('Poppins 900 not available'); }
    console.log(`${job.name}: ${report.pages} pages; fill ${report.fill.join(' ')}`);
    report.issues.forEach((m) => { console.log(`  PROBLEM ${m}`); problems++; });
    if (job.pdf) await page.pdf({ path: job.pdf, format: 'Letter', printBackground: true, preferCSSPageSize: true });
    await page.locator('.cover').first().screenshot({ path: job.cover });
    await page.close();
  }
  await browser.close();
  if (problems) { console.error(`${problems} layout problem(s)`); process.exit(2); }
})().catch((e) => { console.error(e); process.exit(1); });
"""


def normalise_pdf(path):
    """Pin Chromium's timestamps so rebuilding unchanged content gives the same bytes."""
    with open(path, "rb") as fh:
        data = fh.read()

    def pin(m):
        stamp = m.group(2)
        fixed = b"D:20261206000000" + b"+00'00'"
        return m.group(1) + (fixed + b" " * (len(stamp) - len(fixed)) if len(fixed) <= len(stamp) else stamp) + b")"

    data = re.sub(rb"(/(?:CreationDate|ModDate)\s*\()([^)]*)\)", pin, data)
    with open(path, "wb") as fh:
        fh.write(data)


def main():
    os.makedirs(SRC, exist_ok=True)
    os.makedirs(COVERS, exist_ok=True)
    jobs = []
    for doc in DOCS:
        html_path = os.path.join(SRC, doc["slug"] + ".html")
        with open(html_path, "w", encoding="utf-8") as fh:
            fh.write(render_doc(doc))
        jobs.append(dict(name=doc["slug"], html=html_path,
                         pdf=os.path.join(OUT, doc["slug"] + ".pdf"),
                         cover=os.path.join(COVERS, doc["slug"] + ".png")))
    sealed_html = os.path.join(SRC, SEALED["slug"] + ".html")
    with open(sealed_html, "w", encoding="utf-8") as fh:
        fh.write(render_sealed())
    jobs.append(dict(name=SEALED["slug"], html=sealed_html, pdf=None, cover=os.path.join(COVERS, SEALED["slug"] + ".png")))
    render_js = os.path.join(SRC, "render.js")
    with open(render_js, "w", encoding="utf-8") as fh:
        fh.write(RENDER_JS)

    res = subprocess.run(["node", render_js, json.dumps(jobs)], cwd=SRC)
    if res.returncode != 0:
        sys.exit(f"render failed (exit {res.returncode})")

    ok = True
    try:
        from pypdf import PdfReader
    except ImportError:
        PdfReader = None
    try:
        from PIL import Image
    except ImportError:
        Image = None
    print()
    for job in jobs:
        if not job["pdf"]:
            if Image:
                with Image.open(job["cover"]) as im:
                    if im.size != (1200, 1553):
                        im.convert("RGB").resize((1200, 1553), Image.LANCZOS).save(job["cover"])
            print(f"cover only: {os.path.relpath(job['cover'], ROOT)}")
            continue
        normalise_pdf(job["pdf"])
        size_kb = os.path.getsize(job["pdf"]) / 1024
        expected = open(job["html"], encoding="utf-8").read().count('<section class="page')
        pages = len(PdfReader(job["pdf"]).pages) if PdfReader else expected
        if pages != expected:
            ok = False
            print(f"  PROBLEM {job['name']}: PDF has {pages} pages, HTML has {expected}")
        cover_info = ""
        if Image:
            with Image.open(job["cover"]) as im:
                if im.size != (1200, 1553):
                    im.convert("RGB").resize((1200, 1553), Image.LANCZOS).save(job["cover"])
                cover_info = "1200x1553"
        print(f"{os.path.relpath(job['pdf'], ROOT)}: {pages} pages, {size_kb:.0f} KB; "
              f"cover {os.path.relpath(job['cover'], ROOT)} {cover_info}")
    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
