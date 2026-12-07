"""Shared steps for the investigation's technique probes (2026-12-07). Research only: not part of the
modelling framework, and nothing here writes into the project's asset folders.

Steps: reduce a dense mesh, unwrap it, bake maps from the dense mesh onto the reduced one, export a GLB.
"""
import math
import os
import time

import bpy
import numpy as np


def tri_count(o):
    dg = bpy.context.evaluated_depsgraph_get()
    me = o.evaluated_get(dg).data
    me.calc_loop_triangles()
    return len(me.loop_triangles)


def only(o):
    bpy.context.view_layer.update()
    for k in bpy.context.view_layer.objects:
        if k is not None:
            k.select_set(False)
    o.select_set(True)
    bpy.context.view_layer.objects.active = o


def copy_of(o, name):
    c = o.copy()
    c.data = o.data.copy()
    c.name = name
    bpy.context.scene.collection.objects.link(c)
    return c


def weld(o, dist=1e-5):
    """Drop UVs and custom normals, merge coincident vertices (so reduction can work across texture seams)."""
    import bmesh
    me = o.data
    while me.uv_layers:
        me.uv_layers.remove(me.uv_layers[0])
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=dist)
    bm.to_mesh(me)
    bm.free()
    me.update()


def reduce_collapse(o, target):
    t0 = time.time()
    n = tri_count(o)
    m = o.modifiers.new("reduce", "DECIMATE")
    m.decimate_type = "COLLAPSE"
    m.ratio = min(1.0, target / max(1, n))
    m.use_collapse_triangulate = True
    only(o)
    bpy.ops.object.modifier_apply(modifier=m.name)
    return {"from": n, "to": tri_count(o), "seconds": round(time.time() - t0, 1)}


def smooth_shade(o, angle=None):
    for p in o.data.polygons:
        p.use_smooth = True
    if angle is not None:
        only(o)
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(angle))


def unwrap_smart(o, angle=66.0, margin=0.004):
    t0 = time.time()
    only(o)
    if not o.data.uv_layers:
        o.data.uv_layers.new(name="UVMap")
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=margin)
    bpy.ops.object.mode_set(mode="OBJECT")
    return {"seconds": round(time.time() - t0, 1)}


def bake_material(o, size, names):
    mat = bpy.data.materials.new(o.name + "_baked")
    mat.use_nodes = True
    nt = mat.node_tree
    imgs = {}
    for k, n in enumerate(names):
        img = bpy.data.images.new(o.name + "_" + n, size, size, alpha=False, float_buffer=False)
        if n != "colour":
            img.colorspace_settings.name = "Non-Color"
        node = nt.nodes.new("ShaderNodeTexImage")
        node.image = img
        node.name = n
        node.location = (-600, 300 - 300 * k)
        imgs[n] = (img, node)
    o.data.materials.clear()
    o.data.materials.append(mat)
    return mat, imgs


def bake(high, low, imgs, extrusion, ray, samples_ao=48, device="CPU"):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = device
    sc.render.bake.margin = 8
    out = {}
    nt = low.data.materials[0].node_tree
    for o in bpy.context.view_layer.objects:
        if o is not None:
            o.select_set(False)
    high.select_set(True)
    low.select_set(True)
    bpy.context.view_layer.objects.active = low
    for name, (img, node) in imgs.items():
        for n in nt.nodes:
            n.select = False
        node.select = True
        nt.nodes.active = node
        t0 = time.time()
        if name == "normal":
            sc.cycles.samples = 1
            bpy.ops.object.bake(type="NORMAL", use_selected_to_active=True, cage_extrusion=extrusion, max_ray_distance=ray, normal_space="TANGENT")
        elif name == "ao":
            sc.cycles.samples = samples_ao
            bpy.ops.object.bake(type="AO", use_selected_to_active=True, cage_extrusion=extrusion, max_ray_distance=ray)
        elif name == "colour":
            sc.cycles.samples = 1
            bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"}, use_selected_to_active=True, cage_extrusion=extrusion, max_ray_distance=ray)
        out[name] = round(time.time() - t0, 1)
    return out


def pixels(img):
    a = np.empty(img.size[0] * img.size[1] * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    return a.reshape(img.size[1], img.size[0], 4)


def save(img, path):
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()


def wire_material(low, imgs, colour_name="colour", flat_colour=None):
    """Connect the baked maps the way Roblox would use them: colour (with AO multiplied in) and a tangent normal map."""
    nt = low.data.materials[0].node_tree
    bsdf = next(n for n in nt.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled")
    if colour_name in imgs:
        nt.links.new(imgs[colour_name][1].outputs["Color"], bsdf.inputs["Base Color"])
    elif flat_colour:
        bsdf.inputs["Base Color"].default_value = (*flat_colour, 1.0)
    if "normal" in imgs:
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nt.links.new(imgs["normal"][1].outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.6


def export_glb(objs, path):
    for o in bpy.context.view_layer.objects:
        if o is not None:
            o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_tangents=True, export_apply=True)
    return os.path.getsize(path)


def uv_islands(o):
    """Count UV islands (faces connected through shared UV corners)."""
    me = o.data
    uv = me.uv_layers.active.data
    key = {}
    parent = []

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    first = []
    for p in me.polygons:
        ids = []
        for li in p.loop_indices:
            k = (me.loops[li].vertex_index, round(uv[li].uv.x, 5), round(uv[li].uv.y, 5))
            i = key.get(k)
            if i is None:
                i = len(parent)
                parent.append(i)
                key[k] = i
            ids.append(i)
        a = find(ids[0])
        for b in ids[1:]:
            rb = find(b)
            if rb != a:
                parent[rb] = a
        first.append(ids[0])
    return len({find(i) for i in first})
