"""The ten desk setups, revised to C44. Built beside the first collection (`desk_tiers.py`), which is imported
read-only and kept as it is; what C44 did not ask to change is used from it unchanged.

    tier   new here                                            used from the first collection
    1      mouse (the same model, built smaller)               desk, monitor, keyboard, mat
    2      desk (wood for the white), mouse                    monitor, keyboard, mat
    3      desk (redrawn), mouse                               monitor, keyboard, mat
    4      nothing: the approved setup, its mouse stood at the scale the user set by hand
    5      desk (redrawn), mouse                               monitors, keyboard, mat
    6      desk (redrawn), mouse                               monitors, keyboard, mat
    7      desk (the return worked out), mouse                 monitors, keyboard, mat
    8      mouse                                               desk, monitors, keyboard, mat
    9      desk (redrawn), keyboard, mouse, mat                monitors
    10     desk (redrawn), mouse                               monitors, keyboard, mat

New assets carry `-v2` on the first collection's slug. Every mouse is built at MOUSE_REF (the object scale the
user gave the approved mouse in `desk-setup-v4.blend`, 0.7483) times the stud scale, or a little less where a
tier's mouse was drawn wider: `mouse_table()` measures them against that reference.

    import desk_tiers_v2 as d2; d2.build_all(); d2.lineup()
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
from desk_set_common import ALU, CAPS, DARK, RUBBER, STEEL, UP, along, at, chamfer, cut, cutrect, kit, lathe, prism, rect, ring  # noqa: E402
import pc_tiers_v2 as tiers      # noqa: E402  (read only)
import desk_setup_v4 as v4       # noqa: E402  (read only: the approved setup, tier 4)
import desk_tiers as t1          # noqa: E402  (read only: the first collection)

P = t1.P
SCALE = P.SCALE
F, B, R, L = P.F, P.B, P.R, P.L
Frame = P.Frame
Thing, box, knob, disc, rod, pin, profile, ccw, slots_row = P.Thing, P.box, P.knob, P.disc, P.rod, P.pin, P.profile, P.ccw, P.slots_row
GLASS, WHITE, CREAM, TAN, RED, COAT, BLACK, GRAPHITE, VIOLET, INDIGO, LIGHT = (P.GLASS, P.WHITE, P.CREAM, P.TAN, P.RED, P.COAT, P.BLACK, P.GRAPHITE,
                                                                           P.VIOLET, P.INDIGO, P.LIGHT)
WALNUT, PINE, GOLD, OFFWHITE = P.WALNUT, P.PINE, P.GOLD, P.OFFWHITE
ZT, TOP, ON_MAT = t1.ZT, t1.TOP, t1.ON_MAT
hexagon, strip, bar_pull, round_pull = t1.hexagon, t1.strip, t1.bar_pull, t1.round_pull

MOUSE_REF = 0.7483                              # the approved mouse's hand-set object scale in desk-setup-v4.blend
MOUSE_SIZE = (0.776 * MOUSE_REF, 1.207 * MOUSE_REF, 0.449 * MOUSE_REF)      # so: 0.581 x 0.903 x 0.336 studs
# what each tier's mouse is built at (times SCALE): the reference; less where the first collection drew it wider
# or on a skid, a little more for tier 1's, which was drawn a tenth smaller
MOUSE_K = {1: 0.80, 2: MOUSE_REF, 3: MOUSE_REF, 5: MOUSE_REF, 6: MOUSE_REF, 7: MOUSE_REF, 8: MOUSE_REF, 9: 0.68, 10: 0.67}


def Desk(n, top=4.6):
    return Thing(f"desk-tier-{n:02d}-v2", f"DESK{n:02d}v2", top)


def renamed(thing):
    """A part built by the first collection's functions, as this collection's asset."""
    a = thing.a
    a.slug, a.prefix = a.slug + "-v2", a.prefix + "v2"
    a.collection = f"JamNova_{a.slug}"
    return thing


def poly(cx, cy, r, sides, turn=0.0):
    return [(cx + r * math.cos(math.radians(turn + 360 * k / sides)), cy + r * math.sin(math.radians(turn + 360 * k / sides))) for k in range(sides)]


def pull_on(c, fr, a, z, face, half=0.6, paint=None, r=0.085):
    """A bar pull on any upright face: a round bar on two posts."""
    paint = paint or c.t(ALU, 0.50, 0.92)
    out = face + 0.27
    c.add("Pulls", paint, pin(tuple(fr.p(a - half, z, out)), tuple(fr.p(a + half, z, out)), r))
    for o in (-half * 0.65, half * 0.65):
        c.add("Pulls", paint, rod(tuple(fr.p(a + o, z, face + 0.02)), tuple(fr.p(a + o, z, out)), 0.065, sides=10))


def leveller(c, x, y, paint, r=0.24):
    c.add("Feet", paint, lathe(UP, x, y, [(r * 0.8, 0.0), (r, 0.04), (r, 0.11), (r * 0.62, 0.15), (r * 0.62, 0.19)], sides=12))


# =========================================================================== tier 2: student (wood for the white)
def desk02():
    """10.8 x 4.6 authored (7.2 x 3.1 studs). The first collection's construction (a top on a three-drawer pedestal and
    a slab leg, an open cubby, a back panel, a steel foot rail) in wood: a pine top a little thicker, walnut carcass,
    pine drawer fronts."""
    c = Desk(2)
    XF, YF, YB, TH = 5.4, -2.3, 2.3, 0.34
    Z1 = ZT - TH - 0.09
    P_CARC, P_PINE, P_DARK, P_STEEL = c.t(WALNUT, 0.50, 0.90), c.t(PINE, 0.40, 0.76), c.t(CAPS, 0.45, 0.85), c.t(STEEL, 0.40, 0.80)
    c.add("Wood_Top", kit.tone(PINE, YF, YB, 0.52, 0.86, 0.14, axis=1), box(-XF, XF, YF, YB, ZT - TH, ZT, e=0.10, top=0.05, bottom=0.04))
    c.add("Frame", P_DARK, box(-XF + 0.21, XF - 0.21, YF + 0.25, YB - 0.20, Z1, ZT - TH + 0.01, e=0))
    ped = c.body("Pedestal", box(2.45, 5.15, YF + 0.30, YB - 0.25, 0.24, Z1 + 0.01, e=0), P_CARC)
    c.add("Frame", P_DARK, box(2.57, 5.03, YF + 0.44, YB - 0.37, 0.0, 0.25, e=0))
    face = -(YF + 0.30)
    for zc_, h in ((3.475, 0.95), (2.405, 0.95), (1.08, 1.46)):
        ped.seat("Drawer_Fronts", F, face, cutrect(3.8, zc_, 2.42, h, 0.06), P_PINE, depth=0.05, proud=0.04, width=0.02)
        bar_pull(c, 3.8, zc_ + h / 2 - 0.26, face, half=0.55, r=0.085)
    c.add("Slab", c.t(WALNUT, 0.45, 0.85), box(-5.15, -4.85, YF + 0.30, YB - 0.25, 0.0, Z1 + 0.01, e=0.03))
    c.add("Shelf", P_PINE, box(-4.86, -2.33, YF + 0.50, YB - 0.50, 2.94, 3.06, e=0), box(-2.42, -2.30, YF + 0.52, YB - 0.48, 3.05, Z1 + 0.01, e=0))
    c.add("Panel", P_CARC, box(-4.86, 2.46, YB - 0.54, YB - 0.42, 1.90, Z1 + 0.01, e=0))
    c.add("Rail", P_STEEL, pin((-4.85, 0.70, 0.62), (2.45, 0.70, 0.62), 0.11))
    for x in (-4.80, 2.40):
        c.add("Bolts", c.t(ALU, 0.50, 0.92), lathe(R, 0.70, 0.62, [(0.19, x - 0.05), (0.19, x + 0.05)], sides=12))
    return c.done()


# =========================================================================== tier 3: modern gaming (redrawn)
def desk03():
    """12.6 x 5.1 authored (8.4 x 3.4 studs). A thick dark top, its front scooped for the player and its corners cut,
    two cable notches in its back, over a stepped subframe with light lines either side of the scoop; two heavy plate legs with triangular windows,
    violet inlays and steel toe caps; a vented cable tray and a hexagonal foot bar; a headset hook and a cup ring."""
    c = Desk(3)
    XF, YF, YB, TH = 6.3, -2.55, 2.55, 0.42
    Z1 = ZT - TH                          # under the top
    T0 = Z1 - 0.36                        # under the subframe
    P_FRAME, P_PLATE, P_STEEL, P_ALU = c.t(CAPS, 0.50, 0.92), c.t(STEEL, 0.12, 0.40), c.t(STEEL, 0.40, 0.80), c.t(ALU, 0.50, 0.92)
    P_HOT = c.t(VIOLET, 0.35, 0.80)
    outline = [(-XF + 0.7, YF), (-2.9, YF), (-2.3, YF + 0.45), (2.3, YF + 0.45), (2.9, YF), (XF - 0.7, YF), (XF, YF + 0.7), (XF, YB - 0.35), (XF - 0.35, YB),
               (3.1, YB), (3.1, YB - 0.38), (2.1, YB - 0.38), (2.1, YB), (-2.1, YB), (-2.1, YB - 0.38), (-3.1, YB - 0.38), (-3.1, YB),
               (-XF + 0.35, YB), (-XF, YB - 0.35), (-XF, YF + 0.7)]            # two cable notches, clear of the screen's foot
    top = c.body("Top", chamfer(chamfer(prism(UP, outline, Z1, ZT), width=0.06, where=at(UP, ZT)), width=0.04, where=at(UP, Z1)),
                 kit.tone(GRAPHITE, YF, YB, 0.16, 0.42, 0.12, axis=1))
    for sx in (-1, 1):
        top.line("Glow", F, -YF, sx * 4.25, ZT - TH / 2, 2.2, 0.13, along((sx, 0, 0), 3.15, 5.35, *LIGHT))
    sub = c.body("Frame", box(-5.72, 5.72, YF + 0.75, YB - 0.55, T0, Z1 + 0.01, c=0.12, e=0, bottom=0.05), c.t(CAPS, 0.40, 0.78))
    sub.seat("Frame_Plates", F, -(YF + 0.75), cutrect(0, T0 + 0.185, 3.6, 0.22, 0.04), P_PLATE, slots=slots_row(0, T0 + 0.185, 7, 0.46, 0.20, 0.10))

    # a leg: one thick plate, two triangular windows, a violet inlay down its strut
    leg = [(-2.35, 0.04), (2.35, 0.04), (2.35, 0.46), (1.95, T0 + 0.01), (-1.75, T0 + 0.01), (-2.35, 0.46)]      # it stands on its toe caps
    win_a = [(-1.72, 0.62), (0.82, 0.62), (-1.40, T0 - 0.42)]
    win_b = [(1.72, 0.62), (1.42, T0 - 0.40), (-0.72, T0 - 0.40)]
    inlay = [(1.08, 0.74), (1.50, 0.74), (-0.98, T0 - 0.52), (-1.26, T0 - 0.52)]
    for sx in (-1, 1):
        d0, d1 = sorted((sx * 5.0, sx * 5.7))
        bm = chamfer(prism(R, leg, d0, d1), width=0.05)
        for w in (win_a, win_b):
            bm = cut(bm, prism(R, ccw(list(w)), d0 - 0.1, d1 + 0.1))
        plate = c.body("Legs", bm, P_FRAME)
        fr = R if sx > 0 else L
        plate.seat("Accent", fr, 5.7, ccw([(sx * y, z) for y, z in inlay]), P_HOT, depth=0.05, proud=0.02, width=0.015)
        c.add("Bolts", P_STEEL, *[knob(fr, sx * y, z, 5.7, 0.11, 0.06, sides=6) for y, z in ((-2.05, 0.30), (2.05, 0.30), (1.70, T0 - 0.16), (-1.50, T0 - 0.16))])
        for y0, y1 in ((-2.47, -1.75), (1.75, 2.47)):
            c.add("Feet", P_STEEL, box(d0 - 0.07, d1 + 0.07, y0, y1, 0.0, 0.20, e=0.03, top=0.04))
    # between the legs: a cable tray with louvres, and a hexagonal foot bar
    tray = c.body("Tray", box(-5.01, 5.01, 1.45, 2.05, T0 - 0.75, T0 + 0.01, e=0, bottom=0.06), c.t(CAPS, 0.40, 0.75))
    tray.seat("Frame_Plates", F, -1.45, cutrect(0, T0 - 0.37, 9.0, 0.50, 0.07), P_PLATE, slots=[s for x in (-3.3, -1.1, 1.1, 3.3) for s in tiers.louvres(x, T0 - 0.52, 2, 1.4)])
    c.add("Rail", P_STEEL, prism(R, hexagon(1.55, 0.36, 0.17), -5.01, 5.01))
    # a headset hook on the left leg, a cup ring on the right
    c.add("Hook", P_STEEL, profile(F, [(-5.69, 3.02), (-6.42, 3.02), (-6.56, 3.16), (-6.56, 3.56), (-6.36, 3.56), (-6.36, 3.26), (-5.69, 3.26)], -0.30, 0.30, 0.03))
    c.add("Hook", P_HOT, box(-6.58, -6.34, -0.36, 0.36, 3.55, 3.63, e=0.02))
    c.add("Cup", P_STEEL, ring(UP, poly(6.82, -1.25, 0.56, 12), poly(6.82, -1.25, 0.44, 12), Z1 - 0.34, Z1 - 0.18),
          box(6.05, 6.34, -1.50, -1.00, Z1 - 0.39, Z1 + 0.01, e=0.03))
    c.add("Bolts", P_ALU, *[knob(R, y, Z1 - 0.26, 6.34, 0.06, 0.04, sides=8) for y in (-1.38, -1.12)])
    return c.done()


# =========================================================================== tier 5: streamer (redrawn)
def light_panel(c, x, y, z, yaw, pitch, shell, w=1.9, h=1.2):
    """A key light: a shallow shell with a lit diffuser seated in it, turned by `yaw` about Z and tipped down by
    `pitch`. Returns the middle of its back."""
    cy, sy, cp, sp = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)
    n, up = (sy * cp, -cy * cp, -sp), (-sy * sp, cy * sp, cp)
    fr = Frame((x, y, z), n, up=up)
    sh = c.body("Lights", chamfer(prism(fr, cutrect(0, 0, w, h, 0.12), -0.30, 0.0), width=0.04), shell)
    sh.seat("Lamps", fr, 0.0, cutrect(0, 0, w - 0.32, h - 0.32, 0.07), kit.flat(WHITE, 0.95, 0.0), depth=0.05, proud=0.0, width=0.02)
    return (x - 0.30 * n[0], y - 0.30 * n[1], z - 0.30 * n[2])


def desk05():
    """16.2 x 6.0 authored (10.8 x 4.0 studs; 7.4 studs to the top of its rig). A broadcast desk: a thick walnut top
    scooped for the streamer over a dark subframe, on an equipment rack (a mixer face, a vent, a drawer) and a
    three-drawer pedestal; a black riser on walnut blocks with a light under it; a stream deck with lit keys; and a
    lighting rig clamped to the back: two masts, a braced truss, two key lights, a recording sign, a microphone on a
    boom arm."""
    c = Desk(5, 5.6)
    XF, YF, YB, TH = 8.1, -3.0, 3.0, 0.42
    Z1 = ZT - TH
    T0 = Z1 - 0.30
    ZG = ZT + 6.6
    wal = lambda a, b: c.t(WALNUT, a, b)                                             # noqa: E731
    rig = lambda cell, lo, hi: kit.tone(cell, ZT, ZG + 1.0, lo, hi, 0.10)            # noqa: E731
    P_FRAME, P_CARC, P_PLATE, P_STEEL, P_ALU = c.t(CAPS, 0.50, 0.92), c.t(CAPS, 0.42, 0.82), c.t(STEEL, 0.12, 0.40), c.t(STEEL, 0.40, 0.80), c.t(ALU, 0.50, 0.92)
    outline = [(-XF + 0.6, YF), (-3.2, YF), (-2.6, YF + 0.55), (2.6, YF + 0.55), (3.2, YF), (XF - 0.6, YF), (XF, YF + 0.6), (XF, YB - 0.25), (XF - 0.25, YB),
               (-XF + 0.25, YB), (-XF, YB - 0.25), (-XF, YF + 0.6)]
    top = c.body("Wood_Top", chamfer(chamfer(prism(UP, outline, Z1, ZT), width=0.06, where=at(UP, ZT)), width=0.04, where=at(UP, Z1)),
                 kit.tone(WALNUT, YF, YB, 0.50, 0.86, 0.14, axis=1))
    top.line("Glow", F, -(YF + 0.55), 0.0, ZT - TH / 2, 4.2, 0.13, along((1, 0, 0), -2.1, 2.1, *LIGHT))
    c.add("Frame", P_FRAME, box(-XF + 0.35, XF - 0.35, YF + 0.62, YB - 0.30, T0, Z1 + 0.01, c=0.12, e=0, bottom=0.05))

    # the pedestals: drawers on the right, an equipment rack on the left
    face = -(YF + 0.75)
    units = ((0.95, 1.20), (2.05, 0.76), (3.03, 0.96))
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 4.8, sx * 7.6))
        xm = (x0 + x1) / 2
        ped = c.body("Pedestals", box(x0, x1, YF + 0.75, YB - 0.45, 0.24, T0 + 0.01, e=0), P_CARC)
        c.add("Frame", P_FRAME, box(x0 + 0.12, x1 - 0.12, YF + 0.89, YB - 0.57, 0.0, 0.25, e=0))
        for k, (zc_, h) in enumerate(units):
            if sx > 0 or k == 0:
                ped.seat("Drawer_Fronts", F, face, cutrect(xm, zc_, 2.50, h, 0.06), wal(0.50, 0.86), depth=0.05, proud=0.04, width=0.02)
                bar_pull(c, xm, zc_ + h / 2 - 0.25, face, half=0.60, r=0.085)
        if sx < 0:
            (zv, hv), (zm, hm) = units[1:]
            ped.seat("Frame_Plates", F, face, cutrect(xm, zv, 2.50, hv, 0.06), P_PLATE, slots=tiers.louvres(xm, zv - 0.20, 3, 1.8))
            xs = [xm + 0.25 + 0.30 * k for k in range(4)]
            ped.seat("Mixer", F, face, cutrect(xm, zm, 2.50, hm, 0.06), c.t(STEEL, 0.20, 0.50), slots=[rect(x, zm, 0.08, 0.56) for x in xs], proud=0.03)
            c.add("Knobs", P_ALU, *[knob(F, xm - 0.98 + 0.38 * i, zm + 0.20 - 0.40 * j, face + 0.03, 0.105, 0.09, sides=10) for i in range(3) for j in range(2)])
            c.add("Faders", c.t(VIOLET, 0.45, 0.85), *[prism(F, rect(x, zm + dz, 0.18, 0.10), face + 0.02, face + 0.11) for x, dz in zip(xs, (-0.14, 0.10, -0.02, 0.17))])
    back = c.body("Frame", box(-4.81, 4.81, YB - 0.90, YB - 0.66, 1.25, T0 + 0.01, e=0), c.t(CAPS, 0.40, 0.75))
    back.seat("Frame_Plates", F, -(YB - 0.90), cutrect(0, 2.6, 8.4, 0.9, 0.08), P_PLATE, slots=[s for x in (-3.0, -1.0, 1.0, 3.0) for s in tiers.louvres(x, 2.4, 3, 1.4)])
    c.add("Rail", P_STEEL, prism(R, hexagon(0.9, 0.55, 0.17), -4.81, 4.81))

    # the riser the screens stand on
    ZR = ZT + 0.56
    shelf = c.body("Bridge", box(-5.7, 5.7, 0.75, 2.85, ZR, ZR + 0.24, e=0.08, top=0.035, bottom=0.03), c.t(CAPS, 0.55, 0.95))
    shelf.line("Glow", F, -0.75, 0.0, ZR + 0.12, 9.0, 0.11, along((1, 0, 0), -4.5, 4.5, *LIGHT))
    for x0, x1 in ((-5.55, -4.95), (-0.3, 0.3), (4.95, 5.55)):
        c.add("Wood_Blocks", wal(0.40, 0.76), box(x0, x1, 0.95, 2.65, ZT - 0.01, ZR + 0.01, e=0.04))

    # a stream deck: a wedge with lit keys and three knobs
    run = math.hypot(1.4, 0.26)
    c.add("Deck", c.t(CAPS, 0.45, 0.85), profile(R, [(-2.2, ZT - 0.01), (-0.8, ZT - 0.01), (-0.8, ZT + 0.42), (-2.2, ZT + 0.16)], 5.9, 7.5, 0.035))
    S = Frame((6.7, -1.5, ZT + 0.29), (0, -0.26 / run, 1.4 / run), up=(0, 1.4 / run, 0.26 / run))
    for r_ in range(2):
        c.add("Glow", along((1, 0, 0), 6.0, 7.4, *LIGHT), *[prism(S, rect((k - 1.5) * 0.34, -0.38 + 0.34 * r_, 0.26, 0.26), -0.02, 0.07) for k in range(4)])
    c.add("Knobs", P_ALU, *[knob(S, (k - 1) * 0.42, 0.40, 0.0, 0.11, 0.10, sides=10) for k in range(3)])

    # the rig: two masts clamped to the back corners, a braced truss between them
    P_RIG, P_BRACE = rig(CAPS, 0.45, 0.95), rig(STEEL, 0.30, 0.70)
    for sx in (-1, 1):
        x = sx * 7.55
        c.add("Rig", P_RIG, box(x - 0.25, x + 0.25, 2.30, 2.80, ZT + 0.40, ZG + 0.14, e=0.05, top=0.05))
        c.add("Rig_Clamps", P_STEEL, box(x - 0.33, x + 0.33, 2.22, 2.88, ZT - 0.01, ZT + 0.42, e=0.04, top=0.05))
        c.add("Bolts", P_ALU, *[knob(F, x + o, ZT + 0.21, -2.22, 0.07, 0.05, sides=6) for o in (-0.18, 0.18)])
    zt0, zt1 = ZG - 0.90, ZG
    c.add("Rig", P_RIG, chamfer(ring(F, rect(0, (zt0 + zt1) / 2, 15.1, 0.90), rect(0, (zt0 + zt1) / 2, 14.5, 0.46), -2.72, -2.38), width=0.03))
    n, w = 12, 0.13
    for k in range(n):
        xa, xb = -7.25 + k * 14.5 / n, -7.25 + (k + 1) * 14.5 / n
        za, zb = (zt0 + 0.20, zt1 - 0.20) if k % 2 == 0 else (zt1 - 0.20, zt0 + 0.20)
        y0 = 2.46 + 0.04 * (k % 2)
        c.add("Rig_Braces", P_BRACE, prism(F, ccw([(xa - w, za), (xa + w, za), (xb + w, zb), (xb - w, zb)]), -(y0 + 0.14), -y0))
    # two key lights on the truss, turned in and tipped down
    for sx in (-1, 1):
        bx, by, bz = light_panel(c, sx * 6.3, 1.65, ZT + 5.65, -sx * math.radians(24), math.radians(18), P_RIG)
        c.add("Rig_Arms", P_STEEL, rod((bx, by - 0.04, bz), (sx * 6.45, 2.42, zt0 + 0.11), 0.085, sides=10),
              box(sx * 6.45 - 0.20, sx * 6.45 + 0.20, 2.26, 2.40, zt0 - 0.06, zt0 + 0.28, e=0.03))
    # the recording sign on the truss
    sign = c.body("Sign", box(-1.7, 1.7, 2.34, 2.76, ZG - 0.01, ZG + 0.86, c=0.10, e=0, top=0.04), P_RIG)
    sign.seat("Sign_Lamp", F, -2.34, cutrect(0, ZG + 0.43, 3.0, 0.56, 0.06), kit.flat(RED, 0.72, 0.0), depth=0.05, proud=0.02, width=0.02)
    c.add("Sign_Marks", kit.flat(WHITE, 0.95, 0.0), disc(F, -1.02, ZG + 0.43, -2.33, -2.265, 0.16, 16), prism(F, cutrect(0.30, ZG + 0.43, 1.7, 0.17, 0.04), -2.33, -2.265))
    # the microphone on its boom arm, from the left mast
    p0, p1, p2 = (-7.55, 2.20, ZT + 3.0), (-7.0, 0.4, ZT + 4.5), (-6.1, -1.45, ZT + 3.25)
    c.add("Mic_Arm", P_ALU, pin(p0, p1, 0.085), pin(p1, p2, 0.085))
    c.add("Rig_Arms", P_STEEL, box(-7.76, -7.34, 2.08, 2.31, ZT + 2.78, ZT + 3.22, e=0.03))
    for p in (p1, p2):
        c.add("Mic_Joints", P_RIG, lathe(R, p[1], p[2], [(0.15, p[0] - 0.13), (0.18, p[0] - 0.10), (0.18, p[0] + 0.10), (0.15, p[0] + 0.13)], sides=12))
    mx, my, mz0, mz1 = p2[0], p2[1], ZT + 1.95, ZT + 2.95
    c.add("Mic_Arm", P_ALU, rod((mx, my, mz1 - 0.02), p2, 0.065, sides=10))
    c.add("Mic", P_RIG, lathe(UP, mx, my, [(0.15, mz0), (0.25, mz0 + 0.08), (0.25, mz0 + 0.50)], sides=14))
    c.add("Mic_Grille", rig(STEEL, 0.45, 0.85), lathe(UP, mx, my, [(0.29, mz0 + 0.46), (0.29, mz1 - 0.10), (0.21, mz1)], sides=14))
    c.add("Mic_Band", c.t(VIOLET, 0.45, 0.85), lathe(UP, mx, my, [(0.275, mz0 + 0.30), (0.275, mz0 + 0.40)], sides=14))
    return c.done()


# =========================================================================== tier 6: creator (redrawn)
def speaker(c, x, y0, z0, cab, w=1.3, d=1.3, h=2.0):
    """A studio speaker: a cut-cornered cabinet, a baffle seated in its front with a port slot, a pale cone in a
    rubber surround with a dust cap, a small tweeter in a ring."""
    body = c.body("Speakers", box(x - w / 2, x + w / 2, y0, y0 + d, z0, z0 + h, c=0.12, e=0, top=0.04), cab)
    face = -y0
    zw, zt = z0 + 0.66, z0 + 1.52
    body.seat("Speaker_Baffles", F, face, cutrect(x, z0 + h / 2, w - 0.22, h - 0.22, 0.08), kit.flat(GRAPHITE, 0.22, 0.0), slots=[rect(x, z0 + 1.20, 0.52, 0.09)],
              depth=0.05, proud=0.02, width=0.015)
    c.add("Speaker_Rings", kit.flat(RUBBER, 0.20, 0.0), ring(F, poly(x, zw, 0.45, 16), poly(x, zw, 0.35, 16), face + 0.01, face + 0.08))
    c.add("Speaker_Cones", kit.flat(WHITE, 0.92, 0.0), disc(F, x, zw, face + 0.01, face + 0.045, 0.36, 16), disc(F, x, zt, face + 0.01, face + 0.05, 0.13, 12))
    c.add("Speaker_Caps", kit.flat(GRAPHITE, 0.30, 0.0), disc(F, x, zw, face + 0.03, face + 0.075, 0.13, 12))
    c.add("Speaker_Trim", c.t(ALU, 0.50, 0.92), ring(F, poly(x, zt, 0.20, 12), poly(x, zt, 0.12, 12), face + 0.01, face + 0.075))


def desk06():
    """17.4 x 6.1 authored (11.6 x 4.1 studs). A studio production desk between two sculpted oak cheeks: a thick oak
    top with a padded front rest, a control surface (jog wheel, faders, keys) let into its right and a drawing tablet
    on its left; under it a drawer pedestal and an equipment rack in dark carcasses; and a bridge for the screens on
    two racks of gear, with a studio speaker at each end."""
    c = Desk(6, 6.4)
    XF, YF, YB, TH = 8.7, -3.0, 3.0, 0.40
    Z1 = ZT - TH
    ZH = ZT + 0.98                           # under the bridge; its top is ZT + 1.26, where the screens stand
    oak = lambda a, b: c.t(TAN, a, b)                                                # noqa: E731
    P_CARC, P_FRONT, P_PLATE, P_GEAR = c.t(CAPS, 0.45, 0.85), c.t(GRAPHITE, 0.25, 0.60), c.t(STEEL, 0.12, 0.40), c.t(STEEL, 0.20, 0.50)
    P_ALU, P_STEEL, P_HOT = c.t(ALU, 0.50, 0.92), c.t(STEEL, 0.40, 0.80), kit.flat(COAT, 0.78, 0.25)
    cheek = [(-2.9, 0.0), (2.9, 0.0), (2.9, 0.45), (2.55, 0.95), (2.55, Z1 - 0.9), (3.05, Z1 - 0.3), (3.05, ZH + 0.34), (0.62, ZH + 0.34), (0.40, ZT + 0.06),
             (-2.65, ZT + 0.06), (-3.05, ZT - 0.30), (-3.05, Z1 - 0.3), (-2.3, Z1 - 1.3), (-2.3, 0.95), (-2.9, 0.45)]
    for sx in (-1, 1):
        c.add("Wood_Cheeks", oak(0.46, 0.84), profile(R, cheek, *sorted((sx * 8.2, sx * 8.7)), 0.05))
    top = c.body("Wood_Top", box(-8.3, 8.3, YF, YB, Z1, ZT, e=0, top=0.05, bottom=0.04), kit.tone(TAN, YF, YB, 0.54, 0.88, 0.14, axis=1))
    c.add("Rest", c.t(BLACK, 0.35, 0.75), profile(R, [(-2.99, Z1 - 0.04), (-3.30, Z1 - 0.04), (-3.42, Z1 + 0.10), (-3.42, ZT - 0.07), (-3.30, ZT + 0.05), (-2.99, ZT + 0.05)], -4.6, 4.6, 0.04))

    # the control surface, let into the top on the right
    top.seat("Control", UP, ZT, cutrect(7.0, -1.25, 2.0, 2.6, 0.10), c.t(STEEL, 0.16, 0.44), slots=[rect(6.34 + 0.44 * k, -0.78, 0.08, 0.86) for k in range(4)], proud=0.03)
    P.v2.dial(c, "Jog", P_ALU, UP, 7.0, -1.95, ZT + 0.03, 0.40, 0.14, n=14)
    c.add("Faders", P_ALU, *[box(6.34 + 0.44 * k - 0.10, 6.34 + 0.44 * k + 0.10, y - 0.07, y + 0.07, ZT + 0.02, ZT + 0.14, e=0.02) for k, y in enumerate((-0.95, -0.55, -0.80, -0.45))])
    for k in range(4):
        c.add("Keys_Accent" if k == 0 else "Keys", P_HOT if k == 0 else c.t(STEEL, 0.45, 0.85), box(6.23 + 0.44 * k, 6.45 + 0.44 * k, -0.19, -0.03, ZT + 0.02, ZT + 0.10, e=0.02))
    # the drawing tablet and its pen, on the left
    tab = c.body("Tablet", box(-8.0, -6.0, -2.05, -0.45, ZT - 0.01, ZT + 0.12, c=0.10, e=0, top=0.03), c.t(GRAPHITE, 0.20, 0.55))
    tab.seat("Tablet_Area", UP, ZT + 0.12, cutrect(-6.85, -1.25, 1.5, 1.2, 0.05), kit.flat(STEEL, 0.34, 0.0), depth=0.05, proud=0.0, width=0.015)
    c.add("Keys", c.t(STEEL, 0.45, 0.85), *[box(-7.86, -7.74, -1.65 + 0.3 * k, -1.45 + 0.3 * k, ZT + 0.10, ZT + 0.165, e=0.02) for k in range(3)])
    c.add("Pen", P_ALU, pin((-5.76, -2.0, ZT + 0.055), (-5.76, -0.75, ZT + 0.055), 0.055, sides=8))

    # under the top: drawers on the left, a rack on the right, both in dark carcasses
    face = -(YF + 0.5)
    units = ((1.00, 1.22), (2.215, 0.97), (3.31, 0.98))
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 5.2, sx * 8.21))
        xm = (x0 + x1) / 2
        ped = c.body("Pedestals", box(x0, x1, YF + 0.5, YB - 0.4, 0.26, Z1 + 0.01, e=0), P_CARC)
        c.add("Frame", c.t(CAPS, 0.50, 0.92), box(x0 + 0.12, x1 - 0.12, YF + 0.64, YB - 0.52, 0.0, 0.27, e=0))
        if sx < 0:
            for zc_, h in units:
                ped.seat("Drawer_Fronts", F, face, cutrect(xm, zc_, 2.70, h, 0.06), P_FRONT, depth=0.05, proud=0.04, width=0.02)
                bar_pull(c, xm, zc_ + h / 2 - 0.26, face, half=0.70, r=0.085)
        else:
            (zv, hv), (za, ha), (zb, hb) = units
            ped.seat("Frame_Plates", F, face, cutrect(xm, zv, 2.70, hv, 0.06), P_PLATE, slots=[s for z in (zv - 0.42, zv + 0.10) for s in tiers.louvres(xm, z, 2, 2.0)])
            ped.seat("Gear", F, face, cutrect(xm, za, 2.70, ha, 0.06), P_GEAR, slots=[rect(xm + 0.45 + 0.16 * k, za, 0.08, 0.50) for k in range(5)], proud=0.03)
            c.add("Knobs", P_ALU, *[knob(F, xm - 1.0 + 0.42 * i, za, face + 0.03, 0.13, 0.09, sides=10) for i in range(3)])
            ped.seat("Gear", F, face, cutrect(xm, zb, 2.70, hb, 0.06), P_GEAR, slots=[rect(xm - 0.25, zb + 0.20 - 0.40 * j, 1.7, 0.10) for j in range(2)], proud=0.03)
            c.add("Glow", along((0, 0, 1), zb - 0.3, zb + 0.3, *LIGHT), *[prism(F, rect(xm + 1.0, zb + 0.24 - 0.24 * j, 0.14, 0.09), face + 0.02, face + 0.065) for j in range(3)])
    back = c.body("Frame", box(-5.21, 5.21, YB - 0.75, YB - 0.55, 1.2, Z1 + 0.01, e=0), P_CARC)
    back.seat("Frame_Plates", F, -(YB - 0.75), cutrect(0, 2.9, 9.4, 0.9, 0.08), P_PLATE, slots=[s for x in (-3.3, -1.1, 1.1, 3.3) for s in tiers.louvres(x, 2.7, 3, 1.5)])
    c.add("Rail", P_STEEL, prism(R, hexagon(1.1, 0.55, 0.17), -5.21, 5.21))

    # the bridge: an oak shelf on two racks of gear, open in the middle, a speaker at each end
    shelf = c.body("Wood_Shelf", box(-8.3, 8.3, 0.65, 2.92, ZH, ZH + 0.28, e=0, top=0.04, bottom=0.03), kit.tone(TAN, 0.6, 3.0, 0.56, 0.90, 0.14, axis=1))
    shelf.line("Glow", F, -0.65, 0.0, ZH + 0.14, 8.6, 0.12, along((1, 0, 0), -4.3, 4.3, *LIGHT))
    c.add("Frame", P_CARC, box(-4.91, 4.91, 2.70, 2.88, ZT - 0.01, ZH + 0.01, e=0))
    zg = ZT + 0.49
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 4.9, sx * 8.21))
        xm = (x0 + x1) / 2
        bay = c.body("Racks", box(x0, x1, 1.0, 2.9, ZT - 0.01, ZH + 0.01, e=0), P_CARC)
        if sx < 0:
            bay.seat("Gear", F, -1.0, cutrect(xm, zg, 2.9, 0.70, 0.05), P_GEAR, slots=[rect(xm + 0.60 + 0.16 * k, zg, 0.08, 0.44) for k in range(5)], proud=0.03)
            c.add("Knobs", P_ALU, *[knob(F, xm - 1.1 + 0.42 * i, zg, -1.0 + 0.03, 0.125, 0.09, sides=10) for i in range(4)])
        else:
            bay.seat("Gear", F, -1.0, cutrect(xm, zg, 2.9, 0.70, 0.05), P_GEAR, slots=[rect(xm - 0.85 + 0.85 * k, zg + 0.10, 0.66, 0.11) for k in range(3)] +
                     [rect(xm - 0.85 + 0.85 * k, zg - 0.14, 0.66, 0.11) for k in range(2)], proud=0.03)
            c.add("Glow", along((1, 0, 0), xm + 0.5, xm + 1.2, *LIGHT), *[prism(F, rect(xm + 0.60 + 0.25 * k, zg - 0.14, 0.14, 0.09), -1.0 + 0.02, -1.0 + 0.065) for k in range(3)])
        speaker(c, sx * 7.45, 1.25, ZH + 0.27, c.t(CAPS, 0.45, 0.90))
    return c.done()


# =========================================================================== tier 7: elite battlestation (the return worked out)
def desk07():
    """18.0 x 10.2 authored (12.0 x 6.8 studs). The first collection's L (cross-braced steel frames, light lines in both
    inner edges, a slotted beam) with its return made a second station: a command console along its outer edge (lit
    macro keys, two dials, a vent), a work mat let into its top, a charging dock at its end, a headset on a stand at
    its corner, and a three-unit cabinet under it facing the player."""
    c = Desk(7, 5.4)
    XF, YB, YM, XR, YR, TH = 9.0, 2.8, -2.6, 4.2, -7.4, 0.34
    Z1 = ZT - TH
    P_FRAME, P_BRACE, P_PLATE, P_STEEL, P_ALU = c.t(CAPS, 0.50, 0.92), c.t(STEEL, 0.25, 0.60), c.t(STEEL, 0.12, 0.40), c.t(STEEL, 0.40, 0.80), c.t(ALU, 0.50, 0.92)
    P_HOT = c.t(VIOLET, 0.40, 0.85)
    outline = [(-XF + 0.5, YM), (XR - 1.3, YM), (XR, YM - 1.3), (XR, YR + 0.5), (XR + 0.5, YR), (XF - 0.5, YR), (XF, YR + 0.5), (XF, YB - 0.5), (XF - 0.5, YB),
               (-XF + 0.5, YB), (-XF, YB - 0.5), (-XF, YM + 0.5)]
    top = c.body("Top", chamfer(chamfer(prism(UP, outline, Z1, ZT), width=0.05, where=at(UP, ZT)), width=0.03, where=at(UP, Z1)),
                 kit.tone(GRAPHITE, YR, YB, 0.14, 0.40, 0.12, axis=1))
    top.line("Glow", F, -YM, -2.8, ZT - TH / 2, 10.2, 0.13, along((1, 0, 0), -7.9, 2.3, *LIGHT))
    top.line("Glow", L, -XR, 5.4, ZT - TH / 2, 2.5, 0.13, along((0, -1, 0), 4.15, 6.65, *LIGHT))
    t1.truss(c, L, -2.5, 2.3, 8.15, 8.65, Z1, P_FRAME, P_BRACE, P_STEEL)
    t1.truss(c, R, -2.3, 2.5, 8.15, 8.65, Z1, P_FRAME, P_BRACE, P_STEEL)
    t1.truss(c, R, -7.1, -3.3, 8.15, 8.65, Z1, P_FRAME, P_BRACE, P_STEEL)
    t1.truss(c, F, 4.5, 8.0, -(YR + 0.15), -(YR + 0.65), Z1, P_FRAME, P_BRACE, P_STEEL)
    c.add("Frame", P_FRAME, box(XR + 0.10, XR + 0.60, YM - 0.20, YM + 0.30, 0.0, Z1 + 0.01, e=0.04))
    beam = c.body("Frame", box(-8.15, 8.15, 2.05, 2.35, Z1 - 0.62, Z1 + 0.01, e=0, bottom=0.04), c.t(CAPS, 0.40, 0.75))
    beam.seat("Frame_Plates", F, -2.05, cutrect(-2.0, Z1 - 0.31, 10.0, 0.40, 0.06), P_PLATE, slots=slots_row(-2.0, Z1 - 0.31, 16, 0.56, 0.24, 0.18))
    c.add("Frame", P_FRAME, box(8.21, 8.59, -3.4, -2.2, Z1 - 0.42, Z1 + 0.01, e=0))

    # the return's console: a slanted face with lit macro keys and two dials, a vent in its top
    con = c.body("Console", profile(F, [(7.35, ZT - 0.01), (8.72, ZT - 0.01), (8.72, ZT + 0.95), (8.25, ZT + 0.95), (7.35, ZT + 0.30)], 1.7, 6.6, 0.04), c.t(CAPS, 0.45, 0.85))
    run = math.hypot(0.90, 0.65)
    S = Frame((7.8, -4.15, ZT + 0.625), (-0.65 / run, 0, 0.90 / run), up=(0.90 / run, 0, 0.65 / run))        # x runs towards -Y
    con.seat("Frame_Plates", S, 0.0, cutrect(0, 0, 4.5, 0.84, 0.06), P_PLATE, depth=0.05, proud=0.02, width=0.015)
    for b in (-0.17, 0.17):
        c.add("Glow", along((0, 1, 0), -6.3, -3.4, *LIGHT), *[prism(S, rect(-0.55 + 0.42 * k, b, 0.30, 0.24), 0.01, 0.10) for k in range(6)])
    for a in (-1.25, -1.80):
        P.v2.dial(c, "Knob", P_ALU, S, a, 0.0, 0.02, 0.20, 0.15, n=10)
    con.seat("Vents", UP, ZT + 0.95, cutrect(8.485, -4.15, 0.30, 4.4, 0.05), P_PLATE, slots=[rect(8.485, -4.15 + (k - 4) * 0.5, 0.15, 0.20) for k in range(9)])
    # a work mat let into the return, a charging dock at its end
    top.seat("Inlay", UP, ZT, cutrect(5.95, -4.95, 2.3, 2.0, 0.14), kit.flat(INDIGO, 0.38, 0.18), depth=0.05, proud=0.02, width=0.02)
    dock = c.body("Dock", box(5.05, 6.95, -7.05, -6.25, ZT - 0.01, ZT + 0.40, c=0.10, e=0, top=0.04), c.t(CAPS, 0.45, 0.85))
    for x in (5.55, 6.45):
        dock.pocket(UP, ZT + 0.40, cutrect(x, -6.65, 0.62, 0.44, 0.06), depth=0.12)
        c.add("Glow", along((1, 0, 0), 5.2, 6.8, *LIGHT), prism(UP, rect(x, -6.65, 0.40, 0.11), ZT + 0.25, ZT + 0.305))
    # a headset on its stand at the return's corner
    hx, hy, hz = 5.3, -3.2, ZT + 1.97
    c.add("Stand", P_FRAME, lathe(UP, hx, hy, [(0.52, ZT - 0.01), (0.52, ZT + 0.08), (0.40, ZT + 0.14)], sides=12))
    c.add("Stand", P_ALU, rod((hx, hy, ZT + 0.10), (hx, hy, hz + 0.50), 0.09, sides=10))
    c.add("Stand", P_FRAME, profile(F, [(hx - 0.50, hz + 0.34), (hx - 0.38, hz + 0.34), (hx - 0.28, hz + 0.46), (hx + 0.28, hz + 0.46), (hx + 0.38, hz + 0.34), (hx + 0.50, hz + 0.34),
                                        (hx + 0.50, hz + 0.46), (hx + 0.36, hz + 0.62), (hx - 0.36, hz + 0.62), (hx - 0.50, hz + 0.46)], -hy - 0.13, -hy + 0.13, 0.03))
    c.add("Headset", c.t(CAPS, 0.50, 0.95), *[prism(F, ccw(piece), -hy - 0.11, -hy + 0.11) for piece in P.v3.arc(hx, hz, 0.64, 0.78, 0.0, 180.0)])
    for sx in (-1, 1):
        x = hx + sx * 0.72
        c.add("Headset", c.t(CAPS, 0.45, 0.90), lathe(R, hy, hz - 0.12, [(0.34, x - 0.17), (0.40, x - 0.12), (0.40, x + 0.12), (0.34, x + 0.17)], sides=14))
        c.add("Accent", P_HOT, lathe(R, hy, hz - 0.12, [(0.22, x + sx * 0.10), (0.22, x + sx * 0.20)], sides=12))
    # under the return: a cabinet facing the player
    cab = c.body("Cabinet", box(4.9, 7.9, -6.55, -3.6, 0.22, Z1 + 0.01, e=0), c.t(CAPS, 0.42, 0.82))
    c.add("Frame", P_FRAME, box(5.02, 7.78, -6.43, -3.72, 0.0, 0.23, e=0))
    ym = 5.075
    for zc_, h in ((1.00, 1.20), (2.22, 1.00)):
        cab.seat("Drawer_Fronts", L, -4.9, cutrect(ym, zc_, 2.6, h, 0.06), c.t(GRAPHITE, 0.25, 0.60), depth=0.05, proud=0.04, width=0.02)
        pull_on(c, L, ym, zc_ + h / 2 - 0.26, -4.9 + 0.04, half=0.65)
    cab.seat("Frame_Plates", L, -4.9, cutrect(ym, 3.33, 2.6, 0.98, 0.06), P_PLATE, slots=[s for z in (3.05, 3.42) for s in tiers.louvres(ym, z, 2, 1.9)])
    return c.done()


# =========================================================================== tier 9: cyber (redrawn; not furniture any more)
def desk09():
    """20.4 x 7.4 authored (13.6 x 4.9 studs). Three plates of dark metal, a middle one and two wings swept forward,
    parted by lit rails and carried on a hexagonal spine. No legs: the spine rides a reactor core (a column of light
    in three containment rings and three blades on a lit hexagonal base), and each wing tip hovers on a beam of light
    between an emitter under it and a pad on the floor. Light lines in every front face, vent plates in the wings, a
    console with a slanted lit face for the screens, and a projector on each wing throwing a hexagonal emblem."""
    c = Desk(9, 5.4)
    TH = 0.40
    Z1 = ZT - TH
    k30 = math.cos(math.radians(30))
    P_FRAME, P_DARK, P_PLATE = c.t(CAPS, 0.50, 0.92), c.t(STEEL, 0.14, 0.42), c.t(STEEL, 0.12, 0.40)
    glow_z = along((0, 0, 1), 0.2, Z1, *LIGHT)
    tone = kit.tone(GRAPHITE, -4.1, 3.3, 0.14, 0.44, 0.12, axis=1)
    slab = lambda outline: chamfer(chamfer(prism(UP, outline, Z1, ZT), width=0.05, where=at(UP, ZT)), width=0.03, where=at(UP, Z1))       # noqa: E731
    mid = c.body("Top", slab([(-5.0, -3.3), (-2.2, -3.3), (-1.5, -2.6), (1.5, -2.6), (2.2, -3.3), (5.0, -3.3), (5.0, 3.3), (-5.0, 3.3)]), tone)
    for sx in (-1, 1):
        mid.line("Glow", F, 3.3, sx * 3.6, ZT - TH / 2, 2.2, 0.13, along((sx, 0, 0), 2.5, 4.7, LIGHT[1], LIGHT[0]))
    mid.line("Glow", F, 2.6, 0.0, ZT - TH / 2, 2.4, 0.13, along((1, 0, 0), -1.2, 1.2, *LIGHT))
    wing = [(5.3, -3.3), (8.5, -4.1), (10.0, -3.0), (10.2, -0.6), (9.0, 3.3), (5.3, 3.3)]
    run = math.hypot(3.2, 0.8)
    ex, ey = 3.2 / run, -0.8 / run
    for sx in (-1, 1):
        w = c.body("Top", slab(ccw([(sx * x, y) for x, y in wing])), tone)
        fr = Frame((sx * 6.9, -3.7, ZT - TH / 2), (sx * ey, -ex, 0.0), up=(0, 0, 1))             # the wing's swept front face
        w.line("Glow", fr, 0.0, 0.0, 0.0, 2.6, 0.13, along((sx, 0, 0), 5.6, 8.2, *LIGHT))
        w.seat("Top_Plates", UP, ZT, cutrect(sx * 7.6, -2.2, 1.3, 1.0, 0.15), P_PLATE, slots=slots_row(sx * 7.6, -2.2, 3, 0.32, 0.14, 0.60))
        c.add("Glow", along((0, 1, 0), -3.2, 3.2, *LIGHT), box(*sorted((sx * 4.98, sx * 5.32)), -3.2, 3.2, Z1 + 0.06, ZT - 0.10, e=0))
    c.add("Frame", c.t(CAPS, 0.40, 0.75), prism(R, hexagon(0.6, Z1 + 0.03 - 0.42 * k30, 0.42), -9.3, 9.3))
    c.add("Frame", P_FRAME, box(-1.7, 1.7, -0.7, 1.9, Z1 - 0.50, Z1 + 0.01, c=0.30, e=0, bottom=0.06))

    # the reactor core under the middle
    c.add("Core_Base", P_DARK, chamfer(prism(UP, hexagon(0, 0.6, 2.7), 0.0, 0.34), width=0.06, where=at(UP, 0.34)))
    c.add("Glow", along((1, 0, 0), -2.1, 2.1, *LIGHT), ring(UP, hexagon(0, 0.6, 2.05), hexagon(0, 0.6, 1.85), 0.28, 0.37))
    c.add("Glow", glow_z, lathe(UP, 0, 0.6, [(0.50, 0.30), (0.50, Z1 - 0.48)], sides=12))
    for z in (0.95, 1.85, 2.75):
        c.add("Core_Rings", P_FRAME, chamfer(ring(UP, hexagon(0, 0.6, 1.0, 30), hexagon(0, 0.6, 0.64, 30), z, z + 0.24), width=0.03))
    for a in (90, 210, 330):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        fr = Frame((0, 0.6, 0), (-sa, ca, 0), up=(0, 0, 1))                                    # x runs towards the core
        c.add("Core_Blades", P_DARK, chamfer(prism(fr, ccw([(-0.66, 0.30), (-1.75, 0.30), (-1.15, Z1 - 0.48), (-0.66, Z1 - 0.48)]), -0.10, 0.10), width=0.03))

    # each wing tip: an emitter under it, a pad on the floor, a beam of light between
    for sx in (-1, 1):
        x, y = sx * 8.5, -0.3
        c.add("Pods", P_FRAME, kit.loft(UP, [(hexagon(x, y, 0.42), Z1 - 1.15), (hexagon(x, y, 0.90), Z1 - 0.25), (hexagon(x, y, 0.90), Z1 + 0.01)]))
        c.add("Glow", glow_z, prism(UP, hexagon(x, y, 0.30), Z1 - 1.22, Z1 - 1.09), prism(UP, hexagon(x, y, 0.18), 0.30, Z1 - 1.18))
        for z in (1.05, 1.90):                     # two rings afloat round the beam
            c.add("Pods", P_FRAME, chamfer(ring(UP, hexagon(x, y, 0.56, 30), hexagon(x, y, 0.38, 30), z, z + 0.16), width=0.03))
        c.add("Pads", P_DARK, chamfer(prism(UP, hexagon(x, y, 1.2), 0.0, 0.26), width=0.05, where=at(UP, 0.26)))
        c.add("Glow", along((1, 0, 0), x - 0.85, x + 0.85, *LIGHT), ring(UP, hexagon(x, y, 0.85), hexagon(x, y, 0.68), 0.20, 0.29))
        c.add("Pads_Caps", P_FRAME, chamfer(prism(UP, hexagon(x, y, 0.42), 0.20, 0.36), width=0.03, where=at(UP, 0.36)))

    # the console the screens stand on
    con = c.body("Console", profile(R, [(0.70, ZT - 0.01), (3.15, ZT - 0.01), (3.15, ZT + 0.55), (1.15, ZT + 0.55)], -6.9, 6.9, 0.04), c.t(CAPS, 0.45, 0.85))
    run = math.hypot(0.45, 0.56)
    S = Frame((0, 0.925, ZT + 0.27), (0, -0.56 / run, 0.45 / run), up=(0, 0.45 / run, 0.56 / run))
    con.line("Glow", S, 0.0, 0.0, 0.0, 10.0, 0.13, along((1, 0, 0), -5.0, 5.0, *LIGHT))
    con.seat("Frame_Plates", B, 3.15, cutrect(0, ZT + 0.27, 8.0, 0.30, 0.05), P_PLATE, slots=slots_row(0, ZT + 0.27, 12, 0.60, 0.30, 0.14))

    # a projector on each wing and the emblem it throws
    for sx in (-1, 1):
        x, y, zc_ = sx * 8.5, 1.7, ZT + 1.75
        c.add("Emitters", P_FRAME, lathe(UP, x, y, [(0.58, ZT - 0.01), (0.58, ZT + 0.10), (0.44, ZT + 0.17)], sides=12))
        c.add("Glow", along((1, 0, 0), x - 0.3, x + 0.3, *LIGHT), lathe(UP, x, y, [(0.30, ZT + 0.12), (0.30, ZT + 0.215)], sides=12))
        c.add("Holo", along((0, 0, 1), ZT + 0.7, ZT + 2.8, *LIGHT), ring(F, hexagon(x, zc_, 1.0, 30), hexagon(x, zc_, 0.84, 30), -(y + 0.045), -(y - 0.045)),
              prism(F, hexagon(x, zc_, 0.40, 30), -(y + 0.045), -(y - 0.045)),
              *[prism(F, rect(x + dx, zc_, 0.10, 0.34), -(y + 0.045), -(y - 0.045)) for dx in (-0.62, 0.62)])
    return c.done()


def keyboard09():
    """The cyber keyboard pushed on: wider cut wings with lit inlays, light under it, cyan accent keys."""
    def more(c, top, K, HW, YF, YB, HB, kb):
        for sx in (-1, 1):
            pts = [(sx * (HW - 0.03), YF + 0.18), (sx * (HW + 0.26), YF + 0.55), (sx * (HW + 0.26), YB - 0.55), (sx * (HW - 0.03), YB - 0.18)]
            c.add("Fins", c.t(STEEL, 0.20, 0.55), chamfer(prism(UP, ccw(pts), 0.05, 0.23), width=0.03, where=at(UP, 0.23)))
            c.add("Glow", along((0, 1, 0), YF, YB, *LIGHT), prism(UP, rect(sx * (HW + 0.115), 0.0, 0.10, YB - YF - 1.5), 0.18, 0.25))
        t1.underglow(c, HW, YF, YB)
    return renamed(P.keyboard(9, P.keys(t1.MACRO), corner=0.13, plate=(GRAPHITE, 0.30, 0.25), alpha=(STEEL, 0.42, 0.30), mod=(STEEL, 0.10, 0.25), hot=(COAT, 0.70, 0.30),
                              extra=more))


def mat09():
    """A cut-cornered mat with a lit rim and two lit traces let into it, clear of where the keyboard and the mouse lie."""
    c = Thing("mousemat-tier-09-v2", "MAT09v2", 0.2)
    outline = ccw([(-4.3, -1.5), (4.3, -1.5), (4.8, -1.0), (4.8, 1.0), (4.3, 1.5), (-4.3, 1.5), (-4.8, -1.0), (-4.8, 1.0)][:6] + [(-4.8, 1.0), (-4.8, -1.0)])
    body = c.body("Mat", chamfer(prism(UP, outline, 0.0, 0.065), width=0.02, where=at(UP, 0.065)), kit.flat(BLACK, 0.35, 0.10))
    for y in (-1.29, 1.29):
        body.line("Glow", UP, 0.065, 0.0, y, 6.4, 0.11, along((1, 0, 0), -3.2, 3.2, *LIGHT))
    c.add("Glow", along((1, 0, 0), -4.8, 4.8, *LIGHT), ring(UP, P.inset(outline, -0.07), outline, 0.0, 0.026))
    return c.done()


# =========================================================================== tier 10: inferno (redrawn; a rock outcrop, not furniture)
def desk10():
    """21.6 x 7.6 authored (14.4 x 5.1 studs; 15.3 across its lava pools). A slab of obsidian knapped to a jagged outline
    lies on two outcrops of rock built up in four strata, lava glowing between every two. Lava channels cut across the
    slab run off its ends and its front: at each end the lava falls to a pool on the floor, at the front it drips.
    Behind the player's legs a third fall drops from a rock arch into a larger pool between two rock ribs. Broken basalt
    columns with molten cores stand at the front corners, clusters of obsidian spires at the back ones, a crest of
    shards behind a raised altar for the screens."""
    c = Desk(10, 6.4)
    TH = 0.55
    Z1 = ZT - TH
    ob = lambda a, b: c.t(INDIGO, a, b)                                              # noqa: E731
    lava = lambda axis, lo, hi: along(axis, lo, hi, *LIGHT)                          # noqa: E731
    fall = lava((0, 0, 1), -0.6, ZT + 0.2)
    outline = [(-9.6, -3.2), (-6.2, -3.7), (-2.7, -3.3), (-1.6, -2.5), (1.4, -2.5), (2.7, -3.4), (6.6, -3.7), (9.8, -3.0), (10.8, -0.8), (10.0, 1.6), (10.5, 3.3),
               (6.7, 3.6), (-6.2, 3.6), (-10.4, 3.4), (-9.9, 1.2), (-10.8, -1.0)]
    top = c.body("Top", chamfer(chamfer(prism(UP, outline, Z1, ZT), width=0.06, where=at(UP, ZT)), width=0.26, where=at(UP, Z1)),
                 kit.tone(INDIGO, -3.7, 3.6, 0.30, 0.80, 0.12, axis=1))
    # lava channels in the slab: two run off its ends, two off its front, one lies in it
    cracks = (([(-11.0, -0.25), (-9.6, -0.05), (-8.8, 0.55), (-7.8, 0.85)], 0.30),
              ([(11.0, 0.35), (9.5, -0.3), (8.7, -0.2), (7.7, -1.0), (6.6, -1.2)], 0.30),
              ([(-7.8, -3.9), (-7.4, -2.4), (-6.5, -2.0), (-6.2, -1.1)], 0.24),
              ([(7.4, -4.0), (7.0, -2.6), (6.2, -2.2), (6.1, -1.5)], 0.22),
              ([(-9.3, 2.6), (-8.6, 2.0), (-7.9, 2.1)], 0.20))
    for pts, w in cracks:
        band = strip(pts, w)
        xs = [p[0] for p in band]
        top.pocket(UP, ZT, band, depth=0.07)
        c.add("Glow", lava((1, 0, 0), min(xs), max(xs)), prism(UP, band, ZT - 0.09, ZT - 0.022))
    # where the channels leave the slab: a fall to a pool at each end, a drip at the front
    for fx, fy, pool in ((10.72, 0.33, [(10.0, -0.9), (10.9, -1.1), (11.5, -0.2), (11.4, 0.9), (10.6, 1.5), (10.0, 1.0)]),
                         (-10.72, -0.22, [(-10.0, -1.5), (-10.5, -1.6), (-11.4, -0.9), (-11.5, 0.3), (-10.7, 1.0), (-10.0, 0.6)])):
        c.add("Glow", fall, prism(UP, hexagon(fx, fy, 0.46, 15), 0.06, ZT - 0.05), prism(UP, hexagon(fx - 0.10 * (1 if fx > 0 else -1), fy + 0.60, 0.24, 40), 0.06, Z1 - 0.35),
              prism(UP, hexagon(fx - 0.05 * (1 if fx > 0 else -1), fy - 0.58, 0.20, 5), 0.06, Z1 - 0.9))
        pool = ccw(pool)
        c.add("Pools", ob(0.15, 0.50), chamfer(ring(UP, pool, P.inset(pool, 0.24), 0.0, 0.17), width=0.04, where=at(UP, 0.17)))
        c.add("Glow", lava((0, 1, 0), fy - 1.6, fy + 1.4), prism(UP, P.inset(pool, 0.22), 0.02, 0.09))
    for dx, dy in ((-7.75, -3.74), (7.36, -3.86)):
        c.add("Glow", fall, prism(UP, hexagon(dx, dy, 0.13, 10), ZT - 1.15, ZT - 0.05))

    # the altar for the screens, the crest behind it, the spires at the back corners
    alt = c.body("Altar", chamfer(prism(UP, [(-6.5, 0.75), (6.4, 0.75), (7.1, 1.6), (6.8, 3.2), (-6.9, 3.2), (-7.2, 1.7)], ZT - 0.01, ZT + 0.50), width=0.05, where=at(UP, ZT + 0.50)),
                 ob(0.35, 0.80))
    alt.line("Glow", F, -0.75, 0.0, ZT + 0.25, 10.4, 0.13, lava((1, 0, 0), -5.2, 5.2))
    crest = ((-6.0, 1.3, 0.34, -0.15), (-4.6, 0.8, 0.27, 0.10), (-3.1, 1.6, 0.34, -0.10), (-1.5, 0.9, 0.29, 0.12), (0.1, 1.8, 0.34, 0.05), (1.7, 1.0, 0.29, -0.12),
             (3.2, 1.5, 0.34, 0.14), (4.7, 0.85, 0.27, -0.08), (6.0, 1.25, 0.33, 0.16))
    for k, (x, h, r, lx) in enumerate(crest):
        c.add("Shards", ob(0.25, 0.70), P.spike(x, 3.2, ZT - 0.10 - 0.02 * k, ZT + 0.5 + h, r, lean=(lx, 0.22), sides=5, tip=0.16, turn=17 * k))
    spires = ((9.3, 3.0, 3.4, 0.56, (0.50, 0.20), 7), (8.3, 3.2, 2.2, 0.42, (-0.10, 0.25), 31), (10.0, 2.4, 1.5, 0.38, (0.45, 0.0), 19))
    for sx in (-1, 1):
        for k, (x, y, h, r, (lx, ly), turn) in enumerate(spires):
            h = h if sx > 0 else h * (0.86, 1.1, 0.9)[k]
            c.add("Spires", ob(0.22 + 0.04 * k, 0.66 + 0.05 * k), P.spike(sx * x, y, ZT - 0.30 - 0.02 * k, ZT + h, r, lean=(sx * lx, ly), sides=6, tip=0.12, turn=turn + sx * 8))

    # the two outcrops: four strata each, lava between them
    rock = [(-1.9, -2.9), (0.6, -3.3), (1.9, -2.2), (2.3, 0.6), (2.1, 3.2), (0.2, 3.7), (-1.3, 2.6), (-2.1, 1.0), (-2.0, -1.4)]
    strata = ((0.0, 1.05, 1.00, (0.0, 0.0)), (1.02, 2.05, 0.80, (0.15, -0.10)), (2.02, 2.95, 0.66, (-0.05, 0.20)), (2.92, Z1 + 0.06, 0.90, (0.10, 0.0)))
    cols = ((0.9, -3.75, 0.50, 9, 2.5, True), (-0.2, -3.9, 0.42, 33, 1.5, True), (1.8, -3.6, 0.44, 47, 1.0, False), (2.95, -3.3, 0.50, 13, ZT + 1.3, True))
    for sx in (-1, 1):
        cx, cy = sx * 7.6, 0.2
        shape = lambda s, o, k: ccw([(cx + sx * (x * s * k + o[0]), cy + y * s * k + o[1]) for x, y in rock])       # noqa: E731
        for k, (z0, z1, s, o) in enumerate(strata):
            c.add("Rock", ob(0.16 + 0.05 * (k % 2), 0.52 + 0.08 * (k % 2)), chamfer(kit.loft(UP, [(shape(s, o, 1.0), z0), (shape(s, o, 0.90), z1)]), width=0.07, where=at(UP, z1)))
            if k:
                c.add("Glow", lava((0, 1, 0), -3.5, 3.9), prism(UP, shape(s, o, 1.07), z0 - 0.02, z0 + 0.13))
        for j, (dx, y, r, turn, zt, core) in enumerate(cols):
            x = cx + sx * dx
            zt = zt if sx > 0 else (zt * 0.82 if zt < ZT else zt - 0.5)
            col = c.body("Columns", chamfer(prism(UP, hexagon(x, y, r, turn + sx * 4), 0.02 * j, zt), width=0.04, where=at(UP, zt)), ob(0.22 + 0.04 * (j % 3), 0.62 + 0.05 * (j % 3)))
            if core:
                inner = hexagon(x, y, r - 0.15, turn + sx * 4)
                col.pocket(UP, zt, inner, depth=0.07)
                c.add("Glow", lava((0, 1, 0), y - r, y + r), prism(UP, inner, zt - 0.09, zt - 0.03))

    # between the outcrops: a rock arch with a lava line, and the fall behind the player's legs
    arch = [(-6.2, Z1 - 1.35), (-3.0, Z1 - 0.75), (0.5, Z1 - 0.95), (3.2, Z1 - 0.70), (6.2, Z1 - 1.35), (6.2, Z1 + 0.02), (-6.2, Z1 + 0.02)]
    beam = c.body("Arch", prism(F, ccw(arch), -2.75, -2.15), ob(0.20, 0.60))
    beam.line("Glow", F, -2.15, 0.0, Z1 - 0.35, 10.4, 0.13, lava((1, 0, 0), -5.2, 5.2))
    for x0, x1, y0 in ((-1.5, -0.6, 2.30), (-0.5, 0.7, 2.36), (0.8, 1.5, 2.28)):
        c.add("Glow", fall, box(x0, x1, y0, y0 + 0.20, 0.06, Z1 - 0.80, e=0))
    for sx in (-1, 1):
        c.add("Rock", ob(0.18, 0.56), P.spike(sx * 1.95, 2.45, 0.04, Z1 - 0.70, 0.55, lean=(-sx * 0.2, 0.0), sides=5, tip=0.7, turn=20 + sx * 15))
    pool = ccw([(-2.6, 0.9), (-1.2, 0.3), (0.8, 0.2), (2.4, 0.7), (3.2, 1.9), (2.6, 3.2), (-2.7, 3.3), (-3.3, 2.0)])
    c.add("Pools", ob(0.15, 0.50), chamfer(ring(UP, pool, P.inset(pool, 0.24), 0.0, 0.17), width=0.04, where=at(UP, 0.17)))
    c.add("Glow", lava((1, 0, 0), -2.8, 2.8), prism(UP, P.inset(pool, 0.22), 0.02, 0.09))
    c.add("Pools", ob(0.20, 0.60), prism(UP, poly(-0.9, 1.5, 0.38, 5, 20), 0.05, 0.15), prism(UP, poly(1.3, 1.2, 0.30, 5, 50), 0.05, 0.13))
    return c.done()


# =========================================================================== mice: the first collection's, built smaller
def mouse(tier):
    return lambda: renamed(t1.TIERS[tier]["mouse"]())


def mouse06():
    """The creator's mouse: the first collection's, drawn a little narrower and lower so it is built at the reference scale."""
    return renamed(P.mouse(6, sx=1.03, rest=0.15, thumbs=3, accent=(COAT, 0.80, 0.25), thumb=(COAT, 0.45, 0.85)))


def mouse09():
    """The cyber mouse on a narrow cut skid that reaches forward into a prow, lit round its base."""
    def skid(c, dims, Z0):
        pts = [(-0.46, -1.00), (0.46, -1.00), (0.66, -0.20), (0.50, 0.90), (0.0, 1.06), (-0.50, 0.90), (-0.66, -0.20)]
        c.add("Skid", c.t(STEEL, 0.15, 0.50), chamfer(prism(UP, pts, 0.0, 0.06), width=0.02, where=at(UP, 0.06)))
        for sx in (-1, 1):                         # two fins standing on the skid's shoulders
            c.add("Fins", c.t(COAT, 0.45, 0.85), prism(R, ccw([(-0.62, 0.055), (-0.10, 0.055), (-0.30, 0.20), (-0.62, 0.20)]), *sorted((sx * 0.57, sx * 0.63))))
    return renamed(P.mouse(9, sx=1.0, thumbs=3, glide=False, palm=(CAPS, 0.55, 0.95), buttons=(STEEL, 0.16, 0.45), thumb=(COAT, 0.45, 0.85),
                           accent=(COAT, 0.75, 0.30), belt=LIGHT, extra=skid))


def mouse10():
    """The inferno mouse on a narrow knapped skid."""
    def skid(c, dims, Z0):
        pts = [(-0.40, -1.02), (0.28, -1.06), (0.62, -0.45), (0.54, 0.25), (0.66, 0.66), (0.26, 1.04), (-0.34, 0.98), (-0.66, 0.40), (-0.56, -0.30)]
        c.add("Skid", c.t(*t1.OBSIDIAN), chamfer(prism(UP, pts, 0.0, 0.06), width=0.02, where=at(UP, 0.06)))
    return renamed(P.mouse(10, sx=1.0, sy=1.0, thumbs=3, glide=False, palm=(INDIGO, 0.45, 0.95), buttons=(INDIGO, 0.25, 0.70), thumb=(RED, 0.35, 0.80),
                           accent=(RED, 0.60, 0.35), belt=LIGHT, extra=skid))


# =========================================================================== the collection
# what this collection builds; everything else a tier needs is the first collection's asset, unchanged
TIERS = {
    1: {"mouse": mouse(1)},
    2: {"desk": desk02, "mouse": mouse(2)},
    3: {"desk": desk03, "mouse": mouse(3)},
    5: {"desk": desk05, "mouse": mouse(5)},
    6: {"desk": desk06, "mouse": mouse06},
    7: {"desk": desk07, "mouse": mouse(7)},
    8: {"mouse": mouse(8)},
    9: {"desk": desk09, "keyboard": keyboard09, "mouse": mouse09, "mat": mat09},
    10: {"desk": desk10, "mouse": mouse10},
}
# where each asset stands: the first collection's placements, changed where a desk changed
PLACE = {tier: dict(place) for tier, place in t1.PLACE.items()}
PLACE[3].update({"monitor": ((0.0, 0.50, TOP), 0), "mat": ((0.0, -0.55, TOP), 0), "keyboard": ((-0.90, -0.57, ON_MAT), 0), "mouse": ((1.90, -0.57, ON_MAT), -8)})
ON_MAT9 = TOP + 0.065 * SCALE                    # tier 9's mat is thicker, for the light traces let into it
PLACE[9].update({"keyboard": ((-0.80, -0.62, ON_MAT9), 0), "mouse": ((2.50, -0.64, ON_MAT9), -8)})
ORDER, GRID = t1.ORDER, t1.GRID
OLD_ROW = 60.0                                   # the first collection stands this far behind, for comparison


def slug(tier, key):
    base = t1.slug(tier, key)
    return base + "-v2" if key in TIERS.get(tier, {}) else base


def slugs(tier):
    return [slug(tier, key) for key in PLACE[tier]]


def scale_of(tier, key):
    return SCALE * MOUSE_K[tier] if key == "mouse" else SCALE


def _build(thing, tier, scale):
    a = thing.a
    m = Matrix.Scale(scale, 4) @ Matrix.Translation(thing.shift)
    groups = {f"{a.prefix}_{n}": [p.placed(m) for p in ps] for n, ps in a.groups.items()}
    report = kit.build_objects(a.collection, groups, {}, uv="swatch", material=P.skin(tier), materials={})
    for ob in bpy.data.collections[a.collection].objects:
        ob["jn_home"] = [v for row_ in ob.matrix_world for v in row_]
    return sum(report.values())


def build(tier, key):
    thing = TIERS[tier][key]()
    assert thing.a.slug == slug(tier, key), (thing.a.slug, slug(tier, key))
    return {thing.a.slug: _build(thing, tier, scale_of(tier, key))}


def build_tier(tier):
    out = {}
    for key in TIERS.get(tier, {}):
        out.update(build(tier, key))
    return out


def build_all():
    out = {}
    for tier in TIERS:
        out.update(build_tier(tier))
    return out


def new_slugs():
    return [slug(tier, key) for tier in TIERS for key in TIERS[tier]]


def stand(tier, origin=(0.0, 0.0, 0.0)):
    """Stand a tier's assets as its setup, the desk's origin at `origin`. Tier 4's mouse stands at the scale the
    user set by hand on the approved setup; the asset itself is not touched."""
    for key, (pos, turn) in PLACE[tier].items():
        s = slug(tier, key)
        if f"JamNova_{s}" not in bpy.data.collections:
            continue
        where = tuple(p + o for p, o in zip(pos, origin))
        if tier == 4 and key == "mouse":
            m = Matrix.Translation(where) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Scale(MOUSE_REF, 4)
            for ob in common.objects(s):
                ob.matrix_world = m @ common._home(ob)
        else:
            common.place(s, where, turn)
    bpy.context.view_layer.update()


def lineup(old=True):
    """This collection at its true relative sizes, two rows of five; with `old`, the first collection behind it in
    the same order (its tier 4 with the mouse as first presented, at scale 1)."""
    for tier in ORDER:
        stand(tier, GRID[tier] + (0.0,))
    if old:
        for tier in ORDER:
            ox, oy = GRID[tier]
            for key, (pos, turn) in t1.PLACE[tier].items():
                s = t1.slug(tier, key)
                if s in slugs(tier) or f"JamNova_{s}" not in bpy.data.collections:
                    continue                    # an asset both collections use stands once, in the new row
                common.place(s, (pos[0] + ox, pos[1] + oy + OLD_ROW, pos[2]), turn)
    bpy.context.view_layer.update()


def size(s):
    """An asset's size at its own origin, read from its vertices: (x, y, z) in studs."""
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for ob in common.objects(s):
        home = common._home(ob)
        for v in ob.data.vertices:
            w = home @ v.co
            for i in range(3):
                lo[i], hi[i] = min(lo[i], w[i]), max(hi[i], w[i])
    return tuple(hi[i] - lo[i] for i in range(3))


def mouse_table():
    """Every tier's mouse against the reference (the approved mouse at the user's scale), its keyboard and its desk.
    Read from the built meshes. Returns rows of numbers; the caller decides what passes."""
    ref_kb, ref_desk = size(v4.SLUGS["keyboard"]), size(v4.SLUGS["desk"])
    rows = []
    for tier in ORDER:
        m = MOUSE_SIZE if tier == 4 else size(slug(tier, "mouse"))
        kb, dk = size(slug(tier, "keyboard")), size(slug(tier, "desk"))
        rows.append(dict(tier=tier, mouse=tuple(round(v, 3) for v in m), vs_ref=tuple(round(m[i] / MOUSE_SIZE[i], 3) for i in range(3)),
                         width_of_keyboard=round(m[0] / kb[0], 3), length_of_keyboard_depth=round(m[1] / kb[1], 3), width_of_desk=round(m[0] / dk[0], 4)))
    ref = dict(width_of_keyboard=round(MOUSE_SIZE[0] / ref_kb[0], 3), length_of_keyboard_depth=round(MOUSE_SIZE[1] / ref_kb[1], 3),
               width_of_desk=round(MOUSE_SIZE[0] / ref_desk[0], 4))
    return rows, ref


def export_all():
    return [common.export_raw(s) for s in new_slugs()]
