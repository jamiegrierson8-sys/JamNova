"""Technical test of jamnova_paint: parts coloured from a swatch image, painted down to one mesh
with one texture of its own (C62).

Four boxes stand in for a kit-built asset: a body, a core buried inside it, a post standing on it
and a lamp beside the post. Each check is a measured fact: which faces were removed, what colour a
texel started as, where a projected picture landed, where shadow, caught edges and spilled light
fell, and what the finished objects carry. With `--out DIR` the finished piece is saved there.
"""
import os
import sys
import tempfile

import bmesh
import bpy
import numpy as np
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness
import jamnova_bake as bake
import jamnova_paint as paint
from jamnova_kit import Frame

T = harness.Run("paint")
COL = "JN_paint_test"
out = harness.out_dir()
scratch = tempfile.TemporaryDirectory()
folder = out or scratch.name
SCALE = 0.5                                              # the build's scale: authored units are twice the size built
RED, BLUE, GREEN, WHITE = (0.8, 0.1, 0.1), (0.1, 0.2, 0.8), (0.1, 0.7, 0.2), (0.9, 0.9, 0.9)


def swatches():
    """Four columns of plain colour, as the kit's atlas has cells."""
    image = bpy.data.images.new("PT_swatches", 64, 16)
    image.colorspace_settings.name = "sRGB"
    px = np.ones((16, 64, 4), dtype=np.float32)
    for k, colour in enumerate((RED, BLUE, GREEN, WHITE)):
        px[:, k * 16:(k + 1) * 16, :3] = colour
    image.pixels.foreach_set(px.ravel())
    return image


def part(name, size, at, column):
    """A box whose every UV points into one column of the swatches."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(at) @ Matrix.Diagonal((*size, 1.0)))
    uv = bm.loops.layers.uv.new("swatch")
    for face in bm.faces:
        for loop in face.loops:
            loop[uv].uv = (column * 0.25 + 0.125, 0.5)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    ob = bpy.data.objects.new(name, mesh)
    col = bpy.data.collections.get(COL) or bpy.data.collections.new(COL)
    if COL not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(col)
    col.objects.link(ob)
    return ob


image = swatches()
parts = [part("PT_Body", (2.0, 2.0, 1.0), (0.0, 0.0, 0.5), 0), part("PT_Core", (0.4, 0.4, 0.4), (0.0, 0.0, 0.5), 1),
         part("PT_Post", (0.4, 0.4, 1.0), (0.5, 0.0, 1.5), 1), part("PT_Lamp", (0.3, 0.3, 0.2), (-0.6, 0.0, 1.1), 2)]
bpy.context.view_layer.update()
before = sorted(o.name for o in bpy.data.objects)

T.section("joining, removing what is buried, unwrapping")
p = paint.Painter(parts, "PT_whole", image, size=512, scale=SCALE, weights={"Lamp": 2.0})
T.equal("the parts are left as they were", [len(o.data.polygons) for o in parts], [6, 6, 6, 6])
T.equal("buried faces are removed: the core's six, the post's foot, the lamp's foot", p.culled, 8)
T.equal("the whole keeps the rest", len(p.ob.data.polygons), 16)
T.check("nothing overlaps in the texture and all of it lies inside", p.report["overlap"] < 0.005 and p.report["inside"], f"({p.report})")
T.check("no part of the surface is left without room", p.report["collapsed"] == 0, f"({p.report})")
room = lambda name: p.part(name).sum()                                                    # noqa: E731
lamp_area, post_area = 0.3 * 0.3 + 4 * 0.3 * 0.2, 0.4 * 0.4 + 4 * 0.4 * 1.0
T.between("a part given weight 2 gets about four times the room for its area", (room("Lamp") / lamp_area) / (room("Post") / post_area), 3.0, 5.0)
try:
    p.part("Nothing")
    missing = False
except KeyError:
    missing = True
T.check("asking for a part that is not there is an error", missing)

T.section("what every texel knows")
body, post, lamp = p.part("Body"), p.part("Post"), p.part("Lamp")
for label, mask, colour in (("body", body, RED), ("post", post, BLUE), ("lamp", lamp, GREEN)):
    T.check(f"the {label}'s texels start as the colour its swatch gave it", np.abs(p.base[mask].mean(axis=0) - colour).max() < 0.02, f"({p.base[mask].mean(axis=0)})")
T.near("positions are in the build's own units: the body is 4 across", float(p.P[body][:, 0].max() - p.P[body][:, 0].min()), 4.0, 0.05)
top = body & p.facing((0, 0, 1), 0.9)
T.near("the body's top lies at height 2", float(p.P[top][:, 2].mean()), 2.0, 0.01)
T.check("texels facing +X are found by direction", np.allclose(p.P[body & p.facing((1, 0, 0), 0.9)][:, 0], 2.0, atol=0.01))

T.equal("mixing two plain colours by an amount per texel gives a colour per texel",
        paint.mix(np.array(RED), np.array(BLUE), np.zeros((4, 5))).shape, (4, 5, 3))

T.section("a picture laid on by projection")
FX = Frame((0, 0, 0), (1, 0, 0))                          # across is +Y, up is +Z
pic = np.zeros((8, 16, 4))
pic[..., 3] = 1.0
pic[:, :8, :3], pic[:, 8:, :3] = (1.0, 1.0, 0.0), (1.0, 0.0, 1.0)
side = body & p.facing((1, 0, 0), 0.9)
covered = p.decal(side, FX, 0.0, 1.0, 2.0, 1.0, pic)
y, z = p.P[..., 1], p.P[..., 2]
left, right = side & (y < -0.2) & (y > -0.9) & (np.abs(z - 1.0) < 0.4), side & (y > 0.2) & (y < 0.9) & (np.abs(z - 1.0) < 0.4)
outside = side & (np.abs(y) > 1.2)
T.check("its left half lands on the left", np.abs(p.colour[left].mean(axis=0) - (1, 1, 0)).max() < 0.03, f"({p.colour[left].mean(axis=0)})")
T.check("its right half lands on the right", np.abs(p.colour[right].mean(axis=0) - (1, 0, 1)).max() < 0.03, f"({p.colour[right].mean(axis=0)})")
T.check("outside its size nothing changes", np.allclose(p.colour[outside], p.base[outside]) and not covered[outside].any())
T.check("and no other face is touched", np.allclose(p.colour[body & ~side], p.base[body & ~side]))

T.section("shadow, edges, light")
x, y = p.P[..., 0], p.P[..., 1]
foot = np.maximum(np.abs(x - 1.0), np.abs(y)) - 0.4                                    # distance from the post's foot, authored
near, far = top & (foot > 0.02) & (foot < 0.15), top & (foot > 0.8) & (x < 1.6) & (np.abs(y) > 1.0) & (np.abs(y) < 1.6)
T.check("the bake finds the hollow where the post meets the body", p.ao[near].mean() < p.ao[far].mean() - 0.15, f"({p.ao[near].mean()}, {p.ao[far].mean()})")
was = p.colour.copy()
p.occlude(0.8, tint=(0.3, 0.3, 0.5))
T.check("painted shadow darkens the hollow and leaves open surface nearly alone",
        p.colour[near].mean() < was[near].mean() * 0.9 and p.colour[far].mean() > was[far].mean() * 0.95)
T.check("and goes towards its tint, not grey", (p.colour[near][:, 2] / p.colour[near][:, 0]).mean() > (was[near][:, 2] / was[near][:, 0]).mean() * 1.03)
was = p.colour.copy()
p.edges(0.10, 0.5, mask=body)
rim, field = top & (p.edge < 0.03), top & (p.edge > 0.4) & (foot > 0.5)
T.check("edges that stick out are found, and are lighter after", rim.any() and field.any() and p.colour[rim].mean() > was[rim].mean() + 0.05
        and np.allclose(p.colour[field], was[field]))
was = p.colour.copy()
p.colour[lamp] = p.base[lamp]
p.spill(lamp, (0.2, 1.0, 0.2), radius=0.3, amount=0.6, onto=body)
by_lamp = np.maximum(np.abs(x + 1.2), np.abs(y)) - 0.3
lit, unlit = top & (by_lamp > 0.02) & (by_lamp < 0.15), top & (x > 1.0) & (foot > 0.5)
T.check("light spills from a lit part onto what is near, in its colour, and not far away",
        (p.colour[lit][:, 1] - was[lit][:, 1]).mean() > 0.10 and np.abs(p.colour[unlit] - was[unlit]).max() < 0.02
        and np.allclose(p.colour[lamp], p.base[lamp]))

T.section("the finished article")
main, neon = p.finish(folder, "paint-test", out=256, split={"Neon": ["Lamp"]}, collection=COL)
T.equal("one mesh, and the part split off as another", (main.name, neon.name), ("PT_whole", "PT_whole_Neon"))
T.equal("the split takes exactly the lamp's faces", (len(neon.data.polygons), len(main.data.polygons)), (5, 11))
T.check("both stay where the parts were", main.matrix_world == neon.matrix_world and abs(max(v.co.z for v in neon.data.vertices) - 1.2) < 1e-5)
T.equal("only the painted UVs remain", [[l.name for l in o.data.uv_layers] for o in (main, neon)], [["paint"], ["paint"]])
T.equal("one material each, the same one", [[m.name for m in o.data.materials] for o in (main, neon)], [["JamNova_paint-test"]] * 2)
written = bpy.data.images.load(os.path.join(folder, "paint-test.png"))
T.equal("the texture is written at the size asked for", tuple(written.size), (256, 256))
px = bake.pixels(written)[..., :3]
T.check("and carries the painting: yellow and magenta from the picture are in it",
        (np.abs(px - (1, 1, 0)).max(axis=2) < 0.08).sum() > 50 and (np.abs(px - (1, 0, 1)).max(axis=2) < 0.08).sum() > 50)
report = bake.glb_report(bake.export_glb([main, neon], os.path.join(folder, "paint-test.glb"), tangents=False))
T.equal("both export, with one texture between them", (sorted(report["nodes"]), len(report["images"])), (["PT_whole", "PT_whole_Neon"], 1))
again = paint.Painter(parts, "PT_whole", image, size=256, scale=SCALE)
T.check("painting again replaces the finished objects rather than adding to them",
        sorted(o.name for o in bpy.data.objects) == sorted(before + ["PT_whole"]), f"({sorted(o.name for o in bpy.data.objects)})")
stray = sorted(b.name for group in (bpy.data.scenes, bpy.data.objects, bpy.data.meshes, bpy.data.worlds) for b in group if b.name.startswith("_jn"))
T.check("no working data is left behind", [s.name for s in bpy.data.scenes] == ["Scene"] and not stray, f"({stray})")

if out:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "paint-pieces.blend"))
scratch.cleanup()
T.done()
