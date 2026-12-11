#!/usr/bin/env python3
"""Build the self-hosted WOFF2 fonts for the theme.

  python3 gailc-store/scripts/build_fonts.py <kit 04_Typography dir> <@fontsource/noto-sans files dir>

Display: Noto Sans SC Black, from the brand kit OTF, subset to Latin (CJK dropped).
Numerals: Noto Sans SC Light, digits and math punctuation only (lab stats).
Text:     Noto Sans 400/500/700, Latin subset, from @fontsource/noto-sans (SIL OFL 1.1).
Also writes brand/fonts/fallback-metrics.json so the Arial fallback matches Noto Sans (less layout shift).
"""
import json
import shutil
import sys
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "theme" / "assets"
BRAND_FONTS = ROOT / "brand" / "fonts"

LATIN = (
    list(range(0x20, 0x7F)) + list(range(0xA0, 0x100))
    + [0x2013, 0x2014, 0x2018, 0x2019, 0x201C, 0x201D, 0x2022, 0x2026, 0x20AC, 0x2122, 0x2212, 0x00D7]
)
NUMERALS = [0x20, 0x25] + list(range(0x2B, 0x30)) + list(range(0x30, 0x3A)) + [0x3C, 0x3E, 0xD7, 0x2013, 0x2212]


def make_subset(src, dst, unicodes):
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["kern", "liga", "locl", "mark", "mkmk", "tnum", "pnum"]
    opts.name_IDs = [1, 2, 3, 4, 6]
    opts.notdef_outline = True
    opts.desubroutinize = True
    font = subset.load_font(str(src), opts)
    sub = subset.Subsetter(opts)
    sub.populate(unicodes=unicodes)
    sub.subset(font)
    subset.save_font(font, str(dst), opts)
    return dst.stat().st_size


def avg_width(font, text):
    cmap = font.getBestCmap()
    hmtx = font["hmtx"]
    upm = font["head"].unitsPerEm
    return sum(hmtx[cmap[ord(c)]][0] for c in text if ord(c) in cmap) / len(text) / upm


def main():
    kit = Path(sys.argv[1])
    fontsource = Path(sys.argv[2])
    ASSETS.mkdir(parents=True, exist_ok=True)
    BRAND_FONTS.mkdir(parents=True, exist_ok=True)

    report = {}
    report["gailc-display-900.woff2"] = make_subset(
        kit / "GAILC-NotoSansSC-Black-LatinBrandSubset.otf", ASSETS / "gailc-display-900.woff2", LATIN)
    report["gailc-display-300-numerals.woff2"] = make_subset(
        kit / "GAILC-NotoSansSC-Light-LatinBrandSubset.otf", ASSETS / "gailc-display-300-numerals.woff2", NUMERALS)
    for w in (400, 500, 700):
        src = fontsource / f"noto-sans-latin-{w}-normal.woff2"
        dst = ASSETS / f"gailc-text-{w}.woff2"
        shutil.copyfile(src, dst)
        report[dst.name] = dst.stat().st_size

    # Fallback metrics: scale Arial so its average advance matches Noto Sans on typical English text.
    sample = ("the quick brown fox jumps over the lazy dog and keeps the house smelling fresh "
              "The Baby-Grade Standard For Pets 0123456789 ") * 3
    noto = TTFont(str(ASSETS / "gailc-text-400.woff2"))
    lib = Path("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf")  # metric-compatible with Arial
    if lib.exists():
        arial = TTFont(str(lib))
        adjust = avg_width(noto, sample) / avg_width(arial, sample)
        upm = noto["head"].unitsPerEm
        hhea = noto["hhea"]
        metrics = {
            "size-adjust": f"{adjust * 100:.2f}%",
            "ascent-override": f"{hhea.ascent / upm / adjust * 100:.2f}%",
            "descent-override": f"{abs(hhea.descent) / upm / adjust * 100:.2f}%",
            "line-gap-override": f"{hhea.lineGap / upm / adjust * 100:.2f}%",
        }
        (BRAND_FONTS / "fallback-metrics.json").write_text(json.dumps(metrics, indent=2))
        report["fallback"] = metrics

    for f in ("gailc-display-900.woff2", "gailc-display-300-numerals.woff2",
              "gailc-text-400.woff2", "gailc-text-500.woff2", "gailc-text-700.woff2"):
        shutil.copyfile(ASSETS / f, BRAND_FONTS / f)
    (BRAND_FONTS / "LICENSE.txt").write_text(
        "Noto Sans and Noto Sans SC are licensed under the SIL Open Font License 1.1\n"
        "https://openfontlicense.org\n\n"
        "gailc-display-900.woff2           Noto Sans SC Black, Latin subset of the brand-kit OTF\n"
        "gailc-display-300-numerals.woff2  Noto Sans SC Light, digits and math punctuation only\n"
        "gailc-text-400/500/700.woff2      Noto Sans, Latin subset (@fontsource/noto-sans)\n\n"
        "The GAILC wordmark is never typed. Always use the logo files in brand/logo.\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
