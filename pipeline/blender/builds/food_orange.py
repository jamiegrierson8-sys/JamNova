"""The orange (C77, a cuttable food): an orange lying on its side with its stem button and one
leaf, and the five wheels a knife makes of it.

Four parallel cuts across the fruit's axis (the axis lies along x), so every cut shows the wheel
an orange is known by: ten segments round a white middle, pith under the peel. The two end
pieces are the caps; the leaf and the stem button go with the cap at +x (P5). See `cut_v1`.
About one stud across. Its character: a single glossy leaf and a small navel at the far end.
"""
import math
import sys

import numpy as np
from mathutils import Vector

import cut_v1 as cut
import food_shapes as S
import props_v1 as H
from props_v1 import Frame, jp, kit, prism, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "foods", "food-orange-v1", "FOODORANGE", 1.0
TEXTURE, PAINT = 512, 1024
PEEL, FLESH, STEM, LEAF = H.X[0], H.X[1], H.X[2], H.X[3]
AT = [-0.28, -0.095, 0.096, 0.281]       # not mirror images: cut_v1 takes planes at +d and -d for one plane
CUT = cut.Cut(cut.slabs((0, 0, 0), (1, 0, 0), AT))
MOVING = CUT.moving(size=1.0, gap=0.55)
WEIGHTS = {"P?_Cut": 1.25, "W_Leaf": 0.8, "P?_Leaf": 0.8}
INFO = dict(name="Orange", category="food, choppable", cut=CUT.info(),
            notes="FOODORANGE is the whole orange; FOODORANGE_P1..P5 are its wheels, in place, in order along x. P5 carries the stem button and the leaf.")
VIEWS = [("whole and wheels", (-0.5, -1.3, 0.7)), ("from the right", (1.2, -0.9, 0.6)), ("from above", (0.0, -0.5, 1.6))]
R, HALF, ZC = 0.5, 0.47, 0.5
PROFILE = []
for i in range(17):
    ph = math.pi * i / 16
    s = math.sin(ph)
    dimple = 1 - 0.07 * math.exp(-(s / 0.22) ** 2)                 # both poles are let in a little
    PROFILE.append((-HALF * math.cos(ph) * dimple, R * s if 0 < i < 16 else 0.0))
LEAF_U = Vector((0.42, -0.30, 0.86)).normalized()                  # the leaf stands up and shows its face to the front
LEAF_N = Vector((-0.25, -0.90, 0.10))
LEAF_N = (LEAF_N - LEAF_U * LEAF_N.dot(LEAF_U)).normalized()
LEAF_SIDE = LEAF_N.cross(LEAF_U).normalized()
LEAF_AT = (0.44, -0.01, 0.525)


def make():
    CUT.trees = []
    c = H.Asset(MOD)
    CUT.add(c, "Body", c.t(PEEL, 0.35, 0.95), S.turned_x(PROFILE, 28, ZC), kit.flat(FLESH, 0.8))
    CUT.keep(c, "Stem", c.t(STEM, 0.3, 0.9), v1.rod((0.415, 0.0, ZC), (0.475, 0.0, ZC + 0.005), 0.05, sides=8), piece=5)
    fr = Frame(LEAF_AT, tuple(LEAF_N), up=tuple(LEAF_U))
    leaf = [(0.0, 0.0), (0.085, 0.08), (0.105, 0.19), (0.06, 0.31), (0.0, 0.40), (-0.06, 0.31), (-0.105, 0.19), (-0.085, 0.08)]
    CUT.keep(c, "Leaf", c.t(LEAF, 0.3, 0.9), prism(fr, leaf, -0.014, 0.014), piece=5)
    return c.done()


def skin(P, N):
    x, y, z = P[:, 0], P[:, 1], P[:, 2] - ZC
    r = np.hypot(y, z)
    col = np.tile(np.array([1.0, 0.56, 0.05]), (len(P), 1))
    blotch = jp.noise(P, 0.30, 4)
    col = S.mix(col, (1.0, 0.66, 0.12), 0.5 * blotch)                               # lighter and deeper orange in broad patches
    col = S.mix(col, (0.93, 0.40, 0.03), 0.55 * S.smooth(0.05, -0.45, z))           # deeper underneath
    pores = jp.noise(P, 0.011, 9)                                                   # the peel's pores: fine and faint
    col = col * (1 - 0.07 * S.smooth(0.60, 0.80, pores))[:, None]
    col = S.mix(col, (1.0, 0.74, 0.26), 0.12 * S.smooth(0.34, 0.14, pores))
    top = np.clip(1 - r / 0.15, 0, 1) * (x > 0.3)                                   # round the stem button: greener, in shadow
    col = S.mix(col, (0.55, 0.50, 0.10), 0.6 * top)
    ring = np.exp(-((r - 0.055) / 0.02) ** 2) * (x < -0.3)                          # the navel
    col = S.mix(col, (0.80, 0.34, 0.03), 0.55 * ring)
    col = S.mix(col, (0.62, 0.30, 0.05), 0.7 * np.clip(1 - r / 0.03, 0, 1) * (x < -0.3))
    return S.sheen(col, N, broad=0.16, spot=0.30, tight=0.965)


def inside(P):
    x, y, z = P[:, 0], P[:, 1], P[:, 2] - ZC
    r, th = np.hypot(y, z), np.arctan2(z, y)
    depth = CUT.depth(P)
    q = np.stack([np.cos(th) * 1.4, np.sin(th) * 1.4, r * 0.18 + x * 0.6], axis=1)   # juice sacs: fine round the wheel, long along the radius
    sacs = jp.noise(q, 0.045, 5) * 0.6 + jp.noise(q, 0.10, 2) * 0.4
    col = np.array([1.0, 0.60, 0.06])[None, :] * (0.90 + 0.20 * sacs)[:, None]
    col = S.mix(col, (1.0, 0.74, 0.22), 0.5 * S.smooth(0.62, 0.85, sacs))
    seg = (th / (2 * math.pi) * 10.0 + 0.25) % 1.0                                   # ten segments
    w = np.minimum(seg, 1 - seg) / 10.0 * 2 * math.pi * r
    col = S.mix(col, (1.0, 0.90, 0.62), 0.9 * np.exp(-(w / 0.013) ** 2))             # the membranes between them
    col = S.mix(col, (1.0, 0.72, 0.20), 0.35 * np.exp(-((w - 0.03) / 0.02) ** 2))    # each segment paler at its skin
    col = S.mix(col, (1.0, 0.94, 0.76), S.smooth(0.075, 0.045, r))                   # the white middle
    col = S.mix(col, (1.0, 0.93, 0.74), S.smooth(0.085, 0.060, depth))               # pith under the peel
    col = S.mix(col, (0.97, 0.50, 0.04), S.smooth(0.038, 0.026, depth))              # the peel, seen edge on
    col = S.mix(col, (1.0, 0.62, 0.10), 0.5 * S.smooth(0.010, 0.0, depth))
    return np.clip(col, 0, 1)


def paint(p, c):
    body = H.part(p, "W_Body", "P?_Body")
    cuts = H.part(p, "P?_Cut")
    green = H.part(p, "W_Leaf", "P?_Leaf")
    stem = H.part(p, "W_Stem", "P?_Stem")
    p.colour[body] = skin(p.P[body], p.N[body])
    p.colour[cuts] = inside(p.P[cuts])
    if green.any():
        a = (p.P[green] - np.array(LEAF_AT)) @ np.array(LEAF_SIDE)
        b = (p.P[green] - np.array(LEAF_AT)) @ np.array(LEAF_U)
        col = np.tile(np.array([0.16, 0.50, 0.14]), (int(green.sum()), 1))
        col = S.mix(col, (0.30, 0.66, 0.20), 0.6 * S.smooth(0.0, 0.10, np.abs(a)))
        col = S.mix(col, (0.62, 0.84, 0.40), 0.7 * np.exp(-(a / 0.012) ** 2))                               # midrib
        col = S.mix(col, (0.56, 0.80, 0.36), 0.35 * np.exp(-(((b * 9 - np.abs(a) * 14) % 1.0 - 0.5) / 0.12) ** 2))   # side veins
        p.colour[green] = S.sheen(col, p.N[green], broad=0.10, spot=0.0)
    if stem.any():
        p.colour[stem] = np.array([0.36, 0.44, 0.14])
    p.light(amount=0.16, mask=body | green | stem)
    p.occlude(0.45, mask=green | stem)
    p.light(amount=0.06, mask=cuts)
