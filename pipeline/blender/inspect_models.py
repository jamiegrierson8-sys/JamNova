"""Inspect exported models for what a game shows and a picture in Blender does not (JamNova, C67).

Headless:  blender -b --factory-startup --python inspect_models.py -- [--pictures DIR] [--texture N] [--above A] file.glb ...

`bin/jamnova inspect` runs this. Each file is imported and read only. For every model
`jamnova_inspect.inspect` measures surfaces lying in one plane, back faces in view, room in the
texture and pieces touching nothing, and lists what exceeds its tolerances; `--pictures` also
writes the one-sided sheet of each (back faces red), which is what to look at. The figures go
to `--out` as JSON. A finding is a place to look, not a verdict: an asset may want an opening.
"""
import argparse
import json
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jamnova_inspect as ji                    # noqa: E402
from measure_models import clear, import_file   # noqa: E402


def texture_size(objects):
    sizes = [max(n.image.size) for ob in objects for slot in ob.material_slots if slot.material and slot.material.use_nodes
             for n in slot.material.node_tree.nodes if n.type == "TEX_IMAGE" and n.image and n.image.size[0]]
    return max(sizes) if sizes else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--out")
    ap.add_argument("--pictures")
    ap.add_argument("--texture", type=int)
    ap.add_argument("--above", type=float)
    ap.add_argument("--gap", type=float)
    ap.add_argument("--thin", type=float, default=0.5)
    args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    models, failed = {}, {}
    for path in args.files:
        name = os.path.splitext(os.path.basename(path))[0]
        try:
            new = import_file(path)
            bpy.context.view_layer.update()
            meshes = [o for o in new if o.type == "MESH"]
            r = ji.inspect(meshes, texture=args.texture or texture_size(meshes) or 1024, gap=args.gap, thin=args.thin, above=args.above)
            if args.pictures:
                os.makedirs(args.pictures, exist_ok=True)
                marks = [o["at"] for o in r["overlaps"]] + [e["at"] for e in r["exposed"]["places"][:6]]
                r["picture"] = ji.picture(meshes, os.path.join(args.pictures, f"{name}-inspect.png"), marks=marks)
            r["objects"] = sorted(o.name for o in meshes)
            for o in r["overlaps"]:
                o["triangles"] = [int(v) for v in o["triangles"]]
            models[name] = r
            print(f"[inspect] {ji.text(r, name)}", flush=True)
            clear(new)
        except Exception as e:                                        # noqa: BLE001
            failed[name] = f"{type(e).__name__}: {e}"
            print(f"[inspect] FAILED {name}: {failed[name]}", flush=True)
    if args.out:
        with open(args.out, "w") as f:
            json.dump({"models": models, "failed": failed}, f, indent=1, default=lambda v: v.tolist() if hasattr(v, "tolist") else str(v))


main()
