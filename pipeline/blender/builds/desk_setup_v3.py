"""Desk setup, third version (C41): the desk, two monitors, the keyboard and the mouse of the Desk V2
set, drawn again in the approved hard-surface grammar of the PC benchmark and the cameras.

The originals (`desk_set.py`, slugs `gaming-desk`, `monitor`, `keyboard`, `mouse`) are not touched; these
are new assets beside them. No PC, no chair.

    gaming-desk-v3    plank top between bolted end rails, a dark carcass with three drawer fronts and
                      bar pulls, trestle side frames with a raked front, a riser shelf for the monitors
    monitor-v3        the main display: a thick shell, a seated bezel, a drawn dashboard, a hinged neck
    monitor-side-v3   an upright second display on a column, showing a message feed
    keyboard-v3       a wedge tub under a metal top plate, 58 tall separate caps, a dial, a light line
    mouse-v3          a dark chassis under a palm shell and two button plates, wheel, lit seam

What is kept from the originals: the warm plank top on a dark frame, drawer fronts with pale chunky
pulls, the light line under the lip, the mat, the footrest bar and slotted back panel; the monitor's
dashboard (a ring gauge and bars), its lit chin and cut-corner base; the keyboard's pale alphas with
darker modifiers and two accent keys and its knob; the mouse's lit seam between palm and buttons.

The grammar is the benchmark's (`gaming_pc_hs_v3.py`), through the cameras' helpers (`camera_tiers.py`,
`camera_tiers_v2.py`), all imported read-only:

- structure is angular (sharp blocks, narrow folded chamfers), function is round (pulls, dials, hinge,
  column, wheel); the mouse is the one curved body, shaded smooth with hard lines where parts meet;
- parts sit in the form: drawer fronts, bezels, badges and vents are plates in pockets with a seam;
  slots are sunk into one-piece plates; light lines lie in grooves;
- colour as value steps of one atlas (`desk_setup_v3_atlas.py`): charcoal and graphite, warm oak,
  pale metal and cream, one violet accent, one light line per asset.

Authored at the PC's size and built at its SCALE; the user's side (the front) is -Y, as in the
original set. Each asset stands on z = 0.

    import desk_setup_v3 as ds; ds.build_all()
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
from desk_set_common import (ALU, CAPS, DARK, RUBBER, STEEL, Frame, UP, along, at,  # noqa: E402
                             chamfer, cut, cutrect, kit, lathe, ngon, prism, rect, ring)
import gaming_pc_hs_v3 as bench  # noqa: E402  (read only)
import pc_tiers_v2 as tiers      # noqa: E402  (read only)
import camera_tiers as v1        # noqa: E402  (helpers only)
import camera_tiers_v2 as v2     # noqa: E402  (helpers only)

SCALE, EDGE = bench.SCALE, bench.EDGE
F, B, R, L = v1.FA, v1.FF, v1.FX, v1.FK         # front p(x, z) to -Y; back p(-x, z); right p(y, z); left p(-y, z)
box, knob, disc, rod, badge = v1.box, v1.knob, v1.disc, v1.rod, v1.badge
Thing = v1.Thing

# --------------------------------------------------------------------------- colour
ATLAS = os.path.join(common.ROOT, "assets", "textures", "desk-setup-v3", "desk-setup-v3-atlas.png")
GLASS, WHITE, CREAM, TAN, RED, COAT, BLACK, GRAPHITE = (5, 2), (1, 2), (6, 2), (1, 1), (6, 1), (7, 1), (5, 1), (6, 3)
VIOLET, INDIGO = (0, 2), (0, 3)                 # the two cells this set repaints (desk_setup_v3_atlas.py)
LIGHT = (0.22, 0.82)                            # the stretch of the spectrum the set's light lines use

SLUGS = {"desk": "gaming-desk-v3", "monitor": "monitor-v3", "side": "monitor-side-v3", "keyboard": "keyboard-v3", "mouse": "mouse-v3"}


def skin():
    mat = bpy.data.materials.get("JamNova_DeskSetupV3")
    if mat is None:
        mat = kit.atlas_material("JamNova_DeskSetupV3", bpy.data.images.load(ATLAS, check_existing=True))
    return mat


# --------------------------------------------------------------------------- shapes
def ccw(pts):
    area = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1]))
    return pts if area > 0 else pts[::-1]


def pin(p0, p1, r, sides=12, lip=0.025):
    """A round bar between two points with both ends eased."""
    a, b = Vector(p0), Vector(p1)
    n = (b - a).normalized()
    up = (0, 0, 1) if abs(n.z) < 0.9 else (1, 0, 0)
    fr = Frame(tuple(a), tuple(n), up=up)
    length = (b - a).length
    return lathe(fr, 0, 0, [(r - lip, 0.0), (r, lip), (r, length - lip), (r - lip, length)], sides=sides)


def profile(fr, outline, d0, d1, e=EDGE):
    """A side profile extruded across the asset, every edge folded by e."""
    bm = prism(fr, ccw(list(outline)), d0, d1)
    return chamfer(bm, width=e) if e else bm


def arc(cx, cy, r0, r1, a0, a1, step=18.0):
    """Pieces of a flat ring from angle a0 to a1 (degrees, counter-clockwise), none wider than 90 degrees."""
    out, a = [], a0
    while a < a1 - 1e-6:
        b = min(a + 90.0, a1)
        n = max(2, round((b - a) / step))
        angles = [math.radians(a + (b - a) * k / n) for k in range(n + 1)]
        out.append([(cx + r1 * math.cos(t), cy + r1 * math.sin(t)) for t in angles]
                   + [(cx + r0 * math.cos(t), cy + r0 * math.sin(t)) for t in reversed(angles)])
        a = b
    return out


def slots_row(cx, cz, n, pitch, length, height):
    return [bench.slanted(cx + pitch * (k - (n - 1) / 2), cz, length, height) for k in range(n)]


# --------------------------------------------------------------------------- desk
def desk():
    """13.9 x 5.9 x 5.3 authored (9.2 x 3.9 x 3.55 studs; the top at 2.95 as the original's)."""
    c = Thing(SLUGS["desk"], "DESKv3", 5.45)
    ZT, YF, YB, XF = 4.425, -2.90, 2.90, 6.25
    P_FRAME, P_CARC = c.t(CAPS, 0.50, 0.92), c.t(GRAPHITE, 0.10, 0.40)
    P_PLATE, P_STEEL, P_ALU = c.t(STEEL, 0.12, 0.40), c.t(STEEL, 0.40, 0.80), c.t(ALU, 0.50, 0.92)
    wood = lambda k: kit.tone(TAN, YF, YB, 0.50 + k, 0.84 + k, 0.14, axis=1)    # noqa: E731

    # ---- the top: three planks with open joints, between two bolted end rails
    for k, (y0, y1) in enumerate(((YF, -0.99), (-0.93, 0.93), (0.99, YB))):
        c.add("Wood_Top", wood((0.0, 0.06, -0.03)[k]), box(-XF - 0.02, XF + 0.02, y0, y1, 4.02, ZT, e=0, top=0.05))
    for sx in (-1, 1):
        x0, x1 = sorted((sx * XF, sx * (XF + 0.68)))
        c.add("Frame", P_FRAME, box(x0, x1, YF - 0.06, YB + 0.06, 3.78, ZT + 0.035, e=0.04, top=0.04, bottom=0.04))
        c.add("Bolts", P_STEEL, *[knob(UP, sx * (XF + 0.34), y, ZT + 0.035, 0.11, 0.05, sides=6) for y in (-2.1, 2.1)])

    # ---- the carcass: a light line under the lip, three drawer fronts, bar pulls
    carc = c.body("Carcass", box(-XF, XF, YF + 0.12, YB - 0.12, 2.75, 4.03, e=0, bottom=0.05), P_CARC)
    face = -(YF + 0.12)
    carc.line("Glow", F, face, 0.0, 3.885, 12.0, 0.13, along((1, 0, 0), -6.0, 6.0, *LIGHT))
    for x in (-4.1, 0.0, 4.1):
        carc.seat("Drawer_Fronts", F, face, cutrect(x, 3.28, 3.8, 0.80, 0.07), c.t(TAN, 0.50, 0.80), depth=0.05, proud=0.04, width=0.02)
        yb = -(face + 0.04 + 0.25)
        c.add("Pulls", P_ALU, pin((x - 0.95, yb, 3.28), (x + 0.95, yb, 3.28), 0.105))
        for o in (-0.62, 0.62):
            c.add("Pulls", P_ALU, rod((x + o, -face - 0.02, 3.28), (x + o, yb, 3.28), 0.07, sides=10))
            c.add("Bolts", P_STEEL, disc(F, x + o, 3.28, face + 0.02, face + 0.075, 0.13, 12))
    carc.seat("Back_Panel", B, YB - 0.12, cutrect(0, 3.39, 11.6, 0.90, 0.08), c.t(CAPS, 0.45, 0.80),
              slots=[s for x in (-3.6, 0.0, 3.6) for s in tiers.louvres(x, 3.19, 3, 1.6)])

    # ---- two trestle frames: a raked front, a window, a slotted plate low down, feet
    outer = [(-2.85, 0.12), (2.75, 0.12), (2.75, 3.78), (-2.17, 3.78)]
    inner = [(-1.98, 1.30), (2.13, 1.30), (2.13, 3.22), (-1.64, 3.22)]
    for fr, sx in ((R, 1), (L, -1)):
        o, i = (outer, inner) if sx > 0 else (tiers.mirror(outer), tiers.mirror(inner))
        frame = c.body("Frame", chamfer(ring(fr, o, i, XF, XF + 0.60), width=0.04), P_FRAME)
        frame.seat("Frame_Plates", fr, XF + 0.60, cutrect(sx * 0.15, 0.71, 3.4, 0.62, 0.07), P_PLATE,
                   slots=slots_row(sx * 0.15, 0.71, 5, 0.60, 0.26, 0.30))
        c.add("Bolts", P_STEEL, *[knob(fr, sx * y, 3.50, XF + 0.60, 0.11, 0.06, sides=6) for y in (-1.5, 0.3, 2.1)])
        c.add("Feet", P_STEEL, *[lathe(UP, sx * (XF + 0.30), y, [(0.20, 0.0), (0.25, 0.04), (0.25, 0.11), (0.16, 0.15), (0.16, 0.17)], sides=12)
                                 for y in (-2.25, 2.2)])

    # ---- between the frames: a slotted back panel and a round footrest
    mod = c.body("Frame", box(-XF, XF, 2.20, 2.36, 1.55, 2.80, e=0, bottom=0.04), c.t(CAPS, 0.40, 0.75))
    for fr, d in ((F, -2.20), (B, 2.36)):
        mod.seat("Frame_Plates", fr, d, cutrect(0, 2.15, 11.4, 0.80, 0.08), P_PLATE,
                 slots=[s for x in (-4.2, -1.4, 1.4, 4.2) for s in tiers.louvres(x, 1.95, 3, 1.5)])
    c.add("Footrest", P_STEEL, pin((-XF, -1.1, 0.78), (XF, -1.1, 0.78), 0.15))
    for sx in (-1, 1):
        c.add("Pulls", P_ALU, rod((sx * (XF - 0.12), -1.1, 0.78), (sx * XF, -1.1, 0.78), 0.23, sides=12))

    # ---- the riser: a plank on two raked brackets, a slotted rail behind
    ZR = ZT + 0.62
    c.add("Wood_Shelf", kit.tone(TAN, YF, YB, 0.56, 0.86, 0.14, axis=1), box(-4.7, 4.7, 0.85, 2.75, ZR, ZR + 0.32, e=0, top=0.05, bottom=0.03))
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 3.6, sx * 4.2))
        c.add("Frame", P_FRAME, profile(R, [(0.90, ZT), (2.70, ZT), (2.70, ZR), (1.35, ZR)], x0, x1, 0.04))
    rail = c.body("Frame", box(-3.6, 3.6, 2.45, 2.68, ZT, ZR, e=0), c.t(CAPS, 0.40, 0.75))
    rail.seat("Frame_Plates", F, -2.45, cutrect(0, ZT + 0.31, 3.2, 0.36, 0.05), P_PLATE, slots=slots_row(0, ZT + 0.31, 6, 0.46, 0.20, 0.16))

    # ---- on the top: the mat and two cable grommets
    c.add("Mat", kit.flat(INDIGO, 0.42, 0.20), chamfer(prism(UP, cutrect(0, -1.47, 8.6, 2.5, 0.14), ZT - 0.01, ZT + 0.045), width=0.02, where=at(UP, ZT + 0.045)))
    for x in (-5.45, 5.45):
        c.add("Bolts", P_STEEL, chamfer(ring(UP, ngon(x, 2.15, 0.28, 16), ngon(x, 2.15, 0.17, 16), ZT - 0.02, ZT + 0.06), width=0.02, where=at(UP, ZT + 0.06)))
        c.add("Body_Dark", kit.flat(DARK, 0.5), lathe(UP, x, 2.15, [(0.18, ZT - 0.02), (0.18, ZT + 0.022)], sides=16))
    return c.done()


# --------------------------------------------------------------------------- monitors
def ui(c, fr, g):
    """Marks on a screen whose glass lies at depth g: level 1 is a lit panel, level 2 stands on it."""
    def put(level, paint, *outs):
        d0, d1 = (g - 0.030, g + 0.024) if level == 1 else (g - 0.006, g + 0.048)
        c.add("Screen_UI" if level == 2 else "Screen_Panels", paint, *[prism(fr, ccw(list(o)), d0, d1) for o in outs])
    return put


P_W, P_DIM = kit.flat(WHITE, 0.90, 0.0), kit.flat(GLASS, 0.70, 0.0)
P_V, P_VD = kit.flat(VIOLET, 0.95, 0.0), kit.flat(VIOLET, 0.38, 0.0)
P_C, P_PINK = kit.flat(COAT, 0.95, 0.0), kit.flat(RED, 0.85, 0.0)
P_PANEL = kit.flat(INDIGO, 0.78, 0.0)


def dashboard(c, fr, g, cx, cz):
    """The main screen (4.6 x 2.1 inside the window): a title bar, a ring gauge, bars, a list, a dock."""
    put = ui(c, fr, g)
    at_ = lambda o: [(cx + x, cz + y) for x, y in o]                               # noqa: E731
    put(1, P_PANEL, at_(rect(0, 0.93, 4.6, 0.22)), at_(rect(-1.52, -0.05, 1.56, 1.42)), at_(rect(0.12, -0.05, 1.52, 1.42)),
        at_(rect(1.63, -0.05, 1.34, 1.42)), at_(cutrect(0, -0.94, 2.4, 0.22, 0.05)))
    for x, paint in ((-2.12, P_PINK), (-1.94, P_W), (-1.76, P_C)):
        put(2, paint, ngon(cx + x, cz + 0.93, 0.05, 8))
    put(2, P_DIM, at_(rect(0, 0.93, 1.0, 0.08)))
    put(2, P_V, at_(rect(1.95, 0.93, 0.5, 0.10)))
    gx, gy = cx - 1.52, cz + 0.08
    put(2, P_V, *arc(gx, gy, 0.30, 0.50, -40, 200))
    put(2, P_C, *arc(gx, gy, 0.30, 0.50, 215, 305))
    put(2, P_W, ngon(gx, gy, 0.12, 10), at_(rect(-1.52, -0.60, 0.9, 0.08)))
    for k, s in enumerate((0.45, 0.80, 0.60, 1.0, 0.70)):
        put(2, P_C if k % 2 else P_V, at_(rect(-0.36 + 0.24 * k, -0.50 + 0.52 * s, 0.17, 1.04 * s)))
    put(2, P_W, at_(rect(0.12, -0.60, 1.3, 0.08)))
    for k, (v, ln) in enumerate(((0.42, 0.80), (0.14, 0.58), (-0.14, 0.84), (-0.42, 0.50))):
        put(2, P_C if k == 1 else P_V, at_(rect(1.14, v, 0.12, 0.12)))
        put(2, P_W, at_(rect(1.30 + ln / 2, v, ln, 0.08)))
    for k, paint in enumerate((P_V, P_C, P_W, P_PINK, P_W, P_V)):
        put(2, paint, at_(rect(-0.80 + 0.32 * k, -0.94, 0.14, 0.12)))


def feed(c, fr, g, cx, cz):
    """The upright screen (1.84 x 2.95 inside the window): a header, five messages, an entry line."""
    put = ui(c, fr, g)
    at_ = lambda o: [(cx + x, cz + y) for x, y in o]                               # noqa: E731
    put(1, P_PANEL, at_(rect(0, 1.31, 1.84, 0.30)), at_(cutrect(0, -1.34, 1.84, 0.24, 0.05)))
    put(2, P_V, ngon(cx - 0.70, cz + 1.31, 0.10, 10))
    put(2, P_W, at_(rect(-0.22, 1.31, 0.6, 0.08)))
    put(2, P_C, ngon(cx + 0.72, cz + 1.31, 0.05, 8), ngon(cx + 0.72, cz - 1.34, 0.07, 8))
    put(2, P_DIM, at_(rect(-0.35, -1.34, 0.8, 0.08)))
    for k, v in enumerate((0.85, 0.40, -0.05, -0.50, -0.95)):
        mine = k % 2 == 1
        x = 0.25 if mine else -0.25
        put(1, P_VD if mine else P_PANEL, at_(cutrect(x, v, 1.3, 0.34, 0.05)))
        w0, w1 = ((0.9, 0.55), (0.7, 0.9), (0.8, 0.4), (0.95, 0.6), (0.6, 0.85))[k]
        put(2, P_W, at_(rect(x - 0.55 + w0 / 2, v + 0.075, w0, 0.075)), at_(rect(x - 0.55 + w1 / 2, v - 0.075, w1, 0.075)))


def panel(c, W, H, zc, chin, hw, hz, hd, content):
    """A display: a graphite shell, a black bezel plate seated in it with the window sunk in, glass deep
    in the window, a lit chin, and a stepped housing behind with vents. Returns (shell, housing, back y)."""
    FACE, BACK, RIM, BEZ = 0.22, 0.20, 0.09, 0.16
    zb = zc - H / 2
    shell = c.body("Shell", chamfer(prism(F, cutrect(0, zc, W, H, 0.10), -BACK, FACE), width=0.04), c.t(GRAPHITE, 0.22, 0.58))
    bx0, bx1, bz0, bz1 = -W / 2 + RIM, W / 2 - RIM, zb + chin, zc + H / 2 - RIM
    win = rect(0, (bz0 + bz1) / 2, bx1 - bx0 - 2 * BEZ, bz1 - bz0 - 2 * BEZ)
    shell.seat("Bezel", F, FACE, cutrect(0, (bz0 + bz1) / 2, bx1 - bx0, bz1 - bz0, 0.05), c.t(BLACK, 0.25, 0.55),
               slots=[win], depth=0.17, sdepth=0.12, width=0.015)
    g, wz, ww, wh = FACE - 0.085, (bz0 + bz1) / 2, bx1 - bx0 - 2 * BEZ, bz1 - bz0 - 2 * BEZ
    c.add("Screen", kit.tone(GLASS, wz - wh / 2, wz + wh / 2, 0.06, 0.30, 0.0), prism(F, rect(0, wz, ww - 0.03, wh - 0.03), g - 0.07, g))
    content(c, F, g, 0.0, wz)

    # the chin: the mark, a light line, the power button
    zl = zb + chin / 2 + 0.01
    badge(shell, F, FACE, -W / 2 + 0.52, zl, c.t(STEEL, 0.30, 0.60))
    shell.line("Glow", F, FACE, 0.0, zl, min(1.5, W - 1.7), 0.13, along((1, 0, 0), -0.75, 0.75, *LIGHT))
    c.add("Buttons", c.t(ALU, 0.50, 0.90), knob(F, W / 2 - 0.36, zl, FACE - 0.02, 0.075, 0.06, sides=12))

    # the housing: a smaller block behind, vents in its top and its back
    y1 = BACK + hd
    house = c.body("Housing", box(-hw, hw, BACK, y1, zc + hz[0], zc + hz[1], c=0.12, e=0, top=0.05, bottom=0.05), c.t(CAPS, 0.45, 0.85))
    n = int((2 * hw - 0.8) / 0.5)
    house.seat("Vents", UP, zc + hz[1], cutrect(0, BACK + hd / 2, 2 * hw - 0.7, hd - 0.20, 0.04), c.t(STEEL, 0.12, 0.38),
               slots=[rect((k - (n - 1) / 2) * 0.5, BACK + hd / 2, 0.30, hd - 0.34) for k in range(n)], sdepth=0.04)
    return shell, house, y1


def monitor():
    """The main display: 5.3 x 3.1 authored on a hinged, raked neck and a cut-corner base."""
    c = Thing(SLUGS["monitor"], "MONv3", 4.6)
    W, H, zc = 5.3, 3.1, 2.95
    shell, house, yb = panel(c, W, H, zc, 0.46, 1.9, (-1.05, 1.15), 0.46, dashboard)
    P_STEEL, P_ALU, P_PLATE = c.t(STEEL, 0.35, 0.75), c.t(ALU, 0.50, 0.92), c.t(STEEL, 0.12, 0.38)
    for sx in (-1, 1):
        house.seat("Vents", B, yb, cutrect(sx * 1.15, zc + 0.35, 0.9, 1.1, 0.06), P_PLATE, slots=tiers.louvres(sx * 1.15, zc + 0.05, 4, 0.5))
    house.seat("Ports", B, yb, cutrect(0, zc - 0.72, 2.2, 0.34, 0.05), P_PLATE,
               slots=[rect(x, zc - 0.72, w, 0.14) for x, w in ((-0.75, 0.34), (-0.25, 0.34), (0.22, 0.26), (0.66, 0.26))])

    # ---- the hinge and the neck
    zh = zc - 0.20
    c.add("Stand_Metal", P_STEEL, box(-0.34, 0.34, yb - 0.04, yb + 0.16, zh - 0.26, zh + 0.26, e=0.03))
    c.add("Hinge", c.t(RUBBER, 0.25, 0.60), lathe(R, yb + 0.24, zh, [(0.17, -0.52), (0.20, -0.49), (0.20, 0.49), (0.17, 0.52)], sides=16))
    c.add("Stand_Bright", P_ALU, disc(R, yb + 0.24, zh, 0.52, 0.56, 0.12), disc(L, -(yb + 0.24), zh, 0.52, 0.56, 0.12))
    neck = profile(R, [(0.70, 0.14), (1.26, 0.14), (1.34, zh + 0.30), (0.98, zh + 0.30)], -0.36, 0.36, 0.04)
    neck = cut(neck, prism(F, cutrect(0, 1.02, 0.30, 0.66, 0.06), -1.7, -0.3))
    c.add("Stand", c.t(GRAPHITE, 0.45, 0.85), neck)
    c.add("Stand_Metal", P_STEEL, box(-0.46, 0.46, 0.62, 1.36, 0.13, 0.30, e=0.03, top=0.04))

    # ---- the base: a cut-corner plate with a slotted steel inlay
    base = c.body("Base", chamfer(prism(UP, cutrect(0, 0.42, 2.9, 1.86, 0.42), 0.0, 0.15), width=0.035, where=at(UP, 0.15)), c.t(CAPS, 0.55, 0.95))
    base.seat("Base_Plate", UP, 0.15, cutrect(0, 0.02, 1.5, 0.44, 0.06), P_PLATE, slots=slots_row(0, 0.02, 4, 0.30, 0.10, 0.20))
    return c.done()


def side_monitor():
    """The second display, upright: 2.5 x 3.9 authored on a round column over an eight-sided foot."""
    c = Thing(SLUGS["side"], "MON2v3", 4.95)
    W, H, zc = 2.5, 3.9, 2.95
    shell, house, yb = panel(c, W, H, zc, 0.42, 0.95, (-1.2, 1.2), 0.40, feed)
    P_STEEL, P_ALU, P_PLATE = c.t(STEEL, 0.35, 0.75), c.t(ALU, 0.50, 0.92), c.t(STEEL, 0.12, 0.38)
    house.seat("Vents", B, yb, cutrect(0, zc + 0.62, 1.2, 0.74, 0.06), P_PLATE, slots=tiers.louvres(0, zc + 0.44, 3, 0.6))
    house.seat("Ports", B, yb, cutrect(0, zc - 0.78, 1.2, 0.34, 0.05), P_PLATE, slots=[rect(x, zc - 0.78, 0.30, 0.14) for x in (-0.28, 0.28)])

    # ---- the column, its clamp and the arm to the housing
    yc = yb + 0.42
    c.add("Stand_Metal", P_STEEL, box(-0.22, 0.22, yb - 0.04, yc - 0.20, zc - 0.18, zc + 0.18, e=0.03))
    c.add("Stand", c.t(CAPS, 0.50, 0.90), box(-0.30, 0.30, yc - 0.27, yc + 0.27, zc - 0.30, zc + 0.30, c=0.08, e=0, top=0.04, bottom=0.04))
    c.add("Stand_Bright", P_ALU, lathe(UP, 0, yc, [(0.16, 0.12), (0.16, zc + 0.80), (0.13, zc + 0.84)], sides=12))
    v2.dial(c, "Stand_Bright", P_ALU, R, yc, zc, 0.30, 0.15, 0.14, n=8)
    c.add("Stand_Metal", P_STEEL, lathe(UP, 0, yc, [(0.36, 0.13), (0.36, 0.22), (0.27, 0.30)], sides=12))
    base = c.body("Base", chamfer(prism(UP, cutrect(0, 0.62, 1.72, 1.72, 0.50), 0.0, 0.15), width=0.035, where=at(UP, 0.15)),
                  c.t(CAPS, 0.55, 0.95))
    base.seat("Base_Plate", UP, 0.15, cutrect(0, 0.28, 0.9, 0.34, 0.05), P_PLATE, slots=slots_row(0, 0.28, 3, 0.26, 0.08, 0.16))
    return c.done()


# --------------------------------------------------------------------------- keyboard
def keyboard():
    """4.0 x 2.0 x 0.75 authored: a wedge tub, a metal top plate with the keys standing in its well,
    58 separate caps in five sculpted rows, a ribbed dial, the mark and a light line on the brow."""
    c = Thing(SLUGS["keyboard"], "KEYBv3", 0.80)
    U, HW, YF, YB, HF, HB = 0.25, 2.0, -1.0, 1.0, 0.27, 0.47
    a = math.atan2(HB - HF, YB - YF)
    K = Frame((0, 0, (HF + HB) / 2), (0, -math.sin(a), math.cos(a)), up=(0, math.cos(a), math.sin(a)))   # the tilted top
    ky = lambda y: y / math.cos(a)                                                 # noqa: E731

    # ---- the tub, the top plate, four pads
    low = 0.06
    tub = [(YF + 0.07, 0.03), (YB - 0.05, 0.03), (YB, 0.08), (YB, HB - low), (YF, HF - low), (YF, 0.10)]
    c.add("Case", c.t(CAPS, 0.45, 0.95), profile(R, tub, -HW, HW, 0.03))
    plate = c.body("Top_Plate", chamfer(prism(K, cutrect(0, 0, 2 * HW - 0.12, ky(YB - YF) - 0.12, 0.07), -0.13, 0.0), width=0.03, where=at(K, 0.0)),
                   kit.flat(GRAPHITE, 0.46, 0.30))
    c.add("Pads", kit.flat(RUBBER, 0.30, 0.0), *[box(sx * 1.55 - 0.2, sx * 1.55 + 0.2, y - 0.09, y + 0.09, 0.0, 0.05, e=0) for sx in (-1, 1) for y in (-0.78, 0.78)])
    c.add("Port", c.t(STEEL, 0.40, 0.80), box(-0.24, 0.24, YB - 0.03, YB + 0.06, 0.16, 0.32, e=0.02))

    # ---- the well and the keys
    yk = ky(-0.185)
    plate.pocket(K, 0.0, rect(0, yk, 14 * U + 0.10, 5 * U + 0.10), depth=0.09)
    rows = [([1.25, 1.25, 1.25, 6.25, 1, 1, 1, 1], 0.135), ([2.25] + [1] * 9 + [1.75, 1], 0.115), ([1.75] + [1] * 10 + [2.25], 0.105),
            ([1.5] + [1] * 11 + [1.5], 0.115), ([1] * 12 + [2], 0.140)]                # front row first; widths in units
    alpha, mod, hot = kit.flat(CREAM, 0.62, 0.38), kit.flat(STEEL, 0.12, 0.30), kit.flat(VIOLET, 0.40, 0.40)

    def cap(x, y, w, h):
        bw, bd = w * U - 0.05, U - 0.05
        sections = [(rect(x, y, bw, bd), -0.10), (rect(x, y, bw, bd), 0.05), (rect(x, y, bw - 0.045, bd - 0.045), h)]
        return kit.Piece.of(kit.crease(kit.loft(K, sections), lambda e: True))

    for r, (widths, h) in enumerate(rows):
        x = -7 * U
        for i, w in enumerate(widths):
            cx = x + w * U / 2
            x += w * U
            if (r, i) in ((4, 0), (2, len(widths) - 1)):                               # escape and enter
                name, paint = "Keys_Accent", hot
            elif w == 6.25 or (r > 0 and 1 <= i <= (0, 9, 10, 11, 11)[r]):              # space and the alpha block
                name, paint = "Keys_Light", alpha
            else:
                name, paint = "Keys_Dark", mod
            c.add(name, paint, cap(cx, yk + (r - 2) * U, w, h))

    # ---- the brow: the mark, a light line, a ribbed dial
    kb = ky(0.735)
    badge(plate, K, 0.0, -1.52, kb, c.t(STEEL, 0.30, 0.60))
    plate.line("Glow", K, 0.0, 0.0, kb, 1.7, 0.13, along((1, 0, 0), -0.85, 0.85, *LIGHT))
    v2.dial(c, "Knob", c.t(ALU, 0.50, 0.92), K, 1.55, kb, 0.0, 0.16, 0.19, n=10)
    return c.done()


# --------------------------------------------------------------------------- mouse
MOUSE = (   # along the mouse (buttons towards +Y): half width, height of the top, height of the shoulder line
    (-0.875, 0.20, 0.20, 0.12), (-0.82, 0.36, 0.32, 0.17), (-0.70, 0.47, 0.45, 0.22), (-0.45, 0.535, 0.585, 0.28), (-0.15, 0.54, 0.62, 0.30),
    (0.15, 0.50, 0.57, 0.29), (0.45, 0.485, 0.47, 0.25), (0.70, 0.46, 0.36, 0.20), (0.82, 0.39, 0.28, 0.165), (0.875, 0.30, 0.21, 0.13))
SPREAD = (80, 62, 44, 26, 9, -9, -26, -44, -62, -80)   # where the points of a section lie across the top


def spline(keys, d):
    """Catmull-Rom through rows of (d, a, b, ...): the values at d (the original mouse's)."""
    i = next((k for k in range(len(keys) - 1) if keys[k + 1][0] >= d), len(keys) - 2)
    p0, p1, p2, p3 = keys[max(i - 1, 0)], keys[i], keys[i + 1], keys[min(i + 2, len(keys) - 1)]
    span = p2[0] - p1[0]
    t = min(1.0, max(0.0, (d - p1[0]) / span))
    out = []
    for j in range(1, len(p1)):
        m1 = (p2[j] - p0[j]) / (p2[0] - p0[0]) * span
        m2 = (p3[j] - p1[j]) / (p3[0] - p1[0]) * span
        out.append((2 * t ** 3 - 3 * t * t + 1) * p1[j] + (t ** 3 - 2 * t * t + t) * m1 + (3 * t * t - 2 * t ** 3) * p2[j] + (t ** 3 - t * t) * m2)
    return out


def mouse():
    """1.15 x 1.77 x 0.70 authored. One curved body in a set of blocks: sections across it follow a
    flattened arc, lofted finely enough to shade smooth; the lines where parts meet stay hard."""
    c = Thing(SLUGS["mouse"], "MOUSEv3", 0.72)
    Z0, DROP, LIP, SKIRT, G = 0.05, 0.045, 0.03, 0.05, 0.10

    def crown(d, deg, lower=0.0):
        w, h, hs = spline(MOUSE, d)
        s, co = math.sin(math.radians(deg)), math.cos(math.radians(deg))
        return (w * math.copysign(abs(s) ** 0.8, s), Z0 + hs + (h - hs) * co ** 0.85 - lower)

    def chassis(d):
        w, h, hs = spline(MOUSE, d)
        ledge = 0.09 * max(0.0, 1 - ((d - 0.05) / 0.42) ** 2)                          # the thumb rest
        return ([(0.90 * w, Z0), (w + ledge, Z0 + 0.30 * hs), (w, Z0 + hs - 0.02)] + [crown(d, t, DROP + 0.2 * max(0.0, abs(d) - 0.6)) for t in SPREAD]
                + [(-w, Z0 + hs - 0.02), (-w, Z0 + 0.30 * hs), (-0.90 * w, Z0)])

    def shell(d, sink=0.0, tuck=0.0):
        w, h, hs = spline(MOUSE, d)
        xs, zs = w + LIP - tuck, Z0 + hs - sink
        return [(xs, zs - SKIRT), (xs, zs + 0.005)] + [crown(d, t, sink) for t in SPREAD] + [(-xs, zs + 0.005), (-xs, zs - SKIRT)]

    def button(d, side):
        w, h, hs = spline(MOUSE, d)
        xs, zs = w + LIP, Z0 + hs
        tg = math.degrees(math.asin((G / w) ** 1.25))
        pts = [(xs, zs - SKIRT), (xs, zs + 0.005)] + [crown(d, t) for t in (80, 62, 44, 26, tg)] + [(G, zs - SKIRT)]
        return pts if side > 0 else tiers.mirror(pts)

    M = B                                                                           # p(x towards the thumb side (-X), z, depth towards +Y)
    loft = lambda fn, ds: kit.loft(M, [(fn(d), d) for d in ds], soft=True)             # noqa: E731
    back = (-0.875, -0.85, -0.82, -0.76, -0.70, -0.58, -0.45, -0.30, -0.15, -0.05, 0.03)
    front = (0.10, 0.20, 0.30, 0.45, 0.58, 0.70, 0.76, 0.82, 0.86, 0.905)
    whole = (-0.845, -0.82, -0.76, -0.70, -0.58, -0.45, -0.30, -0.15, 0.0, 0.15, 0.30, 0.45, 0.58, 0.70, 0.76, 0.82, 0.875)
    c.add("Body", c.t(RUBBER, 0.20, 0.62), loft(chassis, whole))
    c.add("Palm", c.t(GRAPHITE, 0.62, 1.0), loft(shell, back))
    for side in (1, -1):
        c.add("Buttons", c.t(GRAPHITE, 0.30, 0.66), loft(lambda d: button(d, side), front))
    c.add("Glow", along((1, 0, 0), -0.55, 0.55, *LIGHT), loft(lambda d: shell(d, sink=0.012, tuck=0.012), (0.045, 0.085)))

    # ---- in the channel: a ribbed wheel and a mode button; on the thumb side: two buttons
    top = lambda d: Z0 + spline(MOUSE, d)[1]                                         # noqa: E731
    c.add("Wheel", c.t(STEEL, 0.35, 0.80), v2.ribbed(R, 0.52, top(0.52) - 0.07, 0.15, 16, -0.065, 0.065, depth=0.015, inner=0.09),
          lathe(R, 0.52, top(0.52) - 0.07, [(0.07, -0.08), (0.07, 0.08)], sides=12))
    c.add("Accent", kit.flat(VIOLET, 0.45, 0.30), box(-0.05, 0.05, 0.19, 0.32, 0.36, top(0.26) + 0.02, e=0, top=0.015))
    for y in (0.36, 0.06):
        c.add("Thumb", c.t(STEEL, 0.30, 0.70), chamfer(prism(L, cutrect(-y, Z0 + 0.165, 0.26, 0.10, 0.025), 0.40, 0.62), width=0.015, where=at(L, 0.62)))

    # ---- underneath: a glide plate
    under = whole[1:-1]
    plan = [(0.86 * spline(MOUSE, d)[0], d) for d in under] + [(-0.86 * spline(MOUSE, d)[0], d) for d in reversed(under)]
    c.add("Glide", kit.flat(RUBBER, 0.15, 0.0), prism(UP, plan, 0.0, Z0 + 0.02))
    return c.done()


# --------------------------------------------------------------------------- build, lay out, export
MAKERS = {"desk": desk, "monitor": monitor, "side": side_monitor, "keyboard": keyboard, "mouse": mouse}
TOP, RISER = 4.425 * SCALE, (4.425 + 0.94) * SCALE
SETUP = {"desk": ((0.0, 0.0, 0.0), 0.0),                      # the assembled setup: position (studs), turn (degrees)
         "monitor": ((-0.75, 0.93, RISER), 0.0),
         "side": ((2.18, 0.80, RISER), -20.0),
         "keyboard": ((-0.55, -1.05, TOP + 0.045 * SCALE), 0.0),
         "mouse": ((1.80, -1.02, TOP + 0.045 * SCALE), -8.0)}
ROW = {"desk": (0.0, -9.0), "monitor": (-5.2, -15.5), "side": (-1.6, -15.5), "keyboard": (1.6, -15.5), "mouse": (4.6, -15.5)}


def _build(thing, scale=SCALE):
    a = thing.a
    m = Matrix.Scale(scale, 4) @ Matrix.Translation(thing.shift)
    name = lambda n: f"{a.prefix}_{n}"                                              # noqa: E731
    groups = {name(n): [p.placed(m) for p in ps] for n, ps in a.groups.items()}
    report = kit.build_objects(a.collection, groups, {}, uv="swatch", material=skin(), materials={})
    for ob in bpy.data.collections[a.collection].objects:
        ob["jn_home"] = [v for row_ in ob.matrix_world for v in row_]
    return sum(report.values())


def setup():
    """Stand what exists as the assembled desk setup."""
    for key, (pos, turn) in SETUP.items():
        if f"JamNova_{SLUGS[key]}" in bpy.data.collections:
            common.place(SLUGS[key], pos, turn)
    bpy.context.view_layer.update()


def apart():
    """Stand what exists apart, each on the floor, in front of where the setup stands."""
    for key, (x, y) in ROW.items():
        if f"JamNova_{SLUGS[key]}" in bpy.data.collections:
            common.place(SLUGS[key], (x, y, 0.0))
    bpy.context.view_layer.update()


def build(key):
    tris = _build(MAKERS[key]())
    bpy.context.view_layer.update()
    setup()
    return {SLUGS[key]: tris}


def build_all():
    out = {}
    for key in MAKERS:
        out.update(build(key))
    return out


def names(key):
    return [ob.name for ob in common.objects(SLUGS[key])]


def export_all():
    return [common.export_raw(SLUGS[key]) for key in MAKERS]
