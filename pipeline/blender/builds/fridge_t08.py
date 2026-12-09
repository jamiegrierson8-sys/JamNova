"""Fridge tier 8 (C77): the column fridge of the penthouse kitchen.

A walnut column under a cap of black marble. Its door is one sheet of bronze glass in a polished
gold frame, with a tall gold blade for a handle; through the glass the inside shows, lit: a wall of
back-lit amber onyx, three glass shelves edged with gold, two drawers, gold wire bins on the door.
At the foot, behind a door of fluted walnut, a champagne cellar: five bottles lying neck-out in a
gold cradle under a glass shelf, a crystal box of ice.

What matters, in order: the glowing amber column behind bronze glass in a gold frame (what it is,
and the tier: a fridge shown off, not hidden), the marble cap and the fluted foot (the kitchen it
belongs to), the inside that the game uses.

The front is at -Y, the back flat against the wall at y = 0; 3.8 wide in the 4.0 slot (the cap
3.9), 2.82 deep with its handle, 7.9 tall. Both doors hinge at their right edge (+x) and open to
100 degrees. The glass is its own see-through mesh on the same hinge as the door's frame.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, UP, box, chamfer, jp, kit, lathe, prism, rect, v1
import counter_t08 as K8
from counter_t08 import MARBLE, WALNUT, GOLD, BRONZE, BLK, LIGHT, CREAM, CAVITY, BOTTLE, AMBER, PETAL, fluted

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "fridges", "fridge-tier-08-v1", "FRIDGE08", 7.9
GLASS = 0.55
HW, TOPZ = 1.84, 7.56
D, DD = 2.44, 2.60                                              # the carcass's front and the doors' face, as depths towards -Y
SPLIT0, SPLIT1 = 2.40, 2.46                                     # the gap between the doors
DTOP = 7.50                                                     # the top of the glass door
C0, C1, CW, CD = 2.70, 7.25, 3.20, 2.05                         # the fridge's inside: floor, roof, width, depth
F0, F1, FD = 0.62, 2.22, 2.00                                   # the cellar's inside
COVER = 3.50                                                    # the top of the glass over the drawers
SHELVES = (4.45, 5.40, 6.35)
BINS = (3.75, 4.85, 5.95)
PLATE = 1.40                                                    # the cellar's glass shelf
WIN = (0.0, (SPLIT1 + DTOP) / 2, 3.00, DTOP - SPLIT1 - 0.64)    # the glass: middle, width, height
HINGE = (HW - 0.02, -D, 0.0)
CHAMP = (-1.16, -0.58, 0.0, 0.58, 1.16)
MOVING = {"Door": dict(parts=["Door*"], at=HINGE, axis=(0, 0, 1), open=95, range=(0, 100), note="the fridge door's gold frame, handle and bins; hinged on the right"),
          "DoorGlass": dict(parts=["Pane*"], at=HINGE, axis=(0, 0, 1), open=95, range=(0, 100), glass=True, note="the fridge door's bronze glass: it turns with FRIDGE08_Door (same hinge)"),
          "Freezer": dict(parts=["Freezer*"], at=HINGE, axis=(0, 0, 1), open=95, range=(0, 100), note="the champagne cellar's door (the lower one); hinged on the right")}
ATTACH = {**{f"Shelf{i + 1}": dict(at=(0.0, -1.16, z + 0.012), yaw=0.0, note="on a glass shelf; 3.1 wide, 1.5 deep, 0.9 clear") for i, z in enumerate(SHELVES)},
          "Crisper": dict(at=(0.0, -1.16, COVER + 0.012), yaw=0.0, note="on the glass over the drawers; 0.9 clear"),
          **{f"Door{i + 1}": dict(at=(0.0, -2.16, z + 0.05), yaw=0.0, note="in a gold bin of FRIDGE08_Door (given with the door shut; it moves with the door)") for i, z in enumerate(BINS)},
          "Freezer": dict(at=(0.55, -1.3, PLATE + 0.012), yaw=0.0, note="on the cellar's glass shelf, right of the ice; 0.8 clear")}
WEIGHTS = {"Body": 0.8, "Door_GoldFrame": 1.2, "Pane": 0.8, "Freezer_WalFlute": 1.3, "Door_Liner": 0.4, "Freezer_Liner": 0.4, "Door_GoldBin": 0.45, "Shelf": 0.4, "Cover": 0.4,
           "Crisper": 0.7, "Bottle": 0.5, "WalFluteSide": 0.75, "BottleLabel": 0.5, "GoldFoil": 0.5, "Cold_Plate": 0.35, "MarbCap": 1.0, "Plinth": 0.3, "GoldLedge": 0.3, "Ice*": 0.5, "GoldCradle": 0.3}
INFO = dict(tier=8, name="Bronze-glass column fridge", category="fridge", slot="4.0 x 2.9; 7.9 tall",
            notes="FRIDGE08_Door (the gold frame, upper) and FRIDGE08_DoorGlass (its see-through bronze pane) turn together about the vertical axis at their right edge "
                  "(0 to 100 degrees): move the pane with the door. FRIDGE08_Freezer (lower, fluted walnut) is the champagne cellar's door, hinged the same way. "
                  "Inside 3.2 wide, 2.05 deep; three glass shelves and the glass over the drawers.")
VIEWS = [("front left", (-0.7, -1.0, 0.35)), ("front right", (0.8, -1.0, 0.3)), ("side", (-1.0, -0.25, 0.25)), ("above", (-0.3, -0.7, 1.2))]


def flutedx(y0, y1, z0, z1, xb, xv, xc, n=15):
    """A reeded panel on a side, from y0 to y1: ribs standing from `xv` to `xc`, its back at `xb`."""
    w = (y1 - y0) / n
    xs = xc + (xv - xc) * 0.22
    run = []
    for i in range(n):
        a = y0 + i * w
        run += [(xv, a), (xs, a + 0.20 * w), (xc, a + 0.50 * w), (xs, a + 0.80 * w)]
    run.append((xv, y1))
    pts = [(xb, y1)] + run[::-1] + [(xb, y0)] if xc > xb else [(xb, y0)] + run + [(xb, y1)]
    return prism(UP, pts, z0, z1)


def make():
    c = H.Asset(MOD)
    add = c.add
    marble_, walnut, gold_ = c.t(MARBLE, 0.35, 0.80), c.t(WALNUT, 0.40, 0.92), c.t(GOLD, 0.45, 0.95)
    dark, blk, light = c.t(WALNUT, 0.20, 0.60), c.t(BLK, 0.30, 0.70), kit.flat(LIGHT, 0.85)
    liner, crystal, green = c.t(CREAM, 0.60, 0.98), c.t(PETAL, 0.55, 0.98), c.t(BOTTLE, 0.35, 0.85)
    bronze, cav = c.t(BRONZE, 0.30, 0.75), c.t(CAVITY, 0.30, 0.75)
    hx = CW / 2

    # the column: a walnut carcass on a recessed plinth with a line of light; the fridge and the cellar are cut into its front
    add("Plinth", blk, box(-HW + 0.05, HW - 0.05, -2.28, -0.05, 0.0, 0.40, e=0.0))
    add("LitKick", light, box(-HW + 0.07, HW - 0.07, -2.312, -2.27, 0.30, 0.372, e=0.0))
    body = c.body("Body", chamfer(box(-HW, HW, -D, 0.0, 0.38, TOPZ, e=0.0), width=0.02), dark, floor=liner)
    body.pocket(FA, D, rect(0, (C0 + C1) / 2, CW, C1 - C0), depth=CD)
    body.pocket(FA, D, rect(0, (F0 + F1) / 2, CW, F1 - F0), depth=FD)
    # the cap: a slab of black marble on a gold line
    add("GoldBand", gold_, box(-HW - 0.085, HW + 0.085, -2.63, -0.02, TOPZ - 0.03, TOPZ + 0.052, e=0.0))
    add("MarbCap", marble_, chamfer(box(-HW - 0.11, HW + 0.11, -2.66, 0.0, TOPZ + 0.04, HEIGHT, e=0.0), width=0.03))
    for sx in (-1, 1):                                              # the column's sides: reeded from plinth to cap
        add("WalFluteSide", walnut, flutedx(-D + 0.02, -0.012, 0.40, TOPZ - 0.015, sx * (HW - 0.03), sx * (HW + 0.012), sx * (HW + 0.062)))

    # inside the fridge: glass shelves edged with gold on gold ledges, two drawers under a glass cover, a strip of light down each side
    y0, y1 = -D + 0.50, -D + CD - 0.02
    for z in SHELVES + (COVER,):
        name = "Cover" if z == COVER else "Shelf"
        for sx in (-1, 1):
            add("GoldLedge", gold_, box(sx * hx - 0.06, sx * hx + 0.012, y0 + 0.04, y1, z - 0.11, z - 0.04, e=0.0))
        add(name, crystal, box(-hx + 0.015, hx - 0.015, y0, y1 + 0.03, z - 0.05, z, e=0.0))
        add("GoldTrim", gold_, box(-hx + 0.03, hx - 0.03, y0 - 0.04, y0 + 0.02, z - 0.085, z + 0.014, e=0.0))
    for sx in (-1, 1):
        add("Crisper", crystal, chamfer(box(sx * 0.80 - 0.76, sx * 0.80 + 0.76, y0 + 0.02, y1 - 0.02, C0 - 0.01, COVER - 0.10, e=0.0), width=0.03))
        add("GoldGrip", gold_, v1.rod((sx * 0.80 - 0.46, y0 - 0.07, COVER - 0.30), (sx * 0.80 + 0.46, y0 - 0.07, COVER - 0.30), 0.035, sides=8))
        for gx in (-0.36, 0.36):
            add("GoldGrip", gold_, lathe(FA, sx * 0.80 + gx, COVER - 0.30, [(0.05, -y0 - 0.02), (0.05, -y0 + 0.03), (0.028, -y0 + 0.045), (0.028, -y0 + 0.075)], sides=8))
        add("Lit_Strip", light, box(sx * hx - 0.04, sx * hx + 0.012, -D + 0.20, -D + 0.29, C0 + 0.10, C1 - 0.10, e=0.0))
    add("Lit_Onyx", kit.flat(AMBER, 0.9), box(-hx + 0.05, hx - 0.05, -D + CD - 0.035, -D + CD + 0.012, C0 + 0.05, C1 - 0.05, e=0.0))

    # the cellar: a glass shelf; under it five bottles lying neck-out in a gold cradle; on it a crystal box of ice
    add("Cold_Plate", crystal, box(-hx - 0.012, hx + 0.012, -D + 0.40, -D + FD + 0.012, PLATE - 0.05, PLATE, e=0.0))
    add("GoldTrim", gold_, box(-hx + 0.03, hx - 0.03, -D + 0.36, -D + 0.42, PLATE - 0.085, PLATE + 0.014, e=0.0))
    zc = F0 + 0.31
    for yy in (-D + 0.62, -D + 1.50):
        add("GoldCradle", gold_, box(-hx - 0.012, hx + 0.012, yy - 0.04, yy + 0.04, F0 - 0.012, zc - 0.13, e=0.0))
    for bx in CHAMP:
        add("Bottle", green, lathe(FA, bx, zc, [(0.0, D - 1.90), (0.12, D - 1.92), (0.20, D - 1.92), (0.215, D - 1.86), (0.215, D - 1.10), (0.20, D - 0.96), (0.155, D - 0.82), (0.10, D - 0.70), (0.08, D - 0.60), (0.075, D - 0.42), (0.0, D - 0.42)], sides=14))
        add("GoldFoil", gold_, lathe(FA, bx, zc, [(0.115, D - 0.76), (0.092, D - 0.66), (0.088, D - 0.44), (0.105, D - 0.42), (0.11, D - 0.37), (0.085, D - 0.33), (0.0, D - 0.32)], sides=14))
        add("BottleLabel", c.t(CREAM, 0.6, 0.98), lathe(FA, bx, zc, [(0.20, D - 1.63), (0.225, D - 1.62), (0.225, D - 1.22), (0.20, D - 1.21)], sides=14))
    add("Lit_Cellar", light, box(-hx + 0.10, hx - 0.10, -D + 0.14, -D + 0.22, F1 - 0.035, F1 + 0.012, e=0.0))
    add("IceBox", crystal, chamfer(box(-1.30, -0.30, -D + 0.62, -D + 1.42, PLATE - 0.01, PLATE + 0.26, e=0.0), width=0.03))
    for i in range(8):
        cx_, cy_ = -1.12 + 0.215 * (i % 4) + 0.03 * (i // 4), -D + 0.82 + 0.38 * (i // 4)
        add("IceCube", c.t(PETAL, 0.75, 1.0), chamfer(box(cx_ - 0.085, cx_ + 0.085, cy_ - 0.085, cy_ + 0.085, PLATE + 0.20, PLATE + 0.36, e=0.0), width=0.025))
    add("GoldTongs", gold_, v1.rod((-0.95, -D + 0.70, PLATE + 0.38), (-0.45, -D + 1.30, PLATE + 0.40), 0.022, sides=6))

    # the fridge door: a gold frame round one sheet of bronze glass (a see-through mesh of its own); a gold blade for a handle
    d0 = D - 0.006
    wx, wz, ww, wh = WIN
    outer = kit.rrect(0, (SPLIT1 + DTOP) / 2, 2 * HW - 0.04, DTOP - SPLIT1, 0.05, 3)
    add("Door_GoldFrame", gold_, H.ring(FA, outer, kit.rrect(wx, wz, ww, wh, 0.05, 3), d0, DD))
    add("Pane", bronze, prism(FA, kit.rrect(wx, wz, ww + 0.03, wh + 0.03, 0.05, 3), D + 0.05, D + 0.10))
    add("Door_Liner", c.t(BLK, 0.35, 0.75), H.ring(FA, kit.rrect(0, (C0 + C1) / 2, CW - 0.10, C1 - C0 - 0.10, 0.06, 3), kit.rrect(0, (C0 + C1) / 2, CW - 0.30, C1 - C0 - 0.30, 0.04, 3), D - 0.12, D + 0.01))
    for z in BINS:                                                   # the bins: a glass floor in a gold wire rail
        add("Door_Bin", crystal, box(-1.46, 1.46, -D + 0.09, -D + 0.46, z, z + 0.04, e=0.0))
        for sx in (-1, 1):
            add("Door_GoldBin", gold_, box(sx * 1.43 - 0.03, sx * 1.43 + 0.03, -D + 0.10, -D + 0.452, z + 0.01, z + 0.30, e=0.0))
        for zz in (z + 0.14, z + 0.28):
            add("Door_GoldBin", gold_, v1.rod((-1.44, -D + 0.45, zz), (1.44, -D + 0.45, zz), 0.022, sides=6))
        for k in range(9):                                           # a gallery of fine gold pickets
            add("Door_GoldBin", gold_, v1.rod((-1.20 + 0.30 * k, -D + 0.45, z + 0.02), (-1.20 + 0.30 * k, -D + 0.45, z + 0.28), 0.014, sides=5))
    add("Door_GoldBlade", gold_, chamfer(box(-1.70, -1.63, -DD - 0.22, -DD + 0.012, 3.35, 6.60, e=0.0), width=0.02))

    # the cellar's door: fluted walnut, a gold line under it and over it, a gold bar
    add("Freezer_WalFlute", walnut, fluted(-HW + 0.02, HW - 0.02, 0.44, SPLIT0, -d0, -DD + 0.06, -DD, pitch=(2 * HW - 0.04) / 22))
    for z in (0.50, SPLIT0 - 0.06):
        add("Freezer_GoldLine", gold_, box(-HW + 0.008, HW - 0.008, -DD - 0.014, -d0 - 0.012, z - 0.03, z + 0.03, e=0.0))
    add("Freezer_Liner", cav, chamfer(prism(FA, kit.rrect(0, (F0 + F1) / 2, CW - 0.14, F1 - F0 - 0.14, 0.08, 2), D - 0.10, D + 0.01), width=0.02))
    add("Freezer_GoldHandle", gold_, chamfer(box(-1.30, 1.30, -DD - 0.19, -DD - 0.13, 2.04, 2.10, e=0.0), width=0.012),
        *[box(px - 0.03, px + 0.03, -DD - 0.15, -DD + 0.02, 2.052, 2.088, e=0.0) for px in (-1.05, 1.05)])
    return c.done()


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    body = H.part(p, "Body")
    front = y < -D + 0.03
    fridge = body & (np.abs(x) < CW / 2 + 0.02) & (z > C0 - 0.02) & (z < C1 + 0.02) & ~front
    cellar = body & (np.abs(x) < CW / 2 + 0.02) & (z > F0 - 0.02) & (z < F1 + 0.02) & ~front

    # walnut outside, the grain upright; the cellar's door reeded; the marble cap
    K8.walnut(p, (body & ~fridge & ~cellar) | H.part(p, "Freezer_WalFlute", "WalFluteSide"))
    K8.flutes(p, H.part(p, "WalFluteSide") & (np.abs(p.N[..., 0]) > 0.2), y, -D + 0.02, (D - 0.032) / 15)
    p.fill(H.part(p, "BottleLabel"), (0.93, 0.90, 0.80))
    K8.gold(p, H.part(p, "BottleLabel") & (np.abs(y + 1.02) < 0.05))
    K8.flutes(p, H.part(p, "Freezer_WalFlute") & p.facing((0, -1, 0), 0.2), x, -HW + 0.02, (2 * HW - 0.04) / 22)
    p.tint(body & front & (np.abs(z - (SPLIT0 + SPLIT1) / 2) < 0.08), (0.10, 0.07, 0.05), 0.75)
    K8.marble(p, H.part(p, "MarbCap"), seed=3.3)
    # the fridge's inside: warm white; the cellar's: dark, so the gold and the foil stand out
    p.vary(fridge, 0.012, 0.8, seed=5)
    p.fill(cellar, (0.13, 0.11, 0.10))
    # glass: shelves pale with a bright front edge; the drawers frosted; ice
    edge = H.part(p, "Shelf", "Cover", "Cold_Plate") & (y < -D + 0.56)
    p.tint(H.part(p, "Shelf", "Cover", "Cold_Plate", "Door_Bin"), (0.80, 0.90, 0.92), 0.25)
    p.fill(edge, (0.93, 0.98, 0.97), 0.6)
    frosted = H.part(p, "Crisper", "IceBox")
    p.vary(frosted, 0.03, 0.5, seed=8)
    p.tint(frosted, (0.82, 0.90, 0.95), 0.25)
    p.tint(H.part(p, "Crisper") & (z > COVER - 0.20), (1.0, 1.0, 1.0), 0.5)
    K8.gloss(p, H.part(p, "IceCube"), 0.2, 4.0)
    # the bronze glass: a tint, with two bands of the room's light across it
    pane = H.part(p, "Pane")
    if pane.any():
        P = p.P[pane]
        t = P[:, 0] + 0.75 * (P[:, 2] - 5.0)
        band = np.clip(1 - np.abs(t + 0.6) / 0.30, 0, 1) * 0.30 + np.clip(1 - np.abs(t + 1.25) / 0.09, 0, 1) * 0.22
        col = np.array([0.34, 0.22, 0.12])[None, :] + band[:, None] * np.array([1.0, 0.90, 0.74])[None, :]
        p.colour[pane] = np.clip(col, 0, 1)
    # bottles; gold
    K8.gloss(p, H.part(p, "Bottle"), 0.40, 10.0)
    K8.gold(p, H.part(p, "Gold*", "Door_Gold*", "Freezer_Gold*"))
    K8.gloss(p, H.part(p, "GoldFoil", "Door_GoldBlade"), 0.30, 14.0)
    H.jobs(p, c, "colour")

    K8.shade8(p, occlusion=0.55)
    p.edges(0.016, 0.26, mask=H.part(p, "Gold*", "Door_Gold*", "Freezer_Gold*"))

    lit = H.part(p, "Lit*")
    onyx = H.part(p, "Lit_Onyx")
    K8.glow(p, lit & ~onyx)
    if onyx.any():                                                    # amber onyx with the light behind it: brightest at the middle, veined
        P = p.P[onyx]
        d = np.hypot(P[:, 0] / 1.9, (P[:, 2] - (C0 + C1) / 2) / 2.9)
        t = 0.55 * P[:, 0] + 0.85 * P[:, 2] + 0.30 * np.sin(1.7 * P[:, 2] + 1.3 * P[:, 0])
        f = (t % 0.95) - 0.475
        vein = np.clip(1 - np.abs(f) / 0.06, 0, 1) * 0.20 + np.clip(1 - np.abs(f + 0.2) / 0.02, 0, 1) * 0.12
        cloud = 0.06 * np.sin(2.3 * P[:, 0] + 1.1 * P[:, 2]) * np.sin(1.9 * P[:, 2] - 0.7 * P[:, 0])
        k = np.clip(d, 0, 1)[:, None] ** 1.5
        col = np.array([1.0, 0.94, 0.72])[None, :] * (1 - k) + np.array([0.98, 0.64, 0.24])[None, :] * k
        col = col * (1 + cloud)[:, None] - vein[:, None] * np.array([0.08, 0.26, 0.30])[None, :]
        p.colour[onyx] = np.clip(col, 0, 1)
    rest = ~lit
    inside = fridge | H.part(p, "Shelf", "Cover", "Crisper", "GoldLedge", "GoldTrim", "GoldGrip")
    p.spill(H.part(p, "Lit_Strip"), (1.0, 0.88, 0.64), radius=1.9, amount=0.45, onto=rest & inside, points=400)
    p.spill(onyx, (1.0, 0.74, 0.36), radius=1.1, amount=0.35, onto=rest & inside, points=400)
    p.spill(H.part(p, "Lit_Cellar"), (1.0, 0.80, 0.48), radius=1.7, amount=0.60, onto=rest & (cellar | H.part(p, "Bottle", "BottleLabel", "GoldFoil", "GoldCradle", "Cold_Plate", "IceBox", "IceCube", "GoldTongs")), points=300)
    p.spill(H.part(p, "LitKick"), (1.0, 0.80, 0.48), radius=0.40, amount=0.45, onto=rest & H.part(p, "Plinth", "Body", "Freezer_WalFlute"), points=300)
