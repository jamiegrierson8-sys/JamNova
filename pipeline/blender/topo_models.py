"""Where exported models' geometry goes, for consideration (JamNova, C97).

Headless:  blender -b --factory-startup --python topo_models.py -- [--out OUT.json] [--no-loops] file.glb ...
           blender -b --factory-startup --python topo_models.py -- --module chair_t05 [...]

A painted export's loops are mostly cut where the painter removed buried faces and by its
seams, so loop dissolution reads near zero there; `--module` builds the asset's parts as its
build script draws them (nothing painted, nothing written) and reads them part by part, which
is where the construction can change.

`bin/jamnova topo` runs this. Each file is imported and read only; `jamnova_topo.measure_full`
reports its GLB vertices and their split causes, what is flat in shape and exactly flat, what
loop dissolution could take within half a pixel at 3 studs, and where curves may be denser than
is seen. Figures to consider, never findings to fix: a cut, a row or a ring may serve the
outline, the light, a boundary or the painter.
"""
import argparse
import json
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jamnova_topo as TP                       # noqa: E402
from measure_models import clear, import_file   # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="*")
    ap.add_argument("--module", nargs="+", default=[], help="build modules' parts (props_v1) and read them part by part")
    ap.add_argument("--out")
    ap.add_argument("--no-loops", action="store_true", help="skip the loop analysis (slow on dense meshes)")
    args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    models, failed = {}, {}
    for path in args.files:
        name = os.path.splitext(os.path.basename(path))[0]
        try:
            new = import_file(path)
            bpy.context.view_layer.update()
            meshes = [o for o in new if o.type == "MESH"]
            r = TP.measure_full(meshes, name, loops=not args.no_loops)
            models[name] = r
            print("[topo] " + TP.text(r).replace("\n", "\n[topo] "), flush=True)
            clear(new)
        except Exception as e:                                        # noqa: BLE001
            failed[name] = f"{type(e).__name__}: {e}"
            print(f"[topo] FAILED {name}: {failed[name]}", flush=True)
    for name in args.module:
        try:
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "builds"))
            import props_v1 as H
            mod = H.module(name)
            H.build(mod)
            parts = []
            for ob in H.objects(mod):
                r = TP.measure_full([ob], ob.name, loops=not args.no_loops)
                parts.append(r)
            total = {k: sum(p[k] for p in parts) for k in ("triangles", "flat_as_built", "planar_tris")}
            if not args.no_loops:
                total["loops_tris"] = sum(p["loops_tris"] for p in parts)
            models[name] = {"total": total, "parts": parts}
            t = max(total["triangles"], 1)
            print("[topo] %s, as built: %d triangles; flats ungridded %d (-%.0f%%)%s" % (
                name, t, total["flat_as_built"], 100 * (1 - total["flat_as_built"] / t),
                "" if args.no_loops else "; loops dissolved %d (-%.0f%%)" % (total["loops_tris"], 100 * (1 - total["loops_tris"] / t))), flush=True)
            key = (lambda p: p["triangles"] - p["loops_tris"]) if not args.no_loops else (lambda p: p["triangles"] - p["flat_as_built"])
            for p in sorted(parts, key=key, reverse=True)[:8]:
                print("[topo]   %-28s %6d  flats %6d%s" % (p["name"], p["triangles"], p["flat_as_built"],
                                                       "" if args.no_loops else "  loops %6d" % p["loops_tris"]), flush=True)
        except Exception as e:                                        # noqa: BLE001
            failed[name] = f"{type(e).__name__}: {e}"
            print(f"[topo] FAILED {name}: {failed[name]}", flush=True)
    if args.out:
        with open(args.out, "w") as f:
            json.dump({"models": models, "failed": failed}, f, indent=1, default=str)


main()
