"""Tier 5, the panoramic RGB gaming PC (after the user's fifth picture).

A dark case that is mostly window: glass down the side and round the front corner, so the whole
machine is on show. In order of importance: the three ring fans behind the front glass and the big
card standing upright with its own three; the pink and blue light that runs through all of it; then
the angular roof and base that frame the glass, each with a line of light and a vent of mesh.

The pink light leaves as NeonA, the blue as NeonB, the glass as Glass. Fans' blades, the boards, the
vents and both closed sides are pictures.
"""
import numpy as np

import pc_tiers_v3 as K
import pc_v3_parts as P
from pc_tiers_v3 import DOWN, FA, FF, FK, FX, UP, band, box, cutrect, kit, prism, rect, slab, slab_cut

N = 5
GLOW, GLOW2, SLEEVE = K.X[0], K.X[1], K.X[2]
X0, X1, Y0, Y1 = -1.70, 1.70, -1.05, 1.05
Z_BASE, Z_ROOF, Z_TOP, Z_STEP = 0.62, 2.80, 3.30, 3.10          # top of the base, underside of the roof, its two heights
IN = 0.03                                                          # walls and glass stand this far inside the roof's edge
TRAY = 0.80                                                        # the board's wall (y)
ROOF_FANS, FRONT_FANS, FAN_Y = (-1.02, -0.30, 0.42), (1.00, 1.71, 2.42), -0.11
GPU = (-1.30, 0.80, 0.98, 1.70, 0.50)                              # x0, x1, z0, z1, and how far its face stands from the middle (-y)

CORNER = [((1, -1, 0), 1.78)]                                      # the roof and base are sliced where the glass turns the corner
NEON = {"A": (255, 60, 170), "B": (60, 150, 255)}                  # the colours of its Neon meshes in Roblox
WEIGHTS = {"FanDisc": 1.5, "Board": 1.2, "Vent*": 1.3, "Feet": 0.6, "Lit_Ram": 1.4}


def pc():
    c = K.PC(N, Z_TOP)
    add = c.add
    P_SHELL, P_ARMOUR, P_BLACK = c.t(K.GRAPHITE, 0.10, 0.52), c.t(K.GUNMETAL, 0.45, 0.95), c.t(K.BLACK, 0.40, 0.85)
    P_STEEL, P_PINK, P_BLUE = c.t(K.STEEL, 0.35, 0.85), kit.flat(GLOW, 0.75), kit.flat(GLOW2, 0.75)

    # the roof: high over the board, stepping down towards the front; a line of light follows the step on both sides
    roof = c.body("Roof", slab_cut([(X0, Z_ROOF), (X1, Z_ROOF), (X1, 3.00), (1.58, Z_STEP), (0.66, Z_STEP), (0.44, Z_TOP), (-1.52, Z_TOP), (X0, 3.14)], Y0, Y1, 0.03, CORNER), P_SHELL)
    line = [(-1.38, 3.06), (0.28, 3.06), (0.47, 2.90), (1.30, 2.90)]
    for fr, sign in ((FA, 1), (FF, -1)):
        pts = [(sign * x, z) for x, z in line][::sign]
        roof.pocket(fr, Y1, band(pts, 0.12), 0.035)
        add("NeonA", P_PINK, prism(fr, band(pts, 0.066), Y1 - 0.025, Y1 + 0.004))
    roof.seat("Vent_Roof", UP, Z_TOP, cutrect(-0.56, 0.0, 1.64, 1.50, 0.08), kit.flat(K.DARK, 0.8), depth=0.04, proud=-0.012)
    c.picture("lit", "Vent_Roof", UP, -0.56, 0.0, 1.64, 1.50, "vent-roof", depth=Z_TOP - 0.012)
    roof.seat("Vent_Front", UP, Z_STEP, cutrect(1.12, 0.0, 0.72, 1.30, 0.06), kit.flat(K.DARK, 0.8), depth=0.04, proud=-0.012)
    c.picture("lit", "Vent_Front", UP, 1.12, 0.0, 0.72, 1.30, "vent-front", depth=Z_STEP - 0.012)
    add("Armour", P_ARMOUR, K.bench.plate(UP, [(-1.62, -0.98), (-1.46, -0.98), (-1.46, 0.98), (-1.62, 0.98)], Z_TOP - 0.02, Z_TOP + 0.03, 0.012))   # a bar across the back of the roof

    # the base: a vent of mesh under the glass, the blue line stepping down past it, a lighter plate where it has stepped
    base = c.body("Base", slab_cut([(-1.56, 0.16), (1.56, 0.16), (X1, 0.30), (X1, 0.50), (1.58, Z_BASE), (X0, Z_BASE), (X0, 0.30)], Y0, Y1, 0.03, CORNER), P_SHELL)
    low = [(-1.50, 0.555), (0.20, 0.555), (0.36, 0.40), (1.30, 0.40)]
    for fr, sign in ((FA, 1), (FF, -1)):
        pts = [(sign * x, z) for x, z in low][::sign]
        base.pocket(fr, Y1, band(pts, 0.105), 0.035)
        add("NeonB", P_BLUE, prism(fr, band(pts, 0.055), Y1 - 0.025, Y1 + 0.004))
    base.seat("Vent_Base", FA, Y1, cutrect(-0.78, 0.33, 1.24, 0.21, 0.05), kit.flat(K.DARK, 0.8), depth=0.04, proud=-0.012)
    c.picture("lit", "Vent_Base", FA, -0.78, 0.33, 1.24, 0.21, "vent-base", depth=Y1 - 0.012)
    add("Armour", P_ARMOUR, K.bench.plate(FA, [(0.52, 0.475), (1.34, 0.475), (1.34, 0.59), (0.41, 0.59)], Y1 - 0.02, Y1 + 0.03, 0.012))
    base.line("NeonA", FX, X1, 0.0, 0.40, 1.30, 0.10, P_PINK)
    add("NeonA", P_PINK, box(-0.95, 0.95, -1.00, -0.93, 0.085, 0.175, e=0.0))                                       # the light under the base
    foot = lambda x: slab([(x - 0.30, 0.20), (x - 0.19, 0.0), (x + 0.19, 0.0), (x + 0.30, 0.20)], -0.99, 0.99, e=0.02)   # noqa: E731
    add("Feet", c.t(K.GUNMETAL, 0.30, 0.70), foot(-1.20), foot(1.12))
    # lighter armour on the roof's shoulders, as the picture has: a plate each side at the back, one across the front edge
    for fr, sign in ((FA, 1), (FF, -1)):
        add("Armour", P_ARMOUR, K.bench.plate(fr, K.ccw([(sign * -1.64, 2.86), (sign * -1.46, 2.86), (sign * -1.46, 3.12), (sign * -1.52, 3.24), (sign * -1.64, 3.24)]), Y1 - 0.02, Y1 + 0.03, 0.012))
    add("Armour", P_ARMOUR, K.bench.plate(FX, [(-0.62, 2.86), (0.80, 2.86), (0.72, 2.96), (-0.54, 2.96)], X1 - 0.02, X1 + 0.03, 0.012))

    # the two closed walls, and the glass round the other two
    add("Rear", P_SHELL, box(X0 + IN, -1.52, Y0 + IN, Y1 - IN, Z_BASE - 0.02, Z_ROOF + 0.02, e=0.0))
    c.picture("colour", "Rear", FK, 0.0, 1.71, 2.04, 2.22, "rear", depth=-(X0 + IN))
    add("Far", P_SHELL, box(-1.52, X1 - IN, TRAY, Y1 - IN, Z_BASE - 0.02, Z_ROOF + 0.02, e=0.0))
    c.picture("colour", "Far", FF, -0.075, 1.71, 3.19, 2.22, "side", depth=Y1 - IN)
    gx, gy = X1 - 0.04, Y0 + IN
    plan = [(-1.52, gy), (1.43, gy), (gx, gy + 0.23), (gx, TRAY)]
    add("Glass", kit.flat(K.DARK, 0.5), K.sheet([[(a[0], a[1], Z_BASE), (b[0], b[1], Z_BASE), (b[0], b[1], Z_ROOF), (a[0], a[1], Z_ROOF)] for a, b in zip(plan, plan[1:])]))

    # inside. The supply's cover along the floor, with the blue line along its edge
    add("Shroud", P_BLACK, box(-1.52, 1.36, -0.92, TRAY, Z_BASE - 0.02, 0.92, e=0.02))
    add("NeonB", P_BLUE, prism(FA, rect(-0.08, 0.895, 2.70, 0.035), 0.915, 0.928))
    # the board on its wall, and what stands on it
    d = -TRAY
    P.board(c, FA, -0.45, 1.85, 1.74, 1.74, d)
    top = d + 0.04
    add("Covers", c.t(K.GRAPHITE, 0.45, 0.90), prism(FA, cutrect(-1.26, 2.19, 0.32, 0.94, 0.07), top, top + 0.34),          # over the sockets
        prism(FA, cutrect(-0.61, 2.54, 0.80, 0.24, 0.05), top, top + 0.22))                                               # and the heat sink above the pump
    add("NeonA", P_PINK, prism(FA, rect(-1.26, 2.19, 0.045, 0.66), top + 0.33, top + 0.352))
    P.pump(c, FA, -0.55, 1.98, top, r=0.27, out=0.30, pic="cap")
    P.memory(c, FA, 0.02, 1.98, top, n=4, pitch=0.115, h=1.0, t=0.07, out=0.30, pic="ram")
    # the card, upright on a bracket, its three fans facing the glass
    gx0, gx1, gz0, gz1, gd = GPU
    card = c.body("Gpu", box(gx0, gx1, -gd, -gd + 0.28, gz0, gz1, e=0.03), c.t(K.GRAPHITE, 0.30, 0.70))
    for x in (-0.94, -0.25, 0.44):
        P.well_fan(c, card, FA, gd, x, (gz0 + gz1) / 2, r=0.285, depth=0.08, pic="fan-gpu")
    c.picture("colour", "Gpu", FA, (gx0 + gx1) / 2, (gz0 + gz1) / 2, gx1 - gx0, gz1 - gz0, "gpu", depth=gd, tol=0.02, cos=0.9)
    add("NeonA", P_PINK, prism(UP, rect(-0.25, -gd + 0.14, 1.70, 0.07), gz1 - 0.02, gz1 + 0.012))
    add("Bracket", P_STEEL, box(-1.52, gx0 + 0.02, -gd - 0.03, TRAY, gz0 - 0.03, gz1 + 0.04, e=0.02))
    add("Covers", P_BLACK, box(-0.70, 0.30, -gd + 0.27, TRAY - 0.03, 1.02, 1.07, e=0.0))                                    # the riser's ribbon, card to board
    P.bundle(c, "Cables", [c.t(SLEEVE, 0.35, 0.85), c.t(K.BLACK, 0.5, 0.95)], [(0.70, -0.36, 1.50), (1.06, -0.36, 1.50), (1.06, -0.36, 0.90)],
             6, 0.075, r=0.031, spread=(0, 0, 0), nest=[(0, 0, 1), (1, 0, 1), (1, 0, 0)])
    add("Combs", P_BLACK, box(0.83, 1.29, -0.41, -0.31, 1.10, 1.16, e=0.0))
    P.bundle(c, "Cables", [c.t(K.BLACK, 0.5, 0.95), c.t(SLEEVE, 0.35, 0.85)], [(0.74, 0.78, 2.46), (0.74, 0.62, 2.32), (0.74, 0.62, 1.22), (0.74, 0.78, 1.08)],
             5, 0.07, r=0.03, spread=(1, 0, 0), radius=0.10)
    # fans: three behind the front glass (blue), three under the roof and one on the back wall (pink)
    for z in FRONT_FANS:
        P.fan(c, FX, FAN_Y, z, 1.40, half=0.355, pic="fan-b", light="NeonB")
    for x in ROOF_FANS:
        P.fan(c, DOWN, -x, FAN_Y, -Z_ROOF - 0.01, half=0.355, depth=0.21, pic="fan-a")
    P.fan(c, FX, FAN_Y, 2.13, -1.53, half=0.355, pic="fan-a")
    add("Covers", P_BLACK, box(0.80, 1.36, FAN_Y - 0.355, FAN_Y + 0.355, 2.59, Z_ROOF + 0.01, e=0.02))                      # the radiator's end tank
    for z, y, x1 in ((2.06, -0.12, 1.00), (1.90, -0.27, 1.17)):                                                           # the pump's two hoses, up to the tank
        P.tube(c, "Hoses", c.t(K.RUBBER, 0.5, 1.0), [(-0.36, -top - 0.29, z), (-0.36, y, z), (x1, y, z), (x1, y, 2.60)], 0.055, radius=0.30, fit=P_STEEL)
    return c.done()


def paint(p, c):
    shell = p.part("Roof", "Base", "Rear", "Far", "Feet")
    armour = p.part("Armour", "Bracket", "Fittings")
    inside = p.part("Shroud", "Covers", "Gpu", "Pump", "Ram", "Board", "Fan", "Combs")

    # colour first
    p.vary(shell, 0.05, 0.6, warm=0.04)
    K.jp.brushed(p, armour, axis=0, amount=0.07)
    K.jobs(p, c, "colour")

    # light and shadow
    K.shade(p, occlusion=0.70, light=0.20, edge=0.24)
    p.edges(0.020, 0.30, mask=armour, colour=(0.85, 0.90, 1.0))

    # what is lit is painted lit
    lit = K.lit(p)
    p.colour[lit] = p.base[lit]
    K.jobs(p, c, "lit")
    for name, hot in (("NeonA", (1.0, 0.85, 1.0)), ("NeonB", (0.85, 0.97, 1.0))):
        m = p.part(name)
        p.add(m, hot, 0.30 * (1.0 - K.jp.smooth(0.0, 0.03, np.where(np.isfinite(p.edge), p.edge, 1.0))))

    # and its light falls on what is near
    wall = ~(lit | p.part("Glass", "Vent*"))
    outside = shell | armour
    pink, blue = p.part("NeonA", "Lit_Ram") | (p.part("FanDisc") & (p.P[..., 0] < 1.2)), p.part("NeonB") | (p.part("FanDisc") & (p.P[..., 0] > 1.2))
    p.spill(pink, (1.0, 0.25, 0.92), radius=0.30, amount=0.45, onto=wall & ~outside, points=900)
    p.spill(blue, (0.30, 0.62, 1.0), radius=0.30, amount=0.45, onto=wall & ~outside, points=700, seed=5)
    p.spill(pink, (1.0, 0.25, 0.92), radius=0.09, amount=0.30, onto=outside, points=900)        # outside, only a halo close to each line
    p.spill(blue, (0.30, 0.62, 1.0), radius=0.09, amount=0.30, onto=outside, points=700, seed=5)
    K.glass(p)
