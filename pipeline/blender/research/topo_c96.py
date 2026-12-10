"""C96 research: kept as the name the C96 scripts import. The measure now lives in the toolkit,
`pipeline/blender/jamnova_topo.py`; this file runs it on GLBs as before.

    blender -b --python pipeline/blender/research/topo_c96.py -- --out OUT.json FILE.glb [...]
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from jamnova_topo import *            # noqa: E402,F401,F403
from jamnova_topo import measure, summary  # noqa: E402
import bpy                            # noqa: E402


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    out = argv[argv.index("--out") + 1]
    files = [a for i, a in enumerate(argv) if a != "--out" and (i == 0 or argv[i - 1] != "--out")]
    results = []
    for path in files:
        for ob in list(bpy.data.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
        bpy.ops.import_scene.gltf(filepath=path)
        obs = [o for o in bpy.data.objects if o.type == "MESH"]
        r = measure(obs, os.path.splitext(os.path.basename(path))[0])
        results.append(r)
        print("TOPO", summary(r))
    with open(out, "w") as f:
        json.dump(results, f, indent=1)


if __name__ == "__main__":
    main()
