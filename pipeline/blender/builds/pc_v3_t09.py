"""Tier 9, the radioactive reactor PC (after the user's ninth picture).

A PC built as reactor plant: long and low, iron plate and hazard yellow round a wide window. In order
of importance: the tank of lit fluid standing in the front corner, carrying the radiation sign; the
window, with the green fan, the pump block with its sign and the lit tubes that leave it; then the
base with its warning plate, gauge, pipe and lit slots, and the two carrying handles on top.

The tubes, the fan's ring and the slot lights leave as NeonA; the window's pane as Glass. The tank's
fluid stays and is painted lit (bubbles, the sign, a level). Stripes, the plate's lettering, the gauge,
the board and both closed sides are pictures. Paint is chipped at edges only: no rust, no grime wash.
"""
import numpy as np

import pc_tiers_v3 as K
import pc_v3_parts as P
from pc_tiers_v3 import FA, FF, FK, FX, UP, box, cutrect, kit, lathe, ngon, prism, rect, ring, slab

N = 9
GLOW, YELLOW, IRON, DEEP, PIPE = K.X[0], K.X[1], K.X[2], K.X[3], K.X[4]
X0, X1, Y0, Y1 = -1.90, 1.90, -1.00, 1.00
Z_BASE, Z_ROOF, Z_TOP = 0.90, 2.85, 3.10
TRAY = 0.70
WIN = (-0.42, 1.83, 2.50, 1.56)                           # the window: x, z, width, height
TANK = (1.52, -0.66, 0.34, Z_BASE, 2.56)                  # the tank's axis (x, y), its glass's radius, its foot and top
SIGN = -52.0                                              # where round the tank its sign faces
PILLAR = 1.14                                             # the tank's notch starts here (x); it is cut back to y = NOTCH
NOTCH = -0.28
IN = 0.03                                                 # the walls stand this far inside the roof and the base
F = -Y0 - IN                                              # the window frame's face (a depth in FA)

NEON = {"A": (120, 255, 40)}                              # the colour of its Neon mesh in Roblox
WEIGHTS = {"FanDisc": 1.5, "Lit_Fluid": 1.5, "Label": 1.6, "Lit_Gauge": 1.6, "Hazard": 1.3, "Feet": 0.6, "Pump_Cap": 1.4}


def pc():
    c = K.PC(N, Z_TOP)
    add = c.add
    P_IRON, P_IRON_LT, P_DARK = c.t(IRON, 0.25, 0.70), c.t(IRON, 0.50, 0.98), c.t(K.BLACK, 0.35, 0.80)
    P_YEL, P_GREEN, P_PIPE, P_STEEL = c.t(YELLOW, 0.22, 0.72), kit.flat(GLOW, 0.75), c.t(PIPE, 0.35, 0.90), c.t(K.STEEL, 0.30, 0.80)
    bolts = lambda fr, d, spots, r=0.045: add("Bolts", kit.flat(K.STEEL, 0.75), *[K.bolt(fr, x, y, d, r) for x, y in spots])    # noqa: E731

    # the base: iron, with yellow armour at both ends
    base = c.body("Base", slab([(-1.84, 0.14), (1.84, 0.14), (X1, 0.22), (X1, Z_BASE), (X0, Z_BASE), (X0, 0.22)], Y0, Y1, e=0.03), P_IRON)
    add("Feet", c.t(IRON, 0.10, 0.45), *[box(x - 0.27, x + 0.27, y - 0.24, y + 0.24, 0.0, 0.18, e=0.03, bottom=0.04) for x in (-1.50, 1.50) for y in (-0.72, 0.72)])
    for fr in (FA, FF):
        add("Armour_Y", P_YEL, K.bench.plate(fr, cutrect(-1.56, 0.52, 0.64, 0.62, 0.12), -Y0 - 0.02, -Y0 + 0.07, 0.02),
            K.bench.plate(fr, cutrect(1.50, 0.52, 0.74, 0.62, 0.12), -Y0 - 0.02, -Y0 + 0.07, 0.02))
        bolts(fr, -Y0 + 0.07, [(-1.76, 0.31), (-1.76, 0.73), (-1.36, 0.73), (1.76, 0.31), (1.24, 0.73), (1.76, 0.73)])
    add("Hazard", P_YEL, K.bench.plate(FF, rect(0.0, 2.735, 2.60, 0.17), Y1 - IN - 0.02, Y1 + 0.02, 0.01))            # and a striped bar along the far side
    c.picture("colour", "Hazard", FF, 0.0, 2.735, 2.60, 0.17, "stripes", depth=Y1 + 0.02)
    for k in range(3):                                                                                              # lit slanted slots in the armour under the tank
        x = 1.34 + 0.15 * k
        add("NeonA", P_GREEN, prism(FA, [(x - 0.035, 0.36), (x + 0.035, 0.36), (x + 0.115, 0.68), (x + 0.045, 0.68)], -Y0 + 0.05, -Y0 + 0.082))
    add("Label", P_YEL, K.bench.plate(FA, rect(-0.70, 0.61, 0.92, 0.36), -Y0 - 0.02, -Y0 + 0.035, 0.012))            # the warning plate
    c.picture("colour", "Label", FA, -0.70, 0.61, 0.92, 0.36, "label", depth=-Y0 + 0.035)
    base.seat("Panel", FA, -Y0, cutrect(0.36, 0.55, 0.64, 0.52, 0.06), P_DARK, depth=0.05, proud=-0.01)            # a dark panel of lit slots
    for k in range(3):
        add("NeonA", P_GREEN, prism(FA, rect(0.36, 0.41 + 0.14 * k, 0.46, 0.07), -Y0 - 0.02, -Y0 + 0.006))
    gx, gz = 0.93, 0.56                                                                                             # the gauge
    add("Gauge", P_IRON_LT, lathe(FA, gx, gz, [(0.235, -Y0 - 0.01), (0.235, -Y0 + 0.05), (0.205, -Y0 + 0.075), (0.180, -Y0 + 0.075), (0.180, -Y0 + 0.03)], sides=20))
    add("Lit_Gauge", kit.flat(GLOW, 0.8), lathe(FA, gx, gz, [(0.182, -Y0 - 0.01), (0.182, -Y0 + 0.035)], sides=20))
    c.picture("lit", "Lit_Gauge", FA, gx, gz, 0.364, 0.364, "gauge", depth=-Y0 + 0.035)
    P.tube(c, "Pipe", P_PIPE, [(-1.08, -0.95, 0.30), (-1.08, -1.13, 0.30), (0.04, -1.13, 0.30), (0.04, -0.95, 0.30)], 0.07, radius=0.13, fit=P_YEL)   # the pipe along its foot
    add("Fittings", P_YEL, lathe(K.Frame((-0.52, -1.13, 0.30), (1, 0, 0)), 0, 0, [(0.095, -0.05), (0.105, -0.03), (0.105, 0.03), (0.095, 0.05)], sides=10))
    base.line("NeonA", FX, X1, 0.36, 0.52, 0.86, 0.12, P_GREEN)

    # the body: back wall, far wall, and the front block with the tank's notch cut out of its corner
    xa, xb, ya, yb, za, zb = X0 + IN, X1 - IN, Y0 + IN, Y1 - IN, Z_BASE - 0.02, Z_ROOF + 0.02
    add("Walls", P_IRON, box(xa, -1.70, -F + 0.14, yb, za, zb, e=0.0), box(-1.70, xb, TRAY, yb, za, zb, e=0.0),
        box(0.95, xb, NOTCH, TRAY, za, zb, e=0.0), box(0.95, PILLAR, -F + 0.14, NOTCH, za, zb, e=0.0))
    c.picture("colour", "Walls", FK, 0.0, 1.875, 2.0, 1.99, "rear", depth=-xa)
    c.picture("colour", "Walls", FF, 0.0, 1.875, 3.8, 1.99, "side", depth=yb)
    wx, wz, ww, wh = WIN
    frame = ring(FA, cutrect((xa + PILLAR) / 2, (Z_BASE + Z_ROOF) / 2, PILLAR - xa - 0.024, Z_ROOF - Z_BASE + 0.02, 0.001), cutrect(wx, wz, ww, wh, 0.16), F - 0.14, F)
    add("Frame", P_IRON, frame)
    add("Glass", kit.flat(K.DARK, 0.5), K.pane(FA, cutrect(wx, wz, ww + 0.04, wh + 0.04, 0.16), F - 0.07))
    add("Hazard", P_YEL, K.bench.plate(FA, rect(-0.42, 2.735, 1.84, 0.17), F - 0.02, F + 0.04, 0.01))               # the striped bar over the window
    c.picture("colour", "Hazard", FA, -0.42, 2.735, 1.84, 0.17, "stripes", depth=F + 0.04)
    for cx, cz in ((-1.65, 2.66), (-1.65, 1.06), (0.74, 2.66)):                                                     # iron corner plates on the frame
        add("Armour", P_IRON_LT, K.bench.plate(FA, cutrect(cx, cz, 0.40, 0.34, 0.09), F - 0.02, F + 0.055, 0.014))
        bolts(FA, F + 0.055, [(cx - 0.10, cz), (cx + 0.10, cz)], r=0.04)
    bolts(FA, F, [(wx + sx * (ww / 2 + 0.07), wz + k * 0.42) for sx in (-1, 1) for k in (-1, 0, 1)], r=0.034)

    # the roof, its two handles, a lit vent over the tank
    roof = c.body("Roof", box(X0, X1, Y0, Y1, Z_ROOF, Z_TOP, c=0.10, e=0.03, top=0.04), P_IRON)
    roof.seat("Vent_Top", UP, Z_TOP, cutrect(1.28, 0.30, 0.78, 0.88, 0.10), kit.flat(K.DARK, 0.8), depth=0.04, proud=-0.012)
    c.picture("lit", "Vent_Top", UP, 1.28, 0.30, 0.78, 0.88, "vent-top", depth=Z_TOP - 0.012)
    add("Armour", P_IRON_LT, K.bench.plate(UP, cutrect(-1.30, 0.0, 0.84, 1.70, 0.12), Z_TOP - 0.02, Z_TOP + 0.04, 0.014),
        K.bench.plate(UP, cutrect(0.30, 0.0, 0.70, 1.70, 0.12), Z_TOP - 0.02, Z_TOP + 0.04, 0.014))
    add("Armour_Y", P_YEL, ring(UP, cutrect(1.28, 0.30, 1.02, 1.12, 0.16), cutrect(1.28, 0.30, 0.84, 0.94, 0.11), Z_TOP - 0.02, Z_TOP + 0.045))
    for xa, xb in ((-1.62, -0.98), (-0.02, 0.62)):
        for x in (xa, xb):
            add("Armour_Y", P_YEL, box(x - 0.11, x + 0.11, -0.66, -0.34, Z_TOP + 0.02, Z_TOP + 0.40, e=0.025, top=0.07))
        add("Grips", P_DARK, K.common.soft(K.v1.rod((xa, -0.50, Z_TOP + 0.27), (xb, -0.50, Z_TOP + 0.27), 0.075, sides=10)))
    bolts(UP, Z_TOP + 0.04, [(x, y) for x in (-1.62, -0.98, 0.04, 0.56) for y in (-0.74, 0.74)], r=0.04)

    # the tank in its notch, held by a yellow housing above and standing on the base
    tx, ty, tr, tz0, tz1 = TANK
    P.tank(c, tx, ty, tz0 - 0.02, tz1, tr, cap=P_IRON_LT, cap_h=0.30)
    for turn in (-150.0, -105.0, -60.0, -15.0, 30.0):
        fr = K.radial(tx, ty, turn)
        bolts(fr, tr + 0.07, [(0.0, tz0 + 0.14), (0.0, tz1 - 0.15)], r=0.04)
    add("Armour_Y", P_YEL, prism(UP, cutrect((PILLAR + X1) / 2 - 0.01, (Y0 + NOTCH) / 2 - 0.02, X1 - PILLAR + 0.06, NOTCH - Y0 + 0.08, 0.16), tz1 - 0.04, Z_ROOF + 0.035))
    add("NeonA", P_GREEN, prism(FA, rect(tx, 2.70, 0.40, 0.07), -Y0 + 0.035, -Y0 + 0.068))
    front = c.body("Front", box(X1 - IN - 0.02, X1 + 0.05, NOTCH + 0.06, Y1 - 0.08, Z_BASE + 0.10, Z_ROOF - 0.10, e=0.02), P_IRON_LT)   # an armour plate on the front, with lit slots let in
    front.seat("Slots", FX, X1 + 0.05, cutrect(0.36, 1.84, 0.62, 1.20, 0.08), kit.flat(K.DARK, 0.8), depth=0.04, proud=-0.012)
    c.picture("lit", "Slots", FX, 0.36, 1.84, 0.62, 1.20, "slots", depth=X1 + 0.05 - 0.012)
    bolts(FX, X1 + 0.05, [(y, z) for y in (-0.12, 0.84) for z in (1.14, 2.62)], r=0.04)

    # inside: the board on its wall, the fan, the pump with its sign, the lit memory
    d = -TRAY
    P.board(c, FA, wx, 1.80, 2.56, 1.70, d)
    top = d + 0.04
    P.fan(c, FA, -1.22, 2.02, top, half=0.40, depth=0.24, pic="fan")
    P.pump(c, FA, -0.30, 1.98, top, r=0.33, out=0.34, pic="cap", paint=P_IRON_LT)
    P.memory(c, FA, 0.38, 2.00, top, n=3, pitch=0.13, h=0.95, t=0.08, out=0.30)
    for k in range(3):                                                                                              # small lit bars low on the back wall
        add("NeonA", P_GREEN, prism(FA, rect(-1.52, 1.22 + 0.13 * k, 0.20, 0.06), top, top + 0.03))
    # the card lying across the foot of the board; a lit tube down to it from the pump, another up into the roof
    add("Gpu", c.t(IRON, 0.30, 0.75), box(-1.50, 0.40, -0.15, TRAY - 0.02, 1.12, 1.42, e=0.025))
    c.picture("colour", "Gpu", FA, -0.55, 1.27, 1.90, 0.30, "gpu", depth=0.15, tol=0.02, cos=0.9)
    add("NeonA", P_GREEN, prism(FA, rect(-0.70, 1.19, 1.20, 0.05), 0.14, 0.162))
    cap_y = -(top + 0.34)
    ty_ = cap_y + 0.13                                                                                              # the tubes leave the block's sides, clear of its cap
    for path in ([(-0.30, ty_, 2.28), (-0.30, ty_, 2.58), (0.82, ty_, 2.58), (0.82, ty_, Z_ROOF + 0.02)],
                 [(-0.60, ty_, 1.94), (-0.78, ty_, 1.94), (-0.78, ty_, 1.40)]):
        P.tube(c, "NeonA", P_GREEN, path, 0.058, radius=0.14, fit=P_STEEL, steps=4)
    P.bundle(c, "Cables", [c.t(DEEP, 0.5, 1.0), P_DARK], [(0.30, 0.22, 1.27), (0.64, 0.22, 1.27), (0.64, 0.22, Z_BASE - 0.02)], 4, 0.07, r=0.033,
             spread=(0, 0, 0), nest=[(0, 0, 1), (1, 0, 1), (1, 0, 0)])
    return c.done()


def paint(p, c):
    jp = K.jp
    iron = p.part("Base", "Walls", "Frame", "Roof", "Feet", "Armour", "Front", "Gauge", "Tank_Caps", "Handles", "Gpu", "Pump")
    yellow = p.part("Armour_Y", "Hazard", "Label")
    posts = p.part("Fittings") & (p.base[..., 0] > 0.75) & (p.base[..., 2] < 0.35)          # the pipe's yellow collars
    bare = (0.15, 0.15, 0.16)
    tx, ty, tr, tz0, tz1 = TANK

    # colour first
    p.vary(iron, 0.07, 0.40, warm=0.05)
    p.vary(p.part("Pipe"), 0.06, 0.20, seed=9, warm=0.08)
    K.jobs(p, c, "colour")
    p.chip(yellow & ~p.part("Label"), bare, width=0.020, cell=0.16, amount=0.85)           # paint worn off at edges: a little, here and there
    p.chip(posts, bare, width=0.016, cell=0.10, seed=4, amount=0.8)

    # light and shadow
    K.shade(p, occlusion=0.72, light=0.22, edge=0.0)
    studs = p.part("Bolts")
    p.edges(0.022, 0.30, mask=iron & ~studs, wear=0.4, cell=0.20)
    p.edges(0.016, 0.26, mask=studs)
    p.edges(0.022, 0.22, mask=~(iron | studs))

    # what is lit is painted lit
    lit = K.lit(p)
    p.colour[lit] = p.base[lit]
    K.jobs(p, c, "lit")
    fluid = P.tank_paint(p, c, tx, ty, tz0 - 0.02 + 0.30, tz1 - 0.30, tr, level=0.86)
    fr = K.radial(tx, ty, SIGN)
    p.decal(fluid & p.facing(fr.n, 0.25), fr, 0.0, (tz0 + tz1) / 2 - 0.06, 0.52, 0.52, c.art("sign"))
    p.occlude(0.28, tint=(0.25, 0.55, 0.10), mask=fluid)
    neon = p.part("NeonA")
    p.add(neon, (0.9, 1.0, 0.6), 0.28 * (1.0 - jp.smooth(0.0, 0.03, np.where(np.isfinite(p.edge), p.edge, 1.0))))

    # and its light falls on what is near
    outside = iron & ~p.part("Gpu", "Pump") | yellow
    wall = ~(lit | p.part("Glass", "Vent_Top", "Slots", "Label", "Hazard"))
    green = neon | p.part("Lit_Ram", "FanDisc", "Lit_Fluid")
    p.spill(green, (0.50, 1.0, 0.12), radius=0.30, amount=0.45, onto=wall & ~outside, points=900)
    p.spill(green, (0.50, 1.0, 0.12), radius=0.10, amount=0.30, onto=wall & outside, points=900)
    K.glass(p, tint=(0.03, 0.06, 0.035), sky=(0.60, 1.0, 0.55), streaks=((-0.7, 0.14, 0.42), (-0.25, 0.045, 0.28), (0.9, 0.22, 0.22)))
