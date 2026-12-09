"""Fridge tier 5 (C77): the creator's fridge.

A French-door fridge in the kitchen's deep teal: two tall doors that part in the middle, each
with a long copper bar, over a wide freezer door with a copper rail. The left door carries a
small friendly screen in a copper frame (a recipe card of its own invention: a timer ring round
a cooking pot, three steps ticked off); the right door three instant photographs of dishes
held by copper magnets. On top, a butcher-block board with a cream mixing bowl, a whisk in it,
and two cookbooks. Inside: a cream liner lit warm down each side, three glass shelves, two
salad drawers under glass, bins on both doors; in the freezer a frosted drawer and a shelf.

What matters, in order: teal doors parting on two copper bars (what it is, and the kitchen it
belongs to), the lit screen (the creator), the inside that the game uses.

The front is at -Y, the back flat against the wall at y = 0; 3.7 wide in the 4.0 slot, 2.80 deep
with its handles, 7.6 tall (8.3 with what stands on it). The right door and the freezer hinge at
their right edge (+x), the left door at its left edge; all open to 100 degrees inside the slot.
"""
import math
import sys

import numpy as np

import counter_t05 as K5
import props_v1 as H
from props_v1 import FA, FK, FX, UP, Frame, box, chamfer, jp, kit, lathe, prism, rect, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "fridges", "fridge-tier-05-v1", "FRIDGE05", 8.3
TEAL, BLOCK, COPPER, CREAM, DARK, LED, LINER, SHELF, FROST, BRICK, MUSTARD, SCREEN = (H.X[i] for i in range(12))
HW, TOPZ = 1.85, 7.60
D, DD = 2.44, 2.60                                              # the carcass's front and the doors' face, as depths towards -Y
SPLIT0, SPLIT1 = 2.40, 2.46                                     # the gap between the freezer and the doors above
C0, C1, CW, CD = 2.70, 7.25, 3.20, 2.05                         # the fridge's inside: floor, roof, width, depth
F0, F1, FD = 0.62, 2.22, 2.00                                   # the freezer's inside
COVER = 3.50                                                    # the top of the glass over the salad drawers
SHELVES = (4.45, 5.40, 6.35)
BINS = (3.75, 4.85, 5.95)
PLATE = 1.40                                                    # the freezer's shelf
FW = 0.22                                                       # the width of a shaker frame on the doors and the sides
HINGE_R, HINGE_L = (HW - 0.02, -D, 0.0), (-HW + 0.02, -D, 0.0)
SCR = (-0.925, 5.30, 0.86, 1.16)                                 # the screen: middle x and z, width, height
PHOTOS = ((0.62, 5.72, -7), (1.18, 5.20, 6), (0.70, 4.66, 3))   # the photographs on the right door: x, z, turn
MOVING = {"Door": dict(parts=["DoorR*"], at=HINGE_R, axis=(0, 0, 1), open=95, range=(0, 100), note="the right-hand fridge door; hinged on the right"),
          "DoorL": dict(parts=["DoorL*", "Lit_Screen*"], at=HINGE_L, axis=(0, 0, -1), open=95, range=(0, 100), note="the left-hand fridge door, with the screen; hinged on the left"),
          "Freezer": dict(parts=["Freezer*"], at=HINGE_R, axis=(0, 0, 1), open=95, range=(0, 100), note="the freezer door (the lower one); hinged on the right")}
ATTACH = {**{f"Shelf{i + 1}": dict(at=(0.0, -1.16, z + 0.012), yaw=0.0, note="on a glass shelf; 3.1 wide, 1.5 deep, 0.9 clear") for i, z in enumerate(SHELVES)},
          "Crisper": dict(at=(0.0, -1.16, COVER + 0.012), yaw=0.0, note="on the glass over the salad drawers; 0.9 clear"),
          **{f"Door{i + 1}": dict(at=(0.86, -2.16, z + 0.05), yaw=0.0, note="in a bin of FRIDGE05_Door, the right-hand door (given with the door shut; it moves with the door)") for i, z in enumerate(BINS)},
          "Freezer": dict(at=(0.45, -1.3, PLATE + 0.012), yaw=0.0, note="on the freezer's shelf; 0.8 clear")}
WEIGHTS = {"Body": 0.7, "DoorR": 1.3, "DoorL": 1.3, "Freezer": 1.2, "DoorR_Frame": 1.1, "DoorL_Frame": 1.1, "Freezer_Frame": 1.1, "SideDoor": 0.6, "SidePanel": 0.6, "DoorR_Liner": 0.4, "DoorL_Liner": 0.4, "Freezer_Liner": 0.4, "DoorR_Bin": 0.45, "DoorL_Bin": 0.45, "Shelf": 0.35,
           "Cover": 0.35, "Crisper": 0.7, "Cold_Drawer": 0.7, "Cold_Plate": 0.35, "Plinth": 0.3, "Ledge": 0.4, "Lit_Screen": 2.2, "Top_Board": 0.6, "Top_Bowl": 0.9}
INFO = dict(tier=5, name="Creator's French-door fridge", category="fridge", slot="4.0 x 2.9; 7.6 tall (8.3 with what stands on it)",
            notes="FRIDGE05_Door (right) and FRIDGE05_Freezer (lower) turn about the vertical axis at their right edge, FRIDGE05_DoorL (left, with the screen) at its "
                  "left edge about the axis pointing down, each 0 to 100 degrees. Inside 3.2 wide, 2.05 deep; three glass shelves and the glass over the salad drawers. "
                  "Door1 to Door3 are bins of the right-hand door.")
VIEWS = [("front left", (-0.7, -1.0, 0.35)), ("front right", (0.8, -1.0, 0.3)), ("side", (-1.0, -0.25, 0.25)), ("above", (-0.3, -0.7, 1.2))]


def vbar(z0, z1, y, x):
    """A copper bar handle, upright, standing off a door's face at depth y on two posts."""
    yb = y - 0.15
    return [v1.rod((x, yb, z0), (x, yb, z1), 0.05, sides=8)] + [v1.rod((x, y + 0.01, pz), (x, yb, pz), 0.035, sides=6) for pz in (z0 + 0.18, z1 - 0.18)]


def hbar(x0, x1, y, z):
    """The same, level."""
    yb = y - 0.15
    return [v1.rod((x0, yb, z), (x1, yb, z), 0.05, sides=8)] + [v1.rod((px, y + 0.01, z), (px, yb, z), 0.035, sides=6) for px in (x0 + 0.20, x1 - 0.20)]


def make():
    c = H.Asset(MOD)
    add = c.add
    teal, copper_, cream, dark = c.t(TEAL, 0.42, 0.95), c.t(COPPER, 0.40, 0.98), c.t(CREAM, 0.50, 0.98), c.t(DARK, 0.25, 0.70)
    deep = c.t(TEAL, 0.30, 0.82)
    liner, glass, frost, block = c.t(LINER, 0.55, 0.98), c.t(SHELF, 0.50, 0.95), c.t(FROST, 0.45, 0.95), c.t(BLOCK, 0.45, 0.92)
    hx = CW / 2

    # the column: a teal carcass on a recessed dark plinth; the fridge and the freezer are cut into its front
    add("Plinth", dark, box(-HW + 0.05, HW - 0.05, -2.28, -0.05, 0.0, 0.37, e=0.0))
    body = c.body("Body", chamfer(box(-HW, HW, -D, 0.0, 0.34, TOPZ, e=0.0), width=0.03), teal, floor=liner)
    body.pocket(FA, D, rect(0, (C0 + C1) / 2, CW, C1 - C0), depth=CD)
    body.pocket(FA, D, rect(0, (F0 + F1) / 2, CW, F1 - F0), depth=FD)

    # its two sides are panelled like the kitchen's doors: a frame standing proud of a panel, below and above the freezer's line
    cy, wy = -D / 2, D - 0.10
    for fr, s in ((FX, 1), (FK, -1)):
        for z0, z1 in ((0.44, SPLIT0), (SPLIT1, TOPZ - 0.04)):
            cz, h = (z0 + z1) / 2, z1 - z0
            add("SideDoor", teal, H.ring(fr, rect(s * cy, cz, wy, h), rect(s * cy, cz, wy - 2 * FW, h - 2 * FW), HW - 0.03, HW + 0.07))
            add("SidePanel", deep, prism(fr, rect(s * cy, cz, wy - 2 * FW + 0.024, h - 2 * FW + 0.024), HW - 0.02, HW + 0.03))

    # inside the fridge: glass shelves on ledges, two salad drawers under a glass cover, a strip of light down each side
    y0, y1 = -D + 0.50, -D + CD - 0.02
    for z in SHELVES + (COVER,):
        name = "Cover" if z == COVER else "Shelf"
        for sx in (-1, 1):
            add("Ledge", liner, box(sx * hx - 0.06, sx * hx + 0.012, y0 + 0.04, y1, z - 0.11, z - 0.04, e=0.0))
        add(name, glass, box(-hx + 0.015, hx - 0.015, y0, y1 + 0.03, z - 0.05, z, e=0.0))
        add(name + "Trim", copper_, box(-hx + 0.03, hx - 0.03, y0 - 0.035, y0 + 0.02, z - 0.075, z + 0.014, e=0.0))
    for sx in (-1, 1):
        add("Crisper", frost, chamfer(box(sx * 0.80 - 0.76, sx * 0.80 + 0.76, y0 + 0.02, y1 - 0.02, C0 - 0.01, COVER - 0.10, e=0.0), width=0.03))
        add("CrisperGrip", copper_, chamfer(box(sx * 0.80 - 0.50, sx * 0.80 + 0.50, y0 - 0.04, y0 + 0.04, COVER - 0.34, COVER - 0.22, e=0.0), width=0.015))
        add("Lit_Strip", kit.flat(LED, 0.95), box(sx * hx - 0.03, sx * hx + 0.012, -D + 0.20, -D + 0.27, COVER + 0.25, C1 - 0.25, e=0.0))

    # inside the freezer: a frosted drawer, a shelf above it with an ice tray
    add("Cold_Drawer", frost, chamfer(box(-hx + 0.05, hx - 0.05, -D + 0.42, -D + FD - 0.04, F0 - 0.01, PLATE - 0.12, e=0.0), width=0.03))
    add("Cold_Grip", copper_, chamfer(box(-0.70, 0.70, -D + 0.36, -D + 0.44, PLATE - 0.36, PLATE - 0.24, e=0.0), width=0.015))
    add("Cold_Plate", liner, box(-hx - 0.012, hx + 0.012, -D + 0.40, -D + FD + 0.012, PLATE - 0.05, PLATE, e=0.0))
    add("Ice", frost, chamfer(box(-1.15, -0.15, -D + 0.60, -D + 1.15, PLATE - 0.01, PLATE + 0.14, e=0.0), width=0.02))

    # the two fridge doors: teal slabs that part in the middle; inside each a liner and three bins
    d0 = D - 0.006
    zc, zh = (SPLIT1 + TOPZ - 0.04) / 2, TOPZ - 0.04 - SPLIT1
    for L, sx in (("DoorR", 1), ("DoorL", -1)):
        a, b = sorted((sx * 0.02, sx * (HW - 0.02)))
        add(L, teal, chamfer(prism(FA, kit.rrect((a + b) / 2, zc, b - a, zh, 0.07, 2), d0, DD), width=0.03))
        add(f"{L}_Frame", teal, H.ring(FA, rect((a + b) / 2, zc, b - a - 0.06, zh - 0.06), rect((a + b) / 2, zc, b - a - 0.06 - 2 * FW, zh - 0.06 - 2 * FW), DD - 0.01, DD + 0.05))
        la, lb = sorted((sx * 0.10, sx * (hx - 0.07)))
        add(f"{L}_Liner", liner, chamfer(prism(FA, kit.rrect((la + lb) / 2, (C0 + C1) / 2, lb - la, C1 - C0 - 0.16, 0.08, 2), D - 0.12, D + 0.01), width=0.02))
        ba, bb = la + 0.06, lb - 0.06
        for z in BINS:
            add(f"{L}_Bin", liner, box(ba, bb, -D + 0.10, -D + 0.46, z, z + 0.05, e=0.0))
            for e in (ba, bb):
                add(f"{L}_Bin", liner, box(e - 0.03, e + 0.03, -D + 0.108, -D + 0.452, z + 0.01, z + 0.36, e=0.0))
            add(f"{L}_BinFront", glass, box(ba + 0.01, bb - 0.01, -D + 0.43, -D + 0.47, z + 0.02, z + 0.335, e=0.0))
        add(f"{L}_Handle", copper_, *vbar(3.30, 6.30, -DD, sx * 0.16))
    # what stands in the left door's bins: two bottles and a jar (the right door's are left free for the game)
    for bx, z, r, h, cell in ((-0.50, BINS[0], 0.13, 0.62, MUSTARD), (-0.95, BINS[0], 0.13, 0.70, BRICK), (-0.70, BINS[1], 0.15, 0.40, CREAM)):
        zz = z + 0.04
        add("DoorL_Bottle", c.t(cell, 0.45, 0.92), lathe(UP, bx, -D + 0.28, [(0.0, zz), (r, zz), (r, zz + h * 0.62), (r * 0.42, zz + h * 0.82), (r * 0.42, zz + h), (0.0, zz + h)], sides=10))

    # the screen on the left door: a lit card in a copper frame
    sx_, sz, sw, sh = SCR
    add("DoorL_Bezel", copper_, chamfer(prism(FA, kit.rrect(sx_, sz, sw + 0.14, sh + 0.14, 0.10, 3), DD - 0.01, DD + 0.035), width=0.015))
    add("Lit_Screen", kit.flat(SCREEN, 0.9), prism(FA, kit.rrect(sx_, sz, sw, sh, 0.06, 3), DD + 0.02, DD + 0.046))
    c.picture("lit", "Lit_Screen", FA, sx_, sz, sw, sh, "screen", depth=DD + 0.046, tol=0.008, cos=0.9)
    # three copper magnets on the right door (the photographs are painted)
    for px, pz, _ in PHOTOS:
        add("DoorR_Magnet", copper_, lathe(FA, px, pz + 0.17, [(0.05, DD - 0.005), (0.05, DD + 0.03), (0.0, DD + 0.04)], sides=8))

    # the freezer door, its liner and its rail
    add("Freezer", teal, chamfer(prism(FA, kit.rrect(0, (0.44 + SPLIT0) / 2, 2 * HW - 0.04, SPLIT0 - 0.44, 0.07, 2), d0, DD), width=0.03))
    add("Freezer_Frame", teal, H.ring(FA, rect(0, (0.44 + SPLIT0) / 2, 2 * HW - 0.10, SPLIT0 - 0.50), rect(0, (0.44 + SPLIT0) / 2, 2 * HW - 0.10 - 2 * FW, SPLIT0 - 0.50 - 2 * FW), DD - 0.01, DD + 0.05))
    add("Freezer_Liner", liner, chamfer(prism(FA, kit.rrect(0, (F0 + F1) / 2, CW - 0.14, F1 - F0 - 0.14, 0.08, 2), D - 0.10, D + 0.01), width=0.02))
    add("Freezer_Handle", copper_, *hbar(-1.25, 1.25, -DD, 2.26))

    # on top: a butcher-block board, a cream mixing bowl with a whisk in it, two cookbooks
    z = TOPZ - 0.01
    add("Top_Board", block, chamfer(box(-1.55, 1.45, -2.05, -0.35, z, z + 0.10, e=0.0), width=0.02))
    z += 0.09
    bx, by = -0.70, -1.15
    add("Top_Bowl", cream, lathe(UP, bx, by, [(0.0, z), (0.28, z), (0.52, z + 0.30), (0.58, z + 0.42), (0.52, z + 0.42), (0.30, z + 0.10), (0.0, z + 0.08)], sides=16))
    add("Top_WhiskGrip", block, v1.rod((bx + 0.10, by, z + 0.22), (bx + 0.50, by - 0.06, z + 0.66), 0.035, sides=6))
    add("Top_Whisk", copper_, v1.rod((bx + 0.10, by, z + 0.22), (bx - 0.06, by + 0.02, z + 0.10), 0.07, sides=6))
    for i, (w, d, h, cell, turn) in enumerate(((1.05, 0.78, 0.15, BRICK, 0.0), (0.92, 0.70, 0.13, CREAM, 0.0))):
        cx_, cy_ = 0.72, -1.15
        add(f"Top_Book{i + 1}", c.t(cell, 0.45, 0.92), box(cx_ - w / 2 + 0.03 * i, cx_ + w / 2 + 0.03 * i, cy_ - d / 2, cy_ + d / 2, z - 0.01, z + h, e=0.0))
        z += h - 0.01
    return c.done()


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    body = H.part(p, "Body")
    front = y < -D + 0.03
    fwd = p.facing((0, -1, 0), 0.8)
    fridge = body & (np.abs(x) < CW / 2 + 0.02) & (z > C0 - 0.02) & (z < C1 + 0.02) & ~front
    freezer = body & (np.abs(x) < CW / 2 + 0.02) & (z > F0 - 0.02) & (z < F1 + 0.02) & ~front
    doors = H.part(p, "DoorR", "DoorL", "Freezer")
    liner = fridge | H.part(p, "DoorR_Liner", "DoorL_Liner", "DoorR_Bin", "DoorL_Bin", "Freezer_Liner", "Ledge", "Cold_Plate")

    # teal enamel outside; the gaps between the doors fall dark
    frames = H.part(p, "DoorR_Frame", "DoorL_Frame", "Freezer_Frame", "SideDoor", "SidePanel")
    p.vary((body & ~fridge & ~freezer) | doors | frames, 0.025, 1.2, seed=3)
    sunk = doors & fwd                                                   # the doors' faces inside their frames: a touch deeper, as the kitchen's panels are
    p.colour[sunk] = p.colour[sunk] * 0.88
    p.tint(body & front & (np.abs(z - (SPLIT0 + SPLIT1) / 2) < 0.08), (0.20, 0.24, 0.25), 0.75)
    p.tint(body & front & (np.abs(x) < 0.04) & (z > SPLIT1), (0.20, 0.24, 0.25), 0.75)
    # the backs of the doors: cream, with a grey seal round each opening
    back = doors & p.facing((0, 1, 0), 0.8)
    p.fill(back, (0.93, 0.91, 0.86))
    near = lambda z0, z1: (np.abs(x) < CW / 2 + 0.12) & (z > z0 - 0.12) & (z < z1 + 0.12)
    seal = back & ((H.part(p, "DoorR", "DoorL") & near(C0, C1)) | (H.part(p, "Freezer") & near(F0, F1)))
    p.fill(seal, (0.56, 0.55, 0.53))
    # the liner: clean cream, a breath of warmth
    p.vary(liner, 0.012, 0.8, seed=5)
    # glass: pale, brighter along its front edge
    glass = H.part(p, "Shelf", "Cover", "DoorR_BinFront", "DoorL_BinFront")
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
    # the photographs on the right door: a white card, a coloured picture of a dish in each
    face = H.part(p, "DoorR") & fwd
    dishes = (((0.96, 0.78, 0.42), (0.86, 0.30, 0.22)), ((0.62, 0.82, 0.52), (0.98, 0.86, 0.50)), ((0.94, 0.62, 0.66), (0.98, 0.94, 0.86)))
    for (px, pz, turn), (ground, dish) in zip(PHOTOS, dishes):
        if not face.any():
            break
        a = math.radians(turn)
        dx, dz = x[face] - px, z[face] - pz
        u, v = dx * math.cos(a) + dz * math.sin(a), -dx * math.sin(a) + dz * math.cos(a)
        col = p.colour[face]
        card = (np.abs(u) < 0.21) & (v > -0.27) & (v < 0.23)
        pic = (np.abs(u) < 0.17) & (v > -0.15) & (v < 0.19)
        shadow = (np.abs(u - 0.02) < 0.225) & (v > -0.295) & (v < 0.215) & ~card
        col[shadow] *= 0.72
        col[card] = np.array([0.96, 0.95, 0.91])
        col[pic] = np.array(ground)
        r = np.hypot(u, v - 0.02)
        col[pic & (r < 0.125)] = np.array([0.97, 0.96, 0.93])
        col[pic & (r < 0.09)] = np.array(dish)
        p.colour[face] = col
    # copper
    K5.copper(p, H.part(p, "DoorR_Handle", "DoorL_Handle", "Freezer_Handle", "DoorL_Bezel", "DoorR_Magnet", "ShelfTrim", "CoverTrim", "CrisperGrip", "Cold_Grip", "Top_Whisk"))
    # on top: the board, the bowl with a teal band, the books' pages
    K5.butcher(p, H.part(p, "Top_Board"), stave=0.24, length=1.2)
    H.wood(p, H.part(p, "Top_WhiskGrip"), axis=2, seed=4, lines=3.0, strength=0.25)
    bowl = H.part(p, "Top_Bowl")
    p.tint(bowl & (z > TOPZ + 0.36) & (z < TOPZ + 0.43) & (np.hypot(x + 0.70, y + 1.15) > 0.50), (0.14, 0.44, 0.48), 0.8)
    books = H.part(p, "Top_Book*")
    p.fill(books & (p.facing((1, 0, 0), 0.7) | p.facing((0, 1, 0), 0.7) | p.facing((-1, 0, 0), 0.7)), (0.93, 0.90, 0.82))
    cover = H.part(p, "Top_Book2") & p.facing((0, 0, 1), 0.7)
    p.fill(cover & (np.abs(x - 0.75) < 0.30) & (np.abs(y + 1.06) < 0.07), (0.12, 0.42, 0.46))
    p.fill(cover & (np.hypot(x - 0.75, y + 1.30) < 0.10), (0.84, 0.36, 0.24))
    caps = H.part(p, "DoorL_Bottle") & (z > BINS[0] + 0.04 + 0.52)
    p.tint(caps & (z < BINS[1]), (0.98, 0.96, 0.90), 0.0)
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.68, light=0.16, edge=0.09)
    p.edges(0.018, 0.28, mask=H.part(p, "DoorR_Handle", "DoorL_Handle", "Freezer_Handle", "DoorL_Bezel"))

    lit = H.lit(p)
    p.colour[lit] = p.base[lit]
    H.jobs(p, c, "lit")
    rest = ~lit
    p.spill(H.part(p, "Lit_Strip"), (1.0, 0.90, 0.70), radius=3.0, amount=0.55, onto=rest & (fridge | glass | H.part(p, "Ledge", "ShelfTrim", "CoverTrim", "Crisper", "CrisperGrip")), points=400)
    p.spill(H.part(p, "Lit_Screen"), (1.0, 0.86, 0.62), radius=0.45, amount=0.35, onto=rest & H.part(p, "DoorL", "DoorL_Bezel"), points=200)
