"""The skull and chocolate cameras, seventh version (C51): the draft method (`jamnova_method.py`) applied to complete assets.

C51: "Proceed with applying the proposed methodology to the skull and chocolate cameras as a seventh version ... I
want to see genuinely improved complete assets, not merely evidence that the new methodology has been followed
correctly." Beside the sixth (`camera_tiers_v6.py`, read only), which is kept as it was shown. AWAITING VERDICT; the
method is a draft and nothing in the kit or the rules is changed.

What the references say about construction (noted before modelling; `references/user/modelling-methodology/` 05-08):

  skulls    the upper teeth run right across the front of the muzzle and hang from it as blocks; the nose is large
            (about two thirds of a socket's height); each socket is about a third of the face's width, rimmed, with an
            angled outer corner; the cheekbone is a definite bar back to the ear with a hollow under it; the brow is a
            shelf that slopes down to the nose; the cranium is large and plain, marked only by a few short nicks; the
            jaw is a deep bar with a tall plate rising to the hinge
  glaze     a poured layer is thick, rounds over, ends in a rolled lip; its runs are uneven in place, width and length

What changes from the sixth version, component by component (the briefs are at the foot of this file):

  tier 7    skull: a full row of upper teeth biting the lens (the skull raised and the lens a little slimmer to make
            room), a larger nose, a heavier brow and cheek arch, three nicks in the cranium; jaw: deeper and thicker;
            bone handle and the support's leg bones: one modelled bone each, not balls on a rod; reels, foot plate,
            brackets: heavier
  tier 6    icing: thicker, runs uneven in place, width and length; cream: piped in three clear tiers, upright;
            hood: thicker walls; cherry stalk, foot plate: heavier
  supports  6: thicker glaze and melt.  7: the fifth version's design with its three leg bones modelled

    in a Blender session: camera_tiers_v7.build_all()
"""
import importlib
import math
import os
import shutil
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.dirname(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)
import desk_set_common as common  # noqa: E402
import camera_tiers_v5 as c5      # noqa: E402  (read only)
import camera_tiers_v6 as c6      # noqa: E402  (read only: the forms this version keeps)
import jamnova_forms as forms     # noqa: E402
import jamnova_method as method   # noqa: E402

importlib.reload(forms)
importlib.reload(method)
kit = common.kit
Frame, UP, at, chamfer, cut, cutrect, lathe, ngon, prism, rect, ring = (common.Frame, common.UP, common.at, common.chamfer, common.cut, common.cutrect, c5.lathe, common.ngon,
                                                                       common.prism, common.rect, common.ring)
FA, FF, FX, FK = c5.FA, c5.FF, c5.FX, c5.FK
SCALE, HEIGHT, DARK, GLASS, BLACK = c5.SCALE, c5.HEIGHT, c5.DARK, c5.GLASS, c5.BLACK
T1, T2, T3, T4, T5, T6 = c5.T1, c5.T2, c5.T3, c5.T4, c5.T5, c5.T6
box, beam, spindle, ball, smooth, knob, poly = c5.box, c5.beam, c5.spindle, c5.ball, c5.smooth, c5.knob, c5.poly
soft, step, tooth, along = c6.soft, c6.step, c6.tooth, c6.along
VERSION = "v7"
Z0 = 0.20                                            # the foot plate's height: heavier than the sixth version's 0.14


def skin(tier):
    name = f"JamNova_CameraTier{tier:02d}{VERSION}"
    mat = bpy.data.materials.get(name)
    if mat is None:
        folder = os.path.join(common.ROOT, "assets", "textures", f"camera-tiers-{VERSION}")
        path = os.path.join(folder, f"camera-tier-{tier:02d}-{VERSION}-atlas.png")
        if not os.path.exists(path):                 # the palette is the fifth version's, unchanged
            os.makedirs(folder, exist_ok=True)
            shutil.copyfile(os.path.join(common.ROOT, "assets", "textures", "camera-tiers-v6", f"camera-tier-{tier:02d}-v6-atlas.png"), path)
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


def foot_plate(c, paint, x0, x1, y0, y1):
    c.add("Mount", paint, box(x0, x1, y0, y1, 0.0, Z0 + 0.02, c=0.07, e=0, bottom=0.04))


# =========================================================================== shared forms
def bone(p0, p1, r, k, side=(0, 0, 1), n=12):
    """A long bone as one surface: a shaft that swells into a two-lobed knuckle at each end, the lobes lying along
    `side`, with the dip between them at the very end. r: the shaft's radius; k: a lobe's radius."""
    a, b = Vector(p0), Vector(p1)
    ax = (b - a).normalized()
    u = (Vector(side) - ax * ax.dot(Vector(side))).normalized()
    v = ax.cross(u)
    L = (b - a).length
    # (distance from the end, half size along the lobes, half size across, how far the waist between the lobes hangs back)
    end = [(0.02, 0.92, 0.42, 0.26), (0.34, 1.46, 0.80, 0.12), (0.90, 1.62, 1.00, 0.0), (1.46, 1.34, 0.92, 0.0), (1.92, 1.22 * r / k, 1.16 * r / k, 0.0), (2.5, r / k, r / k, 0.0)]

    def ring_(s, A, B, notch, origin, d):
        out = []
        for i in range(n):
            q = 2 * math.pi * i / n
            c, sn = math.cos(q), math.sin(q)
            waist = 0.66 + 0.60 * abs(c) if A > B * 1.2 else 1.0     # across the lobes it is narrower in the middle
            out.append(origin + d * (s + notch * (1 - abs(c))) * k + u * (A * k * math.copysign(abs(c) ** 0.85, c)) + v * (B * k * sn * min(1.0, waist)))
        return out
    rings = [[a + ax * 0.30 * k]] + [ring_(s, A, B, nt, a, ax) for s, A, B, nt in end]
    rings += [ring_(L / k / 2, r / k, r / k, 0.0, a, ax)]
    rings += [ring_(s, A, B, nt, b, -ax) for s, A, B, nt in reversed(end)] + [[b - ax * 0.30 * k]]
    return forms.loops(rings)


# =========================================================================== 7: skull
NOSE = [(0.0, 0.34), (0.15, 0.10), (0.31, -0.18), (0.14, -0.29), (0.0, -0.19), (-0.14, -0.29), (-0.31, -0.18), (-0.15, 0.10)]          # an upside-down heart, large
FOSSA = [(-0.32, 0.00), (-0.22, 0.15), (0.04, 0.19), (0.28, 0.13), (0.34, -0.03), (0.16, -0.15), (-0.15, -0.15)]                           # the opening under the cheek bar (forward, up)
EYE = c6.EYE
SKULL_SIDE = c6.SKULL_SIDE


def nick(bm, start, towards, steps, width, depth, banned):
    """A short notch cut into a finished surface: from the vertex nearest `start`, `steps` edges towards `towards`
    (a staircase across the quads, so it reads as a chip and not as a ruled line). Returns its faces, for paint."""
    bm.verts.ensure_lookup_table()
    v = min((w for w in bm.verts if w not in banned), key=lambda w: (w.co - Vector(start)).length)
    goal, path = Vector(towards), []
    for _ in range(steps):
        cand = [(e, e.other_vert(v)) for e in v.link_edges if e not in path and e.other_vert(v) not in banned]
        if not cand:
            break
        e, v = min(cand, key=lambda ew: (ew[1].co - goal).length)
        path.append(e)
    return forms.seam(bm, path, width, depth) if path else []


def skull_form():
    """The skull as one surface, about its own middle. Returns (mesh, what): what(point) names the dark interiors
    (sockets, nose, nicks). The sixth version's construction (a drawn side silhouette on an all-quad ball, sockets and
    nose sunk to drawn outlines, one subdivision level with the rims held) with its features made definite: the brow
    is a heavier shelf, the cheekbone a clear bar back to the ear with a real hollow under it, the nose is half as
    large again and sits clear of the lens, and the cranium carries three nicks."""
    side = forms.polar(forms.rounded(SKULL_SIDE, 2))

    def wide(x, z):
        w = 1.0 - 0.13 * step(0.30, 1.10, x)
        w *= 1.0 - 0.22 * step(-0.16, -0.56, z) * step(0.15, 0.85, x)
        w *= 1.0 - 0.07 * step(0.55, 0.98, z)
        return w * (1.0 - 0.05 * step(-0.60, -1.25, x))

    def shape(co):
        th, s = math.atan2(co.z, co.x), max(-1.0, min(1.0, co.y))
        face = step(-0.30, 0.75, math.cos(th))
        p = 2.25 + 1.05 * face
        m = (1.0 - abs(s) ** p) ** (1.0 / p)
        r = side(th)
        x, z = r * math.cos(th) * m, r * math.sin(th) * m
        return Vector((x, wide(x, z) * math.copysign(abs(s) ** 0.92, s), z))
    bm = forms.warp(forms.quad_ball(6), shape)
    feats = [forms.bulge((1.14, 0.0, 0.20), 0.20, (-0.06, 0.0, 0.0))]                                                      # between the brows
    for sy in (-1, 1):
        feats += [forms.ridge((1.17, sy * 0.14, 0.45), (0.90, sy * 0.82, 0.56), 0.22, (0.23, 0.0, -0.05)),                # the brow: a shelf, sloping to the nose
                  forms.bulge((0.94, sy * 0.70, -0.24), 0.28, (0.17, sy * 0.17, 0.0)),                                    # the cheekbone
                  forms.ridge((0.88, sy * 0.80, -0.27), (0.12, sy * 1.00, -0.22), 0.15, (0.0, sy * 0.24, -0.02)),         # its bar, back to the ear
                  forms.ridge((0.80, sy * 0.86, 0.50), (0.05, sy * 0.92, 0.62), 0.14, (0.0, sy * 0.10, 0.03)),            # the temporal line, from the brow's end back over the temple
                  forms.bulge((0.72, sy * 0.68, -0.60), 0.30, (-0.05, -sy * 0.20, 0.0)),                                  # the hollow under it: the muzzle stands as a block
                  forms.bulge((0.44, sy * 0.94, 0.16), 0.30, (0.0, -sy * 0.17, 0.0))]                                     # the temple, hollow between the line and the bar
    forms.sculpt(bm, *feats)
    made, held = [], {}

    def sink(target, normal, outline, mirror, inset, depth, taper, grip, split=False):
        n = Vector(normal).normalized()
        up = (Vector((0, 0, 1)) - n * n.z).normalized()
        right = up.cross(n)
        radius = forms.polar(forms.rounded([(-a, b) for a, b in outline] if mirror else outline, 1))
        first = min(bm.faces, key=lambda f: (f.calc_center_median() - Vector(target)).length)
        seed = first.calc_center_median()
        if split:
            bmesh.ops.subdivide_edges(bm, edges=list(first.edges), cuts=1, use_grid_fill=True)
            bm.normal_update()

        def inside(q, _n):
            d = q - seed
            flat = d - n * d.dot(n)
            return abs(d.dot(n)) < 0.45 and flat.length < grip * radius(math.atan2(flat.dot(up), flat.dot(right)))
        patch = forms.region(bm, inside)
        mid = sum((f.calc_center_median() for f in patch), Vector()) / len(patch)
        forms.to_outline(bm, patch, mid, n, (0, 0, 1), radius)
        floor, wall, _ = forms.recess(bm, patch, inset=inset, depth=depth, taper=taper, flat=True)
        made.extend(floor + wall)
        walls, floors = set(wall), set(floor)
        for f in wall:
            for e in f.edges:
                others = [g for g in e.link_faces if g is not f]
                if others and others[0] not in walls:
                    held[e] = 0.35 if others[0] in floors else 0.80
    for sy in (-1, 1):
        sink((1.02, sy * 0.48, 0.13), (0.95, sy * 0.28, 0.05), EYE, sy < 0, 0.05, 0.46, 0.10, 0.80)
    sink((1.25, 0.0, -0.17), (1.0, 0.0, 0.08), NOSE, False, 0.03, 0.30, 0.05, 0.92, split=True)
    for sy in (-1, 1):                                                     # the dark opening under each cheek bar: what gives the side its anatomy
        sink((0.50, sy * 0.95, -0.38), (0.10, sy * 1.0, -0.06), FOSSA, sy > 0, 0.03, 0.18, 0.08, 0.95, split=True)
    for f in made:
        f.material_index = 1
    bm = forms.subdivide(bm, 1, hold=lambda e: held.get(e, 0.0))
    dark = [f for f in bm.faces if f.material_index == 1]
    banned = {v for f in dark for v in f.verts}
    banned |= {e.other_vert(v) for v in list(banned) for e in v.link_edges}
    for start, towards, steps in (((0.52, -0.52, 0.82), (0.86, -0.30, 0.70), 3), ((-0.30, -0.80, 0.60), (-0.05, -0.92, 0.30), 3), ((0.60, 0.50, 0.84), (0.30, 0.74, 0.74), 2)):
        dark += nick(bm, start, towards, steps, 0.085, 0.05, banned)
    what = forms.tagger(bm, dark=dark)
    for f in bm.faces:
        f.material_index = 0
    return bm, what


def jawbone(hinge, angle, side_pt, chin_x, low, chin_low, tall, chin_tall, thick):
    """The lower jaw as one swept section (the sixth version's, heavier): a broad plate where it rises to the hinge,
    a deep bar along the side, lower and thicker at the chin, which dips under the lens."""
    hx, hy, hz = hinge
    ax, ay = angle
    sx, sy = side_pt
    pts = [(hx, hy, hz), (hx + 0.03, hy, (hz + low) / 2 + 0.10), (ax, ay, low + 0.06), (sx, sy, low), (chin_x - 0.14, sy * 0.60, (low + chin_low) / 2), (chin_x, 0.0, chin_low)]
    pts = pts + [(x, -y, z) for x, y, z in reversed(pts[:-1])]
    path = forms.respace(kit.fillet(pts, 0.20, 4), 0.20)
    total = len(path) - 1

    def section(i, t):
        w = min(t, 1 - t) * 2
        rise = 1.0 - step(0.24, 0.42, w)
        chin = step(0.74, 0.98, w)
        height = (tall + (chin_tall - tall) * chin) * (1.0 - 0.10 * rise)
        th = thick + 0.08 * chin - 0.05 * rise
        if i in (0, total):
            return (0.0, 0.0)
        end = 0.72 if i in (1, total - 1) else 1.0
        return forms.superellipse(0, 0, th * end, height * end, 3.4, 8)
    return forms.sweep(path, section)


def reel(c, group, x, z, y0, y1, r, paint, hub, film, spokes=5, turn=0.0, rim=0.17, sides=20, fl=0.13):
    """The fifth version's film reel with flanges and spokes heavy enough to read: fl is a flange's thickness."""
    for d0, d1 in ((-y0 - fl, -y0), (-y1, -y1 + fl)):
        c.add(group, paint, ring(FA, ngon(x, z, r, sides), ngon(x, z, r - rim, sides), d0, d1))
        c.add(group, paint, *[prism(FA, kit.spoke(x, z, math.radians(turn + 360 * k / spokes), r * 0.20, r - rim + 0.03, r * 0.27), d0 + 0.018, d1 - 0.018) for k in range(spokes)])
    c.add("Film", film, lathe(FA, x, z, [(r * 0.78, -y1 + fl - 0.02), (r * 0.78, -y0 - fl + 0.02)], sides=sides))
    c.add(group + "_Hub", hub, lathe(FA, x, z, [(r * 0.20, -y1 - 0.05), (r * 0.30, -y1 - 0.02), (r * 0.30, -y0 + 0.02), (r * 0.20, -y0 + 0.05)], sides=12))


LENS7 = ((0.80, 0.47), (0.12, 0.53), (0.24, 0.49), (0.10, 0.54), (0.22, (0.47, 0.54)))     # (length, radius) from x = 0.50


def cam07():
    """3.5 long, 2.2 wide, 4.2 tall with its reels. A skull biting a lens, strapped into an iron chassis."""
    c = Cam(7, 4.2)
    add = c.add
    P_BONE, P_TOOTH, P_GLOW, P_IRON, P_PURP, P_SHADE = c.t(T1, 0.40, 1.0), c.t(T1, 0.72, 1.0), kit.flat(T2, 0.80, 0.0), c.t(T3, 0.30, 0.85), c.t(T4, 0.40, 0.95), c.t(T5, 0.35, 0.90)
    C = Vector((-0.10, 0.0, Z0 + 2.00))                              # the skull's middle: 0.14 higher over the chassis than before
    lz, top_z = Z0 + 0.74, Z0 + 1.18                                 # the lens axis; the chassis top
    skull, what = skull_form()
    forms.warp(skull, lambda co: co + C)
    hit = forms.caster(skull)
    dark = kit.cell_uv(DARK, 0.5)
    add("Skull", lambda co, n, q: dark if what(q - C) else P_BONE(co, n, q), soft(skull))
    for sy in (-1, 1):
        add("Glow", P_GLOW, ball(C.x + 0.80, sy * 0.48, C.z + 0.12, 0.15))
    # the upper teeth: a full row round the muzzle; over the lens each is as long as the barrel under it allows
    palate = C.z - 0.60

    def room(x, y):                                                  # from the palate down to the lens barrel at (x, y)
        r = 0.47 if x < 1.30 else 0.54
        return palate + 0.02 - (lz + math.sqrt(r * r - y * y)) - 0.02 if abs(y) < r else 9.0
    for sy in (-1, 1):
        for ang, w, d, ln, pt in ((9, 0.20, 0.17, 0.26, 0.66), (27, 0.20, 0.17, 0.30, 0.62), (45, 0.25, 0.21, 0.62, 0.18), (63, 0.20, 0.18, 0.34, 0.58), (80, 0.19, 0.18, 0.28, 0.6)):
            a = math.radians(ang * sy)
            dirn = Vector((math.cos(a), math.sin(a), 0.0))
            p = hit((C.x + 0.55, 0.0, palate + 0.07), dirn)
            if p is None:
                continue
            root = Vector((p.x - dirn.x * (d * 0.5 + 0.03), p.y - dirn.y * (d * 0.5 + 0.03), palate + 0.02))
            ln = min(ln, room(root.x + dirn.x * d * 0.5, abs(root.y) - w * 0.5))
            add("Teeth", P_TOOTH, soft(tooth(tuple(root), dirn, w, d, ln, True, pt)))
    low = Z0 + 0.23
    add("Jaw_Lower", P_BONE, soft(jawbone((0.10, 0.88, Z0 + 1.14), (0.20, 0.87), (0.84, 0.77), 1.38, low, Z0 + 0.0, 0.54, 0.32, 0.31)))
    for sy in (-1, 1):
        for x, y, w, d, ln, pt in ((1.13, 0.665, 0.25, 0.21, 0.50, 0.18), (0.875, 0.75, 0.21, 0.19, 0.30, 0.55), (0.64, 0.785, 0.21, 0.19, 0.27, 0.6), (0.405, 0.805, 0.20, 0.19, 0.25, 0.6)):
            add("Teeth", P_TOOTH, soft(tooth((x, sy * y, low + 0.23), (0.45, sy * 1.0), w, d, ln, False, pt)))
        fr = FA if sy < 0 else FF
        add("Hinges", P_IRON, lathe(fr, -sy * 0.10 if fr is FF else 0.10, Z0 + 1.14, [(0.25, 0.70), (0.25, 1.04), (0.19, 1.09)], sides=12))
        add("Hinge_Bolts", P_PURP, c5._knob(fr, -sy * 0.10 if fr is FF else 0.10, Z0 + 1.14, 1.08, 0.10, 0.06, sides=6))
    add("Body_Dark", DARK, box(0.43, 0.56, -0.66, 0.66, Z0 + 0.30, palate + 0.02, e=0))
    bt = lambda cell, lo, hi: kit.tone(cell, lz - 0.7, lz + 0.7, lo, hi, 0.0)                      # noqa: E731
    paints = (bt(T3, 0.25, 0.80), bt(T4, 0.45, 1.0), bt(T3, 0.25, 0.80), P_GLOW, bt(T3, 0.25, 0.80))
    c5.lens(c, 0.0, lz, 0.50, [(ln, r, paint, kind) for (ln, r), paint, kind in zip(LENS7, paints, ("plain", "ring", "grip", "glow", "plain"))], rim=0.14)
    # the chassis the skull sits in: riveted iron, a monitor in the show side, a light line, a battery behind
    body = c.body("Chassis", box(-1.26, 0.45, -0.74, 0.74, Z0, top_z, c=0.10, e=0, top=0.05, bottom=0.05), P_IRON)
    c5.screen(c, body, FA, 0.74, -0.64, Z0 + 0.66, 1.04, 0.62, "S1", bezel=0.07, paint=P_PURP)
    for fr, a0 in ((FA, -1.20), (FF, -0.36)):
        add("Rivets", P_SHADE, *[c5._knob(fr, a0 + 0.13 + 0.26 * k, Z0 + 0.14, 0.73, 0.065, 0.05, sides=6) for k in range(6)])
    add("Glow", P_GLOW, prism(FF, rect(0.40, Z0 + 0.84, 1.20, 0.10), 0.73, 0.78))
    add("Battery", P_PURP, box(-1.58, -1.23, -0.50, 0.50, Z0 + 0.16, Z0 + 0.98, c=0.08, e=0, top=0.04, bottom=0.04))
    add("Bone_Handle", P_BONE, soft(bone((-1.36, 1.12, Z0 + 0.44), (-0.12, 1.12, Z0 + 0.44), 0.125, 0.165)))
    add("Brackets", P_SHADE, *[box(x - 0.11, x + 0.11, 0.72, 1.14, Z0 + 0.36, Z0 + 0.52, e=0.03) for x in (-0.98, -0.50)])
    # the strap over the crown, fitted to the skull, riveted, carrying the magazine and two reels
    xs = -0.30

    def reach(a):
        far = []
        for x in (xs - 0.15, xs, xs + 0.15):
            p = hit((x, 0.0, C.z), (0.0, math.cos(a), math.sin(a)))
            far.append((p - Vector((x, 0.0, C.z))).length if p else 0.9)
        return max(far)

    def section(grow, n=24):
        return [((reach(2 * math.pi * i / n) + grow) * math.cos(2 * math.pi * i / n), C.z + (reach(2 * math.pi * i / n) + grow) * math.sin(2 * math.pi * i / n)) for i in range(n)]
    add("Strap", P_IRON, chamfer(ring(FX, section(0.09), section(-0.14), xs - 0.18, xs + 0.18), width=0.025))
    for i in (-2, -1, 1, 2):
        a = math.radians(90 + 27 * i)
        r = reach(a) + 0.07
        add("Rivets", P_SHADE, smooth(c5._lathe(Frame((xs, r * math.cos(a), C.z + r * math.sin(a)), (0.0, math.cos(a), math.sin(a)), up=(1, 0, 0)), 0, 0,
                                                [(0.08, -0.02), (0.08, 0.03), (0.045, 0.06), (0.0, 0.065)], sides=10, soft=True)))
    zm = C.z + 1.08
    add("Magazine", P_IRON, box(-1.00, 0.40, -0.32, 0.32, C.z + 0.44, zm, c=0.08, e=0, top=0.05))
    for x, turn in ((-0.82, 0.0), (0.22, 36.0)):
        reel(c, "Reels", x, zm + 0.38, -0.25, 0.25, 0.50, P_SHADE, P_PURP, c.t(BLACK, 0.20, 0.55), turn=turn)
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
    foot_plate(c, P_SHADE, -0.75, 0.45, -0.55, 0.55)
    return c.done()


def stand07():
    """The fifth version's support (three long bones lashed in a spiked iron collar, each on an iron claw, a lantern
    hanging between them), its three bones each modelled as one bone."""
    s = Stand(7)
    add, H = s.add, HEIGHT[7]
    P_BONE, P_GLOW, P_IRON, P_SHADE = s.t(T1, 0.45, 1.0), kit.flat(T2, 0.80, 0.0), s.t(T3, 0.30, 0.85), s.t(T5, 0.35, 0.90)
    c5.head_plate(s, P_SHADE, -0.75, 0.45, -0.55, 0.55)
    add("Head", P_IRON, box(-0.42, 0.42, -0.42, 0.42, H - 0.50, H - 0.10, c=0.10, e=0, bottom=0.05))
    add("Head_Bone", P_BONE, lathe(UP, 0, 0, [(0.58, H - 0.62), (0.66, H - 0.54), (0.58, H - 0.44)], sides=10))
    zc = H - 0.84
    add("Collar", P_IRON, lathe(UP, 0, 0, [(0.50, zc - 0.20), (0.58, zc - 0.12), (0.58, zc + 0.14), (0.46, zc + 0.26)], sides=12))
    for k in range(6):
        a = math.radians(30 + 60 * k)
        add("Spikes", P_SHADE, spindle((0.52 * math.cos(a), 0.52 * math.sin(a), zc), (0.92 * math.cos(a), 0.92 * math.sin(a), zc + 0.05), [(0.13, 0.0), (0.115, 0.35), (0.02, 1.0)], sides=6))
    for ang in (180.0, 60.0, -60.0):
        a = math.radians(ang)
        d = Vector((math.cos(a), math.sin(a), 0.0))
        top, foot = Vector((0, 0, zc - 0.06)) + d * 0.34, d * 1.52 + Vector((0, 0, 0.26))
        add("Bones", P_BONE, soft(bone(tuple(top - (foot - top).normalized() * 0.10), tuple(foot + (foot - top).normalized() * 0.10), 0.19, 0.25, side=(-d.y, d.x, 0.0))))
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


# =========================================================================== 6: chocolate
def icing(outline, top, base, drips, thick, step_=0.40, rows=2, drop=1.5, inner=0.82):
    """A poured layer over a block whose plan is `outline`; drips are [(x, y, half width, extra length)]. Between
    the runs the hem rises and falls in two unequal waves, so no two stretches of it are alike."""
    runs = [(along(outline, x, y), half, extra) for x, y, half, extra in drips]
    pts, extra, swell = forms.columns(outline, step_, runs)
    n = len(pts)
    hem = [base * (1.0 + 0.30 * math.sin(2 * math.pi * 3 * i / n + 0.7) + 0.22 * math.sin(2 * math.pi * 7 * i / n + 2.1)) + e for i, e in enumerate(extra)]
    return forms.pour(pts, top, hem, swell, thick=thick, rows=rows, drop=drop, inner=inner)


def swirl(x, y, z, tiers=((0.31, 0.155), (0.19, 0.130), (0.085, 0.105)), rise=0.21, tip=0.13, per_turn=14, start=2.4):
    """Piped cream: one rope laid in level rings, each smaller and higher than the last, pulled up to a point.
    tiers are (ring radius, rope half width); z is the surface it is piped onto."""
    path, wide = [], []
    count = len(tiers) * per_turn
    for k in range(count + 1):
        t = k / per_turn                                             # turns made so far
        i = min(int(t), len(tiers) - 1)
        f = step(0.72, 1.0, t - i) if i < len(tiers) - 1 else 0.0     # the rope climbs to the next ring in the last quarter turn
        r0, w0 = tiers[i]
        r1, w1 = tiers[min(i + 1, len(tiers) - 1)]
        a = 2 * math.pi * t + start
        r, w = r0 + (r1 - r0) * f, w0 + (w1 - w0) * f
        if i == len(tiers) - 1:
            g = t - i                                                # the last ring winds in to the middle
            r, w = r0 * (1 - 0.8 * g), w0 * (1 - 0.10 * g)
        path.append((x + r * math.cos(a), y + r * math.sin(a), z + tiers[0][1] * 0.86 + rise * (i + f) + (rise * 0.5 * (t - i) if i == len(tiers) - 1 else 0.0)))
        wide.append(w)
    last = path[-1]
    path += [(x, y, last[2] + tip * 0.55), (x, y, last[2] + tip)]
    wide += [wide[-1] * 0.72, 0.0]
    path = [(path[0][0], path[0][1], z - 0.02)] + path
    wide = [0.0] + wide

    def section(i, t):
        if i in (0, len(path) - 1):
            return (0.0, 0.0)
        w = wide[i] * (0.8 if i == 1 else 1.0)
        return forms.superellipse(0, 0, 2 * w, 2 * w * 0.94, 2.0, 8)
    return forms.sweep(path, section), last[2] + tip


def cam06():
    """3.5 long with its hood, 2.1 wide, 3.0 tall with its topping. A filled bar in layers with a biscuit hood round a
    chocolate lens, thick icing poured over it, piped cream and a cherry."""
    c = Cam(6, 3.2)
    add = c.add
    Z1, Z2, ZI = Z0 + 0.50, Z0 + 0.82, Z0 + 1.52
    P_MILK, P_DARKC, P_WAFER, P_CREAM, P_PINK, P_CHERRY = c.t(T1, 0.40, 0.95), c.t(T2, 0.40, 0.95), c.t(T3, 0.45, 0.95), c.t(T4, 0.55, 1.0), c.t(T5, 0.50, 0.95), c.t(T6, 0.45, 0.95)
    add("Chocolate_Dark", P_DARKC, box(-1.30, 1.00, -1.00, 1.00, Z0, Z1 + 0.02, c=0.10, e=0, bottom=0.06))
    add("Wafer", P_WAFER, box(-1.25, 0.95, -0.95, 0.95, Z1, Z2 + 0.02, c=0.08, e=0))
    add("Cream", P_CREAM, box(-1.275, 0.975, -0.975, 0.975, Z1 + 0.125, Z1 + 0.215, c=0.09, e=0))
    add("Chocolate", P_MILK, box(-1.30, 1.00, -1.00, 1.00, Z2, ZI + 0.02, c=0.10, e=0))
    for fr, a0, n, face in ((FA, -1.07, 3, 1.00), (FF, -0.77, 3, 1.00)):
        for k in range(n):
            add("Segments", P_MILK, chamfer(prism(fr, cutrect(a0 + 0.62 * k, Z2 + 0.31, 0.54, 0.40, 0.04), face - 0.02, face + 0.085), width=0.05, where=at(fr, face + 0.085)))
    # the icing: poured thick, its runs uneven in place, width and length
    top = ZI + 0.02
    plan = kit.rrect(-0.15, 0.0, 2.30, 2.00, 0.13, segs=3)
    drips = [(-1.14, -1.0, 0.07, 0.20), (-0.84, -1.0, 0.125, 0.88), (-0.50, -1.0, 0.075, 0.34), (0.00, -1.0, 0.10, 0.52), (0.40, -1.0, 0.065, 0.16), (0.72, -1.0, 0.11, 0.64),
             (-1.02, 1.0, 0.09, 0.46), (-0.66, 1.0, 0.065, 0.18), (-0.24, 1.0, 0.12, 0.82), (0.20, 1.0, 0.08, 0.30), (0.74, 1.0, 0.10, 0.58),
             (1.0, -0.84, 0.075, 0.30), (1.0, 0.84, 0.08, 0.42), (-1.30, -0.60, 0.105, 0.64), (-1.30, 0.02, 0.07, 0.22), (-1.30, 0.62, 0.09, 0.44)]
    thick = 0.13
    add("Icing", P_CREAM, soft(icing(plan, top, 0.23, drips, thick)))
    it = top + thick
    # the lens: a chocolate barrel with a cream ring inside a biscuit hood with walls thick enough to be biscuit
    lz = Z0 + 0.84
    bt = lambda cell, lo, hi: kit.tone(cell, lz - 0.8, lz + 0.8, lo, hi, 0.0)                      # noqa: E731
    c5.lens(c, 0.0, lz, 0.98, [(0.22, 0.62, bt(T2, 0.35, 0.90), "plain"), (0.12, 0.66, bt(T4, 0.55, 1.0), "ring"), (0.22, 0.58, bt(T1, 0.35, 0.90), "plain")], rim=0.14, glass=0.64)
    c5.hood(c, "Hood", P_WAFER, 1.22, 2.04, 0.0, lz, (1.46, 1.32), (2.02, 1.70), t=0.20, back=0.14, corner=0.17, inner=bt(T2, 0.25, 0.60))
    add("Hood_Band", P_CREAM, chamfer(ring(FX, cutrect(0, lz, 2.10, 1.78, 0.20), cutrect(0, lz, 1.84, 1.52, 0.13), 1.78, 1.95), width=0.03))
    # in the icing: two pieces of a bar, a wafer roll, sprinkles, piped cream with a cherry
    for p0, p1, w in (((-0.78, -0.34, it - 0.07), (-1.02, -0.40, ZI + 1.02), 0.66), ((-0.46, 0.34, it - 0.07), (-0.22, 0.50, ZI + 0.90), 0.58)):
        add("Bar_Pieces", P_DARKC, beam(p0, p1, 0.22, w, e=0.04, side=(0, 1, 0)))
    add("Wafer_Roll", P_WAFER, spindle((-0.98, 0.52, it - 0.07), (-1.16, 0.74, ZI + 1.12), [(0.16, 0.0), (0.16, 1.0)], sides=12))
    add("Wafer_Roll_Bands", P_DARKC, *[spindle((-0.98, 0.52, it - 0.07), (-1.16, 0.74, ZI + 1.12), [(0.20, t), (0.20, t + 0.11)], sides=12) for t in (0.34, 0.58, 0.82)])
    sx, sy = 0.42, -0.06
    cream, tip = swirl(sx, sy, it)
    add("Swirl", P_CREAM, soft(cream))
    add("Cherry", P_CHERRY, ball(sx, sy, tip + 0.10, 0.20))
    add("Cherry_Stalk", P_DARKC, kit.pipe(kit.fillet([(sx, sy, tip + 0.24), (sx + 0.02, sy + 0.01, tip + 0.42), (sx + 0.16, sy + 0.07, tip + 0.56)], 0.10, 3), 0.06, sides=8))
    # a drizzle of dark chocolate over the open side of the top: one rope laid in a zigzag
    zig = [(-1.04 + 0.20 * k, -0.88 + (0.42 if k % 2 else 0.0) + 0.03 * math.sin(1.7 * k), it + 0.04) for k in range(9)]
    zig = [(zig[0][0] - 0.03, zig[0][1] + 0.05, it - 0.03)] + [tuple(q) for q in kit.fillet(zig, 0.085, 3)] + [(zig[-1][0] + 0.03, zig[-1][1] - 0.05, it - 0.03)]
    add("Drizzle", P_DARKC, soft(forms.sweep(zig, lambda i, t: (0.0, 0.0) if i in (0, len(zig) - 1) else forms.superellipse(0, 0, 0.15, 0.10, 2.0, 6))))
    for k, (x, y, turn, cell) in enumerate(((0.90, 0.64, 30, T5), (0.90, -0.34, 110, T3), (-0.06, 0.78, 70, T5), (0.30, 0.70, 160, T6), (-1.14, -0.04, 20, T5), (0.92, 0.22, 95, T3))):
        a = math.radians(turn)
        add("Sprinkles", c.t(cell, 0.60, 1.0), beam((x - 0.11 * math.cos(a), y - 0.11 * math.sin(a), it + 0.012), (x + 0.11 * math.cos(a), y + 0.11 * math.sin(a), it + 0.024), 0.11, 0.11, e=0.025))
    # behind: a wafer eyepiece; on the far side: a biscuit dial with a cream middle
    add("Eyepiece", P_WAFER, lathe(FK, 0.0, Z0 + 1.02, [(0.30, 1.28), (0.30, 1.62), (0.34, 1.66), (0.34, 1.76)], sides=14))
    add("Eyepiece_Glass", kit.tone(GLASS, Z0 + 0.82, Z0 + 1.22, 0.10, 0.55, 0.0), lathe(FK, 0.0, Z0 + 1.02, [(0.24, 1.70), (0.24, 1.735)], sides=14))
    add("Dial", P_WAFER, c5.ribbed(FF, 0.52, Z0 + 0.36, 0.30, 12, 0.98, 1.12, depth=0.04, inner=0.14), lathe(FF, 0.52, Z0 + 0.36, [(0.22, 0.94), (0.22, 1.10)], sides=12))
    add("Dial_Cream", P_CREAM, knob(FF, 0.52, Z0 + 0.36, 1.09, 0.13, 0.07, sides=12))
    foot_plate(c, P_DARKC, -0.60, 0.50, -0.50, 0.50)
    return c.done()


def stand06():
    """The sixth version's support (three wafer rolls dipped in chocolate, pushed through a glazed ring doughnut, under
    a biscuit with chocolate melting over it), with the glaze and the melt poured thicker."""
    s = Stand(6)
    add, H = s.add, HEIGHT[6]
    P_MILK, P_DARKC, P_WAFER, P_CREAM, P_PINK = s.t(T1, 0.40, 0.95), s.t(T2, 0.40, 0.95), s.t(T3, 0.45, 0.95), s.t(T4, 0.55, 1.0), s.t(T5, 0.50, 0.95)
    c5.head_plate(s, P_CREAM, -0.60, 0.50, -0.50, 0.50)
    add("Biscuit", P_WAFER, chamfer(lathe(UP, 0, 0, [(0.86, H - 0.40), (0.86, H - 0.14)], sides=14), width=0.04))
    rim = ngon(0, 0, 0.86, 14)
    melt = [(0.86 * math.cos(math.radians(a)), 0.86 * math.sin(math.radians(a)), hw, e) for a, hw, e in ((25, 0.08, 0.12), (118, 0.10, 0.22), (212, 0.07, 0.09), (296, 0.09, 0.17))]
    add("Melt", P_DARKC, soft(c6.icing(rim, H - 0.14, 0.095, melt, thick=0.09, step_=0.5, wave=0.25, waves=5, rows=1, drop=1.35, inner=0.80)))
    zc = H - 0.52
    add("Crown", P_MILK, lathe(UP, 0, 0, [(0.52, zc - 0.22), (0.60, zc - 0.10), (0.60, zc + 0.10), (0.48, zc + 0.18)], sides=12))
    for ang in (180.0, 60.0, -60.0):
        a = math.radians(ang)
        d = Vector((math.cos(a), math.sin(a), 0.0))
        top, foot = Vector((0, 0, zc)) + d * 0.32, d * 1.40 + Vector((0, 0, 0.06))
        add("Legs", P_WAFER, spindle(tuple(top), tuple(foot), [(0.21, 0.0), (0.21, 0.985)], sides=12))
        add("Leg_Bands", P_MILK, *[spindle(tuple(top), tuple(foot), [(0.245, t), (0.245, t + 0.065)], sides=12) for t in (0.14, 0.30, 0.62)])
        add("Dip", P_DARKC, spindle(tuple(top), tuple(foot), [(0.26, 0.76), (0.29, 0.80), (0.29, 0.98), (0.235, 1.0)], sides=12))
    zd, big, small, squash = zc * 0.50, 0.84, 0.29, 0.74
    dough = [[((big + small * math.cos(math.radians(q))) * math.cos(2 * math.pi * k / 20), (big + small * math.cos(math.radians(q))) * math.sin(2 * math.pi * k / 20),
               zd + small * squash * math.sin(math.radians(q))) for k in range(20)] for q in range(0, 360, 36)]
    add("Doughnut", P_WAFER, soft(forms.loops(dough, wrap=True)))
    ringpts = ngon(0, 0, 1.0, 20)
    runs = [(along(ringpts, math.cos(math.radians(a)), math.sin(math.radians(a))), hw, e) for a, hw, e in ((30, 0.08, 0.16), (128, 0.10, 0.26), (208, 0.075, 0.12), (305, 0.09, 0.20))]
    pts, extra, swell = forms.columns(ringpts, 0.6, runs)
    n = len(pts)
    angles = [math.atan2(q[1], q[0]) for q in pts]
    outer = [22.0 + 8.0 * math.sin(4 * angles[i] + 0.5) + 4.0 * math.sin(7 * angles[i]) - math.degrees(extra[i] / small) for i in range(n)]
    inner = [150.0 + 6.0 * math.sin(3 * angles[i]) for i in range(n)]
    add("Glaze", P_PINK, soft(forms.glaze_ring((0, 0, zd), big, small, angles, outer, inner, thick=0.09, swell=swell, steps=4, squash=squash)))
    return s.done()


# =========================================================================== building
CAMERAS = {6: cam06, 7: cam07}
STANDS = {6: stand06, 7: stand07}
GRID = c5.GRID


def slug(n, stand=False):
    return f"camera-{'stand' if stand else 'tier'}-{n:02d}-{VERSION}"


def spot(n):
    """The seventh version stands at x = -GRID (the sixth is at 0, the fifth at +GRID), tier 6 and 7 side by side."""
    return -GRID[0], (n - 6.5) * GRID[1]


def lineup():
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
    groups = {f"{a.prefix}_{n}": [p.placed(m) for p in ps] for n, ps in a.groups.items()}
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


# =========================================================================== the briefs (C50 point 4, kept in proportion: C51)
# Full briefs for the components that carry each asset; a line for lesser ones; nothing for screws, rivets and trims.
B, M = method.brief, method.minor
BRIEFS = {
    7: [
        B("Skull", "organic", material="old bone", nature="organic, rigid",
          surfaces="smooth double curvature everywhere; flat only on the socket floors",
          sharp="socket and nose rims held; the nicks; nothing else",
          transitions="brow, cheek bar and muzzle rise out of the one surface; nothing is set on it",
          weight="heavy", technique="a drawn side profile on an all-quad ball, features raised and sunk in it, one subdivision level"),
        B("Jaw_Lower", "organic", material="old bone", nature="organic, rigid",
          surfaces="a deep rounded bar; broad plates where it rises", sharp="none",
          transitions="plate, bar and chin are one sweep", weight="heavy", technique="one section swept along a filleted path"),
        B("Chassis", "casing", material="dark iron", nature="manufactured, rigid",
          surfaces="flat planes", sharp="all, with narrow chamfers", transitions="screen and battery seated in it; rivets along the foot",
          weight="heavy", technique="kit block (the approved cameras' construction)"),
        M("Teeth", "normal", one=False, treatment="organic", note="separate teeth, as both references have them"),
        M("Bone_Handle", "heavy", treatment="organic", note="one modelled bone"),
        M("Spine", "normal", one=False, treatment="organic"),
        M("Strap", "normal", treatment="member"),
        M("Reels", "fine", one=False, treatment="turned", note="flanges and spokes thick enough to read"),
        M("Mount", "normal", treatment="casing"),
    ],
    6: [
        B("Icing", "poured", material="thick set icing", nature="fluid",
          surfaces="a level top; everything else curved", sharp="none",
          transitions="top rolls over a shoulder into the skirt; runs end in drops; the lip rolls under onto the cake",
          weight="normal", technique="forms.columns + forms.pour: one surface"),
        B("Swirl", "poured", material="piped cream", nature="soft, fluid",
          surfaces="curved throughout", sharp="none", transitions="one rope laid in three rings and drawn to a point",
          weight="heavy", technique="one section swept along the rope's path"),
        B("Chocolate", material="moulded chocolate", nature="manufactured, rigid",
          surfaces="flat faces", sharp="none hard: a moulded bar's edges are eased",
          transitions="layers stacked with a step between; segments stand proud of the sides",
          weight="heavy", technique="kit blocks with eased edges (none of the eight kinds; a cast solid)"),
        B("Hood", "casing", material="biscuit", nature="manufactured, rigid",
          surfaces="flat flared walls", sharp="the mouth and the corners", transitions="flares out of the lens mount, banded with cream",
          weight="normal", technique="kit loft with the opening cut out"),
        M("Wafer_Roll", "heavy", treatment="turned"),
        M("Cherry_Stalk", "fine", treatment="member"),
        M("Mount", "normal"),
    ],
}


def check(tier):
    """Measure the built camera against its briefs: questions to look at, not a verdict."""
    result = method.measure(list(bpy.data.collections[f"JamNova_{slug(tier)}"].all_objects), BRIEFS[tier])
    return method.report(result, slug(tier)), result
