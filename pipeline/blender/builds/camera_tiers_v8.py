"""Three conventional cameras drawn from nothing: a study of shape (C53), an eighth version.

    1 a cheap consumer camera · 5 a sophisticated photography camera · 10 an extravagant professional cinema camera

C53: "I want to completely restart the camera collection from a creative design perspective. Abandon the previous
themed concepts entirely. ... Do not reuse the previous camera geometry. Instead, create a progression of
conventional photography and cinema cameras with considerably more expressive, exaggerated and appealing
proportions. The focus is shape design, not thematic decoration or geometric complexity. ... I would rather have
five beautifully shaped components than fifty boring components assembled together."

So no shape here comes from an earlier camera file. What is shared is plumbing only: the asset container, the
frames, the atlas method and the kit's lathe. Each camera is a handful of forms, each one mesh:

    1   a chubby pillow of a body, tall and fat at the grip and sloping away from it, leaning into the shot;
        a megaphone of a lens nearly as tall as the camera; a finder that is the lens again, small; a mushroom
        of a shutter button
    5   a body that is all grip at one end and droops away at the other; a top plate that rises into a prism
        raked forward like a prow; a long lens that pinches to a waist and flares into a petal hood
    10  a wedge of a body leaning forward on a small foot; a film magazine drawn as one form, two unequal reels
        raked back; a lens that grows out of a round barrel into a wide browed matte box in one surface;
        a finder tube that sweeps back along the side into an outsized eyecup

Rounded or angular is chosen part by part (C53: "Do not apply every stylistic technique to every camera"): the
cheap camera is soft, the photography camera is firm with held edges, the cinema camera's body is faceted.
Nothing here is a rule ("do not permanently modify our artistic framework yet"). Authored at 1.5 to the stud,
built at SCALE; the lens looks along +X, the show side is -Y. Cameras only. Palettes: `camera_tiers_v8_atlas.py`.

    import camera_tiers_v8 as c8; c8.build_all()

Slugs `camera-tier-NN-v8`; object prefixes `CAMNNv8_`.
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
import camera_tiers_v5 as c5      # noqa: E402  (plumbing only: container, frames, atlas cells. No shape is taken from it.)
import jamnova_forms as forms     # noqa: E402

importlib.reload(forms)
kit = common.kit
lathe, UP = common.lathe, common.UP
FA, FF, FX = c5.FA, c5.FF, c5.FX
SCALE = c5.SCALE
GLASS, BLACK, WHITE, RED = c5.GLASS, c5.BLACK, c5.WHITE, c5.RED
T1, T2, T3, T4, T5, T6 = c5.T1, c5.T2, c5.T3, c5.T4, c5.T5, c5.T6
VERSION = "v8"
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def skin(tier):
    name = f"JamNova_CameraTier{tier:02d}{VERSION}"
    mat = bpy.data.materials.get(name)
    if mat is None:
        path = os.path.join(common.ROOT, "assets", "textures", f"camera-tiers-{VERSION}", f"camera-tier-{tier:02d}-{VERSION}-atlas.png")     # camera_tiers_v8_atlas.py
        mat = kit.atlas_material(name, bpy.data.images.load(path, check_existing=True))
    return mat


def Cam(n, top):
    c = c5.Thing(f"camera-tier-{n:02d}-{VERSION}", f"CAM{n:02d}{VERSION}", top)
    c.tier = n
    return c


# --------------------------------------------------------------------------- the few tools the shapes need
def soft(bm):
    """A modelled form: every edge smooth."""
    return kit.Piece.of(bm, soft=True)


def ring(c, u, v, w, h, power=2.0, n=16, lobes=0, amp=0.0, turn=0.0):
    """One cross-section in space: a superellipse w x h about c in the plane of u and v, optionally lobed (a piped
    star) and turned in its own plane."""
    c, out = Vector(c), []
    for k in range(n):
        t = 2 * math.pi * (k + 0.5) / n
        cs, sn = math.cos(t), math.sin(t)
        a = w / 2 * math.copysign(abs(cs) ** (2 / power), cs)
        b = h / 2 * math.copysign(abs(sn) ** (2 / power), sn)
        if lobes:
            g = 1 + amp * math.cos(lobes * t)
            a, b = a * g, b * g
        if turn:
            a, b = a * math.cos(turn) - b * math.sin(turn), a * math.sin(turn) + b * math.cos(turn)
        out.append(c + u * a + v * b)
    return out


def blob(rings, levels=1):
    """A closed form through rings (a ring of one point is a pole), rounded by one level of subdivision."""
    bm = forms.loops(rings)
    return forms.subdivide(bm, levels) if levels else bm


def pitch(bm, pivot, deg):
    """Tip a form about a line along Y through the pivot: a lens that looks up (positive) or droops."""
    a, p = math.radians(deg), Vector(pivot)

    def fn(co):
        dx, dz = co.x - p.x, co.z - p.z
        return (p.x + dx * math.cos(a) - dz * math.sin(a), co.y, p.z + dx * math.sin(a) + dz * math.cos(a))
    return forms.warp(bm, fn)


def inside(axis_y, axis_z, inner, outer):
    """A paint for a hollow turned form: faces that look in towards the axis take one paint, the rest another."""
    def uv(co, n, c):
        ry, rz = co[1] - axis_y, co[2] - axis_z(co[0])
        return (inner if n[1] * ry + n[2] * rz < 0 else outer)(co, n, c)
    return uv


def cone(p0, p1, r0, r1, n=14):
    """A straight tapered or flared tube between two points, capped."""
    p0, p1 = Vector(p0), Vector(p1)
    t = (p1 - p0).normalized()
    u = t.cross(Z).normalized()
    v = u.cross(t)
    return forms.loops([ring(p0, u, v, 2 * r0, 2 * r0, 2.0, n), ring(p1, u, v, 2 * r1, 2 * r1, 2.0, n)])


def dome(fr, a, b, d, r, bulge, sides=24, steps=4):
    """A lens's glass: a shallow dome of radius r standing `bulge` proud of depth d."""
    prof = [(r, d - 0.06)] + [(r * math.cos(math.pi / 2 * k / steps), d + bulge * math.sin(math.pi / 2 * k / steps)) for k in range(steps)] + [(0.0, d + bulge)]
    return lathe(fr, a, b, prof, sides=sides)


def firm(bm, hold=0.5, levels=2):
    """A manufactured form: the cage rounded, every edge holding its line a little (neither a pillow nor a box)."""
    return soft(forms.subdivide(bm, levels, hold=lambda e: hold))


def roll(bm, pivot, deg):
    """Tip a form about a line along X through the pivot (a dial on a drooping shoulder)."""
    a, p = math.radians(deg), Vector(pivot)

    def fn(co):
        dy, dz = co.y - p.y, co.z - p.z
        return (co.x, p.y + dy * math.cos(a) - dz * math.sin(a), p.z + dy * math.sin(a) + dz * math.cos(a))
    return forms.warp(bm, fn)


def banded(piv, deg, ay, az, stops, inner=None):
    """A paint for a lens that is one mesh: colour changes along its length at the given depths (read before the
    lens was tipped), and faces that look in towards its axis take `inner`. stops: [(from x, paint), ...]."""
    a, p = math.radians(deg), Vector(piv)

    def back(v, direction=False):
        dx, dz = (v[0], v[2]) if direction else (v[0] - p.x, v[2] - p.z)
        x, z = dx * math.cos(a) + dz * math.sin(a), -dx * math.sin(a) + dz * math.cos(a)
        return (x, v[1], z) if direction else (p.x + x, v[1], p.z + z)

    def uv(co, n, c):
        cc, nn = back(c), back(n, True)
        if inner is not None and nn[1] * (cc[1] - ay) + nn[2] * (cc[2] - az) < 0:
            return inner(co, n, c)
        paint = stops[0][1]
        for x0, pt in stops:
            if cc[0] >= x0:
                paint = pt
        return paint(co, n, c)
    return uv


# =========================================================================== 1  the cheap consumer camera
def cam01():
    c = Cam(1, 2.9)
    add = c.add
    P_BODY, P_TEAL, P_DARK = c.t(T1, 0.30, 0.95), c.t(T2, 0.30, 0.95), c.t(T3, 0.25, 0.80)
    lean = lambda co: (co.x + 0.10 * (co.z - 1.0) - 0.045 * co.y * co.y, co.y, co.z)                  # noqa: E731  into the shot; ends swept back

    # the body: one pillow drawn along Y, tall and fat at the grip (show side), sloping down and thinning away from it
    stations = [(-1.62, 0.08, 0.98, 1.56, 2.8), (-1.32, 0.14, 1.62, 2.30, 3.8), (-0.76, 0.14, 1.66, 2.40, 4.0), (-0.30, 0.00, 1.20, 2.12, 4.0),
                (0.62, -0.03, 1.08, 1.82, 4.0), (1.26, -0.05, 0.98, 1.52, 3.6), (1.58, -0.05, 0.64, 1.04, 2.8)]
    rings = [[Vector((0.08, -1.74, 1.14))]]
    rings += [ring((cx, y, 0.12 + h / 2), X, Z, w, h, power, 16) for y, cx, w, h, power in stations]
    rings += [[Vector((-0.05, 1.70, 0.80))]]
    add("Body", P_BODY, soft(forms.warp(blob(rings), lean)))

    # the lens: a megaphone, nearly as tall as the camera, tipped up
    ly, lz, piv, up = 0.30, 1.04, (0.2, 0.30, 1.04), 8
    funnel = lathe(FX, ly, lz, [(0.62, 0.20), (0.66, 0.62), (0.77, 0.96), (0.94, 1.28), (1.14, 1.56), (1.18, 1.64), (1.13, 1.71), (1.02, 1.67),
                                (0.86, 1.38), (0.72, 1.12), (0.64, 0.92)], sides=24)
    add("Lens", banded(piv, up, ly, lz, [(0.0, P_TEAL)], inner=c.t(T2, 0.0, 0.45)), pitch(funnel, piv, up))
    add("Lens_Throat", BLACK, pitch(lathe(FX, ly, lz, [(0.63, 0.84), (0.63, 0.95)], sides=24), piv, up))
    add("Lens_Glass", kit.tone(GLASS, lz - 0.5, lz + 0.7, 0.10, 0.95, 0.0), pitch(dome(FX, ly, lz, 0.96, 0.52, 0.10), piv, up))

    # the finder: the lens again, small, on the sloping top; the flash: a pill on the grip's brow
    fy, fz, fp = 0.86, 1.98, (-0.30, 0.86, 1.98)
    small = lathe(FX, fy, fz, [(0.17, -0.42), (0.19, 0.10), (0.27, 0.40), (0.36, 0.60), (0.37, 0.64), (0.33, 0.66), (0.25, 0.44), (0.20, 0.30)], sides=14)
    add("Finder", banded(fp, up, fy, fz, [(-9.0, P_TEAL)], inner=c.t(T2, 0.0, 0.45)), forms.warp(pitch(small, fp, up), lean))
    add("Finder_Glass", kit.tone(GLASS, fz - 0.1, fz + 0.4, 0.2, 0.9, 0.0), forms.warp(pitch(dome(FX, fy, fz, 0.31, 0.17, 0.04, sides=14, steps=2), fp, up), lean))
    flash = blob([[Vector((0.90, -1.42, 1.98))], ring((0.93, -1.28, 1.98), X, Z, 0.26, 0.36, 3.0, 8), ring((0.93, -0.76, 1.96), X, Z, 0.26, 0.36, 3.0, 8),
                  [Vector((0.90, -0.62, 1.96))]])
    add("Flash", c.t(T4, 0.6, 1.0), soft(forms.warp(flash, lean)))

    # the shutter button: far too big, a mushroom on the grip
    cap = lathe(UP, 0.30, -1.02, [(0.34, 2.52), (0.42, 2.58), (0.40, 2.68), (0.26, 2.78), (0.0, 2.81)], sides=16)
    add("Button", c.t(T5, 0.35, 0.90), soft(pitch(cap, (0.30, -1.02, 2.4), -5)))
    add("Button_Stem", P_DARK, lathe(UP, 0.30, -1.02, [(0.22, 2.20), (0.22, 2.58)], sides=12))
    add("Foot", P_DARK, lathe(UP, 0.05, -0.20, [(0.66, 0.0), (0.58, 0.12), (0.42, 0.26)], sides=16))
    return c.done()


# =========================================================================== 5  the sophisticated photography camera
def cam05():
    c = Cam(5, 3.5)
    add = c.add
    P_GREEN, P_METAL, P_DARK, P_BRASS = c.t(T2, 0.30, 0.95), c.t(T1, 0.35, 0.95), c.t(T3, 0.25, 0.85), c.t(T4, 0.35, 0.95)

    # the body: all grip at one end (deep, tall, its top sloping to the finger), drooping and thinning to the other
    def sec(y, xf, xb, z0, z1, drop, k, tf):                                                          # tf: how far the front's top stands forward of its foot
        return [Vector(q) for q in ((xf - k, y, z0), (xf, y, z0 + k), (xf + tf, y, z1 - drop - k), (xf + tf - k, y, z1 - drop), (xb + k, y, z1), (xb, y, z1 - k), (xb, y, z0 + k), (xb + k, y, z0))]
    body = [(-1.96, 0.98, -0.40, 0.26, 2.06, 0.26, 0.24, 0.12), (-1.86, 1.20, -0.56, 0.08, 2.24, 0.34, 0.22, 0.18), (-1.22, 1.28, -0.60, 0.06, 2.32, 0.36, 0.22, 0.20),
            (-0.98, 1.10, -0.60, 0.06, 2.32, 0.30, 0.20, 0.14), (-0.72, 0.62, -0.60, 0.06, 2.22, 0.0, 0.16, -0.06), (0.30, 0.62, -0.58, 0.06, 2.22, 0.0, 0.16, -0.06),
            (1.30, 0.54, -0.52, 0.06, 2.06, 0.0, 0.16, -0.06), (1.82, 0.48, -0.46, 0.08, 1.90, 0.0, 0.16, -0.06), (1.92, 0.34, -0.32, 0.22, 1.76, 0.0, 0.12, -0.04)]
    add("Body", P_GREEN, firm(forms.loops([sec(*st) for st in body]), 0.45))

    # the top plate: one piece of metal that follows the droop and rises into the prism, raked forward like a prow
    def top(y, xf, xb, zb, zm, zt, xpf, xpb):
        return [Vector(q) for q in ((xf - 0.14, y, zb), (xf, y, zb + 0.10), (xf, y, zm), (xpf, y, zt), (xpb, y, zt), (xb, y, zm), (xb, y, zb + 0.10), (xb + 0.14, y, zb))]
    plate = [(-0.99, 0.56, -0.54, 2.14, 2.36, 2.38, 0.40, -0.38), (-0.90, 0.67, -0.65, 2.10, 2.44, 2.48, 0.50, -0.48), (-0.46, 0.67, -0.65, 2.10, 2.44, 2.50, 0.52, -0.46),
             (-0.20, 0.74, -0.66, 2.10, 2.50, 3.12, 0.70, 0.30), (0.25, 0.84, -0.68, 2.10, 2.52, 3.42, 0.88, 0.50), (0.70, 0.74, -0.66, 2.08, 2.50, 3.12, 0.70, 0.30),
             (0.96, 0.66, -0.64, 2.02, 2.38, 2.44, 0.50, -0.46), (1.30, 0.58, -0.57, 1.94, 2.27, 2.31, 0.44, -0.42), (1.84, 0.52, -0.51, 1.78, 2.10, 2.13, 0.38, -0.36),
             (1.93, 0.40, -0.39, 1.80, 2.02, 2.04, 0.28, -0.26)]
    add("Top", P_METAL, firm(forms.loops([top(*st) for st in plate]), 0.55))

    # the lens: one mesh. A wide mount, a pinched waist, a fat focus ring, then a flare into a petal hood
    ly, lz, piv, up = 0.25, 1.18, (0.5, 0.25, 1.18), 5
    barrel = lathe(FX, ly, lz, [(0.88, 0.48), (0.92, 0.60), (0.92, 0.82), (0.74, 0.90), (0.64, 1.30), (0.74, 1.46), (0.80, 1.80), (0.74, 2.14), (0.68, 2.28),
                                (0.82, 2.62), (1.03, 2.96), (1.24, 3.26), (1.27, 3.33), (1.22, 3.39), (1.12, 3.35), (0.93, 3.00), (0.76, 2.64), (0.70, 2.42)], sides=28)

    def petals(co):                                                                                    # the hood's rim cut into four petals: long above and below
        r = math.hypot(co.y - ly, co.z - lz)
        if r < 1.0:
            return co
        a = math.atan2(co.z - lz, co.y - ly)
        return (co.x - 0.21 * math.cos(2 * a) * min(1.0, (r - 1.0) / 0.12) + 0.04, co.y, co.z)
    forms.warp(barrel, petals)
    add("Lens", banded(piv, up, ly, lz, [(0.0, P_BRASS), (0.84, P_DARK), (1.34, c.t(T3, 0.45, 1.0)), (2.18, P_BRASS), (2.30, P_DARK)], inner=BLACK_T(c)), pitch(barrel, piv, up))
    add("Lens_Throat", BLACK, pitch(lathe(FX, ly, lz, [(0.69, 2.34), (0.69, 2.45)], sides=28), piv, up))
    add("Lens_Glass", kit.tone(GLASS, lz - 0.5, lz + 0.9, 0.10, 0.95, 0.0), pitch(dome(FX, ly, lz, 2.46, 0.58, 0.11), piv, up))

    # three small things, each tipped to the surface it sits on: the shutter button, the dial, the eyepiece
    btn = lathe(UP, 0.72, -1.48, [(0.27, 1.90), (0.27, 2.14), (0.21, 2.21), (0.0, 2.22)], sides=14)
    add("Button", c.t(T6, 0.40, 0.95), pitch(btn, (0.72, -1.48, 2.04), -10))
    dial = lathe(UP, 0.0, 1.46, [(0.38, 2.12), (0.38, 2.40), (0.32, 2.47), (0.0, 2.47)], sides=16)
    add("Dial", P_BRASS, roll(dial, (0.0, 1.46, 2.25), -18))
    add("Eyepiece", P_DARK, cone((-0.52, 0.25, 2.62), (-0.84, 0.25, 2.68), 0.22, 0.29, 12))
    return c.done()


def BLACK_T(c):
    return c.t(T3, 0.0, 0.30)


# =========================================================================== 10  the professional cinema camera
def facet(cy, cz, w, h, ct, cb):
    """A faceted section: a rectangle with its top corners cut by ct and its bottom corners by cb (y, z pairs)."""
    a, b = w / 2, h / 2
    return [(cy + a, cz - b + cb), (cy + a, cz + b - ct), (cy + a - ct, cz + b), (cy - a + ct, cz + b), (cy - a, cz + b - ct), (cy - a, cz - b + cb),
            (cy - a + cb, cz - b), (cy + a - cb, cz - b)]


def ears(d=0.0, n0=14, n1=20, front=((-0.10, 3.98), 0.86), rear=((-1.74, 4.28), 1.16)):
    """The magazine's outline in (x, z): two reels as one form, the rear one larger, raked back, on a neck into the
    body. d insets it (for the bevelled edge)."""
    (ax, az), ra = front
    (bx, bz), rb = rear
    ra, rb = ra - d, rb - d
    dist = math.hypot(bx - ax, bz - az)
    t = (ra * ra - rb * rb + dist * dist) / (2 * dist)                                                # where the two circles cross (the valley is the upper crossing)
    h = math.sqrt(max(ra * ra - t * t, 0.0))
    ux, uz = (bx - ax) / dist, (bz - az) / dist
    vx, vz = ax + t * ux + h * uz, az + t * uz - h * ux
    if vz < az + t * uz:
        vx, vz = ax + t * ux - h * uz, az + t * uz + h * ux
    a_end = math.degrees(math.atan2(vz - az, vx - ax))
    b_start = math.degrees(math.atan2(vz - bz, vx - bx))
    out = [(0.62 - d, 2.66)]
    out += [(ax + ra * math.cos(math.radians(a)), az + ra * math.sin(math.radians(a))) for a in (-62 + (a_end + 62) * k / n0 for k in range(n0 + 1))]
    out += [(bx + rb * math.cos(math.radians(a)), bz + rb * math.sin(math.radians(a))) for a in (b_start + (258 - b_start) * (k + 1) / n1 for k in range(n1))]
    out.append((-2.02 + d, 2.84))
    return out


def cam10():
    c = Cam(10, 5.5)
    add = c.add
    P_NAVY, P_COPPER, P_DARK, P_IVORY, P_STEEL = c.t(T1, 0.25, 0.95), c.t(T2, 0.30, 0.95), c.t(T3, 0.25, 0.90), c.t(T4, 0.40, 1.0), c.t(T6, 0.30, 0.95)
    lean = lambda co: (co.x + 0.16 * (co.z - 1.5), co.y, co.z)                                        # noqa: E731

    # the body: a faceted wedge, heavy at the back, its roof and belly both closing towards the lens, leaning forward
    hull = [(-2.38, 1.86, 1.50, 2.10, 0.40, 0.40), (-2.20, 1.86, 2.02, 2.74, 0.56, 0.56), (-1.20, 1.80, 2.32, 3.00, 0.66, 0.66), (0.30, 1.62, 2.08, 2.44, 0.56, 0.60),
            (1.30, 1.46, 1.62, 1.74, 0.42, 0.46), (1.66, 1.42, 1.18, 1.26, 0.30, 0.32)]
    add("Body", P_NAVY, forms.warp(forms.loops([[Vector((x, y, z)) for y, z in facet(0.0, cz, w, h, ct, cb)] for x, cz, w, h, ct, cb in hull]), lean))
    add("Foot", P_DARK, forms.loops([[Vector((-0.55 + a, b, 0.0)) for a, b in facet(0, 0, 2.60, 1.56, 0.34, 0.34)],
                                     [Vector((-0.55 + a, b, 0.52)) for a, b in facet(0, 0, 1.80, 1.06, 0.24, 0.24)]]))

    # the magazine: two reels drawn as one form, raked back; a copper hub on each
    edge = ((-0.54, 0.22), (-0.47, 0.07), (-0.36, 0.0), (0.36, 0.0), (0.47, 0.07), (0.54, 0.22))
    add("Magazine", P_IVORY, forms.loops([[Vector((x, y, z)) for x, z in ears(d)] for y, d in edge]))
    for (hx, hz), r in (((-0.10, 3.98), 0.44), ((-1.74, 4.28), 0.60)):
        prof = [(r, 0.30), (r, 0.58), (r * 0.80, 0.68), (0.0, 0.72)]
        add("Hubs", P_COPPER, lathe(FA, hx, hz, prof, sides=18), lathe(FF, -hx, hz, prof, sides=18))

    # the lens and its matte box: one surface, a round barrel that opens into a wide box with a brow
    lz, piv, up, n = 1.47, (1.3, 0.0, 1.47), 5, 32
    outer = [(1.30, 1.12, 1.12, 2.0), (1.90, 1.18, 1.18, 2.0), (2.40, 1.34, 1.30, 2.2), (2.90, 2.00, 1.62, 2.8), (3.40, 2.96, 2.10, 3.6), (3.80, 3.76, 2.52, 4.2), (3.89, 3.80, 2.56, 4.2)]
    inner = [(3.86, 3.50, 2.26, 4.2), (3.42, 2.66, 1.80, 3.6), (2.96, 1.66, 1.30, 2.8), (2.62, 1.08, 1.08, 2.0)]
    box_ = forms.loops([ring((x, 0.0, lz), Y, Z, w, h, power, n) for x, w, h, power in outer + inner])
    forms.warp(box_, lambda co: (co.x + 0.30 * max(0.0, co.x - 3.0) * (co.z - lz) / 1.2, co.y, co.z))     # the brow: the mouth's top edge reaches further than its foot
    add("Lens", banded(piv, up, 0.0, lz, [(0.0, P_COPPER), (2.42, P_DARK)], inner=c.t(T3, 0.0, 0.35)), pitch(box_, piv, up))
    add("Lens_Throat", BLACK, pitch(lathe(FX, 0.0, lz, [(0.535, 2.56), (0.535, 2.66)], sides=n), piv, up))
    add("Lens_Glass", kit.tone(GLASS, lz - 0.3, lz + 0.8, 0.10, 0.95, 0.0), pitch(dome(FX, 0.0, lz, 2.67, 0.45, 0.10, sides=n), piv, up))

    # the finder: a tube that sweeps back along the show side and opens into an outsized eyecup; the tally light
    pts = kit.fillet([(-0.40, -0.98, 2.66), (-1.60, -1.26, 2.82), (-2.80, -1.38, 3.26)], 0.5, 4)
    rad = lambda t: 0.27 + 0.04 * t if t < 0.70 else 0.30 + 0.28 * ((t - 0.70) / 0.30) ** 1.3          # noqa: E731
    add("Finder", P_STEEL, forms.sweep(pts, lambda i, t: forms.superellipse(0, 0, 2 * rad(t), 2 * rad(t), 2.0, 14)))
    e0, e1 = Vector(pts[-2]), Vector(pts[-1])
    d = (e1 - e0).normalized()
    add("Eyecup", P_DARK, cone(e1 - d * 0.04, e1 + d * 0.05, 0.54, 0.50, 14))
    add("Tally", c.t(T5, 0.5, 1.0), forms.warp(lathe(UP, 0.95, -0.30, [(0.17, 2.20), (0.17, 2.60), (0.11, 2.69), (0.0, 2.71)], sides=12), lean))
    return c.done()


# =========================================================================== build
CAMERAS = {1: cam01, 5: cam05, 10: cam10}
SPOTS = {1: (-18.0, -7.0), 5: (-18.0, 0.0), 10: (-18.0, 7.0)}        # beside the earlier versions, standing on the ground


def slug(n):
    return f"camera-tier-{n:02d}-{VERSION}"


def lineup():
    for n in CAMERAS:
        if f"JamNova_{slug(n)}" in bpy.data.collections:
            common.place(slug(n), (*SPOTS[n], 0.0))
    bpy.context.view_layer.update()


def _build(thing, scale=SCALE):
    a = thing.a
    m = Matrix.Scale(scale, 4) @ Matrix.Translation(thing.shift)
    groups = {f"{a.prefix}_{n}": [p.placed(m) for p in ps] for n, ps in a.groups.items()}
    report = kit.build_objects(a.collection, groups, {}, uv="swatch", material=skin(thing.tier))
    for ob in bpy.data.collections[a.collection].objects:
        ob["jn_home"] = [v for row_ in ob.matrix_world for v in row_]
    return sum(report.values())


def build(n):
    out = {slug(n): _build(CAMERAS[n]())}
    bpy.context.view_layer.update()
    lineup()
    return out


def build_all():
    out = {}
    for n in CAMERAS:
        out.update(build(n))
    return out


def slugs():
    return [slug(n) for n in CAMERAS]


def export_all():
    return [common.export_raw(s) for s in slugs()]
