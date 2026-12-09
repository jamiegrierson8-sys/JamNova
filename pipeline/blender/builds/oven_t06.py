"""Oven tier 6 (C77): the chef's range.

A restaurant range brought home: brushed stainless steel, six gas burners under heavy cast-iron
grates, six big signal-orange knobs either side of a temperature display, an orange enamel oven
door with a wide window and a full-width steel bar that carries a striped towel. Over the back
burners hangs a salamander grill, its element glowing in its mouth, and on the shelf above it
stand a stockpot and an orange casserole.

What matters, in order: the glowing salamander over six burners (the silhouette and the idea, from
across the room), the orange door and knobs on steel (the kitchen it belongs to), the door that
opens onto a graphite cavity with racks and a lamp (the game's use of it).

The front is at -Y, the back flat against the wall at y = 0; 3.9 wide in the 4.0 slot. The grates'
tops are level with the worktops at 3.20; the shelf is at 5.45.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, FX, UP, box, chamfer, jp, kit, lathe, prism, rect, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "ovens", "oven-tier-06-v1", "OVEN06", 6.3
METAL, ENAMEL, IRON, CAVITY, WINDOW, BULB, SCREEN, EMBER, CLOTH = (H.X[i] for i in range(9))
HW, FRONT, HOB = 1.95, -2.60, 3.20                              # half the width, the front face, the grates' tops
FOOT, DECK, TRAY = 0.36, 3.00, 3.045                            # under the body; the body's top; the hob tray's top
C0, C1, CW, CD = 1.04, 2.56, 3.0, 2.20                          # the cavity: floor, roof, width, depth from the front
HINGE = (0.0, FRONT - 0.05, 0.94)
RACK, UPPER, LOWER = 1.48, 2.02, 1.20
PF = -FRONT + 0.06                                              # the control panel's face, as a depth towards -Y
KNOBS, KZ = (-1.62, -1.14, -0.66, 0.66, 1.14, 1.62), 2.825
COLS, ROWS = (-1.26, 0.0, 1.26), (-1.92, -0.84)                 # the burners
GY0, GY1, GMID = -2.46, -0.30, -1.38                            # the grates, front to back
SAL = (4.62, 5.30, -1.03)                                       # the salamander: bottom, top, front
SLOT = (4.93, 3.30, 0.36, 0.78)                                 # its mouth: middle height, width, height, depth
SHELF = 5.45
POT, DUTCH = (-1.02, -0.56), (0.92, -0.56)
BAR = (2.40, -2.775, 0.04)                                      # the door's bar: height, y, radius
TOWEL = (0.45, 1.17)
PANS = [(COLS[0], ROWS[0]), (COLS[2], ROWS[0]), (COLS[0], ROWS[1]), (COLS[2], ROWS[1]), (COLS[1], ROWS[0]), (COLS[1], ROWS[1])]
MOVING = {"Door": dict(parts=["Door*"], at=HINGE, axis=(1, 0, 0), open=84, range=(0, 84), note="drops forward and down")}
ATTACH = {"Tray": dict(at=(0.0, FRONT + 1.15, RACK + 0.03), yaw=0.0, note="a tray's middle, on the middle rack"),
          "Tray2": dict(at=(0.0, FRONT + 1.15, UPPER + 0.03), yaw=0.0, note="a second tray, on the upper rack"),
          "Food": dict(at=(0.0, FRONT + 1.15, RACK + 0.06), yaw=0.0, note="food standing on the middle rack"),
          **{f"Pan{i + 1}": dict(at=(x, y, HOB + 0.005), yaw=0.0, note="on a burner's grate" + ("" if i < 4 else " (a middle burner)")) for i, (x, y) in enumerate(PANS)}}
WEIGHTS = {"Body": 0.8, "Door": 1.2, "Door_Window": 1.1, "Door_Towel": 1.0, "Panel": 1.4, "Knob": 1.3, "Lit_Display": 2.2, "Riser": 0.8, "Sal": 1.0, "Hob": 0.7,
           "Grate": 0.6, "Rack": 0.4, "Runners": 0.4, "Legs": 0.4, "Cheek": 0.6, "Shelf": 0.7, "Pot": 0.9, "Dutch": 1.0, "Kick": 0.9, "Door_Liner": 0.5}
INFO = dict(tier=6, name="Chef's six-burner range", category="oven", slot="4.0 x 2.6; grates at 3.20; shelf at 5.45, 6.3 with its pots",
            notes="OVEN06_Door turns about the x axis at its bottom edge (0 to 84 degrees). The cavity is 3.0 wide, 2.2 deep, 1.52 high, with racks at three heights. "
                  "Six burners: Pan1 to Pan4 are the four corner burners (front left, front right, back left, back right, as the other tiers), Pan5 and Pan6 the middle pair. "
                  "The salamander's underside is 1.4 above the grates.")
VIEWS = [("front left", (-0.7, -1.0, 0.5)), ("front right", (0.8, -1.0, 0.35)), ("above", (-0.2, -0.6, 1.3)), ("side", (1.0, -0.15, 0.3))]

LO, HI = np.array([0.33, 0.34, 0.36]), np.array([0.93, 0.94, 0.95])


def pointer(cx, cy, r, turn, w=0.03):
    """A knob's bar grip: a bar through the middle, radius r, turned `turn` degrees clockwise from straight up."""
    a = math.radians(turn)
    u, s = (math.sin(a), math.cos(a)), (math.cos(a), -math.sin(a))
    q = [(-w, -r), (w, -r), (w * 0.8, r), (-w * 0.8, r)]
    return [(cx + x * s[0] + y * u[0], cy + x * s[1] + y * u[1]) for x, y in q]


def drape(yc, zc, r, t, front, back):
    """A towel over a bar, seen from its end: an upside-down U of thickness t round a bar of radius r at (yc, zc), its flaps hanging to `front` and `back`."""
    a, b = r - 0.004, r - 0.004 + t
    pts = [(yc - b, front), (yc - a, front)]
    pts += [(yc - a * math.cos(math.radians(k)), zc + a * math.sin(math.radians(k))) for k in range(0, 181, 30)]
    pts += [(yc + a, back), (yc + b, back)]
    pts += [(yc + b * math.cos(math.radians(k)), zc + b * math.sin(math.radians(k))) for k in range(0, 181, 30)]
    return pts


def make():
    c = H.Asset(MOD)
    add = c.add
    steel, steel2 = c.t(METAL, 0.45, 0.95), c.t(METAL, 0.30, 0.80)
    orange, iron, cloth = c.t(ENAMEL, 0.45, 0.95), c.t(IRON, 0.25, 0.75), c.t(CLOTH, 0.55, 0.98)
    f = -FRONT

    # the body: a steel box on four legs, the cavity cut into its front, a louvred kick panel under the door
    body = c.body("Body", chamfer(box(-HW, HW, FRONT, 0.0, FOOT, DECK, e=0.0), width=0.03), steel)
    body.pocket(FA, f, rect(0, (C0 + C1) / 2, CW, C1 - C0), depth=CD)
    body.seat("Kick", FA, f, H.cutrect(0, 0.65, 3.50, 0.40, 0.04), steel2, depth=0.03, proud=0.02)
    for sx in (-1, 1):
        for y in (FRONT + 0.30, -0.30):
            add("Legs", steel, lathe(UP, sx * (HW - 0.30), y, [(0.115, 0.0), (0.115, 0.08), (0.07, 0.10), (0.07, FOOT + 0.02)], sides=12))

    # the hob: a black tray inside a steel rim; six burners; three heavy grates, each over a pair of burners
    add("Hob", iron, box(-HW + 0.05, HW - 0.05, FRONT + 0.04, -0.12, DECK - 0.02, TRAY, e=0.0))
    add("Rim", steel, chamfer(box(-HW - 0.02, HW + 0.02, FRONT - 0.10, FRONT + 0.06, DECK - 0.04, DECK + 0.12, e=0.0), width=0.03))
    for sx in (-1, 1):
        a, b = sorted((sx * (HW - 0.07), sx * (HW + 0.014)))
        add("Rim", steel, box(a, b, FRONT + 0.05, -0.12, DECK - 0.03, DECK + 0.114, e=0.0))
    for bx, by in PANS:
        add("Burner", steel2, lathe(UP, bx, by, [(0.25, TRAY - 0.005), (0.25, TRAY + 0.03), (0.17, TRAY + 0.055), (0.17, TRAY + 0.09), (0.0, TRAY + 0.09)], sides=16))
        add("Cap", iron, lathe(UP, bx, by, [(0.13, TRAY + 0.085), (0.13, TRAY + 0.12), (0.09, TRAY + 0.13), (0.0, TRAY + 0.13)], sides=12))
    g0, g1, g2, g3 = TRAY - 0.015, HOB, HOB - 0.006, HOB - 0.012
    for cx in COLS:
        for sx in (-1, 1):
            a, b = sorted((cx + sx * 0.51, cx + sx * 0.58))
            add("Grate", iron, box(a, b, GY0, GY1, g0, g1, e=0.0))
        for y in (GY0 + 0.035, GMID, GY1 - 0.035):
            add("Grate", iron, box(cx - 0.52, cx + 0.52, y - 0.035, y + 0.035, g0 + 0.04, g2, e=0.0))
        for by, (ya, yb) in zip(ROWS, ((GY0 + 0.06, GMID - 0.025), (GMID + 0.025, GY1 - 0.06))):
            for sx in (-1, 1):
                a, b = sorted((cx + sx * 0.19, cx + sx * 0.52))
                add("Grate", iron, box(a, b, by - 0.03, by + 0.03, g0 + 0.06, g3, e=0.0))
            add("Grate", iron, box(cx - 0.03, cx + 0.03, ya, by - 0.19, g0 + 0.06, g3, e=0.0))
            add("Grate", iron, box(cx - 0.03, cx + 0.03, by + 0.19, yb, g0 + 0.06, g3, e=0.0))

    # the controls: a steel band, three orange knobs either side of the display
    add("Panel", steel, chamfer(box(-HW - 0.01, HW + 0.01, -PF, FRONT + 0.02, 2.66, DECK - 0.015, e=0.0), width=0.02))
    for i, x in enumerate(KNOBS):
        add("Bezel", steel2, lathe(FA, x, KZ, [(0.205, PF - 0.01), (0.205, PF + 0.025), (0.13, PF + 0.025)], sides=18))
        add("Knob", orange, lathe(FA, x, KZ, [(0.15, PF + 0.015), (0.15, PF + 0.07), (0.17, PF + 0.085), (0.17, PF + 0.125), (0.13, PF + 0.155), (0.0, PF + 0.155)], sides=16))
        add("Pointer", cloth, prism(FA, pointer(x, KZ, 0.135, (0, 0, 140, 0, 215, 0)[i]), PF + 0.15, PF + 0.18))
    add("Lit_Display", kit.flat(SCREEN, 0.3), box(-0.37, 0.37, -PF - 0.012, -PF + 0.01, KZ - 0.125, KZ + 0.125, e=0.0))
    add("Bezel", steel2, H.ring(FA, kit.rrect(0, KZ, 0.90, 0.38, 0.06, 2), kit.rrect(0, KZ, 0.72, 0.23, 0.03, 2), PF - 0.01, PF + 0.03))

    # the back: a steel riser, two cheeks, and between them the salamander with its glowing mouth; a shelf over all
    add("Riser", steel, box(-HW + 0.008, HW - 0.008, -0.13, -0.006, DECK - 0.01, SHELF - 0.05, e=0.0))
    for sx in (-1, 1):
        a, b = sorted((sx * (HW - 0.09), sx * (HW - 0.002)))
        add("Cheek", steel, prism(FX, [(-1.06, 4.55), (-0.12, 3.92), (-0.12, SHELF - 0.05), (-1.06, SHELF - 0.05)], a, b))
    z0, z1, yf = SAL
    sal = c.body("Sal", chamfer(box(-HW + 0.08, HW - 0.08, yf, -0.12, z0, z1, e=0.0), width=0.025), steel)
    sz, sw, sh, sd = SLOT
    sal.pocket(FA, -yf, rect(0, sz, sw, sh), depth=sd)
    add("Lit_Element", kit.flat(EMBER, 0.55), box(-sw / 2 + 0.10, sw / 2 - 0.10, yf + 0.10, yf + sd - 0.08, sz + sh / 2 - 0.05, sz + sh / 2 + 0.01, e=0.0))
    for y in (yf + 0.12, yf + sd - 0.14):
        add("SalRack", steel2, v1.rod((-sw / 2 - 0.01, y, sz - 0.10), (sw / 2 + 0.01, y, sz - 0.10), 0.022, sides=6))
    for i in range(9):
        x = -sw / 2 + 0.25 + i * (sw - 0.5) / 8
        add("SalRack", steel2, v1.rod((x, yf + 0.11, sz - 0.112), (x, yf + sd - 0.13, sz - 0.112), 0.018, sides=5))
    add("SalTray", steel, chamfer(box(-1.50, 1.50, yf - 0.05, yf + 0.01, z0 + 0.03, z0 + 0.12, e=0.0), width=0.015))
    for sx in (-1, 1):
        add("SalTray", steel, box(sx * 0.48 - 0.025, sx * 0.48 + 0.025, yf - 0.10, yf - 0.04, z0 + 0.055, z0 + 0.095, e=0.0))
    add("SalTray", steel, v1.rod((-0.58, yf - 0.10, z0 + 0.075), (0.58, yf - 0.10, z0 + 0.075), 0.03, sides=8))
    add("Shelf", steel, chamfer(box(-HW - 0.03, HW + 0.03, -1.12, -0.006, SHELF - 0.07, SHELF, e=0.0), width=0.02))
    for x in (-HW + 0.12, 0.0, HW - 0.12):
        add("Rail", steel, v1.rod((x, -1.05, SHELF - 0.01), (x, -1.05, SHELF + 0.15), 0.022, sides=6))
    add("Rail", steel, v1.rod((-HW + 0.06, -1.05, SHELF + 0.15), (HW - 0.06, -1.05, SHELF + 0.15), 0.028, sides=8))

    # on the shelf: a steel stockpot and an orange cast-iron casserole
    px, py = POT
    z = SHELF - 0.01
    add("Pot", steel, lathe(UP, px, py, [(0.0, z), (0.42, z), (0.44, z + 0.03), (0.44, z + 0.64), (0.47, z + 0.66), (0.47, z + 0.69), (0.0, z + 0.69)], sides=18))
    add("Pot", steel, lathe(UP, px, py, [(0.45, z + 0.68), (0.45, z + 0.71), (0.30, z + 0.76), (0.07, z + 0.78), (0.0, z + 0.78)], sides=18))
    add("PotKnob", iron, lathe(UP, px, py, [(0.05, z + 0.77), (0.08, z + 0.82), (0.08, z + 0.85), (0.0, z + 0.86)], sides=10))
    for sx in (-1, 1):
        a, b = sorted((px + sx * 0.42, px + sx * 0.58))
        add("PotKnob", iron, box(a, b, py - 0.12, py + 0.12, z + 0.50, z + 0.55, e=0.0))
    px, py = DUTCH
    add("Dutch", orange, lathe(UP, px, py, [(0.0, z), (0.36, z), (0.42, z + 0.06), (0.43, z + 0.30), (0.46, z + 0.32), (0.46, z + 0.36), (0.0, z + 0.36)], sides=18))
    add("Dutch", orange, lathe(UP, px, py, [(0.45, z + 0.35), (0.45, z + 0.385), (0.30, z + 0.45), (0.10, z + 0.47), (0.0, z + 0.47)], sides=18))
    add("PotKnob", iron, lathe(UP, px, py, [(0.05, z + 0.46), (0.085, z + 0.50), (0.085, z + 0.535), (0.0, z + 0.545)], sides=10))
    for sx in (-1, 1):
        a, b = sorted((px + sx * 0.44, px + sx * 0.60))
        add("Dutch", orange, box(a, b, py - 0.13, py + 0.13, z + 0.27, z + 0.33, e=0.0))

    # the cavity: runners at three heights, wire racks on the upper two, a lamp
    dark = c.t(CAVITY, 0.35, 0.80)
    y0, y1, rx = FRONT + 0.20, FRONT + CD - 0.16, CW / 2 - 0.03
    for sx in (-1, 1):
        for zr in (LOWER, RACK, UPPER):
            add("Runners", dark, box(sx * CW / 2 - 0.07, sx * CW / 2 + 0.07, FRONT + 0.15, FRONT + CD - 0.10, zr - 0.075, zr - 0.025, e=0.0))
    for zr in (RACK, UPPER):
        for y in (y0, y1):
            add("Rack", steel2, v1.rod((-rx, y, zr), (rx, y, zr), 0.03, sides=6))
        for i in range(11):
            x = -rx + 0.12 + i * (2 * rx - 0.24) / 10
            add("Rack", steel2, v1.rod((x, y0, zr - 0.012), (x, y1, zr - 0.012), 0.022 if i not in (0, 10) else 0.03, sides=5))
    add("Lit_Bulb", kit.flat(BULB, 0.95), lathe(FA, 1.10, C1 - 0.26, [(0.11, f - CD - 0.02), (0.11, f - CD + 0.04), (0.07, f - CD + 0.09), (0.0, f - CD + 0.10)], sides=10))

    # the door: hinged along its bottom edge; orange enamel, a wide window in a steel frame, a full-width bar with a towel on it
    d0, d1 = f - 0.006, f + 0.08
    door = c.body("Door", chamfer(prism(FA, kit.rrect(0, 1.78, 3.62, 1.66, 0.06, 2), d0, d1), width=0.025), orange)
    door.seat("Door_Window", FA, d1, kit.rrect(0, 1.70, 2.50, 0.86, 0.10, 3), c.t(WINDOW, 0.30, 0.80), depth=0.04, proud=-0.012)
    add("Door_Trim", steel, H.ring(FA, kit.rrect(0, 1.70, 2.70, 1.06, 0.15, 3), kit.rrect(0, 1.70, 2.48, 0.84, 0.09, 3), d1 - 0.01, d1 + 0.025))
    add("Door_Liner", dark, chamfer(prism(FA, kit.rrect(0, 1.80, 2.90, 1.44, 0.06, 2), d0 - 0.05, d0 + 0.01), width=0.02))
    bz, by, br = BAR
    for sx in (-1, 1):
        add("Door_Handle", steel, chamfer(box(sx * 1.48 - 0.055, sx * 1.48 + 0.055, by - 0.01, -d1 + 0.01, bz - 0.05, bz + 0.05, e=0.0), width=0.015))
    add("Door_Handle", steel, v1.rod((-1.66, by, bz), (1.66, by, bz), br, sides=10))
    add("Door_Towel", cloth, prism(FX, drape(by, bz, br, 0.03, 1.62, 1.98), TOWEL[0], TOWEL[1]))
    return c.done()


def steel(p, mask, grain=0, lift=0.0):
    """Brushed stainless, painted by what it mirrors: tops bright, undersides dark, sides a step down; a fine brush along `grain`."""
    if not mask.any():
        return
    n = p.N[mask]
    t = 0.50 + 0.26 * np.clip(n[:, 2], 0, 1) - 0.34 * np.clip(-n[:, 2], 0, 1) - 0.12 * np.abs(n[:, 0]) + lift
    p.colour[mask] = LO[None, :] + (HI - LO)[None, :] * np.clip(t, 0, 1)[:, None]
    jp.brushed(p, mask, axis=grain, amount=0.014)


def sheen(p, mask, coord, a, b, bands=((0.22, 0.13, 0.13), (0.72, 0.10, 0.10), (0.46, 0.07, -0.11))):
    """Soft reflections on a big steel plate: light and dark bands across `coord` between a and b, each (middle, width, amount)."""
    if not mask.any():
        return
    u = (coord[mask] - a) / (b - a)
    k = sum(amt * np.exp(-((u - m) / w) ** 2) for m, w, amt in bands)
    p.colour[mask] = np.clip(p.colour[mask] * (1 + k)[:, None], 0, 1)


SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abfgcd", "-": "g"}


def digits(p, mask, text, cx, cz, h, colour, off=None):
    """Seven-segment figures on the texels of `mask` (in the x-z plane): `text` centred on (cx, cz), each figure h tall. Unlit segments show faintly in `off`."""
    if not mask.any():
        return
    w, pitch, t = 0.50 * h, 0.74 * h, 0.13 * h
    x, z = p.P[mask][:, 0], p.P[mask][:, 2]
    seg = dict(a=(0, h / 2 - t / 2, w / 2, t / 2), g=(0, 0, w / 2, t / 2), d=(0, -h / 2 + t / 2, w / 2, t / 2), f=(-w / 2 + t / 2, h / 4, t / 2, h / 4), b=(w / 2 - t / 2, h / 4, t / 2, h / 4),
               e=(-w / 2 + t / 2, -h / 4, t / 2, h / 4), c=(w / 2 - t / 2, -h / 4, t / 2, h / 4))
    col = p.colour[mask]
    x0 = cx - pitch * (len(text) - 1) / 2
    for i, ch in enumerate(text):
        u, v = x - (x0 + i * pitch), z - cz
        for name, (sx, sz, hw, hh) in seg.items():
            m = (np.abs(u - sx) < hw * 0.92) & (np.abs(v - sz) < hh * 0.92)
            if name in SEG.get(ch, ""):
                col[m] = np.array(colour)
            elif off is not None:
                col[m] = np.array(off)
    p.colour[mask] = col


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    fwd, up = p.facing((0, -1, 0), 0.8), p.facing((0, 0, 1), 0.7)
    inside = H.part(p, "Body") & (np.abs(x) < CW / 2 + 0.02) & (z > C0 - 0.02) & (z < C1 + 0.02) & (y > FRONT + 0.03)
    liner = inside | H.part(p, "Door_Liner", "Runners")
    sz, sw, sh, sd = SLOT
    mouth = H.part(p, "Sal") & (np.abs(x) < sw / 2 + 0.01) & (np.abs(z - sz) < sh / 2 + 0.01) & (y > SAL[2] + 0.02)

    # steel, by what it mirrors; the big plates carry soft upright reflections
    metal = (H.part(p, "Body") & ~inside) | H.part(p, "Panel", "Rim", "Riser", "Cheek", "Sal", "SalTray", "SalRack", "Shelf", "Rail", "Legs", "Bezel", "Door_Trim", "Door_Handle",
                                                   "Pot", "Burner", "Rack", "Kick")
    steel(p, metal)
    sheen(p, H.part(p, "Riser") & fwd, x, -HW, HW)
    sheen(p, H.part(p, "Sal") & fwd & ~mouth, x, -HW, HW, bands=((0.30, 0.16, 0.12), (0.80, 0.08, 0.08), (0.55, 0.08, -0.10)))
    sheen(p, H.part(p, "Panel") & fwd, x, -HW, HW, bands=((0.16, 0.10, 0.10), (0.62, 0.14, 0.10), (0.40, 0.06, -0.10)))
    sheen(p, H.part(p, "Body") & ~inside & (np.abs(p.N[..., 0]) > 0.8), y, FRONT, 0.0, bands=((0.3, 0.2, 0.10), (0.75, 0.1, -0.08)))
    pot = H.part(p, "Pot")
    if pot.any():                                                          # a pot's wall: a bright streak down it, as a cylinder shows
        a = np.arctan2(y[pot] - POT[1], x[pot] - POT[0])
        k = 0.22 * np.exp(-((a + 2.0) / 0.35) ** 2) - 0.12 * np.exp(-((a + 1.1) / 0.3) ** 2)
        p.colour[pot] = np.clip(p.colour[pot] * (1 + k)[:, None], 0, 1)
    p.fill(H.part(p, "Legs") & (z < 0.085), (0.10, 0.10, 0.11))             # rubber feet
    # the kick panel: louvres
    kick = H.part(p, "Kick") & fwd
    if kick.any():
        v = ((z[kick] - 0.45) / 0.066) % 1.0
        inx = np.abs(x[kick]) < 1.62
        col = p.colour[kick]
        p.colour[kick] = np.clip(np.where(inx[:, None], col * (0.42 + 0.62 * v)[:, None], col), 0, 1)
    # the salamander's vents: a row of slots over its mouth
    vents = H.part(p, "Sal") & fwd & (np.abs(z - (SAL[1] - 0.085)) < 0.035) & (np.abs(x) < 1.5) & (((x + 1.5) / 0.20) % 1.0 < 0.62)
    p.tint(vents, (0.10, 0.10, 0.12), 0.85)
    p.fill(mouth, (0.17, 0.09, 0.07))
    p.fill(H.part(p, "SalRack"), (0.30, 0.24, 0.22))
    # cast iron and the tray: matt black, the tray a touch lighter so the grates stand off it
    p.vary(H.part(p, "Grate", "Cap", "PotKnob"), 0.03, 0.5, seed=4)
    hob = H.part(p, "Hob")
    p.fill(hob, (0.17, 0.17, 0.19))
    p.fill(H.part(p, "Burner") & up & (z > TRAY + 0.08), (0.62, 0.52, 0.30))  # the burner heads: brass
    # orange enamel: clean, with one soft slanting reflection across the door
    enamel = H.part(p, "Door", "Knob", "Dutch")
    p.vary(enamel, 0.02, 1.1, seed=3)
    face = H.part(p, "Door") & fwd
    if face.any():
        t = x[face] + 0.8 * z[face]
        k = 0.16 * np.exp(-((t - 0.9) / 0.34) ** 2) + 0.10 * np.exp(-((t - 1.75) / 0.10) ** 2)
        p.colour[face] = 1 - (1 - p.colour[face]) * (1 - k)[:, None]
    back = H.part(p, "Door") & p.facing((0, 1, 0), 0.8)
    p.fill(back, (0.20, 0.21, 0.24))
    d = H.part(p, "Dutch")
    if d.any():
        a = np.arctan2(y[d] - DUTCH[1], x[d] - DUTCH[0])
        k = 0.22 * np.exp(-((a + 2.0) / 0.3) ** 2)
        p.colour[d] = 1 - (1 - p.colour[d]) * (1 - k)[:, None]
    # the cavity: graphite enamel with pale speckles; a fan's grille on its back wall
    if liner.any():
        P = p.P[liner]
        speck = jp.noise(P, 0.035, 11)
        col = np.array([0.15, 0.16, 0.19])[None, :] * (0.9 + 0.3 * jp.noise(P, 0.5, 2))[:, None]
        col = np.where((speck > 0.82)[:, None], col * 0.6 + np.array([0.80, 0.82, 0.86]) * 0.4, col)
        p.colour[liner] = np.clip(col, 0, 1)
    fan = inside & fwd & (y > FRONT + CD - 0.05)
    if fan.any():
        r = np.hypot(x[fan], z[fan] - (C0 + C1) / 2)
        ringm = (r < 0.52) & ((r / 0.085) % 1.0 < 0.45)
        col = p.colour[fan]
        col[ringm] = np.array([0.05, 0.05, 0.06])
        col[(r > 0.52) & (r < 0.57)] = np.array([0.45, 0.47, 0.50])
        p.colour[fan] = col
    # the window: dark glass, warm low down where the lamp shows through, two slanted streaks of reflection
    win = H.part(p, "Door_Window")
    if win.any():
        P = p.P[win]
        t = P[:, 0] + 0.9 * P[:, 2]
        streak = np.clip(1 - np.abs(t - 1.20) / 0.18, 0, 1) * 0.28 + np.clip(1 - np.abs(t - 1.62) / 0.06, 0, 1) * 0.20
        glow = np.clip(1 - np.hypot(P[:, 0] - 0.7, (P[:, 2] - 1.55) * 1.6) / 1.3, 0, 1)
        base = np.array([0.06, 0.07, 0.09])[None, :] + glow[:, None] * np.array([0.34, 0.16, 0.03])
        p.colour[win] = np.clip(base + streak[:, None] * np.array([0.80, 0.90, 1.0]), 0, 1)
    # the towel: white, two orange stripes near each hem
    towel = H.part(p, "Door_Towel")
    if towel.any():
        hem = np.where(y[towel] < BAR[1], z[towel] - 1.62, z[towel] - 1.98)
        stripe = ((hem > 0.07) & (hem < 0.14)) | ((hem > 0.18) & (hem < 0.21))
        col = p.colour[towel]
        col[stripe & (z[towel] < BAR[0] - 0.05)] = np.array([0.93, 0.36, 0.08])
        p.colour[towel] = col
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.70, light=0.18, edge=0.10)
    p.edges(0.02, 0.26, mask=H.part(p, "Panel", "Rim", "Shelf", "Rail", "Bezel", "Door_Trim", "Door_Handle", "SalTray", "Cheek", "Rack", "Legs", "Pot"))
    p.edges(0.018, 0.30, mask=H.part(p, "Grate", "Cap"))

    lit = H.lit(p)
    p.colour[lit] = p.base[lit]
    disp = H.part(p, "Lit_Display") & fwd
    digits(p, disp, "180", -0.03, KZ, 0.16, (1.0, 0.56, 0.12), off=(0.10, 0.06, 0.04))
    p.fill(disp & (np.hypot(x - 0.27, z - (KZ + 0.05)) < 0.018), (1.0, 0.56, 0.12))          # a degree mark
    el = H.part(p, "Lit_Element")
    if el.any():                                                           # the element: bright bars across a darker glow
        bars = (np.abs(((y[el] - SAL[2]) / 0.10) % 1.0 - 0.5) < 0.30)
        col = p.colour[el]
        col[~bars] = col[~bars] * np.array([0.78, 0.36, 0.22])
        p.colour[el] = col
    H.jobs(p, c, "lit")
    rest = ~lit
    p.spill(H.part(p, "Lit_Bulb"), (1.0, 0.80, 0.45), radius=2.4, amount=0.50, onto=rest & (liner | H.part(p, "Rack")), points=300)
    p.spill(el, (1.0, 0.36, 0.06), radius=0.9, amount=0.85, onto=rest & (H.part(p, "Sal", "SalRack", "SalTray")), points=300)
    p.spill(H.part(p, "Lit_Display"), (1.0, 0.55, 0.15), radius=0.25, amount=0.30, onto=rest & H.part(p, "Bezel", "Panel"), points=80)
