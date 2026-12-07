"""Probe 2: build an organic form dense first (volumes added and carved, then remeshed and smoothed), and only
then reduce it and bake its detail. The subject is a skull because the request names it; this is a technique
test, not an asset, and it writes only to <out_dir>.

Blender -b --factory-startup --disable-autoexec --python probe_organic.py -- <out_dir> <tag> <low_tris> <texture_px> [planar]
"""
import json
import math
import os
import sys
import time

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import probe_common as pc  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
out, tag, low_tris, px = argv[0], argv[1], int(argv[2]), int(argv[3])
PLANAR = len(argv) > 4 and argv[4] == "planar"
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
T0 = time.time()
VOX = 0.009


def blob(bm, c, r, rot=(0, 0, 0), e=1.0, sub=4, fn=None):
    """An ellipsoid (e = 1) or a rounded block (e < 1) added to bm: centre c, radii r, rotation in degrees.
    fn, if given, reshapes the unit form first (a function of a point on the unit sphere)."""
    tmp = bmesh.new()
    bmesh.ops.create_icosphere(tmp, subdivisions=sub, radius=1.0)
    M = Matrix.Translation(Vector(c)) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4()
    for v in tmp.verts:
        p = v.co
        if e != 1.0:
            p = Vector([math.copysign(abs(a) ** e, a) for a in p])
        if fn:
            p = Vector(fn(p))
        v.co = M @ Vector((p.x * r[0], p.y * r[1], p.z * r[2]))
    me = bpy.data.meshes.new("tmp")
    tmp.to_mesh(me)
    tmp.free()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)


def both(bm, c, r, rot=(0, 0, 0), **kw):
    blob(bm, c, r, rot, **kw)
    blob(bm, (-c[0], c[1], c[2]), r, (rot[0], -rot[1], -rot[2]), **kw)


def obj_from(bm, name):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def apply(o, kind, **kw):
    m = o.modifiers.new(kind, kind)
    for k, v in kw.items():
        setattr(m, k, v)
    pc.only(o)
    bpy.ops.object.modifier_apply(modifier=m.name)


# ---- volumes that are added (front of the skull faces -Y, Z is up, the skull is about one unit tall)
add = bmesh.new()


def cranium(p):
    """One shaped form instead of several balls: narrower towards the forehead, a little wider behind, flatter underneath."""
    front = max(0.0, -p.y)
    x = p.x * (1.0 - 0.20 * front * front) * (1.0 + 0.05 * max(0.0, p.y))
    z = p.z if p.z > -0.55 else -0.55 + (p.z + 0.55) * 0.6
    return (x, p.y, z)


blob(add, (0, 0.035, 0.60), (0.375, 0.485, 0.355), sub=5, fn=cranium)  # cranium, one form that reaches the brow
both(add, (0.21, -0.18, 0.40), (0.15, 0.22, 0.21))                # side walls joining face and cranium
blob(add, (0, -0.30, 0.33), (0.25, 0.20, 0.22), e=0.8)            # core of the face
both(add, (0.155, -0.455, 0.49), (0.15, 0.06, 0.045), (0, 10, 12))    # brow ridges, outer ends lower
blob(add, (0, -0.46, 0.465), (0.07, 0.055, 0.05))                 # between the brows
both(add, (0.27, -0.36, 0.27), (0.11, 0.10, 0.075))               # cheekbones
both(add, (0.34, -0.14, 0.285), (0.028, 0.24, 0.07))              # arches running back from the cheekbones (flat bands)
both(add, (0.305, -0.37, 0.38), (0.05, 0.07, 0.13))               # outer rims of the eye sockets
blob(add, (0, -0.38, 0.13), (0.20, 0.14, 0.12), e=0.85)           # upper jaw
blob(add, (0, -0.475, 0.375), (0.05, 0.05, 0.075))                # bridge of the nose
both(add, (0.255, 0.07, 0.30), (0.085, 0.10, 0.085))              # where the arches meet the cranium
for k in range(8):                                                # upper teeth along an arc
    x = (k - 3.5) * 0.042
    blob(add, (x, -0.475 + 0.9 * x * x, 0.035), (0.0185, 0.03, 0.055), (0, 0, -x * 160), e=0.6, sub=3)
skull = obj_from(add, "skull_high")

# ---- volumes that are carved away
cut = bmesh.new()
both(cut, (0.158, -0.50, 0.375), (0.11, 0.17, 0.10), (0, -10, 0), e=0.7)   # eye sockets, outer corners droop
both(cut, (0.032, -0.52, 0.215), (0.04, 0.12, 0.055))                          # nose opening, lower lobes
blob(cut, (0, -0.52, 0.275), (0.028, 0.12, 0.05))                              # nose opening, top
both(cut, (0.44, -0.22, 0.46), (0.09, 0.15, 0.13))                             # hollows at the temples
both(cut, (0.30, -0.22, 0.13), (0.085, 0.20, 0.10))                            # hollows under the cheekbones
cutter = obj_from(cut, "cutter")

apply(skull, "REMESH", mode="VOXEL", voxel_size=VOX, use_smooth_shade=True)       # union of everything added
apply(cutter, "REMESH", mode="VOXEL", voxel_size=VOX)
apply(skull, "BOOLEAN", operation="DIFFERENCE", object=cutter, solver="EXACT")
bpy.data.objects.remove(cutter, do_unlink=True)
apply(skull, "REMESH", mode="VOXEL", voxel_size=VOX, use_smooth_shade=True)
apply(skull, "SMOOTH", factor=0.5, iterations=22)


def trim(o, c, n, radius):
    """A scripted trim: whatever stands above a plane (through c, facing n) within a radius is pressed flat onto it."""
    me = o.data
    k = len(me.vertices)
    co = np.empty(k * 3, dtype=np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(k, 3)
    c = np.array(c, dtype=np.float32)
    n = np.array(n, dtype=np.float32)
    n /= np.linalg.norm(n)
    d = np.linalg.norm(co - c, axis=1)
    w = np.clip((radius - d) / (0.25 * radius), 0.0, 1.0)
    h = np.maximum((co - c) @ n, 0.0)
    co -= np.outer(h * w, n)
    me.vertices.foreach_set("co", co.ravel())
    me.update()


if PLANAR:
    planes = [((0, -0.385, 0.715), (0, -0.75, 0.66), 0.27),        # forehead
              ((0, 0.03, 0.93), (0, -0.05, 1), 0.30),              # crown
              ((0, 0.47, 0.63), (0, 1, 0.25), 0.30),               # back
              ((0, -0.495, 0.49), (0, -1, 0.08), 0.36),            # front of the brow
              ((0, -0.50, 0.115), (0, -1, -0.12), 0.20)]           # front of the upper jaw
    for sx in (1, -1):
        planes += [((sx * 0.335, -0.02, 0.64), (sx, -0.12, 0.28), 0.27),   # temples
                   ((sx * 0.20, 0.30, 0.80), (sx * 0.6, 0.45, 0.66), 0.22),  # rear corners of the crown
                   ((sx * 0.22, -0.25, 0.78), (sx * 0.6, -0.45, 0.66), 0.20),  # front corners of the crown
                   ((sx * 0.275, -0.44, 0.27), (sx * 0.4, -1, 0), 0.12)]  # fronts of the cheekbones
    for c, n, r in planes:
        trim(skull, c, n, r)
    apply(skull, "SMOOTH", factor=0.5, iterations=2)
rep = {"blender": bpy.app.version_string, "high_tris": pc.tri_count(skull), "high_build_s": round(time.time() - T0, 1), "dims": [round(v, 3) for v in skull.dimensions]}

# ---- reduce, unwrap, bake
low = pc.copy_of(skull, tag)
rep["reduce"] = pc.reduce_collapse(low, low_tris)
pc.smooth_shade(low, 60)
rep["unwrap"] = pc.unwrap_smart(low, angle=75.0, margin=0.006)
rep["uv_islands"] = pc.uv_islands(low)
mat, imgs = pc.bake_material(low, px, ["normal", "ao"])
size = max(skull.dimensions)
rep["bake_s"] = pc.bake(skull, low, imgs, extrusion=0.02 * size, ray=0.06 * size, samples_ao=64)
ao = pc.pixels(imgs["ao"][0])
col_img = bpy.data.images.new(tag + "_colour", px, px, alpha=False)
bone = np.array([0.90, 0.84, 0.70], dtype=np.float32)
dark = np.array([0.20, 0.12, 0.10], dtype=np.float32)
a = np.clip(ao[..., :1], 0, 1) ** 1.3
col = np.ones((px, px, 4), dtype=np.float32)
col[..., :3] = dark * (1 - a) + bone * a
col_img.pixels.foreach_set(col.ravel())
nt = low.data.materials[0].node_tree
node = nt.nodes.new("ShaderNodeTexImage")
node.image = col_img
imgs["colour"] = (col_img, node)
for n, (img, nd) in imgs.items():
    pc.save(img, os.path.join(out, f"{tag}_{n}.png"))
pc.wire_material(low, imgs)
rep["glb_bytes"] = pc.export_glb([low], os.path.join(out, tag + ".glb"))
# the dense model too, reduced a little so it can be looked at in another scene
view = pc.copy_of(skull, tag + "_dense")
pc.reduce_collapse(view, 120000)
vm = bpy.data.materials.new("dense")
view.data.materials.clear()
view.data.materials.append(vm)
pc.export_glb([view], os.path.join(out, tag + "_dense.glb"))
rep["total_s"] = round(time.time() - T0, 1)
json.dump(rep, open(os.path.join(out, tag + ".json"), "w"), indent=1)
print("[probe]", json.dumps(rep))
