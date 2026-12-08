"""Tier 10, the futuristic camera (after the sci-fi pack: white shell over a slate chassis, heavy
chamfers, eight-sided housings, yellow frames, lines of blue light, pink displays).

In order of importance: the lens, in an eight-sided white shroud with a ring of light at its mouth
and an iris of light in its glass; the finder, a sheet of pink light held over the crown; the seam
of light that runs right round the shell; then the grip with its cells of charge, and the display.

The lines of light (the seam, the two rings in the lens) leave the main mesh as one piece (SPLIT),
proposed for Neon in Studio like tier 9's pipe. Everything else lit is painted lit. Displays, the
finder's target, the cells, lettering and the shell's panel seams are pictures, not geometry.
"""
import math

import numpy as np

from mathutils import Vector

import camera_tiers_v10 as c10
from camera_tiers_v10 import (DARK, FF, FK, FX, RUBBER, SKY, STEEL, UP, YELLOW, Frame, arc, box, cutrect, disc, inset, kit, knob, lathe,
                              ngon, prism, rect, ribbed, ring, rrect)

N = 10
SHELL, MAGENTA, ORANGE, DEEP = (0, 3), (3, 2), (1, 1), (6, 2)          # this camera's cells (camera_v10_t10_art.py)
LY, LZ = 0.30, 0.80                                                     # the lens axis
GLASS = 0.46
Y0, Y1, ZT = -1.20, 1.30, 1.60                                          # the shell: across, and its top
GX, GY = 0.16, -1.36                                                    # the grip's axis
_S = Vector((0.20, 0.0, 0.16)).normalized()
FS = Frame((0.36, LY, 1.76), tuple(_S), up=(-_S.z, 0.0, _S.x))          # the crown's sloping front
_H = Vector((-0.97, 0.0, 0.24)).normalized()
FH = Frame((-0.34, LY, 2.24), tuple(_H), up=(_H.z, 0.0, -_H.x))         # the finder: leaning back, facing whoever holds the camera
FHB = Frame((-0.34, LY, 2.24), tuple(-_H), up=(_H.z, 0.0, -_H.x))       # and its other side
HW, HH = 1.00, 0.58

WEIGHTS = {"Face": 1.5, "Lens_Glass": 2.4, "Screen": 2.6, "Holo": 2.0, "Cells": 1.6, "Sensor": 1.6, "Dial": 1.5, "Lens_Grip": 0.7}
SPLIT = {"Neon": ["Glow"]}


def outline(ct=0.30, cb=0.22):
    """The shell seen from the front: a wide slab with its four corners cut, the top two more."""
    return [(Y0 + cb, 0.0), (Y1 - cb, 0.0), (Y1, cb), (Y1, ZT - ct), (Y1 - ct, ZT), (Y0 + ct, ZT), (Y0, ZT - ct), (Y0, cb)]


def mirror(pts):
    return [(-x, y) for x, y in pts][::-1]


def octagon(r, cx=LY, cy=LZ):
    return arc(cx, cy, r / math.cos(math.radians(22.5)), 22.5, 382.5, 8)[:-1]


def camera():
    c = c10.Cam(N, 2.5)
    add = c.add
    P_SHELL, P_SHELL_LO = c.t(SHELL, 0.42, 0.92), c.t(SHELL, 0.32, 0.84)
    P_SLATE, P_SLATE_DK = c.t(DARK, 0.25, 0.80), c.t(DARK, 0.05, 0.45)
    P_GLOW, P_PINK, P_YEL = kit.flat(SKY, 0.85), kit.flat(MAGENTA, 0.8), c.t(YELLOW, 0.60, 1.0)
    P_STEEL, P_ORANGE, P_GLASS = c.t(STEEL, 0.35, 0.90), c.t(ORANGE, 0.50, 1.0), kit.flat(DEEP, 0.5)
    O = outline()

    # the shell: two halves, front and back, and a seam of light between them all the way round
    front = c.body("Shell_Front", kit.loft(FX, [(O, 0.04), (O, 0.50), (inset(O, 0.06), 0.56)]), P_SHELL)
    back = c.body("Shell_Back", kit.loft(FK, [(mirror(O), 0.04), (mirror(O), 0.50), (inset(mirror(O), 0.06), 0.56)]), P_SHELL)
    add("Glow", P_GLOW, ring(FX, inset(O, 0.02), inset(O, 0.16), -0.045, 0.045))
    front.seat("Face", FX, 0.56, inset(O, 0.19), P_SLATE, depth=0.05, proud=0.0)                                # the dark face the lens stands on

    add("Bolts", P_STEEL, *[c10.stud(FX, x, y, 0.045, 0.56, 8) for x, y in inset(O, 0.125)],
        *[c10.stud(FK, x, y, 0.045, 0.56, 8) for x, y in inset(mirror(O), 0.125)])

    # the grip: a slate column forward of the shell, capped in white; its charge shows in a slot down its front
    grip = c.body("Grip", kit.loft(UP, [(cutrect(GX, GY, 1.04, 0.62, 0.18), 0.04), (cutrect(GX, GY, 1.04, 0.62, 0.18), 1.40)]), P_SLATE)
    grip.seat("Cells", FX, GX + 0.52, rect(GY, 0.74, 0.20, 0.84), P_GLASS, depth=0.04, proud=0.0)
    add("Grip_Cap", P_SHELL, kit.loft(UP, [(cutrect(GX, GY, 1.12, 0.70, 0.20), 1.38), (cutrect(GX, GY, 1.12, 0.70, 0.20), 1.52), (cutrect(GX, GY, 1.00, 0.58, 0.16), 1.60)]))
    add("Grip_Foot", P_SHELL_LO, kit.loft(UP, [(cutrect(GX, GY, 1.00, 0.58, 0.16), 0.0), (cutrect(GX, GY, 1.12, 0.70, 0.20), 0.06), (cutrect(GX, GY, 1.12, 0.70, 0.20), 0.20)]))
    for z0, z1 in ((0.20, 0.255), (1.325, 1.38)):                                                                # a line of light under the cap and over the foot
        add("Glow", P_GLOW, ring(UP, cutrect(GX, GY, 1.075, 0.655, 0.185), cutrect(GX, GY, 0.90, 0.48, 0.14), z0, z1))
    add("Accent", P_YEL, disc(UP, GX + 0.22, GY, 1.60, 1.635, 0.17, 20))                                         # the shutter button on its yellow seat
    add("Button", P_SHELL, knob(UP, GX + 0.22, GY, 1.635, 0.125, 0.07, 20))

    # the crown, with a strip of dark glass across its sloping front, and the finder held over it
    crown = c.body("Crown", kit.loft(UP, [(cutrect(0.02, LY, 0.84, 0.92, 0.16), 1.58), (cutrect(0.02, LY, 0.84, 0.92, 0.16), 1.66),
                                         (cutrect(-0.04, LY, 0.64, 0.72, 0.12), 1.86)]), P_SHELL)
    crown.seat("Sensor", FS, 0.0, rect(0.0, 0.0, 0.46, 0.13), P_GLASS, depth=0.03, proud=0.0)
    add("Glow", P_GLOW, ring(UP, cutrect(0.02, LY, 0.91, 0.99, 0.175), cutrect(0.02, LY, 0.70, 0.78, 0.12), 1.60, 1.632))   # the crown stands on light
    add("Stem", P_SLATE, box(-0.46, -0.24, LY - 0.30, LY + 0.30, 1.84, 1.98, c=0.04), box(-0.50, -0.30, LY - 0.20, LY + 0.20, 1.92, 2.06, c=0.03))
    add("Holo", P_PINK, prism(FH, rrect(0.0, 0.0, HW, HH, 0.07), -0.018, 0.018))
    add("Accent", P_YEL, ring(FH, rrect(0.0, 0.0, HW + 0.05, HH + 0.05, 0.09), rrect(0.0, 0.0, HW - 0.03, HH - 0.03, 0.06), -0.032, 0.032))

    # the lens: an eight-sided shroud, a ring of light at its mouth, a short barrel, glass that is one painted dome
    bt = lambda cell, lo, hi: kit.tone(cell, LZ - 0.75, LZ + 0.75, lo, hi, 0.0)                                  # noqa: E731
    add("Accent", bt(YELLOW, 0.55, 1.0), ring(FX, octagon(0.78), octagon(0.66), 0.50, 0.585))
    add("Lens_Shroud", bt(SHELL, 0.36, 0.94), ring(FX, octagon(0.72), octagon(0.585), 0.52, 0.90), ring(FX, octagon(0.675), octagon(0.585), 0.90, 0.95))
    add("Glow", P_GLOW, ring(FX, ngon(LY, LZ, 0.60, 32), ngon(LY, LZ, 0.50, 32), 0.80, 0.915))
    add("Lens_Barrel", bt(DARK, 0.10, 0.60), lathe(FX, LY, LZ, [(0.555, 0.60), (0.555, 0.98)], sides=32))
    add("Lens_Grip", bt(RUBBER, 0.15, 0.70), ribbed(FX, LY, LZ, 0.585, 20, 0.98, 1.16, depth=0.035, inner=0.16))
    R, x, D = 0.62, 1.16, 1.40
    add("Lens_Front", bt(SHELL, 0.36, 0.94), lathe(FX, LY, LZ, [(0.57, x), (0.60, x + 0.03), (R, D - 0.10)], sides=32),
        ring(FX, ngon(LY, LZ, R, 32), ngon(LY, LZ, R - 0.06, 32), D - 0.10, D), ring(FX, ngon(LY, LZ, R + 0.025, 32), ngon(LY, LZ, R - 0.03, 32), D - 0.07, D + 0.012))
    add("Lens_Dark", DARK, lathe(FX, LY, LZ, [(R - 0.055, x), (R - 0.055, D - 0.13)], sides=32))
    add("Glow", P_GLOW, ring(FX, ngon(LY, LZ, R - 0.055, 32), ngon(LY, LZ, R - 0.115, 32), D - 0.135, D - 0.06))
    add("Lens_Bezel", bt(DARK, 0.0, 0.45), ring(FX, ngon(LY, LZ, R - 0.11, 32), ngon(LY, LZ, GLASS - 0.01, 32), D - 0.145, D - 0.105))
    add("Lens_Glass", kit.flat(DEEP, 0.6), lathe(FX, LY, LZ, [(GLASS, D - 0.125), (GLASS, D - 0.10), (GLASS * 0.80, D - 0.062)], sides=32))

    # the back: a wide display (a picture), a wheel and two keys beside it
    back.seat("Screen_Bezel", FK, 0.56, cutrect(-0.24, 0.80, 1.58, 0.98, 0.10), c.t(RUBBER, 0.10, 0.45), slots=[rect(-0.24, 0.80, 1.42, 0.82)], depth=0.06, sdepth=0.06)
    add("Screen", P_GLASS, prism(FK, rect(-0.24, 0.80, 1.39, 0.79), 0.517, 0.545))
    add("Dial", P_GLASS, disc(FK, 0.84, 1.04, 0.55, 0.60, 0.19, 24))
    add("Keys", P_SLATE, *[knob(FK, 0.84, z, 0.55, 0.085, 0.05, 12) for z in (0.66, 0.42)])

    # the far end: a carrying loop in steel with orange collars
    path = kit.fillet([(0.28, Y1 - 0.02, 0.44), (0.28, Y1 + 0.32, 0.44), (0.28, Y1 + 0.32, 1.16), (0.28, Y1 - 0.02, 1.16)], 0.16, steps=5)
    add("Loop", P_STEEL, kit.pipe(path, 0.055, sides=10))
    for z in (0.44, 1.16):
        add("Collar", P_ORANGE, lathe(Frame((0.28, Y1, z), (0, 1, 0)), 0, 0, [(0.10, -0.01), (0.10, 0.07), (0.08, 0.10)], sides=12))
    return c.done()


def paint(p):
    art = lambda name: c10.art(N, name)                                                                         # noqa: E731
    shell = p.part("Shell_*", "Crown", "Grip_Cap", "Grip_Foot", "Lens_Shroud", "Lens_Front", "Button")
    slate = p.part("Face", "Grip", "Stem", "Lens_Barrel", "Lens_Bezel", "Keys", "Screen_Bezel")
    glow = p.part("Glow")
    lit = glow | p.part("Holo", "Cells", "Sensor", "Lens_Glass", "Screen", "Dial")
    yellow, metal = p.part("Accent"), p.part("Loop", "Collar", "Bolts")

    # colour first: the shell is cool in its lower half and has seams drawn on it
    p.gradient(shell, 2, 0.0, 1.7, 0.86, 1.03)
    p.tint(shell, (0.90, 0.94, 1.0), 0.30 * (1.0 - c10.jp.smooth(0.2, 1.2, p.P[..., 2])))
    face = p.part("Shell_Front") & p.facing(FX.n, 0.9)
    top = p.part("Shell_*") & p.facing(UP.n, 0.9)
    p.decal(top, UP, 0.27, -0.50, 0.34, 0.50, art("panel"))
    p.decal(top, UP, -0.27, -0.50, 0.34, 0.50, art("panel-plain"))
    p.decal(top, UP, -0.27, 0.98, 0.34, 0.30, art("panel-plain"))
    p.decal(p.part("Shell_Back") & p.facing(FF.n, 0.9), FF, 0.30, 0.80, 0.34, 0.74, art("panel-plain"))
    p.decal(p.part("Face"), FX, -0.70, 0.42, 0.62, 0.194, art("lettering"))
    p.tint(p.part("Lens_Shroud"), (0.84, 0.89, 1.0), 0.7)                                                        # the shroud a shade cooler than the lens it holds
    p.vary(slate, 0.05, 0.4, seed=4)

    # then light and shadow: blue shadow on white, a bright line on every slate edge as the pack has
    p.occlude(0.78, tint=(0.34, 0.38, 0.62), mask=~shell)
    p.occlude(0.75, tint=(0.46, 0.55, 0.84), mask=shell)
    p.light(amount=0.16, mask=~shell)
    p.light(amount=0.30, sky=0.14, mask=shell)                                                                   # white needs its form painted: nothing else shows it
    away = 1.0 - c10.jp.smooth(-0.3, 0.6, p.N @ (np.array((0.45, -0.35, 0.82)) / 1.0367))
    p.tint(shell, (0.80, 0.86, 1.0), 0.55 * away)                                                                # and its shadow side is blue
    p.edges(0.040, 0.55, mask=shell, colour=(1.0, 1.0, 1.0))
    p.edges(0.030, 0.55, mask=slate, colour=(0.62, 0.86, 1.0))
    p.edges(0.028, 0.50, mask=yellow | metal, colour=(1.0, 0.96, 0.80))
    p.sheen(p.part("Shell_*") & (p.facing(FX.n, 0.9) | p.facing(FK.n, 0.9)), (0.0, 0.5, 1.0), 1.25, 0.12, 0.30)

    # what is lit is painted lit
    p.colour[lit] = p.base[lit]
    p.decal(p.part("Lens_Glass"), FX, LY, LZ, GLASS * 2, GLASS * 2, art("lens"))
    p.decal(p.part("Screen") & p.facing(FK.n), FK, -0.24, 0.80, 1.39, 0.79, art("screen"))
    p.decal(p.part("Holo") & p.facing(FH.n, 0.5), FH, 0.0, 0.0, HW, HH, art("holo"))
    p.decal(p.part("Holo") & p.facing(FHB.n, 0.5), FHB, 0.0, 0.0, HW, HH, art("holo-back"))
    p.decal(p.part("Cells") & p.facing(FX.n), FX, GY, 0.74, 0.20, 0.84, art("cells"))
    p.decal(p.part("Sensor") & p.facing(FS.n, 0.9), FS, 0.0, 0.0, 0.46, 0.13, art("sensor"))
    p.decal(p.part("Dial") & p.facing(FK.n), FK, 0.84, 1.04, 0.38, 0.38, art("dial"))
    p.decal(p.part("Face"), FX, -0.74, 1.12, 0.26, 0.26, art("eye"))
    p.decal(p.part("Shell_Back") & p.facing(FF.n, 0.9), FF, 0.30, 0.80, 0.20, 0.44, art("vent"))

    # and its light falls on what is near
    p.spill(glow | p.part("Cells"), (0.25, 0.80, 1.0), radius=0.18, amount=0.55, points=900, onto=~(lit | yellow))
    p.spill(p.part("Holo"), (1.0, 0.35, 0.65), radius=0.22, amount=0.30, onto=p.part("Crown", "Stem", "Accent"))
