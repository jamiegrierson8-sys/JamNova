"""C104 research: carry a concept picture's painting onto a model by projection. Feasibility only.

    Blender -b --factory-startup --python pipeline/blender/research/c104_transfer.py -- TIER PICTURE OUT

Builds painted camera TIER (`camera_tiers_v10`) in memory only (nothing is written to its texture
folder or exported), finds the view from which its silhouette best matches PICTURE, lays the
picture's colours onto the texels that view sees, and writes to OUT: the picture, the approved
painting and the transferred painting from the matched view, and the transfer from other views.
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
BLENDER = os.path.dirname(HERE)
sys.path[:0] = [HERE, BLENDER, os.path.join(BLENDER, "builds")]

import bpy  # noqa: E402
import c104_project as cp  # noqa: E402


def load_picture(path):
    im = bpy.data.images.load(path)
    w, h = im.size
    a = np.array(im.pixels[:], dtype=np.float64).reshape(h, w, 4)[::-1, :, :3]
    bpy.data.images.remove(im)
    return a


def silhouette_of_picture(img):
    corners = np.concatenate([img[:8, :8].reshape(-1, 3), img[-8:, -8:].reshape(-1, 3), img[:8, -8:].reshape(-1, 3)])
    bg = np.median(corners, axis=0)
    return np.linalg.norm(img - bg, axis=2) > 0.10


def bbox(mask):
    ys, xs = np.nonzero(mask)
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def normalised(mask, n=128):
    """The mask cropped to its box and resampled to n x n (nearest), keeping aspect by padding."""
    x0, y0, x1, y1 = bbox(mask)
    w, h = x1 - x0, y1 - y0
    s = max(w, h)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    ys = np.clip(((np.arange(n) + 0.5) / n - 0.5) * s + cy, 0, mask.shape[0] - 1).astype(int)
    xs = np.clip(((np.arange(n) + 0.5) / n - 0.5) * s + cx, 0, mask.shape[1] - 1).astype(int)
    out = mask[ys][:, xs]
    inside_y = (((np.arange(n) + 0.5) / n - 0.5) * s + cy >= 0) & (((np.arange(n) + 0.5) / n - 0.5) * s + cy < mask.shape[0])
    inside_x = (((np.arange(n) + 0.5) / n - 0.5) * s + cx >= 0) & (((np.arange(n) + 0.5) / n - 0.5) * s + cx < mask.shape[1])
    return out & inside_y[:, None] & inside_x[None, :], (cx, cy, s)


def splat_mask(P, eye, target, lens, res=256):
    f = target - eye; f /= np.linalg.norm(f)
    r = np.cross(f, (0, 0, 1.0)); r /= np.linalg.norm(r)
    u = np.cross(r, f)
    d = P - eye
    z = d @ f
    foc = lens / 36.0 * res
    x = (res / 2 + (d @ r) / z * foc).astype(int)
    y = (res / 2 - (d @ u) / z * foc).astype(int)
    ok = (x >= 0) & (x < res) & (y >= 0) & (y < res)
    m = np.zeros((res, res), bool)
    m[y[ok], x[ok]] = True
    for _ in range(2):                                    # close the gaps between sampled texels
        m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
    return m


def fit(p, ref_mask, centre, size, lens):
    P = p.P[p.mask][:: 23]
    ref, _ = normalised(ref_mask)
    best = (-1, None)
    def score(az, el):
        d = np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])
        eye = centre + d * size * 3.2
        m, _ = normalised(splat_mask(P, eye, centre, lens))
        return (m & ref).sum() / max((m | ref).sum(), 1), eye
    for az in np.radians(np.arange(0, 360, 10)):
        for el in np.radians(np.arange(-10, 70, 8)):
            s, eye = score(az, el)
            if s > best[0]:
                best = (s, eye, az, el)
    s, eye, az0, el0 = best
    for az in az0 + np.radians(np.arange(-8, 9, 2)):
        for el in el0 + np.radians(np.arange(-6, 7, 2)):
            s2, eye2 = score(az, el)
            if s2 > best[0]:
                best = (s2, eye2, az, el)
    return best


def main(tier, picture, out):
    import camera_tiers_v10 as c10
    import jamnova_paint as jp
    os.makedirs(out, exist_ok=True)
    c10.build(tier)
    mod = c10.module(tier)
    p = jp.Painter(c10.objects(tier), f"CAM{tier:02d}proj", c10.atlas(tier), size=2048, scale=c10.SCALE,
                   weights=getattr(mod, "WEIGHTS", None), samples=24, margin=c10.MARGIN)
    mod.paint(p)
    approved = p.colour.copy()
    img = load_picture(picture)
    ref = silhouette_of_picture(img)
    P = p.P[p.mask]
    lo, hi = P.min(axis=0), P.max(axis=0)
    centre, size = (lo + hi) / 2, float(np.ptp(P, axis=0).max())
    lens = 50.0
    s, eye, az, el = fit(p, ref, centre, size, lens)
    print("FIT iou %.3f az %.1f el %.1f" % (s, math.degrees(az), math.degrees(el)))
    res = 768
    v = cp.View(p, eye, centre, lens=lens, res=res)
    # the picture laid into the view's own pixels: box to box
    vm = v.zbuf < np.inf
    vx0, vy0, vx1, vy1 = bbox(vm)
    px0, py0, px1, py1 = bbox(ref)
    yy, xx = np.mgrid[0:res, 0:res].astype(float) + 0.5
    sx = px0 + (xx - vx0) / (vx1 - vx0) * (px1 - px0)
    sy = py0 + (yy - vy0) / (vy1 - vy0) * (py1 - py0)
    ix = np.clip(sx.astype(int), 0, img.shape[1] - 1)
    iy = np.clip(sy.astype(int), 0, img.shape[0] - 1)
    layer = np.zeros((res, res, 4))
    layer[..., :3] = img[iy, ix]
    inside = ref[iy, ix]
    # keep away from the picture's own edge, where the background bleeds in
    for _ in range(3):
        inside = inside & np.roll(inside, 1, 0) & np.roll(inside, -1, 0) & np.roll(inside, 1, 1) & np.roll(inside, -1, 1)
    layer[..., 3] = inside
    pic_in_view = np.where(inside[..., None], layer[..., :3], 0.12)
    before = v.picture()
    v.lay(layer, "over", amount=1.0, turn=0.35)
    after = v.picture()
    transfer = p.colour.copy()
    others = []
    for d in ((0.3, -1.0, 0.35), (-1.0, -0.2, 0.3), (0.2, 1.0, 0.4)):
        dd = np.array(d) / np.linalg.norm(d)
        w = cp.View(p, centre + dd * size * 3.2, centre, lens=lens, res=res)
        p.colour = approved; a = w.picture()
        p.colour = transfer; b = w.picture()
        others.append(np.concatenate([a, b], axis=0))
    p.colour = transfer
    cp.save(np.concatenate([pic_in_view, before, after], axis=1), os.path.join(out, "matched-view.png"))
    cp.save(np.concatenate(others, axis=1), os.path.join(out, "other-views.png"))
    print("TRANSFER done", out)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    main(int(a[0]), a[1], a[2])
