"""The converted garage, second version (C84, stripped back): what lies on the floor. A plain
slate-blue rug with a lighter blue-grey border band, lying flat; a cheap warm-white plastic laundry
basket with a grey hoodie heaped just over its rim and a white T-shirt on top of it. The
first version's play mat, studio light, power strips, cans, crisps and stray T-shirt are gone.

Room coordinates shared by every garage asset (one pivot): origin on the floor's top at the middle
of the front wall's inside face; x right, y back, z up; right wall inside x = 13.
"""
import math
import sys

import bmesh
import numpy as np

import props_v1 as H
from props_v1 import box, chamfer, cut

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "garage-room", "garage-floor-v2", "GARFL2", 2.0
TEXTURE = 1024
(RUG, BASKET, HOODIE, TEE) = (H.X[i] for i in range(4))

WITH = [dict(slug="desk-tier-01-v3", at=(8.6, 22.3, 0.0))]
WEIGHTS = {"Rug": 0.8, "Basket": 1.1, "Cloth_*": 1.1}
FLOATING = 1                 # the rug lies on the room's floor, which is not part of this asset
INFO = dict(name="Garage floor things v2 (C84)", category="garage room",
            notes="Rug and laundry basket, in room coordinates (the garage's shared pivot). Rug x -5..3, "
                  "y 8..15; basket x -12.5..-9.5, y 1.5..4.")
CENTRE, RADIUS = (-4.5, 8.5, 0.8), 10.5
VIEWS = [("gameplay camera", (0.20, -0.96, 0.25)), ("overview, front right", (1.0, -0.95, 0.85)),
         ("from the front", (0.0, -1.0, 0.35)), ("from above", (0.1, -0.2, 1.6))]

# ----------------------------------------------------------------------- the plan
RUG_X, RUG_Y, RUG_T = (-5.0, 3.0), (8.0, 15.0), 0.08
EDGE, BAND = 0.32, 0.55          # the rug's slate edge outside the band, and the band's width
BASKET_C, BASKET_Z = (-11.0, 2.75), 1.7


def bx(x0, x1, y0, y1, z0, z1):
    return box(min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), z0, z1, e=0.0)




def hard(bm):
    for e in bm.edges:
        e.smooth = False
    return bm


def quilt(top, bot, alternate=False):
    """A closed faceted solid from two grids of points: top surface, bottom surface and a strip joining
    their borders, each quad split into two triangles (alternating if asked)."""
    R, C = len(top), len(top[0])
    bm = bmesh.new()
    T = [[bm.verts.new(top[i][j]) for j in range(C)] for i in range(R)]
    B = [[bm.verts.new(bot[i][j]) for j in range(C)] for i in range(R)]

    def quad(a, b, c, d, alt):
        if alt:
            bm.faces.new((a, b, c))
            bm.faces.new((a, c, d))
        else:
            bm.faces.new((a, b, d))
            bm.faces.new((b, c, d))
    for i in range(R - 1):
        for j in range(C - 1):
            alt = bool((i + j) % 2) if alternate else False
            quad(T[i][j], T[i][j + 1], T[i + 1][j + 1], T[i + 1][j], alt)
            quad(B[i][j], B[i + 1][j], B[i + 1][j + 1], B[i][j + 1], not alt)
    ring = [(0, j) for j in range(C)] + [(i, C - 1) for i in range(1, R)] + \
           [(R - 1, j) for j in range(C - 2, -1, -1)] + [(i, 0) for i in range(R - 2, 0, -1)]
    for k in range(len(ring)):
        (a0, a1), (b0, b1) = ring[k], ring[(k + 1) % len(ring)]
        bm.faces.new((T[a0][a1], B[a0][a1], B[b0][b1], T[b0][b1]))
    H.kit.solid(bm)
    return hard(bm)




def lump(cx, cy, w, d, deg, z0, h, peak=(0.5, 0.5), nu=5, nv=4, seed=0.0, base=0.0):
    """A heap of crumpled cloth: a faceted dome over a rectangle, its top pushed about."""
    co, si = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    top, bot = [], []
    for i in range(nv + 1):
        rt, rb = [], []
        v = i / nv
        for j in range(nu + 1):
            u = j / nu
            lx, ly = (u - 0.5) * w, (v - 0.5) * d
            x, y = cx + lx * co - ly * si, cy + lx * si + ly * co
            edge = min(u, 1 - u, v, 1 - v) < 1e-6
            r = math.hypot((u - peak[0]) / 0.55, (v - peak[1]) / 0.55)
            dome = max(0.0, 1.0 - r * r) ** 0.6
            jig = 0.12 * math.sin(5.1 * u + 3.3 * v + seed) * math.sin(2.7 * u - 4.1 * v + 2 * seed)
            zt = z0 + base + (0.04 if edge else h * (dome + jig * dome + 0.12))
            rt.append((x, y, zt))
            rb.append((x, y, z0))
        top.append(rt)
        bot.append(rb)
    return quilt(top, bot)




def make():
    c = H.Asset(MOD)
    rug(c)
    laundry(c)
    return c.done()


# ----------------------------------------------------------------------- the rug
def rug(c):
    """A flat, low-pile rug: one slab, its top edges softly rounded off. The band is painted."""
    r = bx(RUG_X[0], RUG_X[1], RUG_Y[0], RUG_Y[1], 0.0, RUG_T)
    r = chamfer(r, width=0.03, where=lambda e: all(v.co.z > RUG_T - 0.001 for v in e.verts))
    c.add("Rug", c.t(RUG, 0.5, 0.8), r)


# ----------------------------------------------------------------------- the laundry
def basket_loft(x0, x1, y0, y1, grow, z0, z1):
    lo = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    hi = [(x0 - grow, y0 - grow), (x1 + grow, y0 - grow), (x1 + grow, y1 + grow), (x0 - grow, y1 + grow)]
    return H.kit.loft(H.UP, [(lo, z0), (hi, z1)])


def laundry(c):
    cx, cy = BASKET_C
    Z = BASKET_Z
    b = basket_loft(cx - 1.25, cx + 1.25, cy - 1.0, cy + 1.0, 0.25, 0.0, Z)
    b = chamfer(b, width=0.08, where=lambda e: all(v.co.z < 0.01 for v in e.verts))
    b = cut(b, basket_loft(cx - 1.13, cx + 1.13, cy - 0.88, cy + 0.88, 0.25 * 1.0, 0.12, Z + 0.4 * 1.0))
    holes = []
    for zc in (0.55, 1.05):                                  # front and back: two rows of five slots
        for k in range(5):
            xa = cx - 1.05 + k * 0.46
            holes.append(bx(xa, xa + 0.26, cy - 2.0, cy + 2.0, zc - 0.17, zc + 0.17))
    b = cut(b, H.bench.pieces(*holes))
    holes = []
    for zc in (0.55, 1.05):                                  # the ends: two rows of three, and a hand hole
        for k in range(3):
            ya = cy - 0.62 + k * 0.46
            holes.append(bx(cx - 2.0, cx + 2.0, ya, ya + 0.26, zc - 0.17, zc + 0.17))
    holes.append(bx(cx - 2.0, cx + 2.0, cy - 0.45, cy + 0.45, 1.26, 1.46))      # the hand hole, its top clear of the rim
    b = cut(b, H.bench.pieces(*holes))
    c.add("Basket", c.t(BASKET, 0.4, 0.85), b)
    # the rim: a thick rolled lip
    o = [(cx - 1.56, cy - 1.31), (cx + 1.56, cy - 1.31), (cx + 1.56, cy + 1.31), (cx - 1.56, cy + 1.31)]
    i = [(cx - 1.36, cy - 1.11), (cx + 1.36, cy - 1.11), (cx + 1.36, cy + 1.11), (cx - 1.36, cy + 1.11)]
    rim = H.ring(H.UP, o, i, Z - 0.16, Z + 0.04)
    c.add("Basket", c.t(BASKET, 0.4, 0.85), rim)
    # a grey hoodie heaped just over the rim
    c.add("Cloth_Hoodie", c.t(HOODIE, 0.4, 0.8), lump(cx - 0.1, cy + 0.12, 2.5, 1.9, 4.0, 1.2, 0.46, peak=(0.4, 0.6), nu=6, nv=4, seed=1.0))
    # a white T-shirt folded on top, near the front, just showing over the rim
    c.add("Cloth_Tee", c.t(TEE, 0.45, 0.85), lump(cx + 0.5, cy - 0.5, 1.25, 0.95, -16.0, 1.45, 0.4, peak=(0.45, 0.4), nu=4, nv=3, seed=2.5))


# ----------------------------------------------------------------------- paint
def paint(p, c):
    P, N = p.P, p.N

    def part(*names):
        return H.part(p, *names)

    # the rug: a slate field, a lighter blue-grey band a little in from its edge, a faint pile
    rug = part("Rug")
    if rug.any():
        Q = P[rug]
        d = np.minimum.reduce([Q[:, 0] - RUG_X[0], RUG_X[1] - Q[:, 0], Q[:, 1] - RUG_Y[0], RUG_Y[1] - Q[:, 1]])
        band = ((d > EDGE) & (d < EDGE + BAND)).astype(float)
        border = np.array([0.52, 0.56, 0.66])                     # light blue-grey (#8590A8)
        p.colour[rug] = p.colour[rug] * (1 - band)[:, None] + border[None] * band[:, None]
    p.vary(rug, 0.015, 1.5, seed=2)
    # the basket's inside a step darker and warmer; the clothes with soft value changes
    bk = part("Basket")
    inside = bk & (np.abs(P[..., 0] - BASKET_C[0]) < 1.35) & (np.abs(P[..., 1] - BASKET_C[1]) < 1.1) & (P[..., 2] < BASKET_Z - 0.05)
    p.tint(inside, np.array([0.78, 0.74, 0.7]), 0.4)
    p.vary(part("Cloth_*"), 0.04, 0.4, seed=3)
    H.jobs(p, c, "colour")

    # ---- light and shadow: soft, warm-neutral, no outlines
    p.occlude(0.42, tint=(0.42, 0.36, 0.4), gamma=1.0)
    p.light(direction=(0.45, -0.4, 0.8), amount=0.16, sky=0.1)
    KEY = np.array([0.42, -0.5, 0.76])
    KEY = KEY / np.linalg.norm(KEY)
    for name, lit_c, shade_c, amt in (("Cloth_*", (1.0, 0.96, 0.9), (0.6, 0.56, 0.58), 0.5),
                                      ("Basket", (1.0, 0.98, 0.94), (0.6, 0.56, 0.58), 0.35)):
        m = part(name)
        if not m.any():
            continue
        k = N[m] @ KEY
        t = np.clip((k - 0.55) / 0.35, -1.0, 1.0)
        lo, hi = np.clip(-t, 0, 1)[:, None], np.clip(t, 0, 1)[:, None]
        col = p.colour[m]
        col = col * (1 - amt * lo) + col * np.array(shade_c)[None] * (amt * lo)
        col = 1.0 - (1.0 - col) * (1.0 - np.array(lit_c)[None] * (0.4 * amt * hi))
        p.colour[m] = col
