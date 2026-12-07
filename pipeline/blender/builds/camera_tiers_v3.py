"""Camera tiers, third version: the second version's models with their colour, materials and surfaces reworked to C39.

The second build (`camera_tiers_v2.py`) was judged improved in geometry and still visually flat: tier 1
toy-like, tier 6's green weak, tier 3's colours fine. The models are kept (the same blocks, lenses, grips
and stands, at the same sizes). What changes:

  - colour: a dark body, one supporting colour and one restrained accent per camera
    (charcoal, black, graphite, navy and muted metal; accents in red, cream, silver, muted blue, tan, gold),
  - materials told apart by value: coated bodies, near-black rubber grips and zoom rings, satin graphite
    barrels, bright metal rings with a seam either side, steel mounts,
  - lens glass in more levels, set deeper: rim, baffle, bezel, dome, a coating ring, the centre element,
  - screens that show something: framing guides, a record dot, a battery block, bars,
  - a few seams and doors where a face was empty.

    import camera_tiers_v3 as ct; ct.build_all()

Slugs `camera-tier-NN-v3`, `camera-stand-NN-v3`; object prefixes `CAMNNv3_`, `STDNNv3_`.
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import desk_set_common as common  # noqa: E402  (not reloaded here: LESSONS rule 45)
from desk_set_common import (ALU, CAPS, DARK, FRAMES, RUBBER, STEEL, Frame, UP, along, at,  # noqa: E402
                             chamfer, cut, cutrect, kit, lathe, ngon, prism, rect, ring)
import gaming_pc_hs_v3 as bench  # noqa: E402  (read only)
import pc_tiers_v2 as tiers      # noqa: E402  (read only)
import camera_tiers as v1        # noqa: E402  (the first build: helpers only)
import camera_tiers_v2 as v2     # noqa: E402  (the second build: helpers only)

SCALE, EDGE = bench.SCALE, bench.EDGE
FA, FF, FX, FK = v1.FA, v1.FF, v1.FX, v1.FK
box, slab, knob, disc, rod, tube, glass, badge = v1.box, v1.slab, v1.knob, v1.disc, v1.rod, v1.tube, v1.glass, v1.badge
ribbed, dial, switch, legs = v2.ribbed, v2.dial, v2.switch, v2.legs
HEIGHT, LEGS = v1.HEIGHT, v1.LEGS

# --------------------------------------------------------------------------- colour
ATLAS = os.path.join(common.ROOT, "assets", "textures", "camera-tiers-v3", "camera-tiers-v3-atlas.png")
YELLOW, GLASS, GREEN, WHITE, GOLD = v1.YELLOW, v1.GLASS, v1.GREEN, v1.WHITE, v1.GOLD
OLDGREY, OLDGREY_DARK, OFFWHITE, BLACK, RED = v1.OLDGREY, v1.OLDGREY_DARK, v1.OFFWHITE, v1.BLACK, v1.RED
NAVY, SKY, CREAM, TAN, BRICK = v2.NAVY, v2.SKY, v2.CREAM, v2.TAN, v2.BRICK
GRAPHITE, COAT = (6, 3), (7, 1)                 # the two cells this version repaints (camera_tiers_v3_atlas.py)


def skin():
    mat = bpy.data.materials.get("JamNova_CameraTiersV3")
    if mat is None:
        mat = kit.atlas_material("JamNova_CameraTiersV3", bpy.data.images.load(ATLAS, check_existing=True))
    return mat


def Cam(n, top):
    return v1.Thing(f"camera-tier-{n:02d}-v3", f"CAM{n:02d}v3", top)


def Stand(n):
    return v1.Thing(f"camera-stand-{n:02d}-v3", f"STD{n:02d}v3", HEIGHT[n])


# --------------------------------------------------------------------------- parts new to this version
def ccw(pts):
    area = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1]))
    return pts if area > 0 else pts[::-1]


def marks(c, fr, top, cx, cz, w, h, kind):
    """What a screen shows, standing just off the glass: "frame" (framing guides, a record dot, a battery
    block), "info" (three lines of settings, a block, a battery), "hist" (a histogram, a dot)."""
    d0 = top - 0.030
    P_W, P_G, P_R, P_B = kit.flat(WHITE, 0.25, 0.0), kit.flat(GREEN, 0.30, 0.0), kit.flat(RED, 0.25, 0.0), kit.flat(SKY, 0.20, 0.0)
    put = lambda paint, *outs: c.add("Screen_UI", paint, *[prism(fr, ccw(list(o)), d0, top) for o in outs])    # noqa: E731
    t = 0.06
    x0, x1, z0, z1 = cx - w / 2, cx + w / 2, cz - h / 2, cz + h / 2
    if kind == "frame":
        a = min(w, h) * 0.30
        put(P_W, *[[(X, Z), (X + sx * a, Z), (X + sx * a, Z + sz * t), (X + sx * t, Z + sz * t), (X + sx * t, Z + sz * a), (X, Z + sz * a)]
                   for X, sx in ((x0, 1), (x1, -1)) for Z, sz in ((z0, 1), (z1, -1))])
        put(P_R, ngon(x0 + t + 0.10, z1 - t - 0.09, 0.05, 8))
        put(P_G, rect(x1 - t - 0.13, z1 - t - 0.09, 0.16, 0.07))
    elif kind == "info":
        put(P_W, *[rect(x0 + w * ln / 2, cz + h * dz, w * ln, 0.07) for dz, ln in ((0.30, 0.50), (0.0, 0.34), (-0.30, 0.42))])
        put(P_B, rect(x1 - w * 0.13, cz - h * 0.15, w * 0.26, h * 0.40))
        put(P_G, rect(x1 - w * 0.13, cz + h * 0.34, w * 0.26, 0.07))
    elif kind == "hist":
        bw = w / 8.5
        put(P_W, *[rect(x0 + bw * (0.5 + 1.5 * k), z0 + h * 0.75 * s / 2, bw, h * 0.75 * s) for k, s in enumerate((0.30, 0.55, 0.90, 0.65, 0.40, 0.22))])
        put(P_R, ngon(x1 - 0.07, z1 - 0.07, 0.05, 8))


def screen(c, body, fr, face, cx, cz, w, h, lo, hi, bezel=0.07, paint=None, ui=None):
    """A display: a dark bezel plate seated in the body, the glass lying deep in its window, marks on the glass."""
    body.seat("Screen_Bezel", fr, face, cutrect(cx, cz, w, h, 0.05), paint or c.t(BLACK, 0.20, 0.50), slots=[rect(cx, cz, w - 2 * bezel, h - 2 * bezel)], depth=0.065, sdepth=0.06)
    f = face + 0.015
    gw, gh = w - 2 * bezel - 0.03, h - 2 * bezel - 0.03
    c.add("Screen", glass(lo, hi), prism(fr, rect(cx, cz, gw, gh), f - 0.058, f - 0.030))
    if ui:
        marks(c, fr, f - 0.006, cx, cz, gw - 0.10, gh - 0.10, ui)


def lens(c, y, z, x, stages, rim=0.16, glass=0.62, sides=24, bezel=None):
    """A lens along +X from x. stages: [(length, radius or (r0, r1), paint, kind)]; kind "plain", "grip" (raised
    bands), "ribs" (lengthwise ribs; not first or last), "gear" (a cine lens's toothed ring), "ring" (a trim
    ring), "glow" (a lit ring). Every stage is chamfered at both ends, so a seam shows between neighbours.
    The front is hollow and stepped: rim, baffle, bezel, the glass dome, a coating ring, the centre element.
    Returns the x of the front."""
    paint, r1 = None, 0.0
    for length, r, paint, kind in stages:
        r0, r1 = r if isinstance(r, tuple) else (r, r)
        lip = min(0.025, length / 3)
        if kind == "ribs":
            c.add("Lens_Grip", paint, ribbed(FX, y, z, r0, max(12, int(r0 * 26)), x, x + length, depth=0.04, inner=0.16))
            x += length
            continue
        if kind == "grip":
            n = max(1, int(length / 0.25))
            w = length / (2 * n + 1)
            prof = [(r0 - 0.03, x)]
            for k in range(n):
                a = x + w * (2 * k + 1)
                prof += [(r0 - 0.03, a), (r0, a), (r0, a + w), (r0 - 0.03, a + w)]
            prof += [(r0 - 0.03, x + length)]
        else:
            prof = [(r0 - lip, x), (r0, x + lip), (r1, x + length - lip), (r1 - lip, x + length)]
        group = {"ring": "Lens_Rings", "gear": "Lens_Rings", "glow": "Glow_Spectrum", "grip": "Lens_Grip"}.get(kind, "Lens_Barrel")
        c.add(group, paint, lathe(FX, y, z, prof, sides=sides))
        if kind == "gear":
            c.add("Lens_Rings", kit.tone(STEEL, z - r0, z + r0, 0.40, 0.80, 0.0), lathe(FX, y, z, [(r0 + 0.05, x + 0.04), (r0 + 0.05, x + length - 0.04)], sides=12))
        x += length
    R, D = r1, x + rim
    g = glass * R
    P_BEZEL = bezel or kit.tone(STEEL, z - R, z + R, 0.35, 0.75, 0.0)
    P_DOME = kit.tone(GLASS, z - g, z + g, 0.30, 0.95, 0.0)
    P_PUPIL = kit.tone(GLASS, z - g * 0.4, z + g * 0.4, 0.0, 0.22, 0.0)
    c.add("Lens_Barrel", paint, ring(FX, ngon(y, z, R, sides), ngon(y, z, R - 0.05, sides), x - 0.02, D))
    if R < 0.45:                                    # a small lens: bezel, dome, centre
        c.add("Body_Dark", DARK, lathe(FX, y, z, [(R - 0.045, x - 0.055), (R - 0.045, D - 0.11)], sides=sides))
        c.add("Lens_Bezel", P_BEZEL, ring(FX, ngon(y, z, R - 0.045, sides), ngon(y, z, g - 0.01, sides), D - 0.125, D - 0.09))
        c.add("Lens_Glass", P_DOME, lathe(FX, y, z, [(g, D - 0.105), (g, D - 0.08), (g * 0.82, D - 0.05)], sides=sides))
        c.add("Lens_Glass", P_PUPIL, lathe(FX, y, z, [(g * 0.44, D - 0.06), (g * 0.44, D - 0.026), (g * 0.44 - 0.012, D - 0.014)], sides=16))
        return D
    c.add("Body_Dark", DARK, lathe(FX, y, z, [(R - 0.045, x - 0.055), (R - 0.045, D - 0.13)], sides=sides))
    c.add("Lens_Baffle", kit.tone(STEEL, z - R, z + R, 0.0, 0.30, 0.0), ring(FX, ngon(y, z, R - 0.045, sides), ngon(y, z, R - 0.12, sides), D - 0.085, D - 0.05))
    c.add("Lens_Bezel", P_BEZEL, ring(FX, ngon(y, z, R - 0.115, sides), ngon(y, z, g - 0.01, sides), D - 0.145, D - 0.11))
    c.add("Lens_Glass", P_DOME, lathe(FX, y, z, [(g, D - 0.125), (g, D - 0.10), (g * 0.82, D - 0.07)], sides=sides))
    c.add("Lens_Coating", kit.tone(COAT, z - g * 0.6, z + g * 0.6, 0.80, 0.20, 0.0), lathe(FX, y, z, [(g * 0.62, D - 0.085), (g * 0.62, D - 0.058), (g * 0.56, D - 0.046)], sides=sides))
    c.add("Lens_Glass", P_PUPIL, lathe(FX, y, z, [(g * 0.36, D - 0.06), (g * 0.36, D - 0.034), (g * 0.30, D - 0.022)], sides=16))
    return D


# --------------------------------------------------------------------------- 1: disposable film camera
def cam01():
    """Tier 1. A single-use film camera: a charcoal shell in a cream card sleeve, red on the button and the
    stripe. Selling point: the big shutter button and the wind wheel poking out of the back."""
    c = Cam(1, 1.6)
    add = c.add
    P_SHELL, P_SLEEVE, P_RED, P_MET = c.t(BLACK, 0.60, 1.0), c.t(CREAM, 0.0, 0.55), c.t(RED, 0.05, 0.40), c.t(ALU, 0.40, 0.85)
    shell = c.body("Body", box(-0.34, 0.34, -1.00, 1.00, 0.0, 1.25, c=0.10), P_SHELL)
    sleeve = c.body("Sleeve", box(-0.365, 0.365, -0.62, 0.34, 0.03, 1.275, e=0.02), P_SLEEVE)
    ly, lz = -0.14, 0.66
    sleeve.seat("Lens_Panel", FX, 0.365, cutrect(ly, lz, 0.78, 0.76, 0.16), c.t(GRAPHITE, 0.05, 0.50))
    sleeve.line("Stripe", FX, 0.365, ly, 0.16, 0.80, 0.12, P_RED)
    lens(c, ly, lz, 0.38, [(0.08, 0.33, kit.flat(RUBBER, 0.35), "plain"), (0.07, 0.35, kit.tone(ALU, lz - 0.4, lz + 0.4, 0.5, 1.0, 0.0), "ring"),
                           (0.13, 0.28, kit.tone(GRAPHITE, lz - 0.4, lz + 0.4, 0.0, 0.45, 0.0), "plain")], rim=0.16, glass=0.60, sides=16)
    shell.seat("Flash", FX, 0.34, cutrect(0.62, 0.92, 0.40, 0.34, 0.05), kit.flat(WHITE, 0.85), slots=[rect(0.62, 0.92 + dz, 0.28, 0.07) for dz in (-0.09, 0.09)], sdepth=0.02)
    badge(shell, FX, 0.34, 0.62, 0.42, P_MET)
    for fr, x in ((FX, -0.79), (FK, 0.79)):                                         # finger grooves on the grip end, front and back
        for z in (0.34, 0.56, 0.78, 1.00):
            shell.pocket(fr, 0.34, rect(x, z, 0.18, 0.10), 0.04)
    shell.pocket(FK, 0.34, rect(-0.66, 0.50, 0.40, 0.08), 0.03)                     # the film door's seam, under the wheel
    add("Metal_Light", kit.flat(ALU, 0.75, 0.1), disc(UP, 0.0, -0.80, 1.25, 1.285, 0.21))
    add("Accent", kit.flat(RED, 0.20, 0.15), knob(UP, 0.0, -0.80, 1.285, 0.15, 0.09))
    add("Finder", P_SHELL, box(-0.26, 0.26, -0.40, 0.04, 1.26, 1.52, e=0.03))        # the viewfinder hump
    add("Lens_Glass", glass(1.3, 1.5), prism(FX, rect(-0.18, 1.39, 0.28, 0.15), 0.23, 0.29), prism(FK, rect(0.18, 1.39, 0.22, 0.13), 0.23, 0.29))
    sleeve.seat("Lens_Glass", UP, 1.275, rect(0.0, 0.19, 0.18, 0.18), glass(0.0, 1.0))          # the frame counter
    add("Wheel", kit.flat(GRAPHITE, 0.85, 0.1), ribbed(UP, -0.22, 0.70, 0.24, 12, 0.80, 0.98))  # the wind wheel, its edge out of the back
    sleeve.seat("Label", FK, 0.365, cutrect(0.14, 0.62, 0.66, 0.62, 0.04), c.t(CREAM, 0.50, 1.0), slots=[rect(0.14, 0.62 + dz, 0.46, 0.08) for dz in (-0.17, 0.0, 0.17)], sdepth=0.02)
    add("Metal_Light", P_MET, box(-0.09, 0.09, -1.09, -0.99, 0.72, 0.94, e=0.02))   # strap lug
    return c.done()


# --------------------------------------------------------------------------- 2: compact digital
def cam02():
    """Tier 2. A pocket digital camera: a dark navy body under a silver top deck, one ring of pale blue on
    the lens. Selling point: the stepped telescoping zoom, bigger than the body is deep."""
    c = Cam(2, 1.3)
    add = c.add
    P_BODY, P_SIL, P_KEY, P_BLUE = c.t(NAVY, 0.30, 0.78), c.t(OLDGREY, 0.35, 0.90), c.t(ALU, 0.35, 0.75), kit.flat(SKY, 0.55)
    body = c.body("Body", box(-0.26, 0.26, -0.95, 0.95, 0.0, 0.96, c=0.08), P_BODY)
    deck = c.body("Top_Deck", box(-0.29, 0.29, -0.98, 0.98, 0.94, 1.12, c=0.09, top=0.04), P_SIL)
    ly, lz = 0.30, 0.48
    bt = lambda cell, lo, hi: kit.tone(cell, lz - 0.5, lz + 0.5, lo, hi, 0.0)                      # noqa: E731
    lens(c, ly, lz, 0.26, [(0.06, 0.45, bt(ALU, 0.65, 1.0), "ring"), (0.15, 0.39, bt(STEEL, 0.30, 0.70), "plain"), (0.13, 0.33, bt(OLDGREY, 0.45, 0.90), "plain"),
                           (0.05, 0.345, bt(SKY, 0.30, 0.80), "ring"), (0.11, 0.28, bt(STEEL, 0.30, 0.70), "plain")], rim=0.16, glass=0.58)
    add("Grip", c.t(RUBBER, 0.20, 0.60), box(0.24, 0.37, -0.86, -0.70, 0.10, 0.82, e=0.03))
    body.seat("Flash", FX, 0.26, cutrect(-0.40, 0.78, 0.40, 0.18, 0.04), kit.flat(WHITE, 0.85))
    badge(body, FX, 0.26, -0.42, 0.36, P_KEY)
    add("Accent", P_BLUE, knob(FX, 0.80, 0.80, 0.26, 0.07, 0.04, 12))               # the self-timer lamp
    add("Metal_Light", kit.flat(ALU, 0.9, 0.1), disc(UP, 0.0, -0.62, 1.12, 1.155, 0.20), knob(UP, 0.0, -0.62, 1.155, 0.13, 0.08))
    dial(c, "Dials", c.t(STEEL, 0.25, 0.60), UP, 0.0, 0.50, 1.12, 0.19, 0.11, n=10, cap=P_SIL)
    deck.seat("Buttons", UP, 1.12, rect(0.0, -0.10, 0.16, 0.26), c.t(STEEL, 0.25, 0.60))
    screen(c, body, FK, 0.26, 0.26, 0.47, 1.16, 0.78, 0.1, 0.95, ui="frame")
    add("Buttons", P_KEY, knob(FK, -0.64, 0.76, 0.26, 0.07, 0.04, 12), knob(FK, -0.64, 0.13, 0.26, 0.07, 0.04, 12),
        disc(FK, -0.64, 0.44, 0.26, 0.29, 0.17), knob(FK, -0.64, 0.44, 0.29, 0.08, 0.035, 12))
    body.seat("Ports", FF, 0.95, cutrect(0.0, 0.42, 0.28, 0.44, 0.04), c.t(STEEL, 0.15, 0.50), slots=[rect(0.0, 0.56, 0.14, 0.07)], sdepth=0.025)
    add("Metal_Light", kit.flat(ALU, 0.8), box(-0.08, 0.08, -1.04, -0.94, 0.56, 0.78, e=0.02))  # strap lug
    return c.done()


# --------------------------------------------------------------------------- 3: instant camera
def cam03():
    """Tier 3. An instant-print camera, cream over brick red (the second version's colours, judged fine).
    Selling point: a print already on its way out of the slot, under a stripe of the spectrum."""
    c = Cam(3, 1.9)
    add = c.add
    P_BASE, P_HOOD, P_BLK = c.t(BRICK, 0.35, 0.80), c.t(CREAM, 0.50, 1.0), c.t(BLACK, 0.50, 0.90)
    base = c.body("Base", box(-1.0, 1.0, -1.0, 1.0, 0.0, 0.46, e=0.03), P_BASE)
    base.seat("Body_Dark", FX, 1.0, rect(0, 0.23, 1.56, 0.24), c.t(BLACK, 0.25, 0.50), slots=[rect(0, 0.23, 1.40, 0.10)])
    add("Print", kit.flat(OFFWHITE, 0.92, 0.08), box(0.90, 1.38, -0.62, 0.62, 0.19, 0.27, e=0.0))
    for fr in (FA, FF):                                                             # grip grooves down both sides of the base
        for x in (-0.66, -0.46, -0.26, -0.06):
            base.pocket(fr, 1.0, rect(x, 0.23, 0.10, 0.26), 0.04)
    hood = c.body("Body", slab([(-1.0, 0.46), (1.0, 0.46), (1.0, 0.84), (0.66, 0.94), (0.66, 1.78), (-0.22, 1.78), (-1.0, 1.04)], -1.0, 1.0, 0.03), P_HOOD)
    lz = 1.36
    bt = lambda cell, lo, hi: kit.tone(cell, lz - 0.5, lz + 0.5, lo, hi, 0.0)                      # noqa: E731
    lens(c, 0.0, lz, 0.66, [(0.10, 0.39, bt(GRAPHITE, 0.0, 0.45), "plain"), (0.07, 0.41, bt(BRICK, 0.40, 0.85), "ring"), (0.20, 0.35, bt(RUBBER, 0.20, 0.60), "ribs"),
                            (0.09, 0.33, bt(GRAPHITE, 0.0, 0.45), "plain")], rim=0.16, glass=0.62)
    hood.seat("Flash", FX, 0.66, ngon(-0.70, 1.54, 0.18, 16), kit.flat(WHITE, 0.9))
    hood.seat("Lens_Glass", FX, 0.66, cutrect(0.70, 1.50, 0.36, 0.36, 0.06), glass(1.25, 1.75))
    switch(c, hood, FX, 0.66, 0.70, 1.10, c.t(BLACK, 0.30, 0.60), kit.flat(CREAM, 0.9))         # lighten / darken
    add("Buttons", c.t(STEEL, 0.40, 0.80), disc(FX, -0.70, 1.13, 0.66, 0.69, 0.16))
    add("Accent", kit.flat(RED, 0.30, 0.15), knob(FX, -0.70, 1.13, 0.69, 0.13, 0.08))
    badge(hood, FX, 1.0, -0.56, 0.65, c.t(BRICK, 0.40, 0.80))
    hood.line("Stripe", FX, 1.0, 0.0, 0.65, 0.16, 0.30, along((0, 0, 1), 0.50, 0.80, 0.15, 0.85, facing=(1, 0, 0)))
    hood.pocket(UP, 1.78, rect(0.22, 0.0, 0.76, 0.16), 0.035)
    add("Stripe", along((1, 0, 0), -0.14, 0.58, 0.0, 1.0, facing=(0, 0, 1)), prism(UP, rect(0.22, 0.0, 0.72, 0.12), 1.755, 1.784))
    add("Finder", P_BLK, box(-0.66, -0.34, 0.52, 0.88, 1.36, 1.68, e=0.03))                     # the eyepiece: a housing, a rubber cup, the glass
    add("Grip", c.t(RUBBER, 0.35, 0.70), ring(FK, rect(-0.70, 1.52, 0.32, 0.28), rect(-0.70, 1.52, 0.18, 0.14), 0.64, 0.74))
    add("Lens_Glass", glass(1.25, 1.75), prism(FK, rect(-0.70, 1.52, 0.20, 0.16), 0.65, 0.69))
    hood.seat("Film_Door", FK, 1.0, cutrect(0.0, 0.75, 1.50, 0.42, 0.05), c.t(CREAM, 0.20, 0.60), slots=[rect(0.0, 0.75, 0.40, 0.09)], sdepth=0.03)
    add("Metal_Light", c.t(ALU, 0.45, 0.85), knob(FA, -0.05, 1.20, 1.0, 0.10, 0.07, 12), knob(FF, 0.05, 1.20, 1.0, 0.10, 0.07, 12))   # strap lugs
    return c.done()


# --------------------------------------------------------------------------- 4 to 6: the reflex cameras
def dslr(c, z0, P, P_GRIP, P_TOP=None, P_TRIM=None, deck=None, pro=False, P_PAD=None, lamp=None):
    """The second version's reflex body, recoloured by its caller: a coated body, a near-black grip with a
    ribbed pad and a card door, bright trim (mount, shoe, dial cap, buttons), a rear screen that shows its
    settings. Returns the lens axis (y, z), the height of the hot shoe, and the body, its top part and that
    part's back face."""
    add = c.add
    P_TOP, P_TRIM = P_TOP or P, P_TRIM or c.t(ALU, 0.45, 0.85)
    P_KEY, P_EDGE, P_PAD = c.t(ALU, 0.30, 0.70), c.t(STEEL, 0.20, 0.55), P_PAD or c.t(RUBBER, 0.0, 0.35)
    zt, ly = z0 + 1.50, 0.24
    lz = z0 + 0.72
    zb = zt - 0.30 if deck else zt
    body = c.body("Body", box(-0.46, 0.46, -1.10, 1.10, z0, zb, c=0.10, top=0.0 if deck else 0.04), P)
    top, tf = body, 0.46
    if deck:
        top, tf = c.body("Top_Deck", box(-0.49, 0.49, -1.13, 1.13, zb - 0.02, zt, c=0.11, top=0.04), deck), 0.49
    grip = c.body("Grip", box(0.16, 1.00, -1.17, -0.50, z0 + 0.03, zt - 0.08, c=0.12, top=0.06), P_GRIP)
    grip.seat("Grip_Pad", FX, 1.00, cutrect(-0.835, z0 + 0.62, 0.36, 0.86, 0.06), P_PAD, slots=[rect(-0.835, z0 + 0.62 + dz, 0.22, 0.08) for dz in (-0.27, -0.09, 0.09, 0.27)], sdepth=0.03)
    grip.seat("Card_Door", FA, 1.17, cutrect(0.67, z0 + 0.64, 0.32, 0.76, 0.05), P_PAD, slots=[rect(0.67, z0 + 0.90, 0.16, 0.08)], sdepth=0.025)
    hump = c.body("Prism", slab([(-0.50, zt - 0.03), (0.72, zt - 0.03), (0.72, zt + 0.30), (0.46, zt + 0.56), (-0.50, zt + 0.56)], ly - 0.44, ly + 0.44), P_TOP)
    badge(hump, FX, 0.72, ly, zt + 0.13, P_TRIM if P_TOP is not deck else c.t(STEEL, 0.15, 0.45))
    add("Metal_Light", P_TRIM, bench.plate(UP, rect(-0.12, ly, 0.40, 0.36), zt + 0.55, zt + 0.60, 0.012))
    add("Lens_Mount", P_TRIM, lathe(FX, ly, lz, [(0.72, 0.44), (0.72, 0.53), (0.69, 0.56)], sides=24))
    add("Grip", c.t(RUBBER, 0.10, 0.50), ring(FK, rect(-ly, zt + 0.27, 0.56, 0.40), rect(-ly, zt + 0.27, 0.34, 0.20), 0.48, 0.64))
    add("Lens_Glass", glass(zt, zt + 0.5), prism(FK, rect(-ly, zt + 0.27, 0.36, 0.22), 0.49, 0.54))
    dial(c, "Dials", P_EDGE, UP, -0.04, 0.89, zt, 0.19, 0.14, n=10, cap=P_TRIM)
    add("Metal_Light", P_TRIM, disc(UP, 0.76, -0.84, zt - 0.08, zt - 0.045, 0.17))
    add("Buttons", P_KEY, knob(UP, 0.76, -0.84, zt - 0.045, 0.12, 0.08), knob(FX, 0.94, z0 + 0.26, 0.46, 0.09, 0.06, 12),
        disc(FK, 0.80, z0 + 0.52, 0.46, 0.49, 0.16), knob(FK, 0.80, z0 + 0.52, 0.49, 0.07, 0.035, 12),
        knob(FK, 0.80, z0 + 0.20, 0.46, 0.08, 0.045, 12), knob(FK, 0.80, z0 + 0.86, 0.46, 0.08, 0.045, 12))
    screen(c, body, FK, 0.46, -0.16, z0 + 0.60, 1.30, 0.86, z0, zt, ui="info")
    top.seat("Grip_Pad", FK, tf, cutrect(0.80, zt - 0.17, 0.36, 0.20, 0.04), P_PAD, slots=[rect(0.80 + dx, zt - 0.17, 0.08, 0.12) for dx in (-0.08, 0.08)], sdepth=0.025)
    body.seat("Ports", FF, 1.10, cutrect(0.0, z0 + 0.62, 0.52, 0.76, 0.05), P_PAD, slots=[rect(0.0, z0 + 0.90, 0.20, 0.08)], sdepth=0.025)
    add("Metal_Light", P_TRIM, *[box(-0.09, 0.09, y, y + 0.13, zt - 0.27, zt - 0.09, e=0.02) for y in (-1.22, 1.09)])
    if pro:
        top.seat("Screen", UP, zt, rect(-0.04, -0.72, 0.50, 0.44), glass(-0.3, 0.3))
    if lamp:
        add("Accent", lamp, knob(FX, -0.30, zt - 0.20, tf, 0.07, 0.04, 12))
    return ly, lz, zt + 0.60, body, top, tf


def cam04():
    """Tier 4. An entry reflex camera: a graphite body, a black rubber grip, one pale blue ring on the lens.
    Selling point: the first big interchangeable lens, with a ribbed zoom ring."""
    c = Cam(4, 2.2)
    ly, lz, _, _, _, _ = dslr(c, 0.0, c.t(GRAPHITE, 0.45, 0.95), c.t(RUBBER, 0.25, 0.70), lamp=kit.flat(SKY, 0.55))
    bt = lambda cell, lo, hi: kit.tone(cell, lz - 0.7, lz + 0.7, lo, hi, 0.0)                      # noqa: E731
    lens(c, ly, lz, 0.56, [(0.16, 0.62, bt(GRAPHITE, 0.0, 0.40), "plain"), (0.36, 0.67, bt(RUBBER, 0.10, 0.55), "ribs"), (0.08, 0.64, bt(ALU, 0.55, 1.0), "ring"),
                           (0.20, 0.61, bt(GRAPHITE, 0.0, 0.40), "plain"), (0.07, 0.635, bt(SKY, 0.20, 0.75), "ring"), (0.12, 0.60, bt(GRAPHITE, 0.0, 0.40), "plain")], rim=0.16, glass=0.64)
    return c.done()


def cam05():
    """Tier 5. A professional reflex outfit: black under a silver deck, gripped in tan leather. Selling
    point: tall on its battery grip, the flash gun's head over a fast zoom and its hood."""
    c = Cam(5, 4.5)
    add = c.add
    P_BLK, P_TAN, P_SIL, P_MET = c.t(BLACK, 0.55, 0.98), c.t(TAN, 0.20, 0.72), c.t(OLDGREY, 0.35, 0.92), c.t(ALU, 0.40, 0.85)
    add("Battery_Grip", P_BLK, box(-0.44, 0.44, -1.08, 1.08, 0.0, 0.64, c=0.10))
    add("Body_Dark", DARK, box(-0.40, 0.40, -1.04, 1.04, 0.61, 0.73, e=0.0))
    add("Grip", P_TAN, box(0.16, 0.98, -1.15, -0.50, 0.03, 0.60, c=0.10))
    add("Buttons", P_MET, knob(FX, -0.82, 0.32, 0.98, 0.11, 0.07, 12))                          # the second shutter button
    ly, lz, zs, _, _, _ = dslr(c, 0.70, P_BLK, P_TAN, P_TOP=P_SIL, deck=P_SIL, pro=True, lamp=kit.flat(RED, 0.20))
    bt = lambda cell, lo, hi: kit.tone(cell, lz - 0.8, lz + 0.8, lo, hi, 0.0)                      # noqa: E731
    xf = lens(c, ly, lz, 0.56, [(0.14, 0.64, bt(GRAPHITE, 0.0, 0.40), "plain"), (0.40, 0.70, bt(RUBBER, 0.10, 0.55), "ribs"), (0.08, 0.66, bt(ALU, 0.55, 1.0), "ring"),
                                (0.26, 0.66, bt(GRAPHITE, 0.0, 0.40), "plain"), (0.26, 0.71, bt(RUBBER, 0.10, 0.55), "grip"), (0.10, 0.70, bt(GRAPHITE, 0.0, 0.40), "plain")], rim=0.16, glass=0.66)
    add("Lens_Hood", bt(BLACK, 0.45, 0.85), chamfer(ring(FX, ngon(ly, lz, 0.84, 24), ngon(ly, lz, 0.78, 24), xf - 0.12, xf + 0.40), width=0.02, where=at(FX, xf + 0.40)),
        ring(FX, ngon(ly, lz, 0.79, 24), ngon(ly, lz, 0.69, 24), xf - 0.095, xf - 0.04))
    # ---- the flash gun: a foot in the shoe under a ribbed lock ring, a body, a neck, a head with its diffuser
    add("Metal_Dark", c.t(STEEL, 0.30, 0.65), box(-0.26, 0.06, ly - 0.16, ly + 0.16, zs - 0.01, zs + 0.12, e=0.02))
    add("Dials", P_SIL, ribbed(UP, -0.10, ly, 0.22, 12, zs + 0.09, zs + 0.20))
    gun = c.body("Flash_Body", box(-0.44, 0.12, ly - 0.36, ly + 0.36, zs + 0.18, zs + 0.95, c=0.06), P_BLK)
    gun.seat("Flash_Window", FX, 0.12, rect(ly, zs + 0.50, 0.46, 0.28), c.t(RED, 0.0, 0.18))
    screen(c, gun, FK, 0.44, -ly, zs + 0.64, 0.52, 0.36, zs, zs + 1.0, bezel=0.05)
    add("Buttons", P_MET, *[knob(FK, -ly + dx, zs + 0.32, 0.44, 0.06, 0.04, 10) for dx in (-0.16, 0.0, 0.16)])
    add("Body_Dark", DARK, box(-0.30, 0.04, ly - 0.24, ly + 0.24, zs + 0.93, zs + 1.03, e=0.0))
    head = c.body("Flash_Head", box(-0.38, 0.50, ly - 0.50, ly + 0.50, zs + 1.01, zs + 1.58, c=0.06, top=0.04), P_BLK)
    head.seat("Flash", FX, 0.50, cutrect(ly, zs + 1.29, 0.84, 0.42, 0.05), kit.flat(CREAM, 0.95), slots=[rect(ly, zs + 1.29 + dz, 0.66, 0.08) for dz in (-0.10, 0.10)], sdepth=0.02)
    return c.done()


def cam06():
    """Tier 6. A wildlife rig: a charcoal pro body on a long white telephoto with one red ring. Selling
    point: the huge white barrel under a black hood, with a red-dot sight in the hot shoe."""
    c = Cam(6, 2.9)
    add = c.add
    c.shift = (-1.65, -0.24, 0.0)                                                    # the lens foot, not the body, stands on the stand
    P_BODY, P_RED = c.t(BLACK, 0.60, 1.0), kit.flat(RED, 0.20)
    ly, lz, zs, _, _, _ = dslr(c, 0.30, P_BODY, c.t(RUBBER, 0.10, 0.50), P_TOP=c.t(GRAPHITE, 0.15, 0.60), pro=True, lamp=P_RED)
    wt = lambda lo, hi: kit.tone(OFFWHITE, lz - 1.0, lz + 1.0, lo, hi, 0.0)                        # noqa: E731
    bt = lambda cell, lo, hi: kit.tone(cell, lz - 1.0, lz + 1.0, lo, hi, 0.0)                      # noqa: E731
    xf = lens(c, ly, lz, 0.56, [(0.12, 0.60, bt(ALU, 0.50, 0.95), "ring"), (0.60, 0.58, wt(0.45, 0.95), "plain"), (0.28, 0.69, bt(GRAPHITE, 0.0, 0.40), "plain"),
                                (0.50, 0.66, bt(RUBBER, 0.10, 0.55), "ribs"), (0.09, 0.67, bt(RED, 0.05, 0.45), "ring"), (0.56, (0.64, 0.88), wt(0.45, 0.95), "plain"),
                                (0.22, 0.90, bt(GRAPHITE, 0.0, 0.40), "plain"), (0.24, 0.90, wt(0.45, 0.95), "plain")], rim=0.16, glass=0.72)
    add("Lens_Hood", bt(BLACK, 0.45, 0.85), chamfer(ring(FX, ngon(ly, lz, 1.02, 24), ngon(ly, lz, 0.96, 24), xf - 0.14, xf + 0.56), width=0.02, where=at(FX, xf + 0.56)),
        ring(FX, ngon(ly, lz, 0.97, 24), ngon(ly, lz, 0.88, 24), xf - 0.11, xf - 0.05))
    add("Lens_Foot", c.t(STEEL, 0.30, 0.65), box(1.33, 1.51, ly - 0.15, ly + 0.15, 0.08, lz - 0.60, e=0.03), box(1.10, 2.20, ly - 0.24, ly + 0.24, 0.0, 0.12, c=0.05),
        knob(FA, 1.42, lz, 0.67 - ly, 0.11, 0.16, 12))
    # ---- the sight in the hot shoe
    add("Sight", c.t(GRAPHITE, 0.0, 0.40), box(-0.30, 0.10, ly - 0.13, ly + 0.13, zs - 0.01, zs + 0.14, e=0.02), lathe(FX, ly, zs + 0.30, [(0.15, -0.42), (0.17, -0.40), (0.17, 0.26), (0.15, 0.28)], sides=12))
    add("Accent", P_RED, lathe(FX, ly, zs + 0.30, [(0.12, 0.27), (0.12, 0.295), (0.0, 0.30)], sides=12))
    add("Lens_Glass", glass(zs, zs + 0.6), disc(FK, -ly, zs + 0.30, 0.41, 0.445, 0.12, 12))
    return c.done()


# --------------------------------------------------------------------------- 7: medium-format studio camera
def cam07():
    """Tier 7. A medium-format studio camera: gunmetal, black leather, gold fittings. Selling point: the
    modular cube under a square lens shade."""
    c = Cam(7, 2.6)
    add = c.add
    P, P_MET, P_SKIN = c.t(OLDGREY_DARK, 0.05, 0.55), c.t(STEEL, 0.50, 0.95), c.t(BLACK, 0.30, 0.70)
    P_GOLD, P_BLK = c.t(GOLD, 0.35, 0.80), c.t(BLACK, 0.45, 0.85)
    add("Metal_Light", P_MET, box(-0.74, 0.74, -0.64, 0.64, 0.0, 0.11, c=0.06))
    body = c.body("Body", box(-0.86, 0.86, -0.92, 0.92, 0.08, 1.84, c=0.08, top=0.04), P)
    for fr in (FA, FF):
        body.seat("Leather", fr, 0.92, cutrect(0, 0.96, 1.40, 1.40, 0.10), P_SKIN)
    lz = 0.98
    body.seat("Front_Plate", FX, 0.86, cutrect(0, lz, 1.56, 1.50, 0.16), P_MET)
    bt = lambda cell, lo, hi: kit.tone(cell, lz - 0.8, lz + 0.8, lo, hi, 0.0)                      # noqa: E731
    xf = lens(c, 0.0, lz, 0.875, [(0.10, 0.74, bt(ALU, 0.55, 1.0), "ring"), (0.36, 0.68, bt(RUBBER, 0.10, 0.55), "ribs"), (0.08, 0.70, bt(GOLD, 0.35, 0.80), "ring"),
                                  (0.28, 0.66, bt(GRAPHITE, 0.0, 0.40), "plain"), (0.10, 0.72, bt(ALU, 0.55, 1.0), "ring")], rim=0.16, glass=0.66, bezel=bt(GOLD, 0.30, 0.75))
    P_SHADE = bt(BLACK, 0.40, 0.80)
    add("Lens_Hood", P_SHADE, cut(bench.plate(FX, cutrect(0, lz, 1.74, 1.66, 0.08), xf - 0.13, xf - 0.06, 0.015), lathe(FX, 0, lz, [(0.70, xf - 0.5), (0.70, xf + 0.3)], sides=24)),
        chamfer(ring(FX, rect(0, lz, 1.84, 1.76), rect(0, lz, 1.68, 1.60), xf - 0.23, xf + 0.46), width=0.02, where=at(FX, xf + 0.46)))
    add("Trim_Gold", P_GOLD, *[knob(UP, xf - 0.06, y, lz + 0.88, 0.08, 0.10, 10) for y in (-0.55, 0.55)])        # the shade's thumbscrews
    grip = box(-0.38, 0.62, -1.34, -0.90, 0.20, 1.62, c=0.08, top=0.04)
    add("Grip", None, tiers.sunk_into(grip, FA, 1.34, [rect(0.12, z, 0.60, 0.09) for z in (0.55, 0.80, 1.05)], c.t(RUBBER, 0.25, 0.75), depth=0.035))
    add("Trim_Gold", P_GOLD, knob(FX, -1.12, 1.40, 0.62, 0.11, 0.08))                           # the shutter button
    dial(c, "Crank", P_MET, FF, 0.0, 0.96, 0.935, 0.36, 0.11, n=16)
    add("Trim_Gold", P_GOLD, knob(FF, 0.19, 0.96, 1.04, 0.085, 0.17, 12))
    back = c.body("Back", box(-1.22, -0.84, -0.84, 0.84, 0.14, 1.76, c=0.06), c.t(CAPS, 0.45, 0.85))
    screen(c, back, FK, 1.22, 0.0, 1.06, 1.30, 0.98, 0.4, 1.6, ui="hist")
    add("Buttons", c.t(ALU, 0.30, 0.70), *[knob(FK, x, 0.36, 1.22, 0.08, 0.045, 12) for x in (-0.44, 0.0, 0.44)])
    finder = c.body("Finder", slab([(-0.80, 1.80), (0.54, 1.80), (0.54, 2.02), (0.22, 2.34), (-0.80, 2.34)], -0.56, 0.56), P)
    badge(finder, FA, 0.56, -0.24, 2.06, P_GOLD)
    add("Grip", c.t(RUBBER, 0.10, 0.50), ring(FK, rect(0, 2.08, 0.56, 0.40), rect(0, 2.08, 0.34, 0.20), 0.78, 1.02))
    add("Lens_Glass", glass(1.8, 2.4), prism(FK, rect(0, 2.08, 0.36, 0.22), 0.79, 0.84))
    add("Metal_Light", P_MET, bench.plate(UP, rect(-0.28, 0.0, 0.40, 0.36), 2.33, 2.38, 0.012))
    return c.done()


# --------------------------------------------------------------------------- 8: compact cinema camera
def cam08():
    """Tier 8. A compact digital cinema camera: slate blue, a black rig, amber controls. Selling point: the
    first shoulder camera, with a microphone on its handle."""
    c = Cam(8, 3.0)
    add = c.add
    P, P_PANEL, P_BLK = c.t(FRAMES, 0.25, 0.72), c.t(CAPS, 0.40, 0.80), c.t(BLACK, 0.50, 0.90)
    P_AMB, P_STEEL = c.t(YELLOW, 0.0, 0.35), c.t(STEEL, 0.30, 0.65)
    lz = 1.22
    add("Metal_Dark", P_STEEL, box(-0.95, 0.85, -0.46, 0.46, 0.0, 0.14, c=0.06))
    add("Grip", c.t(RUBBER, 0.30, 0.65), box(-0.85, 0.60, -0.54, 0.54, 0.12, 0.48, c=0.10))     # the shoulder pad
    v1.rods(c, 0.30, 2.05, 0.27, sep=0.32, r=0.085)
    body = c.body("Body", box(-1.36, 0.74, -0.68, 0.68, 0.45, 1.98, c=0.10, top=0.05), P)
    add("Mount", c.t(CAPS, 0.35, 0.70), box(0.70, 1.00, -0.56, 0.56, 0.60, 1.84, c=0.08))
    add("Lens_Mount", c.t(ALU, 0.50, 0.95), lathe(FX, 0, lz, [(0.64, 0.98), (0.64, 1.07), (0.61, 1.10)], sides=24))
    bt = lambda cell, lo, hi: kit.tone(cell, lz - 0.9, lz + 0.9, lo, hi, 0.0)                      # noqa: E731
    lens(c, 0.0, lz, 1.10, [(0.12, 0.54, bt(ALU, 0.55, 1.0), "ring"), (0.26, 0.62, bt(GRAPHITE, 0.0, 0.40), "plain"), (0.22, 0.63, bt(BLACK, 0.30, 0.70), "gear"),
                            (0.34, 0.67, bt(RUBBER, 0.10, 0.55), "ribs"), (0.09, 0.68, bt(YELLOW, 0.0, 0.35), "ring"), (0.26, 0.68, bt(GRAPHITE, 0.0, 0.40), "plain"),
                            (0.30, (0.68, 0.86), bt(GRAPHITE, 0.05, 0.50), "plain")], rim=0.18, glass=0.68)
    cx, cz, f = -0.34, 1.36, 0.68 + 0.015
    v1.side_controls(c, body, 0.68, cx, cz, P_PANEL, screen=False, h=0.90)
    for x in (cx - 0.50, cx - 0.22):                                                # two audio level dials
        dial(c, "Dials", P_STEEL, FA, x, cz + 0.02, f - 0.005, 0.11, 0.09, n=8, cap=P_AMB)
    badge(body, FA, 0.68, cx, 0.66, c.t(ALU, 0.45, 0.85))
    body.seat("Case_Panels", FF, 0.68, cutrect(0.60, 1.22, 1.00, 1.14, 0.10), P_PANEL, slots=tiers.louvres(0.60, 0.92, 4, 0.62, lean=0.08), width=0.018)
    body.seat("Ports", FF, 0.68, cutrect(-0.34, 1.22, 0.50, 1.14, 0.08), P_STEEL, slots=[ngon(-0.34, 1.22 + dz, 0.12, 12) for dz in (-0.34, 0.0, 0.34)], sdepth=0.04)
    zt = v1.handle(c, -1.00, 0.50, 0.50, 1.96, h=0.50, w=0.30, paint=P_BLK, holes=(-0.55, -0.27, 0.01))
    v1.evf(c, 0.39, -1.02, zt - 0.22, arm_to=0.0, length=1.0)
    v1.battery(c, -1.36, 0.56, 1.86, w=1.10, t=0.42)
    # ---- the microphone: a mount on the handle, the tube, an amber band
    add("Mic_Mount", P_BLK, box(0.10, 0.40, 0.13, 0.50, zt - 0.02, zt + 0.16, e=0.02))
    add("Mic", c.t(GRAPHITE, 0.0, 0.45), lathe(FX, 0.32, zt + 0.30, [(0.11, -0.30), (0.14, -0.27), (0.14, 1.26), (0.11, 1.30)], sides=12))
    add("Accent", P_AMB, lathe(FX, 0.32, zt + 0.30, [(0.16, 0.02), (0.16, 0.14)], sides=12))
    return c.done()


# --------------------------------------------------------------------------- 9: production cinema camera
def cam09():
    """Tier 9. A production cinema camera, rigged: a graphite body in a black rig with red anodised fittings.
    Selling point: the matte box and flag, and equipment bolted to every side."""
    c = Cam(9, 3.4)
    add = c.add
    P, P_PANEL, P_BLK = c.t(GRAPHITE, 0.40, 0.92), c.t(CAPS, 0.30, 0.70), c.t(BLACK, 0.50, 0.90)
    P_RED, P_STEEL = c.t(RED, 0.05, 0.42), c.t(STEEL, 0.30, 0.65)
    lz = 1.34
    add("Metal_Dark", P_STEEL, box(-1.0, 1.70, -0.38, 0.38, 0.0, 0.14, c=0.05))
    add("Body_Dark", P_BLK, box(-0.85, 0.96, -0.50, 0.50, 0.12, 0.46, c=0.08))
    v1.rods(c, 0.40, 2.75, 0.29, sep=0.34, r=0.085)
    body = c.body("Body", box(-1.08, 0.84, -0.78, 0.78, 0.43, 2.18, c=0.12, top=0.05), P)
    add("Mount", c.t(CAPS, 0.40, 0.80), box(0.80, 1.06, -0.64, 0.64, 0.66, 2.00, c=0.08))
    add("Accent_Red", P_RED, lathe(FX, 0, lz, [(0.66, 1.04), (0.66, 1.13), (0.63, 1.16)], sides=24))
    bt = lambda cell, lo, hi: kit.tone(cell, lz - 0.9, lz + 0.9, lo, hi, 0.0)                      # noqa: E731
    xf = lens(c, 0.0, lz, 1.16, [(0.12, 0.56, bt(ALU, 0.55, 1.0), "ring"), (0.24, 0.64, bt(GRAPHITE, 0.0, 0.40), "plain"), (0.22, 0.65, bt(BLACK, 0.30, 0.70), "gear"),
                                 (0.32, 0.69, bt(RUBBER, 0.10, 0.55), "ribs"), (0.22, 0.67, bt(BLACK, 0.30, 0.70), "gear"), (0.08, 0.70, bt(RED, 0.05, 0.42), "ring"),
                                 (0.34, 0.70, bt(GRAPHITE, 0.0, 0.40), "plain")], rim=0.18, glass=0.68)
    v1.matte_box(c, 0.0, lz, xf - 0.20, 2.14, 1.70, 0.62, top_flag=0.62, hole=0.68)
    add("Metal_Dark", P_STEEL, box(xf - 0.14, xf + 0.08, -0.44, 0.44, 0.21, lz - 0.80, e=0.02))
    add("Accent_Red", P_RED, knob(FA, xf - 0.03, 0.29, 0.44, 0.08, 0.10, 10), knob(FF, -(xf - 0.03), 0.29, 0.44, 0.08, 0.10, 10))  # the rod clamps
    v1.follow_focus(c, 1.63, -0.94, lz - 0.34, 0.29)
    add("Accent_Red", P_RED, knob(FA, 1.63, lz - 0.34, 0.94 + 0.26, 0.09, 0.07, 12))
    v1.side_controls(c, body, 0.78, -0.12, 1.44, P_PANEL, w=1.50)
    badge(body, FA, 0.78, -0.12, 0.64, c.t(ALU, 0.45, 0.85))
    v1.cheese(body, 0.78, 0.40, 1.40, 1.00, 1.14, P_STEEL, cols=3)
    body.seat("Media_Door", FF, 0.78, cutrect(-0.42, 1.40, 0.44, 1.14, 0.06), P_PANEL, slots=[rect(-0.42, 1.78, 0.20, 0.08)], sdepth=0.03)
    add("Accent_Red", P_RED, knob(FF, -0.42, 1.10, 0.795, 0.08, 0.05, 12))
    body.seat("Vent", UP, 2.18, cutrect(-0.30, -0.44, 0.90, 0.36, 0.05), P_PANEL, slots=[rect(-0.30 + dx, -0.44, 0.09, 0.22) for dx in (-0.30, -0.15, 0.0, 0.15, 0.30)])
    zt = v1.handle(c, -0.92, 0.66, 1.62, 2.16, h=0.50, w=0.30, paint=P_BLK, holes=(-0.45, -0.18, 0.09, 0.92, 1.20))
    add("Accent_Red", P_RED, knob(FA, -0.81, 2.30, 0.15, 0.07, 0.05, 10), knob(FA, 0.55, 2.30, 0.15, 0.07, 0.05, 10))
    v1.evf(c, 1.00, -1.14, zt - 0.22, arm_to=0.0, length=1.0)
    v1.battery(c, -1.08, 0.58, 1.98, w=1.22, t=0.46)
    add("Wireless", P_BLK, box(-1.04, -0.50, 0.26, 0.70, 2.16, 2.50, c=0.03))
    v1.antenna(c, -0.77, 0.48, 2.50, h=0.85)
    return c.done()


# --------------------------------------------------------------------------- 10: the flagship
def cam10():
    """Tier 10. The flagship: a studio film camera in navy enamel and gold, lit by the spectrum. Selling point:
    the twin film reels on top, a long motorised zoom, and a monitor on an arm."""
    c = Cam(10, 3.9)
    add = c.add
    P, P_PANEL, P_BLK = c.t(NAVY, 0.18, 0.66), c.t(CAPS, 0.35, 0.75), c.t(BLACK, 0.50, 0.90)
    P_GOLD, P_STEEL = c.t(GOLD, 0.40, 0.90), c.t(STEEL, 0.30, 0.65)
    lz = 1.46
    add("Metal_Dark", P_STEEL, box(-1.15, 2.35, -0.40, 0.40, 0.0, 0.14, c=0.05))
    add("Body_Dark", P_BLK, box(-1.0, 1.08, -0.54, 0.54, 0.12, 0.49, c=0.08))
    v1.rods(c, 0.50, 3.75, 0.29, sep=0.34, r=0.085)
    body = c.body("Body", box(-1.28, 0.94, -0.86, 0.86, 0.46, 2.36, c=0.12, top=0.05), P)
    body.line("Glow_Spectrum", FA, 0.86, -0.42, 0.66, 1.30, 0.12, along((1, 0, 0), -1.07, 0.23, 0.0, 1.0, facing=(0, -1, 0)))
    body.line("Glow_Spectrum", FF, 0.86, 0.17, 0.66, 1.90, 0.12, along((1, 0, 0), -1.12, 0.78, 0.0, 1.0, facing=(0, 1, 0)))
    badge(body, FA, 0.86, 0.56, 0.66, P_GOLD)
    add("Mount", c.t(CAPS, 0.35, 0.70), box(0.90, 1.16, -0.70, 0.70, 0.70, 2.16, c=0.08))
    add("Trim_Gold", P_GOLD, lathe(FX, 0, lz, [(0.72, 1.14), (0.72, 1.23), (0.69, 1.26)], sides=24))
    bt = lambda cell, lo, hi: kit.tone(cell, lz - 1.0, lz + 1.0, lo, hi, 0.0)                      # noqa: E731
    stages = [(0.12, 0.60, bt(ALU, 0.55, 1.0), "ring"), (0.30, 0.70, bt(GRAPHITE, 0.0, 0.40), "plain"), (0.22, 0.71, bt(BLACK, 0.30, 0.70), "gear"),
              (0.38, 0.75, bt(RUBBER, 0.10, 0.55), "ribs"), (0.08, 0.77, bt(GOLD, 0.45, 0.90), "ring"), (0.22, 0.73, bt(BLACK, 0.30, 0.70), "gear"),
              (0.30, 0.76, bt(GRAPHITE, 0.0, 0.40), "plain"), (0.10, 0.78, along((0, 0, 1), lz - 0.78, lz + 0.78, 0.0, 1.0), "glow"), (0.22, 0.75, bt(BLACK, 0.30, 0.70), "gear"),
              (0.08, 0.79, bt(GOLD, 0.45, 0.90), "ring"), (0.36, (0.79, 0.84), bt(GRAPHITE, 0.0, 0.40), "plain")]
    gears, x = [], 1.26
    for length, _, _, kind in stages:
        if kind == "gear":
            gears.append(x + length / 2)
        x += length
    xf = lens(c, 0.0, lz, 1.26, stages, rim=0.18, glass=0.70, bezel=bt(GOLD, 0.40, 0.90))
    v1.matte_box(c, 0.0, lz, xf - 0.20, 2.56, 1.94, 0.68, top_flag=0.66, side_flags=0.55, hole=0.82)
    add("Metal_Dark", P_STEEL, box(xf - 0.14, xf + 0.08, -0.44, 0.44, 0.21, lz - 0.92, e=0.02), box(2.62, 2.80, -0.42, 0.42, 0.21, lz - 0.74, e=0.02))
    for xg in gears[:2]:                                                            # lens motors: a clamp on the rod, an arm, a drive
        add("Metal_Dark", P_STEEL, box(xg - 0.08, xg + 0.08, -1.04, -0.24, 0.22, 0.36, e=0.02), box(xg - 0.055, xg + 0.055, -1.015, -0.88, 0.32, lz - 0.02, e=0.02))
        add("Lens_Motor", P_BLK, lathe(FX, -0.94, lz - 0.02, [(0.17, xg - 0.26), (0.17, xg + 0.10), (0.15, xg + 0.12)], sides=12))
        add("Trim_Gold", P_GOLD, lathe(FX, -0.94, lz - 0.02, [(0.19, xg + 0.115), (0.19, xg + 0.19)], sides=12))
    v1.side_controls(c, body, 0.86, -0.18, 1.56, P_PANEL)
    v1.cheese(body, 0.86, -0.18, 1.56, 1.10, 1.14, P_STEEL, cols=4)
    # ---- the magazine: a throat on the body, two reels, each face a gold reel plate
    add("Magazine", P, box(-1.20, 0.90, -0.34, 0.34, 2.31, 2.76, c=0.08))
    zd = 3.08
    for xd, hw in ((-0.88, 0.50), (0.66, 0.44)):
        drum = c.body("Magazine", lathe(FA, xd, zd, [(0.67, -hw), (0.72, -hw + 0.05), (0.72, hw - 0.05), (0.67, hw)], sides=24), c.t(NAVY, 0.20, 0.70))
        for fr, sx in ((FA, 1), (FF, -1)):
            holes = [ngon(sx * xd + 0.30 * math.cos(math.radians(a)), zd + 0.30 * math.sin(math.radians(a)), 0.11, 12) for a in (90, 162, 234, 306, 18)]
            drum.seat("Reel", fr, hw, ngon(sx * xd, zd, 0.52, 24), P_GOLD, slots=holes, sdepth=0.035)
            add("Trim_Gold", P_GOLD, knob(fr, sx * xd, zd, hw + 0.005, 0.12, 0.08))
        add("Trim_Gold", P_GOLD, *[lathe(FA, xd, zd, [(0.745, s * (hw - 0.14) - 0.04), (0.745, s * (hw - 0.14) + 0.04)], sides=24) for s in (-1, 1)])
        add("Glow_Spectrum", along((0, 0, 1), zd - 0.75, zd + 0.75, 0.0, 1.0), lathe(FA, xd, zd, [(0.745, -0.05), (0.745, 0.05)], sides=24))
    # ---- back: two batteries; the wireless link and its aerials; viewfinder; monitor on an arm, facing the operator
    v1.battery(c, -1.28, 0.55, 1.40, w=1.30, t=0.46)
    v1.battery(c, -1.28, 1.46, 2.28, w=1.30, t=0.46)
    add("Wireless", P_BLK, box(-1.12, -0.56, 0.84, 1.18, 1.62, 2.20, c=0.03))
    v1.antenna(c, -0.98, 1.02, 2.20)
    v1.antenna(c, -0.70, 1.02, 2.20)
    v1.evf(c, 0.40, -1.24, 2.16, arm_to=-0.84, length=1.0)
    add("Monitor", P_BLK, box(0.32, 0.46, 0.84, 1.36, 2.20, 2.33, e=0.02), box(0.30, 0.48, 1.22, 1.40, 2.25, 2.72, e=0.02))
    mon = c.body("Monitor", box(0.28, 0.50, 1.04, 2.40, 2.68, 3.50, c=0.05), P_BLK)
    screen(c, mon, FK, -0.28, -1.72, 3.09, 1.20, 0.66, 2.6, 3.6, ui="frame")
    add("Glow_Record", kit.flat(RED, 0.7), knob(FX, 2.22, 3.36, 0.50, 0.06, 0.03, 10))
    badge(mon, FX, 0.50, 1.72, 3.09, P_GOLD)
    return c.done()


# --------------------------------------------------------------------------- stands
def stand01():
    """A display post: a stepped weighted disc, a thick column, a small plate; one red band at each end of the column."""
    s = Stand(1)
    H, P = HEIGHT[1], s.t(BLACK, 0.50, 0.95)
    s.add("Base", P, lathe(UP, 0, 0, [(0.82, 0.0), (0.82, 0.09), (0.74, 0.17), (0.50, 0.17), (0.50, 0.27), (0.44, 0.32), (0.0, 0.32)], sides=24))
    s.add("Column", s.t(GRAPHITE, 0.40, 0.90), lathe(UP, 0, 0, [(0.15, 0.30), (0.15, H - 0.08)], sides=12))
    s.add("Accent", s.t(RED, 0.05, 0.40), lathe(UP, 0, 0, [(0.185, 0.30), (0.185, 0.46)], sides=12), lathe(UP, 0, 0, [(0.185, H - 0.26), (0.185, H - 0.09)], sides=12))
    v1.plate(s, H, 0.50, 0.90, P)
    return s.done()


def stand02():
    """A light travel tripod: black legs and head, pale blue locks."""
    s = Stand(2)
    H, A, M = HEIGHT[2], s.t(SKY, 0.0, 0.55), s.t(ALU, 0.45, 0.90)
    legs(s, H - 0.66, 1.05, 0.12, rc=0.15, accent=A)
    v1.ball_head(s, H - 0.66, H, 0.19, s.t(GRAPHITE, 0.10, 0.60), M)
    v1.plate(s, H, 0.44, 0.80, s.t(BLACK, 0.45, 0.90))
    return s.done()


def stand03():
    """A travel tripod with a centre column and a ball head: brick-red locks and head (the second version's, kept)."""
    s = Stand(3)
    H, P, M, A = HEIGHT[3], s.t(BLACK, 0.45, 0.90), s.t(ALU, 0.45, 0.90), s.t(BRICK, 0.35, 0.85)
    legs(s, H - 1.02, 1.20, 0.13, rc=0.18, accent=A)
    v1.column(s, H - 1.02, H - 0.65, 0.13, M)
    v1.ball_head(s, H - 0.66, H, 0.20, A, M)
    v1.plate(s, H, 0.80, 0.80, P)
    return s.done()


def stand04():
    """A photo tripod: bright two-section legs with pale blue locks, a centre column, a pan-tilt head with its handle."""
    s = Stand(4)
    H, P, M, A = HEIGHT[4], s.t(BLACK, 0.45, 0.90), s.t(ALU, 0.45, 0.90), s.t(SKY, 0.0, 0.55)
    legs(s, H - 1.08, 1.55, 0.145, rc=0.20, paint=M, metal=P, accent=A)
    v1.column(s, H - 1.08, H - 0.50, 0.14, M)
    v1.pan_head(s, H - 0.50, H, P, M)
    s.add("Accent", A, knob(FF, 0.0, H - 0.22, 0.25, 0.13, 0.10, 12))               # the tilt lock, on the far side
    return s.done()


def stand05():
    """A heavier photo tripod: three-section legs in tan leather sleeves with bright locks, a column, a large ball head."""
    s = Stand(5)
    H, P, M, A = HEIGHT[5], s.t(BLACK, 0.45, 0.90), s.t(OLDGREY, 0.35, 0.92), s.t(TAN, 0.20, 0.72)
    legs(s, H - 1.24, 1.70, 0.16, rc=0.24, knees=(0.38, 0.70), metal=M, wrap=A)
    v1.column(s, H - 1.24, H - 0.80, 0.15, M)
    v1.ball_head(s, H - 0.81, H, 0.26, P, M)
    v1.plate(s, H, 0.70, 0.90, P)
    return s.done()


def stand06():
    """A tripod with a gimbal head for a long lens: graphite foam sleeves, red locks and pivot, an upright beside the lens."""
    s = Stand(6)
    H, P, M, A = HEIGHT[6], s.t(BLACK, 0.45, 0.90), s.t(ALU, 0.45, 0.90), s.t(RED, 0.05, 0.42)
    zc = H - 0.44
    legs(s, zc, 1.80, 0.17, rc=0.26, knees=(0.38, 0.70), accent=A, wrap=s.t(GRAPHITE, 0.25, 0.75))
    s.add("Head", P, lathe(UP, 0, 0, [(0.34, zc - 0.02), (0.34, zc + 0.14), (0.30, zc + 0.18)], sides=16),
          box(-0.17, 0.17, -0.14, 1.10, zc + 0.14, zc + 0.30, c=0.03), box(-0.145, 0.145, 0.86, 1.075, zc + 0.28, H + 1.26, c=0.03, top=0.03))
    s.add("Accent", A, lathe(FF, 0.0, H + 1.02, [(0.20, 0.69), (0.20, 1.17), (0.14, 1.17), (0.14, 1.28), (0.0, 1.28)], sides=16))
    s.add("Head", P, box(-0.12, 0.12, 0.66, 0.89, H - 0.09, H + 1.18, c=0.03))
    s.add("Plate", M, box(-0.60, 0.60, -0.28, 0.78, H - 0.12, H, c=0.03))
    return s.done()


def stand07():
    """A studio camera stand: a cross base on castors, a gunmetal column with a rail, a black carriage with a
    gold hand wheel, an arm that carries the camera."""
    s = Stand(7)
    H, P, M = HEIGHT[7], s.t(OLDGREY_DARK, 0.05, 0.55), s.t(ALU, 0.45, 0.90)
    P_STEEL, A, P_GOLD = s.t(STEEL, 0.30, 0.70), s.t(BLACK, 0.45, 0.90), s.t(GOLD, 0.35, 0.80)
    yc, a, w, hc = 1.44, 1.30, 0.24, 0.25
    cross = [(-w, yc - a), (w, yc - a), (w, yc - w), (a, yc - w), (a, yc + w), (w, yc + w), (w, yc + a), (-w, yc + a), (-w, yc + w), (-a, yc + w), (-a, yc - w), (-w, yc - w)]
    s.add("Base", P_STEEL, chamfer(prism(UP, cross, 0.26, 0.52), width=0.03, where=at(UP, 0.52)))
    s.add("Wheels", kit.flat(RUBBER, 0.5, 0.2), *[disc(FA, x, 0.23, -yc - 0.10, -yc + 0.10, 0.23, 12) for x in (-a + 0.19, a - 0.19)],
          *[disc(FX, y, 0.23, -0.10, 0.10, 0.23, 12) for y in (yc - a + 0.19, yc + a - 0.19)])
    col = s.body("Column", box(-hc, hc, yc - hc, yc + hc, 0.50, H + 0.66, c=0.04), P)
    col.line("Rail", FX, hc, yc, (0.50 + H + 0.66) / 2, 0.16, H - 0.20, M)
    s.add("Carriage", P_STEEL, box(-0.28, 0.28, yc - 0.28, yc + 0.28, H + 0.64, H + 0.88, c=0.04, top=0.04))
    s.add("Carriage", A, box(-0.35, 0.35, yc - 0.35, yc + 0.35, H - 0.74, H - 0.08, c=0.05))
    dial(s, "Hand_Wheel", P_GOLD, FX, yc, H - 0.41, 0.34, 0.27, 0.14, n=12)
    s.add("Hand_Wheel", P_GOLD, knob(FX, yc + 0.15, H - 0.41, 0.47, 0.055, 0.14, 10))
    s.add("Arm", s.t(GRAPHITE, 0.10, 0.60), box(-0.20, 0.20, -0.10, yc - 0.30, H - 0.56, H - 0.24, e=0.03), box(-0.29, 0.29, -0.27, 0.27, H - 0.30, H - 0.10, c=0.04))
    s.add("Plate", M, box(-0.47, 0.47, -0.34, 0.34, H - 0.12, H, c=0.03))
    return s.done()


def stand08():
    """A video tripod: twin-tube legs with amber locks, a mid spreader, a fluid head with one pan bar."""
    s = Stand(8)
    H, P, M, A = HEIGHT[8], s.t(BLACK, 0.45, 0.90), s.t(ALU, 0.45, 0.90), s.t(YELLOW, 0.0, 0.35)
    legs(s, H - 0.80, 1.75, 0.13, rc=0.32, twin=True, mid=1.5, accent=A)
    v1.fluid_head(s, H - 0.80, H, P, M, big=1.15, trim=A)
    return s.done()


def stand09():
    """A heavy cinema tripod: thick twin-tube legs with red locks on a floor spreader, a large fluid head with two pan bars."""
    s = Stand(9)
    H, P, M, A = HEIGHT[9], s.t(BLACK, 0.45, 0.90), s.t(ALU, 0.45, 0.90), s.t(RED, 0.05, 0.42)
    legs(s, H - 0.94, 1.95, 0.15, rc=0.38, twin=True, floor=True, accent=A)
    v1.fluid_head(s, H - 0.94, H, P, M, big=1.35, bars=(-1, 1), trim=A)
    return s.done()


def stand10():
    """A studio dolly: three navy arms on gold-hubbed castors, a cinema tripod standing on them, a geared head with two gold hand wheels."""
    s = Stand(10)
    add = s.add
    H, P, M = HEIGHT[10], s.t(BLACK, 0.45, 0.90), s.t(ALU, 0.45, 0.90)
    P_GOLD, P_NAVY = s.t(GOLD, 0.40, 0.90), s.t(NAVY, 0.15, 0.65)
    spread, zc, big = 2.00, H - 1.02, 1.50
    for ang in LEGS:
        a = math.radians(ang)
        d, tn = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        pts = [d * 0.05 - tn * 0.20, d * (spread + 0.26) - tn * 0.20, d * (spread + 0.26) + tn * 0.20, d * 0.05 + tn * 0.20]
        add("Base", P_NAVY, chamfer(prism(UP, [(p.x, p.y) for p in pts], 0.40, 0.62), width=0.03, where=at(UP, 0.62)))
        e = d * (spread + 0.02) + Vector((0, 0, 0.28))
        add("Wheels", kit.flat(RUBBER, 0.5, 0.2), lathe(Frame(tuple(e - tn * 0.29), tuple(tn)), 0, 0, [(0.24, 0.0), (0.28, 0.04), (0.28, 0.54), (0.24, 0.58)], sides=12))
        add("Trim_Gold", P_GOLD, *[lathe(Frame(tuple(e), tuple(tn * sg)), 0, 0, [(0.13, 0.28), (0.13, 0.33), (0.0, 0.33)], sides=12) for sg in (-1, 1)])
    add("Trim_Gold", P_GOLD, lathe(UP, 0, 0, [(0.40, 0.38), (0.40, 0.66), (0.36, 0.70)], sides=12))
    legs(s, zc, spread, 0.16, rc=0.42, twin=True, foot_z=0.61, mid=2.1, accent=P_GOLD)
    v1.fluid_head(s, zc, H, P, M, big=big, bars=(1,), trim=P_GOLD)
    zm = (zc + 0.14 + H - 0.17) / 2
    for fr, d0 in ((FA, 0.27 * big + 0.14), (FK, 0.30 * big - 0.01)):               # the hand wheels: tilt on the show side, pan at the back
        add("Trim_Gold", P_GOLD, disc(fr, 0.0, zm, d0 - 0.01, d0 + 0.09, 0.11, 12))
        dial(s, "Trim_Gold", P_GOLD, fr, 0.0, zm, d0 + 0.08, 0.34, 0.10, n=12)
        add("Trim_Gold", P_GOLD, knob(fr, 0.22, zm, d0 + 0.17, 0.06, 0.18, 10))
    return s.done()


# --------------------------------------------------------------------------- building, viewing, export
CAMERAS = {1: cam01, 2: cam02, 3: cam03, 4: cam04, 5: cam05, 6: cam06, 7: cam07, 8: cam08, 9: cam09, 10: cam10}
STANDS = {1: stand01, 2: stand02, 3: stand03, 4: stand04, 5: stand05, 6: stand06, 7: stand07, 8: stand08, 9: stand09, 10: stand10}
GRID = v1.GRID                                  # the first build's spacing, so the grids compare like for like


def slug(n, stand=False):
    return f"camera-{'stand' if stand else 'tier'}-{n:02d}-v3"


def grid():
    """Two rows of five, every lens towards +X: tiers 1 to 5 in front, 6 to 10 behind, each camera on its stand."""
    for n in CAMERAS:
        x, y = (GRID[0] if n <= 5 else 0.0), ((n - 1) % 5 - 2) * GRID[1]
        if f"JamNova_{slug(n, True)}" in bpy.data.collections:
            common.place(slug(n, True), (x, y, 0.0))
        if f"JamNova_{slug(n)}" in bpy.data.collections:
            common.place(slug(n), (x, y, HEIGHT[n] * SCALE))
    bpy.context.view_layer.update()


def _build(thing, scale=SCALE):
    a = thing.a
    m = Matrix.Scale(scale, 4) @ Matrix.Translation(thing.shift)
    name = lambda n: f"{a.prefix}_{n}"                                              # noqa: E731
    groups = {name(n): [p.placed(m) for p in ps] for n, ps in a.groups.items()}
    report = kit.build_objects(a.collection, groups, {}, uv="swatch", material=skin(), materials={})
    for ob in bpy.data.collections[a.collection].objects:
        ob["jn_home"] = [v for row_ in ob.matrix_world for v in row_]
    return sum(report.values())


def build(n, camera=True, stand=True):
    out = {}
    if camera:
        out[slug(n)] = _build(CAMERAS[n]())
    if stand:
        out[slug(n, True)] = _build(STANDS[n]())
    bpy.context.view_layer.update()
    grid()
    return out


def build_all():
    out = {}
    for n in CAMERAS:
        out.update(build(n))
    return out


def names(n, stand=False):
    return [ob.name for ob in common.objects(slug(n, stand))]


def export_all():
    return [common.export_raw(slug(n, st)) for n in CAMERAS for st in (False, True)]
