"""Oven tier 7 (C77): the range cooker of the artisan kitchen.

A black cast-iron range with brass everywhere a hand goes: a long towel rail in front of the hob,
strap hinges, a coiled grip, knobs. On the left a narrow column holds the firebox, an ember glow
behind its little mica window, over an ash door with a brass air wheel; on the right the big oven
door, side-hung on two brass straps, with a round thermometer in the middle of it. Four cast
plates in brass rings on the hob. Behind, an iron back panelled with cream glazed tiles in a green
border carries a plate-warming shelf with a brass gallery and a copper kettle; the flue rises
past it on the left and turns into the wall.

What matters, in order: the black range with its brass rail under a shelf and a flue (the
silhouette, from across the room), the thermometer door and the ember window (its character),
the door that opens onto a pale enamel oven with a rack (the game's use of it).

The front is at -Y, the back flat against the wall at y = 0; 3.86 wide in the 4.0 slot. The hob
is level with the worktops at 3.20; the shelf is at 5.0, the flue's elbow at 7.2.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, FX, UP, Frame, box, chamfer, jp, kit, lathe, prism, rect, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "ovens", "oven-tier-07-v1", "OVEN07", 7.3
IRON, BRASS, ENAMEL, EMBER, TILE, COPPER, CREAM, RED, WIRE = (H.X[i] for i in range(9))
HW, FRONT, HOB = 1.93, -2.60, 3.20                              # half the width, the front face, the hob
FOOT = 0.32
CX, CW, C0, C1, CD = 0.50, 2.62, 0.70, 2.42, 2.20                # the oven: middle, width, floor, roof, depth from the front
DX, DW, DZ0, DZ1 = 0.50, 2.74, 0.48, 2.62                        # the oven door: middle, width, bottom, top
HINGE = (DX + DW / 2, FRONT - 0.06, 0.0)
RACK, UPPER = 1.20, 1.84
FX_, FW = -1.42, 0.86                                            # the firebox column: middle, width of its doors
FIRE, ASH = (1.78, 2.62), (0.48, 1.66)                           # the firebox door and the ash door, bottom to top
DIAL = (DX, 2.02, 0.30)                                          # the thermometer: x, z, radius
BACK, SHELF = 4.90, 5.00                                         # the top of the tiled back, the shelf
FLUE = (-1.56, -0.47, 0.18)
PLATES = [(-0.80, -1.92, 0.42), (0.80, -1.92, 0.42), (-0.80, -0.92, 0.36), (0.80, -0.92, 0.36)]
KNOBS = (-0.34, 0.22, 0.78, 1.34)
KETTLE = (0.95, -0.36)
MOVING = {"Door": dict(parts=["Door*"], at=HINGE, axis=(0, 0, 1), open=92, range=(0, 95), note="the oven door; side-hung on the right")}
ATTACH = {"Tray": dict(at=(CX, FRONT + 1.15, RACK + 0.03), yaw=0.0, note="a tray's middle, on the rack"),
          "Tray2": dict(at=(CX, FRONT + 1.15, UPPER + 0.05), yaw=0.0, note="a second tray, slid onto the upper runners"),
          "Food": dict(at=(CX, FRONT + 1.15, RACK + 0.06), yaw=0.0, note="food standing on the rack"),
          **{f"Pan{i + 1}": dict(at=(x, y, HOB + 0.06), yaw=0.0, note="on a cast plate") for i, (x, y, r) in enumerate(PLATES)}}
WEIGHTS = {"Body": 1.0, "Door": 1.25, "Dial": 1.8, "Panel": 1.4, "Knobs": 1.2, "Fire": 1.3, "Ash": 1.2, "BackTiles": 1.2, "Back": 0.5, "Rack": 0.5, "Runners": 0.5,
           "Legs": 0.4, "Shelf": 0.6, "Flue": 0.6, "Kettle": 1.0, "Hob": 0.9, "Plate": 1.0}
INFO = dict(tier=7, name="Cast-iron range cooker", category="oven", slot="4.0 x 2.6; hob at 3.20; shelf at 5.0, flue to 7.2",
            notes="OVEN07_Door turns about the vertical axis at its right edge (0 to 95 degrees). The oven is 2.62 wide, 2.2 deep, 1.72 high, its middle 0.5 right of the cooker's.")
VIEWS = [("front left", (-0.7, -1.0, 0.5)), ("front right", (0.8, -1.0, 0.35)), ("above", (-0.2, -0.6, 1.3)), ("side", (1.0, -0.15, 0.3))]


def pointer(cx, cy, r, turn, w=0.02):
    """A pointer: a bar from the middle to radius r, turned `turn` degrees clockwise from straight up."""
    a = math.radians(turn)
    u, s = (math.sin(a), math.cos(a)), (math.cos(a), -math.sin(a))
    q = [(-w, -0.05), (w, -0.05), (w * 0.5, r), (-w * 0.5, r)]
    return [(cx + x * s[0] + y * u[0], cy + x * s[1] + y * u[1]) for x, y in q]


def make():
    c = H.Asset(MOD)
    add = c.add
    iron, iron2 = c.t(IRON, 0.30, 0.80), c.t(IRON, 0.42, 0.95)
    brass, enamel, cream = c.t(BRASS, 0.40, 1.0), c.t(ENAMEL, 0.45, 0.90), c.t(CREAM, 0.55, 0.98)
    copper, wire = c.t(COPPER, 0.40, 1.0), c.t(WIRE, 0.40, 0.95)
    f = -FRONT

    # the body: one iron casting on four feet with brass shoes; the oven cut into its front
    zc = (FOOT + HOB - 0.14) / 2
    body = c.body("Body", chamfer(prism(FA, kit.rrect(0, zc, 2 * HW, HOB - 0.14 - FOOT, 0.07, 2), 0.0, f), width=0.03), iron, floor=enamel)
    body.pocket(FA, f, rect(CX, (C0 + C1) / 2, CW, C1 - C0), depth=CD)
    body.seat("Fire", FA, f, H.cutrect(FX_, sum(FIRE) / 2, FW, FIRE[1] - FIRE[0], 0.06), iron2, depth=0.03, proud=0.04)
    body.seat("Ash", FA, f, H.cutrect(FX_, sum(ASH) / 2, FW, ASH[1] - ASH[0], 0.06), iron2, depth=0.03, proud=0.04)
    for sx in (-1, 1):
        for y in (FRONT + 0.30, -0.30):
            add("Legs", iron, lathe(UP, sx * (HW - 0.30), y, [(0.12, 0.07), (0.10, 0.14), (0.13, 0.22), (0.19, FOOT + 0.02)], sides=10))
            add("Shoes", brass, lathe(UP, sx * (HW - 0.30), y, [(0.15, 0.0), (0.15, 0.05), (0.11, 0.09)], sides=10))

    # the firebox door: a mica window with the embers behind it, in a brass frame; a brass latch
    wz = sum(FIRE) / 2 - 0.04
    add("Lit_Ember", kit.flat(EMBER, 0.6), box(FX_ - 0.25, FX_ + 0.25, -(f + 0.055), -(f + 0.02), wz - 0.19, wz + 0.19, e=0.0))
    add("FireFrame", brass, H.ring(FA, kit.rrect(FX_, wz, 0.62, 0.50, 0.06, 2), kit.rrect(FX_, wz, 0.48, 0.36, 0.03, 2), f + 0.03, f + 0.075))
    add("Latch", brass, lathe(FA, FX_ + 0.33, FIRE[1] - 0.14, [(0.05, f + 0.03), (0.04, f + 0.08), (0.065, f + 0.10), (0.065, f + 0.13), (0.0, f + 0.14)], sides=8))
    # the ash door: a brass air wheel, a latch
    add("Wheel", brass, lathe(FA, FX_, sum(ASH) / 2 - 0.08, [(0.21, f + 0.03), (0.21, f + 0.065), (0.17, f + 0.075), (0.06, f + 0.075), (0.045, f + 0.11), (0.0, f + 0.115)], sides=16))
    add("Latch", brass, lathe(FA, FX_ + 0.33, ASH[1] - 0.14, [(0.05, f + 0.03), (0.04, f + 0.08), (0.065, f + 0.10), (0.065, f + 0.13), (0.0, f + 0.14)], sides=8))

    # the fascia: cream enamel, four brass knobs with black grips, an enamel badge over the firebox
    add("Panel", cream, chamfer(box(-HW + 0.10, HW - 0.10, FRONT - 0.045, FRONT + 0.02, 2.71, 3.01, e=0.0), width=0.02))
    for x in KNOBS:
        add("KnobBase", brass, lathe(FA, x, 2.86, [(0.135, f + 0.04), (0.135, f + 0.065), (0.10, f + 0.08)], sides=14))
        add("Knobs", iron, lathe(FA, x, 2.86, [(0.085, f + 0.06), (0.10, f + 0.10), (0.10, f + 0.15), (0.07, f + 0.18), (0.0, f + 0.18)], sides=12))
        add("Pointers", cream, prism(FA, pointer(x, 2.86, 0.085, 0 if x != KNOBS[1] else 120), f + 0.17, f + 0.195))
    add("Badge", brass, chamfer(prism(FA, kit.ngon(FX_, 2.86, 0.14, 16), f + 0.04, f + 0.075), width=0.012))

    # the hob: a heavy iron top; four cast plates in brass rings; the long brass rail in front of it
    add("Hob", iron, chamfer(box(-HW - 0.04, HW + 0.04, FRONT - 0.07, -0.012, HOB - 0.15, HOB, e=0.0), width=0.03))
    for x, y, r in PLATES:
        add("PlateRing", brass, lathe(UP, x, y, [(r + 0.075, HOB - 0.01), (r + 0.075, HOB + 0.022), (r + 0.045, HOB + 0.03), (r - 0.01, HOB + 0.03), (r - 0.01, HOB - 0.01)], sides=24))
        add("Plate", iron2, lathe(UP, x, y, [(r, HOB - 0.01), (r, HOB + 0.045), (r - 0.03, HOB + 0.058), (0.10, HOB + 0.058), (0.08, HOB + 0.035), (0.0, HOB + 0.035)], sides=24))
    ry, rz = FRONT - 0.20, HOB - 0.10
    add("Rail", brass, v1.rod((-HW + 0.12, ry, rz), (HW - 0.12, ry, rz), 0.042, sides=10))
    for x in (-HW + 0.12, HW - 0.12):
        add("Rail", brass, lathe(Frame((x, ry, rz), (1 if x > 0 else -1, 0, 0)), 0, 0, [(0.042, -0.01), (0.06, 0.02), (0.06, 0.05), (0.0, 0.07)], sides=10))
    for x in (-HW + 0.28, 0.0, HW - 0.28):
        add("Rail", brass, lathe(FA, x, rz, [(0.06, f + 0.05), (0.035, f + 0.09), (0.035, f + 0.20), (0.06, f + 0.20), (0.06, f + 0.245), (0.0, f + 0.25)], sides=8))

    # the back: iron, panelled with glazed tiles; a warming shelf on two brackets with a brass gallery
    add("Back", iron, chamfer(box(-HW, HW, -0.25, 0.0, HOB - 0.05, BACK + 0.02, e=0.0), width=0.03))
    add("BackTiles", cream, box(-1.20, HW - 0.22, -0.285, -0.24, HOB + 0.22, BACK - 0.20, e=0.0))
    add("Shelf", iron, chamfer(box(-HW - 0.06, HW + 0.06, -0.78, -0.012, SHELF - 0.10, SHELF, e=0.0), width=0.025))
    for sx in (-1, 1):
        br = [(0.03, SHELF - 0.09), (0.70, SHELF - 0.09), (0.70, SHELF - 0.15), (0.34, SHELF - 0.30), (0.26, SHELF - 0.62), (0.24, SHELF - 0.62), (0.03, SHELF - 0.62)]
        add("Bracket", iron, prism(FX, [(-a, b) for a, b in br][::-1], sx * (HW - 0.10) - 0.04, sx * (HW - 0.10) + 0.04))
    gz = SHELF + 0.20
    posts = [(-HW + 0.02, -0.72), (-0.64, -0.72), (0.64, -0.72), (HW - 0.02, -0.72), (-HW + 0.02, -0.06), (HW - 0.02, -0.06)]
    for x, y in posts:
        add("Gallery", brass, lathe(UP, x, y, [(0.04, SHELF - 0.01), (0.025, SHELF + 0.04), (0.025, gz), (0.045, gz + 0.03), (0.0, gz + 0.06)], sides=6))
    add("Gallery", brass, v1.rod((-HW + 0.02, -0.72, gz), (HW - 0.02, -0.72, gz), 0.024, sides=8))
    for sx in (-1, 1):
        add("Gallery", brass, v1.rod((sx * (HW - 0.02), -0.72, gz - 0.014), (sx * (HW - 0.02), -0.06, gz - 0.014), 0.024, sides=8))

    # the flue: up from the hob past the shelf, an elbow into the wall; brass collars and a damper
    fx, fy, fr = FLUE
    top = 7.02
    add("Flue", iron, lathe(UP, fx, fy, [(fr + 0.07, HOB - 0.01), (fr + 0.07, HOB + 0.06), (fr, HOB + 0.10), (fr, top), (fr * 0.7, top + fr * 0.75), (0.0, top + fr)], sides=14))
    add("Flue", iron, lathe(Frame((fx, fy, top), (0, 1, 0)), 0, 0, [(fr, -0.02), (fr, -fy - 0.07), (fr + 0.07, -fy - 0.06), (fr + 0.07, -fy)], sides=14))
    for z in (HOB + 0.62, 6.30):
        add("FlueBand", brass, lathe(UP, fx, fy, [(fr + 0.012, z), (fr + 0.035, z + 0.015), (fr + 0.035, z + 0.065), (fr + 0.012, z + 0.08)], sides=14))
    add("Damper", brass, lathe(FA, fx, 5.72, [(0.035, -fy + fr - 0.03), (0.035, -fy + fr + 0.07), (0.0, -fy + fr + 0.07)], sides=6),
        chamfer(box(fx - 0.13, fx + 0.13, fy - fr - 0.10, fy - fr - 0.06, 5.69, 5.75, e=0.0), width=0.012))

    # on the shelf: a copper kettle with a brass handle
    kx, ky = KETTLE
    z = SHELF - 0.01
    add("Kettle", copper, lathe(UP, kx, ky, [(0.0, z), (0.30, z), (0.33, z + 0.05), (0.31, z + 0.26), (0.20, z + 0.40), (0.12, z + 0.42), (0.12, z + 0.45), (0.0, z + 0.46)], sides=16))
    add("KettleKnob", brass, lathe(UP, kx, ky, [(0.03, z + 0.45), (0.055, z + 0.51), (0.0, z + 0.53)], sides=8))
    add("Kettle", copper, v1.rod((kx + 0.24, ky, z + 0.16), (kx + 0.50, ky, z + 0.40), 0.045, sides=8))
    hpts = [(kx - 0.22, z + 0.36), (kx - 0.24, z + 0.62), (kx - 0.10, z + 0.74), (kx + 0.10, z + 0.74), (kx + 0.24, z + 0.62), (kx + 0.22, z + 0.36)]
    for a, b in zip(hpts[:-1], hpts[1:]):
        add("KettleHandle", brass, v1.rod((a[0], ky, a[1]), (b[0], ky, b[1]), 0.028, sides=6))

    # the oven: runners at two heights, a wire rack on the lower pair
    cav = c.t(ENAMEL, 0.30, 0.75)
    for sx in (-1, 1):
        for zr in (RACK - 0.07, UPPER - 0.02):
            add("Runners", cav, box(CX + sx * CW / 2 - 0.07, CX + sx * CW / 2 + 0.07, FRONT + 0.15, FRONT + CD - 0.10, zr, zr + 0.05, e=0.0))
    y0, y1, rx = FRONT + 0.20, FRONT + CD - 0.16, CW / 2 - 0.03
    for y in (y0, y1):
        add("Rack", wire, v1.rod((CX - rx, y, RACK), (CX + rx, y, RACK), 0.03, sides=6))
    for i in range(10):
        x = CX - rx + 0.12 + i * (2 * rx - 0.24) / 9
        add("Rack", wire, v1.rod((x, y0, RACK - 0.025), (x, y1, RACK - 0.025), 0.022 if i not in (0, 9) else 0.03, sides=6))

    # the oven door: side-hung on two brass straps; a thermometer in a brass ring; a coiled grip on brass posts
    d0, d1 = f - 0.006, f + 0.12
    zc = (DZ0 + DZ1) / 2
    add("Door", iron2, chamfer(prism(FA, kit.rrect(DX, zc, DW, DZ1 - DZ0, 0.09, 2), d0, d1), width=0.035))
    add("Door_Liner", cav, chamfer(prism(FA, kit.rrect(CX, (C0 + C1) / 2, CW - 0.12, C1 - C0 - 0.12, 0.06, 2), d0 - 0.05, d0 + 0.01), width=0.02))
    dx, dz, dr = DIAL
    add("Door_DialRing", brass, lathe(FA, dx, dz, [(dr + 0.075, d1 - 0.01), (dr + 0.075, d1 + 0.035), (dr + 0.03, d1 + 0.065), (dr - 0.01, d1 + 0.045), (dr - 0.01, d1 - 0.01)], sides=28))
    add("Door_Dial", cream, lathe(FA, dx, dz, [(dr, d1 - 0.01), (dr, d1 + 0.03), (0.0, d1 + 0.03)], sides=28))
    add("Door_Needle", c.t(RED, 0.45, 0.95), prism(FA, pointer(dx, dz, dr - 0.07, 40, 0.022), d1 + 0.025, d1 + 0.045))
    add("Door_DialRing", brass, lathe(FA, dx, dz, [(0.04, d1 + 0.02), (0.04, d1 + 0.055), (0.0, d1 + 0.062)], sides=10))
    gx = DX - DW / 2 + 0.24                                          # the grip, on the opening edge
    for gz_ in (1.16, 1.94):
        add("Door_Posts", brass, lathe(FA, gx, gz_, [(0.07, d1 - 0.01), (0.045, d1 + 0.03), (0.045, d1 + 0.12), (0.0, d1 + 0.125)], sides=8))
    add("Door_Grip", wire, v1.rod((gx, -(d1 + 0.085), 1.06), (gx, -(d1 + 0.085), 2.04), 0.058, sides=10))
    for hz in (DZ0 + 0.34, DZ1 - 0.34):                              # strap hinges: a tapering strap on the door, a barrel at its edge
        x1 = DX + DW / 2
        strap = [(x1 + 0.01, hz - 0.085), (x1 + 0.01, hz + 0.085), (x1 - 0.55, hz + 0.05), (x1 - 0.66, hz), (x1 - 0.55, hz - 0.05)]
        add("Door_Strap", brass, chamfer(prism(FA, H.ccw(strap), d1 - 0.01, d1 + 0.03), width=0.012))
        add("Door_Strap", brass, v1.rod((x1 + 0.005, -(d1 + 0.015), hz - 0.12), (x1 + 0.005, -(d1 + 0.015), hz + 0.12), 0.04, sides=8))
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


def copper(p, mask):
    metal(p, mask, (0.40, 0.15, 0.08), (1.0, 0.70, 0.50))


def panel(p, m, x0, x1, z0, z1, inset, depth=0.35, light=0.22):
    """A raised border cast into a plate: a groove at `inset` from its edge and a caught line inside it."""
    if not m.any():
        return
    x, z = p.P[m][:, 0], p.P[m][:, 2]
    d = np.minimum(np.minimum(x - x0, x1 - x), np.minimum(z - z0, z1 - z))
    groove = np.exp(-((d - inset) / 0.018) ** 2)
    bead = np.exp(-((d - inset - 0.045) / 0.016) ** 2)
    col = p.colour[m] * (1 - depth * groove)[:, None]
    p.colour[m] = np.clip(1 - (1 - col) * (1 - light * bead)[:, None], 0, 1)


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    fwd, up = p.facing((0, -1, 0), 0.8), p.facing((0, 0, 1), 0.7)
    inside = H.part(p, "Body") & (np.abs(x - CX) < CW / 2 + 0.02) & (z > C0 - 0.02) & (z < C1 + 0.02) & (y > FRONT + 0.03)
    liner = inside | H.part(p, "Door_Liner", "Runners")

    # cast iron: black with a breath of blue, a little uneven as a casting is; borders cast into the doors
    iron = (H.part(p, "Body", "Door", "Fire", "Ash", "Hob", "Back", "Shelf", "Bracket", "Flue", "Legs", "Plate", "Knobs") & ~inside)
    p.vary(iron, 0.05, 0.5, seed=3)
    panel(p, H.part(p, "Door") & fwd, DX - DW / 2, DX + DW / 2, DZ0, DZ1, 0.20)
    panel(p, H.part(p, "Fire") & fwd, FX_ - FW / 2, FX_ + FW / 2, FIRE[0], FIRE[1], 0.07, depth=0.30, light=0.18)
    panel(p, H.part(p, "Ash") & fwd, FX_ - FW / 2, FX_ + FW / 2, ASH[0], ASH[1], 0.07, depth=0.30, light=0.18)
    ash = H.part(p, "Ash") & fwd                                       # three cast slots under the air wheel
    for k in range(3):
        zz = ASH[0] + 0.20 + 0.075 * k
        p.tint(ash & (np.abs(z - zz) < 0.018) & (np.abs(x - FX_) < 0.24), (0.25, 0.25, 0.28), 0.85)
    plates = H.part(p, "Plate") & up                                   # the plates: turned rings
    for px, py, r in PLATES:
        m = plates & ((x - px) ** 2 + (y - py) ** 2 < (r + 0.01) ** 2)
        if m.any():
            rr = np.hypot(x[m] - px, y[m] - py)
            ringl = 0.5 + 0.5 * np.cos(rr / 0.085 * 2 * np.pi)
            p.colour[m] = np.clip(p.colour[m] * (0.86 + 0.26 * ringl)[:, None], 0, 1)
    # the oven: pale grey enamel with dark speckles, darker to the back
    if liner.any():
        P = p.P[liner]
        speck = jp.noise(P, 0.035, 11)
        col = np.array([0.66, 0.65, 0.62])[None, :] * (0.94 + 0.12 * jp.noise(P, 0.5, 2))[:, None]
        col = np.where((speck > 0.82)[:, None], col * 0.62, col)
        p.colour[liner] = np.clip(col, 0, 1)
    # the tiles on the back: cream bricks in a green border
    bt = H.part(p, "BackTiles") & fwd
    if bt.any():
        x0, x1, z0, z1 = -1.20, HW - 0.22, HOB + 0.22, BACK - 0.20
        u, v = x[bt] - x0, z[bt] - z0
        rows = 4
        row, pitch = (z1 - z0 - 0.24) / rows, (x1 - x0 - 0.24) / 6
        uu, vv = u - 0.12, v - 0.12
        j = np.floor(vv / row)
        q = uu / pitch + 0.5 * (j % 2)
        i = np.floor(q)
        fu, fv = q - i, vv / row - j
        tone = 0.955 + 0.07 * ((np.sin(i * 12.9898 + j * 78.233) * 43758.5453) % 1.0)
        col = np.array([0.95, 0.92, 0.82])[None, :] * tone[:, None]
        shine = np.exp(-((fv - 0.80) / 0.07) ** 2) * 0.10
        col = 1 - (1 - col) * (1 - shine[:, None])
        line = (np.minimum(fu, 1 - fu) * pitch < 0.013) | (np.minimum(fv, 1 - fv) * row < 0.013)
        col = np.where(line[:, None], np.array([0.62, 0.58, 0.50]), col)
        border = (uu < 0) | (vv < 0) | (uu > x1 - x0 - 0.24) | (vv > z1 - z0 - 0.24)
        gline = border & ((np.abs(uu) < 0.012) | (np.abs(vv) < 0.012) | (np.abs(uu - (x1 - x0 - 0.24)) < 0.012) | (np.abs(vv - (z1 - z0 - 0.24)) < 0.012))
        col = np.where(border[:, None], np.array([0.16, 0.40, 0.29]), col)
        col = np.where(gline[:, None], np.array([0.62, 0.58, 0.50]), col)
        p.colour[bt] = np.clip(col, 0, 1)
    # the thermometer: a cream dial, an arc of ticks from cool to hot, a red zone
    dial = H.part(p, "Door_Dial") & fwd
    if dial.any():
        ddx, ddz = x[dial] - DIAL[0], z[dial] - DIAL[1]
        r, a = np.hypot(ddx, ddz) / DIAL[2], np.degrees(np.arctan2(ddx, ddz))
        arc = np.abs(a) < 130
        tick = arc & (np.abs(((a / 26.0 + 0.5) % 1.0) - 0.5) < 0.09) & (r > 0.66) & (r < 0.90)
        fine = arc & (np.abs(((a / 6.5 + 0.5) % 1.0) - 0.5) < 0.16) & (r > 0.80) & (r < 0.90)
        hot = (a > 78) & (a < 130) & (r > 0.50) & (r < 0.62)
        warm = (a > 0) & (a <= 78) & (r > 0.50) & (r < 0.62)
        col = p.colour[dial]
        col[warm] = np.array([0.90, 0.62, 0.16])
        col[hot] = np.array([0.80, 0.16, 0.12])
        col[tick | fine] = np.array([0.12, 0.12, 0.14])
        p.colour[dial] = col
    # the badge: an oval of green enamel with a brass sun
    badge = H.part(p, "Badge") & fwd
    if badge.any():
        ddx, ddz = x[badge] - FX_, z[badge] - 2.86
        r, a = np.hypot(ddx, ddz), np.arctan2(ddx, ddz)
        col = p.colour[badge]
        col[r < 0.115] = np.array([0.13, 0.36, 0.26])
        sun = (r < 0.040) | ((r > 0.052) & (r < 0.092) & (np.abs(((a / (2 * np.pi) * 8 + 0.5) % 1.0) - 0.5) < 0.17))
        col[sun] = np.array([0.96, 0.80, 0.38])
        p.colour[badge] = col
    # brass and copper
    bm = H.part(p, "Shoes", "FireFrame", "Latch", "Wheel", "KnobBase", "PlateRing", "Rail", "Gallery", "FlueBand", "Damper", "KettleKnob", "KettleHandle",
                "Door_DialRing", "Door_Posts", "Door_Strap")
    brass(p, bm)
    edge_ = H.part(p, "Badge") & ~fwd
    brass(p, edge_)
    wheel = H.part(p, "Wheel") & fwd                                   # the air wheel's six holes
    if wheel.any():
        ddx, ddz = x[wheel] - FX_, z[wheel] - (sum(ASH) / 2 - 0.08)
        r, a = np.hypot(ddx, ddz), np.arctan2(ddx, ddz)
        hole = (r > 0.085) & (r < 0.155) & (np.abs(((a / (2 * np.pi) * 6 + 0.5) % 1.0) - 0.5) < 0.24)
        col = p.colour[wheel]
        col[hole] = np.array([0.07, 0.06, 0.06])
        p.colour[wheel] = col
    copper(p, H.part(p, "Kettle"))
    grip = H.part(p, "Door_Grip")                                      # the grip: a coil of bright wire
    if grip.any():
        t = 0.5 + 0.5 * np.cos(z[grip] / 0.075 * 2 * np.pi)
        n = p.N[grip]
        sheen = np.clip(0.55 + 0.45 * (-n[:, 1] * 0.6 + n[:, 2] * 0.3 - np.abs(n[:, 0]) * 0.3), 0, 1)
        p.colour[grip] = np.clip((0.34 + 0.58 * t * sheen)[:, None] * np.array([1.0, 1.0, 1.04])[None, :], 0, 1)
    metal(p, H.part(p, "Rack"), (0.32, 0.33, 0.36), (0.92, 0.93, 0.95))
    H.jobs(p, c, "colour")

    before = p.colour.copy()
    H.shade(p, occlusion=0.66, light=0.22, edge=0.16)
    pale = liner | H.part(p, "Panel", "BackTiles", "Door_Dial", "Pointers")
    k = p.colour[pale].sum(axis=-1) / np.maximum(before[pale].sum(axis=-1), 1e-4)
    p.colour[pale] = np.clip(before[pale] * k[:, None], 0, 1)             # shaded, not tinted
    p.edges(0.022, 0.30, mask=bm | H.part(p, "Kettle", "Rack"))
    p.edges(0.03, 0.22, mask=iron, colour=(0.80, 0.84, 0.95))

    # the embers: bright at the bottom of the window, bars of the grate across them
    lit = H.lit(p)
    p.colour[lit] = p.base[lit]
    em = H.part(p, "Lit_Ember")
    if em.any():
        wz = sum(FIRE) / 2 - 0.04
        v = np.clip((z[em] - (wz - 0.19)) / 0.38, 0, 1)
        n = jp.noise(p.P[em] * np.array([1.0, 1.0, 1.6]), 0.11, 4)
        heat = np.clip(1.15 - 1.0 * v + 0.55 * (n - 0.5), 0, 1)
        col = np.array([0.42, 0.06, 0.02])[None, :] * (1 - heat[:, None]) + np.array([1.0, 0.72, 0.22])[None, :] * heat[:, None]
        col = np.where((heat > 0.86)[:, None], np.array([1.0, 0.93, 0.62]), col)
        bars = (np.abs(((x[em] - FX_) / 0.125 + 0.5) % 1.0 - 0.5) < 0.11) & fwd[em]
        col = np.where(bars[:, None], col * 0.22, col)
        p.colour[em] = np.clip(col, 0, 1)
    H.jobs(p, c, "lit")
    rest = ~lit
    p.spill(em, (1.0, 0.55, 0.18), radius=0.55, amount=0.55, onto=rest & H.part(p, "Fire", "FireFrame", "Latch", "Body"), points=200)
