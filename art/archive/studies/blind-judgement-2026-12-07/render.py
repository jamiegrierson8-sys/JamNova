"""Picture every item of the blind judgement study under identical conditions, and lay the
pictures out as the sheets the reviewers are given.

    Blender -b --factory-startup --python render.py -- PLAN.json

Each scene file is opened, read and closed; nothing is saved. Every item is pictured the way the
user saw the work when judging it: Blender's plain solid view with the textures on (the workbench
engine, studio light, no cavity, no shadows), here with a fixed orthographic camera, a plain
backdrop, no grid and no caption. Items compared in one question are drawn at one scale.
"""
import json
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

BACK = np.array((0.235, 0.235, 0.245), dtype=np.float32)
EYES = {"fr": (0.8, -1, 0.55), "fl": (-0.8, -1, 0.55), "br": (0.8, 1, 0.55), "bl": (-0.8, 1, 0.55), "f": (0, -1, 0.4)}
GAP = 8


def objects_of(spec):
    if spec["family"]:
        def family(ob):
            return [ob] + [o for child in ob.children for o in family(child)]
        found = family(bpy.data.objects[spec["family"]])
    else:
        found = [ob for name in spec["collections"] for ob in bpy.data.collections["JamNova_" + name].objects]
    return [ob for ob in found if ob.type == "MESH" and not ob.hide_viewport and not ob.hide_render]


def bounds(objects):
    corners = np.array([ob.matrix_world @ Vector(c) for ob in objects for c in ob.bound_box])
    low, high = corners.min(axis=0), corners.max(axis=0)
    return (low + high) / 2.0, float(np.linalg.norm(high - low)) / 2.0


def shoot(objects, views, size, centre, radius, scratch):
    """One (size, size, 3) picture per view, row 0 at the top."""
    scene = bpy.data.scenes.new("_study")
    lens = bpy.data.cameras.new("_study")
    camera = bpy.data.objects.new("_study", lens)
    try:
        for ob in objects:
            scene.collection.objects.link(ob)
        scene.collection.objects.link(camera)
        scene.camera = camera
        lens.type, lens.ortho_scale, lens.clip_start, lens.clip_end = "ORTHO", radius * 2.0, radius * 0.01, radius * 10.0
        render = scene.render
        render.engine = "BLENDER_WORKBENCH"
        render.resolution_x = render.resolution_y = size
        render.resolution_percentage = 100
        render.film_transparent = True
        render.image_settings.file_format, render.image_settings.color_mode = "PNG", "RGBA"
        render.filepath = os.path.join(scratch, "_shot.png")
        scene.view_settings.view_transform = "Standard"
        scene.display.render_aa = "16"
        shading = scene.display.shading
        shading.light, shading.color_type = "STUDIO", "TEXTURE"
        shading.show_cavity = shading.show_shadows = shading.show_backface_culling = False
        out = []
        for view in views:
            eye = Vector(EYES[view]).normalized()
            camera.matrix_world = Matrix.Translation(Vector(centre) + eye * radius * 4.0) @ eye.to_track_quat("Z", "Y").to_matrix().to_4x4()
            bpy.ops.render.render(write_still=True, scene=scene.name)
            image = bpy.data.images.load(render.filepath)
            px = np.empty(size * size * 4, dtype=np.float32)
            image.pixels.foreach_get(px)
            bpy.data.images.remove(image)
            px = px.reshape(size, size, 4)[::-1]
            out.append(px[..., :3] * px[..., 3:] + BACK * (1.0 - px[..., 3:]))
        return out
    finally:
        bpy.data.objects.remove(camera, do_unlink=True)
        bpy.data.cameras.remove(lens)
        bpy.data.scenes.remove(scene)


def sheet(spec, tiles):
    """Rows of tiles as one picture; a label, where a cell has one, in the cell's top left corner."""
    import blf
    import imbuf

    size, rows = spec["tile"], spec["rows"]
    across = max(len(row) for row in rows)
    width, height = across * size + (across + 1) * GAP, len(rows) * size + (len(rows) + 1) * GAP
    canvas = np.empty((height, width, 3), dtype=np.float32)
    canvas[:] = BACK * 0.6
    labels = []
    for r, row in enumerate(rows):
        for c, cell in enumerate(row):
            x, y = GAP + c * (size + GAP), GAP + r * (size + GAP)
            canvas[y:y + size, x:x + size] = tiles[cell["tile"]]
            if cell["label"]:
                labels.append((x + 8, height - y - 8, cell["label"]))
    pixels = np.dstack([np.clip(np.rint(canvas[::-1] * 255.0), 0, 255), np.full((height, width, 1), 255.0)]).astype(np.uint8)
    picture = imbuf.new((width, height))
    with picture.with_buffer(write=True) as buffer:
        np.asarray(buffer)[:] = pixels
    with blf.bind_imbuf(0, picture):
        blf.size(0, max(15, size // 13))
        for x, top, text in labels:
            _, tall = blf.dimensions(0, text)
            for dx, dy, colour in ((1, -1, (0, 0, 0, 1)), (0, 0, (1, 1, 1, 1))):
                blf.position(0, x + dx, top - tall + dy, 0)
                blf.color(0, *colour)
                blf.draw_buffer(0, text)
    os.makedirs(os.path.dirname(spec["out"]), exist_ok=True)
    imbuf.write(picture, filepath=spec["out"])


def main(plan_path):
    plan = json.load(open(plan_path, encoding="utf-8"))
    items = plan["items"]
    by_file = {}
    for key, spec in items.items():
        by_file.setdefault(spec["file"], []).append(key)
    radius, facts = {}, {}
    for path, keys in by_file.items():                       # first pass: how large each item is
        bpy.ops.wm.open_mainfile(filepath=path, load_ui=False)
        for key in keys:
            objects = objects_of(items[key])
            radius[key] = bounds(objects)[1]
            facts[key] = {"objects": len(objects), "triangles": sum(len(o.data.loops) - 2 * len(o.data.polygons) for o in objects),
                          "radius": round(radius[key], 3)}
    wanted = {}                                              # file -> [(tag, item, views, size, radius)]
    for group in plan["renders"]:
        shared = max(radius[key] for key in group["items"]) * 1.06
        tag = f"{'+'.join(group['items'])}|{','.join(group['views'])}|{group['size']}"
        for key in group["items"]:
            wanted.setdefault(items[key]["file"], []).append((tag, key, group["views"], group["size"], shared))
    tiles, scratch = {}, os.path.dirname(plan_path)
    for path, jobs in wanted.items():                        # second pass: the pictures
        bpy.ops.wm.open_mainfile(filepath=path, load_ui=False)
        for tag, key, views, size, shared in jobs:
            objects = objects_of(items[key])
            centre, _ = bounds(objects)
            for view, picture in zip(views, shoot(objects, views, size, centre, shared, scratch)):
                tiles[f"{tag}|{key}|{view}"] = picture
        print(f"[study] {os.path.basename(path)}: {len(jobs)} items pictured", flush=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for spec in plan["sheets"]:
        sheet(spec, tiles)
    json.dump(facts, open(os.path.join(scratch, "facts.json"), "w", encoding="utf-8"), indent=1)
    print(f"[study] {len(tiles)} tiles, {len(plan['sheets'])} sheets", flush=True)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
