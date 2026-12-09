"""Camera stand tier 4 (C77): the carbon studio tripod for the black reflex camera.

The first stand bought as a tool, not made do with: three fat legs of woven carbon fibre in two
sections, hung from a machined aluminium spider by bolted yokes, each with a flip-lever lock and
a steel spike in a rubber cup; a short centre column with a canvas sandbag on its hook; a big
ball head with a violet tension dial (the camera's violet glass), a dovetail clamp and a long
quick-release plate that carries the body and steadies the lens. Two spirit levels.

What matters, in order: the wide, low stance of thick black legs with bright joints (rock steady,
from across the room), the ball head with its one violet dial (the precision), the sandbag (the
weight, and the only soft warm thing on it), the carbon weave (close to).

The camera looks along +X; one leg stands under the lens. The camera sits on the plate's rubber
pad; its bottom centre is at ATTACH["Camera"]. The stand does not include the camera.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import UP, Frame, box, chamfer, jp, kit, lathe, prism, ring, soft, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "stands", "camera-stand-04-v1", "STAND04", 4.05
CARBON, VIOLET, CANVAS, VIAL, PAD = (H.X[i] for i in range(5))
LEGS = (0.0, 120.0, 240.0)                                       # one leg under the lens, two behind
LIFT = -0.25                                                     # the heights below were drawn for a taller stand; all of it but the feet sits this much lower
PIVOT, FOOT = (0.50, 2.70 + LIFT), (2.02, 0.20)                  # a leg's hinge and its foot: (distance from the axis, height)
LEN = math.hypot(FOOT[0] - PIVOT[0], FOOT[1] - PIVOT[1])
DV = ((FOOT[0] - PIVOT[0]) / LEN, (FOOT[1] - PIVOT[1]) / LEN)    # along the leg, in (out, up)
DN = (-DV[1], DV[0])                                             # square to it, outwards
R_UP, R_LOW = 0.215, 0.165
BALL = (3.64, 0.34)                                              # the ball: its height, its radius
DIAL_Z = 3.53
TOP = 4.26 + LIFT                                                # the plate's pad: where the camera stands
BAG = [(-0.56, 0.98), (0.56, 0.98), (0.43, 1.84), (-0.43, 1.84)]  # the sandbag's outline, seen from the side (x, z)
U = Frame((0, 0, LIFT), (0, 0, 1), up=(0, 1, 0))                 # p(x, y, z) of the drawing
ATTACH = {"Camera": dict(at=(0.0, 0.0, TOP), yaw=0.0, note="the camera's bottom centre, on the plate's pad; it looks along +X")}
WITH = [dict(slug="camera-tier-04-v10", attach="Camera")]
WEIGHTS = {"Carbon*": 1.0, "Head*": 1.4, "Dial": 1.6, "Clamp": 1.3, "Plate": 1.2, "Bag": 1.2, "Hub": 1.2, "Lit*": 1.6, "Feet": 0.6, "Spikes": 0.5}
INFO = dict(tier=4, name="Carbon studio tripod", category="camera stand", camera="camera-tier-04-v10",
            notes="Carbon legs, ball head with a violet tension dial, dovetail clamp and long plate; a sandbag on the centre hook.")
VIEWS = [("front right", (1.0, -0.8, 0.45)), ("back left", (-0.9, 0.9, 0.5)), ("side", (0.1, -1.0, 0.25)), ("above", (0.5, -0.4, 1.3))]
VIEWS_WITH = VIEWS


def rad(deg, at=(0.0, 0.0, 0.0)):
    """The upright plane through the axis at `deg`: p(outwards, up, across)."""
    a = math.radians(deg)
    return Frame(at, (math.sin(a), -math.cos(a), 0.0), up=(0, 0, 1))


def on_leg(d, off=0.0):
    """A point of the leg's plane: d along the leg from its hinge, `off` outwards from its axis."""
    return (PIVOT[0] + DV[0] * d + DN[0] * off, PIVOT[1] + DV[1] * d + DN[1] * off)


def leg_axis(deg):
    """A leg's hinge point and its direction, in space."""
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return (PIVOT[0] * c, PIVOT[0] * s, PIVOT[1]), (DV[0] * c, DV[0] * s, DV[1])


def make():
    c = H.Asset(MOD)
    add = c.add
    L = LIFT
    alu, alu_d = c.t(H.ALU, 0.45, 0.98), c.t(H.ALU, 0.25, 0.75)
    steel, black, graphite = c.t(H.STEEL, 0.40, 0.95), c.t(H.GRAPHITE, 0.25, 0.70), c.t(H.GRAPHITE, 0.40, 0.90)
    carbon, rubber, violet = c.t(CARBON, 0.35, 0.90), c.t(PAD, 0.30, 0.85), c.t(VIOLET, 0.40, 0.95)

    # the spider: a turned hub with three bolted yokes, and a bullseye level between the back legs
    add("Hub", alu, lathe(U, 0, 0, [(0.30, 2.42), (0.46, 2.52), (0.46, 2.85), (0.35, 2.96), (0.22, 2.96)], sides=18))
    add("Lug", alu, lathe(U, -0.53, 0, [(0.13, 2.70), (0.13, 2.885), (0.11, 2.905), (0.0, 2.905)], sides=12))
    add("Lit_Bubble", kit.flat(VIAL, 0.80), lathe(U, -0.53, 0, [(0.085, 2.89), (0.085, 2.918), (0.0, 2.918)], sides=12))
    for k, deg in enumerate(LEGS):
        fr, frl = rad(deg), rad(deg, at=(0, 0, L))
        cheek = [(0.32, 2.53), (0.58, 2.53), (0.71, 2.64), (0.71, 2.77), (0.59, 2.89), (0.32, 2.89)]
        for d0, d1 in ((-0.345, -0.255), (0.255, 0.345)):
            add("Yokes", alu, chamfer(prism(frl, cheek, d0, d1), width=0.02))
        (px, py, pz), dirn = leg_axis(deg)
        a = math.radians(deg)
        t = (-math.sin(a), math.cos(a), 0.0)
        add("Bolts", steel, v1.rod((px - t[0] * 0.385, py - t[1] * 0.385, pz), (px + t[0] * 0.385, py + t[1] * 0.385, pz), 0.085, sides=8))
        ax = Frame((px, py, pz), dirn)
        add("Knuckle", alu_d, lathe(ax, 0, 0, [(0.21, -0.14), (0.262, -0.08), (0.262, 0.26), (0.23, 0.32)], sides=12))
        add(f"Carbon_{k}", carbon, lathe(ax, 0, 0, [(R_UP, 0.22), (R_UP, 1.50)], sides=12), lathe(ax, 0, 0, [(R_LOW, 1.76), (R_LOW, LEN + 0.02)], sides=12))
        # the flip lock: a collar where the sections meet, and its lever lying down the leg
        add("Locks", alu, lathe(ax, 0, 0, [(0.232, 1.42), (0.275, 1.46), (0.275, 1.74), (0.235, 1.82), (0.19, 1.82)], sides=12))
        lever = [on_leg(1.50, 0.24), on_leg(1.52, 0.385), on_leg(2.04, 0.30), on_leg(2.11, 0.24), on_leg(2.04, 0.205)]
        add("Levers", graphite, chamfer(prism(fr, lever, -0.085, 0.085), width=0.016))
        add("Bolts", steel, v1.rod(tuple(fr.p(*on_leg(1.59, 0.30), -0.115)), tuple(fr.p(*on_leg(1.59, 0.30), 0.115)), 0.045, sides=6))
        # the foot: a rubber cup round a steel spike
        fx, fy = FOOT[0] * math.cos(a), FOOT[0] * math.sin(a)
        add("Feet", rubber, lathe(UP, fx, fy, [(0.15, 0.055), (0.225, 0.10), (0.225, 0.27), (0.17, 0.37), (0.0, 0.37)], sides=12))
        add("Spikes", steel, lathe(UP, fx, fy, [(0.0, 0.0), (0.09, 0.10), (0.09, 0.15)], sides=8))

    # the centre column: its lock collar and wing knob, the hook under it
    add("Column", alu_d, lathe(U, 0, 0, [(0.16, 2.30), (0.16, 3.12)], sides=14))
    add("Collar", black, lathe(U, 0, 0, [(0.23, 2.94), (0.285, 2.98), (0.285, 3.07), (0.24, 3.11)], sides=14))
    ka = math.radians(60)
    kn = Frame((-0.22 * math.cos(ka), 0.22 * math.sin(ka), 3.025 + L), (-math.cos(ka), math.sin(ka), 0.0))
    add("Knobs", black, lathe(kn, 0, 0, [(0.045, 0.0), (0.045, 0.15), (0.105, 0.15), (0.105, 0.28), (0.08, 0.31), (0.0, 0.31)], sides=8))
    add("Hook", steel, v1.rod((0, 0, 2.33 + L), (0, 0, 2.10 + L), 0.045, sides=8),
        ring(Frame((0, 0, 2.06 + L), (1, 0, 0)), kit.ngon(0, 0, 0.115, 12), kit.ngon(0, 0, 0.06, 12), -0.028, 0.028))

    # the sandbag: a fat canvas pillow, heavier at the bottom, hung by a webbing loop sewn to a band across its top
    loop = lambda rx, rz: [(rx * math.cos(2 * math.pi * i / 12), rz * math.sin(2 * math.pi * i / 12)) for i in range(12)]      # noqa: E731
    add("Strap", rubber, ring(Frame((0, 0, 1.87 + L), (0, 1, 0)), loop(0.12, 0.17), loop(0.07, 0.12), -0.045, 0.045))
    side = Frame((0, 0, L), (0, -1, 0))
    o = kit.round_poly(BAG, 0.17, 3)
    add("Bag", c.t(CANVAS, 0.35, 0.95), kit.loft(side, [(kit.scaled(o, k), d) for k, d in
                                                     ((0.35, -0.33), (0.74, -0.30), (0.94, -0.21), (1.0, -0.07), (1.0, 0.07), (0.94, 0.21), (0.74, 0.30), (0.35, 0.33))], soft=True))
    add("Strap", rubber, chamfer(box(-0.40, 0.40, -0.075, 0.075, 1.74 + L, 1.865 + L, e=0.0), width=0.015))

    # the ball head: a pan base with its scale, the cup, the ball, the violet tension dial and a pan lock
    add("HeadBase", black, lathe(U, 0, 0, [(0.33, 3.10), (0.375, 3.135), (0.375, 3.30), (0.34, 3.345), (0.0, 3.345)], sides=24))
    add("PanLine", steel, lathe(U, 0, 0, [(0.388, 3.272), (0.388, 3.306)], sides=24))
    add("HeadCup", graphite, lathe(U, 0, 0, [(0.34, 3.33), (0.44, 3.41), (0.44, 3.63), (0.39, 3.72), (0.30, 3.72)], sides=24))
    bz, br = BALL
    add("HeadBall", c.t(H.ALU, 0.55, 1.0), lathe(U, 0, 0, [(br * math.sin(math.pi * i / 10), bz - br * math.cos(math.pi * i / 10)) for i in range(11)], sides=18, soft=True))
    add("Stem", steel, lathe(U, 0, 0, [(0.125, 3.90), (0.125, 4.0)], sides=12))
    dial = Frame((0, -0.41, DIAL_Z + L), (0, -1, 0))
    add("Dial", violet, lathe(dial, 0, 0, [(0.09, 0.0), (0.09, 0.07), (0.23, 0.09), (0.23, 0.26), (0.19, 0.31), (0.0, 0.31)], sides=20))
    add("DialDot", c.t(H.WHITE, 0.7, 1.0), lathe(dial, 0.0, 0.115, [(0.035, 0.295), (0.035, 0.322), (0.0, 0.322)], sides=8))
    pan = Frame((-0.35, 0, 3.22 + L), (-1, 0, 0))
    add("Knobs", black, lathe(pan, 0, 0, [(0.045, 0.0), (0.045, 0.08), (0.095, 0.08), (0.095, 0.19), (0.07, 0.215), (0.0, 0.215)], sides=8))

    # the clamp: a block with dovetail jaws and a screw knob, a tube level on its back; then the long plate and its pad
    add("Clamp", graphite, chamfer(box(-0.46, 0.46, -0.37, 0.37, 3.97 + L, 4.13 + L, e=0.0), width=0.022))
    along = Frame((0, 0, L), (1, 0, 0), up=(0, 0, 1))                                # looks along +X: p(y, z, x)
    for sy in (-1, 1):
        jaw = [(sy * 0.375, 4.115), (sy * 0.375, 4.205), (sy * 0.245, 4.205), (sy * 0.205, 4.115)]
        add("Clamp", graphite, prism(along, jaw, -0.46, 0.46))
    screw = Frame((0.0, 0.37, 4.05 + L), (0, 1, 0))
    add("Knobs", black, lathe(screw, 0, 0, [(0.05, -0.01), (0.05, 0.10), (0.14, 0.10), (0.14, 0.26), (0.11, 0.29), (0.0, 0.29)], sides=10))
    add("Level", alu, chamfer(box(-0.545, -0.45, -0.20, 0.20, 3.99 + L, 4.115 + L, e=0.0), width=0.015))
    add("Lit_Vial", kit.flat(VIAL, 0.80), v1.rod((-0.54, -0.14, 4.053 + L), (-0.54, 0.14, 4.053 + L), 0.042, sides=8))
    add("Plate", alu_d, chamfer(box(-0.72, 0.68, -0.225, 0.225, 4.122 + L, 4.242 + L, e=0.0), width=0.02))
    add("Pad", rubber, box(-0.66, 0.62, -0.18, 0.18, 4.235 + L, TOP, e=0.0))
    add("PlateStop", steel, lathe(U, -0.76, 0, [(0.05, 4.16), (0.05, 4.21), (0.0, 4.21)], sides=8))
    return c.done()


def mirror(p, mask, k=1.0):
    """Bare aluminium, painted by what it mirrors: the ceiling on what looks up, the room on its flanks
    (lighter towards the lamp), the floor on what looks down."""
    if not mask.any():
        return
    n = p.N[mask]
    up, dn = np.clip(n[:, 2], 0, 1)[:, None], np.clip(-n[:, 2], 0, 1)[:, None]
    lamp = (n[:, 0] * 0.79 - n[:, 1] * 0.61)[:, None]
    col = np.array([0.50, 0.53, 0.59]) * (1 - up - dn) * (1.0 + 0.22 * lamp) + np.array([0.76, 0.79, 0.85]) * up + np.array([0.27, 0.29, 0.34]) * dn
    p.colour[mask] = np.clip(col * k, 0, 1)


def weave(p, mask, deg, r):
    """Carbon twill on one leg: a 2 by 2 diagonal weave told by a small step of value, under one long reflection."""
    if not mask.any():
        return
    (px, py, pz), dirn = leg_axis(deg)
    d = np.array(dirn)
    a = math.radians(deg)
    e1 = np.array([-math.sin(a), math.cos(a), 0.0])
    e2 = np.cross(d, e1)
    Q = p.P[mask] - np.array([px, py, pz])
    t = Q @ d
    u = np.arctan2(Q @ e2, Q @ e1) * r
    s = 0.052
    i, j = np.floor(t / s), np.floor(u / s)
    warp = ((i + j) % 4) < 2
    ft, fu = t / s - i, u / s - j
    k = np.where(warp, 1.10 - 0.10 * np.abs(ft - 0.5) * 2, 0.90 - 0.06 * np.abs(fu - 0.5) * 2)
    edge = np.minimum(np.minimum(ft, 1 - ft), np.minimum(fu, 1 - fu)) < 0.07
    k = np.where(edge, k * 0.90, k)
    p.colour[mask] = np.clip(p.colour[mask] * k[:, None], 0, 1)


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2] - LIFT               # z as the drawing has it
    for k, deg in enumerate(LEGS):
        leg = H.part(p, f"Carbon_{k}")
        (px, py, pz), dirn = leg_axis(deg)
        t = (p.P - np.array([px, py, pz])) @ np.array(dirn)
        weave(p, leg & (t < 1.65), deg, R_UP)
        weave(p, leg & (t >= 1.65), deg, R_LOW)
    carbon = H.part(p, "Carbon_*")
    jp.gloss(p, carbon, (0.45, -0.35, 0.82), power=5.0, amount=0.16, colour=(0.80, 0.86, 1.0))

    metal = H.part(p, "Hub", "Yokes", "Locks", "Knuckle", "Column", "Plate", "Level", "Lug")
    mirror(p, H.part(p, "Hub", "Yokes", "Level", "Lug"))
    mirror(p, H.part(p, "Locks"), 0.86)
    locks = H.part(p, "Locks")                                           # two turned grooves round each lock collar
    for deg in LEGS:
        (px, py, pz), dirn = leg_axis(deg)
        Q = p.P - np.array([px, py, pz])
        t = Q @ np.array(dirn)
        near = np.linalg.norm(Q - t[..., None] * np.array(dirn), axis=-1) < 0.34
        groove = locks & near & ((np.abs(t - 1.535) < 0.011) | (np.abs(t - 1.665) < 0.011))
        p.colour[groove] *= 0.45
    mirror(p, H.part(p, "Knuckle", "Column", "Plate"), 0.78)
    jp.turned(p, H.part(p, "Hub", "Column", "Lug"), UP, amount=0.07)
    jp.brushed(p, H.part(p, "Yokes", "Plate", "Level"), axis=0, amount=0.07)
    p.vary(H.part(p, "Clamp", "HeadCup", "HeadBase", "Levers", "Collar"), 0.02, 0.5, seed=5)

    # the pan base's scale: a tick every 10 degrees, a long one every 30
    base = H.part(p, "HeadBase") & (np.hypot(x, y) > 0.36)
    if base.any():
        ang = np.degrees(np.arctan2(y, x)) % 360.0
        near = np.abs((ang + 5.0) % 10.0 - 5.0)
        long_ = np.abs((ang + 15.0) % 30.0 - 15.0) < 1.6
        tick = base & (near < 1.6) & (z > np.where(long_, 3.16, 3.20)) & (z < 3.255)
        p.fill(tick, (0.86, 0.88, 0.92))
    # knurled grips: the dial, and the black knobs
    dial = H.part(p, "Dial")
    if dial.any():
        ang = np.arctan2(z - DIAL_Z, x)
        rim = dial & (np.hypot(x, z - DIAL_Z) > 0.215) & (y < -0.50) & (y > -0.67)
        p.colour[rim] = np.clip(p.colour[rim] * (0.80 + 0.32 * (np.sin(ang[rim] * 36) > 0))[:, None], 0, 1)
        jp.gloss(p, dial, (0.2, -0.7, 0.7), power=10.0, amount=0.30)
    knobs = H.part(p, "Knobs")
    jp.ribs(p, knobs & (z > 3.90) & (y > 0.47), axis=0, pitch=0.045, colour=(0.30, 0.31, 0.34), amount=0.55)
    # the ball: polished, with the sky above and the floor below
    ball = H.part(p, "HeadBall")
    if ball.any():
        up = np.clip((p.N[ball][:, 2] + 0.2) / 1.2, 0, 1)
        col = np.array([0.34, 0.36, 0.42])[None, :] * (1 - up[:, None]) + np.array([0.90, 0.93, 1.0])[None, :] * up[:, None]
        p.colour[ball] = col
        jp.gloss(p, ball, (0.45, -0.35, 0.82), power=30.0, amount=0.7, colour=(1.0, 1.0, 1.0))
    # the sandbag: woven canvas, a seam round its belly, a sewn patch with two stencilled bars
    bag = H.part(p, "Bag")
    if bag.any():
        soft.weave(p, bag, seed=7)
        p.vary(bag, 0.04, 0.45, seed=9, warm=0.05)
        edge = bag & (np.abs(y) < 0.016)                              # the seam where its two faces are sewn
        p.tint(edge, (0.30, 0.26, 0.16), 0.55)
        patch = bag & (np.abs(x) < 0.25) & (z > 1.16) & (z < 1.40) & (np.abs(y) > 0.1)
        inner = patch & (np.abs(x) < 0.22) & (z > 1.19) & (z < 1.37)
        p.tint(patch & ~inner, (0.26, 0.22, 0.14), 0.75)
        p.tint(inner, (0.96, 0.90, 0.72), 0.55)
        bars = inner & (np.abs(x) < 0.15) & ((np.abs(z - 1.32) < 0.016) | (np.abs(z - 1.25) < 0.016))
        p.fill(bars, (0.20, 0.18, 0.14))
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.72, light=0.22, edge=0.10)
    p.edges(0.016, 0.30, mask=metal | H.part(p, "Bolts", "Spikes", "Stem", "Hook", "PlateStop", "PanLine", "Dial"))

    lit = H.lit(p)
    p.colour[lit] = p.base[lit]
    vial = H.part(p, "Lit_Vial")                                         # the bubble, and the two lines it sits between
    if vial.any():
        p.fill(vial & (np.abs(y) < 0.038), (0.97, 1.0, 0.86))
        p.fill(vial & (np.abs(np.abs(y) - 0.06) < 0.008), (0.16, 0.22, 0.06))
    bub = H.part(p, "Lit_Bubble")
    if bub.any():
        r = np.hypot(x + 0.53, y)
        p.fill(bub & (r < 0.028), (0.97, 1.0, 0.86))
        p.fill(bub & (np.abs(r - 0.05) < 0.006), (0.16, 0.22, 0.06))
    H.jobs(p, c, "lit")
