"""Technical test of jamnova_material (C93): materials painted at the density they are seen at,
and light that shifts hue.

Three boxes stand in for an asset: a yellow body, a grey post on it, a cyan lamp beside it.
Each check is a measured fact: the density read from the texels, that a colour survives the
round trip through hue, that shade moves yellow to orange and cyan to blue and leaves grey grey,
that each material changes what it is given and nothing else, draws its marks where it says,
and draws fewer, broader marks where the texture is thinner."""
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness
import jamnova_material as M
import jamnova_paint as paint

T = harness.Run("material")
COL = "JN_material_test"
YELLOW, GREY, CYAN = (0.90, 0.80, 0.10), (0.50, 0.50, 0.50), (0.10, 0.80, 0.90)


def swatches():
    image = bpy.data.images.new("MT_swatches", 48, 16)
    image.colorspace_settings.name = "sRGB"
    px = np.ones((16, 48, 4), dtype=np.float32)
    for k, colour in enumerate((YELLOW, GREY, CYAN)):
        px[:, k * 16:(k + 1) * 16, :3] = colour
    image.pixels.foreach_set(px.ravel())
    return image


def part(name, size, at, column):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(at) @ Matrix.Diagonal((*size, 1.0)))
    uv = bm.loops.layers.uv.new("swatch")
    for face in bm.faces:
        for loop in face.loops:
            loop[uv].uv = (column / 3 + 1 / 6, 0.5)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    ob = bpy.data.objects.new(name, mesh)
    col = bpy.data.collections.get(COL) or bpy.data.collections.new(COL)
    if COL not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(col)
    col.objects.link(ob)
    return ob


parts = [part("MT_Body", (4.0, 4.0, 2.0), (0.0, 0.0, 1.0), 0), part("MT_Post", (0.6, 0.6, 1.5), (1.0, 0.0, 2.75), 1),
         part("MT_Lamp", (0.6, 0.6, 0.6), (-1.0, 0.0, 2.3), 2)]
bpy.context.view_layer.update()
p = paint.Painter(parts, "MT_whole", swatches(), size=512, scale=1.0)
body, post, lamp = p.part("Body"), p.part("Post"), p.part("Lamp")
x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
fresh = p.colour.copy()

T.section("density")
front = body & p.facing((0, -1, 0), 0.95)
expect = np.sqrt(front.sum() / (4.0 * 2.0))                         # texels per stud on the front, as painted
T.near("read from neighbouring texels, it is the texels a face holds per stud", M.density(p, front, out=512), expect, expect * 0.05)
T.near("written at half the size, half the density", M.density(p, front, out=256), M.density(p, front, out=512) / 2, 1e-9)
T.near("a mark too thin to draw is widened to the least the texture can draw", M.legible(0.01, 50.0, 2.5), 0.05, 1e-12)
T.near("and one wide enough is left alone", M.legible(0.2, 50.0, 2.5), 0.2, 1e-12)
T.check("a mark of a texel cannot be drawn, one of five can", M.drawable(0.02, 50.0) == 0.0 and M.drawable(0.1, 50.0) == 1.0)

T.section("hue")
rng = np.random.default_rng(3)
c = rng.uniform(0, 1, (500, 3))
T.check("a colour survives the round trip through hue", np.abs(M.rgb(*M.hsv(c)) - c).max() < 1e-9)
T.near("the short way round: from 0.95 towards 0.05 goes up through red", float(M.toward(np.array([0.95]), 0.05, 0.04)[0]), 0.99, 1e-9)
T.near("and never past the target", float(M.toward(np.array([0.10]), 0.12, 0.5)[0]), 0.12, 1e-9)

T.section("light that shifts hue")
p.colour[:] = fresh
M.ramp(p, p.mask, amount=0.3, sky=0.1, shift=0.06)
h, s, v = M.hsv(p.colour)
h0, s0, v0 = M.hsv(fresh)
away = body & p.facing((-1, 0, 0), 0.95)                            # the key light comes from +x, -y, above
lit = body & p.facing((0, 0, 1), 0.95)
T.check("yellow turned away from the light goes towards orange", (h0[away] - h[away]).mean() > 0.02, f"({h0[away].mean()}, {h[away].mean()})")
T.check("and grows richer", (s[away] - s0[away]).mean() > 0.01)
T.check("yellow in the light is lifted", (v[lit] / v0[lit]).mean() > 1.05)
cyan_away = lamp & p.facing((-1, 0, 0), 0.95)
T.check("cyan turned away goes towards blue", (h[cyan_away] - h0[cyan_away]).mean() > 0.02, f"({h0[cyan_away].mean()}, {h[cyan_away].mean()})")
T.check("grey stays grey", s[post].max() < 1e-6)
p.colour[:] = fresh
p.light(amount=0.3, sky=0.1)
T.check("its values are the painter's own light", np.abs(M.hsv(p.colour)[2][p.mask] - v[p.mask]).max() < 1e-6)


def changed(name, fn, where):
    """Run one material: it must change the texels given, stay a colour, and touch nothing else."""
    p.colour[:] = fresh
    got = fn()
    d = np.abs(p.colour - fresh).max(axis=-1)
    T.check(f"{name} changes what it is given and nothing else", d[where].mean() > 0.002 and d[p.mask & ~where].max() == 0.0
            and p.colour[p.mask].min() >= 0.0 and p.colour[p.mask].max() <= 1.0, f"({d[where].mean()}, {d[p.mask & ~where].max()})")
    return got


T.section("carved wood")
used = changed("carved wood", lambda: M.carved(p, body, axis=0, seed=4, out=2048), body)
lum = paint.luma(p.colour)
side = body & p.facing((0, -1, 0), 0.95)
rows = [lum[side & (np.abs(z - h) < 0.03)] for h in np.linspace(0.3, 1.7, 5)]
cols = [lum[side & (np.abs(x - w) < 0.03)] for w in np.linspace(-1.7, 1.7, 5)]
T.check("its grain runs along its axis: tone varies less along it than across it",
        np.mean([r.std() for r in rows]) < np.mean([q.std() for q in cols]), f"({np.mean([r.std() for r in rows])}, {np.mean([q.std() for q in cols])})")
grooves = (lum[body] < paint.luma(fresh)[body] * 0.8).mean()
T.between("its strokes are drawn marks, a small share of the wood", grooves, 0.02, 0.35)
T.between("its tone stays the wood's", lum[body].mean() / paint.luma(fresh)[body].mean(), 0.85, 1.1)
thin = changed("carved wood on a thinner texture", lambda: M.carved(p, body, axis=0, seed=4, out=96), body)
T.check("on a thinner texture its strokes are broader and further apart", thin["width"] > used["width"] and thin["pitch"] >= used["pitch"], f"({used}, {thin})")
T.check("and fainter", (paint.luma(p.colour)[body] < paint.luma(fresh)[body] * 0.8).mean() < grooves, f"({grooves})")
arches = M.cathedral(p.P[side], (-2.5, -2.0, 1.0), (1, 0, 0), (0, 0, 1), slope=0.4)
level = np.abs(p.P[side][:, 2] - 1.0) < 0.02
far = np.abs(p.P[side][:, 2] - 1.0) > 0.85
T.check("a cathedral's arches crown along the grain: on the pith's line the rings follow one another along it",
        np.abs(arches[level] - 0.4 * (p.P[side][level][:, 0] + 2.5)).max() < 0.01)
T.check("and far across it the grain runs straight, the arms of rings crowned further on",
        np.abs(arches[far] - np.abs(p.P[side][far][:, 2] - 1.0)).mean() < np.abs(arches[level]).mean())
changed("carved wood with a figure", lambda: M.carved(p, side, axis=0, field=arches, seed=5, out=512), side)

T.section("cloth")
for kind in ("velvet", "linen", "wool", "boucle"):
    changed(f"{kind}", lambda: M.fabric(p, body, kind, out=512), body)
    T.between(f"{kind} keeps the cloth's colour", paint.luma(p.colour)[body].mean() / paint.luma(fresh)[body].mean(), 0.9, 1.1)
p.colour[:] = fresh
M.fabric(p, body, "linen", out=4096)
fine = np.abs(p.colour - fresh)[body].mean()
p.colour[:] = fresh
M.fabric(p, body, "linen", out=64)
T.check("a weave the texture cannot carry is left out, not blotched", np.abs(p.colour - fresh)[body].mean() < fine * 0.8)

T.section("a crease")
line = [(-1.5, -2.0, 1.0), (0.0, -2.0, 1.2), (1.5, -2.0, 1.0)]
changed("a crease", lambda: M.crease(p, side, line, width=0.08, depth=0.5, out=512), side & (np.abs(x) < 1.6))
lum = paint.luma(p.colour)
on = side & (np.abs(x) < 0.3) & (np.abs(z - 1.2 + 0.0267 * np.abs(x)) < 0.03)
far = side & (np.abs(x) < 0.3) & (np.abs(z - 0.5) < 0.05)
T.check("it darkens along its line", lum[on].mean() < paint.luma(fresh)[on].mean() * 0.8, f"({lum[on].mean()})")
T.check("and leaves cloth away from it alone", np.allclose(p.colour[far], fresh[far]))
end = side & (np.abs(x + 1.45) < 0.05) & (np.abs(z - 1.0) < 0.04)
T.check("it fades out at its ends", lum[end].mean() > lum[on].mean() + 0.05, f"({lum[end].mean()}, {lum[on].mean()})")

T.section("how sharply the form turns, and cloth's sheen on its turns")


def smooth_part(name, make, column):
    """A part shaded smooth on its rounded faces; flat faces (a roll's ends) stay flat, their rims sharp."""
    bm = bmesh.new()
    make(bm)
    for face in bm.faces:
        face.smooth = abs(face.normal.z) < 0.99
    for edge in bm.edges:
        edge.smooth = all(f.smooth for f in edge.link_faces)
    uv = bm.loops.layers.uv.new("swatch")
    for face in bm.faces:
        for loop in face.loops:
            loop[uv].uv = (column / 3 + 1 / 6, 0.5)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    ob = bpy.data.objects.new(name, mesh)
    bpy.data.collections[COL].objects.link(ob)
    return ob


ball = smooth_part("MC_Ball", lambda bm: bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=1.0,
                                                                   matrix=Matrix.Translation((0.0, 0.0, 1.0))), 0)
roll = smooth_part("MC_Roll", lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=0.5, radius2=0.5,
                                                               depth=3.0, matrix=Matrix.Translation((3.0, 0.0, 1.0))), 0)
slab = part("MC_Slab", (2.0, 2.0, 0.4), (-3.0, 0.0, 0.2), 0)
bpy.context.view_layer.update()
q = paint.Painter([ball, roll, slab], "MC_whole", swatches(), size=512, scale=1.0)
kb, kr, ks = (M.convexity(q, q.part(n)) for n in ("Ball", "Roll", "Slab"))
side = q.part("Roll") & (np.abs(np.hypot(q.P[..., 0] - 3.0, q.P[..., 1]) - 0.5) < 0.01) & (np.abs(q.P[..., 2] - 1.0) < 1.2)
top = q.part("Slab") & (q.P[..., 2] > 0.39) & (np.abs(q.P[..., 0] + 3.0) < 0.7) & (np.abs(q.P[..., 1]) < 0.7)
T.near("a ball of radius 1 turns about once per stud", float(np.median(kb[q.part("Ball")])), 1.0, 0.12)
T.near("a roll of radius 0.5, about once per stud (the mean of 2 and 0)", float(np.median(kr[side])), 1.0, 0.15)
T.near("a flat face, not at all", float(np.median(np.abs(ks[top]))), 0.0, 0.05)
before = q.colour.copy()
M.sheen(q, q.part("Ball", "Roll", "Slab"), amount=0.4, lo=0.3, hi=1.5)
lift = (q.colour - before).sum(axis=-1)
T.check("sheen lightens the turning forms", float(np.mean(lift[q.part("Ball")])) > 0.08)
T.check("and leaves the flat face as it was", float(np.abs(lift[top]).max()) < 0.01)

T.done()
