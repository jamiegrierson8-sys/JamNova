"""Look at reference geometry in the live Blender without touching the working scene (JamNova).

    import ref_view
    ref_view.show("/path/extract.obj")        # into a scene of its own, replacing the last reference
    ref_view.only("Tree|Rock")                # hide everything whose name does not match
    ref_view.pick(lambda ob: ...)             # or choose by a test
    ref_view.close()                          # remove the scene and everything it brought in

References are read-only (LESSONS rule 33): they live in the scene `JamNova_refs`, which `close()`
deletes with its meshes, materials and images. Never save the file while it exists.
"""
import re

import bpy

SCENE = "JamNova_refs"
_home = {}


def _scene():
    sc = bpy.data.scenes.get(SCENE)
    if sc is None:
        _home["scene"] = bpy.context.window.scene.name
        sc = bpy.data.scenes.new(SCENE)
    bpy.context.window.scene = sc
    return sc


def _purge(sc):
    for ob in list(sc.collection.all_objects):
        data = ob.data
        bpy.data.objects.remove(ob, do_unlink=True)
        if data is not None and data.users == 0:
            bpy.data.meshes.remove(data)
    for coll in list(sc.collection.children):
        sc.collection.children.unlink(coll)
        if coll.users == 0:
            bpy.data.collections.remove(coll)
    for mat in list(bpy.data.materials):
        if mat.users == 0 and mat.get("jn_ref"):
            bpy.data.materials.remove(mat)
    for img in list(bpy.data.images):
        if img.users == 0 and img.get("jn_ref"):
            bpy.data.images.remove(img)


def show(path):
    """Import an OBJ extract (Y up, one object per group) as the only content of the reference scene."""
    sc = _scene()
    _purge(sc)
    before_m, before_i = set(bpy.data.materials), set(bpy.data.images)
    bpy.ops.wm.obj_import(filepath=path, use_split_groups=True, forward_axis="NEGATIVE_Z", up_axis="Y")
    for mat in set(bpy.data.materials) - before_m:
        mat["jn_ref"] = True
    for img in set(bpy.data.images) - before_i:
        img["jn_ref"] = True
    obs = list(sc.collection.all_objects)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.update()
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            area.spaces.active.shading.color_type = "TEXTURE"
    tris = sum(len(p.vertices) - 2 for ob in obs for p in ob.data.polygons)
    return {"objects": len(obs), "triangles": tris}


def objects():
    sc = bpy.data.scenes.get(SCENE)
    return list(sc.collection.all_objects) if sc else []


def pick(test):
    """Show only the objects for which test(ob) is true; returns their names."""
    names = []
    for ob in objects():
        keep = bool(test(ob))
        ob.hide_set(not keep)
        if keep:
            names.append(ob.name)
    return names


def only(pattern):
    rx = re.compile(pattern)
    return pick(lambda ob: rx.search(ob.name))


def everything():
    return pick(lambda ob: True)


def near(x, y, radius, zmax=None):
    """Show what stands within `radius` of a point on the ground (Blender X, Y)."""
    def test(ob):
        c = ob.matrix_world @ (sum((bpy_vec(v) for v in ob.bound_box), bpy_vec((0, 0, 0))) / 8)
        return (c.x - x) ** 2 + (c.y - y) ** 2 <= radius ** 2 and (zmax is None or max(ob.dimensions) <= zmax)
    return pick(test)


def bpy_vec(v):
    from mathutils import Vector
    return Vector(v)


def close():
    sc = bpy.data.scenes.get(SCENE)
    if sc is None:
        return
    _purge(sc)
    back = bpy.data.scenes.get(_home.get("scene", "")) or next(s for s in bpy.data.scenes if s is not sc)
    bpy.context.window.scene = back
    bpy.data.scenes.remove(sc)
