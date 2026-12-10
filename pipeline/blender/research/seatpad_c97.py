"""C97 research: how far the approved chair 5's seat pad can be taken, approach by approach.

    blender -b --python pipeline/blender/research/seatpad_c97.py -- OUTDIR

Builds the pad from chair_t05's own rows (nothing of the chair is written), makes each
variant, measures it as Blender counts and as an exported GLB counts it (after the painter's
unwrap, so UV seams split vertices as they would), and draws them in one frame.
"""
import json
import os
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
BL = os.path.dirname(HERE)
for p in (HERE, BL, os.path.join(BL, "builds")):
    if p not in sys.path:
        sys.path.insert(0, p)
_src = open(os.path.join(HERE, "experiments_c96.py")).read().split("\nALL = {")[0]
G = {"__file__": os.path.join(HERE, "experiments_c96.py"), "__name__": "exp"}
exec(compile(_src, "experiments_c96.py", "exec"), G)

import bpy                       # noqa: E402
import chair_t05 as M            # noqa: E402
import jamnova_bake as jb        # noqa: E402
import jamnova_kit as kit        # noqa: E402
import jamnova_lean as L         # noqa: E402
import jamnova_topo as TP        # noqa: E402

OUT = G["OUT"]


def pad(levels=1, rows=None):
    return M.soft.moulded(M.UP, rows or M.seat_rows(), 1.56, wall=(0.5,), levels=levels)


def finish(name, surface):
    """As a build makes a soft part: the piece, the mesh, the weighted normals."""
    return G["obj"](name, surface)


def built(surface, after=None, **kw):
    ob = finish("pad", surface)
    return after(ob, **kw) if after else ob


VARIANTS = [
    ("A existing (moulded, smoothed once)", lambda: built(pad())),
    ("B flats merged, unguarded (C96)", lambda: built(pad(), G["lean_flats"])),
    ("C lean, strict: 2 deg", lambda: built(L.lean(pad(), angle=2.0))),
    ("D lean, default: 4 deg", lambda: built(L.lean(pad()))),
    ("E rebuilt: smoothed twice, then lean", lambda: built(L.lean(pad(levels=2)))),
    ("F coarser cage, smoothed once", lambda: built(pad(rows=M.seat_rows(n=6, kc=1, kb=3)))),
]

rows, numbers = [], []
for label, make in VARIANTS:
    t0 = time.time()
    ob = make()
    dt = time.time() - t0
    # the painter's unwrap, so the GLB carries the seams a painted part would
    u = ob.copy()
    u.data = ob.data.copy()
    bpy.context.scene.collection.objects.link(u)
    jb.unwrap(u)
    glb = TP.glb_counts([u])
    bpy.data.objects.remove(u, do_unlink=True)
    rows.append((label, [ob]))
    numbers.append(dict(label=label, blender_triangles=G["tris"]([ob]), glb=glb, build_s=round(dt, 3)))
    print("PAD %-46s tris %5d  GLB tris %5d verts %5d  build %.2fs" % (label, G["tris"]([ob]), glb["triangles"], glb["vertices"], dt))

G["compare"]("c97-seatpad", rows, views=("three_quarter", "front", "right"), size=360, small=72)
G["RESULTS"]["c97-seatpad-glb"] = numbers
with open(os.path.join(OUT, "c97-seatpad.json"), "w") as f:
    json.dump(G["RESULTS"], f, indent=1, default=str)
