"""Tier 3, the bridge camera (after the user's concept sheet, C62).

A chunky black camera dressed in red. In order of importance: the large ribbed lens with purple glass;
the red that runs round it (shoulders, the flash housing, a band at the foot); the deep grip with our
zigzag mark; then the dial and shutter button on the grip's shoulder and the display on the back.

The shell is one moulded shape: body and grip drawn as one outline and lofted upward, stepping out for
the foot band and the shoulders. The mark, the display, the flash window and the lens's glass are pictures.
"""
import math

import numpy as np
from mathutils import Vector

import camera_tiers_v10 as c10
from camera_tiers_v10 import (ALU, BLACK, FA, FF, FK, FX, GRAPHITE, RED, RUBBER, SKY, STEEL, UP, Frame, Surface, bench, box, cutrect, disc, kit,
                              knob, lathe, ngon, prism, rect, ribbed, ring, rrect)

N = 3
W = 1.20                                                                # half the camera's width
LY, LZ = 0.44, 0.80                                                     # the lens axis
LENS_R, GLASS = 0.78, 0.57                                              # the lens's front radius and its glass
GX, GY = 1.00, -0.33                                                    # the grip's front, and its side beside the lens
FOOT, SHOULDER, TOP = 0.18, 1.12, 1.40                                 # where the red foot ends, where the red shoulders begin, the shell's top
_S = Vector((0.36, 0.0, 0.28)).normalized()
FL = Frame((0.50, LY, 1.68), tuple(_S), up=(-_S.z, 0.0, _S.x))         # the flash housing's sloping front
FLASH = [(-0.39, -0.14), (0.39, -0.14), (0.29, 0.14), (-0.29, 0.14)]
PAD = (-0.745, 0.52, 0.54, 0.58)                                         # the grip's pad on the front: y, z, width, height
DIAL, SHUTTER = (-0.08, -0.82), (0.62, -0.76)
DROP = ((0.50, 0.0), (0.62, 0.06), (0.74, 0.16), (0.86, 0.235), (0.96, 0.26))   # how far the red shoulder comes down the grip, by x
SCREEN = (-0.14, 0.65, 1.26, 0.64)                                      # on the back (FK): x, z, width, height

WEIGHTS = {"Lens_Glass": 2.4, "Screen": 2.6, "Grip_Pad": 2.2, "Flash": 1.6, "Dial_Top": 1.5, "Buttons": 1.3, "Lens_Grip": 0.7, "Dial": 0.7}


def plan(g=0.0, b=0.46, ro=0.16, ri=0.12, rb=0.10, rr=0.07, steps=4):
    """The shell seen from above, grown by g: the body's block with the grip standing out of its
    front on the -Y side, every corner round. The same number of points whatever g is."""
    out = []

    def corner(cx, cy, r, a0, a1):
        for k in range(steps + 1):
            a = math.radians(a0 + (a1 - a0) * k / steps)
            out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    corner(-b + rb, -W + rb, rb + g, 180, 270)                          # back, grip side
    out.extend((x, -W - g) for x, _ in DROP[:3])                        # (points along the grip's sides, for the shoulder's falling line)
    corner(GX - ro, -W + ro, ro + g, 270, 360)                          # the grip's outer front corner
    corner(GX - ri, GY - ri, ri + g, 0, 90)                             # the grip's corner beside the lens
    out.extend((x, GY + g) for x, _ in reversed(DROP[1:3]))
    corner(b + rr, GY + rr, rr - g, 270, 180)                           # where the grip meets the body's front
    corner(b - rb, W - rb, rb + g, 0, 90)                               # front, far side
    corner(-b + rb, W - rb, rb + g, 90, 180)                            # back, far side
    return out


def drop(x):
    """How far below its level the shoulder's lower edge lies at x: nothing over the body, most at the grip's front."""
    if x <= DROP[0][0]:
        return 0.0
    for (x0, d0), (x1, d1) in zip(DROP, DROP[1:]):
        if x <= x1:
            return d0 + (d1 - d0) * (x - x0) / (x1 - x0)
    return DROP[-1][1]


def shell_surface():
    """Body and grip as one moulding: a band at the foot, the body, and shoulders that stand out
    of it and come down over the front of the grip."""
    rings = [(0.0, -0.035, 0), (0.05, 0.035, 0), (0.165, 0.035, 0), (0.19, 0.0, 0), (SHOULDER - 0.01, 0.0, 1), (SHOULDER + 0.015, 0.035, 1),
             (1.31, 0.035, 0), (1.375, 0.0, 0), (TOP, -0.07, 0)]
    s = Surface.loft([[(x, y, z - falls * drop(x)) for x, y in plan(g)] for z, g, falls in rings])
    s.face_outwards()
    s.sharp_by_angle(35)
    return s


def camera():
    c = c10.Cam(N, 1.9)
    add = c.add
    P_BODY, P_RED = c.t(GRAPHITE, 0.30, 0.80), c.t(RED, 0.40, 0.95)
    P_SHELL = lambda co, n, c_: P_RED(co, n, c_) if c_.z < FOOT or c_.z > SHOULDER - 0.007 - drop(c_.x) else P_BODY(co, n, c_)     # noqa: E731
    P_KEY, P_STEEL = c.t(GRAPHITE, 0.25, 0.75), c.t(STEEL, 0.10, 0.60)

    # the shell: body and grip as one moulding, a red band at the foot, red shoulders
    shell = c.body("Shell", shell_surface()._finished(), P_SHELL)
    py, pz, pw, ph = PAD
    shell.seat("Grip_Pad", FX, GX, rrect(py, pz, pw, ph, 0.08, 3), c.t(RUBBER, 0.35, 0.85), depth=0.04, proud=0.012)

    # the flash housing: red in front and on top, dark at the sides; its window is a picture

    def P_HOUSE(co, n, c_):
        u = n.normalized()                                              # (a paint is handed the normal unscaled)
        return P_RED(co, n, c_) if u.x > 0.3 or u.z > 0.6 else P_BODY(co, n, c_)
    house = c.body("Housing", kit.loft(UP, [(cutrect(0.07, LY, 1.14, 1.20, 0.13), 1.34), (cutrect(0.07, LY, 1.14, 1.20, 0.13), 1.50),
                                            (cutrect(-0.02, LY, 0.76, 0.84, 0.10), 1.86)]), P_HOUSE)
    house.seat("Flash", FL, 0.0, FLASH, c.t(BLACK, 0.4, 0.9), depth=0.05, proud=-0.012)
    add("Shoe", P_STEEL, bench.plate(UP, rect(-0.03, LY, 0.50, 0.50), 1.85, 1.892, 0.012),
        *[box(-0.26, 0.18, LY + s * 0.20 - 0.04, LY + s * 0.20 + 0.04, 1.885, 1.92, e=0.012) for s in (-1, 1)],
        box(0.13, 0.172, LY - 0.17, LY + 0.17, 1.885, 1.912, e=0.012))     # the end stop: a little lower and shorter than the rails, so no two faces share a plane
    add("Eyecup", c.t(RUBBER, 0.20, 0.70), ring(FK, cutrect(-LY, 1.63, 0.70, 0.40, 0.09), cutrect(-LY, 1.63, 0.44, 0.22, 0.03), 0.38, 0.61))
    add("Finder", kit.flat(SKY, 0.3), prism(FK, rect(-LY, 1.63, 0.46, 0.24), 0.40, 0.50))

    # the grip's shoulder: the mode dial, the shutter button, two keys
    dx, dy = DIAL
    add("Dial", c.t(RUBBER, 0.35, 0.85), ribbed(UP, dx, dy, 0.31, 18, TOP - 0.01, TOP + 0.20, depth=0.04, inner=0.13))
    add("Dial_Top", P_KEY, lathe(UP, dx, dy, [(0.25, TOP - 0.02), (0.25, TOP + 0.22), (0.225, TOP + 0.245), (0.0, TOP + 0.245)], sides=20))
    sx, sy = SHUTTER
    add("Collar", P_STEEL, disc(UP, sx, sy, TOP - 0.01, TOP + 0.035, 0.255, 24))
    add("Buttons", P_KEY, lathe(UP, sx, sy, [(0.21, TOP + 0.02), (0.21, TOP + 0.09), (0.165, TOP + 0.14), (0.07, TOP + 0.165), (0.0, TOP + 0.17)], sides=24),
        knob(UP, 0.36, -1.03, TOP - 0.005, 0.055, 0.035, 10), knob(UP, 0.26, -0.40, TOP - 0.005, 0.055, 0.035, 10))

    # the lens: short and fat, a broad ribbed ring, one bright ring, a flared front; the glass is one dome, painted
    bt = lambda cell, lo, hi: kit.tone(cell, LZ - 0.80, LZ + 0.80, lo, hi, 0.0)                                 # noqa: E731
    x = 0.46
    for length, r, paint_, kind, group in ((0.08, 0.76, bt(GRAPHITE, 0.30, 0.80), "plain", "Lens_Mount"), (0.10, 0.66, bt(BLACK, 0.20, 0.75), "plain", "Lens_Barrel"),
                                           (0.40, 0.74, bt(RUBBER, 0.20, 0.90), "ribs", "Lens_Grip"), (0.05, 0.67, bt(BLACK, 0.20, 0.75), "plain", "Lens_Barrel"),
                                           (0.11, 0.745, bt(ALU, 0.60, 1.0), "plain", "Lens_Ring"), (0.30, (0.70, LENS_R), bt(GRAPHITE, 0.25, 0.85), "plain", "Lens_Front")):
        r0, r1 = r if isinstance(r, tuple) else (r, r)
        lip = min(0.03, length / 3)
        if kind == "ribs":
            add(group, paint_, ribbed(FX, LY, LZ, r0, 14, x, x + length, depth=0.05, inner=0.16))
        else:
            add(group, paint_, lathe(FX, LY, LZ, [(r0 - lip, x), (r0, x + lip), (r1, x + length - lip), (r1 - lip, x + length)], sides=32))
        x += length
    R, D, g = LENS_R, x + 0.13, GLASS
    add("Lens_Front", bt(GRAPHITE, 0.25, 0.85), ring(FX, ngon(LY, LZ, R, 32), ngon(LY, LZ, R - 0.11, 32), x - 0.02, D))
    add("Lens_Throat", bt(BLACK, 0.10, 0.70), lathe(FX, LY, LZ, [(R - 0.105, x - 0.05), (R - 0.105, D - 0.025), (g, D - 0.13)], sides=32))   # a funnel down to the glass
    add("Lens_Glass", kit.flat(SKY, 0.3), lathe(FX, LY, LZ, [(g, D - 0.14), (g, D - 0.118), (g * 0.7, D - 0.09), (0.0, D - 0.082)], sides=32))

    # the back: the display (a picture) and three keys; the far side: a door
    kx, kz, kw, kh = SCREEN
    shell.seat("Screen_Bezel", FK, 0.46, cutrect(kx, kz, kw + 0.19, kh + 0.17, 0.06), c.t(BLACK, 0.30, 0.75), slots=[rect(kx, kz, kw + 0.03, kh + 0.03)], depth=0.065, sdepth=0.06)
    add("Screen", kit.flat(SKY, 0.5), prism(FK, rect(kx, kz, kw, kh), 0.417, 0.447))
    add("Buttons", P_KEY, *[knob(FK, 0.90, z, 0.46, 0.085, 0.045, 12) for z in (0.42, 0.65, 0.88)])
    shell.seat("Door", FF, W, cutrect(0.0, 0.65, 0.52, 0.60, 0.06), c.t(GRAPHITE, 0.20, 0.65), slots=[rect(0.0, 0.84, 0.22, 0.07)], sdepth=0.03)
    return c.done()


def paint(p):
    art = lambda name: c10.art(N, name)                                                                        # noqa: E731
    glass, screen, flash, finder = p.part("Lens_Glass"), p.part("Screen"), p.part("Flash"), p.part("Finder")
    lit = glass | screen | flash | finder
    red = p.mask & (p.base[..., 0] > 0.45) & (p.base[..., 1] < 0.40) & ~lit
    metal = p.part("Lens_Ring", "Shoe", "Collar")
    dark = p.mask & ~red & ~lit & ~metal
    shell, pad = p.part("Shell"), p.part("Grip_Pad")
    barrel = p.part("Lens_Mount", "Lens_Barrel", "Lens_Grip", "Lens_Ring", "Lens_Front")

    # colour: broad soft falls of light, as the concept paints them
    p.gradient(shell & dark, 2, 0.20, 1.05, 0.84, 1.16)
    p.gradient(pad, 2, 0.30, 0.95, 0.85, 1.25)
    py, pz, pw, ph = PAD
    side = shell & dark & p.facing(FA.n, 0.9)
    p.decal(side, FA, 0.22, 0.65, 0.05, 0.92, art("seam"))                                                     # a moulding line down the grip's side

    # light and shadow
    p.occlude(0.78, mask=p.mask & ~red)
    p.occlude(0.62, tint=(0.56, 0.12, 0.20), mask=red)                                                         # red's shadow stays red
    p.light(amount=0.24)
    p.edges(0.045, 0.42, mask=red, colour=(1.0, 0.50, 0.44))
    p.edges(0.036, 0.42, mask=dark, colour=(0.58, 0.62, 0.86))
    p.edges(0.030, 0.65, mask=metal)


    # painted reflections: a band along the barrel's lit side, a sheen down the grip
    a = np.degrees(np.arctan2(p.P[..., 2] - LZ, p.P[..., 1] - LY))
    band = np.exp(-((a - 122.0) / 17.0) ** 2) + 0.45 * np.exp(-((a - 62.0) / 9.0) ** 2)
    p.add(barrel & ~p.facing(FX.n, 0.8), (0.62, 0.66, 0.92), 0.42 * band)
    p.add(p.part("Lens_Ring"), (1.0, 1.0, 1.0), 0.30 + 0.5 * band)                                           # the bright ring stays bright all the way round
    p.sheen(shell & dark & p.facing((0.5, -0.86, 0.0), 0.3), (0.55, -0.83, 0.0), 1.28, 0.10, 0.20, (0.60, 0.64, 0.90))
    p.sheen(red & shell & (p.P[..., 2] > 1.0) & p.facing((0, 0, 1), 0.8), (0.6, 0.8, 0.0), -0.52, 0.16, 0.22, (1.0, 0.80, 0.72))

    # what is glass or lit is painted as itself
    p.colour[lit] = p.base[lit]
    p.decal(glass, FX, LY, LZ, GLASS * 2, GLASS * 2, art("lens"))
    p.decal(flash, FL, 0.0, 0.0, 0.78, 0.28, art("flash"))
    p.decal(finder, FK, -LY, 1.63, 0.46, 0.24, art("finder"))
    kx, kz, kw, kh = SCREEN
    p.decal(screen, FK, kx, kz, kw, kh, art("screen"))
    p.decal(p.part("Dial_Top") & p.facing((0, 0, 1), 0.9), UP, DIAL[0], DIAL[1], 0.47, 0.47, art("dial"))
    p.decal(p.part("Buttons") & p.facing((0, 0, 1), 0.2), UP, SHUTTER[0], SHUTTER[1], 0.42, 0.42, art("button"))   # the shutter button: black gloss, a glint
    p.decal(pad & p.facing(FX.n), FX, py, pz, 0.58, 0.58, art("zigzag"))                                       # the mark, last of all, so it stays pure white
    p.occlude(0.35, mask=glass | flash | finder)
