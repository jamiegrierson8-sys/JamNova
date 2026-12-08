"""Tier 6, the industrial armoured PC (after the user's sixth picture).

A strongbox: a near-cube of dark steel with a heavy guard of lighter plate bolted round each of its
eight corners, so its outline is notched where every other PC's is plain. In order of importance: the
eight-sided porthole with the amber fan behind it; the front, a honeycomb and a row of slots both lit
from within, clamped by two bolted straps; then the carrying bar across the top with its orange grip,
and the feet. Amber is its one colour.

The lines of light and the fan's ring leave as NeonA; the porthole's pane as Glass. Vents, the board,
the stripes on the pillar, the number and both closed sides are pictures. Clean plate: caught edges
and bolts, no rust.
"""
import numpy as np

import pc_tiers_v3 as K
import pc_v3_parts as P
from pc_tiers_v3 import FA, FF, FK, FX, UP, box, cutrect, kit, prism, rect, ring, slab

N = 6
GLOW, HULL, PLATE, ORANGE, SLEEVE = K.X[0], K.X[1], K.X[2], K.X[3], K.X[4]
X0, X1, Y0, Y1 = -1.50, 1.50, -1.10, 1.10
Z_BASE, Z_ROOF, Z_TOP = 0.84, 2.54, 2.84                 # top of the base, underside of the roof, its top
IN = 0.04                                                 # the walls stand this far inside the roof and the base
F = -Y0 - IN                                              # the face of the porthole's wall (a depth in FA)
G = 0.06                                                  # how far the corner guards stand proud
BACK, BLOCK, TRAY = -1.04, 0.78, 0.12                     # the chamber: its back (x), the front block (x), the board's wall (y)
WIN = (-0.21, 1.69)                                       # the porthole's middle (x, z)
PILLAR = 0.80                                             # the upright plate between porthole and front (x)
BAR = (-0.62, Z_TOP + 0.25)                               # the carrying bar: y, z

NEON = {"A": (255, 150, 20)}                              # the colour of its Neon mesh in Roblox
WEIGHTS = {"FanDisc": 1.5, "Vent*": 1.4, "Slots": 1.4, "Pillar": 1.3, "Hatch": 1.2, "Feet": 0.6, "Lit_Chip": 1.3}


def guard(sx, sy, top):
    """A corner guard: a thick plate wrapped round one corner (sx, sy = which), at the roof or the foot,
    its inner corner clipped."""
    if top:
        t = Z_TOP + 0.05
        o = [(X1 - 0.44, t), (X1 - 0.44, 2.46), (X1 - 0.20, 2.20), (X1 + G, 2.20), (X1 + G, t - 0.10), (X1 + G - 0.10, t)]
    else:
        b = 0.34
        o = [(X1 - 0.44, b), (X1 + G - 0.10, b), (X1 + G, b + 0.10), (X1 + G, 1.10), (X1 - 0.20, 1.10), (X1 - 0.44, 0.86)]
    o = K.ccw([(sx * x, z) for x, z in o])
    ya, yb = sorted((sy * (Y1 + G), sy * (Y1 - 0.40)))
    return slab(o, ya, yb, e=0.03)


def strap(z, half=0.62):
    """A clamp across the front: a bar with clipped lower corners."""
    return K.ccw([(-half, z - 0.04), (-half + 0.08, z - 0.09), (half - 0.08, z - 0.09), (half, z - 0.04), (half, z + 0.09), (-half, z + 0.09)])


def pc():
    c = K.PC(N, Z_TOP)
    add = c.add
    P_HULL, P_PLATE, P_DARK = c.t(HULL, 0.25, 0.80), c.t(PLATE, 0.14, 0.70), c.t(K.BLACK, 0.35, 0.80)
    P_GLOW, P_STEEL, P_ORANGE = kit.flat(GLOW, 0.75), c.t(K.STEEL, 0.30, 0.80), c.t(ORANGE, 0.35, 0.90)
    bolts = lambda fr, d, spots, r=0.05: add("Bolts", kit.flat(K.STEEL, 0.75), *[K.bolt(fr, x, y, d, r) for x, y in spots])    # noqa: E731

    # the box: base, roof, and walls that stand a little inside both
    base = c.body("Base", slab([(X0 + 0.07, 0.30), (X1 - 0.07, 0.30), (X1, 0.39), (X1, Z_BASE), (X0, Z_BASE), (X0, 0.39)], Y0, Y1, e=0.03), P_HULL)
    roof = c.body("Roof", box(X0, X1, Y0, Y1, Z_ROOF, Z_TOP, e=0.03, top=0.05), P_HULL)
    xa, xb, ya, yb, za, zb = X0 + IN, X1 - IN, Y0 + IN, Y1 - IN, Z_BASE - 0.02, Z_ROOF + 0.02
    add("Walls", P_HULL, box(xa, BACK, -F + 0.14, yb, za, zb, e=0.0), box(BACK, xb, TRAY, yb, za, zb, e=0.0), box(BLOCK, xb, ya, TRAY, za, zb, e=0.0))
    c.picture("colour", "Walls", FK, 0.0, 1.69, 1.34, 1.66, "rear", depth=-xa)
    add("Hatch", c.t(HULL, 0.45, 1.0), K.bench.plate(FF, cutrect(0.16, 1.69, 1.40, 1.12, 0.12), yb - 0.02, yb + 0.04, 0.014))     # the far side: a bolted hatch with a vent in it
    c.picture("lit", "Hatch", FF, 0.16, 1.69, 0.80, 0.62, "vent-hatch", depth=yb + 0.04)
    bolts(FF, yb + 0.04, [(0.16 + sx * 0.60, 1.69 + sz * 0.33) for sx in (-1, 1) for sz in (-1, 1)], r=0.045)
    wx, wz = WIN
    hole = cutrect(wx, wz, 1.24, 1.14, 0.32)
    add("Frame", P_HULL, ring(FA, cutrect((xa + BLOCK) / 2, (Z_BASE + Z_ROOF) / 2, BLOCK - xa - 0.024, Z_ROOF - Z_BASE + 0.02, 0.001), hole, F - 0.14, F))
    add("Glass", kit.flat(K.DARK, 0.5), K.pane(FA, cutrect(wx, wz, 1.28, 1.18, 0.33), F - 0.07))

    # the porthole's ring, bolted at its eight corners; the pillar beside it, with the one striped panel
    add("Porthole", P_PLATE, ring(FA, cutrect(wx, wz, 1.60, 1.50, 0.44), cutrect(wx, wz, 1.19, 1.09, 0.305), F - 0.02, F + 0.07))
    w2, h2, cc = 0.71, 0.66, 0.38
    bolts(FA, F + 0.07, [(wx + sx * (w2 - cc), wz + sz * h2) for sx in (-1, 1) for sz in (-1, 1)] + [(wx + sx * w2, wz + sz * (h2 - cc)) for sx in (-1, 1) for sz in (-1, 1)], r=0.045)
    for fr, sign in ((FA, 1), (FF, -1)):
        add("Pillar", P_PLATE, K.bench.plate(fr, cutrect(sign * PILLAR, 1.69, 0.32, 1.60, 0.07), F - 0.02, F + 0.06, 0.014))
        bolts(fr, F + 0.06, [(sign * PILLAR, 1.01), (sign * PILLAR, 2.37)], r=0.055)
    c.picture("colour", "Pillar", FA, PILLAR, 1.69, 0.15, 0.72, "stripes", depth=F + 0.06)

    # a guard round each of the eight corners, a big bolt through each face of it
    for sx in (1, -1):
        for sy in (1, -1):
            add("Guard", P_PLATE, guard(sx, sy, True), guard(sx, sy, False))
            fr = FA if sy < 0 else FF
            bolts(fr, Y1 + G, [(sx * sy * -1 * (X1 - 0.13), z) for z in (2.38, 2.72, 0.52, 0.94)], r=0.062)
    for fr, far in ((FX, X1), (FK, -X0)):
        bolts(fr, far + G, [(sy * (Y1 - 0.18), z) for sy in (-1, 1) for z in (2.40, 2.70, 0.54, 0.92)], r=0.062)

    # the base: a lit vent and the machine's number under the porthole, a line of light towards the front
    base.seat("Vent_Base", FA, -Y0, cutrect(-0.60, 0.54, 0.64, 0.36, 0.06), kit.flat(K.DARK, 0.8), depth=0.04, proud=-0.012)
    c.picture("lit", "Vent_Base", FA, -0.60, 0.54, 0.64, 0.36, "vent-base", depth=-Y0 - 0.012)
    c.picture("colour", "Base", FA, 0.02, 0.54, 0.40, 0.235, "stencil", depth=-Y0, tol=0.01, cos=0.9)
    base.line("NeonA", FA, -Y0, 0.68, 0.54, 0.52, 0.07, P_GLOW)
    base.line("NeonA", FF, Y1, -0.20, 0.54, 1.20, 0.07, P_GLOW)
    base.line("NeonA", FX, X1, 0.0, 0.56, 0.78, 0.10, P_GLOW)
    foot = lambda sx: K.ccw([(sx * 0.62, 0.38), (sx * 0.52, 0.0), (sx * 1.40, 0.0), (sx * 1.22, 0.38)])   # noqa: E731  (splayed towards the ends)
    add("Feet", c.t(PLATE, 0.0, 0.55), *[slab(foot(sx), *sorted((sy * 1.14, sy * 0.60)), e=0.04) for sx in (-1, 1) for sy in (-1, 1)])

    # the front: a plate carrying the honeycomb and the slots, two straps clamping them, a light in the roof's edge
    fd = X1 + 0.04
    front = c.body("Front", box(xb - 0.02, fd, -0.66, 0.66, Z_BASE + 0.05, Z_ROOF - 0.05, e=0.02), c.t(HULL, 0.35, 0.90))
    front.seat("Vent_Front", FX, fd, cutrect(0.0, 2.02, 0.96, 0.54, 0.08), kit.flat(K.DARK, 0.8), depth=0.04, proud=-0.012)
    c.picture("lit", "Vent_Front", FX, 0.0, 2.02, 0.96, 0.54, "vent-front", depth=fd - 0.012)
    front.seat("Slots", FX, fd, cutrect(0.0, 1.22, 0.96, 0.54, 0.06), kit.flat(K.DARK, 0.8), depth=0.04, proud=-0.012)
    c.picture("lit", "Slots", FX, 0.0, 1.22, 0.96, 0.54, "slots", depth=fd - 0.012)
    for z in (1.62, 2.395):
        add("Armour", P_PLATE, K.bench.plate(FX, strap(z), fd - 0.02, fd + 0.05, 0.012))
        bolts(FX, fd + 0.05, [(-0.50, z), (0.50, z)], r=0.045)
    roof.line("NeonA", FX, X1, 0.0, 2.69, 0.66, 0.085, P_GLOW)

    # the roof: a vent with the fans seen through it, and the carrying bar on two mounts
    roof.seat("Vent_Top", UP, Z_TOP, cutrect(0.0, 0.24, 1.50, 0.86, 0.10), kit.flat(K.DARK, 0.8), depth=0.04, proud=-0.012)
    c.picture("lit", "Vent_Top", UP, 0.0, 0.24, 1.50, 0.86, "vent-top", depth=Z_TOP - 0.012)
    for sx in (-1, 1):                                                                                             # a strap over the roof either side of it
        add("Armour", P_PLATE, K.bench.plate(UP, cutrect(sx * 0.93, 0.24, 0.17, 1.00, 0.05), Z_TOP - 0.02, Z_TOP + 0.04, 0.012))
        bolts(UP, Z_TOP + 0.04, [(sx * 0.93, y) for y in (-0.14, 0.62)], r=0.045)
    by, bz = BAR
    for m in (-0.76, 0.76):
        add("Mount", P_PLATE, slab(K.ccw([(m - 0.17, Z_TOP - 0.02), (m + 0.17, Z_TOP - 0.02), (m + 0.12, bz + 0.13), (m - 0.12, bz + 0.13)]), by - 0.15, by + 0.15, e=0.03))
        bolts(FA, -(by - 0.15), [(m, Z_TOP + 0.10)], r=0.04)
    add("Bar", P_STEEL, K.common.soft(K.v1.rod((-1.00, by, bz), (1.00, by, bz), 0.062, sides=10)))
    add("Grip", P_ORANGE, K.common.soft(K.v1.rod((-0.44, by, bz), (0.44, by, bz), 0.084, sides=10)))

    # inside: the board on its wall, the amber fan, a lit panel, the memory; the card along the foot and its cables
    d = -TRAY
    P.board(c, FA, (BACK + BLOCK) / 2, 1.69, BLOCK - BACK - 0.02, 1.68, d)
    top = d + 0.04
    P.fan(c, FA, -0.60, 1.94, top, half=0.37, depth=0.24, pic="fan")
    add("Lit_Chip", kit.flat(GLOW, 0.8), prism(FA, rect(-0.05, 2.02, 0.19, 0.26), top, top + 0.05))
    c.picture("lit", "Lit_Chip", FA, -0.05, 2.02, 0.19, 0.26, "chip", depth=top + 0.05)
    P.memory(c, FA, 0.24, 1.92, top, n=3, pitch=0.12, h=0.62, t=0.075, out=0.26)
    add("Gpu", c.t(HULL, 0.40, 0.90), box(-0.96, 0.30, -0.46, TRAY - 0.02, 1.13, 1.47, e=0.025))
    c.picture("colour", "Gpu", FA, -0.33, 1.30, 1.26, 0.34, "gpu", depth=0.46, tol=0.02, cos=0.9)
    P.bundle(c, "Cables", [c.t(SLEEVE, 0.45, 1.0), c.t(SLEEVE, 0.30, 0.85)], [(0.24, -0.18, 1.30), (0.56, -0.18, 1.30), (0.56, -0.18, Z_BASE - 0.02)], 4, 0.07, r=0.034,
             spread=(0, 0, 0), nest=[(0, 0, 1), (1, 0, 1), (1, 0, 0)])
    return c.done()


def paint(p, c):
    jp = K.jp
    hull = p.part("Base", "Roof", "Walls", "Frame", "Front", "Gpu", "Hatch")
    armour = p.part("Guard", "Armour", "Pillar", "Porthole", "Mount", "Feet")
    studs = p.part("Bolts")

    # colour first: plate is plate, a slow drift of tone and no more
    p.vary(hull, 0.05, 0.55, warm=0.03)
    p.vary(armour, 0.06, 0.45, seed=4, warm=0.04)
    jp.brushed(p, p.part("Bar"), axis=0, amount=0.08)
    K.jobs(p, c, "colour")

    # light and shadow; the armour's edges catch the light, the hull's hardly
    K.shade(p, occlusion=0.72, light=0.22, edge=0.0)
    p.edges(0.024, 0.40, mask=armour, colour=(0.90, 0.95, 1.0), wear=0.25, cell=0.30)
    p.edges(0.018, 0.30, mask=studs)
    p.edges(0.020, 0.18, mask=~(armour | studs))
    for fr in (FA, FF, FX, FK):                                                            # a soft band of reflection across each guard and plate
        p.sheen(armour & p.facing(fr.n, 0.9), (0.5, 0.5, 1.0), 1.75, 0.55, amount=0.06, colour=(0.9, 0.95, 1.0))

    # what is lit is painted lit
    lit = K.lit(p)
    p.colour[lit] = p.base[lit]
    K.jobs(p, c, "lit")
    neon = p.part("NeonA")
    p.add(neon, (1.0, 0.95, 0.7), 0.30 * (1.0 - jp.smooth(0.0, 0.03, np.where(np.isfinite(p.edge), p.edge, 1.0))))

    # and its light falls on what is near
    outside = (hull & ~p.part("Gpu")) | armour | studs | p.part("Bar", "Grip")
    wall = ~(lit | p.part("Glass", "Vent*", "Slots", "Hatch"))
    amber = neon | p.part("Lit_Ram", "Lit_Chip", "FanDisc")
    p.spill(amber, (1.0, 0.56, 0.10), radius=0.32, amount=0.50, onto=wall & ~outside, points=900)
    p.spill(amber, (1.0, 0.56, 0.10), radius=0.10, amount=0.30, onto=wall & outside, points=900)
    K.glass(p, tint=(0.07, 0.045, 0.02), sky=(1.0, 0.80, 0.50), streaks=((-0.55, 0.12, 0.40), (-0.18, 0.04, 0.26), (0.6, 0.18, 0.20)))
