"""Reopen the master file and check it. Run with the master .blend as the file argument:
<blender> -b --factory-startup <master.blend> --python verify_master.py -- <worktree> <outdir>
"""
import bpy, os, sys, json, re
import numpy as np
from mathutils import Vector

ROOT, OUTDIR = sys.argv[sys.argv.index("--") + 1:][:2]
GEN = os.path.join(ROOT, "assets/generated/blender")
READY = os.path.join(ROOT, "assets/roblox-ready")
R = {}

def top_of(coll_name):
    for c in bpy.context.scene.collection.children:
        if c.name == coll_name or coll_name in [x.name for x in c.children_recursive]:
            return c.name

# mesh objects per top-level collection
per_top = {}
for c in bpy.context.scene.collection.children:
    per_top[c.name] = len({o for o in c.all_objects if o.type == "MESH"})
R["meshes_per_top"] = per_top
R["tree"] = {c.name: [ch.name for ch in c.children] for c in bpy.context.scene.collection.children}
R["excluded"] = {lc.name: lc.exclude for lc in bpy.context.view_layer.layer_collection.children}

slug_empties = [o for o in bpy.data.objects if o.type == "EMPTY" and "slug" in o and o.parent is None
                and not o.name.endswith("(source parts)")]
R["slug_empties"] = len(slug_empties)
R["approved_empties"] = sum(1 for o in slug_empties if o.get("approved"))
R["module_empties"] = sum(1 for o in bpy.data.objects if o.type == "EMPTY" and "module" in o)

# images
bad = []
for img in bpy.data.images:
    _ = img.pixels[:1]
    if img.packed_file is None or not img.has_data:
        bad.append((img.name, img.packed_file is not None, img.has_data, img.source))
R["images"] = len(bpy.data.images)
R["bad_images"] = bad
R["libraries"] = [l.name for l in bpy.data.libraries]
R["file_size"] = os.path.getsize(bpy.data.filepath)
R["materials"] = len(bpy.data.materials)

def manifest_meshes(slug):
    p = os.path.join(GEN, slug, slug + ".props.json")
    if os.path.exists(p) and not slug.startswith("gaming-chair"):
        return {m["name"]: m for m in json.load(open(p))["meshes"]}
    return {m["name"]: m for m in json.load(open(os.path.join(READY, slug, slug + ".manifest.json")))["meshes"]}

def world_co(o):
    n = len(o.data.vertices)
    co = np.empty(n * 3); o.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    mw = np.array(o.matrix_world)
    return co @ mw[:3, :3].T + mw[:3, 3]

count_mismatch, bbox_bad, origin_bad, normals_bad, tri_bad = [], [], [], [], []
for se in slug_empties:
    slug = se["slug"]
    meshes = [o for o in se.children_recursive if o.type == "MESH"]
    man = manifest_meshes(slug)
    if len(meshes) != len(man):
        count_mismatch.append((slug, len(meshes), len(man)))
    G = np.array(se.matrix_world.translation)
    for o in meshes:
        if not o.data.has_custom_normals:
            normals_bad.append(o.name)
        key = o.get("roblox_ready_name") or o.get("export_name") or o.name
        m = man.get(key)
        if m is None:
            count_mismatch.append((slug, "unmatched", o.name)); continue
        tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
        if m.get("triangles") and tris != m["triangles"]:
            tri_bad.append((o.name, tris, m["triangles"]))
        if "min" in m:
            co = world_co(o) - G
            d = max(np.abs(co.min(0) - m["min"]).max(), np.abs(co.max(0) - m["max"]).max())
            if d > 2e-3:
                bbox_bad.append((o.name, round(float(d), 4)))
        # origins
        loc = np.array(o.matrix_world.translation) - G
        role = o.get("role")
        if role == "moving" and "hinge" in o:
            want = np.array(o["hinge"][:])
        elif "module" in o:
            pe = o.parent
            want = np.array(pe.matrix_world.translation) - G
            if role == "module" and "place" in o and np.abs(want - np.array(o["place"][:])).max() > 1e-4:
                origin_bad.append((o.name, "module empty not at place"))
        else:
            want = np.zeros(3)
        if np.abs(loc - want).max() > 1e-4:
            origin_bad.append((o.name, loc.round(3).tolist(), want.tolist()))
R["mesh_count_mismatches"] = count_mismatch
R["bbox_vs_props_bad"] = bbox_bad
R["origin_bad"] = origin_bad
R["no_custom_normals"] = normals_bad
R["triangle_mismatch"] = tri_bad
R["mesh_objects_total"] = sum(1 for o in bpy.data.objects if o.type == "MESH")
R["roles"] = {}
for o in bpy.data.objects:
    if o.type == "MESH" and "role" in o:
        R["roles"][o["role"]] = R["roles"].get(o["role"], 0) + 1
R["with_roblox_ids"] = sum(1 for o in bpy.data.objects if "roblox_mesh_id" in o)
R["glass_mats"] = sorted({m.name for o in bpy.data.objects if o.type == "MESH" and (o.get("role") == "glass" or "transparency" in o) for m in o.data.materials})
R["glass_without_blend"] = [o.name for o in bpy.data.objects if o.type == "MESH" and (o.get("role") == "glass" or "transparency" in o)
                            and any(getattr(m, "surface_render_method", "") != "BLENDED" for m in o.data.materials)]
R["neon_without_emission"] = [o.name for o in bpy.data.objects if o.type == "MESH" and o.get("role") == "neon"
                              and not any((next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value > 0) for m in o.data.materials)]
R["texts"] = [t.name for t in bpy.data.texts]
# image sharing: images per approved slug
R["image_users_max"] = max(img.users for img in bpy.data.images)
R["duplicate_image_names"] = [i.name for i in bpy.data.images if re.search(r"\.\d{3}$", i.name)]
# Short by default: the counts, and only the checks that found something. All of it is in verify.json.
print("VERIFY", json.dumps({k: v for k, v in R.items()
                            if not isinstance(v, (list, dict)) or (isinstance(v, list) and v and k not in ("glass_mats", "texts"))}))
json.dump(R, open(os.path.join(OUTDIR, "verify.json"), "w"), indent=1)

# ---------------- overview render (not saved)
sc = bpy.context.scene
lo = np.full(3, np.inf); hi = np.full(3, -np.inf)
for o in bpy.context.view_layer.objects:
    if o.type == "MESH":
        co = world_co(o); lo = np.minimum(lo, co.min(0)); hi = np.maximum(hi, co.max(0))
for o in bpy.context.view_layer.objects:
    if o.type == "FONT":
        cs = np.array([o.matrix_world @ Vector(c) for c in o.bound_box])
        lo = np.minimum(lo, cs.min(0)); hi = np.maximum(hi, cs.max(0))
sc.view_settings.view_transform = "Standard"
sc.world = sc.world or bpy.data.worlds.new("tmp")
sc.world.color = (0.55, 0.57, 0.6)
sc.render.image_settings.color_mode = "RGB"
sc.display.shading.background_type = "VIEWPORT" if False else sc.display.shading.background_type
cam_d = bpy.data.cameras.new("tmp"); cam_d.type = "ORTHO"
cam = bpy.data.objects.new("tmp", cam_d); sc.collection.objects.link(cam)
cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
w, h = hi[0] - lo[0] + 10, hi[1] - lo[1] + 10
cam.location = (cx, cy, 500); cam.rotation_euler = (0, 0, 0)
cam_d.ortho_scale = max(w, h); cam_d.clip_end = 2000
sc.camera = cam
try:
    sc.render.engine = "BLENDER_WORKBENCH"
except TypeError as e:
    print(e)
sc.display.shading.light = "STUDIO"
sc.display.shading.color_type = "TEXTURE"
sc.display.shading.show_cavity = False
sc.render.resolution_x = int(1600 * w / max(w, h)); sc.render.resolution_y = int(1600 * h / max(w, h))
sc.render.resolution_percentage = 100
sc.render.film_transparent = False
sc.render.filepath = os.path.join(OUTDIR, "overview_top.png")
bpy.ops.render.render(write_still=True)
# angled view of the front bands
cam_d.ortho_scale = 230
cam.location = (110, -150, 160); cam.rotation_euler = (np.radians(55), 0, 0)
sc.render.resolution_x, sc.render.resolution_y = 1400, 800
sc.render.filepath = os.path.join(OUTDIR, "overview_equipment.png")
bpy.ops.render.render(write_still=True)
# the editable sources, brought in for this picture only
for lc in bpy.context.view_layer.layer_collection.children:
    if lc.name.startswith("95"):
        lc.exclude = False
bpy.context.view_layer.update()
cam.rotation_euler = (0, 0, 0)
srcs = [o for o in bpy.data.collections["95 Editable Sources"].all_objects if o.type == "MESH"]
lo = np.full(3, np.inf); hi = np.full(3, -np.inf)
for o in srcs:
    co = world_co(o); lo = np.minimum(lo, co.min(0)); hi = np.maximum(hi, co.max(0))
R["sources_bounds"] = [lo.round(1).tolist(), hi.round(1).tolist()]
cam.location = ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, 500)
cam_d.ortho_scale = max(hi[0] - lo[0], hi[1] - lo[1]) + 8
sc.render.resolution_x, sc.render.resolution_y = 1400, int(1400 * (hi[1] - lo[1] + 8) / (hi[0] - lo[0] + 8))
sc.render.filepath = os.path.join(OUTDIR, "overview_sources.png")
bpy.ops.render.render(write_still=True)
print("SOURCES", R["sources_bounds"])
print("rendered")
