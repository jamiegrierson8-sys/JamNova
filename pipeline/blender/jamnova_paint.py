"""JamNova hand-painted textures (opt-in: only when the user asks for texturing on an asset).

Paints one texture for an asset the way a game artist would by hand, from the mesh itself:

    a base colour per piece            as given in its spec; shadows shift hue, lights lose saturation
                                       (keep palettes restrained: saturation on accents, ART_STYLE A8)
    painted light                      faces towards the key light are lighter, undersides darker
    a gradient on every piece          lighter towards its top
    edge highlights                    a bright, slightly uneven line on every hard convex edge that
                                       faces the light; broad chamfers fill with it
    painted shadows                    soft dark where parts meet, under overhangs and in recesses
    surface marks by material          dents with a lit lower rim (metal, plastic), grain (wood),
                                       gloss streaks (glass, screens), a bright core (glow)

Use: give every Piece a paint spec instead of an atlas cell,

    {"colour": "#3B3470", "kind": "plastic"}        kinds: plastic, metal, wood, stone, fabric, glass, glow
    optional: "edge" (highlight strength, 0-1.5), "marks" (0-1.5), "shade" (0-1.5), "flat" (True: no marks)

build with `kit.build_objects(..., uv="paint")`, then

    image, material = paint.handpaint(objects, "<path>.png", size=1024)

It unwraps the objects (one atlas for all of them), paints, saves the PNG and assigns one material.
Everything is computed in world space, so painted marks run across UV seams unbroken.
"""
import colorsys
import math
import os

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import jamnova_kit as kit

LIGHT = Vector((-0.22, -0.34, 0.91)).normalized()      # painted key light: mostly from above, a little front-left,
                                                       # so no side of a prop is left dull

KINDS = {   # edge highlight, marks, face shading, shadow strength
    "plastic": dict(edge=0.75, marks=0.6, shade=1.0, ao=1.0),
    "metal": dict(edge=1.0, marks=1.0, shade=1.1, ao=1.0),
    "wood": dict(edge=0.6, marks=1.0, shade=0.9, ao=1.0),
    "stone": dict(edge=0.7, marks=1.0, shade=1.0, ao=1.1),
    "fabric": dict(edge=0.4, marks=0.5, shade=0.8, ao=0.9),
    "glass": dict(edge=0.8, marks=1.0, shade=0.5, ao=0.5),
    "glow": dict(edge=0.0, marks=0.0, shade=0.0, ao=0.25),
}


# --------------------------------------------------------------------------- helpers
def _noise(p, freq, seed=0):
    """Smooth value noise in 3D, 0-1, for an (n, 3) array of positions."""
    q = p * freq
    i = np.floor(q).astype(np.int64)
    f = q - i
    f = f * f * (3 - 2 * f)

    def h(dx, dy, dz):
        n = (i[:, 0] + dx) * 73856093 ^ (i[:, 1] + dy) * 19349663 ^ (i[:, 2] + dz) * 83492791 ^ (seed * 2654435761)
        n = (n ^ (n >> 13)) * 1274126177
        return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0

    def mix(a, b, t):
        return a + (b - a) * t
    x0 = mix(mix(h(0, 0, 0), h(1, 0, 0), f[:, 0]), mix(h(0, 1, 0), h(1, 1, 0), f[:, 0]), f[:, 1])
    x1 = mix(mix(h(0, 0, 1), h(1, 0, 1), f[:, 0]), mix(h(0, 1, 1), h(1, 1, 1), f[:, 0]), f[:, 1])
    return mix(x0, x1, f[:, 2])


def _smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def _tint(colour, f):
    """Base colour pushed lighter (f > 0) or darker (f < 0) the way paint is: lights lose
    saturation, shadows gain it and drift towards violet. Returns (n, 3) sRGB."""
    h0, s0, v0 = colorsys.rgb_to_hsv(*kit.hex_rgb(colour))
    up, down = np.clip(f, 0, 1.5), np.clip(-f, 0, 1.0)
    v = np.clip(v0 + up * (0.50 * (1 - v0) + 0.16), 0, 1) * (1 - 0.62 * down)
    s = np.clip(s0 * (1 - 0.50 * np.clip(up, 0, 1)) * (1 + 0.40 * down), 0, 1)
    turn = ((0.72 - h0 + 0.5) % 1.0) - 0.5                         # shortest way round to violet
    h = (h0 + turn * 0.16 * down) % 1.0
    k = (h * 6.0)
    i = np.floor(k).astype(int) % 6
    fr = k - np.floor(k)
    p, q, t = v * (1 - s), v * (1 - s * fr), v * (1 - s * (1 - fr))
    r = np.choose(i, [v, q, p, p, t, v])
    g = np.choose(i, [t, v, v, q, p, p])
    b = np.choose(i, [p, p, t, v, v, q])
    return np.stack([r, g, b], axis=1)


def _segment_distance(p, a, b):
    ab = b - a
    t = np.clip(((p - a) @ ab) / max(float(ab @ ab), 1e-12), 0.0, 1.0)
    return np.linalg.norm(p - (a + t[:, None] * ab), axis=1)


# --------------------------------------------------------------------------- unwrap
def unwrap(objects, margin=0.004):
    """One atlas for all the objects: islands split at 35 degrees, equal texel density, packed."""
    view = bpy.context.view_layer
    for ob in view.objects:
        ob.select_set(False)
    seen, obs = set(), []
    for ob in objects:
        if ob.data.name not in seen:
            seen.add(ob.data.name)
            obs.append(ob)
            ob.select_set(True)
            if not ob.data.uv_layers:
                ob.data.uv_layers.new(name="UVMap")
    view.objects.active = obs[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(35), island_margin=margin, area_weight=0.0,
                             correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    # Faces nobody can see (buried in another piece, or the underside on the floor) would take a
    # third of the texture. Leave them out of the packing and park them on one texel.
    verts, faces = [], []
    for ob in obs:
        base = len(verts)
        verts.extend(ob.matrix_world @ v.co for v in ob.data.vertices)
        faces.extend([base + i for i in poly.vertices] for poly in ob.data.polygons)
    tree = BVHTree.FromPolygons(verts, faces)
    zs = [v.z for v in verts]
    span = max(max(v[i] for v in verts) - min(v[i] for v in verts) for i in range(3))
    hidden = {}
    for ob in obs:
        world, rot = ob.matrix_world, ob.matrix_world.to_3x3().inverted().transposed()
        out = hidden.setdefault(ob.name, set())
        for poly in ob.data.polygons:
            n = (rot @ poly.normal).normalized()
            centre = world @ poly.center
            if n.z < -0.99 and centre.z < min(zs) + 0.01 * span:
                out.add(poly.index)
                continue
            t = n.orthogonal().normalized()
            b = n.cross(t)
            rays = [n] + [(n + d * k).normalized() for k in (1.0, 2.6) for d in (t, -t, b, -b)]
            points = [centre] + [centre.lerp(world @ ob.data.vertices[i].co, 0.6) for i in poly.vertices]
            if all(tree.ray_cast(q + n * 0.004, d, span * 2)[0] is not None for q in points for d in rays):
                out.add(poly.index)
        for poly in ob.data.polygons:
            poly.select = poly.index not in out
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(margin=margin)
    bpy.ops.object.mode_set(mode="OBJECT")
    for ob in obs:
        uv = ob.data.uv_layers.active.data
        for poly in ob.data.polygons:
            if poly.index in hidden[ob.name]:
                for loop in poly.loop_indices:
                    uv[loop].uv = (0.0015, 0.0015)
    return obs


# --------------------------------------------------------------------------- the mesh as the painter sees it
class _Patch:
    """Faces of one piece joined across soft edges: one painted surface."""

    def __init__(self, spec, index):
        self.spec, self.index = spec, index
        self.edges = []                       # (a, b, strength): + convex and lit, - concave


def _read(obs):
    """Patches, their hard edges, and a texel map: patch id, world position and normal per texel."""
    patches, tris, soup_v, soup_f = [], [], [], []
    for ob in obs:
        mesh, world = ob.data, ob.matrix_world
        rot = world.to_3x3().inverted().transposed()
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bm.faces.ensure_lookup_table()
        layer = bm.faces.layers.int.get("jn_paint")
        assert layer is not None, f"{ob.name}: built without uv='paint'"
        owner = {}
        for seed in bm.faces:                                     # flood fill across soft edges
            if seed.index in owner:
                continue
            patch = _Patch(kit.PAINTS[seed[layer]], len(patches))
            patches.append(patch)
            stack = [seed]
            owner[seed.index] = patch
            while stack:
                f = stack.pop()
                for e in f.edges:
                    if e.smooth and len(e.link_faces) == 2:
                        g = e.link_faces[0] if e.link_faces[1] is f else e.link_faces[1]
                        if g.index not in owner and g[layer] == seed[layer]:
                            owner[g.index] = patch
                            stack.append(g)
        for e in bm.edges:                                        # hard edges light up or darken
            if len(e.link_faces) != 2:
                continue
            f, g = e.link_faces
            if owner[f.index] is owner[g.index]:
                continue
            nf, ng = (rot @ f.normal).normalized(), (rot @ g.normal).normalized()
            angle = nf.angle(ng, 0.0)
            if angle < math.radians(12):
                continue
            convex = (g.calc_center_median() - f.calc_center_median()).dot(f.normal) < 1e-6
            a, b = np.array(world @ e.verts[0].co), np.array(world @ e.verts[1].co)
            if convex:
                facing = ((nf + ng).normalized()).dot(LIGHT)
                strength = (0.45 + 0.55 * min(1.0, angle / math.radians(50))) * (0.35 + 0.65 * max(0.0, facing)) if facing > -0.3 else -0.25
            else:
                strength = -0.45 * min(1.0, angle / math.radians(70))
            for face in (f, g):
                owner[face.index].edges.append((a, b, strength))
        bm.free()
        base = len(soup_v)
        soup_v.extend(world @ v.co for v in mesh.vertices)
        soup_f.extend([base + i for i in poly.vertices] for poly in mesh.polygons)
        mesh.calc_loop_triangles()
        uv = mesh.uv_layers.active.data
        normals = mesh.corner_normals
        for tri in mesh.loop_triangles:
            tris.append((owner[tri.polygon_index].index,
                         [np.array(uv[l].uv) for l in tri.loops],
                         [np.array(world @ mesh.vertices[v].co) for v in tri.vertices],
                         [np.array((rot @ normals[l].vector).normalized()) for l in tri.loops]))
    return patches, tris, BVHTree.FromPolygons(soup_v, soup_f)


def _raster(tris, size):
    ids = np.full((size, size), -1, np.int32)
    pos = np.zeros((size, size, 3), np.float32)
    nrm = np.zeros((size, size, 3), np.float32)
    world_area = pixel_area = 0.0
    for patch, uvs, ps, ns in tris:
        a, b, c = (uv * size for uv in uvs)
        den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(den) < 1e-3:
            continue
        world_area += float(np.linalg.norm(np.cross(ps[1] - ps[0], ps[2] - ps[0])))
        pixel_area += abs(den)
        x0, x1 = max(0, int(min(a[0], b[0], c[0])) - 1), min(size, int(max(a[0], b[0], c[0])) + 2)
        y0, y1 = max(0, int(min(a[1], b[1], c[1])) - 1), min(size, int(max(a[1], b[1], c[1])) + 2)
        if x1 <= x0 or y1 <= y0:
            continue
        ys, xs = np.mgrid[y0:y1, x0:x1]
        cx, cy = xs + 0.5, ys + 0.5
        w0 = ((b[1] - c[1]) * (cx - c[0]) + (c[0] - b[0]) * (cy - c[1])) / den
        w1 = ((c[1] - a[1]) * (cx - c[0]) + (a[0] - c[0]) * (cy - c[1])) / den
        w2 = 1 - w0 - w1
        slack = min(0.5, 1.2 / max(1.0, math.sqrt(abs(den))))      # a texel of bleed round each triangle
        inside = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
        near = (w0 >= -slack) & (w1 >= -slack) & (w2 >= -slack) & (ids[y0:y1, x0:x1] < 0)
        take = inside | near
        if not take.any():
            continue
        w = np.stack([w0[take], w1[take], w2[take]], axis=1).astype(np.float32)
        ids[y0:y1, x0:x1][take] = patch
        pos[y0:y1, x0:x1][take] = w @ np.array(ps, np.float32)
        n = w @ np.array(ns, np.float32)
        nrm[y0:y1, x0:x1][take] = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    return ids, pos, nrm, math.sqrt(world_area / max(pixel_area, 1e-9))


def _occlusion(ids, pos, nrm, tree, reach, step=2):
    """How closed-in each texel is (0 open, 1 buried): rays along the normal and four tilted ones,
    at a coarse step, then blurred into the soft shadow a painter would lay in by hand."""
    size = ids.shape[0]
    coarse = np.zeros((size // step, size // step), np.float32)
    known = np.zeros_like(coarse)
    ys, xs = np.nonzero(ids[::step, ::step] >= 0)
    for y, x in zip(ys.tolist(), xs.tolist()):
        n = Vector(nrm[y * step, x * step].tolist())
        o = Vector(pos[y * step, x * step].tolist()) + n * 0.012
        t = n.orthogonal().normalized()
        b = n.cross(t)
        total = 0.0
        for d in (n, (n + t * 0.9).normalized(), (n - t * 0.9).normalized(), (n + b * 0.9).normalized(), (n - b * 0.9).normalized()):
            hit = tree.ray_cast(o, d, reach)
            if hit[0] is not None:
                total += 1.0 - hit[3] / reach
        coarse[y, x] = total / 5.0
        known[y, x] = 1.0
    for _ in range(3):                                              # blur what is known, ignoring empty texels
        a, k = np.pad(coarse * known, 1), np.pad(known, 1)
        sa = sum(a[1 + dy:1 + dy + coarse.shape[0], 1 + dx:1 + dx + coarse.shape[1]] for dy in (-1, 0, 1) for dx in (-1, 0, 1))
        sk = sum(k[1 + dy:1 + dy + coarse.shape[0], 1 + dx:1 + dx + coarse.shape[1]] for dy in (-1, 0, 1) for dx in (-1, 0, 1))
        coarse = np.where(sk > 0, sa / np.maximum(sk, 1e-9), 0.0)
        known = (sk > 0).astype(np.float32)
    return np.repeat(np.repeat(coarse, step, axis=0), step, axis=1)[:size, :size]


# --------------------------------------------------------------------------- painting
def _paint_patch(patch, p, n, ao, span, zs, dents, texel):
    spec = patch.spec
    k = dict(KINDS[spec.get("kind", "plastic")])
    for key in ("edge", "marks", "shade"):
        if key in spec:
            k[key] = spec[key]
    if spec.get("flat"):
        k["marks"] = 0.0
    kind = spec.get("kind", "plastic")
    light = np.array(LIGHT, np.float32)
    f = np.zeros(len(p), np.float32)

    # painted light: which way the surface faces, and how high up its piece it is
    f += k["shade"] * (0.34 * (n @ light) + 0.08 * np.maximum(n[:, 2], 0) - 0.14 * np.maximum(-n[:, 2], 0))
    height = (p[:, 2] - zs[0]) / max(zs[1] - zs[0], 1e-6)
    f += k["shade"] * 0.34 * (height - 0.55)
    f += 0.10 * (_noise(p, 2.4 / span, 3) - 0.5)                    # the unevenness of a brush

    # hard edges: a bright line where they face the light, a dark one in creases
    # (a crisp line a hundredth of the asset wide, uneven like a brush stroke, over a soft halo)
    core = np.maximum(0.011 * span, 1.6 * texel) * (0.7 + 0.6 * _noise(p, 7.0 / span, 11))
    lit, dark = np.zeros(len(p), np.float32), np.zeros(len(p), np.float32)
    for a, b, strength in patch.edges:
        d = _segment_distance(p, a, b)
        if strength > 0:
            line = np.maximum(1 - _smooth(core - texel, core + texel, d), 0.38 * (1 - _smooth(0.0, 0.05 * span, d)))
            lit = np.maximum(lit, strength * line)
        else:
            dark = np.maximum(dark, -strength * (1 - _smooth(0.0, 0.04 * span, d)))
    f += k["edge"] * 1.05 * lit - 0.8 * dark

    # where parts meet and under overhangs
    f -= k["ao"] * 0.95 * _smooth(0.04, 0.75, ao)

    marks = k["marks"]
    for c, r in dents if marks and kind in ("plastic", "metal", "stone") else ():
        # a few painted marks per colour: a soft darker oval with a small companion spot
        d = np.linalg.norm(p - c, axis=1) / r
        if d.min() < 1.6:
            f -= marks * 0.26 * (1 - _smooth(0.6, 1.0, d))
            d2 = np.linalg.norm(p - (c + np.array([0.9, 0.5, 1.1], np.float32) * r), axis=1) / (0.38 * r)
            f -= marks * 0.22 * (1 - _smooth(0.6, 1.0, d2))
    if marks and kind == "metal":
        streak = _noise(p * np.array([1.0, 1.0, 0.15], np.float32), 9.0 / span, 5)
        f += marks * 0.10 * (streak - 0.5)
    if marks and kind == "stone":
        f += marks * 0.16 * (_noise(p, 5.0 / span, 7) - 0.5)
    if marks and kind == "wood":
        axis = int(np.argmax(p.max(axis=0) - p.min(axis=0)))        # grain runs along the piece
        across = np.delete(p, axis, axis=1)
        wave = across[:, 0] * 31.0 / span + across[:, 1] * 17.0 / span + 2.2 * _noise(p * np.where(np.arange(3) == axis, 0.25, 1.0), 3.0 / span, 9)
        f -= marks * 0.20 * (1 - _smooth(0.0, 0.16, np.abs((wave % 1.0) - 0.5) * 2 - 0.0)) * _smooth(0.3, 0.6, _noise(p, 1.3 / span, 2))
    if marks and kind == "fabric":
        f += marks * 0.08 * (_noise(p, 26.0 / span, 13) - 0.5)
    if marks and kind == "glass":
        band = (p[:, 0] * 0.8 - p[:, 1] * 0.2 + p[:, 2] * 0.75) / (0.42 * span)
        f += marks * 0.42 * (1 - _smooth(0.0, 0.5, np.abs((band % 1.0) - 0.3) * 2.2)) * _smooth(0.25, 0.7, _noise(p, 0.9 / span, 4) + 0.15)
    if kind == "glow":
        edge = np.full(len(p), 1e9, np.float32)
        for a, b, _ in patch.edges:
            edge = np.minimum(edge, _segment_distance(p, a, b))
        f = 0.12 + 0.75 * _smooth(0.0, 0.75 * float(edge.max()), edge) - 0.15 * k["ao"] * ao   # a bright core, a saturated rim
    return _tint(spec["colour"], f)


def handpaint(objects, path, size=1024, name=None, seed=1):
    """Unwrap, paint and save one hand-painted texture for these objects; returns (image, material)."""
    obs = unwrap(objects)
    patches, tris, tree = _read(obs)
    ids, pos, nrm, texel = _raster(tris, size)
    used = ids >= 0
    lo, hi = pos[used].min(axis=0), pos[used].max(axis=0)
    span = float((hi - lo).max())
    ao = _occlusion(ids, pos, nrm, tree, reach=0.14 * span)
    img = np.zeros((size, size, 3), np.float32)
    rng = np.random.default_rng(seed)
    ranges = {}                                                     # height range of each paint within the asset
    for patch in patches:
        mask = ids == patch.index
        if mask.any():
            z = pos[mask][:, 2]
            key = id(patch.spec)
            ranges[key] = (min(ranges.get(key, (1e9, -1e9))[0], float(z.min())), max(ranges.get(key, (1e9, -1e9))[1], float(z.max())))
    dents, total = {}, float(used.sum())                            # three to five marks per main colour
    for key in ranges:
        cells = np.concatenate([np.argwhere(ids == patch.index) for patch in patches if id(patch.spec) == key])
        count = int(min(6, round(14 * len(cells) / total))) if len(cells) > 0.05 * total else 0
        picks = cells[rng.integers(0, len(cells), count)] if count else []
        dents[key] = [(pos[y, x].copy(), span * float(rng.uniform(0.035, 0.07))) for y, x in picks]
    for patch in patches:
        mask = ids == patch.index
        if mask.any():
            img[mask] = _paint_patch(patch, pos[mask], nrm[mask], ao[mask], span, ranges[id(patch.spec)],
                                     dents[id(patch.spec)], texel)
    # carry colour out into the gaps between islands so mip-mapping never shows the background
    filled = used.copy()
    for _ in range(6):
        a, k = np.pad(img * filled[..., None], ((1, 1), (1, 1), (0, 0))), np.pad(filled.astype(np.float32), 1)
        sa = sum(a[1 + dy:1 + dy + size, 1 + dx:1 + dx + size] for dy in (-1, 0, 1) for dx in (-1, 0, 1))
        sk = sum(k[1 + dy:1 + dy + size, 1 + dx:1 + dx + size] for dy in (-1, 0, 1) for dx in (-1, 0, 1))
        grow = (~filled) & (sk > 0)
        img[grow] = (sa / np.maximum(sk, 1e-9)[..., None])[grow]
        filled |= grow
    img[~filled] = img[filled].mean(axis=0)
    rgba = np.ones((size, size, 4), np.float32)
    rgba[..., :3] = np.clip(img, 0, 1)
    label = name or os.path.splitext(os.path.basename(path))[0]
    old = bpy.data.images.get(os.path.basename(path))
    if old:
        bpy.data.images.remove(old)
    image = bpy.data.images.new(os.path.basename(path), size, size, alpha=False)
    image.pixels.foreach_set(rgba.ravel())
    os.makedirs(os.path.dirname(path), exist_ok=True)
    image.filepath_raw = path
    image.file_format = "PNG"
    image.save()
    material = kit.atlas_material(f"JamNova_{label}", image)
    for ob in objects:
        ob.data.materials.clear()
        ob.data.materials.append(material)
    return image, material
