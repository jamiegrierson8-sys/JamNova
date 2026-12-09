"""Oven tier 1 (C77): the hand-me-down cooker of the first kitchen.

A free-standing cream enamel cooker from somebody's grandmother: four coil rings on a black hob,
a splashback with a wind-up timer, five fat black knobs and a red lamp, a drop-down door with a
dark window and a chrome bar, a pan drawer underneath, four stubby feet. One chip in the enamel.

What matters, in order: the cream box with its black hob and coils (what it is, from across the
room), the row of knobs and the timer (its age), the door that really opens onto a blue enamel
cavity with a rack and a lamp (the game's use of it).

The front is at -Y, the back flat against the wall at y = 0; it fills the 4.0 oven slot loosely
(3.6 wide: a cooker pushed between the cupboards). The hob is level with the worktops at 3.20.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, UP, box, chamfer, jp, kit, lathe, prism, rect, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "ovens", "oven-tier-01-v1", "OVEN01", 4.3
CREAM, CAVITY, COIL, LAMP, BULB, WINDOW = (H.X[i] for i in range(6))
HW, FRONT, HOB = 1.80, -2.60, 3.20                              # half the width, the front face, the hob
FOOT = 0.26
C0, C1, CW, CD = 0.84, 2.54, 3.0, 2.20                          # the cavity: floor, roof, width, depth from the front
HINGE = (0.0, FRONT - 0.06, 0.74)
RACK = 1.52
RINGS = [(-0.86, -1.92, 0.46), (0.86, -1.92, 0.36), (-0.86, -0.86, 0.36), (0.86, -0.86, 0.46)]
MOVING = {"Door": dict(parts=["Door*"], at=HINGE, axis=(1, 0, 0), open=84, range=(0, 84), note="drops forward and down")}
ATTACH = {"Tray": dict(at=(0.0, FRONT + 1.15, RACK + 0.03), yaw=0.0, note="a tray's middle, on the rack"),
          "Food": dict(at=(0.0, FRONT + 1.15, RACK + 0.06), yaw=0.0, note="food standing on the rack"),
          **{f"Pan{i + 1}": dict(at=(x, y, HOB + 0.10), yaw=0.0, note="on a ring") for i, (x, y, r) in enumerate(RINGS)}}
WEIGHTS = {"Body": 1.0, "Door": 1.1, "Door_Window": 1.2, "Panel": 1.3, "Knobs": 1.2, "Timer": 1.5, "Rack": 0.5, "Feet": 0.4}
INFO = dict(tier=1, name="Hand-me-down cooker", category="oven", slot="4.0 x 2.6; hob at 3.20",
            notes="OVEN01_Door turns about the x axis at its bottom edge (0 to 84 degrees). The cavity is 3.0 wide, 2.2 deep, 1.7 high.")
VIEWS = [("front left", (-0.7, -1.0, 0.5)), ("front right", (0.8, -1.0, 0.35)), ("above", (-0.2, -0.6, 1.3)), ("side", (1.0, -0.15, 0.3))]


def make():
    c = H.Asset(MOD)
    add = c.add
    cream, cream_d = c.t(CREAM, 0.40, 0.95), c.t(CREAM, 0.25, 0.75)
    black, chrome = c.t(COIL, 0.25, 0.70), c.t(H.STEEL, 0.45, 1.0)
    zc = (FOOT + HOB) / 2

    # the body: one enamel box with the cavity cut into its front
    body = c.body("Body", chamfer(prism(FA, kit.rrect(0, zc, 2 * HW, HOB - FOOT, 0.10, 2), 0.0, -FRONT), width=0.035), cream)
    body.pocket(FA, -FRONT, rect(0, (C0 + C1) / 2, CW, C1 - C0), depth=CD)
    body.seat("Drawer", FA, -FRONT, H.cutrect(0, 0.50, 3.24, 0.36, 0.05), cream, depth=0.03, proud=0.03)
    add("Handles", chrome, chamfer(box(-0.55, 0.55, FRONT - 0.10, FRONT - 0.02, 0.50, 0.58, e=0.0), width=0.02))
    for sx in (-1, 1):
        for y in (FRONT + 0.30, -0.30):
            add("Feet", black, lathe(UP, sx * (HW - 0.32), y, [(0.13, 0.0), (0.17, 0.05), (0.17, FOOT + 0.02)], sides=10))

    # the hob: black enamel, four coil rings each in a chrome dish
    add("Hob", black, chamfer(box(-HW - 0.03, HW + 0.03, FRONT - 0.05, -0.012, HOB - 0.03, HOB + 0.05, e=0.0), width=0.025))
    for x, y, r in RINGS:
        add("Dish", chrome, lathe(UP, x, y, [(r + 0.10, HOB + 0.04), (r + 0.10, HOB + 0.075), (r + 0.04, HOB + 0.075), (r + 0.02, HOB + 0.045), (0.0, HOB + 0.045)], sides=20))
        top, k, n = HOB + 0.085, 0.06, max(2, int((r - 0.04) / 0.105))
        prof, step = [(0.0, top + k), (0.05, top + k), (0.062, top)], (r - 0.07) / n
        for i in range(n):                                             # the coil, as rings: a flat-topped ridge each
            a = 0.07 + i * step
            b = a + step - 0.035
            prof += [(a, top), (a + 0.012, top + k), (b - 0.012, top + k), (b, top)]
        prof += [(r, top), (r, HOB + 0.04), (0.0, HOB + 0.04)]
        add("Coils", c.t(COIL, 0.30, 0.80), lathe(UP, x, y, prof, sides=20))

    # the splashback, with a wind-up timer in a chrome ring
    add("Splash", cream, chamfer(prism(FA, kit.rrect(0, HOB + 0.52, 2 * HW, 1.14, 0.16, 3), 0.006, 0.24), width=0.035))
    add("Trim", chrome, box(-HW + 0.18, HW - 0.18, -0.27, -0.23, HOB + 0.10, HOB + 0.16, e=0.0))
    add("Timer", c.t(H.WHITE, 0.55, 0.95), lathe(FA, 0.0, HOB + 0.62, [(0.33, 0.23), (0.33, 0.275), (0.0, 0.275)], sides=24))
    add("Trim", chrome, lathe(FA, 0.0, HOB + 0.62, [(0.40, 0.23), (0.40, 0.29), (0.34, 0.31), (0.325, 0.29), (0.325, 0.23)], sides=24))
    add("Knobs", black, lathe(FA, 0.0, HOB + 0.62, [(0.10, 0.27), (0.10, 0.34), (0.07, 0.37), (0.0, 0.37)], sides=12))
    add("Pointers", c.t(H.WHITE, 0.6, 1.0), prism(FA, pointer(0.0, HOB + 0.62, 0.10, 35), 0.36, 0.385))

    # the controls: a black band, five knobs with white pointers, a red lamp
    add("Panel", black, chamfer(box(-HW + 0.10, HW - 0.10, FRONT - 0.045, FRONT + 0.02, 2.70, 3.10, e=0.0), width=0.02))
    for i, turn in enumerate((0, 0, 140, 0, 0)):
        x = -1.24 + i * 0.52
        add("Knobs", c.t(COIL, 0.20, 0.60), lathe(FA, x, 2.90, [(0.165, -FRONT + 0.04), (0.165, -FRONT + 0.07), (0.13, -FRONT + 0.09), (0.13, -FRONT + 0.17), (0.10, -FRONT + 0.20), (0.0, -FRONT + 0.20)], sides=14))
        add("Pointers", c.t(H.WHITE, 0.6, 1.0), prism(FA, pointer(x, 2.90, 0.125, turn), -FRONT + 0.19, -FRONT + 0.215))
    add("Lit_Lamp", kit.flat(LAMP, 0.95), lathe(FA, 1.42, 2.90, [(0.07, -FRONT + 0.04), (0.07, -FRONT + 0.075), (0.045, -FRONT + 0.10), (0.0, -FRONT + 0.105)], sides=10))
    add("Trim", chrome, lathe(FA, 1.42, 2.90, [(0.10, -FRONT + 0.04), (0.10, -FRONT + 0.065), (0.068, -FRONT + 0.065)], sides=10))

    # the cavity: runners at two heights, a wire rack, the element under the roof, a lamp
    dark = c.t(CAVITY, 0.35, 0.80)
    for sx in (-1, 1):
        for z in (RACK - 0.07, 2.02):
            add("Runners", dark, box(sx * CW / 2 - 0.07, sx * CW / 2 + 0.07, FRONT + 0.15, FRONT + CD - 0.10, z, z + 0.05, e=0.0))
    y0, y1, rx = FRONT + 0.20, FRONT + CD - 0.16, CW / 2 - 0.03
    wire = c.t(H.STEEL, 0.40, 0.95)
    for y in (y0, y1):
        add("Rack", wire, v1.rod((-rx, y, RACK), (rx, y, RACK), 0.03, sides=6))
    for i in range(11):
        x = -rx + 0.12 + i * (2 * rx - 0.24) / 10
        add("Rack", wire, v1.rod((x, y0, RACK - 0.012), (x, y1, RACK - 0.012), 0.022 if i not in (0, 10) else 0.03, sides=6))
    for sx in (-1, 1):
        add("Element", c.t(COIL, 0.35, 0.80), v1.rod((sx * 0.9, FRONT + 0.35, C1 - 0.09), (sx * 0.9, FRONT + CD - 0.05, C1 - 0.09), 0.035, sides=6),
            v1.rod((sx * 0.35, FRONT + 0.35, C1 - 0.09), (sx * 0.35, FRONT + CD - 0.05, C1 - 0.09), 0.035, sides=6),
            v1.rod((sx * 0.9, FRONT + 0.37, C1 - 0.10), (sx * 0.35, FRONT + 0.37, C1 - 0.10), 0.03, sides=6))
    add("Lit_Bulb", kit.flat(BULB, 0.95), lathe(FA, 1.10, C1 - 0.30, [(0.11, -FRONT - CD - 0.02), (0.11, -FRONT - CD + 0.04), (0.07, -FRONT - CD + 0.09), (0.0, -FRONT - CD + 0.10)], sides=10))

    # the door: hinged along its bottom edge; a dark window in a chrome frame, a bar handle
    d0, d1 = -FRONT - 0.006, -FRONT + 0.15
    door = c.body("Door", chamfer(prism(FA, kit.rrect(0, 1.69, 3.28, 1.90, 0.08, 2), d0, d1), width=0.03), cream)
    door.seat("Door_Window", FA, d1, kit.rrect(0, 1.60, 2.30, 1.02, 0.10, 3), c.t(WINDOW, 0.30, 0.80), depth=0.04, proud=-0.012)
    add("Door_Trim", chrome, H.ring(FA, kit.rrect(0, 1.60, 2.46, 1.18, 0.14, 3), kit.rrect(0, 1.60, 2.28, 1.00, 0.09, 3), d1 - 0.01, d1 + 0.025))
    add("Door_Liner", c.t(CAVITY, 0.30, 0.75), chamfer(prism(FA, kit.rrect(0, 1.69, 2.90, 1.60, 0.06, 2), d0 - 0.05, d0 + 0.01), width=0.02))      # the inner panel that plugs the opening
    for sx in (-1, 1):
        add("Door_Handle", chrome, lathe(FA, sx * 1.20, 2.42, [(0.07, d1 - 0.01), (0.07, d1 + 0.12), (0.0, d1 + 0.12)], sides=8))
    add("Door_Handle", chrome, v1.rod((-1.36, -d1 - 0.16, 2.42), (1.36, -d1 - 0.16, 2.42), 0.06, sides=10))
    return c.done()


def pointer(cx, cy, r, turn):
    """A knob's pointer: a short bar from its middle to its rim, turned `turn` degrees clockwise from straight up."""
    a = math.radians(turn)
    u, s = (math.sin(a), math.cos(a)), (math.cos(a), -math.sin(a))
    q = [(-0.02, 0.02), (0.02, 0.02), (0.02, r), (-0.02, r)]
    return [(cx + x * s[0] + y * u[0], cy + x * s[1] + y * u[1]) for x, y in q]


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    body, door = H.part(p, "Body", "Splash", "Drawer"), H.part(p, "Door")
    inside = H.part(p, "Body") & (np.abs(x) < CW / 2 + 0.02) & (z > C0 - 0.02) & (z < C1 + 0.02) & (y > FRONT + 0.03)
    liner = inside | H.part(p, "Door_Liner", "Runners")
    enamel = (body | door) & ~inside

    # enamel: cream, a little warmer low down, one chip at a front corner
    p.vary(enamel, 0.025, 1.1, seed=3, warm=0.06)
    chip = enamel & (((x + HW - 0.08) / 0.10) ** 2 + ((z - 0.62) / 0.07) ** 2 + 0.6 * jp.noise(p.P, 0.05, 4) < 1.0) & (y < FRONT + 0.2)
    p.fill(chip, (0.16, 0.15, 0.17))
    # the cavity: dark blue enamel with pale speckles, as old ovens have
    if liner.any():
        P = p.P[liner]
        speck = jp.noise(P, 0.035, 11)
        col = np.array([0.10, 0.13, 0.22])[None, :] * (0.9 + 0.3 * jp.noise(P, 0.5, 2))[:, None]
        col = np.where((speck > 0.80)[:, None], col * 0.55 + np.array([0.80, 0.84, 0.92]) * 0.45, col)
        p.colour[liner] = np.clip(col, 0, 1)
    # the window: dark glass with two slanted streaks of reflection
    win = H.part(p, "Door_Window")
    if win.any():
        P = p.P[win]
        t = (P[:, 0] + 0.9 * P[:, 2])
        streak = np.clip(1 - np.abs(t - 1.15) / 0.16, 0, 1) * 0.30 + np.clip(1 - np.abs(t - 1.55) / 0.06, 0, 1) * 0.22
        base = np.array([0.07, 0.10, 0.15])[None, :] * (0.8 + 0.5 * np.clip((P[:, 2] - 1.1) / 1.0, 0, 1))[:, None]
        p.colour[win] = np.clip(base + streak[:, None] * np.array([0.75, 0.88, 1.0]), 0, 1)
    # the timer's face: minute ticks round a cream dial
    timer = H.part(p, "Timer") & p.facing((0, -1, 0), 0.8)
    if timer.any():
        P = p.P[timer]
        dx, dz = P[:, 0], P[:, 2] - (HOB + 0.62)
        r, a = np.hypot(dx, dz), np.arctan2(dx, dz)
        tick = (np.abs(((a / (2 * np.pi) * 12 + 0.5) % 1.0) - 0.5) < 0.07) & (r > 0.22) & (r < 0.31)
        fine = (np.abs(((a / (2 * np.pi) * 60 + 0.5) % 1.0) - 0.5) < 0.16) & (r > 0.275) & (r < 0.31)
        p.fill(timer & False, (0, 0, 0))
        col = p.colour[timer]
        col[tick | fine] = np.array([0.15, 0.14, 0.16])
        p.colour[timer] = col
    jp.brushed(p, H.part(p, "Trim", "Door_Trim", "Door_Handle", "Handles", "Dish"), axis=0, amount=0.08)
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.70, light=0.20, edge=0.12)
    p.edges(0.02, 0.28, mask=H.part(p, "Trim", "Door_Trim", "Door_Handle", "Handles", "Dish", "Rack"))

    lit = H.lit(p)
    p.colour[lit] = p.base[lit]
    H.jobs(p, c, "lit")
    rest = ~lit
    p.spill(H.part(p, "Lit_Bulb"), (1.0, 0.80, 0.45), radius=2.4, amount=0.50, onto=rest & (liner | H.part(p, "Rack", "Element")), points=300)
    p.spill(H.part(p, "Lit_Lamp"), (1.0, 0.30, 0.20), radius=0.35, amount=0.45, onto=rest & H.part(p, "Panel", "Knobs"), points=100)
