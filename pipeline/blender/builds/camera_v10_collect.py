"""The painted camera collection built again from its scripts, in one go (C67).

    Blender -b --factory-startup --python pipeline/blender/builds/camera_v10_collect.py
    ... camera_v10_collect.py -- 7 9             only these tiers (the two collection files are then not written)
    ... camera_v10_collect.py -- --pictures      also the one-sided inspection sheet of each (slow)

For every camera: its parts are built, painted down, exported and inspected (`jamnova_inspect`).
What it writes, all git-ignored:

    assets/textures/camera-tiers-v10/<slug>.png              the finished texture
    assets/generated/blender/<slug>/<slug>.glb               the raw export, for `jamnova prep`
    assets/generated/blender/camera-tiers-v10-inspect.txt    what the inspection measured
    assets/generated/blender/camera-tiers-v10-inspect/       the inspection sheets (--pictures)
    assets/blender/cameras.blend                             the ten finished, in a row, textures packed
    assets/blender/cameras-source.blend                      their parts, one collection a camera

The art scripts' pictures must already be there (`camera_v10_tNN_art.py`, run with uv). It
overwrites what a previous run wrote: keep a copy of an accepted collection somewhere else first.
"""
import os
import sys
import time

import bpy
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import camera_tiers_v10 as c10       # noqa: E402
import jamnova_inspect as ji         # noqa: E402

NAMES = {1: "Disposable", 2: "Compact", 3: "Bridge", 4: "Reflex", 5: "Camcorder", 6: "Instant", 7: "Security", 8: "Steampunk", 9: "Radioactive", 10: "Futuristic"}
ROOT = c10.ct.common.ROOT
GAP = 0.6                             # studs between neighbours in cameras.blend


def scene_of(name, collections):
    scene = bpy.data.scenes.new(name)
    for c in collections:
        for parent in [s.collection for s in bpy.data.scenes] + list(bpy.data.collections):
            if c.name in parent.children:
                parent.children.unlink(c)
        scene.collection.children.link(c)
    return scene


def write(path, scene):
    for image in {n.image for ob in scene.collection.all_objects for slot in ob.material_slots if slot.material and slot.material.node_tree
                  for n in slot.material.node_tree.nodes if n.type == "TEX_IMAGE" and n.image}:
        if not image.packed_file:
            image.pack()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.data.libraries.write(path, {scene}, compress=True)
    return path


def main(argv):
    pictures = "--pictures" in argv
    tiers = [int(a) for a in argv if a.isdigit()] or list(NAMES)
    lines, findings = [], 0
    for n in tiers:
        began = time.time()
        c10.build(n)
        obs = c10.finish(n)
        c10.export(n)
        r = ji.inspect(obs, texture=1024)
        findings += len(r["findings"])
        lines.append(ji.text(r, f"tier {n} {NAMES[n]}"))
        if pictures:
            marks = [o["at"] for o in r["overlaps"]] + [e["at"] for e in r["exposed"]["places"][:6]]
            ji.picture(obs, os.path.join(ROOT, "assets", "generated", "blender", "camera-tiers-v10-inspect", f"tier-{n:02d}.png"), marks=marks)
        print(lines[-1], f"\n  ({time.time() - began:.0f} s)", flush=True)
    report = os.path.join(ROOT, "assets", "generated", "blender", "camera-tiers-v10-inspect.txt")
    if tiers == list(NAMES):
        with open(report, "w") as f:
            f.write("\n".join(lines) + "\n")
        y = 0.0
        for n in tiers:                                   # in a row along +Y, each clear of the last
            obs = c10.final(n)
            lo = min((o.matrix_world @ o.data.vertices[i].co).y for o in obs for i in range(len(o.data.vertices)))
            hi = max((o.matrix_world @ o.data.vertices[i].co).y for o in obs for i in range(len(o.data.vertices)))
            for o in obs:
                o.matrix_world = Matrix.Translation((0.0, y - lo, 0.0)) @ o.matrix_world
            y += hi - lo + GAP
            bpy.data.collections[f"JamNova_{c10.slug(n)}-final"].name = f"Camera {n:02d} {NAMES[n]}"
            bpy.data.collections[f"JamNova_{c10.slug(n)}"].name = f"Camera {n:02d} {NAMES[n]} parts"
        bpy.context.view_layer.update()
        done = scene_of("Cameras", [bpy.data.collections[f"Camera {n:02d} {NAMES[n]}"] for n in tiers])
        parts = scene_of("Camera parts", [bpy.data.collections[f"Camera {n:02d} {NAMES[n]} parts"] for n in tiers])
        parts.view_layers[0].update()                     # a new scene has no layer tree until asked
        for child in parts.view_layers[0].layer_collection.children:
            child.exclude = not child.name.startswith("Camera 01")      # they share the origin: one shown at a time
        for scene in (done, parts):
            scene.unit_settings.system = "NONE"
        print("wrote", write(os.path.join(ROOT, "assets", "blender", "cameras.blend"), done))
        print("wrote", write(os.path.join(ROOT, "assets", "blender", "cameras-source.blend"), parts))
    print(f"[collect] {len(tiers)} cameras, {findings} findings", flush=True)


main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
