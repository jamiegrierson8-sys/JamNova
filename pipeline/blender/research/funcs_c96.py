"""C96 research: what the modelling functions make at their defaults, measured the way a
finished part is (kit.to_mesh, then weighted normals, as every build does).

    blender -b --python pipeline/blender/research/funcs_c96.py -- OUT.json

Research only: it imports the toolkit read-only and writes nothing but OUT.json.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BL = os.path.dirname(HERE)
for p in (HERE, BL, os.path.join(BL, "builds")):
    if p not in sys.path:
        sys.path.insert(0, p)
import bpy                      # noqa: E402
import jamnova_kit as kit       # noqa: E402
import jamnova_soft as F        # noqa: E402
import jamnova_surface as js    # noqa: E402
import soft_v1 as S1            # noqa: E402
import topo_c96 as T            # noqa: E402

UP = kit.UP


def obj(name, thing):
    """A finished part from a bmesh, a Surface or a Piece, the way builds make them."""
    if isinstance(thing, js.Surface):
        piece = thing.piece()
    elif isinstance(thing, kit.Piece):
        piece = thing
    else:
        piece = kit.Piece.of(thing)
    mesh, _ = kit.to_mesh(name, [piece])
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    kit.bake_weighted_normals([ob])
    return ob


def rounded_rect_path(w, d, r, z=0.0):
    out = []
    for cx, cy, a0 in ((w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, 90), (-w / 2 + r, -d / 2 + r, 180), (w / 2 - r, -d / 2 + r, 270)):
        for k in range(4):
            a = math.radians(a0 + 90 * k / 3)
            out.append((cx + r * math.cos(a), cy + r * math.sin(a), z))
    return out


def cases():
    """(name, what it stands for, builder) at sizes our assets use (studs)."""
    yield "kit.lathe knob r0.15 (SIDES=10)", "a knob", lambda: kit.lathe(UP, 0, 0, [(0.15, 0), (0.15, 0.08), (0.11, 0.12), (0, 0.12)])
    yield "kit.lathe knob r0.15 sides(r)=16", "a knob", lambda: kit.lathe(UP, 0, 0, [(0.15, 0), (0.15, 0.08), (0.11, 0.12), (0, 0.12)], sides=kit.sides(0.15))
    yield "kit.pipe r0.05 filleted L, SIDES", "a rail", lambda: kit.pipe(kit.fillet([(0, 0, 0), (0, 0, 1.2), (0.8, 0, 1.2)], 0.2), 0.05)
    yield "kit.slab 2x1 rrect, 2-seg bevel", "a top with a rounded rim", lambda: kit.slab(UP, kit.rrect(0, 0, 2, 1, 0.2), 0, 0.12, front=0.04, segs=2)
    yield "kit.block 1x1x1 (moulded chamfer)", "a moulded box", lambda: kit.block(UP, kit.rect(0, 0, 1, 1), 0, 1)
    yield "soft_v1.cushion 2x2x0.4 (n28, lv1)", "a seat pad", lambda: S1.cushion(UP, kit.rrect(0, 0, 2, 2, 0.25), 0, 0.4)
    yield "soft_v1.piping 12 sides", "a welt", lambda: S1.piping([((x, y, 0.4), (0.0, 0.0, 1.0)) for x, y, _ in F.spline(rounded_rect_path(2, 2, 0.25), closed=True, levels=2)], 0.02, 0.02, 0.005)[0]
    yield "jamnova_soft.pillow 2x2x0.4 (lv1)", "a boxed cushion", lambda: F.pillow(2, 2, 0.4)[0]
    yield "jamnova_soft.sweep welt, spline lv3", "piping round a seat", lambda: F.sweep(F.spline(rounded_rect_path(2, 2, 0.25), closed=True, levels=3), F.circle(0.034, 5), closed=True)
    yield "jamnova_soft.shell 20x20", "a shell or fan", lambda: F.shell(lambda u, v: (2 * u - 1, 2 * v - 1, 0.3 * math.sin(math.pi * u) * math.sin(math.pi * v)), 20, 20, 0.08)
    yield "Surface.box cuts(2,2,2)+subdivide(1)", "a soft box", lambda: js.Surface.box((1, 1, 1), cuts=(2, 2, 2)).subdivide(1)


def main():
    out = sys.argv[sys.argv.index("--") + 1]
    rows = []
    for name, what, make in cases():
        ob = obj(name.split()[0].replace(".", "_"), make())
        r = T.measure_one(ob)
        o = r["oversampled"]
        rows.append(dict(name=name, what=what, triangles=r["triangles"], planar=r["planar_tris"],
                         planar_waste=r["triangles"] - r["planar_tris"], curved_edges=o["curved_smooth"],
                         oversampled_close=round(o["close"] / max(o["curved_smooth"], 1), 2),
                         oversampled_gameplay=round(o["gameplay"] / max(o["curved_smooth"], 1), 2)))
        print("FUNC %-40s %6d tris  planar-waste %5d (%3.0f%%)  oversampled close %3.0f%% gameplay %3.0f%%" % (
            name, r["triangles"], rows[-1]["planar_waste"], 100 * rows[-1]["planar_waste"] / max(r["triangles"], 1),
            100 * rows[-1]["oversampled_close"], 100 * rows[-1]["oversampled_gameplay"]))
    with open(out, "w") as f:
        json.dump(rows, f, indent=1)


main()
