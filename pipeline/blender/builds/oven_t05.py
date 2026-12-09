"""Oven tier 5 (C77): the creator's range.

A wide range cooker in deep teal enamel under a hammered copper hood. Four gas burners with copper
caps under cast-iron grates; a dark control strip with four copper knobs and a round oven gauge;
a door with a wide window and a copper towel rail; a warming drawer on copper feet. Behind the hob
the cream tiles of the kitchen run up the wall to the hood, with a copper rail of hanging things
(a ladle, a whisk, a small pan, an oven mitt) in the hood's warm light.

What matters, in order: the copper hood over teal (the silhouette, from across the room), the
copper against teal on the front (knobs, rail, gauge), the door that opens onto a lit cavity
with a rack (the game's use of it).

The front is at -Y, the back flat against the wall at y = 0; 3.8 wide in the 4.0 slot. The hob is
level with the worktops at 3.20; the hood hangs from 6.0 to 8.0.
"""
import math
import sys

import numpy as np

import counter_t05 as K5
import props_v1 as H
from props_v1 import FA, UP, Frame, box, chamfer, jp, kit, lathe, prism, rect, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "ovens", "oven-tier-05-v1", "OVEN05", 8.0
TEAL, BLOCK, COPPER, CREAM, DARK, LED, CAVITY, WINDOW, RED, PLATE = (H.X[i] for i in range(10))
HW, FRONT, HOB = 1.90, -2.60, 3.20
FOOT, BODY1 = 0.30, 3.13                                         # the feet's height; the body's top, under the hob plate
C0, C1, CW, CD = 1.10, 2.52, 3.0, 2.20                           # the cavity: floor, roof, width, depth from the front
HINGE = (0.0, FRONT - 0.06, 1.04)
RACK, UPPER = 1.50, 2.06
DRAWER = (0.66, 3.44, 0.50)                                      # the warming drawer's front: middle height, width, height
PANEL, KNOBZ = (2.64, 3.08), 2.86
ROW, ROWS, PITCH = 0.40, 7, 0.38                                 # the tiles behind the hob
HOOD0, HOOD1, FLUE = HOB + ROW * ROWS, 7.22, 8.0                 # the hood's mouth, its shoulder, the top of its flue
RAIL = 5.25
RINGS = [(-0.88, -1.92), (0.88, -1.92), (-0.88, -0.90), (0.88, -0.90)]
GRATE = HOB + 0.10                                               # the top of the grates
MOVING = {"Door": dict(parts=["Door*"], at=HINGE, axis=(1, 0, 0), open=84, range=(0, 84), note="drops forward and down")}
ATTACH = {"Tray": dict(at=(0.0, FRONT + 1.15, RACK + 0.03), yaw=0.0, note="a tray's middle, on the rack"),
          "Tray2": dict(at=(0.0, FRONT + 1.15, UPPER + 0.05), yaw=0.0, note="a second tray, slid onto the upper runners"),
          "Food": dict(at=(0.0, FRONT + 1.15, RACK + 0.06), yaw=0.0, note="food standing on the rack"),
          **{f"Pan{i + 1}": dict(at=(x, y, GRATE + 0.005), yaw=0.0, note="on a burner's grate") for i, (x, y) in enumerate(RINGS)}}
WEIGHTS = {"Body": 0.9, "Door": 1.1, "Door_Window": 1.1, "Panel": 1.3, "Knobs": 1.2, "Gauge": 1.8, "Splash": 0.9, "SplashBack": 0.15, "Drawer": 1.2, "Hood": 1.0, "HoodBand": 1.1,
           "Flue": 0.6, "Rack": 0.5, "Runners": 0.5, "Hob": 0.9, "Grate": 0.6, "Mitt": 1.2}
INFO = dict(tier=5, name="Creator's range and copper hood", category="oven", slot="4.0 x 2.6; hob at 3.20; hood from 6.0 to 8.0",
            notes="OVEN05_Door turns about the x axis at its bottom edge (0 to 84 degrees). The cavity is 3.0 wide, 2.2 deep, 1.42 high. "
                  "The hood (3.84 wide, 1.9 deep) hangs on the tiled back; pans on the back burners have 2.7 clear under it.")
VIEWS = [("front left", (-0.7, -1.0, 0.5)), ("front right", (0.8, -1.0, 0.35)), ("above", (-0.2, -0.6, 1.3)), ("side", (1.0, -0.15, 0.3))]


def pointer(cx, cy, r, turn, w=0.02, tail=0.04):
    """A pointer or a needle: a bar from the middle to radius r, turned `turn` degrees clockwise from straight up."""
    a = math.radians(turn)
    u, s = (math.sin(a), math.cos(a)), (math.cos(a), -math.sin(a))
    q = [(-w, -tail), (w, -tail), (w * 0.5, r), (-w * 0.5, r)]
    return [(cx + x * s[0] + y * u[0], cy + x * s[1] + y * u[1]) for x, y in q]


def mitt(cx, z1):
    """An oven mitt hanging by its cuff from z1: the front outline."""
    pts = [(-0.17, 0.0), (0.17, 0.0), (0.18, -0.30), (0.30, -0.36), (0.36, -0.52), (0.30, -0.62), (0.21, -0.58), (0.21, -0.86), (0.10, -1.0), (-0.08, -1.0), (-0.20, -0.86), (-0.21, -0.40)]
    return [(cx + x, z1 + z) for x, z in reversed(pts)]


def make():
    c = H.Asset(MOD)
    add = c.add
    teal, copper_, cream = c.t(TEAL, 0.42, 0.95), c.t(COPPER, 0.40, 0.98), c.t(CREAM, 0.50, 0.98)
    dark, plate_ = c.t(DARK, 0.25, 0.70), c.t(PLATE, 0.30, 0.80)
    f, zc = -FRONT, (FOOT + BODY1) / 2

    # the body: one enamel box with the cavity cut into its front; a warming drawer; four copper feet
    body = c.body("Body", chamfer(prism(FA, kit.rrect(0, zc, 2 * HW, BODY1 - FOOT, 0.07, 2), 0.0, f), width=0.03), teal)
    body.pocket(FA, f, rect(0, (C0 + C1) / 2, CW, C1 - C0), depth=CD)
    body.seat("Drawer", FA, f, H.cutrect(0, DRAWER[0], DRAWER[1], DRAWER[2], 0.05), teal, depth=0.03, proud=0.03)
    add("Pull", copper_, K5.cup(0.0, DRAWER[0] + 0.02, y=FRONT - 0.03, w=0.95))
    for sx in (-1, 1):
        for y in (FRONT + 0.30, -0.30):
            add("Legs", copper_, lathe(UP, sx * (HW - 0.30), y, [(0.085, 0.0), (0.11, 0.04), (0.075, 0.12), (0.15, FOOT + 0.02)], sides=10))

    # the hob: a dark steel plate; four burners, each a dark crown under a copper cap; two cast-iron grates
    add("Hob", plate_, chamfer(box(-HW - 0.03, HW + 0.03, FRONT - 0.05, -0.012, BODY1 - 0.01, HOB, e=0.0), width=0.025))
    for x, y in RINGS:
        add("Burner", dark, lathe(UP, x, y, [(0.30, HOB - 0.01), (0.30, HOB + 0.022), (0.24, HOB + 0.04), (0.0, HOB + 0.04)], sides=16))
        add("BurnerCap", copper_, lathe(UP, x, y, [(0.17, HOB + 0.03), (0.17, HOB + 0.058), (0.12, HOB + 0.072), (0.0, HOB + 0.072)], sides=14))
    g0, g1 = HOB + 0.012, GRATE
    for sx in (-1, 1):
        cx = sx * 0.88
        for dx in (-0.66, 0.66):                                         # the long bars, front to back
            add("Grate", dark, box(cx + dx - 0.035, cx + dx + 0.035, -2.46, -0.36, g0 - 0.02, g1, e=0.0))
        for y in (-2.40, -1.41, -0.42):                                  # the cross bars, a hair lower
            add("Grate", dark, box(cx - 0.69, cx + 0.69, y - 0.035, y + 0.035, g0 + 0.005, g1 - 0.012, e=0.0))
        for y in (-1.92, -0.90):                                         # four fingers over each burner
            for dx in (-1, 1):
                add("Grate", dark, box(cx + dx * 0.14, cx + dx * 0.63, y - 0.03, y + 0.03, g0 + 0.015, g1 - 0.024, e=0.0) if dx > 0
                    else box(cx - 0.63, cx - 0.14, y - 0.03, y + 0.03, g0 + 0.015, g1 - 0.024, e=0.0))
            for dy in (-1, 1):
                a, b = sorted((y + dy * 0.14, y + dy * 0.46))
                add("Grate", dark, box(cx - 0.03, cx + 0.03, a, b, g0 + 0.025, g1 - 0.036, e=0.0))

    # the tiled back, up to the hood
    add("Splash", cream, box(-HW, HW, -0.144, -0.09, HOB - 0.01, HOOD0 + 0.01, e=0.0))
    add("SplashBack", cream, box(-HW, HW, -0.09, -0.03, HOB - 0.01, HOOD0 + 0.01, e=0.0))

    # the hood: a band round its mouth, a hammered canopy, a flue; a strip of light inside its front edge
    mouth, neck = rect(0, -0.9515, 3.782, 1.879), rect(0, -0.626, 1.50, 1.228)           # a hair off the wall, so no two backs share a plane
    add("HoodBand", copper_, box(-1.92, 1.92, -1.92, 0.0, HOOD0, HOOD0 + 0.20, e=0.0))
    add("Hood", copper_, kit.loft(UP, [(mouth, HOOD0 + 0.19), (neck, HOOD1)]))
    for sx in (-1, 1):                                                   # a polished strap down each front hip
        add("HoodStrap", copper_, v1.rod((sx * 1.857, -1.871, HOOD0 + 0.22), (sx * 0.773, -1.253, HOOD1 - 0.02), 0.04, sides=6))
    add("Flue", copper_, box(-0.52, 0.52, -0.98, -0.03, HOOD1 - 0.03, FLUE, e=0.0))
    add("FlueBand", copper_, box(-0.56, 0.56, -1.02, 0.0, HOOD1 + 0.30, HOOD1 + 0.42, e=0.0))
    add("HoodFilter", dark, box(-1.50, 1.50, -1.25, -0.40, HOOD0 - 0.02, HOOD0 + 0.01, e=0.0))
    add("Lit_Hood", kit.flat(LED, 0.95), box(-1.50, 1.50, -1.62, -1.50, HOOD0 - 0.025, HOOD0 + 0.01, e=0.0))

    # the rail: a copper rod on two brackets; a ladle, a whisk, a small pan and a mitt hang from it
    ry = -0.30
    add("Rail", copper_, v1.rod((-1.62, ry, RAIL), (1.62, ry, RAIL), 0.035, sides=8))
    for sx in (-1, 1):
        add("Rail", copper_, v1.rod((sx * 1.50, ry, RAIL), (sx * 1.50, -0.13, RAIL), 0.03, sides=6), lathe(FA, sx * 1.50, RAIL, [(0.07, 0.135), (0.07, 0.165), (0.0, 0.165)], sides=8),
            lathe(Frame((sx * 1.62, ry, RAIL), (sx, 0, 0)), 0, 0, [(0.055, -0.02), (0.055, 0.03), (0.0, 0.05)], sides=8))
    hy = ry - 0.005
    for hx in (-1.10, -0.40, 0.32, 1.06):                                # a hook for each
        add("Hooks", copper_, v1.rod((hx, hy, RAIL + 0.03), (hx, hy, RAIL - 0.13), 0.016, sides=5))
    add("Ladle", copper_, v1.rod((-1.10, hy, RAIL - 0.10), (-1.10, hy, RAIL - 0.86), 0.022, sides=6),
        lathe(Frame((-1.10, hy, RAIL - 0.98), (0, -1, 0.0)), 0, 0, [(0.0, -0.05), (0.13, -0.02), (0.16, 0.06), (0.14, 0.06), (0.0, 0.0)], sides=10))
    add("WhiskGrip", c.t(BLOCK, 0.45, 0.9), v1.rod((-0.40, hy, RAIL - 0.10), (-0.40, hy, RAIL - 0.50), 0.035, sides=6))
    add("Whisk", copper_, lathe(Frame((-0.40, hy, RAIL - 0.48), (0, 0, -1)), 0, 0, [(0.03, 0.0), (0.06, 0.10), (0.115, 0.28), (0.10, 0.40), (0.0, 0.47)], sides=8))
    add("HangPan", copper_, v1.rod((0.32, hy, RAIL - 0.10), (0.32, hy, RAIL - 0.52), 0.026, sides=6),
        lathe(Frame((0.32, hy + 0.10, RAIL - 0.80), (0, -1, 0)), 0, 0, [(0.0, 0.0), (0.27, 0.0), (0.30, 0.03), (0.30, 0.20), (0.27, 0.20), (0.26, 0.05), (0.0, 0.05)], sides=14))
    add("Mitt", cream, chamfer(prism(FA, mitt(1.06, RAIL - 0.10), -hy - 0.04, -hy + 0.04), width=0.02))

    # the controls: a dark strip; four copper knobs, a round gauge in the middle, an amber lamp
    add("Panel", dark, chamfer(box(-HW + 0.06, HW - 0.06, FRONT - 0.05, FRONT + 0.02, PANEL[0], PANEL[1], e=0.0), width=0.02))
    for x, turn in ((-1.36, 0), (-0.78, 135), (0.78, 0), (1.36, 40)):
        add("Knobs", copper_, lathe(FA, x, KNOBZ, [(0.16, f + 0.045), (0.16, f + 0.075), (0.115, f + 0.085), (0.125, f + 0.17), (0.105, f + 0.20), (0.0, f + 0.20)], sides=14))
        add("Pointers", cream, prism(FA, pointer(x, KNOBZ, 0.10, turn), f + 0.19, f + 0.214))
    add("Gauge", cream, lathe(FA, 0.0, KNOBZ, [(0.175, f + 0.045), (0.175, f + 0.08), (0.0, f + 0.08)], sides=24))
    add("GaugeRing", copper_, lathe(FA, 0.0, KNOBZ, [(0.225, f + 0.045), (0.225, f + 0.10), (0.19, f + 0.125), (0.17, f + 0.10), (0.17, f + 0.05)], sides=24))
    add("Needle", c.t(RED, 0.45, 0.9), prism(FA, pointer(0.0, KNOBZ, 0.14, 48, 0.016, 0.03), f + 0.075, f + 0.094))
    add("Lit_Lamp", kit.flat(LED, 0.80), lathe(FA, 0.40, KNOBZ, [(0.055, f + 0.04), (0.055, f + 0.075), (0.03, f + 0.095), (0.0, f + 0.10)], sides=10))

    # the cavity: runners at two heights, a wire rack on the lower pair, the element under the roof, a lamp
    cav = c.t(CAVITY, 0.35, 0.80)
    for sx in (-1, 1):
        for z in (RACK - 0.07, UPPER - 0.02):
            add("Runners", cav, box(sx * CW / 2 - 0.07, sx * CW / 2 + 0.07, FRONT + 0.15, FRONT + CD - 0.10, z, z + 0.05, e=0.0))
    y0, y1, rx = FRONT + 0.20, FRONT + CD - 0.16, CW / 2 - 0.03
    wire = c.t(PLATE, 0.55, 1.0)
    for y in (y0, y1):
        add("Rack", wire, v1.rod((-rx, y, RACK), (rx, y, RACK), 0.03, sides=6))
    for i in range(11):
        x = -rx + 0.12 + i * (2 * rx - 0.24) / 10
        add("Rack", wire, v1.rod((x, y0, RACK - 0.02), (x, y1, RACK - 0.02), 0.022 if i not in (0, 10) else 0.03, sides=6))
    for sx in (-1, 1):
        add("Element", dark, v1.rod((sx * 0.9, FRONT + 0.35, C1 - 0.09), (sx * 0.9, FRONT + CD - 0.05, C1 - 0.09), 0.035, sides=6),
            v1.rod((sx * 0.35, FRONT + 0.35, C1 - 0.09), (sx * 0.35, FRONT + CD - 0.05, C1 - 0.09), 0.035, sides=6),
            v1.rod((sx * 0.9, FRONT + 0.37, C1 - 0.115), (sx * 0.35, FRONT + 0.37, C1 - 0.115), 0.03, sides=6))
    add("Lit_Bulb", kit.flat(LED, 0.95), lathe(FA, 1.10, C1 - 0.30, [(0.11, f - CD - 0.02), (0.11, f - CD + 0.04), (0.07, f - CD + 0.09), (0.0, f - CD + 0.10)], sides=10))

    # the door: hinged along its bottom edge; a wide window in a copper frame, a copper towel rail
    d0, d1 = f - 0.006, f + 0.11
    door = c.body("Door", chamfer(prism(FA, kit.rrect(0, 1.80, 3.50, 1.56, 0.10, 3), d0, d1), width=0.03), teal)
    door.seat("Door_Window", FA, d1, kit.rrect(0, 1.70, 2.30, 0.84, 0.14, 3), c.t(WINDOW, 0.30, 0.80), depth=0.04, proud=-0.012)
    add("Door_Trim", copper_, H.ring(FA, kit.rrect(0, 1.70, 2.46, 1.00, 0.20, 3), kit.rrect(0, 1.70, 2.28, 0.82, 0.13, 3), d1 - 0.01, d1 + 0.03))
    add("Door_Liner", cav, chamfer(prism(FA, kit.rrect(0, 1.81, 2.90, 1.32, 0.06, 2), d0 - 0.05, d0 + 0.01), width=0.02))      # the inner panel that plugs the opening
    for sx in (-1, 1):
        add("Door_Handle", copper_, lathe(FA, sx * 1.36, 2.41, [(0.07, d1 - 0.01), (0.055, d1 + 0.10), (0.0, d1 + 0.10)], sides=10))
    add("Door_Handle", copper_, v1.rod((-1.56, -d1 - 0.085, 2.41), (1.56, -d1 - 0.085, 2.41), 0.055, sides=10))
    return c.done()


def hammered(p, mask, z0, z1):
    """Hammered copper: the mirror's fall of light, dimpled all over."""
    if not mask.any():
        return
    P, n = p.P[mask], p.N[mask]
    v = np.clip((P[:, 2] - z0) / (z1 - z0), 0, 1)
    t = np.clip(0.36 + 0.28 * v + 0.25 * n[:, 2] + 0.18 * (-n[:, 1]) - 0.06 * np.abs(n[:, 0]), 0, 1)
    t = np.clip(t + 0.22 * np.exp(-((v - 0.44) / 0.09) ** 2) - 0.10 * np.exp(-((v - 0.30) / 0.05) ** 2), 0, 1)       # a band of sky across the canopy, a dark line under it
    lo, mid, hi = K5.CU
    col = lo * (1 - t[:, None]) + (0.75 * mid + 0.25 * hi) * t[:, None]
    s = np.where(np.abs(n[:, 0]) > 0.6, P[:, 1], P[:, 0])              # the hammer's marks: rows of shallow dishes, each row half a step along
    j = np.floor(P[:, 2] / 0.15)
    u = s / 0.17 + 0.5 * (j % 2)
    i = np.floor(u)
    fu, fv = u - i - 0.5, P[:, 2] / 0.15 - j - 0.5
    r = np.hypot(fu, fv)
    dish = r < 0.46
    col = col * (0.97 + 0.06 * K5._hash(i, j))[:, None] * (1 + np.where(dish, 0.13 * (fu - fv), -0.05))[:, None]
    col = col + (np.clip(1 - np.hypot(fu - 0.10, fv + 0.10) / 0.16, 0, 1) * 0.12)[:, None] * hi
    p.colour[mask] = np.clip(col, 0, 1)


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    fwd, up = p.facing((0, -1, 0), 0.8), p.facing((0, 0, 1), 0.7)
    body, door = H.part(p, "Body", "Drawer"), H.part(p, "Door")
    inside = H.part(p, "Body") & (np.abs(x) < CW / 2 + 0.02) & (z > C0 - 0.02) & (z < C1 + 0.02) & (y > FRONT + 0.03)
    liner = inside | H.part(p, "Door_Liner", "Runners")
    enamel = (body | door) & ~inside

    # enamel: deep teal, even and clean; a fine copper line round the drawer
    p.vary(enamel, 0.025, 1.1, seed=3)
    # the cavity: warm black enamel with pale speckles
    if liner.any():
        P = p.P[liner]
        speck = jp.noise(P, 0.035, 11)
        col = np.array([0.14, 0.11, 0.10])[None, :] * (0.9 + 0.3 * jp.noise(P, 0.5, 2))[:, None]
        col = np.where((speck > 0.82)[:, None], col * 0.55 + np.array([0.86, 0.80, 0.72]) * 0.45, col)
        p.colour[liner] = np.clip(col, 0, 1)
    # the window: dark glass with two slanted streaks of reflection
    win = H.part(p, "Door_Window")
    if win.any():
        P = p.P[win]
        t = (P[:, 0] + 0.9 * P[:, 2])
        streak = np.clip(1 - np.abs(t - 1.25) / 0.16, 0, 1) * 0.28 + np.clip(1 - np.abs(t - 1.65) / 0.06, 0, 1) * 0.20
        base = np.array([0.10, 0.08, 0.07])[None, :] * (0.8 + 0.6 * np.clip((P[:, 2] - 1.25) / 1.0, 0, 1))[:, None]
        p.colour[win] = np.clip(base + streak[:, None] * np.array([1.0, 0.86, 0.70]), 0, 1)
    # the gauge: ticks round three quarters of a cream dial, the last of them red
    gauge = H.part(p, "Gauge") & fwd
    if gauge.any():
        P = p.P[gauge]
        dx, dz = P[:, 0], P[:, 2] - KNOBZ
        r, a = np.hypot(dx, dz), np.degrees(np.arctan2(dx, dz))
        arc = np.abs(a) < 128
        tick = arc & (np.abs(((a + 128) / 32 + 0.5) % 1.0 - 0.5) < 0.09) & (r > 0.105) & (r < 0.158)
        col = p.colour[gauge]
        col[tick] = np.array([0.14, 0.12, 0.11])
        col[(a > 72) & (a < 128) & (r > 0.135) & (r < 0.158)] = np.array([0.84, 0.20, 0.14])
        col[r < 0.03] = np.array([0.20, 0.10, 0.08])
        p.colour[gauge] = col
    # the hob: dark brushed steel; the grates and the burners' crowns cast iron
    hob = H.part(p, "Hob")
    jp.brushed(p, hob, axis=0, amount=0.06)
    p.vary(H.part(p, "Grate", "Burner"), 0.04, 0.3, seed=9)
    # the tiles
    K5.tiles(p, H.part(p, "Splash") & fwd, 0, -HW, PITCH, z0=HOB, row=ROW)
    # copper: polished where it is small, hammered on the hood
    K5.copper(p, H.part(p, "HoodStrap", "Legs", "Pull", "BurnerCap", "Rail", "Hooks", "Ladle", "Whisk", "HangPan", "Knobs", "GaugeRing", "Door_Trim", "Door_Handle"))
    hammered(p, H.part(p, "Hood", "Flue"), HOOD0, FLUE)
    p.fill(H.part(p, "Flue") & up, (0.16, 0.08, 0.05))
    bands = H.part(p, "HoodBand", "FlueBand")
    K5.copper(p, bands)
    band = H.part(p, "HoodBand")
    K5.plate(p, band & fwd, HOOD0, HOOD0 + 0.20)
    side = band & (p.facing((1, 0, 0), 0.8) | p.facing((-1, 0, 0), 0.8))
    K5.plate(p, side, HOOD0, HOOD0 + 0.20)
    rivets = band & (np.abs(z - HOOD0 - 0.10) < 0.2)
    if rivets.any():                                                     # a row of rivets along the band
        P = p.P[rivets]
        s = np.where(np.abs(p.N[rivets][:, 1]) > 0.7, P[:, 0], P[:, 1])
        d = np.hypot((s / 0.32 + 0.5) % 1.0 - 0.5, (P[:, 2] - HOOD0 - 0.10) / 0.32)
        col = p.colour[rivets]
        col[d < 0.085] = K5.CU[2]
        col[(d > 0.085) & (d < 0.125)] *= 0.62
        p.colour[rivets] = col
    under = H.part(p, "HoodBand", "Hood") & p.facing((0, 0, -1), 0.7)
    p.fill(under, (0.20, 0.10, 0.06))
    filt = H.part(p, "HoodFilter") & p.facing((0, 0, -1), 0.7)
    if filt.any():
        slot = np.abs((x[filt] / 0.10) % 1.0 - 0.5) < 0.22
        col = np.tile(np.array([0.36, 0.34, 0.33]), (int(filt.sum()), 1))
        col[slot] = np.array([0.08, 0.07, 0.07])
        p.colour[filt] = col
    # the mitt: cream, quilted in teal lines, a teal cuff
    m = H.part(p, "Mitt")
    if m.any():
        P = p.P[m]
        zz = RAIL - 0.10 - P[:, 2]
        col = p.colour[m]
        quilt = (np.abs(((P[:, 0] + zz) / 0.16) % 1.0 - 0.5) < 0.07) | (np.abs(((P[:, 0] - zz) / 0.16) % 1.0 - 0.5) < 0.07)
        col[quilt & (zz > 0.24)] = col[quilt & (zz > 0.24)] * 0.5 + np.array([0.10, 0.40, 0.44]) * 0.5
        col[zz < 0.22] = np.array([0.10, 0.36, 0.40])
        p.colour[m] = col
    H.wood(p, H.part(p, "WhiskGrip"), axis=2, seed=4, lines=3.0, strength=0.25)
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.70, light=0.18, edge=0.10)
    p.edges(0.02, 0.28, mask=H.part(p, "Legs", "Pull", "Rail", "Knobs", "GaugeRing", "Door_Trim", "Door_Handle", "Rack", "HoodBand", "FlueBand", "HoodStrap", "Grate"))

    lit = H.lit(p)
    p.colour[lit] = p.base[lit]
    H.jobs(p, c, "lit")
    rest = ~lit
    p.spill(H.part(p, "Lit_Bulb"), (1.0, 0.80, 0.45), radius=2.4, amount=0.50, onto=rest & (liner | H.part(p, "Rack", "Element")), points=300)
    p.spill(H.part(p, "Lit_Hood"), (1.0, 0.80, 0.46), radius=2.6, amount=0.50, onto=rest & H.part(p, "Splash", "Rail", "Hooks", "Ladle", "Whisk", "WhiskGrip", "HangPan", "Mitt", "HoodFilter"), points=400)
    p.spill(H.part(p, "Lit_Lamp"), (1.0, 0.70, 0.30), radius=0.30, amount=0.40, onto=rest & H.part(p, "Panel"), points=100)
