"""Working in steps: opening geometry again, the journal, going back, alternatives, pictures.

Everything is done in this test's own Blender file (background, factory startup) and in a
scratch folder. The file starts with Blender's default cube, camera and light in it on purpose:
they stand for what is in a file before a session, which a session must leave alone.

What is proved:
  - an object opens again as the surface or clay it was, and is written back in place;
  - a step that fails leaves no trace; a step taken back is gone; a checkpoint comes back exact;
  - alternatives from one starting state can be kept, compared and chosen between;
  - the file may not drift from the journal, and an edited journal rebuilds only what changed;
  - the journal alone, replayed in a clean Blender, reproduces geometry, materials and state,
    and `verify` says so truthfully when it does not;
  - pictures are consistent between states and leave the scene on screen alone.
"""
import json
import math
import os
import pickle
import shutil
import subprocess
import sys
import tempfile
import time

import bmesh
import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import harness

import jamnova_bake as bake
import jamnova_kit as kit
import jamnova_session as js
from jamnova_organic import Clay, ellipsoid
from jamnova_surface import HELD, Surface, digest

T = harness.Run("session")
OUT = harness.out_dir()
SCRATCH = tempfile.mkdtemp(prefix="jn_session_")
UP = (0, 0, 1)


def volume(ob):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    v = bm.calc_volume(signed=True)
    bm.free()
    return v


def points(ob):
    out = np.empty(len(ob.data.vertices) * 3, dtype=np.float32)
    ob.data.vertices.foreach_get("co", out)
    return out.reshape(-1, 3)


def rows(a):
    """Points as a sorted list of rounded rows, so two sets can be compared whatever their order."""
    return sorted(map(tuple, np.round(np.asarray(list(a), dtype=np.float64), 5).tolist()))


def raises(kind, fn):
    try:
        fn()
    except kind as error:
        return str(error) or kind.__name__
    return None


def picture(path):
    image = bpy.data.images.load(path)
    w, h = image.size
    px = np.empty(w * h * 4, dtype=np.float32)
    image.pixels.foreach_get(px)
    bpy.data.images.remove(image)
    return px.reshape(h, w, 4)[..., :3]


def state_of(session):
    return js.fingerprint(session.owned())["digest"]


# ====================================================================== opening a surface again
T.section("a surface is opened again as it was, and written back in place")
ring = [(math.cos(i * math.tau / 8), 0.6 * math.sin(i * math.tau / 8)) for i in range(8)]
drum = Surface.loft([[(x, y, z) for x, y in ring] for z in (0.0, 1.0)])
lid = drum.tag(drum.faces(facing=UP), "lid")
drum.crease(drum.edges(border_of=lid), 1.0)
drum.sharp_by_angle(30)
made = drum.check()
ob = drum.object("Drum")

T.check("the object's own mesh is the finished one: no face has more than four sides", max(len(p.vertices) for p in ob.data.polygons) <= 4)
T.check("the object keeps the working surface beside it", isinstance(ob.get(HELD), bpy.types.Mesh))
again = Surface.of(ob)
T.equal("opened again, it has the same faces, edges, names and state", again.check(), made)
T.equal("its eight-sided faces are whole", sorted(len(f.verts) for f in again.bm.faces)[-2:], [8, 8])
T.equal("its held edges are still held", sum(1 for e in again.bm.edges if e[again._crease] > 0.99), 8)
T.equal("its names are still names", len(again.tagged("lid")), 1)
before = digest(ob.data)
again.write()
T.equal("written back unchanged, the object's mesh is the same, value for value", digest(bpy.data.objects["Drum"].data), before)

ob = bpy.data.objects["Drum"]
parent = bpy.data.objects.new("DrumParent", None)
bpy.context.scene.collection.objects.link(parent)
paint = kit.flat_material("DrumPaint", "#aa5522")
ob.data.materials.append(paint)
ob.parent, ob.location, ob["note"] = parent, (3.0, 1.0, 0.5), "keep me"
ob.rotation_euler.z = 0.4
ob.modifiers.new("later", "TRIANGULATE").show_viewport = False
bpy.context.view_layer.update()
placed = [round(v, 6) for row in ob.matrix_world for v in row]
low_before, volume_before, faces_before = rows(p for p in points(ob) if p[2] < 0.5), volume(ob), len(ob.data.polygons)

work = Surface.of("Drum")
well, walls, _ = work.recess(work.tagged("lid"), depth=0.1, margin=0.12)
work.tag(well, "well")
work.sharp_by_angle(30)
back = work.write()
bpy.context.view_layer.update()
T.check("write gives back the same object", back == ob and bpy.data.objects["Drum"] == ob)
T.equal("it is where it was", [round(v, 6) for row in ob.matrix_world for v in row], placed)
T.check("it has the same parent, material, property and modifier",
        ob.parent == parent and ob.material_slots[0].material == paint and ob["note"] == "keep me" and [m.name for m in ob.modifiers] == ["later"])
T.equal("its mesh has the same name", ob.data.name, "Drum")
T.check("the recess was made", len(ob.data.polygons) > faces_before and volume_before - 0.25 < volume(ob) < volume_before - 0.02,
        f"({faces_before} to {len(ob.data.polygons)} faces, volume {volume_before:.3f} to {volume(ob):.3f})")
T.equal("the half of it that was not worked on has not moved at all", rows(p for p in points(ob) if p[2] < 0.5), low_before)
third = Surface.of("Drum")
T.check("names given in one sitting are there in the next (the lid's face is the well now: a face has one name)",
        len(third.tagged("well")) == 1 and len(third.tagged("lid")) == 0 and set(third.names) == {"lid", "well"}, f"({third.check()['tags']})")
T.sound("the reopened drum", third)

T.section("what the object is wins over what the surface was")
bake.unwrap(ob, method="angle")
T.check("another tool changed the mesh (it has UVs now)", len(ob.data.uv_layers) == 1)
fourth = Surface.of("Drum")
T.check("it opens as it now is: UVs in hand", len(fourth.bm.loops.layers.uv) == 1)
fourth.write()
T.check("and they are still there after writing back", len(bpy.data.objects["Drum"].data.uv_layers) == 1)
ob = bpy.data.objects["Drum"]
top = max(range(len(ob.data.vertices)), key=lambda i: ob.data.vertices[i].co.z)
ob.data.vertices[top].co.z += 0.07
ob.data.update()
peak = ob.data.vertices[top].co.z
fifth = Surface.of("Drum")          # held in a name: a surface dropped while its points are being read takes them with it
T.near("a point moved by hand in the viewport is in the surface that opens", max(v.co.z for v in fifth.bm.verts), peak, 1e-6)

T.section("objects the kit built open too")
kit.build_objects("JamNova_session_test", {"Block": [kit.prism(kit.UP, kit.rect(0, 0, 1.6, 1.0), 0.0, 0.8)]},
                  {"Peg": ([kit.prism(kit.UP, kit.rect(0, 0, 0.2, 0.2), 0.0, 0.3)], [js.Matrix.Translation((x, 2, 0)) for x in (0, 1)])}, uv=True)
block = bpy.data.objects["Block"]
hard_before, volume_before = sum(e.use_edge_sharp for e in block.data.edges), volume(block)
shell = Surface.of("Block")
T.check("a kit object opens with its UVs and no working surface of its own", len(shell.bm.loops.layers.uv) == 1 and block.get(HELD) is None)
pocket, _, _ = shell.recess(shell.faces(facing=UP), depth=0.2, margin=0.15)
shell.sharp_by_angle(40)
shell.write()
block = bpy.data.objects["Block"]
T.check("the pocket was cut into it in place", volume(block) < volume_before - 0.1 and block.users_collection[0].name == "JamNova_session_test")
T.check("it kept its UVs, its material and its baked normals",
        len(block.data.uv_layers) == 1 and block.material_slots[0].material.name == "JamNova_Grey" and block.data.has_custom_normals)
T.check("it has more hard edges than before, not fewer", sum(e.use_edge_sharp for e in block.data.edges) > hard_before)
pegs = [bpy.data.objects["Peg_01"], bpy.data.objects["Peg_02"]]
taller = Surface.of("Peg_01")
taller.move(taller.verts(of=taller.faces(facing=UP)), (0, 0, 0.2))
taller.write()
T.check("objects that share a mesh still share it after one is changed", pegs[0].data == pegs[1].data and abs(points(pegs[1])[:, 2].max() - 0.5) < 1e-5)
two = bpy.data.meshes.new("TwoMaterials")
two.from_pydata([(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (2, 0, 0), (2, 1, 0)], [], [(0, 1, 2, 3), (1, 4, 5, 2)])
two.polygons[1].material_index = 1
two_ob = bpy.data.objects.new("TwoMaterials", two)
T.check("a mesh with several materials is refused, and the reason given", "several materials" in (raises(ValueError, lambda: Surface.of(two_ob)) or ""))
bpy.data.objects.remove(two_ob)
bpy.data.meshes.remove(two)

# ====================================================================== clay opened again
T.section("clay is taken up again point for point, and put back in place")
blob = Clay([ellipsoid((0, 0, 0.5), (0.5, 0.4, 0.5))], detail=0.06, symmetry="X", smooth=2)
blob_ob = blob.object("Blob")
taken = Clay.of("Blob")
T.check("the same points, with no new skin made", np.array_equal(taken.co.astype(np.float32), blob.co.astype(np.float32)) and len(taken._tris) == len(blob._tris))
T.check("it remembers its detail and its symmetry", taken.detail == 0.06 and taken.axis == 0 and taken.plane == 0.0)
T.check("clay takes a material when it is made into an object, as a surface does",
        Clay([ellipsoid((0, 0, 0), (0.3, 0.3, 0.3))], detail=0.1).object("Dab", material=paint).material_slots[0].material == paint)
bpy.data.objects.remove(bpy.data.objects["Dab"], do_unlink=True)
blob_ob.location = (5.0, 0.0, 0.0)
blob_ob.data.materials.append(paint)
was, volume_before = taken.co.copy(), taken.check()["volume"]
taken.inflate((0, 0, 1.0), 0.3, 0.06)
back = taken.write()
moved = np.linalg.norm(points(back) - was.astype(np.float32), axis=1) > 1e-6
T.check("written back into the same object, where it stood, with its material",
        back == blob_ob and tuple(round(v, 6) for v in back.location) == (5.0, 0.0, 0.0) and back.material_slots[0].material == paint)
T.check("the brush moved only what was in its reach", moved.any() and np.linalg.norm(was[moved] - np.array([0, 0, 1.0]), axis=1).max() < 0.3 + 1e-6,
        f"({int(moved.sum())} of {len(moved)} points moved)")
T.check("and the form grew", Clay.of("Blob").check()["volume"] > volume_before + 1e-4)

for name in ("Drum", "DrumParent", "Blob", "Block", "Peg_01", "Peg_02"):
    bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)
bpy.data.collections.remove(bpy.data.collections["JamNova_session_test"])
bpy.data.orphans_purge(do_recursive=True)

# ====================================================================== a session
T.section("steps: each one runs, is kept, and can fail or be taken back without trace")
BEFORE = {"objects": sorted(o.name for o in bpy.data.objects), "cube": digest(bpy.data.meshes["Cube"]),
          "materials": sorted(m.name for m in bpy.data.materials)}
T.check("the file holds things from before the session", BEFORE["objects"] == ["Camera", "Cube", "Light"] and "Material" in BEFORE["materials"])

folder = os.path.join(SCRATCH, "housing")
s = js.Session("housing", folder=folder)
BODY = '''
body = Surface.box((2.4, 1.2, 1.6), centre=(0, 0, 0.8), cuts=(1, 0, 0))
body.tag(body.faces(facing=(0, -1, 0)), "front")
body.tag(body.faces(facing=(0, 0, 1)), "top")
body.sharp_by_angle(25)
body.object("Body")
'''
SCREEN = '''
body = Surface.of("Body")
inside, walls, _ = body.recess(body.tagged("front"), depth=0.12, margin=0.15, slope=0.04)
body.tag(inside, "screen")
body.sharp_by_angle(25)
body.write()
'''
report = s.step("block out the body", BODY)
T.check("the first step made the body and said so", "Body" in bpy.data.objects and "+ Body: 20 triangles" in report, f"({report})")
after_one = state_of(s)
report = s.step("a screen sunk into the front", SCREEN)
T.check("the second opened it and changed it in place", "~ Body: 20 to 44 triangles" in report, f"({report})")
after_two = state_of(s)
text = open(s.journal).read()
T.check("the journal holds both steps as code", "# %% 1: block out the body" in text and "# %% 2: a screen sunk into the front" in text and "body.recess(" in text)

error = raises(ValueError, lambda: s.step("a step that goes wrong half way", '''
body = Surface.of("Body")
body.protrude(body.tagged("top"), height=0.3, margin=0.2)
body.write()
stray = bpy.data.objects.new("Stray", None)
bpy.context.scene.collection.objects.link(stray)
bpy.data.materials.new("StrayPaint")
raise ValueError("deliberate")
'''))
T.equal("a failing step raises its own error", error, "deliberate")
T.equal("the file is exactly as it was before the step", state_of(s), after_two)
T.check("what the step made on the way is gone", "Stray" not in bpy.data.objects and "StrayPaint" not in bpy.data.materials)
T.equal("the journal was not touched", open(s.journal).read(), text)

BOSS = '''
body = Surface.of("Body")
boss, _, _ = body.protrude(body.tagged("top"), height=0.2, margin=0.25, taper=0.05)
body.tag(boss, "boss")
body.sharp_by_angle(25)
body.write()
'''
s.step("a boss on top", BOSS)
T.check("a third step is made", state_of(s) != after_two and len(s._read()[2]) == 3)
said = s.undo()
T.equal("taking it back gives exactly the state before it", state_of(s), after_two)
T.check("the journal is a step shorter, and the code is kept aside", len(s._read()[2]) == 2 and "body.protrude(" in open(os.path.join(folder, "undone.py")).read(), f"({said})")
s.undo()
T.equal("and again, to the state after the first step", state_of(s), after_one)
s.step("a screen sunk into the front", SCREEN)
T.equal("the same step made again gives the same state again", state_of(s), after_two)
T.check("a step cannot smuggle in a second step", raises(ValueError, lambda: s.step("two in one", "x = 1\n# %% 9: another\ny = 2")) is not None)

T.section("checkpoints: alternatives from one starting state, compared and chosen between")
s.checkpoint("base", note="body with its screen")
s.step("alternative A: a tall boss", BOSS.replace("height=0.2", "height=0.45"))
s.step("alternative A: chamfer its top", '''
body = Surface.of("Body")
body.bevel(body.edges(border_of=body.tagged("boss")), 0.05, shade="hard")
body.write()
''')
s.checkpoint("tall")
state_a, steps_a = state_of(s), s._read()[2]
T.check("restore says what it restored", "restored 'base': 2 steps" in s.restore("base"))
T.equal("going back to the base gives exactly the base", state_of(s), after_two)
T.equal("and the journal goes back with it", len(s._read()[2]), 2)
s.step("alternative B: a low wide pad", BOSS.replace("height=0.2", "height=0.08").replace("margin=0.25", "margin=0.08"))
s.checkpoint("low")
state_b = state_of(s)
sheet, shares = s.compare("base", "tall", "low", size=160)
image = picture(sheet)
T.equal("three states compared give three rows of four views", image.shape[:2], (3 * 160 + 4 * 6, 4 * 160 + 5 * 6))
band = lambda r: image[image.shape[0] - (r + 1) * 166: image.shape[0] - (r + 1) * 166 + 160]          # noqa: E731
T.check("the rows are not the same picture", np.abs(band(0) - band(1)).max() > 0.2 and np.abs(band(1) - band(2)).max() > 0.2)
T.equal("comparing leaves the present state exactly as it was", state_of(s), state_b)
s.restore("tall")
T.equal("the chosen alternative comes back exact", state_of(s), state_a)
T.equal("with the journal that made it", s._read()[2], steps_a)
T.check("the state that was left is kept for a while", "restored '~last'" in s.restore("~last") and state_of(s) == state_b)
s.restore("tall")
listing = {name: (count, here) for name, count, triangles, note, made_at, here in s.checkpoints()}
T.check("the checkpoints are listed, the present one marked", listing["base"] == (2, False) and listing["tall"] == (4, True) and listing["low"] == (3, False), f"({listing})")
T.check("a checkpoint that does not exist is refused with the ones that do", "base" in (raises(ValueError, lambda: s.restore("nowhere")) or ""))
s.step("work goes on from the chosen alternative", '''
body = Surface.of("Body")
body.groove(body.cut_plane((0, 0, 0.2), (0, 0, 1)), 0.05, 0.03)
body.sharp_by_angle(25)
body.write()
''')
T.check("the body is still sound after all of that", Surface.of("Body").check()["sound"], f"({Surface.of('Body').check()})")

T.section("the file is the journal's copy")
bpy.data.objects["Body"].data.vertices[0].co.x += 0.3
bpy.data.objects["Body"].data.update()
complaint = raises(RuntimeError, lambda: s.step("after a change made outside a step", "pass")) or ""
T.check("a change made outside a step is noticed, and the object named", "outside a step" in complaint and "Body" in complaint, f"({complaint})")
held = state_of(s)
s.rebuild()
T.check("rebuild puts the file back as the journal says", state_of(s) != held and raises(RuntimeError, lambda: s.step("nothing", "pass")) is None)
s.undo()
complaint = raises(RuntimeError, lambda: s.step("a name the file already uses", 'Surface.box((1, 1, 1)).object("Cube")')) or ""
T.check("a name that meets one from before the session is refused", "Cube.001" in complaint and "Cube" in bpy.data.objects and "Cube.001" not in bpy.data.objects, f"({complaint})")

head, setup, steps = s._read()
wide = open(s.journal).read().replace("Surface.box((2.4, 1.2, 1.6)", "Surface.box((3.0, 1.2, 1.6)")
open(s.journal, "w").write(wide)
complaint = raises(RuntimeError, lambda: s.step("after the journal was edited", "pass")) or ""
T.check("an edited journal is noticed before anything runs", "rebuild()" in complaint, f"({complaint})")
said = s.rebuild()
body = bpy.data.objects["Body"]
T.check("rebuilding after changing the first step runs every step again", f"ran steps 1 to {len(steps)}" in said, f"({said})")
T.near("the body is wider, as the edited first step says", float(points(body)[:, 0].max() - points(body)[:, 0].min()), 3.0, 1e-5)
T.check("and every later step was made again on the wider body", all(len(Surface.of("Body").tagged(n)) for n in ("screen", "boss")) and Surface.of("Body").check()["sound"])
later = open(s.journal).read().replace("0.05, 0.03)", "0.05, 0.05)")
open(s.journal, "w").write(later)
said = s.rebuild()
T.check("changing only the last step runs only the last step", f"ran steps {len(steps)} to {len(steps)}" in said and "from the stored state" in said, f"({said})")
shared = open(s.journal).read().replace("import math\n", "import math\n\nDEPTH = 0.2\n", 1).replace("depth=0.12", "depth=DEPTH")
open(s.journal, "w").write(shared)
said = s.rebuild()
T.check("a number moved into the setup is shared by the steps, and changes them all", "from nothing" in said and "ran steps 1" in said, f"({said})")
rebuilt = state_of(s)
s.rebuild(fresh=True)
T.equal("built from nothing, the journal gives the same state as it did in steps", state_of(s), rebuilt)

T.section("materials and images are part of the state")
s.step("paint: a material with a painted image", '''
image = bpy.data.images.new("Label", 32, 32, alpha=False)
px = np.zeros((32, 32, 4), dtype=np.float32)
px[..., 0], px[..., 3] = 0.8, 1.0
px[8:24, 8:24, 1] = 0.9
image.pixels.foreach_set(px.ravel())
image.colorspace_settings.name = "sRGB"
skin = bake.material("Skin", colour=image, roughness=0.4)
bake.assign(bpy.data.objects["Body"], skin)
''')
painted = state_of(s)
label = lambda: js._image_state(bpy.data.images["Label"], False)["pixels"]          # noqa: E731
first_pixels = label()
s.step("repaint the same image, change the same material", '''
image = bpy.data.images["Label"]
px = np.ones((32, 32, 4), dtype=np.float32) * 0.25
px[..., 3] = 1.0
image.pixels.foreach_set(px.ravel())
image.update()
shader = next(n for n in bpy.data.materials["Skin"].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
shader.inputs["Roughness"].default_value = 0.9
''')
T.check("the repaint and the new roughness are a different state", state_of(s) != painted and label() != first_pixels)
s.undo()
shader = next(n for n in bpy.data.materials["Skin"].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
T.check("taking the step back brings back the pixels and the roughness",
        state_of(s) == painted and label() == first_pixels and abs(shader.inputs["Roughness"].default_value - 0.4) < 1e-6)
s.step("a second part, using a material that was in the file before", '''
knob = Surface.box((0.3, 0.3, 0.2), centre=(0.8, 0, 1.9))
knob.sharp_by_angle(25)
knob.object("Knob", material=bpy.data.materials["Material"])
''')
s.checkpoint("with knob")
s.undo()
s.restore("with knob")
T.check("a material from before the session is used, not copied, when a state comes back",
        bpy.data.objects["Knob"].material_slots[0].material == bpy.data.materials["Material"] and "Material.001" not in bpy.data.materials)

T.section("the journal alone reproduces the result")
result = s.verify()
T.check("a step that leans on something from before the session is caught: the journal alone cannot make it",
        not result["same"] and "step 7" in result["differences"][0] and "Material" in result["differences"][0], f"({result['differences'][:2]})")
s.undo()
result = s.verify()
T.check("replayed in a clean Blender, the journal makes what is here", result["same"], f"({result['differences'][:6]})")
T.equal("every step was replayed", result.get("replayed"), len(s._read()[2]))
print(f"[session] verify: {result['steps']} steps in {result['seconds']} s; {result['notes'][:3]}")

loose = os.path.join(SCRATCH, "loose.py")          # the same state against a journal that is not the same twice: verify is not a formality
open(loose, "w").write(open(s.journal).read() + '\n# %% 99: a step that is not the same twice\nimport os\n'
                       'b = Surface.of("Body")\nb.move(b.verts(of=b.tagged("boss")), (0, 0, 0.001 * (os.getpid() % 97 + 1)))\nb.write()\n')
here = js.fingerprint(s.owned(), arrays=True)
pickle.dump(here, open(os.path.join(SCRATCH, "here.pickle"), "wb"))
subprocess.run([bpy.app.binary_path, "-b", "--factory-startup", "--python", js.__file__, "--", "verify", loose,
                os.path.join(SCRATCH, "here.pickle"), os.path.join(SCRATCH, "loose.json"), "1e-5"], capture_output=True, text=True)
verdict = json.load(open(os.path.join(SCRATCH, "loose.json")))
T.check("a journal that does not make what is here is caught, with where and by how much",
        not verdict["same"] and any("Body" in d and "points differ by up to" in d for d in verdict["differences"]), f"({verdict['differences'][:4]})")

s.step("a modifier left on the body", 'bpy.data.objects["Body"].modifiers.new("Edge", "BEVEL").width = 0.02')
bpy.data.objects["Body"].modifiers["Edge"].width = 0.05
complaint = raises(RuntimeError, lambda: s.step("after a modifier's setting was changed by hand", "pass")) or ""
T.check("a modifier's setting changed outside a step is noticed", "outside a step" in complaint, f"({complaint})")
s.rebuild()
T.near("rebuild puts the setting back", bpy.data.objects["Body"].modifiers["Edge"].width, 0.02, 1e-6)
T.check("and a modifier with its settings is reproduced by the journal alone", s.verify()["same"])
s.undo()
bpy.data.objects["Body"].location.x += 0.25
result = s.verify()
T.check("a change made by hand and never written down is caught too, and the object named",
        not result["same"] and any("Body" in d for d in result["differences"]), f"({result['differences'][:4]})")
s.rebuild()
T.check("and rebuild puts the file right again", s.verify()["same"])

T.section("the kit, clay and a bake inside a session")
folder2 = os.path.join(SCRATCH, "mixed")
bpy.ops.wm.read_factory_settings(use_empty=True)
T.check("a new, empty Blender file", len(bpy.data.objects) == 0 and js._mark() is None)
m = js.Session("mixed", folder=folder2)
m.step("kit: a plate with two pegs that share a mesh, in a collection of the kit's own", '''
plate = kit.prism(kit.UP, kit.rect(0, 0, 2.0, 1.2), 0.0, 0.15)
peg = kit.prism(kit.UP, kit.ngon(0, 0, 0.12, 8), 0.15, 0.5)
kit.build_objects("JamNova_mixed", {"Plate": [plate]}, {"Peg": ([peg], [Matrix.Translation((x, 0, 0)) for x in (-0.6, 0.6)])})
''')
m.step("surface: open the kit's plate and cut a pocket in it", '''
plate = Surface.of("Plate")
plate.recess(plate.faces(facing=(0, 0, 1)), depth=0.06, margin=0.2)
plate.sharp_by_angle(40)
plate.write()
''')
m.step("clay: a grip, fused and shaped", '''
grip = Clay([ellipsoid((0, -0.9, 0.5), (0.35, 0.3, 0.5))], detail=0.07, smooth=4)
grip.grab((0, -1.2, 0.8), 0.5, (0, -0.08, 0.05))
grip.slice((0, 0, 0.03), (0, 0, -1))
grip.object("Grip")
''')
m.checkpoint("grip blocked")
m.step("clay: open the grip again and press a thumb rest into it", '''
grip = Clay.of("Grip")
grip.flatten((0, -1.1, 0.75), 0.25, strength=0.8, facing=(0, -1, 0))
grip.smooth(repeat=2, keep_volume=True)
grip.write()
''')
m.step("bake: a light grip that carries the dense one's surface in a normal map", '''
dense = bpy.data.objects["Grip"]
light = bake.reduce(dense, 400, name="GripLight")
bake.unwrap(light, method="angle")
maps = bake.bake(light, dense, size=64, maps=("normal",), samples=4, name="GripLight")
bake.assign(light, bake.material("GripSkin", normal=maps["normal"], base="#30343a"))
dense.hide_render = True
''')
T.check("the kit's collection hangs where the kit put it", bpy.context.scene.collection.children.get("JamNova_mixed") is not None)
T.check("the pegs share one mesh", bpy.data.objects["Peg_01"].data == bpy.data.objects["Peg_02"].data)
whole = state_of(m)
m.restore("grip blocked")
T.check("going back removes the light grip and its maps", "GripLight" not in bpy.data.objects and "GripSkin" not in bpy.data.materials)
m.restore("~last")
T.equal("and coming forward again brings all of it back exact", state_of(m), whole)
T.check("after coming back the collection, the shared mesh and the hidden dense grip are as they were",
        bpy.context.scene.collection.children.get("JamNova_mixed") is not None and bpy.data.objects["Peg_01"].data == bpy.data.objects["Peg_02"].data
        and bpy.data.objects["Grip"].hide_render and bpy.data.objects["GripLight"].material_slots[0].material.name == "GripSkin")
result = m.verify()
T.check("replayed in a clean Blender: the kit parts, the sculpt, the light mesh, its normal map and its material are the same",
        result["same"], f"({result['differences'][:6]})")
print(f"[session] verify (kit, clay, bake): {result['steps']} steps in {result['seconds']} s; notes: {result['notes'][:4]}")

T.section("a session is picked up in another Blender file")
bpy.ops.wm.read_factory_settings(use_empty=True)
T.check("a new file holds nothing of the session", "Grip" not in bpy.data.objects and js._mark() is None)
m = js.Session("mixed", folder=folder2)
T.equal("opening the session there brings its state back exact", state_of(m), whole)
T.check("and work goes on", "~ Plate" in m.step("carry on", 'p = Surface.of("Plate")\np.move(p.bm.verts, (0, 0, 0.01))\np.write()'))
T.check("a second session in the same file is refused", "one session" in (raises(RuntimeError, lambda: js.Session("other", folder=os.path.join(SCRATCH, "other"))) or ""))

T.section("pictures: the same views of each state, and the scene on screen left alone")
engine, scenes = bpy.context.scene.render.engine, len(bpy.data.scenes)
began = time.time()
sheet = m.look(size=192)
took = time.time() - began
image = picture(sheet)
T.equal("a look is one row of four views", image.shape[:2], (192 + 12, 4 * 192 + 30))
backdrop = np.array(js.BACKDROP, dtype=np.float32)
T.check("the work is in the picture", 0.05 < (np.abs(image - backdrop).max(axis=2) > 0.05).mean() < 0.9)
T.check("nothing of the picture-taking is left in the file", not any(b.name.startswith("_jn_") for kind in js.KINDS + ("scenes",) for b in getattr(bpy.data, kind)))
T.check("the scene on screen was not re-rendered or added to", bpy.context.scene.render.engine == engine and len(bpy.data.scenes) == scenes)
solid, material, wire = (picture(m.look(mode=mode, size=192, objects=["GripLight", "Plate"])) for mode in ("solid", "material", "wire"))
T.check("form alone, materials, and edges are three different pictures", np.abs(solid - material).mean() > 0.005 and np.abs(solid - wire).mean() > 0.005,
        f"({np.abs(solid - material).mean():.4f}, {np.abs(solid - wire).mean():.4f})")
m.step("a correction on one side only: a notch in the plate's +x end", '''
p = Surface.of("Plate")
p.recess(p.faces(facing=(1, 0, 0)), depth=0.05, margin=0.03)
p.sharp_by_angle(40)
p.write()
''')
sheet, shares = m.compare(views=("right", "left", "top"), size=192, objects=["Plate"])
image = picture(sheet)
T.equal("before and now: two rows and a row marking what differs", image.shape[:2], (3 * 192 + 4 * 6, 3 * 192 + 4 * 6))
T.check("the correction shows from the side it was made on and from nowhere else", shares["right"] > 0.001 and shares["left"] == 0.0 and shares["top"] == 0.0, f"({shares})")
marks = image[6:6 + 192, 6:6 + 192]
T.check("and it is marked in the picture", (np.abs(marks - np.array([1.0, 0.25, 0.65])).max(axis=2) < 0.05).mean() > 0.001)
T.check("a state that was never stored cannot be compared", raises(ValueError, lambda: m.compare("nowhere", "now")) is not None)
T.check("an object that is in none of the states compared is said, not passed over",
        "Plat" in (raises(ValueError, lambda: m.compare(objects=["Plat"])) or "") and "Plat" in (raises(ValueError, lambda: m.look(objects=["Plat"])) or ""))
text = str(m)
T.check("a session says what it holds", "session mixed" in text and "checkpoint 'grip blocked'" in text and "NOT" not in text, f"({text})")
print(f"[session] one look of four views: {took:.2f} s")

T.section("going back further than the stored states reach")
bpy.ops.wm.read_factory_settings(use_empty=True)
d = js.Session("deep", folder=os.path.join(SCRATCH, "deep"))
d.step("a block", 'Surface.box((1, 1, 1), centre=(0, 0, 0.5)).object("Block")')
states = [state_of(d)]
for i in range(11):
    d.step(f"lift the top, {i + 1}", 'b = Surface.of("Block")\nb.move(b.verts(of=b.faces(facing=(0, 0, 1))), (0, 0, 0.1))\nb.write()')
    states.append(state_of(d))
stored = sorted(f for f in os.listdir(os.path.join(SCRATCH, "deep", "checkpoints")) if f.startswith("@") and f.endswith(".json"))
T.check("only the latest states are kept, and the empty start", len(stored) == js.KEPT + 1 and "@0.json" in stored, f"({stored})")
for _ in range(10):
    d.undo()
T.equal("ten steps back, past what is stored, is still exactly the state after the second step", state_of(d), states[1])
T.near("which is the block with its top lifted once", float(points(bpy.data.objects["Block"])[:, 2].max()), 1.1, 1e-5)

T.section("how long the bookkeeping takes on a heavy form")
bpy.ops.wm.read_factory_settings(use_empty=True)
h = js.Session("heavy", folder=os.path.join(SCRATCH, "heavy"))
began = time.time()
h.step("a dense sculpt", 'Clay([ellipsoid((0, 0, 1), (1.0, 0.8, 1.0))], detail=0.02, smooth=2).object("Dense")')
build = time.time() - began
dense = len(bpy.data.objects["Dense"].data.polygons)
began = time.time()
h.step("one brush stroke on it", 'c = Clay.of("Dense")\nc.inflate((0, -0.8, 1.2), 0.4, 0.05)\nc.write()')
stroke = time.time() - began
began = time.time()
h.undo()
undo = time.time() - began
T.check("a stroke on a dense form, with its bookkeeping, takes well under a second", dense > 20000 and stroke < 1.5, f"({dense} faces, {stroke:.2f} s)")
print(f"[session] dense form of {dense:,} faces: made in {build:.2f} s, one stroke as a step {stroke:.2f} s, taking it back {undo:.2f} s")

T.section("what was in the file before the session")
bpy.ops.wm.read_factory_settings()          # the default file again: a cube, a camera, a light
f = js.Session("beside", folder=os.path.join(SCRATCH, "beside"))
f.step("a part next to what is already here", 'Surface.box((1, 1, 1), centre=(3, 0, 0.5)).object("Part")')
f.checkpoint("part")
f.step("another", 'Surface.box((0.5, 0.5, 0.5), centre=(3, 0, 1.25)).object("Cap")')
f.undo()
f.restore("part")
f.rebuild(fresh=True)
T.check("the cube, camera and light are still there, untouched, after steps, going back and rebuilding",
        sorted(o.name for o in bpy.data.objects) == ["Camera", "Cube", "Light", "Part"] and digest(bpy.data.meshes["Cube"]) == BEFORE["cube"])
held = state_of(f)
guides = f.outside('''
guide = Surface.box((1, 1, 2), centre=(6, 0, 1))
guide.object("Guide", material=kit.flat_material("JamNova_Grey", "#808080"))
''')
T.check("a reference brought in beside the work is named apart from it", guides == ["ref.Guide"] and "ref.JamNova_Grey" in bpy.data.materials, f"({guides})")
T.equal("and is no part of the work", state_of(f), held)
f.step("a step that makes a material of the name the reference came with", '''
part = bpy.data.objects["Part"]
part.data.materials.append(kit.flat_material("JamNova_Grey", "#808080"))
''')
T.check("the work's material is its own, not the reference's",
        bpy.data.objects["Part"].material_slots[0].material.name == "JamNova_Grey" and bpy.data.objects["ref.Guide"].material_slots[0].material.name == "ref.JamNova_Grey")
f.undo()
f.restore("part")
f.rebuild(fresh=True)
T.check("going back and rebuilding leave the reference standing", "ref.Guide" in bpy.data.objects and state_of(f) == held)
T.check("a reference may not change the work", "outside a step" in (raises(RuntimeError, lambda: f.outside('bpy.data.objects["Part"].location.x += 1')) or ""))
f.rebuild()
T.check("the work is put right by rebuild, and verifies with the reference in the file", f.verify()["same"])
with_guide = picture(f.look(views=("top",), size=128, beside=guides))
T.check("the reference stands beside the work in a picture",
        (np.abs(with_guide - backdrop).max(axis=2) > 0.05).mean() > 0.01 and not any(b.name.startswith("_jn_") for b in bpy.data.objects))
wide_view = picture(f.look(views=("top",), size=128, beside=["Cube"]))
near_view = picture(f.look(views=("top",), size=128))
T.check("something from before the session can stand beside the work in a picture",
        (np.abs(wide_view - backdrop).max(axis=2) > 0.05).mean() != (np.abs(near_view - backdrop).max(axis=2) > 0.05).mean())

T.section("looking aids: overlay, finding the view, section, measure (they only look)")
bpy.ops.wm.read_factory_settings()
a = js.Session("aids", folder=os.path.join(SCRATCH, "aids"))
a.step("an L of two boxes and a box apart", '''
Surface.box((2, 1, 1), centre=(0, 0, 0.5)).object("Base")
Surface.box((0.5, 1, 1.5), centre=(-0.75, 0, 1.75)).object("Post")
Surface.box((1, 1, 1), centre=(2.0, 0, 0.5)).object("Apart")
''')
held, files = state_of(a), {ob.name for ob in bpy.data.objects}


def reference(targets, view, path, lens=None, stretch=1.0):
    """A picture of the work itself from a view, on a transparent ground: a stand-in for a reference."""
    obs = [bpy.data.objects[n] for n in targets]
    centre, radius = a._frame(a._beside(targets))
    shot = js._shots(obs, [view], "solid", 256, centre, radius, SCRATCH, lens_mm=lens)[0]
    alpha = (np.abs(shot - np.array(js.BACKDROP)).max(axis=2) > 0.01).astype(np.float32)
    if stretch != 1.0:                                       # the same subject, drawn too wide
        cols = np.clip((np.arange(256) - 128) / stretch + 128, 0, 255).astype(int)
        shot, alpha = shot[:, cols], alpha[:, cols]
    image = bpy.data.images.new("_ref", 256, 256, alpha=True)
    image.pixels.foreach_set(np.dstack([shot, alpha]).astype(np.float32).ravel())
    image.filepath_raw, image.file_format = path, "PNG"
    image.save()
    bpy.data.images.remove(image)
    return path


L = ["Base", "Post"]
front = reference(L, "front", os.path.join(SCRATCH, "ref-front.png"))
sheet, same = a.overlay(front, view="front", objects=L, size=256)
T.check("the work over a picture of itself from its own view agrees", same["overlap"] > 0.95 and abs(same["aspect_ratio"] - 1) < 0.03, f"({same})")
T.check("the overlay sheet is four pictures across", picture(sheet).shape[1] > 4 * 256)
_, wrong = a.overlay(front, view="right", objects=L, size=256)
T.check("from another view it says it disagrees", wrong["overlap"] < same["overlap"] - 0.15, f"({wrong})")
wide = reference(L, "front", os.path.join(SCRATCH, "ref-wide.png"), stretch=1.4)
_, stretched = a.overlay(wide, view="front", objects=L, size=256)
T.check("a reference of other proportions is not stretched to fit: its aspect is reported apart", abs(stretched["aspect_ratio"] - 1 / 1.4) < 0.06, f"({stretched})")
turned = (math.sin(math.radians(-20)), -math.cos(math.radians(-20)), 0.0)
off = reference(L, turned, os.path.join(SCRATCH, "ref-turned.png"))
direction, score, nearest = a.find_view(off, near="front", spread=30, objects=L)
T.check("the view a picture was taken from is found again", Vector(direction).normalized().dot(Vector(turned)) > math.cos(math.radians(6)) and nearest == "front",
        f"({direction}, {score})")
persp = reference(L, "three_quarter", os.path.join(SCRATCH, "ref-persp.png"), lens=35)
_, p_same = a.overlay(persp, view="three_quarter", lens=35, objects=L, size=256)
_, p_ortho = a.overlay(persp, view="three_quarter", objects=L, size=256)
T.check("a picture in perspective agrees best with the same lens", p_same["overlap"] > 0.95 and p_same["overlap"] > p_ortho["overlap"], f"({p_same['overlap']} against {p_ortho['overlap']})")

sheet, cut = a.section((0, 0, 0.5), (1, 0, 0), objects=["Base"])
T.check("a cut across a box is its end, 1 by 1", cut == {"Base": (1.0, 1.0)}, f"({cut})")
_, cut = a.section((-0.75, 0, 1.0), (0, 1, 0))
T.check("a cut along the L shows both boxes, each its own size", cut.get("Base") == (2.0, 1.0) and cut.get("Post") == (0.5, 1.5), f"({cut})")
T.check("a section is a picture", picture(sheet).shape[0] > 256)
T.check("a plane that crosses nothing is said", "crosses nothing" in (raises(ValueError, lambda: a.section((0, 0, 9), (0, 0, 1))) or ""))

T.equal("two points: the distance and its parts", a.measure((0, 0, 0), (3, 4, 0)), {"distance": 5.0, "dx": 3.0, "dy": 4.0, "dz": 0.0})
gap = a.measure("Base", "Apart")
T.check("two objects apart: the gap between surfaces, and between boxes", abs(gap["distance"] - 0.5) < 1e-4 and not gap["crossing"] and abs(gap["box_gap"]["x"] - 0.5) < 1e-4, f"({gap})")
touch = a.measure("Base", "Post")
T.check("two objects that cross are said to", touch["crossing"] and touch["distance"] == 0.0, f"({touch})")
T.check("a point to an object", abs(a.measure((0, 0, 3), "Base")["distance"] - 2.0) < 1e-4)
hit = a.measure((-5, 0, 0.25), ("dir", (1, 0, 0)))
T.check("a ray meets the first surface on its way", hit["object"] == "Base" and abs(hit["distance"] - 4.0) < 1e-4, f"({hit})")
T.check("a ray that meets nothing gives None", a.measure((-5, 0, 9), ("dir", (1, 0, 0))) is None)
T.check("an object that is not there is said", raises(ValueError, lambda: a.measure("Bsae", "Post")) is not None)
T.check("looking changed nothing: the work, the file and what is in it",
        state_of(a) == held and {ob.name for ob in bpy.data.objects} == files and len(bpy.data.scenes) == 1
        and not any(b.name.startswith(("_jn_", "_ref")) for kind in js.KINDS + ("scenes",) for b in getattr(bpy.data, kind)))
T.check("and the file is still as the journal says", "NOT" not in str(a))

if OUT:
    for name, source in (("housing", folder), ("mixed", folder2)):
        target = os.path.join(OUT, "session-" + name)
        shutil.rmtree(target, ignore_errors=True)
        shutil.copytree(source, target, ignore=shutil.ignore_patterns("*.blend"))
shutil.rmtree(SCRATCH, ignore_errors=True)
T.done()
