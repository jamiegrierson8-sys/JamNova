"""The pear (C77, cuttable foods): a yellow-green pear with a blush, a stalk and a leaf, and the
five wedges a knife makes of it.

Five wedges round the core. P5 keeps the stalk and the leaf, which lean out over it. The inside
is a solid picture (`inside`): pale grainy flesh, green-white under the skin, the core's outline
low in the belly, a pip on every cut and the thread from stalk to calyx.

Faces: the stalk is up (+z); the wedges' planes all pass through the upright middle line.
1.27 tall with its stalk, far larger than life, as the game's hands and boards are.
"""
import math
import sys

import numpy as np
from mathutils import Vector

import cut_v1 as cut
import props_v1 as H
from props_v1 import UP, Frame, jp, kit, lathe, prism, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "foods", "food-pear-v1", "FOODPEAR", 1.27
TEXTURE, PAINT = 512, 1024
SKIN, FLESH, STEM, LEAF = H.X[0], H.X[1], H.X[2], H.X[3]
CUT = cut.Cut(cut.wedges((0, 0, 0), (0, 0, 1), 5))
MOVING = CUT.moving(size=1.0, gap=1.0)
WEIGHTS = {"P?_Cut": 1.25, "W_Leaf": 0.8, "P?_Leaf": 0.8}
INFO = dict(name="Pear", category="food, choppable", cut=CUT.info(),
            notes="FOODPEAR is the whole pear; FOODPEAR_P1..P5 are its wedges, in place. P5 keeps the stalk and the leaf.")
VIEWS = [("whole and wedges", (-0.5, -1.3, 0.7)), ("from the right", (1.2, -0.9, 0.6)), ("from above", (0.0, -0.5, 1.6))]
PROFILE = [(0.0, 0.055), (0.08, 0.02), (0.20, 0.0), (0.33, 0.035), (0.42, 0.135), (0.455, 0.275), (0.44, 0.42), (0.39, 0.565), (0.305, 0.695),
           (0.232, 0.805), (0.19, 0.91), (0.158, 1.0), (0.115, 1.065), (0.06, 1.095), (0.0, 1.10)]
M5 = math.radians(324.0)                              # the middle of wedge 5: the stalk and the leaf lean this way
CORE = (0.37, 0.155, 0.235)                           # the core: its height, half its width, half its height
PIPS = [(0.072 * math.cos(math.radians(72 * k)), 0.072 * math.sin(math.radians(72 * k)), 0.36, math.radians(72 * k)) for k in range(5)]
LEAF_O = (0.050 * math.cos(M5), 0.050 * math.sin(M5), 1.17)
LEAF_U = Vector((math.cos(M5 - 0.5) * 0.86, math.sin(M5 - 0.5) * 0.86, 0.34)).normalized()


def _fine(profile):
    """The profile with a point added between every two, on the curve through them, so the outline has no corners."""
    out = []
    for i in range(len(profile) - 1):
        p0, p1, p2, p3 = profile[max(i - 1, 0)], profile[i], profile[i + 1], profile[min(i + 2, len(profile) - 1)]
        out.append(p1)
        mid = tuple(-0.0625 * p0[k] + 0.5625 * p1[k] + 0.5625 * p2[k] - 0.0625 * p3[k] for k in (0, 1))
        out.append((max(mid[0], 0.004), mid[1]))
    return out + [profile[-1]]


def body():
    """The pear: turned, then leaned a little, so that it is not a thing off a lathe."""
    bm = cut._bm(lathe(UP, 0, 0, _fine(PROFILE), sides=20, soft=True))
    for v in bm.verts:
        k = max(0.0, v.co.z - 0.55)
        ang = math.atan2(v.co.y, v.co.x)
        f = 1 + 0.03 * math.cos(ang - 2.0) * min(1.0, v.co.z / 0.4)                       # one fuller cheek
        v.co.x, v.co.y = v.co.x * f + 0.05 * k * k * math.cos(M5), v.co.y * f + 0.05 * k * k * math.sin(M5)
    return bm


def make():
    CUT.trees = []
    c = H.Asset(MOD)
    CUT.add(c, "Body", c.t(SKIN, 0.35, 0.95), body(), kit.flat(FLESH, 0.8))
    cm, sm = math.cos(M5), math.sin(M5)
    CUT.keep(c, "Stem", c.t(STEM, 0.3, 0.9), v1.rod((0.028 * cm, 0.028 * sm, 1.05), (0.085 * cm, 0.085 * sm, 1.275), 0.032, sides=8), piece=5)
    side = LEAF_U.cross(Vector((0, 0, 1))).normalized()
    n = side.cross(LEAF_U).normalized()
    fr = Frame(LEAF_O, tuple(n), up=tuple(LEAF_U))
    leaf = [(0.0, 0.0), (0.09, 0.085), (0.118, 0.205), (0.072, 0.35), (0.0, 0.46), (-0.072, 0.35), (-0.118, 0.205), (-0.09, 0.085)]
    CUT.keep(c, "Leaf", c.t(LEAF, 0.3, 0.9), prism(fr, leaf, -0.014, 0.014), piece=5)
    return c.done()


def skin(P, N):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    r, ang = np.hypot(x, y), np.arctan2(y, x)
    ground = np.array([0.76, 0.80, 0.25])
    col = np.tile(ground, (len(P), 1)) * (0.93 + 0.14 * jp.noise(P, 0.20, 4))[:, None]
    gold = np.clip((z - 0.55) / 0.5, 0, 1)                                               # yellower towards the neck
    col = col * (1 - 0.35 * gold[:, None]) + np.array([0.92, 0.80, 0.22]) * (0.35 * gold)[:, None]
    q = np.stack([np.cos(ang) * 0.8, np.sin(ang) * 0.8, z * 0.25], axis=1)
    blush = np.clip(0.5 + 0.5 * np.cos(ang - math.radians(-70)), 0, 1) ** 3 * np.clip(1 - np.abs(z - 0.36) / 0.42, 0, 1) ** 1.3
    blush = np.clip(blush * (0.9 + 0.3 * jp.noise(q, 0.20, 8)), 0, 1)                    # a red cheek where the sun was: one soft patch
    col = col * (1 - 0.66 * blush[:, None]) + np.array([0.86, 0.24, 0.14]) * (0.66 * blush)[:, None]
    low = np.clip((0.30 - z) / 0.35, 0, 1) ** 1.3                                        # greener and deeper low down
    col = col * (1 - 0.35 * low[:, None]) + np.array([0.42, 0.50, 0.12]) * (0.35 * low)[:, None]
    dots = jp.noise(P, 0.022, 9)                                                         # russet lenticels
    col = np.where((dots > 0.875)[:, None], col * 0.66 + np.array([0.50, 0.36, 0.14]) * 0.38, col)
    russet = np.clip((z - 0.98) / 0.10, 0, 1) * (0.6 + 0.4 * jp.noise(P, 0.05, 3))       # russet round the stalk
    col = col * (1 - 0.6 * russet[:, None]) + np.array([0.56, 0.40, 0.16]) * (0.6 * russet)[:, None]
    calyx = np.clip(1 - r / 0.10, 0, 1) * np.clip((0.12 - z) / 0.1, 0, 1)
    col = col * (1 - 0.7 * calyx[:, None]) + np.array([0.28, 0.18, 0.08]) * (0.5 * calyx)[:, None]
    L = np.array([-0.42, -0.50, 0.76])
    d = np.clip(N @ (L / np.linalg.norm(L)), 0, 1)
    col = col + 0.12 * (d ** 5)[:, None] + 0.20 * (np.clip((d - 0.955) / 0.03, 0, 1) ** 1.5)[:, None]
    return np.clip(col, 0, 1)


def inside(P):
    """The pear cut open, at any points P inside it."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    r = np.hypot(x, y)
    depth = CUT.depth(P)
    e = np.sqrt((r / CORE[1]) ** 2 + ((z - CORE[0]) / CORE[2]) ** 2)
    flesh = np.array([1.0, 0.975, 0.86]) * (0.975 + 0.05 * (jp.noise(P, 0.05, 3) - 0.5))[:, None]
    grit = jp.noise(P, 0.011, 14)                                                         # stone cells: a fine grain, thickest round the core
    amount = 0.05 + 0.16 * np.clip(1.9 - e, 0, 1)
    col = flesh * (1 - amount * np.clip((grit - 0.55) / 0.2, 0, 1))[:, None]
    under = np.clip(1 - depth / 0.06, 0, 1) ** 1.5                                        # green-white under the skin
    col = col * (1 - 0.5 * under[:, None]) + np.array([0.84, 0.92, 0.60]) * (0.5 * under)[:, None]
    col = np.where((e < 1)[:, None], col * np.array([1.0, 0.985, 0.90]), col)             # the core: a line round it, paler within
    line = np.exp(-((e - 1.0) / 0.06) ** 2)
    col = col * (1 - 0.36 * line[:, None]) + np.array([0.78, 0.72, 0.44]) * (0.36 * line)[:, None]
    fibre = np.exp(-(r / 0.013) ** 2) * (z > 0.06) * (z < 1.07)                           # the thread from stalk to calyx
    col = col * (1 - 0.42 * fibre[:, None]) + np.array([0.70, 0.62, 0.38]) * (0.42 * fibre)[:, None]
    for px, py, pz, a in PIPS:                                                            # a pip in its pocket on every cut
        u = (x - px) * math.cos(a) + (y - py) * math.sin(a)                               # out from the middle
        w = -(x - px) * math.sin(a) + (y - py) * math.cos(a)                              # across the cut
        d = np.sqrt((u / 0.034) ** 2 + (w / 0.03) ** 2 + ((z - pz + 0.3 * np.abs(u)) / 0.082) ** 2)
        pocket = np.clip((1.5 - d) / 0.5, 0, 1)
        col = col * (1 - 0.30 * pocket[:, None]) + np.array([0.90, 0.84, 0.58]) * (0.30 * pocket)[:, None]
        pip = np.clip((1.0 - d) / 0.18, 0, 1)
        tone = np.array([0.33, 0.18, 0.08])[None, :] * (0.85 + 0.15 * np.clip(u / 0.03, -1, 1))[:, None]
        col = col * (1 - pip[:, None]) + tone * pip[:, None]
    rind = np.clip((0.015 - depth) / 0.004, 0, 1)                                         # the skin, seen edge on
    col = col * (1 - rind[:, None]) + np.array([0.62, 0.64, 0.16]) * rind[:, None]
    return np.clip(col, 0, 1)


def paint(p, c):
    body_ = H.part(p, "W_Body", "P?_Body")
    cuts = H.part(p, "P?_Cut")
    green = H.part(p, "W_Leaf", "P?_Leaf")
    wood = H.part(p, "W_Stem", "P?_Stem")
    p.colour[body_] = skin(p.P[body_], p.N[body_])
    p.colour[cuts] = inside(p.P[cuts])
    if green.any():                                                                       # the leaf: a midrib and a lighter edge
        side = LEAF_U.cross(Vector((0, 0, 1))).normalized()
        a = (p.P[green] - np.array(LEAF_O)) @ np.array(side)
        rib = np.exp(-(a / 0.012) ** 2)
        p.colour[green] = p.colour[green] * (1 - 0.35 * rib[:, None]) + np.array([0.70, 0.90, 0.45]) * (0.35 * rib)[:, None]
    p.light(amount=0.16, mask=body_ | green | wood)
    p.occlude(0.45, mask=green | wood)
    p.light(amount=0.06, mask=cuts)
