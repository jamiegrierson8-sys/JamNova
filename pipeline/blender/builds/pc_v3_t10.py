"""Tier 10, the quantum PC (after the user's tenth picture): the best machine of the ten.

Brushed steel cut in facets round a wide window, standing on four splayed feet and carried by two
arched handles, with violet light in everything. In order of importance: the tall reservoir of lit
fluid with its two pale rings, and the hard-tube loop that runs from it through the crowned block and
the card; the front, a honeycomb behind a steel chevron that carries a line of pale light, our crown
lit above it; then the faceted roof and base, the bolted corner plates, the handles and the feet.

The violet light leaves as NeonA, the pale light (the chevron, the reservoir's rings) as NeonB, the
window as Glass. The fluid stays and is painted lit. Fans' blades, the boards, the honeycombs, the
card's face and both closed sides are pictures. Gold is kept to the fittings, the reservoir's bands
and the crown on the card.
"""
import numpy as np

import pc_tiers_v3 as K
import pc_v3_parts as P
from pc_tiers_v3 import DOWN, FA, FF, FK, FX, UP, band, box, ccw, cutrect, kit, lathe, ngon, prism, rect, ring, slab

N = 10
GLOW, GLOW2, QSTEEL, PLUM, SLEEVE = K.X[0], K.X[1], K.X[2], K.X[3], K.X[4]
X0, X1, Y0, Y1 = -1.90, 1.90, -1.02, 1.02
Z_FOOT, Z_BASE, Z_ROOF, Z_TOP = 0.30, 0.98, 3.02, 3.36           # underside of the base, its top, underside of the roof, its top
IN = 0.03                                                       # the walls stand this far inside the roof and the base
F = -Y0 - IN                                                    # the window frame's face (a depth in FA)
TRAY = 0.72                                                     # the board's wall (y)
BACK, NOSE = -1.67, 1.66                                        # the inside ends: the back wall's face, the front block's
WIN = (0.0, 2.00, 3.24, 1.84, 0.22)                             # the window: x, z, width, height, corner
FANS, FAN_Y, HANDLES = (-0.70, 0.0, 0.70), -0.05, (-1.30, 1.30)   # the roof's fans (x, and y), and its handles (x)
RAD = 2.85                                                      # underside of the radiator the fans hang from
BLOCK = (-0.45, 2.04, 0.60)                                     # the crowned block on the board: x, z, and how far it stands off it
LOOP = 0.16                                                     # the plane the tubes run in (y): well forward, so the loop is seen from the front corner too
TANK = (0.88, 0.0, 0.27, 1.30, 2.62, 0.18)                      # the reservoir: x, y, radius, foot, top, height of a cap
GPU = (-1.50, 0.22, 1.24, 1.70, 0.20)                           # x0, x1, z0, z1, and how far its face stands from the middle (-y)
FRONT = X1 + 0.09                                               # the front plate's face (a depth in FX)

NEON = {"A": (120, 50, 255), "B": (214, 184, 255)}              # the colours of its Neon meshes in Roblox
WEIGHTS = {"FanDisc": 1.5, "Board": 1.2, "Lit_Fluid": 1.5, "Lit_Crown": 1.6, "Pump_Cap": 1.5, "Vent*": 1.3, "Deck": 1.4, "Front": 1.25, "Gpu": 1.2, "Feet": 0.7, "Lit_Ram": 1.4}


def corners(sign=1):
    """The four bolted plates at the corners of the window's frame, as outlines in a side's drawing plane."""
    plate = [(-1.845, 2.97), (-1.845, 2.42), (-1.66, 2.42), (-1.66, 2.74), (-1.455, 2.945), (-1.24, 2.945), (-1.24, 2.97)]
    return [ccw([(sx * x, 2.0 + sz * (z - 2.0)) for x, z in plate]) for sx in (-1, 1) for sz in (-1, 1)]


def pc():
    c = K.PC(N, Z_TOP + 0.42)
    add = c.add
    P_STEEL, P_PLATE, P_DEEP = c.t(QSTEEL, 0.18, 0.52), c.t(QSTEEL, 0.44, 0.82), c.t(QSTEEL, 0.02, 0.22)
    P_DARK, P_BLACK, P_GOLD = c.t(PLUM, 0.30, 0.85), c.t(K.BLACK, 0.40, 0.85), c.t(K.GOLD, 0.45, 0.95)
    P_VIOLET, P_PALE = kit.flat(GLOW, 0.75), kit.flat(GLOW2, 0.75)
    bolts = lambda fr, d, spots, r=0.05, gold=False: add("Gold" if gold else "Bolts", P_GOLD if gold else kit.flat(K.ALU, 0.80), *[K.bolt(fr, x, y, d, r) for x, y in spots])    # noqa: E731

    # the base: faceted all round its foot, a strip of honeycomb in the window's side, a line of light on the others
    base = c.body("Base", box(X0, X1, Y0, Y1, Z_FOOT, Z_BASE, c=0.12, e=0.03, bottom=0.16), P_STEEL)
    base.seat("Vent_Base", FA, -Y0, cutrect(-0.12, 0.72, 2.30, 0.30, 0.07), kit.flat(K.DARK, 0.8), depth=0.04, proud=-0.012)
    c.picture("lit", "Vent_Base", FA, -0.12, 0.72, 2.30, 0.30, "vent-base", depth=-Y0 - 0.012)
    base.line("NeonA", FF, Y1, 0.0, 0.72, 2.20, 0.085, P_VIOLET)
    base.line("NeonA", FX, X1, 0.0, 0.72, 1.20, 0.085, P_VIOLET)
    add("NeonA", P_VIOLET, box(-1.15, 1.15, -0.80, 0.80, Z_FOOT - 0.065, Z_FOOT + 0.01, e=0.0))                       # the light under it
    for fr in (FA, FF):                                                                                             # a lighter plate at each end of both sides
        for x in (-1.50, 1.50):
            add("Armour", P_PLATE, K.bench.plate(fr, cutrect(x, 0.72, 0.50, 0.36, 0.09), -Y0 - 0.02, -Y0 + 0.05, 0.016))
        bolts(fr, -Y0 + 0.05, [(-1.50, 0.72), (1.50, 0.72)], r=0.06, gold=True)
    for x, fwd in ((-1.50, -1), (1.50, 1)):                                                                         # four splayed feet
        outline = ccw([(x + fwd * 0.48, 0.0), (x + fwd * 0.02, 0.0), (x - fwd * 0.28, 0.46), (x + fwd * 0.28, 0.46)])
        for y0, y1 in ((-1.08, -0.50), (0.50, 1.08)):
            add("Feet", P_PLATE, slab(outline, y0, y1, e=0.03))
            add("Soles", c.t(K.RUBBER, 0.5, 1.0), box(x + fwd * 0.02 - 0.02, x + fwd * 0.48 + 0.02, y0 - 0.02, y1 + 0.02, -0.03, 0.035, e=0.012) if fwd > 0 else
                box(x - 0.48 - 0.02, x - 0.02 + 0.02, y0 - 0.02, y1 + 0.02, -0.03, 0.035, e=0.012))

    # the roof: faceted all round its top, a honeycomb over the fans, a line of light along both sides
    roof = c.body("Roof", box(X0, X1, Y0, Y1, Z_ROOF, Z_TOP, c=0.12, e=0.03, top=0.16), P_STEEL)
    roof.seat("Vent_Roof", UP, Z_TOP, cutrect(0.0, 0.0, 2.16, 1.00, 0.10), kit.flat(K.DARK, 0.8), depth=0.04, proud=-0.012)
    c.picture("lit", "Vent_Roof", UP, 0.0, 0.0, 2.16, 1.00, "vent-roof", depth=Z_TOP - 0.012)
    roof.seat("Deck", UP, Z_TOP, cutrect(1.58, 0.0, 0.24, 0.80, 0.05), kit.flat(K.DARK, 0.8), depth=0.04, proud=-0.012)     # the sockets and the power button, on top at the front
    c.picture("lit", "Deck", UP, 1.58, 0.0, 0.24, 0.80, "deck", depth=Z_TOP - 0.012)
    for fr in (FA, FF):
        roof.line("NeonA", fr, Y1, 0.0, 3.105, 2.60, 0.085, P_VIOLET)
    for x in HANDLES:                                                                                               # two arched handles across it, dark where a hand takes them
        outer = [(-0.76, Z_TOP - 0.06), (0.76, Z_TOP - 0.06), (0.76, Z_TOP + 0.10), (0.56, Z_TOP + 0.42), (-0.56, Z_TOP + 0.42), (-0.76, Z_TOP + 0.10)]
        inner = [(-0.59, Z_TOP - 0.03), (0.59, Z_TOP - 0.03), (0.59, Z_TOP + 0.07), (0.47, Z_TOP + 0.27), (-0.47, Z_TOP + 0.27), (-0.59, Z_TOP + 0.07)]
        add("Handles", P_PLATE, K.chamfer(ring(FX, outer, inner, x - 0.10, x + 0.10), width=0.022))
        add("Grips", c.t(K.RUBBER, 0.5, 1.0), box(x - 0.115, x + 0.115, -0.34, 0.34, Z_TOP + 0.255, Z_TOP + 0.435, e=0.02))
        for y in (-0.675, 0.675):
            add("Armour", P_DEEP, K.bench.plate(UP, cutrect(x, y, 0.30, 0.30, 0.06), Z_TOP - 0.02, Z_TOP + 0.03, 0.012))
        bolts(UP, Z_TOP + 0.03, [(x, sy * 0.785) for sy in (-1, 1)], r=0.034)

    # the walls: back, far side, and the block behind the front; then the window's frame, which is steel
    xa, xb, yb, za, zb = X0 + IN, X1 - IN, Y1 - IN, Z_BASE - 0.02, Z_ROOF + 0.02
    add("Walls", P_DARK, box(xa, BACK, -F + 0.14, yb, za, zb, e=0.0), box(BACK, xb, TRAY, yb, za, zb, e=0.0), box(NOSE, xb, -F + 0.14, TRAY, za, zb, e=0.0))
    c.picture("colour", "Walls", FK, 0.0, 2.0, 1.98, 2.04, "rear", depth=-xa)
    c.picture("colour", "Walls", FF, 0.0, 2.0, 3.74, 2.04, "side", depth=yb)
    wx, wz, ww, wh, wc = WIN
    frame = c.body("Frame", ring(FA, cutrect(0.0, (Z_BASE + Z_ROOF) / 2, xb - xa - 0.024, Z_ROOF - Z_BASE + 0.02, 0.001), cutrect(wx, wz, ww, wh, wc), F - 0.14, F), P_STEEL)
    for x in (-1.745, 1.745):                                                                                       # a short line of light in each upright
        frame.line("NeonA", FA, F, x, 2.0, 0.09, 0.50, P_VIOLET)
    add("Glass", kit.flat(K.DARK, 0.5), K.pane(FA, cutrect(wx, wz, ww + 0.04, wh + 0.04, wc), F - 0.07))
    for fr in (FA, FF):                                                                                             # bolted plates at the corners of both sides
        add("Armour", P_PLATE, *[K.bench.plate(fr, o, F - 0.02, F + 0.05, 0.016) for o in corners()])
        bolts(fr, F + 0.05, [(sx * 1.752, z) for sx in (-1, 1) for z in (1.20, 2.80)], r=0.055, gold=True)

    # the front: a steel plate with two fields of honeycomb let in; what is left between them is a chevron, and it carries the pale light
    front = c.body("Front", K.chamfer(prism(FX, cutrect(0.0, 2.0, 1.84, 1.92, 0.24), xb - 0.02, FRONT), width=0.025), P_STEEL, floor=kit.flat(K.DARK, 0.8))
    front.pocket(FX, FRONT, [(-0.66, 2.34), (0.0, 1.90), (0.66, 2.34), (0.66, 2.62), (0.50, 2.80), (-0.50, 2.80), (-0.66, 2.62)], 0.05)
    front.pocket(FX, FRONT, [(-0.50, 1.20), (0.50, 1.20), (0.66, 1.38), (0.66, 2.00), (0.0, 1.56), (-0.66, 2.00), (-0.66, 1.38)], 0.05)
    floor = FRONT - 0.05
    c.picture("lit", "Front", FX, 0.0, 2.35, 1.32, 0.90, "mesh-top", depth=floor, tol=0.012, cos=0.9)
    c.picture("lit", "Front", FX, 0.0, 1.60, 1.32, 0.80, "mesh-low", depth=floor, tol=0.012, cos=0.9)
    chevron = [(-0.60, 2.13), (0.0, 1.73), (0.60, 2.13)]
    front.pocket(FX, FRONT, band(chevron, 0.105), 0.035)
    add("NeonB", P_PALE, prism(FX, band(chevron, 0.056), FRONT - 0.025, FRONT + 0.004))
    for y in (-0.79, 0.79):
        front.line("NeonA", FX, FRONT, y, 2.0, 0.09, 1.04, P_VIOLET)
    add("Crown", P_PLATE, ring(FX, ngon(0.0, 2.52, 0.245, 6), ngon(0.0, 2.52, 0.195, 6), floor - 0.01, floor + 0.075))   # our crown above it, lit in black glass in a steel collar
    add("Lit_Crown", kit.flat(K.DARK, 0.8), prism(FX, ngon(0.0, 2.52, 0.200, 6), floor - 0.01, floor + 0.05))
    c.picture("lit", "Lit_Crown", FX, 0.0, 2.52, 0.40, 0.40, "crown-front", depth=floor + 0.05, tol=0.01, cos=0.9)
    bolts(FX, FRONT, [(y, z) for y in (-0.80, 0.80) for z in (1.30, 2.70)], r=0.04)

    # inside: a dark floor with a line of light along its edge; the board on its wall; fans under the roof and on the back wall
    add("Floor", P_DARK, box(BACK, NOSE, -F + 0.14, TRAY, Z_BASE - 0.02, Z_BASE + 0.03, e=0.0))
    add("NeonA", P_VIOLET, prism(UP, rect(-0.11, -0.72, 2.70, 0.05), Z_BASE + 0.02, Z_BASE + 0.045))
    d = -TRAY
    P.board(c, FA, -0.31, 2.02, 2.56, 1.94, d)
    top = d + 0.04
    add("Radiator", P_BLACK, box(FANS[0] - 0.40, FANS[-1] + 0.40, FAN_Y - 0.34, FAN_Y + 0.34, RAD, Z_ROOF + 0.01, e=0.02))    # the radiator under the roof, its three fans hanging from it
    for x in FANS:
        P.fan(c, DOWN, -x, FAN_Y, -RAD - 0.01, half=0.32, depth=0.21, pic="fan")
        add("NeonA", P_VIOLET, prism(FA, rect(x, RAD - 0.105, 0.40, 0.034), -FAN_Y + 0.31, -FAN_Y + 0.332))               # and a bar of light on the side of each that faces the window
    P.fan(c, FX, 0.0, 2.28, BACK - 0.01, half=0.355, pic="fan")
    # the crowned block, the memory beside it, the card along the foot
    bx, bz, bout = BLOCK
    P.pump(c, FA, bx, bz, top, r=0.32, out=bout, pic="cap", paint=P_PLATE)
    P.memory(c, FA, 0.12, 2.04, top, n=4, pitch=0.115, h=1.0, t=0.07, out=0.24, pic="ram")
    gx0, gx1, gz0, gz1, gd = GPU
    add("Gpu", c.t(K.GRAPHITE, 0.30, 0.75), box(gx0, gx1, -gd, TRAY - 0.02, gz0, gz1, e=0.03))
    c.picture("colour", "Gpu", FA, (gx0 + gx1) / 2, (gz0 + gz1) / 2, gx1 - gx0, gz1 - gz0, "gpu", depth=gd, tol=0.02, cos=0.9)
    add("NeonA", P_VIOLET, prism(UP, rect((gx0 + gx1) / 2, -gd + 0.10, gx1 - gx0 - 0.30, 0.05), gz1 - 0.02, gz1 + 0.012))
    add("Bracket", P_STEEL, box(BACK - 0.01, gx0 + 0.02, -gd - 0.03, TRAY, gz0 - 0.03, gz1 + 0.04, e=0.02))

    # the reservoir: lit fluid between banded caps, standing on its pump; two pale rings hold it
    tx, ty, tr, tz0, tz1, cap_h = TANK
    P.tank(c, tx, ty, tz0, tz1, tr, cap=P_PLATE, cap_h=cap_h, sides=24)
    for z in (tz0 + 0.07, tz1 - 0.13):
        add("Gold", P_GOLD, lathe(UP, tx, ty, [(tr + 0.06, z), (tr + 0.086, z + 0.012), (tr + 0.086, z + 0.048), (tr + 0.06, z + 0.06)], sides=24))
    for z in (1.78, 2.14):
        add("NeonB", P_PALE, ring(UP, ngon(tx, ty, tr + 0.075, 24), ngon(tx, ty, tr - 0.012, 24), z, z + 0.04))
    add("Drum", c.t(K.GRAPHITE, 0.30, 0.80), lathe(UP, tx, ty, [(0.29, Z_BASE + 0.02), (0.29, 1.03), (0.35, 1.06), (0.35, 1.23), (0.30, 1.27), (0.30, tz0 + 0.02)], sides=24))
    add("NeonA", P_VIOLET, ring(UP, ngon(tx, ty, 0.368, 24), ngon(tx, ty, 0.33, 24), 1.12, 1.17))

    # the loop, in hard tube: block to reservoir, block to pump, block to card. Gold where a tube enters anything
    into = tx - 0.29                                                                                                # where the loop's plane meets the reservoir's caps
    for path in ([(bx, LOOP, bz + 0.30), (bx, LOOP, tz1 - cap_h / 2), (into, LOOP, tz1 - cap_h / 2)],
                 [(bx + 0.30, LOOP, bz), (0.37, LOOP, bz), (0.37, LOOP, tz0 + cap_h / 2), (into, LOOP, tz0 + cap_h / 2)],
                 [(bx - 0.30, LOOP, bz), (-1.04, LOOP, bz), (-1.04, LOOP, gz1)]):
        P.tube(c, "NeonA", P_VIOLET, path, 0.060, radius=0.13, fit=P_GOLD, steps=5, sides=12)
    P.bundle(c, "Cables", [c.t(SLEEVE, 0.35, 0.90), c.t(K.WHITE, 0.45, 0.95)], [(gx1 - 0.10, 0.46, 1.50), (0.40, 0.46, 1.50), (0.40, 0.46, Z_BASE + 0.01)], 4, 0.066, r=0.031,
             spread=(0, 0, 0), nest=[(0, 0, 1), (1, 0, 1), (1, 0, 0)])
    return c.done()


def paint(p, c):
    jp = K.jp
    shell = p.part("Roof", "Base", "Frame", "Front")
    plate = p.part("Armour", "Feet", "Handles", "Crown", "Bracket", "Tank_Caps", "Pump")
    K.jp.brushed(p, p.part("Radiator"), axis=1, amount=0.10)                               # the radiator's fins, as fine lines
    steel = shell | plate
    gold = p.part("Gold", "Fittings")
    across = np.abs(p.N[..., 0]) > 0.7                                                       # faces that look along the PC: brushed upright
    tx, ty, tr, tz0, tz1, cap_h = TANK

    # colour first: steel brushed along its length, a slow drift of tone so no facet is one flat grey
    p.vary(shell, 0.045, 0.80, seed=4, warm=0.05)
    jp.brushed(p, steel & ~across, axis=0, amount=0.085)
    jp.brushed(p, steel & across, axis=2, amount=0.085, seed=5)
    K.jobs(p, c, "colour")

    # light and shadow; steel and gold catch the light on every edge and shine where they face it
    K.shade(p, occlusion=0.70, light=0.18, edge=0.0)
    p.edges(0.020, 0.40, mask=steel, colour=(1.0, 0.98, 1.0))
    p.edges(0.018, 0.34, mask=gold | p.part("Bolts"), colour=(1.0, 0.96, 0.82))
    p.edges(0.020, 0.20, mask=~(steel | gold | p.part("Bolts")))
    jp.gloss(p, steel, (0.35, -0.55, 0.76), power=9.0, amount=0.14, colour=(1.0, 0.97, 1.0))
    jp.gloss(p, gold, (0.35, -0.55, 0.76), power=6.0, amount=0.40)

    # what is lit is painted lit
    lit = K.lit(p)
    p.colour[lit] = p.base[lit]
    K.jobs(p, c, "lit")
    fluid = P.tank_paint(p, c, tx, ty, tz0 + cap_h, tz1 - cap_h, tr, level=0.88)
    p.occlude(0.25, tint=(0.40, 0.20, 0.75), mask=fluid)
    for name, hot in (("NeonA", (0.92, 0.85, 1.0)), ("NeonB", (1.0, 1.0, 1.0))):
        m = p.part(name)
        p.add(m, hot, 0.30 * (1.0 - jp.smooth(0.0, 0.03, np.where(np.isfinite(p.edge), p.edge, 1.0))))

    # and its light falls on what is near
    wall = ~(lit | p.part("Glass", "Vent*", "Deck"))
    outside = shell | p.part("Armour", "Feet", "Handles", "Crown", "Bolts", "Grips", "Soles")
    violet = p.part("NeonA", "Lit_Ram", "FanDisc", "Lit_Fluid")
    pale = p.part("NeonB")
    p.spill(violet, (0.62, 0.30, 1.0), radius=0.30, amount=0.45, onto=wall & ~outside, points=1000)
    p.spill(violet, (0.62, 0.30, 1.0), radius=0.09, amount=0.30, onto=wall & outside, points=1000)
    p.spill(pale, (0.84, 0.74, 1.0), radius=0.10, amount=0.30, onto=wall, points=400, seed=5)
    K.glass(p, tint=(0.045, 0.035, 0.075), sky=(0.74, 0.64, 1.0), streaks=((-1.0, 0.16, 0.46), (-0.40, 0.05, 0.30), (1.0, 0.24, 0.24)))
