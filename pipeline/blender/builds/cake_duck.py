"""Real or Cake: the rubber duck. Outside, a bath duck: a plump yellow body with a flat base and a
turned-up tail, a round head, an orange beak, black eyes, a wing drawn on each side. Cut in two by
one plane across x (behind the head), it is cake: pistachio sponge, vanilla cream and a band of
raspberry jam, a crumb coat and a skin of yellow fondant.

Made as the choppable foods are (`cut_v1`, `food_apple`): the whole mesh is the duck; P1 is the tail
half (-x), P2 the half with the head and beak (+x). It sits on z = 0, 1.2 long, beak to +x.
"""
import math
import sys

import numpy as np

import cut_v1 as cut
import props_v1 as H
from props_v1 import UP, Frame, jp, kit, lathe

from cake_burger import cake, mix

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "cakes", "cake-duck-v1", "CAKEDUCK", 0.95
TEXTURE, PAINT = 512, 1024
YELLOW, SPONGE, ORANGE = H.X[0], H.X[1], H.X[2]
CUT = cut.Cut(cut.slabs((0, 0, 0), (1, 0, 0), [0.001]))
MOVING = CUT.moving(size=0.95, direction=(0.0, -1.0, 0.0), gap=1.0, first=1.2)
WEIGHTS = {"P?_Cut": 1.5}
INFO = dict(name="Real or Cake: rubber duck", category="real or cake, cuttable", cut=CUT.info(),
            notes="CAKEDUCK is the whole duck (the real object and the uncut cake alike); CAKEDUCK_P1 (tail) and P2 (head) are its halves, in place. "
                  "Inside: pistachio sponge, vanilla cream, raspberry jam.")
VIEWS = [("whole", (-1.0, -1.0, 0.6)), ("from the right", (1.2, -0.9, 0.6)), ("from above", (0.0, -0.5, 1.6))]
FXX = Frame((0, 0, 0), (1, 0, 0))                    # p(y, z, x)
BODY = [(-0.55, 0.04, 0.035, 0.61), (-0.50, 0.12, 0.09, 0.53), (-0.39, 0.26, 0.20, 0.37), (-0.20, 0.38, 0.29, 0.29), (-0.07, 0.41, 0.31, 0.29),
        (0.10, 0.41, 0.32, 0.30), (0.26, 0.37, 0.31, 0.30), (0.40, 0.28, 0.26, 0.29), (0.50, 0.15, 0.16, 0.28), (0.54, 0.05, 0.05, 0.28)]     # x, half width, half height, centre height
BEAK = [(0.46, 0.10, 0.06, 0.67), (0.58, 0.125, 0.045, 0.665), (0.64, 0.10, 0.03, 0.66), (0.66, 0.05, 0.015, 0.66)]
HEAD, HR = (0.29, 0.0, 0.70), 0.25
EYES = [(0.446, s * 0.176, 0.785) for s in (-1, 1)]


def ell(a, b, zc, n):
    return [(a * math.cos(2 * math.pi * (k + 0.5) / n), max(0.0, zc + b * math.sin(2 * math.pi * (k + 0.5) / n))) for k in range(n)]


def make():
    CUT.trees = []
    c = H.Asset(MOD)
    CUT.add(c, "Body", c.t(YELLOW, 0.35, 0.95), kit.loft(FXX, [(ell(a, b, zc, 16), x) for x, a, b, zc in BODY], soft=True), kit.flat(SPONGE, 0.8))
    ball = [(HR * math.sin(math.pi * i / 8) if 0 < i < 8 else 0.0, HEAD[2] - HR * math.cos(math.pi * i / 8)) for i in range(9)]
    CUT.keep(c, "Head", c.t(YELLOW, 0.35, 0.95), lathe(UP, HEAD[0], HEAD[1], ball, sides=16, soft=True), piece=2)
    CUT.keep(c, "Beak", c.t(ORANGE, 0.35, 0.95), kit.loft(FXX, [(ell(a, b, zc, 10), x) for x, a, b, zc in BEAK], soft=True), piece=2)
    return c.done()


def skin(P, N=None):
    """The duck's yellow, on body and head alike."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    col = np.tile(np.array([1.0, 0.80, 0.06]), (len(P), 1))
    col = mix(col, (0.97, 0.60, 0.04), 0.55 * np.clip((0.24 - z) / 0.24, 0, 1))                    # warmer underneath
    d = np.sqrt(((x + 0.10) / 0.25) ** 2 + ((z - 0.37 - 0.22 * (x + 0.10)) / 0.135) ** 2)             # a wing drawn on each side
    wing = (np.abs(y) > 0.2) & (z < 0.60)
    col = mix(col, (0.99, 0.72, 0.03), 0.6 * np.clip((1.0 - d) / 0.1, 0, 1) * wing)
    col = mix(col, (0.86, 0.52, 0.02), np.clip(1 - np.abs(d - 1.0) / 0.10, 0, 1) * wing * (x < 0.1))
    if N is not None:
        L = np.array([-0.42, -0.50, 0.76])
        lit = np.clip(N @ (L / np.linalg.norm(L)), 0, 1)
        col = col + (0.10 * lit ** 3 + 0.30 * np.clip((lit - 0.95) / 0.035, 0, 1) ** 1.5)[:, None]   # rubber: a broad sheen and a crisp window
    return np.clip(col, 0, 1)


def inside(P):
    return cake(P, CUT.depth(P), [(0.66, 0.77, 0.36)], [(0.20, 0.034, (1.0, 0.98, 0.93)), (0.41, 0.030, (0.80, 0.07, 0.28))], skin(P), seed=11)


def paint(p, c):
    body = H.part(p, "W_Body", "P?_Body")
    head = H.part(p, "W_Head", "P?_Head")
    beak = H.part(p, "W_Beak", "P?_Beak")
    cuts = H.part(p, "P?_Cut")
    out = body | head | beak
    p.colour[body | head] = skin(p.P[body | head], p.N[body | head])
    P = p.P[head]
    col = p.colour[head]
    for e in EYES:                                                                                 # black eyes with a glint
        d = np.linalg.norm(P - np.array(e), axis=1)
        col = mix(col, (0.05, 0.04, 0.05), np.clip((0.052 - d) / 0.006, 0, 1))
        g = np.linalg.norm(P - (np.array(e) + np.array([-0.012, -0.004, 0.020])), axis=1)
        col = mix(col, (1.0, 1.0, 1.0), np.clip((0.017 - g) / 0.005, 0, 1))
    p.colour[head] = col
    P = p.P[beak]
    col = np.tile(np.array([0.98, 0.42, 0.05]), (len(P), 1))
    col = mix(col, (0.70, 0.22, 0.02), np.clip(1 - np.abs(P[:, 2] - 0.662) / 0.007, 0, 1) * (P[:, 0] > 0.50))     # the line where it parts
    p.colour[beak] = col
    p.colour[cuts] = inside(p.P[cuts])
    p.light(amount=0.16, mask=out)
    p.occlude(0.45, mask=out)
    p.light(amount=0.06, mask=cuts)
