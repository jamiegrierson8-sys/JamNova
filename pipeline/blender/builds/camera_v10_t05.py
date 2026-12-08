"""Tier 5, the camcorder (after the user's flat illustration: silver lens barrel, grey body, a screen
folded out to the side, a red record light).

A hand-held camcorder, long along its lens. In order of importance: the lens, a big silver barrel with an
orange neck ring under a black hood, the family's purple glass; the screen folded out on the show side,
showing the view with the marks of a recording; then the body, which is one loft in two masses: a tall
silver head behind the lens, and a lower graphite body stepping down behind it, flat on the show side
(the key panel sits there) and swelling out on the hand side under the strap. On the rear deck the orange
record key and the zoom rocker; on the head's far side the mode dial; along the top the finder, rising
to the eye, and the microphone across the head. One accent: orange.

Colour blocks, lettering, keys, stitching, the dial's face and both displays are painted, not modelled.
"""
import math

import numpy as np

import camera_tiers_v10 as c10
import jamnova_paint as jp
from camera_tiers_v10 import (ALU, BLACK, DARK, FA, FF, FK, FX, GRAPHITE, RED, RUBBER, UP, YELLOW, Frame, box, cutrect, kit, knob, lathe, ngon,
                              prism, ribbed, ring, rrect)

N = 5
SILVER, GRAPH, BLK, RUB, ORANGE, REDC, DEEP = ALU, GRAPHITE, BLACK, RUBBER, YELLOW, RED, (6, 2)     # this camera's cells (camera_v10_t05_art.py)
S, BOT, TOP, DECK = 0.58, 0.01, 1.41, 1.27                 # the body: half the head's width, its foot, the head's top, the rear deck's
SWELL, CORNER = 0.78, 0.24                                 # how far the hand side swells out; the section's corner
CZ = 0.71
LY, LZ, GLASS = 0.0, 0.72, 0.48                            # the lens axis, the radius of its glass
COLLAR = 0.03                                              # forward of this the body is the silver head
HX, PW, PH = 0.30, 0.92, 0.80                              # the screen: its hinge, its size
PY = -(S + 0.09 + PW / 2)
SCR = (PW - 0.13, PH - 0.15)                               # the display itself
BAY = (-0.44, 0.62, 1.06, 0.64)
_A = math.radians(10.0)                                    # the finder rises towards the eye
FV = Frame((0.02, 0.0, TOP - 0.05), (-math.cos(_A), 0.0, math.sin(_A)), up=(math.sin(_A), 0.0, math.cos(_A)))
MX, MZ, MR, MH = 0.36, TOP + 0.125, 0.155, 0.40            # the microphone, lying across: its axis, radius, half length
KEY = (-0.60, 0.36)                                        # the record key on the rear deck, under the thumb
ROCK = (-0.27, 0.36, 0.24, 0.20)                           # the zoom rocker beside it
DIAL = (0.29, 0.74, 0.21)                                  # the mode dial on the head's far side: x, z, radius
STRAP = (-0.50, 0.64, 0.80, 0.50)                          # the strap's face: x, z, length, height

WEIGHTS = {"Lens_Glass": 2.2, "Screen": 2.6, "Bay": 1.5, "Panel": 1.25, "Lens_Grip": 0.7, "Dial_Cap": 1.5, "Key": 1.5}


def camera():
    c = c10.Cam(N, 1.8)
    add = c.add
    P_GRAPH, P_SILVER = c.t(GRAPH, 0.30, 0.78), c.t(SILVER, 0.20, 0.70)
    P_BLACK, P_RUB = c.t(BLK, 0.20, 0.62), c.t(RUB, 0.15, 0.55)

    # the body: one section drawn along the lens. The show side stays flat; the far side swells out for
    # the hand; the top steps up from the rear deck to the head that carries the lens
    def sec(top, far, inset=0.0):
        return rrect((far - S) / 2, (BOT + top) / 2, far + S - 2 * inset, top - BOT - 2 * inset, CORNER - inset * 0.3)
    body = c.body("Body", kit.loft(FX, [(sec(1.20, 0.60, 0.10), -1.20), (sec(1.20, 0.60), -1.09), (sec(1.22, SWELL), -0.86), (sec(DECK, SWELL), -0.10),
                                        (sec(TOP, S), 0.02), (sec(TOP, S), 0.52), (sec(TOP, S, 0.06), 0.62)]), P_GRAPH)
    body.seat("Bay", FA, S, cutrect(*BAY, 0.06), kit.flat(BLK, 0.35), depth=0.05, proud=-0.015)   # where the screen folds away; its keys are painted

    # the screen, folded out on the show side: the display faces the back
    add("Hinge", P_GRAPH, lathe(UP, HX, -S - 0.045, [(0.075, CZ - 0.36), (0.075, CZ + 0.36)], sides=12))
    add("Panel", P_SILVER, kit.slab(FX, rrect(PY, CZ, PW, PH, 0.08), HX - 0.065, HX + 0.065, front=0.025, back=0.025, segs=1))
    add("Screen", kit.flat(DEEP, 0.4), prism(FK, rrect(-PY, CZ, *SCR, 0.03), -(HX - 0.065) - 0.004, -(HX - 0.065) + 0.010))

    # the lens: mount, silver barrel, rubber zoom ring, the hood's orange neck, a black hood
    bt = lambda cell, lo, hi: kit.tone(cell, LZ - 0.75, LZ + 0.75, lo, hi, 0.0)                                 # noqa: E731
    x = 0.60
    for length, r, paint_, kind, group in ((0.10, 0.635, bt(GRAPH, 0.25, 0.70), "plain", "Lens_Mount"), (0.32, 0.575, bt(SILVER, 0.15, 0.65), "plain", "Lens_Barrel"),
                                           (0.22, 0.62, bt(RUB, 0.10, 0.55), "ribs", "Lens_Grip"), (0.05, 0.59, bt(SILVER, 0.15, 0.65), "plain", "Lens_Barrel")):
        lip = min(0.03, length / 3)
        if kind == "ribs":
            add(group, paint_, ribbed(FX, LY, LZ, r, 20, x, x + length, depth=0.04, inner=0.14))
        else:
            add(group, paint_, lathe(FX, LY, LZ, [(r - lip, x), (r, x + lip), (r, x + length - lip), (r - lip, x + length)], sides=32))
        x += length
    add("Lens_Accent", bt(ORANGE, 0.45, 1.0), ring(FX, ngon(LY, LZ, 0.64, 32), ngon(LY, LZ, 0.55, 32), x - 0.01, x + 0.18))
    add("Hood", bt(BLK, 0.20, 0.65), ring(FX, ngon(LY, LZ, 0.70, 32), ngon(LY, LZ, 0.615, 32), x + 0.15, x + 0.33))
    add("Lens_Dark", DARK, lathe(FX, LY, LZ, [(0.62, x - 0.03), (0.62, x + 0.03)], sides=32))
    add("Lens_Bezel", bt(SILVER, 0.20, 0.75), ring(FX, ngon(LY, LZ, 0.555, 32), ngon(LY, LZ, GLASS - 0.01, 32), x + 0.01, x + 0.065))
    add("Lens_Glass", kit.flat(DEEP, 0.5), lathe(FX, LY, LZ, [(GLASS, x + 0.02), (GLASS, x + 0.05), (GLASS * 0.82, x + 0.092)], sides=32))

    # the head's top: the microphone across it, the red record light; the finder runs back from the head to its eyecup
    add("Mic", P_BLACK, lathe(FA, MX, MZ, [(MR - 0.055, -MH), (MR, -MH + 0.05), (MR, MH - 0.05), (MR - 0.055, MH)], sides=16))   # its ribbed windshield is painted
    add("Mic_Mount", P_SILVER, box(MX - 0.14, MX + 0.14, -0.20, 0.20, TOP - 0.06, TOP + 0.05, c=0.04, e=0.015))
    add("Rec_Ring", P_BLACK, lathe(UP, 0.12, -0.31, [(0.085, TOP - 0.03), (0.085, TOP + 0.015), (0.07, TOP + 0.028)], sides=12))
    add("Rec", kit.flat(REDC, 0.85), knob(UP, 0.12, -0.31, TOP + 0.015, 0.058, 0.045, 12))
    add("Finder", P_BLACK, lathe(FV, 0.0, 0.0, [(0.16, -0.02), (0.20, 0.04), (0.20, 1.10), (0.17, 1.14), (0.17, 1.22)], sides=20))
    add("Eyecup", P_RUB, lathe(FV, 0.0, 0.0, [(0.19, 1.20), (0.27, 1.29), (0.27, 1.42), (0.235, 1.46)], sides=20))

    # the rear deck, under the thumb: the orange record key, the zoom rocker
    kx, ky = KEY
    add("Key_Ring", P_SILVER, lathe(UP, kx, ky, [(0.14, DECK - 0.07), (0.14, DECK - 0.005), (0.118, DECK + 0.012)], sides=16))
    add("Key", kit.flat(ORANGE, 0.75), knob(UP, kx, ky, DECK - 0.005, 0.105, 0.065, 16))
    rx, ry, rl, rw = ROCK
    add("Rocker", P_SILVER, box(rx - rl / 2, rx + rl / 2, ry - rw / 2, ry + rw / 2, DECK - 0.06, DECK + 0.05, c=0.04, e=0.0, top=0.03))

    # the head's far side: the mode dial. The back: the battery. The swell: the padded strap between two buckles
    dx, dz, dr = DIAL
    add("Dial", P_SILVER, ribbed(FF, -dx, dz, dr, 14, S - 0.01, S + 0.085, depth=0.035, inner=0.08))
    add("Dial_Cap", P_SILVER, lathe(FF, -dx, dz, [(dr - 0.05, S - 0.01), (dr - 0.05, S + 0.105), (dr - 0.07, S + 0.125), (0.0, S + 0.125)], sides=20))
    add("Battery", P_BLACK, box(-1.44, -1.16, -0.36, 0.36, 0.16, 0.98, c=0.05, e=0.02))
    sx, sz, sl, sh = STRAP
    pad = [(sx - sl / 2 + 0.02, SWELL - 0.04), (sx + sl / 2 - 0.02, SWELL - 0.04), (sx + sl / 2 - 0.08, SWELL + 0.09), (sx + sl / 2 - 0.22, SWELL + 0.16),
           (sx - sl / 2 + 0.22, SWELL + 0.16), (sx - sl / 2 + 0.08, SWELL + 0.09)]
    add("Strap", P_RUB, kit.slab(UP, pad, sz - sh / 2, sz + sh / 2, front=0.04, back=0.04, segs=1))
    add("Buckles", P_SILVER, box(sx + sl / 2 - 0.06, sx + sl / 2 + 0.05, SWELL - 0.07, SWELL + 0.07, sz - 0.19, sz + 0.19, e=0.015),
        box(sx - sl / 2 - 0.05, sx - sl / 2 + 0.06, SWELL - 0.08, SWELL + 0.07, sz - 0.19, sz + 0.19, e=0.015))
    return c.done()


def ramp(p, mask, dark, light, axis, lo, hi):
    """One colour running to another along an axis."""
    t = jp.smooth(lo, hi, p.P[mask][:, axis])
    p.colour[mask] = np.array(dark) + (np.array(light) - np.array(dark)) * t[:, None]


def streaks(p, mask, fr, cx, cy, bands):
    """Painted reflections round a turned part: bands of light (amount > 0) and dark (< 0) lying at
    angles round its axis, as polished metal and gloss plastic are drawn. bands: [(angle, width, amount)]."""
    x, y, _ = p.plane(fr)
    ang = np.degrees(np.arctan2(y[mask] - cy, x[mask] - cx))
    c = p.colour[mask]
    for at, width, amount in bands:
        k = np.exp(-(((ang - at + 180.0) % 360.0 - 180.0) / width) ** 2)[:, None]
        c = 1.0 - (1.0 - c) * (1.0 - amount * k) if amount > 0 else c * (1.0 + amount * k)
    p.colour[mask] = c


def paint(p):
    art = lambda name: c10.art(N, name)                                                                        # noqa: E731
    X, Y, Z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    body = p.part("Body")
    collar = body & (X > COLLAR)
    panel, strap, barrel = p.part("Panel"), p.part("Strap"), p.part("Lens_Barrel")
    silver = collar | panel | barrel | p.part("Mic_Mount", "Buckles", "Lens_Bezel", "Dial*", "Rocker", "Key_Ring")
    graphite = (body & ~collar) | p.part("Lens_Mount", "Hinge")
    round_ = np.abs(p.N[..., 0]) < 0.5                                                                         # the walls of what is turned about the lens
    orange = (1.0, 0.50, 0.10)

    # colour first
    steps = np.interp(Z[collar] / TOP, [0.0, 0.22, 0.40, 0.52, 0.80, 1.0], [0.34, 0.44, 0.25, 0.46, 0.54, 0.62])  # the silver head is paint on the one body:
    p.colour[collar] = steps[:, None] * np.array([0.96, 0.99, 1.07])                                           # metal drawn as light, a dark horizon, light again
    ramp(p, panel, (0.42, 0.44, 0.50), (0.60, 0.62, 0.68), 2, CZ - PH / 2, CZ + PH / 2)
    p.gradient(graphite, 2, 0.0, TOP, 0.84, 1.14)
    p.vary(graphite, 0.035, 0.45)
    p.fill(body & (np.abs(X - COLLAR) < 0.016), (0.07, 0.07, 0.10), 0.9)                                       # the seam between them
    p.fill(body & (np.abs(X - COLLAR - 0.03) < 0.012), (1.0, 1.0, 1.0), 0.30)
    p.fill(graphite & body & (np.abs(Z - 1.035) < 0.018) & (np.abs(p.N[..., 2]) < 0.7), orange)                  # an orange line round the shoulder
    p.fill(body & ~collar & (np.abs(X + 0.93) < 0.011), (0.07, 0.07, 0.10), 0.7)                               # the seam of the back cap
    p.decal(p.part("Bay") & p.facing(FA.n), FA, *BAY, art("bay"))
    p.decal(panel & p.facing(FX.n), FX, PY, CZ, PW, PH, art("panel"))
    p.decal(strap & p.facing(FF.n, 0.8), FF, -STRAP[0], STRAP[1], STRAP[2], STRAP[3], art("strap"))
    mic = p.part("Mic")
    shield = mic & (np.abs(Y) < MH - 0.10)                                                                     # the microphone's windshield: black, ribbed
    p.fill(mic & ~shield, (0.50, 0.52, 0.58))
    p.fill(shield, (0.07, 0.07, 0.09))
    p.fill(shield & (np.sin(Y * 2 * np.pi / 0.074) > 0.1), (0.27, 0.28, 0.33))
    finder = p.part("Finder")
    along = p.plane(FV)[2]
    p.fill(finder & (np.abs(along - 1.02) < 0.045), (0.55, 0.57, 0.63))                                       # a silver band before the eyecup
    p.fill(finder & (np.abs(along - 0.16) < 0.022), orange)                                                    # and an orange one where it leaves the head
    p.decal(p.part("Battery") & p.facing(FK.n), FK, 0.0, 0.57, 0.66, 0.76, art("label"))
    p.decal(barrel & p.facing(UP.n, 0.75), UP, 0.86, 0.0, 0.62, 0.124, art("zoom"), 0.85, turn=90.0)
    p.decal(p.part("Rocker") & p.facing(UP.n, 0.9), UP, ROCK[0], ROCK[1], ROCK[2] * 0.86, ROCK[3] * 0.60, art("wt"))

    # then light and shadow
    p.occlude(0.78)
    p.light(amount=0.20)
    p.edges(0.030, 0.34, mask=silver)
    p.edges(0.028, 0.26, mask=~silver)
    streaks(p, (barrel | p.part("Lens_Bezel")) & round_, FX, LY, LZ, [(112, 20, 0.50), (150, 9, 0.24), (40, 26, -0.40), (205, 30, -0.45), (-70, 30, 0.18)])
    streaks(p, p.part("Hood", "Lens_Mount") & round_, FX, LY, LZ, [(115, 16, 0.22), (-65, 26, 0.10)])
    streaks(p, p.part("Lens_Accent") & round_, FX, LY, LZ, [(112, 20, 0.50), (205, 30, -0.30)])
    streaks(p, p.part("Mic") & (np.abs(p.N[..., 1]) < 0.5), FA, MX, MZ, [(100, 22, 0.42), (-80, 30, -0.25)])
    streaks(p, p.part("Finder", "Eyecup") & (np.abs(p.N @ np.array(FV.n)) < 0.5), FV, 0.0, 0.0, [(70, 16, 0.22)])
    streaks(p, p.part("Dial") & (np.abs(p.N[..., 1]) < 0.5), FF, -DIAL[0], DIAL[1], [(115, 24, 0.40), (-60, 30, -0.25)])
    p.sheen(collar, (0.0, -0.5, 0.85), 1.30, 0.10, 0.16)                                                       # a long light along each shoulder
    p.sheen(graphite & body, (0.0, -0.5, 0.85), 1.17, 0.09, 0.14)
    p.sheen(panel & p.facing(FX.n), (0.0, 0.75, 0.66), 0.02, 0.10, 0.45)                                       # a reflection across the lid
    p.sheen(panel & p.facing(FX.n), (0.0, 0.75, 0.66), -0.16, 0.03, 0.28)

    # glass and light: no shadow falls on them; and the faces of the dial and the record key
    glass = p.part("Lens_Glass")
    p.decal(glass, FX, LY, LZ, GLASS * 2, GLASS * 2, art("lens"))
    p.occlude(0.35, mask=glass)
    screen = p.part("Screen") & p.facing(FK.n)
    p.fill(panel & p.facing(FK.n), (0.05, 0.05, 0.07))                                                         # the display's black surround
    p.decal(screen, FK, -PY, CZ, *SCR, art("screen"))
    p.decal(p.part("Eyecup") & p.facing(FV.n, 0.9), FV, 0.0, 0.0, 0.40, 0.40, art("eyepiece"))
    p.decal(p.part("Dial_Cap") & p.facing(FF.n, 0.5), FF, -DIAL[0], DIAL[1], (DIAL[2] - 0.05) * 2, (DIAL[2] - 0.05) * 2, art("dial"))
    p.decal(p.part("Key") & p.facing(UP.n, 0.3), UP, KEY[0], KEY[1], 0.21, 0.21, art("key"))
    rec = p.part("Rec")
    p.colour[rec] = p.base[rec]
    p.add(rec & p.facing((0.3, -0.3, 0.9), 0.8), (1.0, 0.9, 0.8), 0.6)
    p.spill(rec, (1.0, 0.25, 0.15), radius=0.09, amount=0.40)
