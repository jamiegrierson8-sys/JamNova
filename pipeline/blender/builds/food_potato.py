"""The potato (C77, a cuttable food): a lumpy brown potato with its eyes and one small sprout,
and the five thick slices a knife makes of it.

Four cuts across the length. Every cut shows cream flesh, the faint ring a potato has under its
skin, and the skin as a thin brown line. The sprout goes with the last slice (P5, at +x).
See `cut_v1`. 1.3 studs long. Its character: the eyes, and the sprout it grew in the cupboard.
"""
import math
import sys

import numpy as np

import cut_v1 as cut
import food_shapes as S
import props_v1 as H
from props_v1 import Frame, jp, kit, lathe

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "foods", "food-potato-v1", "FOODPOTATO", 0.74
TEXTURE, PAINT = 512, 1024
SKIN, FLESH, SPROUT = H.X[0], H.X[1], H.X[2]
AT = [-0.39, -0.13, 0.131, 0.391]         # not mirror images: cut_v1 takes planes at +d and -d for one plane
CUT = cut.Cut(cut.slabs((0, 0, 0), (1, 0, 0), AT))
MOVING = CUT.moving(size=1.0, gap=0.65, first=1.9)
WEIGHTS = {"P?_Cut": 1.3}
INFO = dict(name="Potato", category="food, choppable", cut=CUT.info(),
            notes="FOODPOTATO is the whole potato; FOODPOTATO_P1..P5 are its slices, in place, in order along x. P5 carries the sprout.")
VIEWS = [("whole and slices", (-0.5, -1.3, 0.7)), ("from the right", (1.2, -0.9, 0.6)), ("from above", (0.0, -0.5, 1.6))]
SQ = (1.14, 0.92)
PROFILE = []
for i in range(15):
    ph = math.pi * i / 14
    PROFILE.append((-0.65 * math.cos(ph) + 0.03 * math.sin(ph) ** 2, 0.385 * math.sin(ph) ** 0.78 if 0 < i < 14 else 0.0))


def lump(x, th):
    return (1.0 + 0.10 * math.sin(2.3 * x + 0.6) * math.cos(th - 0.7) + 0.07 * math.cos(3.6 * x - 1.0) * math.sin(2 * th + 0.4)
            + 0.04 * math.sin(6.0 * x + 3 * th) - 0.05 * math.exp(-((x + 0.1) / 0.18) ** 2) * max(0.0, math.cos(th - 1.9)))


def bend(x):
    return 0.05 * math.sin(2.0 * x)


def _lowest():
    low = 1e9
    for x, r in PROFILE:
        for j in range(24):
            th = 2 * math.pi * j / 24
            low = min(low, r * lump(x, th) * SQ[1] * math.sin(th))
    return low


ZC = -_lowest()
EYES = [(-0.36, -1.45, 0.9), (-0.02, -1.95, 1.0), (0.30, -1.20, 0.8), (0.50, 1.25, 1.0), (-0.20, 0.75, 0.8), (0.12, 2.6, 0.9), (-0.45, 2.2, 0.7)]     # (x, angle, size)


def surface(x, th):
    """A point of the skin."""
    k = float(S.radius(PROFILE, np.array([x]))[0]) * lump(x, th)
    return np.array([x, bend(x) + k * SQ[0] * math.cos(th), ZC + k * SQ[1] * math.sin(th)])


SPROUT_AT = surface(0.50, 1.25)


def make():
    CUT.trees = []
    c = H.Asset(MOD)
    CUT.add(c, "Body", c.t(SKIN, 0.35, 0.95), S.turned_x(PROFILE, 24, ZC, bend=bend, lump=lump, squash=SQ), kit.flat(FLESH, 0.8))
    out = SPROUT_AT - np.array([0.50, bend(0.50), ZC])
    out = out / np.linalg.norm(out)
    lean = out + np.array([0.30, 0.0, 0.0])                                                   # one tapering bud, leaning along the potato
    lean = lean / np.linalg.norm(lean)
    fr = Frame(tuple(SPROUT_AT - lean * 0.03), tuple(lean), up=(1.0, 0.0, 0.0))
    bud = [(0.044, 0.0), (0.043, 0.035), (0.036, 0.07), (0.026, 0.10), (0.013, 0.122), (0.0, 0.13)]
    CUT.keep(c, "Sprout", c.t(SPROUT, 0.3, 0.9), lathe(fr, 0, 0, bud, sides=8, soft=True), piece=5)
    return c.done()


def skin(P, N):
    col = np.tile(np.array([0.78, 0.60, 0.36]), (len(P), 1))
    col = S.mix(col, (0.66, 0.48, 0.27), 0.7 * S.smooth(0.35, 0.75, jp.noise(P, 0.22, 4)))       # earthier patches
    col = S.mix(col, (0.86, 0.70, 0.46), 0.5 * S.smooth(0.55, 0.9, jp.noise(P, 0.11, 8)))        # paler, scuffed ones
    col = col * (0.95 + 0.10 * jp.noise(P, 0.025, 2))[:, None]
    dots = jp.noise(P, 0.020, 11)
    col = S.mix(col, (0.48, 0.32, 0.17), 0.6 * S.smooth(0.84, 0.92, dots))                       # lenticels
    for x, th, size in EYES:
        d = np.linalg.norm(P - surface(x, th), axis=1) / (0.05 * size)
        col = S.mix(col, (0.36, 0.22, 0.12), 0.9 * S.smooth(1.0, 0.45, d))                       # the eye
        brow = np.exp(-((d - 1.6) / 0.35) ** 2) * (P[:, 0] > x)                                   # and the crease over it
        col = S.mix(col, (0.52, 0.36, 0.20), 0.55 * brow)
    return S.sheen(col, N, broad=0.07, spot=0.0)


def inside(P):
    depth = CUT.depth(P)
    col = np.array([0.99, 0.93, 0.66])[None, :] * (0.97 + 0.06 * jp.noise(P, 0.05, 3))[:, None]
    col = S.mix(col, (1.0, 0.90, 0.56), 0.5 * S.smooth(0.10, 0.30, depth))                        # a deeper yellow heart
    col = S.mix(col, (0.93, 0.84, 0.50), 0.55 * np.exp(-((depth - 0.070) / 0.012) ** 2))          # the ring under the skin
    col = S.mix(col, (1.0, 0.96, 0.78), 0.4 * S.smooth(0.045, 0.02, depth))
    col = S.mix(col, (0.56, 0.38, 0.20), S.smooth(0.020, 0.012, depth))                           # the skin, seen edge on
    return np.clip(col, 0, 1)


def paint(p, c):
    body = H.part(p, "W_Body", "P?_Body")
    cuts = H.part(p, "P?_Cut")
    sprout = H.part(p, "W_Sprout", "P?_Sprout")
    p.colour[body] = skin(p.P[body], p.N[body])
    p.colour[cuts] = inside(p.P[cuts])
    if sprout.any():
        d = np.linalg.norm(p.P[sprout] - SPROUT_AT, axis=1)
        p.colour[sprout] = S.mix(np.tile(np.array([0.90, 0.84, 0.70]), (int(sprout.sum()), 1)), (0.74, 0.44, 0.62), 0.9 * S.smooth(0.02, 0.09, d))
    p.light(amount=0.18, mask=body | sprout)
    p.occlude(0.5, mask=sprout)
    p.light(amount=0.06, mask=cuts)
