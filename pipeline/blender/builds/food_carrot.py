"""The carrot (C77, cuttable foods): an orange carrot with the stubs and two fronds of its top, and
the five lengths a knife makes of it.

Four cuts across the length. P1 is the tip, freed first; P5 is the crown and keeps the greens.
The inside is a solid picture (`inside`): deep orange outside, a paler, yellower core with a
line round it and faint rays, the skin edge on.

Faces: it lies on z = 0 along x, the crown to the left (-x), tilted as a cone lies. 2.0 long
without its greens, far larger than life, as the game's hands and boards are.
"""
import math
import sys

import numpy as np
from mathutils import Vector

import cut_v1 as cut
import props_v1 as H
from props_v1 import Frame, jp, kit, lathe, prism, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "foods", "food-carrot-v1", "FOODCARROT", 0.60
TEXTURE, PAINT = 512, 1024
SKIN, FLESH, STALK, FROND = H.X[0], H.X[1], H.X[2], H.X[3]

TILT = math.radians(6.8)
AX = Vector((math.cos(TILT), 0.0, -math.sin(TILT)))    # from the crown to the tip
O = Vector((-1.0, 0.0, 0.297))                         # the middle of the crown
UPV = Vector((math.sin(TILT), 0.0, math.cos(TILT)))    # square to the carrot, upwards
PROFILE = [(0.0, 0.03), (0.07, 0.012), (0.17, 0.0), (0.235, 0.05), (0.268, 0.14), (0.272, 0.24), (0.258, 0.48), (0.228, 0.85), (0.182, 1.25),
           (0.128, 1.60), (0.082, 1.83), (0.045, 1.95), (0.0, 2.0)]
AT = [0.46, 0.86, 1.25, 1.60]                          # where the knife goes, measured from the crown
CUT = cut.Cut(cut.slabs(tuple(O), tuple(-AX), [-a for a in AT]))
MOVING = CUT.moving(size=0.75, direction=(0.0, -1.0, 0.0), gap=1.0, first=1.2)
WEIGHTS = {"P?_Cut": 1.6, "W_Frond?": 0.7, "P?_Frond?": 0.7}
INFO = dict(name="Carrot", category="food, choppable", cut=CUT.info(),
            notes="FOODCARROT is the whole carrot; FOODCARROT_P1..P5 are its lengths, in place. P1 is the tip, P5 the crown with the greens.")
VIEWS = [("whole and pieces", (-0.4, -1.3, 0.8)), ("from the right", (1.2, -0.9, 0.6)), ("from above", (0.0, -0.4, 1.6))]
GROOVES = [(0.19, 0.3), (0.33, 2.1), (0.52, 4.0), (0.68, 1.0), (0.84, 5.2), (1.02, 2.8), (1.16, 0.2), (1.34, 3.6), (1.50, 1.6), (1.70, 4.6), (1.84, 2.4)]
GREENS = [(-0.05, 0.06, 0.34), (0.07, 0.01, 0.30), (-0.03, -0.07, 0.27)]        # each stub: across, up, its length
FRONDS = [(0.42, 0.10), (-0.50, -0.02)]                                       # each frond: its turn to the side, its rise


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
    """The carrot: turned along its length, then a little bent and bumped, as a root grows."""
    fr = Frame(tuple(O), tuple(AX), up=tuple(UPV))
    bm = cut._bm(lathe(fr, 0, 0, _fine(PROFILE[:6]) + PROFILE[6:], sides=24, soft=True))
    for v in bm.verts:
        d = (v.co - O).dot(AX)
        v.co += Vector((0.0, 1.0, 0.0)) * (0.035 * math.sin(d * 2.2 + 0.6)) * min(1.0, d / 0.3)
        radial = v.co - (O + AX * d) - Vector((0.0, 1.0, 0.0)) * (0.035 * math.sin(d * 2.2 + 0.6)) * min(1.0, d / 0.3)
        v.co += radial * (0.045 * math.sin(d * 9.0 + 1.0) * math.sin(d * 3.1)) * (1.0 if 0.1 < d < 1.9 else 0.0)
    return bm


def _sway(d):
    return 0.035 * np.sin(d * 2.2 + 0.6) * np.clip(d / 0.3, 0, 1)


def frond(turn, rise):
    """One feathery leaf: a stalk with leaflets either side, flat, springing from the crown."""
    side = Vector((0.0, 1.0, 0.0))
    u = (-AX * math.cos(turn) + side * math.sin(turn) + Vector((0, 0, 1)) * rise).normalized()
    across = u.cross(Vector((0, 0, 1))).normalized()
    n = across.cross(u).normalized()
    fr = Frame(tuple(O + AX * 0.05), tuple(n), up=tuple(u))
    right = [(0.016, 0.0), (0.016, 0.16), (0.085, 0.20), (0.020, 0.235), (0.105, 0.30), (0.022, 0.325), (0.095, 0.40), (0.020, 0.415), (0.065, 0.49), (0.0, 0.56)]
    outline = right + [(-x, y) for x, y in reversed(right[:-1])]
    return prism(fr, outline, -0.013, 0.013)


def make():
    CUT.trees = []
    c = H.Asset(MOD)
    CUT.add(c, "Body", c.t(SKIN, 0.35, 0.95), body(), kit.flat(FLESH, 0.8))
    for i, (a, b, length) in enumerate(GREENS):
        p0 = O + AX * 0.06 + Vector((0, 1, 0)) * (a * 0.5) + UPV * (b * 0.5)
        p1 = O - AX * length + Vector((0, 1, 0)) * (a * 2.2) + UPV * (b * 2.2)
        CUT.keep(c, f"Stalk{i + 1}", c.t(STALK, 0.3, 0.9), v1.rod(tuple(p0), tuple(p1), 0.040, sides=8), piece=5)
    for i, (turn, rise) in enumerate(FRONDS):
        CUT.keep(c, f"Frond{i + 1}", c.t(FROND, 0.3, 0.9), frond(turn, rise), piece=5)
    return c.done()


def local(P):
    """Each point's distance along the carrot from the crown, its distance from the middle line, its angle round it."""
    Q = P - np.array(O)
    d = Q @ np.array(AX)
    R = Q - d[:, None] * np.array(AX)[None, :]
    R[:, 1] -= _sway(d)
    return d, np.linalg.norm(R, axis=1), np.arctan2(R @ np.array(UPV), R[:, 1])


def skin(P, N):
    d, rho, ang = local(P)
    orange = np.array([0.97, 0.47, 0.07])
    col = np.tile(orange, (len(P), 1)) * (0.93 + 0.14 * jp.noise(P * np.array([0.35, 1, 1]), 0.07, 4))[:, None]
    crown = np.clip((0.14 - d) / 0.12, 0, 1)                                             # the shoulder that stood out of the soil: duller, greener
    col = col * (1 - 0.55 * crown[:, None]) + np.array([0.62, 0.48, 0.14]) * (0.55 * crown)[:, None]
    top = np.clip((0.035 - d) / 0.03, 0, 1) * np.clip(1 - rho / 0.15, 0, 1)
    col = col * (1 - 0.6 * top[:, None]) + np.array([0.40, 0.42, 0.14]) * (0.6 * top)[:, None]
    groove = np.zeros(len(P))                                                             # the rings a root grows: short darker lines part of the way round
    for at, phase in GROOVES:
        part = np.clip(np.cos(ang - phase) * 1.4 + 0.5, 0, 1)
        groove = np.maximum(groove, np.exp(-((d - at - 0.012 * np.sin(ang * 2 + phase)) / 0.011) ** 2) * part)
    col = col * (1 - 0.30 * groove[:, None]) + np.array([0.62, 0.24, 0.03]) * (0.16 * groove)[:, None]
    tip = np.clip((d - 1.84) / 0.14, 0, 1)                                                # the thin root end
    col = col * (1 - 0.5 * tip[:, None]) + np.array([0.72, 0.40, 0.10]) * (0.5 * tip)[:, None]
    under = np.clip(-np.sin(ang) - 0.25, 0, 1)
    col = col * (1 - 0.20 * under[:, None]) + np.array([0.80, 0.30, 0.04]) * (0.12 * under)[:, None]
    L = np.array([-0.42, -0.50, 0.76])
    lit = np.clip(N @ (L / np.linalg.norm(L)), 0, 1)
    col = col + (0.08 * lit ** 3 + 0.10 * lit ** 14)[:, None]
    return np.clip(col, 0, 1)


def inside(P):
    """The carrot cut open, at any points P inside it."""
    d, rho, ang = local(P)
    depth = CUT.depth(P)
    q = rho / np.maximum(rho + depth, 1e-6)                                               # 0 on the middle line, 1 at the skin
    outer = np.array([0.98, 0.50, 0.08]) * (0.96 + 0.08 * (jp.noise(P, 0.04, 3) - 0.5))[:, None]
    rays = 0.5 + 0.5 * np.cos(ang * 16 + 6 * jp.noise(P, 0.08, 7))                        # faint rays from the core outwards
    col = outer * (1 - 0.07 * rays * np.clip((q - 0.45) / 0.2, 0, 1))[:, None]
    core = np.clip((0.44 - q) / 0.04, 0, 1)                                               # the core: paler and yellower
    star = 0.5 + 0.5 * np.cos(ang * 7 + 1.0)
    tone = np.array([1.0, 0.68, 0.20])[None, :] * (1 - 0.06 * star * np.clip(q / 0.3, 0, 1))[:, None]
    col = col * (1 - core[:, None]) + tone * core[:, None]
    line = np.exp(-((q - 0.46) / 0.035) ** 2)                                             # the line round the core
    col = col * (1 - 0.30 * line[:, None]) + np.array([1.0, 0.80, 0.36]) * (0.30 * line)[:, None]
    heart = np.clip(1 - q / 0.10, 0, 1)
    col = col * (1 - 0.35 * heart[:, None]) + np.array([1.0, 0.82, 0.40]) * (0.35 * heart)[:, None]
    rind = np.clip((0.016 - depth) / 0.005, 0, 1)                                         # the skin, seen edge on
    col = col * (1 - rind[:, None]) + np.array([0.84, 0.34, 0.04]) * rind[:, None]
    return np.clip(col, 0, 1)


def paint(p, c):
    body_ = H.part(p, "W_Body", "P?_Body")
    cuts = H.part(p, "P?_Cut")
    stalks = H.part(p, "W_Stalk?", "P?_Stalk?")
    fronds = H.part(p, "W_Frond?", "P?_Frond?")
    p.colour[body_] = skin(p.P[body_], p.N[body_])
    p.colour[cuts] = inside(p.P[cuts])
    if stalks.any():                                                                      # the stubs: paler where they were cut, darker at the crown
        d = (p.P[stalks] - np.array(O)) @ np.array(AX)
        end = np.clip((-d - 0.2) / 0.08, 0, 1)
        p.colour[stalks] = p.colour[stalks] * (1 - 0.3 * end[:, None]) + np.array([0.74, 0.88, 0.46]) * (0.3 * end)[:, None]
    p.light(amount=0.16, mask=body_ | stalks | fronds)
    p.occlude(0.45, mask=stalks | fronds)
    p.light(amount=0.06, mask=cuts)
