"""The strawberry (C77, a cuttable food): a fat strawberry lying on its side, tip to the left,
with its green crown and stalk, and the five slices a knife makes of it.

Four lengthwise cuts (the planes lie across y), so every slice is the heart shape a strawberry
is known by: red at the skin, paling to a white heart with a pale core, veins running out to the
seeds. The crown is cut with the fruit; the stalk goes with the middle slice (P3). P1 is the
slice nearest the player. See `cut_v1`. 0.95 studs long with its stalk, 0.72 across.
Its character: the pale, not quite ripe shoulder under the crown.
"""
import math
import sys

import bmesh
import numpy as np

import cut_v1 as cut
import food_shapes as S
import props_v1 as H
from props_v1 import jp, kit, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "foods", "food-strawberry-v1", "FOODSTRAWBERRY", 0.76
TEXTURE, PAINT = 512, 1024
RED, FLESH, LEAF = H.X[0], H.X[1], H.X[2]
AT = [-0.2, -0.07, 0.071, 0.201]          # not mirror images: cut_v1 takes planes at +d and -d for one plane
CUT = cut.Cut(cut.slabs((0, 0, 0), (0, 1, 0), AT))
MOVING = CUT.moving(size=1.0, gap=1.25, first=1.6)
WEIGHTS = {"P?_Cut": 1.3}
INFO = dict(name="Strawberry", category="food, choppable", cut=CUT.info(),
            notes="FOODSTRAWBERRY is the whole strawberry; FOODSTRAWBERRY_P1..P5 are its lengthwise slices, in place, in order along y (P1 nearest the player). P3 carries the stalk.")
VIEWS = [("whole and slices", (-0.5, -1.3, 0.7)), ("from the right", (1.2, -0.9, 0.6)), ("from above", (0.0, -0.5, 1.6))]
ZC = 0.36
PROFILE = [(-0.45, 0.0), (-0.435, 0.05), (-0.37, 0.115), (-0.26, 0.19), (-0.12, 0.265), (0.03, 0.325), (0.16, 0.355), (0.26, 0.355), (0.33, 0.32),
           (0.37, 0.23), (0.385, 0.11), (0.38, 0.0)]
LEAVES = 6


def crown():
    """The green crown: a six-pointed star lying over the shoulder, its points curling away. One closed
    solid, so the knife can go through it. Its under side follows the fruit a hair above it everywhere:
    where both are cut, a crown let into the fruit would put two cut faces in one plane."""
    bm = bmesh.new()
    w = 2 * math.pi / LEAVES
    T = 0.034

    def pair(r, a, x):
        return (bm.verts.new((x, r * math.cos(a), ZC + r * math.sin(a))), bm.verts.new((x + T, r * 0.98 * math.cos(a), ZC + r * 0.98 * math.sin(a))))

    centre = (bm.verts.new((0.391, 0.0, ZC)), bm.verts.new((0.43, 0.0, ZC)))
    leaves = []
    for k in range(LEAVES):
        a = w * (k + 0.5)
        leaves.append(dict(A=pair(0.115, a - w * 0.5, 0.392), B=pair(0.115, a, 0.392), ML=pair(0.275, a - w * 0.22, 0.372), MR=pair(0.275, a + w * 0.22, 0.372),
                           T=pair(0.41, a, 0.315)))
    for k, lf in enumerate(leaves):
        C = leaves[(k + 1) % LEAVES]["A"]
        A, B, ML, MR, TP = lf["A"], lf["B"], lf["ML"], lf["MR"], lf["T"]
        for side in (0, 1):                                              # the under side, then the upper
            for tri in ((centre, A, B), (centre, B, C), (A, ML, B), (B, ML, MR), (ML, TP, MR), (B, MR, C)):
                bm.faces.new([v[side] for v in tri])
        for p, q in ((A, ML), (ML, TP), (TP, MR), (MR, C)):              # the edge all round
            bm.faces.new((p[0], q[0], q[1], p[1]))
    for f in bm.faces:
        f.smooth = True
    return kit.solid(bm)


def make():
    CUT.trees = []
    c = H.Asset(MOD)
    CUT.add(c, "Body", c.t(RED, 0.35, 0.95), S.turned_x(PROFILE, 24, ZC), kit.flat(FLESH, 0.8))
    CUT.add(c, "Crown", c.t(LEAF, 0.3, 0.9), crown(), kit.flat(LEAF, 0.6))
    CUT.keep(c, "Stalk", c.t(LEAF, 0.3, 0.9), v1.rod((0.41, 0.0, ZC), (0.50, 0.0, ZC + 0.045), 0.032, sides=7), piece=3)
    return c.done()


def polar(P):
    x, y, z = P[:, 0], P[:, 1], P[:, 2] - ZC
    return x, np.hypot(y, z), np.arctan2(z, y)


def skin(P, N):
    x, r, th = polar(P)
    col = np.tile(np.array([0.90, 0.05, 0.10]), (len(P), 1))
    col = S.mix(col, (0.72, 0.02, 0.08), 0.6 * S.smooth(0.0, -0.45, x))                                   # deepest red at the tip
    pale = S.smooth(0.16, 0.36, x) * (0.55 + 0.45 * np.cos(th - 1.9))                                      # the pale shoulder, mostly on one side
    col = S.mix(col, (0.98, 0.62, 0.42), 0.75 * pale)
    col = S.mix(col, (0.97, 0.84, 0.62), 0.6 * S.smooth(0.30, 0.38, x) * (0.5 + 0.5 * np.cos(th - 1.9)))
    dx = 0.082                                                                                              # the seeds: staggered rows, each in its dimple
    row = np.round((x + 0.40) / dx)
    xi = row * dx - 0.40
    ri = np.maximum(S.radius(PROFILE, xi), 1e-3)
    n = np.maximum(3, np.round(2 * math.pi * ri / 0.105))
    off = (row % 2) * 0.5
    k = np.round(th / (2 * math.pi) * n - off)
    arc = (th - (k + off) * 2 * math.pi / n) * r
    d = np.hypot(arc, (x - xi) * 1.25)
    ok = (xi > -0.42) & (xi < 0.33)
    col = S.mix(col, (0.56, 0.01, 0.06), 0.75 * S.smooth(0.036, 0.016, d) * ok)
    seed = S.smooth(0.017, 0.010, np.hypot(arc * 1.5, (x - xi) * 1.25)) * ok
    col = S.mix(col, (0.98, 0.84, 0.34), seed)
    return S.sheen(col, N, broad=0.16, spot=0.34, tight=0.962)


def leaf(P, N=None):
    x, r, th = polar(P)
    col = np.tile(np.array([0.20, 0.56, 0.16]), (len(P), 1))
    a = ((th / (2 * math.pi) * LEAVES) % 1.0) - 0.5                                                         # across each leaf
    col = S.mix(col, (0.52, 0.80, 0.30), 0.6 * np.exp(-(a / 0.07) ** 2) * S.smooth(0.08, 0.2, r))           # midribs
    col = S.mix(col, (0.12, 0.42, 0.12), 0.5 * S.smooth(0.20, 0.42, r))
    col = S.mix(col, (0.40, 0.70, 0.24), 0.5 * S.smooth(0.14, 0.04, r))
    return col


def inside(P):
    x, r, th = polar(P)
    depth = CUT.depth(P)
    local = S.radius(PROFILE, x)
    green = ((x > 0.355) & (r > local + 0.003)) | (x > 0.388)                                               # the crown's cut faces
    col = np.tile(np.array([0.93, 0.10, 0.14]), (len(P), 1))
    col = S.mix(col, (0.99, 0.42, 0.42), S.smooth(0.045, 0.11, depth))                                      # paling inwards
    col = S.mix(col, (1.0, 0.80, 0.78), S.smooth(0.10, 0.19, depth))
    s = (x * 1.0 - r * 0.75)                                                                                # veins: cones opening towards the crown, out to the seeds
    vein = np.exp(-((((s / 0.088) % 1.0) - 0.5) / 0.10) ** 2) * S.smooth(0.035, 0.075, depth) * S.smooth(0.20, 0.10, depth)
    col = S.mix(col, (1.0, 0.90, 0.88), 0.30 * vein)
    core = S.smooth(1.0, 0.6, r / np.maximum(0.30 * local, 1e-3)) * S.smooth(-0.36, -0.2, x)                # the pale core
    col = S.mix(col, (1.0, 0.95, 0.92), 0.9 * core)
    col = S.mix(col, (0.98, 0.66, 0.66), 0.6 * S.smooth(0.022, 0.006, r) * S.smooth(-0.30, -0.1, x) * S.smooth(0.33, 0.2, x))   # the fine hollow down the middle
    col = S.mix(col, (0.82, 0.03, 0.09), S.smooth(0.018, 0.008, depth))                                     # the skin, seen edge on
    col = np.where(green[:, None], leaf(P) * np.array([1.15, 1.12, 1.0]), col)
    return np.clip(col, 0, 1)


def paint(p, c):
    body = H.part(p, "W_Body", "P?_Body")
    cuts = H.part(p, "P?_Cut")
    green = H.part(p, "W_Crown", "P?_Crown")
    stalk = H.part(p, "W_Stalk", "P?_Stalk")
    p.colour[body] = skin(p.P[body], p.N[body])
    p.colour[cuts] = inside(p.P[cuts])
    p.colour[green] = leaf(p.P[green])
    if stalk.any():
        p.colour[stalk] = np.array([0.36, 0.60, 0.20])
    p.light(amount=0.16, mask=body | green | stalk)
    p.occlude(0.40, mask=green | stalk)
    p.occlude(0.30, mask=body)
    p.light(amount=0.06, mask=cuts)
