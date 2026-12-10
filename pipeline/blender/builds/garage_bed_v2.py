"""The converted garage, second version (C84, stripped back): where the would-be YouTuber sleeps. A
single mattress on two pallets standing level on their own blocks along the left wall, a neat
tomato-red duvet pulled up over most of it in a few calm, big folds, its edge hanging down the
room side; a plain white pillow. At the foot, on the floor, one plain cardboard box with a strip
of tape. Everything else of the first version (books, crate and what was on it, pizza boxes) is gone.

Room coordinates shared by every garage asset (one pivot): origin on the floor's top at the middle
of the front wall's inside face; x right, y back, z up; left wall inside x = -13.
"""
import math
import sys

import bmesh
import numpy as np
from mathutils import Matrix, Vector

import props_v1 as H
from props_v1 import box, chamfer, jp, prism

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "garage-room", "garage-bed-v2", "GARBD2", 3.0
TEXTURE = 1024
(PINE, MATT, DUVET, PILLOW, CARD) = (H.X[i] for i in range(5))

WITH = [dict(slug="desk-tier-01-v3", at=(8.6, 22.3, 0.0))]
WEIGHTS = {"Duvet": 1.1, "Mattress": 0.9, "Pillow": 1.0, "Pallet*": 0.8, "Box": 1.0}
FLOATING = 1                 # the box stands on the room's floor, which is not part of this asset
INFO = dict(name="Garage bed v2 (C84)", category="garage room",
            notes="Pallet bed, duvet, pillow and one cardboard box, in room coordinates (the garage's "
                  "shared pivot). Bed x -12.8..-8.3, y 9..17.5; box x -12.5..-10, y 6..8.5.")
CENTRE, RADIUS = (-10.4, 12.5, 1.2), 7.2
VIEWS = [("gameplay camera", (0.20, -0.96, 0.25)), ("overview, front right", (1.0, -0.95, 0.85)),
         ("from the room", (1.0, -0.25, 0.35)), ("from above", (0.25, -0.35, 1.6))]

# ----------------------------------------------------------------------- the plan
BED_X, BED_Y = (-12.8, -8.3), (9.0, 17.5)
PALLETS = ((9.0, 13.2), (13.3, 17.5))
BLOCK_Z, STRINGER_Z, DECK_Z = (0.0, 0.47), (0.45, 0.62), (0.60, 0.76)
MAT_X, MAT_Y, MAT_Z = (-12.65, -8.75), (9.3, 17.3), (0.74, 1.62)
MT = MAT_Z[1]
BOX_C, BOX_W, BOX_D, BOX_H, BOX_TURN = (-11.28, 7.22), 2.3, 2.0, 1.5, 6.0


def bx(x0, x1, y0, y1, z0, z1):
    return box(min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), z0, z1, e=0.0)


def turned_rect(cx, cy, w, d, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]


def moved(bm, m):
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
    return bm


def hard(bm):
    for e in bm.edges:
        e.smooth = False
    return bm


def quilt(top, bot, flip=False, alternate=True):
    """A closed faceted solid from two grids of points (rows of 3D points, the same shape): the top
    surface, the bottom surface and a strip joining their borders. Each quad is split into two
    triangles, alternating, so a coarse grid reads as cloth folded into flat facets."""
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
            alt = ((i + j) % 2 if alternate else 0) == (1 if flip else 0)
            quad(T[i][j], T[i][j + 1], T[i + 1][j + 1], T[i + 1][j], alt)
            quad(B[i][j], B[i + 1][j], B[i + 1][j + 1], B[i][j + 1], not alt)
    ring = [(0, j) for j in range(C)] + [(i, C - 1) for i in range(1, R)] + \
           [(R - 1, j) for j in range(C - 2, -1, -1)] + [(i, 0) for i in range(R - 2, 0, -1)]
    for k in range(len(ring)):
        (a0, a1), (b0, b1) = ring[k], ring[(k + 1) % len(ring)]
        bm.faces.new((T[a0][a1], B[a0][a1], B[b0][b1], T[b0][b1]))
    H.kit.solid(bm)
    return hard(bm)


def offset_down(top, t, away=None):
    """The underside of a sheet: each point moved by t against its surface normal (from the grid).
    The normal is turned to face up, or away from the point `away` (what the sheet lies over)."""
    R, C = len(top), len(top[0])
    V = [[Vector(p) for p in row] for row in top]
    out = []
    for i in range(R):
        row = []
        for j in range(C):
            du = V[i][min(j + 1, C - 1)] - V[i][max(j - 1, 0)]
            dv = V[min(i + 1, R - 1)][j] - V[max(i - 1, 0)][j]
            n = dv.cross(du)
            if (n.dot(V[i][j] - Vector(away)) if away is not None else n.z) < 0:
                n = -n
            n.normalize()
            row.append(tuple(V[i][j] - n * (t(i, j) if callable(t) else t)))
        out.append(row)
    return out



def make():
    c = H.Asset(MOD)
    pallets(c)
    mattress(c)
    duvet(c)
    pillow(c)
    cardboard_box(c)
    return c.done()


# ----------------------------------------------------------------------- pallets
def pallets(c):
    """Two pallets end to end, level on all their blocks."""
    x0, x1 = BED_X
    wood = c.t(PINE, 0.45, 0.8)
    under = c.t(PINE, 0.25, 0.45)
    bw = 0.64
    gap = (x1 - x0 - 5 * bw) / 4
    bxs = [(x0 + 0.3, 0.6), ((x0 + x1) / 2, 0.6), (x1 - 0.3, 0.6)]
    for k, (y0, y1) in enumerate(PALLETS):
        for b in range(5):
            bx0 = x0 + b * (bw + gap)
            c.add("Pallet_Deck", wood, bx(bx0, bx0 + bw, y0, y1, DECK_Z[0], DECK_Z[1]))
        rows = [(y0, y0 + 0.5), ((y0 + y1) / 2 - 0.25, (y0 + y1) / 2 + 0.25), (y1 - 0.5, y1)]
        for r, (ya, yb) in enumerate(rows):
            ya_, yb_ = (ya + 0.04 if r == 0 else ya), (yb - 0.04 if r == 2 else yb)
            c.add("Pallet_Stringer", wood, bx(x0 + 0.05, x1 - 0.05, ya_, yb_, STRINGER_Z[0], STRINGER_Z[1]))
            for xc, w in bxs:
                c.add("Pallet_Block", under, bx(xc - w / 2, xc + w / 2, ya + 0.02, yb - 0.02, BLOCK_Z[0], BLOCK_Z[1]))


# ----------------------------------------------------------------------- mattress, duvet, pillow
def mattress(c):
    m = bx(MAT_X[0], MAT_X[1], MAT_Y[0], MAT_Y[1], MAT_Z[0], MAT_Z[1])
    c.add("Mattress", c.t(MATT, 0.55, 0.95), chamfer(m, width=0.16))


DUVET_ROWS = [  # y, the fold through that row at the wall side and at the room side (+ ridge, - hollow), and its skew
    (9.0, 0, 0, 0), (9.32, 0, 0, 0), (10.4, 0.0, 0.04, 0.0), (11.55, 0.02, 0.17, 0.08), (12.7, 0.1, 0.02, -0.05),
    (13.85, 0.02, 0.08, 0.04), (14.75, 0.17, 0.2, 0.0), (15.25, 0.2, 0.24, 0.0), (15.6, 0, 0, 0)]
DUVET_COLS = [-12.75, -11.8, -10.75, -9.75, -8.9, -8.5, -8.2]


def duvet(c):
    """Pulled up over most of the bed and straightened: two long, low folds, a soft turn-down at the
    head, the hem hanging evenly down the room side and a short drop over the foot."""
    top = []
    nrow = len(DUVET_ROWS)
    for i, (y, aw, ar, skew) in enumerate(DUVET_ROWS):
        row = []
        for j, x in enumerate(DUVET_COLS):
            t = (x + 12.75) / 3.85
            a = aw + (ar - aw) * min(1.0, t)
            yy = y + skew * (min(x, -8.9) + 10.75)
            if j <= 4:
                z = MT + 0.14 + a
            elif j == 5:
                z = MT - 0.12 + 0.5 * a
            else:                                   # the hanging side, in gentle folds of its own
                z = 0.92 + 0.3 * a - 0.05 * (i % 2)
                x = x + 0.1 * a + 0.04 * math.sin(i * 2.2)
            if i == nrow - 1:
                z = MT + 0.05 if j <= 5 else 1.15
            if i == 0:
                z = 1.18 if j <= 5 else 0.95
            elif i == 1 and j <= 4:
                z = MT + 0.08
            row.append((x, yy, z))
        top.append(row)
    c.add("Duvet", c.t(DUVET, 0.36, 0.56, top=0.0), quilt(top, offset_down(top, 0.15, away=(-10.7, 13.3, 0.3)), alternate=False))


def pillow(c):
    """A plain white pillow across the head of the bed, lightly dented."""
    cx, cy, w, d, deg = -10.85, 16.45, 2.5, 1.4, -3.0
    co, si = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    nu, nv = 6, 4
    top, bot = [], []
    for i in range(nv + 1):
        rt, rb = [], []
        v = i / nv
        for j in range(nu + 1):
            u = j / nu
            lx, ly = (u - 0.5) * w, (v - 0.5) * d
            x, y = cx + lx * co - ly * si, cy + lx * si + ly * co
            edge = min(u, 1 - u, v, 1 - v) < 1e-6
            dome = (math.sin(math.pi * u) ** 0.45) * (math.sin(math.pi * v) ** 0.45)
            dent = 0.05 * math.exp(-(((u - 0.55) / 0.22) ** 2 + ((v - 0.5) / 0.3) ** 2))
            zt = MT + 0.06 + (0.0 if edge else 0.5 * dome - dent)
            zb = MT + (0.0 if edge else -0.03)
            rt.append((x, y, zt + (0.02 if edge else 0.0)))
            rb.append((x, y, zb))
        top.append(rt)
        bot.append(rb)
    c.add("Pillow", c.t(PILLOW, 0.5, 0.95), quilt(top, bot, alternate=False))


# ----------------------------------------------------------------------- the box at the foot
def cardboard_box(c):
    """One plain cardboard box on the floor, its flaps taped shut (the tape is painted)."""
    b = chamfer(bx(-BOX_W / 2, BOX_W / 2, -BOX_D / 2, BOX_D / 2, 0.0, BOX_H), width=0.04)
    m = Matrix.Translation((BOX_C[0], BOX_C[1], 0.0)) @ Matrix.Rotation(math.radians(BOX_TURN), 4, "Z")
    c.add("Box", c.t(CARD, 0.4, 0.85), moved(b, m))


# ----------------------------------------------------------------------- paint
def local(P, centre, deg):
    """Points in a turned box's own frame (x across, y back)."""
    c, s = math.cos(math.radians(-deg)), math.sin(math.radians(-deg))
    x, y = P[:, 0] - centre[0], P[:, 1] - centre[1]
    return np.stack([x * c - y * s, x * s + y * c, P[:, 2]], axis=1)


def paint(p, c):
    P, N = p.P, p.N

    def part(*names):
        return H.part(p, *names)

    # pallets: each board its own value of pine, a soft grain along it
    wood = part("Pallet_*")
    if wood.any():
        Q = P[wood]
        key = np.floor((Q[:, 0] + 13) / 0.98) * 7.1 + np.floor(Q[:, 1] / 0.5) * 0.3
        h = np.sin(key * 12.9898) * 43758.5453
        h = h - np.floor(h)
        p.colour[wood] = p.colour[wood] * (0.92 + 0.14 * h)[:, None]
        H.wood(p, wood, axis=1, seed=3, lines=1.4, strength=0.3)
    p.vary(part("Pallet_*"), 0.04, 0.9, seed=3, warm=0.02)
    p.vary(part("Duvet"), 0.04, 1.2, seed=12, warm=0.02)
    p.vary(part("Pillow"), 0.03, 0.6, seed=5)
    p.vary(part("Box"), 0.03, 0.8, seed=7, warm=0.01)
    # the box's tape: one strip of paler, faintly glossy tape along the top and down both ends
    bxm = part("Box")
    if bxm.any():
        Q = local(P[bxm], BOX_C, BOX_TURN)
        M = local(N[bxm] + np.array([BOX_C[0], BOX_C[1], 0.0])[None], BOX_C, BOX_TURN)
        along = np.abs(Q[:, 1]) < 0.17
        top = M[:, 2] > 0.5
        ends = (np.abs(M[:, 0]) > 0.5) & (Q[:, 2] > BOX_H - 0.5)
        tape = (along & (top | ends)).astype(float)[:, None]
        p.colour[bxm] = p.colour[bxm] * (1 - 0.55 * tape) + np.array([0.86, 0.74, 0.54])[None] * (0.55 * tape)
    H.jobs(p, c, "colour")

    # ---- light and shadow: soft, warm-neutral, no outlines
    p.occlude(0.42, tint=(0.42, 0.34, 0.36), gamma=1.0)
    p.light(direction=(0.45, -0.4, 0.8), amount=0.16, sky=0.1)
    KEY = np.array([0.42, -0.5, 0.76])
    KEY = KEY / np.linalg.norm(KEY)
    for name, lit_c, shade_c, amt, gain in (("Duvet", (1.0, 0.5, 0.4), (0.56, 0.16, 0.2), 0.75, 0.2),
                                            ("Pillow", (1.0, 0.98, 0.94), (0.66, 0.62, 0.64), 0.45, 0.55),
                                            ("Mattress", (1.0, 0.98, 0.94), (0.62, 0.6, 0.64), 0.35, 0.55),
                                            ("Box", (1.0, 0.92, 0.78), (0.6, 0.48, 0.44), 0.3, 0.4)):
        m = part(name)
        if not m.any():
            continue
        k = N[m] @ KEY
        t = np.clip((k - 0.62) / 0.28, -1.0, 1.0)
        col = p.colour[m]
        lo, hi = np.clip(-t, 0, 1)[:, None], np.clip(t, 0, 1)[:, None]
        col = col * (1 - amt * lo) + col * np.array(shade_c)[None] * (amt * lo)
        col = 1.0 - (1.0 - col) * (1.0 - np.array(lit_c)[None] * (gain * amt * hi))
        p.colour[m] = col
    p.occlude(0.15, tint=(0.5, 0.2, 0.24), gamma=1.3, mask=part("Duvet"))
    # the window above the bed throws a little light across the duvet's top
    top = part("Pillow", "Mattress") & (N[..., 2] > 0.6)
    if top.any():
        Q = P[top]
        g = np.exp(-((Q[:, 1] - 13.5) / 3.0) ** 2) * np.exp(-((Q[:, 0] + 11.0) / 2.0) ** 2)
        p.colour[top] = 1.0 - (1.0 - p.colour[top]) * (1.0 - np.array([1.0, 0.86, 0.62])[None] * (0.12 * g)[:, None])
