"""Technical test of jamnova_lean and jamnova_topo (C97): economical topology, measured.

Each check is a measured fact: what is kept stays within the tolerance of what was there (every
original point measured against the new surface), the surface stays closed, the count falls
where it should and does not where it should not (a support loop by a rounded edge, a ring a
taper needs), and the counts a GLB stores are read from the file."""
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness
import jamnova_kit as kit
import jamnova_lean as L
import jamnova_soft as F
import jamnova_surface as js
import jamnova_topo as TP

T = harness.Run("lean")


def farthest(points, surface):
    """The farthest any of `points` lies from `surface` (studs)."""
    tree = BVHTree.FromBMesh(surface.bm)
    return max(tree.find_nearest(Vector(p))[3] for p in points)


def pts(s):
    return [tuple(v.co) for v in s.bm.verts]


def tris(s):
    return sum(len(f.verts) - 2 for f in s.bm.faces)


T.section("the tolerance")
T.near("half a pixel at 3 studs, for a 70-degree view on 1080 lines", L.seen(), 0.5 * 2 * 3 * math.tan(math.radians(35)) / 1080, 1e-12)
T.check("it grows with distance", L.seen(20.0) > L.seen(3.0) * 6)

T.section("rings where the path asks")
straight = [(0.0, 0.0, z) for z in np.linspace(0.0, 2.0, 41)]
s = L.sweep(straight, 0.1, ends="flat")
T.equal("a straight tube keeps two rings", len(s.bm.verts), 2 * 12)
taper = L.sweep(straight, 0.1, ends="flat", scale=list(np.linspace(1.0, 0.4, 41) ** 2))
T.check("a curving taper keeps the rings it needs", len(taper.bm.verts) > 3 * 12)
T.check("and stays within tolerance of the full sweep",
        farthest(pts(F.sweep(straight, 0.1, ends="flat", scale=list(np.linspace(1.0, 0.4, 41) ** 2))), taper) <= L.seen() + 1e-6)
loop = []
for cx, cy, a0 in ((0.75, 0.75, 0), (-0.75, 0.75, 90), (-0.75, -0.75, 180), (0.75, -0.75, 270)):
    loop += [(cx + 0.25 * math.cos(math.radians(a0 + 30 * k)), cy + 0.25 * math.sin(math.radians(a0 + 30 * k)), 0.0) for k in range(4)]
path = F.spline(loop, closed=True, levels=3)
full = F.sweep(path, F.circle(0.034, 5), closed=True)
lean = L.sweep(path, F.circle(0.034, 5), closed=True)
T.sound("a closed welt", lean)
T.check("a welt round a seat needs well under the rings of the full sweep (%d of %d triangles)" % (tris(lean), tris(full)),
        tris(lean) < 0.6 * tris(full))
T.check("every point of the full welt lies within tolerance of the lean one", farthest(pts(full), lean) <= L.seen() + 1e-6)
rounded = L.sweep(straight, 0.1, ends="round")
T.equal("a round end keeps its dome", len(rounded.bm.verts), (2 + 2 * 4) * 12)

T.section("edge loops dissolved")
rings = [[(math.cos(2 * math.pi * k / 16) * 0.5, math.sin(2 * math.pi * k / 16) * 0.5, z) for k in range(16)]
         for z in np.linspace(0.0, 1.0, 11)]
tube = js.Surface.loft(rings, caps=False)
loops = L.edge_loops(tube.bm)
T.equal("loops are found whole: the 9 inner rings close (the open ends are boundaries)", sum(1 for _c, closed in loops if closed), 9)
L.dissolve_loops(tube)
T.equal("a straight cylinder's rings along its length go, its ends stay", len(tube.bm.verts), 32)

box = js.Surface.box((3.0, 1.0, 1.0), cuts=(8, 1, 1)).subdivide(1)
before = pts(box)
n0 = tris(box)
L.dissolve_loops(box)
T.sound("a smoothed bar, loops dissolved", box)
T.check("the rows along its straight length go (%d of %d triangles)" % (tris(box), n0), tris(box) < 0.6 * n0)
T.check("every original point lies within tolerance of the result", farthest(before, box) <= L.seen() + 1e-6)

firm = js.Surface.box((1.0, 1.0, 1.0))
for axis in range(3):
    for d in (-0.45, 0.45):
        p, n = [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]
        p[axis], n[axis] = d, 1.0
        firm.cut_plane(p, n)
firm.subdivide(2)
before = pts(firm)
L.dissolve_loops(firm)
co = np.array(pts(firm))
near_edge = np.sum(np.abs(np.abs(co) - 0.45) < 0.04, axis=1)
T.check("support loops by a firm rounded edge stay: points remain in the band where the edge turns",
        int(np.count_nonzero(near_edge)) >= 24)
T.check("and the form stays within tolerance", farthest(before, firm) <= L.seen() + 1e-6)

keep_all = js.Surface.box((1.0, 1.0, 1.0), cuts=(3, 3, 3)).subdivide(1)
n0 = tris(keep_all)
L.dissolve_loops(keep_all, keep=lambda e: True)
T.equal("`keep` protects loops", tris(keep_all), n0)
cube_s = js.Surface.box((1.0, 1.0, 1.0), cuts=(3, 3, 3)).subdivide(1)
before, n0 = pts(cube_s), tris(cube_s)
L.dissolve_loops(cube_s)
T.check("a smoothed cube sheds the rows on its flat middles (%d of %d)" % (tris(cube_s), n0), tris(cube_s) < n0)
T.check("and keeps its rounded corners within tolerance", farthest(before, cube_s) <= L.seen() + 1e-6)

T.section("flat regions")
cube = js.Surface.box((1.0, 1.0, 1.0), cuts=(3, 3, 3))
for e in cube.bm.edges:
    e.smooth = not (e.is_manifold and e.calc_face_angle(0.0) > math.radians(60))
L.merge_flats(cube)
T.equal("a gridded box with hard corners: each face one face", len(cube.bm.faces), 6)
T.sound("and closed", cube)

T.section("soft chamfer")
prism = kit.prism(kit.UP, kit.rrect(0, 0, 2.0, 1.0, 0.2), 0.0, 0.3)
soft = L.soft_piece(L.soft_chamfer(prism, 0.06, kit.at(kit.UP, 0.3)))
held = L.soft_piece(L.soft_chamfer(kit.prism(kit.UP, kit.rrect(0, 0, 2.0, 1.0, 0.2), 0.0, 0.3), 0.06, kit.at(kit.UP, 0.3), hold=0.04))
hard = kit.Piece.of(kit.slab(kit.UP, kit.rrect(0, 0, 2.0, 1.0, 0.2), 0.0, 0.3, front=0.06, segs=1))
obs = []
for name, piece in (("soft", soft), ("hard", hard), ("held", held)):
    mesh, _ = kit.to_mesh(name, [piece])
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    kit.bake_weighted_normals([ob])
    obs.append(ob)
cs, ch, chd = TP.glb_counts([obs[0]]), TP.glb_counts([obs[1]]), TP.glb_counts([obs[2]])
T.equal("same triangles as the machined chamfer", cs["triangles"], ch["triangles"])
T.check("fewer GLB vertices: a soft chamfer splits nothing (%d against %d)" % (cs["vertices"], ch["vertices"]),
        cs["vertices"] < ch["vertices"])
T.check("held, it still splits less than the machined chamfer (%d)" % chd["vertices"], chd["vertices"] < ch["vertices"])
sharp = sum(1 for e in obs[0].data.edges if e.use_edge_sharp)
T.check("its 90-degree corners stay hard", sharp > 0)


def lean_of_top(ob, inner=0.85):
    """The largest lean of a corner normal on the top, away from the edge (inside `inner` of it)."""
    me = ob.data
    worst = 0.0
    for p in me.polygons:
        if p.normal.z < 0.999:
            continue
        for i in p.loop_indices:
            v = me.vertices[me.loops[i].vertex_index].co
            if abs(v.x) < inner and abs(v.y) < 0.5 * inner / 1.0 - 0.0:
                worst = max(worst, math.degrees(Vector(me.corner_normals[i].vector).angle(Vector((0, 0, 1)))))
    return worst


edge_lean = max(math.degrees(Vector(obs[0].data.corner_normals[i].vector).angle(Vector((0, 0, 1))))
                for p in obs[0].data.polygons if p.normal.z > 0.999 for i in p.loop_indices)
held_lean = max(math.degrees(Vector(obs[2].data.corner_normals[i].vector).angle(Vector((0, 0, 1))))
                for p in obs[2].data.polygons if p.normal.z > 0.999 and all(
                    abs(obs[2].data.vertices[k].co.x) < 0.9 and abs(obs[2].data.vertices[k].co.y) < 0.4 for k in p.vertices)
                for i in p.loop_indices)
T.check("held, the flat inside the ring shades exactly flat (%.2f deg; unheld its edge leans %.0f)" % (held_lean, edge_lean),
        held_lean < 0.5)

T.section("the inspection")
bmc = bmesh.new()
bmesh.ops.create_cube(bmc, size=1.0)
me = bpy.data.meshes.new("cube")
bmc.to_mesh(me)
bmc.free()
cube_ob = bpy.data.objects.new("cube", me)
bpy.context.scene.collection.objects.link(cube_ob)
c = TP.glb_counts([cube_ob])
T.equal("a flat-shaded cube is stored as 24 vertices", c["vertices"], 24)
T.equal("and 12 triangles", c["triangles"], 12)
grid_s = js.Surface.box((1.0, 1.0, 0.2), cuts=(5, 5, 0))
mesh, _ = kit.to_mesh("gridbox", [kit.Piece.of(grid_s.bm)])
gob = bpy.data.objects.new("gridbox", mesh)
bpy.context.scene.collection.objects.link(gob)
kit.bake_weighted_normals([gob])
r = TP.measure_full([gob], "gridbox")
T.equal("a gridded flat box, as built, could be 12 triangles", r["flat_as_built"], 12)
T.check("the reading names places to consider, not defects", "not verdicts" in TP.text(r))

T.section("choosing resolution as it is built (C108): kit.sides")
miss = lambda r, n: r * (1 - math.cos(math.pi / n)) * kit.SEEN
grille = kit.sides(0.53, "hero")
T.check("a 0.53-stud hero form gets no more than the 20 sides the user kept, and misses by under half a pixel",
        grille <= 20 and miss(0.53, grille) < 0.5, f"({grille}, {miss(0.53, grille):.2f} px)")
T.check("a part misses by at most 0.6 px, a hero by at most 0.35 px",
        all(miss(r, kit.sides(r)) <= 0.6 and miss(r, kit.sides(r, "hero")) <= 0.35 for r in (0.05, 0.1, 0.3, 0.6, 1.0, 2.0)))
T.check("floors: 12 for a hero, 8 for a part, 6 under 0.03 studs; a fastener is a hexagon",
        (kit.sides(0.05, "hero"), kit.sides(0.05), kit.sides(0.02), kit.sides(1.0, "fastener")) == (12, 8, 6, 6))
T.check("larger, or seen closer, gets more sides; seen from further, fewer",
        kit.sides(1.0) > kit.sides(0.3) and kit.sides(0.3, seen=120) > kit.sides(0.3) >= kit.sides(0.3, seen=10))
T.check("counts are even", all(kit.sides(r, role) % 2 == 0 for r in (0.04, 0.2, 0.7, 1.5) for role in ("part", "hero")))

T.done()
