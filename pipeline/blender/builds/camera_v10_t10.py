"""Tier 10, the futuristic camera (after the sci-fi pack: white shell over a slate chassis, heavy
chamfers, eight-sided housings, yellow frames, lines of blue light, pink displays).

Second version (C63: the first was a white box with a sign on a stick). In order of importance:
the lens, the largest of the ten, in an eight-sided white collar, with a ring of light at its mouth,
one yellow ring and a notched hood; the visor over it, white cheeks either side of a dark channel
that carries a strip of sensors in front and the pink finder, hooded, behind; then the body, two
white shells over a dark chassis that shows between them, and the grip with its cells of charge.

Three lines of light (the ring at the lens's mouth, the conduit up the far end and over its
shoulder, the line under the grip's cap) are geometry in the one mesh, painted lit like
everything else that is lit: C64 wants each camera a single mesh, tier 9's pipe the only
exception. Displays, the finder's target, the cells, lettering, markings and the shell's panel
seams are pictures, not geometry.
"""
import math

import bmesh
import numpy as np

from mathutils import Vector

import camera_tiers_v10 as c10
from camera_tiers_v10 import (DARK, FA, FF, FK, FX, RUBBER, SKY, STEEL, UP, YELLOW, Frame, arc, cutrect, disc, inset, kit, knob, lathe,
                              ngon, prism, rect, ribbed, ring, rrect, slab)

N = 10
SHELL, MAGENTA, ORANGE, DEEP = (0, 3), (3, 2), (1, 1), (6, 2)          # this camera's cells (camera_v10_t10_art.py)
LY, LZ = 0.30, 0.80                                                     # the lens axis
GLASS = 0.52
Y0, Y1, ZT = -1.20, 1.30, 1.60                                          # the shell: across, and its top
GX, GY = 0.16, -1.36                                                    # the grip's axis
PY, PZ = -0.75, 1.13                                                    # the second eye, beside the lens
MX, MY = -0.04, -0.62                                                   # the mode dial, on the top
VISOR = [(0.72, 1.60), (0.72, 1.71), (0.42, 1.97), (-0.06, 2.11), (-0.60, 1.75), (-0.60, 1.56), (0.54, 1.56)]   # its channel from the side (x, z)
VW, VC = 0.46, 0.10                                                     # half the channel's width; a cheek's thickness


def _slope(a, b, out):
    """A drawing plane lying on the visor's slope from a up to b (x, z), facing out."""
    a, b = Vector((a[0], 0.0, a[1])), Vector((b[0], 0.0, b[1]))
    u = (b - a).normalized()
    n = Vector((-u.z, 0.0, u.x)) * out
    m = (a + b) / 2
    return Frame((m.x, LY, m.z), tuple(n), up=tuple(u))


FS = _slope(VISOR[1], VISOR[2], -1.0)                                   # the visor's front slope: the sensors
FH = _slope(VISOR[4], VISOR[3], 1.0)                                    # its rear slope: the finder, facing whoever holds the camera
FT = _slope(VISOR[2], VISOR[3], -1.0)                                   # its top, read from behind
HW, HH = 0.74, 0.42

WEIGHTS = {"Face": 1.5, "Lens_Glass": 2.4, "Screen": 2.6, "Holo": 2.2, "Cells": 1.6, "Sensor": 1.8, "Dial": 1.5, "Mode_Top": 1.5,
           "Pod_Glass": 1.5, "Lens_Grip": 0.7}


def outline():
    """The shell seen from the front: a wide slab with its corners cut, the far end's lower one most."""
    return [(Y0 + 0.20, 0.0), (Y1 - 0.36, 0.0), (Y1, 0.36), (Y1, ZT - 0.30), (Y1 - 0.30, ZT), (Y0 + 0.24, ZT), (Y0, ZT - 0.24), (Y0, 0.20)]


def mirror(pts):
    return [(-x, y) for x, y in pts][::-1]


def octagon(r, cx=LY, cy=LZ):
    return arc(cx, cy, r / math.cos(math.radians(22.5)), 22.5, 382.5, 8)[:-1]


def hood(fr, cx, cy, r0, r1, d0, d1, notch, sides=64):
    """A lens hood: a ring with a square front edge and four notches cut in it on the diagonals,
    each flat at its foot. (Petals that swell and fall all the way round read as a bent rim.)"""
    bm = bmesh.new()
    ob, of, ib, if_ = [], [], [], []
    for k in range(sides):
        a = 360.0 * k / sides
        off = abs((a - 45.0 + 45.0) % 90.0 - 45.0)                                 # degrees from the nearest diagonal
        d = d1 - notch * min(1.0, max(0.0, (11.25 - off) / 5.6))
        t = math.radians(a)
        for row, r, dd in ((ob, r0, d0), (of, r0, d), (ib, r1, d0), (if_, r1, d)):
            row.append(bm.verts.new(fr.p(cx + r * math.cos(t), cy + r * math.sin(t), dd)))
    for i in range(sides):
        j = (i + 1) % sides
        bm.faces.new((ob[i], ob[j], of[j], of[i]))
        bm.faces.new((ib[i], ib[j], if_[j], if_[i]))
        bm.faces.new((of[i], of[j], if_[j], if_[i]))
        bm.faces.new((ob[i], ob[j], ib[j], ib[i]))
    return kit.solid(bm)


def camera():
    c = c10.Cam(N, 2.2)
    add = c.add
    P_SHELL, P_SHELL_LO = c.t(SHELL, 0.42, 0.92), c.t(SHELL, 0.32, 0.84)
    P_SLATE, P_SLATE_DK = c.t(DARK, 0.25, 0.80), c.t(DARK, 0.05, 0.45)
    P_GLOW, P_PINK, P_YEL = kit.flat(SKY, 0.85), kit.flat(MAGENTA, 0.8), c.t(YELLOW, 0.60, 1.0)
    P_STEEL, P_ORANGE, P_GLASS = c.t(STEEL, 0.35, 0.90), c.t(ORANGE, 0.50, 1.0), kit.flat(DEEP, 0.5)
    O = outline()

    # the body: two white shells, front and back, over a dark chassis that shows between them
    front = c.body("Shell_Front", kit.loft(FX, [(O, 0.08), (O, 0.42), (inset(O, 0.10), 0.56)]), P_SHELL)
    back = c.body("Shell_Back", kit.loft(FK, [(mirror(O), 0.08), (mirror(O), 0.42), (inset(mirror(O), 0.10), 0.56)]), P_SHELL)
    add("Chassis", P_SLATE_DK, prism(FX, inset(O, 0.05), -0.09, 0.09))
    front.seat("Face", FX, 0.56, inset(O, 0.24), P_SLATE, depth=0.05, proud=0.0)                                # the dark face the lens stands on
    add("Bolts", P_STEEL, *[c10.stud(FX, x, y, 0.042, 0.56, 8) for x, y in inset(O, 0.17)],
        *[c10.stud(FK, x, y, 0.042, 0.56, 8) for x, y in inset(mirror(O), 0.17)])
    # one conduit of light in the gap: up the far end and over its shoulder
    add("Glow", P_GLOW, prism(FX, [(Y1 - 0.085, 0.50), (Y1 - 0.025, 0.50), (Y1 - 0.025, ZT - 0.31), (Y1 - 0.085, ZT - 0.335)], -0.032, 0.032),
        prism(FX, [(Y1 - 0.085, ZT - 0.335), (Y1 - 0.025, ZT - 0.31), (Y1 - 0.31, ZT - 0.025), (Y1 - 0.335, ZT - 0.085)], -0.032, 0.032))

    # the second eye, in a small collar of its own
    add("Pod", P_SHELL, prism(FX, octagon(0.175, PY, PZ), 0.52, 0.605))
    add("Pod_Ring", P_SLATE_DK, ring(FX, ngon(PY, PZ, 0.13, 16), ngon(PY, PZ, 0.09, 16), 0.60, 0.635))
    add("Pod_Glass", P_GLASS, disc(FX, PY, PZ, 0.60, 0.622, 0.095, 16))

    # the grip: a slate column forward of the shell, narrower at its foot, capped in white; its charge shows down its front
    G = lambda dx, w, h, cut: cutrect(GX + dx, GY, w, h, cut)                                                    # noqa: E731
    grip = c.body("Grip", kit.loft(UP, [(G(0.05, 0.94, 0.56, 0.15), 0.10), (G(0.0, 1.04, 0.62, 0.15), 0.74), (G(0.0, 1.04, 0.62, 0.15), 1.34)]), P_SLATE)
    grip.seat("Cells", FX, GX + 0.52, rect(GY, 0.80, 0.19, 0.78), P_GLASS, depth=0.04, proud=0.0)
    add("Grip_Foot", P_SHELL_LO, kit.loft(UP, [(G(0.06, 0.90, 0.54, 0.13), 0.0), (G(0.06, 1.00, 0.64, 0.16), 0.05), (G(0.06, 1.00, 0.64, 0.16), 0.13)]))
    add("Glow", P_GLOW, ring(UP, G(0.0, 1.085, 0.665, 0.165), G(0.0, 0.90, 0.48, 0.12), 1.285, 1.34))             # a line of light under the cap
    add("Grip_Cap", P_SHELL, kit.loft(UP, [(G(0.04, 1.18, 0.72, 0.20), 1.34), (G(0.04, 1.18, 0.72, 0.20), 1.52), (G(0.02, 1.02, 0.58, 0.15), 1.63)]))
    add("Accent", P_YEL, disc(UP, GX + 0.24, GY, 1.63, 1.665, 0.18, 20))                                         # the shutter button on its yellow seat
    add("Button", P_SHELL, knob(UP, GX + 0.24, GY, 1.665, 0.13, 0.07, 20))

    # the top: a mode dial with a lit face
    add("Accent", P_YEL, disc(UP, MX, MY, 1.60, 1.632, 0.275, 24))
    add("Mode", P_SLATE, ribbed(UP, MX, MY, 0.25, 18, 1.63, 1.765, depth=0.03, inner=0.10))
    add("Mode_Top", P_GLASS, lathe(UP, MX, MY, [(0.20, 1.60), (0.20, 1.78), (0.17, 1.795)], sides=20))

    # the visor over the lens: a dark channel between two white cheeks; sensors on its brow, the finder hooded behind
    visor = c.body("Visor", slab(VISOR, LY - VW, LY + VW, e=0.02), P_SLATE)
    visor.seat("Sensor", FS, 0.0, rect(0.0, 0.0, 0.66, 0.17), P_GLASS, depth=0.03, proud=0.0)
    visor.seat("Accent", FH, 0.0, rrect(0.0, 0.0, HW + 0.09, HH + 0.09, 0.07), P_YEL, depth=0.03, proud=0.012)
    add("Holo", P_PINK, prism(FH, rrect(0.0, 0.0, HW, HH, 0.045), 0.0, 0.024))
    cheek = inset(VISOR, -0.05)
    for s in (-1, 1):
        y = LY + s * (VW + VC / 2)
        add("Cheek", P_SHELL, slab(cheek, y - VC / 2, y + VC / 2, e=0.025))

    # the lens: an eight-sided collar, a ring of light at its mouth, a ribbed ring, one yellow ring, a bell and its notched hood
    bt = lambda cell, lo, hi: kit.tone(cell, LZ - 0.75, LZ + 0.75, lo, hi, 0.0)                                  # noqa: E731
    circle = lambda r: ngon(LY, LZ, r, 32)                                                                       # noqa: E731
    add("Accent", bt(YELLOW, 0.55, 1.0), ring(FX, octagon(0.78), octagon(0.64), 0.50, 0.60))
    add("Lens_Shroud", bt(SHELL, 0.36, 0.94), ring(FX, octagon(0.72), octagon(0.60), 0.52, 0.88), ring(FX, octagon(0.675), octagon(0.60), 0.88, 0.94))
    add("Glow", P_GLOW, ring(FX, circle(0.61), circle(0.51), 0.80, 0.905))
    add("Lens_Barrel", bt(DARK, 0.10, 0.60), lathe(FX, LY, LZ, [(0.555, 0.60), (0.555, 1.03)], sides=32))
    add("Lens_Grip", bt(RUBBER, 0.15, 0.70), ribbed(FX, LY, LZ, 0.605, 24, 1.03, 1.225, depth=0.035, inner=0.16))
    add("Accent", bt(YELLOW, 0.55, 1.0), lathe(FX, LY, LZ, [(0.58, 1.225), (0.58, 1.27)], sides=32))
    add("Lens_Front", bt(SHELL, 0.36, 0.94), lathe(FX, LY, LZ, [(0.56, 1.27), (0.61, 1.30), (0.70, 1.47)], sides=32),
        hood(FX, LY, LZ, 0.70, 0.652, 1.46, 1.66, 0.085))
    add("Lens_Dark", bt(DARK, 0.0, 0.45), hood(FX, LY, LZ, 0.652, 0.615, 1.46, 1.66, 0.085), ring(FX, circle(0.63), circle(GLASS - 0.01), 1.46, 1.495))
    add("Lens_Glass", kit.flat(DEEP, 0.6), lathe(FX, LY, LZ, [(GLASS, 1.47), (GLASS, 1.50), (GLASS * 0.80, 1.542)], sides=32))

    # the back: a wide display (a picture), a wheel and two keys beside it, a rest for the thumb above them
    back.seat("Screen_Bezel", FK, 0.56, cutrect(-0.24, 0.80, 1.58, 0.98, 0.10), c.t(RUBBER, 0.10, 0.45), slots=[rect(-0.24, 0.80, 1.42, 0.82)], depth=0.06, sdepth=0.06)
    add("Screen", P_GLASS, prism(FK, rect(-0.24, 0.80, 1.39, 0.79), 0.517, 0.545))
    add("Dial", P_GLASS, disc(FK, 0.84, 0.98, 0.55, 0.60, 0.19, 24))
    add("Keys", P_SLATE, *[knob(FK, 0.84, z, 0.55, 0.085, 0.05, 12) for z in (0.62, 0.40)])
    add("Thumb", P_SLATE, prism(FK, rrect(0.84, 1.36, 0.40, 0.18, 0.05), 0.54, 0.60))

    # the far end: a carrying loop in steel with orange collars
    path = kit.fillet([(0.28, Y1 - 0.02, 0.54), (0.28, Y1 + 0.32, 0.54), (0.28, Y1 + 0.32, 1.18), (0.28, Y1 - 0.02, 1.18)], 0.16, steps=5)
    add("Loop", P_STEEL, kit.pipe(path, 0.055, sides=10))
    for z in (0.54, 1.18):
        add("Collar", P_ORANGE, lathe(Frame((0.28, Y1, z), (0, 1, 0)), 0, 0, [(0.10, -0.01), (0.10, 0.07), (0.08, 0.10)], sides=12))
    return c.done()


def paint(p):
    art = lambda name: c10.art(N, name)                                                                         # noqa: E731
    smooth = c10.jp.smooth
    shell = p.part("Shell_*", "Cheek", "Grip_Cap", "Grip_Foot", "Lens_Shroud", "Lens_Front", "Button", "Pod")
    slate = p.part("Face", "Grip", "Visor", "Chassis", "Lens_Barrel", "Lens_Dark", "Keys", "Screen_Bezel", "Thumb", "Mode", "Pod_Ring")
    glow = p.part("Glow")
    lit = glow | p.part("Holo", "Cells", "Sensor", "Lens_Glass", "Screen", "Dial", "Mode_Top", "Pod_Glass")
    yellow, metal = p.part("Accent"), p.part("Loop", "Collar", "Bolts")

    # colour first: the shell is cool in its lower half and has seams and markings drawn on it
    p.gradient(shell, 2, 0.0, 1.7, 0.86, 1.03)
    p.tint(shell, (0.90, 0.94, 1.0), 0.30 * (1.0 - smooth(0.2, 1.2, p.P[..., 2])))
    far = p.facing(FF.n, 0.9)
    p.decal(p.part("Shell_Back") & far, FF, 0.25, 0.83, 0.28, 0.74, art("panel-plain"))
    p.decal(p.part("Shell_Front") & far, FF, -0.25, 0.83, 0.28, 0.74, art("panel-plain"))
    p.decal(p.part("Face"), FX, -0.73, 0.44, 0.60, 0.19, art("lettering"))
    p.decal(p.part("Grip_Cap") & p.facing(UP.n, 0.9), UP, GX - 0.24, GY, 0.34, 0.40, art("panel-plain"))
    p.decal(p.part("Cheek") & p.facing(FA.n, 0.9), FA, 0.06, 1.80, 0.60, 0.20, art("marks"))
    p.decal(p.part("Cheek") & far, FF, -0.06, 1.80, 0.60, 0.20, art("marks-far"))
    p.decal(p.part("Shell_Back") & p.facing(FK.n, 0.9), FK, -0.24, 1.395, 0.96, 0.06, art("stripe"))
    p.decal(p.part("Visor") & p.facing(FT.n, 0.9), FT, 0.0, 0.0, 0.74, 0.36, art("deck"))
    p.tint(p.part("Lens_Shroud"), (0.84, 0.89, 1.0), 0.7)                                                        # the collar a shade cooler than the lens it holds
    p.vary(slate, 0.05, 0.4, seed=4)
    c10.jp.ribs(p, p.part("Grip") & ~p.facing(FX.n, 0.9), pitch=0.105, lo=0.16, hi=1.24)                       # the grip's rubber is ribbed where the hand holds it
    c10.jp.ribs(p, p.part("Thumb") & p.facing(FK.n, 0.9), pitch=0.045, amount=0.7)

    # then light and shadow: blue shadow on white, a bright line on every slate edge as the pack has
    p.occlude(0.78, tint=(0.34, 0.38, 0.62), mask=~shell)
    p.occlude(0.75, tint=(0.46, 0.55, 0.84), mask=shell)
    p.light(amount=0.16, mask=~shell)
    p.light(amount=0.30, sky=0.14, mask=shell)                                                                   # white needs its form painted: nothing else shows it
    away = 1.0 - smooth(-0.3, 0.6, p.N @ (np.array((0.45, -0.35, 0.82)) / 1.0367))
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
    p.decal(p.part("Cells") & p.facing(FX.n), FX, GY, 0.80, 0.19, 0.78, art("cells"))
    p.decal(p.part("Sensor") & p.facing(FS.n, 0.9), FS, 0.0, 0.0, 0.66, 0.17, art("sensor"))
    p.decal(p.part("Dial") & p.facing(FK.n), FK, 0.84, 0.98, 0.38, 0.38, art("dial"))
    p.decal(p.part("Mode_Top") & p.facing(UP.n, 0.5), UP, MX, MY, 0.40, 0.40, art("mode"))
    p.decal(p.part("Pod_Glass") & p.facing(FX.n), FX, PY, PZ, 0.19, 0.19, art("eye"))
    p.decal(p.part("Shell_Back") & far, FF, 0.25, 0.83, 0.17, 0.42, art("vent"))

    # and its light falls on what is near
    p.spill(glow | p.part("Cells"), (0.25, 0.80, 1.0), radius=0.18, amount=0.55, points=900, onto=~(lit | yellow))
    p.spill(p.part("Holo"), (1.0, 0.35, 0.65), radius=0.20, amount=0.30, onto=p.part("Visor", "Cheek"))
