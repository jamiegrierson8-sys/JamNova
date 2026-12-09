"""Fridge tier 7 (C77): the larder fridge of the artisan kitchen.

A tall cupboard in the kitchen's forest green, made as furniture: a cornice, a framed door with
two fielded panels on three brass hinges, a brass lever latch on a long backplate, and an enamel
badge with a snow star (the range carries a sun). Under the door a glazed panel shows a wine rack: two rows
of bottles, necks out, their capsules burgundy, gold and green. A wicker hamper and a stoneware
crock stand on top. Inside it is cream enamel lit by a warm lamp: three glass shelves edged in
brass, two enamel drawers under a glass cover, three bins on the door behind brass rails, and at
the top an ice box with frosted walls and an ice tray.

What matters, in order: the green larder with its brass latch and the wine rack (what it is, and
the kitchen it belongs to), the hamper (the silhouette), the inside that the game uses.

The front is at -Y, the back flat against the wall at y = 0; 3.72 wide in the 4.0 slot, 2.84 deep
with its latch, 7.8 tall (8.4 with the hamper). The door hinges at its right edge (+x) and opens
to 100 degrees without leaving the slot.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, UP, Frame, box, chamfer, jp, kit, lathe, prism, rect, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "fridges", "fridge-tier-07-v1", "FRIDGE07", 8.4
GLASS = 0.62                                                    # the pane over the wine rack
GREEN, BRASS, LINER, SHELF, LAMP, BOTTLE, WINE, WICKER, STONE, FROST, PLINTH, CREAM = (H.X[i] for i in range(12))
HW, TOPZ = 1.86, 7.58
D, DD = 2.44, 2.60                                              # the carcass's front and the door's face, as depths towards -Y
W0, W1, WW, WD = 0.50, 1.50, 3.24, 1.25                         # the wine rack: bottom, top, width, depth
DZ0, DZ1 = 1.68, 7.44                                           # the door, bottom to top
C0, C1, CW, CD = 1.92, 7.26, 3.20, 2.05                         # the inside: floor, roof, width, depth
COVER = 2.68                                                    # the top of the glass over the drawers
SHELVES = (3.62, 4.56, 5.50)
ICE = 6.44                                                      # the ice box's floor
BINS = (2.95, 4.05, 5.15)
HINGE = (HW - 0.02, -D, 0.0)
LATCH = (-HW + 0.36, 4.40)
BADGE = (0.0, 6.62)
PANELS = [(-HW + 0.62, HW - 0.42, 4.95, DZ1 - 0.40), (-HW + 0.62, HW - 0.42, DZ0 + 0.40, 4.10)]      # the door's two panels: x0, x1, z0, z1
CAPS = [WINE, BRASS, BOTTLE, WINE, WINE, BRASS, BOTTLE, WINE, BRASS, WINE, BOTTLE]
MOVING = {"Door": dict(parts=["Door*"], at=HINGE, axis=(0, 0, 1), open=95, range=(0, 100), note="the door; hinged on the right")}
ATTACH = {**{f"Shelf{i + 1}": dict(at=(0.0, -1.16, z + 0.012), yaw=0.0, note="on a glass shelf; 3.1 wide, 1.5 deep, 0.9 clear") for i, z in enumerate(SHELVES)},
          "Crisper": dict(at=(0.0, -1.16, COVER + 0.012), yaw=0.0, note="on the glass over the drawers; 0.9 clear"),
          **{f"Door{i + 1}": dict(at=(0.0, -2.16, z + 0.05), yaw=0.0, note="in a bin of FRIDGE07_Door (given with the door shut; it moves with the door)") for i, z in enumerate(BINS)},
          "Freezer": dict(at=(0.45, -1.3, ICE + 0.012), yaw=0.0, note="in the ice box at the top; 0.8 clear")}
WEIGHTS = {"Body": 0.75, "Door": 1.4, "Door_Liner": 0.45, "Door_Bin": 0.5, "Shelf": 0.35, "Cover": 0.35, "Crisper": 0.7, "Cold_Plate": 0.35, "Plinth": 0.3, "Ledge": 0.4,
           "Cornice": 0.6, "Dentil": 0.4, "Door_Field": 1.3, "Door_Seal": 0.3, "RackFrame": 0.9, "Bottle": 0.9, "Basket": 1.0, "Crock": 0.9, "Divider": 0.5}
INFO = dict(tier=7, name="Larder fridge with a wine rack", category="fridge", slot="4.0 x 2.9; 7.8 tall (8.4 with its hamper)",
            notes="FRIDGE07_Door turns about the vertical axis at its right edge (0 to 100 degrees). Inside 3.2 wide, 2.05 deep; three glass shelves, the glass over the "
                  "drawers and an ice box at the top. The wine rack under the door is fixed behind one pane (FRIDGE07_GlassPane).")
VIEWS = [("front left", (-0.7, -1.0, 0.35)), ("front right", (0.8, -1.0, 0.3)), ("side", (-1.0, -0.25, 0.25)), ("above", (-0.3, -0.7, 1.2))]


def make():
    c = H.Asset(MOD)
    add = c.add
    green, brass, plinth = c.t(GREEN, 0.40, 0.95), c.t(BRASS, 0.40, 1.0), c.t(PLINTH, 0.25, 0.70)
    liner, glass, frost = c.t(LINER, 0.55, 0.98), c.t(SHELF, 0.50, 0.95), c.t(FROST, 0.45, 0.95)
    hx = CW / 2

    # the cupboard: a green carcass on a recessed plinth under a stepped cornice; the fridge and the wine rack are cut into its front
    add("Plinth", plinth, box(-HW + 0.05, HW - 0.05, -2.28, -0.05, 0.0, 0.37, e=0.0))
    body = c.body("Body", chamfer(box(-HW, HW, -D, 0.0, 0.34, TOPZ, e=0.0), width=0.02), green, floor=liner)
    body.pocket(FA, D, rect(0, (C0 + C1) / 2, CW, C1 - C0), depth=CD)
    body.pocket(FA, D, rect(0, (W0 + W1) / 2, WW, W1 - W0), depth=WD)
    add("Cornice", green, chamfer(box(-HW - 0.05, HW + 0.05, -DD - 0.04, 0.0, TOPZ - 0.01, TOPZ + 0.10, e=0.0), width=0.02))
    add("Cornice", green, chamfer(box(-HW - 0.12, HW + 0.12, -DD - 0.11, 0.0, TOPZ + 0.09, TOPZ + 0.22, e=0.0), width=0.035))

    for i in range(15):                                              # a row of dentils under the cornice, on the front and down both sides
        x = -HW + 0.13 + i * (2 * HW - 0.26) / 14
        add("Dentil", green, box(x - 0.075, x + 0.075, -DD - 0.075, -DD - 0.03, TOPZ - 0.13, TOPZ + 0.005, e=0.0))
    for sx in (-1, 1):
        for i in range(9):
            y = -DD + 0.22 + i * (DD - 0.40) / 8
            a, b = sorted((sx * (HW + 0.04), sx * (HW + 0.085)))
            add("Dentil", green, box(a, b, y - 0.075, y + 0.075, TOPZ - 0.13, TOPZ + 0.005, e=0.0))
    gz = TOPZ + 0.21 + 0.22                                          # a brass gallery round the top, as on the range's shelf
    gx, gy = HW + 0.04, -DD - 0.03
    for x, y in ((-gx, gy), (-gx / 3, gy), (gx / 3, gy), (gx, gy), (-gx, -1.30), (gx, -1.30), (-gx, -0.08), (gx, -0.08)):
        add("Gallery", brass, lathe(UP, x, y, [(0.045, TOPZ + 0.20), (0.026, TOPZ + 0.25), (0.026, gz), (0.048, gz + 0.03), (0.0, gz + 0.07)], sides=6))
    add("Gallery", brass, v1.rod((-gx, gy, gz), (gx, gy, gz), 0.024, sides=8))
    for sx in (-1, 1):
        add("Gallery", brass, v1.rod((sx * gx, gy, gz - 0.014), (sx * gx, -0.08, gz - 0.014), 0.024, sides=8))

    # the wine rack: a shelf and five uprights make twelve holes; eleven hold a bottle, neck out
    zm = (W0 + W1) / 2
    add("Divider", green, box(-WW / 2 - 0.012, WW / 2 + 0.012, -D + 0.04, -D + WD + 0.012, zm - 0.03, zm + 0.03, e=0.0))
    pitch = WW / 6
    for i in range(1, 6):
        xk = -WW / 2 + i * pitch
        add("Divider", green, box(xk - 0.03, xk + 0.03, -D + 0.05, -D + WD + 0.012, W0 - 0.012, W1 + 0.012, e=0.0))
    k = 0
    for row in range(2):
        for i in range(6):
            if (row, i) == (1, 4):
                continue                                             # one hole is empty
            bx, bz = -WW / 2 + (i + 0.5) * pitch, (W0 if row == 0 else zm) + 0.03 + 0.185
            add("Bottle", c.t(BOTTLE, 0.30, 0.85), lathe(FA, bx, bz, [(0.175, D - WD + 0.02), (0.175, D - 0.52), (0.075, D - 0.30), (0.065, D - 0.20)], sides=12))
            add(f"Cap{k % 3}", c.t(CAPS[k], 0.45, 0.95), lathe(FA, bx, bz, [(0.07, D - 0.22), (0.07, D - 0.05), (0.082, D - 0.05), (0.082, D - 0.012), (0.0, D - 0.008)], sides=10))
            k += 1

    # a glazed panel over the rack: a green frame with a brass knob and two hinges, one pane
    add("RackFrame", green, chamfer(H.ring(FA, rect(0, zm, WW + 0.30, W1 - W0 + 0.26), rect(0, zm, WW - 0.10, W1 - W0 - 0.10), D - 0.01, D + 0.10), width=0.02))
    add("GlassPane", kit.flat(SHELF, 0.8), box(-WW / 2 + 0.03, WW / 2 - 0.03, -D - 0.055, -D - 0.035, W0 + 0.03, W1 - 0.03, e=0.0))
    add("RackKnob", brass, lathe(FA, -WW / 2 - 0.05, zm, [(0.036, D + 0.09), (0.030, D + 0.14), (0.066, D + 0.165), (0.066, D + 0.19), (0.0, D + 0.215)], sides=10))
    for hz in (W0 + 0.12, W1 - 0.12):
        add("RackKnob", brass, v1.rod((WW / 2 + 0.152, -D - 0.10, hz - 0.10), (WW / 2 + 0.152, -D - 0.10, hz + 0.10), 0.026, sides=6))

    # inside: glass shelves edged in brass on ledges, two enamel drawers under a glass cover, the ice box, a lamp
    y0, y1 = -D + 0.50, -D + CD - 0.02
    for z in SHELVES + (COVER,):
        name = "Cover" if z == COVER else "Shelf"
        for sx in (-1, 1):
            add("Ledge", liner, box(sx * hx - 0.06, sx * hx + 0.012, y0 + 0.04, y1, z - 0.11, z - 0.04, e=0.0))
        add(name, glass, box(-hx + 0.015, hx - 0.015, y0, y1 + 0.03, z - 0.05, z, e=0.0))
        add("ShelfTrim", brass, box(-hx + 0.03, hx - 0.03, y0 - 0.035, y0 + 0.02, z - 0.075, z + 0.014, e=0.0))
    for sx in (-1, 1):
        add("Crisper", liner, chamfer(box(sx * 0.80 - 0.76, sx * 0.80 + 0.76, y0 + 0.02, y1 - 0.02, C0 - 0.01, COVER - 0.10, e=0.0), width=0.03))
        add("CrisperPull", brass, chamfer(box(sx * 0.80 - 0.32, sx * 0.80 + 0.32, y0 - 0.05, y0 + 0.04, COVER - 0.36, COVER - 0.27, e=0.0), width=0.02))
    add("Cold_Plate", liner, box(-hx - 0.012, hx + 0.012, -D + 0.40, -D + CD + 0.012, ICE - 0.06, ICE, e=0.0))
    add("Cold_Lip", brass, box(-hx + 0.03, hx - 0.03, -D + 0.365, -D + 0.42, ICE - 0.085, ICE + 0.014, e=0.0))
    add("Ice", frost, chamfer(box(-1.15, -0.15, -D + 0.60, -D + 1.15, ICE - 0.01, ICE + 0.14, e=0.0), width=0.02))
    add("Lit_Lamp", kit.flat(LAMP, 0.95), lathe(Frame((0.0, -D + 0.75, ICE - 0.06), (0, 0, -1)), 0, 0, [(0.13, -0.01), (0.13, 0.03), (0.09, 0.08), (0.0, 0.10)], sides=12))

    # the door: a green slab with two fielded panels; inside it a liner and three bins behind brass rails
    d0 = D - 0.006
    add("Door", green, chamfer(box(-HW + 0.05, HW - 0.05, -DD, -d0, DZ0, DZ1, e=0.0), width=0.02))
    for x0, x1, z0, z1 in PANELS:                                    # each panel: a bead round it, a raised field
        cxp, czp, w, h = (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0
        add("Door_Bead", green, chamfer(H.ring(FA, rect(cxp, czp, w + 0.12, h + 0.12), rect(cxp, czp, w - 0.04, h - 0.04), DD - 0.01, DD + 0.035), width=0.016))
        add("Door_Field", green, chamfer(box(x0 + 0.13, x1 - 0.13, -DD - 0.03, -DD + 0.01, z0 + 0.13, z1 - 0.13, e=0.0), width=0.026))
    add("Door_Seal", liner, H.ring(FA, rect(0, (C0 + C1) / 2, CW + 0.26, C1 - C0 + 0.24), rect(0, (C0 + C1) / 2, CW - 0.02, C1 - C0 - 0.04), D - 0.03, D + 0.012))
    add("Door_Liner", liner, chamfer(prism(FA, kit.rrect(0, (C0 + C1) / 2, CW - 0.14, C1 - C0 - 0.16, 0.08, 2), D - 0.12, D + 0.01), width=0.02))
    for z in BINS:
        add("Door_Bin", liner, box(-1.42, 1.42, -D + 0.10, -D + 0.46, z, z + 0.05, e=0.0))
        for sx in (-1, 1):
            add("Door_Bin", liner, box(sx * 1.42 - 0.03, sx * 1.42 + 0.03, -D + 0.108, -D + 0.452, z + 0.01, z + 0.36, e=0.0))
        add("Door_BinRail", brass, v1.rod((-1.43, -D + 0.44, z + 0.27), (1.43, -D + 0.44, z + 0.27), 0.026, sides=6),
            v1.rod((-1.43, -D + 0.44, z + 0.12), (1.43, -D + 0.44, z + 0.12), 0.026, sides=6))
    lx, lz = LATCH                                                   # the latch: a long backplate, a lever
    plate = [(lx - 0.085, lz - 0.34), (lx + 0.085, lz - 0.34), (lx + 0.085, lz + 0.34), (lx, lz + 0.44), (lx - 0.085, lz + 0.34)]
    add("Door_Latch", brass, chamfer(prism(FA, plate, DD - 0.01, DD + 0.03), width=0.012))
    add("Door_Latch", brass, lathe(FA, lx, lz + 0.10, [(0.07, DD + 0.02), (0.055, DD + 0.06), (0.04, DD + 0.17), (0.0, DD + 0.17)], sides=8))
    add("Door_Lever", brass, chamfer(box(lx - 0.05, lx + 0.50, -DD - 0.20, -DD - 0.14, lz + 0.055, lz + 0.145, e=0.0), width=0.02))
    add("Door_Lever", brass, lathe(Frame((lx + 0.50, -DD - 0.17, lz + 0.10), (1, 0, 0)), 0, 0, [(0.05, -0.02), (0.07, 0.03), (0.05, 0.08), (0.0, 0.09)], sides=8))
    for hz in (DZ0 + 0.50, (DZ0 + DZ1) / 2, DZ1 - 0.50):
        add("Door_Hinge", brass, v1.rod((HW - 0.075, -DD - 0.008, hz - 0.17), (HW - 0.075, -DD - 0.008, hz + 0.17), 0.036, sides=8))
        add("Door_Hinge", brass, lathe(UP, HW - 0.075, -DD - 0.008, [(0.0, hz + 0.16), (0.05, hz + 0.18), (0.0, hz + 0.23)], sides=8),
            lathe(UP, HW - 0.075, -DD - 0.008, [(0.0, hz - 0.23), (0.05, hz - 0.18), (0.0, hz - 0.16)], sides=8))
    add("Door_Badge", brass, chamfer(prism(FA, kit.ngon(BADGE[0], BADGE[1], 0.20, 18), DD + 0.02, DD + 0.06), width=0.012))

    # on top: a wicker hamper and a stoneware crock
    z = TOPZ + 0.21
    add("Basket", c.t(WICKER, 0.45, 0.95), chamfer(box(-1.45, 0.10, -1.60, -0.50, z, z + 0.50, e=0.0), width=0.05))
    add("BasketLid", c.t(WICKER, 0.50, 1.0), chamfer(box(-1.49, 0.14, -1.64, -0.46, z + 0.49, z + 0.60, e=0.0), width=0.04))
    for x in (-1.10, -0.26):
        add("BasketStrap", c.t(WINE, 0.35, 0.8), box(x - 0.05, x + 0.05, -1.65, -0.44, z + 0.60, z + 0.625, e=0.0), box(x - 0.04, x + 0.04, -1.665, -1.63, z + 0.22, z + 0.61, e=0.0))
        add("BasketClasp", brass, chamfer(box(x - 0.075, x + 0.075, -1.69, -1.655, z + 0.30, z + 0.40, e=0.0), width=0.012))
    for sx, hx in ((-1, -1.45), (1, 0.10)):
        pts = [(hx, -1.25, z + 0.34), (hx + sx * 0.09, -1.20, z + 0.24), (hx + sx * 0.09, -0.90, z + 0.24), (hx, -0.85, z + 0.34)]
        for a, b in zip(pts[:-1], pts[1:]):
            add("BasketClasp", brass, v1.rod(a, b, 0.026, sides=6))
    add("Tin", c.t(CREAM, 0.5, 0.98), lathe(UP, 0.98, -1.85, [(0.0, z), (0.27, z), (0.27, z + 0.20), (0.285, z + 0.20), (0.285, z + 0.27), (0.0, z + 0.27)], sides=14),
        lathe(UP, 0.98, -1.85, [(0.21, z + 0.26), (0.21, z + 0.42), (0.225, z + 0.42), (0.225, z + 0.48), (0.0, z + 0.48)], sides=14))
    add("TinKnob", brass, lathe(UP, 0.98, -1.85, [(0.03, z + 0.47), (0.05, z + 0.52), (0.0, z + 0.54)], sides=8))
    add("Crock", c.t(STONE, 0.45, 0.95), lathe(UP, 0.95, -1.05, [(0.0, z), (0.30, z), (0.36, z + 0.10), (0.36, z + 0.40), (0.28, z + 0.52), (0.31, z + 0.57), (0.24, z + 0.57), (0.22, z + 0.50), (0.0, z + 0.50)], sides=14))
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
    metal(p, mask, (0.40, 0.25, 0.07), (1.0, 0.86, 0.46))


def panel(p, m, x0, x1, z0, z1, depth=0.42, light=0.20):
    """A fielded panel painted on a door: a groove round it, darker under the rail above, a bead, a field a little lighter."""
    x, z = p.P[..., 0], p.P[..., 2]
    m = m & (x > x0 - 0.06) & (x < x1 + 0.06) & (z > z0 - 0.06) & (z < z1 + 0.06)
    if not m.any():
        return
    d = np.minimum(np.minimum(x[m] - x0, x1 - x[m]), np.minimum(z[m] - z0, z1 - z[m]))
    groove = np.exp(-(d / 0.018) ** 2)
    bead = np.exp(-((d - 0.045) / 0.016) ** 2) * (d > 0)
    field = np.clip((d - 0.07) / 0.06, 0, 1)
    side = np.where((z1 - z[m] < 0.03) | (x[m] - x0 < 0.03), 1.25, 0.75)
    col = p.colour[m] * (1 - depth * groove * side)[:, None] * (1 + 0.08 * field)[:, None]
    p.colour[m] = np.clip(1 - (1 - col) * (1 - light * bead)[:, None], 0, 1)


def panel2(p, m, u, v, u0, u1, v0, v1):
    """The same on any flat face, by its own two coordinates."""
    m = m.copy()
    m[m] = (u[m] > u0 - 0.06) & (u[m] < u1 + 0.06) & (v[m] > v0 - 0.06) & (v[m] < v1 + 0.06)
    if not m.any():
        return
    d = np.minimum(np.minimum(u[m] - u0, u1 - u[m]), np.minimum(v[m] - v0, v1 - v[m]))
    groove = np.exp(-(d / 0.018) ** 2)
    bead = np.exp(-((d - 0.045) / 0.016) ** 2) * (d > 0)
    field = np.clip((d - 0.07) / 0.06, 0, 1)
    side = np.where(v1 - v[m] < 0.03, 1.25, 0.75)
    col = p.colour[m] * (1 - 0.42 * groove * side)[:, None] * (1 + 0.08 * field)[:, None]
    p.colour[m] = np.clip(1 - (1 - col) * (1 - 0.20 * bead)[:, None], 0, 1)


def neutral(p, mask, before):
    """Shade a pale surface without tinting it: keep the painted hue, take only how dark the shading made it."""
    if not mask.any():
        return
    b, a = before[mask], p.colour[mask]
    k = a.sum(axis=-1) / np.maximum(b.sum(axis=-1), 1e-4)
    p.colour[mask] = np.clip(b * k[:, None], 0, 1)


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    body = H.part(p, "Body")
    fwd = p.facing((0, -1, 0), 0.8)
    front = y < -D + 0.03
    fridge = body & (np.abs(x) < CW / 2 + 0.02) & (z > C0 - 0.02) & (z < C1 + 0.02) & ~front
    rack = body & (np.abs(x) < WW / 2 + 0.02) & (z > W0 - 0.02) & (z < W1 + 0.02) & ~front
    door = H.part(p, "Door")
    liner = fridge | H.part(p, "Door_Liner", "Door_Bin", "Ledge", "Crisper", "Cold_Plate")

    # green paint outside; the door's two panels; the rack's inside falls dark
    p.vary((body & ~fridge & ~rack) | door | H.part(p, "Cornice", "Divider", "Dentil", "Door_Bead", "Door_Field", "RackFrame"), 0.03, 1.2, seed=3)
    df = door & fwd
    for sx in (-1, 1):                                                   # a painted panel on each side of the cupboard
        side = body & p.facing((sx, 0, 0), 0.8)
        for z0, z1 in ((4.75, TOPZ - 0.45), (0.80, 4.25)):
            panel2(p, side, y, z, -D + 0.40, -0.40, z0, z1)
    p.fill(rack, (0.045, 0.085, 0.065))
    p.tint(H.part(p, "Divider") & (y > -D + 0.12), (0.30, 0.42, 0.36), 0.75)
    back = door & p.facing((0, 1, 0), 0.8)
    p.fill(back, (0.93, 0.92, 0.88))
    near = (np.abs(x) < CW / 2 + 0.12) & (z > C0 - 0.12) & (z < C1 + 0.12)
    p.fill(back & near, (0.50, 0.50, 0.48))
    # the liner: cream enamel, a breath of blue towards the back; frost on the ice box's walls
    p.vary(liner, 0.012, 0.8, seed=5)
    box_ = fridge & (z > ICE - 0.02)
    if box_.any():
        P = p.P[box_]
        n = jp.noise(P, 0.18, 6)
        mouth = np.clip(1 - (P[:, 1] + D) / 0.8, 0, 1)
        fr = np.clip(0.45 + 0.5 * mouth + 0.6 * (n - 0.5), 0, 1)
        col = np.array([0.74, 0.84, 0.93])[None, :] * (1 - fr[:, None]) + np.array([0.97, 0.99, 1.0])[None, :] * fr[:, None]
        p.colour[box_] = np.clip(col, 0, 1)
    edge = H.part(p, "Shelf", "Cover") & (y < -D + 0.56)
    p.fill(edge, (0.90, 0.97, 0.97), 0.5)
    ice = H.part(p, "Ice") & p.facing((0, 0, 1), 0.8)                   # the tray's cubes: two rows of five
    if ice.any():
        P = p.P[ice]
        u, v = (P[:, 0] + 1.15) / 0.2, (P[:, 1] + D - 0.60) / 0.275
        cell = (np.abs(u % 1.0 - 0.5) < 0.36) & (np.abs(v % 1.0 - 0.5) < 0.36)
        col = p.colour[ice]
        col[cell] = col[cell] * 0.25 + np.array([0.95, 0.98, 1.0]) * 0.75
        p.colour[ice] = col
    # bottles: dark green glass with a line of light; capsules burgundy, gold, green
    bot = H.part(p, "Bottle")
    if bot.any():
        n = p.N[bot]
        shine = np.clip(1 - np.abs(n[:, 0] * 0.6 - n[:, 2] * 0.8 + 0.55) / 0.22, 0, 1)
        p.colour[bot] = np.clip(p.colour[bot] * 0.75 + 0.45 * shine[:, None] * np.array([0.70, 0.95, 0.80])[None, :], 0, 1)
    tin = H.part(p, "Tin")                                              # the cake tins: cream enamel, a green band and a green rim
    zt = TOPZ + 0.21
    p.tint(tin & (((z > zt + 0.07) & (z < zt + 0.12)) | ((z > zt + 0.205) & (z < zt + 0.275)) | ((z > zt + 0.425) & (z < zt + 0.485))) & ~p.facing((0, 0, 1), 0.7), (0.16, 0.40, 0.29), 0.85)
    brassy = H.part(p, "Gallery", "RackKnob", "TinKnob", "ShelfTrim", "CrisperPull", "Cold_Lip", "Door_BinRail", "Door_Latch", "Door_Lever", "Door_Hinge", "BasketClasp", "Cap1")
    brass(p, brassy)
    brass(p, H.part(p, "Door_Badge") & ~fwd)
    for name in ("Cap0", "Cap2"):                                        # a foil top: lighter on its end
        m = H.part(p, name) & fwd
        p.colour[m] = np.clip(p.colour[m] * 1.25, 0, 1)
    # the badge: cream enamel with a green snow star
    badge = H.part(p, "Door_Badge") & fwd
    if badge.any():
        dx, dz = x[badge] - BADGE[0], z[badge] - BADGE[1]
        r, a = np.hypot(dx, dz), np.arctan2(dx, dz)
        col = p.colour[badge]
        col[r < 0.168] = np.array([0.95, 0.92, 0.82])
        arm = np.abs(((a / (2 * np.pi) * 6 + 0.5) % 1.0) - 0.5) * (2 * np.pi / 6) * r           # distance from the nearest of six arms
        star = (r < 0.135) & ((arm < 0.016) | ((np.abs(r - 0.085) < 0.014) & (arm < 0.045)) | (r < 0.03))
        col[star] = np.array([0.13, 0.38, 0.27])
        p.colour[badge] = col
    # wicker: a weave of flat bands; a darker rim
    wk = H.part(p, "Basket", "BasketLid")
    if wk.any():
        P = p.P[wk]
        n = np.abs(p.N[wk])
        u = np.where(n[:, 1] > 0.6, P[:, 0], np.where(n[:, 0] > 0.6, P[:, 1], P[:, 0]))
        v = np.where(n[:, 2] > 0.6, P[:, 1], P[:, 2])
        i, j = np.floor(u / 0.11), np.floor(v / 0.075)
        over = ((i + j) % 2 == 0)
        fu, fv = u / 0.11 - i, v / 0.075 - j
        bump = np.where(over, np.sin(fu * np.pi), 0.55 * np.sin(fv * np.pi))
        col = p.colour[wk] * (0.70 + 0.42 * bump)[:, None]
        p.colour[wk] = np.clip(col, 0, 1)
    st = H.part(p, "Crock")
    if st.any():
        P = p.P[st]
        nn = jp.noise(P, 0.045, 12)
        col = p.colour[st] * (0.97 + 0.05 * jp.noise(P, 0.4, 3))[:, None]
        col[nn > 0.84] = col[nn > 0.84] * 0.76
        p.colour[st] = np.clip(col, 0, 1)
    p.tint(H.part(p, "Crock") & (z > TOPZ + 0.21 + 0.36), (0.55, 0.40, 0.26), 0.70)
    H.jobs(p, c, "colour")

    before = p.colour.copy()
    H.shade(p, occlusion=0.68, light=0.16, edge=0.10)
    neutral(p, liner | back | H.part(p, "Door_Seal", "Tin", "Ice", "Shelf", "Cover"), before)
    p.edges(0.02, 0.28, mask=brassy)

    lit = H.lit(p)
    p.colour[lit] = p.base[lit]
    H.jobs(p, c, "lit")
    rest = ~lit
    p.spill(H.part(p, "Lit_Lamp"), (1.0, 0.90, 0.68), radius=4.6, amount=0.50, onto=rest & (fridge | H.part(p, "Shelf", "Cover", "Ledge", "ShelfTrim", "Crisper", "CrisperPull", "Cold_Plate")) & (z < ICE - 0.05),
            points=300)
