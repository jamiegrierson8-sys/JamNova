"""Technical test of jamnova_bake: high-poly to low-poly, retopology, UV unwrapping, baking, painted
textures with glow, merged static geometry, and export.

Each check is a fact that can be measured: a triangle count, how far the light mesh strays from
the dense one, whether UVs overlap, whether a baked normal map (decoded with the mesh's own
tangents) gives back the dense form's true surface direction. With `--out DIR` it saves two
finished test pieces (`bake-pieces.blend`, their maps and GLBs): the sculpted grip as a light
mesh with a normal map, and the hard-surface housing with a painted texture and a glow mask.
"""
import math
import os
import sys
import tempfile

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness
import jamnova_bake as bake
from jamnova_bake import Canvas
from jamnova_organic import Clay, ball
from jamnova_surface import Surface
from pieces import grip, housing

T = harness.Run("bake")
COL = "JN_bake_test"
out = harness.out_dir()
scratch = tempfile.TemporaryDirectory()
folder = out or scratch.name


def closed(ob):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    ok = all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True) > 0
    bm.free()
    return ok


def ring(r, z, n):
    return [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for i in range(n)]


def inner(mask, steps=2):
    """A mask shrunk by a few texels, to keep clear of island edges."""
    out_mask = mask.copy()
    for _ in range(steps):
        out_mask &= np.roll(out_mask, 1, 0) & np.roll(out_mask, -1, 0) & np.roll(out_mask, 1, 1) & np.roll(out_mask, -1, 1)
    return out_mask


def true_normals(canvas, dense, where):
    """The dense form's real surface direction under chosen texels of the light mesh."""
    tree = BVHTree.FromPolygons([v.co.copy() for v in dense.data.vertices], [tuple(p.vertices) for p in dense.data.polygons])
    ys, xs = np.nonzero(where)
    pick = np.linspace(0, len(ys) - 1, min(len(ys), 1500)).astype(int)
    ys, xs = ys[pick], xs[pick]
    normals = np.array([tree.find_nearest(Vector(canvas.position[y, x].tolist()))[1] for y, x in zip(ys, xs)])
    return ys, xs, normals


def angle_error(decoded, truth):
    dots = np.clip((decoded * truth).sum(axis=1), -1.0, 1.0)
    return float(np.degrees(np.arccos(dots)).mean())


# ---------------------------------------------------------------------- dense to light
T.section("a light mesh from a dense one")
clay = Clay(ball((0, 0, 0), 1.0), detail=0.04)
dense = clay.object("BK_ball_dense", collection=COL)
T.check("the dense ball is dense", bake.triangles(dense) > 15000, f"({bake.triangles(dense)})")
low = bake.reduce(dense, 600, name="BK_ball_low", collection=COL)
T.between("reduce: about the triangles asked for", bake.triangles(low), 590, 610)
T.check("reduce: still a closed skin facing outwards", closed(low))
gap = bake.deviation(low, dense)
T.check("reduce: it stays close to the dense form", gap["outside"] < 0.03 and gap["inside"] < 0.03, f"({gap})")
T.check("reduce: the dense form is untouched", bake.triangles(dense) > 15000)
quads = bake.requad(dense, 400, name="BK_ball_quads", collection=COL)
share = sum(1 for p in quads.data.polygons if len(p.vertices) == 4) / len(quads.data.polygons)
T.between("requad: about the faces asked for", len(quads.data.polygons), 300, 520)
T.check("requad: all quads, closed", share > 0.98 and closed(quads), f"({share:.3f})")
gap = bake.deviation(quads, dense)
T.check("requad: it stays close to the dense form", gap["outside"] < 0.04 and gap["inside"] < 0.04, f"({gap})")
cage = Surface.box((1.3, 1.3, 1.3), cuts=(2, 2, 2))
wrapped = bake.wrap(cage, dense, name="BK_ball_wrapped", collection=COL)
radius = np.array([v.co.length for v in wrapped.data.vertices])
T.equal("wrap: the topology is the cage's", len(wrapped.data.polygons), 54)
T.check("wrap: every point now lies on the dense form", float(np.abs(radius - 1.0).max()) < 0.02, f"({np.abs(radius - 1.0).max():.4f})")
grid = Surface.box((2, 2, 2), cuts=(5, 5, 5)).object("BK_grid", collection=COL)
flat = bake.reduce(grid, 12, name="BK_grid_low", collection=COL, flats=1.0)
T.equal("reduce with flats: a flat face cut into many becomes one again", bake.triangles(flat), 12)

# ---------------------------------------------------------------------- UVs
T.section("unwrapping")
cube = Surface.box((2, 2, 2)).object("BK_cube", collection=COL)
r = bake.unwrap(cube, "angle")
T.equal("a cube cut by angle: six pieces", r["islands"], 6)
T.check("a cube: nothing overlaps, everything inside the texture", r["overlap"] < 0.005 and r["inside"], f"({r})")
T.check("a cube: even density, and a fair share of the texture used", r["stretch"] < 1.05 and r["coverage"] > 0.4, f"({r})")
can = Surface.loft([ring(0.5, 0.0, 24), ring(0.5, 2.0, 24)]).object("BK_can", collection=COL)
# The seams: both rims, and one line up the side. (A rim edge's middle lies further out than
# any edge across an end, which is how the rim is told from the triangles that fill the end.)
r = bake.unwrap(can, "seams", seams=lambda mid, direction, e: (abs(direction.z) < 0.1 and math.hypot(mid.x, mid.y) > 0.49)
                or (mid.x > 0.49 and abs(mid.y) < 1e-3))
T.equal("a can cut along my seams: the side and the two ends", r["islands"], 3)
T.check("a can: no overlap, little stretch", r["overlap"] < 0.005 and r["inside"] and r["stretch"] < 1.2, f"({r})")
boxed = Surface.box((2, 2, 2))
boxed.tag(boxed.faces(facing=(0, 0, 1)), "lid")
boxed.sharp(boxed.bm.edges)
lidded = boxed.object("BK_lidded", collection=COL)
r = bake.unwrap(lidded, "seams", seams="names")
T.equal("seams between named regions: the lid, and the rest in one piece", r["islands"], 2)
T.check("the rest unfolds without overlapping", r["overlap"] < 0.005, f"({r})")
r = bake.unwrap(lidded, "seams", seams="sharp")
T.equal("seams along hard edges: six pieces", r["islands"], 6)
closed_box = Surface.box((1, 2, 3)).object("BK_closed", collection=COL)
refusals = []
for seams in ([], [0]):                                        # no cut at all; one slit, which still cannot lie flat
    try:
        bake.unwrap(closed_box, "seams", seams=seams)
        refusals.append(False)
    except RuntimeError:
        refusals.append(True)
T.check("seams that do not let the surface lie flat are an error, not broken UVs", refusals == [True, True], f"({refusals})")
r = bake.unwrap(closed_box, "angle")
T.check("uv_report: a sound unwrap leaves no surface without room", r["collapsed"] == 0.0, f"({r})")
layer = cube.data.uv_layers.active
square = np.tile(np.array([0, 0, 1, 0, 1, 1, 0, 1], dtype=np.float32), 6)
layer.uv.foreach_set("vector", square)
T.check("uv_report notices faces stacked on each other", bake.uv_report(cube)["overlap"] > 0.9)
bake.unwrap(cube, "angle")

# ---------------------------------------------------------------------- painting
T.section("the canvas")
canvas = Canvas(cube, 256)
on = canvas.mask
T.near("canvas: every texel knows where it lies (on the cube's surface)", float(np.abs(canvas.position[on]).max(axis=1).min()), 1.0, 1e-3)
T.near("canvas: and which way the surface faces there", float((canvas.normal[on] * canvas.position[on]).sum(axis=1).min()), 1.0, 1e-3)
T.near("canvas: as many texels as the UVs cover", on.mean(), bake.uv_report(cube)["coverage"], 0.01)
lid_canvas = Canvas(lidded, 256)
lid = lid_canvas.region("lid")
T.check("canvas: a named region is exactly those faces", lid.sum() > 500 and float(lid_canvas.position[lid][:, 2].min()) > 0.999
        and float(lid_canvas.position[lid_canvas.mask & ~lid][:, 2].max()) <= 1.0 and not np.any(lid_canvas.normal[lid_canvas.mask & ~lid][:, 2] > 0.5))
paint = np.where(on, 1.0, 0.0)
spread = canvas.bleed(paint, steps=4)
edge = ~on & (np.roll(on, 1, 0) | np.roll(on, -1, 0) | np.roll(on, 1, 1) | np.roll(on, -1, 1))
T.check("canvas: paint bleeds outwards past each piece's edge", float(spread[edge].min()) == 1.0 and float(spread[on].min()) == 1.0)
T.check("colour helpers", np.allclose(bake.rgb("#ff8000"), (1.0, 128 / 255, 0.0))
        and np.allclose(bake.ramp(np.array([0.5]), [(0, "#000000"), (1, "#ffffff")]), 0.5)
        and np.allclose(bake.to_srgb(bake.to_linear(np.array([0.2, 0.5, 0.9]))), (0.2, 0.5, 0.9)))
grey = np.full((2, 2, 3), 0.5)
T.check("shade: full light leaves a colour alone, less light darkens it without shifting its hue",
        np.allclose(bake.shade(grey, np.ones((2, 2))), 0.5) and float(bake.shade(grey, np.full((2, 2), 0.25)).max()) < 0.3)
image = canvas.image("BK_test_paint", canvas.blank("#336699"))
back = bake.pixels(image)
T.check("canvas: an image holds the colours painted", np.allclose(back[..., :3], bake.rgb("#336699"), atol=0.004)
        and image.colorspace_settings.name == "sRGB" and image.packed_file is not None)

# ---------------------------------------------------------------------- baking
T.section("baking: normal maps")
light = bake.reduce(dense, 800, name="BK_twin_low", collection=COL)
bake.unwrap(light, "angle")
twin = bake.reduce(dense, 800, name="BK_twin_high", collection=COL)
maps = bake.bake(light, twin, size=256, maps=("normal",))
canvas = Canvas(light, 256)
flat_map = bake.pixels(maps["normal"])[..., :3][inner(canvas.mask)]
T.check("a mesh baked onto its own twin gives a flat normal map", float(np.abs(flat_map - (0.5, 0.5, 1.0)).max()) < 0.02,
        f"({np.abs(flat_map - (0.5, 0.5, 1.0)).max():.4f})")
T.check("normal maps are stored as numbers, not colours", maps["normal"].colorspace_settings.name == "Non-Color")

equator = [(math.cos(a), math.sin(a), 0.0) for a in np.linspace(0, 2 * math.pi, 49)]
clay.ridge(equator, radius=0.14, height=0.07)
ridged = clay.object("BK_ridged_dense", collection=COL)
maps = bake.bake(light, ridged, size=512, maps=("normal", "ao", "curvature"), reach=0.12, samples=24)
canvas = Canvas(light, 512)
safe = inner(canvas.mask, 3)
decoded = canvas.surface_normal(maps["normal"])
flanks = safe & (np.abs(np.abs(canvas.position[..., 2]) - 0.07) < 0.03)
plain = safe & (np.abs(canvas.position[..., 2]) > 0.4)
lean = np.linalg.norm(bake.pixels(maps["normal"])[..., :2] - 0.5, axis=2) * 2
T.check("a ridge on the dense form: the normal map leans on its flanks and is flat elsewhere",
        float(lean[flanks].mean()) > 0.25 and float(lean[plain].mean()) < 0.08, f"({lean[flanks].mean():.3f}, {lean[plain].mean():.3f})")
ys, xs, truth = true_normals(canvas, ridged, flanks)
error = angle_error(decoded[ys, xs], truth)
T.check("decoded with the mesh's own tangents, the map gives back the dense form's true surface direction",
        error < 8.0, f"(mean error {error:.1f} degrees)")
flipped = bake.pixels(maps["normal"]).copy()
flipped[..., 1] = 1.0 - flipped[..., 1]
wrong = bake._new_image("BK_flipped", 512, True)
wrong.pixels.foreach_set(flipped.ravel())
wrong_error = angle_error(canvas.surface_normal(wrong)[ys, xs], truth)
T.check("and the check would catch the other convention (green flipped)", wrong_error > 2.5 * error and wrong_error > 12.0,
        f"({wrong_error:.1f} degrees)")
without = np.zeros_like(decoded)
without[..., :] = canvas.normal
T.check("the map carries detail the light mesh does not have", angle_error(without[ys, xs], truth) > 2.0 * error,
        f"({angle_error(without[ys, xs], truth):.1f} degrees without it)")

T.section("baking: occlusion, curvature, colour, glow")
curve = bake.pixels(maps["curvature"])[..., 0]
crest = safe & (np.abs(canvas.position[..., 2]) < 0.02)
foot = safe & (np.abs(np.abs(canvas.position[..., 2]) - 0.14) < 0.02)
T.check("curvature: about 0.5 on plain surface", abs(float(curve[plain].mean()) - 0.5) < 0.08, f"({curve[plain].mean():.3f})")
T.check("curvature: lighter on the ridge's crest, darker at its foot",
        float(curve[crest].mean()) > float(curve[plain].mean()) + 0.05 and float(curve[foot].mean()) < float(curve[plain].mean()) - 0.02,
        f"(crest {curve[crest].mean():.3f}, plain {curve[plain].mean():.3f}, foot {curve[foot].mean():.3f})")
bowl = Clay(ball((0, 0, 0), 1.0), detail=0.04)
bowl.cut(ball((0, 0, 1.0), 0.5))
bowl_dense = bowl.object("BK_bowl_dense", collection=COL)
bowl_low = bake.reduce(bowl_dense, 1500, name="BK_bowl_low", collection=COL)
bake.unwrap(bowl_low, "angle")
maps = bake.bake(bowl_low, bowl_dense, size=256, maps=("ao",), samples=32)
canvas = Canvas(bowl_low, 256)
ao = bake.pixels(maps["ao"])[..., 0]
safe = inner(canvas.mask)
hollow = safe & (np.linalg.norm(canvas.position - np.array([0, 0, 1.0]), axis=2) < 0.53) & (canvas.position[..., 2] < 0.75)
open_side = safe & (canvas.position[..., 2] < -0.3)
T.check("occlusion: nearly white in the open", float(ao[open_side].mean()) > 0.9, f"({ao[open_side].mean():.3f})")
T.check("occlusion: darker in a hollow", float(ao[open_side].mean()) - float(ao[hollow].mean()) > 0.15, f"({ao[hollow].mean():.3f})")
source = bpy.data.materials.new("BK_source")
tree = bake._nodes(source)
shader = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
shader.inputs["Base Color"].default_value = (0.2, 0.6, 0.3, 1.0)
shader.inputs["Emission Color"].default_value = (1.0, 0.5, 0.0, 1.0)
shader.inputs["Emission Strength"].default_value = 1.0
bake.assign(twin, source)
maps = bake.bake(light, twin, size=128, maps=("colour", "glow"), samples=4)
canvas = Canvas(light, 128)
safe = inner(canvas.mask)
T.check("colour: the dense form's own colour arrives on the light mesh",
        np.allclose(bake.pixels(maps["colour"])[..., :3][safe].mean(axis=0), bake.to_srgb(np.array([0.2, 0.6, 0.3])), atol=0.03),
        f"({bake.pixels(maps['colour'])[..., :3][safe].mean(axis=0)})")
T.check("glow: and its emission", np.allclose(bake.pixels(maps["glow"])[..., :3][safe].mean(axis=0), bake.to_srgb(np.array([1.0, 0.5, 0.0])), atol=0.03),
        f"({bake.pixels(maps['glow'])[..., :3][safe].mean(axis=0)})")
T.check("baking leaves both objects' materials as they were", [s.material for s in twin.material_slots] == [source]
        and len(light.material_slots) == 0)
try:
    bake.bake(light, None, size=64, maps=("colour",))
    refused = False
except ValueError:
    refused = True
T.check("a mesh has no colour of its own to bake: that is painted", refused)

# ---------------------------------------------------------------------- one mesh, one texture
T.section("merged static geometry")
left = Surface.box((2, 2, 2)).object("BK_left", collection=COL)
left.matrix_world = Matrix.Translation((-2.0, 0, 0))
right = Surface.loft([ring(0.5, 0.0, 16), ring(0.5, 2.0, 16)]).object("BK_right", collection=COL)
right.matrix_world = Matrix.Translation((2.0, 0, 0))
bpy.context.view_layer.update()
r = bake.unwrap_together([left, right], method="angle")
T.check("two parts unwrapped into one texture: no overlap", r["overlap"] < 0.005 and r["inside"], f"({r})")
each = [bake.uv_report(o) for o in (left, right)]
T.check("each part got its own share, at the same density",
        each[0]["stretch"] < 1.1 and each[1]["stretch"] < 1.3 and abs(each[0]["density"] / each[1]["density"] - 1.0) < 0.15, f"({each})")
whole = bake.merge([left, right], "BK_whole", collection=COL)
xs = [(whole.matrix_world @ v.co).x for v in whole.data.vertices]
T.equal("merge: one mesh with all the triangles", bake.triangles(whole), bake.triangles(left) + bake.triangles(right))
T.check("merge: each part stays where it stood", abs(min(xs) + 3.0) < 1e-4 and abs(max(xs) - 2.5) < 1e-4, f"({min(xs)}, {max(xs)})")
T.check("merge: the shared texture still has no overlap", bake.uv_report(whole)["overlap"] < 0.005)
T.check("merge: the parts are left as they were, and no working data rides along",
        left.name in bpy.data.objects and right.name in bpy.data.objects and bake._SOURCE not in whole.data.attributes)


# ---------------------------------------------------------------------- two finished pieces
def grip_asset(size):
    """Sculpted form -> light mesh -> UVs -> normal, occlusion and curvature baked -> colour
    painted from what was baked."""
    dense_grip = grip().object("BK_grip_dense", collection="JN_bake_dense")
    light_grip = bake.reduce(dense_grip, 1400, name="BK_grip", collection="JN_bake")
    report = bake.unwrap(light_grip, "angle", angle=72, margin=0.006)
    baked = bake.bake(light_grip, dense_grip, size=size, maps=("normal", "ao", "curvature"), samples=32,
                      folder=folder, name="grip")
    cv = Canvas(light_grip, size)
    occlusion, edges = cv.read(baked["ao"])[..., 0], cv.read(baked["curvature"])[..., 0]
    height = np.clip(cv.position[..., 2] / 1.5, 0, 1)
    rubber = bake.ramp(height, [(0.0, "#23262b"), (1.0, "#34383f")])                 # dark rubber, a little lighter towards the top
    rubber += np.clip(edges - 0.5, 0, 0.5)[..., None] * 0.55                          # worn lighter where it sticks out
    rubber -= np.clip(0.5 - edges, 0, 0.5)[..., None] * 0.25                          # darker in the grooves
    colour = cv.image("grip_colour", bake.shade(np.clip(rubber, 0, 1), 0.45 + 0.55 * occlusion))
    bake.save(colour, os.path.join(folder, "grip_colour.png"))
    bake.assign(light_grip, bake.material("BK_grip", colour=colour, normal=baked["normal"], roughness=0.8))
    return dense_grip, light_grip, report, baked, cv


def housing_asset(size):
    """Designed surface -> UVs -> occlusion and curvature baked from itself -> colour painted by
    named region -> glow mask."""
    ob = housing().object("BK_housing", collection="JN_bake")
    report = bake.unwrap(ob, "angle", angle=50, margin=0.008)
    baked = bake.bake(ob, None, size=size, maps=("ao", "curvature"), samples=32, folder=folder, name="housing")
    cv = Canvas(ob, size)
    occlusion, edges = cv.read(baked["ao"])[..., 0], cv.read(baked["curvature"])[..., 0]
    paint = bake.ramp(np.clip(cv.position[..., 2] / 1.5, 0, 1), [(0.0, "#39424f"), (1.0, "#5f6d80")])
    paint[cv.region("bezel")] = bake.rgb("#1d2229")
    paint[cv.region("socket")] = bake.rgb("#14171c")
    paint[cv.region("vents")] = bake.rgb("#101216")
    lines = 0.75 + 0.25 * np.sin(cv.position[..., 2] * 90.0)                          # scan lines down the screen
    screen = cv.region("screen")
    paint[screen] = (bake.rgb("#0b2a3a")[None, :] * lines[screen][:, None])
    paint += np.clip(edges - 0.5, 0, 0.5)[..., None] * 0.45                           # lighter along edges
    colour = cv.image("housing_colour", bake.shade(np.clip(paint, 0, 1), 0.5 + 0.5 * occlusion))
    glow_paint = np.zeros((size, size, 3))
    glow_paint[screen] = bake.rgb("#35d6ff")[None, :] * lines[screen][:, None]
    glow = cv.image("housing_glow", glow_paint, bleed=2)
    for image, name in ((colour, "housing_colour"), (glow, "housing_glow")):
        bake.save(image, os.path.join(folder, f"{name}.png"))
    bake.assign(ob, bake.material("BK_housing", colour=colour, glow=glow, glow_strength=2.0, roughness=0.45))
    return ob, report, cv, colour, glow


T.section("a sculpted form as a light mesh with a normal map")
size = 1024 if out else 512
dense_grip, light_grip, report, baked, cv = grip_asset(size)
gap = bake.deviation(light_grip, dense_grip)
T.check("grip: a tenth of the triangles", bake.triangles(light_grip) <= 1410 and bake.triangles(dense_grip) > 10 * bake.triangles(light_grip),
        f"({bake.triangles(dense_grip)} -> {bake.triangles(light_grip)})")
T.check("grip: stays within a fiftieth of its height of the sculpt", gap["outside"] < 0.03 and gap["inside"] < 0.03, f"({gap})")
T.check("grip: UVs sound", report["overlap"] < 0.005 and report["inside"], f"({report})")
safe = inner(cv.mask, 3)
ys, xs, truth = true_normals(cv, dense_grip, safe)
with_map = angle_error(cv.surface_normal(baked["normal"])[ys, xs], truth)
plain_mesh = angle_error(cv.normal[ys, xs], truth)
T.check("grip: with its normal map the light mesh shows the sculpt's surface, which its own geometry does not",
        with_map < 6.0 and plain_mesh > 1.5 * with_map, f"({with_map:.1f} degrees with the map, {plain_mesh:.1f} without)")
mapped = bake.shading_error(light_grip, dense_grip, baked["normal"], size=size)
own = bake.shading_error(light_grip, dense_grip, size=size)
T.check("shading_error: reports the same two figures", abs(mapped["mean"] - with_map) < 0.5 and abs(own["mean"] - plain_mesh) < 1.0,
        f"(mapped {mapped['mean']:.1f}, own {own['mean']:.1f})")
T.check("shading_error: the worst twentieth is worse than the average", mapped["p95"] > mapped["mean"] and own["p95"] > own["mean"],
        f"(mapped p95 {mapped['p95']:.1f}, own p95 {own['p95']:.1f})")
heavier = bake.reduce(dense_grip, 4000, name="BK_grip_heavier", collection=COL)
bake.unwrap(heavier, "angle", angle=72, margin=0.006)
T.check("shading_error: a heavier mesh needs its map less", bake.shading_error(heavier, dense_grip, size=size)["mean"] < 0.7 * own["mean"],
        f"({bake.shading_error(heavier, dense_grip, size=size)['mean']:.1f} against {own['mean']:.1f})")
moved = bake.reduce(dense_grip, 1400, name="BK_grip_moved", collection=COL)
bake.unwrap(moved, "angle", angle=72, margin=0.006)
in_place = bake.shading_error(moved, dense_grip, size=size)["mean"]
home = dense_grip.location.copy()
moved.location = (3.0, -2.0, 1.0)
bpy.context.view_layer.update()
apart = bake.shading_error(moved, dense_grip, size=size)["mean"]
dense_grip.location = (3.0, -2.0, 1.0)
bpy.context.view_layer.update()
together = bake.shading_error(moved, dense_grip, size=size)["mean"]
dense_grip.location = home
bpy.context.view_layer.update()
T.check("shading_error: goes by where the two objects stand, as baking does", abs(together - in_place) < 0.01 and apart > 3.0 * in_place,
        f"(in place {in_place:.1f}, moved together {together:.1f}, moved apart {apart:.1f})")
bpy.data.objects.remove(moved, do_unlink=True)
path = bake.export_glb([light_grip], os.path.join(folder, "grip.glb"))
glb = bake.glb_report(path)
T.equal("grip GLB: positions, normals, tangents and UVs", glb["meshes"][0]["attributes"], ["NORMAL", "POSITION", "TANGENT", "TEXCOORD_0"])
T.equal("grip GLB: the triangles counted in Blender", sum(m["triangles"] for m in glb["meshes"]), bake.triangles(light_grip))
T.check("grip GLB: colour and normal maps inside, at the size baked",
        glb["materials"][0]["colour"] and glb["materials"][0]["normal"] and sorted(i["size"] for i in glb["images"]) == [(size, size)] * 2, f"({glb})")
print(f"[bake] grip: {bake.triangles(dense_grip)} -> {bake.triangles(light_grip)} triangles, {report['islands']} UV pieces, "
      f"coverage {report['coverage']:.0%}, {with_map:.1f} degrees mean normal error, GLB {glb['bytes'] / 1e6:.2f} MB")

T.section("a designed surface with a painted texture and glow")
ob, report, cv, colour, glow = housing_asset(size)
T.check("housing: UVs sound", report["overlap"] < 0.005 and report["inside"], f"({report})")
glow_px = bake.pixels(glow)[..., :3].max(axis=2)
screen = inner(cv.region("screen"))
elsewhere = cv.mask & ~cv.region("screen")                     # glow may bleed a couple of texels past the screen's edge
T.check("housing: the glow mask is lit on the screen and black elsewhere",
        float(glow_px[screen].mean()) > 0.5 and float(glow_px[inner(elsewhere, 4)].max()) == 0.0,
        f"({glow_px[screen].mean():.3f}, {glow_px[inner(elsewhere, 4)].max():.3f})")
colour_px = bake.pixels(colour)[..., :3]
T.check("housing: named regions are painted their own colours",
        float(colour_px[inner(cv.region("vents"))].mean()) < 0.5 * float(colour_px[inner(cv.region("rear"))].mean()))
path = bake.export_glb([ob], os.path.join(folder, "housing.glb"))
glb = bake.glb_report(path)
T.check("housing GLB: colour and glow maps inside", glb["materials"][0]["colour"] and glb["materials"][0]["glow"] and len(glb["images"]) == 2, f"({glb})")
T.equal("housing GLB: the triangles counted in Blender", sum(m["triangles"] for m in glb["meshes"]), bake.triangles(ob))
print(f"[bake] housing: {bake.triangles(ob)} triangles, {report['islands']} UV pieces, coverage {report['coverage']:.0%}, "
      f"GLB {glb['bytes'] / 1e6:.2f} MB")

# ---------------------------------------------------------------------- what is in front of the user
T.section("the scene in front of the user is left alone")
window, home = bpy.context.window, bpy.context.scene
camera = bpy.data.objects.new("BK_camera", bpy.data.cameras.new("BK_camera"))
home.collection.objects.link(camera)
home.camera = camera
marker = Surface.box((1, 1, 1)).object("BK_marker", collection=COL)
piece = Surface.box((1, 2, 3)).object("BK_piece", collection=COL)
for o in home.objects:
    o.select_set(False)
marker.select_set(True)
bpy.context.view_layer.objects.active = marker
piece.hide_set(True)                                           # hidden and not selected, and still the one written
views = [a.spaces.active for a in window.screen.areas if a.spaces.active.type == "VIEW_3D"]
for space in views:
    space.camera = camera
    space.region_3d.view_perspective = "CAMERA"


def state():
    return (window.scene, window.view_layer, bpy.context.view_layer.objects.active,
            sorted(o.name for o in home.objects if o.select_get()), home.render.engine, piece.hide_get(),
            [(space.camera, space.region_3d.view_perspective) for space in views])


before = state()
bake.unwrap(piece, "angle")
bake.bake(piece, None, size=64, maps=("ao",), samples=2)
bake.requad(dense, 300, name="BK_again", collection=COL)
path = bake.export_glb([piece], os.path.join(folder, "piece.glb"), tangents=False)
T.check("there is a view to test with", len(views) > 0)
T.check("after unwrapping, baking, rebuilding and exporting: the same scene and view layer on screen, the same "
        "selection and active object, the same render engine, the same view through the camera", state() == before,
        f"({before} -> {state()})")
T.equal("export writes the objects given, though hidden and not selected", bake.glb_report(path)["nodes"], ["BK_piece"])
child = Surface.box((1, 1, 1)).object("BK_child", collection=COL)
child.parent = marker
try:
    bake.export_glb([child], os.path.join(folder, "child.glb"), tangents=False)
    refused = False
except RuntimeError:
    refused = True
T.check("a part whose parent is not exported with it is an error, not a gap in the file", refused)
path = bake.export_glb([marker, child], os.path.join(folder, "child.glb"), tangents=False)
T.equal("with its parent, both are written", sorted(bake.glb_report(path)["nodes"]), ["BK_child", "BK_marker"])
bare = Surface.box((1, 1, 1)).object("BK_bare", collection=COL)                       # no UVs, so no tangents
bake.assign(bare, bake.material("BK_bare", normal=baked["normal"]))
try:
    bake.export_glb([bare], os.path.join(folder, "bare.glb"))
    refused = False
except RuntimeError:
    refused = True
T.check("a normal map on a mesh that got no tangents is an error, and no file is left", refused
        and not os.path.exists(os.path.join(folder, "bare.glb")))
stray = sorted(block.name for group in (bpy.data.scenes, bpy.data.objects, bpy.data.meshes, bpy.data.materials,
                                        bpy.data.worlds, bpy.data.images) for block in group if block.name.startswith("_jn"))
T.check("no working data is left behind", [s.name for s in bpy.data.scenes] == ["Scene"] and not stray, f"({stray})")

if out:
    col = bpy.data.collections.get(COL)                         # keep the two finished pieces only
    for o in list(col.objects) + [camera]:
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(col)
    for name in ("piece.glb", "child.glb"):
        os.remove(os.path.join(out, name))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "bake-pieces.blend"))
scratch.cleanup()
T.done()
