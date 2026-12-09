"""Real or Cake: the mug. A teal glazed mug of milky coffee with a heart drawn in the foam, and the
two halves a knife makes of it: chocolate sponge in three layers, a band of vanilla cream, a band
of salted caramel, dark ganache under the "coffee", all inside a thin skin of teal fondant.

One cuttable, made as the foods are (`cut_v1`): the whole mesh is the mug as a real mug (a solid:
the coffee is a shallow hollow in its top), the pieces are its two halves across x. The handle is
at +x and goes whole with P2. Also holds `cake`, the painted inside the five cakes share.
"""
import math
import sys

import bmesh
import numpy as np

import cut_v1 as cut
import food_shapes as S
import props_v1 as H
from props_v1 import UP, jp, kit, lathe

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "cakes", "cake-mug-v1", "CAKEMUG", 1.10
TEXTURE, PAINT = 512, 1024
GLAZE, SPONGE, COFFEE, CREAM = H.X[0], H.X[1], H.X[2], H.X[3]
CUT = cut.Cut(cut.slabs((0, 0, 0), (1, 0, 0), [0.0]))
MOVING = CUT.moving(size=1.0, gap=0.9)
WEIGHTS = {"P?_Cut": 1.3}
INFO = dict(name="Mug (real or cake)", category="real or cake, choppable", cut=CUT.info(),
            notes="CAKEMUG is the whole mug (the real object and the uncut cake alike); CAKEMUG_P1, _P2 are its halves, in place. P2 carries the handle. Inside: chocolate sponge, vanilla cream, salted caramel, ganache.")
VIEWS = [("whole and halves", (-0.5, -1.3, 0.7)), ("from the right", (1.2, -0.9, 0.6)), ("from above", (0.0, -0.5, 1.6))]
RIM = [(0.415 + 0.031 * math.cos(math.radians(a)), 1.069 + 0.031 * math.sin(math.radians(a))) for a in range(0, 181, 30)]
PROFILE = [(0.0, 0.0), (0.345, 0.0), (0.385, 0.035), (0.425, 0.50)] + RIM + [(0.382, 1.0), (0.0, 1.0)]
TEAL, DEEP, STONE = np.array([0.07, 0.56, 0.60]), np.array([0.03, 0.36, 0.45]), np.array([0.95, 0.89, 0.76])
BANDS = [(0.26, (0.40, 0.22, 0.12), "sponge"), (0.325, (1.0, 0.95, 0.84), "fill"), (0.59, (0.40, 0.22, 0.12), "sponge"),
         (0.645, (0.90, 0.56, 0.16), "fill"), (0.905, (0.40, 0.22, 0.12), "sponge"), (9.0, (0.20, 0.10, 0.06), "fill")]


def cake(P, depth, bands, skin, skin_t=0.024, coat_t=0.014, coat=(1.0, 0.96, 0.86), crumb=None, axis=2, seed=3, wave=0.007):
    """A cake cut open, at points P that lie `depth` under its outside. `bands`: [(top, rgb, "sponge" | "fill"), ...]
    from the bottom up along `axis`; `skin`: the icing's colour (one, or one a point); `coat`: the buttercream under it."""
    h = P[:, axis] + wave * 2 * (jp.noise(P, 0.16, seed) - 0.5)                          # no layer is cut dead level
    pores, big, speck = jp.noise(P, 0.020, seed + 1), jp.noise(P, 0.07, seed + 2), jp.noise(P, 0.013, seed + 7)
    col = np.zeros((len(P), 3))
    lo = -1e9
    for top, rgb, kind in bands:
        m = (h >= lo) & (h < top)
        rgb = np.asarray(rgb, dtype=float)
        if kind == "sponge":
            c = rgb[None, :] * (0.94 + 0.12 * big)[:, None]
            c = S.mix(c, rgb * 0.72, 0.75 * S.smooth(0.66, 0.78, pores))                 # air holes
            c = S.mix(c, np.minimum(rgb * 1.18 + 0.04, 1), 0.5 * S.smooth(0.36, 0.20, pores))
            edge = np.exp(-((h - lo) / 0.010) ** 2) + np.exp(-((top - h) / 0.010) ** 2)
            c = c * (1 - 0.10 * np.clip(edge, 0, 1))[:, None]                             # a little darker against the filling
        else:
            t = (h - lo) / max(min(top, 2.0) - lo, 1e-6)
            c = np.tile(rgb, (len(P), 1)) * (0.97 + 0.06 * big)[:, None]
            c = S.mix(c, np.minimum(rgb * 1.25 + 0.14, 1), 0.55 * np.exp(-((t - 0.68) / 0.16) ** 2))   # light caught along the band
            c = S.mix(c, rgb * 0.80, 0.5 * S.smooth(0.25, 0.0, t))
            if crumb is not None:                                                         # crumbs the knife dragged across
                c = S.mix(c, crumb, 0.9 * S.smooth(0.84, 0.88, speck))
        col[m] = c[m]
        lo = top
    col = S.mix(col, coat, S.smooth(skin_t + coat_t + 0.003, skin_t + coat_t - 0.003, depth))
    k = S.smooth(skin_t + 0.003, skin_t - 0.003, depth)[:, None]
    return np.clip(col * (1 - k) + np.asarray(skin, dtype=float) * k, 0, 1)


def handle():
    """A strap handle: an oval bar swept round most of an oval, both ends sunk in the wall."""
    bm = bmesh.new()
    n, m, rings = 8, 12, []
    for i in range(m + 1):
        t = math.radians(-120 + 240 * i / m)
        cx, cz = 0.43 + 0.265 * math.cos(t), 0.565 + 0.285 * math.sin(t)
        rings.append([bm.verts.new((cx + 0.042 * math.cos(a) * math.cos(t), 0.066 * math.sin(a), cz + 0.042 * math.cos(a) * math.sin(t)))
                      for a in (2 * math.pi * k / n for k in range(n))])
    for a, b in zip(rings, rings[1:]):
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    for row in (rings[0], rings[-1]):
        f = bm.faces.new(row)
        for e in f.edges:
            e.smooth = False
    return kit.solid(bm)


def make():
    CUT.trees = []
    c = H.Asset(MOD)
    body = lathe(UP, 0, 0, PROFILE, sides=32, soft=True)                   # round everywhere but the foot and the coffee's edge
    kit.crease(body, lambda e: all(v.co.z < 0.04 or (abs(v.co.z - 1.0) < 1e-6 and v.co.xy.length < 0.39) for v in e.verts) and abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-6)
    CUT.add(c, "Body", c.t(GLAZE, 0.35, 0.95), body, kit.flat(SPONGE, 0.6))
    CUT.keep(c, "Handle", c.t(GLAZE, 0.35, 0.95), handle(), piece=2)
    return c.done()


def coffee(P):
    """The top of the drink: milky coffee, darker crema at the wall, a heart poured in foam."""
    x, y = P[:, 0], P[:, 1]
    r = np.hypot(x, y)
    col = np.tile(np.array([0.70, 0.45, 0.24]), (len(P), 1)) * (0.96 + 0.08 * jp.noise(P, 0.09, 4))[:, None]
    col = S.mix(col, (0.46, 0.25, 0.11), S.smooth(0.28, 0.37, r))
    u, v = x / 0.185, (y - 0.035) / 0.185                                                 # the heart points to the front
    v = v + 0.25
    f = (u * u + v * v - 1) ** 3 - u * u * v ** 3
    col = S.mix(col, (1.0, 0.95, 0.84), S.smooth(0.05, -0.05, f))
    col = S.mix(col, (0.86, 0.62, 0.38), 0.6 * np.exp(-(f / 0.10) ** 2) * (f > 0))
    return col


def skin(P, N):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    r, ang = np.hypot(x, y), np.arctan2(y, x)
    col = np.tile(TEAL, (len(P), 1))
    col = S.mix(col, DEEP, 0.75 * S.smooth(0.55, 0.05, z))                                 # the glaze pools darker low down
    band = S.smooth(0.615, 0.625, z) * S.smooth(0.825, 0.815, z)                           # a cream band and its coral dots
    col = S.mix(col, STONE, band)
    arc = ((ang / (2 * math.pi) * 10.0 + 0.5) % 1.0 - 0.5) * 2 * math.pi * r / 10.0
    col = S.mix(col, (0.96, 0.40, 0.28), S.smooth(0.056, 0.048, np.hypot(arc, z - 0.72)) * (r > 0.40))
    col = S.mix(col, STONE, S.smooth(0.585, 0.58, z) * S.smooth(0.565, 0.57, z))   # a pinstripe under the band
    col = S.mix(col, STONE * 0.93, S.smooth(0.048, 0.040, z))                              # the unglazed foot
    col = S.sheen(col, N, broad=0.14, spot=0.36)
    inner = (r < 0.40) & (z > 0.99)
    col = np.where(inner[:, None], np.tile(DEEP, (len(P), 1)) * 1.15, col)                 # the wall above the coffee
    col = S.mix(col, (0.80, 0.95, 0.95), 0.45 * S.smooth(1.088, 1.096, z))                 # light on the lip
    top = (r < 0.392) & (z < 1.012) & (N[:, 2] > 0.7)
    return np.where(top[:, None], coffee(P), col)


def inside(P):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    depth = CUT.depth(P)
    drink = (z > 0.95) & (np.hypot(x, y) < 0.385)
    return cake(P, depth, BANDS, np.where(drink[:, None], np.array([0.60, 0.37, 0.19]), TEAL * 0.96), skin_t=0.026, crumb=(0.40, 0.22, 0.12))


def paint(p, c):
    body = H.part(p, "W_Body", "P?_Body")
    grip = H.part(p, "W_Handle", "P?_Handle")
    cuts = H.part(p, "P?_Cut")
    p.colour[body] = skin(p.P[body], p.N[body])
    if grip.any():
        P = p.P[grip]
        col = S.mix(np.tile(TEAL, (len(P), 1)), DEEP, 0.6 * S.smooth(0.55, 0.20, P[:, 2]))
        p.colour[grip] = S.sheen(col, p.N[grip], broad=0.16, spot=0.30)
    p.colour[cuts] = inside(p.P[cuts])
    p.light(amount=0.14, mask=body | grip)
    p.occlude(0.40, mask=body | grip)
    p.light(amount=0.05, mask=cuts)
