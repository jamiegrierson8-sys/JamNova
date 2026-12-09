"""The RGB racing chair (C74): one gaming chair after the user's picture, made the way the painted
cameras, PCs and desks were. The approved chair (`desk_set.chair`, `gaming-chair`) is not touched.

    Blender -b --factory-startup --python pipeline/blender/builds/chair_v3.py -- [--source] [--fast] [--inspect] [--export]

What the picture gives, and what this keeps: a tall racing back whose side bolsters wrap forward and
wing out at the shoulders, a narrower head with two harness slots, a loose head pillow and a fat
lumbar cushion; a bucket seat with raised side bolsters; black PU leather on everything soft, a
charcoal fabric centre with lime stitched chevrons; a strip of rainbow light running up the front
edge of every bolster; hard black parts below (hinge covers, a lever, a mechanism, 4D-style arms, a
gas lift, a five-star base on twin castors). The maker's name is replaced by our pulse mark.

Soft parts are cushions: a cage of a few rings, smoothed once (`Surface.subdivide`), shaded smooth.
Hard parts are kit solids with chamfers. The light strips are piping laid on the bolsters' surface
by casting onto it, so they follow every curve; they leave as their own mesh (`CHAIRv3_Light`).

One mesh with one painted texture, and the light strips apart, because in Roblox they are given a
SurfaceAppearance whose emissive mask (`gaming-chair-v3-glow.png`) makes the painted rainbow glow:
a Neon part can only glow one plain colour.

Authored in studs. The chair faces +y (the way a user at a desk looks: the desks put the user at
-y looking +y), z up, its column at the origin. The seat is at 2.05, the arm pads at 2.80, beside
the desks' top at 2.95.
"""
import colorsys
import math
import os
import sys
import time

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.dirname(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)
import desk_tiers_v3 as D                 # noqa: E402  (the desks' build: helpers only, read only)
import desk_v3_palette as pal            # noqa: E402
import jamnova_surface as js              # noqa: E402
from desk_tiers_v3 import UP, Frame, chamfer, common, jp, kit, lathe, prism, ring, rrect, v1   # noqa: E402

SLUG, PREFIX = "gaming-chair-v3", "CHAIRv3"
TEXTURES = os.path.join(common.ROOT, "assets", "textures", SLUG)
TOP = 5.45
SEAT, ARM = 2.05, 2.80

(BLACK, GRAPHITE, GUNMETAL, STEEL, ALU, RUBBER, DARK) = (pal.CELL[n] for n in ("BLACK", "GRAPHITE", "GUNMETAL", "STEEL", "ALU", "RUBBER", "DARK"))
LEATHER, FABRIC, LIME, LED, PLASTIC, PAD, SLATE = (pal.CELL[f"X{i}"] for i in range(7))

LEAN = math.radians(13)                                            # the back leans this far back
BK = Frame((0, -0.92, 1.78), (0, math.cos(LEAN), math.sin(LEAN)), up=(0, -math.sin(LEAN), math.cos(LEAN)))   # p(-x, along the back, forwards)
BB = Frame(BK.o, -BK.n, up=BK.u)                                   # the same plane seen from behind: p(x, along, backwards)
SR = Frame((0, 0, 0), (1, 0, 0))                                   # the right side: p(y, z, towards +x)
SL = Frame((0, 0, 0), (-1, 0, 0))                                  # the left side: p(-y, z, towards -x)
FRONT = Frame((0, 0, 0), (0, 1, 0))                                # the front: p(-x, z, towards +y)

WEIGHTS = {"Led*": 1.5, "Pillow": 1.4, "Lumbar": 1.3, "Centre": 1.3, "Bolster*": 1.1, "Head": 1.1, "SeatBolster*": 1.1, "SeatCentre": 1.1,
           "Shell": 0.8, "SeatTub": 0.5, "Pan": 0.3, "Mech": 0.5, "Leg": 0.6, "Castor*": 0.7, "Wheel": 0.7, "Shroud": 0.7}


# --------------------------------------------------------------------------- outlines
def area(poly):
    return 0.5 * sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]))


def ccw(poly):
    return list(poly) if area(poly) > 0 else list(reversed(poly))


def offset(poly, d):
    """Move every point of a counter-clockwise outline inwards by d along its corner's bisector
    (works on gently concave outlines, and on straight runs, where the kit's `inset` divides by 0)."""
    out, n = [], len(poly)
    for i in range(n):
        p0, p1, p2 = Vector(poly[i - 1]), Vector(poly[i]), Vector(poly[(i + 1) % n])
        e1, e2 = (p1 - p0).normalized(), (p2 - p1).normalized()
        n1, n2 = Vector((-e1.y, e1.x)), Vector((-e2.y, e2.x))
        b = n1 + n2
        b = b.normalized() if b.length > 1e-6 else n1
        k = max(b.dot(n1), 0.35)
        out.append(tuple(p1 + b * (d / k)))
    return out


def corners(points, segs=3):
    """An outline from (x, y, radius) corners, each rounded by its own radius (the approved chair's)."""
    out, n = [], len(points)
    for i in range(n):
        p, r = Vector(points[i][:2]), points[i][2]
        d1 = (Vector(points[i - 1][:2]) - p).normalized()
        d2 = (Vector(points[(i + 1) % n][:2]) - p).normalized()
        theta = d1.angle(d2)
        if r <= 0 or theta > math.pi - 1e-3:
            out.append((p.x, p.y))
            continue
        turn = (math.pi - theta) * (1.0 if d2.x * d1.y - d2.y * d1.x >= 0 else -1.0)
        c = p + (d1 + d2).normalized() * (r / math.sin(theta / 2))
        start = p + d1 * (r / math.tan(theta / 2))
        a0 = math.atan2(start.y - c.y, start.x - c.x)
        steps = max(1, round(segs * abs(turn) / (math.pi / 2)))
        out.extend((c.x + r * math.cos(a0 + turn * k / steps), c.y + r * math.sin(a0 + turn * k / steps)) for k in range(steps + 1))
    return out


def mirror(poly):
    return [(-x, y) for x, y in reversed(poly)]


def resample(poly, n):
    """n points evenly spaced round a closed outline (cushions want even rings)."""
    pts = [Vector(p) for p in poly] + [Vector(poly[0])]
    lens = [(b - a).length for a, b in zip(pts, pts[1:])]
    total, out, k, run = sum(lens), [], 0, 0.0
    for i in range(n):
        want = total * i / n
        while run + lens[k] < want:
            run += lens[k]
            k += 1
        t = (want - run) / lens[k] if lens[k] else 0.0
        out.append(tuple(pts[k].lerp(pts[k + 1], t)))
    return out


# --------------------------------------------------------------------------- soft and hard parts
def cushion(fr, outline, d0, d1, back=0.05, front=0.12, bulge=0.04, n=28, levels=1, convex=False):
    """Upholstery: a slab of outline `outline` (in plane fr) from depth d0 to d1, its back edge rolled
    by `back`, its front by `front`, its face domed by `bulge`, then smoothed once. Returns a Surface."""
    o = ccw(resample(ccw(outline), n))
    core = max(0.0, min(front * 1.6, 0.6 * (min_halfwidth(o) - front * 0.7)))   # the dome's flat, kept short of folding
    rings = [(offset(o, back * 0.7), d0), (o, d0 + back * 0.6), (o, d1 - front * 0.8), (offset(o, front * 0.7), d1 - front * 0.08),
             (offset(o, front * 0.7 + core), d1 + bulge)]
    if convex:                                                   # a pad: carry the dome further in, so its centre is small and flat
        inner = rings[-1][0]
        c = np.mean(np.array(inner), axis=0)
        rings += [(kit.scaled(inner, 0.45, about=tuple(c)), d1 + bulge * 1.3)]
    pts = [[tuple(fr.p(x, y, d)) for x, y in r] for r, d in rings]
    s = js.Surface.loft(pts, caps=True)
    # the end caps are single many-sided faces; smoothing fans one out from its centre, which on a
    # concave outline (the head's neck, a bolster's inner curve) cannot see every edge, and folds.
    # Filled by ear clipping first, they smooth cleanly.
    import bmesh
    bmesh.ops.triangulate(s.bm, faces=[f for f in s.bm.faces if len(f.verts) > 4], quad_method="BEAUTY", ngon_method="BEAUTY")
    s.subdivide(levels)
    return s


def min_halfwidth(o):
    """About half an outline's width: its area over its perimeter (exactly half the width of a long
    strip, a little under it for a round or square shape, and right for a curved bolster)."""
    perimeter = sum((Vector(a) - Vector(b)).length for a, b in zip(o, o[1:] + o[:1]))
    return abs(area(o)) / perimeter


def soft(s):
    return s.piece()


def tree(*surfaces):
    """A BVH over the given surfaces (in world units), to lay things on them."""
    import bmesh
    bm = bmesh.new()
    for s in surfaces:
        tmp = s.bm.copy()
        mesh = bpy.data.meshes.new("_jn_tree")
        tmp.to_mesh(mesh)
        tmp.free()
        bm.from_mesh(mesh)
        bpy.data.meshes.remove(mesh)
    t = BVHTree.FromBMesh(bm)
    bm.free()
    return t


def lay(bvh, guesses):
    """Points on a surface: each guess (point, direction it is seen from) is cast back onto it.
    Returns [(point, normal)]."""
    out = []
    for g, v in guesses:
        g, v = Vector(g), Vector(v).normalized()
        hit, nrm, _, _ = bvh.ray_cast(g + v * 1.5, -v, 3.0)
        if hit is None:
            raise ValueError(f"nothing under {tuple(round(x, 2) for x in g)} seen from {tuple(round(x, 2) for x in v)}")
        out.append((hit, nrm if nrm.dot(v) > 0 else -nrm))
    return out


def piping(on, w, h, sink, sides=12, smooth_=2):
    """A flattened tube laid along surface points [(point, normal)]: the light strips. Sunk `sink`
    into the surface so it reads as set into the upholstery. Returns (surface, (centre line, normals))."""
    import bmesh
    P = np.array([tuple(p) for p, _ in on])
    N = np.array([tuple(n) for _, n in on])
    for _ in range(smooth_):                                     # even out the casting's facets
        N[1:-1] = (N[:-2] + 2 * N[1:-1] + N[2:]) / 4
        P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    N /= np.linalg.norm(N, axis=1)[:, None]
    C = P - N * sink
    C[0] -= N[0] * h * 0.9                                       # the ends dive into the upholstery
    C[-1] -= N[-1] * h * 0.9
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    rings = []
    for k in range(len(C)):
        b = np.cross(N[k], T[k])
        b /= np.linalg.norm(b)
        sc = 1.0 if 0 < k < len(C) - 1 else 0.55                  # the ends close in
        rings.append([tuple(C[k] + (b * w * math.cos(a) + N[k] * h * math.sin(a)) * sc)
                      for a in np.linspace(0, 2 * math.pi, sides, endpoint=False)])
    s = js.Surface.loft(rings, caps=True)
    for f in s.bm.faces:
        f.smooth = True
    return s, (C, N)


class Chair(v1.Thing):
    """The chair being drawn; it collects painting jobs and the light strips' centre lines."""

    def __init__(self):
        super().__init__(SLUG, PREFIX, TOP)
        self._jobs, self.strips = {"colour": [], "lit": []}, {}

    def job(self, stage, fn):
        self._jobs[stage].append(fn)

    def picture(self, stage, group, fr, cx, cy, w, h, name, cos=0.5, amount=1.0, near=None):
        def put(p):
            mask = p.part(group) & p.facing(tuple(fr.n), cos)
            if near is not None:
                x, y, _ = p.plane(fr)
                mask &= (np.abs(x - cx) < w * 0.6) & (np.abs(y - cy) < h * 0.6)
            p.decal(mask, fr, cx, cy, w, h, os.path.join(TEXTURES, "art", f"{name}.png"), amount)
        self.job(stage, put)


def jobs(p, c, stage):
    for fn in c._jobs[stage]:
        fn(p)


# --------------------------------------------------------------------------- the chair
BACK_HALF = [(1.00, 0.00, 0.10), (0.97, 0.35, 0.5), (0.90, 0.95, 0.6), (1.02, 1.55, 0.5), (1.27, 2.15, 0.20), (1.28, 2.44, 0.16),
             (1.10, 2.70, 0.14), (0.82, 2.88, 0.14), (0.80, 3.15, 0.30), (0.66, 3.48, 0.18)]              # (half width, along the back, corner radius)


def back_outline():
    half = BACK_HALF
    pts = [(x, y, r) for x, y, r in half] + [(-x, y, r) for x, y, r in reversed(half)]
    return ccw(corners(pts, 4))


def half_width(s):
    """The back's half width at a height along it, from its outline's right side."""
    pts = [(y, x) for x, y, _ in BACK_HALF]
    for (y0, x0), (y1, x1) in zip(pts, pts[1:]):
        if y0 <= s <= y1:
            return x0 + (x1 - x0) * (s - y0) / (y1 - y0)
    return pts[-1][1] if s > pts[-1][0] else pts[0][1]


def chair():
    c = Chair()
    add = c.add
    leather, leather_d = c.t(LEATHER, 0.30, 0.85), c.t(LEATHER, 0.20, 0.70)
    fabric = c.t(FABRIC, 0.35, 0.85)
    plastic, plastic_d = c.t(PLASTIC, 0.30, 0.80), c.t(PLASTIC, 0.15, 0.60)
    slate, steel = c.t(SLATE, 0.35, 0.85), c.t(STEEL, 0.45, 0.95)
    pad, rubber = c.t(PAD, 0.30, 0.85), kit.flat(RUBBER, 0.55)
    led = kit.flat(LED, 0.9)

    # ---- the back: a leather shell, a fabric centre, two winged bolsters, a head with harness slots
    outline = back_outline()
    shell = cushion(BK, outline, -0.30, 0.04, back=0.16, front=0.04, bulge=0.0, n=32)
    add("Shell", leather_d, soft(shell))
    centre = cushion(BK, corners([(-0.66, 0.06, 0.1), (0.66, 0.06, 0.1), (0.70, 2.70, 0.12), (-0.70, 2.70, 0.12)], 3), 0.0, 0.20,
                     back=0.02, front=0.07, bulge=0.025, n=26)
    add("Centre", fabric, soft(centre))
    top = [(half_width(2.48), 2.48, 0.04)] + [(x, y, r) for x, y, r in BACK_HALF if y > 2.5]
    head_o = offset(ccw(corners(top + [(-x, y, r) for x, y, r in reversed(top)], 4)), 0.06)
    head = cushion(BK, head_o, 0.0, 0.26, back=0.02, front=0.10, bulge=0.03, n=30)
    add("Head", leather, soft(head))
    bolsters = []
    for side in (1, -1):
        inner = [(0.66, 2.70), (0.80, 2.32), (0.66, 1.70), (0.57, 1.10), (0.57, 0.55), (0.62, 0.06)]
        outer = [(half_width(s) - 0.03, s) for s in (0.06, 0.55, 1.10, 1.70, 2.10, 2.40, 2.64)]
        wing = corners([(*outer[0], 0.08)] + [(x, y, 0.25) for x, y in outer[1:-1]] + [(*outer[-1], 0.16)]
                       + [(x, y, 0.20) for x, y in inner] + [], 3)
        wing = [(-side * x, y) for x, y in wing]                    # frame x runs to -x
        b = cushion(BK, wing, -0.02, 0.60, back=0.03, front=0.19, bulge=0.06, n=30)
        bolsters.append(b)
        add("Bolster" + ("R" if side > 0 else "L"), leather, soft(b))

    # harness slots in the head: a moulded grommet round a dark opening
    hb = tree(head)
    for side in (1, -1):
        x, s = -side * 0.63, 2.90
        (pt, nrm), = lay(hb, [(BK.p(x, s, 0.3), BK.n)])
        d = (pt - BK.o).dot(BK.n)
        add("Grommet", plastic, chamfer(ring(BK, rrect(x, s, 0.22, 0.36, 0.09), rrect(x, s, 0.11, 0.25, 0.05), d - 0.08, d + 0.035), width=0.015, where=D.at(BK, d + 0.035)))
        add("Slot", kit.flat(DARK, 0.5), prism(BK, rrect(x, s, 0.13, 0.27, 0.06), d - 0.10, d - 0.015))

    # head pillow and lumbar cushion, both loose leather pads with our mark
    pillow = cushion(BK, rrect(0, 2.98, 0.88, 0.50, 0.20), 0.12, 0.50, back=0.08, front=0.14, bulge=0.06, n=26, convex=True)
    add("Pillow", leather, soft(pillow))
    c.picture("lit", "Pillow", BK, 0.0, 2.98, 0.36, 0.30, "mark", cos=0.6, near=True)
    lumbar = cushion(BK, rrect(0, 0.66, 1.22, 0.60, 0.26), 0.10, 0.52, back=0.10, front=0.18, bulge=0.07, n=26, convex=True)
    add("Lumbar", leather, soft(lumbar))
    c.picture("lit", "Lumbar", BK, 0.0, 0.70, 0.42, 0.36, "mark", cos=0.6, near=True)
    c.picture("colour", "Centre", BK, 0.0, 1.25, 1.36, 2.85, "chevrons", cos=0.6)
    rear = [p for p in offset(outline, 0.20) if 0.30 < p[1] < 3.30]
    panel = cushion(BB, rear, 0.22, 0.37, back=0.02, front=0.07, bulge=0.02, n=24)
    add("Panel", leather, soft(panel))
    c.picture("lit", "Panel", BB, 0.0, 2.05, 0.95, 0.95, "emboss", cos=0.6, amount=0.8, near=True)
    sh = tree(shell)
    for side in (1, -1):
        g = []
        for s in np.linspace(0.22, 2.50, 30):
            x = -side * (half_width(s) - 0.02)
            g.append((BK.p(x, s, -0.20), (Vector((side, 0, 0)) * 0.55 - BK.n * 0.84)))
        bm, line = piping(lay(sh, g), 0.045, 0.028, 0.010, sides=10)
        name = "LedRear" + ("R" if side > 0 else "L")
        add(name, led, bm.piece())
        c.strips[name] = line

    # the back's light strips: up the outer front shoulder of each bolster, turning in at the wing
    bt = tree(*bolsters)
    for side in (1, -1):
        g = []
        for s in np.linspace(0.16, 2.52, 34):
            x = -side * (half_width(s) - 0.15 - 0.06 * max(0.0, (s - 2.25) / 0.27))
            g.append((BK.p(x, s, 0.40), (BK.n * 0.86 + Vector((side, 0, 0)) * 0.50)))
        bm, line = piping(lay(bt, g), 0.055, 0.034, 0.016, sides=10)
        name = "LedBack" + ("R" if side > 0 else "L")
        add(name, led, bm.piece())
        c.strips[name] = line

    # ---- the seat: a leather tub, a fabric centre, two bolsters rising at the sides
    add("Pan", plastic_d, chamfer(prism(UP, rrect(0, 0.05, 1.86, 1.80, 0.20), 1.46, 1.58), width=0.04))
    tub = cushion(UP, rrect(0, 0.04, 2.24, 1.98, 0.34), 1.54, 1.86, back=0.06, front=0.10, bulge=0.0, n=24)
    add("SeatTub", leather_d, soft(tub))
    seat = cushion(UP, corners([(-0.68, -0.88, 0.14), (0.68, -0.88, 0.14), (0.66, 1.00, 0.24), (-0.66, 1.00, 0.24)], 3), 1.70, 2.02,
                   back=0.02, front=0.12, bulge=0.03, n=26)
    add("SeatCentre", fabric, soft(seat))
    seat_bolsters = []
    side_o = corners([(-0.95, 1.62, 0.05), (1.06, 1.62, 0.10), (1.10, 2.06, 0.26), (0.62, 2.26, 0.6), (-0.30, 2.28, 0.8), (-0.95, 2.36, 0.12)], 4)
    for side in (1, -1):
        fr = SR if side > 0 else SL
        o = side_o if side > 0 else [(-y, z) for y, z in side_o]
        b = cushion(fr, o, 0.56, 1.14, back=0.06, front=0.14, bulge=0.04, n=30)
        seat_bolsters.append(b)
        add("SeatBolster" + ("R" if side > 0 else "L"), leather, soft(b))
    st = tree(*seat_bolsters)
    for side in (1, -1):
        g = []
        for y in np.linspace(-0.80, 0.86, 22):                       # along the top ridge
            g.append(((side * 0.98, y, 2.20), (side * 0.62, 0.0, 0.78)))
        for k, a in enumerate(np.linspace(0.15, 1.15, 9)):           # and over the front, turning down
            v = Vector((side * 0.55, math.sin(a), math.cos(a) * 0.8)).normalized()
            g.append(((side * 0.98, 0.92 + 0.10 * math.sin(a), 2.06 - 0.28 * (1 - math.cos(a)) - 0.12 * k / 8), v))
        bm, line = piping(lay(st, g), 0.055, 0.034, 0.016, sides=10)
        name = "LedSeat" + ("R" if side > 0 else "L")
        add(name, led, bm.piece())
        c.strips[name] = line

    # ---- hinge covers where the back meets the seat, a recline lever on the right
    cover = [(-1.20, 1.98, 0.20), (-0.88, 2.34, 0.18), (-0.30, 1.88, 0.10), (-0.30, 1.60, 0.08), (-0.92, 1.56, 0.20)]   # convex: a cap is filled as one face
    for side, fr in ((1, SR), (-1, SL)):
        o = corners([(x if side > 0 else -x, z, r) for x, z, r in cover], 4)
        o = ccw(o)
        add("Hinge", plastic, kit.loft(fr, [(o, 1.10), (o, 1.205), (offset(o, 0.035), 1.24)]))
        cx = -0.88 if side > 0 else 0.88
        add("Hinge", plastic_d, ring(fr, kit.ngon(cx, 1.98, 0.20, 20), kit.ngon(cx, 1.98, 0.15, 20), 1.21, 1.275))
        add("Boss", c.t(GUNMETAL, 0.25, 0.65), lathe(fr, cx, 1.98, [(0.14, 1.19), (0.14, 1.245), (0.11, 1.26), (0.04, 1.26), (0.04, 1.28), (0.0, 1.28)], sides=16))
    lever = [(-0.70, 1.76, 0.0), (-0.50, 1.84, 0.04), (-0.38, 1.92, 0.03), (-0.34, 2.02, 0.03), (-0.54, 1.95, 0.04), (-0.74, 1.86, 0.0)]
    add("Lever", slate, chamfer(prism(SR, corners(lever, 2), 1.23, 1.30), width=0.02))

    # ---- under the seat: the mechanism, its knob and paddle
    add("Mech", plastic_d, chamfer(D.box(-0.50, 0.50, -0.55, 0.50, 1.30, 1.48, e=0.0), width=0.04))
    add("Knob", plastic, lathe(FRONT, 0.0, 1.38, [(0.10, 0.48), (0.12, 0.52), (0.12, 0.62), (0.09, 0.66), (0.0, 0.66)], sides=14))
    paddle = [(0.30, 1.36, 0.0), (0.62, 1.40, 0.04), (0.84, 1.34, 0.05), (0.86, 1.42, 0.03), (0.62, 1.48, 0.04), (0.30, 1.46, 0.0)]
    add("Lever", slate, chamfer(prism(FRONT, corners([(-x, z, r) for x, z, r in paddle], 2), 0.22, 0.32), width=0.015))

    # ---- arms: a bracket out from under the seat, an outer sleeve, an inner post, a soft pad
    for side in (1, -1):
        X = side * 1.41
        add("ArmBracket", plastic_d, chamfer(D.box(min(side * 0.46, X), max(side * 0.46, X), -0.32, 0.20, 1.30, 1.46, e=0.0), width=0.035))
        add("Sleeve", plastic, chamfer(D.box(X - 0.125, X + 0.125, -0.30, 0.18, 1.32, 2.38, e=0.0), width=0.045))
        add("Post", slate, chamfer(D.box(X - 0.09, X + 0.09, -0.25, 0.13, 2.32, 2.66, e=0.0), width=0.025))
        add("Button", slate, chamfer(D.box(X - 0.06, X + 0.06, 0.17, 0.235, 2.14, 2.32, e=0.0), width=0.018))
        add("PadBase", plastic_d, chamfer(D.box(X - 0.17, X + 0.17, -0.58, 0.45, 2.62, 2.68, e=0.0), width=0.02))
        p_ = cushion(UP, rrect(X, -0.06, 0.44, 1.16, 0.19), 2.665, 2.80, back=0.02, front=0.06, bulge=0.012, n=18)
        add("ArmPad", pad, soft(p_))

    # ---- the column and the base: a hub, five legs, twin castors
    add("Collar", plastic_d, lathe(UP, 0, 0, [(0.17, 1.22), (0.20, 1.26), (0.20, 1.32), (0.0, 1.32)], sides=20))
    add("Piston", steel, lathe(UP, 0, 0, [(0.095, 1.00), (0.095, 1.24), (0.0, 1.24)], sides=18))
    add("Shroud", plastic, lathe(UP, 0, 0, [(0.205, 0.56), (0.205, 0.74), (0.19, 0.77), (0.17, 0.77), (0.17, 0.92), (0.155, 0.95),
                                             (0.135, 0.95), (0.135, 1.06), (0.0, 1.06)], sides=20))
    add("Hub", plastic, lathe(UP, 0, 0, [(0.30, 0.34), (0.34, 0.38), (0.34, 0.54), (0.28, 0.60), (0.0, 0.60)], sides=20))
    for k in range(5):
        a = math.radians(90 + 72 * k)
        d = Vector((math.cos(a), math.sin(a), 0))
        fr = Frame((0, 0, 0), d, up=(0, 0, 1))
        leg = kit.loft(fr, [(rrect(0, 0.46, 0.42, 0.26, 0.07), 0.18), (rrect(0, 0.42, 0.33, 0.21, 0.06), 0.95), (rrect(0, 0.40, 0.30, 0.19, 0.06), 1.30)])
        add("Leg", plastic, chamfer(leg, width=0.035))
        tip = d * 1.34
        add("Leg", plastic, lathe(UP, tip.x, tip.y, [(0.14, 0.29), (0.155, 0.34), (0.155, 0.46), (0.12, 0.51), (0.0, 0.51)], sides=16))
        add("Stem", steel, lathe(UP, tip.x, tip.y, [(0.035, 0.24), (0.035, 0.31), (0.0, 0.31)], sides=8))
        # the castor trails outwards; its axle runs across the leg
        o = d * 1.42
        ax = Frame((o.x, o.y, 0.0), Vector((-d.y, d.x, 0)), up=(0, 0, 1))      # p(across, z, along the axle)
        hood = corners([(-0.17, 0.14, 0.0), (-0.17, 0.20, 0.09), (0.0, 0.29, 0.10), (0.17, 0.20, 0.09), (0.17, 0.14, 0.0)], 3)
        hood = [(x + 0.0, y) for x, y in hood]
        add("Castor", plastic_d, chamfer(prism(ax, ccw(hood), -0.07, 0.07), width=0.02))
        for s in (1, -1):
            add("Wheel", rubber, lathe(ax, 0.0, 0.15, [(0.0, s * 0.065), (0.13, s * 0.065), (0.15, s * 0.085), (0.15, s * 0.155), (0.12, s * 0.175), (0.0, s * 0.175)], sides=16))
            add("WheelHub", kit.flat(GUNMETAL, 0.7), lathe(ax, 0.0, 0.15, [(0.06, s * 0.17), (0.06, s * 0.185), (0.0, s * 0.185)], sides=8))
    return c.done()


def BK_along(p):
    return p[1]


# --------------------------------------------------------------------------- painting
def rainbow(t, sat=0.92):
    """Hues round the wheel for an array of positions t (1 = once round)."""
    h = np.mod(t, 1.0)
    out = np.array([colorsys.hsv_to_rgb(x, sat, 1.0) for x in h.ravel()]).reshape(*h.shape, 3)
    return out


STRIP_HUE = {"LedSeatR": (0.0, 0.22), "LedSeatL": (0.0, 0.22), "LedBackR": (0.30, 0.84), "LedBackL": (0.30, 0.84),
             "LedRearR": (0.30, 0.84), "LedRearL": (0.30, 0.84)}   # front of the seat red, the top of the back violet


def strip_param(p, name, strip):
    """For each texel of strip `name`: how far along its centre line (0..1), the distance along it
    in studs, the strip's length, how far across its face, and how squarely it faces out."""
    line, normals = strip
    m = p.part(name)
    P = p.P[m]
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    idx = np.argmin(((P[:, None, :] - line[None, :, :]) ** 2).sum(axis=2), axis=1)
    # refine between the nearest point and its neighbour
    j = np.clip(idx, 1, len(line) - 2)
    a, b = line[j - 1], line[j + 1]
    t = np.clip(((P - a) * (b - a)).sum(axis=1) / ((b - a) ** 2).sum(axis=1), 0, 1)
    s = L[j - 1] + t * (L[j + 1] - L[j - 1])
    T = b - a
    T /= np.linalg.norm(T, axis=1)[:, None]
    n = normals[idx]
    across = ((P - line[idx]) * np.cross(n, T)).sum(axis=1)
    out = (p.N[m] * n).sum(axis=1) / np.maximum(np.linalg.norm(p.N[m], axis=1), 1e-6)
    return m, s / L[-1], s, L[-1], across, out


def weave(p, mask, seed=11):
    """Fabric: a fine cross weave and a soft nap, too fine to read as a pattern, enough to tell it
    from the leather beside it."""
    if not mask.any():
        return
    P = p.P[mask]
    a = np.sin((P[:, 0] + P[:, 2]) * 2 * np.pi / 0.045) * np.sin((P[:, 1] - P[:, 2] * 0.5) * 2 * np.pi / 0.045)
    nap = jp.noise(P, 0.09, seed)
    p.colour[mask] *= (0.93 + 0.07 * a + 0.12 * (nap - 0.5))[:, None]


def hide(p, mask, seed=4):
    """Black PU leather. `jp.leather`'s pale flecks turn a black hide grey and blotchy, so this keeps
    only a fine, faint grain and a slow change of tone; the light (`gloss`) tells it is leather."""
    if not mask.any():
        return
    P = p.P[mask]
    grain = jp.noise(P, 0.022, seed) * 0.6 + jp.noise(P + 0.37, 0.05, seed + 2) * 0.4
    slow = jp.noise(P, 0.6, seed + 1)
    p.colour[mask] *= ((0.92 + 0.14 * grain) * (0.94 + 0.12 * slow))[:, None]


def paint(p, c):
    has = lambda *n: D.has(p, *n)                                             # noqa: E731
    part = lambda *n: D.part(p, *n)                                           # noqa: E731
    leather = part("Shell", "Panel", "Head", "Bolster*", "Pillow", "Lumbar", "SeatTub", "SeatBolster*")
    fabric = part("Centre", "SeatCentre")
    hard = part("Hinge", "Lever", "Mech", "Knob", "ArmBracket", "Sleeve", "Post", "Button", "PadBase", "Collar", "Shroud", "Hub", "Leg", "Castor", "Grommet", "Pan")
    metal = part("Boss", "Piston", "Stem", "WheelHub")
    leds = part("Led*")

    # what each surface is made of
    hide(p, leather, seed=4)
    weave(p, fabric)
    p.vary(hard, 0.035, 0.5, seed=5)
    jp.brushed(p, part("Piston"), axis=2, amount=0.12)
    hide(p, part("ArmPad"), seed=9)
    if has("Shroud"):
        jp.ribs(p, part("Shroud") & (np.abs(p.N[..., 2]) < 0.4), axis=2, pitch=0.045, colour=(0.55, 0.58, 0.66), amount=0.45, lo=0.58, hi=0.74)
    # stitched seams where fabric meets the bolsters, on the fabric's edge
    x, s, d = p.plane(BK)
    jp.seam(p, part("Centre"), np.abs(x), 0.585, width=0.010, depth=0.45)
    jp.seam(p, part("SeatCentre"), np.abs(p.P[..., 0]), 0.585, width=0.010, depth=0.45)
    # a welt round the shell's rim and the pillow's, where two hides are sewn
    jp.seam(p, part("Shell"), d, -0.04, width=0.010, depth=0.35)
    jobs(p, c, "colour")

    # light and shadow: soft things get shadow and a broad sheen, never a caught outline
    p.occlude(0.80, mask=p.mask)
    p.light(amount=0.26, mask=p.mask)
    p.edges(0.016, 0.10, mask=hard | metal)
    jp.gloss(p, leather | part("ArmPad"), (-0.35, 0.55, 0.75), power=6.0, amount=0.16, colour=(0.80, 0.86, 1.0))
    jp.gloss(p, leather, (-0.30, 0.50, 0.81), power=40.0, amount=0.22, colour=(0.90, 0.94, 1.0))
    jp.gloss(p, hard, (-0.35, 0.55, 0.75), power=10.0, amount=0.10, colour=(0.85, 0.90, 1.0))
    jp.gloss(p, metal, (-0.35, 0.55, 0.75), power=4.0, amount=0.45, colour=(1.0, 1.0, 1.0))

    # what is lit: the strips are painted in their colours with a row of LEDs under a diffuser
    lit = leds
    for name, line in c.strips.items():
        if not has(name):
            continue
        m, t, s, length, across, out = strip_param(p, name, line)
        h0, h1 = STRIP_HUE[name]
        hue = rainbow(h0 + (h1 - h0) * t)
        # two staggered rows of LEDs under a milky diffuser: dots, a soft glow between them
        pitch, row = 0.048, 0.016
        dots = np.zeros_like(s)
        for k, off in ((-1, 0.0), (1, 0.5)):
            ds = (np.mod(s / pitch + off, 1.0) - 0.5) * pitch
            dots = np.maximum(dots, np.exp(-(ds ** 2 + (across - k * row) ** 2) / 0.0105 ** 2))
        face = np.clip((out - 0.15) / 0.6, 0, 1)                      # the diffuser's face, not its sunk sides
        dots *= face
        col = hue * (0.62 + 0.22 * face + 0.16 * dots)[:, None] + (1.0 - hue) * (0.08 + 0.55 * dots ** 2)[:, None]
        p.colour[m] = np.clip(col, 0, 1)
        # its light on the leather beside it, a hue at a time
        for a in np.linspace(0, 1, 7)[:-1]:
            seg = np.zeros_like(p.mask)
            sel = (t >= a) & (t < a + 1 / 6)
            idx = np.argwhere(m)[sel]
            seg[idx[:, 0], idx[:, 1]] = True
            colour = tuple(rainbow(np.array([h0 + (h1 - h0) * (a + 1 / 12)]))[0])
            p.spill(seg, colour, radius=0.11, amount=0.32, onto=(leather | fabric) & ~lit, points=200)
    jobs(p, c, "lit")
    p.glow = lit


def glow_mask(p, out=1024):
    """The emissive mask Roblox wants beside the colour: 1 on the light strips, 0 elsewhere, in the
    same layout, bled like the colour so its edges do not show a dark line. (`Painter` writes no
    mask yet; written here first, as TOOLKIT asks of anything new.)"""
    a = p.canvas.bleed(p.glow.astype(np.float64)[..., None], 16)[..., 0]
    k = p.size // out
    a = a.reshape(out, k, out, k).mean(axis=(1, 3))
    rgba = np.ones((out, out, 4), dtype=np.float32)
    rgba[..., :3] = np.clip(a, 0, 1)[..., None]
    image = D.bake._new_image(f"{SLUG}-glow", out, False)
    image.pixels.foreach_set(rgba.ravel())
    return D.bake.save(image, os.path.join(TEXTURES, f"{SLUG}-glow.png"))


# --------------------------------------------------------------------------- building, finishing, export, pictures
def atlas():
    image = bpy.data.images.load(os.path.join(TEXTURES, f"{SLUG}-atlas.png"), check_existing=True)
    image.reload()
    return image


def build():
    thing = chair()
    a = thing.a
    groups = {f"{a.prefix}_{name}": list(pieces) for name, pieces in a.groups.items()}
    mat = bpy.data.materials.get("JamNova_ChairV3") or kit.atlas_material("JamNova_ChairV3", atlas())
    report = kit.build_objects(a.collection, groups, {}, uv="swatch", material=mat, materials={})
    bpy.context.view_layer.update()
    return sum(report.values())


def objects():
    return list(bpy.data.collections[f"JamNova_{SLUG}"].objects)


def finish(size=2048, out=1024, samples=32):
    thing = chair()
    p = jp.Painter(objects(), PREFIX, atlas(), size=size, scale=1.0, weights=WEIGHTS, samples=samples, margin=D.MARGIN)
    paint(p, thing)
    glow_mask(p, out)
    made = p.finish(TEXTURES, SLUG, out=out, split={"Light": ["Led*"]}, collection=f"JamNova_{SLUG}-final")
    bpy.context.view_layer.update()
    return made, p


def final():
    return list(bpy.data.collections[f"JamNova_{SLUG}-final"].objects)


def export():
    path = os.path.join(common.ROOT, "assets", "generated", "blender", SLUG, f"{SLUG}.glb")
    return D.bake.export_glb(final(), path, tangents=False)


VIEWS = [("front left", (-0.95, 1.25, 0.55)), ("front", (0.0, 1.6, 0.42)), ("side", (1.6, 0.05, 0.30)),
         ("back right", (0.95, -1.25, 0.55)), ("back", (0.0, -1.6, 0.45)), ("above", (0.35, 0.55, 1.6))]


def look(path, views=None, size=640, source=False, light="FLAT", per_row=3, radius=None, centre=None):
    import jamnova_session as jss
    views = views or VIEWS
    obs = objects() if source else final()
    pts = np.array([o.matrix_world @ Vector(cn) for o in obs for cn in o.bound_box])
    lo, hi = pts.min(axis=0), pts.max(axis=0)
    radius = radius or float(np.linalg.norm(hi - lo)) / 2 * 0.86
    scratch = os.path.join(os.path.dirname(path), "_shots")
    os.makedirs(scratch, exist_ok=True)
    got = jss._shots(obs, [d for _, d in views], "material", size, Vector(centre) if centre else (lo + hi) / 2, radius, scratch, light=light)
    rows = [got[i:i + per_row] for i in range(0, len(got), per_row)]
    return jss._sheet(rows, [[v[0] for v in views[i:i + per_row]] for i in range(0, len(views), per_row)], path)


def closes(out):
    """Close views of the upholstery and lights, the rear panel, and the mechanism and base."""
    look(f"{out}/chair-close.png", views=[("upholstery and lights", (-0.7, 1.2, 0.5)), ("seat and arm", (0.9, 1.0, 0.7))],
         radius=1.6, centre=(0.0, -0.2, 3.0), per_row=2, light="STUDIO")
    look(f"{out}/chair-close-2.png", views=[("rear panel", (0.45, -1.2, 0.35)), ("recline and arm mechanism", (1.3, -0.2, 0.15)), ("column and base", (0.8, 1.0, 0.45))],
         radius=1.25, centre=(0.55, -0.55, 1.7), light="STUDIO")


if __name__ == "__main__" and "--" in sys.argv:
    flags = sys.argv[sys.argv.index("--") + 1:]
    out = os.path.join(common.ROOT, "assets", "generated", "chair-v3-run")
    os.makedirs(out, exist_ok=True)
    t = time.time()
    tris = build()
    print(f"chair: source {tris} triangles, {len(objects())} parts, {time.time() - t:.0f}s", flush=True)
    if "--source" in flags:
        look(f"{out}/source.png", source=True, light="STUDIO")
    else:
        fast = "--fast" in flags
        made, p = finish(size=1024 if fast else 2048, out=1024, samples=8 if fast else 32)
        print("chair: final " + ", ".join(f"{o.name} {D.triangles([o])}" for o in made) + f", {time.time() - t:.0f}s", flush=True)
        look(f"{out}/chair.png")
        look(f"{out}/chair-studio.png", light="STUDIO")
        closes(out)
        if "--inspect" in flags:
            import jamnova_inspect as ji
            r = ji.inspect(made)
            print(ji.text(r, SLUG), flush=True)
        if "--export" in flags:
            print(export(), flush=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(common.ROOT, "assets", "blender", f"{SLUG}.blend"))
