"""Technical test of jamnova_surface: every operation against a fact it must produce.

Covers, from the list in C55: editing existing surfaces; face extrusion and inset; edge-loop
manipulation; integrated recesses, lips, slopes and protrusions; custom mesh construction;
selective per-edge smoothing and bevelling. With `--out DIR` it saves a row of one-operation
tiles and one housing that uses the operations together (`surface-pieces.blend`).
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness
import jamnova_kit as kit
from pieces import housing
import jamnova_surface as js
from jamnova_surface import Surface

T = harness.Run("surface")
UP, X, Y = (0, 0, 1), (1, 0, 0), (0, 1, 0)


def top(s):
    return s.faces(facing=UP)


def zs(geom):
    return sorted({round(v.co.z, 5) for v in js._verts_of(geom)})


def bounds(s):
    lo = [min(v.co[i] for v in s.bm.verts) for i in range(3)]
    hi = [max(v.co[i] for v in s.bm.verts) for i in range(3)]
    return lo, hi


# ---------------------------------------------------------------------- starting a surface
T.section("construction")
s = Surface.box((2, 2, 2))
T.sound("box", s)
T.near("box volume", s.check()["volume"], 8.0)
s = Surface.box((2, 2, 2), cuts=(1, 2, 0))
c = s.check()
T.sound("box with loops", s)
T.equal("box with loops: faces", c["faces"], 2 * (2 * 3) + 2 * (2 * 1) + 2 * (3 * 1))
T.equal("box with loops: all quads", c["quad_share"], 1.0)
s = Surface.from_data([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0), (0, 0, 1.5)],
                      [(3, 2, 1, 0), (0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)])
T.sound("hand-written pyramid", s)
T.near("pyramid volume", s.check()["volume"], 4 * 1.5 / 3)
ring = lambda r, z, n=8: [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for i in range(n)]
s = Surface.loft([ring(1.0, 0.0), ring(0.6, 0.8), ring(0.9, 1.6)])
T.sound("loft through three sections", s)
T.equal("loft: faces", s.check()["faces"], 8 * 2 + 2)
s = Surface.loft([ring(1.0, 0.0), ring(1.0, 1.0)], caps=False)
T.equal("open tube: open edges", s.check()["open_edges"], 16)
T.check("open tube is reported as not sound", not s.check()["sound"])
for loop_z in (0.0, 1.0):
    s.fill([e for e in s.open_borders() if abs(e.verts[0].co.z - loop_z) < 1e-6])
s.face_outwards()
T.sound("tube with both ends filled", s)
T.near("filled tube volume", s.check()["volume"], 0.5 * 8 * math.sin(2 * math.pi / 8) * 1.0, 1e-4)
s = Surface.grid([[(x, y, 0.1 * x * y) for x in range(4)] for y in range(3)])
T.equal("grid patch: faces", s.check()["faces"], 6)
T.equal("grid patch: open border", s.check()["open_edges"], 10)

T.section("bridge, join, weld")
s = Surface.loft([ring(1.0, 0.0, 6), ring(1.0, 1.0, 6)], caps=False)
s.join(Surface.loft([ring(0.5, 2.0, 6), ring(0.5, 3.0, 6)], caps=False))
lower = [e for e in s.open_borders() if abs(e.verts[0].co.z - 1.0) < 1e-6]
upper = [e for e in s.open_borders() if abs(e.verts[0].co.z - 2.0) < 1e-6]
made = s.bridge(lower, upper)
T.equal("bridge: faces made", len(made), 6)
for loop_z in (0.0, 3.0):
    s.fill([e for e in s.open_borders() if abs(e.verts[0].co.z - loop_z) < 1e-6])
s.face_outwards()
T.sound("two tubes bridged and capped", s)
a = Surface.box((1, 2, 2), centre=(-0.5, 0, 0))
b = Surface.box((1, 2, 2), centre=(0.5, 0, 0))
for part, side in ((a, X), (b, (-1, 0, 0))):
    js.bmesh.ops.delete(part.bm, geom=part.faces(facing=side), context="FACES")
b.tag(b.faces(facing=X), "right")
a.join(b).weld()
T.sound("two open halves joined and welded", a)
T.near("joined halves: volume", a.check()["volume"], 8.0)
T.equal("join keeps the other surface's tags", a.check()["tags"], {"right": 1})

# ---------------------------------------------------------------------- choosing
T.section("selection")
s = Surface.box((2, 2, 2), cuts=(1, 1, 1))
T.equal("faces facing up", len(top(s)), 4)
T.equal("faces in the upper half", len(s.faces(within=((None, None, 0.0), None))), 4 + 8)
T.equal("faces by test", len(s.faces(where=lambda f: f.calc_center_median().x > 0.9)), 4)
T.equal("edges along z", len(s.edges(along=UP)), 16)
T.equal("edges sharper than 60 degrees", len(s.edges(sharper=60)), 24)
T.equal("outline of the top", len(s.edges(border_of=top(s))), 8)
e = s.edge_at((1, 1, 0.5), along=UP)
T.check("edge nearest a point", abs(e.verts[0].co.x - 1) < 1e-6 and abs(e.verts[0].co.y - 1) < 1e-6)
T.equal("ring through an upright edge", len(s.ring(e)), 8)
belt = s.edge_at((1, 0.5, 0), along=Y)
T.equal("loop round the belt", len(s.loop(belt)), 8)
T.equal("loop lies in one plane", zs(s.loop(belt)), [0.0])
s.tag(top(s), "lid")
T.equal("tagged faces found again", len(s.tagged("lid")), 4)

T.section("names")
s = Surface.box((2, 2, 2))
s.tag(top(s), "lid")
s.tag(s.faces(facing=(0, -1, 0)), "door")
s.tag(s.faces(facing=(0, 0, -1)), "base")
s.bevel(s.edges(border_of=top(s)), 0.2)
T.equal("a bevel between named faces invents no name", s.check()["tags"], {"lid": 1, "door": 1, "base": 1})
s.cut_plane((0.3, 0, 0), X)
T.equal("a face that is cut gives its name to each part", s.check()["tags"], {"lid": 2, "door": 2, "base": 2})
s.recess(s.tagged("door"), depth=0.2, margin=0.2)
s.lip(s.tagged("lid"), width=0.1, height=0.1)
T.equal("walls, bands and rims start with no name", s.check()["tags"], {"lid": 2, "door": 2, "base": 2})
T.equal("the named faces are the ones worked on: the door is now the floor of its recess",
        sorted({round(v.co.y, 5) for v in js._verts_of(s.tagged("door"))}), [-0.8])
s.subdivide(1, hold=s.bm.edges)
T.equal("names pass through subdivision", s.check()["tags"], {"lid": 8, "door": 8, "base": 8})
T.sound("named, bevelled, cut, recessed, lipped, subdivided", s)

# ---------------------------------------------------------------------- the two basic moves
T.section("extrude and inset")
s = Surface.box((2, 2, 2))
s.tag(top(s), "lid")
moved, sides = s.extrude(top(s), 0.5)
T.sound("extrude", s)
T.near("extrude: volume", s.check()["volume"], 10.0)
T.equal("extrude: moved face height", zs(moved), [1.5])
T.equal("extrude: side faces", len(sides), 4)
T.equal("extrude keeps the face's tag", len(s.tagged("lid")), 1)
s = Surface.box((2, 2, 2))
inner, band = s.inset(top(s), 0.25)
T.sound("inset", s)
T.near("inset: inner area", sum(f.calc_area() for f in inner), 1.5 * 1.5)
T.equal("inset: band faces", len(band), 4)
T.near("inset: volume unchanged", s.check()["volume"], 8.0)
s = Surface.box((2, 2, 2), cuts=(1, 0, 0))
inner, band = s.inset(top(s), 0.1, each=True)
T.near("inset each face on its own: inner area", sum(f.calc_area() for f in inner), 2 * (0.8 * 1.8))

# ---------------------------------------------------------------------- integrated features
T.section("recess, protrusion, lip, groove")
s = Surface.box((2, 2, 2))
floor, walls, border = s.recess(top(s), depth=0.3, margin=0.25)
T.sound("recess, upright walls", s)
T.near("recess: volume", s.check()["volume"], 8.0 - 1.5 * 1.5 * 0.3)
T.equal("recess: floor height", zs(floor), [0.7])
T.equal("recess: walls and border", (len(walls), len(border)), (4, 4))
s = Surface.box((2, 2, 2))
floor, walls, border = s.recess(top(s), depth=0.3, margin=0.25, slope=0.1)
frustum = 0.3 / 3 * (1.5 ** 2 + 1.3 ** 2 + 1.5 * 1.3)
T.sound("recess, sloped walls", s)
T.near("sloped recess: volume", s.check()["volume"], 8.0 - frustum)
T.near("sloped recess: floor area", sum(f.calc_area() for f in floor), 1.3 * 1.3)
s = Surface.box((2, 2, 2))
cap, walls, border = s.protrude(top(s), height=0.2, margin=0.5)
T.sound("protrusion", s)
T.near("protrusion: volume", s.check()["volume"], 8.0 + 1.0 * 0.2)
s = Surface.box((2, 2, 2))
cap, walls, border = s.protrude(top(s), height=0.2, margin=0.5, taper=0.1)
T.sound("tapered protrusion", s)
T.near("tapered protrusion: volume", s.check()["volume"], 8.0 + 0.2 / 3 * (1.0 + 0.64 + 0.8))
s = Surface.box((2, 2, 2))
inside, rim, walls = s.lip(top(s), width=0.2, height=0.1)
T.sound("lip", s)
T.near("lip: volume", s.check()["volume"], 8.0 + (4.0 - 1.6 * 1.6) * 0.1)
T.equal("lip: rim height and tray height", (zs(rim), zs(inside)), ([1.1], [1.0]))
s = Surface.box((2, 2, 2), cuts=(0, 0, 1))
belt = s.loop(s.edge_at((1, 0, 0), along=Y))
made = s.groove(belt, width=0.1, depth=0.05)
c = s.check()
T.sound("groove round the belt", s)
# a V of width 0.1 and depth 0.05 all the way round, as deep at the corners as along the sides
T.near("groove: volume removed", 8.0 - c["volume"], 8 * (0.05 - (1 - 0.95 ** 3) / 3))
T.equal("groove: its borders, its middle and the corners it crosses are hard", c["hard_edges"], 8 + 4 + 8)
s = Surface.box((2, 2, 2), cuts=(0, 0, 1))
s.groove([s.edge_at((1, 0, 0), along=Y)], width=0.1, depth=0.05)
T.sound("groove along one edge only", s)
T.near("groove along one edge only: full depth to both ends, which close square", 8.0 - s.check()["volume"],
       0.5 * 0.1 * 0.05 * 2, 1e-5)
s = Surface.loft([ring(1.0, 0.0, 24), ring(1.0, 1.0, 24), ring(1.0, 2.0, 24)])
s.groove(s.loop(s.edge_at((1, 0, 1), along=Y, angle=30)), width=0.1, depth=0.05)
T.sound("groove round a cylinder", s)
T.equal("groove on a round body: hard along it, smooth across it", s.check()["hard_edges"], 3 * 24)

# ---------------------------------------------------------------------- edge loops
T.section("edge loops")
s = Surface.box((2, 2, 2))
made = s.cut_plane((0, 0, 0.25), UP)
T.sound("plane cut", s)
T.equal("plane cut: new edges at the plane", (len(made), zs(made)), (4, [0.25]))
s = Surface.box((2, 2, 2))
e = s.edge_at((1, 1, 0), along=UP)
loops = s.loop_cut(e, at=0.25, towards=UP)
T.sound("loop cut", s)
T.equal("loop cut: a quarter of the way up", (len(loops[0]), zs(loops[0])), (4, [-0.5]))
s = Surface.box((2, 2, 2))
loops = s.loop_cut(s.edge_at((1, 1, 0), along=UP), at=[0.75, 0.25], towards=UP)
T.equal("two loop cuts, returned in the order asked", [zs(l) for l in loops], [[0.5], [-0.5]])
T.equal("two loop cuts: faces", s.check()["faces"], 4 * 3 + 2)
s = Surface.box((2, 2, 2))
s.scale(top(s), (0.5, 0.5, 1.0))                      # a frustum: the upright edges now lean
loops = s.loop_cut(s.edge_at((0.75, 0.75, 0), along=(0.25, 0.25, -1), angle=30), at=0.5, towards=UP)
T.equal("loop cut on leaning edges: halfway along each", zs(loops[0]), [0.0])
T.near("loop cut on leaning edges: follows the taper", max(v.co.x for v in js._verts_of(loops[0])), 0.75)
s = Surface.box((2, 2, 2), cuts=(0, 0, 1))
belt = s.loop(s.edge_at((1, 0, 0), along=Y))
s.slide(belt, 0.5, towards=UP)
T.equal("slide: halfway to the top", zs(belt), [0.5])
T.near("slide: volume unchanged", s.check()["volume"], 8.0)
s.scale(belt, (0.7, 0.7, 1.0))
T.sound("a loop scaled in: a waist", s)
T.check("waist: narrower than the body", s.check()["volume"] < 8.0)

# ---------------------------------------------------------------------- shaping
T.section("move, scale, rotate, shear, taper, flatten, mirror")
s = Surface.box((2, 2, 2))
s.shear(s.bm.verts, along=UP, by=(0.5, 0, 0))
T.sound("shear", s)
T.near("shear keeps the volume", s.check()["volume"], 8.0)
T.near("shear: the top has moved over", bounds(s)[1][0], 1.5)
s = Surface.box((2, 2, 2))
s.shear(top(s), along=X, by=(0, 0, -0.6))               # the top slopes down towards +x
T.sound("sloped top", s)
T.near("sloped top: volume", s.check()["volume"], 8.0 - 0.5 * 0.6 * 2 * 2)
slope = top(s)[0].normal
T.near("sloped top: angle", math.degrees(math.atan2(slope.x, slope.z)), math.degrees(math.atan(0.6 / 2)), 1e-3)
s = Surface.box((2, 2, 2))
s.taper(s.bm.verts, along=UP, to=0.5)
T.sound("taper", s)
T.near("taper: volume of the frustum", s.check()["volume"], 2 / 3 * (4 + 1 + 2))
s = Surface.box((2, 2, 2))
s.taper(s.bm.verts, along=UP, to=0.5, axes=X)
T.near("taper across one direction only", s.check()["volume"], 2 * 2 * (2 + 1) / 2)
s = Surface.box((2, 2, 2))
s.move(top(s), (0, 0, 0.5))
T.near("move: volume", s.check()["volume"], 10.0)
s.rotate(top(s), 45, UP)
T.near("rotate a face: its corners turn about its middle", max(v.co.x for v in js._verts_of(top(s))), math.sqrt(2))
s = Surface.box((2, 1, 1), centre=(0, 0, 0.5))
s.rotate(s.bm.verts, 90, Y, pivot=(0, 0, 0))
T.sound("rotate the whole", s)
T.equal("rotate the whole: what lay along x now stands", [round(x, 5) for x in bounds(s)[0] + bounds(s)[1]],
        [0.0, -0.5, -1.0, 1.0, 0.5, 1.0])
s = Surface.box((2, 2, 2), cuts=(1, 1, 0))
middle = [v for v in s.bm.verts if abs(v.co.x) < 1e-6 and abs(v.co.y) < 1e-6 and v.co.z > 0]
s.move(middle, (0, 0, 0.4))
T.near("a point moved: the top is now a low pyramid", bounds(s)[1][2], 1.4)
T.check("a point moved: the solid has grown", s.check()["volume"] > 8.2)
s.flatten(top(s), (0, 0, 1), UP)
T.near("flatten: planar again", s.check()["volume"], 8.0)
s = Surface.box((1, 2, 2), centre=(0.5, 0, 0))
s.protrude(s.faces(facing=X), height=0.3, margin=0.4)
half = s.check()["volume"]
s.mirror("X")
c = s.check()
T.sound("mirror", s)
T.near("mirror: twice the half", c["volume"], 2 * half)
T.near("mirror: symmetric", bounds(s)[0][0], -bounds(s)[1][0])
T.equal("mirror: no face left on the plane", len([f for f in s.bm.faces if all(abs(v.co.x) < 1e-6 for v in f.verts)]), 0)

# ---------------------------------------------------------------------- edges and shading
T.section("selective bevel and per-edge shading")
s = Surface.box((2, 2, 2))
rim = s.edges(border_of=top(s))
made = s.bevel(rim, 0.2, shade="hard")
c = s.check()
T.sound("bevel of four chosen edges", s)
T.equal("bevel: only the chosen edges", (len(made), c["faces"]), (4, 10))
T.near("bevel: volume", c["volume"], 8.0 - (4 * 0.02 * 2 - 4 * 0.2 ** 3 / 3) + 0.0, 2e-3)
T.equal("hard bevel: its two borders are hard lines", c["hard_edges"], 8)
s = Surface.box((2, 2, 2))
s.bevel(s.edges(border_of=top(s)), 0.2, shade="soft")
T.equal("soft bevel: no hard line", s.check()["hard_edges"], 0)
s = Surface.box((2, 2, 2))
s.bevel(s.edges(border_of=top(s)), 0.2, segments=3, shade="soft")
T.sound("three-segment bevel", s)
s = Surface.box((2, 2, 2))
s.sharp_by_angle(30)
T.equal("angle rule as a starting point", s.check()["hard_edges"], 12)
s.soft(s.edges(along=UP))
T.equal("exceptions made soft", s.check()["hard_edges"], 8)
mesh = s.mesh("shade-test")
T.equal("the mesh carries exactly those hard edges", sum(1 for e in mesh.edges if e.use_edge_sharp), 8)
T.check("every face of the mesh is smooth-shaded", all(p.use_smooth for p in mesh.polygons))
T.check("modelling aids do not travel with the mesh", "crease_edge" not in mesh.attributes and "jn_tag" in mesh.attributes)

T.section("subdivision with held edges")
s = Surface.box((2, 2, 2))
s.subdivide(2)
T.sound("subdivided box", s)
T.check("with no edge held it rounds off", bounds(s)[1][0] < 0.9)
s = Surface.box((2, 2, 2))
s.tag(top(s), "lid")
s.sharp(s.edges(border_of=top(s)))
s.subdivide(2, hold=s.bm.edges)
c = s.check()
T.near("with every edge held it keeps its corners", bounds(s)[1][0], 1.0)
T.equal("subdivision: faces", c["faces"], 6 * 16)
T.equal("subdivision keeps tags", c["tags"], {"lid": 16})
T.equal("subdivision keeps hard edges", c["hard_edges"], 4 * 4)
s = Surface.box((2, 2, 2))
base = s.faces(facing=(0, 0, -1))
s.subdivide(2, hold=s.edges(border_of=base))
lo, hi = bounds(s)
T.check("held base loop, free top: the base stays in its plane and the top rounds",
        abs(lo[2] + 1.0) < 1e-4 and hi[2] < 0.95, f"({lo}, {hi})")
T.check("a held loop still rounds its own corners", hi[0] < 0.97, f"({hi})")
s = Surface.box((2, 2, 2))
base = s.faces(facing=(0, 0, -1))
s.subdivide(2, hold=s.edges(border_of=base) + s.verts(of=base))
lo, hi = bounds(s)
T.check("with its corner points held too the base keeps its outline",
        abs(hi[0] - 1.0) < 1e-4 and abs(lo[2] + 1.0) < 1e-4 and hi[2] < 0.95, f"({lo}, {hi})")

# ---------------------------------------------------------------------- booleans
T.section("booleans with cleanup")
s = Surface.box((2, 2, 2))
s.tag(s.faces(facing=(0, 0, -1)), "base")
cutter = Surface.box((1, 1, 1), centre=(1, 1, 1))
cutter.tag(cutter.faces(facing=(0, 0, -1)), "floor")
s.carve(cutter, tag="notch")
c = s.check()
T.sound("carve", s)
T.near("carve: volume", c["volume"], 8.0 - 0.125)
T.equal("carve keeps both surfaces' tags and names what else the cut left", c["tags"], {"base": 1, "floor": 1, "notch": 2})
T.near("carve: the named faces are the notch's walls", sum(f.calc_area() for f in s.tagged("notch")), 2 * 0.25)
T.equal("carve: the notch's floor faces up", zs(s.tagged("floor")), [0.5])
T.check("carve leaves no face with more than four sides it cannot handle", all(len(f.verts) <= 6 for f in s.bm.faces))
s = Surface.box((2, 2, 2))
s.union(Surface.box((1, 1, 1), centre=(1, 1, 1)))
T.sound("union", s)
T.near("union: volume", s.check()["volume"], 8.0 + 1.0 - 0.125)

# ---------------------------------------------------------------------- checking and output
T.section("check and output")
s = Surface.box((2, 2, 2))
js.bmesh.ops.reverse_faces(s.bm, faces=s.bm.faces[:])
T.check("inside-out is reported", s.check()["faces_outwards"] is False and not s.check()["sound"])
s.face_outwards()
T.sound("turned the right way out", s)
s = Surface.box((2, 2, 2))
s.recess(top(s), depth=0.3, margin=0.25, slope=0.1)
s.sharp_by_angle(30)
ob = s.object("JN_test_object", collection="JN_test")
T.equal("object: triangles as counted", sum(len(p.vertices) - 2 for p in ob.data.polygons), s.triangles())
T.check("object: weighted normals baked", ob.data.has_custom_normals)
T.check("the surface is still editable after output", s.check()["sound"])
s = Surface.box((2, 2, 2))
s.sharp(s.edges(border_of=top(s)))
piece = s.piece()
T.check("a kit Piece", isinstance(piece, kit.Piece) and piece.soft and len(piece.sharp) == 4)
mesh, tris = kit.to_mesh("piece-test", [piece])
T.equal("through the kit: only the marked edges are hard", sum(1 for e in mesh.edges if e.use_edge_sharp), 4)
T.equal("through the kit: triangles", tris, 12)
report = kit.build_objects("JN_test_kit", {"Body": [piece, kit.prism(kit.UP, kit.rect(3, 0, 1, 1), 0, 1)]})
T.equal("a surface and a kit solid in one kit object", report, {"Body": 24})


# ---------------------------------------------------------------------- pieces to look at
def tiles():
    """One operation per tile, each on the same box, so a capture shows what each does."""
    made = {}

    def tile(name, build):
        s = Surface.box((1.6, 1.6, 1.0), centre=(0, 0, 0.5))
        build(s)
        s.clean()
        made[name] = s

    def base_shade(s):
        s.sharp_by_angle(30)

    tile("01 extrude", lambda s: (s.inset(top(s), 0.35), s.extrude(top(s), 0.35), base_shade(s)))
    tile("02 inset", lambda s: (s.inset(top(s), 0.25, depth=-0.06), base_shade(s)))
    tile("03 recess", lambda s: (s.recess(top(s), 0.3, margin=0.22), base_shade(s)))
    tile("04 sloped recess", lambda s: (s.recess(top(s), 0.3, margin=0.22, slope=0.22), base_shade(s)))
    tile("05 protrusion", lambda s: (s.protrude(top(s), 0.25, margin=0.4, taper=0.12), base_shade(s)))
    tile("06 lip", lambda s: (s.lip(top(s), 0.16, 0.14, margin=0.1), base_shade(s)))

    def grooved(s):
        s.cut_plane((0, 0, 0.6), UP)
        s.groove(s.loop(s.edge_at((0.8, 0, 0.6), along=Y)), 0.09, 0.05)
        base_shade(s)
    tile("07 groove", grooved)

    def waist(s):
        loops = s.loop_cut(s.edge_at((0.8, 0.8, 0.5), along=UP), at=[0.35, 0.7], towards=UP)
        s.scale(loops[0], (0.72, 0.72, 1.0))
        s.scale(top(s), (0.85, 0.85, 1.0))
        base_shade(s)
    tile("08 loop cuts", waist)
    tile("09 slope", lambda s: (s.shear(top(s), along=X, by=(0, 0, -0.5)), base_shade(s)))
    tile("10 taper", lambda s: (s.taper(s.bm.verts, along=UP, to=0.55, pivot=(0.8, 0, 0)), base_shade(s)))

    def bevels(s):
        base_shade(s)
        s.bevel(s.edges(border_of=top(s), within=((None, None, None), (None, 0.0, None))), 0.22, shade="hard")
        s.bevel(s.edges(along=UP, within=((None, 0.0, None), None)), 0.3, segments=3, shade="soft")
    tile("11 bevels hard and soft", bevels)

    def held(s):
        s.extrude(top(s), 0.01)
        s.subdivide(2, hold=s.edges(border_of=s.faces(facing=(0, 0, -1))))
        s.sharp(s.edges(border_of=s.faces(facing=(0, 0, -1))))
    tile("12 subdivision, base held", held)

    def mirrored(s):
        s.cut_plane((0.3, 0, 0), X)
        s.protrude(s.faces(facing=UP, within=((0.3, None, None), None)), 0.3, margin=0.12, taper=0.08)
        s.mirror("X")
        base_shade(s)
    tile("13 mirror", mirrored)

    def carved(s):
        s.carve(Surface.loft([ring(0.45, -0.2, 16), ring(0.45, 1.4, 16)]))
        base_shade(s)
        s.soft(s.edges(along=UP, where=lambda e: abs(math.hypot(e.verts[0].co.x, e.verts[0].co.y) - 0.45) < 0.01))
    tile("14 carve", carved)
    return made


T.section("the operations together")
pieces = tiles()
for name, s in pieces.items():
    T.sound(f"tile {name}", s)
h = housing()
state = h.check()
T.sound("housing", h)
# the front became the screen and the deck the socket; the rear is what is left between the vents
T.equal("housing: its named regions", state["tags"],
        {"front": 0, "deck": 0, "rear": 5, "screen": 1, "bezel": 4, "socket": 1, "vents": 4})
T.equal("housing: four vents", len(h.tagged("vents")), 4)
print(f"[surface] housing: {h.triangles()} triangles, {state['quad_share']:.0%} quads, tags {state['tags']}")

out = harness.out_dir()
if out:
    for i, (name, s) in enumerate(pieces.items()):
        ob = s.object(f"SF_{name}", collection="JN_surface_tiles")
        ob.location = ((i % 7) * 2.3, -(i // 7) * 2.6, 0)
    ob = h.object("SF_housing", collection="JN_surface_housing")
    ob.location = (0, -6.5, 0)
    for name in ("JN_test", "JN_test_kit"):
        col = bpy.data.collections.get(name)
        for o in list(col.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(col)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "surface-pieces.blend"))

T.done()
