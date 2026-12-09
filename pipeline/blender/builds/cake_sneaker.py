"""Real or Cake: the sneaker. Outside, a chunky trainer of no real maker: a red upper, a white rubber
sole with a teal stripe, a white toe cap, white laces over a dark tongue, a padded collar round the
opening, a teal heel tab and two slanted teal bars on each side. Cut in two by one plane across x,
through the laces, it is cake: confetti sponge with two bands of strawberry buttercream, a crumb
coat and a skin of fondant in the shoe's colours.

Made as the choppable foods are (`cut_v1`, `food_apple`): the whole mesh is the shoe; P1 is the heel
half (-x), P2 the toe half (+x). It stands on z = 0, 1.8 long, toe to +x.
"""
import math
import sys

import numpy as np

import cut_v1 as cut
import props_v1 as H
from props_v1 import Frame, jp, kit

from cake_burger import cake, mix

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "cakes", "cake-sneaker-v1", "CAKESNEAKER", 0.78
TEXTURE, PAINT = 512, 1024
RED, SPONGE = H.X[0], H.X[1]
CUT = cut.Cut(cut.slabs((0, 0, 0), (1, 0, 0), [0.001]))
MOVING = CUT.moving(size=0.85, direction=(0.0, -1.0, 0.0), gap=1.0, first=1.2)
WEIGHTS = {"P?_Cut": 1.6}
INFO = dict(name="Real or Cake: sneaker", category="real or cake, cuttable", cut=CUT.info(),
            notes="CAKESNEAKER is the whole shoe (the real object and the uncut cake alike); CAKESNEAKER_P1 (heel) and P2 (toe) are its halves, in place. "
                  "Inside: confetti sponge, strawberry buttercream.")
VIEWS = [("whole", (-0.8, -1.1, 0.7)), ("from the right", (1.2, -0.9, 0.6)), ("from above", (0.0, -0.5, 1.6))]
FXX = Frame((0, 0, 0), (1, 0, 0))                    # p(y, z, x)
SOLE = 0.17
SECS = [(-0.90, 0.09, 0.07, 0.58), (-0.86, 0.20, 0.17, 0.72), (-0.74, 0.29, 0.26, 0.78), (-0.50, 0.32, 0.29, 0.74), (-0.25, 0.33, 0.30, 0.68),
        (-0.08, 0.34, 0.31, 0.62), (0.14, 0.35, 0.32, 0.54), (0.40, 0.36, 0.33, 0.43), (0.64, 0.35, 0.32, 0.35), (0.80, 0.28, 0.25, 0.30),
        (0.88, 0.17, 0.14, 0.25), (0.90, 0.08, 0.06, 0.21)]                              # x, half width of the sole, of the upper, the top
LACES = [-0.20, -0.07, 0.06, 0.19, 0.32, 0.45]


def sec(ws, wu, h):
    out = [(-ws + 0.04, 0.0), (ws - 0.04, 0.0), (ws, 0.04), (ws, SOLE - 0.02)]
    for k in range(9):
        t = math.pi * k / 8
        co, si = math.cos(t), math.sin(t)
        out.append((wu * math.copysign(abs(co) ** 0.8, co), SOLE + (h - SOLE) * si ** 0.8))
    return out + [(-ws, SOLE - 0.02), (-ws, 0.04)]


def make():
    CUT.trees = []
    c = H.Asset(MOD)
    CUT.add(c, "Body", c.t(RED, 0.35, 0.95), kit.loft(FXX, [(sec(ws, wu, h), x) for x, ws, wu, h in SECS], soft=True), kit.flat(SPONGE, 0.8))
    return c.done()


def skin(P, N=None):
    """The shoe's outside at points P."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    ay = np.abs(y)
    red, white, teal = np.array([0.90, 0.12, 0.15]), np.array([0.97, 0.96, 0.92]), np.array([0.04, 0.70, 0.68])
    col = red[None, :] * (0.95 + 0.10 * jp.noise(P, 0.07, 5))[:, None]
    upper = z > SOLE - 0.005
    u = x - 0.55 * (z - 0.30)                                                                      # two slanted bars on each side
    bars = (np.clip((0.038 - np.abs(u + 0.13)) / 0.008, 0, 1) + np.clip((0.038 - np.abs(u - 0.02)) / 0.008, 0, 1)) * (ay > 0.22) * (z > 0.20) * (z < 0.50)
    col = mix(col, teal, np.clip(bars, 0, 1))
    stay = np.clip((0.215 - ay) / 0.01, 0, 1) * (x > -0.30) * (x < 0.52) * (z > 0.27)               # the lacing panels: a deeper red
    col = mix(col, (0.66, 0.06, 0.10), stay)
    tongue = np.clip((0.115 - ay) / 0.01, 0, 1) * (x > -0.36) * (x < 0.52) * (z > 0.27)             # the tongue between them
    col = mix(col, (0.20, 0.07, 0.09), tongue)
    for xi in LACES:                                                                                # laces, as chevrons across the tongue
        lace = np.clip((0.027 - np.abs(x - xi + 0.30 * ay)) / 0.007, 0, 1) * np.clip((0.19 - ay) / 0.01, 0, 1) * (z > 0.27)
        col = mix(col, white, lace)
    cap = np.clip((x - 0.60 - 0.5 * ay ** 2) / 0.012, 0, 1) * upper                                 # the toe cap
    col = mix(col, white, cap)
    col = mix(col, (0.70, 0.70, 0.68), 0.6 * np.clip(1 - np.abs(x - 0.60 - 0.5 * ay ** 2) / 0.012, 0, 1) * upper)
    e = np.sqrt(((x + 0.52) / 0.20) ** 2 + (y / 0.165) ** 2)                                        # the opening and its padded collar
    hole = (z > 0.55) * (x < -0.2)
    col = mix(col, white, np.clip((1.42 - e) / 0.05, 0, 1) * hole)
    col = mix(col, np.array([0.13, 0.07, 0.08])[None, :] * (0.6 + 0.4 * np.clip(e, 0, 1))[:, None], np.clip((1.0 - e) / 0.06, 0, 1) * hole)
    tab = np.clip((0.085 - ay) / 0.01, 0, 1) * (x < -0.78) * (z > 0.36)                             # the heel tab
    col = mix(col, teal, tab)
    sole = np.clip((SOLE - z) / 0.008, 0, 1)                                                        # the sole: white rubber, a teal stripe, a dark tread
    col = mix(col, white, sole)
    col = mix(col, teal, np.clip((0.022 - np.abs(z - 0.085)) / 0.006, 0, 1))
    col = mix(col, (0.30, 0.30, 0.32), np.clip((0.012 - z) / 0.006, 0, 1))
    if N is not None:
        L = np.array([-0.42, -0.50, 0.76])
        lit = np.clip(N @ (L / np.linalg.norm(L)), 0, 1)
        col = col + (0.08 * lit ** 3)[:, None]
    return np.clip(col, 0, 1)


def inside(P):
    pink = (1.0, 0.52, 0.66)
    return cake(P, CUT.depth(P), [(1.0, 0.93, 0.74)], [(0.21, 0.032, pink), (0.40, 0.032, pink)], skin(P), seed=23, sprinkles=True)


def paint(p, c):
    body = H.part(p, "W_Body", "P?_Body")
    cuts = H.part(p, "P?_Cut")
    p.colour[body] = skin(p.P[body], p.N[body])
    p.colour[cuts] = inside(p.P[cuts])
    p.light(amount=0.16, mask=body)
    p.occlude(0.45, mask=body)
    p.light(amount=0.06, mask=cuts)
