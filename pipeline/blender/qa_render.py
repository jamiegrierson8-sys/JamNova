"""JamNova QA contact sheet (headless Blender).

    blender -b --factory-startup --python qa_render.py -- --input asset.glb --out sheet.png
        [--reference ref.png] [--tile 512] [--neon-prefix Glow]

Renders the asset the way it will be judged in Roblox rather than the way it flatters it:
back faces hidden, one sun plus flat ambient, no bloom, Neon stood in for by unlit colour.

Sheet layout (4 x 2 tiles), also written to <out>.json:

    reference*   hero 3/4    front        right
    back 3/4     gameplay    silhouette   distance read

* the reference image if one is given, otherwise a low-angle view.
"gameplay" is the elevated camera a player normally has. "silhouette" is the hero view filled
black: the shape has to read with no colour at all. "distance read" is the gameplay view shrunk
to a sixth and blown back up: anything that vanishes or shimmers there is too small to model.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import tempfile

import bpy
import numpy as np
from mathutils import Vector

VIEWS = {  # direction from the asset towards the eye; the asset's front is -Y
    "hero": (0.75, -1.0, 0.35),
    "front": (0.0, -1.0, 0.12),
    "right": (1.0, 0.0, 0.12),
    "back": (-0.8, 1.0, 0.45),
    "gameplay": (0.5, -1.0, 0.9),
    "low": (0.6, -1.0, -0.3),
}
BACKDROP = (0.30, 0.31, 0.33)


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--reference", default="")
    ap.add_argument("--tile", type=int, default=512)
    ap.add_argument("--neon-prefix", default="Glow", help="parts with this name prefix render unlit, like Neon")
    return ap.parse_args(argv)


def log(msg):
    print(f"[qa_render] {msg}", flush=True)


def import_asset(path):
    ext = os.path.splitext(path)[1].lower()
    if ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=path)
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=path)
    elif ext == ".blend":
        with bpy.data.libraries.load(path) as (src, dst):
            dst.objects = list(src.objects)
        for ob in dst.objects:
            if ob is not None:
                bpy.context.scene.collection.objects.link(ob)
    else:
        raise SystemExit(f"unsupported input: {ext}")


def socket(node, identifier):
    return next((s for s in node.inputs if s.identifier == identifier), None)


def prepare_materials(meshes, neon_prefix):
    seen = set()
    for ob in meshes:
        for mat in ob.data.materials:
            if mat is None or mat.name in seen:
                continue
            seen.add(mat.name)
            mat.use_backface_culling = True
            tree = mat.node_tree
            bsdf = next((n for n in tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if tree else None
            if bsdf is None:
                continue
            alpha = socket(bsdf, "Alpha")
            spec = socket(bsdf, "Specular IOR Level")
            if alpha is not None and alpha.default_value < 0.999 and spec is not None:
                spec.default_value = 0.0  # no milky highlight over what is behind the glass
            neon = neon_prefix and (mat.name.startswith(neon_prefix) or ob.name.startswith(neon_prefix))
            if neon:
                colour = tuple(socket(bsdf, "Base Color").default_value)
                emission = tree.nodes.new("ShaderNodeEmission")
                emission.inputs[0].default_value = colour
                emission.inputs[1].default_value = 1.0
                out = next(n for n in tree.nodes if n.type == "OUTPUT_MATERIAL")
                tree.links.new(emission.outputs[0], out.inputs[0])


def set_world(colour, strength=1.0):
    scene = bpy.context.scene
    world = scene.world or bpy.data.worlds.new("qa_world")
    scene.world = world
    try:
        world.use_nodes = True
    except Exception:
        pass
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (*colour, 1.0)
    bg.inputs[1].default_value = strength


def pick_engine():
    scene = bpy.context.scene
    for engine in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT", "CYCLES"):
        try:
            scene.render.engine = engine
            if engine == "CYCLES":
                scene.cycles.samples = 24
            return engine
        except TypeError:
            continue
    raise SystemExit("no usable render engine")


def render(path, size):
    scene = bpy.context.scene
    scene.render.resolution_x = size
    scene.render.resolution_y = size
    scene.render.resolution_percentage = 100
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    if not os.path.exists(path):
        raise SystemExit(f"render produced no file: {path}")


def load_pixels(path):
    img = bpy.data.images.load(path)
    w, h = img.size
    buf = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(buf)
    bpy.data.images.remove(img)
    return buf.reshape(h, w, 4)[:, :, :3]  # rows run bottom to top


def fit_tile(pixels, tile):
    """Letterbox any image into a square tile (nearest sampling)."""
    h, w, _ = pixels.shape
    scale = min(tile / w, tile / h)
    nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
    ys = np.clip((np.arange(nh) / scale).astype(int), 0, h - 1)
    xs = np.clip((np.arange(nw) / scale).astype(int), 0, w - 1)
    out = np.empty((tile, tile, 3), dtype=np.float32)
    out[:] = BACKDROP
    y0, x0 = (tile - nh) // 2, (tile - nw) // 2
    out[y0:y0 + nh, x0:x0 + nw] = pixels[ys][:, xs]
    return out


def distance_read(pixels, factor=6):
    h, w, _ = pixels.shape
    sh, sw = h // factor, w // factor
    small = pixels[:sh * factor, :sw * factor].reshape(sh, factor, sw, factor, 3).mean(axis=(1, 3))
    big = np.repeat(np.repeat(small, factor, axis=0), factor, axis=1)
    out = np.empty_like(pixels)
    out[:] = BACKDROP
    out[:big.shape[0], :big.shape[1]] = big
    return out


def main():
    args = parse_args()
    tile = args.tile
    scene = bpy.context.scene
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    import_asset(os.path.abspath(args.input))
    bpy.context.view_layer.update()
    meshes = [o for o in scene.objects if o.type == "MESH"]
    if not meshes:
        raise SystemExit("no meshes in input")
    prepare_materials(meshes, args.neon_prefix)

    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for ob in meshes:
        for corner in ob.bound_box:
            w = ob.matrix_world @ Vector(corner)
            lo = Vector(map(min, lo, w))
            hi = Vector(map(max, hi, w))
    centre, radius = (lo + hi) / 2, max((hi - lo).length / 2, 0.01)

    # Ground, sun, flat ambient: roughly a default Roblox daytime, nothing flattering.
    bpy.ops.mesh.primitive_plane_add(size=radius * 60, location=(centre.x, centre.y, lo.z))
    ground = bpy.context.active_object
    ground_mat = bpy.data.materials.new("qa_ground")
    try:
        ground_mat.use_nodes = True
    except Exception:
        pass
    g_bsdf = next(n for n in ground_mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    socket(g_bsdf, "Base Color").default_value = (0.20, 0.21, 0.23, 1.0)
    socket(g_bsdf, "Roughness").default_value = 1.0
    ground.data.materials.append(ground_mat)

    sun_data = bpy.data.lights.new("qa_sun", "SUN")
    sun_data.energy = 3.0
    sun_data.angle = math.radians(6)
    sun = bpy.data.objects.new("qa_sun", sun_data)
    sun.rotation_euler = (math.radians(48), 0, math.radians(28))
    scene.collection.objects.link(sun)

    cam_data = bpy.data.cameras.new("qa_cam")
    cam_data.lens = 50
    cam_data.clip_end = radius * 100
    cam = bpy.data.objects.new("qa_cam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    distance = radius / math.sin(math.atan(18 / cam_data.lens)) * 1.08

    def aim(direction):
        d = Vector(direction).normalized()
        cam.location = centre + d * distance
        cam.rotation_euler = (centre - cam.location).to_track_quat("-Z", "Y").to_euler()

    engine = pick_engine()
    scene.view_settings.view_transform = "Standard"
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False
    set_world(BACKDROP, 1.0)

    tmp = tempfile.mkdtemp(prefix="jamnova_qa_")
    shots = {}
    wanted = ["hero", "front", "right", "back", "gameplay"] + ([] if args.reference else ["low"])
    for name in wanted:
        aim(VIEWS[name])
        path = os.path.join(tmp, f"{name}.png")
        render(path, tile)
        shots[name] = load_pixels(path)
        log(f"rendered {name}")

    # Silhouette: everything black on white, same hero camera.
    black = bpy.data.materials.new("qa_black")
    try:
        black.use_nodes = True
    except Exception:
        pass
    tree = black.node_tree
    emission = tree.nodes.new("ShaderNodeEmission")
    emission.inputs[0].default_value = (0, 0, 0, 1)
    tree.links.new(emission.outputs[0], next(n for n in tree.nodes if n.type == "OUTPUT_MATERIAL").inputs[0])
    bpy.context.view_layer.material_override = black
    ground.hide_render = True
    sun.hide_render = True
    set_world((1, 1, 1), 1.0)
    aim(VIEWS["hero"])
    path = os.path.join(tmp, "silhouette.png")
    render(path, tile)
    shots["silhouette"] = load_pixels(path)
    shots["distance"] = distance_read(shots["gameplay"])

    if args.reference:
        shots["reference"] = fit_tile(load_pixels(os.path.abspath(args.reference)), tile)
    order = [["reference" if args.reference else "low", "hero", "front", "right"],
             ["back", "gameplay", "silhouette", "distance"]]

    gap = 6
    cols, rows = 4, 2
    sheet = np.empty((rows * tile + (rows + 1) * gap, cols * tile + (cols + 1) * gap, 3), dtype=np.float32)
    sheet[:] = (0.08, 0.08, 0.09)
    for r, row in enumerate(order):
        for c, name in enumerate(row):
            y = sheet.shape[0] - (gap + (r + 1) * tile + r * gap)   # image rows run bottom to top
            x = gap + c * (tile + gap)
            sheet[y:y + tile, x:x + tile] = shots[name]

    h, w, _ = sheet.shape
    rgba = np.concatenate([sheet, np.ones((h, w, 1), dtype=np.float32)], axis=2)
    out_path = os.path.abspath(args.out)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    img = bpy.data.images.new("qa_sheet", w, h, alpha=False, float_buffer=False)
    img.pixels.foreach_set(rgba.ravel())
    img.filepath_raw = out_path
    img.file_format = "PNG"
    img.save()

    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in meshes)
    meta = {"input": os.path.abspath(args.input), "sheet": out_path, "engine": engine, "tile": tile,
            "layout": order, "triangles": tris, "parts": sorted(o.name for o in meshes),
            "size_studs_xyz_blender": [round(v, 3) for v in (hi - lo)],
            "reference": os.path.abspath(args.reference) if args.reference else ""}
    with open(out_path + ".json", "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2)
    log(f"sheet: {out_path}")
    log(f"layout: {' | '.join(order[0])} / {' | '.join(order[1])}")
    log(f"triangles: {tris}; parts: {len(meshes)}")


if __name__ == "__main__":
    main()
