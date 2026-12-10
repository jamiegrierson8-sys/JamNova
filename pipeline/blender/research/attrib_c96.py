"""C96 research: build a props_v1 asset's source parts (nothing painted, nothing written) and
measure each part with topo_c96, to see which parts and which constructions carry the waste.

    blender -b --python pipeline/blender/research/attrib_c96.py -- MODULE [MODULE ...]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BL = os.path.dirname(HERE)
for p in (HERE, BL, os.path.join(BL, "builds")):
    if p not in sys.path:
        sys.path.insert(0, p)
import props_v1 as H          # noqa: E402
import topo_c96 as T          # noqa: E402

for name in sys.argv[sys.argv.index("--") + 1:]:
    mod = H.module(name)
    H.build(mod)
    rows = []
    for ob in H.objects(mod):
        r = T.measure_one(ob)
        rows.append((r["triangles"] - r["planar_tris"], r, ob.name))
    tot = sum(r["triangles"] for _, r, _ in rows)
    waste = sum(w for w, _, _ in rows)
    print("ATTRIB %s source %d tris, planar waste %d (%.0f%%)" % (name, tot, waste, 100.0 * waste / max(tot, 1)))
    for w, r, n in sorted(rows, key=lambda x: -x[0])[:12]:
        o = r["oversampled"]
        print("ATTRIB   %-28s %6d tris  planar-waste %5d  curved-smooth edges %5d  oversampled-close %4.0f%%" % (
            n, r["triangles"], w, o["curved_smooth"], 100.0 * o["close"] / max(o["curved_smooth"], 1)))
