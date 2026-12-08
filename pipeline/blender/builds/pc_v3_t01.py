"""Tier 1, the retro beige office PC (after the user's first picture).

An upright tower of the 1990s: painted steel behind a moulded front that stands a little proud all
round. In order of importance: the front's big scooped panel, with the pale disc drive and the dark
diskette drive in it; the curved louvres below; the round power button and its green lamp. All of it
the yellowed beige these machines turned, kept clean: a warm drift of colour, no stains or scratches.

One mesh. The side's vent slots, the power sign, the tray's outline and the back are pictures.
"""
import numpy as np

import pc_tiers_v3 as K
from pc_tiers_v3 import FA, FF, FK, FX, band, box, kit, lathe, ngon, prism, rect, ring

N = 1
GLOW, CASE, BEZEL, DRIVE, FLOPPY = K.X[0], K.X[1], K.X[2], K.X[3], K.X[4]
XF, XB, HALF, TOP = 1.35, -1.35, 0.60, 2.72               # the bezel's face, the back, half the case's width, its top
FACE = XF                                                 # depth of the bezel's face in FX
SCOOP = 0.07                                              # how deep the scooped panel lies
BTN = (0.36, 1.10)                                        # the power button
VENT = (-0.62, 1.78, 0.46, 1.10)                          # the side's slots: x, z, width, height

WEIGHTS = {"Bezel": 1.25, "Drive": 1.4, "Floppy": 1.4, "Button": 1.6, "Feet": 0.6}


def scoop():
    """The scooped panel's outline: square shoulders, a foot that sags in a curve."""
    foot = [(-0.52 + 1.04 * k / 12, 1.46 - 0.10 * (1 - (2 * k / 12 - 1) ** 2)) for k in range(13)]
    return foot + [(0.52, 2.54), (0.46, 2.60), (-0.46, 2.60), (-0.52, 2.54)]


def pc():
    c = K.PC(N, 2.80)
    add = c.add
    P_CASE, P_BEZEL, P_PANEL = c.t(CASE, 0.42, 0.86), c.t(BEZEL, 0.50, 0.95), c.t(BEZEL, 0.34, 0.72)
    P_DRIVE, P_FLOPPY = c.t(DRIVE, 0.50, 0.95), c.t(FLOPPY, 0.40, 0.85)

    # the case, and the moulded front standing proud of it all round
    add("Case", P_CASE, box(XB, 1.06, -HALF, HALF, 0.07, TOP, e=0.025))
    c.picture("colour", "Case", FA, *VENT, "vents", depth=HALF)
    c.picture("colour", "Case", FK, 0.0, 1.395, 1.16, 2.58, "rear", depth=-XB)
    bezel = c.body("Bezel", kit.slab(FX, K.rrect(0.0, 1.41, 1.30, 2.76, 0.15, steps=4), 1.03, FACE, front=0.07), P_BEZEL, floor=P_PANEL)
    bezel.pocket(FX, FACE, scoop(), SCOOP)
    add("Feet", c.t(K.RUBBER, 0.5, 1.0), *[box(x - 0.14, x + 0.14, y - 0.11, y + 0.11, 0.0, 0.09, e=0.02) for x in (-1.05, 0.75) for y in (-0.42, 0.42)])

    # in the scoop: the disc drive, pale; the diskette drive, dark
    floor = FACE - SCOOP
    add("Drive", P_DRIVE, K.bench.plate(FX, rect(0.0, 2.27, 0.92, 0.42), floor - 0.01, floor + 0.05, 0.012))
    c.picture("colour", "Drive", FX, 0.0, 2.27, 0.92, 0.42, "drive", depth=floor + 0.05)
    add("Drive", c.t(DRIVE, 0.30, 0.72), K.bench.plate(FX, rect(0.31, 2.125, 0.17, 0.075), floor + 0.04, floor + 0.064, 0.008))        # its eject button
    add("Floppy", None, K.bench.sunk(FX, rect(0.0, 1.76, 0.80, 0.28), floor - 0.01, floor + 0.045, [rect(-0.05, 1.80, 0.58, 0.045), rect(-0.05, 1.725, 0.20, 0.05)], 0.010, P_FLOPPY))
    add("Floppy", c.t(FLOPPY, 0.55, 1.0), K.bench.plate(FX, rect(0.28, 1.70, 0.13, 0.065), floor + 0.035, floor + 0.062, 0.008))
    # below it: the power button in its ring, and the lamp
    add("Button", P_PANEL, ring(FX, ngon(*BTN, 0.130, 20), ngon(*BTN, 0.098, 20), FACE - 0.01, FACE + 0.022))
    add("Button", c.t(BEZEL, 0.62, 1.0), K.knob(FX, *BTN, FACE - 0.01, 0.092, 0.036, 20))
    c.picture("colour", "Button", FX, *BTN, 0.15, 0.15, "power", depth=FACE + 0.026, tol=0.01, cos=0.9)
    add("Lit_Lamp", kit.flat(GLOW, 0.85), lathe(FX, 0.13, 1.10, [(0.040, FACE - 0.01), (0.040, FACE + 0.012), (0.026, FACE + 0.030), (0.0, FACE + 0.034)], sides=12))
    c.picture("colour", "Bezel", FX, -0.44, 1.10, 0.20, 0.125, "badge", depth=FACE, tol=0.01, cos=0.9)

    # the louvres: curved slats across a dark opening
    bezel.pocket(FX, FACE, K.rrect(0.0, 0.50, 0.94, 0.64, 0.07, steps=3), 0.11)
    for k in range(5):
        zc = 0.27 + 0.115 * k
        pts = [(-0.49 + 0.98 * i / 10, zc - 0.045 * (1 - (2 * i / 10 - 1) ** 2)) for i in range(11)]
        add("Louvres", P_BEZEL, prism(FX, band(pts, 0.066), FACE - 0.12, FACE - 0.014))
    return c.done()


def paint(p, c):
    jp = K.jp
    case, drive, floppy = p.part("Case"), p.part("Drive"), p.part("Floppy")
    moulded = p.part("Bezel", "Louvres", "Button")
    beige = case | moulded | drive

    # colour first: yellowed unevenly, as old plastic is, a little deeper towards the top and the corners
    p.vary(beige, 0.030, 0.90, seed=3, warm=0.08)
    p.tint(beige, (1.0, 0.93, 0.76), 0.20 * jp.smooth(1.2, 2.8, p.P[..., 2]))
    K.jobs(p, c, "colour")
    jp.seam(p, case & p.facing(FA.n), p.P[..., 0], 0.96, width=0.014, depth=0.45)         # the side panels' joins
    jp.seam(p, case & p.facing(FF.n), p.P[..., 0], 0.96, width=0.014, depth=0.45)
    jp.seam(p, case & (np.abs(p.N[..., 0]) < 0.5), p.P[..., 0], -1.22, width=0.012, depth=0.35)

    # light and shadow; dust the colour of old plastic gathers in the hollows
    K.shade(p, occlusion=0.62, light=0.20, edge=0.22, width=0.024)
    p.occlude(0.22, tint=(0.62, 0.42, 0.20), gamma=0.7, mask=beige)
    p.edges(0.030, 0.20, mask=moulded, colour=(1.0, 0.98, 0.90))
    jp.gloss(p, p.part("Button") & p.facing(FX.n, 0.6), (0.9, -0.3, 0.5), power=6.0, amount=0.16)

    # the lamp is lit
    lamp = p.part("Lit_Lamp")
    p.colour[lamp] = p.base[lamp]
    jp.gloss(p, lamp, (0.8, -0.35, 0.6), power=5.0, amount=0.75, colour=(1.0, 1.0, 0.85))
    p.spill(lamp, (0.55, 1.0, 0.20), radius=0.07, amount=0.45, onto=moulded)
