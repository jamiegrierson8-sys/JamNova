"""Fridge tier 2 (C77): the rented flat's fridge.

A plain white top-freezer fridge, taller and squarer than the first kitchen's: two flat doors
with silver bar handles on the left, the freezer above. The tenants' touches: a takeaway menu
under a teal magnet, a yellow sticky note, a spare red magnet. Inside, a white liner lit by one
lamp, three glass shelves with white trims, two clear salad drawers under a glass cover, a
control box, three bins on the door, and a freezer box with an ice tray and a little frost.

What matters, in order: the tall white box with its two doors and silver handles (what it is,
and that it is newer and plainer than tier 1's), the menu and the note (who lives here), the
inside that the game uses.

The front is at -Y, the back flat against the wall at y = 0; 3.5 wide in the 4.0 slot, 2.84 deep
with its handles, 7.0 tall. Both doors hinge at their outer right edge (+x) and open to 100 degrees.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, UP, Frame, box, chamfer, jp, kit, lathe, prism, rect, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "fridges", "fridge-tier-02-v1", "FRIDGE02", 7.0
ENAMEL, LINER, BULB, RED, ICE, CRISPER, YELLOW, TEAL, SHELF = (H.X[i] for i in range(9))
HW, FOOT, TOPZ = 1.75, 0.20, 7.00                               # half the width, the feet, the top
D, DD = 2.40, 2.68                                              # the body's front and the doors' front, as depths towards -Y
SPLIT0, SPLIT1 = 5.18, 5.26                                     # the gap between the two doors
C0, C1, CW, CD = 0.50, 5.00, 3.00, 2.05                         # the fridge's inside: floor, roof, width, depth
F0, F1, FW, FD = 5.44, 6.70, 3.00, 1.90                         # the freezer box
SHELVES = (1.62, 2.72, 3.82)
BINS = (0.95, 2.20, 3.45)
HINGE_X = HW
MENU = (0.48, 3.52, 0.84, 1.20, -4.0)                           # the takeaway menu: x, z, width, height, tilt
NOTE = (-0.52, 4.30, 0.40, 0.40, 6.0)                           # the sticky note
MOVING = {"Door": dict(parts=["Door*"], at=(HINGE_X, -D, 0.0), axis=(0, 0, 1), open=95, range=(0, 100), note="the fridge door; hinged on the right"),
          "Freezer": dict(parts=["Freezer*"], at=(HINGE_X, -D, 0.0), axis=(0, 0, 1), open=95, range=(0, 100), note="the freezer door; hinged on the right")}
ATTACH = {**{f"Shelf{i + 1}": dict(at=(0.0, -1.11, z + 0.005), yaw=0.0, note="on a glass shelf; 2.9 wide, 1.45 deep, 0.95 clear") for i, z in enumerate(SHELVES)},
          "Crisper": dict(at=(0.0, -1.11, 1.47), yaw=0.0, note="on the salad drawers' glass cover"),
          **{f"Door{i + 1}": dict(at=(0.0, -2.12, z + 0.05), yaw=0.0, note="in a bin of FRIDGE02_Door (given with the door shut; it moves with the door)") for i, z in enumerate(BINS)},
          "Freezer": dict(at=(0.3, -1.3, F0 + 0.02), yaw=0.0, note="on the freezer box's floor")}
WEIGHTS = {"Body": 0.95, "Door": 1.2, "Freezer": 1.2, "Door_Liner": 0.7, "Freezer_Liner": 0.7, "Door_Bin": 0.7, "Cover": 0.5, "Control": 0.7, "Crisper": 0.8,
           "Door_Menu": 2.4, "Door_Note": 2.0, "Door_Magnet": 1.6, "Shelf": 0.6, "ShelfTrim": 0.7, "Feet": 0.4, "Ledge": 0.4}
INFO = dict(tier=2, name="Rented flat's fridge", category="fridge", slot="4.0 x 2.9; 7.0 tall",
            notes="FRIDGE02_Door and FRIDGE02_Freezer turn about the vertical axis at their right edge (0 to 100 degrees). Inside 3.0 wide, 2.05 deep; three glass shelves.")
VIEWS = [("front left", (-0.7, -1.0, 0.4)), ("front right", (0.8, -1.0, 0.3)), ("side", (1.0, -0.2, 0.25)), ("above", (-0.3, -0.7, 1.2))]


def pillow(outline, d0, d1, lip=0.05, k=0.985):
    """A pressed-steel door: its front face a little smaller than its edge, so the rim rolls over."""
    return kit.loft(FA, [(outline, d0), (outline, d1 - lip), (kit.scaled(outline, k, 1 - (1 - k) * 0.5), d1)])


def turned(cx, cy, w, h, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]


def local(P, cx, cz, deg):
    """A paper's own coordinates (across, up) for points on the door's face."""
    a = math.radians(deg)
    dx, dz = P[:, 0] - cx, P[:, 2] - cz
    return dx * math.cos(a) + dz * math.sin(a), -dx * math.sin(a) + dz * math.cos(a)


def handle(add, paint, group, x, z0, z1):
    """A bar handle standing off the door on two posts."""
    add(group, paint, chamfer(box(x - 0.075, x + 0.075, -DD - 0.16, -DD - 0.095, z0, z1, e=0.0), width=0.02))
    for z in (z0 + 0.16, z1 - 0.16):
        add(group, paint, box(x - 0.05, x + 0.05, -DD - 0.10, -DD + 0.012, z - 0.07, z + 0.07, e=0.0))


def make():
    c = H.Asset(MOD)
    add = c.add
    white, liner = c.t(ENAMEL, 0.50, 0.97), c.t(LINER, 0.55, 0.98)
    chrome, black, silver = c.t(H.STEEL, 0.45, 1.0), c.t(H.BLACK, 0.3, 0.7), c.t(H.ALU, 0.45, 0.95)

    # the body: one white shell with square shoulders; the fridge and the freezer box are cut into its front
    body = c.body("Body", chamfer(prism(FA, kit.rrect(0, (FOOT + TOPZ) / 2, 2 * HW, TOPZ - FOOT, 0.08, 2), 0.0, D), width=0.035), white, floor=liner)
    body.pocket(FA, D, rect(0, (C0 + C1) / 2, CW, C1 - C0), depth=CD)
    body.pocket(FA, D, rect(0, (F0 + F1) / 2, FW, F1 - F0), depth=FD)
    for sx in (-1, 1):
        for y in (-D + 0.30, -0.30):
            add("Feet", black, lathe(UP, sx * (HW - 0.34), y, [(0.14, 0.0), (0.18, 0.05), (0.18, FOOT + 0.02)], sides=10))

    # inside the fridge: glass shelves with a white trim on ledges, two salad drawers under a glass cover, a control box with the lamp
    hx, y0, y1 = CW / 2, -D + 0.56, -D + CD - 0.03
    glass = c.t(SHELF, 0.45, 0.95)
    for z in SHELVES:
        for sx in (-1, 1):
            add("Ledge", liner, box(sx * hx - 0.07, sx * hx + 0.012, y0 - 0.02, y1, z - 0.11, z - 0.05, e=0.0))
        add("Shelf", glass, box(-hx + 0.012, hx - 0.012, y0, y1 - 0.03, z - 0.05, z, e=0.0))
        add("ShelfTrim", liner, chamfer(box(-hx + 0.04, hx - 0.04, y0 - 0.05, y0, z - 0.075, z + 0.025, e=0.0), width=0.012))
    crisp = c.t(CRISPER, 0.40, 0.92)
    for sx in (-1, 1):
        add("Crisper", crisp, chamfer(box(sx * 0.75 - 0.69, sx * 0.75 + 0.69, -D + 0.58, y1 - 0.02, C0 - 0.01, 1.36, e=0.0), width=0.03))
        add("CrisperGrip", liner, chamfer(box(sx * 0.75 - 0.42, sx * 0.75 + 0.42, -D + 0.51, -D + 0.60, 1.12, 1.22, e=0.0), width=0.015))
    add("Cover", glass, box(-hx - 0.012, hx + 0.012, -D + 0.54, y1 + 0.04, 1.40, 1.45, e=0.0))
    add("Control", liner, chamfer(box(0.42, 1.30, -D + 0.20, -D + 0.80, C1 - 0.20, C1 + 0.012, e=0.0), width=0.02))
    add("Dial", c.t(H.GRAPHITE, 0.3, 0.7), lathe(FA, 0.66, C1 - 0.10, [(0.065, D - 0.21), (0.065, D - 0.16), (0.0, D - 0.16)], sides=10))
    add("Lit_Bulb", kit.flat(BULB, 0.95), lathe(Frame((1.02, -D + 0.52, C1 - 0.195), (0, 0, -1)), 0, 0, [(0.11, -0.01), (0.11, 0.035), (0.07, 0.085), (0.0, 0.09)], sides=10))

    # inside the freezer box: an ice tray and a box of something frozen
    add("Ice", c.t(ICE, 0.45, 0.95), chamfer(box(-1.10, -0.10, -D + 0.50, -D + 1.05, F0 - 0.01, F0 + 0.15, e=0.0), width=0.02))
    add("Frozen", c.t(TEAL, 0.40, 0.90), chamfer(box(0.75, 1.35, -D + 0.55, -D + 1.45, F0 - 0.01, F0 + 0.36, e=0.0), width=0.02))

    # the fridge door: flat pressed steel; inside it a liner and three bins
    d0 = D - 0.006
    main = kit.rrect(0, (0.30 + SPLIT0) / 2, 2 * HW - 0.04, SPLIT0 - 0.30, 0.06, 2)
    add("Door", white, pillow(main, d0, DD))
    add("Door_Liner", liner, chamfer(prism(FA, kit.rrect(0, (C0 + C1) / 2, CW - 0.14, C1 - C0 - 0.16, 0.08, 2), D - 0.12, D + 0.01), width=0.02))
    for z in BINS:
        add("Door_Bin", liner, box(-1.34, 1.34, -D + 0.10, -D + 0.46, z, z + 0.05, e=0.0))
        for sx in (-1, 1):
            add("Door_Bin", liner, box(sx * 1.34 - 0.03, sx * 1.34 + 0.03, -D + 0.108, -D + 0.452, z + 0.01, z + 0.36, e=0.0))
        add("Door_BinFront", glass, box(-1.31, 1.31, -D + 0.44, -D + 0.49, z + 0.012, z + 0.34, e=0.0))
    # hinge barrels on the doors' right edge (on the doors, clear of the body both shut and open)
    for group, z in (("Door_Hinge", 0.42), ("Door_Hinge", 4.80), ("Freezer_Hinge", 6.00)):
        add(group, chrome, lathe(UP, HW + 0.015, -D - 0.08, [(0.0, z), (0.075, z), (0.075, z + 0.24), (0.0, z + 0.24)], sides=10))
    handle(add, silver, "Door_Handle", -1.42, 3.30, 4.95)
    # what is stuck to it: a takeaway menu under a teal magnet, a sticky note, a spare red magnet
    mx, mz, mw, mh, tilt = MENU
    add("Door_Menu", c.t(H.WHITE, 0.6, 1.0), prism(FA, turned(mx, mz, mw, mh, tilt), DD - 0.005, DD + 0.012))
    a = math.radians(tilt)
    tx, tz = mx - (mh / 2 - 0.10) * math.sin(a), mz + (mh / 2 - 0.10) * math.cos(a)
    add("Door_Magnet", c.t(TEAL, 0.45, 0.95), lathe(FA, tx, tz, [(0.11, DD), (0.11, DD + 0.035), (0.075, DD + 0.055), (0.0, DD + 0.055)], sides=12))
    nx, nz, nw, nh, ntilt = NOTE
    add("Door_Note", c.t(YELLOW, 0.55, 0.98), prism(FA, turned(nx, nz, nw, nh, ntilt), DD - 0.005, DD + 0.010))
    add("Door_MagnetRed", c.t(RED, 0.45, 0.95), lathe(FA, -0.95, 2.70, [(0.10, DD - 0.005), (0.10, DD + 0.03), (0.07, DD + 0.05), (0.0, DD + 0.05)], sides=12))

    # the freezer door, its liner and its handle
    top = kit.rrect(0, (SPLIT1 + TOPZ - 0.06) / 2, 2 * HW - 0.04, TOPZ - 0.06 - SPLIT1, 0.06, 2)
    add("Freezer", white, pillow(top, d0, DD))
    add("Freezer_Liner", liner, chamfer(prism(FA, kit.rrect(0, (F0 + F1) / 2, FW - 0.14, F1 - F0 - 0.14, 0.08, 2), D - 0.10, D + 0.01), width=0.02))
    handle(add, silver, "Freezer_Handle", -1.42, 5.48, 6.50)
    c.picture("colour", "Door_Menu", FA, mx, mz, mw, mh, "menu", depth=DD + 0.012, tol=0.01, cos=0.9, turn=tilt)
    return c.done()


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    up = p.facing((0, 0, 1), 0.7)
    body = H.part(p, "Body")
    front = y < -D + 0.03
    fridge = body & (np.abs(x) < CW / 2 + 0.02) & (z > C0 - 0.02) & (z < C1 + 0.02) & ~front
    freezer = body & (np.abs(x) < FW / 2 + 0.02) & (z > F0 - 0.02) & (z < F1 + 0.02) & ~front
    doors = H.part(p, "Door", "Freezer")
    enamel = (body & ~fridge & ~freezer) | doors
    liner = fridge | H.part(p, "Door_Liner", "Door_Bin", "Freezer_Liner", "Ledge", "Control", "ShelfTrim", "CrisperGrip")

    # enamel: a clean white; the seal on the back of each door; shadow where a door meets the body
    p.vary(enamel, 0.012, 1.2, seed=3)
    back = doors & p.facing((0, 1, 0), 0.8)
    near = lambda w, z0, z1: (np.abs(x) < w / 2 + 0.13) & (z > z0 - 0.13) & (z < z1 + 0.13)
    seal = back & ((H.part(p, "Door") & near(CW, C0, C1)) | (H.part(p, "Freezer") & near(FW, F0, F1)))
    p.fill(seal, (0.62, 0.63, 0.66))
    rim = doors & ~back & (y > -DD + 0.05)
    if rim.any():
        k = np.clip((y[rim] + DD - 0.05) / (DD - D - 0.05), 0, 1)
        p.colour[rim] = p.colour[rim] * (1 - 0.40 * k)[:, None]
    gap = body & front & (np.abs(z - (SPLIT0 + SPLIT1) / 2) < 0.09)
    p.tint(gap, (0.40, 0.42, 0.46), 0.55)
    p.fill(body & front & (z < 0.315), (0.24, 0.25, 0.28))                # the dark kick strip under the door
    # the liner: clean white, a breath of blue towards the back
    p.vary(liner, 0.012, 0.8, seed=5)
    p.tint(fridge, (1.0, 0.98, 0.94), 0.20)
    # glass: pale sea-green, lighter along its front edge
    glass = H.part(p, "Shelf", "Cover", "Door_BinFront")
    p.fill(glass, (0.78, 0.90, 0.89))
    p.tint(glass & up & (y < -D + 0.70), (1.0, 1.0, 1.0), 0.35)
    crisp = H.part(p, "Crisper")
    p.fill(crisp, (0.84, 0.90, 0.93))
    p.tint(crisp & (z > 1.24), (1.0, 1.0, 1.0), 0.45)
    # the freezer box: pale blue, a little frost in its corners and round its mouth
    if freezer.any():
        P = p.P[freezer]
        edge = np.minimum(FW / 2 - np.abs(P[:, 0]), np.minimum(P[:, 2] - F0, F1 - P[:, 2]))
        mouth = np.clip(1 - (P[:, 1] + D) / 0.5, 0, 1)
        n = jp.noise(P, 0.22, 6)
        frost = np.clip(0.10 + 0.5 * mouth + 0.7 * np.clip(1 - edge / 0.22, 0, 1) + 0.5 * (n - 0.5), 0, 1)
        col = np.array([0.78, 0.87, 0.95])[None, :] * (1 - frost[:, None]) + np.array([0.97, 0.99, 1.0])[None, :] * frost[:, None]
        p.colour[freezer] = np.clip(col, 0, 1)
    ice = H.part(p, "Ice") & up
    if ice.any():
        P = p.P[ice]
        u, v = (P[:, 0] + 1.10) / 0.2, (P[:, 1] + D - 0.50) / 0.275
        cell = (np.abs(u % 1.0 - 0.5) < 0.36) & (np.abs(v % 1.0 - 0.5) < 0.36)
        col = p.colour[ice]
        col[cell] = col[cell] * 0.25 + np.array([0.95, 0.98, 1.0]) * 0.75
        p.colour[ice] = col
    box_ = H.part(p, "Frozen")                                           # the frozen box: a white band round it
    p.fill(box_ & (z > F0 + 0.12) & (z < F0 + 0.24), (0.95, 0.96, 0.94))
    # silver handles, brushed along their length; bright hinges
    silver = H.part(p, "Door_Handle", "Freezer_Handle")
    p.fill(silver, (0.60, 0.62, 0.66))
    p.tint(silver & p.facing((0, -1, 0), 0.7), (0.86, 0.88, 0.91), 0.55)
    jp.brushed(p, silver, axis=2, amount=0.07)
    bright = H.part(p, "Door_Hinge", "Freezer_Hinge")
    if bright.any():
        n = p.N[bright]
        t = np.clip(0.50 + 0.55 * n[:, 2] - 0.20 * np.abs(n[:, 0]) + 0.12 * (-n[:, 1]), 0, 1)
        lo, hi = np.array([0.30, 0.33, 0.38]), np.array([0.97, 0.98, 1.0])
        p.colour[bright] = lo[None, :] + (hi - lo)[None, :] * t[:, None]
    # the sticky note: three lines of handwriting and a curl of shadow along its foot
    note = H.part(p, "Door_Note") & p.facing((0, -1, 0), 0.8)
    if note.any():
        nx, nz, nw, nh, ntilt = NOTE
        u, v = local(p.P[note], nx, nz, ntilt)
        col = p.colour[note]
        for k, (v0, u1) in enumerate(((0.09, 0.13), (0.01, 0.10), (-0.07, -0.02))):
            wig = 0.008 * np.sin(u * 60 + k * 2.0)
            line = (np.abs(v - v0 - wig) < 0.011) & (u > -0.15) & (u < u1)
            col[line] = np.array([0.16, 0.20, 0.40])
        foot = np.clip((-v - 0.13) / 0.07, 0, 1)
        p.colour[note] = col * (1 - 0.14 * foot)[:, None]
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.55, light=0.14, edge=0.10)
    p.edges(0.02, 0.26, mask=silver | bright)

    lit = H.lit(p)
    p.colour[lit] = p.base[lit]
    H.jobs(p, c, "lit")
    rest = ~lit
    p.spill(H.part(p, "Lit_Bulb"), (1.0, 0.90, 0.68), radius=3.8, amount=0.62, onto=rest & (fridge | H.part(p, "Shelf", "ShelfTrim", "Ledge", "Cover", "Control", "Crisper", "CrisperGrip", "Dial")), points=300)
