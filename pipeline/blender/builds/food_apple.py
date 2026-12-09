"""The apple (C77, the prototype of the cuttable foods): a red apple with a stem and a leaf, and
the five slices a knife makes of it: two cheeks, two inner slices and the core slice between them.

Four parallel cuts, the way an apple is sliced round its core. The middle slice keeps the stem and
the leaf and shows the core and its pips on both faces; the cheeks show plain flesh in a ring of
skin. The inside is a solid picture (`inside`): flesh, the green-white under the skin, the core's
outline, the pips. See `cut_v1` for the method.

Faces: the stem is up (+z); the knife's planes are across x. About one stud across: far larger
than life, as the game's hands and boards are.
"""
import math
import sys

import numpy as np
from mathutils import Vector

import cut_v1 as cut
import props_v1 as H
from props_v1 import UP, Frame, jp, kit, lathe, prism, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "foods", "food-apple-v1", "FOODAPPLE", 1.05
TEXTURE, PAINT = 512, 1024
RED, FLESH, STEM, LEAF = H.X[0], H.X[1], H.X[2], H.X[3]
AT = [-0.27, -0.09, 0.09, 0.27]
CUT = cut.Cut(cut.slabs((0, 0, 0), (1, 0, 0), AT))
MOVING = CUT.moving(size=1.0, gap=0.55)
WEIGHTS = {"P?_Cut": 1.25, "W_Leaf": 0.8, "P?_Leaf": 0.8}
INFO = dict(name="Apple", category="food, choppable", cut=CUT.info(),
            notes="FOODAPPLE is the whole apple; FOODAPPLE_P1..P5 are its slices, in place. P3 carries the stem and leaf.")
VIEWS = [("whole and slices", (-0.5, -1.3, 0.7)), ("from the right", (1.2, -0.9, 0.6)), ("from above", (0.0, -0.5, 1.6))]
PROFILE = [(0.0, 0.085), (0.07, 0.045), (0.16, 0.0), (0.27, 0.01), (0.36, 0.07), (0.43, 0.18), (0.48, 0.32), (0.505, 0.47), (0.50, 0.61), (0.46, 0.73),
           (0.39, 0.82), (0.30, 0.875), (0.21, 0.89), (0.13, 0.865), (0.075, 0.815), (0.035, 0.77), (0.0, 0.755)]
PIPS = [(sx * 0.09, sy * 0.068, 0.43) for sx in (-1, 1) for sy in (-1, 1)]


def make():
    CUT.trees = []
    c = H.Asset(MOD)
    CUT.add(c, "Body", c.t(RED, 0.35, 0.95), lathe(UP, 0, 0, PROFILE, sides=32, soft=True), kit.flat(FLESH, 0.8))
    CUT.keep(c, "Stem", c.t(STEM, 0.3, 0.9), v1.rod((0.0, 0.0, 0.74), (0.045, 0.015, 1.03), 0.034, sides=8), piece=3)
    u = Vector((0.80, -0.42, 0.42)).normalized()
    side = u.cross(Vector((0, 0, 1))).normalized()
    n = side.cross(u).normalized()
    fr = Frame((0.03, 0.01, 0.93), tuple(n), up=tuple(u))
    leaf = [(0.0, 0.0), (0.075, 0.07), (0.095, 0.17), (0.055, 0.28), (0.0, 0.36), (-0.055, 0.28), (-0.095, 0.17), (-0.075, 0.07)]
    CUT.keep(c, "Leaf", c.t(LEAF, 0.3, 0.9), prism(fr, leaf, -0.014, 0.014), piece=3)
    return c.done()


def skin(P, N):
    """The apple's skin at points P (with normals N): deep red, streaked from pole to pole, with one
    yellow-green cheek that never saw the sun and a green hollow round the stem."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    r, ang = np.hypot(x, y), np.arctan2(y, x)
    ground = np.array([0.96, 0.82, 0.30])
    red = np.array([0.86, 0.07, 0.10])
    deep = np.array([0.52, 0.02, 0.08])
    q = np.stack([np.cos(ang) * 0.8, np.sin(ang) * 0.8, z * 0.10], axis=1)             # streaks: fine round the apple, long up it
    streak = jp.noise(q, 0.045, 5) * 0.6 + jp.noise(q, 0.11, 6) * 0.4
    cheek = np.clip(0.5 + 0.5 * np.cos(ang - 2.3), 0, 1) ** 5 * np.clip(1 - np.abs(z - 0.50) / 0.42, 0, 1)
    k = np.clip(1.0 - 1.15 * cheek * (0.55 + 0.9 * streak) + 0.10 * (streak - 0.5), 0, 1)
    col = ground[None, :] * (1 - k[:, None]) + red[None, :] * k[:, None]
    col = col * (0.90 + 0.20 * streak)[:, None]                                           # lighter and darker red streaks
    shade = np.clip((0.50 - z) / 0.55, 0, 1) ** 1.3                                       # deeper red low down
    col = col * (1 - 0.55 * shade[:, None]) + deep[None, :] * (0.55 * shade)[:, None]
    dots = jp.noise(P, 0.020, 9)                                                          # lenticels
    col = np.where((dots > 0.88)[:, None], col * 0.75 + np.array([1.0, 0.86, 0.62]) * 0.25, col)
    top = np.clip(1 - r / 0.17, 0, 1) * np.clip((z - 0.70) / 0.1, 0, 1)                   # the hollow round the stem: green-gold, in shadow
    col = col * (1 - 0.70 * top[:, None]) + np.array([0.52, 0.50, 0.14]) * (0.55 * top)[:, None]
    low = np.clip(1 - r / 0.10, 0, 1) * np.clip((0.12 - z) / 0.1, 0, 1)                   # the calyx underneath
    col = col * (1 - 0.7 * low[:, None]) + np.array([0.28, 0.18, 0.08]) * (0.5 * low)[:, None]
    L = np.array([-0.42, -0.50, 0.76])
    d = np.clip(N @ (L / np.linalg.norm(L)), 0, 1)
    col = col + 0.16 * (d ** 5)[:, None] + 0.42 * (np.clip((d - 0.955) / 0.03, 0, 1) ** 1.5)[:, None]     # a broad sheen and one crisp window of light
    return np.clip(col, 0, 1)


def inside(P):
    """The apple cut open, at any points P inside it."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    r = np.hypot(x, y)
    depth = CUT.depth(P)
    flesh = np.array([1.0, 0.965, 0.80]) * (0.97 + 0.05 * (jp.noise(P, 0.05, 3) - 0.5))[:, None]
    flesh = flesh * (1 - 0.06 * np.clip(1 - r / 0.5, 0, 1))[:, None]                      # a little warmer towards the middle
    under = np.clip(1 - depth / 0.06, 0, 1) ** 1.5                                         # green-white under the skin
    col = flesh * (1 - 0.5 * under[:, None]) + np.array([0.86, 0.93, 0.62]) * (0.5 * under)[:, None]
    e = np.sqrt((r / 0.185) ** 2 + ((z - 0.44) / 0.27) ** 2)                               # the core: a line round it, paler within
    col = np.where((e < 1)[:, None], col * np.array([1.0, 0.99, 0.90]), col)
    line = np.exp(-((e - 1.0) / 0.055) ** 2)
    col = col * (1 - 0.38 * line[:, None]) + np.array([0.80, 0.72, 0.42]) * (0.38 * line)[:, None]
    fibre = np.exp(-(r / 0.014) ** 2) * (z > 0.06) * (z < 0.80)                            # the thread from stem to calyx
    col = col * (1 - 0.45 * fibre[:, None]) + np.array([0.70, 0.60, 0.36]) * (0.45 * fibre)[:, None]
    for px, py, pz in PIPS:                                                                # pips in their pockets
        d = np.sqrt(((x - px) / 0.05) ** 2 + ((y - py) / 0.030) ** 2 + ((z - pz - 0.02 * np.abs(y - py) / 0.03) / 0.078) ** 2)
        pocket = np.clip(1.45 - d, 0, 1) / 0.45
        col = col * (1 - 0.30 * np.clip(pocket, 0, 1)[:, None]) + np.array([0.90, 0.82, 0.56]) * (0.30 * np.clip(pocket, 0, 1))[:, None]
        pip = np.clip((1.0 - d) / 0.18, 0, 1)
        tone = np.array([0.36, 0.19, 0.08])[None, :] * (0.85 + 0.15 * np.clip((y - py) / 0.03, -1, 1))[:, None]
        col = col * (1 - pip[:, None]) + tone * pip[:, None]
    rind = np.clip(1 - depth / 0.016, 0, 1)                                                # the skin, seen edge on
    col = col * (1 - rind[:, None]) + np.array([0.74, 0.08, 0.10]) * rind[:, None]
    return np.clip(col, 0, 1)


def paint(p, c):
    body = H.part(p, "W_Body", "P?_Body")
    cuts = H.part(p, "P?_Cut")
    green = H.part(p, "W_Leaf", "P?_Leaf")
    wood = H.part(p, "W_Stem", "P?_Stem")
    p.colour[body] = skin(p.P[body], p.N[body])
    p.colour[cuts] = inside(p.P[cuts])
    if green.any():                                                                        # the leaf: a midrib and a lighter edge
        fr = Frame((0.03, 0.01, 0.93), (0, 0, 1), up=tuple(Vector((0.80, -0.42, 0.42)).normalized()))
        P = p.P[green]
        u = Vector((0.80, -0.42, 0.42)).normalized()
        side = u.cross(Vector((0, 0, 1))).normalized()
        a = (P - np.array([0.03, 0.01, 0.93])) @ np.array(side)
        rib = np.exp(-(a / 0.012) ** 2)
        p.colour[green] = p.colour[green] * (1 - 0.35 * rib[:, None]) + np.array([0.70, 0.90, 0.45]) * (0.35 * rib)[:, None]
    p.light(amount=0.16, mask=body | green | wood)
    p.occlude(0.45, mask=green | wood)
    p.light(amount=0.06, mask=cuts)
