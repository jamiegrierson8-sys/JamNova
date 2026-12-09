"""Upholstery and sewn detail for the creator-house run (C77): cushions, one-piece mouldings,
piping laid on a surface, and the painting that goes with them (hide, weave, twill, stitches, cord).

Where it comes from: these functions were written on the Opus branch for two gaming chairs
(`chair_v3.py`, `chair_v4.py` on `experiment/opus-production`; the user's C76: "particularly
pleased with the new capabilities ... especially the multicoloured glow mask and
surface-following geometry", to be reviewed before adoption). C77 asks that nothing from another
branch be merged unevaluated, so nothing was merged: each function below was read and judged on
its own, and only those that are general (no chair's numbers in them) were copied here, unchanged
but for this header. Both chairs they made were inspected and seen in Roblox. They live in this
module, beside the toolkit, until the user adopts them.

    cushion     a slab of upholstery with rolled edges and a domed face (works on concave outlines)
    moulded     upholstery in one piece from rows of front profiles: bolsters, rims, channels
    bump, roll, smax, clustered, smoothstep     profile shaping for `moulded`
    offset, corners, resample, mirror, ccw      outlines
    tree, lay   cast points onto built surfaces;  piping   a flattened tube along such points
    hide, weave, twill                          leather and cloth, painted
    near_line, stitches, cord                   sewn lines, painted
    glow_mask   the emissive mask Roblox wants beside the colour texture
"""
import math
import os

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import jamnova_bake as bake
import jamnova_kit as kit
import jamnova_paint as jp
import jamnova_surface as js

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


def smoothstep(e0, e1, x):
    t = np.clip((np.asarray(x, dtype=float) - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def smax(a, b, k):
    """The larger of a and b, blended over k where they are close: two rims meeting without a mitre."""
    h = min(max(0.5 + 0.5 * (a - b) / k, 0.0), 1.0)
    return b + (a - b) * h + k * h * (1 - h)


def clustered(a, b, n, ends=0.5):
    """n + 1 values from a to b, gathered towards both ends (0 even, 1 a full cosine)."""
    t = np.linspace(0.0, 1.0, n + 1)
    return a + (b - a) * ((1.0 - ends) * t + ends * (1.0 - np.cos(np.pi * t)) / 2.0)


def moulded(fr, rows, d0, wall=(0.82, 0.3), levels=1):
    """Upholstery moulded in one piece. `rows` give its front surface row by row, each
    (s, [(x, depth), ...]) with the same count, in the plane of frame fr; the back is flat at d0 and
    the sides are walls through rings at the fractions `wall` of the height (so smoothing rounds
    the top edge tightly and the bottom one loosely). Smoothed `levels` times. Unlike `cushion`, the
    front can be any shape: ridges, valleys, channels, a rim, all in one continuous surface."""
    n, m = len(rows), len(rows[0][1])
    pts, faces = [], []

    def add(x, s, d):
        pts.append(tuple(fr.p(x, s, d)))
        return len(pts) - 1

    F = [[add(x, s, d) for x, d in xs] for s, xs in rows]
    B = [[add(x, s, d0) for x, _ in xs] for s, xs in rows]
    for i in range(n - 1):
        for j in range(m - 1):
            faces.append([F[i][j], F[i][j + 1], F[i + 1][j + 1], F[i + 1][j]])
            faces.append([B[i][j], B[i + 1][j], B[i + 1][j + 1], B[i][j + 1]])
    per = ([(0, j) for j in range(m - 1)] + [(i, m - 1) for i in range(n - 1)] + [(n - 1, j) for j in range(m - 1, 0, -1)]
           + [(i, 0) for i in range(n - 1, 0, -1)])
    loops = [[F[i][j] for i, j in per]]
    for f in wall:
        loops.append([add(rows[i][1][j][0], rows[i][0], d0 + f * (rows[i][1][j][1] - d0)) for i, j in per])
    loops.append([B[i][j] for i, j in per])
    k = len(per)
    for a, b in zip(loops, loops[1:]):
        for q in range(k):
            faces.append([a[q], a[(q + 1) % k], b[(q + 1) % k], b[q]])
    s = js.Surface.from_data(pts, faces)
    s.face_outwards()
    if levels:
        s.subdivide(levels)
    return s


def bump(t, crest=0.45, edge=0.52):
    """A bolster across its width (t 0 at its inner edge, 1 at its outer): rising from the valley
    to its crest, then rolling over to its outer edge at `edge` of its height."""
    t = np.asarray(t, dtype=float)
    up = np.sin(np.pi / 2 * np.clip(t / crest, 0, 1)) ** 1.25
    u = np.clip((t - crest) / (1.0 - crest), 0, 1)
    down = edge + (1.0 - edge) * np.cos(np.pi / 2 * u) ** 0.85
    return np.where(t <= crest, up, down)


def roll(v, a, b, w):
    """A cushion's edge rolling over: 1 inside, falling smoothly to 0.35 at a and b over the width w."""
    k = min(float(smoothstep(a, a + w, v)), 1.0 - float(smoothstep(b - w, b, v)))
    return 0.35 + 0.65 * math.sin(math.pi / 2 * k) ** 0.8


def near_line(p, mask, line, reach):
    """For the texels of `mask` within `reach` of a polyline: their indices, distance from it and
    how far along it they lie (studs)."""
    C = np.asarray(line[0] if isinstance(line, tuple) else line)
    lo, hi = C.min(axis=0) - reach, C.max(axis=0) + reach
    m = mask & ((p.P >= lo) & (p.P <= hi)).all(axis=2)
    idx = np.argwhere(m)
    if not len(idx):
        return idx, np.zeros(0), np.zeros(0)
    P = p.P[m]
    A, Bp = C[:-1], C[1:]
    AB = Bp - A
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(AB, axis=1))])
    best, along = np.full(len(P), np.inf), np.zeros(len(P))
    for k in range(len(A)):
        t = np.clip(((P - A[k]) @ AB[k]) / max(float(AB[k] @ AB[k]), 1e-12), 0, 1)
        d = np.linalg.norm(P - (A[k] + t[:, None] * AB[k]), axis=1)
        better = d < best
        best[better], along[better] = d[better], L[k] + t[better] * (L[k + 1] - L[k])
    keep = best < reach
    return idx[keep], best[keep], along[keep]


def stitches(p, mask, line, at, pitch=0.034, duty=0.58, width=0.0055, colour=(0.30, 0.31, 0.35), amount=0.85):
    """A row of stitches `at` this far beside a sewn line, on the texels of `mask`: short dashes of
    thread with a hair of shadow where each enters the leather."""
    idx, d, s = near_line(p, mask, line, at + width * 4)
    if not len(idx):
        return
    ph = np.mod(s / pitch, 1.0)
    dash = smoothstep(0.0, 0.08, ph) * (1 - smoothstep(duty - 0.08, duty, ph))
    across = np.exp(-((d - at) / width) ** 2)
    k = (dash * across)[:, None]
    hole = (np.exp(-((ph - duty - 0.04) / 0.03) ** 2) * across * 0.5)[:, None]
    c = p.colour[idx[:, 0], idx[:, 1]]
    c = c * (1 - 0.35 * hole)
    p.colour[idx[:, 0], idx[:, 1]] = c * (1 - amount * k) + np.array(colour) * amount * k


def twill(p, mask, seed=11):
    """Woven fabric: a fine diagonal twill and a soft heather, a weave the eye reads at arm's length
    and that settles into an even charcoal further off."""
    if not mask.any():
        return
    P = p.P[mask]
    u = (P[:, 0] + P[:, 1]) * 0.7071
    v = P[:, 2] + (P[:, 1] - P[:, 0]) * 0.35
    rib = 0.5 + 0.5 * np.sin((u * 1.0 + v * 0.55) * 2 * np.pi / 0.026)
    cross = 0.5 + 0.5 * np.sin((v - u * 0.3) * 2 * np.pi / 0.019)
    heather = jp.noise(P, 0.012, seed) * 0.5 + jp.noise(P, 0.11, seed + 1) * 0.5
    k = 0.86 + 0.10 * rib + 0.05 * cross + 0.10 * (heather - 0.5)
    p.colour[mask] *= k[:, None]


def cord(p, name, line):
    """A twisted cord: lime, with the twist's strands running round it as light and dark bands."""
    idx, d, along = near_line(p, p.part(name), line, 0.05)
    if not len(idx):
        return
    twist = 0.5 + 0.5 * np.sin((along / 0.020 + d / 0.010) * 2 * np.pi)
    p.colour[idx[:, 0], idx[:, 1]] *= (0.74 + 0.40 * twist)[:, None]


def glow_mask(p, lit, folder, slug, out=1024):
    """Write `<slug>-glow.png`: 1 where `lit` (a texel mask) is, 0 elsewhere, in the colour
    texture's layout and bled like it so its edges show no dark line. In Roblox it is the
    `EmissiveMaskContent` of a SurfaceAppearance whose `ColorMap` is the colour texture."""
    a = p.canvas.bleed(lit.astype(np.float64)[..., None], 16)[..., 0]
    k = p.size // out
    a = a.reshape(out, k, out, k).mean(axis=(1, 3))
    rgba = np.ones((out, out, 4), dtype=np.float32)
    rgba[..., :3] = np.clip(a, 0, 1)[..., None]
    image = bake._new_image(f"{slug}-glow", out, False)
    image.pixels.foreach_set(rgba.ravel())
    return bake.save(image, os.path.join(folder, f"{slug}-glow.png"))
