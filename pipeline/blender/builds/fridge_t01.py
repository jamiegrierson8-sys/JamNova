"""Fridge tier 1 (C77): the hand-me-down fridge of the first kitchen.

A small round-shouldered fridge from decades ago, in the cooker's cream enamel: a main door with
a chrome lever handle and a little freezer door above it, a chrome and red badge, stubby feet.
Somebody has lived with it: three magnets and a child's drawing on the door. Inside, a white
liner lit by one warm lamp, three wire shelves, a salad drawer under a cover, a control box, bins
and a butter box on the door, and a frosted freezer box with an ice tray.

What matters, in order: the rounded cream body with its two doors and chrome (what it is, and
its age), the drawing and magnets (whose it is), the inside that the game uses.

The front is at -Y, the back flat against the wall at y = 0; 3.4 wide in the 4.0 slot, 2.9 deep
with its handle. Both doors hinge at their outer right edge (+x) and open to 100 degrees.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, UP, Frame, box, chamfer, jp, kit, lathe, prism, rect, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "fridges", "fridge-tier-01-v1", "FRIDGE01", 6.2
CREAM, LINER, BULB, RED, ICE, CRISPER, YELLOW, BLUE, GASKET = (H.X[i] for i in range(9))
HW, FOOT, TOPZ = 1.70, 0.22, 6.20                               # half the width, the feet, the top
D, DD = 2.40, 2.70                                              # the body's front and the doors' front, as depths towards -Y
SPLIT0, SPLIT1 = 4.55, 4.62                                     # the gap between the two doors
C0, C1, CW, CD = 0.50, 4.40, 2.90, 2.05                         # the fridge's inside: floor, roof, width, depth
F0, F1, FW, FD = 4.80, 5.85, 2.80, 1.90                         # the freezer box
SHELVES = (1.55, 2.50, 3.45)
BINS = (0.95, 2.15, 3.35)
HINGE_X = HW
PAPER = (0.42, 3.20, 0.84, 1.05, 6.0)                           # the drawing: x, z, width, height, tilt
MOVING = {"Door": dict(parts=["Door*"], at=(HINGE_X, -D, 0.0), axis=(0, 0, 1), open=95, range=(0, 100), note="the fridge door; hinged on the right"),
          "Freezer": dict(parts=["Freezer*"], at=(HINGE_X, -D, 0.0), axis=(0, 0, 1), open=95, range=(0, 100), note="the freezer door; hinged on the right")}
ATTACH = {**{f"Shelf{i + 1}": dict(at=(0.0, -1.11, z + 0.035), yaw=0.0, note="on a wire shelf; 2.8 wide, 1.45 deep, 0.9 clear") for i, z in enumerate(SHELVES)},
          "Crisper": dict(at=(0.0, -1.11, 1.47), yaw=0.0, note="on the salad drawer's cover"),
          **{f"Door{i + 1}": dict(at=(0.0, -2.12, z + 0.05), yaw=0.0, note="in a bin of FRIDGE01_Door (given with the door shut; it moves with the door)") for i, z in enumerate(BINS)},
          "Freezer": dict(at=(0.3, -1.3, F0 + 0.02), yaw=0.0, note="on the freezer box's floor")}
WEIGHTS = {"Body": 0.95, "Door": 1.2, "Freezer": 1.2, "Door_Liner": 0.7, "Freezer_Liner": 0.7, "Door_Bin": 0.7, "Cover": 0.5, "Control": 0.7, "Crisper": 0.8, "Door_Paper": 2.2, "Door_Magnet": 1.6, "Freezer_Badge": 1.5, "Shelf": 0.45, "Door_Rail": 0.5, "Feet": 0.4, "Ledge": 0.4, "Freezer_Strip": 0.6}
INFO = dict(tier=1, name="Hand-me-down fridge", category="fridge", slot="4.0 x 2.9; 6.2 tall",
            notes="FRIDGE01_Door and FRIDGE01_Freezer turn about the vertical axis at their right edge (0 to 100 degrees). Inside 2.9 wide, 2.05 deep; three shelves.")
VIEWS = [("front left", (-0.7, -1.0, 0.4)), ("front right", (0.8, -1.0, 0.3)), ("side", (1.0, -0.2, 0.25)), ("above", (-0.3, -0.7, 1.2))]


def shoulders(hw, z0, z1, rt, rb, n=8):
    """A front outline with small bottom corners and big round shoulders, counter-clockwise."""
    out = []
    for cx, cz, r, a0 in ((-hw + rb, z0 + rb, rb, 180), (hw - rb, z0 + rb, rb, 270), (hw - rt, z1 - rt, rt, 0), (-hw + rt, z1 - rt, rt, 90)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            out.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return out


def pillow(outline, d0, d1, lip=0.07, k=0.975):
    """A pressed-steel door: its front face a little smaller than its edge, so the rim rolls over."""
    return kit.loft(FA, [(outline, d0), (outline, d1 - lip), (kit.scaled(outline, k, 1 - (1 - k) * 0.6), d1)])


def turned(cx, cy, w, h, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]


def star(cx, cy, r, n=5):
    return [(cx + (r if k % 2 == 0 else r * 0.46) * math.sin(math.pi * k / n), cy + (r if k % 2 == 0 else r * 0.46) * math.cos(math.pi * k / n)) for k in range(2 * n)][::-1]


def heart(cx, cy, s):
    out = []
    for k in range(20):
        t = 2 * math.pi * k / 20
        out.append((cx - 16 * math.sin(t) ** 3 * s / 32, cy + (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t) + 2.5) * s / 32))
    return out


def make():
    c = H.Asset(MOD)
    add = c.add
    cream, white = c.t(CREAM, 0.40, 0.95), c.t(LINER, 0.55, 0.98)
    chrome, black = c.t(H.STEEL, 0.45, 1.0), c.t(H.BLACK, 0.3, 0.7)

    # the body: one enamel shell with round shoulders; the fridge and the freezer box are cut into its front
    body = c.body("Body", chamfer(prism(FA, shoulders(HW, FOOT, TOPZ, 0.50, 0.10), 0.0, D), width=0.04), cream, floor=white)
    body.pocket(FA, D, rect(0, (C0 + C1) / 2, CW, C1 - C0), depth=CD)
    body.pocket(FA, D, rect(0, (F0 + F1) / 2, FW, F1 - F0), depth=FD)
    for sx in (-1, 1):
        for y in (-D + 0.30, -0.30):
            add("Feet", black, lathe(UP, sx * (HW - 0.34), y, [(0.14, 0.0), (0.18, 0.05), (0.18, FOOT + 0.02)], sides=10))

    # inside the fridge: wire shelves on ledges, a salad drawer under its cover, a control box with the lamp
    wire, hx, y0, y1 = c.t(H.STEEL, 0.45, 1.0), CW / 2, -D + 0.56, -D + CD - 0.03
    for z in SHELVES:
        for sx in (-1, 1):
            add("Ledge", white, box(sx * hx - 0.07, sx * hx + 0.012, y0 - 0.02, y1, z - 0.085, z - 0.02, e=0.0))
        for y in (y0, y1 - 0.03):
            add("Shelf", wire, v1.rod((-hx + 0.01, y, z), (hx - 0.01, y, z), 0.034, sides=8))
        for i in range(13):
            x = -hx + 0.14 + i * (2 * hx - 0.28) / 12
            add("Shelf", wire, v1.rod((x, y0, z), (x, y1 - 0.03, z), 0.02, sides=6))
    crisp = c.t(CRISPER, 0.40, 0.92)
    add("Crisper", crisp, chamfer(box(-hx + 0.06, hx - 0.06, -D + 0.58, y1 - 0.02, C0 - 0.01, 1.36, e=0.0), width=0.03))
    add("Crisper", crisp, chamfer(box(-0.62, 0.62, -D + 0.51, -D + 0.60, 1.15, 1.24, e=0.0), width=0.015))
    add("Cover", white, box(-hx - 0.012, hx + 0.012, -D + 0.54, y1 + 0.04, 1.40, 1.45, e=0.0))
    add("Control", white, chamfer(box(0.42, 1.30, -D + 0.20, -D + 0.80, C1 - 0.20, C1 + 0.012, e=0.0), width=0.02))
    add("Dial", c.t(H.GRAPHITE, 0.3, 0.7), lathe(FA, 0.66, C1 - 0.10, [(0.065, D - 0.21), (0.065, D - 0.16), (0.0, D - 0.16)], sides=10))
    add("Lit_Bulb", kit.flat(BULB, 0.95), lathe(Frame((1.02, -D + 0.52, C1 - 0.195), (0, 0, -1)), 0, 0, [(0.11, -0.01), (0.11, 0.035), (0.07, 0.085), (0.0, 0.09)], sides=10))

    # inside the freezer box: an ice tray
    add("Ice", c.t(ICE, 0.45, 0.95), chamfer(box(-1.05, -0.05, -D + 0.50, -D + 1.05, F0 - 0.01, F0 + 0.15, e=0.0), width=0.02))

    # the fridge door: pillowed steel; inside it a liner, three bins with rails, a butter box
    d0 = D - 0.006
    main = kit.rrect(0, (0.30 + SPLIT0) / 2, 2 * HW - 0.04, SPLIT0 - 0.30, 0.12, 3)
    add("Door", cream, pillow(main, d0, DD))
    add("Door_Liner", white, chamfer(prism(FA, kit.rrect(0, (C0 + C1) / 2, CW - 0.14, C1 - C0 - 0.16, 0.08, 2), D - 0.12, D + 0.01), width=0.02))
    for z in BINS:
        add("Door_Bin", white, box(-1.30, 1.30, -D + 0.10, -D + 0.46, z, z + 0.05, e=0.0))
        for sx in (-1, 1):
            add("Door_Bin", white, box(sx * 1.30 - 0.03, sx * 1.30 + 0.03, -D + 0.108, -D + 0.452, z + 0.01, z + 0.34, e=0.0))
        add("Door_Rail", chrome, v1.rod((-1.30, -D + 0.42, z + 0.30), (1.30, -D + 0.42, z + 0.30), 0.028, sides=6))
    add("Door_Butter", c.t(ICE, 0.50, 0.95), chamfer(box(-1.24, -0.30, -D + 0.10, -D + 0.42, 3.84, 4.18, e=0.0), width=0.03))
    add("Door_ButterKnob", chrome, box(-0.84, -0.70, -D + 0.41, -D + 0.46, 3.98, 4.04, e=0.0))
    # hinge barrels on the doors' right edge. They belong to the doors and stand clear of the body both shut and
    # open: the asset is trimmed of hidden faces in its open pose, so a barrel that the body buried only when the
    # door is open would come out holed when it is shut.
    for group, z in (("Door_Hinge", 0.42), ("Door_Hinge", 4.18), ("Freezer_Hinge", 5.26)):
        add(group, chrome, lathe(UP, HW + 0.015, -D - 0.08, [(0.0, z), (0.075, z), (0.075, z + 0.24), (0.0, z + 0.24)], sides=10))
    # its handle: a chrome rod on a plate, on the left
    add("Door_Handle", chrome, chamfer(box(-1.50, -1.20, -DD - 0.02, -DD + 0.02, 2.86, 4.02, e=0.0), width=0.015))
    for z in (3.00, 3.88):
        add("Door_Handle", chrome, lathe(FA, -1.35, z, [(0.06, DD + 0.008), (0.045, DD + 0.14), (0.0, DD + 0.14)], sides=8))
    add("Door_Handle", chrome, v1.rod((-1.35, -DD - 0.13, 2.86), (-1.35, -DD - 0.13, 4.02), 0.07, sides=10))
    # what is stuck to it: three magnets and a drawing under the heart
    px, pz, pw, ph, tilt = PAPER
    add("Door_Paper", c.t(H.WHITE, 0.6, 1.0), prism(FA, turned(px, pz, pw, ph, tilt), DD - 0.005, DD + 0.012))
    a = math.radians(tilt)
    mx, mz = px - (ph / 2 - 0.08) * math.sin(a), pz + (ph / 2 - 0.08) * math.cos(a)
    add("Door_Magnet", c.t(RED, 0.45, 0.95), chamfer(prism(FA, heart(mx, mz, 0.22), DD, DD + 0.045), width=0.012))
    add("Door_Magnet", c.t(YELLOW, 0.45, 0.95), chamfer(prism(FA, star(-0.55, 2.42, 0.16), DD - 0.005, DD + 0.04), width=0.012))
    add("Door_Magnet", c.t(BLUE, 0.45, 0.95), lathe(FA, 0.98, 2.30, [(0.12, DD - 0.005), (0.12, DD + 0.03), (0.08, DD + 0.05), (0.0, DD + 0.05)], sides=12))

    # the freezer door, its liner, its handle and the badge
    top = shoulders(HW - 0.02, SPLIT1, TOPZ - 0.06, 0.48, 0.10)
    add("Freezer", cream, pillow(top, d0, DD))
    add("Freezer_Liner", white, chamfer(prism(FA, kit.rrect(0, (F0 + F1) / 2, FW - 0.14, F1 - F0 - 0.14, 0.08, 2), D - 0.10, D + 0.01), width=0.02))
    for x in (-1.32, -0.76):
        add("Freezer_Handle", chrome, lathe(FA, x, 5.06, [(0.055, DD - 0.006), (0.042, DD + 0.13), (0.0, DD + 0.13)], sides=8))
    add("Freezer_Handle", chrome, v1.rod((-1.46, -DD - 0.125, 5.06), (-0.62, -DD - 0.125, 5.06), 0.065, sides=10))
    add("Freezer_Strip", chrome, chamfer(box(-1.57, 1.57, -DD - 0.03, -DD + 0.02, 4.71, 4.79, e=0.0), width=0.012))
    add("Freezer_Badge", chrome, chamfer(prism(FA, H.cutrect(0.62, 5.42, 1.10, 0.24, 0.10), DD - 0.005, DD + 0.035), width=0.012))
    add("Freezer_BadgeRed", c.t(RED, 0.45, 0.95), prism(FA, [(0.20, 5.38), (1.04, 5.38), (0.98, 5.46), (0.26, 5.46)], DD + 0.02, DD + 0.048))
    add("Freezer_Badge", chrome, chamfer(prism(FA, [(0.50, 5.52), (0.62, 5.60), (0.74, 5.52), (0.62, 5.72)], DD - 0.005, DD + 0.035), width=0.01))
    c.picture("colour", "Door_Paper", FA, px, pz, pw, ph, "drawing", depth=DD + 0.012, tol=0.01, cos=0.9, turn=tilt)
    return c.done()


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    body = H.part(p, "Body")
    front = y < -D + 0.03
    fridge = body & (np.abs(x) < CW / 2 + 0.02) & (z > C0 - 0.02) & (z < C1 + 0.02) & ~front
    freezer = body & (np.abs(x) < FW / 2 + 0.02) & (z > F0 - 0.02) & (z < F1 + 0.02) & ~front
    doors = H.part(p, "Door", "Freezer")
    enamel = (body & ~fridge & ~freezer) | doors
    liner = fridge | H.part(p, "Door_Liner", "Door_Bin", "Freezer_Liner", "Ledge", "Cover", "Control")

    # enamel: cream, a little warmer low down; the seal on the back of each door; one rust bloom at the door's foot
    p.vary(enamel, 0.025, 1.1, seed=3, warm=0.06)
    back = doors & p.facing((0, 1, 0), 0.8)                              # the seal: a grey band round each liner
    near = lambda w, z0, z1: (np.abs(x) < w / 2 + 0.13) & (z > z0 - 0.13) & (z < z1 + 0.13)
    seal = back & ((H.part(p, "Door") & near(CW, C0, C1)) | (H.part(p, "Freezer") & near(FW, F0, F1)))
    p.fill(seal, (0.50, 0.50, 0.52))
    rim = doors & ~back & (y > -DD + 0.05)                               # a door's edge falls into shadow where it meets the body
    if rim.any():
        k = np.clip((y[rim] + DD - 0.05) / (DD - D - 0.05), 0, 1)
        p.colour[rim] = p.colour[rim] * (1 - 0.42 * k)[:, None]
    gap = body & front & (np.abs(z - (SPLIT0 + SPLIT1) / 2) < 0.09)       # and the body between the two doors
    p.tint(gap, (0.50, 0.44, 0.34), 0.55)
    rust = doors & ~back & (((x + 1.36) / 0.22) ** 2 + ((z - 0.40) / 0.08) ** 2 + 0.7 * jp.noise(p.P, 0.05, 4) < 1.0)
    p.tint(rust, (0.62, 0.36, 0.16), 0.55)
    # the liner: clean white, a breath of blue towards the back
    p.vary(liner, 0.015, 0.8, seed=5)
    p.tint(fridge, (0.88, 0.93, 0.98), 0.18)
    # the freezer box: frost, thickest round its mouth and in the corners
    if freezer.any():
        P = p.P[freezer]
        edge = np.minimum(np.minimum(FW / 2 - np.abs(P[:, 0]), np.minimum(P[:, 2] - F0, F1 - P[:, 2])), 3.0)
        mouth = np.clip(1 - (P[:, 1] + D) / 0.7, 0, 1)
        n = jp.noise(P, 0.16, 6) * 0.6 + jp.noise(P, 0.05, 9) * 0.4
        frost = np.clip(0.25 + 0.9 * mouth + 0.5 * np.clip(1 - edge / 0.25, 0, 1) + 0.9 * (n - 0.5), 0, 1)
        base = np.array([0.66, 0.78, 0.90])
        col = base[None, :] * (1 - frost[:, None]) + np.array([0.97, 0.99, 1.0])[None, :] * frost[:, None]
        p.colour[freezer] = np.clip(col, 0, 1)
    ice = H.part(p, "Ice") & p.facing((0, 0, 1), 0.8)                    # the tray's cubes: two rows of five
    if ice.any():
        P = p.P[ice]
        u, v = (P[:, 0] + 1.05) / 0.2, (P[:, 1] + D - 0.50) / 0.275
        cell = (np.abs(u % 1.0 - 0.5) < 0.36) & (np.abs(v % 1.0 - 0.5) < 0.36)
        col = p.colour[ice]
        col[cell] = col[cell] * 0.25 + np.array([0.95, 0.98, 1.0]) * 0.75
        p.colour[ice] = col
    crisp = H.part(p, "Crisper")                                         # the salad drawer: a paler band where its rim is thick
    p.tint(crisp & (z > 1.26), (1.0, 1.0, 1.0), 0.45)
    chrome = H.part(p, "Shelf", "Door_Rail", "Door_Handle", "Freezer_Handle", "Freezer_Badge", "Freezer_Strip", "Door_Hinge", "Freezer_Hinge", "Door_ButterKnob")
    bright = H.part(p, "Door_Handle", "Freezer_Handle", "Freezer_Badge", "Freezer_Strip", "Door_Hinge", "Freezer_Hinge")
    if bright.any():                                                     # chrome is painted by what it mirrors: sky above, the room below
        n = p.N[bright]
        t = np.clip(0.50 + 0.55 * n[:, 2] - 0.20 * np.abs(n[:, 0]) + 0.12 * (-n[:, 1]), 0, 1)
        t = np.where(np.abs(n[:, 2] + 0.15) < 0.22, t * 0.55, t)          # the dark line of the horizon
        lo, hi = np.array([0.30, 0.33, 0.38]), np.array([0.97, 0.98, 1.0])
        p.colour[bright] = lo[None, :] + (hi - lo)[None, :] * t[:, None]
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.68, light=0.14, edge=0.12)
    p.edges(0.02, 0.30, mask=chrome)

    lit = H.lit(p)
    p.colour[lit] = p.base[lit]
    H.jobs(p, c, "lit")
    rest = ~lit
    p.spill(H.part(p, "Lit_Bulb"), (1.0, 0.86, 0.60), radius=3.6, amount=0.60, onto=rest & (fridge | H.part(p, "Shelf", "Ledge", "Cover", "Control", "Crisper", "Dial")), points=300)
