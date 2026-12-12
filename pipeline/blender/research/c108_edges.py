"""C108 research: the rocket microphone with every turned part at 12 sides, finished with the
painter's edges found by angle (the old default) and by shading (C108), into a scratch folder.

    Blender -b --factory-startup --python pipeline/blender/research/c108_edges.py -- angle|shading OUT [SIDES]

Nothing of the asset's own is written: props_v1's `folder` points at OUT/textures.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BLENDER = os.path.dirname(HERE)
sys.path[:0] = [HERE, BLENDER, os.path.join(BLENDER, "builds")]


def main(mode, out, n="12"):
    import numpy as np
    import props_v1 as H
    n = int(n)
    lathe = H.kit.lathe

    def fewer(fr, cx, cy, profile, sides=H.kit.SIDES, soft=False):
        return lathe(fr, cx, cy, profile, sides=min(sides, n), soft=soft)
    H.kit.lathe = fewer
    mod = H.module("c104_mic_a")
    mod.kit.lathe = fewer
    mod.EDGES = mode
    real = H.folder(mod)
    scratch = os.path.join(out, "textures")
    os.makedirs(scratch, exist_ok=True)
    shutil.copy(os.path.join(real, f"{mod.SLUG}-atlas.png"), scratch)
    if os.path.isdir(os.path.join(real, mod.SLUG)):
        shutil.copytree(os.path.join(real, mod.SLUG), os.path.join(scratch, mod.SLUG), dirs_exist_ok=True)
    H.folder = lambda m: scratch
    H.build(mod)
    fin = H.finish(mod)
    print("FINAL tris", H.triangles(fin))
    H.look(mod, os.path.join(out, f"{mode}-{n}.png"), views=mod.VIEWS[:3] + mod.VIEWS[4:5], per_row=4)
    print("RENDER done", mode, n)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    main(*a)
