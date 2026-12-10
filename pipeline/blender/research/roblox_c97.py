"""C97: the test pieces for Roblox, one GLB, unpainted, in a row along +X (studs).

    blender -b --python pipeline/blender/research/roblox_c97.py -- OUT.glb PICTURES_DIR

Pairs (existing construction, then the new one) and three probes of whether Roblox draws with
the normals a GLB stores or works out its own:
- Probe_True: a flat 10x10 grid with its true normals (straight up);
- Probe_Tilted: the same grid, every stored normal tilted 30 degrees towards +X: drawn with the
  file's normals it is lit differently from Probe_True; recomputed, the two look the same;
- Probe_Domed: the same grid, stored normals fanned out like a dome: a flat square that shades
  like a cushion if the file's normals are used.
Writes OUT.glb, OUT.json (names, positions, counts) and a picture of the row from Blender.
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
import bmesh                     # noqa: E402
import bpy                       # noqa: E402
from mathutils import Matrix, Vector   # noqa: E402

import chair_t05 as M            # noqa: E402
import jamnova_kit as kit        # noqa: E402
import jamnova_lean as L         # noqa: E402
import jamnova_soft as F         # noqa: E402
import jamnova_topo as TP        # noqa: E402

out, pics = sys.argv[sys.argv.index("--") + 1:][:2]
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
made = []


def place(name, piece_or_surface, x, z=0.0, soft=None):
    piece = piece_or_surface.piece() if hasattr(piece_or_surface, "piece") else piece_or_surface
    mesh, _ = kit.to_mesh(name, [piece])
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    kit.bake_weighted_normals([ob])
    lo = min((ob.matrix_world @ Vector(c)).z for c in ob.bound_box)
    ob.location = (x, 0.0, z - lo)
    made.append(ob)
    return ob


def rrect_loop(w, d, r, z):
    out_ = []
    for cx, cy, a0 in ((w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, 90), (-w / 2 + r, -d / 2 + r, 180), (w / 2 - r, -d / 2 + r, 270)):
        for k in range(4):
            a = math.radians(a0 + 90 * k / 3)
            out_.append((cx + r * math.cos(a), cy + r * math.sin(a), z))
    return out_


x = 0.0
# 1. rims: the kit's 2-segment bevel, the new soft chamfer, the kit's machined chamfer
outline = kit.rrect(0, 0, 2.0, 1.0, 0.2)
place("Rim_Bevel2", kit.Piece.of(kit.slab(kit.UP, outline, 0.0, 0.3, front=0.06, segs=2)), x); x += 2.6
place("Rim_SoftChamfer", L.soft_piece(L.soft_chamfer(kit.prism(kit.UP, outline, 0.0, 0.3), 0.06, kit.at(kit.UP, 0.3))), x); x += 2.6
place("Rim_SoftHeld", L.soft_piece(L.soft_chamfer(kit.prism(kit.UP, outline, 0.0, 0.3), 0.06, kit.at(kit.UP, 0.3), hold=0.04)), x); x += 2.6
place("Rim_HardChamfer", kit.Piece.of(kit.slab(kit.UP, outline, 0.0, 0.3, front=0.06, segs=1)), x); x += 3.0
# 2. the approved chair 5's seat pad as built, and lean
place("Pad_Existing", M.soft.moulded(M.UP, M.seat_rows(), 1.56, wall=(0.5,)), x); x += 2.8
place("Pad_Lean", L.lean(M.soft.moulded(M.UP, M.seat_rows(), 1.56, wall=(0.5,))), x); x += 3.0
# 3. piping round a seat: a ring at every spline point, and rings where the path bends
path = F.spline(rrect_loop(2.0, 2.0, 0.25, 0.0), closed=True, levels=3)
place("Welt_Existing", F.sweep(path, F.circle(0.05, 6), closed=True), x); x += 2.6
place("Welt_Lean", L.sweep(path, F.circle(0.05, 6), closed=True), x); x += 3.0


# 4. normal probes: identical flat grids, different stored normals
def grid(name, x0, normal_of):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=10, y_segments=10, size=0.8)
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.05)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for f in me.polygons:
        f.use_smooth = True
    normals = []
    for l in me.loops:
        v = me.vertices[l.vertex_index].co
        n = Vector(me.polygons[0].normal)                       # placeholder, replaced below
        normals.append(n)
    for p in me.polygons:
        for li in p.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            normals[li] = normal_of(v, Vector(p.normal))
    me.normals_split_custom_set(normals)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    lo = min(c[2] for c in ob.bound_box)
    ob.location = (x0, 0.0, -lo)
    made.append(ob)


tilt = Matrix.Rotation(math.radians(30), 3, "Y")
grid("Probe_True", x, lambda v, n: n); x += 2.0
grid("Probe_Tilted", x, lambda v, n: (tilt @ n) if n.z > 0.5 else n); x += 2.0
grid("Probe_Domed", x, lambda v, n: Vector((v.x * 1.2, v.y * 1.2, 1.0)).normalized() if n.z > 0.5 else n); x += 2.0

for ob in bpy.data.objects:
    ob.select_set(ob in made)
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True, export_apply=True,
                          export_normals=True, export_texcoords=False, export_materials="NONE")
rows = []
for ob in made:
    c = TP.glb_counts([ob])
    rows.append(dict(name=ob.name, x=round(ob.location.x, 3), triangles=c["triangles"], glb_vertices=c["vertices"]))
    print("ROBLOX %-18s x %6.2f  tris %5d  GLB verts %5d" % (ob.name, ob.location.x, c["triangles"], c["vertices"]))
with open(os.path.splitext(out)[0] + ".json", "w") as f:
    json.dump(rows, f, indent=1)

# the same row in Blender, from about where the Roblox camera will stand
_src = open(os.path.join(BL, "ref_study.py")).read().rsplit("\nmain()", 1)[0]
R = {"__file__": os.path.join(BL, "ref_study.py"), "__name__": "ref_study"}
exec(compile(_src, "ref_study.py", "exec"), R)
os.makedirs(pics, exist_ok=True)
groups = {"rims": made[0:4], "pads": made[4:6], "welts": made[6:8], "probes": made[8:11]}
import numpy as np               # noqa: E402
for g, obs in groups.items():
    lo = np.min([np.array(o.matrix_world) @ np.array([*c, 1.0]) for o in obs for c in o.bound_box], axis=0)[:3]
    hi = np.max([np.array(o.matrix_world) @ np.array([*c, 1.0]) for o in obs for c in o.bound_box], axis=0)[:3]
    img = R["shots"](obs, ["three_quarter"], 640, (lo + hi) / 2, float(np.linalg.norm(hi - lo)) / 2 * 1.05,
                     os.path.join(pics, "_scratch"), "SINGLE", "STUDIO")[0]
    R["_sheet"]([[img]], [["Blender: " + ", ".join(o.name for o in obs)]], os.path.join(pics, "c97-blender-%s.png" % g))
