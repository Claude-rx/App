"""Hand-drawn brand illustrations for Housueioae, as plain SVG strings.

One drawing style for the whole brand universe, matched to the cartoon pets on the carton:
thick charcoal outlines (round joins), flat fills from the brand palette, a white shine stroke,
and small sparkles. These replace the AI ingredient photos.

Used by build/visuals.py (page composites, ingredient cards, tier thumbnails), build/slides.py
(hero carousel) and build/build.py (snippets/hsx-icon.liquid, the benefit icons on the page).
"""

INK, SUN, RED, CREAM = "#1A1A1A", "#F5B400", "#E31C23", "#FFF8E8"
LEAF, LEAF_L, MINT, MINT_D = "#5DB04E", "#8ED27A", "#86DDBF", "#2F9C79"
MILK, SKY, GUM, AMBER = "#FFF0CC", "#CFEFF6", "#F4A9A3", "#C98A1E"


def _svg(body, vb="0 0 400 400", cls=""):
    c = f' class="{cls}"' if cls else ""
    return (f'<svg{c} xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" fill="none" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{body}</svg>')


def sparkle(x, y, r, fill=SUN, sw=5):
    """A four-point sparkle centred on x, y."""
    k = r * 0.28
    d = (f"M{x} {y - r} C{x + k} {y - k} {x + k} {y - k} {x + r} {y} C{x + k} {y + k} {x + k} {y + k} {x} {y + r} "
         f"C{x - k} {y + k} {x - k} {y + k} {x - r} {y} C{x - k} {y - k} {x - k} {y - k} {x} {y - r}Z")
    return f'<path d="{d}" fill="{fill}" stroke="{INK}" stroke-width="{sw}"/>'


def disc(fill=CREAM):
    return f'<circle cx="200" cy="200" r="178" fill="{fill}"/>'


# ------------------------------------------------------------------ ingredients (400 x 400)
def green_tea(bg=True):
    return _svg(f"""{disc() if bg else ''}
<path d="M126 304C92 214 150 112 296 78C306 192 246 292 126 304Z" fill="{LEAF}" stroke="{INK}" stroke-width="10"/>
<path d="M158 262C176 196 214 146 266 112" stroke="#fff" stroke-opacity=".45" stroke-width="12"/>
<path d="M128 300C176 232 224 162 290 86" stroke="{INK}" stroke-width="7"/>
<path d="M178 230l44-6M204 194l40-4M230 158l34-2M164 248l-6-38M192 210l-8-40M218 174l-8-36" stroke="{INK}" stroke-width="5"/>
<path d="M118 312C66 292 54 220 84 168C136 198 148 262 118 312Z" fill="{LEAF_L}" stroke="{INK}" stroke-width="10"/>
<path d="M116 306C106 260 98 222 86 178" stroke="{INK}" stroke-width="6"/>
<path d="M116 312l-24 50" stroke="{INK}" stroke-width="10"/>
<circle cx="300" cy="262" r="20" fill="{SUN}" stroke="{INK}" stroke-width="6"/>
<circle cx="334" cy="206" r="12" fill="{SUN}" stroke="{INK}" stroke-width="5"/>
<circle cx="262" cy="318" r="10" fill="{SUN}" stroke="{INK}" stroke-width="5"/>
{sparkle(84, 104, 26)}{sparkle(330, 120, 16, '#fff')}""")


def ferment(bg=True):
    pills = [(150, 282, -20), (204, 302, 15), (240, 268, -35), (176, 328, 5), (258, 322, 25), (122, 322, 40)]
    p = "".join(f'<rect x="{x - 18}" y="{y - 8}" width="36" height="16" rx="8" fill="{SUN}" stroke="{INK}" stroke-width="5" '
                f'transform="rotate({r} {x} {y})"/>' for x, y, r in pills)
    return _svg(f"""{disc() if bg else ''}
<path d="M165 70h70v20h-8v80l85 140c12 20-2 44-26 44H114c-24 0-38-24-26-44l85-140V90h-8z" fill="#fff"/>
<path d="M131 240H269l43 70c12 20-2 44-26 44H114c-24 0-38-24-26-44z" fill="{MILK}"/>
<path d="M131 240q23-12 46 0t46 0t46 0" stroke="{INK}" stroke-width="6"/>
{p}
<circle cx="208" cy="206" r="9" fill="#fff" stroke="{INK}" stroke-width="5"/>
<circle cx="194" cy="150" r="7" fill="#fff" stroke="{INK}" stroke-width="5"/>
<circle cx="206" cy="112" r="5" fill="#fff" stroke="{INK}" stroke-width="4"/>
<path d="M150 196l-30 50" stroke="#fff" stroke-width="10" stroke-opacity=".9"/>
<path d="M165 70h70v20h-8v80l85 140c12 20-2 44-26 44H114c-24 0-38-24-26-44l85-140V90h-8z" stroke="{INK}" stroke-width="10"/>
{sparkle(318, 112, 24)}{sparkle(86, 150, 15, '#fff')}""")


def _mint_leaf(tx, ty, rot, s=1.0):
    return (f'<g transform="translate({tx} {ty}) rotate({rot}) scale({s})">'
            f'<path d="M0 0C-58-42-52-124 0-166C52-124 58-42 0 0Z" fill="{MINT}" stroke="{INK}" stroke-width="10"/>'
            f'<path d="M-22-40C-30-80-22-112-4-136" stroke="#fff" stroke-opacity=".5" stroke-width="10"/>'
            f'<path d="M0-6V-150M0-42l-26-22M0-42l26-22M0-84l-22-20M0-84l22-20M0-122l-14-14M0-122l14-14" stroke="{MINT_D}" stroke-width="6"/>'
            f'</g>')


def mint(bg=True):
    flake = "".join(f'<path d="M96 104l{dx} {dy}" stroke="{INK}" stroke-width="6"/>' for dx, dy in
                    ((0, -34), (0, 34), (30, -17), (-30, 17), (30, 17), (-30, -17)))
    return _svg(f"""{disc() if bg else ''}
<path d="M200 318v52" stroke="{INK}" stroke-width="10"/>
{_mint_leaf(196, 322, -38, .95)}{_mint_leaf(204, 322, 38, .95)}{_mint_leaf(200, 318, 0, 1.08)}
{flake}<circle cx="96" cy="104" r="9" fill="#fff" stroke="{INK}" stroke-width="5"/>
<path d="M286 96c30-2 44 18 34 34-8 12-28 8-26-6M300 160c34 0 50 18 40 34" stroke="{MINT_D}" stroke-width="8"/>
{sparkle(330, 268, 22)}""")


def glycerin(bg=True):
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff" stroke="{INK}" stroke-width="4"/>' for x, y, r in
                   ((92, 120, 9), (70, 168, 6), (110, 82, 5), (318, 140, 8), (340, 98, 5)))
    return _svg(f"""{disc() if bg else ''}
<path d="M68 338c44-26 88-26 132 0s88 26 132 0" stroke="{SUN}" stroke-width="18"/>
<path d="M68 338c44-26 88-26 132 0s88 26 132 0" stroke="{INK}" stroke-width="5"/>
<path d="M200 58C200 58 298 176 298 246A98 98 0 0 1 102 246C102 176 200 58 200 58Z" fill="{SKY}" stroke="{INK}" stroke-width="10"/>
<path d="M146 238c0 34 18 54 42 60" stroke="#fff" stroke-width="14"/>
<path d="M226 246q12 8 24 0" stroke="{INK}" stroke-width="6"/>
<circle cx="172" cy="224" r="7" fill="{INK}"/><circle cx="232" cy="224" r="7" fill="{INK}"/>
{dots}{sparkle(312, 52, 18)}""")


INGREDIENT_ART = {"tea": green_tea, "ferment": ferment, "mint": mint, "glycerin": glycerin}


# ------------------------------------------------------------------ story pieces (400 x 400)
def bowl():
    kib = "".join(f'<circle cx="{x}" cy="{y}" r="15" fill="{AMBER}" stroke="{INK}" stroke-width="5"/>' for x, y in
                  ((150, 206), (184, 194), (220, 196), (254, 206), (168, 224), (238, 222), (202, 214)))
    return _svg(f"""{disc()}
{kib}
<path d="M86 226h228l-26 92c-4 14-16 22-30 22H142c-14 0-26-8-30-22z" fill="{RED}" stroke="{INK}" stroke-width="10"/>
<path d="M120 256h160" stroke="#fff" stroke-opacity=".5" stroke-width="10"/>
<path d="M176 280c0-12 18-12 18 0 0-12 18-12 18 0 0 14-18 22-18 22s-18-8-18-22z" fill="#fff" stroke="{INK}" stroke-width="4"/>
{sparkle(322, 120, 18, '#fff')}""")


def tooth_film():
    return _svg(f"""{disc()}
<path d="M60 286c44-18 92-26 140-26s96 8 140 26A164 164 0 0 1 60 286Z" fill="{GUM}" stroke="{INK}" stroke-width="9"/>
<path d="M112 126c0-58 38-90 88-78 50-12 88 20 88 78 0 50-8 92-16 140H128c-8-48-16-90-16-140z" fill="#fff" stroke="{INK}" stroke-width="10"/>
<path d="M120 214c26 12 52 18 80 18s54-6 80-18l-10 52H130z" fill="#EBD27A" stroke="{INK}" stroke-width="5"/>
<path d="M142 92c10-16 26-24 44-24" stroke="#E9E4DA" stroke-width="12"/>
<circle cx="164" cy="236" r="6" fill="{AMBER}"/><circle cx="214" cy="246" r="5" fill="{AMBER}"/><circle cx="246" cy="232" r="6" fill="{AMBER}"/>
<path d="M298 178l42-34" stroke="{INK}" stroke-width="6"/><circle cx="298" cy="180" r="9" fill="{INK}"/>""")


def bacteria_gas():
    def bug(x, y, r, rot):
        return (f'<g transform="rotate({rot} {x} {y})"><rect x="{x - r * 1.6}" y="{y - r}" width="{r * 3.2}" height="{r * 2}" rx="{r}" '
                f'fill="{LEAF_L}" stroke="{INK}" stroke-width="7"/>'
                f'<circle cx="{x - r * .5}" cy="{y - r * .15}" r="{r * .18}" fill="{INK}"/><circle cx="{x + r * .5}" cy="{y - r * .15}" r="{r * .18}" fill="{INK}"/>'
                f'<path d="M{x - r * .4} {y + r * .42}q{r * .4} {-r * .3} {r * .8} 0" stroke="{INK}" stroke-width="5"/></g>')
    return _svg(f"""{disc()}
<path d="M196 196c-30-4-46-36-24-58 6-34 52-40 66-12 30-10 56 16 44 42 22 18 6 52-22 48-14 22-50 22-64-20z" fill="#DDE7B8" stroke="{INK}" stroke-width="9"/>
<text x="232" y="190" text-anchor="middle" font-family="Poppins,sans-serif" font-weight="800" font-size="46" fill="{INK}">S</text>
<path d="M150 104c-12-14-6-30 8-34M300 120c14-12 10-30-4-36" stroke="#9BAF5C" stroke-width="8"/>
{bug(150, 292, 34, -12)}{bug(256, 300, 30, 14)}""")


def stinky_kiss():
    return _svg(f"""{disc()}
<path d="M118 150c-40-10-58 40-30 88 12 20 30 12 34-8z" fill="{AMBER}" stroke="{INK}" stroke-width="9"/>
<path d="M282 150c40-10 58 40 30 88-12 20-30 12-34-8z" fill="{AMBER}" stroke="{INK}" stroke-width="9"/>
<ellipse cx="200" cy="212" rx="100" ry="96" fill="{SUN}" stroke="{INK}" stroke-width="10"/>
<ellipse cx="200" cy="262" rx="58" ry="44" fill="#FFE9A8" stroke="{INK}" stroke-width="7"/>
<circle cx="160" cy="196" r="11" fill="{INK}"/><circle cx="240" cy="196" r="11" fill="{INK}"/>
<ellipse cx="200" cy="238" rx="18" ry="13" fill="{INK}"/>
<path d="M176 268q24 26 48 0" stroke="{INK}" stroke-width="7"/>
<path d="M190 278q10 26 20 0" fill="{GUM}" stroke="{INK}" stroke-width="5"/>
<path d="M276 300c18-8 22 10 40 2s22 10 40 2M268 334c18-8 22 10 40 2s22 10 40 2M300 268c14-6 18 8 32 2" stroke="#8FA94E" stroke-width="9"/>""")


def stethoscope():
    return _svg(f"""{disc()}
<path d="M140 80v80c0 50 30 80 64 80s64-30 64-80V80" stroke="{INK}" stroke-width="12"/>
<circle cx="140" cy="76" r="12" fill="{SUN}" stroke="{INK}" stroke-width="7"/><circle cx="268" cy="76" r="12" fill="{SUN}" stroke="{INK}" stroke-width="7"/>
<path d="M204 240v40c0 34 30 50 58 50s48-18 48-46v-20" stroke="{INK}" stroke-width="12"/>
<circle cx="310" cy="248" r="34" fill="#fff" stroke="{INK}" stroke-width="10"/><circle cx="310" cy="248" r="14" fill="{SUN}" stroke="{INK}" stroke-width="6"/>
{sparkle(92, 300, 22)}""")


# ------------------------------------------------------------------ benefit icons (64 x 64), used on the page and slides
ICONS = {
    "breath": f"""<circle cx="32" cy="32" r="29" fill="{SUN}" stroke="{INK}" stroke-width="4"/>
<path d="M14 26h22c6 0 8-8 2-10M14 34h30c6 0 8 8 2 10M18 42h12" stroke="{INK}" stroke-width="4"/>
<path d="M48 13c1 4 3 6 7 7-4 1-6 3-7 7-1-4-3-6-7-7 4-1 6-3 7-7z" fill="#fff" stroke="{INK}" stroke-width="2.5"/>""",
    "clock": f"""<circle cx="32" cy="32" r="29" fill="{SUN}" stroke="{INK}" stroke-width="4"/>
<circle cx="32" cy="34" r="17" fill="#fff" stroke="{INK}" stroke-width="4"/><path d="M28 12h8M32 12v5M32 34V25M32 34l7 4" stroke="{INK}" stroke-width="4"/>""",
    "mist": f"""<circle cx="32" cy="32" r="29" fill="{SUN}" stroke="{INK}" stroke-width="4"/>
<rect x="14" y="28" width="16" height="22" rx="4" fill="#fff" stroke="{INK}" stroke-width="4"/><path d="M17 28v-6h10v6M27 22h6" stroke="{INK}" stroke-width="4"/>
<circle cx="41" cy="18" r="2.6" fill="{INK}"/><circle cx="47" cy="24" r="2.6" fill="{INK}"/><circle cx="40" cy="27" r="2.6" fill="{INK}"/><circle cx="50" cy="16" r="2.6" fill="{INK}"/>""",
    "leaf": f"""<circle cx="32" cy="32" r="29" fill="{SUN}" stroke="{INK}" stroke-width="4"/>
<path d="M18 46c-4-16 8-30 30-32 2 20-12 32-30 32z" fill="{LEAF_L}" stroke="{INK}" stroke-width="4"/><path d="M18 46c8-10 16-18 26-26" stroke="{INK}" stroke-width="3.5"/>""",
    "bone": f"""<circle cx="32" cy="32" r="29" fill="{SUN}" stroke="{INK}" stroke-width="4"/>
<path d="M22 27a5 5 0 1 1 5-5l10 10a5 5 0 1 1 5 5 5 5 0 1 1-5 5L27 32a5 5 0 1 1-5-5z" fill="#fff" stroke="{INK}" stroke-width="3.5"/>
<path d="M16 48L48 16" stroke="{RED}" stroke-width="5"/>""",
    "calendar": f"""<circle cx="32" cy="32" r="29" fill="{SUN}" stroke="{INK}" stroke-width="4"/>
<rect x="15" y="18" width="34" height="30" rx="5" fill="#fff" stroke="{INK}" stroke-width="4"/><path d="M15 27h34M23 14v8M41 14v8" stroke="{INK}" stroke-width="4"/>
<text x="32" y="44" text-anchor="middle" font-family="Poppins,sans-serif" font-weight="800" font-size="14" fill="{INK}">30</text>""",
    "flask": f"""<circle cx="32" cy="32" r="29" fill="{SUN}" stroke="{INK}" stroke-width="4"/>
<path d="M27 13h10M28 13v12L17 44c-2 4 0 7 4 7h22c4 0 6-3 4-7L36 25V13" fill="#fff" stroke="{INK}" stroke-width="4"/>
<path d="M22 38h20l3 6c1 3 0 5-3 5H22c-3 0-4-2-3-5z" fill="{MILK}"/><rect x="25" y="41" width="8" height="4" rx="2" fill="{INK}"/><rect x="34" y="43" width="7" height="4" rx="2" fill="{INK}"/>""",
    "drop": f"""<circle cx="32" cy="32" r="29" fill="{SUN}" stroke="{INK}" stroke-width="4"/>
<path d="M32 12s13 15 13 25a13 13 0 0 1-26 0c0-10 13-25 13-25z" fill="{SKY}" stroke="{INK}" stroke-width="4"/>
<path d="M16 48L48 16" stroke="{RED}" stroke-width="5"/>""",
    "shield": f"""<circle cx="32" cy="32" r="29" fill="{SUN}" stroke="{INK}" stroke-width="4"/>
<path d="M32 12l16 6v12c0 11-7 18-16 22-9-4-16-11-16-22V18z" fill="#fff" stroke="{INK}" stroke-width="4"/>
<path d="M24 32l6 6 11-12" stroke="{LEAF}" stroke-width="5"/>""",
    "heart": f"""<circle cx="32" cy="32" r="29" fill="{SUN}" stroke="{INK}" stroke-width="4"/>
<path d="M32 47S15 37 15 26c0-6 5-10 10-10 4 0 6 2 7 5 1-3 3-5 7-5 5 0 10 4 10 10 0 11-17 21-17 21z" fill="{RED}" stroke="{INK}" stroke-width="4"/>""",
    "gift": f"""<circle cx="32" cy="32" r="29" fill="{SUN}" stroke="{INK}" stroke-width="4"/>
<rect x="16" y="28" width="32" height="20" rx="3" fill="{RED}" stroke="{INK}" stroke-width="4"/><rect x="13" y="21" width="38" height="9" rx="3" fill="{RED}" stroke="{INK}" stroke-width="4"/>
<path d="M32 21v27" stroke="{SUN}" stroke-width="5"/><path d="M32 21c-6-9-14-6-11-1 2 2 7 1 11 1zm0 0c6-9 14-6 11-1-2 2-7 1-11 1z" fill="{SUN}" stroke="{INK}" stroke-width="3"/>""",
}


def icon(name, size=None, cls="hsx-ico"):
    s = f' width="{size}" height="{size}"' if size else ""
    return (f'<svg class="{cls}" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"{s} fill="none" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>')


def gift_box(size=120, mark="?"):
    """The red mystery box used for the mystery bonus."""
    return (f'<svg viewBox="0 0 120 120" width="{size}" height="{size}" aria-hidden="true"><rect x="14" y="48" width="92" height="64" rx="8" fill="{RED}" stroke="{INK}" stroke-width="5"/>'
            f'<rect x="8" y="34" width="104" height="22" rx="6" fill="{RED}" stroke="{INK}" stroke-width="5"/><rect x="52" y="34" width="16" height="78" fill="{SUN}" stroke="{INK}" stroke-width="4"/>'
            f'<path d="M60 34c-14-22-34-16-28-4 4 6 18 4 28 4zm0 0c14-22 34-16 28-4-4 6-18 4-28 4z" fill="{SUN}" stroke="{INK}" stroke-width="4"/>'
            f'<text x="60" y="94" text-anchor="middle" font-family="Poppins,sans-serif" font-weight="800" font-size="30" fill="#fff">{mark}</text></svg>')


def icon_snippet():
    """snippets/hsx-icon.liquid: {% render 'hsx-icon', name: 'breath' %}."""
    out = ["{%- comment -%} Housueioae benefit icons, generated by build/build.py from build/art.py ICONS. "
           "Edit them there, not here. Usage: render 'hsx-icon', name: 'breath' {%- endcomment -%}",
           "{%- case name -%}"]
    for k in ICONS:
        out.append(f"{{%- when '{k}' -%}}{icon(k)}")
    out.append("{%- endcase -%}")
    return "\n".join(out) + "\n"
