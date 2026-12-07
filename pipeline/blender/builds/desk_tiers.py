"""The ten desk setups (C43): nine new tiers built beside the approved desk setup, which is tier 4 as it is.

    1 starter · 2 student · 3 modern gaming · 4 the approved setup (desk_setup_v4.py, not touched)
    5 streamer · 6 creator · 7 elite battlestation · 8 luxury · 9 cyber · 10 inferno

Every asset is its own model: `desk-tier-NN`, `monitor-tier-NN` (`-b`, `-l`, `-r` for a tier's
further screens), `keyboard-tier-NN`, `mouse-tier-NN`, `mousemat-tier-NN`. Each tier has its own atlas
(`desk_tiers_atlas.py`) with its screens painted in. Authored at the approved set's size (1.5 to the
stud) and built at its SCALE; every desk's top is at 2.95 studs, as the approved desk's; the user's
side is -Y. Shared parts: `desk_tiers_parts.py`.

    import desk_tiers as dt; dt.build_all(); dt.lineup()
"""
import math
import os
import sys

import bpy
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import desk_set_common as common  # noqa: E402  (not reloaded here: LESSONS rule 45)
from desk_set_common import ALU, CAPS, DARK, RUBBER, STEEL, UP, along, at, chamfer, cut, cutrect, kit, lathe, ngon, prism, rect, ring  # noqa: E402
import pc_tiers_v2 as tiers      # noqa: E402  (read only)
import desk_setup_v4 as v4       # noqa: E402  (read only: the approved setup, tier 4)
import desk_tiers_parts as P     # noqa: E402

SCALE = P.SCALE
F, B, R, L = P.F, P.B, P.R, P.L
Thing, box, knob, disc, rod, pin, profile, ccw, slots_row = P.Thing, P.box, P.knob, P.disc, P.rod, P.pin, P.profile, P.ccw, P.slots_row
GLASS, WHITE, CREAM, TAN, RED, COAT, BLACK, GRAPHITE, VIOLET, INDIGO, LIGHT = (P.GLASS, P.WHITE, P.CREAM, P.TAN, P.RED, P.COAT, P.BLACK, P.GRAPHITE,
                                                                           P.VIOLET, P.INDIGO, P.LIGHT)
WALNUT, PINE, GOLD, OFFWHITE = P.WALNUT, P.PINE, P.GOLD, P.OFFWHITE
ZT = 4.425                                       # every top: 2.95 studs, the approved desk's
TOP = ZT * SCALE
ON_MAT = TOP + 0.045 * SCALE


def Desk(n, top=4.6):
    return Thing(f"desk-tier-{n:02d}", f"DESK{n:02d}", top)


def bar_pull(c, x, z, face, half=0.95, paint=None, r=0.105):
    """The approved desk's pull on a front face: a round bar on two posts with washers."""
    paint = paint or c.t(ALU, 0.50, 0.92)
    yb = -(face + 0.04 + 0.25)
    c.add("Pulls", paint, pin((x - half, yb, z), (x + half, yb, z), r))
    for o in (-half * 0.65, half * 0.65):
        c.add("Pulls", paint, rod((x + o, -face - 0.02, z), (x + o, yb, z), 0.07, sides=10))
        c.add("Bolts", c.t(STEEL, 0.40, 0.80), disc(F, x + o, z, face + 0.02, face + 0.075, 0.13, 12))


def round_pull(c, x, z, face, paint, r=0.13):
    """A turned knob on a front face."""
    c.add("Pulls", paint, lathe(F, x, z, [(r * 0.55, face + 0.02), (r * 0.55, face + 0.12), (r, face + 0.16), (r, face + 0.24), (r * 0.75, face + 0.27)], sides=12))


# =========================================================================== tier 1: starter
def desk01():
    """9.0 x 4.4 authored (6.0 x 2.9 studs). Two pine boards on four tapered legs, an apron with one shallow drawer,
    an H of stretchers, steel corner plates: cheap, plain and sound."""
    c = Desk(1)
    XF, YF, YB, TH = 4.5, -2.2, 2.2, 0.30
    Z1 = ZT - TH
    wood = lambda k: kit.tone(PINE, YF, YB, 0.50 + k, 0.82 + k, 0.14, axis=1)      # noqa: E731
    P_LEG, P_APRON, P_STEEL = c.t(PINE, 0.22, 0.58), c.t(PINE, 0.30, 0.62), c.t(STEEL, 0.40, 0.80)
    for k, (y0, y1) in enumerate(((YF, -0.03), (0.03, YB))):
        c.add("Wood_Top", wood((0.0, 0.06)[k]), box(-XF, XF, y0, y1, Z1, ZT, e=0, top=0.05))
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * 3.95, sy * 1.72
            c.add("Legs", P_LEG, chamfer(kit.loft(UP, [(rect(x, y, 0.34, 0.34), 0.0), (rect(x, y, 0.50, 0.50), Z1 + 0.01)]), width=0.03))
        c.add("Frame", P_APRON, box(*sorted((sx * 3.84, sx * 4.04)), -1.60, 1.60, Z1 - 0.62, Z1 + 0.01, e=0))
        c.add("Frame", P_LEG, box(*sorted((sx * 3.86, sx * 4.04)), -1.62, 1.62, 0.86, 1.14, e=0.03))
    c.add("Frame", P_APRON, box(-3.80, 3.80, 1.62, 1.82, Z1 - 0.62, Z1 + 0.01, e=0))
    c.add("Frame", P_LEG, box(-3.88, 3.88, 0.78, 0.98, 0.88, 1.12, e=0.03))
    apron = c.body("Frame", box(-3.80, 3.80, -1.82, -1.62, Z1 - 0.62, Z1 + 0.01, e=0), P_APRON)
    apron.seat("Drawer_Front", F, 1.82, cutrect(0, Z1 - 0.31, 2.8, 0.42, 0.05), c.t(PINE, 0.55, 0.85), depth=0.05, proud=0.04, width=0.02)
    round_pull(c, 0.0, Z1 - 0.31, 1.86, c.t(PINE, 0.15, 0.45))
    for sx in (-1, 1):
        c.add("Brackets", P_STEEL, box(sx * 3.30 - 0.28, sx * 3.30 + 0.28, -1.86, -1.80, Z1 - 0.50, Z1 - 0.12, e=0.03))
        c.add("Bolts", c.t(ALU, 0.50, 0.92), *[knob(F, sx * 3.30 + o, Z1 - 0.31, 1.86, 0.065, 0.04, sides=6) for o in (-0.14, 0.14)])
    return c.done()


def monitor01():
    """An old display: a deep cream shell round a small 4:3 screen, a funnel and a tube behind, a round swivel foot."""
    def tube(c, sh, hs, W, H, zc, yb):
        c.add("Back", c.t(CREAM, 0.22, 0.52), kit.loft(B, [(cutrect(0, zc, W - 0.30, H - 0.30, 0.10), 0.19), (cutrect(0, zc - 0.05, 2.62, 2.22, 0.10), 0.78)]))
        zf = zc - 1.10
        c.add("Stand", c.t(CREAM, 0.15, 0.45), lathe(UP, 0, 0.72, [(0.98, 0.0), (0.98, 0.10), (0.82, 0.17), (0.44, 0.22), (0.44, zf + 0.03)], sides=16))
    return P.monitor(1, "main", zc=2.02, chin=0.46, rim=0.10, bez=0.22, face=0.24, corner=0.14, shell=(CREAM, 0.30, 0.62), bezel=(CREAM, 0.50, 0.80),
                     light=None, house=(1.25, (-1.10, 1.00), 1.25), house_paint=(CREAM, 0.18, 0.48), stand=None, extra=tube)


def keyboard01():
    return P.keyboard(1, P.keys("d6d6a24d6d6/d8aaaaaaaad8/d6aaaaaaaaad6/dddddddddddd"), U=0.28, light=None, dial=False, mark=False, brow=0.45,
                      case=(CREAM, 0.22, 0.55), plate=(CREAM, 0.38, 0.20), alpha=(OFFWHITE, 0.80, 0.14), mod=(OFFWHITE, 0.30, 0.20), HF=0.22, HB=0.38, lift=0.8)


def mouse01():
    return P.mouse(1, sx=0.88, sy=0.90, sz=0.90, rest=0.0, thumbs=0, mode=False, seam=None, chassis=(CAPS, 0.40, 0.80), palm=(OFFWHITE, 0.55, 0.90),
                   buttons=(OFFWHITE, 0.30, 0.66), base=(CAPS, 0.55, 0.85), wheel=(RUBBER, 0.35, 0.75))


def mat01():
    return P.mat(1, cutrect(0, 0, 2.5, 2.0, 0.14), paint=(STEEL, 0.34, 0.12))


# =========================================================================== tier 2: student
def desk02():
    """10.8 x 4.6 authored (7.2 x 3.1 studs). A white top on a three-drawer pedestal and a pine slab leg, an open
    cubby under the left of the top, a back panel and a steel foot rail."""
    c = Desk(2)
    XF, YF, YB, TH = 5.4, -2.3, 2.3, 0.26
    Z1 = ZT - TH - 0.09
    P_WHITE, P_PINE, P_DARK, P_STEEL = c.t(OFFWHITE, 0.42, 0.74), c.t(PINE, 0.40, 0.76), c.t(CAPS, 0.45, 0.85), c.t(STEEL, 0.40, 0.80)
    c.add("Top", kit.tone(OFFWHITE, YF, YB, 0.84, 1.0, 0.06, axis=1), box(-XF, XF, YF, YB, ZT - TH, ZT, e=0.10, top=0.04, bottom=0.04))
    c.add("Frame", P_DARK, box(-XF + 0.21, XF - 0.21, YF + 0.25, YB - 0.20, Z1, ZT - TH + 0.01, e=0))
    ped = c.body("Pedestal", box(2.45, 5.15, YF + 0.30, YB - 0.25, 0.24, Z1 + 0.01, e=0), P_WHITE)
    c.add("Frame", P_DARK, box(2.57, 5.03, YF + 0.44, YB - 0.37, 0.0, 0.25, e=0))
    face = -(YF + 0.30)
    for zc_, h in ((3.515, 0.95), (2.445, 0.95), (1.10, 1.50)):
        ped.seat("Drawer_Fronts", F, face, cutrect(3.8, zc_, 2.42, h, 0.06), P_PINE, depth=0.05, proud=0.04, width=0.02)
        bar_pull(c, 3.8, zc_ + h / 2 - 0.26, face, half=0.55, r=0.085)
    c.add("Slab", P_PINE, box(-5.15, -4.85, YF + 0.30, YB - 0.25, 0.0, Z1 + 0.01, e=0.03))
    c.add("Shelf", P_WHITE, box(-4.86, -2.33, YF + 0.50, YB - 0.50, 2.98, 3.10, e=0), box(-2.42, -2.30, YF + 0.52, YB - 0.48, 3.09, Z1 + 0.01, e=0))
    c.add("Panel", P_WHITE, box(-4.86, 2.46, YB - 0.54, YB - 0.42, 1.90, Z1 + 0.01, e=0))
    c.add("Rail", P_STEEL, pin((-4.85, 0.70, 0.62), (2.45, 0.70, 0.62), 0.11))
    for x in (-4.80, 2.40):
        c.add("Bolts", c.t(ALU, 0.50, 0.92), lathe(R, 0.70, 0.62, [(0.19, x - 0.05), (0.19, x + 0.05)], sides=12))
    return c.done()


def monitor02():
    """A plain slim display on a silver neck and a rounded-rectangle base."""
    return P.monitor(2, "main", zc=2.125, chin=0.34, rim=0.07, bez=0.10, face=0.16, back=0.14, corner=0.08, shell=(CAPS, 0.50, 0.90), light=None, mark=False,
                     house=(1.1, (-0.75, 0.55), 0.30), vents=False, stand="neck",
                     stand_kw=dict(bw=2.3, bd=1.5, bc=0.16, neck=(ALU, 0.35, 0.75), dark=(ALU, 0.30, 0.66)))


def keyboard02():
    return P.keyboard(2, P.keys("d5d5d5a25dddd/d9aaaaaaaaad7d/d7aaaaaaaaaad9/d6aaaaaaaaaaad6/daaaaaaaaaaad8"), light=None, dial=False,
                      case=(BLACK, 0.30, 0.70), plate=(CAPS, 0.30, 0.25), alpha=(STEEL, 0.50, 0.30), mod=(CAPS, 0.80, 0.30))


def mouse02():
    return P.mouse(2, sx=0.94, sy=0.95, sz=0.95, rest=0.06, thumbs=0, mode=False, seam=None, palm=(CAPS, 0.55, 0.95), buttons=(CAPS, 0.30, 0.66),
                   base=(STEEL, 0.25, 0.55), wheel=(STEEL, 0.45, 0.85))


def mat02():
    return P.mat(2, cutrect(0, 0, 2.3, 1.9, 0.16), paint=(CAPS, 0.40, 0.15), edge=(STEEL, 0.30, 0.0))


# =========================================================================== tier 3: modern gaming
def desk03():
    """12.6 x 4.9 authored (8.4 x 3.3 studs). A dark top with cut front corners and a cable notch, a light line in its
    front edge, two Z-shaped steel legs, a slotted beam and a round bar between them."""
    c = Desk(3)
    XF, YF, YB, TH = 6.3, -2.45, 2.45, 0.30
    T0, T1 = ZT - TH - 0.34, ZT - TH + 0.01
    P_FRAME, P_PLATE, P_STEEL = c.t(CAPS, 0.50, 0.92), c.t(STEEL, 0.12, 0.40), c.t(STEEL, 0.40, 0.80)
    outline = [(-XF + 0.55, YF), (XF - 0.55, YF), (XF, YF + 0.55), (XF, YB), (0.95, YB), (0.95, YB - 0.38), (-0.95, YB - 0.38), (-0.95, YB), (-XF, YB), (-XF, YF + 0.55)]
    top = c.body("Top", chamfer(chamfer(prism(UP, outline, ZT - TH, ZT), width=0.05, where=at(UP, ZT)), width=0.03, where=at(UP, ZT - TH)),
                 kit.tone(GRAPHITE, YF, YB, 0.16, 0.40, 0.12, axis=1))
    top.line("Glow", F, -YF, 0.0, ZT - TH / 2, 8.4, 0.13, along((1, 0, 0), -4.2, 4.2, *LIGHT))
    zed = [(-2.25, 0.0), (2.25, 0.0), (2.25, 0.32), (1.75, 0.32), (-1.15, T0), (2.05, T0), (2.05, T1), (-2.05, T1), (-2.05, T0), (-1.75, T0), (1.15, 0.32), (-2.25, 0.32)]
    for sx in (-1, 1):
        c.add("Frame", P_FRAME, profile(R, zed, *sorted((sx * 5.0, sx * 5.5)), 0.04))
        fr = R if sx > 0 else L
        c.add("Bolts", P_STEEL, *[knob(fr, sx * y, z, 5.5, 0.11, 0.06, sides=6) for y, z in ((1.45, 0.16), (-1.45, T0 + 0.17), (1.6, T0 + 0.17))])
    beam = c.body("Frame", box(-5.0, 5.0, 1.82, 2.05, 2.75, T0 + 0.02, e=0, bottom=0.04), c.t(CAPS, 0.40, 0.75))
    beam.seat("Frame_Plates", F, -1.82, cutrect(0, 3.27, 9.0, 0.72, 0.07), P_PLATE, slots=[s for x in (-3.3, -1.1, 1.1, 3.3) for s in tiers.louvres(x, 3.08, 3, 1.4)])
    c.add("Rail", P_STEEL, pin((-5.0, 1.45, 0.17), (5.0, 1.45, 0.17), 0.12))
    return c.done()


def monitor03():
    """A gaming display: a dark shell with a lit chin on a hinged neck and a chevron foot."""
    return P.monitor(3, "main", zc=2.535, rim=0.08, bez=0.14, corner=0.16, shell=(CAPS, 0.30, 0.70), house=(1.7, (-1.00, 1.10), 0.44), stand="vee", stand_kw=dict(spread=1.9, reach=0.9))


def keyboard03():
    rows = "d5d5d5a25dddd_2ddd/d9aaaaaaaaad7d_6d/d7hhhaaaaaaad9/d6ahaaaaaaaaad6_2ddd/daaaaaaaaaaad8_2ddd"
    return P.keyboard(3, P.keys(rows), dial=False, plate=(GRAPHITE, 0.30, 0.25), alpha=(STEEL, 0.50, 0.30), mod=(STEEL, 0.10, 0.25))


def mouse03():
    return P.mouse(3, sy=0.97, mode=False, palm=(CAPS, 0.55, 0.95), buttons=(CAPS, 0.30, 0.66), thumb=(STEEL, 0.20, 0.50), base=(CAPS, 0.50, 0.85))


def mat03():
    return P.mat(3, cutrect(0, 0, 9.4, 2.4, 0.18), paint=(INDIGO, 0.34, 0.18), edge=(VIOLET, 0.25, 0.0))


# =========================================================================== tier 5: streamer
def desk05():
    """15.9 x 5.6 authored (10.6 x 3.7 studs). A walnut top scooped at the front on two telescoping columns with long
    feet, a slotted beam between them, a control paddle, and a slim black bridge on posts with a light under it."""
    c = Desk(5, 5.3)
    XF, YF, YB, TH = 7.95, -2.8, 2.8, 0.30
    Z1 = ZT - TH - 0.13
    P_FRAME, P_PLATE, P_STEEL, P_ALU = c.t(CAPS, 0.50, 0.92), c.t(STEEL, 0.12, 0.40), c.t(STEEL, 0.40, 0.80), c.t(ALU, 0.50, 0.92)
    outline = [(-XF + 0.5, YF), (-2.7, YF), (-2.2, YF + 0.42), (2.2, YF + 0.42), (2.7, YF), (XF - 0.5, YF), (XF, YF + 0.5), (XF, YB - 0.4), (XF - 0.4, YB),
               (-XF + 0.4, YB), (-XF, YB - 0.4), (-XF, YF + 0.5)]
    c.add("Wood_Top", kit.tone(WALNUT, YF, YB, 0.50, 0.84, 0.14, axis=1),
          chamfer(chamfer(prism(UP, outline, ZT - TH, ZT), width=0.05, where=at(UP, ZT)), width=0.03, where=at(UP, ZT - TH)))
    c.add("Frame", P_FRAME, box(-XF + 0.35, XF - 0.35, YF + 0.80, YB - 0.30, Z1, ZT - TH + 0.01, e=0))
    for sx in (-1, 1):
        x = sx * 5.9
        c.add("Frame", P_FRAME, box(x - 0.36, x + 0.36, -2.45, 2.45, 0.0, 0.26, e=0.04, top=0.05))
        low = c.body("Frame", box(x - 0.48, x + 0.48, -0.20, 0.72, 0.25, 2.35, e=0.05, top=0.04), P_FRAME)
        fr = R if sx > 0 else L
        low.line("Glow", fr, 5.9 + 0.48, sx * 0.26, 1.30, 0.13, 1.40, along((0, 0, 1), 0.6, 2.0, *LIGHT))
        c.add("Columns", P_STEEL, box(x - 0.36, x + 0.36, -0.08, 0.60, 2.34, Z1 - 0.24, e=0.04))
        c.add("Frame", P_FRAME, box(x - 0.30, x + 0.30, -2.30, 2.30, Z1 - 0.25, Z1 + 0.01, e=0.03))
    beam = c.body("Frame", box(-5.54, 5.54, 0.0, 0.52, Z1 - 0.72, Z1 - 0.24, e=0), c.t(CAPS, 0.40, 0.75))
    beam.seat("Frame_Plates", F, 0.0, cutrect(0, Z1 - 0.48, 8.2, 0.30, 0.05), P_PLATE, slots=slots_row(0, Z1 - 0.48, 14, 0.52, 0.22, 0.14))
    c.add("Paddle", c.t(CAPS, 0.35, 0.70), box(4.1, 5.1, YF + 0.42, YF + 0.80, Z1 - 0.14, Z1 + 0.01, e=0.03))
    c.add("Bolts", P_ALU, *[knob(F, x, Z1 - 0.065, -(YF + 0.42), 0.045, 0.035, sides=8) for x in (4.35, 4.6, 4.85)])
    ZR = ZT + 0.62
    c.add("Bridge", c.t(CAPS, 0.55, 0.95), box(-5.4, 5.4, 0.80, 2.70, ZR, ZR + 0.18, e=0.08, top=0.035, bottom=0.03))
    c.add("Posts", P_ALU, *[lathe(UP, x, y, [(0.13, ZT - 0.01), (0.13, ZR + 0.01)], sides=12) for x in (-4.9, 4.9) for y in (1.12, 2.38)])
    c.add("Glow", along((1, 0, 0), -4.5, 4.5, *LIGHT), box(-4.5, 4.5, 0.86, 0.97, ZR - 0.04, ZR + 0.004, e=0))
    return c.done()


def monitor05():
    """An ultrawide on the approved stand, widened."""
    return P.monitor(5, "main", zc=2.635, house=(2.4, (-1.05, 1.15), 0.46), stand="neck", stand_kw=dict(bw=3.7, bd=1.6, neck=(ALU, 0.35, 0.75)))


def monitor05b():
    """A second display on a column, to stand turned beside the first."""
    return P.monitor(5, "b", "-b", zc=2.5, house=(1.5, (-0.90, 1.00), 0.42), stand="pole", stand_kw=dict(foot=1.3))


def keyboard05():
    rows = "d5d5d5a25dddd_2ddd/d9aaaaaaaaad7d_6d/d7aaaaaaaaaah9/d6aaaaaaaaaaad6_2ddd/haaaaaaaaaaad8_2ddd"
    return P.keyboard(5, P.keys(rows), plate=(ALU, 0.55, 0.22), alpha=(WHITE, 0.86, 0.10), mod=(STEEL, 0.45, 0.25), rest=(0.55, (CAPS, 0.40, 0.80)))


def mouse05():
    return P.mouse(5, sx=1.02, thumbs=3, palm=(WHITE, 0.70, 0.98), buttons=(WHITE, 0.48, 0.84), thumb=(STEEL, 0.30, 0.66), base=(ALU, 0.35, 0.75))


def mat05():
    return P.mat(5, cutrect(0, 0, 10.6, 2.7, 0.20), paint=(INDIGO, 0.40, 0.18), edge=(STEEL, 0.45, 0.0))


# =========================================================================== tier 6: creator
def desk06():
    """17.1 x 5.8 authored (11.4 x 3.9 studs). A thick oak top on two white pedestals (three drawers; a vented cabinet),
    a slotted back panel, and a full-width hutch of four open bays with a light line in its edge: the monitors stand on it."""
    c = Desk(6, 5.9)
    XF, YF, YB, TH = 8.55, -2.9, 2.9, 0.36
    Z1 = ZT - TH
    P_WHITE, P_DARK, P_PLATE, P_ALU = c.t(WHITE, 0.42, 0.78), c.t(CAPS, 0.45, 0.85), c.t(STEEL, 0.12, 0.40), c.t(ALU, 0.50, 0.92)
    oak = lambda k: kit.tone(TAN, YF, YB, 0.52 + k, 0.86 + k, 0.14, axis=1)        # noqa: E731
    c.add("Wood_Top", oak(0.0), box(-XF, XF, YF, YB, Z1, ZT, e=0.12, top=0.05, bottom=0.04))
    face = -(YF + 0.25)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 5.2, sx * 8.3))
        ped = c.body("Pedestals", box(x0, x1, YF + 0.25, YB - 0.25, 0.26, Z1 + 0.01, e=0), P_WHITE)
        c.add("Frame", P_DARK, box(x0 + 0.12, x1 - 0.12, YF + 0.39, YB - 0.37, 0.0, 0.27, e=0))
        xm = (x0 + x1) / 2
        if sx < 0:
            for zc_, h in ((3.42, 1.05), (2.26, 1.05), (1.0025, 1.245)):
                ped.seat("Drawer_Fronts", F, face, cutrect(xm, zc_, 2.78, h, 0.06), c.t(GRAPHITE, 0.25, 0.60), depth=0.05, proud=0.04, width=0.02)
                bar_pull(c, xm, zc_ + h / 2 - 0.27, face, half=0.70, r=0.085)
        else:
            ped.seat("Drawer_Fronts", F, face, cutrect(xm, 2.16, 2.78, 3.56, 0.06), c.t(GRAPHITE, 0.25, 0.60), depth=0.05, proud=0.04, width=0.02,
                     slots=[s for z in (0.95, 1.55) for s in tiers.louvres(xm, z, 2, 2.0)], sdepth=0.035)
            round_pull(c, xm - 1.05, 2.9, face + 0.04, P_ALU, r=0.12)
    back = c.body("Frame", box(-5.21, 5.21, YB - 0.62, YB - 0.42, 1.2, Z1 + 0.01, e=0), P_DARK)
    back.seat("Frame_Plates", F, -(YB - 0.62), cutrect(0, 2.9, 9.4, 0.9, 0.08), P_PLATE, slots=[s for x in (-3.3, -1.1, 1.1, 3.3) for s in tiers.louvres(x, 2.7, 3, 1.5)])
    ZH = ZT + 1.0
    for k, x in enumerate((-8.0, -4.0, 0.0, 4.0, 8.0)):
        c.add("Hutch", P_WHITE, box(x - 0.11, x + 0.11, 0.80, 2.60, ZT - 0.01, ZH + 0.01, e=0))
    c.add("Hutch_Back", P_DARK, box(-8.0, 8.0, 2.58, 2.72, ZT - 0.01, ZH + 0.01, e=0))
    lid = c.body("Wood_Shelf", box(-8.25, 8.25, 0.65, 2.85, ZH, ZH + 0.26, e=0.10, top=0.04, bottom=0.03), oak(0.04))
    lid.line("Glow", F, -0.65, 0.0, ZH + 0.13, 13.0, 0.13, along((1, 0, 0), -6.5, 6.5, *LIGHT))
    return c.done()


def monitor06():
    return P.monitor(6, "main", zc=2.80, house=(2.1, (-1.15, 1.25), 0.46), stand="neck", stand_kw=dict(bw=3.2, neck=(ALU, 0.35, 0.75)))


def wing06(key):
    return lambda: P.monitor(6, key, "-" + key, zc=2.80, chin=0.42, house=(0.95, (-1.20, 1.20), 0.40), stand="pole")


def keyboard06():
    rows = "d5d5d5a25dddd_2ddd_2d8dd/d9aaaaaaaaad7d_6d_6dddd/d7aaaaaaaaaah9_16dddd/d6aaaaaaaaaaad6_2ddd_2dddd/haaaaaaaaaaad8_2ddd_2dddd"
    return P.keyboard(6, P.keys(rows), hot=(COAT, 0.78, 0.25), mod=(STEEL, 0.14, 0.28))


def mouse06():
    return P.mouse(6, sx=1.08, sz=1.08, rest=0.17, thumbs=3, accent=(COAT, 0.80, 0.25), thumb=(COAT, 0.45, 0.85))


def mat06():
    return P.mat(6, cutrect(0, 0, 11.0, 2.8, 0.22), paint=(STEEL, 0.22, 0.12), edge=(CAPS, 0.70, 0.0))


# =========================================================================== tier 7: elite battlestation
def truss(c, fr, a0, a1, d0, d1, z1, paint, brace, steel):
    """A steel leg in a frame's plane: a ring, two crossed braces of different thickness, bolts at its corners, two feet."""
    mid, w = (d0 + d1) / 2, 0.15
    outer, inner = [(a0, 0.12), (a1, 0.12), (a1, z1), (a0, z1)], [(a0 + 0.42, 0.54), (a1 - 0.42, 0.54), (a1 - 0.42, z1 - 0.42), (a0 + 0.42, z1 - 0.42)]
    c.add("Frame", paint, chamfer(ring(fr, outer, inner, d0, d1), width=0.04))
    for k, (p, q) in enumerate(((inner[0], inner[2]), (inner[3], inner[1]))):
        t = 0.11 - 0.04 * k
        c.add("Braces", brace, prism(fr, ccw([(p[0], p[1] - w), (q[0], q[1] - w), (q[0], q[1] + w), (p[0], p[1] + w)]), mid - t, mid + t))
    c.add("Bolts", steel, *[knob(fr, a, z, max(d0, d1), 0.10, 0.06, sides=6) for a in (a0 + 0.21, a1 - 0.21) for z in (0.33, z1 - 0.21)])
    for a in (a0 + 0.30, a1 - 0.30):
        p = fr.p(a, 0.0, mid)
        c.add("Feet", steel, lathe(UP, p.x, p.y, [(0.20, 0.0), (0.25, 0.04), (0.25, 0.11), (0.16, 0.15), (0.16, 0.17)], sides=12))


def desk07():
    """18.0 x 10.2 authored (12.0 x 6.8 studs). An L: a long wing and a return on the right with the inner corner cut
    across, light lines in both inner edges, four cross-braced steel frames, a slotted beam, and a vented power hub along the return's outer edge."""
    c = Desk(7, 5.0)
    XF, YB, YM, XR, YR, TH = 9.0, 2.8, -2.6, 4.2, -7.4, 0.34
    Z1 = ZT - TH
    P_FRAME, P_BRACE, P_PLATE, P_STEEL = c.t(CAPS, 0.50, 0.92), c.t(STEEL, 0.25, 0.60), c.t(STEEL, 0.12, 0.40), c.t(STEEL, 0.40, 0.80)
    outline = [(-XF + 0.5, YM), (XR - 1.3, YM), (XR, YM - 1.3), (XR, YR + 0.5), (XR + 0.5, YR), (XF - 0.5, YR), (XF, YR + 0.5), (XF, YB - 0.5), (XF - 0.5, YB),
               (-XF + 0.5, YB), (-XF, YB - 0.5), (-XF, YM + 0.5)]
    top = c.body("Top", chamfer(chamfer(prism(UP, outline, Z1, ZT), width=0.05, where=at(UP, ZT)), width=0.03, where=at(UP, Z1)),
                 kit.tone(GRAPHITE, YR, YB, 0.14, 0.40, 0.12, axis=1))
    top.line("Glow", F, -YM, -2.8, ZT - TH / 2, 10.2, 0.13, along((1, 0, 0), -7.9, 2.3, *LIGHT))
    top.line("Glow", L, -XR, 5.4, ZT - TH / 2, 2.5, 0.13, along((0, -1, 0), 4.15, 6.65, *LIGHT))
    truss(c, L, -2.5, 2.3, 8.15, 8.65, Z1, P_FRAME, P_BRACE, P_STEEL)                 # the left end (L: p(-y, z), depth -x)
    truss(c, R, -2.3, 2.5, 8.15, 8.65, Z1, P_FRAME, P_BRACE, P_STEEL)                 # the right end of the long wing
    truss(c, R, -7.1, -3.3, 8.15, 8.65, Z1, P_FRAME, P_BRACE, P_STEEL)                # the right side of the return
    truss(c, F, 4.5, 8.0, -(YR + 0.15), -(YR + 0.65), Z1, P_FRAME, P_BRACE, P_STEEL)   # the end of the return
    c.add("Frame", P_FRAME, box(XR + 0.10, XR + 0.60, YM - 0.20, YM + 0.30, 0.0, Z1 + 0.01, e=0.04))
    beam = c.body("Frame", box(-8.15, 8.15, 2.05, 2.35, Z1 - 0.62, Z1 + 0.01, e=0, bottom=0.04), c.t(CAPS, 0.40, 0.75))
    beam.seat("Frame_Plates", F, -2.05, cutrect(-2.0, Z1 - 0.31, 10.0, 0.40, 0.06), P_PLATE, slots=slots_row(-2.0, Z1 - 0.31, 16, 0.56, 0.24, 0.18))
    c.add("Frame", P_FRAME, box(8.21, 8.59, -3.4, -2.2, Z1 - 0.42, Z1 + 0.01, e=0))
    hub = c.body("Hub", box(8.15, 8.72, -6.6, -1.6, ZT - 0.01, ZT + 0.44, e=0.06, top=0.04), c.t(CAPS, 0.45, 0.85))
    hub.seat("Frame_Plates", UP, ZT + 0.44, cutrect(8.435, -4.1, 0.36, 4.4, 0.05), P_PLATE, slots=[rect(8.435, -4.1 + (k - 4) * 0.5, 0.16, 0.20) for k in range(9)])
    hub.line("Glow", L, -8.15, 4.1, ZT + 0.22, 4.2, 0.13, along((0, -1, 0), 2.0, 6.2, *LIGHT))
    return c.done()


def monitor07():
    """Two displays on one tall column: the main one, and a wide bar above it."""
    def above(c, sh, hs, W, H, zc, yb):
        z2 = zc + H / 2 + 0.25 + 1.31
        P.display(c, 7, "top", z2, chin=0.36, mark=False)
        P.housing(c, z2, 2.2, (-0.85, 0.85), 0.46, vents=False)
        P.clamp(c, yb, z2)
    return P.monitor(7, "main", zc=2.70, top=7.2, house=(2.0, (-1.10, 1.20), 0.46), stand="pole", stand_kw=dict(foot=2.3, top=6.7, r=0.19), extra=above)


def wing07(key):
    return lambda: P.monitor(7, key, "-" + key, zc=2.70, house=(1.6, (-0.95, 1.05), 0.44), stand="pole", stand_kw=dict(foot=1.5))


def keyboard07():
    rows = ("h_2d5d5d5a25dddd_2ddd_2d8dd/h_2d9aaaaaaaaad7d_6d_6dddd/h_2d7aaaaaaaaaad9_16dddd/h_2d6aaaaaaaaaaad6_2ddd_2dddd/"
            "h_2daaaaaaaaaaad8_2ddd_2dddd")
    return P.keyboard(7, P.keys(rows), plate=(GRAPHITE, 0.30, 0.25), alpha=(STEEL, 0.50, 0.30), mod=(STEEL, 0.10, 0.25), rest=(0.55, (CAPS, 0.40, 0.80)))


def mouse07():
    return P.mouse(7, sx=1.05, thumbs=3, palm=(CAPS, 0.55, 0.95), buttons=(CAPS, 0.30, 0.66), thumb=(STEEL, 0.30, 0.66), belt=LIGHT)


def mat07():
    return P.mat(7, cutrect(0, 0, 9.0, 2.7, 0.22), paint=(DARK, 0.80, 0.15), edge=(VIOLET, 0.45, 0.0))


# =========================================================================== shapes the last tiers share
def hexagon(cx, cy, r, turn=0.0, squash=1.0):
    return [(cx + r * math.cos(math.radians(turn + 60 * k)), cy + squash * r * math.sin(math.radians(turn + 60 * k))) for k in range(6)]


def strip(points, w):
    """A crack along a polyline: a band of one width that ends in a point at its last vertex. Its two sides are the
    same line moved apart, so they are exactly parallel (nearly parallel walls read as z-fighting to `kit.coplanar`)."""
    (x0, y0), (x1, y1) = points[0], points[-1]
    d = math.hypot(x1 - x0, y1 - y0)
    vx, vy = -(y1 - y0) / d * w / 2, (x1 - x0) / d * w / 2
    return ccw([(x + vx, y + vy) for x, y in points[:-1]] + [points[-1]] + [(x - vx, y - vy) for x, y in points[-2::-1]])


# =========================================================================== tier 8: luxury
def desk08():
    """17.8 x 6.2 authored (11.9 x 4.1 studs). A thick walnut top with canted corners and gold inlay, on two panelled
    three-drawer pedestals with plinths, cornices and turned gold feet, a fluted panel between them, and a gallery of
    five small drawers along the back that the screens stand on. Gold only as lines, pulls and feet."""
    c = Desk(8, 5.3)
    XF, YF, YB, TH = 8.9, -3.1, 3.1, 0.42
    Z1 = ZT - TH
    ZC = Z1 - 0.30
    wal = lambda a, b: c.t(WALNUT, a, b)                                              # noqa: E731
    P_GOLD = c.t(GOLD, 0.45, 0.92)
    top = c.body("Wood_Top", chamfer(chamfer(prism(UP, cutrect(0, 0, 2 * XF, YB - YF, 0.7), Z1, ZT), width=0.06, where=at(UP, ZT)), width=0.04, where=at(UP, Z1)),
                 kit.tone(WALNUT, YF, YB, 0.50, 0.86, 0.14, axis=1))
    top.line("Trim", F, -YF, 0.0, ZT - TH / 2, 13.0, 0.11, P_GOLD)
    top.line("Trim", UP, ZT, 0.0, YF + 0.38, 14.6, 0.10, P_GOLD)
    for sx in (-1, 1):
        top.line("Trim", UP, ZT, sx * (XF - 0.45), -0.95, 0.10, 2.5, P_GOLD)
    c.add("Frame", wal(0.15, 0.45), box(-XF + 0.62, XF - 0.62, YF + 0.62, YB - 0.52, Z1 - 0.15, Z1 + 0.01, e=0))
    y0, y1 = YF + 0.60, YB - 0.50
    face = -y0
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 4.7, sx * 8.3))
        xm = (x0 + x1) / 2
        ped = c.body("Pedestals", box(x0, x1, y0, y1, 0.36, ZC + 0.01, e=0), wal(0.32, 0.68))
        c.add("Mouldings", wal(0.45, 0.80), box(x0 - 0.09, x1 + 0.09, y0 - 0.09, y1 + 0.09, ZC, Z1 - 0.13, e=0.03, bottom=0.05))
        c.add("Mouldings", wal(0.20, 0.50), box(x0 - 0.10, x1 + 0.10, y0 - 0.10, y1 + 0.10, 0.12, 0.38, e=0.03, top=0.06))
        c.add("Feet", P_GOLD, *[lathe(UP, x, y, [(0.26, 0.0), (0.30, 0.04), (0.30, 0.10), (0.20, 0.14)], sides=12)
                                for x in (x0 + 0.34, x1 - 0.34) for y in (y0 + 0.34, y1 - 0.34)])
        for zc_, h in ((3.20, 0.92), (2.19, 0.92), (1.07, 1.14)):
            ped.seat("Drawer_Fronts", F, face, cutrect(xm, zc_, 3.24, h, 0.05), wal(0.48, 0.84), depth=0.05, proud=0.04, width=0.02)
            c.add("Panels", wal(0.58, 0.92), chamfer(prism(F, cutrect(xm, zc_, 2.5, h - 0.40, 0.10), face + 0.03, face + 0.095), width=0.03, where=at(F, face + 0.095)))
            round_pull(c, xm, zc_, face + 0.055, P_GOLD, r=0.13)
        ped.seat("Back_Panels", B, y1, cutrect(-xm, 2.04, 3.1, 2.9, 0.06), wal(0.40, 0.74), depth=0.05, proud=0.03, width=0.02)
        ped.seat("Back_Panels", R if sx > 0 else L, 8.3, cutrect(sx * (y0 + y1) / 2, 2.04, 4.5, 2.9, 0.06), wal(0.40, 0.74), depth=0.05, proud=0.03, width=0.02)
    pan = c.body("Panel", box(-4.71, 4.71, YB - 1.20, YB - 0.95, 0.80, Z1 - 0.14, e=0), wal(0.22, 0.55))
    pan.seat("Panel_Flutes", F, -(YB - 1.20), cutrect(0, 2.33, 8.6, 2.5, 0.08), wal(0.40, 0.75), slots=[rect((k - 8) * 0.5, 2.33, 0.18, 2.06) for k in range(17)], sdepth=0.04)
    pan.seat("Back_Panels", B, YB - 0.95, cutrect(0, 2.33, 8.6, 2.5, 0.08), wal(0.40, 0.74), depth=0.05, proud=0.03, width=0.02)
    gal = c.body("Gallery", box(-6.5, 6.5, 0.60, 2.85, ZT - 0.01, ZT + 0.62, e=0), wal(0.34, 0.70))
    for x in (-5.2, -2.6, 0.0, 2.6, 5.2):
        gal.seat("Drawer_Fronts", F, -0.60, cutrect(x, ZT + 0.30, 2.36, 0.42, 0.04), wal(0.48, 0.84), depth=0.05, proud=0.035, width=0.02)
        round_pull(c, x, ZT + 0.30, -0.60 + 0.015, P_GOLD, r=0.10)
    gal.seat("Back_Panels", B, 2.85, cutrect(0, ZT + 0.30, 12.2, 0.40, 0.04), wal(0.40, 0.74), depth=0.05, proud=0.03, width=0.02)
    c.add("Wood_Shelf", kit.tone(WALNUT, 0.4, 3.0, 0.52, 0.88, 0.14, axis=1), box(-6.62, 6.62, 0.48, 2.95, ZT + 0.60, ZT + 0.76, e=0.08, top=0.04, bottom=0.03))
    return c.done()


GILT = (GOLD, 0.45, 0.92)


def monitor08():
    """A wide display with a gold line for a light, on a walnut neck with gold hinge caps."""
    return P.monitor(8, "main", zc=2.65, light=None, trim=GILT, house=(2.4, (-1.05, 1.15), 0.46), stand="neck",
                     stand_kw=dict(bw=3.6, bd=1.8, bright=GILT, neck=(WALNUT, 0.35, 0.75)))


def wing08(key):
    return lambda: P.monitor(8, key, "-" + key, zc=2.75, chin=0.42, light=None, trim=GILT, house=(1.05, (-1.15, 1.15), 0.40), stand="pole",
                             stand_kw=dict(foot=1.5, bright=GILT))


def keyboard08():
    rows = "d5d5d5a25dddd_2ddd_2d8dd/d9aaaaaaaaad7d_6d_6dddd/d7aaaaaaaaaah9_16dddd/d6aaaaaaaaaaad6_2ddd_2dddd/haaaaaaaaaaad8_2ddd_2dddd"

    def more(c, top, K, HW, YF, YB, HB, kb):
        top.line("Trim", K, 0.0, 0.0, kb, 1.7, 0.11, c.t(*GILT))
        P.v2.dial(c, "Knob", c.t(*GILT), K, HW - 0.45, kb, 0.0, 0.16, 0.19, n=10)
    return P.keyboard(8, P.keys(rows), light=None, dial=False, case=(WALNUT, 0.30, 0.75), plate=(CREAM, 0.45, 0.25), alpha=(WHITE, 0.90, 0.10),
                      mod=(WALNUT, 0.60, 0.25), hot=(GOLD, 0.70, 0.30), extra=more)


def mouse08():
    return P.mouse(8, sx=1.04, thumbs=3, seam=None, palm=(CREAM, 0.60, 0.98), buttons=(WHITE, 0.50, 0.88), thumb=(CREAM, 0.30, 0.66), base=(GOLD, 0.40, 0.85),
                   accent=(GOLD, 0.75, 0.30), wheel=GILT)


def mat08():
    """A leather blotter with a gold edge."""
    return P.mat(8, cutrect(0, 0, 9.0, 2.6, 0.10), paint=(COAT, 0.40, 0.15), edge=(GOLD, 0.55, 0.0))


# =========================================================================== tier 9: cyber
def desk09():
    """19.2 x 6.6 authored (12.8 x 4.4 studs). A dark metal top drawn in straight cuts, with a notch for the user and
    light lines in its front faces; two hexagonal ring legs lit from inside on lit feet, a hexagonal spine between
    them, vent plates in the top, and a raised console with a slanted lit face that the screens stand on."""
    c = Desk(9, 5.2)
    TH = 0.30
    Z1 = ZT - TH
    P_FRAME, P_DARK, P_PLATE = c.t(CAPS, 0.50, 0.92), c.t(STEEL, 0.14, 0.42), c.t(STEEL, 0.12, 0.40)
    outline = [(-8.2, -3.3), (-2.2, -3.3), (-1.5, -2.6), (1.5, -2.6), (2.2, -3.3), (8.2, -3.3), (9.6, -0.6), (8.6, 3.3), (-8.6, 3.3), (-9.6, -0.6)]
    top = c.body("Top", chamfer(chamfer(prism(UP, outline, Z1, ZT), width=0.05, where=at(UP, ZT)), width=0.03, where=at(UP, Z1)),
                 kit.tone(GRAPHITE, -3.3, 3.3, 0.14, 0.42, 0.12, axis=1))
    for sx in (-1, 1):
        top.line("Glow", F, 3.3, sx * 5.2, ZT - TH / 2, 5.0, 0.13, along((sx, 0, 0), 2.7, 7.7, LIGHT[1], LIGHT[0]))
        top.seat("Top_Plates", UP, ZT, cutrect(sx * 7.75, 2.3, 1.2, 1.0, 0.15), P_PLATE, slots=slots_row(sx * 7.75, 2.3, 3, 0.32, 0.14, 0.60))
    top.line("Glow", F, 2.6, 0.0, ZT - TH / 2, 2.4, 0.13, along((1, 0, 0), -4.0, 1.2, *LIGHT))
    rh = (Z1 + 0.01 - 0.28) / 2 / math.cos(math.radians(30))
    zc = 0.28 + rh * math.cos(math.radians(30))
    for sx in (-1, 1):
        d0, d1 = sorted((sx * 7.2, sx * 7.8))
        c.add("Frame", P_FRAME, chamfer(ring(R, hexagon(0, zc, rh), hexagon(0, zc, rh - 0.46), d0, d1), width=0.04))
        c.add("Glow", along((0, 0, 1), 0.3, Z1, *LIGHT), ring(R, hexagon(0, zc, rh - 0.44), hexagon(0, zc, rh - 0.55), d0 + 0.2, d1 - 0.2))
        foot = c.body("Feet", box(d0 - 0.12, d1 + 0.12, -1.75, 1.75, 0.0, 0.30, e=0.04, top=0.05), P_DARK)
        foot.line("Glow", R if sx > 0 else L, 7.92, 0.0, 0.15, 2.6, 0.12, along((0, 1, 0), -1.3, 1.3, *LIGHT))
    c.add("Frame", c.t(CAPS, 0.40, 0.75), prism(R, hexagon(0.0, Z1 + 0.03 - 0.36 * math.cos(math.radians(30)), 0.36), -7.22, 7.22))
    con = c.body("Console", profile(R, [(0.70, ZT - 0.01), (3.15, ZT - 0.01), (3.15, ZT + 0.55), (1.15, ZT + 0.55)], -6.9, 6.9, 0.04), c.t(CAPS, 0.45, 0.85))
    run = math.hypot(0.45, 0.56)
    S = P.Frame((0, 0.925, ZT + 0.27), (0, -0.56 / run, 0.45 / run), up=(0, 0.45 / run, 0.56 / run))          # the console's slanted face
    con.line("Glow", S, 0.0, 0.0, 0.0, 10.0, 0.13, along((1, 0, 0), -5.0, 5.0, *LIGHT))
    con.seat("Frame_Plates", B, 3.15, cutrect(0, ZT + 0.27, 8.0, 0.30, 0.05), P_PLATE, slots=slots_row(0, ZT + 0.27, 12, 0.60, 0.30, 0.14))
    return c.done()


LOOK9 = dict(corner=0.26, shell=(CAPS, 0.30, 0.70))


def fins9(c, W, zc):
    """Two angular ears on a display's sides."""
    for sx in (-1, 1):
        x = sx * W / 2
        c.add("Fins", c.t(STEEL, 0.20, 0.55), prism(F, ccw([(x - sx * 0.03, zc - 0.55), (x + sx * 0.20, zc - 0.30), (x + sx * 0.20, zc + 0.30), (x - sx * 0.03, zc + 0.55)]), -0.14, 0.16))


def stand_blade(c, yb, zcs, ztop, foot=0.78):
    """A stand for a futuristic display: a tapering blade behind it on a hexagonal foot with a light in it."""
    for z in zcs:
        c.add("Stand_Metal", c.t(STEEL, 0.35, 0.75), box(-0.26, 0.26, yb - 0.04, yb + 0.24, z - 0.22, z + 0.22, e=0.03))
    c.add("Stand", c.t(CAPS, 0.50, 0.92), profile(R, [(yb + 0.08, 0.14), (yb + 0.86, 0.14), (yb + 0.50, ztop), (yb + 0.08, ztop)], -0.15, 0.15, 0.035))   # its front edge upright
    base = c.body("Base", chamfer(prism(UP, hexagon(0, yb + 0.30, foot, 0, 0.85), 0.0, 0.17), width=0.035, where=at(UP, 0.17)), c.t(CAPS, 0.55, 0.95))
    base.line("Glow", UP, 0.17, 0.0, yb - 0.12, 0.70, 0.13, along((1, 0, 0), -0.35, 0.35, *LIGHT))


def monitor09():
    """Two cut-cornered displays on one blade: the main one and a wide bar above it."""
    H2 = 1.55 + 0.36 + 0.09 + 0.32

    def more(c, sh, hs, W, H, zc, yb):
        z2 = zc + H / 2 + 0.20 + H2 / 2
        P.display(c, 9, "top", z2, chin=0.36, mark=False, **LOOK9)
        P.housing(c, z2, 2.4, (-0.62, 0.62), 0.44, vents=False)
        fins9(c, W, zc)
        stand_blade(c, yb, (zc, z2), z2 + 0.75)
    return P.monitor(9, "main", zc=2.45, top=7.3, house=(2.4, (-1.05, 1.15), 0.44), stand=None, extra=more, **LOOK9)


def wing09(key):
    def more(c, sh, hs, W, H, zc, yb):
        fins9(c, W, zc)
        stand_blade(c, yb, (zc,), zc + 1.0)
    return lambda: P.monitor(9, key, "-" + key, zc=2.60, chin=0.42, house=(1.0, (-1.2, 1.2), 0.40), stand=None, extra=more, **LOOK9)


def underglow(c, HW, YF, YB):
    c.add("Glow", along((1, 0, 0), -HW, HW, *LIGHT), ring(UP, rect(0, 0, 2 * HW + 0.16, YB - YF + 0.16), rect(0, 0, 2 * HW - 0.04, YB - YF - 0.04), 0.0, 0.04))


MACRO = "h_2d5d5d5a25dddd_2ddd_2d8dd/h_2d9aaaaaaaaad7d_6d_6dddd/h_2d7hhhaaaaaaad9_16dddd/h_2d6ahaaaaaaaaad6_2ddd_2dddd/h_2daaaaaaaaaaad8_2ddd_2dddd"


def keyboard09():
    def more(c, top, K, HW, YF, YB, HB, kb):
        for sx in (-1, 1):
            pts = [(sx * (HW - 0.03), YF + 0.25), (sx * (HW + 0.24), YF + 0.62), (sx * (HW + 0.24), YB - 0.62), (sx * (HW - 0.03), YB - 0.25)]
            c.add("Fins", c.t(STEEL, 0.20, 0.55), chamfer(prism(UP, ccw(pts), 0.05, 0.21), width=0.03, where=at(UP, 0.21)))
        underglow(c, HW, YF, YB)
    return P.keyboard(9, P.keys(MACRO), corner=0.13, plate=(GRAPHITE, 0.30, 0.25), alpha=(STEEL, 0.42, 0.30), mod=(STEEL, 0.10, 0.25), hot=(COAT, 0.70, 0.30), extra=more)


def mouse09():
    def skid(c, dims, Z0):
        pts = [(-0.52, -1.00), (0.52, -1.00), (0.80, -0.15), (0.52, 0.98), (-0.52, 0.98), (-0.80, -0.15)]
        c.add("Skid", c.t(STEEL, 0.15, 0.50), chamfer(prism(UP, pts, 0.0, 0.06), width=0.02, where=at(UP, 0.06)))
    return P.mouse(9, sx=1.05, thumbs=3, glide=False, palm=(CAPS, 0.55, 0.95), buttons=(STEEL, 0.16, 0.45), thumb=(COAT, 0.45, 0.85), accent=(COAT, 0.75, 0.30),
                   belt=LIGHT, extra=skid)


def mat09():
    return P.mat(9, [(-5.2, -1.4), (5.2, -1.4), (5.8, 0.0), (5.2, 1.4), (-5.2, 1.4), (-5.8, 0.0)], paint=(BLACK, 0.35, 0.10), light=LIGHT)


# =========================================================================== tier 10: inferno
def desk10():
    """20.6 x 7.0 authored (13.7 x 4.7 studs). A slab of obsidian knapped to a jagged outline, cracked with lava; it
    lies on two clusters of basalt columns rising from rock plinths, with broken stubs and spires that hold molten
    cores, a beam with a lava line between them, a raised altar for the screens and a crest of shards behind it."""
    c = Desk(10, 6.4)
    TH = 0.46
    Z1 = ZT - TH
    ob = lambda a, b: c.t(INDIGO, a, b)                                              # noqa: E731
    lava = lambda axis, lo, hi: along(axis, lo, hi, *LIGHT)                          # noqa: E731
    outline = [(-9.2, -3.1), (-6.0, -3.5), (-2.6, -3.2), (-1.6, -2.5), (1.4, -2.5), (2.6, -3.3), (6.4, -3.5), (9.4, -2.9), (10.3, -0.8), (9.6, 1.6), (10.0, 3.2),
               (6.5, 3.5), (-6.0, 3.5), (-9.9, 3.3), (-9.5, 1.2), (-10.3, -1.0)]
    top = c.body("Top", chamfer(chamfer(prism(UP, outline, Z1, ZT), width=0.06, where=at(UP, ZT)), width=0.24, where=at(UP, Z1)),
                 kit.tone(INDIGO, -3.5, 3.5, 0.30, 0.80, 0.12, axis=1))
    cracks = (([(-9.6, -0.6), (-8.7, -0.25), (-8.2, 0.55), (-7.3, 0.9)], 0.22),
              ([(9.7, 0.1), (8.9, -0.5), (8.3, -0.3), (7.4, -1.1), (6.4, -1.25)], 0.22),
              ([(-7.6, -3.0), (-7.2, -2.2), (-6.4, -1.9), (-6.1, -1.0)], 0.20))
    for pts, w in cracks:
        poly = strip(pts, w)
        xs = [p[0] for p in poly]
        top.pocket(UP, ZT, poly, depth=0.06)
        c.add("Glow", lava((1, 0, 0), min(xs), max(xs)), prism(UP, poly, ZT - 0.08, ZT - 0.022))
    alt = c.body("Altar", chamfer(prism(UP, [(-6.3, 0.75), (6.2, 0.75), (6.9, 1.6), (6.6, 3.1), (-6.7, 3.1), (-7.0, 1.7)], ZT - 0.01, ZT + 0.50), width=0.05, where=at(UP, ZT + 0.50)),
                 ob(0.35, 0.80))
    alt.line("Glow", F, -0.75, 0.0, ZT + 0.25, 10.0, 0.13, lava((1, 0, 0), -5.0, 5.0))
    crest = ((-6.0, 1.0, 0.30, -0.15), (-4.6, 0.6, 0.24, 0.10), (-3.1, 1.25, 0.30, -0.10), (-1.5, 0.7, 0.26, 0.12), (0.1, 1.4, 0.30, 0.05), (1.7, 0.75, 0.26, -0.12),
             (3.2, 1.15, 0.30, 0.14), (4.7, 0.65, 0.24, -0.08), (6.0, 0.95, 0.29, 0.16))
    for k, (x, h, r, lx) in enumerate(crest):
        c.add("Shards", ob(0.25, 0.70), P.spike(x, 3.13, ZT - 0.10 - 0.02 * k, ZT + 0.5 + h, r, lean=(lx, 0.22), sides=5, tip=0.16, turn=17 * k))
    beam = c.body("Frame", box(-7.0, 7.0, 1.5, 2.1, Z1 - 0.95, Z1 + 0.02, e=0, bottom=0.05), ob(0.20, 0.60))
    beam.line("Glow", F, -1.5, 0.0, Z1 - 0.47, 10.4, 0.13, lava((1, 0, 0), -5.2, 5.2))

    plinth = [(-1.9, -2.9), (0.6, -3.3), (1.9, -2.2), (2.2, 0.6), (2.1, 3.2), (0.2, 3.7), (-1.3, 2.6), (-2.1, 1.0), (-2.0, -1.4)]
    cols = [(0.0, 0.3, 0.80, 5), (-0.9, -0.7, 0.62, 17), (0.75, -0.9, 0.58, 29), (-0.7, 1.3, 0.66, 41), (0.8, 1.5, 0.60, 11), (0.1, -1.9, 0.50, 23)]
    # broken stubs and the spires that pass through the slab: (dx, y, radius, turn, top, molten core)
    free = [(1.55, 0.4, 0.46, 9, 2.4, True), (-1.6, 0.1, 0.42, 33, 1.5, False), (0.5, -2.85, 0.40, 47, 1.0, True),
            (1.3, 2.9, 0.62, 13, ZT + 1.75, True), (0.35, 3.0, 0.45, 37, ZT + 0.95, True)]
    seams = {1: (1.9, 1.6), 2: (2.5, 1.3), 5: (1.5, 1.9)}             # column: (the seam's middle height, its length)
    for sx in (-1, 1):
        cx, k = sx * 7.9, 0
        c.add("Plinths", ob(0.15, 0.50), chamfer(prism(UP, ccw([(cx + sx * dx, y) for dx, y in plinth]), 0.0, 0.24), width=0.06, where=at(UP, 0.24)))
        for dx, y, r, turn in cols:
            x, t = cx + sx * dx, turn + sx * 4
            col = c.body("Columns", prism(UP, hexagon(x, y, r, t), 0.03 + 0.02 * k, Z1 + 0.05 + 0.03 * k), ob(0.22 + 0.04 * (k % 3), 0.62 + 0.05 * (k % 3)))
            if k in seams:                      # a molten seam down the face that looks most to the front
                zs, ls = seams[k]
                a = math.radians(min((t + 30 + 60 * j for j in range(6)), key=lambda a: abs((a - 270 + 180) % 360 - 180)))
                d = r * math.cos(math.radians(30))
                fr = P.Frame((x + d * math.cos(a), y + d * math.sin(a), zs), (math.cos(a), math.sin(a), 0), up=(0, 0, 1))
                col.line("Glow", fr, 0.0, 0.0, 0.0, 0.13, ls, lava((0, 0, 1), zs - ls / 2, zs + ls / 2))
            k += 1
        for dx, y, r, turn, zt, core in free:
            x = cx + sx * dx
            zt = zt if sx > 0 else (zt * 0.8 if zt < ZT else zt - 0.4)
            col = c.body("Columns", chamfer(prism(UP, hexagon(x, y, r, turn + sx * 4), 0.03 + 0.02 * k, zt), width=0.04, where=at(UP, zt)), ob(0.22 + 0.04 * (k % 3), 0.62 + 0.05 * (k % 3)))
            if core:
                inner = hexagon(x, y, r - 0.15, turn + sx * 4)
                col.pocket(UP, zt, inner, depth=0.07)
                c.add("Glow", lava((0, 1, 0), y - r, y + r), prism(UP, inner, zt - 0.09, zt - 0.03))
            k += 1
    return c.done()


LOOK10 = dict(corner=0.24, shell=(INDIGO, 0.30, 0.75))
OBSIDIAN = (INDIGO, 0.20, 0.60)


def horns(c, W, ztop, sides=(1, -1), h=0.8):
    """Shards rising from a display's top corners."""
    for sx in sides:
        c.add("Horns", c.t(INDIGO, 0.25, 0.70), P.spike(sx * (W / 2 - 0.45), 0.0, ztop - 0.20, ztop + h, 0.17, lean=(sx * 0.30, 0.0), sides=5, tip=0.18, turn=90),
              P.spike(sx * (W / 2 - 0.95), 0.0, ztop - 0.17, ztop + h * 0.5, 0.14, lean=(sx * 0.10, 0.0), sides=5, tip=0.22, turn=90))


def stand_spire(c, yb, zcs, ztop):
    """A stand for a volcanic display: a leaning obsidian shard behind it on a jagged foot with a lava line."""
    for z in zcs:
        c.add("Stand_Metal", c.t(STEEL, 0.25, 0.60), box(-0.26, 0.26, yb - 0.04, yb + 0.28, z - 0.22, z + 0.22, e=0.03))
    r, tip, k = 0.54, 0.42, math.cos(math.radians(30))                      # leaning so that its front face stays upright
    c.add("Stand", c.t(INDIGO, 0.25, 0.70), P.spike(0, yb + 0.06 + r * k, 0.10, ztop, r, lean=(0, -r * (1 - tip) * k), sides=6, tip=tip))
    foot = [(-0.95, yb - 0.38), (0.15, yb - 0.52), (1.0, yb - 0.22), (0.82, yb + 0.80), (-0.1, yb + 1.08), (-0.9, yb + 0.72)]
    base = c.body("Base", chamfer(prism(UP, foot, 0.0, 0.18), width=0.04, where=at(UP, 0.18)), c.t(*OBSIDIAN))
    base.line("Glow", UP, 0.18, 0.0, yb - 0.16, 0.80, 0.13, along((1, 0, 0), -0.4, 0.4, *LIGHT))


def monitor10():
    """Two horned displays on one obsidian shard: the main one and a crown bar above it."""
    H2 = 1.50 + 0.36 + 0.09 + 0.32

    def more(c, sh, hs, W, H, zc, yb):
        z2 = zc + H / 2 + 0.20 + H2 / 2
        P.display(c, 10, "top", z2, chin=0.36, mark=False, **LOOK10)
        P.housing(c, z2, 2.2, (-0.62, 0.62), 0.46, paint=OBSIDIAN, vents=False)
        horns(c, W, z2 + H2 / 2, h=0.85)
        stand_spire(c, yb, (zc, z2), z2 + 0.8)
    return P.monitor(10, "main", zc=2.62, top=8.0, house=(2.2, (-1.2, 1.3), 0.46), house_paint=OBSIDIAN, stand=None, extra=more, **LOOK10)


def wing10(key):
    side = -1 if key == "l" else 1

    def more(c, sh, hs, W, H, zc, yb):
        horns(c, W, zc + H / 2, sides=(side,), h=0.7)
        stand_spire(c, yb, (zc,), zc + 1.1)
    return lambda: P.monitor(10, key, "-" + key, zc=2.75, chin=0.42, house=(1.1, (-1.3, 1.3), 0.40), house_paint=OBSIDIAN, stand=None, extra=more, **LOOK10)


def keyboard10():
    def more(c, top, K, HW, YF, YB, HB, kb):
        for sx in (-1, 1):
            pts = [(sx * (HW - 0.03), YF + 0.20), (sx * (HW + 0.30), YB - 0.55), (sx * (HW + 0.34), YB - 0.30), (sx * (HW - 0.03), YB - 0.15)]
            c.add("Fins", c.t(*OBSIDIAN), chamfer(prism(UP, ccw(pts), 0.05, 0.21), width=0.02, where=at(UP, 0.21)))
            for k, (x, h) in enumerate(((1.2, 0.30), (1.7, 0.44), (2.2, 0.26))):
                c.add("Shards", c.t(INDIGO, 0.30, 0.80), P.spike(sx * x, YB - 0.14, HB - 0.26 - 0.02 * k, HB + h, 0.11, lean=(sx * 0.05, 0.14), sides=5, tip=0.2, turn=31 * k))
        underglow(c, HW, YF, YB)
    return P.keyboard(10, P.keys(MACRO), corner=0.13, case=(INDIGO, 0.25, 0.75), plate=(BLACK, 0.40, 0.25), alpha=(STEEL, 0.30, 0.30), mod=(STEEL, 0.08, 0.25),
                      hot=(RED, 0.60, 0.35), extra=more)


def mouse10():
    def skid(c, dims, Z0):
        pts = [(-0.42, -1.02), (0.30, -1.08), (0.74, -0.45), (0.62, 0.25), (0.80, 0.70), (0.30, 1.04), (-0.38, 0.98), (-0.80, 0.40), (-0.66, -0.30)]
        c.add("Skid", c.t(*OBSIDIAN), chamfer(prism(UP, pts, 0.0, 0.06), width=0.02, where=at(UP, 0.06)))
    return P.mouse(10, sx=1.06, sy=1.02, thumbs=3, glide=False, palm=(INDIGO, 0.45, 0.95), buttons=(INDIGO, 0.25, 0.70), thumb=(RED, 0.35, 0.80),
                   accent=(RED, 0.60, 0.35), belt=LIGHT, extra=skid)


def mat10():
    pts = [(-5.4, -1.35), (-2.0, -1.45), (1.0, -1.30), (5.0, -1.45), (5.7, -0.3), (5.2, 1.35), (1.5, 1.25), (-2.5, 1.40), (-5.1, 1.30), (-5.8, 0.2)]
    return P.mat(10, pts, paint=(BLACK, 0.30, 0.10), light=LIGHT)


# =========================================================================== the collection
TIERS = {
    1: {"desk": desk01, "monitor": monitor01, "keyboard": keyboard01, "mouse": mouse01, "mat": mat01},
    2: {"desk": desk02, "monitor": monitor02, "keyboard": keyboard02, "mouse": mouse02, "mat": mat02},
    3: {"desk": desk03, "monitor": monitor03, "keyboard": keyboard03, "mouse": mouse03, "mat": mat03},
    5: {"desk": desk05, "monitor": monitor05, "monitor-b": monitor05b, "keyboard": keyboard05, "mouse": mouse05, "mat": mat05},
    6: {"desk": desk06, "monitor": monitor06, "monitor-l": wing06("l"), "monitor-r": wing06("r"), "keyboard": keyboard06, "mouse": mouse06, "mat": mat06},
    7: {"desk": desk07, "monitor": monitor07, "monitor-l": wing07("l"), "monitor-r": wing07("r"), "keyboard": keyboard07, "mouse": mouse07, "mat": mat07},
    8: {"desk": desk08, "monitor": monitor08, "monitor-l": wing08("l"), "monitor-r": wing08("r"), "keyboard": keyboard08, "mouse": mouse08, "mat": mat08},
    9: {"desk": desk09, "monitor": monitor09, "monitor-l": wing09("l"), "monitor-r": wing09("r"), "keyboard": keyboard09, "mouse": mouse09, "mat": mat09},
    10: {"desk": desk10, "monitor": monitor10, "monitor-l": wing10("l"), "monitor-r": wing10("r"), "keyboard": keyboard10, "mouse": mouse10, "mat": mat10},
}
# where each asset stands on its desk: (x, y, z) in studs from the desk's origin, and a turn about Z in degrees
PLACE = {
    1: {"desk": ((0, 0, 0), 0), "monitor": ((-0.30, 0.30, TOP), 0), "keyboard": ((-0.45, -0.80, TOP), 0), "mat": ((1.80, -0.75, TOP), 0),
        "mouse": ((1.80, -0.75, ON_MAT), -6)},
    2: {"desk": ((0, 0, 0), 0), "monitor": ((-0.90, 0.55, TOP), 0), "keyboard": ((-0.90, -0.75, TOP), 0), "mat": ((1.30, -0.75, TOP), 0),
        "mouse": ((1.30, -0.75, ON_MAT), -6)},
    3: {"desk": ((0, 0, 0), 0), "monitor": ((0.0, 0.40, TOP), 0), "mat": ((0.0, -0.70, TOP), 0), "keyboard": ((-0.90, -0.72, ON_MAT), 0),
        "mouse": ((1.90, -0.72, ON_MAT), -8)},
    5: {"desk": ((0, 0, 0), 0), "monitor": ((-1.00, 0.92, TOP + 0.80 * SCALE), 0), "monitor-b": ((2.80, 0.77, TOP + 0.80 * SCALE), -22),
        "mat": ((0.0, -0.62, TOP), 0), "keyboard": ((-0.90, -0.40, ON_MAT), 0), "mouse": ((2.20, -0.55, ON_MAT), -8)},
    6: {"desk": ((0, 0, 0), 0), "monitor": ((0.0, 0.85, TOP + 1.26 * SCALE), 0), "monitor-l": ((-3.15, 0.75, TOP + 1.26 * SCALE), 18),
        "monitor-r": ((3.15, 0.75, TOP + 1.26 * SCALE), -18), "mat": ((0.0, -0.80, TOP), 0), "keyboard": ((-0.60, -0.80, ON_MAT), 0),
        "mouse": ((2.35, -0.78, ON_MAT), -8)},
    7: {"desk": ((0, 0, 0), 0), "monitor": ((-1.45, 0.58, TOP), 0), "monitor-l": ((-5.00, 0.35, TOP), 28), "monitor-r": ((2.10, 0.35, TOP), -28),
        "mat": ((-1.55, -0.74, TOP), 0), "keyboard": ((-1.90, -0.525, ON_MAT), 0), "mouse": ((1.00, -0.65, ON_MAT), -8)},
    8: {"desk": ((0, 0, 0), 0), "monitor": ((0.0, 0.85, TOP + 0.76 * SCALE), 0), "monitor-l": ((-3.42, 0.75, TOP + 0.76 * SCALE), 18),
        "monitor-r": ((3.42, 0.75, TOP + 0.76 * SCALE), -18), "mat": ((0.0, -0.80, TOP), 0), "keyboard": ((-0.75, -0.80, ON_MAT), 0),
        "mouse": ((2.35, -0.80, ON_MAT), -8)},
    9: {"desk": ((0, 0, 0), 0), "monitor": ((0.0, 0.80, TOP + 0.55 * SCALE), 0), "monitor-l": ((-3.75, 0.85, TOP + 0.55 * SCALE), 20),
        "monitor-r": ((3.75, 0.85, TOP + 0.55 * SCALE), -20), "mat": ((0.0, -0.62, TOP), 0), "keyboard": ((-0.90, -0.62, ON_MAT), 0),
        "mouse": ((2.50, -0.64, ON_MAT), -8)},
    10: {"desk": ((0, 0, 0), 0), "monitor": ((0.0, 0.72, TOP + 0.50 * SCALE), 0), "monitor-l": ((-3.42, 0.70, TOP + 0.50 * SCALE), 20),
         "monitor-r": ((3.42, 0.70, TOP + 0.50 * SCALE), -20), "mat": ((0.0, -0.55, TOP), 0), "keyboard": ((-0.90, -0.55, ON_MAT), 0),
         "mouse": ((2.55, -0.55, ON_MAT), -8)},
    4: {key: v4.SETUP[k] for key, k in (("desk", "desk"), ("monitor", "monitor"), ("monitor-b", "side"), ("keyboard", "keyboard"), ("mouse", "mouse"))},
}
NAMES = {"desk": "desk", "monitor": "monitor", "keyboard": "keyboard", "mouse": "mouse", "mat": "mousemat"}
ORDER = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10)
GRID = {t: (((k % 5) - 2) * 17.0, -(k // 5) * 15.0) for k, t in enumerate(ORDER)}        # the lineup: two rows of five, studs


def slug(tier, key):
    if tier == 4:
        return v4.SLUGS[{"monitor-b": "side"}.get(key, key)]
    kind, _, more = key.partition("-")
    return f"{NAMES[kind]}-tier-{tier:02d}" + (f"-{more}" if more else "")


def slugs(tier):
    return [slug(tier, key) for key in PLACE[tier]]


def _build(thing, tier, scale=SCALE):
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
    return {thing.a.slug: _build(thing, tier)}


def build_tier(tier):
    out = {}
    for key in TIERS[tier]:
        out.update(build(tier, key))
    return out


def build_all():
    out = {}
    for tier in TIERS:
        out.update(build_tier(tier))
    return out


def stand(tier, origin=(0.0, 0.0, 0.0)):
    """Stand a tier's assets as its setup, the desk's origin at `origin`."""
    for key, (pos, turn) in PLACE[tier].items():
        if f"JamNova_{slug(tier, key)}" in bpy.data.collections:
            common.place(slug(tier, key), tuple(p + o for p, o in zip(pos, origin)), turn)
    bpy.context.view_layer.update()


def lineup():
    """All ten setups at their true relative sizes, two rows of five."""
    for tier in ORDER:
        if tier in PLACE:
            stand(tier, GRID[tier] + (0.0,))


def apart(tier, gap=1.2):
    """A tier's assets side by side on the floor, each at its own origin height."""
    x = 0.0
    for key in PLACE[tier]:
        if f"JamNova_{slug(tier, key)}" in bpy.data.collections:
            common.place(slug(tier, key), (x, 0.0, 0.0))
            x += gap + 3.0


def export_all():
    return [common.export_raw(slug(tier, key)) for tier in TIERS for key in TIERS[tier]]
