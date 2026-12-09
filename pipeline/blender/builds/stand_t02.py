"""Camera stand tier 2 (C77): the travel tripod for the blue compact camera.

The first real tripod, and the cheapest real one: three thin aluminium legs in two sections with
blue flip locks (the camera's blue), rubber feet, braces to a short geared centre column with a
crank, and a small pan-tilt head with one pan handle and a quick-release plate no bigger than the
compact that sits on it. Its drawstring carry bag hangs from the hook under the column: the weight
that keeps a tripod this light from blowing over, and the thing a player remembers.

What matters, in order: the spindly three-legged silhouette with the blue locks, the bag swinging
under it, the little head and its handle.

The camera looks along +X. Its bottom centre is at ATTACH["Camera"], on the plate's pad. The pan
handle runs back and down, below the camera's display. The stand does not include the camera.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import UP, Frame, box, chamfer, jp, kit, lathe, prism, soft, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "stands", "camera-stand-02-v1", "STAND02", 4.3
BLUE, BAG, LEVEL, TUBE = (H.X[i] for i in range(4))
HUB = 3.02                                                       # where the legs hinge
FOOT_R, PIVOT_R = 1.88, 0.28                                     # the feet's circle, the hinges' circle
ANGLES = (0.0, 120.0, 240.0)                                     # one leg under the lens
TOP = 4.20                                                       # the pad the camera sits on
BAG_X = 0.06
ATTACH = {"Camera": dict(at=(0.0, 0.0, TOP), yaw=0.0, note="the camera's bottom centre; it looks along +X")}
WITH = [dict(slug="camera-tier-02-v10", attach="Camera")]
WEIGHTS = {"Bag": 1.3, "Plate": 1.3, "Pad": 1.0, "Yoke": 1.2, "Locks": 1.2, "Upper": 0.8, "Lower": 0.8, "Braces": 0.6}
INFO = dict(tier=2, name="Travel tripod", category="camera stand", camera="camera-tier-02-v10",
            notes="A light aluminium tripod; the camera sits on the quick-release pad. Its carry bag hangs from the column hook.")
VIEWS = [("front right", (1.0, -0.8, 0.45)), ("back left", (-0.9, 0.9, 0.5)), ("side", (0.1, -1.0, 0.25)), ("above", (0.5, -0.4, 1.3))]
VIEWS_WITH = VIEWS


def leg(k):
    """Leg k: its hinge point, its foot, its length, its direction and its outward direction."""
    a = math.radians(ANGLES[k])
    out = (math.cos(a), math.sin(a), 0.0)
    top = (PIVOT_R * out[0], PIVOT_R * out[1], HUB)
    foot = (FOOT_R * out[0], FOOT_R * out[1], 0.10)
    d = [foot[i] - top[i] for i in range(3)]
    n = math.sqrt(sum(v * v for v in d))
    return top, foot, n, tuple(v / n for v in d), out


def along(top, d, t):
    return tuple(top[i] + d[i] * t for i in range(3))


def make():
    c = H.Asset(MOD)
    add = c.add
    tube, cast = c.t(TUBE, 0.28, 0.80), c.t(H.GUNMETAL, 0.35, 0.85)
    blue, rubber, steel = c.t(BLUE, 0.45, 0.95), c.t(H.RUBBER, 0.35, 0.80), c.t(H.STEEL, 0.45, 1.0)

    # the legs: an upper tube, a flip lock, a thinner lower tube, a rubber foot; a brace to the column
    for k in range(3):
        top, foot, n, d, out = leg(k)
        fr = Frame(top, d)
        side = (-out[1], out[0], 0.0)
        add("Upper", tube, lathe(fr, 0, 0, [(0.10, -0.03), (0.10, n * 0.52)], sides=12))
        add("Lower", tube, lathe(fr, 0, 0, [(0.07, n * 0.49), (0.07, n - 0.02)], sides=10))
        add("Locks", blue, lathe(fr, 0, 0, [(0.105, n * 0.475), (0.15, n * 0.485), (0.15, n * 0.565), (0.09, n * 0.585), (0.07, n * 0.588)], sides=10))
        dot = sum(out[i] * d[i] for i in range(3))                                    # the lock's lever: a paddle lying on the lower tube, outside
        nrm = [out[i] - dot * d[i] for i in range(3)]
        ln = math.sqrt(sum(v * v for v in nrm))
        pf = Frame(along(top, d, n * 0.55), tuple(v / ln for v in nrm), up=d)
        add("Levers", blue, chamfer(prism(pf, [(-0.075, 0.0), (0.075, 0.0), (0.055, n * 0.12), (-0.055, n * 0.12)], 0.05, 0.125), width=0.015))
        add("Clips", cast, lathe(fr, 0, 0, [(0.103, n * 0.385), (0.128, n * 0.392), (0.128, n * 0.43), (0.103, n * 0.437)], sides=8))
        add("Feet", rubber, lathe(UP, foot[0], foot[1], [(0.10, 0.0), (0.145, 0.035), (0.145, 0.14), (0.10, 0.24), (0.0, 0.24)], sides=12))
        # the hinge: a lug cast on the hub, a bolt across it
        add("Lugs", cast, chamfer(prism(Frame((0, 0, 0), out, up=(0, 0, 1)), [(-0.125, HUB - 0.15), (0.125, HUB - 0.15), (0.125, HUB + 0.10), (-0.125, HUB + 0.10)], 0.13, PIVOT_R + 0.12), width=0.02))
        add("Bolts", steel, v1.rod(tuple(top[i] - side[i] * 0.155 for i in range(3)), tuple(top[i] + side[i] * 0.155 for i in range(3)), 0.045, sides=6))
        m = along(top, d, n * 0.41)
        add("Braces", c.t(H.STEEL, 0.30, 0.80), v1.rod((out[0] * 0.10, out[1] * 0.10, 2.02), tuple(m[i] - out[i] * 0.08 for i in range(3)), 0.03, sides=6))

    # the hub and the geared centre column: a crank, a blue collar lock, a ring for the braces, a hook
    add("Hub", cast, lathe(UP, 0, 0, [(0.14, HUB - 0.19), (0.23, HUB - 0.13), (0.23, HUB + 0.085), (0.14, HUB + 0.14)], sides=12))
    add("Column", tube, lathe(UP, 0, 0, [(0.085, 1.93), (0.085, 3.77)], sides=12))
    add("Rack", c.t(H.GRAPHITE, 0.3, 0.7), box(-0.108, -0.07, -0.025, 0.025, 2.12, 3.72, e=0.0))
    add("Collar", blue, lathe(UP, 0, 0, [(0.11, HUB + 0.125), (0.155, HUB + 0.145), (0.155, HUB + 0.24), (0.11, HUB + 0.26)], sides=12))
    add("Collar", blue, v1.rod((0.10 * math.cos(1.05), 0.10 * math.sin(1.05), HUB + 0.185), (0.30 * math.cos(1.05), 0.30 * math.sin(1.05), HUB + 0.19), 0.045, sides=6))
    add("Ring", cast, lathe(UP, 0, 0, [(0.085, 1.955), (0.125, 1.965), (0.125, 2.07), (0.085, 2.08)], sides=12))
    add("Cap", rubber, lathe(UP, 0, 0, [(0.0, 1.885), (0.095, 1.895), (0.095, 1.95), (0.08, 1.957)], sides=12))
    ca = math.radians(300.0)                                                         # the crank, between two legs
    cx, cy = math.cos(ca), math.sin(ca)
    tx, ty = -cy, cx
    add("Crank", cast, lathe(Frame((0, 0, HUB - 0.02), (cx, cy, 0)), 0, 0, [(0.085, 0.18), (0.085, 0.32), (0.055, 0.33), (0.04, 0.44)], sides=8))
    e0, e1 = (cx * 0.42, cy * 0.42, HUB - 0.02), (cx * 0.42 + tx * 0.24, cy * 0.42 + ty * 0.24, HUB - 0.21)
    add("Crank", steel, v1.rod(e0, e1, 0.035, sides=6))
    add("CrankKnob", rubber, v1.rod((e1[0] - cx * 0.02, e1[1] - cy * 0.02, e1[2]), (e1[0] + cx * 0.22, e1[1] + cy * 0.22, e1[2]), 0.06, sides=8))
    add("Hook", steel, kit.pipe(kit.fillet([(BAG_X - 0.06, 0, 1.90), (BAG_X - 0.06, 0, 1.79), (BAG_X, 0, 1.725), (BAG_X + 0.07, 0, 1.79), (BAG_X + 0.07, 0, 1.84)], 0.04, steps=3), 0.022, sides=6))

    # the carry bag on the hook: a drawstring pouch, gathered at the neck
    cloth = c.t(BAG, 0.35, 0.95)
    add("Bag", cloth, lathe(UP, BAG_X, 0, [(0.0, 0.70), (0.19, 0.72), (0.31, 0.90), (0.335, 1.14), (0.27, 1.35), (0.12, 1.47), (0.085, 1.51), (0.15, 1.60), (0.10, 1.585), (0.0, 1.55)], sides=16, soft=True))
    cord = c.t(H.WHITE, 0.55, 0.95)
    add("Cord", cord, lathe(UP, BAG_X, 0, [(0.092, 1.485), (0.105, 1.497), (0.105, 1.523), (0.092, 1.535)], sides=10))
    for sy in (-1, 1):
        add("Cord", cord, v1.rod((BAG_X, sy * 0.012, 1.742), (BAG_X, sy * 0.095, 1.51), 0.018, sides=5))
    add("Toggle", blue, lathe(Frame((BAG_X + 0.10, 0, 1.51), (1, 0, 0)), 0, 0, [(0.045, -0.01), (0.045, 0.07), (0.0, 0.08)], sides=8))

    # the head: a pan base, a tilt block with a blue knob, a bubble level, the plate and its pad, one pan handle
    dark = c.t(H.GRAPHITE, 0.35, 0.85)
    add("Head", dark, lathe(UP, 0, 0, [(0.11, 3.72), (0.225, 3.76), (0.225, 3.895), (0.17, 3.925), (0.0, 3.925)], sides=14))
    add("Yoke", dark, chamfer(box(-0.19, 0.19, -0.23, 0.23, 3.90, 4.105, e=0.0), width=0.035))
    add("Knob", blue, lathe(Frame((0, 0.22, 4.0), (0, 1, 0)), 0, 0, [(0.07, 0.0), (0.125, 0.03), (0.125, 0.12), (0.09, 0.155), (0.0, 0.155)], sides=10))
    add("PanKnob", blue, lathe(Frame((0, 0, 3.84), (math.cos(2.2), math.sin(2.2), 0)), 0, 0, [(0.05, 0.20), (0.07, 0.235), (0.07, 0.32), (0.0, 0.33)], sides=8))
    add("Level", kit.flat(LEVEL, 0.85), lathe(Frame((-0.18, 0.10, 4.0), (-1, 0, 0)), 0, 0, [(0.058, 0.0), (0.058, 0.03), (0.0, 0.035)], sides=10))
    add("Plate", c.t(H.ALU, 0.30, 0.72), chamfer(box(-0.24, 0.24, -0.47, 0.47, 4.09, 4.17, e=0.0), width=0.02))
    add("Pad", c.t(H.RUBBER, 0.40, 0.85), box(-0.20, 0.20, -0.42, 0.42, 4.16, TOP, e=0.0))
    add("Lever", blue, chamfer(prism(UP, [(0.02, -0.46), (0.02, -0.56), (0.30, -0.60), (0.33, -0.54), (0.16, -0.46)], 4.10, 4.155), width=0.012))   # the quick release
    h0, h1 = (-0.15, -0.06, 3.99), (-1.25, -0.44, 3.56)
    hv = [h1[i] - h0[i] for i in range(3)]
    add("Handle", steel, v1.rod(h0, tuple(h0[i] + hv[i] * 0.62 for i in range(3)), 0.038, sides=8))
    add("Grip", c.t(H.RUBBER, 0.12, 0.50), lathe(Frame(tuple(h0[i] + hv[i] * 0.55 for i in range(3)), tuple(v / math.sqrt(sum(q * q for q in hv)) for v in hv)), 0, 0,
                              [(0.04, 0.0), (0.07, 0.03), (0.075, 0.46), (0.055, 0.52), (0.0, 0.53)], sides=10))
    return c.done()


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    tubes = H.part(p, "Upper", "Lower", "Column")
    metal = tubes | H.part(p, "Plate", "Handle", "Braces", "Bolts", "Hook", "Crank")
    jp.brushed(p, tubes, axis=2, amount=0.07)
    jp.brushed(p, H.part(p, "Plate"), axis=1, amount=0.08)
    # a round tube tells by what it mirrors: a bright line where it faces the light, darker flanks
    if tubes.any():
        L = np.array([0.45, -0.35, 0.82])
        L = L / np.linalg.norm(L)
        d = np.clip(p.N[tubes] @ L, -1, 1)
        band = np.clip(1 - np.abs(d - 0.75) / 0.22, 0, 1) ** 2
        p.colour[tubes] = np.clip(p.colour[tubes] * (0.66 + 0.20 * np.clip(d, 0, 1))[:, None] + 0.15 * band[:, None], 0, 1)
    # height marks up the column, on the side away from the rack
    col = H.part(p, "Column") & p.facing((1, 0, 0), 0.75) & (z > 3.2) & (z < 3.72)
    jp.ribs(p, col, axis=2, pitch=0.085, colour=(0.20, 0.22, 0.28), amount=0.55)
    jp.ribs(p, H.part(p, "Rack"), axis=2, pitch=0.05, colour=(0.08, 0.08, 0.10), amount=0.7)          # the rack's teeth
    # the bag: cloth, a white band with the camera's blue above and below, a seam down the back
    bag = H.part(p, "Bag")
    if bag.any():
        soft.weave(p, bag, seed=7)
        p.vary(bag, 0.05, 0.35, seed=5)
        band = bag & (z > 1.00) & (z < 1.10)
        p.fill(band, (0.93, 0.94, 0.96))
        p.fill(bag & (((z > 0.965) & (z < 0.985)) | ((z > 1.115) & (z < 1.135))), (0.20, 0.50, 0.96))
        ang = np.arctan2(y, x - BAG_X)
        folds = np.clip((z - 1.30) / 0.2, 0, 1) * (0.5 + 0.5 * np.cos(ang * 9))                        # gathers under the cord
        p.colour[bag] = np.clip(p.colour[bag] * (1 - 0.30 * folds[bag])[:, None], 0, 1)
    p.vary(H.part(p, "Locks", "Collar", "Knob", "Lever", "Levers", "PanKnob", "Toggle"), 0.02, 0.5, seed=3)
    grip = H.part(p, "Grip")
    if grip.any():                                                                                     # rings round the grip, across the handle
        u = np.array([-1.10, -0.38, -0.43])
        t = (p.P[grip] @ (u / np.linalg.norm(u))) / 0.075
        p.colour[grip] = p.colour[grip] * (1 - 0.40 * ((t - np.floor(t)) < 0.35))[:, None]
    jp.ribs(p, H.part(p, "CrankKnob"), axis=2, pitch=0.035, colour=(0.05, 0.05, 0.06), amount=0.4)
    pad = H.part(p, "Pad") & p.facing((0, 0, 1), 0.8)                                                  # a ribbed rubber pad
    jp.ribs(p, pad, axis=1, pitch=0.06, colour=(0.06, 0.06, 0.07), amount=0.45)
    lvl = H.part(p, "Level")
    if lvl.any():                                                                                      # the bubble, off centre in its ring
        P = p.P[lvl]
        r = np.hypot(P[:, 1] - 0.11, P[:, 2] - 4.008)
        col_ = p.colour[lvl]
        col_[r < 0.016] = np.array([0.97, 1.0, 0.85])
        col_[(r > 0.026) & (r < 0.032)] = np.array([0.20, 0.30, 0.05])
        p.colour[lvl] = col_
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.72, light=0.20, edge=0.10)
    p.edges(0.016, 0.28, mask=(metal & ~H.part(p, "Plate")) | H.part(p, "Hub", "Lugs", "Ring", "Clips"))
    p.edges(0.012, 0.10, mask=H.part(p, "Plate"))
    p.edges(0.014, 0.16, mask=H.part(p, "Locks", "Collar", "Knob", "Lever", "Levers"))
