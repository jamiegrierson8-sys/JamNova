"""Oven tier 3 (C77): the diner cooker.

A 1950s range in mint enamel and chrome: a domed splashback framed by a chrome arch with a big
clock in it, a chrome control band with five cherry-red knobs, a round-cornered door with a wide
window and a cherry grip on its chrome bar, a black-and-white checker pan drawer over tapered
chrome legs, four coil rings in chrome dishes.

What matters, in order: the mint dome with its chrome arch and clock (the silhouette, from
across the room), the cherry knobs on chrome and the checker drawer (the diner), the door that
opens onto a blue enamel cavity with a rack and a lamp (the game's use of it).

The front is at -Y, the back flat against the wall at y = 0; 3.8 wide in the 4.0 slot. The hob
is level with the worktops at 3.20.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, UP, box, chamfer, jp, kit, lathe, prism, rect, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "ovens", "oven-tier-03-v1", "OVEN03", 4.75
MINT, CAVITY, COIL, CHERRY, BULB, WINDOW, WHITE = (H.X[i] for i in range(7))
HW, FRONT, HOB = 1.90, -2.60, 3.20                              # half the width, the front face, the hob
FOOT = 0.34
C0, C1, CW, CD = 1.02, 2.58, 3.0, 2.20                          # the cavity: floor, roof, width, depth from the front
HINGE = (0.0, FRONT - 0.06, 0.96)
RACK, UPPER = 1.42, 2.04
DOME, CLOCK = HOB + 1.50, HOB + 0.76                            # the top of the splashback, the clock's middle
DRAWER = (0.60, 3.40, 0.36)                                     # the pan drawer's front: middle height, width, height
RINGS = [(-0.90, -1.92, 0.46), (0.90, -1.92, 0.36), (-0.90, -0.88, 0.36), (0.90, -0.88, 0.46)]
MOVING = {"Door": dict(parts=["Door*"], at=HINGE, axis=(1, 0, 0), open=84, range=(0, 84), note="drops forward and down")}
ATTACH = {"Tray": dict(at=(0.0, FRONT + 1.15, RACK + 0.03), yaw=0.0, note="a tray's middle, on the rack"),
          "Tray2": dict(at=(0.0, FRONT + 1.15, UPPER + 0.05), yaw=0.0, note="a second tray, slid onto the upper runners"),
          "Food": dict(at=(0.0, FRONT + 1.15, RACK + 0.06), yaw=0.0, note="food standing on the rack"),
          **{f"Pan{i + 1}": dict(at=(x, y, HOB + 0.10), yaw=0.0, note="on a ring") for i, (x, y, r) in enumerate(RINGS)}}
WEIGHTS = {"Body": 1.0, "Door": 1.1, "Door_Window": 1.2, "Panel": 1.3, "Knobs": 1.3, "Clock": 1.7, "Splash": 1.1, "Drawer": 1.4, "Rack": 0.5, "Legs": 0.4, "Runners": 0.5}
INFO = dict(tier=3, name="Diner cooker", category="oven", slot="4.0 x 2.6; hob at 3.20; dome to 4.73",
            notes="OVEN03_Door turns about the x axis at its bottom edge (0 to 84 degrees). The cavity is 3.0 wide, 2.2 deep, 1.56 high.")
VIEWS = [("front left", (-0.7, -1.0, 0.5)), ("front right", (0.8, -1.0, 0.35)), ("above", (-0.2, -0.6, 1.3)), ("side", (1.0, -0.15, 0.3))]


def shoulders(hw, z0, z1, rt, rb, n=12):
    """A front outline with small bottom corners and big round shoulders, counter-clockwise."""
    out = []
    for cx, cz, r, a0 in ((-hw + rb, z0 + rb, rb, 180), (hw - rb, z0 + rb, rb, 270), (hw - rt, z1 - rt, rt, 0), (-hw + rt, z1 - rt, rt, 90)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            out.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return out


def pointer(cx, cy, r, turn, w=0.02):
    """A pointer or a clock's hand: a bar from the middle to radius r, turned `turn` degrees clockwise from straight up."""
    a = math.radians(turn)
    u, s = (math.sin(a), math.cos(a)), (math.cos(a), -math.sin(a))
    q = [(-w, -0.04), (w, -0.04), (w * 0.6, r), (-w * 0.6, r)]
    return [(cx + x * s[0] + y * u[0], cy + x * s[1] + y * u[1]) for x, y in q]


def make():
    c = H.Asset(MOD)
    add = c.add
    mint = c.t(MINT, 0.40, 0.95)
    black, chrome, cherry = c.t(COIL, 0.25, 0.70), c.t(H.STEEL, 0.45, 1.0), c.t(CHERRY, 0.45, 0.95)
    white = c.t(WHITE, 0.55, 0.98)
    f, zc = -FRONT, (FOOT + HOB) / 2

    # the body: one enamel box with the cavity cut into its front; a checker pan drawer under a chrome band
    body = c.body("Body", chamfer(prism(FA, kit.rrect(0, zc, 2 * HW, HOB - FOOT, 0.10, 2), 0.0, f), width=0.035), mint)
    body.pocket(FA, f, rect(0, (C0 + C1) / 2, CW, C1 - C0), depth=CD)
    body.seat("Drawer", FA, f, H.cutrect(0, DRAWER[0], DRAWER[1], DRAWER[2], 0.05), white, depth=0.03, proud=0.03)
    add("Band", chrome, chamfer(box(-HW - 0.02, HW + 0.02, FRONT - 0.045, FRONT + 0.02, 0.815, 0.895, e=0.0), width=0.015))
    add("Handles", chrome, chamfer(box(-0.50, 0.50, FRONT - 0.11, FRONT - 0.02, 0.565, 0.635, e=0.0), width=0.02))
    for sx in (-1, 1):
        for y in (FRONT + 0.32, -0.32):
            add("Legs", chrome, lathe(UP, sx * (HW - 0.34), y, [(0.07, 0.0), (0.09, 0.03), (0.16, FOOT + 0.02)], sides=12))

    # the hob: black enamel behind a chrome edge, four coil rings each in a chrome dish
    add("Hob", black, chamfer(box(-HW - 0.03, HW + 0.03, FRONT - 0.05, -0.012, HOB - 0.03, HOB + 0.05, e=0.0), width=0.025))
    add("HobEdge", chrome, chamfer(box(-HW - 0.055, HW + 0.055, FRONT - 0.09, FRONT + 0.03, HOB - 0.07, HOB + 0.03, e=0.0), width=0.02))
    for x, y, r in RINGS:
        add("Dish", chrome, lathe(UP, x, y, [(r + 0.10, HOB + 0.04), (r + 0.10, HOB + 0.075), (r + 0.04, HOB + 0.075), (r + 0.02, HOB + 0.045), (0.0, HOB + 0.045)], sides=24))
        top, k, n = HOB + 0.085, 0.06, max(2, int((r - 0.04) / 0.105))
        prof, step = [(0.0, top + k), (0.05, top + k), (0.062, top)], (r - 0.07) / n
        for i in range(n):                                             # the coil, as rings: a flat-topped ridge each
            a = 0.07 + i * step
            b = a + step - 0.035
            prof += [(a, top), (a + 0.012, top + k), (b - 0.012, top + k), (b, top)]
        prof += [(r, top), (r, HOB + 0.04), (0.0, HOB + 0.04)]
        add("Coils", c.t(COIL, 0.30, 0.80), lathe(UP, x, y, prof, sides=24))

    # the dome: a mint splashback inside a chrome arch, a clock in the middle of it
    add("Splash", mint, chamfer(prism(FA, shoulders(HW, HOB - 0.05, DOME, 0.95, 0.10), 0.006, 0.26), width=0.03))
    add("Arch", chrome, H.ring(FA, shoulders(HW + 0.045, HOB - 0.04, DOME + 0.045, 0.99, 0.10), shoulders(HW - 0.085, HOB - 0.03, DOME - 0.085, 0.865, 0.10), 0.19, 0.31))
    add("Clock", white, lathe(FA, 0.0, CLOCK, [(0.41, 0.25), (0.41, 0.295), (0.0, 0.295)], sides=32))
    add("ClockRing", chrome, lathe(FA, 0.0, CLOCK, [(0.50, 0.25), (0.50, 0.315), (0.44, 0.345), (0.40, 0.315), (0.40, 0.25)], sides=32))
    add("Hands", cherry, prism(FA, pointer(0.0, CLOCK, 0.31, 60, 0.022), 0.29, 0.312))
    add("Hands", cherry, prism(FA, pointer(0.0, CLOCK, 0.21, -55, 0.028), 0.29, 0.324))
    add("ClockRing", chrome, lathe(FA, 0.0, CLOCK, [(0.055, 0.29), (0.055, 0.335), (0.0, 0.345)], sides=12))

    # the controls: a chrome band, five cherry knobs each on a chrome bezel, an amber lamp
    add("Panel", chrome, chamfer(box(-HW + 0.08, HW - 0.08, FRONT - 0.05, FRONT + 0.02, 2.70, 3.10, e=0.0), width=0.02))
    for i, turn in enumerate((0, 0, 135, 0, 0)):
        x = -1.34 + i * 0.57
        add("Bezels", chrome, lathe(FA, x, 2.90, [(0.215, f + 0.04), (0.215, f + 0.07), (0.12, f + 0.07)], sides=18))
        add("Knobs", cherry, lathe(FA, x, 2.90, [(0.145, f + 0.045), (0.145, f + 0.10), (0.165, f + 0.12), (0.165, f + 0.17), (0.115, f + 0.21), (0.0, f + 0.21)], sides=16))
        add("Pointers", c.t(WHITE, 0.6, 1.0), prism(FA, pointer(x, 2.90, 0.10, turn), f + 0.20, f + 0.225))
    add("Lit_Lamp", kit.flat(BULB, 0.95), lathe(FA, 1.52, 2.90, [(0.08, f + 0.04), (0.08, f + 0.08), (0.05, f + 0.11), (0.0, f + 0.115)], sides=12))
    add("Bezels", chrome, lathe(FA, 1.52, 2.90, [(0.12, f + 0.04), (0.12, f + 0.07), (0.075, f + 0.07)], sides=12))

    # the cavity: runners at two heights, a wire rack on the lower pair, the element under the roof, a lamp
    dark = c.t(CAVITY, 0.35, 0.80)
    for sx in (-1, 1):
        for z in (RACK - 0.07, UPPER - 0.02):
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
    add("Lit_Bulb", kit.flat(BULB, 0.95), lathe(FA, 1.10, C1 - 0.30, [(0.11, f - CD - 0.02), (0.11, f - CD + 0.04), (0.07, f - CD + 0.09), (0.0, f - CD + 0.10)], sides=10))

    # the door: hinged along its bottom edge; a wide window in a chrome frame, a chrome bar with a cherry grip
    d0, d1 = f - 0.006, f + 0.11
    door = c.body("Door", chamfer(prism(FA, kit.rrect(0, 1.81, 3.44, 1.70, 0.18, 4), d0, d1), width=0.03), mint)
    door.seat("Door_Window", FA, d1, kit.rrect(0, 1.74, 2.44, 0.94, 0.22, 4), c.t(WINDOW, 0.30, 0.80), depth=0.04, proud=-0.012)
    add("Door_Trim", chrome, H.ring(FA, kit.rrect(0, 1.74, 2.62, 1.12, 0.28, 4), kit.rrect(0, 1.74, 2.42, 0.92, 0.21, 4), d1 - 0.01, d1 + 0.03))
    add("Door_Liner", c.t(CAVITY, 0.30, 0.75), chamfer(prism(FA, kit.rrect(0, 1.80, 2.90, 1.46, 0.06, 2), d0 - 0.05, d0 + 0.01), width=0.02))      # the inner panel that plugs the opening
    for sx in (-1, 1):
        add("Door_Handle", chrome, lathe(FA, sx * 1.22, 2.46, [(0.065, d1 - 0.01), (0.065, d1 + 0.09), (0.0, d1 + 0.09)], sides=10))
    add("Door_Handle", chrome, v1.rod((-1.42, -d1 - 0.075, 2.46), (1.42, -d1 - 0.075, 2.46), 0.048, sides=10))
    add("Door_Grip", cherry, v1.rod((-0.80, -d1 - 0.075, 2.46), (0.80, -d1 - 0.075, 2.46), 0.064, sides=12))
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
    body, door = H.part(p, "Body", "Splash"), H.part(p, "Door")
    inside = H.part(p, "Body") & (np.abs(x) < CW / 2 + 0.02) & (z > C0 - 0.02) & (z < C1 + 0.02) & (y > FRONT + 0.03)
    liner = inside | H.part(p, "Door_Liner", "Runners")
    enamel = (body | door) & ~inside

    # enamel: mint, even and clean
    p.vary(enamel, 0.02, 1.1, seed=3)
    # the pan drawer: black and white checker, two rows
    drawer = H.part(p, "Drawer")
    p.fill(drawer, (0.09, 0.09, 0.10))
    face = drawer & fwd
    if face.any():
        P = p.P[face]
        i, j = np.floor((P[:, 0] + DRAWER[1] / 2) / (DRAWER[1] / 20)), np.floor((P[:, 2] - (DRAWER[0] - DRAWER[2] / 2)) / (DRAWER[2] / 2))
        p.colour[face] = np.where(((i + j) % 2 == 0)[:, None], np.array([0.09, 0.09, 0.10]), np.array([0.96, 0.96, 0.93]))
    # two chrome speed lines either side of the clock
    splash = H.part(p, "Splash") & fwd
    if splash.any():
        P = p.P[splash]
        ax, dz = np.abs(P[:, 0]), P[:, 2] - CLOCK
        for k, (z0, x1) in enumerate(((0.10, 1.42), (-0.10, 1.30))):
            line = (np.abs(dz - z0) < 0.032) & (ax > 0.66) & (ax < x1)
            col = p.colour[splash]
            col[line] = np.array([0.93, 0.95, 0.98])
            col[(np.abs(dz - z0 + 0.045) < 0.013) & (ax > 0.66) & (ax < x1)] *= 0.72
            p.colour[splash] = col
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
        streak = np.clip(1 - np.abs(t - 1.25) / 0.16, 0, 1) * 0.30 + np.clip(1 - np.abs(t - 1.65) / 0.06, 0, 1) * 0.22
        base = np.array([0.07, 0.10, 0.15])[None, :] * (0.8 + 0.5 * np.clip((P[:, 2] - 1.25) / 1.0, 0, 1))[:, None]
        p.colour[win] = np.clip(base + streak[:, None] * np.array([0.75, 0.88, 1.0]), 0, 1)
    # the clock's face: twelve bold ticks and the minutes round a cream dial
    clock = H.part(p, "Clock") & fwd
    if clock.any():
        P = p.P[clock]
        dx, dz = P[:, 0], P[:, 2] - CLOCK
        r, a = np.hypot(dx, dz), np.arctan2(dx, dz)
        tick = (np.abs(((a / (2 * np.pi) * 12 + 0.5) % 1.0) - 0.5) < 0.075) & (r > 0.27) & (r < 0.385)
        fine = (np.abs(((a / (2 * np.pi) * 60 + 0.5) % 1.0) - 0.5) < 0.16) & (r > 0.345) & (r < 0.385)
        col = p.colour[clock]
        col[tick | fine] = np.array([0.13, 0.13, 0.15])
        p.colour[clock] = col
    # chrome, by what it mirrors
    mirror(p, H.part(p, "Arch", "ClockRing", "Bezels", "Door_Trim", "Door_Handle", "Handles", "Dish", "Legs", "HobEdge", "Band"))
    band(p, H.part(p, "Panel") & fwd, 2.70, 3.10)
    band(p, H.part(p, "Band") & fwd, 0.815, 0.895)
    band(p, H.part(p, "HobEdge") & fwd, HOB - 0.07, HOB + 0.03)
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.70, light=0.20, edge=0.12)
    p.edges(0.02, 0.30, mask=H.part(p, "Arch", "ClockRing", "Bezels", "Door_Trim", "Door_Handle", "Handles", "Dish", "Rack", "Legs", "Panel", "HobEdge", "Band"))

    lit = H.lit(p)
    p.colour[lit] = p.base[lit]
    H.jobs(p, c, "lit")
    rest = ~lit
    p.spill(H.part(p, "Lit_Bulb"), (1.0, 0.80, 0.45), radius=2.4, amount=0.50, onto=rest & (liner | H.part(p, "Rack", "Element")), points=300)
    p.spill(H.part(p, "Lit_Lamp"), (1.0, 0.70, 0.30), radius=0.35, amount=0.40, onto=rest & H.part(p, "Panel", "Bezels"), points=100)
