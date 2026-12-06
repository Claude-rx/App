"""Build the Housueioae sales-page logo as self-contained SVG (text outlined to paths).

Outputs (in brand/housueioae-oral-spray/logo/):
  housueioae-mark.svg          the badge alone (favicon, avatar, PDF corners)
  housueioae-logo.svg          horizontal lockup: badge + wordmark + tagline (ink on light)
  housueioae-logo-reverse.svg  the same lockup for dark/ink backgrounds
  housueioae-wordmark.svg      wordmark + tagline only (tight spaces, header on small phones)
  housueioae-store-logo.svg    the same lockup with the store-wide tagline "EVERYDAY HOME CARE"
  housueioae-store-logo-reverse.svg   the store lockup for dark/ink backgrounds

The wordmark is Poppins ExtraBold (SIL Open Font License), converted to outlines with
fontTools so the logo renders the same everywhere, with no font loaded.

usage: python3 tools/make_logo.py PATH_TO_FONT_DIR   (needs Poppins-800.ttf and Poppins-600.ttf)
"""
import os
import sys

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

INK = "#1A1A1A"
SUN = "#F5B400"
RED = "#E31C23"
CREAM = "#FFF8E8"

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "logo")


def text_path(font_file, text, size, x=0.0, y=0.0, tracking=0.0):
    """Return (svg path data, advance width) for text set at font size `size`, baseline at y."""
    font = TTFont(font_file)
    gs = font.getGlyphSet()
    cmap = font.getBestCmap()
    upm = font["head"].unitsPerEm
    scale = size / upm
    pen = SVGPathPen(gs)
    cursor = x
    for ch in text:
        name = cmap[ord(ch)]
        tp = TransformPen(pen, (scale, 0, 0, -scale, cursor, y))
        gs[name].draw(tp)
        cursor += gs[name].width * scale + tracking
    return pen.getCommands(), cursor - x - tracking


def badge(ox=0, oy=0, s=1.0, ink=INK, ring=INK):
    """The 'kiss-close' badge in a 100x100 box: a sunflower disc, a dog's nose, a happy mouth,
    a little red tongue and a sparkle of fresh mist."""
    t = f'translate({ox} {oy}) scale({s})'
    return f'''<g transform="{t}">
  <circle cx="50" cy="50" r="46" fill="{SUN}" stroke="{ring}" stroke-width="4"/>
  <path d="M31 38c0-8 38-8 38 0 0 10-11 18-19 18s-19-8-19-18z" fill="{ink}"/>
  <ellipse cx="42.5" cy="38" rx="5" ry="2.6" fill="#fff" opacity=".85"/>
  <path d="M50 56v6" stroke="{ink}" stroke-width="4" stroke-linecap="round"/>
  <path d="M45 64.5c0 9 10 9 10 0z" fill="{RED}" stroke="{ink}" stroke-width="3" stroke-linejoin="round"/>
  <path d="M35 59.5c4 6 11 6 15 2.5 4 3.5 11 3.5 15-2.5" fill="none" stroke="{ink}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M80 6l3.2 8.3L91.5 17.5l-8.3 3.2L80 29l-3.2-8.3L68.5 17.5l8.3-3.2z" fill="#fff" stroke="{ink}" stroke-width="3" stroke-linejoin="round"/>
</g>'''


def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" width="{w:.0f}" height="{h:.0f}" '
            f'role="img" aria-label="{title}"><title>{title}</title>\n{body}\n</svg>\n')


def main(font_dir):
    os.makedirs(OUT, exist_ok=True)
    f800 = os.path.join(font_dir, "Poppins-800.ttf")
    f600 = os.path.join(font_dir, "Poppins-600.ttf")

    word, word_w = text_path(f800, "housueioae", 64, x=0, y=0, tracking=-1.2)
    tag_text = "FRESH BREATH · PET ORAL CARE"
    tag, tag_w = text_path(f600, tag_text, 15.5, x=0, y=0, tracking=2.6)
    # wordmark cap height ~ 45 at size 64; x-height ~ 36. Baseline of word at 62, tagline at 90.
    word_x = 0
    tag_x = word_x + (word_w - tag_w) / 2 if tag_w < word_w else word_x
    text_w = max(word_w, tag_w)

    def words(ink, accent, dx, dy):
        return (f'<g transform="translate({dx} {dy})">'
                f'<path transform="translate({word_x} 62)" d="{word}" fill="{ink}"/>'
                f'<path transform="translate({tag_x} 90)" d="{tag}" fill="{accent}"/></g>')

    # mark
    open(os.path.join(OUT, "housueioae-mark.svg"), "w").write(svg(100, 100, badge(), "Housueioae"))

    # horizontal lockup: badge 100 high, 22 gap, words
    W = 100 + 22 + text_w + 4
    H = 100
    open(os.path.join(OUT, "housueioae-logo.svg"), "w").write(
        svg(W, H, badge() + words(INK, INK, 122, 0), "Housueioae, fresh breath pet oral care"))
    open(os.path.join(OUT, "housueioae-logo-reverse.svg"), "w").write(
        svg(W, H, badge(ring=CREAM) + words(CREAM, SUN, 122, 0), "Housueioae, fresh breath pet oral care"))
    open(os.path.join(OUT, "housueioae-wordmark.svg"), "w").write(
        svg(text_w + 4, 100, words(INK, INK, 0, 0), "Housueioae, fresh breath pet oral care"))
    # store-wide lockup: same badge and wordmark, tagline for the whole home-care range
    s_tag, s_tag_w = text_path(f600, "EVERYDAY HOME CARE", 15.5, x=0, y=0, tracking=2.6)
    s_tag_x = word_x + (word_w - s_tag_w) / 2 if s_tag_w < word_w else word_x
    s_text_w = max(word_w, s_tag_w)

    def store_words(ink, accent, dx, dy):
        return (f'<g transform="translate({dx} {dy})">'
                f'<path transform="translate({word_x} 62)" d="{word}" fill="{ink}"/>'
                f'<path transform="translate({s_tag_x} 90)" d="{s_tag}" fill="{accent}"/></g>')

    SW = 100 + 22 + s_text_w + 4
    open(os.path.join(OUT, "housueioae-store-logo.svg"), "w").write(
        svg(SW, H, badge() + store_words(INK, INK, 122, 0), "Housueioae, everyday home care"))
    open(os.path.join(OUT, "housueioae-store-logo-reverse.svg"), "w").write(
        svg(SW, H, badge(ring=CREAM) + store_words(CREAM, SUN, 122, 0), "Housueioae, everyday home care"))
    print("wrote", sorted(os.listdir(OUT)), "word width", round(word_w), "tag width", round(tag_w))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "fonts"))
