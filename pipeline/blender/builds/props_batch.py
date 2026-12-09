"""Put several finished assets into ONE file for Roblox, with the script that installs them there.

    Blender -b --factory-startup --python pipeline/blender/builds/props_batch.py -- <batch> <slug> [<slug> ...] [--pitch 12]

One upload then carries a whole collection: every asset keeps its own meshes and its own texture,
standing `pitch` studs from the last along x. Reads each asset's raw export and manifest
(assets/generated/blender/<slug>/<slug>.glb and .props.json, from `props_run --export`) and writes

    assets/roblox-ready/_batches/<batch>/<batch>.glb          the file to upload (a Model)
    assets/roblox-ready/_batches/<batch>/<batch>.json         what is in it, and where
    assets/roblox-ready/_batches/<batch>/<batch>.data.json    the same, compact: given to the installer in Studio

The installer (pipeline/roblox/creator_house_install.lua, kept in the test place as the ModuleScript
ServerStorage.CreatorHouseTools.Install) makes one Model an asset, named by its slug, with its pivot on the asset's
placement point; sets Neon and glass; gives every moving part its hinge as its pivot (attributes
HingeAxis, OpenMin, OpenMax: turn it with `part:PivotTo(part:GetPivot() * CFrame.fromAxisAngle(axis, angle))`);
and adds an Attachment for every attach point, looking the way the attached thing faces.
An asset's (x, y, z) in studs is Roblox (-x, z, y) in its Model's own frame: its front (-y) is the
Model's -Z, the way Roblox models look.
"""
import json
import os
import sys

import bpy
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import jamnova_bake as bake            # noqa: E402
from desk_set_common import ROOT       # noqa: E402

LOOK = {"chairs": (0, 1, 0), "stands": (1, 0, 0)}          # the way an attached thing faces at yaw 0, by family (others: the front, -y)

def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    pitch = 12.0
    if "--pitch" in args:
        i = args.index("--pitch")
        pitch = float(args[i + 1])
        del args[i:i + 2]
    batch, slugs = args[0], args[1:]
    out = os.path.join(ROOT, "assets", "roblox-ready", "_batches", batch)
    os.makedirs(out, exist_ok=True)
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    everything, assets = [], []
    for i, slug in enumerate(slugs):
        base = os.path.join(ROOT, "assets", "generated", "blender", slug, slug)
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=base + ".glb")
        new = [o for o in bpy.data.objects if o not in before]
        for o in new:
            if o.parent is None:
                o.matrix_world = Matrix.Translation((i * pitch, 0.0, 0.0)) @ o.matrix_world
        bpy.context.view_layer.update()
        meshes = [o for o in new if o.type == "MESH"]
        with open(base + ".props.json") as f:
            m = json.load(f)
        names = {o.name for o in meshes}
        want = [e["name"] for e in m["meshes"]]
        assert set(want) == names, f"{slug}: the export holds {sorted(names)}, its manifest {sorted(want)}"
        order = sorted(m["meshes"], key=lambda e: e["role"] != "main")               # the main mesh first: the others are placed from it
        assets.append({"slug": slug, "family": m["family"], "prefix": m["prefix"], "info": m.get("info", {}), "attach": m.get("attach", {}),
                       "look": LOOK.get(m["family"], (0, -1, 0)),
                       "meshes": [{k: e[k] for k in ("name", "centre", "role", "colour", "transparency", "hinge", "axis", "range", "place", "of", "note") if k in e} for e in order],
                       "size": m["size"], "triangles": m["triangles"]})
        everything += meshes
    path = bake.export_glb(everything, os.path.join(out, batch + ".glb"), tangents=False)
    data = {"batch": batch, "pitch": pitch, "assets": assets}
    with open(os.path.join(out, batch + ".json"), "w") as f:
        json.dump(data, f, indent=1)
    with open(os.path.join(out, batch + ".data.json"), "w") as f:      # compact: what is pasted to the installer in Studio
        json.dump(data, f, separators=(",", ":"))
    print(path, f"{os.path.getsize(path) / 1e6:.1f} MB", sum(a["triangles"] for a in assets), "triangles", flush=True)


main()
