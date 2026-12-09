"""Island tier 2 (C77): the rented flat's island, a flat-pack breakfast bar.

A white cabinet under one long grey laminate top: two slab doors with steel bar handles and an
open niche with a shelf (a steel stockpot below, a stack of plates above) on the kitchen side;
past the cabinet the top runs on as a breakfast bar, carried by a brushed steel leg frame with a
foot rail. A rail on the cabinet's end holds a teal hand towel. The tenant's touch: a pot of
supermarket basil on one corner of the top.

What matters, in order: the long grey top on a white block and two steel legs (what it is, and
that it belongs with the counters), the niche and the towel (it is used), the basil.

The origin is the middle of its footprint on the floor: 7.8 x 3.4, top at 3.20. Finished all
round; the doors and the niche face -Y, the bar end is at +X.
"""
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, UP, box, chamfer, jp, kit, lathe, prism, rect, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "counters", "island-tier-02-v1", "ISLAND02", 4.1
CARCASS, DOOR, LAM, TEAL, PLINTH, GREEN = (H.X[i] for i in range(6))
TOP, HX, HY = 3.20, 3.90, 1.70                                   # the top's height and half its size
CX0, CX1, CY0, CY1 = -3.70, 1.10, -1.50, 0.90                    # the cabinet's box
FRONT = CY0 - 0.07                                               # the doors' front
F0, F1 = 0.44, 2.94                                              # the fronts, bottom to top
NICHE = (-0.07, 1.66, 2.10, 2.40)                                # the open niche: middle x, middle z, width, height
SHELF = 1.66                                                     # the top of the shelf in it
LEG = 3.55                                                       # the bar's leg frame
RAILX, RAILZ = CX1 + 0.16, 2.50                                  # the towel rail on the cabinet's end
POT, PLATES, BASIL = (-0.55, -0.72), (-0.52, -0.80), (-3.25, 1.15)
ATTACH = {"Work1": dict(at=(-2.00, -0.20, TOP), yaw=0.0, note="the work place over the cabinet; 3.0 x 2.6 clear in front of the basil"),
          "Work2": dict(at=(2.40, 0.0, TOP), yaw=0.0, note="the breakfast bar; 3.0 x 3.4 clear"),
          "Shelf": dict(at=(0.38, -0.55, SHELF), yaw=0.0, note="the free right half of the niche's shelf; 1.0 wide, 1.9 deep, 1.2 clear")}
WEIGHTS = {"Top": 1.2, "TopUnder": 0.7, "Door": 1.2, "Carcass": 0.8, "Plinth": 0.6, "Towel": 1.3, "Leaf": 1.2, "Pot": 0.9}
INFO = dict(tier=2, name="Flat-pack breakfast bar", category="island", slot="8.0 x 3.6; top at 3.20",
            notes="7.8 x 3.4, finished all round; doors and niche to -Y (the doors do not open), the bar with knee room at +X.")
VIEWS = [("front left", (-0.7, -1.0, 0.5)), ("front right", (0.8, -1.0, 0.3)), ("above", (-0.15, -0.6, 1.3)), ("back low", (0.5, 1.0, 0.12)), ("end", (1.0, -0.12, 0.3))]


def mirror(p, mask):
    """Polished steel, painted by what it mirrors: the sky above, the room below, a dark horizon between."""
    if not mask.any():
        return
    n = p.N[mask]
    t = np.clip(0.50 + 0.55 * n[:, 2] - 0.20 * np.abs(n[:, 0]) + 0.12 * (-n[:, 1]), 0, 1)
    t = np.where(np.abs(n[:, 2] + 0.15) < 0.22, t * 0.55, t)
    lo, hi = np.array([0.30, 0.33, 0.38]), np.array([0.97, 0.98, 1.0])
    p.colour[mask] = lo[None, :] + (hi - lo)[None, :] * t[:, None]


def make():
    c = H.Asset(MOD)
    add = c.add
    white, white_in, door = c.t(CARCASS, 0.45, 0.95), c.t(CARCASS, 0.42, 0.90), c.t(DOOR, 0.50, 0.98)
    lam, lam_d, plinth = c.t(LAM, 0.30, 0.72), c.t(LAM, 0.18, 0.55), c.t(PLINTH, 0.30, 0.75)
    steel, chrome, teal = c.t(H.ALU, 0.45, 0.95), c.t(H.STEEL, 0.45, 1.0), c.t(TEAL, 0.40, 0.95)
    plate = c.t(H.WHITE, 0.6, 1.0)

    # the top: one sheet of grey laminate; its underside is a part of its own, with little texture
    add("Top", lam, chamfer(box(-HX, HX, -HY, HY, 3.06, TOP, e=0.0), width=0.03))
    add("TopUnder", lam_d, box(-HX, HX, -HY, HY, 2.98, 3.06, e=0.0))

    # the cabinet: a white block on a recessed kickboard, a niche cut into its front
    nx, nz, nw, nh = NICHE
    body = c.body("Carcass", box(CX0, CX1, CY0, CY1, 0.34, 2.98, e=0.0), white, floor=white_in)
    body.pocket(FA, -CY0, rect(nx, nz, nw, nh), depth=2.0)
    add("Plinth", plinth, box(CX0 + 0.10, CX1 - 0.10, CY0 + 0.14, CY1 - 0.14, 0.0, 0.37, e=0.0))
    add("Shelf", white, box(nx - nw / 2 - 0.03, nx + nw / 2 + 0.03, CY0 + 0.03, CY0 + 1.97, SHELF - 0.06, SHELF, e=0.0))
    for x0, x1, hx in ((CX0 + 0.03, -2.44, -2.64), (-2.38, nx - nw / 2 - 0.08, -2.18)):
        add("Door", door, chamfer(box(x0, x1, FRONT, CY0 + 0.03, F0, F1, e=0.0), width=0.02))
        add("Handle", steel, chamfer(box(hx - 0.04, hx + 0.04, FRONT - 0.135, FRONT - 0.08, F1 - 1.12, F1 - 0.20, e=0.0), width=0.015))
        for z in (F1 - 1.00, F1 - 0.32):
            add("Handle", steel, box(hx - 0.03, hx + 0.03, FRONT - 0.09, FRONT + 0.01, z - 0.03, z + 0.03, e=0.0))

    # in the niche: a steel stockpot on the floor, a stack of plates on the shelf
    px, py = POT
    z = nz - nh / 2
    add("Pot", steel, lathe(UP, px, py, [(0.0, z), (0.40, z), (0.42, z + 0.04), (0.42, z + 0.60), (0.455, z + 0.63), (0.455, z + 0.66), (0.0, z + 0.66)], sides=16))
    add("PotLid", steel, lathe(UP, px, py, [(0.43, z + 0.655), (0.43, z + 0.68), (0.36, z + 0.73), (0.12, z + 0.77), (0.0, z + 0.775)], sides=16))
    add("PotKnob", c.t(H.BLACK, 0.3, 0.7), lathe(UP, px, py, [(0.05, z + 0.76), (0.05, z + 0.81), (0.09, z + 0.84), (0.09, z + 0.87), (0.0, z + 0.88)], sides=10))
    for sx in (-1, 1):
        add("PotHandle", c.t(H.BLACK, 0.3, 0.7), chamfer(box(px + sx * 0.50 - 0.09, px + sx * 0.50 + 0.09, py - 0.12, py + 0.12, z + 0.46, z + 0.52, e=0.0), width=0.02))
    qx, qy = PLATES
    for i in range(6):
        zz = SHELF + i * 0.062
        add("Plates", plate, lathe(UP, qx, qy, [(0.0, zz), (0.28, zz), (0.45, zz + 0.042), (0.45, zz + 0.062), (0.0, zz + 0.062)], sides=14))

    # the breakfast bar's leg frame: two square steel legs, a foot rail and a top rail between them
    for sy in (-1, 1):
        add("Leg", steel, chamfer(box(LEG - 0.07, LEG + 0.07, sy * 1.25 - 0.07, sy * 1.25 + 0.07, 0.0, 2.98, e=0.0), width=0.015))
    add("LegRail", steel, box(LEG - 0.045, LEG + 0.045, -1.18, 1.18, 0.50, 0.60, e=0.0))
    add("LegRail", steel, box(LEG - 0.05, LEG + 0.05, -1.18, 1.18, 2.88, 2.98, e=0.0))

    # a rail on the cabinet's end, and a teal hand towel over it
    for y in (-0.86, 0.26):
        add("TowelRail", chrome, box(CX1 - 0.01, RAILX + 0.02, y - 0.03, y + 0.03, RAILZ - 0.03, RAILZ + 0.03, e=0.0))
    add("TowelRail", chrome, v1.rod((RAILX, -0.95, RAILZ), (RAILX, 0.35, RAILZ), 0.035, sides=8))
    orig = [(-0.098, 1.45), (-0.066, 1.45), (-0.066, RAILZ), (-0.03, RAILZ + 0.062), (0.03, RAILZ + 0.062), (0.066, RAILZ),
            (0.066, 1.85), (0.098, 1.85), (0.098, RAILZ + 0.03), (0.06, RAILZ + 0.094), (-0.06, RAILZ + 0.094), (-0.098, RAILZ + 0.03)]
    add("Towel", teal, prism(FA, [(RAILX - u, zz) for u, zz in orig][::-1], 0.05, 0.75))

    # on the top: a pot of basil
    bx, by = BASIL
    add("BasilPot", plate, lathe(UP, bx, by, [(0.0, TOP), (0.20, TOP), (0.26, TOP + 0.36), (0.285, TOP + 0.40), (0.24, TOP + 0.40), (0.22, TOP + 0.33), (0.0, TOP + 0.33)], sides=12))
    for dx, dy, dz, r in ((0.0, 0.0, 0.30, 0.20), (0.16, 0.05, 0.40, 0.15), (-0.15, 0.08, 0.42, 0.15), (0.03, -0.17, 0.44, 0.14), (-0.05, 0.16, 0.50, 0.14),
                          (0.10, -0.06, 0.58, 0.15), (-0.10, -0.05, 0.62, 0.14), (0.02, 0.06, 0.72, 0.13)):
        z0, k = TOP + dz, r / 0.14
        add("Leaf", c.t(GREEN, 0.40, 0.95), lathe(UP, bx + dx, by + dy, [(0.0, z0), (0.10 * k, z0 + 0.03 * k), (0.14 * k, z0 + 0.10 * k), (0.09 * k, z0 + 0.17 * k), (0.0, z0 + 0.19 * k)], sides=7))
    return c.done()


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    up, fwd = p.facing((0, 0, 1), 0.7), p.facing((0, -1, 0), 0.7)

    # laminate: the counters' calm mid grey with a soft cloud and a few pale flecks
    tops = H.part(p, "Top", "TopUnder")
    if tops.any():
        P = p.P[tops]
        col = p.colour[tops] * (0.975 + 0.04 * jp.noise(P, 0.45, 3))[:, None]
        col = np.where((jp.noise(P, 0.045, 12) > 0.90)[:, None], 1 - (1 - col) * 0.80, col)
        p.colour[tops] = np.clip(col, 0, 1)
    # white: clean slab doors and block; the niche a little shaded inside
    p.vary(H.part(p, "Carcass", "Door"), 0.012, 1.2, seed=3)
    nx, nz, nw, nh = NICHE
    inside = H.part(p, "Carcass") & (np.abs(x - nx) < nw / 2 + 0.01) & (np.abs(z - nz) < nh / 2 + 0.01) & (y > CY0 + 0.02)
    p.tint(inside, (0.80, 0.80, 0.80), 0.15)
    # steel: brushed legs and handles, a polished towel rail, the stockpot brushed round with a bright band
    legs = H.part(p, "Leg", "LegRail", "Handle")
    p.fill(legs, (0.72, 0.74, 0.77))
    jp.brushed(p, H.part(p, "Leg"), axis=2, amount=0.07)
    p.tint(H.part(p, "Handle") & fwd, (0.88, 0.90, 0.93), 0.5)
    mirror(p, H.part(p, "TowelRail"))
    pot = H.part(p, "Pot", "PotLid")
    p.fill(pot, (0.78, 0.80, 0.83))
    jp.brushed(p, pot, axis=2, amount=0.06)
    z0 = nz - nh / 2
    p.tint(H.part(p, "Pot") & (z > z0 + 0.50) & (z < z0 + 0.56), (0.96, 0.97, 1.0), 0.6)
    # the towel: teal, a white band above each hem
    towel = H.part(p, "Towel")
    outer = x > RAILX
    hem = np.where(outer, z - 1.45, z - 1.85)
    p.fill(towel & (hem > 0.10) & (hem < 0.20), (0.95, 0.95, 0.92))
    # basil: lighter towards the top of each leaf, a dark heart between them
    leaf = H.part(p, "Leaf")
    if leaf.any():
        n = p.N[leaf]
        k = np.clip(0.5 + 0.5 * n[:, 2], 0, 1)
        p.colour[leaf] = np.clip(p.colour[leaf] * (0.70 + 0.30 * k)[:, None], 0, 1)
    pot_ = H.part(p, "BasilPot")
    p.fill(pot_ & up & ((x - BASIL[0]) ** 2 + (y - BASIL[1]) ** 2 < 0.23 ** 2), (0.20, 0.14, 0.10))
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.70, light=0.18, edge=0.10)
    p.edges(0.02, 0.26, mask=H.part(p, "Leg", "LegRail", "Handle", "TowelRail", "Pot", "PotLid"))
