"""Restore the real Housueioae pack faces onto a generated scene.

Warps the real bottle body and the carton front face (from the official pack
photo) onto every matching product instance in a generated image via SIFT +
RANSAC homography, then transfers the scene's shading and colour cast onto the
real pixels so the label is exact and the lighting still belongs to the scene.

usage: restore_label.py PACK_RGBA GEN_IMG OUT_IMG [parts=bottle,carton] [--max=N]
"""
import sys
import cv2
import numpy as np

PARTS = {
    # x0, x1, y0, y1 in the 1312x1312 official pack cutout
    "bottle": (240, 590, 560, 1210),
    "carton": (622, 986, 120, 1210),
}


def masked_blur(img, mask, sigma):
    num = cv2.GaussianBlur(img * mask, (0, 0), sigma)
    den = cv2.GaussianBlur(mask, (0, 0), sigma)
    return num / np.maximum(den, 1e-4)


def apply(out, gen, rgb, alpha, Hm, W, H):
    warped = cv2.warpPerspective(rgb, Hm, (W, H), flags=cv2.INTER_CUBIC).astype(np.float32)
    wa = cv2.warpPerspective(alpha, Hm, (W, H), flags=cv2.INTER_LINEAR)
    scale = np.sqrt(abs(np.linalg.det(Hm[:2, :2])))
    er = max(2, int(round(4 * scale)))
    wa = cv2.erode(wa, np.ones((er, er), np.uint8))
    wa = cv2.GaussianBlur(wa, (0, 0), max(1.0, 1.6 * scale))
    m = wa[:, :, None]
    sigma = max(6.0, 28 * scale)
    lg = cv2.cvtColor(gen, cv2.COLOR_BGR2GRAY).astype(np.float32) + 1
    ls = cv2.cvtColor(np.clip(warped, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32) + 1
    mm = (wa > 0.02).astype(np.float32)
    bg = masked_blur(lg, mm, sigma)
    bs = masked_blur(ls, mm, sigma)
    shade = np.where(bs > 1e-3, bg / np.maximum(bs, 1e-3), 1.0)
    shade = np.clip(np.nan_to_num(shade, nan=1.0, posinf=1.0, neginf=1.0), 0.55, 1.35)
    tmp = warped * shade[:, :, None]
    gain = (gen.astype(np.float32) * m).sum((0, 1)) / np.maximum((tmp * m).sum((0, 1)), 1)
    gain = np.clip(gain, 0.8, 1.2)
    tmp = tmp * gain + np.random.normal(0, 1.6, tmp.shape).astype(np.float32)
    return out * (1 - m) + tmp * m, wa, scale, gain


def restore(pack_path, gen_path, out_path, parts=("bottle", "carton"), max_inst=1):
    pack = cv2.imread(pack_path, cv2.IMREAD_UNCHANGED)
    gen = cv2.imread(gen_path, cv2.IMREAD_COLOR)
    H, W = gen.shape[:2]
    out = gen.astype(np.float32)
    sift = cv2.SIFT_create(nfeatures=20000)
    kg, dg = sift.detectAndCompute(cv2.cvtColor(gen, cv2.COLOR_BGR2GRAY), None)
    gpts = np.float32([k.pt for k in kg])
    report = []
    for name in parts:
        x0, x1, y0, y1 = PARTS[name]
        src = np.zeros_like(pack)
        src[y0:y1, x0:x1] = pack[y0:y1, x0:x1]
        alpha = src[:, :, 3].astype(np.float32) / 255.0
        if name == "bottle":
            ramp = np.clip((np.arange(alpha.shape[0]) - y0) / 45.0, 0, 1).astype(np.float32)
            alpha = alpha * ramp[:, None]
        rgb = src[:, :, :3]
        ks, ds = sift.detectAndCompute(cv2.cvtColor(rgb, cv2.COLOR_BGR2GRAY), (src[:, :, 3] > 128).astype(np.uint8) * 255)
        avail = np.ones(len(kg), bool)
        for inst in range(max_inst):
            idx = np.where(avail)[0]
            if len(idx) < 50:
                break
            knn = cv2.BFMatcher(cv2.NORM_L2).knnMatch(ds, dg[idx], k=2)
            good = [m for m, n in (p for p in knn if len(p) == 2) if m.distance < 0.75 * n.distance]
            if len(good) < 16:
                report.append(f"{name}#{inst}: {len(good)} matches, stop")
                break
            sp = np.float32([ks[m.queryIdx].pt for m in good])
            gp = np.float32([gpts[idx[m.trainIdx]] for m in good])
            Hm, inl = cv2.findHomography(sp, gp, cv2.RANSAC, 4.0)
            n_in = int(inl.sum()) if inl is not None else 0
            if Hm is None or n_in < 14:
                report.append(f"{name}#{inst}: {n_in} inliers, stop")
                break
            # sanity: the warped part must be a convex, non-degenerate quad
            corners = np.float32([[x0, y0], [x1, y0], [x1, y1], [x0, y1]]).reshape(-1, 1, 2)
            q = cv2.perspectiveTransform(corners, Hm).reshape(-1, 2)
            if not cv2.isContourConvex(q.astype(np.float32).reshape(-1, 1, 2)) or cv2.contourArea(q) < 2000:
                report.append(f"{name}#{inst}: degenerate quad, stop")
                break
            out, wa, scale, gain = apply(out, gen, rgb, alpha, Hm, W, H)
            # remove gen keypoints inside this instance so the next search finds another
            poly = q.astype(np.int32)
            inside = np.array([cv2.pointPolygonTest(poly, (float(p[0]), float(p[1])), False) >= 0 for p in gpts])
            avail &= ~inside
            report.append(f"{name}#{inst}: {n_in} inl, scale {scale:.2f}")
    cv2.imwrite(out_path, np.clip(out, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])
    print(" | ".join(report))


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    mx = 1
    for a in sys.argv[1:]:
        if a.startswith("--max="):
            mx = int(a.split("=")[1])
    parts = tuple(args[3].split(",")) if len(args) > 3 else ("bottle", "carton")
    restore(args[0], args[1], args[2], parts, mx)
