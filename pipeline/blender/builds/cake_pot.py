"""Real or Cake: the plant pot. A terracotta pot with a zigzag painted round it, dark soil, a round
cactus with a pink flower and a pup beside it; and the two halves a knife makes of it, cactus and
all: pistachio sponge with bands of raspberry jam and cream, under terracotta and green fondant.

One cuttable, made as the foods are (`cut_v1`): pot, soil and cactus are ONE turned solid, so the
knife goes through the cactus too. The pup (at -x) goes whole with P1 and the flower (at +x) with
P2. The painted inside is `cake_mug.cake`.
"""
import math
import sys

import numpy as np

import cut_v1 as cut
import food_shapes as S
import props_v1 as H
from props_v1 import UP, Frame, jp, kit, lathe
from cake_mug import cake

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "cakes", "cake-pot-v1", "CAKEPOT", 1.31
TEXTURE, PAINT = 512, 1024
CLAY, SPONGE, PLANT, BLOOM = H.X[0], H.X[1], H.X[2], H.X[3]
CUT = cut.Cut(cut.slabs((0, 0, 0), (1, 0, 0), [0.0]))
MOVING = CUT.moving(size=1.1, gap=0.9)
WEIGHTS = {"P?_Cut": 1.3}
INFO = dict(name="Plant pot (real or cake)", category="real or cake, choppable", cut=CUT.info(),
            notes="CAKEPOT is the whole pot and cactus (the real object and the uncut cake alike); CAKEPOT_P1, _P2 are its halves, in place. P1 carries the pup, P2 the flower. Inside: pistachio sponge, raspberry jam, cream.")
VIEWS = [("whole and halves", (-0.5, -1.3, 0.7)), ("from the right", (1.2, -0.9, 0.6)), ("from above", (0.0, -0.5, 1.6))]
SOIL = 0.70
PROFILE = [(0.0, 0.0), (0.33, 0.0), (0.355, 0.025), (0.455, 0.55), (0.54, 0.565), (0.555, 0.59), (0.555, 0.725), (0.535, 0.755), (0.495, 0.755),
           (0.475, 0.735), (0.47, SOIL - 0.005), (0.30, SOIL + 0.005), (0.262, SOIL), (0.285, 0.76), (0.315, 0.86), (0.325, 0.97), (0.315, 1.08),
           (0.28, 1.17), (0.22, 1.24), (0.14, 1.285), (0.06, 1.305), (0.0, 1.31)]
PUP = (-0.33, -0.19)
FLOWER, FLOWER_N = (0.13, -0.08, 1.275), (0.36, -0.22, 0.90)
TERRA, GREEN, EARTH = np.array([0.83, 0.42, 0.23]), np.array([0.27, 0.62, 0.25]), np.array([0.21, 0.12, 0.08])
PIST, RASP, WHITE = (0.70, 0.80, 0.42), (0.86, 0.10, 0.32), (1.0, 0.97, 0.90)
BANDS = [(0.20, PIST, "sponge"), (0.245, RASP, "fill"), (0.295, WHITE, "fill"), (0.455, PIST, "sponge"), (0.50, RASP, "fill"),
         (0.93, PIST, "sponge"), (0.975, RASP, "fill"), (9.0, PIST, "sponge")]


def make():
    CUT.trees = []
    c = H.Asset(MOD)
    body = lathe(UP, 0, 0, PROFILE, sides=20, soft=True)
    hard = lambda z: z < 0.01 or 0.54 < z < 0.60 or SOIL - 0.006 < z < SOIL - 0.004 or abs(z - SOIL) < 1e-5
    kit.crease(body, lambda e: abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-6 and hard(e.verts[0].co.z))
    CUT.add(c, "Body", c.t(CLAY, 0.3, 0.95), body, kit.flat(SPONGE, 0.7))
    pup = lathe(UP, PUP[0], PUP[1], [(0.07, 0.67), (0.095, 0.74), (0.09, 0.815), (0.06, 0.87), (0.0, 0.892)], sides=8, soft=True)
    CUT.keep(c, "Pup", c.t(PLANT, 0.3, 0.95), pup, piece=1)
    fr = Frame(FLOWER, FLOWER_N, up=(0, 1, 0))
    bloom = lathe(fr, 0, 0, [(0.0, -0.035), (0.035, 0.0), (0.092, 0.040), (0.082, 0.056), (0.032, 0.030), (0.0, 0.036)], sides=8)
    CUT.keep(c, "Flower", c.t(BLOOM, 0.3, 0.95), bloom, piece=2)
    return c.done()


def cactus(P, N, cx, cy, ribs, z0, step):
    """A cactus's skin round an upright axis at cx, cy: ribs, and a tuft of pale spines every `step` up each rib."""
    x, y, z = P[:, 0] - cx, P[:, 1] - cy, P[:, 2]
    r, ang = np.hypot(x, y), np.arctan2(y, x)
    ph = np.cos(ang * ribs)
    col = S.mix(np.tile(GREEN, (len(P), 1)), (0.10, 0.36, 0.20), S.smooth(0.1, -0.9, ph))            # the grooves between the ribs
    col = S.mix(col, (0.48, 0.78, 0.30), 0.6 * S.smooth(0.55, 1.0, ph))                              # their crests
    col = col * (0.88 + 0.14 * np.clip((z - z0) / 0.5, 0, 1))[:, None]
    arc = ((ang / (2 * math.pi) * ribs + 0.5) % 1.0 - 0.5) * 2 * math.pi * r / ribs
    up = ((z - z0) / step + 0.5) % 1.0 - 0.5
    d = np.hypot(arc, up * step)
    col = S.mix(col, (1.0, 0.96, 0.74), S.smooth(0.022, 0.014, d) * (r > 0.03))
    col = S.mix(col, (0.86, 0.62, 0.30), S.smooth(0.009, 0.005, d) * (r > 0.03))
    return S.sheen(col, N, broad=0.10, spot=0.0)


def skin(P, N):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    r, ang = np.hypot(x, y), np.arctan2(y, x)
    col = np.tile(TERRA, (len(P), 1)) * (0.93 + 0.14 * jp.noise(P, 0.16, 3))[:, None]
    col = S.mix(col, (0.62, 0.27, 0.15), 0.55 * S.smooth(0.30, 0.0, z))                              # damp and darker towards the foot
    tri = np.abs(((ang / (2 * math.pi) * 9.0) % 1.0) - 0.5) * 2                                      # a zigzag in cream slip, a dot in every bay
    zz = 0.20 + 0.20 * tri
    cream = np.array([0.98, 0.92, 0.78])
    body = (z < 0.555) & (r > 0.30)
    col = S.mix(col, cream, S.smooth(0.022, 0.016, np.abs(z - zz)) * body)
    arc = (((ang / (2 * math.pi) * 9.0 + 0.5) % 1.0) - 0.5) * 2 * math.pi * r / 9.0
    col = S.mix(col, cream, S.smooth(0.030, 0.024, np.hypot(arc, z - 0.445)) * body)
    arc2 = (((ang / (2 * math.pi) * 9.0) % 1.0) - 0.5) * 2 * math.pi * r / 9.0
    col = S.mix(col, cream, S.smooth(0.026, 0.020, np.hypot(arc2, z - 0.165)) * body)
    collar = z > 0.56
    col = S.mix(col, (0.92, 0.52, 0.30), 0.6 * collar)                                               # the collar: lighter, a line of slip under its lip
    col = S.mix(col, cream, S.smooth(0.012, 0.008, np.abs(z - 0.615)) * collar * (r > 0.54))
    col = S.mix(col, (0.55, 0.24, 0.13), 0.7 * ((r < 0.50) & (z > SOIL) & (z < 0.75) & (N[:, 2] < 0.7)))   # inside the collar
    earth = (r < 0.478) & (z < SOIL + 0.012) & (z > SOIL - 0.012) & (N[:, 2] > 0.5)
    soil = np.tile(EARTH, (len(P), 1)) * (0.75 + 0.6 * jp.noise(P, 0.035, 5))[:, None]
    grit = jp.noise(P, 0.022, 9)
    soil = S.mix(soil, (0.86, 0.80, 0.68), S.smooth(0.80, 0.84, grit))                               # a few white grits
    soil = S.mix(soil, (0.40, 0.25, 0.14), S.smooth(0.22, 0.16, grit))
    col = np.where(earth[:, None], soil, col)
    plant = ((z > SOIL + 0.001) & (r < 0.262 + (z - SOIL) * 0.5 + 0.004) | (z > 0.80)) & ~earth & (r < 0.34)
    if plant.any():
        col[plant] = cactus(P[plant], N[plant], 0.0, 0.0, 10, SOIL, 0.105)
    return col


def inside(P):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    r = np.hypot(x, y)
    icing = np.tile(TERRA * 0.97, (len(P), 1))
    icing = np.where(((z > SOIL - 0.04) & (r < 0.47))[:, None], EARTH * 1.1, icing)
    icing = np.where(((z > SOIL + 0.02 - np.clip(0.30 - r, 0, 0.05)) & (r < 0.34))[:, None], GREEN * 0.92, icing)
    return cake(P, CUT.depth(P), BANDS, icing, skin_t=0.026, coat_t=0.013, crumb=PIST)


def paint(p, c):
    body = H.part(p, "W_Body", "P?_Body")
    pup = H.part(p, "W_Pup", "P?_Pup")
    bloom = H.part(p, "W_Flower", "P?_Flower")
    cuts = H.part(p, "P?_Cut")
    p.colour[body] = skin(p.P[body], p.N[body])
    if pup.any():
        p.colour[pup] = cactus(p.P[pup], p.N[pup], PUP[0], PUP[1], 7, SOIL, 0.06)
    if bloom.any():
        o, n = np.array(FLOWER), np.array(FLOWER_N) / np.linalg.norm(FLOWER_N)
        v = p.P[bloom] - o
        h = v @ n
        q = v - h[:, None] * n[None, :]
        r = np.linalg.norm(q, axis=1)
        e1 = np.cross(n, [0.0, 1.0, 0.0])
        e1 /= np.linalg.norm(e1)
        th = np.arctan2(q @ np.cross(n, e1), q @ e1)
        col = S.mix(np.tile(np.array([1.0, 0.36, 0.62]), (len(v), 1)), (1.0, 0.72, 0.84), S.smooth(0.03, 0.095, r))   # petals: paler to the tip
        col = S.mix(col, (0.80, 0.16, 0.44), 0.6 * S.smooth(0.80, 1.0, np.abs(np.cos(th * 4.0))) * (r > 0.035))       # the gaps between them
        col = S.mix(col, (1.0, 0.84, 0.20), S.smooth(0.034, 0.028, r) * (h > 0.02))                                   # the yellow eye
        p.colour[bloom] = col
    p.colour[cuts] = inside(p.P[cuts])
    p.light(amount=0.14, mask=body | pup | bloom)
    p.occlude(0.42, mask=body | pup | bloom)
    p.light(amount=0.05, mask=cuts)
