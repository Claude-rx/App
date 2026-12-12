"""Image operations for the GAILC media pipeline (see scripts/build_media.py).

cut   - remove the background (rembg, isnet-general-use), trim, keep alpha  -> PNG
kit   - supplier "kit" shot (product on sage studio, English text block on the left):
        find the text block and crop it away, keeping a 4:5 portrait of the product  -> JPEG
ugc   - buyer photo: apply EXIF rotation, then drop ALL metadata (GPS etc.), resize  -> JPEG
img   - plain resize / re-encode  -> JPEG
box   - fixed crop (x0,y0,x1,y1 as fractions of width/height), then resize  -> JPEG
"""
from PIL import Image, ImageOps

def _rgb(im):
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA"); bg = Image.new("RGB", im.size, (255, 255, 255)); bg.paste(im, mask=im.split()[3]); return bg
    return im.convert("RGB")

def fit(im, long_side):
    if max(im.size) > long_side:
        im = im.copy(); im.thumbnail((long_side, long_side), Image.LANCZOS)
    return im

def text_block_right(im):
    """Right edge (px) of the dark text block in the left 48% of a kit shot, or 0 if none."""
    g = im.convert("L"); w, h = g.size; px = g.load()
    right = 0
    for x in range(int(w * 0.03), int(w * 0.48)):
        dark = 0
        for y in range(int(h * 0.12), int(h * 0.84), 2):
            if px[x, y] < 120: dark += 1
        if dark >= 2: right = x
    return right

def kit(im, ratio=0.8):
    im = _rgb(im); w, h = im.size
    r = text_block_right(im)
    x0 = min(int(w * 0.62), r + int(w * 0.03)) if r else 0
    cw = w - x0; ch = min(h, int(cw / ratio))
    y0 = max(0, min(h - ch, int(h * 0.62) - ch // 2))     # keep the shelf line in frame
    return im.crop((x0, y0, w, y0 + ch))

def ugc(im):
    im = ImageOps.exif_transpose(im)
    return Image.frombytes("RGB", _rgb(im).size, _rgb(im).tobytes())   # fresh image: no EXIF/ICC/GPS carried over

def box(im, b):
    im = _rgb(im); w, h = im.size
    return im.crop((int(b[0] * w), int(b[1] * h), int(b[2] * w), int(b[3] * h)))

def shelf_top(im):
    """First row (below 70% height) where the dark-green studio shelf starts, or None."""
    g = im.convert("L"); w, h = g.size; px = g.load()
    for y in range(int(h * .70), h):
        xs = list(range(int(w * .02), int(w * .14))) + list(range(int(w * .86), int(w * .98)))
        dark = sum(1 for x in xs if px[x, y] < 150)
        if dark > len(xs) * .6: return y
    return None

def drop_shelf(rgba):
    """Clear the dark-green shelf band that rembg keeps under kit-shot products (bottom rows only)."""
    im = rgba.copy(); w, h = im.size; px = im.load(); cleared = 0
    for y in range(h - 1, int(h * .75), -1):
        op = green = 0
        for x in range(0, w, 2):
            r, g, b, a = px[x, y]
            if a > 40:
                op += 1
                if g >= r and g >= b - 5 and (r + g + b) / 3 < 150: green += 1
        if op and green / op > 0.35 and op > w * 0.25:
            for x in range(w): px[x, y] = (0, 0, 0, 0)
            cleared += 1
        elif cleared: break
    bb = im.getbbox()
    return im.crop(bb) if bb else im


def degreen(rgba, top=.70):
    """Per-pixel: clear dark-green shelf pixels in the bottom rows, keep light product pixels that overlap the shelf."""
    im = rgba.copy(); w, h = im.size; px = im.load()
    for y in range(int(h * top), h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a and g >= r + 8 and g >= b + 3 and (r + g + b) / 3 < 140:   # saturated dark green only
                px[x, y] = (0, 0, 0, 0)
    bb = im.getbbox()
    return im.crop(bb) if bb else im


def patch(im, boxes):
    """Retouch fractional boxes (x0, y0, x1, y1): each row is a blend of the nearest opaque pixels left and right of the box.
    Used only to remove country-of-origin badges and Chinese micro-text from pack shots (docs/DECISIONS.md D-41)."""
    im = im.copy(); w, h = im.size; px = im.load()
    for x0, y0, x1, y1 in boxes:
        X0, Y0, X1, Y1 = int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h)
        def near(x, y, step):           # nearest opaque pixel outside the box, walking away from it
            for k in range(3, 40):
                xx = x + step * k
                if 0 <= xx < w:
                    p = px[xx, y]
                    if len(p) < 4 or p[3] > 220: return p
            return None
        for y in range(Y0, min(h, Y1 + 1)):  # per-row blend between the opaque pixels just left and right of the box
            L = near(X0, y, -1); Rr = near(X1, y, 1); L = L or Rr; Rr = Rr or L
            if L is None: continue
            for x in range(X0, min(w, X1 + 1)):
                t = (x - X0) / max(1, X1 - X0)
                px[x, y] = tuple(int(L[i] * (1 - t) + Rr[i] * t) for i in range(len(L)))
    return im


def despeckle(rgba, keep=0.02):
    """Drop stray opaque islands (anything smaller than `keep` x the largest component), then re-crop."""
    import numpy as np
    from scipy import ndimage
    a = np.array(rgba); lab, n = ndimage.label(a[..., 3] > 30)
    if n > 1:
        sizes = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1)); big = sizes.max()
        for i, s in enumerate(sizes, 1):
            if s < big * keep: a[lab == i, 3] = 0
    im = Image.fromarray(a); bb = im.getbbox()
    return im.crop(bb) if bb else im
