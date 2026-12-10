"""C97 research: how strict `jamnova_lean.lean` should be by default. The seat pad (where flats
and loops are harmless) and hero B (where an unguarded merge darkened the shell) at several
shading tolerances, measured against the part as built.

    blender -b --python pipeline/blender/research/tolerance_c97.py -- OUTDIR
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "experiments_c96.py")).read().split("\nALL = {")[0]
G = {"__file__": os.path.join(HERE, "experiments_c96.py"), "__name__": "exp"}
exec(compile(_src, "experiments_c96.py", "exec"), G)
import bpy                       # noqa: E402
import chair_t05 as M            # noqa: E402
import props_v1 as H             # noqa: E402

ANGLES = (2.0, 4.0, 6.0, 10.0)


def cp(o):
    c = o.copy()
    c.data = o.data.copy()
    bpy.context.scene.collection.objects.link(c)
    return c


pad = G["obj"]("pad", M.soft.moulded(M.UP, M.seat_rows(), 1.56, wall=(0.5,)))
rows = [("as built", [pad])] + [("lean, %g deg" % a, [G["lean_object"](cp(pad), angle=a)]) for a in ANGLES]
G["compare"]("c97-tolerance-seatpad", rows, views=("three_quarter",), size=320, small=64)
G["clear"]()
mod = H.module("c93_hero_b")
H.build(mod)
a = H.objects(mod)
rows = [("as built", a)]
for ang in ANGLES:
    rows.append(("lean, %g deg" % ang, [G["lean_object"](cp(o), angle=ang) for o in a]))
G["compare"]("c97-tolerance-hero-b", rows, views=("three_quarter_back",), size=320, small=64)
