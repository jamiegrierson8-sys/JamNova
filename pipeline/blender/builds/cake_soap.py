"""Real or Cake: the soap. A lilac bar of soap, pillow-edged, a daisy pressed into the panel on its
top and a few bubbles of lather at one corner; and the two halves a knife makes of it: pale lemon
sponge in three layers, a band of blueberry jam and a band of cream, under lilac fondant.

One cuttable, made as the foods are (`cut_v1`): one solid lofted up z, cut once across its length.
The bubbles sit clear of the knife and go whole with P2. The painted inside is `cake_mug.cake`.
"""
import math
import sys

import numpy as np

import cut_v1 as cut
import food_shapes as S
import props_v1 as H
from props_v1 import UP, jp, kit, lathe
from cake_mug import cake

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "cakes", "cake-soap-v1", "CAKESOAP", 0.44
TEXTURE, PAINT = 512, 1024
BAR, SPONGE, JAM, FOAM = H.X[0], H.X[1], H.X[2], H.X[3]
CUT = cut.Cut(cut.slabs((0, 0, 0), (1, 0, 0), [0.001]))
MOVING = CUT.moving(size=1.1, gap=0.8)
WEIGHTS = {"P?_Cut": 1.6}
INFO = dict(name="Soap (real or cake)", category="real or cake, choppable", cut=CUT.info(),
            notes="CAKESOAP is the whole bar (the real object and the uncut cake alike); CAKESOAP_P1, _P2 are its halves, in place. P2 carries the bubbles. Inside: lemon sponge, blueberry jam, cream.")
VIEWS = [("whole and halves", (-0.5, -1.3, 0.8)), ("from the right", (1.2, -0.9, 0.7)), ("from above", (0.0, -0.4, 1.6))]
L, W, T = 1.12, 0.70, 0.34
LILAC, PALE, DEEP = np.array([0.70, 0.56, 0.92]), np.array([0.86, 0.78, 0.99]), np.array([0.50, 0.36, 0.78])
QUARTER = [(0.085 * (1 - math.sin(math.radians(a))), 0.12 * (1 - math.cos(math.radians(a)))) for a in (0, 22.5, 45, 67.5, 90)]
EDGE = QUARTER + [(s, T - z) for s, z in reversed(QUARTER)]                  # (set in, z): the pillow edge
PANEL = (0.17, 0.022)                                                        # the sunk panel: set in from the edge, and how deep
BUBBLES = [(0.40, -0.19, 0.325, 0.075), (0.30, -0.25, 0.315, 0.05), (0.455, -0.10, 0.31, 0.045), (0.36, -0.10, 0.32, 0.035)]
BANDS = [(0.100, (1.0, 0.92, 0.56), "sponge"), (0.136, (0.40, 0.16, 0.62), "fill"), (0.200, (1.0, 0.92, 0.56), "sponge"),
         (0.236, (1.0, 0.97, 0.92), "fill"), (9.0, (1.0, 0.92, 0.56), "sponge")]


def make():
    CUT.trees = []
    c = H.Asset(MOD)
    ring = lambda s: kit.rrect(0, 0, L - 2 * s, W - 2 * s, max(0.17 - s, 0.02), 4)
    sections = [(ring(s), z) for s, z in EDGE] + [(ring(PANEL[0]), T), (ring(PANEL[0] + 0.012), T - PANEL[1])]
    bar = kit.loft(UP, sections, soft=True)
    inner = lambda v: abs(v.co.x) < L / 2 - PANEL[0] + 1e-5 and abs(v.co.y) < W / 2 - PANEL[0] + 1e-5 and v.co.z > T - PANEL[1] - 1e-5
    kit.crease(bar, lambda e: inner(e.verts[0]) and inner(e.verts[1]) and abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-6)   # only the panel is crisp
    CUT.add(c, "Body", c.t(BAR, 0.3, 0.95), bar, kit.flat(SPONGE, 0.7))
    for i, (x, y, z, r) in enumerate(BUBBLES):
        prof = [(r * math.sin(math.radians(a)), z - 0.02 + 0.9 * r * (1 - math.cos(math.radians(a)))) for a in (30, 60, 90, 120, 150)] + [(0.0, z - 0.02 + 1.8 * r)]
        CUT.keep(c, "Bubble%d" % i, c.t(FOAM, 0.4, 0.95), lathe(UP, x, y, prof, sides=8, soft=True), piece=2)
    return c.done()


def skin(P, N):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    col = np.tile(LILAC, (len(P), 1)) * (0.97 + 0.06 * jp.noise(P, 0.25, 3))[:, None]
    col = S.mix(col, DEEP, 0.55 * S.smooth(0.16, 0.0, z))                                   # deeper underneath
    col = S.mix(col, PALE, 0.5 * S.smooth(0.22, 0.34, z) * S.smooth(0.05, 0.6, N[:, 2]))                 # the rounded shoulder catches the light
    panel = (N[:, 2] > 0.7) & (z < T - PANEL[1] + 0.004)
    if panel.any():
        px, py = x[panel], y[panel]
        pc = np.tile(LILAC * 0.94, (len(px), 1))
        r, th = np.hypot(px, py), np.arctan2(py, px)
        petal = 0.060 + 0.085 * np.abs(np.cos(th * 4.0)) ** 0.7                             # a daisy of eight petals, pressed in
        d = r - petal
        pc = S.mix(pc, DEEP, 0.75 * S.smooth(0.012, 0.0, np.abs(d)) )
        pc = S.mix(pc, PALE, 0.9 * S.smooth(0.0, -0.014, d) * (r > 0.05))
        pc = S.mix(pc, DEEP, 0.8 * S.smooth(0.052, 0.046, r) * S.smooth(0.032, 0.038, r))
        pc = S.mix(pc, PALE, S.smooth(0.036, 0.030, r))
        for sx in (-1, 1):                                                                  # a short rule either side
            bar = S.smooth(0.011, 0.007, np.abs(py)) * S.smooth(0.07, 0.065, np.abs(px - sx * 0.30))
            pc = S.mix(pc, DEEP, 0.7 * bar)
        col[panel] = pc
    wall = (z > T - PANEL[1] - 0.002) & (z < T - 0.001) & (np.abs(N[:, 2]) < 0.7) & (np.abs(x) < L / 2 - 0.15) & (np.abs(y) < W / 2 - 0.15)
    col = np.where(wall[:, None], DEEP * 0.92, col)                                         # the panel's wall, in shadow
    return S.sheen(col, N, broad=0.12, spot=0.22, tight=0.95)


def inside(P):
    return cake(P, CUT.depth(P), BANDS, LILAC * 0.97, skin_t=0.024, coat_t=0.013, crumb=(1.0, 0.92, 0.56))


def paint(p, c):
    body = H.part(p, "W_Body", "P?_Body")
    foam = H.part(p, "W_Bubble*", "P?_Bubble*")
    cuts = H.part(p, "P?_Cut")
    p.colour[body] = skin(p.P[body], p.N[body])
    if foam.any():
        N = p.N[foam]
        col = np.tile(np.array([0.90, 0.95, 1.0]), (int(foam.sum()), 1))
        col = S.mix(col, (0.66, 0.74, 0.98), 0.8 * S.smooth(0.55, -0.2, N[:, 2]))           # a bubble: blue-violet below, clear above
        col = S.mix(col, (0.98, 0.80, 0.96), 0.5 * S.smooth(0.3, 0.9, N[:, 0]))             # and a little of the rainbow on one side
        p.colour[foam] = S.sheen(col, N, broad=0.0, spot=0.9, tight=0.93)
    p.colour[cuts] = inside(p.P[cuts])
    p.light(amount=0.13, mask=body)
    p.occlude(0.40, mask=body | foam)
    p.light(amount=0.05, mask=cuts)
