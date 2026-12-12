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

T.section("materials")
m = paint.Painter(parts, "PT_materials", image, size=512, scale=SCALE)      # positions are in authored units: the body is 4 x 4 x 2
mb, mx, my, mz = m.part("Body"), m.P[..., 0], m.P[..., 1], m.P[..., 2]
mtop, others = mb & m.facing((0, 0, 1), 0.9), m.mask & ~mb
fresh = m.colour.copy()


def changed(name, fn, where):
    """Run one material on the body: it must change the texels given, stay a colour, and touch nothing else."""
    m.colour[:] = fresh
    fn()
    d = np.abs(m.colour - fresh).max(axis=-1)
    T.check(f"{name} changes what it is given and nothing else", d[where].mean() > 0.01 and d[others].max() == 0.0
            and m.colour[m.mask].min() >= 0.0 and m.colour[m.mask].max() <= 1.0, f"({d[where].mean()}, {d[others].max()})")
    return luma(m.colour)


luma = paint.luma
fr_top = Frame((0.0, 0.0, 2.0), (0, 0, 1), up=(0, 1, 0))
side = mb & m.facing((0, -1, 0), 0.9)
got = changed("wood", lambda: paint.wood(m, mb, axis=0), mb)
rows = [got[side & (np.abs(mz - z) < 0.06)] for z in np.linspace(0.4, 1.6, 4)]
cols = [got[side & (np.abs(mx - x) < 0.06)] for x in np.linspace(-1.5, 1.5, 4)]
T.check("wood's grain runs along its axis: tone varies less along it than across it",
        np.mean([r.std() for r in rows]) < np.mean([c.std() for c in cols]), f"({np.mean([r.std() for r in rows])}, {np.mean([c.std() for c in cols])})")
changed("leather", lambda: paint.leather(m, mb), mb)
changed("brushed metal", lambda: paint.brushed(m, mb, axis=0, amount=0.3), mb)
changed("turning marks", lambda: paint.turned(m, mtop, fr_top, amount=0.4, cell=0.2), mtop)
got = changed("ribs", lambda: paint.ribs(m, side, axis=2, pitch=0.5), side)
T.check("ribs are dark bands across the axis, one to a pitch",
        got[side & (np.abs(mz - 0.625) < 0.05)].mean() < got[side & (np.abs(mz - 0.875) < 0.05)].mean() * 0.8)
m.colour[:] = fresh
paint.patina(m, mb, colour=(0.2, 0.9, 0.2), amount=0.9, cell=0.05)
d = np.abs(m.colour - fresh).max(axis=-1)
hollow, open_ = mb & (m.ao < 0.7), mb & (m.ao > 0.97)
T.check("patina gathers in hollows and leaves open surface alone", hollow.any() and d[hollow].max() > 0.03 and d[open_].max() < 1e-6,
        f"({d[hollow].max() if hollow.any() else None}, {d[open_].max()})")
got = changed("a painted seam", lambda: paint.seam(m, mtop, mx, 0.8, width=0.12), mtop & (np.abs(mx - 0.8) < 0.05))
T.check("a seam is a dark line with a light one beside it, and nothing further off",
        got[mtop & (np.abs(mx - 0.8) < 0.04)].mean() < luma(fresh)[mtop].mean() * 0.7
        and got[mtop & (np.abs(mx - 1.004) < 0.04)].mean() > luma(fresh)[mtop].mean() * 1.05
        and np.allclose(m.colour[mtop & (np.abs(mx - 0.8) > 0.5)], fresh[mtop & (np.abs(mx - 0.8) > 0.5)]))
got = changed("gloss", lambda: paint.gloss(m, mb, (0, 0, 1)), mtop)
T.check("gloss lights what faces its direction and not what faces away", np.allclose(m.colour[side], fresh[side], atol=1e-6))
got = changed("streaks", lambda: paint.streaks(m, mtop, fr_top, 0.0, 0.0, [(90, 20, 0.5), (-90, 20, -0.5)]), mtop)
tx, ty, _ = m.plane(fr_top)
ang = np.degrees(np.arctan2(ty, tx))
T.check("streaks lighten at one angle and darken at another", got[mtop & (np.abs(ang - 90) < 8)].mean() > luma(fresh)[mtop].mean() * 1.1
        and got[mtop & (np.abs(ang + 90) < 8)].mean() < luma(fresh)[mtop].mean() * 0.9)
m.colour[:] = fresh
paint.bounce(m, m.mask, amount=0.5)
under = m.mask & m.facing((0, 0, -1), 0.9)
T.check("bounced light reaches only what faces down", (not under.any() or (m.colour[under] - fresh[under]).mean() > 0.02)
        and np.allclose(m.colour[mtop], fresh[mtop]) and np.allclose(m.colour[side], fresh[side]))
for o in [o for o in bpy.data.objects if o.name.startswith("PT_materials")]:
    bpy.data.objects.remove(o)

T.section("a face that shows only a little is kept (C67)")
# A lid let into a tray between walls: the tray's top shows only as the floor of a narrow seam
# round the lid, the lid's underside not at all. A game draws nothing where a face is missing.
SX = 5.0
seam_parts = [part("PS_Tray", (2.0, 2.0, 0.5), (SX, 0.0, 0.25), 0), part("PS_Lid", (1.9, 1.9, 0.3), (SX, 0.0, 0.65), 1)] + [
    part(f"PS_Wall{k}", (0.2, 2.4, 0.8) if dx else (2.4, 0.2, 0.8), (SX + dx * 1.1, dy * 1.1, 0.4), 2) for k, (dx, dy) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1)))]
bpy.context.view_layer.update()
q = paint.Painter(seam_parts, "PS_whole", image, size=256, scale=SCALE, margin=0.04)     # a wide margin packs these large pieces in seconds
faces = [(f.center.z, f.normal.z, f.area) for f in q.ob.data.polygons]
T.check("the floor of the seam stays whole, though nine tenths of it is covered",
        any(abs(z - 0.5) < 1e-5 and n > 0.9 and abs(a - 4.0) < 1e-4 for z, n, a in faces), f"({q.culled} removed)")
T.check("the lid's underside, which nothing sees, still goes", not any(abs(z - 0.5) < 1e-5 and n < -0.9 for z, n, a in faces) and q.culled >= 1, f"({q.culled} removed)")
for o in seam_parts + [q.ob]:
    bpy.data.objects.remove(o)

T.section("a see-through part hides nothing (C69)")
# A block inside a closed case. An ordinary case buries it; a case named as clear (a pane of
# glass in the game) leaves it whole, casts no painted shadow on it, and is itself left alone.
GX = -6.0
glass_parts = [part("PG_Thing", (0.6, 0.6, 0.6), (GX, 0.0, 1.0), 1), part("PG_Glass", (2.0, 2.0, 2.0), (GX, 0.0, 1.0), 3)]
bpy.context.view_layer.update()
shut = paint.Painter(glass_parts, "PG_shut", image, size=256, scale=SCALE, margin=0.04)
T.equal("inside an ordinary case the block is removed", (shut.culled, len(shut.ob.data.polygons)), (6, 6))
bpy.data.objects.remove(shut.ob)
g = paint.Painter(glass_parts, "PG_clear", image, size=256, scale=SCALE, margin=0.04, clear=["Glass"])
T.equal("inside a clear one nothing is removed", (g.culled, len(g.ob.data.polygons)), (0, 12))
thing, pane = g.part("Thing"), g.part("Glass")
T.check("the clear case casts no shadow on what is inside it", g.ao[thing].mean() > 0.9, f"({g.ao[thing].mean()})")
T.check("and takes none itself", np.allclose(g.ao[pane], 1.0))
T.near("it is its own size again once the painter is made: 4 high", float(g.P[pane][:, 2].max() - g.P[pane][:, 2].min()), 4.0, 0.05)
inner, shell = g.finish(folder, "paint-clear-test", out=128, split={"GlassPane": ["Glass"]}, collection=COL)
zs = [v.co.z for v in shell.data.vertices]
T.equal("split off, the case is whole and where it stood", (shell.name, len(shell.data.polygons), round(max(zs) - min(zs), 4)), ("PG_clear_GlassPane", 6, 2.0))
for o in glass_parts + [inner, shell]:
    bpy.data.objects.remove(o)

T.section("edges by shading (C108): an economical round form is not outlined, a hard edge still is")


def turned(name, n, at, column):
    """A 12-sided cylinder shaded smooth round its side, its caps' rims hard."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=0.5, radius2=0.5, depth=1.0, matrix=Matrix.Translation(at))
    uv = bm.loops.layers.uv.new("swatch")
    for face in bm.faces:
        face.smooth = True
        for loop in face.loops:
            loop[uv].uv = (column * 0.25 + 0.125, 0.5)
    for e in bm.edges:
        e.smooth = abs(e.verts[0].co.z - e.verts[1].co.z) > 1e-6        # the side's edges run up; the rims are flat
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    ob = bpy.data.objects.new(name, mesh)
    bpy.data.collections[COL].objects.link(ob)
    return ob


edge_parts = [turned("PE_Drum", 12, (0.0, 0.0, 0.5), 0), part("PE_Block", (0.8, 0.8, 0.8), (1.5, 0.0, 0.4), 1)]
bpy.context.view_layer.update()
by_angle = paint.Painter(edge_parts, "PE_angle", image, size=256, scale=1.0)
by_shade = paint.Painter(edge_parts, "PE_shading", image, size=256, scale=1.0, edges="shading")
for q in (by_angle, by_shade):
    drum, block = q.part("Drum"), q.part("Block")
    side = drum & (np.abs(q.N[..., 2]) < 0.2) & (np.abs(q.P[..., 2] - 0.5) < 0.2)
    q.side_near = (side & (q.edge < 0.03)).sum() / max(side.sum(), 1)
    q.rim_near = (drum & (q.P[..., 2] > 0.97) & (q.edge < 0.03)).sum()
    q.block_edge = q.edge[block & np.isfinite(q.edge)]
T.check("by angle (the default), the drum's 30-degree facets are taken for edges", by_angle.side_near > 0.05, f"({by_angle.side_near:.3f})")
T.check("by shading they are not", by_shade.side_near == 0.0, f"({by_shade.side_near:.3f})")
T.check("by shading the drum's hard rims still are", by_shade.rim_near > 20, f"({by_shade.rim_near})")
T.check("and the block's hard edges are found exactly as before",
        np.array_equal(by_angle.block_edge, by_shade.block_edge) and len(by_angle.block_edge) > 0)
for q in (by_angle, by_shade):
    bpy.data.objects.remove(q.ob)
for o in edge_parts:
    bpy.data.objects.remove(o)
try:
    paint.Painter(parts, "PT_bad", image, size=64, edges="sharp")
    T.check("an unknown edge mode is refused", False)
except ValueError:
    T.check("an unknown edge mode is refused", True)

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
