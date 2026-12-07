"""Desk setup, fourth version (C42): the third version polished, not redesigned.

The third version (`desk_setup_v3.py`) was judged "very close… I want a focused refinement pass only".
What changes here, and nothing else:

  - the two monitors keep their models; their screens are no longer built from marks standing on the
    glass but are one painted graphic each, mapped onto the glass from the atlas
    (`desk_setup_v4_atlas.py`): "a graphic applied to the display surface, not separate physical geometry";
  - the mouse is rebuilt on the Desk V2 mouse's form (`desk_set.py`: the wide rear hump, the waist, the
    flat deck with planar shoulders and a hard shoulder line, the thumb ledge) at the third version's
    size, with more sections along its length so the planes flow, side buttons that follow the wall
    under the shell, a smaller bevelled wheel and a low mode button in a deeper channel, and a base
    flange that sets the body off the mat;
  - the desk and the keyboard are the third version's, unchanged, built again under this version's
    names so the set is complete and shares one atlas.

The third version's module is imported read-only and not edited.

    import desk_setup_v4 as ds; ds.build_all()

Slugs `gaming-desk-v4`, `monitor-v4`, `monitor-side-v4`, `keyboard-v4`, `mouse-v4`.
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
from desk_set_common import ALU, CAPS, RUBBER, STEEL, UP, along, at, chamfer, cutrect, kit, lathe, prism  # noqa: E402
import pc_tiers_v2 as tiers      # noqa: E402  (read only)
import desk_setup_v3 as v3       # noqa: E402  (the third version: read only)

SCALE = v3.SCALE
F, B, R, L = v3.F, v3.B, v3.R, v3.L
Thing, GRAPHITE, VIOLET, LIGHT = v3.Thing, v3.GRAPHITE, v3.VIOLET, v3.LIGHT

ATLAS = os.path.join(common.ROOT, "assets", "textures", "desk-setup-v4", "desk-setup-v4-atlas.png")
DASH = (0.25, 0.50, 0.625, 0.75)                # u0, v0, u1, v1: the main monitor's painted screen
FEED = (0.25, 0.25, 0.50, 0.50)                 # the upright monitor's
SLUGS = {"desk": "gaming-desk-v4", "monitor": "monitor-v4", "side": "monitor-side-v4", "keyboard": "keyboard-v4", "mouse": "mouse-v4"}


def skin():
    mat = bpy.data.materials.get("JamNova_DeskSetupV4")
    if mat is None:
        mat = kit.atlas_material("JamNova_DeskSetupV4", bpy.data.images.load(ATLAS, check_existing=True))
    return mat


def adopt(thing, key, prefix):
    """A third-version asset under this version's name."""
    a = thing.a
    a.slug, a.prefix, a.collection = SLUGS[key], prefix, f"JamNova_{SLUGS[key]}"
    return thing


# --------------------------------------------------------------------------- the unchanged assets
def desk():
    return adopt(v3.desk(), "desk", "DESKv4")


def keyboard():
    return adopt(v3.keyboard(), "keyboard", "KEYBv4")


# --------------------------------------------------------------------------- monitors: painted screens
def screen_uv(fr, cx, cy, w, h, region, pad=0.012):
    """The rectangle w x h centred on (cx, cy) of a frame fills an atlas region, a few pixels inside its edge."""
    u0, v0, u1, v1 = region

    def uv(co, n, c):
        rel = co - fr.o
        sx = min(max((rel.dot(fr.r) - cx) / w + 0.5, 0.0), 1.0)
        sy = min(max((rel.dot(fr.u) - cy) / h + 0.5, 0.0), 1.0)
        return (u0 + (pad + (1 - 2 * pad) * sx) * (u1 - u0), v0 + (pad + (1 - 2 * pad) * sy) * (v1 - v0))
    return uv


def painted(thing, region):
    """Take the marks off the glass and map the painted screen onto it."""
    groups = thing.a.groups
    for name in ("Screen_UI", "Screen_Panels"):
        groups.pop(name)
    glass = groups["Screen"][-1]
    xs = [(v - F.o).dot(F.r) for v in glass.verts]
    ys = [(v - F.o).dot(F.u) for v in glass.verts]
    groups["Screen"][-1] = glass.painted(screen_uv(F, (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, max(xs) - min(xs), max(ys) - min(ys), region))
    return thing


def monitor():
    return painted(adopt(v3.monitor(), "monitor", "MONv4"), DASH)


def side_monitor():
    return painted(adopt(v3.side_monitor(), "side", "MON2v4"), FEED)


# --------------------------------------------------------------------------- mouse
# The Desk V2 mouse's sections (desk_set.py), at the third version's size: along the mouse (buttons
# towards +Y), half width at the belly, height of the top, height of the shoulder line.
MOUSE = ((-0.870, 0.308, 0.270, 0.159), (-0.766, 0.428, 0.413, 0.239), (-0.522, 0.522, 0.541, 0.318), (-0.209, 0.530, 0.588, 0.342),
         (0.174, 0.466, 0.533, 0.318), (0.522, 0.483, 0.429, 0.270), (0.748, 0.462, 0.334, 0.223), (0.870, 0.419, 0.270, 0.183))
ACROSS = (1.0, 0.88, 0.74, 0.60, 0.45, 0.0, -0.45, -0.60, -0.74, -0.88, -1.0)       # where a section's points lie across the top
RISE = ((0.0, 1.0), (0.45, 0.95), (0.60, 0.78), (0.74, 0.56), (0.88, 0.29), (1.0, 0.0))   # a flat deck, then a shoulder that steepens
END = 0.870                                                                        # past this the body closes in: a bevelled end


def dims(d):
    w, h, hs = v3.spline(MOUSE, max(-END, min(END, d)))
    e = max(0.0, abs(d) - END) / 0.035
    return w * (1 - 0.16 * e), h * (1 - 0.25 * e), hs * (1 - 0.25 * e)


def lines(bm, n, idx):
    """Mark the lengthwise edges of a loft that run through the given section points hard (the original's)."""
    bm.verts.ensure_lookup_table()
    for k in range(len(bm.verts) // n - 1):
        for i in idx:
            edge = bm.edges.get((bm.verts[k * n + i], bm.verts[(k + 1) * n + i]))
            if edge:
                edge.smooth = False
    return bm


def mouse():
    """1.19 x 1.80 x 0.67 authored. The original's form: a chassis widest at a low belly with a thumb ledge,
    a palm cover and two button plates over it along a hard shoulder line, a flat deck between two creases."""
    c = Thing(SLUGS["mouse"], "MOUSEv4", 0.70)
    Z0, DROP, LIP, G = 0.085, 0.06, 0.035, 0.085

    def crown(d, t, lower=0.0):
        w, h, hs = dims(d)
        f = next(f0 + (f1 - f0) * (abs(t) - t0) / (t1 - t0) for (t0, f0), (t1, f1) in zip(RISE, RISE[1:]) if abs(t) <= t1 + 1e-9)
        return (0.86 * w * t, Z0 + hs + (h - hs) * f - lower)

    def ledge(d):
        return 0.128 * max(0.0, 1 - ((d - 0.07) / 0.52) ** 2)                       # the thumb rest

    def skirt(d):
        return 0.012 + 0.11 * dims(d)[2]                                            # how far a shell's edge hangs down: deeper where the body is tall

    def wall(d):
        """The thumb side of the chassis: the foot, the belly, the top of the wall (the original's proportions)."""
        w, h, hs = dims(d)
        return [(0.90 * w, Z0), (w + ledge(d), Z0 + 0.38 * hs), (0.95 * w, Z0 + 0.72 * hs)]

    def chassis(d):
        w, h, hs = dims(d)
        low = DROP + 0.2 * max(0.0, abs(d) - 0.6)
        return (wall(d) + [crown(d, t, low) for t in ACROSS] + [(-0.95 * w, Z0 + 0.72 * hs), (-w, Z0 + 0.38 * hs), (-0.90 * w, Z0)])

    def cover(d, sink=0.0, tuck=0.0):
        w, h, hs = dims(d)
        xs, zs = 0.86 * w + LIP - tuck, Z0 + hs - sink
        return [(xs, zs - skirt(d)), (xs, zs + 0.006)] + [crown(d, t, sink) for t in ACROSS[1:-1]] + [(-xs, zs + 0.006), (-xs, zs - skirt(d))]

    def button(d, side):
        w, h, hs = dims(d)
        xs, zs = 0.86 * w + LIP, Z0 + hs
        pts = [(xs, zs - skirt(d)), (xs, zs + 0.006)] + [crown(d, t) for t in (0.88, 0.74, 0.60, 0.45, G / (0.86 * w))] + [(G, zs - skirt(d))]
        return pts if side > 0 else tiers.mirror(pts)

    def thumb(d, proud):
        """A side button's section: a plate lying on the sloped wall above the thumb rest, its outer corners cut."""
        (ax, az), (bx, bz) = wall(d)[1:]
        run = math.hypot(bx - ax, bz - az)
        tx, tz = (bx - ax) / run, (bz - az) / run
        at_ = lambda s, out: (ax + tx * s * run + tz * out, az + tz * s * run - tx * out)      # noqa: E731
        s0, s1, k = 0.20, 0.84, 0.022
        return [at_(s0, -0.04), at_(s0, proud - k), at_(s0 + k / run, proud), at_(s1 - k / run, proud), at_(s1, proud - k), at_(s1, -0.04)]

    M = B                                                                           # p(x towards the thumb side (-X), z, depth towards +Y)
    loft = lambda fn, ds: kit.loft(M, [(fn(d), d) for d in ds], soft=True)             # noqa: E731
    whole = (-0.875, -0.82, -0.766, -0.70, -0.61, -0.522, -0.42, -0.31, -0.209, -0.10, 0.0, 0.09, 0.174, 0.27, 0.36, 0.44, 0.522,
             0.60, 0.68, 0.748, 0.81, 0.875)
    back = (-0.90, -0.87, -0.82, -0.766, -0.70, -0.61, -0.522, -0.42, -0.31, -0.209, -0.10, -0.03)
    front = (0.03, 0.09, 0.174, 0.27, 0.36, 0.44, 0.522, 0.60, 0.68, 0.748, 0.81, 0.87, 0.90)
    c.add("Body", c.t(RUBBER, 0.20, 0.62), lines(loft(chassis, whole), 17, (1, 2, 3, 13, 14, 15)))
    c.add("Palm", c.t(GRAPHITE, 0.55, 0.95), lines(loft(cover, back), 13, (1, 5, 7, 11)))
    for side in (1, -1):
        c.add("Buttons", c.t(GRAPHITE, 0.40, 0.78), lines(loft(lambda d: button(d, side), front), 8, (1, 5, 6) if side > 0 else (6, 2, 1)))
    c.add("Glow", along((1, 0, 0), -0.55, 0.55, *LIGHT), loft(lambda d: cover(d, sink=0.02, tuck=0.012), (-0.03, 0.03)))

    # ---- in the channel: a bevelled wheel and a low mode button
    top = lambda d: Z0 + dims(d)[1]                                                  # noqa: E731
    wz = top(0.45) - DROP - 0.02
    c.add("Wheel", c.t(ALU, 0.45, 0.92), lathe(R, 0.45, wz, [(0.085, -0.068), (0.137, -0.046), (0.137, 0.046), (0.085, 0.068)], sides=16))
    c.add("Accent", kit.flat(VIOLET, 0.45, 0.30), chamfer(prism(UP, cutrect(0, 0.165, 0.11, 0.20, 0.02), top(0.165) - DROP - 0.03, top(0.165) + 0.02),
                                                         width=0.015, where=at(UP, top(0.165) + 0.02)))

    # ---- on the thumb side: two buttons lying on the wall above the thumb rest, their ends cut (the original's, cleaner)
    for d0, d1 in ((-0.33, -0.03), (0.03, 0.33)):
        ds = (d0, d0 + 0.035, d0 + 0.10, d0 + 0.20, d1 - 0.035, d1)
        c.add("Thumb", c.t(STEEL, 0.40, 0.80), kit.loft(M, [(thumb(d, 0.010 if d in (d0, d1) else 0.045), d) for d in ds]))

    # ---- underneath: a flange wider than the foot of the chassis, and a glide plate
    under = (-0.905, -0.87, -0.82, -0.766, -0.70, -0.61, -0.522, -0.42, -0.31, -0.209, -0.10, 0.0, 0.09, 0.174, 0.27, 0.36, 0.44, 0.522,
             0.60, 0.68, 0.748, 0.81, 0.87, 0.905)
    plan = lambda k, ds: [(k * dims(d)[0], d) for d in ds] + [(-k * dims(d)[0], d) for d in reversed(ds)]    # noqa: E731
    c.add("Base", c.t(STEEL, 0.18, 0.45), chamfer(prism(UP, plan(0.975, under), 0.035, Z0 + 0.03), width=0.025, where=at(UP, Z0 + 0.03)))
    c.add("Glide", kit.flat(RUBBER, 0.15, 0.0), prism(UP, plan(0.80, under[1:-1]), 0.0, 0.05))
    return c.done()


# --------------------------------------------------------------------------- build, lay out, export
MAKERS = {"desk": desk, "monitor": monitor, "side": side_monitor, "keyboard": keyboard, "mouse": mouse}
SETUP, ROW = v3.SETUP, v3.ROW


def _build(thing, scale=SCALE):
    a = thing.a
    m = Matrix.Scale(scale, 4) @ Matrix.Translation(thing.shift)
    name = lambda n: f"{a.prefix}_{n}"                                              # noqa: E731
    groups = {name(n): [p.placed(m) for p in ps] for n, ps in a.groups.items()}
    report = kit.build_objects(a.collection, groups, {}, uv="swatch", material=skin(), materials={})
    for ob in bpy.data.collections[a.collection].objects:
        ob["jn_home"] = [v for row_ in ob.matrix_world for v in row_]
    return sum(report.values())


def setup(offset=(0.0, 0.0, 0.0)):
    """Stand what exists as the assembled desk setup."""
    for key, (pos, turn) in SETUP.items():
        if f"JamNova_{SLUGS[key]}" in bpy.data.collections:
            common.place(SLUGS[key], tuple(p + o for p, o in zip(pos, offset)), turn)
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


def export_all():
    return [common.export_raw(SLUGS[key]) for key in MAKERS]
