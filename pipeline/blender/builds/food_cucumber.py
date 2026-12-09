"""The cucumber (C77, a cuttable food): a dark green cucumber lying on the board with a stub of
stalk, and the five chunks a knife makes of it.

Four cuts across the length. Every cut shows pale green flesh round a watery middle in three
lobes with its seeds, inside a thin dark skin. The seeds and lobes run the whole length, so the
two sides of every cut match. The stalk goes with the first chunk (P1, at -x). See `cut_v1`.
2.1 studs long (2.2 with the stalk). Its character: a slight bend and a dried flower scar at the tip.
"""
import math
import sys

import numpy as np

import cut_v1 as cut
import food_shapes as S
import props_v1 as H
from props_v1 import jp, kit, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "foods", "food-cucumber-v1", "FOODCUCUMBER", 0.56
TEXTURE, PAINT = 512, 1024
SKIN, FLESH, STEM = H.X[0], H.X[1], H.X[2]
AT = [-0.63, -0.21, 0.211, 0.631]        # not mirror images: cut_v1 takes planes at +d and -d for one plane
CUT = cut.Cut(cut.slabs((0, 0, 0), (1, 0, 0), AT))
MOVING = CUT.moving(size=1.0, gap=0.75, first=2.7)      # the first chunk must clear the whole's far tip while it is painted, or the tip is taken for hidden
WEIGHTS = {"P?_Cut": 1.6}
INFO = dict(name="Cucumber", category="food, choppable", cut=CUT.info(),
            notes="FOODCUCUMBER is the whole cucumber; FOODCUCUMBER_P1..P5 are its chunks, in place, in order along x. P1 carries the stalk.")
VIEWS = [("whole and chunks", (-0.5, -1.3, 0.7)), ("from the right", (1.2, -0.9, 0.6)), ("from above", (0.0, -0.5, 1.6))]
ZC, RAD = 0.275, 0.275
PROFILE = [(-1.05, 0.0), (-1.035, 0.085), (-0.99, 0.155), (-0.91, 0.215), (-0.76, 0.25), (-0.5, 0.268), (-0.2, 0.275), (0.1, 0.275), (0.4, 0.268),
           (0.68, 0.252), (0.86, 0.222), (0.96, 0.172), (1.025, 0.10), (1.05, 0.0)]


def bend(x):
    return 0.07 * (x / 1.05) ** 2 - 0.03


def make():
    CUT.trees = []
    c = H.Asset(MOD)
    CUT.add(c, "Body", c.t(SKIN, 0.35, 0.95), S.turned_x(PROFILE, 20, ZC, bend=bend), kit.flat(FLESH, 0.8))
    CUT.keep(c, "Stem", c.t(STEM, 0.3, 0.9), v1.rod((-1.03, bend(-1.03), ZC), (-1.13, bend(-1.03) + 0.015, ZC + 0.03), 0.05, sides=8), piece=1)
    return c.done()


def polar(P):
    x = P[:, 0]
    y, z = P[:, 1] - bend(x), P[:, 2] - ZC
    return x, np.hypot(y, z), np.arctan2(z, y)


def skin(P, N):
    x, r, th = polar(P)
    col = np.tile(np.array([0.10, 0.40, 0.13]), (len(P), 1))
    q = np.stack([np.cos(th) * 0.5, np.sin(th) * 0.5, x * 0.07], axis=1)              # stripes: fine round it, long along it
    stripe = jp.noise(q, 0.045, 3) * 0.65 + jp.noise(q, 0.02, 8) * 0.35
    tipward = S.smooth(-0.2, 1.0, x)                                                   # paler and more striped towards the flower end
    col = S.mix(col, (0.30, 0.60, 0.20), S.smooth(0.52, 0.82, stripe) * (0.22 + 0.60 * tipward))
    col = S.mix(col, (0.06, 0.30, 0.10), 0.5 * S.smooth(0.45, 0.2, stripe))
    col = S.mix(col, (0.62, 0.78, 0.30), 0.5 * S.smooth(0.90, 1.05, x))
    col = S.mix(col, (0.05, 0.26, 0.09), 0.6 * S.smooth(-0.88, -1.05, x))              # darker at the stalk
    bumps = jp.noise(np.stack([np.cos(th) * RAD, np.sin(th) * RAD, x], axis=1), 0.028, 12)
    col = S.mix(col, (0.50, 0.74, 0.34), 0.5 * S.smooth(0.84, 0.92, bumps))            # the little pale warts
    scar = np.clip(1 - r / 0.07, 0, 1) * (x > 0.9)                                      # the dried flower scar
    col = S.mix(col, (0.72, 0.62, 0.30), 0.85 * scar)
    return S.sheen(col, N, broad=0.14, spot=0.26, tight=0.965)


def inside(P):
    x, r, th = polar(P)
    depth = CUT.depth(P)
    col = np.array([0.84, 0.94, 0.66])[None, :] * (0.97 + 0.06 * (jp.noise(P, 0.04, 3) - 0.5))[:, None]
    lobe = 0.145 * (0.86 + 0.14 * np.cos(3 * (th - math.pi / 2)))                      # the watery middle, in three lobes
    core = S.smooth(lobe + 0.012, lobe - 0.012, r)
    col = S.mix(col, (0.70, 0.88, 0.50), 0.85 * core)
    for k in range(3):                                                                  # the three walls between the lobes
        a = math.pi / 2 + math.pi / 3 + k * 2 * math.pi / 3
        d = np.abs(r * np.sin(th - a))
        along = r * np.cos(th - a)
        col = S.mix(col, (0.88, 0.96, 0.72), 0.8 * np.exp(-(d / 0.011) ** 2) * (along > 0) * S.smooth(0.16, 0.12, r))
    for k in range(9):                                                                  # seeds, three to a lobe, running the whole length
        a = math.pi / 2 + (k // 3) * 2 * math.pi / 3 + (k % 3 - 1) * 0.50
        r0 = 0.092 if k % 3 == 1 else 0.078
        d = np.sqrt(((r * np.cos(th - a) - r0) / 0.030) ** 2 + ((r * np.sin(th - a)) / 0.015) ** 2)
        col = S.mix(col, (0.62, 0.82, 0.44), 0.7 * S.smooth(1.5, 1.0, d))               # each in its jelly
        col = S.mix(col, (0.97, 0.97, 0.82), S.smooth(1.0, 0.75, d))
    col = S.mix(col, (0.56, 0.82, 0.36), 0.75 * S.smooth(0.065, 0.02, depth))           # greener under the skin
    col = S.mix(col, (0.09, 0.36, 0.12), S.smooth(0.022, 0.014, depth))                 # the skin, seen edge on
    return np.clip(col, 0, 1)


def paint(p, c):
    body = H.part(p, "W_Body", "P?_Body")
    cuts = H.part(p, "P?_Cut")
    stem = H.part(p, "W_Stem", "P?_Stem")
    p.colour[body] = skin(p.P[body], p.N[body])
    p.colour[cuts] = inside(p.P[cuts])
    if stem.any():
        p.colour[stem] = np.array([0.34, 0.42, 0.16]) * (0.85 + 0.3 * jp.noise(p.P[stem], 0.03, 2))[:, None]
    p.light(amount=0.16, mask=body | stem)
    p.occlude(0.45, mask=stem)
    p.light(amount=0.06, mask=cuts)
