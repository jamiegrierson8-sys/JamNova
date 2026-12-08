"""JamNova bake: a light mesh from a dense one, UVs, and textures of the asset's own.

The kit colours an asset from a shared gradient atlas, which stays available. A hero asset may
instead carry its own maps: a normal map holding detail the mesh is too light to model, baked
shading, a painted colour texture, a glow mask. This module is that route, end to end.

    reduce, requad, wrap    a light mesh from a dense one: collapse it, rebuild it in quads, or
                            snap a mesh I designed onto it (retopology by design)
    deviation               how far the light mesh strays from the dense one
    unwrap, uv_report       UVs cut by angle or along seams I choose, and how good they are
    bake                    normal, occlusion, curvature, colour and glow, dense to light (or a
                            mesh onto itself)
    shading_error           how far the light mesh's shading is from the dense form, with its
                            normal map and without: how much work the map is doing
    Canvas                  paint a texture knowing where on the surface every texel lies, which
                            named region it belongs to, and what was baked there
    material                a material carrying the maps, for the viewport and for export
    merge, unwrap_together  several static parts as one mesh; several parts sharing one texture
    export_glb, glb_report  a GLB with maps and tangents in it; what a GLB actually contains

Everything that needs a modifier applied or a Blender operator run (reduce, unwrap, bake,
QuadriFlow, join, export) happens in a scene of its own (jamnova_workshop), so the scene,
selection and render settings in front of the user are not touched. Normal maps are
tangent-space, OpenGL convention, which is what Roblox expects.
Tests: pipeline/blender/tests/test_bake.py.
"""
import json
import math
import os
import struct
import warnings

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from jamnova_workshop import Workshop

TAG_LAYER = "jn_tag"          # the face attribute a jamnova_surface.Surface leaves on its meshes
MAPS = ("normal", "ao", "curvature", "colour", "glow")
DATA_MAPS = ("normal", "ao", "curvature")      # numbers, not colours: stored without a colour space
_SOURCE = "_jn_source"                          # which object a face came from, while parts are joined


# ---------------------------------------------------------------------- objects and copies
def _collection(name):
    if name is None:
        return bpy.context.scene.collection
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    return col


def _place(ob, name, collection):
    """Name an object and put it in a collection, replacing one of the same name there."""
    col = _collection(collection)
    old = col.objects.get(name)
    if old is not None and old is not ob:
        data = old.data
        bpy.data.objects.remove(old, do_unlink=True)
        if data is not None and data.users == 0:
            bpy.data.meshes.remove(data)
    ob.name = name
    ob.data.name = name
    if ob.name not in col.objects:
        col.objects.link(ob)
    return ob


def _duplicate(source, name):
    """A separate copy of an object with its modifiers applied, at the same place, in no
    collection yet."""
    with Workshop(source) as shop:
        mesh = shop.evaluated(source)
    ob = bpy.data.objects.new(name, mesh)
    ob.matrix_world = source.matrix_world.copy()
    return ob


def _copy(source, name, collection):
    return _place(_duplicate(source, name), name, collection)


def _with_modifier(ob, setup):
    """Apply one modifier to an object's mesh."""
    setup(ob)
    with Workshop(ob) as shop:
        mesh = shop.evaluated(ob)
    ob.modifiers.clear()
    old = ob.data
    name = old.name
    ob.data = mesh
    if old.users == 0:
        bpy.data.meshes.remove(old)
    mesh.name = name
    return ob


def triangles(ob):
    """Triangles as an engine will count them (read from the mesh, never estimated)."""
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def _smooth(ob):
    for polygon in ob.data.polygons:
        polygon.use_smooth = True


# ---------------------------------------------------------------------- dense to light
def reduce(source, triangles_wanted, name=None, collection=None, flats=None, symmetry=None):
    """A lighter copy made by collapsing edges until about `triangles_wanted` remain. The
    silhouette is kept as well as the count allows; the surface detail lost is what `bake`
    puts back as a normal map. `flats` (degrees) first merges faces lying within that angle of
    each other, which keeps designed flats clean. `symmetry` ("X", "Y" or "Z") keeps the two
    halves alike."""
    ob = _copy(source, name or f"{source.name}_low", collection)
    if flats:
        def planar(o):
            mod = o.modifiers.new("flats", "DECIMATE")
            mod.decimate_type = "DISSOLVE"
            mod.angle_limit = math.radians(flats)
        _with_modifier(ob, planar)
    now = triangles(ob)
    if now > triangles_wanted:
        def collapse(o):
            mod = o.modifiers.new("collapse", "DECIMATE")
            mod.decimate_type = "COLLAPSE"
            mod.ratio = triangles_wanted / now
            mod.use_collapse_triangulate = True
            if symmetry:
                mod.use_symmetry = True
                mod.symmetry_axis = symmetry.upper()
        _with_modifier(ob, collapse)
    _smooth(ob)
    return ob


def requad(source, faces, name=None, collection=None, symmetry=False):
    """A new mesh of evenly sized quads over the same form (QuadriFlow): cleaner to unwrap and
    to deform than a collapsed mesh, at the cost of following sharp features less closely."""
    ob = _copy(source, name or f"{source.name}_quads", collection)
    # QuadriFlow refuses a mesh with any edge shorter than a ten-thousandth of a stud, and a
    # fused skin can have a few; they are merged first.
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=max(max(ob.dimensions) * 2e-4, 2e-4))
    bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges[:])
    bm.to_mesh(ob.data)
    bm.free()
    before = len(ob.data.polygons)
    with Workshop(ob) as shop:
        result = shop.run(lambda: bpy.ops.object.quadriflow_remesh(mode="FACES", target_faces=faces,
                                                                   use_mesh_symmetry=symmetry, smooth_normals=True), ob)
    if "FINISHED" not in result or len(ob.data.polygons) == before:
        data = ob.data
        bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.meshes.remove(data)
        raise RuntimeError("QuadriFlow refused the mesh: it must be one closed skin facing outwards, with no "
                           "edge shared by more than two faces")
    _smooth(ob)
    return ob


def wrap(cage, target, name=None, collection=None, offset=0.0, method="nearest"):
    """Retopology by design: a light mesh I modelled (an object, or a Surface) snapped onto a
    dense form. Each point goes to the nearest place on the form ("nearest") or travels along
    its own normal until it meets it ("project"). The topology is mine; the shape is the
    form's."""
    if hasattr(cage, "bm"):                                   # a jamnova_surface.Surface
        ob = cage.object(name or "wrapped", collection=collection, weighted=False)
    else:
        ob = _copy(cage, name or f"{cage.name}_wrapped", collection)

    def snap(o):
        mod = o.modifiers.new("wrap", "SHRINKWRAP")
        mod.target = target
        mod.offset = offset
        if method == "project":
            mod.wrap_method = "PROJECT"
            mod.use_negative_direction = True
            mod.use_positive_direction = True
        elif method == "nearest":
            mod.wrap_method = "NEAREST_SURFACEPOINT"
        else:
            raise ValueError('method is "nearest" or "project"')
    _with_modifier(ob, snap)
    _smooth(ob)
    return ob


def _world(ob):
    matrix = ob.matrix_world
    return [matrix @ v.co for v in ob.data.vertices]


def _tree(ob):
    return BVHTree.FromPolygons(_world(ob), [tuple(p.vertices) for p in ob.data.polygons])


def deviation(low, high, samples=4000):
    """How far the light mesh strays from the dense one, in studs. `outside` and `inside` are
    the largest distances found each way (dense form to light surface, light points to dense
    surface); `mean` is the typical gap. Judge them against the size of the asset."""
    low_tree, high_tree = _tree(low), _tree(high)
    points = _world(high)
    step = max(len(points) // samples, 1)
    to_low = [low_tree.find_nearest(p)[3] for p in points[::step]]
    to_high = [high_tree.find_nearest(p)[3] for p in _world(low)]
    return {"outside": max(to_low), "inside": max(to_high), "mean": sum(to_low) / len(to_low)}


# ---------------------------------------------------------------------- UVs
def _uv(mesh):
    layer = mesh.uv_layers.active
    if layer is None:
        raise ValueError(f"{mesh.name} has no UVs; unwrap it first")
    uv = np.empty(len(mesh.loops) * 2, dtype=np.float32)
    layer.uv.foreach_get("vector", uv)
    return uv.reshape(-1, 2).astype(np.float64)


def _loop_triangles(mesh):
    mesh.calc_loop_triangles()
    n = len(mesh.loop_triangles)
    loops = np.empty(n * 3, dtype=np.int32)
    verts = np.empty(n * 3, dtype=np.int32)
    polys = np.empty(n, dtype=np.int32)
    mesh.loop_triangles.foreach_get("loops", loops)
    mesh.loop_triangles.foreach_get("vertices", verts)
    mesh.loop_triangles.foreach_get("polygon_index", polys)
    return loops.reshape(-1, 3), verts.reshape(-1, 3), polys


def _positions(mesh):
    co = np.empty(len(mesh.vertices) * 3, dtype=np.float32)
    mesh.vertices.foreach_get("co", co)
    return co.reshape(-1, 3).astype(np.float64)


def unwrap(ob, method="angle", angle=66.0, margin=0.01, seams=None):
    """Give an object UVs. Returns `uv_report(ob)`. Seams that do not let the surface lie flat
    are an error (Blender itself only prints a warning and leaves broken UVs).

    "angle"   cut wherever faces turn more than `angle` degrees and lay each piece flat. Needs
              no decisions and never fails: right for hard-surface, acceptable for anything.
    "seams"   cut along the seams I choose, then unfold each piece with the least stretch:
              fewer, larger pieces, with the cuts where they will not be seen. `seams` is
              "sharp" (the mesh's hard edges), "names" (the borders between named regions of a
              Surface), a list of edge indices, or a test given (middle, direction, edge) for
              each edge, the first two in the object's own space.
    `margin` is the gap left between pieces, as a share of the texture.
    """
    mesh = ob.data
    if method == "seams":
        chosen = _seams(mesh, seams)
        for edge in mesh.edges:
            edge.use_seam = edge.index in chosen
    elif method != "angle":
        raise ValueError('method is "angle" or "seams"')

    def operate():
        if method == "angle":
            bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=margin,
                                     area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
        else:
            methods = {i.identifier for i in bpy.ops.uv.unwrap.get_rna_type().properties["method"].enum_items}
            bpy.ops.uv.unwrap(method="MINIMUM_STRETCH" if "MINIMUM_STRETCH" in methods else "ANGLE_BASED",
                              margin=margin)

    with Workshop(ob) as shop:
        shop.run(operate, ob, edit=True)
    report = uv_report(ob)
    if method == "seams":
        pieces = _pieces(mesh)
        if report["islands"] != pieces or report["collapsed"] > 1e-6:
            raise RuntimeError(
                f"{ob.name} did not unfold along these seams: they cut it into {pieces} piece(s) and the UVs came out "
                f"as {report['islands']}, with {report['collapsed']:.0%} of the surface given no room. Every piece must "
                "be able to lie flat: a closed form needs a cut that opens it, a tube a cut along its length")
    return report


def _pieces(mesh):
    """How many pieces the mesh's seams cut its surface into."""
    bm = bmesh.new()
    bm.from_mesh(mesh)
    parent = list(range(len(bm.faces)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for edge in bm.edges:
        if not edge.seam and len(edge.link_faces) == 2:
            parent[root(edge.link_faces[0].index)] = root(edge.link_faces[1].index)
    count = len({root(i) for i in range(len(parent))})
    bm.free()
    return count


def _seams(mesh, seams):
    if seams is None:
        raise ValueError('method "seams" needs seams: "sharp", "names", edge indices or a test')
    if seams == "sharp":
        return {e.index for e in mesh.edges if e.use_edge_sharp}
    if seams == "names":
        attribute = mesh.attributes.get(TAG_LAYER)
        if attribute is None:
            raise ValueError("this mesh has no named regions (it was not made from a Surface)")
        tags = np.empty(len(mesh.polygons), dtype=np.int32)
        attribute.data.foreach_get("value", tags)
        bm = bmesh.new()
        bm.from_mesh(mesh)
        out = {e.index for e in bm.edges
               if len(e.link_faces) == 2 and tags[e.link_faces[0].index] != tags[e.link_faces[1].index]}
        bm.free()
        return out
    if callable(seams):
        out = set()
        for e in mesh.edges:
            a, b = mesh.vertices[e.vertices[0]].co, mesh.vertices[e.vertices[1]].co
            direction = b - a
            if seams((a + b) / 2, direction.normalized() if direction.length > 1e-12 else direction, e):
                out.add(e.index)
        return out
    return set(int(i) for i in seams)


class _Raster:
    """Which triangle covers each texel, and where in it the texel's centre lies."""

    def __init__(self, mesh, size):
        self.size = size
        self.uv = _uv(mesh)
        self.loops, self.verts, self.polys = _loop_triangles(mesh)
        self.tri = np.full((size, size), -1, dtype=np.int32)
        self.bary = np.zeros((size, size, 3), dtype=np.float32)
        self.count = np.zeros((size, size), dtype=np.uint8)
        corners = self.uv[self.loops] * size                         # (triangles, 3, 2) in texels
        for t in range(len(corners)):
            (x0, y0), (x1, y1), (x2, y2) = corners[t]
            area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
            if abs(area) < 1e-9:
                continue
            lo_x, hi_x = max(int(math.floor(min(x0, x1, x2))), 0), min(int(math.ceil(max(x0, x1, x2))), size)
            lo_y, hi_y = max(int(math.floor(min(y0, y1, y2))), 0), min(int(math.ceil(max(y0, y1, y2))), size)
            if lo_x >= hi_x or lo_y >= hi_y:
                continue
            px = np.arange(lo_x, hi_x) + 0.5
            py = (np.arange(lo_y, hi_y) + 0.5)[:, None]
            w0 = ((x1 - px) * (y2 - py) - (x2 - px) * (y1 - py)) / area
            w1 = ((x2 - px) * (y0 - py) - (x0 - px) * (y2 - py)) / area
            w2 = 1.0 - w0 - w1
            inside = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
            if not inside.any():
                continue
            ys, xs = np.nonzero(inside)
            gy, gx = ys + lo_y, xs + lo_x
            self.tri[gy, gx] = t
            self.bary[gy, gx, 0], self.bary[gy, gx, 1], self.bary[gy, gx, 2] = w0[ys, xs], w1[ys, xs], w2[ys, xs]
            self.count[gy, gx] += 1
        self.mask = self.tri >= 0


def _islands(mesh, uv):
    """How many separate pieces the UVs form."""
    parent = list(range(len(mesh.polygons)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    seen = {}
    for polygon in mesh.polygons:
        loops = list(polygon.loop_indices)
        for a, b in zip(loops, loops[1:] + loops[:1]):
            va, vb = mesh.loops[a].vertex_index, mesh.loops[b].vertex_index
            ua, ub = tuple(np.round(uv[a], 5)), tuple(np.round(uv[b], 5))
            key = (va, vb, ua, ub) if va < vb else (vb, va, ub, ua)
            if key in seen:
                parent[root(polygon.index)] = root(seen[key])
            else:
                seen[key] = polygon.index
    return len({root(i) for i in range(len(parent))})


def uv_report(ob, size=256):
    """How good an object's UVs are.

    islands    separate pieces
    coverage   share of the texture actually used (the rest is wasted)
    overlap    share of the used texture claimed by more than one face (must be about 0 for a
               baked or painted texture)
    inside     every UV lies within the texture
    collapsed  share of the surface given no room in the texture at all (must be 0: nothing
               can be baked or painted there)
    stretch    how uneven the texture's density is across the surface: the densest tenth of
               the surface against the sparsest tenth (1 is perfectly even)
    density    texels per stud at a texture of 1024
    """
    mesh = ob.data
    raster = _Raster(mesh, size)
    uv, co = raster.uv, _positions(mesh)
    used = int(raster.mask.sum())
    a, b, c = (uv[raster.loops[:, k]] for k in range(3))
    uv_area = 0.5 * np.abs((b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1]))
    p, q, r = (co[raster.verts[:, k]] for k in range(3))
    area = 0.5 * np.linalg.norm(np.cross(q - p, r - p), axis=1)
    real = area > 1e-12
    density = np.sqrt(uv_area[real] / area[real])
    order = np.argsort(density)
    weight = np.cumsum(area[real][order]) / area[real].sum()
    last = len(order) - 1
    sparse = density[order][min(int(np.searchsorted(weight, 0.1)), last)]
    dense = density[order][min(int(np.searchsorted(weight, 0.9)), last)]
    return {
        "islands": _islands(mesh, uv),
        "coverage": used / float(size * size),
        "overlap": float((raster.count > 1).sum()) / max(used, 1),
        "inside": bool(uv.min() >= -1e-6 and uv.max() <= 1.0 + 1e-6),
        "collapsed": float(area[real][uv_area[real] < 1e-10].sum() / area[real].sum()),
        "stretch": float(dense / max(sparse, 1e-12)),
        "density": float(np.sqrt(uv_area[real].sum() / area[real].sum()) * 1024),
    }


# ---------------------------------------------------------------------- images
def _nodes(material):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if material.node_tree is None or not material.use_nodes:
            material.use_nodes = True
    return material.node_tree


def _new_image(name, size, data):
    old = bpy.data.images.get(name)
    if old is not None:
        bpy.data.images.remove(old)
    image = bpy.data.images.new(name, size, size, alpha=False, float_buffer=False)
    image.colorspace_settings.name = "Non-Color" if data else "sRGB"
    return image


def pixels(image):
    """An image as an array (height, width, 4), row 0 at the bottom as UVs run."""
    w, h = image.size
    out = np.empty(w * h * 4, dtype=np.float32)
    image.pixels.foreach_get(out)
    return out.reshape(h, w, 4)


def save(image, path):
    """Write an image as a PNG."""
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    image.filepath_raw = path
    image.file_format = "PNG"
    image.save()
    return path


def to_linear(c):
    c = np.asarray(c, dtype=np.float64)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def to_srgb(c):
    c = np.clip(np.asarray(c, dtype=np.float64), 0.0, None)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def rgb(colour):
    """A colour as three numbers 0..1, from "#rrggbb" or a triple."""
    if isinstance(colour, str):
        colour = colour.lstrip("#")
        return np.array([int(colour[i:i + 2], 16) / 255.0 for i in (0, 2, 4)])
    return np.array(colour[:3], dtype=np.float64)


def ramp(t, stops):
    """Colours along a ramp: `t` is an array 0..1, `stops` [(position, colour), ...] in order."""
    t = np.clip(np.asarray(t, dtype=np.float64), 0.0, 1.0)
    positions = np.array([s[0] for s in stops], dtype=np.float64)
    colours = np.array([rgb(s[1]) for s in stops])
    return np.stack([np.interp(t, positions, colours[:, k]) for k in range(3)], axis=-1)


def shade(colour, light):
    """A colour darkened by a baked shading map (occlusion, say), done in linear light so the
    hue does not shift. `colour` is (h, w, 3) as painted; `light` is (h, w), 1 for fully lit."""
    return to_srgb(to_linear(colour) * np.asarray(light, dtype=np.float64)[..., None])


# ---------------------------------------------------------------------- baking
def _pointiness_material():
    """Emission that is 0.5 on flat surface, lighter on edges that stick out, darker in hollows."""
    mat = bpy.data.materials.new("_jn_curvature")
    tree = _nodes(mat)
    tree.nodes.clear()
    geometry = tree.nodes.new("ShaderNodeNewGeometry")
    contrast = tree.nodes.new("ShaderNodeMath")
    contrast.operation = "MULTIPLY_ADD"                      # (pointiness - 0.5) * gain + 0.5
    contrast.inputs[1].default_value = 6.0
    contrast.inputs[2].default_value = -2.5
    contrast.use_clamp = True
    emission = tree.nodes.new("ShaderNodeEmission")
    output = tree.nodes.new("ShaderNodeOutputMaterial")
    tree.links.new(geometry.outputs["Pointiness"], contrast.inputs[0])
    tree.links.new(contrast.outputs[0], emission.inputs["Color"])
    tree.links.new(emission.outputs[0], output.inputs["Surface"])
    return mat


def bake(low, high=None, size=1024, maps=("normal", "ao"), reach=None, samples=48, margin=None, folder=None, name=None,
         ao_distance=None):
    """Bake maps onto `low`'s UVs, from the dense form `high`, or from `low` itself when
    `high` is None (occlusion and curvature for a mesh that has no dense version).

    normal     the dense form's surface direction, as a tangent-space normal map
    ao         occlusion: 1 in the open, darker in hollows and where parts meet. It looks half
               the asset's size away unless `ao_distance` says otherwise
    curvature  0.5 on flat surface, lighter on edges that stick out, darker in creases: what
               hand-painted edge highlights and grime are painted from
    colour     the dense form's own base colour
    glow       the dense form's emission

    `reach` is how far from the light surface the dense one may lie, in studs (default: a
    fiftieth of the largest dimension). Too small and details are missed (they bake as flat);
    too large and thin parts pick up their own far side. Returns {map: image}; with `folder`
    each is also written there as <name>_<map>.png.
    """
    unknown = [m for m in maps if m not in MAPS]
    if unknown:
        raise ValueError(f"unknown maps {unknown}; choose from {MAPS}")
    if low.data.uv_layers.active is None:
        raise ValueError(f"{low.name} has no UVs; unwrap it first")
    if high is None and ("colour" in maps or "glow" in maps):
        raise ValueError("colour and glow are baked from a dense form; paint them with Canvas otherwise")
    source = high if high is not None else low
    extent = max(low.dimensions) or 1.0
    reach = float(reach) if reach is not None else extent / 50.0
    name = name or low.name
    images = {m: _new_image(f"{name}_{m}", size, m in DATA_MAPS) for m in maps}

    kept_low = [slot.material for slot in low.material_slots]
    kept_source = [slot.material for slot in source.material_slots]
    target = bpy.data.materials.new("_jn_bake_target")
    tree = _nodes(target)
    node = tree.nodes.new("ShaderNodeTexImage")
    tree.nodes.active = node
    curvature = _pointiness_material() if "curvature" in maps else None
    world = bpy.data.worlds.new("_jn_bake_world")
    world.light_settings.distance = extent * 0.5 if ao_distance is None else ao_distance

    def materials(ob, wanted):
        ob.data.materials.clear()
        for m in wanted:
            ob.data.materials.append(m)

    try:
        with Workshop(low, source) as shop:
            scene = shop.scene
            scene.render.engine = "CYCLES"
            scene.cycles.device = "CPU"
            scene.cycles.samples = samples
            scene.world = world
            selected = [low] if high is None else [high, low]
            common = dict(use_selected_to_active=high is not None, cage_extrusion=reach, max_ray_distance=reach * 2.5,
                          margin=margin if margin is not None else max(size // 64, 2), margin_type="EXTEND",
                          target="IMAGE_TEXTURES", use_clear=True, save_mode="INTERNAL")
            for kind in maps:
                node.image = images[kind]
                if kind == "curvature":
                    materials(source, [curvature])
                    if high is None:
                        tree_c = curvature.node_tree                    # the mesh bakes onto itself:
                        extra = tree_c.nodes.new("ShaderNodeTexImage")   # its own material must hold the image
                        extra.image = images[kind]
                        tree_c.nodes.active = extra
                    else:
                        materials(low, [target])
                    shop.run(lambda: bpy.ops.object.bake(type="EMIT", **common), low, selected)
                    materials(source, kept_source)
                    continue
                materials(low, [target])
                if high is not None:
                    materials(high, kept_source)
                if kind == "normal":
                    shop.run(lambda: bpy.ops.object.bake(type="NORMAL", normal_space="TANGENT", **common), low, selected)
                elif kind == "ao":
                    shop.run(lambda: bpy.ops.object.bake(type="AO", **common), low, selected)
                elif kind == "colour":
                    shop.run(lambda: bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"}, **common), low, selected)
                elif kind == "glow":
                    shop.run(lambda: bpy.ops.object.bake(type="EMIT", **common), low, selected)
    finally:
        materials(low, kept_low)
        if source is not low:
            materials(source, kept_source)
        bpy.data.materials.remove(target)
        if curvature is not None:
            bpy.data.materials.remove(curvature)
        bpy.data.worlds.remove(world)
    for kind, image in images.items():
        image.pack()
        if folder:
            save(image, os.path.join(folder, f"{name}_{kind}.png"))
    return images


# ---------------------------------------------------------------------- painting
class Canvas:
    """The texels of an unwrapped object, each knowing where on the surface it lies. A texture
    is painted by computing colours from those facts with ordinary array arithmetic.

        position   (h, w, 3) where the texel lies, in the object's own space
        normal     (h, w, 3) which way the surface faces there
        mask       (h, w) True where a face covers the texel
        region(n)  (h, w) True on the faces named `n` (names given with Surface.tag)
        read(img)  a baked image as an array, to paint from (occlusion, curvature)
        surface_normal(img)  the direction a baked normal map gives the surface at each texel
        image(...) the painted array as a Blender image, its edges bled outwards so that no
                   seam shows where the mesh samples between texels

    Row 0 is the bottom of the texture, as UVs run.
    """

    def __init__(self, ob, size=1024):
        self.ob, self.size = ob, size
        mesh = ob.data
        r = self._raster = _Raster(mesh, size)
        self.mask = r.mask
        tri = np.where(r.mask, r.tri, 0)
        co = _positions(mesh).astype(np.float32)
        corners = co[r.verts[tri]]                                       # (h, w, 3 corners, 3)
        self.position = (corners * r.bary[..., None]).sum(axis=2)
        normals = np.empty(len(mesh.loops) * 3, dtype=np.float32)
        mesh.corner_normals.foreach_get("vector", normals)
        normals = normals.reshape(-1, 3)[r.loops[tri]]
        n = (normals * r.bary[..., None]).sum(axis=2)
        self.normal = n / np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-12)
        attribute = mesh.attributes.get(TAG_LAYER)
        if attribute is not None:
            tags = np.empty(len(mesh.polygons), dtype=np.int32)
            attribute.data.foreach_get("value", tags)
            self.tag = np.where(r.mask, tags[r.polys[tri]], 0)
        else:
            self.tag = np.zeros((size, size), dtype=np.int32)
        names = ob.get("jn_tags")
        self.names = dict(names.to_dict()) if names is not None else {}
        for field in (self.position, self.normal):
            field[~self.mask] = 0.0

    def region(self, name):
        if name not in self.names:
            raise KeyError(f"no region named {name!r}; this object has {sorted(self.names)}")
        return self.mask & (self.tag == int(self.names[name]))

    def read(self, image):
        if tuple(image.size) != (self.size, self.size):
            raise ValueError(f"{image.name} is {tuple(image.size)}, the canvas is {self.size} square")
        return pixels(image).astype(np.float64)

    def surface_normal(self, normal_map):
        """The surface direction a tangent-space normal map describes at every texel, in the
        object's own space: what a renderer will light. Used to paint light onto baked detail,
        and to check a bake against the dense form it came from."""
        mesh = self.ob.data
        mesh.calc_tangents()
        count = len(mesh.loops)
        tangent = np.empty(count * 3, dtype=np.float32)
        normal = np.empty(count * 3, dtype=np.float32)
        sign = np.empty(count, dtype=np.float32)
        mesh.loops.foreach_get("tangent", tangent)
        mesh.loops.foreach_get("normal", normal)
        mesh.loops.foreach_get("bitangent_sign", sign)
        mesh.free_tangents()
        r = self._raster
        loops = r.loops[np.where(r.mask, r.tri, 0)]                       # (h, w, 3 corners)
        weights = r.bary[..., None]
        t = (tangent.reshape(-1, 3)[loops] * weights).sum(axis=2)
        n = (normal.reshape(-1, 3)[loops] * weights).sum(axis=2)
        b = np.cross(n, t) * sign[loops[..., 0]][..., None]
        m = self.read(normal_map)[..., :3] * 2.0 - 1.0
        out = t * m[..., 0:1] + b * m[..., 1:2] + n * m[..., 2:3]
        out /= np.maximum(np.linalg.norm(out, axis=2, keepdims=True), 1e-12)
        out[~self.mask] = 0.0
        return out

    def blank(self, colour="#808080"):
        """An array to paint on, filled with one colour."""
        out = np.empty((self.size, self.size, 3), dtype=np.float64)
        out[:] = rgb(colour)
        return out

    def bleed(self, array, steps=16):
        """Spread what is painted outwards over the empty texels round each piece."""
        out = np.array(array, dtype=np.float64, copy=True)
        if out.ndim == 2:
            out = out[..., None]
        known = self.mask.copy()
        for _ in range(steps):
            if known.all():
                break
            total = np.zeros_like(out)
            weight = np.zeros(known.shape, dtype=np.float64)
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                shifted = np.roll(known, (dy, dx), axis=(0, 1))
                total += np.roll(out, (dy, dx), axis=(0, 1)) * shifted[..., None]
                weight += shifted
            fill = (~known) & (weight > 0)
            out[fill] = total[fill] / weight[fill][:, None]
            known = known | fill
        return out if np.ndim(array) == 3 else out[..., 0]

    def image(self, name, array, data=False, bleed=16):
        """A Blender image from a painted array: (h, w, 3) colours 0..1 as they should look, or
        (h, w) for a mask. `data=True` for numbers rather than colours (a roughness map)."""
        array = np.asarray(array, dtype=np.float64)
        if array.ndim == 2:
            array = np.repeat(array[..., None], 3, axis=2)
        out = np.ones((self.size, self.size, 4), dtype=np.float32)
        out[..., :3] = np.clip(self.bleed(array[..., :3], bleed), 0.0, 1.0)
        image = _new_image(name, self.size, data)
        image.pixels.foreach_set(out.ravel())
        image.pack()
        return image


def shading_error(low, high, normal_map=None, size=256, samples=3000):
    """How far the light mesh's shading is from the dense form's true surface direction, in
    degrees: {"mean", "p95"}. With `normal_map`, what the map shows (decoded with the mesh's
    own tangents); without, the light mesh's own shading.

    The two together say how much work a map is doing. Where the mesh's own shading is already
    close, the map only adds fine detail. Where it is far, the map is correcting the mesh, and
    the result then depends on the renderer building its tangents exactly as the bake did."""
    canvas = Canvas(low, size)
    clear = canvas.mask.copy()                                      # keep off the edges of UV pieces
    for _ in range(3):
        clear &= np.roll(clear, 1, 0) & np.roll(clear, -1, 0) & np.roll(clear, 1, 1) & np.roll(clear, -1, 1)
    ys, xs = np.nonzero(clear)
    if not len(ys):
        raise ValueError(f"{low.name}: its UV pieces are too small to sample at {size} pixels; pass a larger size")
    pick = np.linspace(0, len(ys) - 1, min(len(ys), samples)).astype(int)
    ys, xs = ys[pick], xs[pick]
    to_low = low.matrix_world.inverted() @ high.matrix_world          # the canvas is in `low`'s own space
    tree = BVHTree.FromPolygons([to_low @ v.co for v in high.data.vertices], [tuple(p.vertices) for p in high.data.polygons])
    truth = np.array([tree.find_nearest(Vector(canvas.position[y, x].tolist()))[1] for y, x in zip(ys, xs)])
    shown = canvas.surface_normal(normal_map) if normal_map is not None else canvas.normal
    angles = np.degrees(np.arccos(np.clip((shown[ys, xs] * truth).sum(axis=1), -1.0, 1.0)))
    return {"mean": float(angles.mean()), "p95": float(np.percentile(angles, 95))}


# ---------------------------------------------------------------------- material, merge, export
def material(name, colour=None, normal=None, glow=None, glow_strength=1.0, roughness=0.6, metallic=0.0,
             base="#808080"):
    """A material carrying an asset's own maps (any may be left out). `colour`, `normal` and
    `glow` are images; `glow` is black where nothing glows."""
    old = bpy.data.materials.get(name)
    if old is not None:
        bpy.data.materials.remove(old)
    mat = bpy.data.materials.new(name)
    tree = _nodes(mat)
    tree.nodes.clear()
    shader = tree.nodes.new("ShaderNodeBsdfPrincipled")
    output = tree.nodes.new("ShaderNodeOutputMaterial")
    tree.links.new(shader.outputs["BSDF"], output.inputs["Surface"])
    shader.inputs["Base Color"].default_value = (*to_linear(rgb(base)), 1.0)
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Metallic"].default_value = metallic

    def texture(image, x):
        node = tree.nodes.new("ShaderNodeTexImage")
        node.image = image
        node.location = (x, 0)
        return node

    if colour is not None:
        tree.links.new(texture(colour, -600).outputs["Color"], shader.inputs["Base Color"])
    if normal is not None:
        bump = tree.nodes.new("ShaderNodeNormalMap")
        tree.links.new(texture(normal, -900).outputs["Color"], bump.inputs["Color"])
        tree.links.new(bump.outputs["Normal"], shader.inputs["Normal"])
    if glow is not None:
        tree.links.new(texture(glow, -1200).outputs["Color"], shader.inputs["Emission Color"])
        shader.inputs["Emission Strength"].default_value = glow_strength
    return mat


def assign(ob, mat):
    """Make a material an object's only one."""
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    return ob


def merge(objects, name, collection=None):
    """Several static parts as one mesh: one draw call, and one texture if they were unwrapped
    together. The parts themselves are left as they are. Keep apart what moves, what is glass,
    and what Roblox must recolour or light on its own."""
    whole = _place(_join(objects, name), name, collection)
    whole.data.attributes.remove(whole.data.attributes[_SOURCE])
    return whole


def _join(objects, name):
    """Copies of several objects joined into one new object, in no collection yet. Each face
    remembers which object it came from, in the face attribute `_jn_source`."""
    copies = []
    for i, ob in enumerate(objects):
        copy = _duplicate(ob, f"_jn_join_{i}")
        source = copy.data.attributes.get(_SOURCE) or copy.data.attributes.new(_SOURCE, "INT", "FACE")
        source.data.foreach_set("value", np.full(len(copy.data.polygons), i, dtype=np.int32))
        copies.append(copy)
    whole, rest = copies[0], [(copy.name, copy.data) for copy in copies[1:]]
    with Workshop(*copies) as shop:
        shop.run(lambda: bpy.ops.object.join(), whole, copies)
    for joined, mesh in rest:                      # the operator removes the objects it joined in, not their meshes
        left = bpy.data.objects.get(joined)
        if left is not None:
            bpy.data.objects.remove(left, do_unlink=True)
        if mesh.users == 0:
            bpy.data.meshes.remove(mesh)
    whole.name = whole.data.name = name
    return whole


def unwrap_together(objects, **kw):
    """Unwrap several objects into one shared texture: they are joined, unwrapped as one, and
    the UVs handed back to each. Arguments as for `unwrap`. Returns the joint `uv_report`."""
    whole = _join(objects, "_jn_unwrap_together")
    report = unwrap(whole, **kw)
    mesh = whole.data
    uv = _uv(mesh).astype(np.float32)
    came_from = np.empty(len(mesh.polygons), dtype=np.int32)
    mesh.attributes[_SOURCE].data.foreach_get("value", came_from)
    starts = np.empty(len(mesh.polygons), dtype=np.int32)
    totals = np.empty(len(mesh.polygons), dtype=np.int32)
    mesh.polygons.foreach_get("loop_start", starts)
    mesh.polygons.foreach_get("loop_total", totals)
    for i, ob in enumerate(objects):
        target = ob.data
        if target.uv_layers.active is None:
            target.uv_layers.new(name="UVMap")
        mine = np.nonzero(came_from == i)[0]                      # this object's faces, in their own order
        loops = np.concatenate([np.arange(starts[p], starts[p] + totals[p]) for p in mine])
        if len(loops) != len(target.loops):
            raise RuntimeError(f"{ob.name}: its faces did not survive joining intact")
        target.uv_layers.active.uv.foreach_set("vector", uv[loops].ravel())
    bpy.data.objects.remove(whole, do_unlink=True)
    bpy.data.meshes.remove(mesh)
    return report


def export_glb(objects, path, tangents=True):
    """Write objects as one GLB with their materials, maps and (by default) tangents. Exactly
    the objects given are written, whatever is selected or hidden in the scene. Two things
    that would otherwise go wrong quietly are errors, and leave no file: a part that did not
    reach it, and a normal map on a mesh that got no tangents."""
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    objects = list(objects)
    with Workshop(*objects) as shop:
        shop.show(lambda: bpy.ops.export_scene.gltf(
            filepath=path, export_format="GLB", use_active_scene=True, use_selection=False, export_apply=True,
            export_yup=True, export_animations=False, export_tangents=tangents, export_materials="EXPORT"))
    written = glb_report(path)
    problem = None
    missing = sorted({o.name for o in objects if o.type == "MESH"} - set(written["nodes"]))
    mapped = {i for i, m in enumerate(written["materials"]) if m["normal"]}
    bare = sorted({m["name"] for m in written["meshes"] if m["material"] in mapped and "TANGENT" not in m["attributes"]})
    if missing:
        problem = (f"{missing} not written. A part is left out when its parent is not exported with it: export the "
                   "parent too, or clear the parent")
    elif tangents and bare:
        problem = f"{bare} carry a normal map but got no tangents: the mesh needs UVs and faces of three or four sides"
    if problem:
        os.remove(path)
        raise RuntimeError(f"{path}: {problem}")
    return path


def glb_report(path):
    """What a GLB actually contains: the objects in it (`nodes`), for each mesh its triangles
    and vertex data, for each material which maps it carries, and the size of every image."""
    data = open(path, "rb").read()
    magic, _, length = struct.unpack_from("<4sII", data, 0)
    if magic != b"glTF":
        raise ValueError(f"{path} is not a GLB")
    offset, chunks = 12, {}
    while offset < length:
        size, kind = struct.unpack_from("<I4s", data, offset)
        chunks[kind] = data[offset + 8: offset + 8 + size]
        offset += 8 + size
    gltf, binary = json.loads(chunks[b"JSON"]), chunks.get(b"BIN\x00", b"")
    meshes = []
    for mesh in gltf.get("meshes", []):
        for primitive in mesh["primitives"]:
            count = gltf["accessors"][primitive["indices"]]["count"] if "indices" in primitive else \
                gltf["accessors"][primitive["attributes"]["POSITION"]]["count"]
            meshes.append({"name": mesh.get("name"), "triangles": count // 3,
                           "attributes": sorted(primitive["attributes"]), "material": primitive.get("material")})
    materials = []
    for mat in gltf.get("materials", []):
        pbr = mat.get("pbrMetallicRoughness", {})
        materials.append({"name": mat.get("name"), "colour": "baseColorTexture" in pbr, "normal": "normalTexture" in mat,
                          "glow": "emissiveTexture" in mat, "rough_metal": "metallicRoughnessTexture" in pbr})
    images = []
    for image in gltf.get("images", []):
        view = gltf["bufferViews"][image["bufferView"]]
        start = view.get("byteOffset", 0)
        blob = binary[start:start + view["byteLength"]]
        size = struct.unpack(">II", blob[16:24]) if blob[:8] == b"\x89PNG\r\n\x1a\n" else None
        images.append({"name": image.get("name"), "type": image.get("mimeType"), "size": size, "bytes": view["byteLength"]})
    nodes = [node.get("name") for node in gltf.get("nodes", []) if "mesh" in node]
    return {"nodes": nodes, "meshes": meshes, "materials": materials, "images": images, "bytes": len(data)}
