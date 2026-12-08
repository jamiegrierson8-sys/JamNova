"""Tier 2, the basic black office tower (after the user's second picture).

The plain machine every office had next: a black steel box behind a moulded front whose corners are
cut, not rounded. In order of importance: the front, a frame with the drive bays let into its upper
half and wide louvres into its lower; the row between them, a strip of sockets and the square power
button with its two lamps; then the steel sides, each a separate sheet held by four screws, the
show side pierced by a square of square holes.

One mesh. Black here is charcoal: cool light on edges and planes, satin plastic against matt steel.
The holes, the sockets, the drive's lines, the signs and the back are pictures.
"""
import numpy as np

import pc_tiers_v3 as K
from pc_tiers_v3 import FA, FF, FK, FX, box, cutrect, kit, prism, rect

N = 2
GLOW, AMBER, CASE, FRAME, PANEL = K.X[0], K.X[1], K.X[2], K.X[3], K.X[4]
XB, XC, FACE = -1.40, 1.06, 1.40                          # the back, the steel case's front, the moulded front's face
HALF, TOP = 0.59, 2.94                                    # half the case's width, its top
BAYS, DEEP = 0.05, 0.13                                   # how deep the bays lie in the front, and the louvres' opening
SIDE = HALF + 0.018                                       # the side sheets' face
VENT = (-0.72, 1.02, 0.62, 0.80)                          # the side's holes: x, z, width, height
BTN = (0.355, 1.74)                                       # the power button

WEIGHTS = {"Bezel": 1.2, "Drive": 1.4, "Ports": 1.8, "Button": 1.8, "Feet": 0.6, "Screws": 0.7}


def pc():
    c = K.PC(N, 3.0)
    add = c.add
    P_CASE, P_SIDE, P_FRAME = c.t(CASE, 0.04, 0.40), c.t(CASE, 0.14, 0.58), c.t(FRAME, 0.08, 0.48)
    P_PANEL, P_GLOSS = c.t(PANEL, 0.16, 0.58), c.t(PANEL, 0.0, 0.30)

    # the steel case, a sheet on each side held by four screws, and two rubber skids under it
    add("Case", P_CASE, box(XB, XC, -HALF, HALF, 0.10, TOP, e=0.02))
    c.picture("colour", "Case", FK, 0.0, 1.52, 1.18, 2.84, "rear", depth=-XB)
    for fr, sign in ((FA, 1), (FF, -1)):
        add("Side", P_SIDE, K.bench.plate(fr, rect(sign * -0.18, 1.54, 2.32, 2.62), HALF - 0.02, SIDE, 0.012))
        add("Screws", kit.flat(K.GUNMETAL, 0.70), *[K.bolt(fr, sign * x, z, SIDE, 0.036) for x in (-1.24, 0.88) for z in (0.36, 2.72)])
    c.picture("colour", "Side", FA, *VENT, "vent", depth=SIDE)
    add("Feet", c.t(K.RUBBER, 0.5, 1.0), *[box(x - 0.20, x + 0.20, -0.56, 0.56, 0.0, 0.12, e=0.02, bottom=0.035) for x in (-1.12, 1.14)])

    # the moulded front: cut corners, standing proud of the case all round; the bays and the louvres are let into it
    bezel = c.body("Bezel", kit.slab(FX, cutrect(0.0, 1.53, 1.25, 2.90, 0.13), 1.03, FACE, front=0.06), P_FRAME, floor=P_PANEL)
    bezel.pocket(FX, FACE, cutrect(0.0, 2.13, 1.02, 1.40, 0.03), BAYS)
    bezel.pocket(FX, FACE, cutrect(0.0, 0.78, 1.02, 0.90, 0.03), DEEP)
    c.picture("colour", "Bezel", FX, 0.0, 0.215, 0.15, 0.15, "mark", depth=FACE, tol=0.01, cos=0.9)

    # in the bays: the disc drive, a blank, the strip of sockets, the power button and its lamps
    floor = FACE - BAYS
    plate = lambda cx, cz, w, h, out=0.036: K.bench.plate(FX, rect(cx, cz, w, h), floor - 0.01, floor + out, 0.010)    # noqa: E731
    add("Drive", P_PANEL, plate(0.0, 2.57, 0.98, 0.42))
    c.picture("colour", "Drive", FX, 0.0, 2.57, 0.98, 0.42, "drive", depth=floor + 0.036)
    add("Button", c.t(PANEL, 0.40, 0.85), K.bench.plate(FX, rect(0.345, 2.43, 0.16, 0.075), floor + 0.026, floor + 0.056, 0.008))   # its eject button
    c.picture("colour", "Button", FX, 0.345, 2.43, 0.13, 0.065, "eject", depth=floor + 0.056, tol=0.01, cos=0.9)
    add("Blank", P_PANEL, plate(0.0, 2.125, 0.98, 0.39))
    add("Ports", P_GLOSS, plate(-0.15, BTN[1] - 0.04, 0.68, 0.29, 0.028))
    c.picture("colour", "Ports", FX, -0.15, BTN[1] - 0.04, 0.60, 0.18, "ports", depth=floor + 0.028)
    add("Blank", P_GLOSS, K.bench.plate(FX, K.rrect(*BTN, 0.265, 0.265, 0.03, steps=2), floor - 0.01, floor + 0.016, 0.006))   # the button's surround
    add("Button", c.t(PANEL, 0.45, 0.95), K.bench.plate(FX, K.rrect(*BTN, 0.205, 0.205, 0.03, steps=2), floor + 0.006, floor + 0.050, 0.012))
    c.picture("colour", "Button", FX, *BTN, 0.15, 0.15, "power", depth=floor + 0.050, tol=0.01, cos=0.9)
    add("Lit_Lamp", kit.flat(GLOW, 0.85), K.bench.plate(FX, rect(0.318, 1.535, 0.048, 0.032), floor - 0.01, floor + 0.018, 0.006))
    add("Lit_Disk", kit.flat(AMBER, 0.85), K.bench.plate(FX, rect(0.392, 1.535, 0.048, 0.032), floor - 0.01, floor + 0.018, 0.006))

    # the louvres: seven wide slats sloping down to the front, across a dark opening
    back = FACE - DEEP
    add("Vent_Back", kit.flat(K.DARK, 0.5), prism(FX, cutrect(0.0, 0.78, 1.02, 0.90, 0.03), back - 0.005, back + 0.012))
    for k in range(7):
        z = 0.365 + 0.121 * k
        add("Louvres", P_FRAME, prism(FA, K.ccw([(FACE - 0.124, z + 0.075), (FACE - 0.016, z), (FACE - 0.016, z + 0.036), (FACE - 0.124, z + 0.111)]), -0.52, 0.52))
    return c.done()


def paint(p, c):
    jp = K.jp
    steel = p.part("Case", "Side")
    frame = p.part("Bezel", "Louvres")
    inset = p.part("Drive", "Blank", "Ports", "Button")
    front = p.facing(FX.n, 0.6)

    # colour first: steel drifts a little; the plastic is even
    p.vary(steel, 0.05, 0.8, seed=3)
    K.jobs(p, c, "colour")
    jp.seam(p, p.part("Bezel") & front & (np.abs(p.P[..., 1]) < 0.52), p.P[..., 2], 1.325, width=0.012, depth=0.5)       # where the lower panel begins
    jp.seam(p, p.part("Case") & (p.N[..., 2] > 0.5), p.P[..., 0], -1.20, width=0.012, depth=0.4)                         # the top sheet's fold at the back

    # light and shadow: cool, so black reads as a surface
    K.shade(p, occlusion=0.66, light=0.20, edge=0.0)
    p.edges(0.022, 0.30, mask=frame | inset, colour=(0.74, 0.84, 1.0))
    p.edges(0.020, 0.22, mask=steel, colour=(0.80, 0.88, 1.0))
    p.edges(0.016, 0.30, mask=p.part("Screws"))
    p.sheen((frame | inset) & front, (0.0, 0.5, 0.866), 2.25, 0.55, amount=0.10, colour=(0.75, 0.85, 1.0))            # satin plastic: a soft band across the front
    for n in (FA.n, FF.n):
        p.sheen(p.part("Side") & p.facing(n, 0.6), (0.6, 0.0, 0.8), 1.75, 0.80, amount=0.07, colour=(0.75, 0.85, 1.0))
    jp.gloss(p, p.part("Ports") & front, (0.9, -0.3, 0.5), power=5.0, amount=0.10, colour=(0.8, 0.9, 1.0))

    # the lamps are lit
    for name, colour in (("Lit_Lamp", (0.45, 1.0, 0.30)), ("Lit_Disk", (1.0, 0.70, 0.20))):
        lamp = p.part(name)
        p.colour[lamp] = p.base[lamp]
        jp.gloss(p, lamp, (0.8, -0.35, 0.6), power=5.0, amount=0.6, colour=(1.0, 1.0, 0.9))
        p.spill(lamp, colour, radius=0.06, amount=0.40, onto=frame | inset)
