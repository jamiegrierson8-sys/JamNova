"""Oven tier 8 (C77): the double oven tower of the penthouse kitchen.

Two glazed ovens, one above the other, each a gold frame round bronze glass with a fire-lit inside
showing through. The lower one stands under the black marble worktop, behind a real door; over it
a gold-framed induction hob is let into the marble. Behind the hob the marble climbs the wall to a
block of the same stone that carries the second oven at eye level, stood on two gold posts, with a
line of light under it that falls on the hob. A gold line crowns it at 7.05.

What matters, in order: two glowing windows in black and gold, one over the other (what it is, from
across the room: a tower, not a cooker), the marble and the posts (the silhouette, and the tier),
the door that really opens onto a lit cavity with a gold rack (the game's use of it).

The front is at -Y, the back flat against the wall at y = 0; it fills the 4.0 slot (3.96 wide) so
the marble runs on from the units either side. The hob is level with the worktops at 3.20.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, UP, box, chamfer, jp, kit, lathe, prism, rect, v1
import counter_t08 as K8
from counter_t08 import MARBLE, WALNUT, GOLD, BRONZE, BLK, LIGHT, CAVITY, DISPLAY, fluted, nose

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "ovens", "oven-tier-08-v1", "OVEN08", 7.05
HW, TOP, UNDER = 1.98, 3.20, 2.96
FACE, FRONT = -2.50, -2.57                                      # the carcass's front, the control strip's front
BACK = -2.29                                                    # where the top's front piece begins
C0, C1, CW, CD = 0.98, 2.46, 3.0, 2.20                          # the cavity: floor, roof, width, depth from the carcass front
D0, D1 = -FACE - 0.006, -FACE + 0.09                            # the door: its back and its face, as depths towards -Y
DOOR = (1.68, 3.90, 1.60)                                       # the door: its middle's height, its width, its height
HINGE = (0.0, -2.54, 0.88)
RACK = 1.50
ZONES = [(-0.80, -1.72, 0.42), (0.80, -1.72, 0.34), (-0.80, -0.88, 0.34), (0.80, -0.88, 0.42)]
HOB = (0.0, -1.30, 3.24, 1.80)                                  # the glass: middle, width, depth
T0, T1, TY = 4.50, 7.00, -1.02                                  # the upper block: its underside, its top, its front
UP_ = (5.80, 3.22, 1.36)                                        # the upper oven's glass: its middle's height, its width, its height
PANEL = (2.54, 2.905)
MOVING = {"Door": dict(parts=["Door*"], at=HINGE, axis=(1, 0, 0), open=84, range=(0, 84), note="the lower oven's door: drops forward and down")}
ATTACH = {"Tray": dict(at=(0.0, FACE + 1.15, RACK + 0.03), yaw=0.0, note="a tray's middle, on the rack of the lower oven"),
          "Food": dict(at=(0.0, FACE + 1.15, RACK + 0.06), yaw=0.0, note="food standing on the rack"),
          **{f"Pan{i + 1}": dict(at=(x, y, TOP + 0.03), yaw=0.0, note="on a cooking zone of the hob") for i, (x, y, r) in enumerate(ZONES)}}
WEIGHTS = {"Body": 0.5, "Door_Pane": 1.4, "Door_GoldFrame": 1.0, "Panel": 1.4, "Lit_Display": 2.0, "Hob": 1.3, "MarbTop": 1.2, "MarbTopNose": 1.2, "WalDrawer": 1.0, "MarbSplash": 0.9,
           "SplashBack": 0.12, "MarbTower": 0.9, "Upper_Pane": 1.4, "GoldGrille": 0.3, "Jar*": 0.6, "Oil*": 0.6, "GoldLid": 0.5, "Rack": 0.4, "Runners": 0.4, "Plinth": 0.25, "Door_Liner": 0.5}
INFO = dict(tier=8, name="Double oven tower", category="oven", slot="4.0 x 2.6; hob at 3.20; the upper oven's block from 4.50 to 7.05",
            notes="OVEN08_Door (the lower oven) turns about the x axis at its bottom edge (0 to 84 degrees). The cavity is 3.0 wide, 2.2 deep, 1.48 high. "
                  "Four cooking zones on the hob; the two at the back lie under the upper block (1.3 clear). The upper oven does not open.")
VIEWS = [("front left", (-0.7, -1.0, 0.45)), ("front right", (0.8, -1.0, 0.3)), ("above", (-0.2, -0.6, 1.3)), ("side", (1.0, -0.15, 0.3))]


def gbar(x0, x1, y, z, t=0.06):
    """A gold bar handle, level, standing off a front at depth y on two posts."""
    return [chamfer(box(x0, x1, y - 0.19, y - 0.19 + t, z - t / 2, z + t / 2, e=0.0), width=0.012)] + \
           [box(px - 0.03, px + 0.03, y - 0.15, y + 0.01, z - 0.018, z + 0.018, e=0.0) for px in (x0 + 0.22, x1 - 0.22)]


def make():
    c = H.Asset(MOD)
    add = c.add
    marble_, walnut, gold_ = c.t(MARBLE, 0.35, 0.80), c.t(WALNUT, 0.40, 0.92), c.t(GOLD, 0.45, 0.95)
    dark, blk, light = c.t(WALNUT, 0.12, 0.42), c.t(BLK, 0.30, 0.70), kit.flat(LIGHT, 0.85)
    glass, cav = c.t(BRONZE, 0.10, 0.50), c.t(CAVITY, 0.35, 0.80)

    # the housing under the worktop: a walnut carcass on a recessed plinth, the cavity cut into its front
    add("Plinth", blk, box(-HW + 0.05, HW - 0.05, -2.34, -0.05, 0.0, 0.40, e=0.0))
    add("LitKick", light, box(-HW + 0.07, HW - 0.07, -2.372, -2.33, 0.30, 0.372, e=0.0))
    body = c.body("Body", box(-HW, HW, FACE, 0.0, 0.38, UNDER, e=0.0), dark, floor=cav)
    body.pocket(FA, -FACE, rect(0, (C0 + C1) / 2, CW, C1 - C0), depth=CD, out=0.02)

    # the marble top with the induction glass let into it, a gold frame round the glass
    top = c.body("MarbTop", box(-HW, HW, BACK, 0.0, UNDER, TOP, e=0.0), marble_)
    top.seat("Hob", UP, TOP, kit.rrect(HOB[0], HOB[1], HOB[2], HOB[3], 0.07, 3), glass, depth=0.05, proud=0.012)
    add("MarbTopNose", marble_, nose(-HW, HW, BACK))
    add("GoldHobFrame", gold_, H.ring(UP, kit.rrect(HOB[0], HOB[1], HOB[2] + 0.17, HOB[3] + 0.17, 0.12, 3), kit.rrect(HOB[0], HOB[1], HOB[2] - 0.03, HOB[3] - 0.03, 0.06, 3), TOP - 0.03, TOP + 0.022))

    # the control strip: bronze glass, a clock, four gold knobs; the line of light over it
    add("Panel", glass, chamfer(box(-HW + 0.02, HW - 0.02, FRONT, FACE + 0.03, PANEL[0], PANEL[1], e=0.0), width=0.018))
    add("Lit_Display", kit.flat(DISPLAY, 0.9), box(-0.50, 0.50, FRONT - 0.012, FRONT + 0.01, 2.61, 2.83, e=0.0))
    for kx in (-1.52, -1.06, 1.06, 1.52):
        add("GoldKnob", gold_, lathe(FA, kx, 2.72, [(0.15, -FRONT - 0.005), (0.15, -FRONT + 0.03), (0.115, -FRONT + 0.045), (0.115, -FRONT + 0.11), (0.095, -FRONT + 0.13), (0.0, -FRONT + 0.13)], sides=24))
        add("Pointer", blk, box(kx - 0.014, kx + 0.014, FRONT - 0.142, FRONT - 0.12, 2.74, 2.83, e=0.0))
    add("LitEdge", light, box(-HW + 0.012, HW - 0.012, -2.60, -2.52, PANEL[1] - 0.01, UNDER + 0.012, e=0.0))

    # the warming drawer under the door: fluted walnut under a gold line
    add("WalDrawer", walnut, fluted(-1.95, 1.95, 0.46, 0.80, FACE + 0.03, K8.YV, K8.YC))
    add("GoldLine", gold_, box(-1.962, 1.962, K8.YC - 0.014, FACE + 0.02, 0.812, 0.856, e=0.0))

    # the cavity: three pairs of runners, a gold wire rack, a fan grille in the back wall, a lamp
    for sx in (-1, 1):
        for z in (1.13, RACK - 0.07, 1.90):
            add("Runners", cav, box(sx * CW / 2 - 0.06, sx * CW / 2 + 0.06, FACE + 0.15, FACE + CD - 0.10, z, z + 0.05, e=0.0))
    y0, y1, rx = FACE + 0.20, FACE + CD - 0.16, CW / 2 - 0.03
    for rz in (RACK, 1.97):
        for y in (y0, y1):
            add("Rack", gold_, v1.rod((-rx, y, rz), (rx, y, rz), 0.03, sides=6))
        for i in range(11):
            x = -rx + 0.12 + i * (2 * rx - 0.24) / 10
            add("Rack", gold_, v1.rod((x, y0, rz - 0.02), (x, y1, rz - 0.02), 0.022 if i not in (0, 10) else 0.03, sides=6))
    add("Vent", cav, lathe(FA, 0.0, 1.78, [(0.46, -FACE - CD - 0.01), (0.46, -FACE - CD + 0.035), (0.40, -FACE - CD + 0.05), (0.0, -FACE - CD + 0.05)], sides=20))
    add("Lit_Bulb", kit.flat(LIGHT, 0.95), lathe(FA, 1.15, C1 - 0.28, [(0.11, -FACE - CD - 0.02), (0.11, -FACE - CD + 0.04), (0.07, -FACE - CD + 0.09), (0.0, -FACE - CD + 0.10)], sides=10))

    # the door: bronze glass in a gold frame, hinged along its bottom edge; a gold bar across the top
    dz, dw, dh = DOOR
    add("Door_GoldFrame", gold_, H.ring(FA, kit.rrect(0, dz, dw, dh, 0.06, 4), kit.rrect(0, dz, dw - 0.30, dh - 0.30, 0.04, 4), D0, D1))
    add("Door_Pane", glass, prism(FA, kit.rrect(0, dz, dw - 0.276, dh - 0.276, 0.04, 4), D0 + 0.012, D1 - 0.025))
    add("Door_Liner", cav, chamfer(prism(FA, kit.rrect(0, (C0 + C1) / 2, CW - 0.10, C1 - C0 - 0.10, 0.05, 2), D0 - 0.05, D0 + 0.02), width=0.02))
    add("Door_GoldHandle", gold_, *gbar(-1.55, 1.55, -D1, 2.325))

    # the marble climbs the wall behind the hob
    add("MarbSplash", marble_, box(-HW, HW, -0.144, -0.09, TOP, T0 + 0.02, e=0.0))
    add("SplashBack", marble_, box(-HW, HW, -0.09, -0.03, TOP, T1, e=0.0))
    add("LitWash", light, box(-HW + 0.012, HW - 0.012, -0.205, -0.13, TOP - 0.012, TOP + 0.032, e=0.0))
    # the upper block: marble, on two gold posts; the second oven's glass in its face; light under it; gold lines at foot and crown
    add("MarbTower", marble_, box(-HW, HW, TY, -0.085, T0, T1, e=0.0))
    for sx in (-1, 1):
        add("GoldPost", gold_, v1.rod((sx * 1.84, TY + 0.14, TOP - 0.01), (sx * 1.84, TY + 0.14, T0 + 0.01), 0.05, sides=12))
        add("GoldPost", gold_, lathe(UP, sx * 1.84, TY + 0.14, [(0.0, TOP - 0.005), (0.10, TOP - 0.005), (0.10, TOP + 0.04), (0.06, TOP + 0.07), (0.0, TOP + 0.07)], sides=10))
    add("GoldFoot", gold_, box(-HW + 0.012, HW - 0.012, TY - 0.035, -0.10, T0 - 0.03, T0 + 0.035, e=0.0))
    add("GoldCrown", gold_, box(-HW - 0.012, HW + 0.012, TY - 0.04, -0.10, T1 - 0.17, T1 - 0.09, e=0.0))
    for sx in (-1, 1):                                              # a gold edge down each front corner of the block
        add("GoldEdge", gold_, K8.sbox(sx * (HW + 0.010), sx * (HW - 0.05), TY - 0.022, TY + 0.05, T0 + 0.012, T1 - 0.10))
    for i in range(13):                                             # the extractor under the block: a grille of gold slats
        gx = -1.38 + i * 0.23
        add("GoldGrille", gold_, box(gx - 0.07, gx + 0.07, TY + 0.34, -0.36, T0 - 0.035, T0 + 0.01, e=0.0))
    # a gold ledge on the splash under the block: five jars of spice with gold lids, a bottle of oil
    add("GoldLedge", gold_, box(-1.50, 1.50, -0.40, -0.10, 3.74, 3.785, e=0.0))
    for i, jx in enumerate((-1.25, -0.95, -0.65, -0.35, -0.05)):
        add(f"Jar{i % 3}", c.t((K8.CREAM, K8.WINE, K8.AMBER)[i % 3], 0.45, 0.95), lathe(UP, jx, -0.25, [(0.0, 3.775), (0.105, 3.775), (0.115, 3.80), (0.115, 4.00), (0.0, 4.00)], sides=12))
        add("GoldLid", gold_, lathe(UP, jx, -0.25, [(0.122, 3.99), (0.122, 4.05), (0.05, 4.07), (0.035, 4.10), (0.0, 4.10)], sides=12))
    for bx_, cell in ((0.55, K8.BOTTLE), (0.95, K8.AMBER)):
        add("Oil" + ("G" if cell is K8.BOTTLE else "A"), c.t(cell, 0.40, 0.90), K8.bottle(bx_, -0.25, 3.775, 0.10, 0.58, sides=10))
        add("GoldLid", gold_, lathe(UP, bx_, -0.25, [(0.05, 4.32), (0.05, 4.37), (0.0, 4.37)], sides=8))
    add("GoldMill", gold_, lathe(UP, 1.32, -0.25, [(0.0, 3.775), (0.10, 3.775), (0.075, 3.90), (0.06, 4.05), (0.085, 4.14), (0.085, 4.20), (0.05, 4.26), (0.0, 4.27)], sides=12))
    add("LitHood", light, box(-1.62, 1.62, TY + 0.14, TY + 0.24, T0 - 0.05, T0 - 0.02, e=0.0))
    uz, uw, uh = UP_
    add("Upper_GoldFrame", gold_, H.ring(FA, kit.rrect(0, uz, uw + 0.30, uh + 0.30, 0.06, 4), kit.rrect(0, uz, uw, uh, 0.04, 4), -TY - 0.01, -TY + 0.075))
    add("Upper_Pane", glass, prism(FA, kit.rrect(0, uz, uw + 0.024, uh + 0.024, 0.04, 4), -TY - 0.005, -TY + 0.04))
    add("Upper_GoldHandle", gold_, *gbar(-1.35, 1.35, TY - 0.075, uz + uh / 2 - 0.16))
    for kx in (-0.45, 0.0, 0.45):
        add("GoldKnob", gold_, lathe(FA, kx, T0 + 0.27, [(0.10, -TY - 0.005), (0.10, -TY + 0.025), (0.075, -TY + 0.035), (0.075, -TY + 0.085), (0.06, -TY + 0.10), (0.0, -TY + 0.10)], sides=18))
    c.picture("lit", "Lit_Display", FA, 0.0, 2.72, 0.99, 0.22, "display", depth=-FRONT + 0.012, tol=0.008, cos=0.9)
    return c.done()


def glassy(p, mask, base=(0.075, 0.055, 0.04), k=0.15):
    """Bronze glass: nearly black, with a broad soft band of the room's light across it."""
    if not mask.any():
        return
    P = p.P[mask]
    t = P[:, 0] * 0.55 + P[:, 2] * 0.8 + P[:, 1] * 0.5
    band = np.clip(1 - np.abs((t % 2.6) - 1.3) / 0.55, 0, 1) ** 2
    p.colour[mask] = np.clip(np.array(base)[None, :] + (k * band)[:, None] * np.array([1.0, 0.86, 0.66])[None, :], 0, 1)


def window(p, mask, cz, hw, hh, rack, lamp):
    """A lit oven seen through its glass: firelight strongest near the lamp, the rack a dark line, the room across the glass."""
    if not mask.any():
        return
    P = p.P[mask]
    rx_, rz_ = np.abs(P[:, 0]) - hw, np.abs(P[:, 2] - cz) - hh
    d = np.minimum(np.maximum(rx_, rz_), 0) + np.hypot(np.maximum(rx_, 0), np.maximum(rz_, 0)) - 0.10
    win = np.clip(-d / 0.03, 0, 1)
    far = np.hypot((P[:, 0] - lamp[0]) / (hw * 1.5), (P[:, 2] - lamp[1]) / (hh * 1.9))
    fire = np.clip(1 - far, 0, 1) ** 1.3
    inner = np.array([0.17, 0.065, 0.02])[None, :] + (fire ** 1.4)[:, None] * np.array([0.83, 0.62, 0.30])[None, :]
    wires = (np.abs(P[:, 2] - rack) < 0.014) | ((np.abs(P[:, 2] - rack - 0.04) < 0.008) & (np.abs(((P[:, 0] + 0.14) / 0.28) % 1.0 - 0.5) < 0.05))
    inner = inner * np.where(wires, 0.45, 1.0)[:, None]
    floor = np.clip((cz - hh + 0.16 - P[:, 2]) / 0.16, 0, 1)                 # the cavity's floor, darker
    inner = inner * (1 - 0.45 * floor)[:, None]
    t = P[:, 0] + 0.9 * (P[:, 2] - cz)
    streak = np.clip(1 - np.abs(t + 0.5) / 0.22, 0, 1) * 0.10 + np.clip(1 - np.abs(t + 1.0) / 0.07, 0, 1) * 0.08
    col = p.colour[mask] * (1 - win[:, None]) + (inner + streak[:, None] * np.array([1.0, 0.92, 0.80])[None, :]) * win[:, None]
    p.colour[mask] = np.clip(col, 0, 1)


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    up, front = p.facing((0, 0, 1), 0.7), p.facing((0, -1, 0), 0.7)
    body = H.part(p, "Body")
    inside = body & (np.abs(x) < CW / 2 + 0.02) & (z > C0 - 0.02) & (z < C1 + 0.02) & (y > FACE + 0.03)
    liner = inside | H.part(p, "Door_Liner", "Runners", "Vent")

    # walnut: the housing plain, the drawer reeded; marble: top, splash and the upper block as one stone
    K8.walnut(p, (body & ~inside) | H.part(p, "WalDrawer"))
    K8.flutes(p, H.part(p, "WalDrawer"), x, -1.95, 3.9 / 24)
    K8.marble(p, H.part(p, "Marb*", "SplashBack"), seed=2.6)
    # bronze glass: the hob with its four gold rings and touch marks, the control strip, the two ovens' windows
    glassy(p, H.part(p, "Hob", "Panel", "Door_Pane", "Upper_Pane"))
    hob = H.part(p, "Hob") & up
    marks = np.zeros_like(hob)
    for zx, zy, r in ZONES:
        d = np.hypot(x - zx, y - zy)
        marks |= hob & ((np.abs(d - r) < 0.013) | (np.abs(d - r * 0.55) < 0.006) | ((d < 0.07) & ((np.abs(x - zx) < 0.008) | (np.abs(y - zy) < 0.008))))
    for gx in (-1.05, -0.35, 0.35, 1.05):                           # touch marks along the front: minus, a dot, plus
        yy = y + 2.09
        marks |= hob & (((np.abs(x - gx + 0.17) < 0.05) & (np.abs(yy) < 0.009)) | (np.hypot(x - gx, yy) < 0.022)
                        | ((np.abs(x - gx - 0.17) < 0.05) & (np.abs(yy) < 0.009)) | ((np.abs(x - gx - 0.17) < 0.009) & (np.abs(yy) < 0.05)))
    p.fill(marks, (0.86, 0.64, 0.24))
    window(p, H.part(p, "Door_Pane") & front, DOOR[0], DOOR[1] / 2 - 0.30, DOOR[2] / 2 - 0.30, RACK, (1.15, C1 - 0.28))
    window(p, H.part(p, "Upper_Pane") & front, UP_[0], UP_[1] / 2 - 0.13, UP_[2] / 2 - 0.13, UP_[0] - 0.12, (1.05, UP_[0] + 0.45))
    # the cavity: graphite enamel
    p.vary(liner, 0.02, 0.6, seed=4)
    vent = H.part(p, "Vent") & front
    if vent.any():
        P = p.P[vent]
        d = np.hypot(P[:, 0], P[:, 2] - 1.78)
        slot = (np.abs(((P[:, 2] - 1.78) / 0.085) % 1.0 - 0.5) < 0.2) & (d < 0.36)
        col = p.colour[vent]
        col[slot] *= 0.35
        p.colour[vent] = col
    # gold
    K8.gold(p, H.part(p, "Gold*", "Door_Gold*", "Upper_Gold*", "Rack"))
    K8.gloss(p, H.part(p, "GoldKnob", "GoldPost", "GoldMill", "GoldLid"), 0.30, 12.0)
    K8.gloss(p, H.part(p, "Jar*", "Oil*"), 0.35, 10.0)
    H.jobs(p, c, "colour")

    K8.shade8(p)
    p.edges(0.016, 0.26, mask=H.part(p, "Gold*", "Door_Gold*", "Upper_Gold*"))

    lit = H.part(p, "Lit*")
    disp = H.part(p, "Lit_Display")
    K8.glow(p, lit & ~disp)
    p.colour[disp] = p.base[disp]
    H.jobs(p, c, "lit")
    rest = ~lit
    warm = (1.0, 0.80, 0.48)
    p.spill(H.part(p, "Lit_Bulb"), (1.0, 0.76, 0.40), radius=2.6, amount=0.60, onto=rest & (liner | H.part(p, "Rack")), points=300)
    p.spill(H.part(p, "LitHood"), warm, radius=1.25, amount=0.22, onto=rest & H.part(p, "MarbSplash", "GoldPost", "GoldFoot", "GoldLedge", "Jar*", "Oil*", "GoldLid", "GoldMill", "GoldGrille"), points=400)
    p.spill(H.part(p, "LitWash"), warm, radius=0.6, amount=0.35, onto=rest & H.part(p, "MarbSplash", "MarbTop"), points=300)
    p.spill(H.part(p, "LitEdge"), warm, radius=0.5, amount=0.45, onto=rest & H.part(p, "Panel", "GoldKnob", "Door_GoldFrame"), points=300)
    p.spill(H.part(p, "LitKick"), warm, radius=0.40, amount=0.45, onto=rest & H.part(p, "Plinth", "WalDrawer", "Body"), points=300)
    p.spill(disp, (1.0, 0.80, 0.50), radius=0.30, amount=0.35, onto=rest & H.part(p, "Panel"), points=100)
