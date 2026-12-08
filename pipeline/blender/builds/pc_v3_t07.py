"""Tier 7, the premium custom water-cooled PC (after the user's seventh picture).

The first luxury machine: jewellery, not gamer's lights. A pearl-white shell with cut corners, trimmed
in polished gold, round a wide window. In order of importance: the crystal on the front, a faceted lit
gem in a gold ring held by four gold arms; the loop of lit hard tubing behind the glass, from the gold
pump up and over to the reservoir of cyan fluid; then the white armour at the window's corners, the
gold lines along roof and base, and the gold feet it stands on.

The tubes, the fans' rings and the light lines leave as NeonA; the window's pane as Glass. The fluid,
the crystal and the memory's bars stay and are painted lit. The boards, the card's face, the roof's
vent and both closed sides are pictures.
"""
import numpy as np

import pc_tiers_v3 as K
import pc_v3_parts as P
from pc_tiers_v3 import DOWN, FA, FF, FK, FX, UP, box, cutrect, kit, lathe, prism, rect, ring, slab

N = 7
GLOW, PEARL, INK = K.X[0], K.X[1], K.X[2]
X0, X1, Y0, Y1 = -1.80, 1.80, -1.00, 1.00
Z_BASE, Z_ROOF, Z_TOP = 0.95, 2.88, 3.40
MID = (Z_BASE + Z_ROOF) / 2
IN = 0.03                                                 # the walls stand this far inside the roof and the base
F = -Y0 - IN                                              # the window frame's face (a depth in FA)
D = X1 - IN                                               # the front panel's face (a depth in FX)
TRAY = 0.72                                               # the board's wall (y)
FRONT = 1.30                                              # where the front block begins (x)
WIN = (-0.10, 1.94, 2.60, 1.52)                           # the window: x, z, width, height
FLOOR = 1.14                                              # the top of the supply's cover
FANS, FAN_Y = (-0.82, -0.06, 0.70), -0.20                 # the three fans under the roof
TANK = (0.92, -0.30, 0.19, FLOOR - 0.02, 2.38)            # the reservoir's axis (x, y), its glass's radius, its foot and top
PUMP = (-0.55, 2.20, 0.28)                                # the pump on the board: x, z, radius
TUBE_Y, TUBE_Z = 0.50, 2.29                               # where the tubes leave the pump's drum (y); the height of the run to the reservoir

SLOPE = (1.131, 3.465)                                    # the roof's slopes: their middle (up the slope) and their distance out

NEON = {"A": (40, 230, 255)}                              # the colour of its Neon mesh in Roblox
WEIGHTS = {"FanDisc": 1.5, "Lit_Fluid": 1.5, "Lit_Gem": 2.0, "Medal": 1.4, "Board": 1.2, "Vent*": 1.3, "Feet": 0.8, "Pump_Cap": 1.4, "Gpu": 1.2}


def gusset(sx, sz):
    """A plate of armour at one corner of the window (sx: -1 back, 1 front; sz: 1 top, -1 foot): an
    L whose inside corner is cut to follow the window's."""
    xo, xi, xd, xe, xf = (1.72, 1.30, 1.02, 0.30, 0.20) if sx > 0 else (-1.72, -1.50, -1.22, -0.50, -0.40)
    z = lambda v: v if sz > 0 else 2 * WIN[1] - v                # noqa: E731
    return K.ccw([(xo, z(2.30)), (xi, z(2.36)), (xi, z(2.54)), (xd, z(2.82)), (xe, z(2.82)), (xf, z(2.97)), (xo, z(2.97))])


def pc():
    c = K.PC(N, Z_TOP)
    add = c.add
    P_PEARL, P_INK, P_GOLD = c.t(PEARL, 0.72, 1.0), c.t(INK, 0.30, 0.85), c.t(K.GOLD, 0.28, 0.80)
    P_SHELL = c.t(PEARL, 0.30, 0.60)                                                                                # roof and base: a tone under the armour's white
    P_CYAN, P_BLACK = kit.flat(GLOW, 0.75), c.t(K.BLACK, 0.40, 0.85)

    # the base: pearl, cut back at both ends, a gold line along each side and a dark panel of slanted lit slots under the window
    base = c.body("Base", slab([(-1.60, 0.28), (1.60, 0.28), (X1, 0.50), (X1, Z_BASE), (X0, Z_BASE), (X0, 0.50)], Y0, Y1, e=0.03), P_SHELL)
    for fr in (FA, FF):
        base.line("Trim", fr, Y1, 0.0, 0.385, 2.80, 0.05, P_GOLD)
    base.seat("Panel", FA, Y1, cutrect(-0.10, 0.68, 1.50, 0.30, 0.07), P_INK, depth=0.05, proud=-0.01)
    for k in range(8):
        x = -0.69 + 0.16 * k
        add("NeonA", P_CYAN, prism(FA, [(x - 0.03, 0.59), (x + 0.03, 0.59), (x + 0.10, 0.77), (x + 0.04, 0.77)], Y1 - 0.02, Y1 + 0.006))
    base.line("NeonA", FX, X1, 0.0, 0.72, 1.10, 0.09, P_CYAN)
    for x, lean in ((-1.22, -1), (1.22, 1)):                                                                        # four gold feet, splayed
        for y0, y1 in ((-0.97, -0.45), (0.45, 0.97)):
            add("Feet", P_GOLD, slab(K.ccw([(x - 0.27 - 0.05 * lean, 0.31), (x - 0.21 + 0.07 * lean, 0.0), (x + 0.21 + 0.07 * lean, 0.0), (x + 0.27 - 0.05 * lean, 0.31)]),
                                     y0, y1, e=0.025))

    # the roof: its ends cut back as the base's are; gold and cyan lines along each side, a vent over the fans between two gold rails
    roof = c.body("Roof", slab([(X0, Z_ROOF), (X1, Z_ROOF), (X1, 3.10), (1.50, Z_TOP), (-1.50, Z_TOP), (X0, 3.10)], Y0, Y1, e=0.03), P_SHELL)
    for fr in (FA, FF):
        roof.line("Trim", fr, Y1, 0.0, 3.02, 2.90, 0.05, P_GOLD)
        roof.line("NeonA", fr, Y1, 0.0, 3.22, 1.90, 0.06, P_CYAN)
    roof.seat("Vent_Roof", UP, Z_TOP, cutrect(-0.06, FAN_Y, 2.40, 1.10, 0.10), kit.flat(K.DARK, 0.8), depth=0.04, proud=-0.012)
    c.picture("lit", "Vent_Roof", UP, -0.06, FAN_Y, 2.40, 1.10, "vent-roof", depth=Z_TOP - 0.012)
    for y in (FAN_Y - 0.64, FAN_Y + 0.64):
        add("Trim", P_GOLD, K.bench.plate(UP, rect(-0.06, y, 2.40, 0.07), Z_TOP - 0.02, Z_TOP + 0.03, 0.012))
    for sx in (-1, 1):                                                                                              # a gold cap on each ridge, and a plate of armour on each slope
        add("Trim", P_GOLD, box(sx * 1.48 - 0.08, sx * 1.48 + 0.08, -0.86, 0.86, 3.32, Z_TOP + 0.03, e=0.02))
        slope = K.Frame((0, 0, 0), (sx * 0.7071, 0, 0.7071), up=(-sx * 0.7071, 0, 0.7071))
        add("Armour", P_PEARL, K.bench.plate(slope, cutrect(0.0, SLOPE[0], 1.56, 0.25, 0.07), SLOPE[1] - 0.02, SLOPE[1] + 0.035, 0.014))
        add("NeonA", P_CYAN, prism(slope, rect(0.0, SLOPE[0], 0.90, 0.05), SLOPE[1] + 0.02, SLOPE[1] + 0.047))

    # the body: three dark walls (their outsides are pictures), and the white frame of the window across the glass side
    xa, xb, ya, yb, za, zb = X0 + IN, X1 - IN, -F + 0.14, Y1 - IN, Z_BASE - 0.02, Z_ROOF + 0.02
    add("Wall_Rear", P_INK, box(xa, -1.58, ya, yb, za, zb, e=0.0))
    add("Wall_Far", P_INK, box(-1.58, xb, TRAY, yb, za, zb, e=0.0))
    add("Wall_Front", P_INK, box(FRONT, xb, ya, TRAY, za, zb, e=0.0))
    c.picture("colour", "Wall_Rear", FK, -(ya + yb) / 2, MID, yb - ya, Z_ROOF - Z_BASE, "rear", depth=-xa)
    c.picture("colour", "Wall_*", FF, 0.0, MID, xb - xa, Z_ROOF - Z_BASE, "side", depth=yb)
    wx, wz, ww, wh = WIN
    add("Frame", P_INK, ring(FA, cutrect(0.0, MID, xb - xa - 0.024, Z_ROOF - Z_BASE + 0.02, 0.001), cutrect(wx, wz, ww, wh, 0.28), F - 0.14, F))
    add("Glass", kit.flat(K.DARK, 0.5), K.pane(FA, cutrect(wx, wz, ww + 0.04, wh + 0.04, 0.28), F - 0.07))
    add("Trim", P_GOLD, ring(FA, cutrect(wx, wz, ww + 0.10, wh + 0.10, 0.30), cutrect(wx, wz, ww - 0.024, wh - 0.024, 0.275), F - 0.02, F + 0.03))   # a gold rim round the glass
    for sx in (-1, 1):
        for sz in (-1, 1):
            add("Armour", P_PEARL, K.bench.plate(FA, gusset(sx, sz), F - 0.02, F + 0.05, 0.016))
            add("Armour", P_PEARL, K.bench.plate(FF, K.ccw([(-x, z) for x, z in gusset(sx, sz)]), F - 0.02, F + 0.05, 0.016))    # and the same four on the closed side
    add("Trim", P_GOLD, K.bench.plate(FA, cutrect(1.51, wz, 0.22, 0.60, 0.07), F - 0.02, F + 0.035, 0.012))             # a gold plate on the front pillar, a light in it
    add("NeonA", P_CYAN, prism(FA, rect(1.51, wz, 0.06, 0.42), F + 0.02, F + 0.047))
    add("NeonA", P_CYAN, prism(FA, rect(-1.61, wz, 0.05, 0.44), F - 0.01, F + 0.014),                                 # lights in the dark frame between the plates
        prism(FA, rect(-0.10, 2.87, 0.36, 0.045), F - 0.01, F + 0.014), prism(FA, rect(-0.10, 2 * wz - 2.87, 0.36, 0.045), F - 0.01, F + 0.014))

    # the front: a white frame with cut corners round a dark field, and in it the crystal in its gold ring
    add("FrontFrame", P_PEARL, ring(FX, cutrect(0.0, MID, 1.90, 1.95, 0.26), cutrect(0.0, MID, 1.26, 1.50, 0.30), D - 0.02, D + 0.07))
    add("Trim", P_GOLD, ring(FX, cutrect(0.0, MID, 1.26, 1.50, 0.30), cutrect(0.0, MID, 1.16, 1.40, 0.27), D - 0.02, D + 0.045))
    c.picture("colour", "Wall_Front", FX, 0.0, MID, 1.16, 1.40, "front", depth=D)
    add("Medal", P_GOLD, lathe(FX, 0.0, MID, [(0.50, D - 0.01), (0.50, D + 0.075), (0.455, D + 0.115), (0.385, D + 0.115), (0.355, D + 0.07), (0.355, D - 0.01)], sides=24))
    add("Lit_Gem", kit.flat(GLOW, 0.8), lathe(FX, 0.0, MID, [(0.345, D - 0.01), (0.345, D + 0.04), (0.20, D + 0.125), (0.0, D + 0.125)], sides=6))
    c.picture("lit", "Lit_Gem", FX, 0.0, MID, 0.69, 0.69, "gem", cos=0.1)
    for dz in (-1, 1):                                                                                              # the arms that hold the ring, a light along the upright ones
        add("Medal", P_GOLD, prism(FX, rect(0.0, MID + dz * 0.595, 0.17, 0.21), D - 0.01, D + 0.06))
        add("NeonA", P_CYAN, prism(FX, rect(0.0, MID + dz * 0.60, 0.05, 0.15), D + 0.05, D + 0.075))
    for dy in (-1, 1):
        add("Medal", P_GOLD, prism(FX, rect(dy * 0.535, MID, 0.09, 0.17), D - 0.01, D + 0.06))
        add("Trim", P_GOLD, K.bench.plate(FX, cutrect(dy * 0.79, MID, 0.07, 0.92, 0.03), D + 0.05, D + 0.095, 0.012))     # a gold bar down each side of the frame

    # inside. The supply's cover is the floor; a line of light along its edge
    add("Shroud", P_BLACK, box(-1.58, FRONT, -0.80, TRAY, Z_BASE - 0.02, FLOOR, e=0.02))
    add("NeonA", P_CYAN, prism(UP, rect(-0.14, -0.64, 2.50, 0.05), FLOOR - 0.02, FLOOR + 0.012))
    # the board on its wall, and what stands on it
    d = -TRAY
    P.board(c, FA, -0.30, 1.98, 2.30, 1.60, d)
    top = d + 0.04
    add("Covers", P_PEARL, prism(FA, cutrect(-1.25, 2.15, 0.26, 0.90, 0.06), top, top + 0.30))                        # over the sockets
    add("Trim", P_GOLD, prism(FA, rect(-1.25, 2.15, 0.05, 0.66), top + 0.29, top + 0.315))
    px, pz, pr = PUMP
    P.pump(c, FA, px, pz, top, r=pr, out=0.30, sides=16, pic="cap", paint=P_GOLD, turn=0.0)
    P.memory(c, FA, 0.30, 2.10, top, n=4, pitch=0.12, h=0.86, t=0.07, out=0.30, pic="ram")
    # the card along the foot of the board, its water block facing the glass
    add("Gpu", P_PEARL, box(-1.45, 0.55, -0.30, TRAY - 0.02, 1.26, 1.62, e=0.025))
    c.picture("colour", "Gpu", FA, -0.45, 1.44, 2.00, 0.36, "gpu", depth=0.30, tol=0.02, cos=0.9)
    add("NeonA", P_CYAN, prism(UP, rect(-0.45, -0.17, 1.60, 0.06), 1.60, 1.632))
    # fans: three under the roof, one on the back wall
    for x in FANS:
        P.fan(c, DOWN, -x, FAN_Y, -Z_ROOF - 0.01, half=0.36, depth=0.20, pic="fan")
    P.fan(c, FX, FAN_Y, 2.20, -1.59, half=0.34, pic="fan")
    # the reservoir, standing on the cover in gold caps
    tx, ty, tr, tz0, tz1 = TANK
    P.tank(c, tx, ty, tz0, tz1, tr, cap=P_GOLD, cap_h=0.18, fluid=kit.tone(GLOW, tz0, tz1, 0.50, 1.0, 0.0))
    # the loop of lit tube: out of the pump's side, forward and across in front of the memory, and into the reservoir's cap;
    # and from the card up into the pump's other side
    r, ty_, tz_ = 0.055, TUBE_Y, TUBE_Z
    for path in ([(px + 0.10, ty_, tz_), (0.0, ty_, tz_), (0.0, 0.16, tz_), (tx, 0.16, tz_), (tx, ty + 0.10, tz_)],
                 [(-1.05, ty_, 1.52), (-1.05, ty_, pz), (px - 0.10, ty_, pz)]):
        P.tube(c, "NeonA", P_CYAN, path, r, radius=0.11, steps=4)
    rim = pr * 1.08
    add("Fittings", P_GOLD, P.fitting((px + rim - 0.035, ty_, tz_), (2.0, ty_, tz_), r, length=0.09),
        P.fitting((px - rim + 0.01, ty_, pz), (-2.0, ty_, pz), r, length=0.08),
        P.fitting((tx, ty + tr + 0.06, tz_), (tx, 2.0, tz_), r, length=0.08),
        P.fitting((-1.05, ty_, 1.61), (-1.05, ty_, 3.0), r, length=0.10))
    # white sleeved cables from the card's end down through the cover
    P.bundle(c, "Cables", [c.t(PEARL, 0.45, 1.0), c.t(PEARL, 0.30, 0.85)], [(0.42, 0.30, 1.44), (0.74, 0.30, 1.44), (0.74, 0.30, FLOOR - 0.04)],
             5, 0.06, r=0.028, spread=(0, 0, 0), nest=[(0, 0, 1), (1, 0, 1), (1, 0, 0)])
    P.bundle(c, "Cables", [c.t(PEARL, 0.45, 1.0), c.t(PEARL, 0.30, 0.85)], [(0.78, 0.74, 2.56), (0.78, 0.60, 2.44), (0.78, 0.60, 1.86), (0.78, 0.74, 1.74)],
             4, 0.062, r=0.028, spread=(1, 0, 0), radius=0.09)                                                       # and the board's own loom, at its front edge
    return c.done()


def paint(p, c):
    jp = K.jp
    pearl = p.part("Base", "Roof", "Armour", "FrontFrame", "Covers", "Gpu", "Cables")
    gold = p.part("Trim", "Feet", "Fittings", "Pump", "Tank_Caps", "Medal")
    ink = p.part("Wall_*", "Frame", "Shroud", "Panel", "Fan")
    tx, ty, tr, tz0, tz1 = TANK

    # colour first: the pearl drifts a little, cooler low down; the pictures
    p.vary(pearl, 0.030, 0.8, seed=5)
    p.tint(pearl, (0.86, 0.92, 1.0), 0.30 * (1.0 - jp.smooth(0.3, 2.2, p.P[..., 2])))
    K.jobs(p, c, "colour")

    # light and shadow: cool on the white, warm and deep on the gold
    K.shade(p, occlusion=0.0, light=0.0, edge=0.0)
    p.occlude(0.55, tint=(0.42, 0.52, 0.80), mask=pearl)
    p.occlude(0.72, mask=~(pearl | gold))
    p.occlude(0.80, tint=(0.55, 0.26, 0.06), mask=gold)
    p.light(amount=0.30, mask=~gold)
    p.edges(0.022, 0.30, mask=pearl, colour=(1.0, 1.0, 1.0))
    p.edges(0.022, 0.24, mask=ink)

    # polished gold: a high light where it faces the key, a deep warm reflection where it faces down, bright caught edges
    p.tint(gold, (1.0, 0.74, 0.34), 0.22)
    p.light(direction=(0.40, -0.45, 0.80), amount=0.32, mask=gold)
    jp.gloss(p, gold, (0.35, -0.55, 0.76), power=9.0, amount=0.30, colour=(1.0, 0.96, 0.74))
    jp.gloss(p, gold, (0.90, -0.25, 0.35), power=12.0, amount=0.20, colour=(1.0, 0.97, 0.80))
    jp.bounce(p, gold, colour=(1.0, 0.45, 0.08), amount=0.20)
    p.sheen(p.part("Feet"), (0.0, 0.0, 1.0), 0.20, 0.045, amount=0.40, colour=(1.0, 0.96, 0.76))
    medal = p.part("Medal") & p.facing(FX.n, 0.2)
    jp.streaks(p, medal, FX, 0.0, MID, [(125.0, 22.0, 0.55), (-55.0, 26.0, 0.40), (35.0, 16.0, -0.22), (-145.0, 16.0, -0.22)])
    pump = p.part("Pump")
    jp.streaks(p, pump & p.facing(FA.n, 0.2), FA, PUMP[0], PUMP[1], [(120.0, 24.0, 0.50), (-60.0, 26.0, 0.35), (30.0, 16.0, -0.20)])
    p.edges(0.018, 0.55, mask=gold, colour=(1.0, 0.97, 0.74))

    # what is lit is painted lit
    lit = K.lit(p)
    p.colour[lit] = p.base[lit]
    K.jobs(p, c, "lit")
    gem = p.part("Lit_Gem")
    jp.gloss(p, gem, (0.75, -0.45, 0.50), power=3.0, amount=0.55, colour=(1.0, 1.0, 1.0))       # its facets catch the light by turns
    p.tint(gem & p.facing((0.4, 0.5, -0.75), 0.2), (0.0, 0.50, 0.85), 0.45)
    p.edges(0.014, 0.55, mask=gem, colour=(1.0, 1.0, 1.0))
    fluid = P.tank_paint(p, c, tx, ty, tz0 + 0.18, tz1 - 0.18, tr, level=0.84, deep=0.85)
    p.occlude(0.15, tint=(0.05, 0.45, 0.75), mask=fluid)
    neon = p.part("NeonA")
    p.add(neon, (0.85, 1.0, 1.0), 0.30 * (1.0 - jp.smooth(0.0, 0.03, np.where(np.isfinite(p.edge), p.edge, 1.0))))

    # and its light falls on what is near: freely inside, a close halo outside
    inside = (np.abs(p.P[..., 0]) < 1.56) & (p.P[..., 1] > -0.84) & (p.P[..., 1] < TRAY + 0.02) & (p.P[..., 2] > Z_BASE) & (p.P[..., 2] < Z_ROOF + 0.01)
    wall = ~(lit | p.part("Glass", "Vent*"))
    cyan = neon | p.part("Lit_Ram", "FanDisc", "Lit_Fluid", "Lit_Gem")
    p.spill(cyan, (0.20, 0.90, 1.0), radius=0.30, amount=0.45, onto=wall & inside, points=900)
    p.spill(cyan, (0.20, 0.90, 1.0), radius=0.09, amount=0.28, onto=wall & ~inside, points=900)
    K.glass(p, tint=(0.03, 0.05, 0.07), sky=(0.60, 0.90, 1.0))
