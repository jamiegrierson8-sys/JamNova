"""The converted garage (C83): where the would-be YouTuber SLEEPS. A single mattress on two raw
pallets along the left wall, one pallet's corner block gone and a stack of old books doing its job
(the bottom one is HOW TO GO VIRAL); a crumpled tomato-red duvet in a few big folds, its foot
corner slid off onto the floor; a squashed pillow. At the head an upturned mustard crate for a
nightstand: a cheap clock blinking 12:00, a can of SUBFUEL, a cracked phone on a cable that runs off under the bed. At the
foot a stack of three CRUST FUND pizza boxes, the top one open on one sad slice.

Room coordinates shared by every garage asset (one pivot): origin on the floor's top at the middle
of the front wall's inside face; x right, y back, z up; left wall inside x = -13.
"""
import math
import sys

import bmesh
import numpy as np
from mathutils import Matrix, Vector

import props_v1 as H
from props_v1 import box, chamfer, cut, jp, prism

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "garage-room", "garage-bed-v1", "GARBD", 3.0
TEXTURE = 1024
(PINE, MATT, DUVET, PILLOW, CRATE, BOOK_T, BOOK_O, BOOK_N, CARD, CHEESE, CRUST, PLASTIC, CAN, CABLE) = (H.X[i] for i in range(14))

WITH = [dict(slug="desk-tier-01-v3", at=(8.6, 22.3, 0.0))]
WEIGHTS = {"Duvet": 1.1, "Mattress": 0.9, "Pillow": 1.0, "Pallet*": 0.8, "Book*": 1.6, "Crate": 0.9,
           "Clock": 2.0, "Screen*": 2.5, "Can": 2.5, "Phone*": 2.0, "Cable": 0.8, "Pizza*": 1.2, "Slice*": 2.0}
INFO = dict(name="Garage bed (C83)", category="garage room",
            notes="Pallet bed, duvet, pillow, crate nightstand and pizza boxes, in room coordinates "
                  "(the garage's shared pivot). Bed x -12.8..-8.3, y 9..17.5; crate x -12.6..-10.6, y 18..20; "
                  "pizza boxes x -12.5..-10, y 5.5..8.5.")
CENTRE, RADIUS = (-10.4, 13.0, 1.2), 7.2
VIEWS = [("gameplay camera", (0.20, -0.96, 0.25)), ("overview, front right", (1.0, -0.95, 0.85)),
         ("from the room", (1.0, -0.25, 0.35)), ("from above", (0.25, -0.35, 1.6))]

# ----------------------------------------------------------------------- the plan
BED_X, BED_Y = (-12.8, -8.3), (9.0, 17.5)
PALLETS = ((9.0, 13.2), (13.3, 17.5))
BLOCK_Z, STRINGER_Z, DECK_Z = (0.0, 0.47), (0.45, 0.62), (0.60, 0.76)
MAT_X, MAT_Y, MAT_Z = (-12.65, -8.75), (9.3, 17.3), (0.74, 1.62)
MT = MAT_Z[1]
CRATE_X, CRATE_Y, CRATE_TOP = (-12.6, -10.6), (18.0, 20.0), 1.5
PIZZA_C = (-11.25, 7.0)
BOX_W, BOX_H = 2.3, 0.28
MISSING = (0, 2, 2)          # pallet, row (y), column (x) of the block the books replace
CAN_C = (-10.92, 18.32)      # the can on the crate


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
    books(c)
    mattress(c)
    duvet(c)
    pillow(c)
    crate(c)
    pizza(c)
    return c.done()


# ----------------------------------------------------------------------- pallets and the repair
def pallets(c):
    x0, x1 = BED_X
    wood = c.t(PINE, 0.45, 0.8)
    under = c.t(PINE, 0.25, 0.45)
    bw = 0.64
    gap = (x1 - x0 - 5 * bw) / 4
    bxs = [(x0 + 0.3, 0.6), ((x0 + x1) / 2, 0.6), (x1 - 0.3, 0.6)]
    for k, (y0, y1) in enumerate(PALLETS):
        # the deck: five boards along the bed, one of them a little proud (a warped board)
        for b in range(5):
            bx0 = x0 + b * (bw + gap)
            lift = 0.03 if (k, b) == (1, 3) else 0.0
            c.add(f"Pallet_Deck", wood, bx(bx0, bx0 + bw, y0, y1, DECK_Z[0], DECK_Z[1] + lift))
        rows = [(y0, y0 + 0.5), ((y0 + y1) / 2 - 0.25, (y0 + y1) / 2 + 0.25), (y1 - 0.5, y1)]
        for r, (ya, yb) in enumerate(rows):
            ya_, yb_ = (ya + 0.04 if r == 0 else ya), (yb - 0.04 if r == 2 else yb)
            c.add("Pallet_Stringer", wood, bx(x0 + 0.05, x1 - 0.05, ya_, yb_, STRINGER_Z[0], STRINGER_Z[1]))
            for col, (xc, w) in enumerate(bxs):
                if (k, r, col) == MISSING:
                    continue
                c.add("Pallet_Block", under, bx(xc - w / 2, xc + w / 2, ya + 0.02, yb - 0.02, BLOCK_Z[0], BLOCK_Z[1]))


def books(c):
    """Three old books stacked under the corner whose block is missing, sticking out into the room."""
    k, r, col = MISSING
    y0, y1 = PALLETS[k]
    yc = y1 - 0.38
    xc = BED_X[1] + 0.05
    stack = [(BOOK_O, 0.18, 1.3, 0.78, -7.0, 0.08), (BOOK_N, 0.13, 1.1, 0.7, 9.0, -0.04), (BOOK_T, 0.18, 1.2, 0.74, -2.0, 0.04)]
    z = 0.0
    for i, (cell, h, w, d, deg, dx) in enumerate(stack):
        top = z + h + (0.02 if i == len(stack) - 1 else 0.0)
        c.add(f"Book_{i}", c.t(cell, 0.35, 0.8), prism(H.UP, turned_rect(xc + dx, yc, w, d, deg), z, top))
        z += h - 0.005


# ----------------------------------------------------------------------- mattress, duvet, pillow
def mattress(c):
    m = bx(MAT_X[0], MAT_X[1], MAT_Y[0], MAT_Y[1], MAT_Z[0], MAT_Z[1])
    c.add("Mattress", c.t(MATT, 0.55, 0.95), chamfer(m, width=0.16))


DUVET_ROWS = [  # y, the fold through that row at the wall side and at the room side (+ ridge, - hollow), and its skew
    (9.0, 0, 0, 0), (9.32, 0, 0, 0), (10.25, 0.0, 0.05, 0.1), (11.25, 0.02, 0.36, 0.3), (12.15, -0.04, 0.0, 0.2),
    (13.1, 0.3, 0.06, -0.15), (14.05, 0.06, 0.12, 0.15), (14.8, 0.5, 0.62, -0.1), (15.3, 0.3, 0.4, 0.0), (15.6, 0, 0, 0)]
DUVET_COLS = [-12.75, -11.8, -10.75, -9.75, -8.9, -8.5, -8.2]


def duvet(c):
    """The duvet kicked down the bed: one big fold on the room side, one on the wall side, a thick
    roll at the head, the hem hanging over the room-side edge and its foot corner slid off."""
    top = []
    nrow = len(DUVET_ROWS)
    for i, (y, aw, ar, skew) in enumerate(DUVET_ROWS):
        row = []
        for j, x in enumerate(DUVET_COLS):
            t = (x + 12.75) / 3.85
            a = aw + (ar - aw) * min(1.0, t)
            yy = y + skew * (min(x, -8.9) + 10.75)          # (the hanging side keeps the edge's skew)
            if j <= 4:
                z = MT + 0.14 + a
            elif j == 5:
                z = MT - 0.12 + 0.5 * a
            else:                                   # the hanging side, in folds of its own
                z = 0.98 + 0.4 * a - 0.12 * (i % 2)
                x = x + 0.15 * a + 0.1 * math.sin(i * 2.2)
            if i == nrow - 1:
                z = MT + 0.05 if j <= 5 else 1.2
            if i == 0:
                z = 1.18 if j <= 5 else 0.95
            elif i == 1 and j <= 4:
                z = MT + 0.08
            row.append([x, yy, z])
        top.append(row)
    # the foot corner on the room side has slid off the bed onto the floor
    top[0][5] = [-8.3, 8.9, 0.8]
    top[0][6] = [-7.6, 8.75, 0.14]
    top[1][5] = [-8.35, 9.4, 1.15]
    top[1][6] = [-7.6, 9.7, 0.14]
    top[2][6] = [-7.95, 10.5, 0.55]
    top = [[tuple(p) for p in row] for row in top]
    c.add("Duvet", c.t(DUVET, 0.36, 0.56, top=0.0), quilt(top, offset_down(top, 0.15, away=(-10.7, 13.3, 0.3)), alternate=False))


def pillow(c):
    """Squashed: a flat lumpy pillow, dented where a head has been, rammed against the wall."""
    cx, cy, w, d, deg = -11.3, 16.45, 2.3, 1.4, -7.0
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
            dent = 0.1 * math.exp(-(((u - 0.58) / 0.22) ** 2 + ((v - 0.5) / 0.3) ** 2))
            zt = MT + 0.06 + (0.0 if edge else 0.52 * dome - dent)
            zb = MT + (0.0 if edge else -0.03)
            rt.append((x, y, zt + (0.02 if edge else 0.0)))
            rb.append((x, y, zb))
        top.append(rt)
        bot.append(rb)
    c.add("Pillow", c.t(PILLOW, 0.5, 0.95), quilt(top, bot, alternate=False))


# ----------------------------------------------------------------------- the crate and what is on it
def crate(c):
    x0, x1 = CRATE_X
    y0, y1 = CRATE_Y
    t = 0.12
    b = chamfer(bx(x0, x1, y0, y1, 0.0, CRATE_TOP), width=0.06)
    b = cut(b, bx(x0 + t, x1 - t, y0 + t, y1 - t, -0.2, CRATE_TOP - 0.14))
    # the open sides of a bottle crate: two rows of three windows each way, and a hand hole
    holes = []
    for zc, h in ((0.45, 0.42), (0.98, 0.42)):
        for k in range(3):
            xa = x0 + 0.24 + k * 0.54
            holes.append(bx(xa, xa + 0.42, y0 - 0.3, y1 + 0.3, zc - h / 2, zc + h / 2))
    b = cut(b, H.bench.pieces(*holes))
    holes = []
    for zc, h in ((0.45, 0.42), (0.98, 0.42)):
        for k in range(3):
            ya = y0 + 0.24 + k * 0.54
            holes.append(bx(x0 - 0.3, x1 + 0.3, ya, ya + 0.42, zc - h / 2, zc + h / 2))
    b = cut(b, H.bench.pieces(*holes))
    c.add("Crate", c.t(CRATE, 0.4, 0.85), b)
    T = CRATE_TOP
    # the clock: a cheap black wedge, its face to the room
    clock = prism(H.UP, turned_rect(-12.0, 19.35, 0.85, 0.5, 24.0), T - 0.02, T + 0.48)
    c.add("Clock", c.t(PLASTIC, 0.4, 0.8), chamfer(clock, width=0.05))
    # the display, a plate standing a little out of the clock's front (which faces -y, turned 24 degrees)
    cs, cc = math.sin(math.radians(24.0)), math.cos(math.radians(24.0))
    fx, fy = -12.0 + 0.25 * cs, 19.35 - 0.25 * cc
    disp = prism(H.UP, turned_rect(fx, fy, 0.66, 0.06, 24.0), T + 0.1, T + 0.4)
    c.add("Screen_Clock", c.t(PLASTIC, 0.3, 0.4), disp)
    # the can: an 8-sided SUBFUEL
    can = H.lathe(H.UP, CAN_C[0], CAN_C[1], [(0.13, T - 0.01), (0.18, T + 0.05), (0.18, T + 0.52), (0.13, T + 0.6)], sides=8)
    c.add("Can", c.t(CAN, 0.4, 0.85), can)
    # the phone, face up, cracked, and its cable over the crate's room-side edge to the floor
    ph = prism(H.UP, turned_rect(-11.25, 19.45, 0.48, 0.86, -18.0), T - 0.01, T + 0.08)
    c.add("Phone", c.t(PLASTIC, 0.35, 0.6), chamfer(ph, width=0.03))
    pts = [(-11.12, 19.86, T + 0.04), (-10.8, 19.92, T + 0.05), (-10.6, 19.82, T + 0.04), (-10.5, 19.78, T - 0.15),
           (-10.48, 19.74, 0.05), (-10.15, 19.3, 0.05), (-9.95, 18.5, 0.05), (-10.25, 17.75, 0.05), (-10.45, 17.25, 0.05)]
    c.add("Cable", c.t(CABLE, 0.6, 0.9), H.kit.pipe(H.kit.fillet(pts, 0.18, steps=2), 0.045, sides=6))


# ----------------------------------------------------------------------- the pizza boxes
TURNS = (4.0, -8.0, 13.0)
LID_OPEN = 127.0             # past upright: the lid leans back on the foot of the bed
PEPPERONI = ((0.0, -0.05), (0.2, -0.38), (-0.18, -0.4))


def box_centre(i):
    return (PIZZA_C[0] + (0.06 if i == 1 else -0.05 * i), PIZZA_C[1] + 0.05 * i, i * (BOX_H - 0.005))


def box_matrix(i):
    return Matrix.Translation(box_centre(i)) @ Matrix.Rotation(math.radians(TURNS[i]), 4, "Z")


def slice_matrix():
    return box_matrix(2) @ Matrix.Translation((-0.2, -0.05, 0.0)) @ Matrix.Rotation(math.radians(-25.0), 4, "Z")


def pizza(c):
    card = c.t(CARD, 0.4, 0.85)
    for i in range(3):
        m = box_matrix(i)
        if i < 2:
            c.add("Pizza_Box", card, moved(chamfer(bx(-BOX_W / 2, BOX_W / 2, -BOX_W / 2, BOX_W / 2, 0.0, BOX_H), width=0.03), m))
            continue
        # the top box is open: a tray, its lid standing up behind it
        tray = chamfer(bx(-BOX_W / 2, BOX_W / 2, -BOX_W / 2, BOX_W / 2, 0.0, BOX_H - 0.04), width=0.03)
        tray = cut(tray, bx(-BOX_W / 2 + 0.07, BOX_W / 2 - 0.07, -BOX_W / 2 + 0.07, BOX_W / 2 - 0.07, 0.05, 1.0))
        c.add("Pizza_Tray", card, moved(tray, m))
        hinge = Matrix.Translation((0, BOX_W / 2 - 0.02, BOX_H - 0.04)) @ Matrix.Rotation(math.radians(-LID_OPEN), 4, "X")
        lid = chamfer(bx(-BOX_W / 2, BOX_W / 2, -BOX_W, 0.0, 0.0, 0.05), width=0.02)
        c.add("Pizza_Lid", card, moved(lid, m @ hinge))
        # one sad slice, its point to the middle, its crust to the front
        arc = [(0.75 * math.sin(math.radians(a)), 0.15 - 0.75 * math.cos(math.radians(a))) for a in (-28, -14, 0, 14, 28)]
        tri = H.ccw([(0.0, 0.15)] + arc)
        slice_ = prism(H.UP, tri, 0.04, 0.12)
        sm = slice_matrix()
        c.add("Slice", c.t(CHEESE, 0.5, 0.9), moved(slice_, sm))
        crust = [Vector((x * 1.0, y, 0.11)) for x, y in arc]
        crust_bm = H.kit.pipe([(p.x, p.y, p.z) for p in crust], 0.075, sides=6)
        c.add("Slice_Crust", c.t(CRUST, 0.4, 0.85), moved(crust_bm, sm))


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

    # pallets: each board its own value of pine, a few old stains
    wood = part("Pallet_*")
    if wood.any():
        Q = P[wood]
        key = np.floor((Q[:, 0] + 13) / 0.98) * 7.1 + np.floor(Q[:, 1] / 0.5) * 0.3
        h = np.sin(key * 12.9898) * 43758.5453
        h = h - np.floor(h)
        p.colour[wood] = p.colour[wood] * (0.86 + 0.24 * h)[:, None]
        H.wood(p, wood, axis=1, seed=3, lines=1.4, strength=0.45)
    p.vary(part("Pallet_*"), 0.05, 0.9, seed=3, warm=0.02)
    # the mattress: wide, faint ticking stripes and one old stain
    mt = part("Mattress")
    if mt.any():
        Q = P[mt]
        stripe = (np.floor((Q[:, 0] + 13) / 0.42) % 2 == 0)
        p.colour[mt] = p.colour[mt] * np.where(stripe, 1.0, 0.94)[:, None] * np.where(stripe[:, None], 1.0, np.array([0.97, 0.99, 1.04])[None])
        blot = np.hypot(P[..., 0] + 9.55, (P[..., 1] - 16.7) * 1.3) + 0.35 * (jp.noise(P, 0.35, 4) - 0.5)
        st = mt & (blot < 0.42) & (N[..., 2] > 0.5)
        p.tint(st, np.array([0.88, 0.78, 0.56]), 0.35)
    # the duvet: soft value changes across the folds; a lighter hem
    dv = part("Duvet")
    p.vary(dv, 0.05, 1.2, seed=12, warm=0.02)
    p.vary(part("Pillow"), 0.04, 0.6, seed=5)
    # books: their spines
    for i in range(3):
        bk = part(f"Book_{i}")
        p.gradient(bk, 2, 0.0, 0.5, dark=0.92, bright=1.05)
    sp = part("Book_*") & (N[..., 0] > 0.6)
    if sp.any():
        p.decal(sp, H.Frame((0, 0, 0), (1, 0, 0)), PALLETS[MISSING[0]][1] - 0.38, 0.25, 1.1, 0.48, c.art("spines"), amount=1.0)
    # pages: the books' long sides facing -y and +y are paper-coloured
    pages = part("Book_*") & (N[..., 0] < 0.6) & (np.abs(N[..., 2]) < 0.5)
    if pages.any():
        p.colour[pages] = p.colour[pages] * 0.25 + np.array([0.93, 0.89, 0.78])[None] * 0.75
    # the crate: mustard plastic, darker inside
    cr = part("Crate")
    inside = cr & (P[..., 0] > CRATE_X[0] + 0.1) & (P[..., 0] < CRATE_X[1] - 0.1) & (P[..., 1] > CRATE_Y[0] + 0.1) & (P[..., 1] < CRATE_Y[1] - 0.1) & (P[..., 2] < CRATE_TOP - 0.1)
    p.tint(inside, np.array([0.6, 0.45, 0.3]), 0.6)
    # the clock's display, the phone's cracked screen
    sc = part("Screen_Clock")
    face = sc & (N[..., 1] < -0.6)
    if face.any():
        fr = H.Frame((0, 0, 0), (math.sin(math.radians(24.0)), -math.cos(math.radians(24.0)), 0))
        x, y, _ = p.plane(fr)
        p.fill(sc, np.array([0.1, 0.07, 0.08]))
        cxp = float(np.mean(x[face]))
        p.decal(face, fr, cxp, CRATE_TOP + 0.25, 0.64, 0.30, c.art("clock-face"))
    ph = part("Phone") & (N[..., 2] > 0.9) & (P[..., 2] > CRATE_TOP + 0.075)
    if ph.any():
        Q = local(P[ph], (-11.25, 19.45), -18.0)
        img = jp.picture(c.art("phone-screen"))
        u, v = (Q[:, 0] + 0.2) / 0.4, (Q[:, 1] + 0.38) / 0.76
        px = jp.sample(img, u, v)
        inside_ = ((u > 0) & (u < 1) & (v > 0) & (v < 1)).astype(float)[:, None]
        p.colour[ph] = p.colour[ph] * (1 - inside_) + px[:, :3] * inside_
    # the can's label, wrapped round it
    cn = part("Can")
    if cn.any():
        Q = P[cn]
        ang = 1.0 - (np.arctan2(Q[:, 1] - CAN_C[1], Q[:, 0] - CAN_C[0]) / (2 * np.pi)) % 1.0     # round the can the way it reads
        v = (Q[:, 2] - (CRATE_TOP + 0.05)) / 0.47
        img = jp.picture(c.art("can-label"))
        px = jp.sample(img, ang, np.clip(v, 0, 1))
        a = (px[:, 3] * ((v > 0) & (v < 1)))[:, None]
        p.colour[cn] = p.colour[cn] * (1 - a) + px[:, :3] * a
        rim = (v < 0) | (v > 1)
        p.colour[cn] = np.where(rim[:, None], np.array([0.72, 0.74, 0.78])[None] * (0.8 + 0.3 * (Q[:, 2:3] > CRATE_TOP + 0.3)), p.colour[cn])
    # pizza boxes: the brand band round the sides, the logo on the lid, grease inside
    for i, deg in enumerate(TURNS):
        cen = box_centre(i)
        name = "Pizza_Box" if i < 2 else "Pizza_Tray"
        m = part(name) & (P[..., 2] > i * (BOX_H - 0.005) - 0.01) & (P[..., 2] < (i + 1) * (BOX_H - 0.005) + 0.02)
        if not m.any():
            continue
        Q = local(P[m], cen, deg)
        M = local(N[m] + np.array([cen[0], cen[1], 0])[None], cen, deg)
        outer = (np.abs(Q[:, 0]) > BOX_W / 2 - 0.04) | (np.abs(Q[:, 1]) > BOX_W / 2 - 0.04)
        face = ((-M[:, 1] > 0.7), (M[:, 0] > 0.7), (-M[:, 1] > 0.7))[i]       # one printed side each, towards the room
        side = (np.abs(M[:, 2]) < 0.5) & outer & face
        across = np.where(np.abs(M[:, 1]) > np.abs(M[:, 0]), Q[:, 0] * np.sign(-M[:, 1]), Q[:, 1] * np.sign(M[:, 0]))
        u = (across + BOX_W / 2) / BOX_W
        v = (Q[:, 2] - i * (BOX_H - 0.005)) / BOX_H
        img = jp.picture(c.art("box-band"))
        px = jp.sample(img, np.clip((u - 0.08) / 0.84, 0, 1), np.clip((v - 0.2) / 0.6, 0, 1))
        band = (side & (v > 0.2) & (v < 0.8) & (u > 0.08) & (u < 0.92))[:, None].astype(float)
        p.colour[m] = p.colour[m] * (1 - band) + px[:, :3] * band
    lid = part("Pizza_Lid")
    if lid.any():
        deg = TURNS[2]
        cen = box_centre(2)
        Q = local(P[lid], cen, deg)
        M = local(N[lid] + np.array([cen[0], cen[1], 0])[None], cen, deg)
        out = M[:, 1] > 0.5           # the printed outside faces the bed
        img = jp.picture(c.art("lid-logo"))
        px = jp.sample(img, 1 - (Q[:, 0] + BOX_W / 2) / BOX_W, (Q[:, 2] - cen[2] - BOX_H) / BOX_W)
        a = (px[:, 3] * out)[:, None]
        p.colour[lid] = p.colour[lid] * (1 - a) + px[:, :3] * a
        inner = M[:, 1] < -0.5        # grease spots inside
        rz = Q[:, 2] - cen[2]
        wob = 0.25 * (jp.noise(Q, 0.18, 9) - 0.5)
        g = inner & ((np.hypot(Q[:, 0] - 0.35, rz - 1.45) + wob < 0.2) | (np.hypot((Q[:, 0] + 0.45) * 0.8, rz - 0.75) + wob < 0.13))
        lm = np.zeros(lid.sum(), bool) | g
        sub = p.colour[lid]
        sub[lm] = sub[lm] * np.array([0.84, 0.74, 0.58])[None]
        p.colour[lid] = sub
    tray_in = part("Pizza_Tray") & (N[..., 2] > 0.9) & (P[..., 2] < 2 * BOX_H + 0.08)
    p.tint(tray_in, np.array([1.0, 0.92, 0.78]), 0.25)
    # the slice: three fat pepperoni
    sl = part("Slice") & (N[..., 2] > 0.9)
    if sl.any():
        Q = P[sl]
        sm = slice_matrix()
        hit = np.zeros(len(Q), bool)
        for dx, dy in PEPPERONI:
            w = sm @ Vector((dx, dy, 0.0))
            hit |= np.hypot(Q[:, 0] - w.x, Q[:, 1] - w.y) < 0.11
        sub = p.colour[sl]
        sub[hit] = np.array([0.72, 0.18, 0.12])
        p.colour[sl] = sub
    H.jobs(p, c, "colour")

    # ---- light and shadow: soft, warm-neutral, no outlines
    p.occlude(0.45, tint=(0.42, 0.34, 0.36), gamma=1.0)
    p.light(direction=(0.45, -0.4, 0.8), amount=0.16, sky=0.1)
    # cloth and the white things carry their form in paint: each facet its own value, a deeper
    # crimson in the duvet's hollows, a warm-grey shadow on the mattress and pillow
    KEY = np.array([0.42, -0.5, 0.76])
    KEY = KEY / np.linalg.norm(KEY)
    for name, lit_c, shade_c, amt in (("Duvet", (1.0, 0.5, 0.42), (0.42, 0.08, 0.16), 1.0),
                                      ("Pillow", (1.0, 0.97, 0.9), (0.62, 0.56, 0.54), 0.5),
                                      ("Mattress", (1.0, 0.98, 0.94), (0.6, 0.6, 0.66), 0.35)):
        m = part(name)
        if not m.any():
            continue
        k = N[m] @ KEY
        t = np.clip((k - 0.62) / 0.28, -1.0, 1.0)
        col = p.colour[m]
        lo, hi = np.clip(-t, 0, 1)[:, None], np.clip(t, 0, 1)[:, None]
        col = col * (1 - amt * lo) + col * np.array(shade_c)[None] * (amt * lo)
        col = 1.0 - (1.0 - col) * (1.0 - np.array(lit_c)[None] * (0.55 * amt * hi))
        p.colour[m] = col
    p.occlude(0.2, tint=(0.5, 0.2, 0.24), gamma=1.3, mask=part("Duvet"))
    # the window above the bed throws a little light across the duvet's top
    top = part("Duvet", "Pillow", "Mattress") & (N[..., 2] > 0.6)
    if top.any():
        Q = P[top]
        g = np.exp(-((Q[:, 1] - 13.5) / 3.0) ** 2) * np.exp(-((Q[:, 0] + 11.0) / 2.0) ** 2)
        p.colour[top] = 1.0 - (1.0 - p.colour[top]) * (1.0 - np.array([1.0, 0.86, 0.62])[None] * (0.14 * g)[:, None])
    p.edges(0.03, 0.10, mask=part("Pallet_Deck"), colour=(1.0, 0.9, 0.7))
    # the clock lit
    face = part("Screen_Clock") & (N[..., 1] < -0.6)
    p.add(face, np.array([1.0, 0.3, 0.2]), 0.12)
