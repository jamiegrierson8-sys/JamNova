"""The skull and chocolate cameras, sixth version (C49): complete assets, each form made the way that suits it.

C49 on the form studies: "I do not want you to replace our established modelling methodology or force every asset
into a single continuous mesh. I want you to expand your capabilities so you can choose the appropriate modelling
technique for each individual form." So this version is the fifth (`camera_tiers_v5.py`, read only) with only the
forms that gain from it modelled with `jamnova_forms.py`:

  tier 7, skull      the skull (a drawn side silhouette shaped into one surface, sockets and nose recessed to drawn
                     outlines, one level of subdivision with the rims held), the jawbone (one section swept round a
                     path), the teeth (separate, as teeth are); chassis, strap, magazine, reels, lens: kit, as before
  tier 6, chocolate  the icing (one poured surface with a rounded lip and drips that end in drops), the cream swirl
                     (one piped rope), the drizzle; the layered bar, hood, lens, bar pieces: kit, as before
  support 6          the melted chocolate over the biscuit and the glaze on the doughnut: poured surfaces

AWAITING VERDICT. Beside the fifth version, which is kept as judged; nothing in the kit or the rules is changed.

    in a Blender session: camera_tiers_v6.build_all()
"""
import importlib
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.dirname(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)
import desk_set_common as common  # noqa: E402
import camera_tiers_v5 as c5      # noqa: E402  (read only: helpers and the designs this version keeps)
import jamnova_forms as forms     # noqa: E402

importlib.reload(forms)
kit = common.kit
Frame, UP, at, chamfer, cut, cutrect, lathe, ngon, prism, rect, ring = (common.Frame, common.UP, common.at, common.chamfer, common.cut, common.cutrect, c5.lathe, common.ngon,
                                                                       common.prism, common.rect, common.ring)
FA, FF, FX, FK = c5.FA, c5.FF, c5.FX, c5.FK
SCALE, HEIGHT, DARK, GLASS, BLACK = c5.SCALE, c5.HEIGHT, c5.DARK, c5.GLASS, c5.BLACK
T1, T2, T3, T4, T5, T6 = c5.T1, c5.T2, c5.T3, c5.T4, c5.T5, c5.T6
box, beam, spindle, ball, smooth, knob, ccw = c5.box, c5.beam, c5.spindle, c5.ball, c5.smooth, c5.knob, c5.ccw
VERSION = "v6"


def soft(bm):
    """A modelled form: every edge smooth."""
    return kit.Piece.of(bm, soft=True)


def skin(tier):
    name = f"JamNova_CameraTier{tier:02d}{VERSION}"
    mat = bpy.data.materials.get(name)
    if mat is None:
        path = os.path.join(common.ROOT, "assets", "textures", f"camera-tiers-{VERSION}", f"camera-tier-{tier:02d}-{VERSION}-atlas.png")
        mat = kit.atlas_material(name, bpy.data.images.load(path, check_existing=True))
    return mat


def Cam(n, top):
    c5.TIER = n
    c = c5.Thing(f"camera-tier-{n:02d}-{VERSION}", f"CAM{n:02d}{VERSION}", top)
    c.tier = n
    return c


def Stand(n):
    c5.TIER = n
    s = c5.Thing(f"camera-stand-{n:02d}-{VERSION}", f"STD{n:02d}{VERSION}", HEIGHT[n])
    s.tier = n
    return s


def step(a, b, x):
    """0 at a, 1 at b, level at both (a and b in either order)."""
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


# =========================================================================== 7: skull
# The skull is drawn about its own middle: x towards the face, z up, in authored units.
SKULL_SIDE = [(-1.00, -0.88), (-1.22, -0.50), (-1.30, 0.05), (-1.14, 0.56), (-0.62, 0.92), (0.12, 0.98), (0.72, 0.84), (1.08, 0.62), (1.23, 0.44),
              (1.12, 0.16), (1.26, -0.08), (1.25, -0.34), (1.37, -0.46), (1.36, -0.60), (0.62, -0.60), (0.52, -0.88)]
EYE = [(-0.37, 0.04), (-0.12, 0.27), (0.24, 0.35), (0.44, 0.16), (0.42, -0.13), (0.19, -0.33), (-0.16, -0.32), (-0.38, -0.15)]      # (outward, up): heavy inner brow, round below
NOSE = [(0.0, 0.22), (0.12, 0.03), (0.23, -0.15), (0.09, -0.21), (0.0, -0.14), (-0.09, -0.21), (-0.23, -0.15), (-0.12, 0.03)]          # an upside-down heart


def skull_form():
    """The skull as one surface, about its own middle. Returns (mesh, what): what(point) names the socket and nose
    interiors for painting.

    Silhouette first: SKULL_SIDE is the side view, drawn as points (long cranium, forehead, a brow that overhangs,
    the bridge of the nose set back, a muzzle that comes forward, a flat palate). An all-quad ball is shaped so its
    side view is that drawing and its width follows `wide` (broad cranium, narrower face, narrow muzzle; boxier at
    the face than behind). Then the planes of the face are raised and sunk in that surface, the sockets and the nose
    are patches of it drawn to EYE and NOSE and pushed in, and one level of subdivision rounds it with the socket and
    nose rims held, so they stay as edges."""
    side = forms.polar(forms.rounded(SKULL_SIDE, 2))

    def wide(x, z):
        w = 1.0 - 0.13 * step(0.30, 1.10, x)                               # the face is narrower than the cranium
        w *= 1.0 - 0.22 * step(-0.16, -0.56, z) * step(0.15, 0.85, x)      # the muzzle narrower still
        w *= 1.0 - 0.07 * step(0.55, 0.98, z)
        return w * (1.0 - 0.05 * step(-0.60, -1.25, x))

    def shape(co):
        th, s = math.atan2(co.z, co.x), max(-1.0, min(1.0, co.y))
        face = step(-0.30, 0.75, math.cos(th))
        p = 2.25 + 1.05 * face                                             # round behind, squarer across the face
        m = (1.0 - abs(s) ** p) ** (1.0 / p)
        r = side(th)
        x, z = r * math.cos(th) * m, r * math.sin(th) * m
        return Vector((x, wide(x, z) * math.copysign(abs(s) ** 0.92, s), z))
    bm = forms.warp(forms.quad_ball(6), shape)
    feats = [forms.bulge((1.14, 0.0, 0.18), 0.20, (-0.05, 0.0, 0.0))]                                                      # between the brows
    for sy in (-1, 1):
        feats += [forms.ridge((1.16, sy * 0.16, 0.47), (0.90, sy * 0.80, 0.53), 0.25, (0.17, 0.0, -0.04)),                # the brow, overhanging
                  forms.bulge((0.93, sy * 0.70, -0.24), 0.30, (0.13, sy * 0.14, 0.0)),                                    # the cheekbone
                  forms.ridge((0.85, sy * 0.80, -0.26), (0.28, sy * 0.98, -0.20), 0.20, (0.0, sy * 0.10, 0.0)),           # its arch, back to the ear
                  forms.bulge((0.74, sy * 0.66, -0.60), 0.30, (-0.04, -sy * 0.15, 0.0)),                                  # the hollow under it
                  forms.bulge((0.42, sy * 0.92, 0.26), 0.36, (0.0, -sy * 0.10, 0.0))]                                     # the temple
    forms.sculpt(bm, *feats)
    made = {"dark": []}
    held = {}

    def sink(target, normal, outline, mirror, inset, depth, taper, grip, split=False):
        n = Vector(normal).normalized()
        up = (Vector((0, 0, 1)) - n * n.z).normalized()
        right = up.cross(n)
        radius = forms.polar(forms.rounded([(-u, v) for u, v in outline] if mirror else outline, 1))
        first = min(bm.faces, key=lambda f: (f.calc_center_median() - Vector(target)).length)
        seed = first.calc_center_median()
        if split:                                                          # a small feature on a coarse surface: give it vertices to take its shape
            bmesh.ops.subdivide_edges(bm, edges=list(first.edges), cuts=1, use_grid_fill=True)
            bm.normal_update()

        def inside(q, _n):
            d = q - seed
            flat = d - n * d.dot(n)
            return abs(d.dot(n)) < 0.45 and flat.length < grip * radius(math.atan2(flat.dot(up), flat.dot(right)))
        patch = forms.region(bm, inside)
        mid = sum((f.calc_center_median() for f in patch), Vector()) / len(patch)
        forms.to_outline(bm, patch, mid, n, (0, 0, 1), radius)
        floor, wall, border = forms.recess(bm, patch, inset=inset, depth=depth, taper=taper, flat=True)
        made["dark"] += floor + wall
        walls, floors = set(wall), set(floor)
        for f in wall:
            for e in f.edges:
                others = [g for g in e.link_faces if g is not f]
                if others and others[0] not in walls:
                    held[e] = 0.35 if others[0] in floors else 0.75       # the rim holds; the floor's corner is softer
        print('patch', len(patch), 'border', len(forms._border(patch)))
    for sy in (-1, 1):
        sink((1.02, sy * 0.48, 0.13), (0.95, sy * 0.28, 0.05), EYE, sy < 0, 0.05, 0.46, 0.10, 0.80)
    sink((1.26, 0.0, -0.25), (1.0, 0.0, 0.06), NOSE, False, 0.025, 0.26, 0.05, 0.9, split=True)
    for f in made["dark"]:                                                 # marked on the cage, so the mark comes through the subdivision
        f.material_index = 1
    bm = forms.subdivide(bm, 1, hold=lambda e: held.get(e, 0.0))
    what = forms.tagger(bm, dark=[f for f in bm.faces if f.material_index == 1])
    for f in bm.faces:
        f.material_index = 0
    return bm, what


def tooth(root, facing, wide, deep, length, down=True, point=0.35):
    """One tooth, planted at `root` and facing `facing` (a horizontal direction): a rounded block that narrows to a
    blunt tip. point: how narrow the tip is against the root (a fang near 0.15, a grinder near 0.6)."""
    r, f = Vector(root), Vector((facing[0], facing[1], 0.0)).normalized()
    t = Vector((-f.y, f.x, 0.0))
    sgn = -1.0 if down else 1.0
    rings = []
    for k, (h, sc) in enumerate(((-0.30, 0.92), (0.0, 1.0), (0.45, 0.94), (0.82, point + (1 - point) * 0.45), (0.97, point * 0.8))):
        rings.append([r + t * a + f * b + Vector((0, 0, sgn * h * length)) for a, b in forms.superellipse(0, 0, wide * sc, deep * sc, 3.0, 8)])
    rings.append([r + Vector((0, 0, sgn * length))])
    return forms.loops(rings)


def jawbone(hinge, angle, side_pt, chin_x, low, chin_low, tall=0.46, chin_tall=0.30):
    """The lower jaw: one section swept from one hinge down the rising plate, along the side, round the chin and up
    to the other hinge. The section is a broad thin plate where it rises, a deep bar along the side, and lower and
    thicker at the chin, which dips (here, under the lens)."""
    hx, hy, hz = hinge
    ax, ay = angle
    sx, sy = side_pt
    pts = [(hx, hy, hz), (hx + 0.03, hy, (hz + low) / 2 + 0.10), (ax, ay, low + 0.06), (sx, sy, low), (chin_x - 0.14, sy * 0.60, (low + chin_low) / 2), (chin_x, 0.0, chin_low)]
    pts = pts + [(x, -y, z) for x, y, z in reversed(pts[:-1])]
    path = forms.respace(kit.fillet(pts, 0.20, 4), 0.20)
    total = len(path) - 1

    def section(i, t):
        u = min(t, 1 - t) * 2                                              # 0 at a hinge, 1 at the chin
        rise = 1.0 - step(0.24, 0.42, u)                                   # 1 on the rising plate
        chin = step(0.74, 0.98, u)
        height = (tall + (chin_tall - tall) * chin) * (1.0 - 0.14 * rise)
        thick = 0.24 + 0.08 * chin - 0.06 * rise
        if i in (0, total):
            return (0.0, 0.0)
        end = 0.72 if i in (1, total - 1) else 1.0
        return forms.superellipse(0, 0, thick * end, height * end, 3.4, 8)
    return forms.sweep(path, section), path


def cam07():
    """3.1 long, 2.2 wide, 3.9 tall with its reels. The fifth version's camera with its skull redrawn. The skull is one
    modelled surface with a long cranium, a heavy overhanging brow, large angular sockets with a purple light deep in
    each, cheekbones, a heart-shaped nose and a muzzle; the teeth are separate; the jawbone is one swept form with
    rising plates up to its hinges. The lens comes out of the open mouth. Everything that makes it a camera is kit
    construction, as before: the iron chassis, the strap over the crown with the magazine and reels, the monitor, the
    bone handle, the spine, the eyepiece."""
    c = Cam(7, 4.0)
    add = c.add
    Z0 = 0.14
    P_BONE, P_TOOTH, P_GLOW, P_IRON, P_PURP, P_SHADE = c.t(T1, 0.40, 1.0), c.t(T1, 0.72, 1.0), kit.flat(T2, 0.80, 0.0), c.t(T3, 0.30, 0.85), c.t(T4, 0.40, 0.95), c.t(T5, 0.35, 0.90)
    C = Vector((-0.10, 0.0, Z0 + 1.86))                              # the skull's middle
    lz = Z0 + 0.80
    skull, what = skull_form()
    forms.warp(skull, lambda co: co + C)
    hit = forms.caster(skull)
    dark = kit.cell_uv(DARK, 0.5)
    add("Skull", lambda co, n, q: dark if what(q - C) else P_BONE(co, n, q), soft(skull))
    for sy in (-1, 1):
        add("Glow", P_GLOW, ball(C.x + 0.80, sy * 0.48, C.z + 0.12, 0.15))
    # the teeth: separate, planted round the muzzle beside the lens and along the jawbone
    palate = C.z - 0.60
    for sy in (-1, 1):
        for ang, w, d, ln, pt in ((33, 0.27, 0.21, 0.60, 0.18), (52, 0.21, 0.18, 0.36, 0.55), (69, 0.21, 0.18, 0.32, 0.6), (86, 0.20, 0.18, 0.28, 0.6)):
            a = math.radians(ang * sy)
            dirn = Vector((math.cos(a), math.sin(a), 0.0))
            p = hit((C.x + 0.55, 0.0, palate + 0.07), dirn)
            if p is None:
                continue
            add("Teeth", P_TOOTH, soft(tooth((p.x - dirn.x * (d * 0.5 + 0.03), p.y - dirn.y * (d * 0.5 + 0.03), palate + 0.02), dirn, w, d, ln, True, pt)))
    jaw, path = jawbone((0.10, 0.88, Z0 + 1.02), (0.20, 0.87), (0.84, 0.76), 1.36, Z0 + 0.19, Z0 + 0.07)
    add("Jaw_Lower", P_BONE, soft(jaw))
    for sy in (-1, 1):
        for x, y, w, d, ln, pt in ((1.10, 0.66, 0.25, 0.20, 0.50, 0.18), (0.88, 0.745, 0.21, 0.18, 0.30, 0.55), (0.66, 0.775, 0.21, 0.18, 0.27, 0.6), (0.44, 0.80, 0.20, 0.18, 0.25, 0.6)):
            add("Teeth", P_TOOTH, soft(tooth((x, sy * y, Z0 + 0.19 + 0.19), (0.45, sy * 1.0), w, d, ln, False, pt)))
        fr = FA if sy < 0 else FF
        add("Hinges", P_IRON, lathe(fr, -sy * 0.10 if fr is FF else 0.10, Z0 + 1.02, [(0.24, 0.70), (0.24, 1.02), (0.18, 1.07)], sides=12))
        add("Hinge_Bolts", P_PURP, c5._knob(fr, -sy * 0.10 if fr is FF else 0.10, Z0 + 1.02, 1.06, 0.09, 0.05, sides=6))
    add("Body_Dark", DARK, box(0.43, 0.56, -0.66, 0.66, Z0 + 0.30, Z0 + 1.26, e=0))
    bt = lambda cell, lo, hi: kit.tone(cell, lz - 0.7, lz + 0.7, lo, hi, 0.0)                      # noqa: E731
    c5.lens(c, 0.0, lz, 0.50, [(0.62, 0.50, bt(T3, 0.25, 0.80), "plain"), (0.12, 0.56, bt(T4, 0.45, 1.0), "ring"), (0.26, 0.52, bt(T3, 0.25, 0.80), "grip"),
                               (0.10, 0.57, P_GLOW, "glow"), (0.24, (0.50, 0.57), bt(T3, 0.25, 0.80), "plain")], rim=0.14)
    # the chassis the skull sits in: riveted iron, a monitor in the show side, a light line, a battery behind
    body = c.body("Chassis", box(-1.26, 0.45, -0.74, 0.74, Z0, Z0 + 1.06, c=0.10, e=0, top=0.05, bottom=0.05), P_IRON)
    c5.screen(c, body, FA, 0.74, -0.64, Z0 + 0.60, 1.04, 0.58, "S1", bezel=0.07, paint=P_PURP)
    for fr, a0 in ((FA, -1.20), (FF, -0.36)):
        add("Rivets", P_SHADE, *[c5._knob(fr, a0 + 0.13 + 0.26 * k, Z0 + 0.13, 0.73, 0.06, 0.045, sides=6) for k in range(6)])
    add("Glow", P_GLOW, prism(FF, rect(0.40, Z0 + 0.66, 1.20, 0.09), 0.73, 0.775))
    add("Battery", P_PURP, box(-1.56, -1.23, -0.48, 0.48, Z0 + 0.16, Z0 + 0.88, c=0.08, e=0, top=0.04, bottom=0.04))
    add("Bone_Handle", P_BONE, *c5.bone((-1.34, 1.10, Z0 + 0.36), (-0.14, 1.10, Z0 + 0.36), r=0.12, knob_r=0.19))
    add("Brackets", P_SHADE, *[box(x - 0.10, x + 0.10, 0.72, 1.12, Z0 + 0.30, Z0 + 0.42, e=0.03) for x in (-1.08, -0.40)])
    # the strap over the crown, fitted to the skull, riveted, carrying the magazine and two reels
    xs = -0.30

    def reach(a):                                                    # how far the skull reaches from the strap's axis, at angle a (the most, across the strap's width)
        far = []
        for x in (xs - 0.15, xs, xs + 0.15):
            p = hit((x, 0.0, C.z), (0.0, math.cos(a), math.sin(a)))
            far.append((p - Vector((x, 0.0, C.z))).length if p else 0.9)
        return max(far)

    def section(grow, n=24):
        return [((reach(2 * math.pi * i / n) + grow) * math.cos(2 * math.pi * i / n), C.z + (reach(2 * math.pi * i / n) + grow) * math.sin(2 * math.pi * i / n)) for i in range(n)]
    add("Strap", P_IRON, chamfer(ring(FX, section(0.08), section(-0.14), xs - 0.17, xs + 0.17), width=0.025))
    for i in (-2, -1, 1, 2):
        a = math.radians(90 + 27 * i)
        r = reach(a) + 0.06
        add("Rivets", P_SHADE, smooth(c5._lathe(Frame((xs, r * math.cos(a), C.z + r * math.sin(a)), (0.0, math.cos(a), math.sin(a)), up=(1, 0, 0)), 0, 0,
                                                [(0.075, -0.02), (0.075, 0.03), (0.04, 0.06), (0.0, 0.065)], sides=10, soft=True)))
    zm = Z0 + 2.94
    add("Magazine", P_IRON, box(-1.00, 0.40, -0.30, 0.30, Z0 + 2.30, zm, c=0.08, e=0, top=0.05))
    for x, turn in ((-0.82, 0.0), (0.22, 36.0)):
        c5.reel(c, "Reels", x, zm + 0.38, -0.20, 0.20, 0.50, P_SHADE, hub=P_PURP, film=c.t(BLACK, 0.20, 0.55), spokes=5, turn=turn)
    # behind: a spine down the back of the skull, the eyepiece beside it
    for th in (150, 166, 182, 198, 214):
        a = math.radians(th)
        p = hit(C, (math.cos(a), 0.0, math.sin(a)))
        x, z = p.x + 0.02 * math.cos(a), p.z + 0.02 * math.sin(a)
        add("Spine", P_BONE, smooth(box(x - 0.15, x + 0.15, -0.21, 0.21, z - 0.105, z + 0.105, c=0.07, top=0.04, bottom=0.04, soft=True)))
    ey, ez = 0.50, C.z + 0.10
    d0 = -hit((-3.0, ey, ez), (1, 0, 0)).x - 0.10
    add("Eyepiece", P_IRON, lathe(FK, -ey, ez, [(0.24, d0), (0.24, d0 + 0.42), (0.30, d0 + 0.48), (0.30, d0 + 0.60)], sides=14))
    add("Glow", P_GLOW, lathe(FK, -ey, ez, [(0.21, d0 + 0.55), (0.21, d0 + 0.625)], sides=14))
    c5.foot_plate(c, P_SHADE, -0.75, 0.45, -0.55, 0.55)
    return c.done()


# =========================================================================== 6: chocolate
def along(outline, x, y):
    """How far round a closed outline (0..1) the point nearest (x, y) lies: where a drip is put, said as a place."""
    pts = [Vector(q) for q in outline]
    seg = [(pts[(i + 1) % len(pts)] - q).length for i, q in enumerate(pts)]
    total, acc, best = sum(seg), 0.0, (1e9, 0.0)
    for i, q in enumerate(pts):
        e = pts[(i + 1) % len(pts)] - q
        t = max(0.0, min(1.0, (Vector((x, y)) - q).dot(e) / e.length_squared)) if seg[i] else 0.0
        d = (q + e * t - Vector((x, y))).length
        if d < best[0]:
            best = (d, (acc + seg[i] * t) / total)
        acc += seg[i]
    return best[1]


def icing(outline, top, base, drips, thick=0.10, step_=0.40, wave=0.25, waves=7, rows=2, drop=1.45, inner=0.82):
    """A poured layer over a block whose plan is `outline`: drips are [(x, y, half width, extra length)], said by
    where they are. Between them the hem rises and falls gently, as a poured edge does."""
    runs = [(along(outline, x, y), half, extra) for x, y, half, extra in drips]
    pts, extra, swell = forms.columns(outline, step_, runs)
    n = len(pts)
    hem = [base * (1.0 + wave * math.sin(2 * math.pi * waves * i / n + 0.7)) + e for i, e in enumerate(extra)]
    return forms.pour(pts, top, hem, swell, thick=thick, rows=rows, drop=drop, inner=inner)


def swirl(x, y, z, radius, height, turns=3.0, rope=0.15, per_turn=12):
    """Piped cream: one rope coiled up to a point."""
    count = int(turns * per_turn)
    path = []
    for k in range(count + 1):
        t = k / count
        a = 2 * math.pi * turns * t
        r = radius * (1.0 - t) ** 0.85
        path.append((x + r * math.cos(a), y + r * math.sin(a), z + height * (t ** 1.15)))
    path = [(path[0][0], path[0][1], z - rope)] + path

    def section(i, t):
        if i in (0, len(path) - 1):
            return (0.0, 0.0)
        w = rope * (1.0 - 0.60 * t) * (0.7 if i == 1 else 1.0)
        return forms.superellipse(0, 0, 2 * w, 2 * w * 0.92, 2.0, 8)
    return forms.sweep(path, section)


def cam06():
    """3.4 long with its hood, 2.1 wide, 2.9 tall with its topping. The fifth version's camera, a filled bar in layers
    (dark chocolate, wafer with a cream line, milk chocolate moulded in segments) with a biscuit hood round a chocolate
    lens. What is poured or piped is now modelled as it would form: the icing is one surface that rounds over the
    bar's edge, hangs to an uneven hem with a fat rolled lip, and runs down in drips that end in drops; the cream is
    one piped rope coiled to a point under the cherry. The layered bar, hood, lens, bar pieces, wafer roll, eyepiece
    and dial are kit construction, as before."""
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
    # the icing: poured, one surface
    top = ZI + 0.02
    plan = kit.rrect(-0.15, 0.0, 2.30, 2.00, 0.13, segs=3)
    drips = [(-1.00, -1.0, 0.09, 0.40), (-0.56, -1.0, 0.11, 0.74), (-0.10, -1.0, 0.08, 0.26), (0.32, -1.0, 0.10, 0.54), (0.74, -1.0, 0.07, 0.24),
             (-0.92, 1.0, 0.08, 0.28), (-0.46, 1.0, 0.10, 0.58), (0.02, 1.0, 0.08, 0.32), (0.50, 1.0, 0.11, 0.80), (0.84, 1.0, 0.07, 0.26),
             (1.0, -0.86, 0.07, 0.34), (1.0, 0.85, 0.07, 0.42), (-1.30, -0.66, 0.09, 0.56), (-1.30, 0.60, 0.08, 0.40)]
    add("Icing", P_CREAM, soft(icing(plan, top, 0.20, drips, thick=0.10)))
    it = top + 0.10                                                 # the icing's top
    # the lens: a chocolate barrel with a cream ring inside a biscuit hood
    lz = Z0 + 0.84
    bt = lambda cell, lo, hi: kit.tone(cell, lz - 0.8, lz + 0.8, lo, hi, 0.0)                      # noqa: E731
    c5.lens(c, 0.0, lz, 0.98, [(0.22, 0.62, bt(T2, 0.35, 0.90), "plain"), (0.12, 0.66, bt(T4, 0.55, 1.0), "ring"), (0.22, 0.58, bt(T1, 0.35, 0.90), "plain")], rim=0.14, glass=0.64)
    c5.hood(c, "Hood", P_WAFER, 1.22, 2.02, 0.0, lz, (1.44, 1.30), (1.96, 1.64), t=0.11, back=0.12, corner=0.16, inner=bt(T2, 0.25, 0.60))
    add("Hood_Band", P_CREAM, chamfer(ring(FX, cutrect(0, lz, 2.02, 1.70, 0.19), cutrect(0, lz, 1.80, 1.48, 0.13), 1.80, 1.93), width=0.025))
    # in the icing: two pieces of a bar, a wafer roll, sprinkles, piped cream with a cherry
    for p0, p1, w in (((-0.78, -0.34, it - 0.06), (-1.02, -0.40, ZI + 0.98), 0.66), ((-0.46, 0.34, it - 0.06), (-0.22, 0.50, ZI + 0.86), 0.58)):
        add("Bar_Pieces", P_DARKC, beam(p0, p1, 0.20, w, e=0.035, side=(0, 1, 0)))
    add("Wafer_Roll", P_WAFER, spindle((-0.98, 0.52, it - 0.06), (-1.16, 0.74, ZI + 1.08), [(0.15, 0.0), (0.15, 1.0)], sides=10))
    add("Wafer_Roll_Bands", P_DARKC, *[spindle((-0.98, 0.52, it - 0.06), (-1.16, 0.74, ZI + 1.08), [(0.185, t), (0.185, t + 0.10)], sides=10) for t in (0.34, 0.58, 0.82)])
    sx, sy = 0.40, -0.10
    add("Swirl", P_CREAM, soft(swirl(sx, sy, it + 0.13, 0.27, 0.62, turns=2.6, rope=0.215)))
    add("Cherry", P_CHERRY, ball(sx, sy, it + 0.88, 0.18))
    add("Cherry_Stalk", P_DARKC, beam((sx, sy, it + 1.02), (sx + 0.12, sy + 0.06, it + 1.30), 0.075, 0.075, e=0))
    for k, (x, y, turn, cell) in enumerate(((0.86, 0.62, 30, T5), (0.78, -0.72, 110, T3), (-0.06, 0.78, 70, T5), (0.10, -0.74, 160, T6), (-1.12, -0.02, 20, T5), (0.90, 0.10, 95, T3))):
        a = math.radians(turn)
        add("Sprinkles", c.t(cell, 0.60, 1.0), beam((x - 0.10 * math.cos(a), y - 0.10 * math.sin(a), it + 0.012), (x + 0.10 * math.cos(a), y + 0.10 * math.sin(a), it + 0.022), 0.10, 0.10, e=0.02))
    # behind: a wafer eyepiece; on the far side: a biscuit dial with a cream middle
    add("Eyepiece", P_WAFER, lathe(FK, 0.0, Z0 + 1.02, [(0.30, 1.28), (0.30, 1.62), (0.34, 1.66), (0.34, 1.76)], sides=14))
    add("Eyepiece_Glass", kit.tone(GLASS, Z0 + 0.82, Z0 + 1.22, 0.10, 0.55, 0.0), lathe(FK, 0.0, Z0 + 1.02, [(0.24, 1.70), (0.24, 1.735)], sides=14))
    add("Dial", P_WAFER, c5.ribbed(FF, 0.52, Z0 + 0.36, 0.30, 12, 0.98, 1.12, depth=0.04, inner=0.14), lathe(FF, 0.52, Z0 + 0.36, [(0.22, 0.94), (0.22, 1.10)], sides=12))
    add("Dial_Cream", P_CREAM, knob(FF, 0.52, Z0 + 0.36, 1.09, 0.13, 0.07, sides=12))
    c5.foot_plate(c, P_DARKC, -0.60, 0.50, -0.50, 0.50)
    return c.done()


def stand06():
    """The fifth version's support: three wafer rolls dipped in chocolate, pushed through a glazed ring doughnut, under
    a biscuit with chocolate melting over its edge. The doughnut is now a round ring with its glaze poured over it
    (one surface, an uneven hem, a few runs down the outside), and the melted chocolate on the biscuit is poured too."""
    s = Stand(6)
    add, H = s.add, HEIGHT[6]
    P_MILK, P_DARKC, P_WAFER, P_CREAM, P_PINK = s.t(T1, 0.40, 0.95), s.t(T2, 0.40, 0.95), s.t(T3, 0.45, 0.95), s.t(T4, 0.55, 1.0), s.t(T5, 0.50, 0.95)
    c5.head_plate(s, P_CREAM, -0.60, 0.50, -0.50, 0.50)
    add("Biscuit", P_WAFER, chamfer(lathe(UP, 0, 0, [(0.86, H - 0.38), (0.86, H - 0.14)], sides=14), width=0.04))
    rim = ngon(0, 0, 0.86, 14)
    melt = [(0.86 * math.cos(math.radians(a)), 0.86 * math.sin(math.radians(a)), 0.07, e) for a, e in ((30, 0.10), (120, 0.15), (215, 0.08), (300, 0.13))]
    add("Melt", P_DARKC, soft(icing(rim, H - 0.14, 0.085, melt, thick=0.06, step_=0.5, wave=0.2, waves=5, rows=1, drop=1.3, inner=0.80)))
    zc = H - 0.52
    add("Crown", P_MILK, lathe(UP, 0, 0, [(0.52, zc - 0.22), (0.60, zc - 0.10), (0.60, zc + 0.10), (0.48, zc + 0.18)], sides=12))
    for ang in (180.0, 60.0, -60.0):
        a = math.radians(ang)
        d = Vector((math.cos(a), math.sin(a), 0.0))
        top, foot = Vector((0, 0, zc)) + d * 0.32, d * 1.40 + Vector((0, 0, 0.06))
        add("Legs", P_WAFER, spindle(tuple(top), tuple(foot), [(0.21, 0.0), (0.21, 0.985)], sides=10))
        add("Leg_Bands", P_MILK, *[spindle(tuple(top), tuple(foot), [(0.24, t), (0.24, t + 0.06)], sides=10) for t in (0.14, 0.30, 0.62)])
        add("Dip", P_DARKC, spindle(tuple(top), tuple(foot), [(0.26, 0.76), (0.285, 0.80), (0.285, 0.98), (0.235, 1.0)], sides=10))
    # the doughnut: a round ring, and its glaze poured over it
    zd, big, small, squash = zc * 0.50, 0.84, 0.29, 0.74
    dough = [[((big + small * math.cos(math.radians(q))) * math.cos(2 * math.pi * k / 20), (big + small * math.cos(math.radians(q))) * math.sin(2 * math.pi * k / 20),
               zd + small * squash * math.sin(math.radians(q))) for k in range(20)] for q in range(0, 360, 36)]
    add("Doughnut", P_WAFER, soft(forms.loops(dough, wrap=True)))
    ringpts = ngon(0, 0, 1.0, 20)
    runs = [(along(ringpts, math.cos(math.radians(a)), math.sin(math.radians(a))), 0.085, e) for a, e in ((35, 0.20), (125, 0.12), (210, 0.24), (310, 0.15))]
    pts, extra, swell = forms.columns(ringpts, 0.6, runs)
    n = len(pts)
    angles = [math.atan2(q[1], q[0]) for q in pts]
    outer = [24.0 + 7.0 * math.sin(4 * angles[i] + 0.5) - math.degrees(extra[i] / small) for i in range(n)]
    inner = [150.0 + 6.0 * math.sin(3 * angles[i]) for i in range(n)]
    add("Glaze", P_PINK, soft(forms.glaze_ring((0, 0, zd), big, small, angles, outer, inner, thick=0.06, swell=swell, steps=4, squash=squash)))
    return s.done()


CAMERAS = {6: cam06, 7: cam07}
STANDS = {6: stand06}
GRID = c5.GRID
KEPT_STANDS = {7: "camera-stand-07-v5"}             # the supports this version does not redraw: the fifth version's, unchanged


def slug(n, stand=False):
    return f"camera-{'stand' if stand else 'tier'}-{n:02d}-{VERSION}"


def spot(n, old=False):
    """Fifth version in front (x = GRID), sixth behind it (x = 0), tier 6 and tier 7 side by side."""
    return (GRID[0] if old else 0.0), (n - 6.5) * GRID[1]


def lineup():
    for n in CAMERAS:
        x, y = spot(n)
        stand = slug(n, True) if n in STANDS else KEPT_STANDS.get(n)
        if stand and f"JamNova_{stand}" in bpy.data.collections and n in STANDS:
            common.place(stand, (x, y, 0.0))
        if f"JamNova_{slug(n)}" in bpy.data.collections:
            common.place(slug(n), (x, y, HEIGHT[n] * SCALE))
    bpy.context.view_layer.update()


def _build(thing, scale=SCALE):
    a = thing.a
    m = Matrix.Scale(scale, 4) @ Matrix.Translation(thing.shift)
    name = lambda n: f"{a.prefix}_{n}"                                              # noqa: E731
    groups = {name(n): [p.placed(m) for p in ps] for n, ps in a.groups.items()}
    report = kit.build_objects(a.collection, groups, {}, uv="swatch", material=skin(thing.tier))
    for ob in bpy.data.collections[a.collection].objects:
        ob["jn_home"] = [v for row_ in ob.matrix_world for v in row_]
    return sum(report.values())


def build(n, camera=True, stand=True):
    out = {}
    if camera:
        out[slug(n)] = _build(CAMERAS[n]())
    if stand and n in STANDS:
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
    return [slug(n) for n in CAMERAS] + [slug(n, True) for n in STANDS]


def export_all():
    return [common.export_raw(s) for s in slugs()]
