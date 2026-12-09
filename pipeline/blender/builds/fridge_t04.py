"""Fridge tier 4 (C77): the fridge of the Scandinavian kitchen, hidden behind oak.

A tall white column with two doors of pale oak and nothing on them but two long, thin black bar
handles: the fridge above, the freezer below. A trailing plant in a stoneware pot stands on top
and hangs down its left side. Inside it is as calm as outside: a white liner lit by a strip of
light down each side, three glass shelves, two salad drawers under a glass cover, three bins on
the door; in the freezer a frosted drawer and a shelf with an ice tray.

What matters, in order: the oak column with its black bars (what it is, and the kitchen it
belongs to), the plant (life, and the silhouette), the inside that the game uses.

The front is at -Y, the back flat against the wall at y = 0; 3.68 wide in the 4.0 slot, 2.77 deep
with its handles, 7.55 tall (8.4 with the plant). Both doors hinge at their right edge (+x) and
open to 100 degrees without leaving the slot.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, FK, UP, Frame, box, chamfer, jp, kit, lathe, prism, rect, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "fridges", "fridge-tier-04-v1", "FRIDGE04", 8.4
WHITE, OAK, BLK, LINER, SHELF, LED, GREEN, STONE, FROST = (H.X[i] for i in range(9))
HW, TOPZ = 1.84, 7.55
D, DD = 2.44, 2.60                                              # the carcass's front and the doors' face, as depths towards -Y
SPLIT0, SPLIT1 = 2.40, 2.46                                     # the gap between the doors
C0, C1, CW, CD = 2.70, 7.25, 3.20, 2.05                         # the fridge's inside: floor, roof, width, depth
F0, F1, FD = 0.62, 2.22, 2.00                                   # the freezer's inside
COVER = 3.50                                                    # the top of the glass over the salad drawers
SHELVES = (4.45, 5.40, 6.35)
BINS = (3.75, 4.85, 5.95)
PLATE = 1.40                                                    # the freezer's shelf
HINGE = (HW - 0.02, -D, 0.0)
POT = (-1.15, -1.05)
MOVING = {"Door": dict(parts=["Door*"], at=HINGE, axis=(0, 0, 1), open=95, range=(0, 100), note="the fridge door (the upper one); hinged on the right"),
          "Freezer": dict(parts=["Freezer*"], at=HINGE, axis=(0, 0, 1), open=95, range=(0, 100), note="the freezer door (the lower one); hinged on the right")}
ATTACH = {**{f"Shelf{i + 1}": dict(at=(0.0, -1.16, z + 0.012), yaw=0.0, note="on a glass shelf; 3.1 wide, 1.5 deep, 0.9 clear") for i, z in enumerate(SHELVES)},
          "Crisper": dict(at=(0.0, -1.16, COVER + 0.012), yaw=0.0, note="on the glass over the salad drawers; 0.9 clear"),
          **{f"Door{i + 1}": dict(at=(0.0, -2.16, z + 0.05), yaw=0.0, note="in a bin of FRIDGE04_Door (given with the door shut; it moves with the door)") for i, z in enumerate(BINS)},
          "Freezer": dict(at=(0.45, -1.3, PLATE + 0.012), yaw=0.0, note="on the freezer's shelf; 0.8 clear")}
WEIGHTS = {"Body": 0.7, "Door": 1.35, "Freezer": 1.35, "Door_Liner": 0.45, "Freezer_Liner": 0.45, "Door_Bin": 0.5, "Shelf": 0.35, "Cover": 0.35, "Crisper": 0.7,
           "Cold_Drawer": 0.7, "Cold_Plate": 0.35, "Leaf": 0.9, "Pot": 1.0, "Plinth": 0.3, "Ledge": 0.4}
INFO = dict(tier=4, name="Oak-fronted fridge freezer", category="fridge", slot="4.0 x 2.9; 7.55 tall (8.4 with its plant)",
            notes="FRIDGE04_Door (upper) and FRIDGE04_Freezer (lower) turn about the vertical axis at their right edge (0 to 100 degrees). "
                  "Inside 3.2 wide, 2.05 deep; three glass shelves and the glass over the salad drawers.")
VIEWS = [("front left", (-0.7, -1.0, 0.35)), ("front right", (0.8, -1.0, 0.3)), ("side", (-1.0, -0.25, 0.25)), ("above", (-0.3, -0.7, 1.2))]


def leaf(bx, by, s, turn):
    """A pointed leaf from its stalk end (bx, by): size s, turned `turn` degrees from straight up."""
    a = math.radians(turn)
    co, si = math.cos(a), math.sin(a)
    pts = [(0.0, 0.0), (0.28, 0.26), (0.40, 0.62), (0.28, 0.92), (0.0, 1.24), (-0.28, 0.92), (-0.40, 0.62), (-0.28, 0.26)]
    return [(bx + s * (x * co - y * si), by + s * (x * si + y * co)) for x, y in pts]


def vbar(z0, z1, y, x, t=0.045):
    """A thin square bar handle, upright, standing off a door's face at depth y on two posts."""
    return [box(x - t / 2, x + t / 2, y - 0.17, y - 0.17 + t, z0, z1, e=0.0)] + \
           [box(x - 0.011, x + 0.011, y - 0.135, y + 0.01, pz - 0.02, pz + 0.02, e=0.0) for pz in (z0 + 0.16, z1 - 0.16)]


def make():
    c = H.Asset(MOD)
    add = c.add
    white, oak, black = c.t(WHITE, 0.55, 0.95), c.t(OAK, 0.45, 0.92), c.t(BLK, 0.30, 0.75)
    liner, glass, frost = c.t(LINER, 0.55, 0.98), c.t(SHELF, 0.50, 0.95), c.t(FROST, 0.45, 0.95)
    green, stone = c.t(GREEN, 0.40, 0.95), c.t(STONE, 0.50, 0.95)
    hx = CW / 2

    # the column: a white carcass on a recessed black plinth; the fridge and the freezer are cut into its front
    add("Plinth", black, box(-HW + 0.05, HW - 0.05, -2.28, -0.05, 0.0, 0.37, e=0.0))
    body = c.body("Body", chamfer(box(-HW, HW, -D, 0.0, 0.34, TOPZ, e=0.0), width=0.02), white, floor=liner)
    body.pocket(FA, D, rect(0, (C0 + C1) / 2, CW, C1 - C0), depth=CD)
    body.pocket(FA, D, rect(0, (F0 + F1) / 2, CW, F1 - F0), depth=FD)

    # inside the fridge: glass shelves on ledges, two salad drawers under a glass cover, a strip of light down each side
    y0, y1 = -D + 0.50, -D + CD - 0.02
    for z in SHELVES + (COVER,):
        name = "Cover" if z == COVER else "Shelf"
        for sx in (-1, 1):
            add("Ledge", liner, box(sx * hx - 0.06, sx * hx + 0.012, y0 + 0.04, y1, z - 0.11, z - 0.04, e=0.0))
        add(name, glass, box(-hx + 0.015, hx - 0.015, y0, y1 + 0.03, z - 0.05, z, e=0.0))
        add(name + "Trim", liner, box(-hx + 0.03, hx - 0.03, y0 - 0.035, y0 + 0.02, z - 0.075, z + 0.014, e=0.0))
    for sx in (-1, 1):
        add("Crisper", frost, chamfer(box(sx * 0.80 - 0.76, sx * 0.80 + 0.76, y0 + 0.02, y1 - 0.02, C0 - 0.01, COVER - 0.10, e=0.0), width=0.03))
        add("CrisperGrip", liner, chamfer(box(sx * 0.80 - 0.50, sx * 0.80 + 0.50, y0 - 0.04, y0 + 0.04, COVER - 0.34, COVER - 0.22, e=0.0), width=0.015))
        add("Lit_Strip", kit.flat(LED, 0.95), box(sx * hx - 0.03, sx * hx + 0.012, -D + 0.20, -D + 0.27, COVER + 0.25, C1 - 0.25, e=0.0))

    # inside the freezer: a frosted drawer, a shelf above it with an ice tray
    add("Cold_Drawer", frost, chamfer(box(-hx + 0.05, hx - 0.05, -D + 0.42, -D + FD - 0.04, F0 - 0.01, PLATE - 0.12, e=0.0), width=0.03))
    add("Cold_Grip", liner, chamfer(box(-0.70, 0.70, -D + 0.36, -D + 0.44, PLATE - 0.36, PLATE - 0.24, e=0.0), width=0.015))
    add("Cold_Plate", liner, box(-hx - 0.012, hx + 0.012, -D + 0.40, -D + FD + 0.012, PLATE - 0.05, PLATE, e=0.0))
    add("Ice", frost, chamfer(box(-1.15, -0.15, -D + 0.60, -D + 1.15, PLATE - 0.01, PLATE + 0.14, e=0.0), width=0.02))

    # the fridge door: an oak slab; inside it a liner and three bins
    d0 = D - 0.006
    add("Door", oak, chamfer(box(-HW + 0.02, HW - 0.02, -DD, -d0, SPLIT1, TOPZ - 0.04, e=0.0), width=0.018))
    add("Door_Liner", liner, chamfer(prism(FA, kit.rrect(0, (C0 + C1) / 2, CW - 0.14, C1 - C0 - 0.16, 0.08, 2), D - 0.12, D + 0.01), width=0.02))
    for z in BINS:
        add("Door_Bin", liner, box(-1.42, 1.42, -D + 0.10, -D + 0.46, z, z + 0.05, e=0.0))
        for sx in (-1, 1):
            add("Door_Bin", liner, box(sx * 1.42 - 0.03, sx * 1.42 + 0.03, -D + 0.108, -D + 0.452, z + 0.01, z + 0.36, e=0.0))
        add("Door_BinFront", glass, box(-1.41, 1.41, -D + 0.43, -D + 0.47, z + 0.02, z + 0.335, e=0.0))
    add("Door_Handle", black, *vbar(2.72, 4.95, -DD, -1.52))

    # the freezer door, its liner and its handle
    add("Freezer", oak, chamfer(box(-HW + 0.02, HW - 0.02, -DD, -d0, 0.44, SPLIT0, e=0.0), width=0.018))
    add("Freezer_Liner", liner, chamfer(prism(FA, kit.rrect(0, (F0 + F1) / 2, CW - 0.14, F1 - F0 - 0.14, 0.08, 2), D - 0.10, D + 0.01), width=0.02))
    add("Freezer_Handle", black, *vbar(0.72, 2.14, -DD, -1.52))

    # on top: a stoneware pot and a plant that trails down the left side
    px, py = POT
    z = TOPZ - 0.01
    add("Pot", stone, lathe(UP, px, py, [(0.0, z), (0.30, z), (0.40, z + 0.42), (0.43, z + 0.46), (0.37, z + 0.46), (0.34, z + 0.38), (0.0, z + 0.38)], sides=16))
    for k in range(7):                                               # the leaves that stand up out of the pot
        a = 2 * math.pi * k / 7 + 0.2
        fr = Frame((px, py, z + 0.34), (-math.sin(a), math.cos(a), 0.0))
        add("Leaf", green, prism(fr, leaf(0.0, 0.0, 0.42 + 0.06 * (k % 3), (-1) ** k * (22 + 10 * (k % 3))), -0.012, 0.012))
    for v, (y, drop) in enumerate(((-0.95, 2.35), (-1.45, 1.45), (-0.50, 0.95))):      # three stems trail down the left side, each in its own plane
        off = HW + 0.035 + 0.03 * v
        pts = [(px - 0.30, y, z + 0.44), (-off + 0.12, y, z + 0.34), (-off, y, z + 0.10)]
        n = int(drop / 0.42)
        for i in range(1, n + 1):
            pts.append((-off, y + 0.07 * (-1) ** (i + v), z + 0.10 - i * drop / n))
        for a, b in zip(pts[:-1], pts[1:]):
            add("Stem", green, v1.rod(a, b, 0.02, sides=5))
        for i, (_, yy, zz) in enumerate(pts[2:]):
            side = (-1) ** (i + v)
            d = off - 0.015 + 0.012 * (i % 2)
            add("Leaf", green, prism(FK, leaf(-yy, zz + 0.01, 0.30 + 0.04 * ((i + v) % 3), 180 + side * 40), d, d + 0.02))
    return c.done()


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    body = H.part(p, "Body")
    front = y < -D + 0.03
    fridge = body & (np.abs(x) < CW / 2 + 0.02) & (z > C0 - 0.02) & (z < C1 + 0.02) & ~front
    freezer = body & (np.abs(x) < CW / 2 + 0.02) & (z > F0 - 0.02) & (z < F1 + 0.02) & ~front
    doors = H.part(p, "Door", "Freezer")
    liner = fridge | H.part(p, "Door_Liner", "Door_Bin", "Freezer_Liner", "Ledge", "ShelfTrim", "CoverTrim", "CrisperGrip", "Cold_Grip", "Cold_Plate")

    # matt white outside; the gap between the doors falls dark
    p.vary(body & ~fridge & ~freezer, 0.012, 1.2, seed=3)
    p.tint(body & front & (np.abs(z - (SPLIT0 + SPLIT1) / 2) < 0.08), (0.30, 0.28, 0.26), 0.75)
    # pale oak doors, the grain upright; a seal on the back of each
    H.wood(p, doors, axis=2, seed=2, lines=3.2, strength=0.20)
    for xk in (-0.61, 0.61):
        jp.seam(p, doors & p.facing((0, -1, 0), 0.7), x, xk, width=0.006, depth=0.10)
    back = doors & p.facing((0, 1, 0), 0.8)
    p.fill(back, (0.93, 0.94, 0.94))
    near = lambda z0, z1: (np.abs(x) < CW / 2 + 0.12) & (z > z0 - 0.12) & (z < z1 + 0.12)
    seal = back & ((H.part(p, "Door") & near(C0, C1)) | (H.part(p, "Freezer") & near(F0, F1)))
    p.fill(seal, (0.56, 0.57, 0.58))
    # the liner: clean white, a breath of blue towards the back
    p.vary(liner, 0.012, 0.8, seed=5)
    p.tint(fridge, (0.88, 0.94, 0.98), 0.16)
    # glass: pale and green-blue, brighter along its front edge
    glass = H.part(p, "Shelf", "Cover", "Door_BinFront")
    edge = H.part(p, "Shelf", "Cover") & (y < -D + 0.56)
    p.tint(edge, (1.0, 1.0, 1.0), 0.5)
    p.fill(edge, (0.90, 0.97, 0.97), 0.5)
    # the freezer: frost in its corners and round its mouth
    if freezer.any():
        P = p.P[freezer]
        edge_ = np.minimum(np.minimum(CW / 2 - np.abs(P[:, 0]), np.minimum(P[:, 2] - F0, F1 - P[:, 2])), 3.0)
        mouth = np.clip(1 - (P[:, 1] + D) / 0.7, 0, 1)
        n = jp.noise(P, 0.18, 6)
        fr = np.clip(0.30 + 0.7 * mouth + 0.5 * np.clip(1 - edge_ / 0.25, 0, 1) + 0.6 * (n - 0.5), 0, 1)
        col = np.array([0.74, 0.84, 0.93])[None, :] * (1 - fr[:, None]) + np.array([0.97, 0.99, 1.0])[None, :] * fr[:, None]
        p.colour[freezer] = np.clip(col, 0, 1)
    frosted = H.part(p, "Crisper", "Cold_Drawer")
    p.vary(frosted, 0.03, 0.5, seed=8)
    p.tint(frosted & (z > COVER - 0.20) & (z < COVER), (1.0, 1.0, 1.0), 0.4)
    ice = H.part(p, "Ice") & p.facing((0, 0, 1), 0.8)                   # the tray's cubes: two rows of five
    if ice.any():
        P = p.P[ice]
        u, v = (P[:, 0] + 1.15) / 0.2, (P[:, 1] + D - 0.60) / 0.275
        cell = (np.abs(u % 1.0 - 0.5) < 0.36) & (np.abs(v % 1.0 - 0.5) < 0.36)
        col = p.colour[ice]
        col[cell] = col[cell] * 0.25 + np.array([0.95, 0.98, 1.0]) * 0.75
        p.colour[ice] = col
    # the plant: leaves a little lighter towards their tips, a pale rib; the pot speckled stoneware
    leaves = H.part(p, "Leaf")
    p.vary(leaves, 0.09, 0.22, seed=6)
    pot = H.part(p, "Pot")
    if pot.any():
        P = p.P[pot]
        n = jp.noise(P, 0.045, 12)
        col = p.colour[pot] * (0.97 + 0.05 * jp.noise(P, 0.4, 3))[:, None]
        col[n > 0.83] = col[n > 0.83] * 0.72
        soil = (np.hypot(P[:, 0] - POT[0], P[:, 1] - POT[1]) < 0.345) & (P[:, 2] > TOPZ + 0.3) & (p.N[pot][:, 2] > 0.7)
        col[soil] = np.array([0.20, 0.15, 0.11])
        p.colour[pot] = np.clip(col, 0, 1)
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.68, light=0.14, edge=0.08)
    p.edges(0.016, 0.30, mask=H.part(p, "Door_Handle", "Freezer_Handle"))

    lit = H.lit(p)
    p.colour[lit] = p.base[lit]
    H.jobs(p, c, "lit")
    rest = ~lit
    p.spill(H.part(p, "Lit_Strip"), (1.0, 0.95, 0.82), radius=3.0, amount=0.55, onto=rest & (fridge | glass | H.part(p, "Ledge", "ShelfTrim", "CoverTrim", "Crisper", "CrisperGrip")), points=400)
