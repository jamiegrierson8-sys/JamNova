"""C104 research: finish an asset through props_v1 exactly as production does, optionally with a
projected composition after its own paint, into a scratch folder, and render the production
pictures. Before and after are made by the same code, so they differ only by the composition.

    Blender -b --factory-startup --python pipeline/blender/research/c104_project_render.py -- MODULE COMP|none OUT

The asset's texture folder is never written: props_v1's `folder` is pointed at OUT/textures, into
which the asset's atlas and pictures are copied first. Nothing is exported.
"""
import importlib
import os
import shutil
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
BLENDER = os.path.dirname(HERE)
sys.path[:0] = [HERE, BLENDER, os.path.join(BLENDER, "builds")]


def main(name, comp_name, out):
    import props_v1 as H
    import c104_project as cp
    mod = H.module(name)
    real = H.folder(mod)
    scratch = os.path.join(out, "textures")
    os.makedirs(scratch, exist_ok=True)
    shutil.copy(os.path.join(real, f"{mod.SLUG}-atlas.png"), scratch)
    if os.path.isdir(os.path.join(real, mod.SLUG)):
        shutil.copytree(os.path.join(real, mod.SLUG), os.path.join(scratch, mod.SLUG), dirs_exist_ok=True)
    H.folder = lambda m: scratch
    if comp_name != "none":
        comp = importlib.import_module("c104_project_" + comp_name)
        own = mod.paint

        def paint(p, c):
            own(p, c)
            P = p.P[p.mask]
            lo, hi = P.min(axis=0), P.max(axis=0)
            centre, size = (lo + hi) / 2, float(np.ptp(P, axis=0).max())
            d = np.asarray(mod.VIEWS[0][1], float)
            view = cp.View(p, centre + d / np.linalg.norm(d) * size * 2.4, centre, lens=50, res=900)
            comp.compose(p, view, cp.View, radial=cp.radial, linear=cp.linear, polygon=cp.polygon,
                         at=None, centre=centre, size=size, mod=mod)
        mod.paint = paint
    H.build(mod)
    H.finish(mod)
    H.look(mod, os.path.join(out, f"{comp_name}.png"), views=mod.VIEWS[:3], per_row=3)
    print("RENDER done", out, comp_name)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    main(a[0], a[1], a[2])
