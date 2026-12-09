"""Fridge tier 3 (C77): the bullet fridge of the diner kitchen.

A tall round-topped 1950s fridge in the cooker's mint enamel: one big pillowed door with a
chrome pull and a cherry grip, three chrome speed lines across it, a chrome roundel with a
cherry star, a black-and-white checker kick over tapered chrome legs. Inside, a white liner lit
by one warm lamp, three wire shelves, a salad drawer under its cover, bins on the door with two
bottles of milk and a squeeze bottle, and a frosted freezer box with an ice tray at the top.

What matters, in order: the bullet silhouette in mint with its chrome lines and handle (what it
is, from across the room), the checker kick and the star (the diner), the inside the game uses.

The front is at -Y, the back flat against the wall at y = 0; 3.5 wide in the 4.0 slot, 2.85 deep
with its handle, 7.0 tall. The door hinges at its outer right edge (+x) and opens to 100 degrees.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, UP, Frame, box, chamfer, jp, kit, lathe, prism, rect, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "fridges", "fridge-tier-03-v1", "FRIDGE03", 7.0
MINT, LINER, BULB, CHERRY, ICE, CRISPER, MILK, MUSTARD = (H.X[i] for i in range(8))
HW, FOOT, TOPZ, RT = 1.75, 0.26, 7.00, 0.85                     # half the width, the legs, the top, the shoulders' radius
D, DD = 2.40, 2.70                                              # the body's front and the door's front, as depths towards -Y
DOOR0, KICK = 0.66, 0.565                                       # the door's bottom edge, the top of the checker kick
C0, C1, CW, CD = 0.74, 4.90, 3.00, 2.05                         # the fridge's inside: floor, roof, width, depth
F0, F1, FW, FD = 5.20, 6.05, 2.70, 1.90                         # the freezer box
SHELVES = (2.10, 3.05, 4.00)
COVER = 1.55                                                    # the top of the salad drawer's cover
BINS = (1.05, 2.30, 3.55)
LINES = (4.92, 5.08, 5.24)                                      # the chrome speed lines
BADGE = (0.0, 6.02)
HINGE_X = HW
MOVING = {"Door": dict(parts=["Door*"], at=(HINGE_X, -D, 0.0), axis=(0, 0, 1), open=95, range=(0, 100), note="the door; hinged on the right")}
ATTACH = {**{f"Shelf{i + 1}": dict(at=(0.0, -1.11, z + 0.035), yaw=0.0, note="on a wire shelf; 2.9 wide, 1.45 deep, 0.9 clear") for i, z in enumerate(SHELVES)},
          "Crisper": dict(at=(0.0, -1.11, COVER + 0.02), yaw=0.0, note="on the salad drawer's cover; 0.5 clear"),
          **{f"Door{i + 1}": dict(at=(-0.45, -2.12, z + 0.05), yaw=0.0, note="in the free left half of a bin of FRIDGE03_Door (given with the door shut; it moves with the door)") for i, z in enumerate(BINS)},
          "Freezer": dict(at=(0.3, -1.3, F0 + 0.02), yaw=0.0, note="on the freezer box's floor")}
WEIGHTS = {"Body": 0.95, "Door": 1.2, "Door_Liner": 0.7, "Door_LinerF": 0.6, "Door_Bin": 0.7, "Cover": 0.5, "Control": 0.7, "Crisper": 0.8, "Door_Badge": 1.6, "Door_Star": 1.6,
           "Shelf": 0.45, "Door_Rail": 0.5, "Legs": 0.4, "Ledge": 0.4, "Door_Line": 0.8, "Door_Milk": 0.9}
INFO = dict(tier=3, name="Bullet fridge", category="fridge", slot="4.0 x 2.9; 7.0 tall",
            notes="FRIDGE03_Door turns about the vertical axis at its right edge (0 to 100 degrees). Inside 3.0 wide, 2.05 deep; three shelves; the freezer box is behind the same door.")
VIEWS = [("front left", (-0.7, -1.0, 0.4)), ("front right", (0.8, -1.0, 0.3)), ("side", (1.0, -0.2, 0.25)), ("above", (-0.3, -0.7, 1.2))]


def shoulders(hw, z0, z1, rt, rb, n=16):
    """A front outline with small bottom corners and big round shoulders, counter-clockwise."""
    out = []
    for cx, cz, r, a0 in ((-hw + rb, z0 + rb, rb, 180), (hw - rb, z0 + rb, rb, 270), (hw - rt, z1 - rt, rt, 0), (-hw + rt, z1 - rt, rt, 90)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            out.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return out


def pillow(outline, d0, d1, lip=0.07, k=0.975):
    """A pressed-steel door: its front face a little smaller than its edge, so the rim rolls over."""
    k1 = 1 - (1 - k) * 0.35
    return kit.loft(FA, [(outline, d0), (outline, d1 - lip), (kit.scaled(outline, k1, 1 - (1 - k1) * 0.6), d1 - lip * 0.35), (kit.scaled(outline, k, 1 - (1 - k) * 0.6), d1)])


def star(cx, cy, r, n=5):
    return [(cx + (r if k % 2 == 0 else r * 0.46) * math.sin(math.pi * k / n), cy + (r if k % 2 == 0 else r * 0.46) * math.cos(math.pi * k / n)) for k in range(2 * n)][::-1]


def bottle(x, y, z, r=0.13, h=0.76):
    k = h / 0.76
    return lathe(UP, x, y, [(0.0, z), (r, z), (r, z + 0.40 * k), (0.06, z + 0.58 * k), (0.06, z + 0.68 * k), (0.078, z + 0.68 * k), (0.078, z + h), (0.0, z + h)], sides=10)


def make():
    c = H.Asset(MOD)
    add = c.add
    mint, white = c.t(MINT, 0.40, 0.90), c.t(LINER, 0.55, 0.98)
    chrome, cherry = c.t(H.STEEL, 0.45, 1.0), c.t(CHERRY, 0.45, 0.95)

    # the body: one enamel shell with a round top; the fridge and the freezer box are cut into its front
    body = c.body("Body", chamfer(prism(FA, shoulders(HW, FOOT, TOPZ, RT, 0.10), 0.0, D), width=0.04), mint, floor=white)
    body.pocket(FA, D, rect(0, (C0 + C1) / 2, CW, C1 - C0), depth=CD)
    body.pocket(FA, D, rect(0, (F0 + F1) / 2, FW, F1 - F0), depth=FD)
    for sx in (-1, 1):
        for y in (-D + 0.32, -0.32):
            add("Legs", chrome, lathe(UP, sx * (HW - 0.36), y, [(0.07, 0.0), (0.09, 0.03), (0.16, FOOT + 0.02)], sides=12))
    add("KickTrim", chrome, chamfer(box(-HW - 0.02, HW + 0.02, -D - 0.045, -D + 0.02, KICK, KICK + 0.065, e=0.0), width=0.015))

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
    add("Crisper", crisp, chamfer(box(-hx + 0.06, hx - 0.06, -D + 0.58, y1 - 0.02, C0 - 0.01, COVER - 0.09, e=0.0), width=0.03))
    add("Crisper", crisp, chamfer(box(-0.66, 0.66, -D + 0.51, -D + 0.60, 1.20, 1.30, e=0.0), width=0.015))
    add("Cover", white, box(-hx - 0.012, hx + 0.012, -D + 0.54, y1 + 0.04, COVER - 0.05, COVER, e=0.0))
    add("Control", white, chamfer(box(0.48, 1.36, -D + 0.20, -D + 0.80, C1 - 0.20, C1 + 0.012, e=0.0), width=0.02))
    add("Dial", cherry, lathe(FA, 0.72, C1 - 0.10, [(0.065, D - 0.21), (0.065, D - 0.16), (0.0, D - 0.16)], sides=10))
    add("Lit_Bulb", kit.flat(BULB, 0.95), lathe(Frame((1.08, -D + 0.52, C1 - 0.195), (0, 0, -1)), 0, 0, [(0.11, -0.01), (0.11, 0.035), (0.07, 0.085), (0.0, 0.09)], sides=10))

    # inside the freezer box: an ice tray
    add("Ice", c.t(ICE, 0.45, 0.95), chamfer(box(-1.05, -0.05, -D + 0.50, -D + 1.05, F0 - 0.01, F0 + 0.15, e=0.0), width=0.02))

    # the door: pillowed steel with a round top; inside it two liners, three bins with rails, bottles
    d0 = D - 0.006
    add("Door", mint, pillow(shoulders(HW - 0.02, DOOR0, TOPZ - 0.06, RT - 0.02, 0.12), d0, DD))
    add("Door_Liner", white, chamfer(prism(FA, kit.rrect(0, (C0 + C1) / 2, CW - 0.14, C1 - C0 - 0.16, 0.08, 2), D - 0.12, D + 0.01), width=0.02))
    add("Door_LinerF", white, chamfer(prism(FA, kit.rrect(0, (F0 + F1) / 2, FW - 0.14, F1 - F0 - 0.14, 0.08, 2), D - 0.10, D + 0.01), width=0.02))
    for z in BINS:
        add("Door_Bin", white, box(-1.33, 1.33, -D + 0.10, -D + 0.46, z, z + 0.05, e=0.0))
        for sx in (-1, 1):
            add("Door_Bin", white, box(sx * 1.33 - 0.03, sx * 1.33 + 0.03, -D + 0.108, -D + 0.452, z + 0.01, z + 0.34, e=0.0))
        add("Door_Rail", chrome, v1.rod((-1.33, -D + 0.42, z + 0.30), (1.33, -D + 0.42, z + 0.30), 0.028, sides=6))
    for x in (0.62, 0.98):
        add("Door_Milk", c.t(MILK, 0.55, 0.98), bottle(x, -D + 0.27, BINS[0] + 0.04))
    add("Door_Squeeze", c.t(MUSTARD, 0.45, 0.95), lathe(UP, 0.85, -D + 0.27, [(0.0, BINS[1] + 0.04), (0.11, BINS[1] + 0.04), (0.12, BINS[1] + 0.44), (0.07, BINS[1] + 0.52), (0.03, BINS[1] + 0.68), (0.0, BINS[1] + 0.68)], sides=10))
    for i in range(4):                                                   # four eggs in the top bin
        ex = 0.38 + i * 0.25
        add("Door_Egg", c.t(MILK, 0.60, 1.0), lathe(UP, ex, -D + 0.27, [(0.0, BINS[2] + 0.04), (0.07, BINS[2] + 0.06), (0.105, BINS[2] + 0.15), (0.085, BINS[2] + 0.26), (0.04, BINS[2] + 0.32), (0.0, BINS[2] + 0.33)], sides=10))
    # hinge barrels on the door's right edge: they belong to the door and stand clear of the body shut and open
    for z in (0.84, 6.00):
        add("Door_Hinge", chrome, lathe(UP, HW + 0.015, -D - 0.08, [(0.0, z), (0.075, z), (0.075, z + 0.26), (0.0, z + 0.26)], sides=10))
    # its pull: a chrome bar on a plate, on the left, with a cherry grip
    hx_ = -1.38
    add("Door_Handle", chrome, chamfer(box(hx_ - 0.17, hx_ + 0.17, -DD - 0.02, -DD + 0.02, 3.18, 4.62, e=0.0), width=0.015))
    for z in (3.36, 4.44):
        add("Door_Handle", chrome, lathe(FA, hx_, z, [(0.07, DD + 0.008), (0.052, DD + 0.10), (0.0, DD + 0.10)], sides=10))
    add("Door_Handle", chrome, v1.rod((hx_, -DD - 0.088, 3.20), (hx_, -DD - 0.088, 4.60), 0.046, sides=10))
    add("Door_Grip", cherry, v1.rod((hx_, -DD - 0.088, 3.55), (hx_, -DD - 0.088, 4.25), 0.061, sides=12))
    # three chrome speed lines, and a chrome roundel with a cherry star in the round of the top
    for i, z in enumerate(LINES):
        add("Door_Line", chrome, chamfer(box(-1.60 + 0.16 * i, 1.60, -DD - 0.028, -DD + 0.02, z - 0.048, z + 0.048, e=0.0), width=0.012))
    bx, bz = BADGE
    add("Door_Badge", chrome, lathe(FA, bx, bz, [(0.36, DD - 0.005), (0.36, DD + 0.03), (0.31, DD + 0.05), (0.0, DD + 0.05)], sides=32))
    add("Door_Star", cherry, chamfer(prism(FA, star(bx, bz, 0.25), DD + 0.04, DD + 0.075), width=0.01))
    return c.done()


def mirror(p, mask):
    """Chrome, painted by what it mirrors: the sky above, the room below, a dark horizon between."""
    if not mask.any():
        return
    n = p.N[mask]
    t = np.clip(0.50 + 0.55 * n[:, 2] - 0.20 * np.abs(n[:, 0]) + 0.12 * (-n[:, 1]), 0, 1)
    t = np.where(np.abs(n[:, 2] + 0.15) < 0.22, t * 0.55, t)
    lo, hi = np.array([0.30, 0.33, 0.38]), np.array([0.97, 0.98, 1.0])
    p.colour[mask] = lo[None, :] + (hi - lo)[None, :] * t[:, None]


def band(p, mask, z0, z1):
    """A flat upright chrome plate: sky in its upper half, a dark horizon, the floor's glow below."""
    if not mask.any():
        return
    v = np.clip((p.P[mask][:, 2] - z0) / (z1 - z0), 0, 1)
    t = np.where(v > 0.52, 0.72 + 0.28 * (v - 0.52) / 0.48, np.where(v > 0.40, 0.18 + 0.54 * (v - 0.40) / 0.12, 0.62 - 0.44 * v / 0.40))
    lo, hi = np.array([0.30, 0.33, 0.38]), np.array([0.97, 0.98, 1.0])
    p.colour[mask] = lo[None, :] + (hi - lo)[None, :] * t[:, None]


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    fwd = p.facing((0, -1, 0), 0.8)
    body = H.part(p, "Body")
    front = y < -D + 0.03
    fridge = body & (np.abs(x) < CW / 2 + 0.02) & (z > C0 - 0.02) & (z < C1 + 0.02) & ~front
    freezer = body & (np.abs(x) < FW / 2 + 0.02) & (z > F0 - 0.02) & (z < F1 + 0.02) & ~front
    door = H.part(p, "Door")
    enamel = (body & ~fridge & ~freezer) | door
    liner = fridge | H.part(p, "Door_Liner", "Door_LinerF", "Door_Bin", "Ledge", "Cover", "Control")

    # enamel: mint, even and clean; the seal on the back of the door
    p.vary(enamel, 0.02, 1.1, seed=3)
    back = door & p.facing((0, 1, 0), 0.8)
    near = lambda w, z0, z1: (np.abs(x) < w / 2 + 0.13) & (z > z0 - 0.13) & (z < z1 + 0.13)
    p.fill(back & (near(CW, C0, C1) | near(FW, F0, F1)), (0.50, 0.50, 0.52))
    rim = door & ~back & (y > -DD + 0.05)                                # the door's edge falls into shadow where it meets the body
    if rim.any():
        k = np.clip((y[rim] + DD - 0.05) / (DD - D - 0.05), 0, 1)
        p.colour[rim] = p.colour[rim] * (1 - 0.42 * k)[:, None]
    # the kick: black and white checker, two rows, under the chrome strip
    kick = body & front & fwd & (z < KICK + 0.03)
    if kick.any():
        P = p.P[kick]
        i, j = np.floor((P[:, 0] + HW) / (2 * HW / 24)), np.floor((P[:, 2] - (KICK - 0.30)) / 0.15)
        p.colour[kick] = np.where(((i + j) % 2 == 0)[:, None], np.array([0.09, 0.09, 0.10]), np.array([0.96, 0.96, 0.93]))
    p.tint(body & front & (z > KICK + 0.06) & (z < DOOR0 + 0.05), (0.30, 0.42, 0.40), 0.5)       # the gap under the door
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
    p.tint(H.part(p, "Crisper") & (z > COVER - 0.24), (1.0, 1.0, 1.0), 0.45)
    # bottles: milk with a cherry cap, mustard with a cherry spout
    p.fill(H.part(p, "Door_Milk") & (z > BINS[0] + 0.04 + 0.675), (0.82, 0.10, 0.16))
    p.fill(H.part(p, "Door_Squeeze") & (z > BINS[1] + 0.54), (0.82, 0.10, 0.16))
    # chrome, by what it mirrors
    bright = H.part(p, "Door_Handle", "Door_Badge", "Door_Line", "Door_Hinge", "Legs", "KickTrim")
    chrome = bright | H.part(p, "Shelf", "Door_Rail")
    mirror(p, bright)
    for zc in LINES:
        band(p, H.part(p, "Door_Line") & fwd & (np.abs(z - zc) < 0.055), zc - 0.048, zc + 0.048)
    band(p, H.part(p, "KickTrim") & fwd, KICK, KICK + 0.065)
    band(p, H.part(p, "Door_Badge") & fwd, BADGE[1] - 0.36, BADGE[1] + 0.36)
    band(p, H.part(p, "Door_Handle") & fwd & (y > -DD - 0.03), 3.18, 4.62)
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.68, light=0.14, edge=0.12)
    p.edges(0.02, 0.30, mask=chrome)

    lit = H.lit(p)
    p.colour[lit] = p.base[lit]
    H.jobs(p, c, "lit")
    rest = ~lit
    p.spill(H.part(p, "Lit_Bulb"), (1.0, 0.86, 0.60), radius=3.8, amount=0.60, onto=rest & (fridge | H.part(p, "Shelf", "Ledge", "Cover", "Control", "Crisper", "Dial")), points=300)
