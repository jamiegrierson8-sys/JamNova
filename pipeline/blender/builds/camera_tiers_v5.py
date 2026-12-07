"""The ten cameras, fifth version (C47): a targeted improvement pass over the fourth collection.

    1 starter · 2 digital · 3 instant · 4 futuristic · 5 TOXIC REACTOR (replaces water) · 6 chocolate
    7 skull (rebuilt round a modelled skull) · 8 royal · 9 cyber · 10 inferno (rebuilt, far more extravagant)

C47: "Keep the successful designs broadly unchanged" - so this file starts as the fourth collection's
drawing (`camera_tiers_v4.py`, kept as judged and not edited) and changes three things:
  - tiers 5, 7 and 10 are redrawn (5 and 10 with their supports);
  - smoothing: what turns is turned finer, so it shades round (the kit keeps an edge hard above 40
    degrees: an 8-sided rod is faceted, a 12-sided one is not); balls, bones and the skull are
    smooth pieces; hexagons, crystals, armour and rock stay faceted on purpose;
  - thickness and softer edges: legs, handles, rods and decorative parts are heavier; the consumer and
    confectionery tiers (1, 2, 3, 6) get rounded plan corners and two-step bevels; the hard-surface
    tiers keep their chamfers, a little wider.
Nothing here is a rule ("do not permanently update our artistic framework until we have reviewed the
results"). Atlases: `camera_tiers_v5_atlas.py`. Authored at 1.5 to the stud, built at SCALE; the lens
looks along +X, the show side is -Y.

    import camera_tiers_v5 as c5; c5.build_all(); c5.lineup()

Slugs `camera-tier-NN-v5`, `camera-stand-NN-v5`; object prefixes `CAMNNv5_`, `STDNNv5_`.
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
from desk_set_common import ALU, CAPS, DARK, RUBBER, STEEL, Frame, UP, at, chamfer, cut, cutrect, kit, lathe, ngon, prism, rect, ring  # noqa: E402
import gaming_pc_hs_v3 as bench  # noqa: E402  (read only)
import pc_tiers_v2 as tiers      # noqa: E402  (read only)
import camera_tiers as v1        # noqa: E402  (helpers only)
import camera_tiers_v2 as v2     # noqa: E402  (helpers only)
import camera_tiers_v3 as v3     # noqa: E402  (helpers only: the approved lens's barrel)
import desk_setup_v3 as ds3      # noqa: E402  (read only: arc)

SCALE, EDGE = bench.SCALE, bench.EDGE
FA, FF, FX, FK = v1.FA, v1.FF, v1.FX, v1.FK     # show side p(x, z) to -Y; far side p(-x, z); front p(y, z) to +X; back p(-y, z)
Thing, box, slab, knob, disc, rod, tube = v1.Thing, v1.box, v1.slab, v1.knob, v1.disc, v1.rod, v1.tube
ribbed, dial = v2.ribbed, v2.dial
ccw, arc = v3.ccw, ds3.arc
inset = kit.inset

# --------------------------------------------------------------------------- the refinement pass (C47)
_lathe, _box, _knob, _tube, _slab = lathe, box, knob, tube, slab
Piece = kit.Piece
TIER = 0                                         # the tier being drawn (set by Cam and Stand)
SOFT_TIERS = (1, 2, 3, 6)                        # consumer and confectionery: rounded corners, two-step bevels
ROUND = {8: 12, 10: 14, 12: 16, 14: 18}          # what turns is turned finer, so it shades round


def lathe(fr, cx, cy, profile, sides=10, soft=False, keep=False):
    """The kit's lathe, turned finer. Hexagons and heptagons are meant; so is tier 4's octagon."""
    if not keep and not (TIER == 4 and sides == 8):
        sides = ROUND.get(sides, sides)
    return _lathe(fr, cx, cy, profile, sides=sides, soft=soft)


def smooth(bm):
    """An organic piece: no edge of it is ever marked hard (a skull, a ball, a horn)."""
    return Piece.of(bm, soft=True)


def knob(fr, x, y, d, r, h, sides=16, lip=0.02):
    return _knob(fr, x, y, d, r, h, sides=max(sides, 14), lip=lip)


def tube(p0, p1, r, sides=10):
    """Thin rods are no thinner than 0.075 and a third heavier than drawn."""
    return _tube(p0, p1, max(r * 1.35, 0.075), sides=max(sides, 12))


def box(x0, x1, y0, y1, z0, z1, c=0.0, e=EDGE, top=0.0, bottom=0.0, soft=None):
    """A block. Hard tiers: the fourth collection's chamfers, a quarter wider. Soft tiers: plan corners rounded
    (three chords, so they shade round) and the top and foot edges turned in two steps."""
    soft = (TIER in SOFT_TIERS) if soft is None else soft
    if not soft:
        return _box(x0, x1, y0, y1, z0, z1, c=c, e=e * 1.25 if e else e, top=top * 1.25, bottom=bottom * 1.25)
    cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    r = min(c * 1.5 if c else e * 2.0, 0.42 * min(w, h))
    bm = prism(UP, kit.rrect(cx, cy, w, h, r, 3) if r > 0.025 else rect(cx, cy, w, h), z0, z1)
    lim = 0.40 * min(z1 - z0, w, h)
    if top:
        kit.bevel(bm, min(top * 1.6, lim), 2, at(UP, z1))
    if bottom:
        kit.bevel(bm, min(bottom * 1.6, lim), 2, at(UP, z0))
    return bm


def slab(outline, y0, y1, e=EDGE):
    """A side profile extruded across; soft tiers turn its edges in two steps."""
    if TIER in SOFT_TIERS and e:
        return kit.bevel(prism(FA, outline, -y1, -y0), e * 1.6, 2)
    return _slab(outline, y0, y1, e * 1.25 if e else e)

# --------------------------------------------------------------------------- colour
GLASS, WHITE, CREAM, TAN, RED, COAT, BLACK, GRAPHITE, VIOLET, INDIGO = (5, 2), (1, 2), (6, 2), (1, 1), (6, 1), (7, 1), (5, 1), (6, 3), (0, 2), (0, 3)
WALNUT, PINE, GOLD = (3, 3), (7, 3), (0, 1)
T1, T2, T3, T4, T5, T6 = (2, 1), (3, 1), (4, 1), (2, 2), (3, 2), (4, 2)          # the tier's own colours (camera_tiers_v5_atlas.py)
REGION = {"S1": (0.0, 0.0, 0.25, 0.125), "S2": (0.25, 0.0, 0.5, 0.125), "S3": (0.5, 0.0, 0.75, 0.125), "S4": (0.75, 0.0, 1.0, 0.125)}
HEIGHT = {1: 2.2, 2: 2.4, 3: 2.7, 4: 3.2, 5: 3.4, 6: 3.7, 7: 4.1, 8: 4.5, 9: 4.9, 10: 5.3}     # each support's top, authored


def skin(tier):
    name = f"JamNova_CameraTier{tier:02d}v5"
    mat = bpy.data.materials.get(name)
    if mat is None:
        path = os.path.join(common.ROOT, "assets", "textures", "camera-tiers-v5", f"camera-tier-{tier:02d}-v5-atlas.png")
        mat = kit.atlas_material(name, bpy.data.images.load(path, check_existing=True))
    return mat


def Cam(n, top):
    global TIER
    TIER = n
    c = Thing(f"camera-tier-{n:02d}-v5", f"CAM{n:02d}v5", top)
    c.tier = n
    return c


def Stand(n):
    global TIER
    TIER = n
    s = Thing(f"camera-stand-{n:02d}-v5", f"STD{n:02d}v5", HEIGHT[n])
    s.tier = n
    return s


# --------------------------------------------------------------------------- shapes
def poly(cx, cy, r, sides, turn=0.0):
    return [(cx + r * math.cos(math.radians(turn + 360 * k / sides)), cy + r * math.sin(math.radians(turn + 360 * k / sides))) for k in range(sides)]


def frame_along(p0, p1, side=None):
    """A frame at p0 whose normal runs to p1; returns it and the length."""
    a, b = Vector(p0), Vector(p1)
    n = (b - a).normalized()
    pick = Vector(side) if side else (Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0)))
    r = pick.cross(n).normalized()
    return Frame(tuple(a), tuple(n), up=tuple(n.cross(r))), (b - a).length


def beam(p0, p1, w, h=None, e=0.03, taper=1.0, side=None, c=0.0):
    """A straight bar of rectangular section between two points, optionally tapering towards p1."""
    fr, length = frame_along(p0, p1, side)
    h = h or w
    sec = lambda k: cutrect(0, 0, w * k, h * k, c * k) if c else rect(0, 0, w * k, h * k)     # noqa: E731
    bm = kit.loft(fr, [(sec(1.0), 0.0), (sec(taper), length)])
    return chamfer(bm, width=e) if e else bm


def spindle(p0, p1, profile, sides=12, soft=False):
    """A turned shape between two points: profile is [(radius, share of the length)]."""
    fr, length = frame_along(p0, p1)
    return lathe(fr, 0, 0, [(r, t * length) for r, t in profile], sides=sides, soft=soft)


def spike(x, y, z0, z1, r, lean=(0.0, 0.0), sides=5, tip=0.2, turn=0.0):
    """A shard or horn: a prism that narrows to a small flat tip, leaning."""
    return kit.loft(UP, [(poly(x, y, r, sides, turn), z0), (poly(x + lean[0], y + lean[1], r * tip, sides, turn), z1)])


def screen_uv(fr, cx, cy, w, h, region, pad=0.012):
    """The rectangle w x h centred on (cx, cy) of a frame fills an atlas region, a few pixels inside its edge."""
    u0, v0, u1, v1 = region

    def uv(co, n, c):
        rel = co - fr.o
        sx = min(max((rel.dot(fr.r) - cx) / w + 0.5, 0.0), 1.0)
        sy = min(max((rel.dot(fr.u) - cy) / h + 0.5, 0.0), 1.0)
        return (u0 + (pad + (1 - 2 * pad) * sx) * (u1 - u0), v0 + (pad + (1 - 2 * pad) * sy) * (v1 - v0))
    return uv


def screen(c, body, fr, face, cx, cz, w, h, key, bezel=0.07, paint=None, corner=0.05):
    """A display: a dark bezel plate seated in the body, the painted picture lying deep in its window."""
    body.seat("Screen_Bezel", fr, face, cutrect(cx, cz, w, h, corner), paint or c.t(BLACK, 0.20, 0.50), slots=[rect(cx, cz, w - 2 * bezel, h - 2 * bezel)], depth=0.065, sdepth=0.06)
    f = face + 0.015
    gw, gh = w - 2 * bezel - 0.03, h - 2 * bezel - 0.03
    c.add("Screen", screen_uv(fr, cx, cz, gw, gh, REGION[key]), prism(fr, rect(cx, cz, gw, gh), f - 0.058, f - 0.030))


def picture(c, fr, cx, cz, w, h, d0, d1, key, group="Screen"):
    """A painted picture on a plate of its own (a print, a monitor's glass)."""
    c.add(group, screen_uv(fr, cx, cz, w, h, REGION[key]), prism(fr, rect(cx, cz, w, h), d0, d1))


def hood(c, group, paint, x0, x1, y, z, small, large, t=0.09, back=0.10, corner=0.10, inner=None):
    """A matte box along +X: a flared rectangular shade, hollow from just in front of its back wall.
    small and large are (width, height) at x0 and x1."""
    sec = lambda wh, k=0.0: cutrect(y, z, wh[0] - 2 * k, wh[1] - 2 * k, max(0.03, corner - k * 0.4))     # noqa: E731
    shell = kit.loft(FX, [(sec(small), x0), (sec(large), x1)])
    f = back / (x1 - x0)
    mid = (small[0] + (large[0] - small[0]) * f, small[1] + (large[1] - small[1]) * f)
    over = (large[0] + (large[0] - small[0]) * 0.2, large[1] + (large[1] - small[1]) * 0.2)
    hole = kit.loft(FX, [(sec(mid, t), x0 + back), (sec(over, t), x1 + (x1 - x0) * 0.2)])
    c.add(group, paint, chamfer(cut(shell, hole), width=0.025, where=at(FX, x1)))
    if inner:
        c.add("Body_Dark", inner, prism(FX, sec(mid, t + 0.02), x0 + back - 0.03, x0 + back + 0.02))


def reel(c, group, x, z, y0, y1, r, paint, hub=None, film=None, spokes=5, turn=0.0, rim=0.16, sides=20):
    """A film reel on an axle along Y: two spoked flanges, the wound film between them, a hub cap each side."""
    hub = hub or paint
    fl = min(0.09, (y1 - y0) * 0.22)
    for d0, d1 in ((-y0 - fl, -y0), (-y1, -y1 + fl)):
        c.add(group, paint, ring(FA, ngon(x, z, r, sides), ngon(x, z, r - rim, sides), d0, d1))
        c.add(group, paint, *[prism(FA, kit.spoke(x, z, math.radians(turn + 360 * k / spokes), r * 0.20, r - rim + 0.03, r * 0.24), d0 + 0.02, d1 - 0.02) for k in range(spokes)])
    if film:
        c.add("Film", film, lathe(FA, x, z, [(r * 0.78, -y1 + fl - 0.02), (r * 0.78, -y0 - fl + 0.02)], sides=sides))
    c.add(group + "_Hub", hub, lathe(FA, x, z, [(r * 0.20, -y1 - 0.05), (r * 0.30, -y1 - 0.02), (r * 0.30, -y0 + 0.02), (r * 0.20, -y0 + 0.05)], sides=12))


def foot_plate(c, paint, x0, x1, y0, y1, h=0.14, name="Mount"):
    """What every camera stands on: a plate under the body that meets the support's head."""
    c.add(name, paint, box(x0, x1, y0, y1, 0.0, h + 0.02, c=0.06, e=0, bottom=0.03))


def head_plate(s, paint, x0, x1, y0, y1, h=0.12, name="Head_Plate"):
    """The top of a support: the plate the camera's foot lies on, its top exactly at the support's height."""
    z = HEIGHT[s.tier]
    s.add(name, paint, box(x0, x1, y0, y1, z - h, z, c=0.06, e=0, top=0.03))


def tripod_legs(s, zc, spread, section, paint, angles=(180.0, 60.0, -60.0), rc=0.22, foot=None, foot_paint=None, taper=0.8, group="Legs", z0=0.0):
    """Three straight legs from a crown at zc to the floor. Returns [(top point, foot point, outward direction)]."""
    out = []
    for ang in angles:
        a = math.radians(ang)
        d = Vector((math.cos(a), math.sin(a), 0.0))
        p0, p1 = Vector((0, 0, zc)) + d * rc, d * spread + Vector((0, 0, z0 + 0.05))
        s.add(group, paint, beam(tuple(p0), tuple(p1), section[0] * 1.4, section[1] * 1.4, e=0.04, taper=taper, side=(0, 0, 1)))
        if foot:
            s.add("Feet", foot_paint or kit.flat(RUBBER, 0.5, 0.2), lathe(UP, p1.x, p1.y, [(foot * 1.3, z0), (foot * 1.3, z0 + 0.12), (foot * 0.9, z0 + 0.20)], sides=10))
        out.append((p0, p1, d))
    return out


def lens(c, y, z, x, stages, rim=0.16, glass=0.66, sides=24, bezel=None):
    """A lens along +X from x, its barrel drawn by the approved cameras' `lens` (same stages: plain, grip, ribs, gear,
    ring, glow). The front is this collection's own: depth comes from dark steps going down into the barrel to a
    retaining ring and dark glass set well back, and the glass carries two off-centre reflections, not a coloured
    ring round a dark centre, so it reads as glass and not as an eye. Returns the x of the front."""
    hold = Thing("x", "X", 1.0)                                     # the approved front is drawn here and left behind
    rim = max(rim, 0.25)                                            # the barrel's end face lies at D - rim: everything below stands in front of it
    D = v3.lens(hold, y, z, x, stages, rim=rim, glass=glass, sides=sides, bezel=bezel)
    for name, pieces in hold.a.groups.items():
        if name in ("Lens_Barrel", "Lens_Rings", "Lens_Grip", "Glow_Spectrum"):
            c.a.groups.setdefault("Glow" if name == "Glow_Spectrum" else name, []).extend(pieces if name != "Lens_Barrel" else pieces[:-1])
    R = stages[-1][1][1] if isinstance(stages[-1][1], tuple) else stages[-1][1]
    g = 0.74 * R
    lo, hi = z - R, z + R
    c.add("Lens_Barrel", stages[-1][2], ring(FX, ngon(y, z, R, sides), ngon(y, z, R - min(0.05, 0.1 * R), sides), D - rim - 0.02, D))
    c.add("Body_Dark", DARK, lathe(FX, y, z, [(R - 0.045, D - rim - 0.055), (R - 0.045, D - 0.215)], sides=sides))
    c.add("Lens_Baffle", kit.flat(BLACK, 0.18, 0.0), ring(FX, ngon(y, z, R - 0.045, sides), ngon(y, z, 0.82 * R, sides), D - 0.07, D - 0.04))
    c.add("Lens_Bezel", bezel or kit.tone(ALU, lo, hi, 0.35, 0.95, 0.0), ring(FX, ngon(y, z, 0.82 * R + 0.012, sides), ngon(y, z, g - 0.012, sides), D - 0.125, D - 0.095))
    c.add("Lens_Glass", kit.tone(GLASS, z - g, z + g, 0.10, 0.78, 0.0), lathe(FX, y, z, [(g, D - 0.23), (g, D - 0.185)], sides=sides))
    for cell, t, r0, r1, a0, a1 in ((WHITE, 0.92, 0.46, 0.70, 114, 162), (COAT, 0.90, 0.30, 0.46, 298, 338)):
        c.add("Lens_Shine", kit.flat(cell, t, 0.0), *[prism(FX, ccw(list(piece)), D - 0.20, D - 0.162) for piece in arc(y, z, g * r0, g * r1, a0, a1)])
    return D


def window(c, body, fr, face, cx, cz, w, h, glass, group="Window", bezel=0.06, paint=None, corner=0.05):
    """A pane behind a dark frame seated in the body (a viewfinder, a flash, a lamp)."""
    body.seat(group + "_Frame", fr, face, cutrect(cx, cz, w, h, corner), paint or c.t(BLACK, 0.20, 0.50), slots=[rect(cx, cz, w - 2 * bezel, h - 2 * bezel)], depth=0.065, sdepth=0.06)
    f = face + 0.015
    c.add(group, glass, prism(fr, rect(cx, cz, w - 2 * bezel - 0.03, h - 2 * bezel - 0.03), f - 0.058, f - 0.030))


UPF = Frame((0, 0, 0), (0, 0, 1), up=(-1, 0, 0))      # a top face read from the front: p(y, -x), so a picture's foot is towards +X


# =========================================================================== 1: starter, a disposable camera
def cam01():
    """2.4 wide, 0.9 deep, 1.3 tall. A black plastic shell in a yellow card sleeve with a red flash across its corner; a
    small fixed lens in a black plate, a viewfinder window, a flash, a ribbed advance wheel, a frame counter."""
    c = Cam(1, 1.6)
    add = c.add
    Z0, ZT = 0.14, 1.44
    P_BLK, P_YEL, P_SW, P_GREY, P_DARK = c.t(BLACK, 0.50, 0.95), c.t(T1, 0.45, 0.95), c.t(T2, 0.45, 0.95), c.t(T3, 0.40, 0.90), c.t(BLACK, 0.20, 0.50)
    shell = c.body("Body", box(-0.42, 0.42, -1.20, 1.20, Z0, ZT, c=0.10, top=0.04, bottom=0.04), P_BLK)
    sleeve = c.body("Sleeve", box(-0.455, 0.455, -0.46, 1.225, Z0 + 0.03, ZT + 0.05, e=0.02), P_YEL)
    add("Stripe", P_SW, prism(FX, ccw([(0.22, 0.24), (1.20, 0.24), (1.20, 0.86), (1.02, 0.60), (0.72, 0.42), (0.46, 0.32)]), 0.44, 0.478))
    zl, zf = Z0 + 0.50, Z0 + 1.03
    add("Lens_Plate", P_BLK, chamfer(prism(FX, cutrect(0.02, zl, 0.92, 0.82, 0.18), 0.44, 0.53), width=0.03, where=at(FX, 0.53)))
    lens(c, 0.02, zl, 0.51, [(0.13, 0.38, c.t(GRAPHITE, 0.30, 0.70), "plain"), (0.10, 0.31, kit.tone(STEEL, zl - 0.3, zl + 0.3, 0.30, 0.80, 0.0), "ring")], rim=0.10, glass=0.62)
    window(c, sleeve, FX, 0.455, 0.10, zf, 0.50, 0.32, kit.tone(GLASS, zf - 0.15, zf + 0.15, 0.15, 0.75, 0.0), "Finder")
    window(c, sleeve, FX, 0.455, 0.80, zf, 0.56, 0.34, kit.tone(WHITE, zf - 0.15, zf + 0.15, 0.55, 1.0, 0.0), "Flash")
    window(c, sleeve, FK, 0.455, -0.10, zf, 0.42, 0.30, kit.tone(GLASS, zf - 0.15, zf + 0.15, 0.10, 0.55, 0.0), "Eyepiece")
    shell.seat("Grip", FX, 0.42, cutrect(-0.84, Z0 + 0.64, 0.50, 0.92, 0.06), c.t(RUBBER, 0.30, 0.70), slots=[rect(-0.84 + o, Z0 + 0.64, 0.07, 0.70) for o in (-0.14, 0.0, 0.14)])
    add("Buttons", P_GREY, knob(UP, 0.0, -0.84, ZT - 0.01, 0.17, 0.10))
    dial(c, "Wheel", P_GREY, FA, -0.36, ZT - 0.10, -0.98, 0.27, 0.36, n=14)
    screen(c, sleeve, UP, ZT + 0.05, 0.0, 0.40, 0.46, 0.28, "S1", bezel=0.05)
    add("Lug", P_GREY, box(-0.10, 0.10, -1.31, -1.17, Z0 + 0.78, Z0 + 1.04, e=0.03))
    foot_plate(c, P_GREY, -0.30, 0.30, -0.50, 0.50)
    return c.done()


def stand01():
    """The cheapest support: three thin aluminium legs with clip locks, a bare centre column, a plastic head with one pan handle."""
    s = Stand(1)
    add, H = s.add, HEIGHT[1]
    P_ALU, P_DARK, P_GREY = s.t(ALU, 0.45, 0.92), s.t(CAPS, 0.45, 0.90), s.t(T3, 0.40, 0.90)
    head_plate(s, P_GREY, -0.34, 0.34, -0.55, 0.55)
    add("Head", P_DARK, box(-0.24, 0.24, -0.24, 0.24, H - 0.42, H - 0.10, c=0.06, e=0))
    add("Handle", P_ALU, tube((-0.10, 0.0, H - 0.26), (-0.95, -0.42, H - 0.56), 0.05))
    add("Handle_Grip", kit.flat(RUBBER, 0.6, 0.2), spindle((-0.62, -0.26, H - 0.445), (-1.05, -0.47, H - 0.595), [(0.13, 0.0), (0.13, 0.92), (0.09, 1.0)], sides=12))
    add("Column", P_ALU, lathe(UP, 0, 0, [(0.17, H - 1.25), (0.17, H - 0.40)], sides=12))
    add("Crown", P_DARK, lathe(UP, 0, 0, [(0.42, H - 0.96), (0.42, H - 0.74), (0.32, H - 0.66), (0.23, H - 0.66)], sides=12))
    add("Buttons", P_GREY, knob(FA, 0.0, H - 0.85, 0.40, 0.09, 0.10, sides=10))
    for p0, p1, d in tripod_legs(s, H - 0.84, 1.20, (0.18, 0.18), P_ALU, foot=0.14, taper=0.75, rc=0.28):
        a, b = p0.lerp(p1, 0.50), p0.lerp(p1, 0.60)
        add("Leg_Locks", P_DARK, beam(tuple(a), tuple(b), 0.36, 0.36, e=0.04, side=(0, 0, 1)))
    return s.done()


# =========================================================================== 2: digital, a compact with a retractable lens
def cam02():
    """2.5 wide, 0.8 deep, 1.45 tall; the lens stands 0.8 out in three telescoping stages. A silver shell with a dark
    top deck, a rubber grip, a flash, a mode dial and shutter on top, and a rear screen showing the picture being framed."""
    c = Cam(2, 1.9)
    add = c.add
    Z0, ZT = 0.14, 1.59
    P_SIL, P_ALU, P_DECK, P_RUB, P_BLUE = c.t(T1, 0.40, 0.95), c.t(ALU, 0.45, 0.95), c.t(T3, 0.35, 0.85), c.t(RUBBER, 0.30, 0.75), c.t(T2, 0.50, 0.95)
    body = c.body("Body", box(-0.40, 0.40, -1.25, 1.25, Z0, ZT, c=0.14, top=0.05, bottom=0.05), P_SIL)
    add("Deck", P_DECK, box(-0.34, 0.34, -1.14, 1.14, ZT - 0.03, ZT + 0.07, c=0.10, e=0, top=0.03))
    add("Grip", P_RUB, box(0.30, 0.56, -1.20, -0.72, Z0 + 0.07, ZT - 0.08, c=0.09, e=0, top=0.04, bottom=0.04))
    ly, lz = 0.22, Z0 + 0.68
    bt = lambda cell, lo, hi: kit.tone(cell, lz - 0.6, lz + 0.6, lo, hi, 0.0)                      # noqa: E731
    lens(c, ly, lz, 0.385, [(0.10, 0.63, bt(ALU, 0.45, 0.95), "ring"), (0.24, 0.54, bt(T1, 0.30, 0.85), "plain"), (0.22, 0.46, bt(ALU, 0.40, 0.90), "plain"),
                            (0.17, 0.39, bt(GRAPHITE, 0.25, 0.70), "plain")], rim=0.11, glass=0.60)
    zf = ZT - 0.24
    window(c, body, FX, 0.40, 0.92, zf, 0.50, 0.24, kit.tone(WHITE, zf - 0.12, zf + 0.12, 0.55, 1.0, 0.0), "Flash")
    add("Lamp", P_BLUE, knob(FX, -0.42, zf, 0.39, 0.07, 0.04, sides=10))
    body.line("Trim", FX, 0.40, -0.25, Z0 + 0.16, 0.70, 0.09, P_BLUE)
    dial(c, "Dials", P_ALU, UP, 0.0, 0.66, ZT + 0.05, 0.25, 0.15, n=12)
    add("Dials", P_ALU, ribbed(UP, 0.0, -0.84, 0.24, 12, ZT + 0.05, ZT + 0.12, inner=0.12))
    add("Buttons", c.t(STEEL, 0.40, 0.90), knob(UP, 0.0, -0.84, ZT + 0.05, 0.15, 0.13))
    add("Buttons", P_BLUE, knob(UP, 0.0, -0.28, ZT + 0.05, 0.08, 0.05, sides=10))
    screen(c, body, FK, 0.40, 0.22, Z0 + 0.72, 1.62, 0.98, "S1", bezel=0.07)
    add("Buttons", P_DECK, ring(FK, ngon(-0.90, Z0 + 0.52, 0.22, 16), ngon(-0.90, Z0 + 0.52, 0.11, 16), 0.39, 0.445), knob(FK, -0.90, Z0 + 0.52, 0.39, 0.09, 0.075, sides=12),
        *[knob(FK, -0.90 + o, Z0 + 1.05, 0.39, 0.075, 0.05, sides=10) for o in (-0.12, 0.12)])
    foot_plate(c, P_DECK, -0.30, 0.30, -0.55, 0.55)
    return c.done()


def stand02():
    """A travel tripod: flat-section legs braced to a sliding collar on the centre column, a crank, a pan-and-tilt head."""
    s = Stand(2)
    add, H = s.add, HEIGHT[2]
    P_ALU, P_DARK, P_SIL, P_BLUE = s.t(ALU, 0.45, 0.92), s.t(CAPS, 0.45, 0.90), s.t(T1, 0.35, 0.85), s.t(T2, 0.50, 0.95)
    head_plate(s, P_SIL, -0.36, 0.36, -0.58, 0.58)
    add("Head", P_DARK, box(-0.26, 0.26, -0.30, 0.30, H - 0.50, H - 0.10, c=0.07, e=0))
    add("Head_Drum", P_SIL, lathe(FA, 0.0, H - 0.30, [(0.16, 0.24), (0.19, 0.27), (0.19, 0.36), (0.16, 0.39)], sides=14), lathe(FF, 0.0, H - 0.30, [(0.16, 0.24), (0.19, 0.27), (0.19, 0.36), (0.16, 0.39)], sides=14))
    add("Handle", P_ALU, tube((-0.14, 0.12, H - 0.30), (-1.05, 0.50, H - 0.66), 0.05))
    add("Handle_Grip", kit.flat(RUBBER, 0.6, 0.2), spindle((-0.70, 0.354, H - 0.522), (-1.15, 0.542, H - 0.70), [(0.135, 0.0), (0.135, 0.92), (0.095, 1.0)], sides=12))
    add("Column", P_ALU, lathe(UP, 0, 0, [(0.18, 0.62), (0.18, H - 0.48)], sides=12))
    add("Collar", P_BLUE, lathe(UP, 0, 0, [(0.235, H - 0.62), (0.235, H - 0.52)], sides=12))
    zc = H - 0.92
    add("Crown", P_DARK, lathe(UP, 0, 0, [(0.44, zc - 0.14), (0.44, zc + 0.10), (0.34, zc + 0.18), (0.24, zc + 0.18)], sides=12))
    add("Crank", P_DARK, tube((0.0, -0.34, zc - 0.02), (0.0, -0.58, zc - 0.02), 0.055), box(-0.08, 0.08, -0.66, -0.54, zc - 0.24, zc + 0.07, e=0.02))
    add("Crank", P_BLUE, knob(FA, 0.0, zc - 0.16, 0.62, 0.08, 0.14, sides=10))
    add("Brace_Collar", P_DARK, lathe(UP, 0, 0, [(0.27, 0.68), (0.27, 0.90)], sides=12))
    for p0, p1, d in tripod_legs(s, zc, 1.34, (0.15, 0.25), P_SIL, foot=0.15, taper=0.72, rc=0.28):
        m = p0.lerp(p1, 0.52)
        add("Braces", P_ALU, tube((d.x * 0.18, d.y * 0.18, 0.79), tuple(m), 0.045, sides=8))
        add("Leg_Locks", P_BLUE, beam(tuple(p0.lerp(p1, 0.46)), tuple(p0.lerp(p1, 0.58)), 0.30, 0.44, e=0.04, side=(0, 0, 1)))
    return s.done()


# =========================================================================== 3: instant
def cam03():
    """2.4 wide, 2.0 deep, 1.8 tall, 2.5 with its flash. The box camera in cream: a big lens in a black ring, the red
    shutter button, a rainbow stripe running down to the slot, a print coming out, a brown flash bar on a neck."""
    c = Cam(3, 2.8)
    add = c.add
    Z0 = 0.14
    ZB, ZT = Z0 + 0.66, Z0 + 1.82
    P_CRM, P_BRN, P_BLK, P_PAPER = c.t(CREAM, 0.45, 0.95), c.t(T1, 0.40, 0.90), c.t(BLACK, 0.40, 0.90), c.t(T6, 0.60, 1.0)
    base = c.body("Body", box(-1.00, 1.00, -1.20, 1.20, Z0, ZB + 0.02, c=0.10, e=0, bottom=0.05), P_CRM)
    hoodb = c.body("Body_Top", slab(ccw([(-0.96, ZB), (0.84, ZB), (0.84, ZT), (0.10, ZT), (-0.96, ZB + 0.58)]), -1.16, 1.16, 0.04), c.t(CREAM, 0.50, 1.0))
    hoodb.seat("Deck", UP, ZT, cutrect(0.47, 0.0, 0.56, 1.90, 0.06), P_BRN, depth=0.05, proud=0.02)
    lz = Z0 + 1.22
    add("Lens_Plate", P_BLK, lathe(FX, 0.0, lz, [(0.60, 0.82), (0.60, 0.90), (0.56, 0.94)], sides=24))
    lens(c, 0.0, lz, 0.92, [(0.14, 0.50, kit.tone(GRAPHITE, lz - 0.5, lz + 0.5, 0.25, 0.70, 0.0), "plain"), (0.11, 0.41, kit.tone(STEEL, lz - 0.5, lz + 0.5, 0.30, 0.85, 0.0), "ring")],
         rim=0.12, glass=0.60)
    add("Buttons", c.t(T2, 0.55, 1.0), knob(FX, -0.84, Z0 + 1.02, 0.83, 0.17, 0.10))
    window(c, hoodb, FX, 0.84, 0.84, Z0 + 1.48, 0.36, 0.30, kit.tone(GLASS, Z0 + 1.3, Z0 + 1.6, 0.15, 0.75, 0.0), "Finder")
    add("Sensor", P_BLK, knob(FX, 0.84, Z0 + 0.98, 0.83, 0.12, 0.06, sides=12))
    for k, cell in enumerate((T2, T3, T5, T4)):                                     # the stripe: red, yellow, green, blue
        y = -0.165 + 0.11 * k
        add("Stripe", c.t(cell, 0.60, 0.95), prism(FX, rect(y, Z0 + 0.50, 0.11, 0.34), 0.99, 1.022), prism(UP, rect(0.93, y, 0.19, 0.11), ZB, ZB + 0.042))
    base.pocket(FX, 1.00, rect(0.0, Z0 + 0.22, 1.90, 0.12), depth=0.22)
    add("Print", P_PAPER, box(0.74, 1.62, -0.84, 0.84, Z0 + 0.19, Z0 + 0.24, e=0))
    picture(c, UPF, 0.0, -1.27, 1.40, 0.50, Z0 + 0.23, Z0 + 0.26, "S1", "Print_Picture")
    add("Flash_Neck", P_BRN, box(0.34, 0.66, -0.28, 0.28, ZT - 0.02, ZT + 0.20, e=0.03))
    fl = c.body("Flash", box(0.24, 0.80, -0.66, 0.66, ZT + 0.18, ZT + 0.70, c=0.08, e=0, top=0.04, bottom=0.04), P_BRN)
    zf = ZT + 0.44
    window(c, fl, FX, 0.80, 0.0, zf, 1.06, 0.36, kit.tone(WHITE, zf - 0.18, zf + 0.18, 0.55, 1.0, 0.0), "Flash_Lamp")
    window(c, hoodb, FK, 0.96, 0.0, ZB + 0.30, 0.50, 0.34, kit.tone(GLASS, ZB + 0.1, ZB + 0.5, 0.10, 0.55, 0.0), "Eyepiece", paint=P_BRN)
    foot_plate(c, P_BRN, -0.50, 0.50, -0.60, 0.60)
    return c.done()


def stand03():
    """A wooden field tripod: twin walnut rails to each brass-shod foot, brass clamps, a turned wooden head with a brass rim."""
    s = Stand(3)
    add, H = s.add, HEIGHT[3]
    P_WOOD, P_BRASS, P_BRN, P_CRM = s.t(WALNUT, 0.45, 0.95), s.t(GOLD, 0.25, 0.80), s.t(T1, 0.40, 0.90), s.t(CREAM, 0.45, 0.95)
    head_plate(s, P_BRN, -0.52, 0.52, -0.62, 0.62)
    add("Head", P_WOOD, lathe(UP, 0, 0, [(0.48, H - 0.44), (0.66, H - 0.36), (0.66, H - 0.20), (0.58, H - 0.10)], sides=16))
    add("Brass", P_BRASS, lathe(UP, 0, 0, [(0.69, H - 0.33), (0.69, H - 0.23)], sides=16), lathe(UP, 0, 0, [(0.40, H - 0.80), (0.40, H - 0.56), (0.30, H - 0.42)], sides=12))
    add("Brass", P_BRASS, knob(FA, 0.0, H - 0.28, 0.64, 0.10, 0.16, sides=10))
    zc = H - 0.66
    for ang in (180.0, 60.0, -60.0):
        a = math.radians(ang)
        d, tn = Vector((math.cos(a), math.sin(a), 0.0)), Vector((-math.sin(a), math.cos(a), 0.0))
        top, foot = Vector((0, 0, zc)) + d * 0.30, d * 1.40 + Vector((0, 0, 0.30))
        for o in (-1, 1):
            add("Legs", P_WOOD, beam(tuple(top + tn * o * 0.20), tuple(foot + tn * o * 0.10), 0.20, 0.26, e=0.035, side=(0, 0, 1)))
        for t, w in ((0.06, 0.70), (0.50, 0.56)):
            m = top.lerp(foot, t)
            add("Brass", P_BRASS, beam(tuple(m - tn * w / 2), tuple(m + tn * w / 2), 0.13, 0.33, e=0.03, side=(0, 0, 1)))
        tip = d * 1.53 + Vector((0, 0, 0.0))
        add("Feet", P_BRASS, spindle(tuple(top.lerp(foot, 0.90)), tuple(tip), [(0.27, 0.0), (0.27, 0.45), (0.08, 1.0)], sides=12))
    return s.done()


def ball(x, y, z, r, sides=8, steps=4):
    """A small sphere (a bubble, a cherry, a rivet head)."""
    sides, steps = max(sides, 12), max(steps, 6)
    prof = [(r * math.sin(math.pi * k / steps), z - r * math.cos(math.pi * k / steps)) for k in range(steps + 1)]
    prof[0], prof[-1] = (0.0, z - r), (0.0, z + r)
    return smooth(lathe(UP, x, y, prof, sides=sides, soft=True, keep=True))


def fin(ang, outline, half):
    """A plate standing on a radius: outline is (distance from the axis, height)."""
    a = math.radians(ang)
    return prism(Frame((0, 0, 0), (math.sin(a), -math.cos(a), 0.0), up=(0, 0, 1)), ccw(list(outline)), -half, half)


def drips(x0, x1, zt, spots, skirt=0.10):
    """An icing or lava skirt along a face: a band hanging `skirt` below zt with drips [(centre, half width, length)]."""
    out = [(x0, zt), (x0, zt - skirt)]
    for xc, hw, ln in spots:
        out += [(xc - hw, zt - skirt), (xc - hw, zt - ln + hw), (xc - hw * 0.5, zt - ln), (xc + hw * 0.5, zt - ln), (xc + hw, zt - ln + hw), (xc + hw, zt - skirt)]
    return ccw(out + [(x1, zt - skirt), (x1, zt)])


def branch(c, group, paint, base, tips, w=0.16):
    """Coral, antler or flame: a trunk from base to the first tip, the other tips forking off its middle."""
    b, t0 = Vector(base), Vector(tips[0])
    c.add(group, paint, beam(tuple(b), tuple(t0), w, w, e=0.03, taper=0.55, c=w * 0.25))
    for k, t in enumerate(tips[1:]):
        m = b.lerp(t0, 0.35 + 0.22 * k)
        c.add(group, paint, beam(tuple(m - (Vector(t) - m).normalized() * 0.04), tuple(t), w * 0.78, w * 0.78, e=0.025, taper=0.55, c=w * 0.2))


# =========================================================================== 4: futuristic
def cam04():
    """3.5 long, 1.6 wide, 2.3 tall. A dark core in angular white armour split by a slanted cyan seam; an octagonal lens
    shroud; a bridge handle with a light bar; a readout in the side armour and a second display raised behind the handle."""
    c = Cam(4, 2.6)
    add = c.add
    Z0 = 0.14
    P_CORE, P_WHT, P_SIL, P_CY, P_DARK = c.t(T3, 0.30, 0.80), c.t(T4, 0.62, 1.0), c.t(T1, 0.40, 0.95), kit.flat(T2, 0.85, 0.0), c.t(BLACK, 0.30, 0.70)
    z = lambda pts: [(x, y + Z0) for x, y in pts]                                   # noqa: E731
    add("Core", P_CORE, slab(ccw(z([(-1.50, 0.22), (-1.22, 0.0), (0.92, 0.0), (1.25, 0.34), (1.25, 1.26), (0.92, 1.55), (-0.92, 1.55), (-1.50, 1.10)])), -0.72, 0.72, 0.03))
    xl = lambda zz, x0: x0 - 0.575 * (zz - 0.07)                                    # noqa: E731  the seam's lean
    rear = z([(-1.44, 0.28), (-1.16, 0.07), (-0.25, 0.07), (xl(1.10, -0.25), 1.10), (-1.44, 1.00)])
    fore = z([(0.0, 0.07), (0.86, 0.07), (1.19, 0.40), (1.19, 1.22), (0.88, 1.49), (xl(1.49, 0.0), 1.49)])
    seam = z([(xl(0.16, -0.165), 0.16), (xl(0.16, -0.085), 0.16), (xl(1.36, -0.085), 1.36), (xl(1.36, -0.165), 1.36)])
    mir = tiers.mirror
    side = c.body("Armour", chamfer(prism(FA, ccw(fore), 0.70, 0.82), width=0.035, where=at(FA, 0.82)), P_WHT)
    add("Armour", P_WHT, chamfer(prism(FA, ccw(rear), 0.70, 0.82), width=0.035, where=at(FA, 0.82)),
        *[chamfer(prism(FF, ccw(mir(o)), 0.70, 0.82), width=0.035, where=at(FF, 0.82)) for o in (fore, rear)])
    add("Glow", P_CY, prism(FA, ccw(seam), 0.70, 0.748), prism(FF, ccw(mir(seam)), 0.70, 0.748))
    screen(c, side, FA, 0.82, 0.50, Z0 + 0.80, 0.98, 0.56, "S1", bezel=0.06)
    lz = Z0 + 0.80
    add("Shroud_Back", P_CORE, prism(FX, poly(0, lz, 0.93, 8, 22.5), 1.10, 1.30))
    add("Shroud", P_WHT, chamfer(ring(FX, poly(0, lz, 0.98, 8, 22.5), poly(0, lz, 0.78, 8, 22.5), 1.22, 2.00), width=0.04, where=at(FX, 2.00)))
    bt = lambda cell, lo, hi: kit.tone(cell, lz - 0.7, lz + 0.7, lo, hi, 0.0)                      # noqa: E731
    lens(c, 0.0, lz, 1.28, [(0.20, 0.70, bt(T3, 0.25, 0.75), "plain"), (0.10, 0.66, P_CY, "glow"), (0.20, 0.62, bt(T1, 0.30, 0.85), "plain")], rim=0.14, glass=0.66)
    # the bridge handle with its light bar, and the display on an arm behind it
    add("Handle", P_WHT, chamfer(ring(FA, ccw(z([(-1.02, 1.50), (-0.78, 2.12), (0.72, 2.12), (1.00, 1.50)])), ccw(z([(-0.70, 1.50), (-0.56, 1.84), (0.52, 1.84), (0.68, 1.50)])), -0.24, 0.24), width=0.035))
    add("Glow", P_CY, prism(UP, cutrect(-0.03, 0.0, 1.10, 0.20, 0.04), Z0 + 2.10, Z0 + 2.145))
    zs = Z0 + 2.02
    add("Arm", P_SIL, beam((-0.80, 0.0, Z0 + 1.70), (-1.22, 0.0, zs), 0.19, 0.19, e=0.04))
    add("Display", P_DARK, chamfer(prism(FK, cutrect(0.0, zs, 1.16, 0.72, 0.07), 1.17, 1.24), width=0.025))
    picture(c, FK, 0.0, zs, 1.00, 0.56, 1.20, 1.262, "S2")
    # a battery behind, a grip on the far side, lit thrust plates underneath
    add("Battery", P_SIL, box(-1.78, -1.46, -0.52, 0.52, Z0 + 0.26, Z0 + 0.98, c=0.08, e=0, top=0.04, bottom=0.04))
    add("Glow", P_CY, prism(FK, rect(0.0, Z0 + 0.62, 0.60, 0.10), 1.76, 1.805))
    add("Grip", P_SIL, box(-0.45, 0.55, 0.80, 1.06, Z0 + 0.28, Z0 + 1.14, c=0.10, e=0, top=0.04, bottom=0.04))
    add("Glow", P_CY, prism(FF, rect(-0.05, Z0 + 0.71, 0.56, 0.09), 1.04, 1.085))
    foot_plate(c, P_SIL, -0.55, 0.55, -0.50, 0.50)
    return c.done()


def stand04():
    """A pedestal, not a tripod: three armour fins with light lines on a hex hub, a telescoping octagonal column in a
    stabiliser ring, and a gimbal fork that carries the camera between two lit pivots."""
    s = Stand(4)
    add, H = s.add, HEIGHT[4]
    P_WHT, P_SIL, P_CORE, P_CY = s.t(T4, 0.62, 1.0), s.t(T1, 0.40, 0.95), s.t(T3, 0.30, 0.80), kit.flat(T2, 0.85, 0.0)
    for ang in (180.0, 60.0, -60.0):
        add("Fins", P_WHT, chamfer(fin(ang, [(0.28, 0.035), (1.46, 0.035), (1.58, 0.14), (1.34, 0.32), (0.50, 1.02), (0.28, 1.02)], 0.12), width=0.03))
        add("Glow", P_CY, fin(ang, [(0.58, 0.905), (1.30, 0.305), (1.30, 0.392), (0.58, 0.992)], 0.05))
        a = math.radians(ang)
        add("Feet", P_CORE, lathe(UP, 1.44 * math.cos(a), 1.44 * math.sin(a), [(0.24, 0.0), (0.24, 0.07), (0.18, 0.11)], sides=6))
    add("Hub", P_CORE, lathe(UP, 0, 0, [(0.46, 0.06), (0.46, 1.10), (0.36, 1.20)], sides=6))
    add("Column", P_WHT, lathe(UP, 0, 0, [(0.27, 1.12), (0.27, H - 1.10), (0.22, H - 1.04)], sides=8))
    add("Glow", P_CY, lathe(UP, 0, 0, [(0.20, H - 1.08), (0.20, H - 0.96)], sides=8))
    add("Column_Upper", P_SIL, lathe(UP, 0, 0, [(0.17, H - 1.00), (0.17, H - 0.66)], sides=8))
    zr = 1.62
    add("Ring", P_SIL, chamfer(ring(UP, ngon(0, 0, 0.73, 16), ngon(0, 0, 0.54, 16), zr - 0.085, zr + 0.085), width=0.03))
    for k in range(3):
        a = math.radians(60 + 120 * k)
        add("Ring", P_SIL, beam((0.22 * math.cos(a), 0.22 * math.sin(a), zr), (0.60 * math.cos(a), 0.60 * math.sin(a), zr), 0.13, 0.11, e=0.03))
    add("Fork", P_WHT, box(-0.22, 0.22, -0.74, 0.74, H - 0.72, H - 0.52, c=0.06, e=0, bottom=0.04),
        *[box(-0.20, 0.20, sy * 0.74 - 0.09, sy * 0.74 + 0.09, H - 0.60, H - 0.02, e=0.03) for sy in (-1, 1)])
    add("Glow", P_CY, disc(FA, 0.0, H - 0.22, 0.82, 0.865, 0.11, 8), disc(FF, 0.0, H - 0.22, 0.82, 0.865, 0.11, 8))
    add("Cradle", P_CORE, box(-0.30, 0.30, -0.66, 0.66, H - 0.34, H - 0.10, e=0.03))
    head_plate(s, P_SIL, -0.52, 0.52, -0.56, 0.56)
    return s.done()


# =========================================================================== 5: toxic reactor
def bent(points, r, radius=0.18, sides=12):
    """A pipe along a polyline with its corners rounded."""
    return kit.pipe(kit.fillet(points, radius, 4), r, sides)


def bolts(fr, cx, cy, radius, n, d, r=0.06, h=0.05, turn=0.0):
    """Hexagonal bolt heads on a circle (hexagons on purpose)."""
    return [_knob(fr, cx + radius * math.cos(math.radians(turn + 360 * k / n)), cy + radius * math.sin(math.radians(turn + 360 * k / n)), d, r, h, sides=6) for k in range(n)]


def dome(x, y, z, r, tall=1.0, steps=5, sides=16):
    """A smooth dome standing on z."""
    prof = [(r * math.cos(math.pi / 2 * k / steps), z + tall * r * math.sin(math.pi / 2 * k / steps)) for k in range(steps + 1)]
    prof[-1] = (0.0, z + tall * r)
    return smooth(lathe(UP, x, y, prof, sides=sides, soft=True, keep=True))


def tank(c, x, y, z0, z1, r, level, glass="Tank_Glass", fluid=None, glow=None, bubbles=()):
    """A containment chamber: a glass cylinder (a see-through material of its own), the fluid standing in it, bubbles on top."""
    c.add(glass, None, lathe(UP, x, y, [(r, z0), (r, z1)], sides=16))
    zf = z0 + (z1 - z0) * level
    c.add("Fluid", fluid, lathe(UP, x, y, [(r - 0.07, z0 + 0.02), (r - 0.07, zf)], sides=16))
    c.add("Fluid_Top", glow, lathe(UP, x, y, [(r - 0.10, zf - 0.02), (r - 0.10, zf + 0.03)], sides=16))
    for dx, dy, dz, br in bubbles:
        c.add("Fluid_Top", glow, ball(x + dx, y + dy, zf + dz, br))


def cam05():
    """3.4 long, 2.9 wide with its chambers, 2.9 tall. A reactor that films: a dark steel block in bolted, reinforced
    panels; a tall containment chamber of green fluid on the show side between flanged collars and tie rods, two
    smaller ones on the far side; a glass-domed core on top under a yellow roll bar; copper pipes from chamber to
    core and from core to lens; a flanged, bolted lens port with a lit ring; a gauge, hazard stripes, a valve wheel."""
    c = Cam(5, 3.2)
    add = c.add
    Z0 = 0.14
    ZT, lz = Z0 + 1.90, Z0 + 0.98
    P_GLOW, P_FLUID, P_YEL, P_STEEL, P_PANEL, P_DEEP, P_COP = (kit.flat(T1, 0.80, 0.0), kit.tone(T1, Z0, ZT, 0.10, 0.75, 0.0), c.t(T2, 0.45, 0.95), c.t(T3, 0.30, 0.90),
                                                               c.t(T4, 0.40, 0.95), c.t(T5, 0.40, 0.95), c.t(T6, 0.40, 0.95))
    c.add("Body", P_STEEL, box(-1.30, 0.85, -0.95, 0.95, Z0, ZT, c=0.12, e=0, top=0.06, bottom=0.06))
    add("Skid", P_YEL, box(-1.335, 0.885, -0.985, 0.985, Z0 + 0.07, Z0 + 0.22, c=0.13, e=0))
    # the reinforced panels, bolted at their corners; the gauge and a hazard stripe on the show side, the trefoil on the far side
    px, pz, pw, ph = 0.27, Z0 + 1.06, 0.86, 1.44
    for fr, m in ((FA, 1), (FF, -1)):
        add("Panels", P_PANEL, chamfer(prism(fr, cutrect(m * px, pz, pw, ph, 0.10), 0.93, 1.05), width=0.04, where=at(fr, 1.05)))
        add("Bolts", P_STEEL, *[_knob(fr, m * px + sx * (pw / 2 - 0.10), pz + sz * (ph / 2 - 0.10), 1.04, 0.06, 0.05, sides=6) for sx in (-1, 1) for sz in (-1, 1)])
    add("Gauge_Bezel", P_STEEL, chamfer(prism(FA, cutrect(px, Z0 + 1.34, 0.78, 0.50, 0.06), 1.03, 1.11), width=0.025, where=at(FA, 1.11)))
    picture(c, FA, px, Z0 + 1.34, 0.64, 0.34, 1.09, 1.132, "S1", "Gauge")
    picture(c, FA, px, Z0 + 0.66, 0.62, 0.24, 1.03, 1.072, "S2", "Hazard")
    tx, tz = -0.27, Z0 + 1.10
    add("Trefoil_Disc", P_YEL, lathe(FF, tx, tz, [(0.34, 1.03), (0.34, 1.09)], sides=16))
    add("Trefoil", P_STEEL, lathe(FF, tx, tz, [(0.07, 1.07), (0.07, 1.125)], sides=12),
        *[prism(FF, ccw(list(piece)), 1.07, 1.125) for k in range(3) for piece in arc(tx, tz, 0.12, 0.29, 90 + 120 * k - 30, 90 + 120 * k + 30)])
    picture(c, FF, tx, Z0 + 0.56, 0.62, 0.24, 1.03, 1.072, "S2", "Hazard")
    # the containment chamber on the show side: glass between two flanged collars, four tie rods, a leak
    ax, ay = -0.76, -0.95
    tank(c, ax, ay, Z0 + 0.38, Z0 + 1.58, 0.45, 0.68, fluid=P_FLUID, glow=P_GLOW, bubbles=((0.10, -0.16, 0.04, 0.10), (-0.14, -0.10, 0.10, 0.07), (0.02, -0.26, 0.20, 0.06)))
    add("Collars", P_STEEL, lathe(UP, ax, ay, [(0.52, Z0 + 0.14), (0.52, Z0 + 0.34), (0.47, Z0 + 0.42)], sides=16), lathe(UP, ax, ay, [(0.47, Z0 + 1.54), (0.52, Z0 + 1.62), (0.52, Z0 + 1.82)], sides=16))
    add("Collar_Bands", P_YEL, lathe(UP, ax, ay, [(0.55, Z0 + 0.20), (0.55, Z0 + 0.28)], sides=16), lathe(UP, ax, ay, [(0.55, Z0 + 1.68), (0.55, Z0 + 1.76)], sides=16))
    for ang in (205, 250, 290, 335):
        a = math.radians(ang)
        add("Tie_Rods", P_PANEL, lathe(UP, ax + 0.50 * math.cos(a), ay + 0.50 * math.sin(a), [(0.05, Z0 + 0.32), (0.05, Z0 + 1.64)], sides=8))
    add("Ooze", P_GLOW, prism(FA, drips(-0.96, -0.56, Z0 + 0.24, ((-0.86, 0.06, 0.20), (-0.66, 0.05, 0.15)), skirt=0.05), 1.38, 1.45))
    # two smaller chambers on the far side, between manifolds
    for x, lv in ((-0.50, 0.55), (-1.00, 0.80)):
        tank(c, x, 0.98, Z0 + 0.50, Z0 + 1.48, 0.25, lv, fluid=P_FLUID, glow=P_GLOW)
    add("Collars", P_STEEL, box(-1.29, -0.21, 0.90, 1.26, Z0 + 0.28, Z0 + 0.54, c=0.07, e=0, top=0.03), box(-1.29, -0.21, 0.90, 1.26, Z0 + 1.44, Z0 + 1.70, c=0.07, e=0, bottom=0.03))
    add("Collar_Bands", P_YEL, box(-1.315, -0.185, 0.93, 1.285, Z0 + 0.36, Z0 + 0.44, c=0.08, e=0), box(-1.315, -0.185, 0.93, 1.285, Z0 + 1.54, Z0 + 1.62, c=0.08, e=0))
    # the core on top: a bolted flange, a glass dome over the lit fluid, a roll bar across it; two vent stacks behind
    cx = -0.06
    add("Core_Flange", P_PANEL, lathe(UP, cx, 0, [(0.74, ZT - 0.02), (0.74, ZT + 0.14)], sides=16), lathe(UP, cx, 0, [(0.56, ZT + 0.12), (0.56, ZT + 0.26), (0.50, ZT + 0.30)], sides=16))
    add("Bolts", P_STEEL, *bolts(UP, cx, 0, 0.65, 8, ZT + 0.13, r=0.055, h=0.05, turn=22.5))
    add("Tank_Glass", None, dome(cx, 0, ZT + 0.26, 0.50, tall=1.0))
    add("Fluid_Top", P_GLOW, dome(cx, 0, ZT + 0.20, 0.40, tall=1.10))
    add("Roll_Bar", P_YEL, bent([(cx, -0.84, ZT - 0.04), (cx, -0.84, ZT + 1.00), (cx, 0.84, ZT + 1.00), (cx, 0.84, ZT - 0.04)], 0.095, radius=0.34))
    add("Roll_Bar_Feet", P_STEEL, *[lathe(UP, cx, sy * 0.84, [(0.16, ZT - 0.02), (0.16, ZT + 0.07)], sides=12) for sy in (-1, 1)])
    for sy in (-1, 1):
        add("Stacks", P_STEEL, lathe(UP, -1.04, sy * 0.58, [(0.21, ZT - 0.02), (0.21, ZT + 0.48), (0.26, ZT + 0.54), (0.26, ZT + 0.66)], sides=14))
        add("Collar_Bands", P_YEL, lathe(UP, -1.04, sy * 0.58, [(0.235, ZT + 0.20), (0.235, ZT + 0.30)], sides=14))
        add("Fluid_Top", P_GLOW, lathe(UP, -1.04, sy * 0.58, [(0.19, ZT + 0.60), (0.19, ZT + 0.685)], sides=14))
    # copper pipework: chamber to core, core to lens
    add("Pipes", P_COP, bent([(ax, -1.04, ZT - 0.14), (ax, -1.04, ZT + 0.40), (-0.54, -0.48, ZT + 0.40), (-0.54, -0.48, ZT + 0.06)], 0.09, radius=0.16),
        bent([(0.50, 0.48, ZT - 0.10), (0.50, 0.48, ZT + 0.24), (1.04, 0.48, ZT + 0.24), (1.04, 0.48, lz + 0.42)], 0.085, radius=0.16),
        bent([(-0.75, 1.10, Z0 + 1.66), (-0.75, 1.10, ZT + 0.22), (-0.86, 0.62, ZT + 0.22)], 0.075, radius=0.14))
    add("Pipe_Joints", P_YEL, lathe(UP, ax, -1.04, [(0.125, ZT - 0.10), (0.125, ZT + 0.02)], sides=12), lathe(UP, 0.50, 0.48, [(0.12, ZT - 0.02), (0.12, ZT + 0.08)], sides=12))
    # behind: a valve wheel over a bolted hatch with a hazard stripe
    zw = Z0 + 1.30
    add("Valve", P_YEL, chamfer(ring(FK, ngon(0, zw, 0.36, 16), ngon(0, zw, 0.25, 16), 1.46, 1.55), width=0.025), *[prism(FK, kit.spoke(0, zw, math.radians(45 + 90 * k), 0.06, 0.28, 0.10), 1.47, 1.54) for k in range(4)])
    add("Valve_Stem", P_STEEL, lathe(FK, 0, zw, [(0.16, 1.28), (0.16, 1.36), (0.10, 1.40), (0.10, 1.58), (0.07, 1.62)], sides=12))
    add("Hatch", P_PANEL, chamfer(prism(FK, cutrect(0, Z0 + 0.54, 1.36, 0.60, 0.08), 1.28, 1.39), width=0.04, where=at(FK, 1.39)))
    add("Bolts", P_STEEL, *[_knob(FK, sx * 0.56, Z0 + 0.54 + sz * 0.18, 1.38, 0.06, 0.05, sides=6) for sx in (-1, 1) for sz in (-1, 1)])
    picture(c, FK, 0.0, Z0 + 0.54, 0.80, 0.28, 1.37, 1.412, "S2", "Hazard")
    # the lens port: a bolted flange, a lit ring, a ribbed stage, a yellow ring
    bt = lambda cell, lo, hi: kit.tone(cell, lz - 0.8, lz + 0.8, lo, hi, 0.0)                      # noqa: E731
    add("Port_Flange", P_PANEL, lathe(FX, 0.0, lz, [(0.90, 0.83), (0.90, 0.98)], sides=18))
    add("Bolts", P_STEEL, *bolts(FX, 0.0, lz, 0.81, 8, 0.97, r=0.055, h=0.05, turn=22.5))
    lens(c, 0.0, lz, 0.96, [(0.26, 0.70, bt(T3, 0.25, 0.85), "plain"), (0.10, 0.74, P_GLOW, "glow"), (0.24, 0.70, bt(T4, 0.35, 0.95), "ribs"), (0.10, 0.74, bt(T2, 0.45, 0.95), "ring"),
                            (0.20, 0.64, bt(T3, 0.25, 0.85), "plain")], rim=0.14)
    foot_plate(c, P_PANEL, -0.75, 0.45, -0.55, 0.55)
    return c.done()


def stand05():
    """A reactor pedestal: a heavy round base with a hazard rim on four outriggers, a bolted drum with a valve wheel, a
    glass column of fluid between the drum and a collar inside three steel pillars, copper pipes up to the head, and a
    waste drum leaking beside it."""
    s = Stand(5)
    add, H = s.add, HEIGHT[5]
    P_GLOW, P_FLUID, P_YEL, P_STEEL, P_PANEL, P_DEEP, P_COP = (kit.flat(T1, 0.80, 0.0), kit.tone(T1, 0.6, H - 0.9, 0.10, 0.75, 0.0), s.t(T2, 0.45, 0.95), s.t(T3, 0.30, 0.90),
                                                               s.t(T4, 0.40, 0.95), s.t(T5, 0.40, 0.95), s.t(T6, 0.40, 0.95))
    add("Base", P_STEEL, lathe(UP, 0, 0, [(1.30, 0.0), (1.30, 0.18), (1.18, 0.30)], sides=18))
    add("Base_Rim", P_YEL, lathe(UP, 0, 0, [(1.335, 0.05), (1.335, 0.14)], sides=18))
    for k in range(4):
        a = math.radians(45 + 90 * k)
        d = Vector((math.cos(a), math.sin(a), 0.0))
        add("Outriggers", P_PANEL, beam(tuple(d * 0.90 + Vector((0, 0, 0.13))), tuple(d * 1.62 + Vector((0, 0, 0.13))), 0.40, 0.22, e=0.04, side=(0, 0, 1)))
        add("Pads", P_YEL, lathe(UP, d.x * 1.60, d.y * 1.60, [(0.25, 0.0), (0.25, 0.10), (0.19, 0.30), (0.19, 0.36)], sides=12))
    add("Drum", P_PANEL, lathe(UP, 0, 0, [(0.80, 0.26), (0.80, 0.74), (0.66, 0.88)], sides=18))
    add("Bolts", P_STEEL, *bolts(UP, 0, 0, 0.95, 8, 0.29, r=0.06, h=0.05, turn=0.0))
    add("Drum_Band", P_YEL, lathe(UP, 0, 0, [(0.83, 0.42), (0.83, 0.54)], sides=18))
    zc0, zc1 = 0.84, H - 1.00
    s.add("Tank_Glass", None, lathe(UP, 0, 0, [(0.50, zc0), (0.50, zc1)], sides=18))
    zf = zc0 + (zc1 - zc0) * 0.72
    add("Fluid", P_FLUID, lathe(UP, 0, 0, [(0.42, zc0 + 0.02), (0.42, zf)], sides=18))
    add("Fluid_Top", P_GLOW, lathe(UP, 0, 0, [(0.39, zf - 0.02), (0.39, zf + 0.03)], sides=18), ball(0.12, -0.10, zf + 0.05, 0.11), ball(-0.14, 0.08, zf + 0.12, 0.08), ball(0.02, 0.18, zf + 0.22, 0.06))
    add("Collar", P_PANEL, lathe(UP, 0, 0, [(0.58, zc1 - 0.06), (0.72, zc1 + 0.04), (0.72, H - 0.72), (0.58, H - 0.62)], sides=18))
    add("Drum_Band", P_YEL, lathe(UP, 0, 0, [(0.75, H - 0.90), (0.75, H - 0.80)], sides=18))
    for ang in (30.0, 150.0, 270.0):
        a = math.radians(ang)
        x, y = 0.68 * math.cos(a), 0.68 * math.sin(a)
        add("Pillars", P_STEEL, box(x - 0.10, x + 0.10, y - 0.10, y + 0.10, 0.70, zc1 + 0.02, c=0.04, e=0))
        add("Pillar_Clamps", P_YEL, box(x - 0.135, x + 0.135, y - 0.135, y + 0.135, 1.36, 1.56, c=0.05, e=0))
    add("Pipes", P_COP, bent([(0.0, 0.74, 0.50), (0.0, 1.00, 0.50), (0.0, 1.00, H - 0.78), (0.0, 0.66, H - 0.78)], 0.085, radius=0.16),
        bent([(-0.74, 0.0, 0.60), (-0.98, 0.0, 0.60), (-0.98, 0.0, H - 0.84), (-0.66, 0.0, H - 0.84)], 0.085, radius=0.16))
    zw = 0.58
    add("Valve", P_YEL, chamfer(ring(FA, ngon(0.30, zw, 0.27, 16), ngon(0.30, zw, 0.18, 16), 0.92, 1.00), width=0.02), *[prism(FA, kit.spoke(0.30, zw, math.radians(45 + 90 * k), 0.05, 0.21, 0.08), 0.93, 0.99) for k in range(4)])
    add("Valve_Stem", P_STEEL, lathe(FA, 0.30, zw, [(0.08, 0.74), (0.08, 1.03), (0.05, 1.06)], sides=12))
    add("Head", P_STEEL, box(-0.52, 0.52, -0.52, 0.52, H - 0.66, H - 0.10, c=0.12, e=0, bottom=0.06))
    for fr in (FA, FF):
        picture(s, fr, 0.0, H - 0.36, 0.70, 0.24, 0.51, 0.552, "S2", "Hazard")
    # the waste drum and what it leaks
    bx, by = 0.86, -0.70
    add("Barrel", P_YEL, lathe(UP, bx, by, [(0.25, 0.28), (0.27, 0.32), (0.27, 0.84), (0.25, 0.88)], sides=14))
    add("Barrel_Hoops", P_STEEL, lathe(UP, bx, by, [(0.29, 0.44), (0.29, 0.50)], sides=14), lathe(UP, bx, by, [(0.29, 0.68), (0.29, 0.74)], sides=14), lathe(UP, bx, by, [(0.20, 0.86), (0.20, 0.915)], sides=14))
    add("Ooze", P_GLOW, prism(UP, rocky(bx + 0.02, by - 0.02, 0.40, 9, 0.6, amp=0.16), 0.24, 0.325), prism(UP, rocky(bx - 0.46, by + 0.02, 0.17, 7, 2.0, amp=0.12), 0.24, 0.325),
        lathe(UP, bx, by, [(0.12, 0.90), (0.12, 0.94)], sides=10))
    head_plate(s, P_PANEL, -0.75, 0.45, -0.55, 0.55)
    return s.done()


# =========================================================================== 6: chocolate
def cam06():
    """3.4 long with its hood, 2.1 wide, 2.9 tall with its topping. Built in layers like a filled bar: dark chocolate,
    wafer with a cream line, milk chocolate moulded in segments, and cream icing running down every side. A biscuit hood
    round a chocolate lens with a cream ring, two pieces of a bar and a wafer roll stuck in the icing, a swirl of cream
    with one cherry, a biscuit dial."""
    c = Cam(6, 3.1)
    add = c.add
    Z0 = 0.14
    Z1, Z2, ZI = Z0 + 0.50, Z0 + 0.82, Z0 + 1.52
    P_MILK, P_DARKC, P_WAFER, P_CREAM, P_PINK, P_CHERRY = c.t(T1, 0.40, 0.95), c.t(T2, 0.40, 0.95), c.t(T3, 0.45, 0.95), c.t(T4, 0.55, 1.0), c.t(T5, 0.50, 0.95), c.t(T6, 0.45, 0.95)
    add("Chocolate_Dark", P_DARKC, box(-1.30, 1.00, -1.00, 1.00, Z0, Z1 + 0.02, c=0.10, e=0, bottom=0.06))
    add("Wafer", P_WAFER, box(-1.25, 0.95, -0.95, 0.95, Z1, Z2 + 0.02, c=0.08, e=0))
    add("Cream", P_CREAM, box(-1.275, 0.975, -0.975, 0.975, Z1 + 0.125, Z1 + 0.215, c=0.09, e=0))
    add("Chocolate", P_MILK, box(-1.30, 1.00, -1.00, 1.00, Z2, ZI + 0.02, c=0.10, e=0))
    for fr, a0, n, face in ((FA, -1.07, 3, 1.00), (FF, -0.77, 3, 1.00)):                          # the moulded segments on both long sides
        for k in range(n):
            add("Segments", P_MILK, chamfer(prism(fr, cutrect(a0 + 0.62 * k, Z2 + 0.31, 0.54, 0.40, 0.04), face - 0.02, face + 0.075), width=0.045, where=at(fr, face + 0.075)))
    add("Icing", P_CREAM, box(-1.36, 1.06, -1.06, 1.06, ZI, ZI + 0.20, c=0.14, e=0, top=0.06))
    skirt = lambda fr, a0, a1, spots, face: add("Icing", P_CREAM, chamfer(prism(fr, drips(a0, a1, ZI + 0.03, spots), face - 0.03, face + 0.105), width=0.025, where=at(fr, face + 0.105)))   # noqa: E731
    skirt(FA, -1.24, 0.94, ((-0.98, 0.10, 0.50), (-0.52, 0.13, 0.86), (-0.06, 0.09, 0.42), (0.36, 0.12, 0.66), (0.74, 0.08, 0.36)), 1.00)
    skirt(FF, -0.94, 1.24, ((-0.66, 0.10, 0.46), (-0.20, 0.12, 0.74), (0.30, 0.09, 0.40), (0.78, 0.13, 0.92), (1.08, 0.07, 0.34)), 1.00)
    skirt(FX, -0.94, 0.94, ((-0.70, 0.09, 0.44), (0.72, 0.10, 0.52)), 1.00)
    skirt(FK, -0.94, 0.94, ((-0.62, 0.11, 0.70), (-0.14, 0.08, 0.38), (0.44, 0.12, 0.56)), 1.30)
    # the lens: a chocolate barrel with a cream ring inside a biscuit hood
    lz = Z0 + 0.84
    bt = lambda cell, lo, hi: kit.tone(cell, lz - 0.8, lz + 0.8, lo, hi, 0.0)                      # noqa: E731
    lens(c, 0.0, lz, 0.98, [(0.22, 0.62, bt(T2, 0.35, 0.90), "plain"), (0.12, 0.66, bt(T4, 0.55, 1.0), "ring"), (0.22, 0.58, bt(T1, 0.35, 0.90), "plain")], rim=0.14, glass=0.64)
    hood(c, "Hood", P_WAFER, 1.22, 2.02, 0.0, lz, (1.44, 1.30), (1.96, 1.64), t=0.11, back=0.12, corner=0.16, inner=bt(T2, 0.25, 0.60))
    add("Hood_Band", P_CREAM, chamfer(ring(FX, cutrect(0, lz, 2.02, 1.70, 0.19), cutrect(0, lz, 1.80, 1.48, 0.13), 1.80, 1.93), width=0.025))
    # in the icing: two pieces of a bar, a wafer roll, sprinkles, a swirl of cream with a cherry
    for p0, p1, w in (((-0.78, -0.34, ZI + 0.10), (-1.02, -0.40, ZI + 0.98), 0.66), ((-0.46, 0.34, ZI + 0.10), (-0.22, 0.50, ZI + 0.86), 0.58)):
        add("Bar_Pieces", P_DARKC, beam(p0, p1, 0.20, w, e=0.035, side=(0, 1, 0)))
    add("Wafer_Roll", P_WAFER, spindle((-0.98, 0.52, ZI + 0.12), (-1.16, 0.74, ZI + 1.08), [(0.15, 0.0), (0.15, 1.0)], sides=10))
    add("Wafer_Roll_Bands", P_DARKC, *[spindle((-0.98, 0.52, ZI + 0.12), (-1.16, 0.74, ZI + 1.08), [(0.185, t), (0.185, t + 0.10)], sides=10) for t in (0.34, 0.58, 0.82)])
    sx, sy = 0.40, -0.10
    for k, (r, h0) in enumerate(((0.46, 0.0), (0.36, 0.17), (0.25, 0.33), (0.14, 0.47))):
        add("Swirl", P_CREAM, lathe(UP, sx, sy, [(r - 0.07, ZI + 0.18 + h0), (r, ZI + 0.26 + h0), (r - 0.05, ZI + 0.38 + h0)], sides=10, soft=True))
    add("Cherry", P_CHERRY, ball(sx, sy, ZI + 0.99, 0.17))
    add("Cherry_Stalk", P_DARKC, beam((sx, sy, ZI + 1.12), (sx + 0.12, sy + 0.06, ZI + 1.40), 0.075, 0.075, e=0))
    for k, (x, y, turn, cell) in enumerate(((0.86, 0.62, 30, T5), (0.78, -0.72, 110, T3), (-0.06, 0.80, 70, T5), (0.10, -0.74, 160, T6), (-1.16, -0.02, 20, T5), (0.90, 0.10, 95, T3))):
        a = math.radians(turn)
        add("Sprinkles", c.t(cell, 0.60, 1.0), beam((x - 0.10 * math.cos(a), y - 0.10 * math.sin(a), ZI + 0.215), (x + 0.10 * math.cos(a), y + 0.10 * math.sin(a), ZI + 0.225), 0.10, 0.10, e=0.02))
    # behind: a wafer eyepiece; on the far side: a biscuit dial with a cream middle
    add("Eyepiece", P_WAFER, lathe(FK, 0.0, Z0 + 1.10, [(0.30, 1.28), (0.30, 1.62), (0.34, 1.66), (0.34, 1.76)], sides=14))
    add("Eyepiece_Glass", kit.tone(GLASS, Z0 + 0.9, Z0 + 1.3, 0.10, 0.55, 0.0), lathe(FK, 0.0, Z0 + 1.10, [(0.24, 1.70), (0.24, 1.735)], sides=14))
    add("Dial", P_WAFER, ribbed(FF, 0.52, Z0 + 0.36, 0.30, 12, 0.98, 1.12, depth=0.04, inner=0.14), lathe(FF, 0.52, Z0 + 0.36, [(0.22, 0.94), (0.22, 1.10)], sides=12))
    add("Dial_Cream", P_CREAM, knob(FF, 0.52, Z0 + 0.36, 1.09, 0.13, 0.07, sides=12))
    foot_plate(c, P_DARKC, -0.60, 0.50, -0.50, 0.50)
    return c.done()


def stand06():
    """Three wafer rolls dipped in chocolate, pushed through a glazed ring doughnut that braces them, under a biscuit
    with chocolate melting over its edge."""
    s = Stand(6)
    add, H = s.add, HEIGHT[6]
    P_MILK, P_DARKC, P_WAFER, P_CREAM, P_PINK = s.t(T1, 0.40, 0.95), s.t(T2, 0.40, 0.95), s.t(T3, 0.45, 0.95), s.t(T4, 0.55, 1.0), s.t(T5, 0.50, 0.95)
    head_plate(s, P_CREAM, -0.60, 0.50, -0.50, 0.50)
    add("Biscuit", P_WAFER, chamfer(lathe(UP, 0, 0, [(0.86, H - 0.38), (0.86, H - 0.14)], sides=14), width=0.04))
    add("Melt", P_DARKC, lathe(UP, 0, 0, [(0.76, H - 0.16), (0.76, H - 0.075)], sides=14))
    for k in range(5):
        a = math.radians(20 + 72 * k)
        ln = (0.30, 0.52, 0.24, 0.44, 0.34)[k]
        add("Melt", P_DARKC, chamfer(prism(Frame((0, 0, 0), (math.cos(a), math.sin(a), 0.0), up=(0, 0, 1)), drips(-0.16, 0.16, H - 0.10, ((0.0, 0.10, ln),), skirt=0.04), 0.80, 0.905), width=0.02))
    zc = H - 0.52
    add("Crown", P_MILK, lathe(UP, 0, 0, [(0.52, zc - 0.22), (0.60, zc - 0.10), (0.60, zc + 0.10), (0.48, zc + 0.18)], sides=12))
    for ang in (180.0, 60.0, -60.0):
        a = math.radians(ang)
        d = Vector((math.cos(a), math.sin(a), 0.0))
        top, foot = Vector((0, 0, zc)) + d * 0.32, d * 1.40 + Vector((0, 0, 0.06))
        add("Legs", P_WAFER, spindle(tuple(top), tuple(foot), [(0.21, 0.0), (0.21, 0.985)], sides=10))
        add("Leg_Bands", P_MILK, *[spindle(tuple(top), tuple(foot), [(0.24, t), (0.24, t + 0.06)], sides=10) for t in (0.14, 0.30, 0.62)])
        add("Dip", P_DARKC, spindle(tuple(top), tuple(foot), [(0.26, 0.76), (0.285, 0.80), (0.285, 0.98), (0.235, 1.0)], sides=10))
    zd = zc * 0.50
    add("Doughnut", P_WAFER, lathe(UP, 0, 0, [(0.56, zd - 0.17), (0.98, zd - 0.17), (1.12, zd - 0.05), (1.12, zd + 0.07), (0.98, zd + 0.18), (0.56, zd + 0.18)], sides=14))
    add("Glaze", P_PINK, chamfer(ring(UP, ngon(0, 0, 1.04, 18), ngon(0, 0, 0.46, 18), zd + 0.12, zd + 0.25), width=0.04, where=at(UP, zd + 0.25)))
    add("Doughnut_Hole", P_DARKC, lathe(UP, 0, 0, [(0.50, zd - 0.12), (0.50, zd + 0.14)], sides=14))
    return s.done()


def bone(p0, p1, r=0.11, knob_r=None, sides=12):
    """A long bone between two points: a shaft that swells to a double knuckle at each end. Returns its pieces."""
    a, b = Vector(p0), Vector(p1)
    k = knob_r or r * 1.75
    n = (b - a).normalized()
    side = n.cross(Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))).normalized()
    out = [smooth(spindle(tuple(a), tuple(b), [(r * 1.45, 0.02), (r * 1.2, 0.10), (r, 0.24), (r, 0.76), (r * 1.2, 0.90), (r * 1.45, 0.98)], sides=sides, soft=True))]
    for end in (a + n * k * 0.6, b - n * k * 0.6):
        out += [ball(*(end + side * o * k * 0.62), k) for o in (-1, 1)]
    return out


def mirror_y(pts):
    """A front-face outline mirrored left to right, still counter-clockwise."""
    return [(-a, b) for a, b in reversed(pts)]


# =========================================================================== 7: skull
def cam07():
    """3.1 long, 2.2 wide, 3.9 tall with its reels. The camera is a skull: a smooth cranium with cut eye sockets (a
    purple light deep in each) and nose, brow ridges and cheekbones, an upper jaw with fangs, and a hinged lower jaw.
    The lens comes out of the open mouth. What makes it a camera is fitted round it: an iron chassis it sits in, an
    iron strap over the crown carrying the magazine and two reels, a monitor in the chassis, a bone for a handle, a
    spine down the back, an eyepiece."""
    c = Cam(7, 4.0)
    add = c.add
    Z0 = 0.14
    P_BONE, P_TOOTH, P_GLOW, P_IRON, P_PURP, P_SHADE = c.t(T1, 0.40, 1.0), c.t(T1, 0.70, 1.0), kit.flat(T2, 0.80, 0.0), c.t(T3, 0.30, 0.85), c.t(T4, 0.40, 0.95), c.t(T5, 0.35, 0.90)
    cx, zc, rx, ry, rz = -0.10, Z0 + 1.86, 1.20, 1.00, 0.92
    lz, ze = Z0 + 0.80, Z0 + 1.98

    def taper(z):                                                   # the skull narrows towards the jaw
        t = max(0.0, (zc - z) / rz)
        return 1.0 - 0.22 * t * t

    def shell(co):                                                  # 1 on the cranium's surface, less inside it
        return ((co.x - cx) / rx) ** 2 + (co.y / (ry * taper(co.z))) ** 2 + ((co.z - zc) / rz) ** 2

    def front(y, z, back=False):                                    # the x of the surface at (y, z)
        k = max(0.0, 1.0 - (y / (ry * taper(z))) ** 2 - ((z - zc) / rz) ** 2)
        return cx + (-1 if back else 1) * rx * math.sqrt(k)

    # the cranium: a sphere drawn fine enough to shade round, shaped, then the sockets and the nose cut out of it
    steps = 9
    prof = [(math.sin(math.pi * k / steps), zc - math.cos(math.pi * k / steps)) for k in range(steps + 1)]
    prof[0], prof[-1] = (0.0, zc - 1.0), (0.0, zc + 1.0)
    skull = lathe(UP, cx, 0.0, prof, sides=18, soft=True, keep=True)
    for v in skull.verts:
        z = zc + (v.co.z - zc) * rz
        v.co.x, v.co.y, v.co.z = cx + (v.co.x - cx) * rx, v.co.y * ry * taper(z), z
    holes = [lathe(FX, sy * 0.43, ze, [(0.31, 0.56), (0.31, 1.80)], sides=14, keep=True) for sy in (-1, 1)]
    holes.append(prism(FX, ccw([(-0.15, Z0 + 1.50), (0.15, Z0 + 1.50), (0.0, Z0 + 1.80)]), 0.78, 1.80))
    skull = cut(skull, bench.pieces(*holes))
    dark = kit.cell_uv(DARK, 0.5)
    add("Skull", lambda co, n, q: dark if shell(q) < 0.90 else P_BONE(co, n, q), skull)
    for sy in (-1, 1):
        add("Glow", P_GLOW, ball(0.62, sy * 0.43, ze, 0.15))
        b0, b1 = Vector((front(sy * 0.08, ze + 0.25) - 0.03, sy * 0.08, ze + 0.25)), Vector((front(sy * 0.80, ze + 0.44) - 0.03, sy * 0.80, ze + 0.44))
        add("Brow", P_BONE, smooth(spindle(tuple(b0), tuple(b1), [(0.07, 0.0), (0.16, 0.15), (0.17, 0.6), (0.08, 1.0)], sides=10, soft=True)))
        add("Cheeks", P_BONE, ball(front(sy * 0.66, Z0 + 1.50) - 0.06, sy * 0.66, Z0 + 1.50, 0.24))
    # the upper jaw and its fangs; the lower jaw, hinged on the chassis, with its own teeth; the mouth is dark
    add("Jaw_Upper", P_BONE, smooth(box(0.44, 1.16, -0.74, 0.74, Z0 + 1.22, Z0 + 1.56, c=0.16, top=0.06, bottom=0.05, soft=True)))
    add("Jaw_Lower", P_BONE, smooth(box(0.44, 1.24, -0.72, 0.72, 0.10, Z0 + 0.34, c=0.18, top=0.06, bottom=0.05, soft=True)))
    for sy in (-1, 1):
        for x, y, z0, z1, r in ((1.04, 0.63, Z0 + 1.26, Z0 + 0.74, 0.11), (0.82, 0.66, Z0 + 1.26, Z0 + 0.92, 0.085), (0.60, 0.66, Z0 + 1.26, Z0 + 1.00, 0.075),
                                (1.10, 0.60, Z0 + 0.30, Z0 + 0.64, 0.095), (0.90, 0.63, Z0 + 0.30, Z0 + 0.56, 0.08), (0.70, 0.63, Z0 + 0.30, Z0 + 0.52, 0.07)):
            add("Teeth", P_TOOTH, smooth(spindle((x, sy * y, z0), (x, sy * y, z1), [(r, 0.0), (r * 0.9, 0.45), (r * 0.25, 1.0)], sides=8, soft=True)))
        add("Jaw_Lower", P_BONE, smooth(spindle((0.62, sy * 0.62, Z0 + 0.18), (0.10, sy * 0.80, Z0 + 1.04), [(0.15, 0.0), (0.15, 0.7), (0.19, 1.0)], sides=12, soft=True)))
        fr = FA if sy < 0 else FF
        add("Hinges", P_IRON, lathe(fr, -sy * 0.10 if fr is FF else 0.10, Z0 + 1.02, [(0.24, 0.70), (0.24, 0.94), (0.18, 0.99)], sides=12))
        add("Hinge_Bolts", P_PURP, _knob(fr, -sy * 0.10 if fr is FF else 0.10, Z0 + 1.02, 0.98, 0.09, 0.05, sides=6))
    add("Body_Dark", DARK, box(0.43, 0.56, -0.66, 0.66, Z0 + 0.30, Z0 + 1.26, e=0))
    bt = lambda cell, lo, hi: kit.tone(cell, lz - 0.7, lz + 0.7, lo, hi, 0.0)                      # noqa: E731
    lens(c, 0.0, lz, 0.50, [(0.62, 0.50, bt(T3, 0.25, 0.80), "plain"), (0.12, 0.56, bt(T4, 0.45, 1.0), "ring"), (0.26, 0.52, bt(T3, 0.25, 0.80), "grip"),
                            (0.10, 0.57, P_GLOW, "glow"), (0.24, (0.50, 0.57), bt(T3, 0.25, 0.80), "plain")], rim=0.14)
    # the chassis the skull sits in: riveted iron, a monitor in the show side, a light line, a battery behind
    body = c.body("Chassis", box(-1.26, 0.45, -0.74, 0.74, Z0, Z0 + 1.06, c=0.10, e=0, top=0.05, bottom=0.05), P_IRON)
    screen(c, body, FA, 0.74, -0.64, Z0 + 0.60, 1.04, 0.58, "S1", bezel=0.07, paint=P_PURP)
    for fr, a0 in ((FA, -1.20), (FF, -0.36)):
        add("Rivets", P_SHADE, *[_knob(fr, a0 + 0.13 + 0.26 * k, Z0 + 0.13, 0.73, 0.06, 0.045, sides=6) for k in range(6)])
    add("Glow", P_GLOW, prism(FF, rect(0.40, Z0 + 0.66, 1.20, 0.09), 0.73, 0.775))
    add("Battery", P_PURP, box(-1.56, -1.23, -0.48, 0.48, Z0 + 0.16, Z0 + 0.88, c=0.08, e=0, top=0.04, bottom=0.04))
    add("Bone_Handle", P_BONE, *bone((-1.12, 1.10, Z0 + 0.36), (0.30, 1.10, Z0 + 0.36), r=0.12, knob_r=0.19))
    add("Brackets", P_SHADE, *[box(x - 0.10, x + 0.10, 0.72, 1.12, Z0 + 0.30, Z0 + 0.42, e=0.03) for x in (-0.86, 0.04)])
    # the strap over the crown, riveted, carrying the magazine and two reels
    xs = -0.30

    def section(grow, n=24):
        k = math.sqrt(1.0 - ((xs - cx) / rx) ** 2)
        out = []
        for i in range(n):
            a = 2 * math.pi * i / n
            z = zc + (rz * k + grow) * math.sin(a)
            out.append(((ry * k * taper(min(z, zc + rz)) + grow) * math.cos(a), z))
        return out
    add("Strap", P_IRON, chamfer(ring(FX, section(0.07), section(-0.08), xs - 0.17, xs + 0.17), width=0.025))
    for i in (-2, -1, 1, 2):
        a = math.radians(90 + 27 * i)
        add("Rivets", P_SHADE, smooth(_lathe(Frame((xs, (ry * 0.98 + 0.06) * math.cos(a), zc + (rz * 0.98 + 0.06) * math.sin(a)), (0.0, math.cos(a), math.sin(a)), up=(1, 0, 0)), 0, 0,
                                             [(0.075, -0.02), (0.075, 0.03), (0.04, 0.06), (0.0, 0.065)], sides=10, soft=True)))
    zm = Z0 + 2.94
    add("Magazine", P_IRON, box(-1.00, 0.40, -0.30, 0.30, Z0 + 2.30, zm, c=0.08, e=0, top=0.05))
    for x, turn in ((-0.82, 0.0), (0.22, 36.0)):
        reel(c, "Reels", x, zm + 0.38, -0.20, 0.20, 0.50, P_SHADE, hub=P_PURP, film=c.t(BLACK, 0.20, 0.55), spokes=5, turn=turn)
    # behind: a spine down the back of the skull, the eyepiece beside it
    for th in (146, 163, 180, 197, 214):
        a = math.radians(th)
        x, z = cx + (rx + 0.02) * math.cos(a), zc + (rz + 0.02) * math.sin(a)
        add("Spine", P_BONE, smooth(box(x - 0.15, x + 0.15, -0.21, 0.21, z - 0.105, z + 0.105, c=0.07, top=0.04, bottom=0.04, soft=True)))
    ey, ez = 0.50, zc + 0.10
    d0 = -front(ey, ez, back=True) - 0.10
    add("Eyepiece", P_IRON, lathe(FK, -ey, ez, [(0.24, d0), (0.24, d0 + 0.42), (0.30, d0 + 0.48), (0.30, d0 + 0.60)], sides=14))
    add("Glow", P_GLOW, lathe(FK, -ey, ez, [(0.21, d0 + 0.55), (0.21, d0 + 0.625)], sides=14))
    foot_plate(c, P_SHADE, -0.75, 0.45, -0.55, 0.55)
    return c.done()


def stand07():
    """Three long bones lashed in a spiked iron collar, each on an iron claw; a lantern with a purple flame hangs
    between them from the collar."""
    s = Stand(7)
    add, H = s.add, HEIGHT[7]
    P_BONE, P_GLOW, P_IRON, P_PURP, P_SHADE = s.t(T1, 0.45, 1.0), kit.flat(T2, 0.80, 0.0), s.t(T3, 0.30, 0.85), s.t(T4, 0.40, 0.95), s.t(T5, 0.35, 0.90)
    head_plate(s, P_SHADE, -0.75, 0.45, -0.55, 0.55)
    add("Head", P_IRON, box(-0.42, 0.42, -0.42, 0.42, H - 0.50, H - 0.10, c=0.10, e=0, bottom=0.05))
    add("Head_Bone", P_BONE, lathe(UP, 0, 0, [(0.58, H - 0.60), (0.64, H - 0.54), (0.58, H - 0.46)], sides=10))
    zc = H - 0.84
    add("Collar", P_IRON, lathe(UP, 0, 0, [(0.50, zc - 0.20), (0.58, zc - 0.12), (0.58, zc + 0.14), (0.46, zc + 0.26)], sides=12))
    for k in range(6):
        a = math.radians(30 + 60 * k)
        add("Spikes", P_SHADE, spindle((0.52 * math.cos(a), 0.52 * math.sin(a), zc), (0.92 * math.cos(a), 0.92 * math.sin(a), zc + 0.05), [(0.13, 0.0), (0.115, 0.35), (0.02, 1.0)], sides=6))
    for ang in (180.0, 60.0, -60.0):
        a = math.radians(ang)
        d = Vector((math.cos(a), math.sin(a), 0.0))
        top, foot = Vector((0, 0, zc - 0.06)) + d * 0.34, d * 1.52 + Vector((0, 0, 0.26))
        add("Bones", P_BONE, *bone(tuple(top), tuple(foot), r=0.19, knob_r=0.30))
        add("Claws", P_IRON, lathe(UP, foot.x, foot.y, [(0.34, 0.0), (0.34, 0.10), (0.24, 0.22)], sides=6))
        for o in (-28, 0, 28):
            b = math.radians(ang + o)
            add("Claws", P_SHADE, spindle((foot.x + 0.22 * math.cos(b), foot.y + 0.22 * math.sin(b), 0.12), (foot.x + 0.56 * math.cos(b), foot.y + 0.56 * math.sin(b), 0.03), [(0.12, 0.0), (0.105, 0.4), (0.02, 1.0)], sides=6))
    zl = zc - 1.30
    add("Lantern_Chain", P_SHADE, lathe(UP, 0, 0, [(0.07, zl + 0.50), (0.07, zc - 0.16)], sides=8))
    add("Lantern", P_IRON, lathe(UP, 0, 0, [(0.10, zl + 0.44), (0.30, zl + 0.34), (0.30, zl + 0.27)], sides=6), lathe(UP, 0, 0, [(0.30, zl - 0.30), (0.30, zl - 0.22)], sides=6),
        *[lathe(UP, 0.25 * math.cos(math.radians(60 * k)), 0.25 * math.sin(math.radians(60 * k)), [(0.05, zl - 0.24), (0.05, zl + 0.29)], sides=4) for k in range(6)])
    add("Glow", P_GLOW, kit.loft(UP, [(poly(0, 0, 0.17, 6), zl - 0.25), (poly(0, 0, 0.20, 6), zl - 0.02), (poly(0.02, 0, 0.04, 6), zl + 0.24)]))
    return s.done()


# =========================================================================== 8: royal
def cam08():
    """4.0 long with its matte box, 2.3 wide, 4.0 tall with its crown. Black lacquer in a gold frame: bands, corner
    posts, a velvet panel with a gold fleur-de-lis, a hand crank, two gold reels wound with red, a crown on a cushion,
    a lacquer matte box with a gold rim, a velvet pennant hanging from a gold rod."""
    c = Cam(8, 4.2)
    add = c.add
    Z0 = 0.14
    ZT, lz = Z0 + 2.10, Z0 + 1.04
    P_VELVET, P_LAC, P_JEWEL, P_BRIGHT, P_DEEP, P_GOLD = c.t(T1, 0.40, 0.95), c.t(T2, 0.35, 0.95), c.t(T3, 0.50, 1.0), c.t(T4, 0.45, 1.0), c.t(T5, 0.40, 0.95), c.t(GOLD, 0.35, 0.95)
    body = c.body("Body", box(-1.70, 1.00, -1.00, 1.00, Z0, ZT, c=0.10, e=0, top=0.05, bottom=0.05), P_LAC)
    add("Bands", P_GOLD, box(-1.735, 1.035, -1.035, 1.035, Z0 + 0.06, Z0 + 0.24, c=0.11, e=0), box(-1.735, 1.035, -1.035, 1.035, ZT - 0.24, ZT - 0.06, c=0.11, e=0))
    for sx, sy in ((-1.60, -0.90), (-1.60, 0.90), (0.90, -0.90), (0.90, 0.90)):
        add("Posts", P_GOLD, box(sx - 0.14, sx + 0.14, sy - 0.14, sy + 0.14, Z0 + 0.22, ZT - 0.22, e=0.03),
            lathe(UP, sx, sy, [(0.13, ZT - 0.03), (0.13, ZT + 0.06), (0.09, ZT + 0.12)], sides=8))
        add("Jewels", P_JEWEL, ball(sx, sy, ZT + 0.19, 0.10, sides=6, steps=3))
    # the velvet panel and its fleur-de-lis, on both sides
    zc = Z0 + 1.08
    fleur = [[(0.0, -0.20), (0.11, 0.0), (0.15, 0.24), (0.0, 0.56), (-0.15, 0.24), (-0.11, 0.0)],
             [(0.10, -0.14), (0.30, -0.02), (0.46, 0.20), (0.44, 0.40), (0.30, 0.42), (0.30, 0.24), (0.20, 0.08)],
             [(-0.24, -0.26), (0.24, -0.26), (0.24, -0.15), (-0.24, -0.15)], [(-0.10, -0.26), (0.10, -0.26), (0.0, -0.48)]]
    fleur.append([(-a, b) for a, b in reversed(fleur[1])])
    for fr, cx in ((FA, -0.20), (FF, 0.20)):
        body.seat("Velvet", fr, 1.00, cutrect(cx, zc, 1.80, 1.26, 0.14), P_VELVET, depth=0.06, proud=0.0)
        add("Panel_Rim", P_GOLD, chamfer(ring(fr, cutrect(cx, zc, 1.98, 1.44, 0.18), cutrect(cx, zc, 1.76, 1.22, 0.12), 0.98, 1.06), width=0.025, where=at(fr, 1.06)))
        add("Emblem", P_BRIGHT, *[prism(fr, ccw([(cx + a, zc + b) for a, b in o]), 0.99, 1.05) for o in fleur])
    # the hand crank on the show side, the monitor behind
    add("Crank", P_GOLD, lathe(FA, -1.36, Z0 + 0.50, [(0.17, 0.99), (0.17, 1.10), (0.11, 1.14)], sides=12), beam((-1.36, -1.18, Z0 + 0.50), (-1.36, -1.18, Z0 + 0.96), 0.17, 0.11, e=0.03, side=(0, 1, 0)))
    add("Crank_Grip", P_VELVET, spindle((-1.36, -1.19, Z0 + 0.92), (-1.36, -1.48, Z0 + 0.92), [(0.10, 0.0), (0.13, 0.2), (0.13, 0.9), (0.09, 1.0)], sides=10))
    screen(c, body, FK, 1.70, 0.0, Z0 + 1.20, 1.30, 0.72, "S1", bezel=0.08, paint=P_GOLD)
    # the lens and the matte box
    bt = lambda cell, lo, hi: kit.tone(cell, lz - 0.8, lz + 0.8, lo, hi, 0.0)                      # noqa: E731
    lens(c, 0.0, lz, 0.98, [(0.30, 0.66, bt(T2, 0.35, 0.95), "plain"), (0.12, 0.70, bt(GOLD, 0.35, 0.95), "ring"), (0.24, 0.62, bt(T2, 0.35, 0.95), "plain")], rim=0.14)
    hood(c, "Hood", P_LAC, 1.42, 2.28, 0.0, lz, (1.50, 1.36), (2.16, 1.80), t=0.10, back=0.12, corner=0.16, inner=bt(T2, 0.15, 0.50))
    add("Hood_Rim", P_GOLD, chamfer(ring(FX, cutrect(0, lz, 2.22, 1.86, 0.19), cutrect(0, lz, 2.00, 1.64, 0.13), 2.10, 2.24), width=0.025))
    add("Hood_Rim", P_GOLD, chamfer(ring(FX, cutrect(0, lz, 1.58, 1.44, 0.19), cutrect(0, lz, 1.36, 1.22, 0.13), 1.40, 1.50), width=0.025))
    # on top: the magazine, two gold reels wound with red, the crown on its cushion
    add("Magazine", P_LAC, box(-1.56, -0.02, -0.32, 0.32, ZT - 0.02, ZT + 0.36, c=0.08, e=0, top=0.04))
    add("Bands", P_GOLD, box(-1.585, 0.005, -0.345, 0.345, ZT + 0.10, ZT + 0.20, c=0.09, e=0))
    for x, turn in ((-1.38, 0.0), (-0.30, 30.0)):
        reel(c, "Reels", x, ZT + 0.80, -0.22, 0.22, 0.52, P_GOLD, hub=P_BRIGHT, film=P_DEEP, spokes=6, turn=turn)
        add("Jewels", P_JEWEL, ball(x, -0.30, ZT + 0.80, 0.09, sides=6, steps=3), ball(x, 0.30, ZT + 0.80, 0.09, sides=6, steps=3))
    cx, zk = 0.60, ZT + 0.20
    add("Cushion", P_VELVET, box(cx - 0.38, cx + 0.38, -0.42, 0.42, ZT - 0.02, zk, c=0.10, e=0, top=0.05))
    add("Crown", P_GOLD, chamfer(ring(UP, ngon(cx, 0, 0.34, 10), ngon(cx, 0, 0.25, 10), zk - 0.02, zk + 0.22), width=0.025))
    for k in range(5):
        a = math.radians(72 * k)
        px, py = cx + 0.295 * math.cos(a), 0.295 * math.sin(a)
        add("Crown", P_GOLD, beam((px, py, zk + 0.18), (px + 0.07 * math.cos(a), py + 0.07 * math.sin(a), zk + 0.56), 0.15, 0.09, e=0.02, taper=0.35, side=(0, 0, 1)))
        add("Jewels", P_VELVET if k % 2 else P_JEWEL, ball(px + 0.08 * math.cos(a), py + 0.08 * math.sin(a), zk + 0.62, 0.075, sides=6, steps=3))
    add("Crown_Cap", P_VELVET, lathe(UP, cx, 0, [(0.26, zk + 0.02), (0.26, zk + 0.26), (0.15, zk + 0.42), (0.0, zk + 0.46)], sides=10, soft=True))
    # the pennant on its rod
    add("Rod", P_GOLD, spindle((0.16, -1.12, Z0 + 0.42), (1.04, -1.12, Z0 + 0.42), [(0.12, 0.0), (0.075, 0.06), (0.075, 0.94), (0.12, 1.0)], sides=8),
        *[box(x - 0.07, x + 0.07, -1.14, -0.98, Z0 + 0.34, Z0 + 0.50, e=0.02) for x in (0.26, 0.94)])
    add("Pennant", P_VELVET, prism(FA, ccw([(0.30, Z0 + 0.44), (0.90, Z0 + 0.44), (0.90, Z0 - 0.60), (0.60, Z0 - 0.36), (0.30, Z0 - 0.60)]), 1.095, 1.145))
    add("Pennant_Trim", P_BRIGHT, prism(FA, ccw([(0.27, Z0 - 0.02), (0.93, Z0 - 0.02), (0.93, Z0 - 0.12), (0.27, Z0 - 0.12)]), 1.065, 1.175),
        prism(FA, ccw([(0.60, Z0 + 0.34), (0.70, Z0 + 0.19), (0.60, Z0 + 0.04), (0.50, Z0 + 0.19)]), 1.065, 1.175))
    foot_plate(c, P_GOLD, -0.85, 0.55, -0.60, 0.60)
    return c.done()


def stand08():
    """A plinth, not legs: three black steps with gold edges on four gold claw feet, a fluted column between a gold
    base and capital, a geared head turned by a spoked gold handwheel, and two velvet banners on a gold crossbar."""
    s = Stand(8)
    add, H = s.add, HEIGHT[8]
    P_VELVET, P_LAC, P_JEWEL, P_BRIGHT, P_GOLD = s.t(T1, 0.40, 0.95), s.t(T2, 0.35, 0.95), s.t(T3, 0.50, 1.0), s.t(T4, 0.45, 1.0), s.t(GOLD, 0.35, 0.95)
    for k, (half, z0, z1) in enumerate(((1.36, 0.20, 0.52), (1.06, 0.50, 0.82), (0.78, 0.80, 1.10))):
        add("Plinth", P_LAC, box(-half, half, -half, half, z0, z1, c=0.14, e=0, top=0.04))
        add("Plinth_Edges", P_GOLD, box(-half - 0.03, half + 0.03, -half - 0.03, half + 0.03, z1 - 0.15, z1 - 0.06, c=0.15, e=0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * 1.18, sy * 1.18
            add("Feet", P_GOLD, lathe(UP, x, y, [(0.26, 0.0), (0.26, 0.08), (0.17, 0.16), (0.17, 0.24)], sides=8))
    add("Column_Base", P_GOLD, lathe(UP, 0, 0, [(0.58, 1.08), (0.58, 1.18), (0.46, 1.28), (0.46, 1.36)], sides=12))
    add("Column", P_LAC, ribbed(UP, 0, 0, 0.40, 10, 1.30, H - 1.26, depth=0.05, inner=0.22))
    add("Capital", P_GOLD, lathe(UP, 0, 0, [(0.44, H - 1.34), (0.44, H - 1.24), (0.60, H - 1.08), (0.60, H - 0.98), (0.50, H - 0.92)], sides=12))
    add("Head", P_LAC, box(-0.46, 0.46, -0.50, 0.50, H - 0.96, H - 0.10, c=0.10, e=0, bottom=0.05))
    add("Bands", P_GOLD, box(-0.49, 0.49, -0.53, 0.53, H - 0.40, H - 0.30, c=0.11, e=0))
    zw = H - 0.62
    add("Wheel", P_GOLD, lathe(FA, 0.0, zw, [(0.14, 0.48), (0.14, 0.70)], sides=10), chamfer(ring(FA, ngon(0.0, zw, 0.50, 16), ngon(0.0, zw, 0.40, 16), 0.60, 0.70), width=0.02),
        *[prism(FA, kit.spoke(0.0, zw, math.radians(30 + 60 * k), 0.10, 0.43, 0.13), 0.62, 0.68) for k in range(6)])
    add("Wheel_Grip", P_VELVET, lathe(FA, 0.45 * math.cos(math.radians(60)), zw + 0.45 * math.sin(math.radians(60)), [(0.10, 0.69), (0.10, 0.94), (0.07, 0.98)], sides=8))
    zb = H - 1.42
    add("Crossbar", P_GOLD, spindle((0.0, -1.02, zb), (0.0, 1.02, zb), [(0.13, 0.0), (0.085, 0.05), (0.085, 0.95), (0.13, 1.0)], sides=8), lathe(UP, 0, 0, [(0.50, zb - 0.10), (0.50, zb + 0.10)], sides=12))
    for sy in (-1, 1):
        y = sy * 0.72
        pts = [(y - 0.24, zb + 0.03), (y + 0.24, zb + 0.03), (y + 0.24, zb - 1.18), (y, zb - 0.94), (y - 0.24, zb - 1.18)]
        add("Banners", P_VELVET, prism(FX, ccw(pts), -0.025, 0.025))
        add("Banner_Trim", P_BRIGHT, prism(FX, ccw([(y - 0.27, zb - 0.62), (y + 0.27, zb - 0.62), (y + 0.27, zb - 0.72), (y - 0.27, zb - 0.72)]), -0.055, 0.055),
            prism(FX, ccw([(y, zb - 0.16), (y + 0.10, zb - 0.32), (y, zb - 0.48), (y - 0.10, zb - 0.32)]), -0.055, 0.055))
    head_plate(s, P_GOLD, -0.85, 0.55, -0.60, 0.60)
    return s.done()


# =========================================================================== 9: cyber
def cam09():
    """5.4 long with its flags, 2.2 wide, 4.0 tall. A gunmetal cinema camera in plate armour: a cyan light line the
    length of both sides, a fold-out monitor in a purple halo, a geared lens with two lit rings on rails, a matte box
    with three flags, a slanted magazine carrying two data reels wound with light, a second readout behind, a
    viewfinder tube, two aerials."""
    c = Cam(9, 4.2)
    add = c.add
    Z0 = 0.14
    ZT, lz = Z0 + 2.10, Z0 + 1.10
    P_GUN, P_PLATE, P_PUR, P_CY, P_MAG = c.t(T3, 0.30, 0.90), c.t(T5, 0.35, 0.95), kit.flat(T1, 0.80, 0.0), kit.flat(T2, 0.85, 0.0), kit.flat(T4, 0.80, 0.0)
    P_STEEL = c.t(STEEL, 0.35, 0.90)
    z = lambda pts: [(a, b + Z0) for a, b in pts]                                   # noqa: E731
    mir = tiers.mirror
    prof = z([(-2.10, 0.30), (-1.80, 0.0), (0.90, 0.0), (1.20, 0.30), (1.20, 1.80), (0.90, 2.10), (-1.60, 2.10), (-2.10, 1.60)])
    body = c.body("Body", slab(ccw(prof), -0.95, 0.95, 0.04), P_GUN)
    lower = z([(-1.95, 0.34), (-1.72, 0.10), (0.86, 0.10), (1.12, 0.36), (1.12, 0.62), (-1.95, 0.62)])
    rear = z([(-1.95, 0.78), (-0.18, 0.78), (-0.18, 2.00), (-1.56, 2.00), (-1.95, 1.60)])
    fore = z([(-0.06, 0.78), (1.12, 0.78), (1.12, 1.76), (0.86, 2.00), (-0.06, 2.00)])
    line = z([(-1.90, 0.66), (1.10, 0.66), (1.10, 0.74), (-1.90, 0.74)])
    for fr, m in ((FA, lambda o: o), (FF, mir)):
        add("Armour", P_PLATE, *[chamfer(prism(fr, ccw(m(o)), 0.93, 1.03), width=0.035, where=at(fr, 1.03)) for o in (lower, rear, fore)])
        add("Glow", P_CY, prism(fr, ccw(m(line)), 0.93, 0.985))
    # the show side: the fold-out monitor in its halo, chevrons and status lights on the front plate
    mx, mz = -1.00, Z0 + 1.36
    add("Glow_Purple", P_PUR, prism(FA, cutrect(mx, mz, 1.56, 1.00, 0.10), 1.01, 1.06))
    add("Monitor", P_GUN, chamfer(prism(FA, cutrect(mx, mz, 1.46, 0.90, 0.08), 1.01, 1.13), width=0.03, where=at(FA, 1.13)))
    picture(c, FA, mx, mz, 1.26, 0.70, 1.10, 1.152, "S1")
    add("Hinges", P_STEEL, *[lathe(UP, -0.20, -1.07, [(0.07, mz + o - 0.14), (0.07, mz + o + 0.14)], sides=8) for o in (-0.26, 0.26)])
    for k in range(3):
        x = 0.14 + 0.24 * k
        add("Glow_Purple", P_PUR, prism(FA, ccw(z([(x, 1.52), (x + 0.12, 1.52), (x + 0.30, 1.70), (x + 0.12, 1.88), (x, 1.88), (x + 0.18, 1.70)])), 1.01, 1.065))
    add("Lights", P_MAG, *[knob(FA, 0.26 + 0.26 * k, Z0 + 1.12, 1.02, 0.07, 0.045, sides=8) for k in range(3)])
    # the far side: cooling fins, the viewfinder tube
    for k in range(5):
        x = -0.30 - 0.30 * k
        add("Fins", P_GUN, box(x - 0.07, x + 0.07, 1.01, 1.13, Z0 + 0.92, Z0 + 1.50, e=0.025))
    zv = Z0 + 1.80
    add("Finder", P_GUN, spindle((-0.40, 1.22, zv), (-2.20, 1.22, zv), [(0.15, 0.0), (0.19, 0.04), (0.19, 0.82), (0.25, 0.88), (0.25, 1.0)], sides=10),
        *[box(x - 0.10, x + 0.10, 0.99, 1.16, zv - 0.10, zv + 0.10, e=0.025) for x in (-0.70, -1.50)])
    add("Glow", P_CY, spindle((-2.18, 1.22, zv), (-2.235, 1.22, zv), [(0.17, 0.0), (0.17, 1.0)], sides=10))
    # behind: the second readout and a light bar
    screen(c, body, FK, 2.10, 0.0, Z0 + 1.04, 1.30, 0.72, "S2", bezel=0.07, paint=P_PLATE)
    add("Glow_Purple", P_PUR, prism(FK, rect(0.0, Z0 + 0.48, 1.20, 0.09), 2.08, 2.125))
    # the lens on its rails, the matte box and its three flags
    bt = lambda cell, lo, hi: kit.tone(cell, lz - 0.85, lz + 0.85, lo, hi, 0.0)                    # noqa: E731
    add("Collar", P_PLATE, chamfer(prism(FX, poly(0, lz, 0.93, 6, 0), 1.16, 1.32), width=0.03, where=at(FX, 1.32)))
    lens(c, 0.0, lz, 1.28, [(0.26, 0.74, bt(T3, 0.25, 0.85), "plain"), (0.10, 0.78, P_CY, "glow"), (0.26, 0.74, bt(T5, 0.30, 0.95), "gear"),
                            (0.10, 0.70, P_PUR, "glow"), (0.22, 0.66, bt(T3, 0.25, 0.85), "plain")], rim=0.14)
    for sy in (-1, 1):
        add("Rails", P_STEEL, spindle((1.10, sy * 0.42, Z0 + 0.19), (2.02, sy * 0.42, Z0 + 0.19), [(0.10, 0.0), (0.10, 1.0)], sides=8))
    add("Rail_Block", P_PLATE, box(1.94, 2.10, -0.56, 0.56, Z0 + 0.04, Z0 + 0.36, e=0.03))
    hood(c, "Hood", P_GUN, 1.96, 2.84, 0.0, lz, (1.80, 1.60), (2.50, 2.05), t=0.10, back=0.12, corner=0.14, inner=bt(T3, 0.10, 0.45))
    add("Glow_Purple", P_PUR, ring(FX, cutrect(0, lz, 2.49, 2.07, 0.17), cutrect(0, lz, 2.25, 1.83, 0.12), 2.62, 2.70))
    add("Flags", P_PLATE, slab(ccw([(2.72, lz + 0.99), (3.30, lz + 1.28), (3.255, lz + 1.37), (2.675, lz + 1.08)]), -1.12, 1.12, 0.025))
    for sy in (-1, 1):
        o = [(2.66, sy * 1.15), (3.20, sy * 1.52), (3.15, sy * 1.605), (2.61, sy * 1.235)]
        add("Flags", P_PLATE, prism(UP, ccw(o), lz - 0.84, lz + 0.84))
    # on top: the slanted magazine and its two data reels, the handle with its light, two aerials
    add("Magazine", P_PLATE, slab(ccw(z([(-2.00, 2.08), (0.02, 2.08), (0.02, 2.42), (-0.95, 2.80), (-2.00, 2.80)])), -0.34, 0.34, 0.035))
    add("Glow", P_CY, prism(FA, ccw(z([(-1.86, 2.26), (-0.14, 2.26), (-0.14, 2.34), (-1.86, 2.34)])), 0.33, 0.375), prism(FF, ccw(mir(z([(-1.86, 2.26), (-0.14, 2.26), (-0.14, 2.34), (-1.86, 2.34)]))), 0.33, 0.375))
    for x, zc, turn in ((-1.50, Z0 + 3.26, 0.0), (-0.30, Z0 + 3.04, 40.0)):
        reel(c, "Reels", x, zc, -0.22, 0.22, 0.58, P_GUN, hub=P_CY, film=P_PUR, spokes=3, turn=turn, rim=0.14)
    add("Handle", P_PLATE, chamfer(ring(FA, ccw(z([(0.12, 2.06), (0.26, 2.60), (0.80, 2.60), (0.92, 2.06)])), ccw(z([(0.33, 2.06), (0.40, 2.40), (0.68, 2.40), (0.73, 2.06)])), -0.20, 0.20), width=0.035))
    add("Glow", P_CY, prism(UP, cutrect(0.53, 0.0, 0.40, 0.20, 0.04), Z0 + 2.58, Z0 + 2.645))
    for x, y, h in ((-1.42, 0.70, 1.50), (-1.42, -0.70, 1.05)):
        add("Aerials", P_STEEL, lathe(UP, x, y, [(0.14, ZT - 0.03), (0.14, ZT + 0.12), (0.065, ZT + 0.20), (0.065, ZT + h)], sides=8))
        add("Lights", P_MAG, ball(x, y, ZT + h + 0.06, 0.12))
    foot_plate(c, P_PLATE, -0.95, 0.65, -0.65, 0.65)
    return c.done()


def stand09():
    """A walker, not a tripod: three armoured legs that rise from a hex hub to a lit knee and come down on hex pads,
    each driven by a piston; a power core hangs under the hub; two short actuators level the head."""
    s = Stand(9)
    add, H = s.add, HEIGHT[9]
    P_GUN, P_PLATE, P_PUR, P_CY, P_MAG, P_STEEL = s.t(T3, 0.30, 0.90), s.t(T5, 0.35, 0.95), kit.flat(T1, 0.80, 0.0), kit.flat(T2, 0.85, 0.0), kit.flat(T4, 0.80, 0.0), s.t(STEEL, 0.35, 0.90)
    add("Hub", P_GUN, lathe(UP, 0, 0, [(0.50, 2.26), (0.66, 2.42), (0.66, 3.28), (0.50, 3.44)], sides=6))
    add("Glow", P_CY, lathe(UP, 0, 0, [(0.69, 2.79), (0.69, 2.91)], sides=6))
    add("Core", P_PUR, kit.loft(UP, [(poly(0, 0, 0.07, 6), 1.10), (poly(0, 0, 0.42, 6), 1.96), (poly(0, 0, 0.42, 6), 2.28)]))
    add("Core_Cap", P_GUN, lathe(UP, 0, 0, [(0.48, 2.06), (0.48, 2.20)], sides=6))
    for ang in (180.0, 60.0, -60.0):
        a = math.radians(ang)
        d, t = Vector((math.cos(a), math.sin(a), 0.0)), Vector((-math.sin(a), math.cos(a), 0.0))
        p0, pk, pf = d * 0.50 + Vector((0, 0, 3.00)), d * 1.46 + Vector((0, 0, 3.66)), d * 2.10 + Vector((0, 0, 0.26))
        n = (pf - pk).normalized()
        out = t.cross(n).normalized()
        out = out if out.dot(d) > 0 else -out
        add("Legs_Upper", P_PLATE, beam(tuple(p0), tuple(pk + (pk - p0).normalized() * 0.05), 0.52, 0.38, e=0.05, side=(0, 0, 1)))
        add("Legs_Lower", P_GUN, beam(tuple(pk), tuple(pf), 0.50, 0.38, e=0.05, taper=0.72, side=tuple(d)))
        q0, q1 = pk.lerp(pf, 0.16) + out * 0.17, pk.lerp(pf, 0.74) + out * 0.13
        add("Shins", P_PLATE, beam(tuple(q0), tuple(q1), 0.58, 0.14, e=0.035, taper=0.78, side=tuple(d)))
        g0, g1 = pk.lerp(pf, 0.24) + out * 0.235, pk.lerp(pf, 0.66) + out * 0.20
        add("Glow", P_CY, beam(tuple(g0), tuple(g1), 0.12, 0.05, e=0, taper=0.8, side=tuple(d)))
        add("Knees", P_PLATE, spindle(tuple(pk - t * 0.36), tuple(pk + t * 0.36), [(0.30, 0.0), (0.38, 0.12), (0.38, 0.88), (0.30, 1.0)], sides=10))
        add("Glow", P_CY, spindle(tuple(pk - t * 0.40), tuple(pk + t * 0.40), [(0.19, 0.0), (0.19, 1.0)], sides=10))
        add("Pistons", P_STEEL, spindle(tuple(d * 0.56 + Vector((0, 0, 2.50))), tuple(pk.lerp(pf, 0.42) - out * 0.10), [(0.13, 0.0), (0.13, 0.52), (0.08, 0.56), (0.08, 1.0)], sides=8))
        add("Pads", P_PLATE, lathe(UP, pf.x, pf.y, [(0.52, 0.0), (0.52, 0.14), (0.32, 0.32), (0.32, 0.44)], sides=6))
        add("Glow_Purple", P_PUR, lathe(UP, pf.x, pf.y, [(0.545, 0.04), (0.545, 0.10)], sides=6))
    add("Column", P_PLATE, lathe(UP, 0, 0, [(0.42, 3.40), (0.42, H - 0.70)], sides=8))
    add("Glow_Purple", P_PUR, lathe(UP, 0, 0, [(0.45, 3.74), (0.45, 3.88)], sides=8))
    add("Head", P_GUN, box(-0.60, 0.60, -0.61, 0.61, H - 0.74, H - 0.10, c=0.12, e=0, bottom=0.06))
    add("Glow", P_CY, box(-0.625, 0.625, -0.635, 0.635, H - 0.38, H - 0.28, c=0.13, e=0))
    for sy in (-1, 1):
        add("Pistons", P_STEEL, spindle((0.0, sy * 0.50, 3.34), (0.0, sy * 0.58, H - 0.70), [(0.09, 0.0), (0.09, 0.5), (0.055, 0.54), (0.055, 1.0)], sides=8))
    add("Lights", P_MAG, knob(FX, 0.0, H - 0.54, 0.59, 0.08, 0.05, sides=8))
    head_plate(s, P_PLATE, -0.95, 0.65, -0.65, 0.65)
    return s.done()

# =========================================================================== 10: inferno
def rocky(cx, cy, r, sides, seed, amp=0.07, turn=0.0):
    """A ring of points that wanders in and out: a boulder's outline in plan."""
    out = []
    for k in range(sides):
        a = math.radians(turn + 360 * k / sides)
        q = r * (1 + amp * math.sin(k * 2.4 + seed))
        out.append((cx + q * math.cos(a), cy + q * math.sin(a)))
    return out


def horn(points, r0, r1, sides=10, bend=0.6, steps=5, t0=0.0, t1=1.0, grow=0.0):
    """A smooth horn along a rounded path, tapering from r0 to r1. Only the stretch from t0 to t1 of the way along is
    made, `grow` thicker all round (so a tip can sheathe the horn it sits on, starting from a point inside it)."""
    path = [Vector(q) for q in kit.fillet(points, bend, steps)]
    lengths = [0.0]
    for a, b in zip(path, path[1:]):
        lengths.append(lengths[-1] + (b - a).length)
    keep = [i for i, d in enumerate(lengths) if t0 - 1e-6 <= d / lengths[-1] <= t1 + 1e-6]
    tangents = [(path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized() for i in range(len(path))]
    ref = Vector((0, 0, 1)) if abs(tangents[0].z) < 0.9 else Vector((1, 0, 0))
    n1 = (ref - ref.dot(tangents[0]) * tangents[0]).normalized()
    bm = kit.bmesh.new()
    rings = []
    for i, (q, t) in enumerate(zip(path, tangents)):
        if i:
            n1 = tangents[i - 1].rotation_difference(t) @ n1
            n1 = (n1 - n1.dot(t) * t).normalized()
        if i not in keep:
            continue
        n2 = t.cross(n1)
        r = r0 + (r1 - r0) * lengths[i] / lengths[-1] + grow
        rings.append([bm.verts.new(q + (n1 * math.cos(2 * math.pi * k / sides) + n2 * math.sin(2 * math.pi * k / sides)) * r) for k in range(sides)])
    if t0 > 0:
        apex = bm.verts.new(path[keep[0] - 1])
        for k in range(sides):
            bm.faces.new((apex, rings[0][(k + 1) % sides], rings[0][k]))
    else:
        bm.faces.new(rings[0])
    bm.faces.new(rings[-1])
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            bm.faces.new((a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]))
    kit.bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return smooth(bm)


def cam10():
    """6.6 long with its shards, 3.2 wide over the horns, 5.1 tall. An obsidian cinema camera whose rock plates, laid
    two deep, have split over a molten core. A stepped volcano stands at the back; its lava runs forward along two
    channels on top, past a magazine of rock strata and two ember reels, and pours over the brow onto the lens collar.
    A matte box with a lit throat, a crown of shards and layered rock doors; two long curved horns with burning tips;
    a porthole onto the core and a flame meter on the show side; crystals on the far side; a magma canister behind."""
    c = Cam(10, 4.6)
    add = c.add
    Z0 = 0.14
    ZT, lz, W = Z0 + 2.42, Z0 + 1.24, 1.15
    P_OBS, P_ROCK, P_LAVA, P_HOT, P_EMBER, P_CRYS = c.t(T3, 0.30, 0.90), c.t(T6, 0.35, 0.95), kit.tone(T1, 0.0, 3.4, 0.22, 0.80, 0.0), kit.flat(T2, 0.45, 0.0), c.t(T4, 0.40, 0.95), c.t(T5, 0.45, 1.0)
    P_GLOW = kit.flat(T1, 0.50, 0.0)
    z = lambda pts: [(a, b + Z0) for a, b in pts]                                   # noqa: E731
    mir = tiers.mirror
    prof = ccw(z([(-2.30, 0.28), (-1.98, 0.0), (1.05, 0.0), (1.36, 0.36), (1.36, 2.05), (1.00, 2.42), (-1.80, 2.42), (-2.30, 1.85)]))
    c.add("Body", P_OBS, slab(prof, -W, W, 0.04))
    plates = [[(-2.05, 0.30), (-1.82, 0.08), (-0.95, 0.08), (-0.70, 0.62), (-1.25, 1.05), (-2.05, 0.92)],
              [(-2.05, 1.04), (-1.22, 1.17), (-0.92, 1.62), (-1.10, 2.12), (-1.55, 2.12), (-2.05, 1.62)],
              [(-0.98, 2.14), (-0.80, 1.62), (-1.10, 1.14), (-0.58, 0.74), (0.10, 1.10), (0.22, 1.70), (-0.15, 2.20)],
              [(-0.83, 0.08), (0.95, 0.08), (1.20, 0.38), (1.20, 0.78), (0.20, 0.98), (-0.52, 0.62), (-0.60, 0.40)],
              [(0.24, 1.10), (1.20, 0.90), (1.20, 1.84), (0.95, 2.14), (0.0, 2.20), (0.34, 1.70)]]

    def shrunk(o, k=0.88):
        cx, cy = sum(a for a, _ in o) / len(o), sum(b for _, b in o) / len(o)
        return [(cx + (a - cx) * k, cy + (b - cy) * k) for a, b in o]
    plates = [shrunk([(a * 1.045, b * 1.052) for a, b in o]) for o in plates]
    for fr, m, second in ((FA, lambda o: o, (0, 1)), (FF, mir, (0, 1, 2))):
        add("Lava", P_LAVA, prism(fr, ccw(m(inset(prof, 0.07))), W - 0.02, W + 0.04))
        add("Plates", P_ROCK, *[chamfer(prism(fr, ccw(m(z(o))), W - 0.02, W + 0.16), width=0.05, where=at(fr, W + 0.16)) for o in plates])
        add("Plates_Upper", P_OBS, *[chamfer(prism(fr, ccw(m(z(shrunk(plates[k], 0.56)))), W + 0.14, W + 0.27), width=0.04, where=at(fr, W + 0.27)) for k in second])
    # the show side: the flame meter on the lower front plate, a porthole onto the molten core above it
    add("Monitor", P_OBS, chamfer(prism(FA, cutrect(0.47, Z0 + 0.52, 1.04, 0.58, 0.07), W + 0.14, W + 0.25), width=0.03, where=at(FA, W + 0.25)))
    picture(c, FA, 0.47, Z0 + 0.52, 0.88, 0.44, W + 0.22, W + 0.272, "S1")
    px, pz = -0.42, Z0 + 1.56
    add("Porthole", P_OBS, lathe(FA, px, pz, [(0.50, W + 0.14), (0.50, W + 0.30), (0.42, W + 0.36)], sides=8, keep=True))
    add("Glow", P_GLOW, lathe(FA, px, pz, [(0.33, W + 0.33), (0.33, W + 0.40)], sides=12))
    add("Core", P_HOT, smooth(lathe(FA, px, pz, [(0.20, W + 0.38), (0.17, W + 0.43), (0.09, W + 0.46), (0.0, W + 0.47)], sides=12, soft=True)))
    add("Studs", P_ROCK, *bolts(FA, px, pz, 0.42, 8, W + 0.34, r=0.055, h=0.05, turn=22.5))
    # the far side: crystals grown out of the cracks
    for x, zz, r, ln, dx, dz in ((0.58, 1.07, 0.24, 0.80, 0.12, 0.40), (0.86, 1.02, 0.17, 0.54, 0.24, 0.18), (0.36, 1.12, 0.15, 0.48, -0.12, 0.30), (-1.16, 1.14, 0.19, 0.62, -0.14, 0.30), (-0.94, 1.10, 0.13, 0.42, 0.08, 0.20)):
        add("Crystals", P_CRYS, kit.loft(FF, [(poly(x, Z0 + zz, r, 6), W + 0.02), (poly(x + dx * 0.6, Z0 + zz + dz * 0.6, r * 0.85, 6), W + 0.02 + ln * 0.6), (poly(x + dx, Z0 + zz + dz, r * 0.15, 6), W + 0.02 + ln)]))
    # the lens in its rock collar (lit from behind), the matte box with its lit throat
    bt = lambda cell, lo, hi: kit.tone(cell, lz - 0.95, lz + 0.95, lo, hi, 0.0)                    # noqa: E731
    add("Collar", P_ROCK, chamfer(prism(FX, poly(0, lz, 1.08, 7, 90 / 7), 1.32, 1.54), width=0.05, where=at(FX, 1.54)))
    add("Glow", P_GLOW, prism(FX, poly(0, lz, 0.98, 7, 90 / 7), 1.50, 1.60))
    lens(c, 0.0, lz, 1.50, [(0.28, 0.86, bt(T3, 0.25, 0.85), "plain"), (0.12, 0.90, P_HOT, "glow"), (0.24, 0.86, bt(T6, 0.30, 0.95), "gear"), (0.10, 0.82, P_GLOW, "glow"),
                            (0.14, 0.86, bt(T3, 0.25, 0.85), "ribs"), (0.08, 0.80, P_HOT, "glow"), (0.20, 0.76, bt(T3, 0.25, 0.85), "plain")], rim=0.15)
    add("Bracket", P_ROCK, box(1.26, 2.44, -0.56, 0.56, Z0 + 0.02, Z0 + 0.30, c=0.08, e=0, top=0.04))
    hood(c, "Hood", P_OBS, 2.32, 3.34, 0.0, lz, (2.05, 1.90), (3.00, 2.44), t=0.13, back=0.14, corner=0.12, inner=P_GLOW)
    add("Glow", P_GLOW, ring(FX, cutrect(0, lz, 2.98, 2.47, 0.16), cutrect(0, lz, 2.70, 2.19, 0.11), 3.02, 3.16))
    for y, zz, r, ln, ly, lzz in ((1.34, 1.06, 0.30, 0.66, 0.16, 0.14), (-1.34, 1.06, 0.30, 0.66, -0.16, 0.14), (1.34, -1.06, 0.27, 0.48, 0.14, -0.10), (-1.34, -1.06, 0.27, 0.48, -0.14, -0.10),
                                  (0.82, 1.15, 0.22, 0.44, 0.06, 0.10), (-0.82, 1.15, 0.22, 0.44, -0.06, 0.10), (0.27, 1.17, 0.25, 0.60, 0.02, 0.16), (-0.27, 1.17, 0.25, 0.60, -0.02, 0.16)):
        add("Shards", P_ROCK, kit.loft(FX, [(poly(y, lz + zz, r, 5, 18), 3.14), (poly(y + ly, lz + zz + lzz, r * 0.14, 5, 18), 3.34 + ln)]))
    for sy in (-1, 1):                                                          # rock doors, three slabs deep
        for z0, z1, ln in ((lz - 0.92, lz - 0.34, 0.50), (lz - 0.30, lz + 0.30, 0.72), (lz + 0.34, lz + 0.92, 0.56)):
            o = [(2.92, sy * 1.38), (2.92 + ln * 0.80, sy * (1.50 + ln * 0.56)), (2.92 + ln * 0.80 - 0.07, sy * (1.50 + ln * 0.56 + 0.11)), (2.84, sy * 1.50)]
            add("Doors", P_ROCK, chamfer(prism(UP, ccw(o), z0, z1), width=0.03))
    # on top: a magazine of rock strata with lava in the seam, two reels wound with ember
    add("Magazine", P_ROCK, box(-1.10, 1.00, -0.52, 0.52, ZT - 0.02, ZT + 0.22, c=0.12, e=0, top=0.04))
    add("Glow", P_GLOW, box(-1.04, 0.94, -0.46, 0.46, ZT + 0.18, ZT + 0.32, c=0.10, e=0))
    add("Magazine_Upper", P_OBS, box(-1.12, 1.04, -0.50, 0.50, ZT + 0.28, ZT + 0.50, c=0.14, e=0, top=0.05, bottom=0.04))
    for x, zz, turn in ((-0.42, ZT + 1.18, 0.0), (1.06, ZT + 0.98, 30.0)):
        reel(c, "Reels", x, zz, -0.25, 0.25, 0.72, P_OBS, hub=P_HOT, film=P_EMBER, spokes=6, turn=turn, rim=0.17)
        add("Reel_Posts", P_ROCK, box(x - 0.20, x + 0.20, -0.33, 0.33, ZT + 0.46, zz - 0.30, c=0.06, e=0))
    # the volcano behind them: three steps of rock, lava standing on each ledge and running down the faces
    vx, T = -1.78, 10.0
    steps3 = (((0.80, ZT - 0.62), (0.70, ZT + 0.30)), ((0.57, ZT + 0.30), (0.48, ZT + 0.88)), ((0.39, ZT + 0.88), (0.30, ZT + 1.42)))
    for k, ((ra, za), (rb, zb)) in enumerate(steps3):
        add("Volcano", (P_ROCK, P_OBS, P_ROCK)[k], kit.loft(UP, [(poly(vx, 0, ra, 8, T), za), (poly(vx, 0, rb, 8, T), zb)]))
        if k:
            add("Glow", P_GLOW, prism(UP, poly(vx, 0, ra + 0.055, 8, T), za - 0.02, za + 0.05))
    add("Crater", P_HOT, prism(UP, poly(vx, 0, 0.22, 8, T), ZT + 1.36, ZT + 1.465))
    f = math.cos(math.pi / 8)
    for k, faces in enumerate(((0, 3, 4, 7), (1, 3, 6), (0, 2, 5))):
        (ra, za), (rb, zb) = steps3[k]
        for j in faces:
            a = math.radians(T + (j + 0.5) * 45)
            d = Vector((math.cos(a), math.sin(a), 0.0))
            z0 = za + (0.50 if k == 0 else 0.03)
            r0 = (ra + (rb - ra) * (z0 - za) / (zb - za)) * f + 0.012
            add("Lava_Runs", P_LAVA, beam(tuple(Vector((vx, 0, zb - 0.01)) + d * (rb * f + 0.012)), tuple(Vector((vx, 0, z0)) + d * r0), 0.18, 0.08, e=0, side=tuple(d)))
    # the channels: lava from the volcano's foot along the top each side of the magazine, and over the brow
    for sy in (-1, 1):
        add("Channels", P_GLOW, box(-1.40, 0.92, min(sy * 0.50, sy * 0.90), max(sy * 0.50, sy * 0.90), ZT - 0.09, ZT + 0.05, e=0))
        add("Kerbs", P_ROCK, box(-1.36, 0.98, min(sy * 0.88, sy * 1.06), max(sy * 0.88, sy * 1.06), ZT - 0.06, ZT + 0.15, c=0.04, e=0, top=0.04))
        add("Lava_Falls", P_GLOW, beam((0.86, sy * 0.70, ZT + 0.015), (1.40, sy * 0.70, Z0 + 2.02), 0.38, 0.09, e=0, side=(0, 0, 1)),
            beam((1.385, sy * 0.70, Z0 + 2.06), (1.385, sy * 0.70, Z0 + 1.66), 0.38, 0.09, e=0, taper=0.7, side=(1, 0, 0)))
        add("Spikes", P_ROCK, spike(-2.06, sy * 0.86, Z0 + 1.80, Z0 + 2.86, 0.24, lean=(-0.26, sy * 0.10), sides=5, tip=0.12, turn=20),
            spike(-1.62, sy * 0.99, ZT - 0.04, ZT + 0.56, 0.17, lean=(-0.10, sy * 0.08), sides=5, tip=0.12, turn=50))
        # a long horn from the brow, sweeping up and forward to a burning tip
        pts = [(0.52, sy * 0.96, ZT - 0.24), (0.66, sy * 1.46, ZT + 0.62), (1.36, sy * 1.58, ZT + 1.34), (2.36, sy * 1.26, ZT + 1.52)]
        add("Horns", P_ROCK, horn(pts, 0.33, 0.03, t1=0.86))
        add("Horn_Tips", P_CRYS, horn(pts, 0.33, 0.03, t0=0.66, grow=0.03))
        add("Horn_Roots", P_OBS, chamfer(prism(UP, poly(0.54, sy * 1.00, 0.46, 6, 30), ZT - 0.30, ZT + 0.10), width=0.05, where=at(UP, ZT + 0.10)))
    # behind: the magma canister in its rock ring, the eyepiece
    add("Canister", P_ROCK, lathe(FK, 0.0, Z0 + 0.98, [(0.60, 2.28), (0.60, 2.50), (0.52, 2.58), (0.52, 2.74), (0.40, 2.86)], sides=6))
    add("Glow", P_GLOW, lathe(FK, 0.0, Z0 + 0.98, [(0.625, 2.36), (0.625, 2.43)], sides=6), lathe(FK, 0.0, Z0 + 0.98, [(0.32, 2.82), (0.32, 2.905)], sides=6))
    add("Eyepiece", P_OBS, lathe(FK, -0.78, Z0 + 1.80, [(0.25, 2.10), (0.25, 2.52), (0.31, 2.58), (0.31, 2.70)], sides=10))
    add("Embers", P_EMBER, lathe(FK, -0.78, Z0 + 1.80, [(0.21, 2.66), (0.21, 2.73)], sides=10))
    foot_plate(c, P_ROCK, -1.00, 0.70, -0.70, 0.70)
    return c.done()


def stand10():
    """A crag, not a stand: two strata of rock with lava in the seam, a rim holding a lava pool that spills over the
    edge and down both steps, a volcano's cone rising out of the pool between two rock collars with lava down its
    faces, three heavy claws two layers deep reaching from the rim to grip the head, a spire and crystals between."""
    s = Stand(10)
    add, H = s.add, HEIGHT[10]
    P_OBS, P_ROCK, P_LAVA, P_GLOW, P_HOT, P_CRYS = s.t(T3, 0.30, 0.90), s.t(T6, 0.35, 0.95), kit.tone(T1, 0.0, HEIGHT[10], 0.25, 0.85, 0.0), kit.flat(T1, 0.50, 0.0), kit.flat(T2, 0.45, 0.0), s.t(T5, 0.45, 1.0)
    add("Dais", P_OBS, kit.loft(UP, [(rocky(0, 0, 2.60, 10, 1.0, 0.05), 0.0), (rocky(0, 0, 2.56, 10, 1.0, 0.05), 0.26), (rocky(0, 0, 2.42, 10, 1.0, 0.05), 0.38)]))
    add("Seam", P_GLOW, prism(UP, rocky(0, 0, 2.22, 10, 1.0, 0.05), 0.32, 0.58))
    add("Strata", P_ROCK, kit.loft(UP, [(rocky(0, 0, 2.34, 9, 2.2, 0.06, 14), 0.52), (rocky(0, 0, 2.28, 9, 2.2, 0.06, 14), 0.78), (rocky(0, 0, 2.08, 9, 2.2, 0.06, 14), 0.92)]))
    add("Rim", P_OBS, chamfer(ring(UP, rocky(0, 0, 1.98, 9, 1.0), rocky(0, 0, 1.56, 9, 1.0), 0.86, 1.14), width=0.05, where=at(UP, 1.14)))
    add("Pool", P_GLOW, prism(UP, rocky(0, 0, 1.62, 9, 1.0), 0.88, 1.01))
    for ang, w in ((30.0, 0.44), (150.0, 0.36), (270.0, 0.40)):                          # over the rim, down the strata, down the dais
        a = math.radians(ang)
        d = Vector((math.cos(a), math.sin(a), 0.0))
        up = lambda r, zz: tuple(d * r + Vector((0, 0, zz)))                             # noqa: E731
        add("Spills", P_GLOW, beam(up(1.28, 1.10), up(2.10, 1.10), w, 0.16, e=0, side=(0, 0, 1)), beam(up(2.00, 1.12), up(2.40, 0.50), w * 0.88, 0.14, e=0, taper=0.9, side=tuple(d)),
            beam(up(2.30, 0.46), up(2.64, 0.46), w * 0.74, 0.12, e=0, side=(0, 0, 1)), beam(up(2.56, 0.47), up(2.80, 0.07), w * 0.62, 0.12, e=0, taper=0.8, side=tuple(d)))
    T = 12.0
    levels = [(1.30, 0.86), (0.94, 2.00), (0.72, 3.40), (0.88, H - 0.70), (0.88, H - 0.10)]
    add("Cone", P_OBS, kit.loft(UP, [(poly(0, 0, r, 8, T), zz) for r, zz in levels]))
    add("Glow", P_GLOW, prism(UP, poly(0, 0, 0.93, 8, T), H - 0.50, H - 0.36))
    for r, zz in ((1.10, 2.02), (0.90, 3.40)):
        add("Collars", P_ROCK, chamfer(prism(UP, poly(0, 0, r, 8, T + 22.5), zz - 0.12, zz + 0.12), width=0.04))
        add("Glow", P_GLOW, prism(UP, poly(0, 0, r - 0.07, 8, T + 22.5), zz + 0.08, zz + 0.18))
    f = math.cos(math.pi / 8)

    def radius(zz):
        for (r0, z0), (r1, z1) in zip(levels, levels[1:]):
            if z0 <= zz <= z1:
                return (r0 + (r1 - r0) * (zz - z0) / (z1 - z0)) * f + 0.012
    spans = ((1.04, 1.86), (2.24, 3.24), (3.62, H - 0.74))
    for k, which in ((0, (0, 1)), (1, (1, 2)), (2, (0, 1, 2)), (4, (0, 2)), (5, (0, 1)), (7, (1, 2))):
        a = math.radians(T + (k + 0.5) * 45)
        d = Vector((math.cos(a), math.sin(a), 0.0))
        for j in which:
            z0, z1 = spans[j]
            add("Lava_Runs", P_LAVA, beam(tuple(d * radius(z1) + Vector((0, 0, z1))), tuple(d * radius(z0) + Vector((0, 0, z0))), 0.26, 0.10, e=0, side=tuple(d)))
    for ang in (180.0, 60.0, -60.0):
        add("Claws", P_ROCK, chamfer(fin(ang, [(1.96, 0.98), (1.50, 0.98), (1.34, 2.00), (1.02, 3.40), (0.70, H - 0.66), (0.70, H - 0.16), (1.10, H - 0.16), (1.40, 3.50), (1.78, 2.10), (2.04, 1.38)], 0.19), width=0.06))
        add("Claw_Plates", P_OBS, chamfer(fin(ang, [(2.00, 1.34), (1.76, 2.10), (1.50, 3.04), (1.66, 3.14), (1.92, 2.20), (2.16, 1.48)], 0.26), width=0.05),
            chamfer(fin(ang, [(1.30, 3.40), (1.00, H - 0.30), (1.30, H - 0.22), (1.60, 3.50)], 0.25), width=0.05))
    for ang in (0.0, 120.0, 240.0):
        a = math.radians(ang)
        d, t = Vector((math.cos(a), math.sin(a), 0.0)), Vector((-math.sin(a), math.cos(a), 0.0))
        q = d * 2.02
        add("Spires", P_ROCK, spike(q.x, q.y, 0.60, 2.50, 0.36, lean=(d.x * 0.24, d.y * 0.24), sides=6, tip=0.14, turn=ang + 10))
        q = d * 2.30 + t * 0.34
        add("Spires", P_OBS, spike(q.x, q.y, 0.30, 1.42, 0.24, lean=(d.x * 0.16 + t.x * 0.06, d.y * 0.16 + t.y * 0.06), sides=5, tip=0.14, turn=ang + 40))
    for ang, sizes in ((-24.0, ((0.0, 0.30, 1.56), (0.42, 0.20, 1.04), (-0.40, 0.18, 0.84))), (96.0, ((0.0, 0.27, 1.32), (0.42, 0.18, 0.88))), (216.0, ((0.0, 0.28, 1.44), (-0.42, 0.19, 0.96), (0.38, 0.16, 0.72)))):
        a = math.radians(ang)
        d, t = Vector((math.cos(a), math.sin(a), 0.0)), Vector((-math.sin(a), math.cos(a), 0.0))
        for off, r, h in sizes:
            q = d * 1.74 + t * off
            lean = d * 0.22 + t * off * 0.5
            add("Crystals", P_CRYS, spike(q.x, q.y, 0.82, 0.90 + h, r, lean=(lean.x, lean.y), sides=6, tip=0.15, turn=ang + 17))
    head_plate(s, P_ROCK, -1.00, 0.70, -0.70, 0.70)
    return s.done()


# --------------------------------------------------------------------------- building, viewing, export
CAMERAS = {1: cam01, 2: cam02, 3: cam03, 4: cam04, 5: cam05, 6: cam06, 7: cam07, 8: cam08, 9: cam09, 10: cam10}
STANDS = {1: stand01, 2: stand02, 3: stand03, 4: stand04, 5: stand05, 6: stand06, 7: stand07, 8: stand08, 9: stand09, 10: stand10}
GRID = (9.0, 7.0)                               # studs between the two rows (X) and between neighbours (Y)
GLASSY = {"Tank_Glass": ("#B8F5A0", 0.30)}                                     # group name -> (colour, alpha): parts built in a see-through material of their own


def slug(n, stand=False):
    return f"camera-{'stand' if stand else 'tier'}-{n:02d}-v5"


def spot(n):
    return (GRID[0] if n <= 5 else 0.0), ((n - 1) % 5 - 2) * GRID[1]


def lineup():
    """Two rows of five, every lens towards +X: tiers 1 to 5 in front, 6 to 10 behind, each camera on its support."""
    for n in CAMERAS:
        x, y = spot(n)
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
    mats = {name(n): kit.flat_material(f"JamNova_{a.prefix}_{n}", colour, alpha) for n, (colour, alpha) in GLASSY.items() if n in a.groups}
    report = kit.build_objects(a.collection, groups, {}, uv="swatch", material=skin(thing.tier), materials=mats)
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
    lineup()
    return out


def build_all():
    out = {}
    for n in CAMERAS:
        out.update(build(n))
    return out


def slugs():
    return [slug(n, st) for n in CAMERAS for st in (False, True)]


def export_all():
    return [common.export_raw(s) for s in slugs()]
