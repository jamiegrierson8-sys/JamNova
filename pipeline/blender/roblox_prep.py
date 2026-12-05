"""Roblox-ready mesh prep, run headless inside Blender.

    Blender -b --factory-startup --python pipeline/blender/roblox_prep.py -- \
        --input model.glb --slug crate --out-dir assets/roblox-ready/crate [options]

What it does, in order:
  1. import .glb/.gltf/.fbx/.obj (or open a .blend)
  2. flatten the hierarchy, apply transforms, optionally join into one mesh
  3. weld duplicate vertices, fix normals, drop loose geometry
  4. decimate each mesh down to --max-tris (Roblox hard limit: 20,000 per mesh)
  5. scale so 1 Blender unit == 1 stud (from metres, or to an explicit height in studs)
  6. put the origin at the bottom centre so the asset sits on the ground
  7. clamp textures to --tex-size
  8. export .fbx (embedded textures) and .glb, save a working .blend, render a preview
  9. write <slug>.manifest.json describing the result

Convention: exported geometry is in STUDS. Import into Studio with Scale Unit = Studs
(the default) and then run pipeline/roblox/fit_to_manifest.luau as a safety net.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import math
import os
import sys
import traceback

import bmesh
import bpy
from mathutils import Matrix, Vector

STUDS_PER_METRE = 1.0 / 0.28  # Roblox: 1 stud = 28 cm
ROBLOX_HARD_TRI_LIMIT = 20000


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser(prog="roblox_prep")
    ap.add_argument("--input", required=True)
    ap.add_argument("--slug", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--blend-dir", default="")
    ap.add_argument("--preview-dir", default="")
    ap.add_argument("--max-tris", type=int, default=10000)
    ap.add_argument("--tex-size", type=int, default=1024)
    ap.add_argument("--height-studs", type=float, default=0.0, help="scale uniformly to this height")
    ap.add_argument("--source-units", choices=["metres", "studs"], default="metres")
    ap.add_argument("--origin", choices=["bottom", "center", "keep"], default="bottom")
    ap.add_argument("--keep-parts", action="store_true", help="do not join meshes; part names are kept")
    ap.add_argument("--keep-normals", action="store_true",
                    help="trust the source: keep face directions and vertex normals, no welding (hand-built meshes)")
    ap.add_argument("--formats", default="fbx,glb")
    ap.add_argument("--no-preview", action="store_true")
    ap.add_argument("--weld-distance", type=float, default=1e-5)
    return ap.parse_args(argv)


def log(msg: str) -> None:
    print(f"[roblox_prep] {msg}", flush=True)


# ----------------------------------------------------------------------------- import
def import_source(path: str) -> None:
    ext = os.path.splitext(path)[1].lower()
    if ext == ".blend":
        bpy.ops.wm.open_mainfile(filepath=path)
        return
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=path)
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=path)
    elif ext == ".obj":
        bpy.ops.wm.obj_import(filepath=path)
    else:
        raise SystemExit(f"unsupported input format: {ext}")


def mesh_objects() -> list:
    return [o for o in bpy.context.scene.objects if o.type == "MESH"]


def select_only(objs) -> None:
    for o in bpy.context.scene.objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    if objs:
        bpy.context.view_layer.objects.active = objs[0]


def tri_count(obj) -> int:
    return sum(max(len(p.vertices) - 2, 0) for p in obj.data.polygons)


# ----------------------------------------------------------------------------- cleanup
def flatten_and_apply(objs) -> None:
    """Bake world transforms into mesh data so every object ends at identity."""
    bpy.context.view_layer.update()
    for o in objs:
        if o.data.users > 1:
            o.data = o.data.copy()
        world = o.matrix_world.copy()
        o.parent = None
        o.data.transform(world)
        o.matrix_world = Matrix.Identity(4)
        if world.determinant() < 0:  # mirrored transform flips winding
            o.data.flip_normals()
    bpy.context.view_layer.update()


def remove_non_mesh() -> None:
    for o in list(bpy.context.scene.objects):
        if o.type != "MESH":
            bpy.data.objects.remove(o, do_unlink=True)


def apply_modifiers(objs) -> None:
    for o in objs:
        select_only([o])
        for m in list(o.modifiers):
            try:
                bpy.ops.object.modifier_apply(modifier=m.name)
            except RuntimeError:
                o.modifiers.remove(m)


def weld_and_fix(obj, dist: float, recalc_normals: bool = True) -> None:
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    # Welding is for generator output. On a hand-built mesh it merges the vertices the importer
    # split along hard edges, which re-bases the custom normals and visibly changes the shading
    # (up to 45 degrees measured on gaming-pc v3), so --keep-normals skips it.
    if recalc_normals:
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=dist)
    loose = [v for v in bm.verts if not v.link_faces]
    if loose:
        bmesh.ops.delete(bm, geom=loose, context="VERTS")
    degenerate = [f for f in bm.faces if f.calc_area() < 1e-12]
    if degenerate:
        bmesh.ops.delete(bm, geom=degenerate, context="FACES")
    # Recalculating outward normals is right for closed generator output, but it has to guess for
    # open flat pieces (decals, discs), and a wrong guess makes them invisible in Roblox.
    if recalc_normals:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()


def decimate_to(obj, max_tris: int) -> None:
    for _ in range(4):
        current = tri_count(obj)
        if current <= max_tris:
            return
        select_only([obj])
        mod = obj.modifiers.new("jamnova_decimate", "DECIMATE")
        mod.decimate_type = "COLLAPSE"
        mod.ratio = max(0.01, (max_tris / current) * 0.98)
        mod.use_collapse_triangulate = True
        bpy.ops.object.modifier_apply(modifier=mod.name)


def triangulate(obj) -> None:
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()


# ----------------------------------------------------------------------------- bounds
def bounds(objs) -> tuple[Vector, Vector]:
    lo = Vector((math.inf,) * 3)
    hi = Vector((-math.inf,) * 3)
    for o in objs:
        for v in o.data.vertices:
            w = o.matrix_world @ v.co
            lo = Vector((min(lo.x, w.x), min(lo.y, w.y), min(lo.z, w.z)))
            hi = Vector((max(hi.x, w.x), max(hi.y, w.y), max(hi.z, w.z)))
    return lo, hi


def transform_all(objs, matrix: Matrix) -> None:
    for o in objs:
        o.data.transform(matrix)
        o.data.update()


# ----------------------------------------------------------------------------- textures
def clamp_textures(limit: int) -> list[dict]:
    report = []
    for img in bpy.data.images:
        if img.type != "IMAGE" or not img.size[0] or not img.size[1]:
            continue
        w, h = img.size[0], img.size[1]
        entry = {"name": img.name, "original": [w, h], "final": [w, h]}
        if max(w, h) > limit:
            scale = limit / max(w, h)
            nw, nh = max(1, int(round(w * scale))), max(1, int(round(h * scale)))
            try:
                img.scale(nw, nh)
                if img.packed_file or not img.filepath:
                    img.pack()
                entry["final"] = [nw, nh]
            except RuntimeError as exc:
                entry["error"] = str(exc)
        report.append(entry)
    return report


# ----------------------------------------------------------------------------- export
def export_all(objs, out_dir: str, slug: str, formats: list[str]) -> dict:
    exports = {}
    select_only(objs)
    if "fbx" in formats:
        path = os.path.join(out_dir, f"{slug}.fbx")
        bpy.ops.export_scene.fbx(
            filepath=path, use_selection=True, object_types={"MESH"},
            use_triangles=True, mesh_smooth_type="FACE", add_leaf_bones=False,
            bake_anim=False, path_mode="COPY", embed_textures=True,
            axis_forward="-Z", axis_up="Y",
        )
        exports["fbx"] = path
    if "glb" in formats:
        path = os.path.join(out_dir, f"{slug}.glb")
        bpy.ops.export_scene.gltf(
            filepath=path, export_format="GLB", use_selection=True,
            export_apply=True, export_yup=True, export_animations=False,
        )
        exports["glb"] = path
    return {k: {"path": v, "bytes": os.path.getsize(v)} for k, v in exports.items()}


def render_preview(objs, path: str) -> str | None:
    lo, hi = bounds(objs)
    centre = (lo + hi) / 2
    radius = max((hi - lo).length / 2, 0.01)
    scene = bpy.context.scene

    cam_data = bpy.data.cameras.new("jamnova_preview_cam")
    cam = bpy.data.objects.new("jamnova_preview_cam", cam_data)
    scene.collection.objects.link(cam)
    direction = Vector((1.0, -1.0, 0.7)).normalized()
    cam.location = centre + direction * radius * 3.2
    cam.rotation_euler = (centre - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam_data.clip_end = radius * 50
    scene.camera = cam

    sun_data = bpy.data.lights.new("jamnova_preview_sun", "SUN")
    sun_data.energy = 3.0
    sun = bpy.data.objects.new("jamnova_preview_sun", sun_data)
    sun.rotation_euler = (math.radians(50), 0, math.radians(35))
    scene.collection.objects.link(sun)

    if scene.world is None:
        scene.world = bpy.data.worlds.new("jamnova_preview_world")
    scene.render.resolution_x = 768
    scene.render.resolution_y = 768
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = path

    result = None
    for engine in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT", "BLENDER_WORKBENCH", "CYCLES"):
        try:
            scene.render.engine = engine
            if engine == "CYCLES":
                scene.cycles.samples = 16
            bpy.ops.render.render(write_still=True)
            if os.path.exists(path):
                result = engine
                break
        except Exception as exc:  # engine id missing or no GPU context in background mode
            log(f"preview with {engine} failed: {exc}")
    for obj in (cam, sun):
        bpy.data.objects.remove(obj, do_unlink=True)
    return result


# ----------------------------------------------------------------------------- main
def main() -> int:
    args = parse_args()
    src = os.path.abspath(args.input)
    out_dir = os.path.abspath(args.out_dir)
    os.makedirs(out_dir, exist_ok=True)
    formats = [f.strip().lower() for f in args.formats.split(",") if f.strip()]
    warnings: list[str] = []

    log(f"importing {src}")
    import_source(src)
    objs = mesh_objects()
    if not objs:
        raise SystemExit("no mesh objects found in input")

    apply_modifiers(objs)
    flatten_and_apply(objs)
    remove_non_mesh()
    objs = mesh_objects()
    tris_in = sum(tri_count(o) for o in objs)
    parts_in = len(objs)

    if not args.keep_parts and len(objs) > 1:
        select_only(objs)
        bpy.ops.object.join()
        objs = mesh_objects()
    for o in objs:
        weld_and_fix(o, args.weld_distance, recalc_normals=not args.keep_normals)
    objs = [o for o in mesh_objects() if len(o.data.polygons)]
    if not objs:
        raise SystemExit("mesh is empty after cleanup")

    budget = min(args.max_tris, ROBLOX_HARD_TRI_LIMIT)
    for o in objs:
        decimate_to(o, budget)
        triangulate(o)
        if tri_count(o) > ROBLOX_HARD_TRI_LIMIT:
            warnings.append(f"{o.name}: {tri_count(o)} triangles exceeds Roblox's 20,000 limit")

    # Scale to studs.
    lo, hi = bounds(objs)
    size = hi - lo
    if args.height_studs > 0 and size.z > 0:
        factor = args.height_studs / size.z
    elif args.source_units == "metres":
        factor = STUDS_PER_METRE
    else:
        factor = 1.0
    transform_all(objs, Matrix.Scale(factor, 4))

    # Origin.
    lo, hi = bounds(objs)
    if args.origin == "bottom":
        offset = Vector((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z))
    elif args.origin == "center":
        offset = -(lo + hi) / 2
    else:
        offset = Vector((0, 0, 0))
    transform_all(objs, Matrix.Translation(offset))
    lo, hi = bounds(objs)
    size = hi - lo

    # One mesh takes the slug. Kept parts keep their own names: in Studio they become the
    # MeshPart names, which is how a setup script finds "Glass" or "GlowGreen".
    for o in objs:
        if len(objs) == 1:
            o.name = args.slug
        o.data.name = o.name  # shading (flat vs smooth) is left exactly as the source had it

    textures = clamp_textures(args.tex_size)
    exports = export_all(objs, out_dir, args.slug, formats)
    for kind, info in exports.items():
        if info["bytes"] > 20 * 1024 * 1024:
            warnings.append(f"{kind} export is {info['bytes'] / 1e6:.1f} MB; Open Cloud uploads are capped at 20 MB")

    preview_engine = None
    preview_path = ""
    if not args.no_preview:
        preview_dir = os.path.abspath(args.preview_dir) if args.preview_dir else out_dir
        os.makedirs(preview_dir, exist_ok=True)
        preview_path = os.path.join(preview_dir, f"{args.slug}.png")
        try:
            preview_engine = render_preview(objs, preview_path)
        except Exception:
            log("preview failed:\n" + traceback.format_exc())
        if not preview_engine:
            warnings.append("preview render failed (asset export is unaffected)")
            preview_path = ""

    blend_path = ""
    if args.blend_dir:
        os.makedirs(os.path.abspath(args.blend_dir), exist_ok=True)
        blend_path = os.path.join(os.path.abspath(args.blend_dir), f"{args.slug}.blend")
        try:
            bpy.ops.file.pack_all()
        except RuntimeError:
            pass
        bpy.ops.wm.save_as_mainfile(filepath=blend_path, copy=True)

    tris_out = sum(tri_count(o) for o in objs)
    manifest = {
        "slug": args.slug,
        "created": _dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "source": src,
        "blender": bpy.app.version_string,
        "units": "studs (1 Blender unit = 1 stud; import with Scale Unit = Studs)",
        "scale_factor_applied": round(factor, 6),
        "size_studs": {"x": round(size.x, 4), "y": round(size.y, 4), "z": round(size.z, 4)},
        "roblox_size_studs": {"X": round(size.x, 4), "Y": round(size.z, 4), "Z": round(size.y, 4)},
        "origin": args.origin,
        "meshes": [{"name": o.name, "triangles": tri_count(o), "vertices": len(o.data.vertices),
                    "materials": [m.name for m in o.data.materials if m]} for o in objs],
        "triangles_in": tris_in,
        "triangles_out": tris_out,
        "parts_in": parts_in,
        "parts_out": len(objs),
        "max_tris_per_mesh": budget,
        "textures": textures,
        "exports": exports,
        "preview": {"path": preview_path, "engine": preview_engine},
        "blend": blend_path,
        "warnings": warnings,
        "roblox_ready": not any("exceeds" in w for w in warnings),
    }
    manifest_path = os.path.join(out_dir, f"{args.slug}.manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2)
    log(f"triangles {tris_in} -> {tris_out}; size (studs) {size.x:.2f} x {size.y:.2f} x {size.z:.2f}")
    log(f"manifest: {manifest_path}")
    print("JAMNOVA_MANIFEST=" + manifest_path, flush=True)
    return 0


if __name__ == "__main__":
    try:
        code = main()
    except SystemExit:
        raise
    except Exception:
        traceback.print_exc()
        code = 1
    sys.exit(code)
