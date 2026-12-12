"""C107 research: finish the rocket microphone through props_v1 exactly as production does, either
as its script builds it or with every part's mesh replaced by the user's hand-optimised version
(read from a .blend, modifiers applied), into a scratch folder; render the production pictures.

    Blender -b --factory-startup --python pipeline/blender/research/c104_geometry_compare.py -- orig|user OUT [BLEND]

Never writes the asset's own texture folder or exports anything: props_v1's `folder` is pointed at
OUT/textures, into which the atlas and art are copied first.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BLENDER = os.path.dirname(HERE)
sys.path[:0] = [HERE, BLENDER, os.path.join(BLENDER, "builds")]


def swap(H, mod, blend):
    import bpy
    obs = {o.name: o for o in H.objects(mod)}
    with bpy.data.libraries.load(blend, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n in obs]
    tmp = bpy.data.collections.new("_edited")
    bpy.context.scene.collection.children.link(tmp)
    for o in dst.objects:
        tmp.objects.link(o)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    for o in dst.objects:
        name = o.name.split(".")[0]
        built = obs[name]
        mesh = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        delta = built.matrix_world.inverted() @ o.matrix_world
        if any(abs(delta[i][j] - (1.0 if i == j else 0.0)) > 1e-5 for i in range(4) for j in range(4)):
            mesh.transform(delta)
            print("moved", name)
        old = built.data
        built.data = mesh
        print("swap", name, len(old.polygons), "->", len(mesh.polygons), "custom normals", mesh.has_custom_normals)
    for o in list(tmp.objects):
        bpy.data.objects.remove(o)
    bpy.data.collections.remove(tmp)


def main(which, out, blend=None):
    import props_v1 as H
    mod = H.module("c104_mic_a")
    real = H.folder(mod)
    scratch = os.path.join(out, "textures")
    os.makedirs(scratch, exist_ok=True)
    shutil.copy(os.path.join(real, f"{mod.SLUG}-atlas.png"), scratch)
    if os.path.isdir(os.path.join(real, mod.SLUG)):
        shutil.copytree(os.path.join(real, mod.SLUG), os.path.join(scratch, mod.SLUG), dirs_exist_ok=True)
    H.folder = lambda m: scratch
    H.build(mod)
    if which == "user":
        swap(H, mod, blend)
    print("SOURCE tris", H.triangles(H.objects(mod)))
    fin = H.finish(mod)
    print("FINAL tris", H.triangles(fin), [(o.name, H.triangles([o])) for o in fin])
    H.look(mod, os.path.join(out, f"{which}-views.png"), views=mod.VIEWS, per_row=3)
    H.look_with(mod, os.path.join(out, f"{which}-with-desk.png"))
    print("RENDER done", which)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    main(*a)
