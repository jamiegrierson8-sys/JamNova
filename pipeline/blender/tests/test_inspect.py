"""Technical test of jamnova_inspect: the defects a game shows and a turntable picture does not
(C67).

Boxes stand in for the parts of an asset. Each defect is made on purpose and must be found; its
sound neighbour (a face a hair clear, planes that cross at an angle, a closed box, a part that
touches) must not be. With `--out DIR` the pieces are saved there.
"""
import math
import os
import sys
import tempfile

import bmesh
import bpy
import numpy as np
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness
import jamnova_inspect as ji

T = harness.Run("inspect")
out = harness.out_dir()
scratch = tempfile.TemporaryDirectory()
COL = bpy.data.collections.new("JN_inspect_test")
bpy.context.scene.collection.children.link(COL)
FACES = {"+x": (1, 0, 0), "-x": (-1, 0, 0), "+y": (0, 1, 0), "-y": (0, -1, 0), "+z": (0, 0, 1), "-z": (0, 0, -1)}


def box(name, size, at, drop=(), flip=(), tilt=0.0, uv=0.25):
    """A box. `drop` and `flip` name faces by the way they point ("+z"); `tilt` turns it about X
    (degrees); every face gets a square of the texture `uv` on a side."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((*size, 1.0)))
    layer = bm.loops.layers.uv.new("UVMap")
    for face in bm.faces:
        for loop, corner in zip(face.loops, ((0, 0), (uv, 0), (uv, uv), (0, uv))):
            loop[layer].uv = corner
    pointing = lambda face: next(k for k, d in FACES.items() if face.normal.dot(d) > 0.9)          # noqa: E731
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if pointing(f) in drop], context="FACES")
    bmesh.ops.reverse_faces(bm, faces=[f for f in bm.faces if pointing(f) in flip])
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    ob = bpy.data.objects.new(name, mesh)
    ob.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(math.radians(tilt), 4, "X")
    COL.objects.link(ob)
    bpy.context.view_layer.update()
    return ob


def pair(lift, **more):
    """A body 2 x 2 x 1 and a block 1 x 1 x 0.4 let into its top, the block's top `lift` above the body's."""
    return [box("IN_Body", (2, 2, 1), (0, 0, 0.5)), box("IN_Block", (1, 1, 0.4), (0, 0, 0.8 + lift), **more)]


SIZE = 3.0                                                # the body's diagonal: what the default tolerances are fractions of

T.section("surfaces in one plane")
found = ji.overlaps(pair(0.0))
T.equal("two tops in the same plane are found, as one pair", len(found), 1)
if found:
    T.between("over the area they share (the block's top, 1)", found[0]["area"], 0.8, 1.2)
    T.check("with no distance between them", found[0]["gap"][1] < 1e-6, f"({found[0]['gap']})")
    T.equal("facing up", found[0]["normal"], [0.0, 0.0, 1.0])
    T.check("at a place on those tops", abs(found[0]["at"][2] - 1.0) < 1e-6 and max(abs(found[0]["at"][0]), abs(found[0]["at"][1])) <= 0.5)
for lift, label in ((0.0005, "a hair above"), (-0.0005, "a hair below")):
    found = ji.overlaps(pair(lift))
    T.check(f"a top {label} the other (1/6000 of the size) is found too", len(found) == 1 and abs(found[0]["gap"][1] - 0.0005) < 1e-5, f"({found})")
T.equal("one clear of the other by more than the tolerance (1/500 of the size) is not", ji.overlaps(pair(0.006)), [])
T.equal("unless the tolerance asked for is wider", len(ji.overlaps(pair(0.006), gap=0.01)), 1)
T.equal("planes that cross at an angle are not: they are close only along a line", ji.overlaps(pair(0.0, tilt=8.0)), [])
T.equal("faces that meet back to back are not: neither is drawn over the other",
        ji.overlaps([box("IN_Body", (2, 2, 1), (0, 0, 0.5)), box("IN_Block", (1, 1, 0.4), (0, 0, 1.2))]), [])
T.equal("a box alone has none: its own faces share corners", ji.overlaps([box("IN_Body", (2, 2, 1), (0, 0, 0.5))]), [])

T.section("back faces in view")
closed = [box("IN_Closed", (2, 2, 1), (0, 0, 0.5))]
T.equal("a closed box shows none", ji.exposed(closed)["share"], 0.0)
seen = ji.exposed([box("IN_Open", (2, 2, 1), (0, 0, 0.5), drop=("+z",))])
T.check("a box with its top missing shows its inside", seen["share"] > 0.05, f"({seen['share']})")
T.check("mostly from above", seen["worst"][0][0][2] > 0.7, f"({seen['worst'][:2]})")
T.check("and the place is given", len(seen["places"]) == 1 and seen["places"][0]["views"] > 3)
T.equal("the same box seen only from above the horizon, its bottom missing instead, shows none",
        ji.exposed([box("IN_Open", (2, 2, 1), (0, 0, 0.5), drop=("-z",))], above=0.1)["share"], 0.0)
turned = ji.exposed([box("IN_Turned", (2, 2, 1), (0, 0, 0.5), flip=("+x",))])
T.check("a face turned inside out is found, from its own side", turned["share"] > 0.03 and turned["worst"][0][0][0] > 0.5, f"({turned['share']}, {turned['worst'][:2]})")
slit = ji.exposed(pair(0.1, drop=("+z",)))               # the block proud of the body and open at the top
T.check("an opening is charged to the piece seen through it", len(slit["places"]) == 1 and slit["places"][0]["at"][2] > 0.6, f"({slit['places']})")

T.section("room in the texture")
room = ji.texels([box("IN_Big", (2, 2, 2), (0, 0, 1), uv=0.5), box("IN_Small", (1, 1, 1), (3, 0, 0.5), uv=0.05)], texture=1024)
T.near("texels per unit: a 2-unit face on half the texture's width is 256", room["density"], 256.0, 0.5)
T.near("the thinnest piece comes first: a 1-unit face on a twentieth is 51", room["pieces"][0]["density"], 51.2, 0.2)
T.near("with its share of the surface", room["pieces"][0]["share"], 0.2, 1e-6)
T.near("how much of the texture is used is the faces' room added up", room["used"], 6 * 0.25 + 6 * 0.0025, 1e-6)

T.section("pieces touching nothing")
body = lambda: box("IN_Body", (2, 2, 1), (0, 0, 0.5))                                             # noqa: E731
adrift = ji.floating([body(), box("IN_Block", (1, 1, 0.4), (0, 0, 0.9)), box("IN_Adrift", (0.3, 0.3, 0.3), (0, 0, 2.0))])
T.check("a part in the air is found, and only it", len(adrift) == 1 and abs(adrift[0]["at"][2] - 2.0) < 1e-6, f"({adrift})")
T.equal("a part a hair off the surface is not adrift", ji.floating([body(), box("IN_Near", (0.3, 0.3, 0.3), (0, 0, 1.155))]), [])
T.equal("nor one that crosses the surface", ji.floating([body(), box("IN_In", (0.3, 0.3, 0.3), (0, 0, 1.1))]), [])

T.section("everything at once")
sound = ji.inspect(pair(0.1))
T.equal("a sound asset has no findings", sound["findings"], [])
T.equal("it is counted in pieces", (sound["pieces"], sound["triangles"]), (2, 24))
T.near("and measured", sound["size"], math.sqrt(4 + 4 + 1.1 * 1.1), 1e-6)
faulty = [box("IN_Body", (2, 2, 1), (0, 0, 0.5), drop=("-y",)), box("IN_Block", (1, 1, 0.4), (0, 0, 0.8), uv=0.02), box("IN_Adrift", (0.3, 0.3, 0.3), (0, 0, 2.0))]
r = ji.inspect(faulty)
kinds = sorted({note.split(":")[0] for note in r["findings"]})
T.equal("a faulty one has each kind named", kinds, ["a piece touching nothing", "back faces in view", "surfaces in one plane", "thin texture"])
T.check("in words, with the place", "surfaces in one plane" in ji.text(r, "faulty") and "of the box" in ji.text(r))
T.equal("tolerances are the caller's: wide ones pass the same asset's plane and texture",
        sorted({n.split(":")[0] for n in ji.inspect(faulty, overlap_area=2.0, thin=0.01)["findings"]}), ["a piece touching nothing", "back faces in view"])
parts = [box("IN_Under", (2, 2, 1), (0, 0, 0.5)), box("IN_Inset", (1, 1, 0.4), (0, 0, 0.8))]
T.equal("which parts a place belongs to", sorted(ji.owners(parts, (0.0, 0.0, 1.0), 0.01)), ["IN_Inset", "IN_Under"])
T.equal("and only those within reach", ji.owners(parts, (0.95, 0.0, 1.0), 0.01), ["IN_Under"])

T.section("the picture, as a game draws it")
folder = out or scratch.name


def reds(objects, name, **more):
    path = ji.picture(objects, os.path.join(folder, name), views=[("above", (0.2, -0.3, 1)), ("side", (1, -0.4, 0.2))], size=64, per_row=2, **more)
    image = bpy.data.images.load(path)
    px = np.array(image.pixels[:]).reshape(image.size[1], image.size[0], 4)
    bpy.data.images.remove(image)
    red = (px[..., 0] > 0.8) & (px[..., 1] < 0.3) & (px[..., 2] < 0.3)
    mark = (px[..., 0] > 0.8) & (px[..., 1] < 0.3) & (px[..., 2] > 0.6)
    return px.shape[:2], int(red.sum()), int(mark.sum())


shape, red, _ = reds(closed, "inspect-closed.png")
T.equal("two views side by side", shape, (64, 128))
T.equal("a closed box has no red in it", red, 0)
_, red, mark = reds([box("IN_Open", (2, 2, 1), (0, 0, 0.5), drop=("+z",))], "inspect-open.png", marks=[(1.0, -1.0, 1.0)])
T.check("an open one shows its inside red", red > 200, f"({red})")
T.check("and a marked place is dotted", mark >= 20, f"({mark})")

if out:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "inspect-pieces.blend"))
scratch.cleanup()
T.done()
