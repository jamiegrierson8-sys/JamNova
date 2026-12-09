"""Island tier 7 (C77): the baker's table of the artisan kitchen.

A long work table, not a block of cupboards: a thick slab of white marble with a stepped edge on a
forest-green frame with three drawers and brass cup pulls, standing on four turned legs in brass
cups. Low down, a slatted oak shelf between the legs carries the bakery: a big wicker basket of
bread on a linen cloth, a sack of flour, a second basket of apples. A brass rail on each end; a
striped cloth hangs over the right one. On the marble, between the two work places, a stoneware
bowl of dough, a rolling pin and a brass flour shaker.

What matters, in order: the marble on turned green legs with the shelf of baskets seen through
them (what it is, from any side), the two clear work places, the cloth on its rail.

The origin is the middle of its footprint on the floor: 7.9 x 3.5, top at 3.20. Finished all
round; the drawers face -Y.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, FX, UP, Frame, box, chamfer, jp, kit, lathe, prism, rect, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "counters", "island-tier-07-v1", "ISLAND07", 3.75
GREEN, MARBLE, BRASS, DEEP, WICKER, LINEN, STONE, BREAD, APPLE, DOUGH = (H.X[i] for i in range(10))
TOP, UNDER, HX, HY = 3.20, 3.02, 3.95, 1.75                      # the top's height, the frame's top, half the top's size
AX, AY, A0 = 3.55, 1.40, 2.48                                    # the frame: half its length and depth, its underside
LX, LY, LEG = 3.37, 1.22, 0.40                                   # the legs: where they stand, the side of their square blocks
SHELF = 0.90                                                     # the top of the slats
RAIL = (3.80, 2.72)                                              # the end rails: x, z
DRAWERS = [(-2.10, 1.90), (0.0, 1.90), (2.10, 1.90)]
D0, D1 = 2.58, 2.94
BASKET, BASKET2, SACK = (-2.25, 0.0), (2.55, 0.10), (1.25, -0.10)
BOWL, PIN, SHAKER = (0.18, 0.62), (0.0, -0.62), (-0.55, 0.95)
ATTACH = {"Work1": dict(at=(-2.40, 0.0, TOP), yaw=0.0, note="the work place left of the bowl; 3.0 x 3.2 clear"),
          "Work2": dict(at=(2.40, 0.0, TOP), yaw=0.0, note="the work place right of the bowl; 3.0 x 3.2 clear"),
          "Shelf": dict(at=(-0.20, 0.0, SHELF), yaw=0.0, note="on the slatted shelf between the basket and the sack; 1.4 wide, 2.2 deep, 1.5 clear")}
WEIGHTS = {"Top": 1.25, "TopUnder": 0.4, "Apron": 0.9, "Drawer": 1.3, "Leg": 0.8, "Slat": 0.6, "Stretcher": 0.4, "Basket": 0.9, "Basket2": 0.9, "Cloth": 1.1, "Sack": 1.0,
           "Bowl": 1.0}
INFO = dict(tier=7, name="Marble baker's table", category="island", slot="8.0 x 3.6; top at 3.20",
            notes="7.9 x 3.5, finished all round, open under the frame: four turned legs and a slatted shelf at 0.90. The drawers face -Y and do not open. "
                  "A cloth hangs on the brass rail of the +X end.")
VIEWS = [("front left", (-0.7, -1.0, 0.5)), ("front right", (0.8, -1.0, 0.3)), ("above", (-0.15, -0.6, 1.3)), ("back", (0.6, 1.0, 0.25)), ("low", (-0.6, -1.0, 0.08)), ("end", (1.0, -0.2, 0.3))]


def cup(x, z, yb, w=0.46, d=0.12, h=0.15):
    """A brass cup pull: a hood with a flat underside, on a front at depth yb."""
    out = [(yb, z), (yb - d, z)] + [(yb - d * math.cos(math.radians(a)), z + h * math.sin(math.radians(a))) for a in (25, 50, 72, 90)]
    out = H.ccw(out)
    cuts = [(0.35, -w / 2), (0.86, -w / 2 + 0.05), (1.0, -w / 2 + 0.13), (1.0, w / 2 - 0.13), (0.86, w / 2 - 0.05), (0.35, w / 2)]
    return kit.loft(FX, [(kit.scaled(out, s, about=(yb, z + 0.02)), x + dx) for s, dx in cuts])


def tub(cx, cy, w0, d0, w1, d1, z0, z1, r=0.16):
    """A basket's body: a rounded box, wider at the rim."""
    return kit.loft(UP, [(kit.rrect(cx, cy, w0, d0, r, 2), z0), (kit.rrect(cx, cy, (w0 + w1) / 2 + 0.03, (d0 + d1) / 2 + 0.03, r, 3), (z0 + z1) / 2), (kit.rrect(cx, cy, w1, d1, r, 2), z1)])


def loaf(a, b, r, sides=8):
    """A long loaf from a to b."""
    d = [b[i] - a[i] for i in range(3)]
    n = math.sqrt(sum(v * v for v in d))
    return lathe(Frame(a, tuple(v / n for v in d)), 0, 0, [(0.0, 0.0), (r * 0.6, 0.05 * n), (r, 0.22 * n), (r, 0.78 * n), (r * 0.6, 0.95 * n), (0.0, n)], sides=sides)


def make():
    c = H.Asset(MOD)
    add = c.add
    green, deep, brass = c.t(GREEN, 0.40, 0.95), c.t(GREEN, 0.15, 0.55), c.t(BRASS, 0.40, 1.0)
    marble, oak = c.t(MARBLE, 0.55, 0.98), c.t(H.OAK, 0.45, 0.92)
    wicker, linen, stone = c.t(WICKER, 0.45, 0.95), c.t(LINEN, 0.50, 0.98), c.t(STONE, 0.45, 0.95)
    c.fronts = []

    # the top: a thick slab with a stepped edge
    add("Top", marble, chamfer(box(-HX, HX, -HY, HY, 3.07, TOP, e=0.0), width=0.03))
    add("TopUnder", marble, chamfer(box(-HX + 0.07, HX - 0.07, -HY + 0.07, HY - 0.07, UNDER - 0.01, 3.08, e=0.0), width=0.02))
    # the frame: three drawers set into its front
    apron = c.body("Apron", box(-AX, AX, -AY, AY, A0, UNDER + 0.01, e=0.0), green, floor=deep)
    for dx, w in DRAWERS:
        apron.seat("Drawer", FA, AY, rect(dx, (D0 + D1) / 2, w, D1 - D0), green, depth=0.06, proud=-0.012)
        c.fronts.append((dx - w / 2, dx + w / 2, D0, D1))
        add("Pull", brass, cup(dx, (D0 + D1) / 2 - 0.07, -AY + 0.012))
    add("Bead", green, chamfer(box(-AX - 0.02, AX + 0.02, -AY - 0.02, AY + 0.02, A0 - 0.01, A0 + 0.06, e=0.0), width=0.02))

    # four turned legs: a square block at the frame and another at the shelf, a vase between them, a bun in a brass cup below
    h = LEG / 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * LX, sy * LY
            add("Leg", green, chamfer(box(x - h, x + h, y - h, y + h, A0 - 0.20, UNDER + 0.005, e=0.0), width=0.02))
            add("Leg", green, lathe(UP, x, y, [(0.17, 1.02), (0.185, 1.06), (0.185, 1.10), (0.13, 1.15), (0.115, 1.24), (0.15, 1.42), (0.185, 1.72), (0.17, 1.96), (0.125, 2.06),
                                               (0.165, 2.13), (0.165, 2.19), (0.12, 2.23), (0.17, 2.29)], sides=10))
            add("Leg", green, chamfer(box(x - h, x + h, y - h, y + h, 0.52, 1.03, e=0.0), width=0.02))
            add("Leg", green, lathe(UP, x, y, [(0.10, 0.10), (0.15, 0.16), (0.175, 0.28), (0.15, 0.40), (0.11, 0.45), (0.15, 0.53)], sides=10))
            add("Cup", brass, lathe(UP, x, y, [(0.10, 0.0), (0.12, 0.02), (0.125, 0.12), (0.105, 0.14), (0.0, 0.14)], sides=8))
    # the shelf: stretchers between the lower blocks, seven oak slats along the table
    for sy in (-1, 1):
        add("Stretcher", green, box(-LX, LX, sy * LY - 0.06, sy * LY + 0.06, 0.64, 0.84, e=0.0))
    for sx in (-1, 0, 1):
        add("Stretcher", green, box(sx * LX - 0.06, sx * LX + 0.06, -LY, LY, 0.65, 0.83, e=0.0))
    pitch = 2 * (LY - 0.10) / 7
    for i in range(7):
        y = -(LY - 0.10) + (i + 0.5) * pitch
        add("Slat", oak, box(-LX + 0.19, LX - 0.19, y - pitch / 2 + 0.035, y + pitch / 2 - 0.035, 0.825, SHELF, e=0.0))

    # a brass rail on each end; a striped cloth over the right one
    rx, rz = RAIL
    for sx in (-1, 1):
        add("Rail", brass, v1.rod((sx * rx, -1.12, rz), (sx * rx, 1.12, rz), 0.028, sides=8))
        for y in (-1.12, 1.12):
            add("Rail", brass, lathe(Frame((sx * rx, y, rz), (0, 1 if y > 0 else -1, 0)), 0, 0, [(0.028, -0.01), (0.05, 0.02), (0.05, 0.05), (0.0, 0.07)], sides=8))
        for y in (-0.90, 0.90):
            add("Rail", brass, lathe(Frame((sx * (AX - 0.01), y, rz), (sx, 0, 0)), 0, 0, [(0.075, 0.0), (0.075, 0.03), (0.032, 0.06), (0.032, rx - AX + 0.045), (0.0, rx - AX + 0.05)], sides=8))
    cl = [(rx + 0.048, 1.50), (rx + 0.048, rz + 0.005), (rx + 0.032, rz + 0.045), (rx, rz + 0.062), (rx - 0.032, rz + 0.045), (rx - 0.048, rz + 0.005), (rx - 0.048, 1.98),
          (rx - 0.016, 1.98), (rx - 0.016, rz - 0.005), (rx, rz + 0.02), (rx + 0.016, rz - 0.005), (rx + 0.016, 1.50)]
    add("Cloth", linen, prism(FA, H.ccw(cl), -0.42, 0.52))

    # on the shelf: a wicker basket of bread on a linen cloth, a sack of flour, a basket of apples
    z = SHELF - 0.01
    bx, by = BASKET
    add("Basket", wicker, tub(bx, by, 1.50, 1.20, 1.74, 1.40, z, z + 0.74))
    add("BasketRim", wicker, kit.loft(UP, [(kit.rrect(bx, by, 1.74, 1.40, 0.16, 2), z + 0.68), (kit.rrect(bx, by, 1.84, 1.50, 0.18, 2), z + 0.72), (kit.rrect(bx, by, 1.84, 1.50, 0.18, 2), z + 0.79),
                                          (kit.rrect(bx, by, 1.74, 1.40, 0.16, 2), z + 0.82)]))
    add("BasketCloth", linen, kit.loft(UP, [(kit.rrect(bx, by, 1.62, 1.28, 0.14, 2), z + 0.78), (kit.rrect(bx, by, 1.58, 1.24, 0.14, 2), z + 0.87), (kit.rrect(bx, by, 1.20, 0.90, 0.14, 2), z + 0.91)]))
    add("BasketCloth", linen, prism(FA, H.ccw([(bx - 0.30, z + 0.86), (bx + 0.30, z + 0.86), (bx + 0.34, z + 0.50), (bx, z + 0.36), (bx - 0.34, z + 0.50)]), -by + 0.705, -by + 0.775))
    for sx in (-1, 1):
        hx = bx + sx * 0.93
        pts = [(hx, by - 0.24, z + 0.74), (hx + sx * 0.05, by - 0.20, z + 0.92), (hx + sx * 0.05, by + 0.20, z + 0.92), (hx, by + 0.24, z + 0.74)]
        for a, b in zip(pts[:-1], pts[1:]):
            add("BasketRim", wicker, v1.rod(a, b, 0.035, sides=6))
    zb = z + 0.86
    add("Loaf", c.t(BREAD, 0.40, 0.98), loaf((bx - 0.62, by - 0.30, zb + 0.04), (bx + 0.25, by + 0.20, zb + 0.62), 0.13),
        loaf((bx - 0.25, by + 0.35, zb + 0.02), (bx + 0.60, by - 0.05, zb + 0.50), 0.12),
        loaf((bx - 0.55, by + 0.20, zb + 0.02), (bx - 0.10, by - 0.40, zb + 0.42), 0.12))
    add("Boule", c.t(BREAD, 0.40, 0.98), lathe(UP, bx + 0.38, by - 0.30, [(0.0, zb - 0.02), (0.27, zb - 0.02), (0.31, zb + 0.08), (0.26, zb + 0.20), (0.12, zb + 0.27), (0.0, zb + 0.28)], sides=12))
    sx_, sy_ = SACK
    sack = [(kit.rrect(sx_, sy_, 0.70, 0.52, 0.16, 2), z), (kit.rrect(sx_, sy_, 0.86, 0.64, 0.22, 2), z + 0.20), (kit.rrect(sx_, sy_, 0.84, 0.62, 0.22, 2), z + 0.62),
            (kit.rrect(sx_, sy_, 0.56, 0.40, 0.16, 2), z + 0.90), (kit.rrect(sx_, sy_, 0.30, 0.22, 0.09, 2), z + 0.98), (kit.rrect(sx_, sy_, 0.50, 0.34, 0.14, 2), z + 1.12)]
    add("Sack", linen, kit.loft(UP, sack))
    add("SackTie", brass, kit.loft(UP, [(kit.rrect(sx_, sy_, 0.34, 0.26, 0.10, 2), z + 0.955), (kit.rrect(sx_, sy_, 0.34, 0.26, 0.10, 2), z + 1.005)]))
    bx, by = BASKET2
    add("Basket2", wicker, tub(bx, by, 0.96, 0.96, 1.14, 1.14, z, z + 0.50, r=0.40))
    add("Basket2Rim", wicker, kit.loft(UP, [(kit.rrect(bx, by, 1.14, 1.14, 0.44, 2), z + 0.44), (kit.rrect(bx, by, 1.22, 1.22, 0.48, 2), z + 0.48), (kit.rrect(bx, by, 1.22, 1.22, 0.48, 2), z + 0.54),
                                           (kit.rrect(bx, by, 1.14, 1.14, 0.44, 2), z + 0.57), (kit.rrect(bx, by, 0.90, 0.90, 0.36, 2), z + 0.52)]))
    for i, (dx, dy, dz) in enumerate(((-0.22, -0.16, 0.0), (0.20, -0.20, 0.0), (0.24, 0.18, 0.0), (-0.18, 0.24, 0.0), (0.0, 0.0, 0.15), (-0.02, -0.02, -0.02))):
        if i == 5:
            continue
        add("Apple", c.t(APPLE, 0.40, 0.95), lathe(UP, bx + dx, by + dy, [(0.0, z + 0.47 + dz), (0.11, z + 0.45 + dz), (0.17, z + 0.54 + dz), (0.16, z + 0.66 + dz), (0.0, z + 0.72 + dz)], sides=7))

    # on the marble: a stoneware bowl of dough, a rolling pin, a brass flour shaker
    z = TOP - 0.01
    bx, by = BOWL
    add("Bowl", stone, lathe(UP, bx, by, [(0.0, z), (0.26, z), (0.30, z + 0.04), (0.50, z + 0.30), (0.53, z + 0.36), (0.48, z + 0.36), (0.44, z + 0.30), (0.0, z + 0.30)], sides=18))
    add("Dough", c.t(DOUGH, 0.5, 0.98), lathe(UP, bx, by, [(0.445, z + 0.29), (0.40, z + 0.37), (0.22, z + 0.44), (0.0, z + 0.46)], sides=14))
    px, py = PIN
    add("Pin", oak, lathe(Frame((px - 0.78, py, z + 0.105), (1, 0, 0)), 0, 0, [(0.0, 0.0), (0.045, 0.02), (0.05, 0.16), (0.035, 0.22), (0.035, 0.25), (0.105, 0.27), (0.105, 1.29), (0.035, 1.31), (0.035, 1.34),
                                                                             (0.05, 1.40), (0.045, 1.54), (0.0, 1.56)], sides=12))
    sx_, sy_ = SHAKER
    add("Shaker", brass, lathe(UP, sx_, sy_, [(0.0, z), (0.125, z), (0.135, z + 0.03), (0.12, z + 0.30), (0.135, z + 0.32), (0.135, z + 0.35), (0.09, z + 0.42), (0.0, z + 0.44)], sides=12))
    return c.done()


def metal(p, mask, lo, hi):
    """Polished metal, painted by what it mirrors: the sky above, the room below, a dark horizon between."""
    if not mask.any():
        return
    n = p.N[mask]
    t = np.clip(0.50 + 0.55 * n[:, 2] - 0.20 * np.abs(n[:, 0]) + 0.12 * (-n[:, 1]), 0, 1)
    t = np.where(np.abs(n[:, 2] + 0.15) < 0.22, t * 0.60, t)
    lo, hi = np.array(lo), np.array(hi)
    p.colour[mask] = lo[None, :] + (hi - lo)[None, :] * t[:, None]


def brass(p, mask):
    metal(p, mask, (0.40, 0.25, 0.07), (1.0, 0.88, 0.50))


def marble(p, mask, seed=0):
    """White marble: a clouded white with a few broad, soft grey veins and one fine one, drawn across the slab."""
    if not mask.any():
        return
    P = p.P[mask]
    u = P[:, 0] * 0.62 + P[:, 1] * 0.90 + 0.30 * np.sin(P[:, 0] * 1.4 + seed) + 0.5 * (jp.noise(P, 1.3, 5 + seed) - 0.5)
    w = -P[:, 0] * 0.45 + P[:, 1] + 0.20 * np.sin(P[:, 1] * 2.1 + seed) + 0.3 * (jp.noise(P, 0.9, 7 + seed) - 0.5)
    broad = np.exp(-((((u / 2.3) % 1.0) - 0.5) / 0.040) ** 2)
    fine = np.exp(-((((w / 3.1) % 1.0) - 0.5) / 0.010) ** 2)
    a = np.clip(0.46 * broad + 0.32 * fine, 0, 0.55)
    cloud = 0.985 + 0.035 * (jp.noise(P, 1.6, 9) - 0.5)
    base = np.array([0.965, 0.962, 0.955])[None, :] * cloud[:, None]
    p.colour[mask] = np.clip(base * (1 - a[:, None]) + np.array([0.60, 0.63, 0.68])[None, :] * a[:, None], 0, 1)


def panel(p, m, u, v, u0, u1, v0, v1, inset, depth=0.42, light=0.20):
    """A fielded panel painted on a flat front: a groove at `inset` from its edge, a bead inside it, the field a breath lighter."""
    m = m.copy()
    m[m] = (u[m] > u0 - 0.005) & (u[m] < u1 + 0.005) & (v[m] > v0 - 0.005) & (v[m] < v1 + 0.005)
    if not m.any():
        return
    d = np.minimum(np.minimum(u[m] - u0, u1 - u[m]), np.minimum(v[m] - v0, v1 - v[m]))
    groove = np.exp(-((d - inset) / 0.016) ** 2)
    bead = np.exp(-((d - inset - 0.040) / 0.014) ** 2)
    field = np.clip((d - inset - 0.06) / 0.05, 0, 1)
    side = np.where(v1 - v[m] < inset + 0.02, 1.25, 0.75)
    col = p.colour[m] * (1 - depth * groove * side)[:, None] * (1 + 0.08 * field)[:, None]
    p.colour[m] = np.clip(1 - (1 - col) * (1 - light * bead)[:, None], 0, 1)


def weave(p, wk, du=0.11, dv=0.075):
    """Wicker: a weave of flat bands, each passing over and under."""
    if not wk.any():
        return
    P, n = p.P[wk], np.abs(p.N[wk])
    u = np.where(n[:, 1] > n[:, 0], P[:, 0], P[:, 1])
    v = np.where(n[:, 2] > 0.7, P[:, 1], P[:, 2])
    u = np.where(n[:, 2] > 0.7, P[:, 0], u)
    i, j = np.floor(u / du), np.floor(v / dv)
    over = ((i + j) % 2 == 0)
    fu, fv = u / du - i, v / dv - j
    bump = np.where(over, np.sin(fu * np.pi), 0.55 * np.sin(fv * np.pi))
    p.colour[wk] = np.clip(p.colour[wk] * (0.70 + 0.42 * bump)[:, None], 0, 1)


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    up, fwd, back = p.facing((0, 0, 1), 0.7), p.facing((0, -1, 0), 0.7), p.facing((0, 1, 0), 0.7)
    right, left = p.facing((1, 0, 0), 0.7), p.facing((-1, 0, 0), 0.7)

    marble(p, H.part(p, "Top", "TopUnder"), seed=4)
    # green paint: the frame with its drawers, a panel between the legs on the back and on each end
    greens = H.part(p, "Apron", "Drawer", "Bead", "Leg", "Stretcher")
    p.vary(greens, 0.03, 1.1, seed=3)
    for x0, x1, z0, z1 in c.fronts:
        panel(p, H.part(p, "Drawer") & fwd, x, z, x0, x1, z0, z1, 0.09)
    apron = H.part(p, "Apron")
    for dx, w in DRAWERS:
        panel(p, apron & back, x, z, dx - w / 2, dx + w / 2, D0, D1, 0.0, depth=0.5)
    for m in (apron & right, apron & left):
        panel(p, m, y, z, -0.95, 0.95, D0, D1, 0.0, depth=0.5)
    # oak slats along the table; the pin
    H.wood(p, H.part(p, "Slat"), axis=0, seed=4, lines=3.0, strength=0.22)
    slats = H.part(p, "Slat")
    if slats.any():
        k = np.floor((y[slats] + LY) / (2 * (LY - 0.10) / 7))
        p.colour[slats] = np.clip(p.colour[slats] * (0.95 + 0.09 * ((np.sin(k * 12.9898) * 43758.5453) % 1.0))[:, None], 0, 1)
    H.wood(p, H.part(p, "Pin"), axis=0, seed=7, lines=4.0, strength=0.16)
    brass(p, H.part(p, "Pull", "Cup", "Rail", "Shaker"))
    shaker = H.part(p, "Shaker") & (z > TOP + 0.33)                     # the shaker's holes
    if shaker.any():
        dx, dy = x[shaker] - SHAKER[0], y[shaker] - SHAKER[1]
        hole = (np.abs((dx / 0.045) % 1.0 - 0.5) < 0.2) & (np.abs((dy / 0.045) % 1.0 - 0.5) < 0.2) & (np.hypot(dx, dy) < 0.08)
        col = p.colour[shaker]
        col[hole] = np.array([0.16, 0.12, 0.06])
        p.colour[shaker] = col
    # wicker; linen with its stripes; the sack's stamp and its twine
    weave(p, H.part(p, "Basket", "BasketRim", "Basket2", "Basket2Rim"))
    rims = H.part(p, "BasketRim", "Basket2Rim")
    p.colour[rims] = np.clip(p.colour[rims] * 0.88, 0, 1)
    cloth = H.part(p, "Cloth")
    if cloth.any():
        yy, zz = y[cloth], z[cloth]
        col = p.colour[cloth]
        stripe = (np.abs(yy - 0.05 - 0.30) < 0.035) | (np.abs(yy - 0.05 + 0.30) < 0.035) | (np.abs(yy - 0.05 - 0.21) < 0.012) | (np.abs(yy - 0.05 + 0.21) < 0.012)
        band = (np.abs(zz - 1.66) < 0.035) | (np.abs(zz - 1.76) < 0.012)
        col[stripe | band] = col[stripe | band] * 0.2 + np.array([0.16, 0.40, 0.29]) * 0.8
        fold = 0.95 + 0.05 * np.cos((yy - 0.05) / 0.31 * np.pi)
        p.colour[cloth] = np.clip(col * fold[:, None], 0, 1)
    bc = H.part(p, "BasketCloth")
    if bc.any():
        col = p.colour[bc]
        s = (np.abs(((x[bc] + y[bc]) / 0.36) % 1.0 - 0.5) < 0.07)
        col[s] = col[s] * 0.25 + np.array([0.70, 0.16, 0.14]) * 0.75
        p.colour[bc] = col
    sack = H.part(p, "Sack")
    if sack.any():
        P = p.P[sack]
        col = p.colour[sack] * (0.97 + 0.05 * np.cos(P[:, 2] / 0.022 * np.pi) * 0.3)[:, None]
        p.colour[sack] = np.clip(col * np.array([0.98, 0.95, 0.86])[None, :], 0, 1)
    stamp = sack & fwd & (z > SHELF + 0.22) & (z < SHELF + 0.64)
    if stamp.any():                                                      # a sheaf of wheat in a ring, stamped in green
        dx, dz = x[stamp] - SACK[0], z[stamp] - (SHELF + 0.43)
        r = np.hypot(dx, dz)
        ring = np.abs(r - 0.19) < 0.012
        stem = (np.abs(dx) < 0.010) & (np.abs(dz) < 0.14)
        ears = np.zeros(dx.shape, bool)
        for k in range(4):
            zc = -0.02 + 0.04 * k
            ears |= (np.abs(np.abs(dx) - 0.035 - (dz - zc) * 0.6) < 0.012) & (dz > zc) & (dz < zc + 0.05)
        mark = ring | stem | ears
        col = p.colour[stamp]
        col[mark] = col[mark] * 0.3 + np.array([0.16, 0.40, 0.29]) * 0.7
        p.colour[stamp] = col
    p.fill(H.part(p, "SackTie"), (0.62, 0.46, 0.26))
    # bread: a baked crust, paler slashes across each loaf; apples red and green
    bread = H.part(p, "Loaf", "Boule")
    if bread.any():
        P = p.P[bread]
        n = p.N[bread]
        t = np.clip(0.55 + 0.45 * n[:, 2], 0, 1)
        col = np.array([0.56, 0.32, 0.14])[None, :] * (1 - t[:, None]) + np.array([0.86, 0.62, 0.32])[None, :] * t[:, None]
        s = P[:, 0] * 0.8 + P[:, 2] * 0.9 - P[:, 1] * 0.3
        slash = (np.abs((s / 0.19) % 1.0 - 0.5) < 0.10) & (n[:, 2] > 0.25)
        col = np.where(slash[:, None], np.array([0.95, 0.84, 0.60]), col)
        p.colour[bread] = np.clip(col, 0, 1)
    apple = H.part(p, "Apple")
    if apple.any():
        P = p.P[apple]
        g = np.clip(jp.noise(P, 0.30, 5) * 1.6 - 0.45, 0, 1)
        col = np.array([0.74, 0.14, 0.12])[None, :] * (1 - g[:, None]) + np.array([0.66, 0.74, 0.24])[None, :] * g[:, None]
        n = p.N[apple]
        shine = np.clip(1 - np.abs(n[:, 2] * 0.8 - n[:, 1] * 0.5 - 0.92) / 0.10, 0, 1) * 0.5
        p.colour[apple] = np.clip(1 - (1 - col) * (1 - shine[:, None]), 0, 1)
    # stoneware: cream with a green band and a few specks; the dough
    st = H.part(p, "Bowl")
    if st.any():
        P = p.P[st]
        nn = jp.noise(P, 0.045, 12)
        col = p.colour[st] * (0.97 + 0.05 * jp.noise(P, 0.4, 3))[:, None]
        col[nn > 0.84] = col[nn > 0.84] * 0.76
        p.colour[st] = np.clip(col, 0, 1)
    rb = np.hypot(x - BOWL[0], y - BOWL[1])
    p.tint(st & (z > TOP + 0.20) & (z < TOP + 0.27) & (rb > 0.40), (0.16, 0.40, 0.29), 0.85)
    H.jobs(p, c, "colour")

    before = p.colour.copy()
    H.shade(p, occlusion=0.70, light=0.16, edge=0.10)
    neutral(p, H.part(p, "Top", "TopUnder", "Dough", "Cloth", "BasketCloth"), before)
    p.edges(0.02, 0.28, mask=H.part(p, "Pull", "Cup", "Rail", "Shaker"))


def neutral(p, mask, before):
    """Shade a pale surface without tinting it: keep the painted hue, take only how dark the shading made it."""
    if not mask.any():
        return
    b, a = before[mask], p.colour[mask]
    k = a.sum(axis=-1) / np.maximum(b.sum(axis=-1), 1e-4)
    p.colour[mask] = np.clip(b * k[:, None], 0, 1)
