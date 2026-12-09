"""A collection side by side at ONE scale, from its raw exports: the sheet a collection is judged on.

    Blender -b --factory-startup --python pipeline/blender/builds/props_collection.py -- <name> <slug> [<slug> ...] [--views chair|front|stand] [--size 320] [--per-row 5]

Every asset is pictured alone with the same camera distance (the largest asset's), so sizes compare.
Writes assets/generated/props-run/collection-<name>.png: one block of rows a view.
"""
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import jamnova_session as jses         # noqa: E402
from desk_set_common import ROOT       # noqa: E402

VIEWS = {"chair": [("front", (0.75, 1.0, 0.45)), ("back", (-0.7, -1.0, 0.5))],
         "front": [("front", (-0.7, -1.0, 0.45)), ("side", (1.0, -0.45, 0.35))],
         "stand": [("front", (1.0, -0.8, 0.4)), ("back", (-0.9, 0.9, 0.5))]}

args = sys.argv[sys.argv.index("--") + 1:]
opts = {"--views": "front", "--size": "320", "--per-row": "5"}
for k in list(opts):
    if k in args:
        i = args.index(k)
        opts[k] = args[i + 1]
        del args[i:i + 2]
name, slugs = args[0], args[1:]
size, per_row, views = int(opts["--size"]), int(opts["--per-row"]), VIEWS[opts["--views"]]
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob)
sets = []
for slug in slugs:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, "assets", "generated", "blender", slug, slug + ".glb"))
    obs = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
    for o in obs:
        o.hide_render = True
    sets.append(obs)
bpy.context.view_layer.update()
boxes = []
for obs in sets:
    pts = np.array([o.matrix_world @ Vector(c) for o in obs for c in o.bound_box])
    boxes.append((pts.min(axis=0), pts.max(axis=0)))
radius = max(float(np.linalg.norm(hi - lo)) / 2 for lo, hi in boxes) * 0.9
height = max(hi[2] for lo, hi in boxes)
scratch = os.path.join(ROOT, "assets", "generated", "props-run", f"_collection_{name}")
os.makedirs(scratch, exist_ok=True)
rows, labels = [], []
got = []
for slug, obs, (lo, hi) in zip(slugs, sets, boxes):
    for o in obs:
        o.hide_render = False
    centre = Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, height / 2))             # every asset stands on the same floor line
    sub = os.path.join(scratch, slug)
    os.makedirs(sub, exist_ok=True)
    got.append(jses._shots(obs, [d for _, d in views], "material", size, centre, radius, sub, light="FLAT"))
    for o in obs:
        o.hide_render = True
for v, (label, _) in enumerate(views):
    for i in range(0, len(slugs), per_row):
        rows.append([g[v] for g in got[i:i + per_row]])
        labels.append([f"{s.split('-v')[0].replace('-tier-', ' ')} {label}" for s in slugs[i:i + per_row]])
path = os.path.join(ROOT, "assets", "generated", "props-run", f"collection-{name}.png")
jses._sheet(rows, labels, path)
print(path, flush=True)
