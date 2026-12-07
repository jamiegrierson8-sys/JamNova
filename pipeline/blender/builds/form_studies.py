"""Form studies (C48): the same four subjects made twice, at one size and in one palette.

  *-assembled   the way the collections are made now: kit primitives pushed into each other
  *-modelled    with `jamnova_forms.py`: one surface, features made out of it

Subjects, after the four references in art/references/user/modelling-methodology/: a skull (anatomy in one mesh),
icing (drips part of the poured surface), a boss on a plate (a protrusion that runs into its base), a casing (shaped,
then worked into, instead of stacked). JamNova style throughout: the references are for method, not for look.

EXPERIMENTAL, awaiting review. Study pieces, not game assets: nothing here is in a collection, and no approved asset,
script or rule is touched. Paint comes from the fifth camera version's atlases (read only).

    blender --background --python pipeline/blender/builds/form_studies.py     # or, in a session: form_studies.build_all()
"""
import importlib
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.dirname(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)
import desk_set_common as common  # noqa: E402
import camera_tiers_v5 as c5      # noqa: E402  (read only: helpers, atlases)
import jamnova_forms as forms     # noqa: E402

importlib.reload(forms)
kit = common.kit
Piece = kit.Piece
FA, FF, FX, FK, UP = c5.FA, c5.FF, c5.FX, c5.FK, c5.UP
T1, T2, T3, T4, T5, T6 = c5.T1, c5.T2, c5.T3, c5.T4, c5.T5, c5.T6
DARK, BLACK, STEEL = c5.DARK, c5.BLACK, c5.STEEL
SCALE = c5.SCALE
GAP = (4.2, 4.6)                                    # studs between assembled and modelled (X), between subjects (Y)


class Study:
    def __init__(self, slug, tier, height):
        self.slug, self.tier, self.h, self.groups = slug, tier, height, {}
        c5.TIER = tier                              # the camera script's helpers bevel by tier

    def t(self, cell, a, b, top=0.10):
        return kit.tone(cell, 0.0, self.h, a, b, top)

    def add(self, name, paint, *pieces):
        for p in pieces:
            p = p if isinstance(p, Piece) else Piece.of(p)
            self.groups.setdefault(name, []).append(p.painted(paint))

    def build(self):
        m = Matrix.Scale(SCALE, 4)
        tag = "".join(w[:1].upper() + w[1:] for w in self.slug.replace("form-study-", "").split("-"))
        groups = {f"FS_{tag}_{n}": [p.placed(m) for p in ps] for n, ps in self.groups.items()}
        report = kit.build_objects(f"JamNova_{self.slug}", groups, {}, uv="swatch", material=c5.skin(self.tier))
        for ob in bpy.data.collections[f"JamNova_{self.slug}"].objects:
            ob["jn_home"] = [v for row in ob.matrix_world for v in row]
        return sum(report.values())


def soft(bm):
    return Piece.of(bm, soft=True)


# =========================================================================== icing
CAKE = (2.4, 1.6, 1.30, 0.22)                       # long, wide, tall, corner radius


def _cake(s):
    L, W, H, R = CAKE
    s.add("Cake", s.t(T1, 0.35, 0.95), kit.bevel(kit.prism(UP, kit.rrect(0, 0, L, W, R, segs=4), 0.0, H), 0.04, 2))
    s.add("Filling", s.t(T3, 0.50, 0.95), kit.prism(UP, kit.rrect(0, 0, L + 0.08, W + 0.08, R + 0.04, segs=4), 0.50, 0.62))


def icing_assembled():
    """As now: a slab of icing on the block, flat drip plates hung against each side."""
    s = Study("form-study-icing-assembled", 6, 1.5)
    L, W, H, R = CAKE
    _cake(s)
    cream = s.t(T4, 0.45, 1.0)
    s.add("Icing", cream, kit.bevel(kit.prism(UP, kit.rrect(0, 0, L + 0.12, W + 0.12, R + 0.06, segs=4), H - 0.10, H + 0.10), 0.04, 2))
    spots = ((-0.86, 0.11, 0.56), (-0.42, 0.09, 0.36), (0.10, 0.12, 0.66), (0.62, 0.08, 0.30), (0.92, 0.10, 0.46))
    for fr in (FA, FF):
        s.add("Drips", cream, kit.prism(fr, c5.drips(-L / 2 + R, L / 2 - R, H - 0.04, spots, skirt=0.10), W / 2 - 0.02, W / 2 + 0.10))
    spots = ((-0.36, 0.10, 0.50), (0.30, 0.09, 0.34))
    for fr in (FX, FK):
        s.add("Drips", cream, kit.prism(fr, c5.drips(-W / 2 + R, W / 2 - R, H - 0.04, spots, skirt=0.10), L / 2 - 0.02, L / 2 + 0.10))
    return s


def icing_modelled():
    """One poured surface: its top, its rounded shoulder, its side and every drip are the same sheet of faces, and
    the edge loops run down each drip."""
    s = Study("form-study-icing-modelled", 6, 1.5)
    L, W, H, R = CAKE
    _cake(s)
    n = 88
    outline = forms.resample(kit.rrect(0, 0, L, W, R, segs=6), n, turn=0.02)
    hem = forms.drips(n, 0.15, [(5, 3, 0.44), (14, 2, 0.20), (22, 3, 0.56), (31, 2, 0.24), (38, 2, 0.34), (49, 3, 0.46), (58, 2, 0.20), (66, 3, 0.38), (75, 2, 0.22), (83, 2, 0.30)], wave=0.2)
    s.add("Icing", s.t(T4, 0.45, 1.0), soft(forms.drape(outline, H, hem, thick=0.075, rows=2)))
    return s


# =========================================================================== boss on a plate
PLATE = (2.2, 0.50, 1.50)                           # long, thick, tall; the boss stands out of its -Y face


def _plate():
    L, T, H = PLATE
    return kit.bevel(kit.prism(FA, kit.rrect(0, H / 2, L, H, 0.18, segs=4), -T / 2, T / 2), 0.04, 2)


def _barrel(s, y0):
    """The lens that goes in the mount: a separate part, as it is in life."""
    L, T, H = PLATE
    s.add("Barrel", s.t(T3, 0.35, 0.90), c5.lathe(FA, 0.25, H / 2, [(0.36, y0), (0.36, y0 + 0.30), (0.33, y0 + 0.34)], sides=16))
    s.add("Glass", kit.cell_uv(c5.GLASS, 0.5), c5.lathe(FA, 0.25, H / 2, [(0.27, y0 + 0.30), (0.27, y0 + 0.315)], sides=16))


def boss_assembled():
    """As now: a turned mount pushed into the plate, a grip block pushed into its end. Each meets the plate in a crease."""
    s = Study("form-study-boss-assembled", 2, 1.5)
    L, T, H = PLATE
    body = s.t(T1, 0.35, 0.95)
    s.add("Plate", body, _plate())
    s.add("Mount", body, c5.lathe(FA, 0.25, H / 2, [(0.56, T / 2 - 0.02), (0.56, T / 2 + 0.26), (0.50, T / 2 + 0.32)], sides=16))
    s.add("Grip", body, kit.bevel(kit.prism(UP, kit.rrect(-0.80, -T / 2 - 0.10, 0.42, 0.34, 0.10, segs=3), 0.14, H - 0.14), 0.04, 2))
    _barrel(s, T / 2 + 0.30)
    return s


def boss_modelled():
    """One casting: the mount and the grip are united with the plate (boolean union, cleaned) and each seam is turned
    into a fillet, so they rise out of the plate."""
    s = Study("form-study-boss-modelled", 2, 1.5)
    L, T, H = PLATE
    mount = c5.lathe(FA, 0.25, H / 2, [(0.56, T / 2 - 0.10), (0.56, T / 2 + 0.26), (0.50, T / 2 + 0.32)], sides=20, keep=True)
    form = forms.weld(_plate(), mount, radius=0.22, segs=5)
    grip = kit.bevel(kit.prism(UP, kit.rrect(-0.80, -T / 2 - 0.10, 0.42, 0.34, 0.10, segs=3), 0.14, H - 0.14), 0.05, 2)
    form = forms.weld(form, grip, radius=0.12, segs=3)
    s.add("Body", s.t(T1, 0.35, 0.95), form)
    _barrel(s, T / 2 + 0.30)
    return s


# =========================================================================== casing
CASE = (2.6, 1.5, 1.5)                              # long (X), wide, tall


def casing_assembled():
    """As now: a chamfered box; panels, a band, vents and a grip set on it; a hood made of a flared prism ring."""
    s = Study("form-study-casing-assembled", 4, 1.7)
    L, W, H = CASE
    white, dark, cyan, grey = s.t(T4, 0.45, 1.0), s.t(T3, 0.30, 0.85), kit.flat(T2, 0.75, 0.0), s.t(T1, 0.40, 0.95)
    s.add("Body", white, c5.box(-L / 2, L / 2, -W / 2, W / 2, 0.0, H, c=0.16, e=0.05))
    for fr in (FA, FF):
        s.add("Panels", grey, kit.chamfer(kit.prism(fr, c5.cutrect(-0.25, H * 0.50, 1.30, 0.80, 0.10), W / 2 - 0.02, W / 2 + 0.05), width=0.025))
    s.add("Band", cyan, c5.box(0.62, 0.76, -W / 2 - 0.03, W / 2 + 0.03, 0.04, H + 0.03, e=0))
    for k in range(4):
        x = -0.90 + 0.22 * k
        s.add("Vents", dark, c5.box(x - 0.06, x + 0.06, -0.36, 0.36, H - 0.02, H + 0.035, e=0))
    s.add("Grip", dark, c5.box(-0.95, -0.35, W / 2 - 0.04, W / 2 + 0.30, 0.25, H - 0.25, c=0.08, e=0.04))
    s.add("Hood", dark, kit.ring(FX, c5.cutrect(0, H / 2, 1.50, 1.30, 0.14), c5.cutrect(0, H / 2, 1.30, 1.10, 0.10), L / 2 - 0.02, L / 2 + 0.55))
    return s


def casing_modelled():
    """One shell lofted through sections that change size and roundness (so it is shaped, not boxed), then worked
    into: side panels and vents inset and sunk, a band raised out of a loop of its own faces. The hood is one
    surface whose two ends are joined by a tunnel. The grip is a coarse cage, subdivided with its back edge held."""
    s = Study("form-study-casing-modelled", 4, 1.7)
    L, W, H = CASE
    white, dark, cyan, grey = s.t(T4, 0.45, 1.0), s.t(T3, 0.30, 0.85), kit.flat(T2, 0.75, 0.0), s.t(T1, 0.40, 0.95)
    n = 28
    sec = lambda w, h, p, z: forms.superellipse(0, z, w, h, p, n)               # noqa: E731
    # shaped, not boxed: a wedge that is taller and wider behind, its ends drawn in over two steps, corners tight
    stations = [(-L / 2, 1.20, 1.22, 5.0, 0.75), (-L / 2 + 0.08, 1.42, 1.44, 6.0, 0.745), (-L / 2 + 0.20, W, 1.50, 6.5, 0.75), (0.62, W - 0.06, 1.42, 6.5, 0.71), (0.76, W - 0.06, 1.41, 6.5, 0.705),
                (L / 2 - 0.16, W - 0.10, 1.36, 6.5, 0.68), (L / 2 - 0.06, 1.30, 1.26, 6.0, 0.68), (L / 2, 1.12, 1.06, 5.0, 0.68)]
    body = forms.shell(FX, [(sec(w, h, p, z), x) for x, w, h, p, z in stations])
    top = lambda x: 1.50 - 0.08 * (x + 1.10) / 1.72                              # noqa: E731
    side = lambda x: 0.75 - 0.03 * (x + 1.10) / 1.72                             # noqa: E731
    # loops where the features will start and stop
    slots = [(-0.92 + 0.22 * k, -0.92 + 0.22 * k + 0.12) for k in range(4)]
    for x in [-0.98, 0.42] + [v for pair in slots for v in pair]:
        forms.slice(body, (x, 0, 0), (1, 0, 0))
    for z in (0.47, 1.03):                               # well inside the flat of the side: a loop a hair from an existing one leaves slivers
        forms.slice(body, (0, 0, z), (0, 0, 1))
    # the band: the loop of faces between two stations, raised out of the surface
    band = forms.region(body, lambda c, nm: 0.62 < c.x < 0.76 and abs(nm.x) < 0.5)
    made = {"band": [], "panel": [], "vent": []}

    def work(key, faces, **how):
        floor, wall, _ = forms.recess(body, faces, **how)
        made[key] += floor + wall
    work("band", band, inset=0.0, depth=-0.035, taper=0.012)
    # a panel sunk into the show side, and four vents sunk into the top
    for sy in (-1,):                                     # the show side; the grip sits on the other
        work("panel", forms.region(body, lambda c, nm, sy=sy: nm.y * sy > 0.9 and -0.98 < c.x < 0.42 and 0.47 < c.z < 1.03), inset=0.045, depth=0.045, taper=0.02)
    for x0, x1 in slots:
        work("vent", forms.region(body, lambda c, nm, x0=x0, x1=x1: nm.z > 0.9 and x0 < c.x < x1 and abs(c.y) < 0.42), inset=0.0, depth=0.05, taper=0.012)
    what = forms.tagger(body, **made)
    colour = {"band": cyan, "panel": grey, "vent": dark, None: white}

    def paint(co, nm, q):
        return colour[what(q)](co, nm, q)
    s.add("Body", paint, body)
    # the hood: one flared surface, capped; the caps inset, then joined through
    hn = 20
    hs = lambda w, h, p: forms.superellipse(0, H / 2, w, h, p, hn)             # noqa: E731
    hood = forms.shell(FX, [(hs(1.16, 1.04, 3.6), L / 2 - 0.05), (hs(1.22, 1.08, 4.0), L / 2 + 0.06), (hs(1.52, 1.30, 4.4), L / 2 + 0.52), (hs(1.50, 1.28, 4.4), L / 2 + 0.56)])
    back, front = forms.region(hood, lambda c, nm: nm.x < -0.9), forms.region(hood, lambda c, nm: nm.x > 0.9)
    for cap in (back, front):
        forms.recess(hood, cap, inset=0.09, depth=0.0, taper=0.0)
    forms.tunnel(hood, [f for f in back if f.is_valid], [f for f in front if f.is_valid])
    s.add("Hood", dark, hood)
    # the grip: eight-cornered cage, subdivided twice; the edges against the body are held
    cage = kit.prism(UP, kit.rect(-0.65, W / 2 + 0.10, 0.62, 0.44), 0.22, H - 0.22)
    grip = forms.subdivide(cage, 2, hold=lambda e: 0.9 if all(abs(v.co.y - (W / 2 - 0.12)) < 1e-4 for v in e.verts) else 0.55)
    s.add("Grip", dark, soft(grip))
    return s


# =========================================================================== skull
SK = (1.15, 0.98, 0.98, 1.28)                       # half length, half width, half height, height of its middle


def skull_assembled():
    """As now: a ball for the cranium with two holes cut, brows, cheekbones, a block for the jaw and cones for
    teeth, each a shape of its own pushed into the ball."""
    s = Study("form-study-skull-assembled", 7, 2.3)
    rx, ry, rz, zc = SK
    bone, tooth, dark = s.t(T1, 0.40, 1.0), s.t(T1, 0.70, 1.0), kit.cell_uv(DARK, 0.5)
    steps = 9
    prof = [(math.sin(math.pi * k / steps), zc - math.cos(math.pi * k / steps)) for k in range(steps + 1)]
    prof[0], prof[-1] = (0.0, zc - 1.0), (0.0, zc + 1.0)
    ball = c5.lathe(UP, 0.0, 0.0, prof, sides=18, soft=True, keep=True)
    for v in ball.verts:
        v.co.x, v.co.y, v.co.z = v.co.x * rx, v.co.y * ry, zc + (v.co.z - zc) * rz
    ze = zc + 0.12
    holes = [c5.lathe(FX, sy * 0.40, ze, [(0.27, 0.60), (0.27, 1.80)], sides=14, keep=True) for sy in (-1, 1)]
    holes.append(kit.prism(FX, c5.ccw([(-0.13, zc - 0.34), (0.13, zc - 0.34), (0.0, zc - 0.08)]), 0.80, 1.80))
    ball = kit.cut(ball, c5.bench.pieces(*holes))
    inside = lambda q: (q.x / rx) ** 2 + (q.y / ry) ** 2 + ((q.z - zc) / rz) ** 2 < 0.90        # noqa: E731
    s.add("Skull", lambda co, nm, q: dark if inside(q) else bone(co, nm, q), ball)
    front = lambda y, z: rx * math.sqrt(max(0.0, 1 - (y / ry) ** 2 - ((z - zc) / rz) ** 2))    # noqa: E731
    for sy in (-1, 1):
        a, b = (front(sy * 0.08, ze + 0.25) - 0.03, sy * 0.08, ze + 0.25), (front(sy * 0.74, ze + 0.40) - 0.03, sy * 0.74, ze + 0.40)
        s.add("Brow", bone, soft(c5.spindle(a, b, [(0.07, 0.0), (0.15, 0.15), (0.16, 0.6), (0.08, 1.0)], sides=10, soft=True)))
        s.add("Cheeks", bone, c5.ball(front(sy * 0.62, zc - 0.30) - 0.06, sy * 0.62, zc - 0.30, 0.22))
    s.add("Jaw_Upper", bone, soft(c5.box(0.30, 1.10, -0.62, 0.62, zc - 0.86, zc - 0.50, c=0.16, top=0.06, bottom=0.05, soft=True)))
    s.add("Jaw_Lower", bone, soft(c5.box(0.20, 1.14, -0.60, 0.60, 0.02, 0.26, c=0.18, top=0.06, bottom=0.05, soft=True)))
    for sy in (-1, 1):
        for x, y, z0, z1, r in ((1.00, 0.50, zc - 0.84, zc - 1.12, 0.085), (0.80, 0.55, zc - 0.84, zc - 1.06, 0.075), (0.60, 0.55, zc - 0.84, zc - 1.04, 0.07), (1.06, 0.20, zc - 0.84, zc - 1.08, 0.08),
                                (1.02, 0.48, 0.24, 0.44, 0.075), (0.82, 0.52, 0.24, 0.42, 0.07), (1.08, 0.18, 0.24, 0.42, 0.07)):
            s.add("Teeth", tooth, soft(c5.spindle((x, sy * y, z0), (x, sy * y, z1), [(r, 0.0), (r * 0.9, 0.45), (r * 0.3, 1.0)], sides=8, soft=True)))
    return s


def skull_modelled():
    """One surface. An all-quad ball is shaped into cranium and face; brow, cheekbones and temples are raised and
    sunk in that surface; the eye sockets and nose are patches of it made round, inset and pushed in; the upper teeth
    are faces of its jaw line inset and pulled out. The lower jaw, a separate bone, is one section swept round a
    path, with its teeth pulled out of its top faces."""
    s = Study("form-study-skull-modelled", 7, 2.3)
    rx, ry, rz, zc = SK
    bone, dark, glow = s.t(T1, 0.40, 1.0), kit.cell_uv(DARK, 0.5), kit.flat(T2, 0.80, 0.0)
    bm = forms.quad_ball(8)
    smooth = lambda a, b, x: max(0.0, min(1.0, (x - a) / (b - a))) ** 2 * (3 - 2 * max(0.0, min(1.0, (x - a) / (b - a))))      # noqa: E731

    def shape(co):
        k = smooth(-0.05, -0.75, co.z)                          # 0 above the eyes, 1 at the jaw
        f = smooth(-0.20, 0.50, co.x)                           # 0 behind the ears, 1 on the face
        if co.x < 0:
            co.x *= 1.10                                        # the cranium is long behind
        co.x += 0.15 * k * f                                    # the upper jaw comes forward...
        co.y *= 1.0 - 0.24 * k * f                              # ...and is narrower than the cranium
        co.z = max(co.z, -0.82 + 0.34 * (1 - smooth(-0.20, 0.25, co.x)))        # cut level underneath: lower under the jaw than under the cranium
        return co
    forms.warp(bm, shape)
    feats = []
    for sy in (-1, 1):
        feats += [forms.ridge((0.98, sy * 0.10, 0.37), (0.74, sy * 0.70, 0.47), 0.22, (0.13, 0.0, 0.03)),                  # brow
                  forms.bulge((0.74, sy * 0.60, -0.16), 0.28, (0.07, sy * 0.12, 0.0)),                                    # cheekbone
                  forms.bulge((0.70, sy * 0.62, -0.56), 0.26, (0.0, -sy * 0.09, 0.0)),                                    # the hollow under it
                  forms.bulge((0.20, sy * 0.98, 0.10), 0.40, (0.0, -sy * 0.07, 0.0))]                                     # temple
    feats.append(forms.bulge((1.0, 0.0, 0.12), 0.20, (-0.03, 0.0, 0.0)))                                                   # the bridge of the nose sits back
    forms.sculpt(bm, *feats)
    middle = lambda fs: sum((f.calc_center_median() for f in fs), Vector()) / len(fs)             # noqa: E731
    nearest = lambda p: min(bm.faces, key=lambda f: (f.calc_center_median() - Vector(p)).length).calc_center_median()      # noqa: E731
    # the upper teeth: the faces of the flat underside that lie along its edge, each inset and pulled down
    under = set(forms.region(bm, lambda c, nm: nm.z < -0.95 and c.z < -0.80 and c.x > 0.30))
    along = [f for f in under if any(g not in under for e in f.edges for g in e.link_faces)]
    for f in along:
        forms.recess(bm, [f], inset=0.014, depth=-0.17, taper=0.022)
    # eye sockets and nose: patches made round, inset, pushed in
    made = {"glow": [], "dark": []}
    for sy in (-1, 1):
        c = nearest((0.90, sy * 0.38, 0.12))
        nm = Vector((0.95, sy * 0.22, 0.04)).normalized()
        patch = forms.region(bm, lambda q, _n, c=c: (q - c).length < 0.31)
        cm = middle(patch)
        forms.to_circle(bm, patch, cm, nm, 0.275)
        floor, wall, _ = forms.recess(bm, patch, inset=0.035, depth=0.36, taper=0.07, flat=True)
        made["glow"] += floor
        made["dark"] += wall
    c = nearest((1.06, 0.0, -0.24))
    patch = forms.region(bm, lambda q, _n: (q - c).length < 0.05)
    cm = middle(patch)
    for v in {v for f in patch for v in f.verts}:                # an upside-down heart: narrow at the top, wide below
        v.co.y *= 0.25 if v.co.z > cm.z else 1.7
        v.co.z += 0.07 if v.co.z > cm.z else -0.03
    floor, wall, _ = forms.recess(bm, patch, inset=0.02, depth=0.20, taper=0.03)
    made["dark"] += floor + wall
    size = lambda co: Vector((co.x * rx, co.y * ry, zc + co.z * rz))            # noqa: E731
    forms.warp(bm, size)
    what = forms.tagger(bm, **made)
    colour = {"glow": glow, "dark": dark, None: bone}

    def paint(co, nm, q):
        c = colour[what(q)]
        return c(co, nm, q) if callable(c) else c
    s.add("Skull", paint, soft(bm))
    # the lower jaw: one section swept round a path that rises at both ends
    zj = 0.20
    pts = [(-0.20, -0.84, zj + 0.80), (0.0, -0.76, zj + 0.05)] + [(0.24 + 0.86 * math.cos(math.radians(a)), 0.66 * math.sin(math.radians(a)), zj) for a in range(-80, 81, 20)] + [(0.0, 0.76, zj + 0.05), (-0.20, 0.84, zj + 0.80)]
    path = forms.respace(kit.fillet(pts, 0.22, 4), 0.19)

    def section(i, t):
        k = 0.78 + 0.22 * math.sin(math.pi * t)                 # fuller at the chin
        end = 1.0 + 0.9 * max(0.0, 1 - min(t, 1 - t) / 0.16)   # the rising ends are broad plates
        return forms.superellipse(0, 0, 0.25 * k, 0.38 * k * end, 3.6, 8)
    jaw = forms.sweep(path, section)
    tops = [f for f in forms.region(jaw, lambda q, nm: nm.z > 0.9 and q.x > 0.42 and q.z < zj + 0.25)]
    for f in tops:
        forms.recess(jaw, [f], inset=0.016, depth=-0.12, taper=0.024)
    s.add("Jaw", bone, soft(jaw))
    return s


STUDIES = {"skull": (skull_assembled, skull_modelled), "icing": (icing_assembled, icing_modelled), "boss": (boss_assembled, boss_modelled), "casing": (casing_assembled, casing_modelled)}


def spot(k, modelled):
    return (GAP[0] if modelled else 0.0), k * GAP[1]


def lineup():
    for k, name in enumerate(STUDIES):
        for i, kind in enumerate(("assembled", "modelled")):
            slug = f"form-study-{name}-{kind}"
            if f"JamNova_{slug}" in bpy.data.collections:
                x, y = spot(k, i)
                common.place(slug, (x, y, 0.0))
    bpy.context.view_layer.update()


def build(name):
    out = {}
    for fn in STUDIES[name]:
        s = fn()
        out[s.slug] = s.build()
    lineup()
    return out


def build_all():
    out = {}
    for name in STUDIES:
        out.update(build(name))
    return out


if __name__ == "__main__":
    print(build_all())
