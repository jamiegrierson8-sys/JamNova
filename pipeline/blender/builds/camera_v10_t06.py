"""Tier 6, the instant camera (after the user's picture of a classic one-step instant camera).

A wedge: an upright cream face over a charcoal base, the back falling away behind. In order of
importance: the lens in its fat black ring with the family's purple glass; our stripe of four colours
running from the lens down the face and back over the top; the print coming out of the slot with its
picture; then the red shutter button, the lit flash, the finder's moulded tunnel along the top corner
with its rubber eyepiece. The base has a moulded lip under the slot and three ribs round its sides and
back; the film door is a seated plate on the sloping back, with a chrome latch and two hinge knuckles
(the stripe runs across it). The base's underside is a part of its own so it can take little texture.

The stripe, the print's picture, the lettering, the flash's reflector and every glass are painted.
No maker's name or mark is drawn: the stripe's colours and order are our own.
"""
import math

import numpy as np
from mathutils import Vector, geometry

import camera_tiers_v10 as c10
import jamnova_paint as jp
from camera_tiers_v10 import (ALU, BLACK, CREAM, FA, FF, FK, FX, GRAPHITE, RED, RUBBER, UP, WHITE, Frame, bench, box, cutrect, kit, knob, lathe,
                              prism, rect, ribbed, rrect, slab)

N = 6
CHAR, BLK, RUB, REDC, PAPER, CHROME = GRAPHITE, BLACK, RUBBER, RED, WHITE, ALU      # this camera's cells (camera_v10_t06_art.py)
W = 1.14                                                   # half the width
F, TOPZ = 0.72, 2.00                                       # the face, the top
LY, LZ, RING, GLASS = 0.12, 1.42, 0.45, 0.325              # the lens axis, its ring, its glass
SW = 0.38                                                  # the stripe's width
BF = 0.98                                                  # the base's front
_T = math.radians(8.0)
PR = Frame((BF, 0.0, 0.215), (math.sin(_T), 0.0, math.cos(_T)), up=(-math.cos(_T), 0.0, math.sin(_T)))   # the print: across is +Y, up is back into the slot
PRINT = (0.0, -0.31, 1.56, 0.96)
_SL = (-0.94 / 1.4776, -1.14 / 1.4776)                     # the back's fall, in (x, z)
FS = Frame((-0.59, 0.0, 1.43), (_SL[1], 0.0, -_SL[0]), up=(-_SL[0], 0.0, -_SL[1]))   # the sloping back: across is -Y

DOOR = (1.90, 1.04, 0.10)                                  # the film door on the back: width, height, corner
BAND = 0.15                                                # the cream band round each side's dark panel
TY = 0.84                                                  # the finder's tunnel, across
FY, KY = -0.70, 0.84                                       # the flash and the button under it; the knob

WEIGHTS = {"Lens_Glass": 2.2, "Print": 2.0, "Print_Back": 0.3, "Base_Under": 0.25, "Name": 1.5, "Flash": 1.6, "Button": 1.5, "Shell": 1.1}


def strip(c, group, hidden):
    """Take faces out of a group: hidden(centre, normal) says which. For a face that another part
    replaces (the base's underside, given little room in the texture as a part of its own) and for
    two parts that meet face to face."""
    for piece in c.a.groups[group]:
        keep = []
        for f in piece.faces:
            pts = [Vector(piece.verts[i]) for i in f]
            if not hidden(sum(pts, Vector()) / len(pts), geometry.normal(pts)):
                keep.append(f)
        used = sorted({i for f in keep for i in f})
        new = {old: k for k, old in enumerate(used)}
        piece.verts = [piece.verts[i] for i in used]
        piece.faces = [[new[i] for i in f] for f in keep]
        piece.sharp = [(new[a], new[b]) for a, b in piece.sharp if a in new and b in new]


def camera():
    c = c10.Cam(N, 2.1)
    add = c.add
    P_CREAM, P_CHAR = c.t(CREAM, 0.50, 0.95), c.t(CHAR, 0.25, 0.75)
    P_BLACK, P_RUB, P_CHROME = c.t(BLK, 0.20, 0.62), c.t(RUB, 0.15, 0.55), c.t(CHROME, 0.45, 1.0)

    # the shell: one side profile drawn across the camera; the film door seated in its back
    profile = [(1.01, 0.59), (1.01, 0.66), (F, 0.95), (F, 1.92), (F - 0.08, TOPZ), (-0.12, TOPZ), (-1.06, 0.86), (-1.06, 0.59)]   # its underside clear of the name plate's pocket (0.58)
    shell = c.body("Shell", slab(profile, -W, W, e=0.05), P_CREAM)
    shell.seat("Door", FS, 0.0, rrect(0.0, 0.0, *DOOR), P_CREAM, depth=0.045, proud=0.02, width=0.018)
    add("Latch", P_CHROME, bench.plate(FS, cutrect(DOOR[0] / 2 - 0.05, 0.0, 0.15, 0.36, 0.03), 0.0, 0.06, 0.015))          # a slide latch on the door's edge
    add("Hinges", P_CHAR, *[bench.plate(FS, cutrect(-DOOR[0] / 2 - 0.012, sy * 0.27, 0.075, 0.22, 0.02), 0.0, 0.045, 0.012) for sy in (-1, 1)])

    # the base: a moulded lip under the slot, three ribs round the sides and back
    base = c.body("Base", box(-1.03, BF, -W + 0.03, W - 0.03, 0.0, 0.64, e=0.03, bottom=0.04), P_CHAR)
    base.pocket(FX, BF, rect(0.0, 0.215, 1.78, 0.10), depth=0.30)                                              # the slot
    base.seat("Name", FX, BF, cutrect(0.0, 0.46, 1.84, 0.20, 0.03), kit.flat(BLK, 0.45), depth=0.03, proud=0.012)
    add("Base_Lip", P_CHAR, box(BF - 0.05, BF + 0.13, -0.97, 0.97, 0.0, 0.15, c=0.05, e=0.0, top=0.035, bottom=0.03))
    P_RIB, side, pr = c.t(CHAR, 0.45, 0.90), W - 0.03, 0.03
    for z0 in (0.085, 0.20, 0.315):
        bar = dict(e=0.0, top=0.014, bottom=0.014)
        add("Base_Ribs", P_RIB, box(-0.99, BF - 0.10, -side - pr, -side + 0.01, z0, z0 + 0.06, **bar), box(-0.99, BF - 0.10, side - 0.01, side + pr, z0, z0 + 0.06, **bar),
            box(-1.03 - pr, -1.02, -side + 0.04, side - 0.04, z0, z0 + 0.06, **bar))
    add("Base_Under", kit.flat(CHAR, 0.2), prism(UP, cutrect((BF - 1.03) / 2, 0.0, BF + 1.03 - 0.078, 2 * side - 0.078, 0.006), 0.0, 0.012))   # a hair over the flat it replaces, corners and all
    add("Print", kit.flat(PAPER, 0.9), prism(PR, rect(*PRINT), -0.012, 0.012))
    add("Print_Back", kit.flat(PAPER, 0.6), prism(PR, rect(*PRINT), -0.014, -0.012))
    for fr in (FA, FF):                                                                                        # strap lugs
        add("Lugs", P_CHROME, knob(fr, -0.25 if fr is FA else 0.25, 1.30, W, 0.075, 0.05, 10))

    # the face: lens, flash, shutter button, the lighten-darken knob
    shell.seat("Flash_Frame", FX, F, cutrect(FY, 1.64, 0.62, 0.38, 0.05), P_CHROME, slots=[rect(FY, 1.64, 0.50, 0.26)], depth=0.05, sdepth=0.045)
    add("Flash", kit.flat(PAPER, 0.9), prism(FX, rect(FY, 1.64, 0.48, 0.24), F - 0.03, F - 0.004))
    add("Lens_Ring", kit.tone(BLK, LZ - 0.5, LZ + 0.5, 0.15, 0.65, 0.0),
        lathe(FX, LY, LZ, [(RING + 0.04, F - 0.01), (RING + 0.04, F + 0.05), (RING, F + 0.085), (RING, F + 0.23), (RING - 0.035, F + 0.265),
                           (GLASS + 0.045, F + 0.265), (GLASS + 0.005, F + 0.20)], sides=32))
    add("Lens_Grip", kit.tone(RUB, LZ - 0.5, LZ + 0.5, 0.10, 0.60, 0.0), ribbed(FX, LY, LZ, RING + 0.034, 28, F + 0.095, F + 0.215, depth=0.024, inner=0.06))
    add("Lens_Glass", kit.flat(BLK, 0.5), lathe(FX, LY, LZ, [(GLASS, F + 0.19), (GLASS, F + 0.215), (GLASS * 0.80, F + 0.25)], sides=32))
    add("Button_Ring", P_BLACK, lathe(FX, FY, 1.13, [(0.215, F - 0.01), (0.215, F + 0.045), (0.185, F + 0.07)], sides=20))
    add("Button", kit.flat(REDC, 0.7), knob(FX, FY, 1.13, F + 0.06, 0.145, 0.075, 20))
    add("Knob", P_BLACK, knob(FX, KY, 1.14, F - 0.01, 0.125, 0.085, 16))

    # the finder: a moulded tunnel along the top corner, a wider frame round its window, a rubber eyecup behind
    rr = lambda w, h, r, z: rrect(TY, z, w, h, r)                                                               # noqa: E731
    tunnel = c.body("Tunnel", kit.loft(FX, [(rr(0.42, 0.30, 0.07, 1.93), -0.22), (rr(0.42, 0.30, 0.07, 1.93), F - 0.07), (rr(0.50, 0.36, 0.06, 1.91), F - 0.01),
                                            (rr(0.50, 0.36, 0.06, 1.91), F + 0.07)]), P_CHAR)
    tunnel.pocket(FX, F + 0.07, rect(TY, 1.91, 0.34, 0.22), depth=0.05)
    add("Finder_Glass", kit.flat(BLK, 0.5), prism(FX, rect(TY, 1.91, 0.33, 0.21), F + 0.005, F + 0.03))
    add("Eyepiece", P_RUB, kit.loft(FX, [(rr(0.48, 0.34, 0.10, 1.93), -0.46), (rr(0.54, 0.39, 0.11, 1.93), -0.42), (rr(0.45, 0.32, 0.08, 1.93), -0.27),
                                         (rr(0.40, 0.28, 0.07, 1.93), -0.20)]))
    c.done()
    strip(c, "Base", lambda at, n: n.z < -0.9 and at.z < 0.005)                   # the underside is a part of its own (Base_Under)
    strip(c, "Print", lambda at, n: n.dot(PR.n) < -0.9)                           # the print's two halves meet face to face
    strip(c, "Print_Back", lambda at, n: n.dot(PR.n) > 0.9)
    return c


def ramp(p, mask, dark, light, axis, lo, hi):
    t = jp.smooth(lo, hi, p.P[mask][:, axis])
    p.colour[mask] = np.array(dark) + (np.array(light) - np.array(dark)) * t[:, None]


def streaks(p, mask, fr, cx, cy, bands):
    """Painted reflections round a turned part: bands of light (amount > 0) and dark (< 0) lying at
    angles round its axis. bands: [(angle, width, amount)]."""
    x, y, _ = p.plane(fr)
    ang = np.degrees(np.arctan2(y[mask] - cy, x[mask] - cx))
    c = p.colour[mask]
    for at, width, amount in bands:
        k = np.exp(-(((ang - at + 180.0) % 360.0 - 180.0) / width) ** 2)[:, None]
        c = 1.0 - (1.0 - c) * (1.0 - amount * k) if amount > 0 else c * (1.0 + amount * k)
    p.colour[mask] = c


def groove(p, mask, d, width=0.012, dark=0.55, light=0.30):
    """A moulded seam drawn along the line d = 0: a dark groove, a caught light beside it."""
    p.tint(mask & (np.abs(d) < width), (0.25, 0.20, 0.22), dark)
    p.add(mask & (d > width) & (d < width * 2.6), (1.0, 1.0, 1.0), light)


def paint(p):
    art = lambda name: c10.art(N, name)                                                                        # noqa: E731
    X, Z = p.P[..., 0], p.P[..., 2]
    shell, base, ring_, tunnel, door = p.part("Shell"), p.part("Base*"), p.part("Lens_Ring"), p.part("Tunnel"), p.part("Door")
    cream = shell | door
    char_lo, char_hi = (0.12, 0.12, 0.15), (0.27, 0.27, 0.32)

    # colour first. The cream shell: warm, a little deeper towards the foot
    ramp(p, cream, (0.935, 0.865, 0.725), (0.995, 0.95, 0.83), 2, 0.5, TOPZ)
    p.vary(cream, 0.02, 0.6, warm=0.04)
    # each side carries a dark grained panel inside a band of cream (the reference's dark sides)
    side = shell & (np.abs(p.N[..., 1]) > 0.9)
    inward = np.minimum(np.minimum(F - X, TOPZ - Z), np.minimum((X + 0.12) * 0.7716 - (Z - TOPZ) * 0.6362, (Z - 0.95) * 0.7071 - (X - F) * 0.7071))
    panel = side & (inward > BAND)
    ramp(p, panel, char_lo, char_hi, 2, 0.5, TOPZ)
    grain = jp.noise(p.P[panel] * np.array([1.0, 0.2, 1.0]), 0.022, 3) - 0.5
    p.colour[panel] = np.clip(p.colour[panel] * (1.0 + 0.30 * grain[:, None]), 0.0, 1.0)                         # leatherette
    groove(p, side, BAND - inward, 0.013, 0.7, 0.25)
    p.vary(base | tunnel, 0.035, 0.45)
    p.add(p.part("Base_Ribs"), (0.5, 0.5, 0.6), 0.22)                                                          # the ribs a shade lighter than the base
    # the film door on the back: the count of prints left, our mark; its latch is grooved for the thumb
    back = door & p.facing(FS.n, 0.9)
    p.decal(back, FS, -0.62, -0.14, 0.56, 0.45, art("counter"))
    p.decal(back, FS, 0.46, -0.20, 0.36, 0.36, art("mark"))
    latch = p.part("Latch")
    p.tint(latch & p.facing(FS.n, 0.9), (0.45, 0.46, 0.52), 0.5 + 0.5 * np.sin(p.plane(FS)[1] * 2 * np.pi / 0.062))
    # our stripe: down the face and the chin, over the top and down the back
    p.decal(cream & p.facing(FX.n, 0.5), FX, LY, 1.20, SW, 1.40, art("stripe-upright"))
    p.decal(cream & p.facing(UP.n, 0.3), UP, -0.20, LY, 2.00, SW, art("stripe-flat"))
    p.decal(p.part("Print") & p.facing(PR.n, 0.5), PR, *PRINT, art("print"))
    p.decal(p.part("Name") & p.facing(FX.n), FX, 0.0, 0.46, 1.84, 0.20, art("name"))

    # then light and shadow
    p.occlude(0.78)
    p.light(amount=0.20)
    p.edges(0.030, 0.30, mask=cream)
    p.edges(0.030, 0.28, mask=~cream)
    p.sheen(shell & p.facing(FX.n, 0.9), (0.0, 0.70, 0.71), 0.62, 0.16, 0.20)                                   # a soft reflection across the face
    p.sheen(panel, (0.6, 0.0, 0.8), 0.75, 0.22, 0.10)
    p.sheen(tunnel & p.facing(UP.n, 0.5), (0.7, 0.7, 0.0), 0.85, 0.12, 0.16)
    lx, lz, _ = p.plane(FX)
    radius = np.hypot(lx - LY, lz - LZ)
    wall = ring_ & (np.abs(p.N[..., 0]) < 0.5) & (radius > RING - 0.02)
    inner = ring_ & (radius < GLASS + 0.05)                                                                    # the bevel down to the glass: a bright metal ring
    p.fill(inner, (0.72, 0.74, 0.80))
    streaks(p, inner, FX, LY, LZ, [(120, 34, 0.75), (-60, 30, 0.45), (30, 30, -0.45), (210, 30, -0.45)])
    streaks(p, wall, FX, LY, LZ, [(115, 18, 0.34), (150, 8, 0.16), (-62, 28, 0.14)])
    streaks(p, ring_ & ~wall & ~inner, FX, LY, LZ, [(120, 30, 0.28), (-60, 34, 0.12), (30, 30, -0.25)])
    streaks(p, p.part("Lens_Grip"), FX, LY, LZ, [(115, 18, 0.26), (-62, 28, 0.10)])
    streaks(p, p.part("Lugs"), FA, -0.25, 1.30, [(120, 40, 0.3)])

    # glass, light, and what is glossy
    glass = p.part("Lens_Glass")
    p.decal(glass, FX, LY, LZ, GLASS * 2, GLASS * 2, art("lens"))
    p.occlude(0.35, mask=glass)
    flash = p.part("Flash") & p.facing(FX.n)
    p.decal(flash, FX, FY, 1.64, 0.48, 0.24, art("flash"))
    p.decal(p.part("Finder_Glass") & p.facing(FX.n), FX, TY, 1.91, 0.33, 0.21, art("finder"))
    cup = p.part("Eyepiece") & p.facing(FK.n, 0.9)                                                             # the eyecup's end: dark, the glass set in it
    p.tint(cup, (0.35, 0.35, 0.40), 0.6)
    p.decal(cup, FK, -TY, 1.93, 0.30, 0.17, art("finder"))
    p.decal(p.part("Button") & p.facing(FX.n, 0.3), FX, FY, 1.13, 0.30, 0.30, art("button"))
    p.decal(p.part("Knob") & p.facing(FX.n, 0.6), FX, KY, 1.14, 0.25, 0.25, art("knob"))
    p.spill(flash, (1.0, 0.88, 0.60), radius=0.12, amount=0.35, onto=p.part("Flash_Frame") | shell)
