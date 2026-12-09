"""The tomato (C77, cuttable foods): a ripe red tomato with its green calyx, and the five wedges a
knife makes of it.

Five wedges round the core, as a tomato is quartered for a salad. Each wedge keeps the sepal
that lies on it; P5 keeps the stub of stalk. The inside is a solid picture (`inside`): the red
wall, the pale core, three partitions and between them the seed chambers, gel and seeds.

Faces: the calyx is up (+z); the wedges' planes all pass through the upright middle line.
0.96 across, far larger than life, as the game's hands and boards are.
"""
import math
import sys

import numpy as np
from mathutils import Vector

import cut_v1 as cut
import props_v1 as H
from props_v1 import UP, Frame, jp, kit, lathe, prism, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "foods", "food-tomato-v1", "FOODTOMATO", 0.90
TEXTURE, PAINT = 512, 1024
SKIN, FLESH, CALYX, STEM = H.X[0], H.X[1], H.X[2], H.X[3]
CUT = cut.Cut(cut.wedges((0, 0, 0), (0, 0, 1), 5))
MOVING = CUT.moving(size=1.0, gap=1.05)
WEIGHTS = {"P?_Cut": 1.3, "W_Sepal?": 0.8, "P?_Sepal?": 0.8}
INFO = dict(name="Tomato", category="food, choppable", cut=CUT.info(),
            notes="FOODTOMATO is the whole tomato; FOODTOMATO_P1..P5 are its wedges, in place. Each keeps one sepal; P5 keeps the stalk.")
VIEWS = [("whole and wedges", (-0.5, -1.3, 0.7)), ("from the right", (1.2, -0.9, 0.6)), ("from above", (0.0, -0.5, 1.6))]
PROFILE = [(0.0, 0.05), (0.10, 0.016), (0.22, 0.0), (0.34, 0.04), (0.43, 0.14), (0.472, 0.28), (0.478, 0.42), (0.452, 0.56), (0.388, 0.68),
           (0.29, 0.755), (0.18, 0.785), (0.09, 0.762), (0.0, 0.728)]
MID = [36 + 72 * k for k in range(5)]                 # the middle of each wedge, degrees
SEPTA = (30, 150, 270)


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
    """The tomato: turned, then pressed into five soft lobes, one a wedge, deepest at the shoulder."""
    bm = cut._bm(lathe(UP, 0, 0, _fine(PROFILE), sides=30, soft=True))
    for v in bm.verts:
        r, ang = math.hypot(v.co.x, v.co.y), math.atan2(v.co.y, v.co.x)
        w = 0.35 + 0.65 * min(1.0, max(0.0, (v.co.z - 0.15) / 0.5))
        f = 1 + 0.020 * w * math.cos(5 * (ang - math.radians(36)))
        v.co.x, v.co.y = v.co.x * f, v.co.y * f
        v.co.z -= 0.02 * w * (1 - math.cos(5 * (ang - math.radians(36)))) / 2 * min(1.0, r / 0.2) * (v.co.z > 0.6)
    return bm


def sepal(k):
    m = math.radians(MID[k])
    u = Vector((math.cos(m) * 0.975, math.sin(m) * 0.975, 0.22)).normalized()
    side = Vector((-math.sin(m), math.cos(m), 0.0))
    n = side.cross(u).normalized()
    fr = Frame((0.015 * math.cos(m), 0.015 * math.sin(m), 0.738), tuple(n), up=tuple(u))
    leaf = [(0.0, 0.0), (0.040, 0.05), (0.052, 0.13), (0.032, 0.22), (0.0, 0.30), (-0.032, 0.22), (-0.052, 0.13), (-0.040, 0.05)]
    return prism(fr, leaf, -0.016, 0.014)


def make():
    CUT.trees = []
    c = H.Asset(MOD)
    CUT.add(c, "Body", c.t(SKIN, 0.35, 0.95), body(), kit.flat(FLESH, 0.8))
    for k in range(5):
        CUT.keep(c, f"Sepal{k + 1}", c.t(CALYX, 0.3, 0.9), sepal(k), piece=k + 1)
    m = math.radians(MID[4])
    CUT.keep(c, "Stalk", c.t(STEM, 0.3, 0.9), v1.rod((0.03 * math.cos(m), 0.03 * math.sin(m), 0.70), (0.045 * math.cos(m), 0.045 * math.sin(m), 0.90), 0.034, sides=8), piece=5)
    return c.done()


def skin(P, N):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    r, ang = np.hypot(x, y), np.arctan2(y, x)
    red = np.array([0.90, 0.09, 0.05])
    col = np.tile(red, (len(P), 1)) * (0.97 + 0.06 * jp.noise(P, 0.16, 5))[:, None]
    low = np.clip((0.40 - z) / 0.45, 0, 1) ** 1.3                                        # deeper red low down
    col = col * (1 - 0.45 * low[:, None]) + np.array([0.55, 0.02, 0.04]) * (0.45 * low)[:, None]
    valley = np.clip(0.5 - 0.5 * np.cos(5 * (ang - math.radians(36))), 0, 1) ** 3 * np.clip((z - 0.3) / 0.4, 0, 1)
    col = col * (1 - 0.10 * valley[:, None])                                             # a shade darker between the lobes
    top = np.clip(1 - r / 0.30, 0, 1) * np.clip((z - 0.60) / 0.12, 0, 1)                 # orange, then green-gold, round the calyx
    col = col * (1 - 0.55 * top[:, None]) + np.array([0.95, 0.50, 0.10]) * (0.55 * top)[:, None]
    scar = np.clip(1 - r / 0.11, 0, 1) * np.clip((z - 0.60) / 0.12, 0, 1)
    col = col * (1 - 0.7 * scar[:, None]) + np.array([0.55, 0.56, 0.16]) * (0.7 * scar)[:, None]
    dot = np.clip(1 - r / 0.05, 0, 1) * np.clip((0.10 - z) / 0.08, 0, 1)                 # the blossom end
    col = col * (1 - 0.7 * dot[:, None]) + np.array([0.45, 0.25, 0.10]) * (0.6 * dot)[:, None]
    L = np.array([-0.42, -0.50, 0.76])
    d = np.clip(N @ (L / np.linalg.norm(L)), 0, 1)
    col = col + 0.16 * (d ** 5)[:, None] + 0.36 * (np.clip((d - 0.962) / 0.03, 0, 1) ** 1.5)[:, None]    # glossy: a sheen and one crisp window of light
    return np.clip(col, 0, 1)


def inside(P):
    """The tomato cut open, at any points P inside it."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    r, ang = np.hypot(x, y), np.arctan2(y, x)
    depth = CUT.depth(P)
    wall = np.array([0.93, 0.30, 0.20])
    gel = np.array([0.95, 0.44, 0.13])
    col = np.tile(gel, (len(P), 1)) * (0.94 + 0.12 * jp.noise(P, 0.07, 2))[:, None]
    n1, n2 = jp.noise(P, 0.052, 11), jp.noise(P + 3.1, 0.052, 12)                        # seeds in their jackets of gel
    halo = np.clip((n1 * n2 - 0.26) / 0.10, 0, 1)
    col = col * (1 - 0.55 * halo[:, None]) + np.array([0.86, 0.72, 0.22]) * (0.55 * halo)[:, None]
    seed = np.clip((n1 * n2 - 0.40) / 0.04, 0, 1)
    col = col * (1 - seed[:, None]) + np.array([0.99, 0.91, 0.64]) * seed[:, None]
    flesh = np.zeros(len(P))                                                             # where it is flesh, not chamber
    for a in SEPTA:                                                                      # the partitions: walls of even thickness
        da = np.angle(np.exp(1j * (ang - math.radians(a))))
        flesh = np.maximum(flesh, np.clip((0.040 - np.abs(np.sin(da)) * r) / 0.012, 0, 1) * (np.cos(da) > 0))
    core = 0.085 + 0.10 * np.clip((z - 0.50) / 0.22, 0, 1) + 0.03 * np.clip((0.16 - z) / 0.1, 0, 1)
    flesh = np.maximum(flesh, np.clip((core - r) / 0.014, 0, 1))                          # the core
    flesh = np.maximum(flesh, np.clip((0.090 - depth) / 0.014, 0, 1))                     # the outer wall
    tone = wall[None, :] * (0.95 + 0.10 * jp.noise(P, 0.04, 6))[:, None]
    pale = np.clip((core - r) / 0.05, 0, 1)                                               # the core is paler, with white fibre near the stalk
    tone = tone * (1 - 0.55 * pale[:, None]) + np.array([0.98, 0.74, 0.60]) * (0.55 * pale)[:, None]
    fibre = np.clip(1 - r / 0.05, 0, 1) * np.clip((z - 0.52) / 0.15, 0, 1)
    tone = tone * (1 - 0.6 * fibre[:, None]) + np.array([0.99, 0.90, 0.78]) * (0.6 * fibre)[:, None]
    col = col * (1 - flesh[:, None]) + tone * flesh[:, None]
    under = np.clip(1 - depth / 0.035, 0, 1)                                              # redder just under the skin
    col = col * (1 - 0.5 * under[:, None]) + np.array([0.88, 0.14, 0.08]) * (0.5 * under)[:, None]
    rind = np.clip((0.014 - depth) / 0.004, 0, 1)                                         # the skin, seen edge on
    col = col * (1 - rind[:, None]) + np.array([0.72, 0.05, 0.05]) * rind[:, None]
    return np.clip(col, 0, 1)


def paint(p, c):
    body_ = H.part(p, "W_Body", "P?_Body")
    cuts = H.part(p, "P?_Cut")
    green = H.part(p, "W_Sepal?", "P?_Sepal?", "W_Stalk", "P?_Stalk")
    p.colour[body_] = skin(p.P[body_], p.N[body_])
    p.colour[cuts] = inside(p.P[cuts])
    if green.any():                                                                       # sepals: a lighter rib down the middle, darker tips
        P = p.P[green]
        r, ang = np.hypot(P[:, 0], P[:, 1]), np.arctan2(P[:, 1], P[:, 0])
        da = np.min(np.abs(np.angle(np.exp(1j * (ang[:, None] - np.radians(MID)[None, :])))), axis=1)
        rib = np.exp(-(da * r / 0.010) ** 2) * (r > 0.05)
        p.colour[green] = p.colour[green] * (1 - 0.30 * rib[:, None]) + np.array([0.66, 0.86, 0.40]) * (0.30 * rib)[:, None]
        tip = np.clip((r - 0.22) / 0.08, 0, 1)
        p.colour[green] = p.colour[green] * (1 - 0.25 * tip[:, None])
    p.light(amount=0.16, mask=body_ | green)
    p.occlude(0.45, mask=green)
    p.light(amount=0.06, mask=cuts)
