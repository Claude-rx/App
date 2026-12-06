"""Composite the real Housueioae bottle and carton cutouts onto an empty studio
plinth with contact shadows, a soft cast shadow (light from upper left),
warm colour grading and matched grain.

usage: bundle_composite.py PACK_RGBA BACKDROP OUT LAYOUT
LAYOUT: single | three | five
"""
import sys
import numpy as np
from PIL import Image, ImageFilter

BOTTLE = (240, 132, 592, 1210)
CARTON = (618, 132, 1090, 1210)


def part(pack, box):
    c = pack.crop(box)
    bb = c.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
    return c.crop(bb)


def grade(im, warm=(1.0, 0.975, 0.92)):
    a = np.array(im).astype(np.float32)
    rgb, al = a[..., :3], a[..., 3:]
    h, w = rgb.shape[:2]
    # light from the left: brighter on the left edge, slightly darker right
    gx = np.linspace(1.03, 0.9, w)[None, :, None]
    gy = np.linspace(1.02, 0.96, h)[:, None, None]
    rgb = rgb * gx * gy * np.array(warm)[None, None, :]
    rgb = np.clip(rgb, 0, 255)
    return Image.fromarray(np.concatenate([rgb, al], -1).astype(np.uint8), "RGBA")


def shadows(canvas, obj, x, y_base):
    """canvas: float32 HxW multiplier map (1 = no shadow)."""
    W, H = obj.size
    a = np.array(obj.getchannel("A")).astype(np.float32) / 255
    sh = np.ones_like(canvas)
    # cast shadow: squash silhouette, shear to the right/back
    cast_h = max(4, int(H * 0.16))
    sil = Image.fromarray((a * 255).astype(np.uint8)).resize((W, cast_h))
    shear = int(W * 0.9)
    sil = sil.transform((W + shear, cast_h), Image.AFFINE, (1, -shear / cast_h, 0, 0, 1, 0), Image.BILINEAR)
    sil = sil.transpose(Image.FLIP_TOP_BOTTOM)
    big = Image.new("L", (canvas.shape[1], canvas.shape[0]), 0)
    big.paste(sil, (x, y_base - cast_h + 6))
    big = big.filter(ImageFilter.GaussianBlur(14))
    sh *= 1 - 0.30 * (np.array(big).astype(np.float32) / 255)
    # ambient occlusion + contact line at the base
    for (rx, ry, blur, k) in ((0.62, 0.05, 22, 0.30), (0.5, 0.018, 5, 0.55)):
        e = Image.new("L", (canvas.shape[1], canvas.shape[0]), 0)
        from PIL import ImageDraw
        d = ImageDraw.Draw(e)
        cx = x + W / 2 + W * 0.06
        d.ellipse([cx - W * rx, y_base - H * ry, cx + W * rx, y_base + H * ry], fill=255)
        e = e.filter(ImageFilter.GaussianBlur(blur))
        sh *= 1 - k * (np.array(e).astype(np.float32) / 255)
    return canvas * sh


def main(pack_path, bg_path, out_path, layout):
    pack = Image.open(pack_path).convert("RGBA")
    bg = Image.open(bg_path).convert("RGB")
    Wc, Hc = bg.size
    bottle, carton = part(pack, BOTTLE), part(pack, CARTON)
    items = []  # (img, x_center, y_base, scale) back to front
    if layout == "single":
        s = 0.86
        items = [(carton, 1100, 1352, s), (bottle, 830, 1392, s)]
    elif layout == "three":
        s = 0.62
        for xc in (720, 1010, 1300):
            items.append((carton, xc, 1335, s))
        for xc in (720, 1010, 1300):
            items.append((bottle, xc - 85, 1408, s))
    elif layout == "five":
        s = 0.47
        for xc in (560, 790, 1020, 1250, 1480):
            items.append((carton, xc, 1330, s))
        for xc in (560, 790, 1020, 1250, 1480):
            items.append((bottle, xc - 66, 1410, s))
    out = np.array(bg).astype(np.float32)
    for img, xc, yb, s in items:
        o = grade(img.resize((int(img.size[0] * s), int(img.size[1] * s)), Image.LANCZOS))
        x = int(xc - o.size[0] / 2)
        y = int(yb - o.size[1])
        mult = shadows(np.ones((Hc, Wc), np.float32), o, x, yb)
        out *= mult[..., None]
        layer = Image.new("RGBA", (Wc, Hc), (0, 0, 0, 0))
        layer.paste(o, (x, y), o)
        la = np.array(layer).astype(np.float32)
        al = la[..., 3:] / 255
        out = out * (1 - al) + la[..., :3] * al
    out += np.random.normal(0, 2.0, out.shape)
    img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    crop = {"single": (274, 330, 1774, 1830), "three": (324, 480, 1724, 1880), "five": (224, 430, 1824, 2030)}[layout]
    img.crop(crop).resize((1600, 1600), Image.LANCZOS).save(out_path, quality=93)


if __name__ == "__main__":
    main(*sys.argv[1:5])
