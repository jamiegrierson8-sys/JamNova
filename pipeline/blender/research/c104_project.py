"""C104 research: painting from a camera view (projected paint). A prototype, not a toolkit module.

The painter (`jamnova_paint.Painter`) knows, for every texel, where it lies (`p.P`) and which way
it faces (`p.N`). A view (an eye, a target, a lens) projects every texel to a pixel of that
view's picture, and a z-buffer made from the texels themselves says which texels the view sees.
So a picture of the painted asset can be made from any view (`View.picture`), marks can be drawn
in 2D on that picture's own pixels (`radial`, `linear`, `polygon`), and laid back onto exactly the
texels that carry those pixels (`View.lay`), fading where the surface turns away.

    bin/jamnova blender -b ... or:
    Blender -b --factory-startup --python pipeline/blender/research/c104_project.py -- MODULE OUT

builds MODULE's parts in memory, paints them with its own `paint`, then applies the composition
in `demo()` and writes pictures before and after to OUT. Nothing is written to the asset's
texture folder, and nothing is exported.
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
BLENDER = os.path.dirname(HERE)


class View:
    def __init__(self, p, eye, target, lens=50.0, res=640, sensor=36.0, eps=None):
        self.p, self.res = p, res
        eye, target = np.asarray(eye, float), np.asarray(target, float)
        f = target - eye
        f /= np.linalg.norm(f)
        r = np.cross(f, (0.0, 0.0, 1.0))
        r = r / np.linalg.norm(r) if np.linalg.norm(r) > 1e-6 else np.array([1.0, 0.0, 0.0])
        u = np.cross(r, f)
        self.eye, self.f, self.r, self.u = eye, f, r, u
        focal = self.focal = lens / sensor * res
        m = p.mask
        P = p.P[m]
        d = P - eye
        z = d @ f
        x = (d @ r) / z * focal
        y = (d @ u) / z * focal
        self.px = res / 2 + x                      # pixel coordinates, x right, y down
        self.py = res / 2 - y
        self.z = z
        to_eye = -d / np.linalg.norm(d, axis=1)[:, None]
        self.cos = np.einsum("ij,ij->i", p.N[m], to_eye)
        ix, iy = np.floor(self.px).astype(int), np.floor(self.py).astype(int)
        inside = (ix >= 0) & (ix < res) & (iy >= 0) & (iy < res) & (z > 0) & (self.cos > 0.0)
        pix = np.where(inside, iy * res + ix, -1)
        # the z-buffer, from the texels themselves: the nearest wins each pixel
        order = np.argsort(-z)
        zbuf = np.full(res * res, np.inf)
        k = order[inside[order]]
        zbuf[pix[k]] = z[k]
        self.zbuf = zbuf.reshape(res, res)
        size = float(np.ptp(P, axis=0).max())
        self.eps = eps if eps is not None else 0.006 * size
        # a texel is seen if it is no deeper than the nearest at its pixel or a neighbour's
        near = self.zbuf.copy()
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                near = np.minimum(near, np.roll(np.roll(self.zbuf, dy, 0), dx, 1))
        self.seen = inside & (z <= near.reshape(-1)[np.maximum(pix, 0)] + self.eps)
        self.pix, self.order = pix, order

    def to_pixel(self, point):
        """Where a 3D point falls in this view's picture (x right, y down)."""
        d = np.asarray(point, float) - self.eye
        z = d @ self.f
        return (self.res / 2 + (d @ self.r) / z * self.focal, self.res / 2 - (d @ self.u) / z * self.focal)

    def picture(self, colour=None, background=(0.46, 0.48, 0.51)):
        """The painted asset as this view sees it: an (res, res, 3) array, nearest texel per pixel."""
        c = (self.p.colour if colour is None else colour)[self.p.mask]
        img = np.tile(np.asarray(background, float), (self.res * self.res, 1))
        k = self.order[self.seen[self.order]]
        img[self.pix[k]] = c[k]
        return img.reshape(self.res, self.res, 3)

    def sample(self, layer):
        """Bilinear sample of an (res, res, C) layer at every texel's pixel."""
        x = np.clip(self.px - 0.5, 0, self.res - 1.001)
        y = np.clip(self.py - 0.5, 0, self.res - 1.001)
        x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
        fx, fy = (x - x0)[:, None], (y - y0)[:, None]
        a, b = layer[y0, x0], layer[y0, x0 + 1]
        c, d = layer[y0 + 1, x0], layer[y0 + 1, x0 + 1]
        return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy

    def weight(self, turn=0.25, through=False):
        """How much a texel takes from this view: 1 facing it, fading to 0 as it turns away.
        `through` lets texels hidden behind others take it too (a light, not a brush)."""
        w = np.clip(self.cos / turn, 0.0, 1.0)
        return w * (self.seen if not through else (self.cos > 0))

    def lay(self, layer, mode="over", amount=1.0, turn=0.25, through=False, only=None):
        """Lay an (res, res, 4) RGBA layer onto the texels this view sees.
        mode: over (paint), multiply (shade), screen (light), value (scale value by colour's red)."""
        p, m = self.p, self.p.mask
        s = self.sample(layer)
        a = s[:, 3] * self.weight(turn, through) * amount
        if only is not None:
            a = a * only[m]
        col = p.colour[m]
        rgb = s[:, :3]
        if mode == "over":
            new = col * (1 - a[:, None]) + rgb * a[:, None]
        elif mode == "multiply":
            new = col * (1 - a[:, None] + rgb * a[:, None])
        elif mode == "screen":
            new = 1 - (1 - col) * (1 - rgb * a[:, None])
        else:
            raise ValueError(mode)
        p.colour[m] = np.clip(new, 0.0, 1.0)
        return a


# ------------------------------------------------------------------ marks drawn in a view's pixels
def _grid(res):
    y, x = np.mgrid[0:res, 0:res].astype(float) + 0.5
    return x, y


def radial(res, cx, cy, radius, rgb, alpha=1.0, power=2.0):
    x, y = _grid(res)
    t = np.clip(1 - np.hypot(x - cx, y - cy) / radius, 0, 1) ** power
    out = np.zeros((res, res, 4))
    out[..., :3] = rgb
    out[..., 3] = t * alpha
    return out


def linear(res, p0, p1, rgb0, rgb1, a0=1.0, a1=1.0):
    x, y = _grid(res)
    d = np.array(p1, float) - np.array(p0, float)
    t = np.clip(((x - p0[0]) * d[0] + (y - p0[1]) * d[1]) / (d @ d), 0, 1)[..., None]
    out = np.zeros((res, res, 4))
    out[..., :3] = np.asarray(rgb0) * (1 - t) + np.asarray(rgb1) * t
    out[..., 3] = (a0 * (1 - t) + a1 * t)[..., 0]
    return out


def polygon(res, pts, rgb, alpha=1.0, soft=6.0):
    """A filled polygon in pixels, its edge softened over `soft` pixels."""
    x, y = _grid(res)
    pts = np.asarray(pts, float)
    inside = np.zeros((res, res), bool)
    dist = np.full((res, res), np.inf)
    for i in range(len(pts)):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
        cross = ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0 + 1e-12) + x0)
        inside ^= cross
        dx, dy = x1 - x0, y1 - y0
        t = np.clip(((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy + 1e-12), 0, 1)
        dist = np.minimum(dist, np.hypot(x - (x0 + t * dx), y - (y0 + t * dy)))
    a = np.where(inside, np.clip(0.5 + dist / (2 * soft), 0, 1), np.clip(0.5 - dist / (2 * soft), 0, 1))
    out = np.zeros((res, res, 4))
    out[..., :3] = rgb
    out[..., 3] = a * alpha
    return out


def save(img, path):
    import bpy
    h, w = img.shape[:2]
    im = bpy.data.images.new(os.path.basename(path), w, h, alpha=False)
    px = np.ones((h, w, 4))
    px[..., :3] = np.clip(img[::-1], 0, 1)
    im.pixels.foreach_set(px.astype(np.float32).ravel())
    im.filepath_raw = path
    im.file_format = "PNG"
    im.save()
    bpy.data.images.remove(im)


def side_by_side(*imgs):
    return np.concatenate(imgs, axis=1)


# ------------------------------------------------------------------ harness
def paint_in_memory(name):
    """Build MODULE's parts and paint them with its own `paint`, as props_v1.finish does, without
    writing a texture or exporting. Returns (module, painter)."""
    sys.path[:0] = [BLENDER, os.path.join(BLENDER, "builds")]
    import props_v1 as H
    from jamnova_paint import Painter
    mod = H.module(name)
    H.build(mod)
    obs = H.objects(mod)
    weights = {**getattr(mod, "WEIGHTS", {}), "*Glass*": 0.5, "Neon*": 0.3}
    size = getattr(mod, "PAINT", 2048)
    p = Painter(obs, mod.PREFIX + "_proj", H.atlas(mod), size=size, scale=1.0, weights=weights, samples=24,
                margin=getattr(mod, "MARGIN", H.MARGIN), clear=["*Glass*"])
    mod.paint(p, mod.make())
    return mod, p


def views_for(p):
    m = p.mask
    P = p.P[m]
    lo, hi = P.min(axis=0), P.max(axis=0)
    c = (lo + hi) / 2
    size = float(np.ptp(P, axis=0).max())
    def at(direction, dist=3.2):
        d = np.asarray(direction, float)
        return c + d / np.linalg.norm(d) * size * dist
    return c, size, at


if __name__ == "__main__" and "--" in sys.argv:
    args = sys.argv[sys.argv.index("--") + 1:]
    name, out = args[0], args[1]
    os.makedirs(out, exist_ok=True)
    mod, p = paint_in_memory(name)
    c, size, at = views_for(p)
    demo_name = args[2] if len(args) > 2 else "demo"
    import importlib
    sys.path.insert(0, HERE)
    comp = importlib.import_module("c104_project_" + demo_name) if demo_name != "demo" else None
    pdir = getattr(mod, "VIEWS", [(None, (-0.55, -1.0, 0.75))])[0][1]
    player = View(p, at(pdir), c, lens=50, res=640)
    others = [View(p, at(d), c, lens=50, res=640) for d in ((0, -1, 0.1), (1, 0, 0.1), (0.6, 1.0, 0.8))]
    before = [player.picture()] + [v.picture() for v in others]
    save(player.picture(), os.path.join(out, "canvas-player.png"))
    np.save(os.path.join(out, "colour-before.npy"), p.colour)
    if comp is not None:
        comp.compose(p, player, View, radial=radial, linear=linear, polygon=polygon, at=at, centre=c, size=size, mod=mod)
        after = [player.picture()] + [v.picture() for v in others]
        save(np.concatenate([side_by_side(*before), side_by_side(*after)], axis=0), os.path.join(out, "before-after.png"))
        save(side_by_side(before[0], after[0]), os.path.join(out, "player-before-after.png"))
    print("PROJECT done", out)
