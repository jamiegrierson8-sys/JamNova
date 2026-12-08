"""Tier 4, the reflex camera (after the user's concept sheet, C62).

The serious black camera of the first four. In order of importance: the lens, the largest of the four,
with deep violet glass; the faceted prism housing carrying our mountain mark; the moulded grip with one
red line round its shoulder and a shutter deck that falls towards the front; then two dials, strap lugs,
and a wide display on the back.

Body and grip are two mouldings: the body a block with a base plate and a top cover, the grip the whole
end of the camera, lofted through rings so its deck can slope. The mark, the display, the glass and the
figures round the lens are pictures.
"""
import math

import numpy as np
from mathutils import Vector

import camera_tiers_v10 as c10
from camera_tiers_v10 import (ALU, BLACK, FA, FF, FK, FX, GRAPHITE, RED, RUBBER, SKY, STEEL, UP, Frame, Surface, bench, box, cutrect,
                              disc, kit, knob, lathe, ngon, prism, rect, ribbed, ring, rrect)

N = 4
W = 1.22                                                                # half the camera's width
LY, LZ = 0.40, 0.86                                                     # the lens axis
LENS_R, GLASS = 0.84, 0.61                                              # the lens's front radius and its glass
GX, GY = 1.06, -0.50                                                    # the grip's front, and its side beside the lens
TOP = 1.52                                                              # the top cover
BASE, COVER = 0.265, 1.12                                               # where the base plate ends and the top cover begins
BAND = (0.98, 1.08)                                                     # the red line round the grip
FOLD = 0.36                                                             # where the grip's deck begins to fall
_S = Vector((0.42, 0.0, 0.38)).normalized()
FM = Frame((0.53, LY, 1.83), tuple(_S), up=(-_S.z, 0.0, _S.x))         # the prism housing's sloping front
BADGE = [(-0.38, -0.23), (0.38, -0.23), (0.24, 0.23), (-0.24, 0.23)]
DIAL, SHUTTER, SMALL = (-0.12, -0.86), (0.76, -0.85), (0.0, 1.075)
SCREEN = (-0.30, 0.69, 1.32, 0.62)                                      # on the back (FK): x, z, width, height
PAD = (-0.83, 0.62, 0.32, 0.58)                                         # the grip's pad on the front: y, z, width, height
THUMB = (0.86, 0.56, 0.19)                                              # the thumb pad on the back (FK): x, z, radius

WEIGHTS = {"Lens_Glass": 2.4, "Screen": 2.6, "Badge": 2.2, "Grip_Pad": 1.6, "Dial_Top": 1.5, "Thumb": 1.6, "Lens_Grip": 0.7, "Lens_Focus": 0.7, "Dial": 0.7}


def deck(x):
    """The height of the grip's top: level at the back, falling towards the shutter button."""
    return TOP + 0.012 - 0.15 * max(0.0, x - FOLD) / 0.70


DK = Frame((SHUTTER[0], SHUTTER[1], deck(SHUTTER[0])), (0.15 / 0.70, 0.0, 1.0), up=(0, 1, 0))   # the deck under the shutter button


def grip_ring(z, g=0.0, ro=0.20, ri=0.14, rb=0.10, steps=4):
    """The grip seen from above at height z (a number, or a function of x), grown by g on its three
    outer sides. It carries a point either side at FOLD, so the deck can crease there."""
    zz = z if callable(z) else (lambda x: z)
    pts = [(FOLD, GY), (-0.50 - g, GY)]

    def corner(cx, cy, r, a0, a1):
        for k in range(steps + 1):
            a = math.radians(a0 + (a1 - a0) * k / steps)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    corner(-0.50 + rb, -W + rb, rb + g, 180, 270)                       # back, outer
    pts.append((FOLD, -W - g))
    corner(GX - ro, -W + ro, ro + g, 270, 360)                          # front, outer
    corner(GX + g - ri, GY - ri, ri, 0, 90)                             # front, beside the lens
    return [(x, y, zz(x)) for x, y in pts]


def grip_surface():
    """The grip: a base plate, the rubber, a top cover that overhangs it (a hook for the fingers)
    and carries a deck falling towards the front."""
    rings = [grip_ring(0.0, -0.03), grip_ring(0.045, 0.03), grip_ring(0.24, 0.03), grip_ring(BASE), grip_ring(BAND[0] - 0.015), grip_ring(BAND[0], 0.02),
             grip_ring(BAND[1], 0.02), grip_ring(BAND[1] + 0.015), grip_ring(COVER), grip_ring(COVER + 0.03, 0.05), grip_ring(lambda x: deck(x) - 0.08, 0.05), grip_ring(lambda x: deck(x) - 0.02, 0.015),
             grip_ring(deck, -0.06)]
    s = Surface.loft(rings)
    s.cut_plane((FOLD, 0, 0), (1, 0, 0))                                # the deck's two planes become two faces
    s.face_outwards()
    s.sharp_by_angle(35)
    return s


def body_plan(g=0.0):
    return rrect(0.0, (W - 0.60) / 2, 0.96 + 2 * g, W + 0.60 + 2 * g, 0.10 + g, 4)


def camera():
    c = c10.Cam(N, 2.1)
    add = c.add
    P_BODY, P_RUB, P_RED = c.t(GRAPHITE, 0.20, 0.50), c.t(RUBBER, 0.30, 0.85), c.t(RED, 0.45, 1.0)
    P_KEY, P_STEEL, P_ALU = c.t(GRAPHITE, 0.25, 0.60), c.t(STEEL, 0.25, 0.85), c.t(ALU, 0.35, 0.95)
    zoned = lambda co, n, c_: P_RUB(co, n, c_) if BASE - 0.01 < c_.z < COVER + 0.005 else P_BODY(co, n, c_)   # noqa: E731  (leatherette between base plate and top cover)

    def P_GRIP(co, n, c_):
        if BAND[0] - 0.012 < c_.z < BAND[1] + 0.012:
            return P_RED(co, n, c_)
        return zoned(co, n, c_)

    # the body and the grip
    body = c.body("Body", kit.loft(UP, [(body_plan(-0.03), 0.006), (body_plan(0.03), 0.045), (body_plan(0.03), 0.24), (body_plan(), BASE),
                                        (body_plan(), COVER), (body_plan(0.035), COVER + 0.025), (body_plan(0.035), 1.44), (body_plan(), 1.50),
                                        (body_plan(-0.06), TOP)]), zoned)
    grip = c.body("Grip", grip_surface()._finished(), P_GRIP)
    py, pz, pw, ph = PAD
    grip.seat("Grip_Pad", FX, GX, rrect(py, pz, pw, ph, 0.08, 3), c.t(RUBBER, 0.35, 0.90), depth=0.04, proud=0.012)
    grip.seat("Thumb_Rest", FK, 0.55, cutrect(0.86, 1.29, 0.44, 0.20, 0.05), c.t(RUBBER, 0.30, 0.80), depth=0.04, proud=0.03)
    for fr, face in ((FA, W + 0.05), (FF, W + 0.035)):                                                          # strap lugs: a block with an eye
        add("Lugs", None, bench.sunk(fr, cutrect(0.0, 1.30, 0.18, 0.22, 0.03), face - 0.02, face + 0.07, [rect(0.0, 1.30, 0.07, 0.12)], 0.012, P_STEEL, depth=0.05))

    # the prism housing: faceted, a brow over the lens, the mark on a plate in its sloping front
    house = c.body("Prism", kit.loft(UP, [(cutrect(0.10, LY, 1.24, 1.14, 0.16), 1.46), (cutrect(0.10, LY, 1.24, 1.14, 0.16), 1.62),
                                          (cutrect(-0.06, LY, 0.80, 0.80, 0.12), 2.04)]), P_BODY)
    house.seat("Badge", FM, 0.0, BADGE, c.t(GRAPHITE, 0.20, 0.50), depth=0.04, proud=0.012)
    add("Shoe", P_STEEL, bench.plate(UP, rect(-0.06, LY, 0.52, 0.50), 2.03, 2.072, 0.012),
        *[box(-0.30, 0.16, LY + s * 0.20 - 0.04, LY + s * 0.20 + 0.04, 2.065, 2.10, e=0.012) for s in (-1, 1)],
        box(0.11, 0.152, LY - 0.17, LY + 0.17, 2.065, 2.092, e=0.012))     # the end stop: a little lower and shorter than the rails, so no two faces share a plane
    add("Eyecup", c.t(RUBBER, 0.20, 0.70), ring(FK, cutrect(-LY, 1.78, 0.78, 0.46, 0.10), cutrect(-LY, 1.78, 0.48, 0.24, 0.04), 0.44, 0.68))
    add("Finder", kit.flat(SKY, 0.3), prism(FK, rect(-LY, 1.78, 0.50, 0.26), 0.46, 0.53))

    # the top: the mode dial, the shutter button on its falling deck, a small dial on the far shoulder
    dx, dy = DIAL
    add("Dial", c.t(RUBBER, 0.35, 0.85), ribbed(UP, dx, dy, 0.28, 18, TOP, TOP + 0.19, depth=0.035, inner=0.12))
    add("Dial_Top", P_KEY, lathe(UP, dx, dy, [(0.225, TOP), (0.225, TOP + 0.21), (0.205, TOP + 0.232), (0.0, TOP + 0.232)], sides=20))
    add("Collar", P_ALU, disc(DK, 0, 0, -0.02, 0.035, 0.22, 20))
    add("Buttons", P_KEY, lathe(DK, 0, 0, [(0.17, 0.025), (0.17, 0.085), (0.13, 0.125), (0.0, 0.14)], sides=20),
        knob(UP, 0.33, -0.60, TOP, 0.06, 0.04, 10))
    mx, my = SMALL
    add("Dial", c.t(RUBBER, 0.35, 0.85), ribbed(UP, mx, my, 0.09, 10, TOP - 0.01, TOP + 0.085, depth=0.02, inner=0.05))
    add("Dial_Top", P_KEY, lathe(UP, mx, my, [(0.058, TOP + 0.02), (0.058, TOP + 0.10), (0.048, TOP + 0.112), (0.0, TOP + 0.112)], sides=16))

    # the lens: a broad ribbed zoom ring, one bright ring, a fine focus ring, a flared front; the glass is one dome, painted
    bt = lambda cell, lo, hi: kit.tone(cell, LZ - 0.86, LZ + 0.86, lo, hi, 0.0)                                 # noqa: E731
    x = 0.48
    for length, r, paint_, kind, group in ((0.08, 0.80, bt(GRAPHITE, 0.20, 0.55), "plain", "Lens_Mount"), (0.10, 0.70, bt(BLACK, 0.20, 0.75), "plain", "Lens_Barrel"),
                                           (0.40, 0.78, bt(RUBBER, 0.20, 0.90), 16, "Lens_Grip"), (0.05, 0.72, bt(BLACK, 0.20, 0.75), "plain", "Lens_Barrel"),
                                           (0.14, 0.765, bt(RUBBER, 0.25, 0.95), 28, "Lens_Focus"), (0.10, 0.80, bt(ALU, 0.60, 1.0), "plain", "Lens_Ring"),
                                           (0.26, (0.755, LENS_R), bt(GRAPHITE, 0.20, 0.60), "plain", "Lens_Front")):
        r0, r1 = r if isinstance(r, tuple) else (r, r)
        lip = min(0.03, length / 3)
        if kind == 16:
            add(group, paint_, ribbed(FX, LY, LZ, r0, 16, x, x + length, depth=0.05, inner=0.16))
        elif kind == 28:
            add(group, paint_, ribbed(FX, LY, LZ, r0, 28, x, x + length, depth=0.022, inner=0.10))
        else:
            add(group, paint_, lathe(FX, LY, LZ, [(r0 - lip, x), (r0, x + lip), (r1, x + length - lip), (r1 - lip, x + length)], sides=32))
        x += length
    R, D, g = LENS_R, x + 0.13, GLASS
    add("Lens_Front", bt(GRAPHITE, 0.20, 0.60), ring(FX, ngon(LY, LZ, R, 32), ngon(LY, LZ, R - 0.11, 32), x - 0.02, D))
    add("Lens_Throat", bt(BLACK, 0.10, 0.70), lathe(FX, LY, LZ, [(R - 0.105, x - 0.05), (R - 0.105, D - 0.025), (g, D - 0.13)], sides=32))   # a funnel down to the glass
    add("Lens_Glass", kit.flat(SKY, 0.3), lathe(FX, LY, LZ, [(g, D - 0.14), (g, D - 0.118), (g * 0.7, D - 0.09), (0.0, D - 0.082)], sides=32))

    # the back: the display (a picture), the thumb pad and keys; the far side: a door
    kx, kz, kw, kh = SCREEN
    body.seat("Screen_Bezel", FK, 0.48, cutrect(kx, kz, kw + 0.18, kh + 0.18, 0.06), c.t(BLACK, 0.30, 0.75), slots=[rect(kx, kz, kw + 0.03, kh + 0.03)], depth=0.065, sdepth=0.06)
    add("Screen", kit.flat(SKY, 0.5), prism(FK, rect(kx, kz, kw, kh), 0.437, 0.467))
    tx, tz, tr = THUMB
    add("Thumb", P_KEY, lathe(FK, tx, tz, [(tr, 0.49), (tr, 0.535), (tr - 0.02, 0.55), (0.0, 0.55)], sides=20))
    add("Buttons", P_KEY, *[knob(FK, kx_, 0.88, 0.50, 0.075, 0.04, 12) for kx_ in (0.72, 1.00)],
        *[knob(FK, kx_, 1.30, 0.515, 0.065, 0.035, 10) for kx_ in (-0.93, -1.10)])
    body.seat("Door", FF, W, cutrect(0.0, 0.69, 0.56, 0.64, 0.06), c.t(RUBBER, 0.35, 0.80), slots=[rect(0.0, 0.90, 0.24, 0.07)], sdepth=0.03)
    return c.done()


def paint(p):
    art = lambda name: c10.art(N, name)                                                                        # noqa: E731
    glass, screen, finder = p.part("Lens_Glass"), p.part("Screen"), p.part("Finder")
    lit = glass | screen | finder
    red = p.mask & (p.base[..., 0] > 0.45) & (p.base[..., 1] < 0.40) & ~lit
    metal = p.part("Lens_Ring", "Shoe", "Collar", "Lugs")
    dark = p.mask & ~red & ~lit & ~metal
    body, grip, badge = p.part("Body"), p.part("Grip"), p.part("Badge")
    barrel = p.part("Lens_Mount", "Lens_Barrel", "Lens_Grip", "Lens_Focus", "Lens_Ring", "Lens_Front")
    z = p.P[..., 2]
    leather = ((body | grip) & dark & (z > BASE) & (z < COVER)) | p.part("Grip_Pad", "Thumb_Rest", "Door")

    # colour: broad soft falls of light; a fine grain on what is covered in leatherette
    p.gradient((body | grip) & dark, 2, 0.25, 1.45, 0.93, 1.06)
    p.vary(leather, 0.11, 0.04, seed=3)
    py, pz, pw, ph = PAD
    p.decal(p.part("Grip_Pad") & p.facing(FX.n), FX, py, pz, pw, ph, art("ridges"))                             # ridges for the fingers
    p.decal(grip & dark & p.facing(FA.n, 0.9), FA, 0.26, 0.62, 0.05, 0.70, art("seam"))                         # a moulding line down the grip's side

    # light and shadow
    p.occlude(0.80, mask=p.mask & ~red)
    p.occlude(0.55, tint=(0.56, 0.12, 0.20), mask=red)
    p.light(amount=0.13, sky=0.04, mask=dark)                                                                  # one black all over:
    p.light(amount=0.24, mask=p.mask & ~dark)
    p.add(dark & p.facing((0, 0, 1), 0.7), (0.50, 0.44, 0.88), 0.05)                                           # violet only on what looks up
    p.edges(0.040, 0.50, mask=red, colour=(1.0, 0.56, 0.42))
    p.edges(0.032, 0.44, mask=dark, colour=(0.64, 0.60, 0.98))                                                 # and on caught edges
    p.edges(0.030, 0.65, mask=metal)

    p.decal(badge & p.facing(FM.n), FM, 0.0, -0.028, 0.70, 0.70, art("mark"))                                    # the mark stays white: laid on after the shading

    # painted reflections: a band along the barrel's lit side, a sheen down the grip
    a = np.degrees(np.arctan2(z - LZ, p.P[..., 1] - LY))
    band = np.exp(-((a - 122.0) / 17.0) ** 2) + 0.45 * np.exp(-((a - 62.0) / 9.0) ** 2)
    p.add(barrel & ~p.facing(FX.n, 0.8), (0.62, 0.66, 0.94), 0.44 * band)
    p.add(p.part("Lens_Ring"), (1.0, 1.0, 1.0), 0.30 + 0.5 * band)                                           # the bright ring stays bright all the way round
    p.sheen(grip & dark & p.facing((0.5, -0.86, 0.0), 0.3), (0.55, -0.83, 0.0), 1.36, 0.10, 0.20, (0.60, 0.64, 0.92))

    # what is glass or lit is painted as itself
    p.colour[lit] = p.base[lit]
    p.decal(glass, FX, LY, LZ, GLASS * 2, GLASS * 2, art("lens"))
    throat = p.part("Lens_Throat")
    p.decal(throat & p.facing(FX.n, 0.2), FX, LY, LZ, (LENS_R - 0.105) * 2, (LENS_R - 0.105) * 2, art("engraving"))
    p.decal(finder, FK, -LY, 1.78, 0.50, 0.26, art("finder"))
    kx, kz, kw, kh = SCREEN
    p.decal(screen, FK, kx, kz, kw, kh, art("screen"))
    tops = p.part("Dial_Top") & p.facing((0, 0, 1), 0.9)
    p.decal(tops, UP, DIAL[0], DIAL[1], 0.42, 0.42, art("dial"))
    p.decal(tops, UP, SMALL[0], SMALL[1], 0.125, 0.125, art("dial-small"))
    tx, tz, tr = THUMB
    p.decal(p.part("Thumb") & p.facing(FK.n, 0.9), FK, tx, tz, tr * 2, tr * 2, art("pad"))
    p.occlude(0.35, mask=glass | finder)
