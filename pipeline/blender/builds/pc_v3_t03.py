"""Tier 3, the budget gaming PC (after the user's third picture).

The first machine built to be looked at: a black tower with a faceted prow, a window, and one colour
of light. In order of importance: the prow, cut in facets, with its red lines running down either
side of a honeycomb mesh that glows from the fans behind it; the window, held by four thumbscrews,
with the red ring fan and the red memory in it; then the cooler, the card and its red and black cables.

The red lines, the fan's ring and the card's flash leave as NeonA, the window's pane as Glass. The
mesh, the boards, the roof's slots and both closed sides are pictures.
"""
import numpy as np

import pc_tiers_v3 as K
import pc_v3_parts as P
from pc_tiers_v3 import FA, FF, FK, FX, UP, band, box, cutrect, kit, prism, rect, ring, slab, slab_cut

N = 3
GLOW, SLEEVE, FOOT = K.X[0], K.X[1], K.X[2]
X0, X1, XP = -1.50, 1.50, 0.93                            # the back, the prow's face, where the prow begins
Y0, Y1, YP = -0.80, 0.80, 0.83                            # the case's sides; the prow stands a little wider
Z_BASE, Z_ROOF, Z_TOP, Z_PROW = 0.50, 2.74, 2.96, 3.00
IN = 0.03                                                 # the walls stand this far inside the roof and the base
F = -Y0 - IN                                              # the window frame's face (a depth in FA)
TRAY = 0.50                                               # the board's wall (y)
BACK = X0 + 0.18                                          # the back wall's inner face
WIN = (-0.265, 1.62, 2.19, 2.04)                          # the window: x, z, width, height

NEON = {"A": (255, 40, 40)}                               # the colour of its Neon mesh in Roblox
WEIGHTS = {"FanDisc": 1.5, "Board": 1.2, "Mesh": 1.6, "Vent*": 1.2, "Feet": 0.6, "Lit_Ram": 1.3}

# the prow's side profile, and the planes that cut its facets: the upright corners, then the shoulders and the chin
PROW = [(XP, 0.14), (1.28, 0.14), (X1, 0.62), (X1, 2.38), (1.26, Z_PROW), (XP, Z_PROW)]
FACETS = [((1, s, 0), 1.50) for s in (1, -1)] + [((1.0, s, 0.9), 2.72) for s in (1, -1)] + [((1.0, s, -0.9), 1.02) for s in (1, -1)]
MESH = [(-0.40, 2.28), (0.40, 2.28), (0.40, 1.42), (0.20, 0.76), (-0.20, 0.76), (-0.40, 1.42)]
LINE = [(-0.52, 2.28), (-0.52, 1.40), (-0.31, 0.72)]
# the prow's brow, the slope above its face, as a drawing plane of its own: the lines carry on up it, closing in
_T = (PROW[4][0] - PROW[3][0], PROW[4][1] - PROW[3][1])
_L = (_T[0] ** 2 + _T[1] ** 2) ** 0.5
BROW = K.Frame((0, 0, 0), (_T[1] / _L, 0, -_T[0] / _L), up=(_T[0] / _L, 0, _T[1] / _L))
BROW_D = (PROW[3][0] * _T[1] - PROW[3][1] * _T[0]) / _L       # the brow's depth in that plane
BROW_U = (PROW[3][0] * _T[0] + PROW[3][1] * _T[1]) / _L       # and where it begins, measured up it
BROW_LINE = [(-0.52, 0.09), (-0.36, 0.57)]


def pc():
    c = K.PC(N, Z_PROW)
    add = c.add
    P_SHELL, P_PROW, P_BLACK = c.t(K.GRAPHITE, 0.0, 0.32), c.t(K.GRAPHITE, 0.02, 0.40), c.t(K.BLACK, 0.40, 0.85)
    P_STEEL, P_RED, P_SCREW = c.t(K.STEEL, 0.35, 0.85), kit.flat(GLOW, 0.75), c.t(K.GUNMETAL, 0.30, 0.85)

    # the prow: a block cut in facets, the mesh let into its face between two lines of light
    prow = c.body("Prow", slab_cut(PROW, -YP, YP, 0.025, FACETS), P_PROW)
    prow.seat("Mesh", FX, X1, K.ccw(MESH), kit.flat(K.DARK, 0.8), depth=0.04, proud=-0.012)
    c.picture("lit", "Mesh", FX, 0.0, 1.52, 0.80, 1.52, "mesh", depth=X1 - 0.012)
    for sign in (1, -1):
        pts = [(sign * y, z) for y, z in LINE][::sign]
        prow.pocket(FX, X1, band(pts, 0.11), 0.035)
        add("NeonA", P_RED, prism(FX, band(pts, 0.06), X1 - 0.025, X1 + 0.004))
        pts = [(sign * y, BROW_U + u) for y, u in BROW_LINE][::sign]
        prow.pocket(BROW, BROW_D, band(pts, 0.11), 0.035)
        add("NeonA", P_RED, prism(BROW, band(pts, 0.06), BROW_D - 0.025, BROW_D + 0.004))
    for fr, sign in ((FA, 1), (FF, -1)):                                                                            # a raised facet on each flank
        add("Flank", c.t(K.GRAPHITE, 0.10, 0.52), K.bench.plate(fr, K.ccw([(sign * 0.99, 0.66), (sign * 1.23, 0.98), (sign * 1.23, 2.16), (sign * 0.99, 2.48)]), YP - 0.02, YP + 0.028, 0.014))
    add("Button", P_SCREW, K.knob(UP, 1.10, -0.40, Z_PROW - 0.01, 0.075, 0.03, 12))                                 # the power button, and the sockets beside it
    c.picture("colour", "Prow", UP, 1.10, 0.18, 0.13, 0.46, "ports", depth=Z_PROW, tol=0.01, cos=0.9)

    # roof and base, and the red feet
    roof = c.body("Roof", box(X0, XP, Y0, Y1, Z_ROOF, Z_TOP, e=0.03), P_SHELL)
    roof.seat("Vent_Roof", UP, Z_TOP, cutrect(-0.34, 0.0, 1.56, 0.60, 0.06), c.t(K.GRAPHITE, 0.30, 0.70), depth=0.04, proud=-0.012)
    c.picture("colour", "Vent_Roof", UP, -0.34, 0.0, 1.56, 0.60, "vent-roof", depth=Z_TOP - 0.012)
    add("Base", P_SHELL, box(X0, XP, Y0, Y1, 0.16, Z_BASE, e=0.03))
    foot = lambda x, y0, y1: slab([(x - 0.27, 0.19), (x - 0.19, 0.0), (x + 0.19, 0.0), (x + 0.27, 0.19)], y0, y1, e=0.02)   # noqa: E731
    add("Feet", c.t(FOOT, 0.35, 0.95), *[foot(x, y0, y1) for x in (-1.12, 1.02) for y0, y1 in ((-0.79, -0.40), (0.40, 0.79))])

    # the closed walls, and the window: a frame with gussets in its corners, the pane held by four thumbscrews
    za, zb = Z_BASE - 0.02, Z_ROOF + 0.02
    add("Rear", P_SHELL, box(X0 + IN, BACK, -F + 0.12, Y1 - IN, za, zb, e=0.0))
    c.picture("colour", "Rear", FK, -0.06, 1.62, 1.42, 2.28, "rear", depth=-(X0 + IN))
    add("Far", P_SHELL, box(BACK, XP, TRAY, Y1 - IN, za, zb, e=0.0))
    c.picture("colour", "Far", FF, 0.195, 1.62, 2.25, 2.28, "side", depth=Y1 - IN)
    wx, wz, ww, wh = WIN
    fx0 = X0 + IN + 0.012
    add("Frame", P_SHELL, ring(FA, cutrect((fx0 + XP) / 2, (Z_BASE + Z_ROOF) / 2, XP - fx0, Z_ROOF - Z_BASE + 0.02, 0.001), cutrect(wx, wz, ww, wh, 0.18), F - 0.12, F))
    add("Glass", kit.flat(K.DARK, 0.5), K.pane(FA, cutrect(wx, wz, ww + 0.04, wh + 0.04, 0.18), F - 0.04))
    add("Screws", P_SCREW, *[K.thumbscrew(FA, wx + sx * (ww / 2 - 0.03), wz + sz * (wh / 2 - 0.03), F, r=0.07) for sx in (-1, 1) for sz in (-1, 1)])

    # inside: the supply's cover along the floor
    add("Cover", P_BLACK, box(BACK, XP, -F + 0.13, TRAY, za, 0.95, e=0.02))
    c.picture("colour", "Cover", FA, -0.195, 0.775, 2.25, 0.35, "psu", depth=F - 0.13)
    # the board on its wall; the red fan, the cooler and its own fan, two sticks of memory
    d = -TRAY
    P.board(c, FA, -0.275, 1.835, 2.05, 1.73, d)
    top = d + 0.04
    P.fan(c, FA, -0.92, 2.12, top, half=0.38, depth=0.24, pic="fan")
    add("Cooler", c.t(K.STEEL, 0.20, 0.70), prism(FA, cutrect(-0.10, 2.12, 0.62, 0.66, 0.04), top, top + 0.34))
    P.fan(c, FA, -0.10, 2.12, top + 0.34, half=0.33, depth=0.16, pic="fan-cooler", light=None, group="Fan_Cooler")
    P.memory(c, FA, 0.50, 2.12, top, n=2, pitch=0.13, h=0.90, t=0.07, out=0.28)
    # the card across the foot of the board, with one red flash, and its cables down to the supply
    add("Gpu", c.t(K.GRAPHITE, 0.30, 0.72), box(BACK - 0.02, 0.40, -0.12, TRAY - 0.02, 1.16, 1.44, e=0.025))
    c.picture("colour", "Gpu", FA, -0.47, 1.30, 1.74, 0.28, "gpu", depth=0.12, tol=0.02, cos=0.9)
    add("NeonA", P_RED, prism(FA, rect(-0.86, 1.30, 0.46, 0.045), 0.115, 0.138))
    red, black = c.t(SLEEVE, 0.40, 0.90), c.t(K.BLACK, 0.5, 0.95)
    P.bundle(c, "Cables", [red, black], [(0.30, 0.05, 1.30), (0.66, 0.05, 1.30), (0.66, 0.05, 0.93)], 4, 0.06, r=0.031,
             spread=(0, 0, 0), nest=[(0, 0, 1), (1, 0, 1), (1, 0, 0)])
    P.bundle(c, "Cables", [black, red], [(0.78, 0.48, 2.42), (0.78, 0.34, 2.30), (0.78, 0.34, 1.10), (0.78, 0.34, 0.93)], 3, 0.065, r=0.031, spread=(1, 0, 0), radius=0.10)
    return c.done()


def paint(p, c):
    jp = K.jp
    shell = p.part("Roof", "Base", "Rear", "Far", "Frame", "Prow", "Flank")
    prow = p.part("Prow")
    steel = p.part("Screws", "Button", "Cooler")
    feet = p.part("Feet")

    # colour first: the prow's facets each take the light their own way
    p.vary(shell, 0.05, 0.6, warm=0.03)
    slant = prow & (np.abs(p.N).max(axis=-1) < 0.985)
    p.add(slant, (0.72, 0.76, 0.90), 0.10 * jp.smooth(-0.6, 0.8, p.N[..., 2]))
    jp.brushed(p, steel, axis=1, amount=0.06)
    K.jobs(p, c, "colour")

    # light and shadow
    K.shade(p, occlusion=0.70, light=0.22, edge=0.24)
    p.edges(0.018, 0.26, mask=steel, colour=(0.90, 0.93, 1.0))
    jp.gloss(p, feet, (0.5, -0.5, 0.7), power=5.0, amount=0.22)

    # what is lit is painted lit
    lit = K.lit(p)
    p.colour[lit] = p.base[lit]
    K.jobs(p, c, "lit")
    neon = p.part("NeonA")
    p.add(neon, (1.0, 0.86, 0.72), 0.30 * (1.0 - jp.smooth(0.0, 0.03, np.where(np.isfinite(p.edge), p.edge, 1.0))))

    # and its light falls on what is near: freely inside, outside only a halo beside each line
    wall = ~(lit | p.part("Glass", "Mesh", "Vent*"))
    outside = shell | feet
    red = neon | p.part("Lit_Ram") | (p.part("FanDisc") & (p.P[..., 0] < -0.5))
    p.spill(red, (1.0, 0.16, 0.10), radius=0.30, amount=0.42, onto=wall & ~outside, points=800)
    p.spill(red, (1.0, 0.16, 0.10), radius=0.09, amount=0.30, onto=wall & outside, points=800)
    K.glass(p, tint=(0.05, 0.035, 0.04), sky=(1.0, 0.80, 0.78))
