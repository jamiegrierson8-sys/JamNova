"""The watermelon (C77, a cuttable food): a small striped watermelon with a curl of dry stalk, and
the five pieces a knife makes of it.

It is halved lengthwise (the plane y = 0); the back half stays whole (P1) and shows the long red
face to the player; the front half is cut across into four half-moons (P2..P5, in order along
x). Every cut shows red flesh with black seeds, a white rind and a thin green skin. The seeds
are a solid pattern, so the two sides of every cut match. See `cut_v1`.
2.6 studs long, 1.7 across. Its character: the pale field spot where it lay, low on the front.
"""
import math
import sys

import numpy as np

import cut_v1 as cut
import food_shapes as S
import props_v1 as H
from props_v1 import jp, kit, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "foods", "food-watermelon-v1", "FOODWATERMELON", 1.7
TEXTURE, PAINT = 1024, 2048
SKIN, FLESH, STEM = H.X[0], H.X[1], H.X[2]
O = (0.0, 0.0, 0.0)
CUT = cut.Cut([[(O, (0, 1, 0))]] + [r + [(O, (0, -1, 0))] for r in cut.slabs(O, (1, 0, 0), [-0.65, 0.0, 0.651])])    # (0.651: cut_v1 takes planes at +d and -d for one plane)
MOVING = {"P1": dict(parts=["P1_*"], shift=(0.0, 3.2, 0.0), note="cut piece 1 of 5: the back half; in place it completes the whole")}
for _k in range(2, 6):
    MOVING[f"P{_k}"] = dict(parts=[f"P{_k}_*"], shift=((_k - 3.5) * 1.5, -2.6, 0.0), note="cut piece %d of 5: a half-moon of the front half; in place it completes the whole" % _k)
WEIGHTS = {"P?_Cut": 1.3}
INFO = dict(name="Watermelon", category="food, choppable", cut=CUT.info(),
            notes="FOODWATERMELON is the whole melon; P1 is the back half (y > 0), P2..P5 the front half's four half-moons in order along x. P1 carries the stalk.")
VIEWS = [("whole and pieces", (-0.5, -1.3, 0.7)), ("from the right", (1.2, -0.9, 0.6)), ("from above", (0.0, -0.5, 1.6))]
A, R, ZC = 1.3, 0.85, 0.85
PROFILE = []
for i in range(19):
    ph = math.pi * i / 18
    PROFILE.append((-A * math.cos(ph), R * math.sin(ph) ** 0.82 if 0 < i < 18 else 0.0))
SEED_DX = 0.325


def make():
    CUT.trees = []
    c = H.Asset(MOD)
    CUT.add(c, "Body", c.t(SKIN, 0.35, 0.95), S.turned_x(PROFILE, 28, ZC), kit.flat(FLESH, 0.8))
    CUT.keep(c, "Stem", c.t(STEM, 0.3, 0.9), v1.rod((-1.285, 0.045, ZC), (-1.40, 0.06, ZC + 0.07), 0.035, sides=8), piece=1)
    CUT.keep(c, "Curl", c.t(STEM, 0.3, 0.9), v1.rod((-1.395, 0.06, ZC + 0.06), (-1.43, 0.11, ZC + 0.17), 0.026, sides=8), piece=1)
    return c.done()


def polar(P):
    x, y, z = P[:, 0], P[:, 1], P[:, 2] - ZC
    return x, np.hypot(y, z), np.arctan2(z, y)


def skin(P, N):
    x, r, th = polar(P)
    col = np.tile(np.array([0.30, 0.62, 0.24]), (len(P), 1))
    q = np.stack([np.cos(th), np.sin(th), x * 0.9], axis=1)
    wob = (jp.noise(q, 0.22, 4) - 0.5) * 1.1 + (jp.noise(q, 0.07, 9) - 0.5) * 0.5       # jagged, wandering stripe edges
    band = np.abs(np.sin(5 * th + wob))
    dark = S.smooth(0.52, 0.80, band)
    col = S.mix(col, (0.05, 0.27, 0.11), 0.92 * dark)
    fine = jp.noise(np.stack([np.cos(th) * 0.9, np.sin(th) * 0.9, x * 0.12], axis=1), 0.03, 6)
    col = S.mix(col, (0.46, 0.74, 0.32), 0.35 * S.smooth(0.55, 0.85, fine) * (1 - dark))  # fine veins in the pale bands
    ends = S.smooth(0.25, 0.0, r / R)
    col = S.mix(col, (0.07, 0.30, 0.12), 0.6 * ends)                                     # the stripes run together at the ends
    spot_dir = np.array([0.0, -math.cos(math.radians(40)), -math.sin(math.radians(40))])  # the field spot: low on the front
    d = np.stack([np.zeros_like(x), P[:, 1], P[:, 2] - ZC], axis=1) @ spot_dir / np.maximum(r, 1e-6)
    spot = S.smooth(0.90, 0.985, d) * S.smooth(0.75, 0.35, np.abs(x - 0.15)) * (0.75 + 0.5 * jp.noise(P, 0.12, 2))
    col = S.mix(col, (0.96, 0.88, 0.48), 0.9 * spot)
    return S.sheen(col, N, broad=0.13, spot=0.26, tight=0.97)


def inside(P):
    x, r, th = polar(P)
    depth = CUT.depth(P)
    local = np.maximum(S.radius(PROFILE, x), 1e-3)
    col = np.array([0.94, 0.15, 0.20])[None, :] * (0.94 + 0.12 * jp.noise(P, 0.06, 3))[:, None]
    col = S.mix(col, (1.0, 0.36, 0.36), 0.35 * S.smooth(0.55, 0.9, jp.noise(P, 0.16, 7)))  # paler, sugary patches
    col = S.mix(col, (0.98, 0.42, 0.42), 0.45 * np.exp(-(r / 0.16) ** 2))                  # a paler heart
    for ring, (frac, off, n) in enumerate(((0.60, 0.0, 12), (0.36, 0.5, 6))):               # seeds: two rings round the axis, all along it
        xi = (np.round(x / SEED_DX - off) + off) * SEED_DX
        k = np.round(th / (2 * math.pi) * n)
        a = k * 2 * math.pi / n
        r0 = frac * np.maximum(S.radius(PROFILE, xi), 1e-3)
        rad = (r * np.cos(th - a) - r0) / 0.070                                             # along the radius: a teardrop, point inwards
        tan = (r * np.sin(th - a)) / (0.034 * (1.0 + 0.45 * np.clip(rad, -1, 1)))
        lng = (x - xi) / 0.050
        d = np.sqrt(rad ** 2 + tan ** 2 + lng ** 2)
        ok = (r0 > 0.20) & (r0 < local - 0.17)
        seed = S.smooth(1.0, 0.82, d) * ok
        col = S.mix(col, (0.80, 0.08, 0.14), 0.5 * S.smooth(1.5, 1.0, d) * ok)              # a darker pocket round each
        tone = np.array([0.10, 0.06, 0.05])[None, :] + 0.25 * np.clip(-rad - 0.2, 0, 1)[:, None] * np.array([0.5, 0.35, 0.25])[None, :]
        col = col * (1 - seed[:, None]) + tone * seed[:, None]
    col = S.mix(col, (1.0, 0.62, 0.58), S.smooth(0.22, 0.13, depth))                        # pink towards the rind
    col = S.mix(col, (0.95, 0.98, 0.84), S.smooth(0.135, 0.105, depth))                     # the white rind
    col = S.mix(col, (0.72, 0.90, 0.56), 0.8 * S.smooth(0.075, 0.045, depth))               # greener towards the skin
    col = S.mix(col, (0.07, 0.32, 0.12), S.smooth(0.040, 0.028, depth))                     # the skin, seen edge on
    return np.clip(col, 0, 1)


def paint(p, c):
    body = H.part(p, "W_Body", "P?_Body")
    cuts = H.part(p, "P?_Cut")
    stem = H.part(p, "W_Stem", "P?_Stem", "W_Curl", "P?_Curl")
    p.colour[body] = skin(p.P[body], p.N[body])
    p.colour[cuts] = inside(p.P[cuts])
    if stem.any():
        p.colour[stem] = np.array([0.50, 0.44, 0.20]) * (0.85 + 0.3 * jp.noise(p.P[stem], 0.03, 2))[:, None]
    p.light(amount=0.16, mask=body | stem)
    p.occlude(0.45, mask=stem)
    p.light(amount=0.06, mask=cuts)
