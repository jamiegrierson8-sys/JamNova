"""Oven tier 2 (C77): the rented flat's cooker.

A plain slot-in electric cooker, the kind a landlord buys: white enamel sides, a black ceramic
hob with four printed rings, a brushed steel fascia with six black knobs and a small teal clock,
a full black glass door with a steel bar handle, a white pan drawer on a black plinth. The
tenant's touch: a teal-striped tea towel over the door handle.

What matters, in order: the black glass front in a white box under a black hob (what it is, and
that it is newer and plainer than the first kitchen's cooker), the steel fascia with its clock
(read from across the room), the door that opens onto a grey cavity with two racks, a fan and a
lamp (the game's use of it).

The front is at -Y, the back flat against the wall at y = 0; 3.7 wide in the 4.0 oven slot. The
hob is level with the worktops at 3.20.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, FX, UP, box, chamfer, jp, kit, lathe, prism, rect, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "ovens", "oven-tier-02-v1", "OVEN02", 3.45
ENAMEL, CAVITY, BLACKGLASS, BULB, CLOCK, TEAL = (H.X[i] for i in range(6))
HW, FRONT, HOB = 1.85, -2.60, 3.20                              # half the width, the front face, the hob
FOOT = 0.26
C0, C1, CW, CD = 0.84, 2.54, 3.0, 2.20                          # the cavity: floor, roof, width, depth from the front
HINGE = (0.0, FRONT - 0.06, 0.74)
RACK, RACK2 = 1.30, 1.98
RINGS = [(-0.88, -1.92, 0.48), (0.88, -1.92, 0.36), (-0.88, -0.90, 0.36), (0.88, -0.90, 0.48)]
KNOBS = (-1.48, -1.06, -0.64, 0.64, 1.06, 1.48)
KZ = 2.92                                                       # the fascia's middle
D0, D1 = -FRONT - 0.006, -FRONT + 0.13                          # the door's back and front, as depths
BAR = (-D1 - 0.17, 2.44)                                        # the handle bar: y, z
TOWEL = (0.36, 1.16)                                            # the tea towel on it: from x to x
MOVING = {"Door": dict(parts=["Door*"], at=HINGE, axis=(1, 0, 0), open=84, range=(0, 84), note="drops forward and down")}
ATTACH = {"Tray": dict(at=(0.0, FRONT + 1.15, RACK + 0.03), yaw=0.0, note="a tray's middle, on the lower rack"),
          "Tray2": dict(at=(0.0, FRONT + 1.15, RACK2 + 0.03), yaw=0.0, note="a tray's middle, on the upper rack (0.5 clear above)"),
          "Food": dict(at=(0.0, FRONT + 1.15, RACK + 0.06), yaw=0.0, note="food standing on the lower rack"),
          **{f"Pan{i + 1}": dict(at=(x, y, HOB + 0.06), yaw=0.0, note="on a ring") for i, (x, y, r) in enumerate(RINGS)}}
WEIGHTS = {"Body": 1.0, "Door": 1.25, "Fascia": 1.4, "Lit_Clock": 2.6, "Knobs": 1.2, "Hob": 1.1, "Door_Towel": 1.3, "Rack": 0.45, "Plinth": 0.6, "Fan": 0.8}
INFO = dict(tier=2, name="Rented flat's cooker", category="oven", slot="4.0 x 2.6; hob at 3.20",
            notes="OVEN02_Door turns about the x axis at its bottom edge (0 to 84 degrees); the tea towel is part of the door. The cavity is 3.0 wide, 2.2 deep, 1.7 high, with two racks.")
VIEWS = [("front left", (-0.7, -1.0, 0.5)), ("front right", (0.8, -1.0, 0.35)), ("above", (-0.2, -0.6, 1.3)), ("side", (1.0, -0.15, 0.3))]


def pointer(cx, cy, r, turn):
    """A knob's pointer: a short bar from its middle to its rim, turned `turn` degrees clockwise from straight up."""
    a = math.radians(turn)
    u, s = (math.sin(a), math.cos(a)), (math.cos(a), -math.sin(a))
    q = [(-0.02, 0.02), (0.02, 0.02), (0.02, r), (-0.02, r)]
    return [(cx + x * s[0] + y * u[0], cy + x * s[1] + y * u[1]) for x, y in q]


def mirror(p, mask):
    """Polished steel, painted by what it mirrors: the sky above, the room below, a dark horizon between."""
    if not mask.any():
        return
    n = p.N[mask]
    t = np.clip(0.50 + 0.55 * n[:, 2] - 0.20 * np.abs(n[:, 0]) + 0.12 * (-n[:, 1]), 0, 1)
    t = np.where(np.abs(n[:, 2] + 0.15) < 0.22, t * 0.55, t)
    lo, hi = np.array([0.30, 0.33, 0.38]), np.array([0.97, 0.98, 1.0])
    p.colour[mask] = lo[None, :] + (hi - lo)[None, :] * t[:, None]


def make():
    c = H.Asset(MOD)
    add = c.add
    white, black = c.t(ENAMEL, 0.45, 0.97), c.t(H.BLACK, 0.3, 0.7)
    glass, steel, chrome = c.t(BLACKGLASS, 0.30, 0.80), c.t(H.ALU, 0.45, 0.95), c.t(H.STEEL, 0.45, 1.0)
    zc = (FOOT + HOB) / 2

    # the body: one white enamel box with the cavity cut into its front; a pan drawer; a black plinth
    body = c.body("Body", chamfer(prism(FA, kit.rrect(0, zc, 2 * HW, HOB - FOOT, 0.05, 2), 0.0, -FRONT), width=0.03), white)
    body.pocket(FA, -FRONT, rect(0, (C0 + C1) / 2, CW, C1 - C0), depth=CD)
    body.seat("Drawer", FA, -FRONT, H.cutrect(0, 0.50, 3.44, 0.36, 0.04), white, depth=0.03, proud=0.03)
    add("Plinth", black, box(-HW + 0.07, HW - 0.07, FRONT + 0.14, -0.06, 0.0, FOOT + 0.04, e=0.0))

    # the hob: one sheet of black ceramic glass (its rings are printed); a steel vent strip along the back
    add("Hob", glass, chamfer(box(-HW - 0.03, HW + 0.03, FRONT - 0.05, -0.012, HOB - 0.03, HOB + 0.05, e=0.0), width=0.02))
    add("Vent", steel, chamfer(box(-HW + 0.06, HW - 0.06, -0.30, -0.006, HOB + 0.02, HOB + 0.24, e=0.0), width=0.025))

    # the fascia: brushed steel, six knobs with white pointers, a clock in the middle
    add("Fascia", steel, chamfer(box(-HW + 0.04, HW - 0.04, FRONT - 0.05, FRONT + 0.02, 2.72, 3.12, e=0.0), width=0.02))
    f = -FRONT + 0.05                                                    # the fascia's face, as a depth
    for x, turn in zip(KNOBS, (0, 0, 120, 0, 205, 0)):
        add("Knobs", black, lathe(FA, x, KZ, [(0.155, f - 0.01), (0.155, f + 0.03), (0.125, f + 0.05), (0.125, f + 0.13), (0.10, f + 0.155), (0.0, f + 0.155)], sides=14))
        add("Pointers", c.t(H.WHITE, 0.6, 1.0), prism(FA, pointer(x, KZ, 0.12, turn), f + 0.145, f + 0.172))
    add("ClockFrame", black, chamfer(prism(FA, kit.rrect(0, KZ, 0.92, 0.32, 0.04, 2), f - 0.01, f + 0.03), width=0.01))
    add("Lit_Clock", kit.flat(CLOCK, 0.9), prism(FA, rect(0, KZ, 0.80, 0.22), f + 0.012, f + 0.045))
    c.picture("lit", "Lit_Clock", FA, 0.0, KZ, 0.80, 0.22, "clock", depth=f + 0.045, tol=0.01, cos=0.9)

    # the cavity: runners at three heights, two wire racks, the element under the roof, a fan at the back, a lamp
    dark = c.t(CAVITY, 0.35, 0.80)
    for sx in (-1, 1):
        for z in (RACK - 0.07, 1.57, RACK2 - 0.07):
            add("Runners", dark, box(sx * CW / 2 - 0.07, sx * CW / 2 + 0.07, FRONT + 0.15, FRONT + CD - 0.10, z, z + 0.05, e=0.0))
    y0, y1, rx = FRONT + 0.20, FRONT + CD - 0.16, CW / 2 - 0.03
    for rz in (RACK, RACK2):
        for y in (y0, y1):
            add("Rack", chrome, v1.rod((-rx, y, rz), (rx, y, rz), 0.03, sides=6))
        for i in range(11):
            x = -rx + 0.12 + i * (2 * rx - 0.24) / 10
            add("Rack", chrome, v1.rod((x, y0, rz - 0.012), (x, y1, rz - 0.012), 0.022 if i not in (0, 10) else 0.03, sides=6))
    for sx in (-1, 1):
        add("Element", c.t(H.GRAPHITE, 0.35, 0.80), v1.rod((sx * 0.9, FRONT + 0.35, C1 - 0.09), (sx * 0.9, FRONT + CD - 0.05, C1 - 0.09), 0.035, sides=6),
            v1.rod((sx * 0.35, FRONT + 0.35, C1 - 0.09), (sx * 0.35, FRONT + CD - 0.05, C1 - 0.09), 0.035, sides=6),
            v1.rod((sx * 0.9, FRONT + 0.37, C1 - 0.10), (sx * 0.35, FRONT + 0.37, C1 - 0.10), 0.03, sides=6))
    back = -FRONT - CD                                                   # the cavity's back wall, as a depth
    add("Fan", dark, lathe(FA, 0.0, 1.62, [(0.56, back - 0.02), (0.56, back + 0.05), (0.48, back + 0.09), (0.0, back + 0.09)], sides=20))
    add("Lit_Bulb", kit.flat(BULB, 0.95), lathe(FA, 1.16, C1 - 0.30, [(0.11, back - 0.02), (0.11, back + 0.04), (0.07, back + 0.09), (0.0, back + 0.10)], sides=10))

    # the door: hinged along its bottom edge; one sheet of black glass, a steel bar handle, a tea towel over it
    add("Door", glass, chamfer(prism(FA, kit.rrect(0, 1.70, 3.56, 1.92, 0.05, 2), D0, D1), width=0.025))
    add("Door_Liner", c.t(CAVITY, 0.30, 0.75), chamfer(prism(FA, kit.rrect(0, 1.69, 2.90, 1.60, 0.06, 2), D0 - 0.05, D0 + 0.01), width=0.02))      # the inner panel that plugs the opening
    by, bz = BAR
    for sx in (-1, 1):
        add("Door_Handle", chrome, lathe(FA, sx * 1.42, bz, [(0.065, D1 - 0.01), (0.065, D1 + 0.14), (0.0, D1 + 0.14)], sides=8))
    add("Door_Handle", chrome, v1.rod((-1.60, by, bz), (1.60, by, bz), 0.055, sides=10))
    cloth = [(by - 0.098, 1.42), (by - 0.066, 1.42), (by - 0.066, bz), (by - 0.03, bz + 0.062), (by + 0.03, bz + 0.062), (by + 0.066, bz),
             (by + 0.066, 1.84), (by + 0.098, 1.84), (by + 0.098, bz + 0.03), (by + 0.06, bz + 0.094), (by - 0.06, bz + 0.094), (by - 0.098, bz + 0.03)]
    add("Door_Towel", c.t(H.WHITE, 0.6, 1.0), prism(FX, cloth, TOWEL[0], TOWEL[1]))
    return c.done()


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    up, fwd = p.facing((0, 0, 1), 0.7), p.facing((0, -1, 0), 0.7)
    body = H.part(p, "Body", "Drawer")
    inside = H.part(p, "Body") & (np.abs(x) < CW / 2 + 0.02) & (z > C0 - 0.02) & (z < C1 + 0.02) & (y > FRONT + 0.03)
    liner = inside | H.part(p, "Door_Liner", "Runners", "Fan")
    enamel = body & ~inside

    # enamel: a clean, slightly cool white; the pan drawer's finger grip is a dark line under its top edge
    p.vary(enamel, 0.012, 1.2, seed=3)
    grip = H.part(p, "Drawer") & fwd & (z > 0.615) & (z < 0.645) & (np.abs(x) < 1.1)
    p.fill(grip, (0.30, 0.31, 0.34))
    # the cavity: dark grey enamel with a fine pale speckle; the fan's cover is slotted
    if liner.any():
        P = p.P[liner]
        speck = jp.noise(P, 0.035, 11)
        col = np.array([0.20, 0.21, 0.24])[None, :] * (0.9 + 0.3 * jp.noise(P, 0.5, 2))[:, None]
        col = np.where((speck > 0.91)[:, None], col * 0.75 + np.array([0.78, 0.80, 0.84]) * 0.25, col)
        p.colour[liner] = np.clip(col, 0, 1)
    fan = H.part(p, "Fan") & fwd
    if fan.any():
        P = p.P[fan]
        r, a = np.hypot(P[:, 0], P[:, 2] - 1.62), np.arctan2(P[:, 0], P[:, 2] - 1.62)
        slot = (np.abs(((a / (2 * np.pi) * 16 + 0.5) % 1.0) - 0.5) < 0.20) & (r > 0.16) & (r < 0.44)
        col = p.colour[fan]
        col[slot] = np.array([0.05, 0.05, 0.06])
        col[r < 0.07] = np.array([0.55, 0.57, 0.60])
        p.colour[fan] = col
    # black glass: the door, with a window a shade lighter inside a fine grey line, and slanted reflections
    door = H.part(p, "Door") & fwd
    if door.any():
        P = p.P[door]
        t = P[:, 0] + 0.9 * P[:, 2]
        streak = np.clip(1 - np.abs(t - 1.30) / 0.20, 0, 1) * 0.20 + np.clip(1 - np.abs(t - 1.78) / 0.07, 0, 1) * 0.15 + np.clip(1 - np.abs(t + 0.35) / 0.10, 0, 1) * 0.08
        dx, dz = np.abs(P[:, 0]) - 1.32, np.abs(P[:, 2] - 1.62) - 0.52
        d = np.maximum(dx, dz)                                           # < 0 inside the window
        base = np.where((d < 0)[:, None], np.array([0.085, 0.105, 0.135]), np.array([0.035, 0.04, 0.05]))
        base = base * (0.85 + 0.35 * np.clip((P[:, 2] - 0.8) / 1.8, 0, 1))[:, None]
        col = base + streak[:, None] * np.array([0.75, 0.88, 1.0])
        col = np.where((np.abs(d) < 0.012)[:, None], np.array([0.42, 0.44, 0.48]), col)
        p.colour[door] = np.clip(col, 0, 1)
    # the hob: four printed rings (a line at the rim, a finer one inside), a red residual-heat dot at the front
    hob = H.part(p, "Hob") & up
    if hob.any():
        P = p.P[hob]
        t = P[:, 0] - 0.7 * P[:, 1]
        col = np.array([0.04, 0.045, 0.055])[None, :] + (np.clip(1 - np.abs(t - 1.9) / 0.35, 0, 1) * 0.10 + np.clip(1 - np.abs(t + 0.2) / 0.12, 0, 1) * 0.07)[:, None] * np.array([0.75, 0.88, 1.0])
        for rx_, ry_, rr in RINGS:
            d = np.hypot(P[:, 0] - rx_, P[:, 1] - ry_)
            line = (np.abs(d - rr) < 0.016) | (np.abs(d - rr * 0.58) < 0.009)
            col = np.where(line[:, None], np.array([0.50, 0.52, 0.56]), col)
        dot = np.hypot(P[:, 0], P[:, 1] - (FRONT + 0.22)) < 0.045
        col = np.where(dot[:, None], np.array([0.90, 0.20, 0.14]), col)
        p.colour[hob] = np.clip(col, 0, 1)
    # brushed steel: the fascia, with a tick over each knob, and the vent strip with its slots
    steel = H.part(p, "Fascia", "Vent")
    p.fill(steel, (0.76, 0.78, 0.81))
    jp.brushed(p, steel, axis=0, amount=0.07)
    fascia = H.part(p, "Fascia") & fwd
    for kx in KNOBS:
        p.fill(fascia & (np.abs(x - kx) < 0.012) & (z > KZ + 0.155) & (z < KZ + 0.185), (0.16, 0.16, 0.18))
    vent = H.part(p, "Vent") & up & (np.abs(x) < HW - 0.30) & (y > -0.24) & (y < -0.07)
    jp.ribs(p, vent, axis=0, pitch=0.16, colour=(0.10, 0.10, 0.12), amount=0.85)
    mirror(p, H.part(p, "Door_Handle", "Rack"))
    # the tea towel: white cotton, two teal stripes near each hem and a fine one up the middle
    towel = H.part(p, "Door_Towel")
    if towel.any():
        P = p.P[towel]
        col = np.array([0.95, 0.95, 0.92])[None, :] * (0.95 + 0.08 * jp.noise(P * np.array([6.0, 1.0, 1.0]), 0.03, 3))[:, None]
        front = P[:, 1] < BAR[0]
        hem = np.where(front, P[:, 2] - 1.42, P[:, 2] - 1.84)
        stripe = ((hem > 0.10) & (hem < 0.19)) | ((hem > 0.24) & (hem < 0.28)) | (np.abs(P[:, 0] - (TOWEL[0] + TOWEL[1]) / 2) < 0.02)
        col = np.where(stripe[:, None], np.array([0.10, 0.56, 0.56]), col)
        p.colour[towel] = np.clip(col, 0, 1)
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.70, light=0.18, edge=0.10)
    p.edges(0.02, 0.28, mask=H.part(p, "Door_Handle", "Rack", "Fascia", "Vent"))

    lit = H.lit(p)
    p.colour[lit] = p.base[lit]
    H.jobs(p, c, "lit")
    rest = ~lit
    p.spill(H.part(p, "Lit_Bulb"), (1.0, 0.84, 0.55), radius=2.4, amount=0.38, onto=rest & (liner | H.part(p, "Rack", "Element")), points=300)
    p.spill(H.part(p, "Lit_Clock"), (0.30, 1.0, 0.90), radius=0.30, amount=0.35, onto=rest & H.part(p, "ClockFrame", "Fascia"), points=100)
