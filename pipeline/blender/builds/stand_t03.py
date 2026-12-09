"""Camera stand tier 3 (C77): the enthusiast's photo tripod, made for the bridge camera.

The first stand that was bought on purpose. Black anodised three-section legs with red twist
locks (the bridge camera's red shoulders), foam grips on the two rear legs, a mid-level brace, a
silver geared centre column with its rack and crank, and a three-way pan head: a pan base with a
degree scale, a tilt block, two handles, a tube level, and a quick-release plate cut for this
camera's short body so the long lens hangs clear in front.

What matters, in order: the tripod's stance and the six red collars (what it is, and whose), the
three-way head with its two handles (the step up from a travel tripod), the geared column.

The camera looks along +X; one leg stands under the lens. The camera's bottom centre is at
ATTACH["Camera"]. The stand does not include the camera.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import UP, Frame, box, chamfer, jp, kit, lathe, prism, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "stands", "camera-stand-03-v1", "STAND03", 4.4
RED, FOAM, LIME, ANOD = (H.X[i] for i in range(4))
HUB = 3.10                                                       # the height of the leg hinges
R0, R1 = 0.46, 1.98                                              # a leg's hinge and its foot, from the middle
LEGS = (0.0, 120.0, 240.0)                                       # one leg under the lens
LEN = math.hypot(R1 - R0, HUB - 0.10)
COL0, COL1 = 1.72, 3.78                                          # the centre column
PLATE = COL1 + 0.58                                                     # the top of the quick-release plate
PX0, PX1, PY = -0.50, 0.26, 0.40                                 # the plate: under the camera's body, short of its lens
ATTACH = {"Camera": dict(at=(0.0, 0.0, PLATE), yaw=0.0, note="the camera's bottom centre; it looks along +X")}
WITH = [dict(slug="camera-tier-03-v10", attach="Camera")]
WEIGHTS = {"Collars": 1.4, "PanBase": 1.4, "Level": 1.6, "Plate": 1.2, "Head": 1.2, "Foam": 1.1, "Legs": 0.9, "Feet": 0.6, "Brace": 0.7, "Struts": 0.6}
INFO = dict(tier=3, name="Photo tripod", category="camera stand", camera="camera-tier-03-v10",
            notes="Black tripod with red twist locks, a geared column and a three-way pan head; the camera sits on the quick-release plate.")
VIEWS = [("front right", (1.0, -0.8, 0.45)), ("back left", (-0.9, 0.9, 0.5)), ("side", (0.1, -1.0, 0.25)), ("above", (0.5, -0.4, 1.3))]
VIEWS_WITH = VIEWS


def leg(k):
    """Leg k: its hinge, its foot, its direction, and the point a given way along it."""
    a = math.radians(LEGS[k])
    top = (R0 * math.cos(a), R0 * math.sin(a), HUB)
    foot = (R1 * math.cos(a), R1 * math.sin(a), 0.10)
    d = tuple((foot[i] - top[i]) / LEN for i in range(3))
    return a, top, foot, d, lambda t: tuple(top[i] + d[i] * t for i in range(3))


def make():
    c = H.Asset(MOD)
    add = c.add
    anod, cast = c.t(ANOD, 0.20, 0.80), c.t(H.GRAPHITE, 0.35, 0.85)
    red, steel, alu = c.t(RED, 0.45, 0.95), c.t(H.STEEL, 0.40, 0.95), c.t(H.ALU, 0.35, 0.88)
    foam, rubber = c.t(FOAM, 0.35, 0.80), c.t(H.RUBBER, 0.30, 0.75)

    # the shoulder: a casting the column passes through, with a hinge for each leg
    add("Cast", cast, lathe(UP, 0, 0, [(0.22, HUB - 0.30), (0.34, HUB - 0.22), (0.40, HUB - 0.06), (0.40, HUB + 0.12), (0.30, HUB + 0.24), (0.20, HUB + 0.26), (0.0, HUB + 0.26)], sides=18))
    for k in range(3):
        a, top, foot, d, at = leg(k)
        tang = (-math.sin(a), math.cos(a), 0.0)
        add("Cast", cast, lathe(Frame(top, tang), 0, 0, [(0.0, -0.21), (0.14, -0.21), (0.16, -0.19), (0.16, 0.19), (0.14, 0.21), (0.0, 0.21)], sides=12))
        add("Bolts", steel, lathe(Frame(top, tang), 0, 0, [(0.0, -0.245), (0.07, -0.245), (0.07, 0.245), (0.0, 0.245)], sides=6))
        fr = Frame(top, d)
        add("Cast", cast, lathe(fr, 0, 0, [(0.17, 0.0), (0.195, 0.05), (0.195, 0.28), (0.165, 0.34)], sides=12, soft=True))
        out = (-d[2] * math.cos(a), -d[2] * math.sin(a), math.hypot(d[0], d[1]))
        add("Caps", red, lathe(Frame(at(0.165), out), 0, 0, [(0.07, 0.12), (0.07, 0.225), (0.05, 0.245), (0.0, 0.245)], sides=4))
        # three sections, each slimmer; a red twist lock where one slides into the next
        add("Legs", anod, lathe(fr, 0, 0, [(0.16, 0.10), (0.16, 1.34)], sides=12, soft=True),
            lathe(fr, 0, 0, [(0.13, 1.30), (0.13, 2.42)], sides=12, soft=True), lathe(fr, 0, 0, [(0.10, 2.38), (0.10, LEN + 0.02)], sides=10, soft=True))
        for t, r in ((1.23, 0.215), (2.31, 0.182)):
            add("Collars", red, lathe(fr, 0, 0, [(r - 0.045, t - 0.02), (r, t), (r, t + 0.22), (r - 0.03, t + 0.25), (r - 0.06, t + 0.285)], sides=16))
            add("Rings", steel, lathe(fr, 0, 0, [(r - 0.022, t + 0.242), (r - 0.022, t + 0.288), (r - 0.07, t + 0.30)], sides=16))
        if k:                                                            # foam grips on the two rear legs
            add("Foam", foam, lathe(fr, 0, 0, [(0.165, 0.345), (0.218, 0.38), (0.218, 0.90), (0.165, 0.935)], sides=12, soft=True))
        add("Feet", rubber, lathe(UP, foot[0], foot[1], [(0.0, 0.0), (0.14, 0.0), (0.175, 0.045), (0.175, 0.11), (0.115, 0.26), (0.0, 0.27)], sides=10))
        # the brace: a clamp on the leg, a flat strut down to the ring on the column
        t = 1.065
        add("Brace", cast, lathe(fr, 0, 0, [(0.15, t - 0.08), (0.205, t - 0.055), (0.205, t + 0.055), (0.15, t + 0.08)], sides=12))
        q = at(t)
        add("Struts", c.t(H.GUNMETAL, 0.45, 0.95), v1.rod((q[0] - 0.09 * math.cos(a), q[1] - 0.09 * math.sin(a), q[2] - 0.03), (0.17 * math.cos(a), 0.17 * math.sin(a), COL0 + 0.13), 0.058, sides=6))
    add("Brace", cast, lathe(UP, 0, 0, [(0.15, COL0 + 0.02), (0.225, COL0 + 0.06), (0.225, COL0 + 0.20), (0.15, COL0 + 0.24)], sides=14))

    # the geared column: a silver tube, its rack up the back, a rubber stop under it
    add("Column", alu, lathe(UP, 0, 0, [(0.135, COL0 + 0.02), (0.135, COL1 + 0.02)], sides=14, soft=True))
    add("Rack", c.t(H.GUNMETAL, 0.35, 0.80), box(-0.178, -0.12, -0.05, 0.05, COL0 + 0.28, COL1 - 0.08, e=0.0))
    add("Feet", rubber, lathe(UP, 0, 0, [(0.0, COL0 - 0.07), (0.12, COL0 - 0.07), (0.165, COL0 - 0.03), (0.165, COL0 + 0.04), (0.0, COL0 + 0.04)], sides=12))
    # the gearbox on the shoulder, and its crank
    add("Cast", cast, chamfer(box(-0.58, -0.20, -0.18, 0.18, HUB - 0.17, HUB + 0.20, e=0.0), width=0.035))
    ax = (-0.40, HUB + 0.01)
    add("Bolts", steel, v1.rod((ax[0], -0.16, ax[1]), (ax[0], -0.36, ax[1]), 0.06, sides=8))
    add("Crank", cast, chamfer(prism(Frame((0, -0.34, 0), (0, -1, 0)), [(ax[0] - 0.075, ax[1] + 0.075), (ax[0] + 0.075, ax[1] + 0.075), (ax[0] + 0.06, ax[1] - 0.40), (ax[0] - 0.06, ax[1] - 0.40)], -0.04, 0.04), width=0.015))
    add("Grips", foam, lathe(Frame((ax[0], -0.36, ax[1] - 0.33), (0, -1, 0)), 0, 0, [(0.05, 0.0), (0.078, 0.025), (0.078, 0.24), (0.0, 0.26)], sides=10))
    add("Caps", red, lathe(Frame((ax[0], -0.36, ax[1] - 0.33), (0, -1, 0)), 0, 0, [(0.084, 0.235), (0.084, 0.285), (0.0, 0.295)], sides=10))
    # the column lock: a knob between the two front legs' gap
    kd = (math.cos(math.radians(60)), math.sin(math.radians(60)), 0.0)
    kf = Frame((0.0, 0.0, HUB + 0.02), kd)
    add("Bolts", steel, lathe(kf, 0, 0, [(0.05, 0.32), (0.05, 0.52)], sides=6))
    add("Knobs", cast, lathe(kf, 0, 0, [(0.07, 0.47), (0.135, 0.50), (0.135, 0.62), (0.095, 0.645)], sides=6))
    add("Caps", red, lathe(kf, 0, 0, [(0.098, 0.64), (0.098, 0.665), (0.0, 0.675)], sides=6))

    # the three-way head: a pan base with a scale, a tilt block, the platform and its plate
    add("PanBase", cast, lathe(UP, 0, 0, [(0.19, COL1 - 0.04), (0.33, COL1 + 0.01), (0.33, COL1 + 0.17), (0.27, COL1 + 0.20), (0.0, COL1 + 0.20)], sides=24))
    add("Caps", red, lathe(UP, 0, 0, [(0.345, COL1 + 0.012), (0.345, COL1 + 0.045), (0.32, COL1 + 0.045)], sides=24))
    z0 = COL1 + 0.19
    add("Head", cast, chamfer(box(-0.27, 0.27, -0.30, 0.30, z0, z0 + 0.30, c=0.07, e=0.0), width=0.03))
    add("Knobs", cast, lathe(Frame((0.0, 0.29, z0 + 0.15), (0, 1, 0)), 0, 0, [(0.09, 0.0), (0.145, 0.03), (0.145, 0.15), (0.105, 0.18)], sides=8))
    add("Caps", red, lathe(Frame((0.0, 0.29, z0 + 0.15), (0, 1, 0)), 0, 0, [(0.108, 0.175), (0.108, 0.20), (0.0, 0.21)], sides=8))
    p0 = PLATE - 0.075                                                   # the platform's top
    add("Head", cast, chamfer(box(PX0 - 0.07, PX1 + 0.07, -PY - 0.08, PY + 0.08, z0 + 0.28, p0, c=0.06, e=0.0), width=0.025))
    add("Plate", c.t(H.GUNMETAL, 0.40, 0.90), chamfer(box(PX0, PX1, -PY, PY, p0 - 0.01, PLATE - 0.018, c=0.05, e=0.0), width=0.015))
    add("Pad", rubber, box(PX0 + 0.06, PX1 - 0.06, -PY + 0.06, PY - 0.06, PLATE - 0.03, PLATE, e=0.0))
    # the plate's release lever, on the right
    add("Caps", red, chamfer(prism(UP, [(0.06, PY + 0.07), (0.20, PY + 0.07), (0.30, PY + 0.21), (0.21, PY + 0.25), (0.06, PY + 0.13)], p0 - 0.085, p0 - 0.025), width=0.012))
    # a tube level across the back of the platform, where the photographer sees it
    lx, lz = PX0 - 0.105, p0 - 0.07
    add("Head", cast, box(lx - 0.045, lx + 0.05, -0.21, 0.21, lz - 0.055, lz + 0.025, e=0.0))
    add("Level", kit.flat(LIME, 0.80), lathe(Frame((lx - 0.01, -0.17, lz + 0.015), (0, 1, 0)), 0, 0, [(0.0, 0.0), (0.04, 0.012), (0.04, 0.328), (0.0, 0.34)], sides=10, soft=True))
    # the two handles: the long one back to the photographer's hand, the short one out to the left
    for name, a, b, grip in (("long", (-0.22, 0.12, z0 + 0.16), (-1.62, 0.12, z0 - 0.18), 0.62), ("short", (-0.04, -0.27, z0 + 0.12), (0.10, -1.12, z0 - 0.05), 0.42)):
        n = math.sqrt(sum((b[i] - a[i]) ** 2 for i in range(3)))
        fr = Frame(a, tuple((b[i] - a[i]) / n for i in range(3)))
        add("Handles", steel, lathe(fr, 0, 0, [(0.058, 0.0), (0.058, n - grip + 0.03)], sides=8, soft=True))
        add("Head", cast, lathe(fr, 0, 0, [(0.095, 0.01), (0.095, 0.15), (0.065, 0.19)], sides=8))
        add("Grips", foam, lathe(fr, 0, 0, [(0.065, n - grip), (0.105, n - grip + 0.035), (0.112, n - 0.05), (0.08, n)], sides=10, soft=True))
        add("Caps", red, lathe(fr, 0, 0, [(0.086, n - 0.015), (0.086, n + 0.035), (0.0, n + 0.048)], sides=10))
    return c.done()


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    legs, collars, foam = H.part(p, "Legs"), H.part(p, "Collars"), H.part(p, "Foam", "Grips")
    metal = H.part(p, "Column", "Handles", "Rings", "Bolts", "Struts")
    castm = H.part(p, "Cast", "Head", "PanBase", "Knobs", "Crank")

    # black anodised tube: a long soft highlight; red anodised locks with a grip of fine rings
    jp.gloss(p, legs, (0.35, -0.55, 0.75), power=5.0, amount=0.22, colour=(0.80, 0.86, 1.0))
    for k in range(3):                                                   # the rings run round each lock, across its own leg
        a, top, foot, d, at = leg(k)
        t = (p.P - np.array(top)) @ np.array(d)
        near = collars & (np.hypot(x - (top[0] + d[0] * t), y - (top[1] + d[1] * t)) < 0.32)
        groove = near & ((t / 0.055) % 1.0 < 0.34)
        p.tint(groove, (0.42, 0.02, 0.05), 0.60)
        grip = H.part(p, "Foam") & (np.hypot(x - (top[0] + d[0] * t), y - (top[1] + d[1] * t)) < 0.34)
        p.tint(grip & ((t / 0.105) % 1.0 < 0.22), (0.03, 0.03, 0.04), 0.55)        # the foam's moulded rings
    jp.gloss(p, collars | H.part(p, "Caps"), (0.35, -0.55, 0.75), power=7.0, amount=0.30)
    p.vary(foam, 0.05, 0.05, seed=5)
    p.vary(castm, 0.03, 0.5, seed=7)
    jp.brushed(p, H.part(p, "Column", "Handles"), axis=2, amount=0.08)
    rack = H.part(p, "Rack")
    jp.ribs(p, rack & ~p.facing((0, 0, 1), 0.5) & ~p.facing((0, 0, -1), 0.5), axis=2, pitch=0.07, colour=(0.10, 0.10, 0.12), amount=0.85)   # its teeth
    # the pan base's scale: a tick every ten degrees, a long one every thirty
    base = H.part(p, "PanBase") & (np.hypot(p.N[..., 0], p.N[..., 1]) > 0.8)
    if base.any():
        ang = np.degrees(np.arctan2(y, x))
        fine = (np.abs((ang / 10.0 + 0.5) % 1.0 - 0.5) < 0.09) & (z > COL1 + 0.105)
        long_ = (np.abs((ang / 30.0 + 0.5) % 1.0 - 0.5) < 0.035) & (z > COL1 + 0.06)
        p.fill(base & (fine | long_), (0.90, 0.90, 0.86))
    # the level: a pale bubble between two lines
    vial = H.part(p, "Level")
    if vial.any():
        p.tint(vial & (np.abs(y) < 0.045), (1.0, 1.0, 0.92), 0.85)
        p.fill(vial & (np.abs(np.abs(y) - 0.075) < 0.008), (0.10, 0.14, 0.05))
    pad = H.part(p, "Pad")
    jp.ribs(p, pad & p.facing((0, 0, 1), 0.8), axis=0, pitch=0.07, colour=(0.05, 0.05, 0.06), amount=0.55)
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.72, light=0.22, edge=0.10)
    p.edges(0.014, 0.26, mask=metal | H.part(p, "Plate"))
    p.edges(0.014, 0.16, mask=collars | H.part(p, "Caps"))
    glow = vial & ~p.facing((0, 0, -1), 0.3)                             # the vial keeps its colour in shadow, as liquid does
    p.colour[glow] = 0.55 * p.colour[glow] + 0.45 * np.clip(p.colour[glow] * 1.5, 0, 1)
