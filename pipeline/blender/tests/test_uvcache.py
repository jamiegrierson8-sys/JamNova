"""Technical test of the unwrap cache in jamnova_paint (packed UVs kept on disk by content).

The same small asset is painted in fresh background Blender processes, as builds are: with the
cache off, with it on and empty (a miss, which stores), and with it on and filled (a hit).
Everything the cache could disturb must be identical bit for bit: every corner's UV, the UV
report (to nine places: it sums in face order), the faces removed, the painted texture and the exported GLB. Then each input the packed UVs depend on
must change the key (a moved vertex, the margin, the angle, a hidden face, the weights, a moved
part), and an unreadable or mismatched entry must be a miss, never used and never an error.

(One process per paint matters: within one process, data left by an earlier paint can change the
order in which a join takes faces. That is a different mesh and rightly a different key, but it
would make a comparison between paints in one process meaningless.)
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile

import bmesh
import bpy
import numpy as np
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import jamnova_paint as paint

COL = "JN_uvcache_test"


def swatches():
    image = bpy.data.images.new("UC_swatches", 64, 16)
    px = np.ones((16, 64, 4), dtype=np.float32)
    for k, colour in enumerate(((0.8, 0.1, 0.1), (0.1, 0.2, 0.8), (0.1, 0.7, 0.2), (0.9, 0.9, 0.9))):
        px[:, k * 16:(k + 1) * 16, :3] = colour
    image.pixels.foreach_set(px.ravel())
    return image


def part(name, size, at, column, sphere=False):
    bm = bmesh.new()
    m = Matrix.Translation(at) @ Matrix.Diagonal((*size, 1.0))
    if sphere:
        bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=0.5, matrix=m)
    else:
        bmesh.ops.create_cube(bm, size=1.0, matrix=m)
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


def parts(shift=0.0):
    made = [part("UC_Body", (2.0, 1.4, 1.0), (0.0, 0.0, 0.5), 0), part("UC_Knob", (0.6, 0.6, 0.6), (0.4 + shift, 0.0, 1.2), 1, sphere=True),
            part("UC_Post", (0.3, 0.3, 1.2), (-0.6, 0.0, 1.5), 2)]
    bpy.context.view_layer.update()
    return made


def child(spec):
    """One paint in this (fresh) process; writes what a build would keep to spec["out"]."""
    os.environ["JAMNOVA_UV_CACHE"] = spec["cache"]
    p = paint.Painter(parts(spec.get("shift", 0.0)), "UC_asset", swatches(), size=256, weights=spec.get("weights"))
    mesh = p.ob.data
    uv = np.empty(len(mesh.loops) * 2, dtype=np.float32)
    mesh.uv_layers["paint"].uv.foreach_get("vector", uv)
    uv = uv.reshape(-1, 2)[paint._canonical(mesh)[2]]       # every corner's UV, in an order the join cannot change
    p.occlude(0.8)
    p.edges()
    folder = os.path.dirname(spec["out"])
    main = p.finish(folder, "uc-asset", out=128, collection=COL)[0]
    glb = os.path.join(folder, "uc-asset.glb")
    with bpy.context.temp_override(selected_objects=[main], active_object=main, object=main):
        bpy.ops.export_scene.gltf(filepath=glb, use_selection=True, export_format="GLB")
    digest = lambda path: hashlib.sha256(open(path, "rb").read()).hexdigest()
    report = {k: (round(v, 9) if isinstance(v, float) else v) for k, v in p.report.items()}   # sums in face order: last digits vary
    json.dump(dict(uv=hashlib.sha256(uv.tobytes()).hexdigest(), report=report, culled=p.culled,
                   texture=digest(os.path.join(folder, "uc-asset.png")), glb=digest(glb)), open(spec["out"], "w"))


if "--uvcache-child" in sys.argv:
    child(json.loads(sys.argv[sys.argv.index("--uvcache-child") + 1]))
    sys.exit(0)

import harness  # noqa: E402  (the parent only)

T = harness.Run("uvcache")
scratch = tempfile.TemporaryDirectory()
cache = os.path.join(scratch.name, "uv-cache")
runs = 0


def paint_once(setting, **kw):
    global runs
    runs += 1
    folder = os.path.join(scratch.name, f"run{runs}")
    os.makedirs(folder)
    spec = dict(cache=setting, out=os.path.join(folder, "result.json"), **kw)
    done = subprocess.run([bpy.app.binary_path, "-b", "--factory-startup", "--python", os.path.abspath(__file__), "--",
                           "--uvcache-child", json.dumps(spec)], capture_output=True, text=True)
    if done.returncode != 0 or not os.path.exists(spec["out"]):
        raise RuntimeError("the paint failed:\n" + done.stdout[-2000:] + done.stderr[-2000:])
    return json.load(open(spec["out"]))


def entries():
    return sorted(f for f in os.listdir(cache) if f.endswith(".npz")) if os.path.isdir(cache) else []


T.section("the cache changes nothing (each paint in its own Blender, as builds are)")
off = paint_once("off")
T.equal("with the cache off nothing is stored", entries(), [])
miss = paint_once(cache)
stored = entries()
T.equal("a miss stores one entry per unwrap (before and after the buried faces go)", len(stored), 2)
hit = paint_once(cache)
T.equal("a hit stores nothing new", entries(), stored)
for label, a in (("filled cache (hit)", hit), ("empty cache (miss)", miss)):
    for what in ("uv", "report", "culled", "texture", "glb"):
        T.equal(f"{label}: {what} identical to the cache off", a[what], off[what])
T.check("the hit really was a hit: it stored nothing, so its UVs came from the cache", entries() == stored)

T.section("what changes the key")
paint.Painter(parts(), "UC_key", swatches(), size=256, cull=False)
ob = bpy.data.objects["UC_key"]
mesh = ob.data
base = paint._uv_key(mesh, 66.0, 0.004)
T.equal("the same mesh and settings give the same key", paint._uv_key(mesh, 66.0, 0.004), base)
T.check("another margin is another key", paint._uv_key(mesh, 66.0, 0.006) != base)
T.check("another angle is another key", paint._uv_key(mesh, 60.0, 0.004) != base)
co = np.empty(len(mesh.vertices) * 3, dtype=np.float32)
mesh.vertices.foreach_get("co", co)
moved = co.copy()
moved[0] += 1e-4
mesh.vertices.foreach_set("co", moved)
T.check("a vertex moved a ten-thousandth is another key", paint._uv_key(mesh, 66.0, 0.004) != base)
mesh.vertices.foreach_set("co", co)
T.equal("put back, the key is the first again", paint._uv_key(mesh, 66.0, 0.004), base)
mesh.polygons[0].hide = True
T.check("a hidden face is another key", paint._uv_key(mesh, 66.0, 0.004) != base)
mesh.polygons[0].hide = False
before = set(entries())
paint_once(cache, weights={"Knob": 2.0})
T.check("weights (which reshape the mesh as it is unwrapped) make new entries", len(set(entries()) - before) >= 1)
before = set(entries())
paint_once(cache, shift=0.05)
T.check("a part moved makes new entries", len(set(entries()) - before) >= 1)

T.section("a bad entry is not used")
os.environ["JAMNOVA_UV_CACHE"] = cache
key = paint._uv_key(mesh, 66.0, 0.004)
uv = np.empty(len(mesh.loops) * 2, dtype=np.float32)
mesh.uv_layers.active.uv.foreach_get("vector", uv)
path = os.path.join(cache, key + ".npz")
with open(path, "wb") as fh:
    fh.write(b"not an npz")
T.check("an unreadable entry is a miss, not an error", paint._uv_restore(ob, key) is False)
with open(path, "wb") as fh:
    np.savez(fh, uv=np.zeros(8, dtype=np.float32), vertices=np.zeros(1, bool), edges=np.zeros(1, bool), polygons=np.zeros(1, bool))
T.check("an entry for another number of corners is a miss", paint._uv_restore(ob, key) is False)
after = np.empty(len(mesh.loops) * 2, dtype=np.float32)
mesh.uv_layers.active.uv.foreach_get("vector", after)
T.check("and a miss leaves the UVs as they were", after.tobytes() == uv.tobytes())
paint._uv_store(mesh, key)
T.check("storing replaces the bad entry with a good one", paint._uv_restore(ob, key) is True)
mesh.uv_layers.active.uv.foreach_get("vector", after)
T.check("which gives back the same UVs", after.tobytes() == uv.tobytes())

os.environ.pop("JAMNOVA_UV_CACHE", None)
scratch.cleanup()
T.done()
