"""Probe 1: does the reduce, unwrap and bake chain run without a screen in this Blender, and what does it give?

Blender -b --factory-startup --disable-autoexec --python probe_bake.py -- <dense.glb> <out_dir> <tag> <target_tris> <texture_px>

The source is a reference pack's dense model (read, never changed). Output goes to <out_dir> only.
"""
import json
import os
import sys
import time

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import probe_common as pc  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
src, out, tag, target, px = argv[0], argv[1], argv[2], int(argv[3]), int(argv[4])
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
t0 = time.time()
bpy.ops.import_scene.gltf(filepath=src)
high = next(o for o in bpy.data.objects if o.type == "MESH")
high.name = "high"
size = max(high.dimensions)
rep = {"source": os.path.basename(src), "blender": bpy.app.version_string, "size_m": round(size, 3), "high_tris": pc.tri_count(high), "import_s": round(time.time() - t0, 1)}
low = pc.copy_of(high, tag)
pc.weld(low)
rep["reduce"] = pc.reduce_collapse(low, target)
pc.smooth_shade(low, 50)
rep["unwrap"] = pc.unwrap_smart(low)
rep["uv_islands"] = pc.uv_islands(low)
mat, imgs = pc.bake_material(low, px, ["normal", "colour", "ao"])
rep["bake_s"] = pc.bake(high, low, imgs, extrusion=0.012 * size, ray=0.05 * size)
# Roblox has no slot for ambient occlusion, so it is multiplied into the colour map here
col = pc.pixels(imgs["colour"][0])
ao = pc.pixels(imgs["ao"][0])
col[..., :3] *= (0.35 + 0.65 * ao[..., :1])
imgs["colour"][0].pixels.foreach_set(col.ravel())
for n, (img, node) in imgs.items():
    pc.save(img, os.path.join(out, f"{tag}_{n}.png"))
pc.wire_material(low, imgs)
rep["glb_bytes"] = pc.export_glb([low], os.path.join(out, tag + ".glb"))
rep["total_s"] = round(time.time() - t0, 1)
json.dump(rep, open(os.path.join(out, tag + ".json"), "w"), indent=1)
print("[probe]", json.dumps(rep))
