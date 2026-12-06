"""Half laurel wreath (the left branch) as an inline SVG; the right branch is the same SVG mirrored in CSS.

build/build.py writes it into theme/snippets/hsx-laurel.liquid and the standalone page; build/slides.py uses it
for the badge in the top-left corner of the carousel slides. Run this file to print the SVG.
"""
import math

W, H = 36, 76


def svg():
    cx, cy, r = W + 8, H / 2, H / 2 - 1
    a_bot, a_top = math.radians(236), math.radians(124)

    def p(a):
        return (cx + r * math.cos(a), cy - r * math.sin(a))

    n_pts = 60
    pts = [p(a_bot + (a_top - a_bot) * i / n_pts) for i in range(n_pts + 1)]
    stem = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    leaf = "M0 0Q5.5 -3.6 12 0Q5.5 3.6 0 0Z"
    out = []
    n = 6
    for k in range(n):
        a = a_bot + (a_top - a_bot) * (k + 0.35) / n
        x, y = p(a)
        x2, y2 = p(a + (a_top - a_bot) * 0.01)
        d = math.degrees(math.atan2(y2 - y, x2 - x))
        for side, sc in ((-1, 1.0), (1, 0.9)):
            out.append(f'<path d="{leaf}" transform="translate({x:.1f} {y:.1f}) rotate({d + side * 40:.0f}) scale({sc})"/>')
    x, y = pts[-1]
    x2, y2 = pts[-2]
    out.append(f'<path d="{leaf}" transform="translate({x:.1f} {y:.1f}) rotate({math.degrees(math.atan2(y - y2, x - x2)):.0f})"/>')
    return (f'<svg viewBox="0 -6 {W} {H + 10}" fill="currentColor" aria-hidden="true" focusable="false">'
            f'<path d="{stem}" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>{"".join(out)}</svg>')


def badge_html(text, cls=""):
    """Two branches around a short label; a | in the text starts a second line."""
    import html
    t = "<br>".join(html.escape(x.strip()) for x in text.split("|"))
    b = svg()
    c = f"hsx-laurel {cls}".strip()
    return (f'<span class="{c}"><span class="hsx-laurel__b">{b}</span><span class="hsx-laurel__t">{t}</span>'
            f'<span class="hsx-laurel__b hsx-laurel__b--r">{b}</span></span>')


if __name__ == "__main__":
    print(svg())
