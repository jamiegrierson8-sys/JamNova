"""Study a reference model headlessly: its numbers and one sheet of pictures (JamNova, C93).

    blender -b --factory-startup --disable-autoexec [pack.blend] --python ref_study.py -- \\
        --out DIR [--import FILE]... [--textures DIR]... [--metres 1] NAME [NAME ...]

NAME is a pattern matched against whole object names; every mesh it matches is studied as one
model (`Closet.*` takes a closet and its doors). LABEL=PATTERN names the result (`lava=.*`). For each model DIR/NAME.json holds:
triangles; size in metres and studs; shading (share smooth, custom normals, and how far the
normals lean from their faces on the large faces and on the small ones: weighted normals lean
on the small faces only); edges by length (flowing, soft turns, corners, sharp); UVs (share of
the texture covered, texels a stud where the texture is painted); and, where colour comes from
a texture, the colours by area (hue, saturation, value) and whether each face is a swatch (a
point of the texture), a strip (a gradient along a line) or painted (an area of it).
DIR/NAME.png is the sheet: as painted, lit, form and wire from the front three-quarter; the back
as painted; the form without its custom normals (plain smooth) and flat; the texture with its
UVs drawn on; the colours by area. Pack files are opened read only and never saved; pictures of
a third-party pack belong in references/restricted/ (REFERENCES, "Licences").
"""
import argparse
import colorsys
import json
import math
import os
import re
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from jamnova_session import BACKDROP, VIEWS, _read_image, _sheet  # noqa: E402

STUD = 0.28          # metres in a stud
EDGE_BINS = ((0, 10, "flowing"), (10, 45, "soft turn"), (45, 100, "corner"), (100, 181, "sharp"))


def parse():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--import", dest="imports", action="append", default=[])
    ap.add_argument("--textures", action="append", default=[])
    ap.add_argument("--metres", type=float, default=1.0, help="metres in one unit of the file")
    ap.add_argument("--size", type=int, default=384)
    ap.add_argument("names", nargs="+")
    return ap.parse_args(argv)


# ------------------------------------------------------------------ loading
def texture_files(dirs):
    files = {}
    for d in dirs:
        for root, _, names in os.walk(d):
            for n in names:
                if n.lower().endswith((".png", ".jpg", ".jpeg", ".tga", ".exr", ".hdr")):
                    files.setdefault(n.lower(), os.path.join(root, n))
    return files


def relink(files):
    """Point images saved with another machine's paths at the copies in --textures."""
    for im in bpy.data.images:
        if im.source != "FILE" or os.path.exists(bpy.path.abspath(im.filepath)):
            continue
        hit = files.get(os.path.basename(im.filepath.replace("\\", "/")).lower())
        if hit:
            im.filepath = hit
            im.reload()


def give_textures(files):
    """A material with no image (as an FBX brings it) gets the base-colour file named after it."""
    for m in bpy.data.materials:
        nt = m.node_tree
        if nt is None or any(n.type == "TEX_IMAGE" and n.image for n in nt.nodes):
            continue
        base = m.name.split(".")[0].lower()
        found = sorted(p for n, p in files.items()
                       if base in n and any(k in n for k in ("base_color", "basecolor", "albedo", "diffuse")))
        bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if found and bsdf:
            tex = nt.nodes.new("ShaderNodeTexImage")
            tex.image = bpy.data.images.load(found[0])
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
            nt.nodes.active = tex


def colour_image(material):
    """The image a material takes its colour from, or None."""
    if material is None or material.node_tree is None:
        return None
    nodes = material.node_tree.nodes
    bsdf = next((n for n in nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf and bsdf.inputs["Base Color"].is_linked:
        node = bsdf.inputs["Base Color"].links[0].from_node
        seen = 0
        while node.type != "TEX_IMAGE" and seen < 6:          # through a mix or a tint to the image
            linked = [i for i in node.inputs if i.is_linked]
            if not linked:
                break
            node, seen = linked[0].links[0].from_node, seen + 1
        if node.type == "TEX_IMAGE" and node.image:
            return node.image
    return next((n.image for n in nodes if n.type == "TEX_IMAGE" and n.image), None)


def plain_colour(material):
    if material is None:
        return (0.8, 0.8, 0.8)
    if material.node_tree:
        bsdf = next((n for n in material.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf and not bsdf.inputs["Base Color"].is_linked:
            return tuple(bsdf.inputs["Base Color"].default_value[:3])
    return tuple(material.diffuse_color[:3])


def copies(objects):
    """Evaluated, unparented copies in world place: what the model shows, modifiers applied."""
    dg = bpy.context.evaluated_depsgraph_get()
    out = []
    for ob in objects:
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        cp = bpy.data.objects.new("_study_" + ob.name, me)
        cp.matrix_world = ob.matrix_world.copy()
        out.append(cp)
    return out


# ------------------------------------------------------------------ numbers
_pixels = {}


def pixels(image):
    if image.name not in _pixels:
        w, h = image.size
        px = np.empty(w * h * 4, dtype=np.float32)
        image.pixels.foreach_get(px)
        _pixels[image.name] = px.reshape(h, w, 4)
    return _pixels[image.name]


def to_srgb(c):
    c = np.clip(c, 0.0, 1.0)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - 0.055)


def numbers(objects, metres):
    rows = []                     # one per face: area m2, kind, rgb or None, smooth, lean, uv px2
    edges = {label: 0.0 for _, _, label in EDGE_BINS}
    tris, custom, lo, hi = 0, False, np.full(3, np.inf), np.full(3, -np.inf)
    for ob in objects:
        me = ob.data
        m = np.array(ob.matrix_world)
        co = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
        co *= metres
        lo, hi = np.minimum(lo, co.min(0)), np.maximum(hi, co.max(0))
        me.calc_loop_triangles()
        tris += len(me.loop_triangles)
        custom = custom or me.has_custom_normals
        tv = np.empty(len(me.loop_triangles) * 3, dtype=np.int64)
        me.loop_triangles.foreach_get("vertices", tv)
        tl = np.empty(len(me.loop_triangles) * 3, dtype=np.int64)
        me.loop_triangles.foreach_get("loops", tl)
        tp = np.empty(len(me.loop_triangles), dtype=np.int64)
        me.loop_triangles.foreach_get("polygon_index", tp)
        a, b, c = (co[tv.reshape(-1, 3)[:, i]] for i in range(3))
        tri_area = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
        area = np.bincount(tp, tri_area, minlength=len(me.polygons))
        uv = None
        if me.uv_layers.active:
            uv = np.empty(len(me.loops) * 2)
            me.uv_layers.active.data.foreach_get("uv", uv)
            uv = uv.reshape(-1, 2)
        corner = np.array([v.vector for v in me.corner_normals]) if len(me.corner_normals) else None
        fn = np.empty(len(me.polygons) * 3)
        me.polygons.foreach_get("normal", fn)
        fn = fn.reshape(-1, 3)
        for p in me.polygons:
            mat = ob.material_slots[p.material_index].material if ob.material_slots else None
            image = colour_image(mat)
            loops = range(p.loop_start, p.loop_start + p.loop_total)
            lean = 0.0
            if corner is not None:
                d = np.clip(corner[list(loops)] @ fn[p.index], -1.0, 1.0)
                lean = float(np.degrees(np.arccos(d)).mean())
            kind, rgb, uvpx = "plain", plain_colour(mat), 0.0
            if image is not None and uv is not None and image.size[0]:
                w, h = image.size
                puv = uv[list(loops)]
                span = (puv.max(0) - puv.min(0)) * (w, h)
                kind = "swatch" if span.max() < 3 else ("strip" if span.min() < 3 else "painted")
                cx, cy = (puv.mean(0) % 1.0) * (w - 1, h - 1)
                rgb = tuple(to_srgb(pixels(image)[int(round(cy)), int(round(cx)), :3]))
                ix = [i for i in np.nonzero(tp == p.index)[0]]
                uvt = uv[tl.reshape(-1, 3)[ix]] * (w, h)
                uvpx = float(np.abs(np.cross(uvt[:, 1] - uvt[:, 0], uvt[:, 2] - uvt[:, 0])).sum() * 0.5)
            else:
                rgb = tuple(to_srgb(np.array(rgb)))
            rows.append((float(area[p.index]), kind, rgb, p.use_smooth, lean, uvpx,
                         image.name if image is not None else None))
        # edges: the turn between the two faces each edge joins, weighted by its length. Vertices
        # are joined by position first: an export splits them at every seam and hard edge.
        canon = np.unique(np.round(co / 1e-4).astype(np.int64), axis=0, return_inverse=True)[1].ravel()
        ef = {}
        for p in me.polygons:
            vs = [int(canon[v]) for v in p.vertices]
            for k in range(len(vs)):
                key = tuple(sorted((vs[k], vs[(k + 1) % len(vs)])))
                if key[0] != key[1]:
                    ef.setdefault(key, []).append(p.index)
        first = {}
        for v in range(len(co)):
            first.setdefault(int(canon[v]), v)
        for (i, j), faces in ef.items():
            if len(faces) != 2:
                continue
            turn = math.degrees(math.acos(max(-1.0, min(1.0, float(fn[faces[0]] @ fn[faces[1]])))))
            length = float(np.linalg.norm(co[first[i]] - co[first[j]]))
            for low, high, label in EDGE_BINS:
                if low <= turn < high:
                    edges[label] += length
    areas = np.array([r[0] for r in rows])
    total = areas.sum() or 1.0
    big = areas >= np.median(areas)
    lean = np.array([r[4] for r in rows])
    smooth = np.array([r[3] for r in rows])
    out = {
        "triangles": tris,
        "size_m": [round(float(x), 3) for x in (hi - lo)],
        "size_studs": [round(float(x) / STUD, 2) for x in (hi - lo)],
        "surface_m2": round(float(total), 3),
        "shading": {
            "smooth_share": round(float(areas[smooth].sum() / total), 3),
            "custom_normals": custom,
            "lean_large_faces_deg": round(float((lean[big] * areas[big]).sum() / max(areas[big].sum(), 1e-9)), 1),
            "lean_small_faces_deg": round(float((lean[~big] * areas[~big]).sum() / max(areas[~big].sum(), 1e-9)), 1),
        },
        "edges_by_length": {k: round(v / (sum(edges.values()) or 1.0), 3) for k, v in edges.items()},
        "face_kinds_by_area": {},
        "colours": [],
    }
    for kind in ("swatch", "strip", "painted", "plain"):
        share = areas[[r[1] == kind for r in rows]].sum() / total
        if share:
            out["face_kinds_by_area"][kind] = round(float(share), 3)
    painted = [(r[0], r[5]) for r in rows if r[1] == "painted" and r[0] > 0]
    if painted:
        tps = sorted(math.sqrt(px / ar) * STUD for ar, px in painted)
        out["texels_per_stud_painted_median"] = round(tps[len(tps) // 2], 1)
        out["texels_per_stud_painted_p10_p90"] = [round(tps[len(tps) // 10], 1), round(tps[(9 * len(tps)) // 10], 1)]
    imgs = {}
    for r in rows:
        if r[6]:
            imgs[r[6]] = imgs.get(r[6], 0.0) + r[0]
    out["images"] = {k: [list(bpy.data.images[k].size), round(v / total, 3)] for k, v in imgs.items()}
    # colours by area: hue in twelve steps, saturation and value in four
    hsv = np.array([colorsys.rgb_to_hsv(*r[2]) for r in rows])
    keys = {}
    for (h, s, v), r in zip(hsv, rows):
        key = (int(h * 12) % 12 if s > 0.12 else -1, min(int(s * 4), 3), min(int(v * 4), 3))
        acc = keys.setdefault(key, [0.0, np.zeros(3)])
        acc[0] += r[0]
        acc[1] += np.array(r[2]) * r[0]
    for key, (ar, rgbsum) in sorted(keys.items(), key=lambda kv: -kv[1][0])[:8]:
        rgb = rgbsum / ar
        h, s, v = colorsys.rgb_to_hsv(*rgb)
        out["colours"].append({"hex": "#%02x%02x%02x" % tuple(int(round(x * 255)) for x in rgb),
                               "share": round(float(ar / total), 3), "h": round(h * 360), "s": round(s, 2), "v": round(v, 2)})
    out["saturation_mean"] = round(float((hsv[:, 1] * areas).sum() / total), 2)
    out["value_mean"] = round(float((hsv[:, 2] * areas).sum() / total), 2)
    vs = np.sort(hsv[:, 2])
    out["value_p10_p90"] = [round(float(vs[len(vs) // 10]), 2), round(float(vs[(9 * len(vs)) // 10]), 2)]
    return out, keys


# ------------------------------------------------------------------ pictures
def shots(objects, views, size, centre, radius, scratch, colour="TEXTURE", light="STUDIO", wire=False):
    scene = bpy.data.scenes.new("_study")
    lens = bpy.data.cameras.new("_study")
    camera = bpy.data.objects.new("_study_cam", lens)
    extra = []
    try:
        for ob in objects:
            scene.collection.objects.link(ob)
            if wire:
                w = ob.copy()
                mod = w.modifiers.new("w", "WIREFRAME")
                mod.thickness, mod.use_replace, mod.use_even_offset = radius * 0.009, True, False
                w.color = (0.03, 0.03, 0.03, 1.0)
                scene.collection.objects.link(w)
                extra.append(w)
        scene.collection.objects.link(camera)
        scene.camera = camera
        lens.type, lens.ortho_scale, lens.clip_start, lens.clip_end = "ORTHO", radius * 2.0, radius * 0.01, radius * 10.0
        r = scene.render
        r.engine = "BLENDER_WORKBENCH"
        r.resolution_x = r.resolution_y = size
        r.film_transparent = True
        r.image_settings.file_format, r.image_settings.color_mode = "PNG", "RGBA"
        r.filepath = os.path.join(scratch, "_study_shot.png")
        scene.view_settings.view_transform = "Standard"
        scene.display.render_aa = "8"
        sh = scene.display.shading
        sh.light, sh.show_cavity, sh.show_shadows, sh.show_backface_culling = light, False, False, False
        sh.color_type = "OBJECT" if wire else colour
        sh.single_color = (0.78, 0.78, 0.78)
        if wire:
            for ob in objects:
                ob.color = (0.85, 0.85, 0.85, 1.0)
        out = []
        for view in views:
            eye = Vector(VIEWS[view]).normalized()
            camera.matrix_world = Matrix.Translation(Vector(centre) + eye * radius * 4.0) @ eye.to_track_quat("Z", "Y").to_matrix().to_4x4()
            bpy.ops.render.render(write_still=True, scene=scene.name)
            shot = _read_image(r.filepath)
            out.append(shot[..., :3] * shot[..., 3:] + np.array(BACKDROP, dtype=np.float32) * (1.0 - shot[..., 3:]))
        return out
    finally:
        for w in extra:
            bpy.data.objects.remove(w, do_unlink=True)
        for ob in objects:
            if scene.collection.objects.get(ob.name):
                scene.collection.objects.unlink(ob)
        bpy.data.objects.remove(camera, do_unlink=True)
        bpy.data.cameras.remove(lens)
        bpy.data.scenes.remove(scene)


def variant(objects, flat):
    """Copies without custom normals: plain smooth, or flat."""
    out = []
    for ob in objects:
        me = ob.data.copy()
        if me.attributes.get("custom_normal"):
            me.attributes.remove(me.attributes["custom_normal"])
        if flat:
            me.polygons.foreach_set("use_smooth", [False] * len(me.polygons))
        else:
            me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
            if me.attributes.get("sharp_edge"):
                me.attributes.remove(me.attributes["sharp_edge"])
        cp = ob.copy()
        cp.data = me
        out.append(cp)
    return out


def uv_panel(objects, size):
    """The colour texture with every UV edge drawn on it (the first image found)."""
    image = None
    for ob in objects:
        for slot in ob.material_slots:
            image = image or colour_image(slot.material)
    canvas = np.full((size, size, 3), 0.25, dtype=np.float32)
    if image is not None and image.size[0]:
        px = pixels(image)
        h, w = px.shape[:2]
        ys = (np.arange(size) * h // size).clip(0, h - 1)
        xs = (np.arange(size) * w // size).clip(0, w - 1)
        canvas = to_srgb(px[ys][:, xs, :3]).astype(np.float32)
    for ob in objects:
        me = ob.data
        if not me.uv_layers.active:
            continue
        uv = np.empty(len(me.loops) * 2)
        me.uv_layers.active.data.foreach_get("uv", uv)
        uv = (uv.reshape(-1, 2) % 1.0001) * (size - 1)
        for p in me.polygons:
            pts = uv[p.loop_start:p.loop_start + p.loop_total]
            for k in range(len(pts)):
                a, b = pts[k], pts[(k + 1) % len(pts)]
                n = int(max(abs(b - a).max(), 1)) + 1
                t = np.linspace(0, 1, n)[:, None]
                xy = np.rint(a + (b - a) * t).astype(int).clip(0, size - 1)
                canvas[xy[:, 1], xy[:, 0]] = (1.0, 0.95, 0.2)
    return canvas


def palette_panel(info, size):
    canvas = np.full((size, size, 3), 0.17, dtype=np.float32)
    y = 0
    for c in info["colours"]:
        hgt = max(2, int(round(c["share"] * size)))
        rgb = np.array([int(c["hex"][i:i + 2], 16) / 255.0 for i in (1, 3, 5)])
        canvas[size - y - hgt:size - y] = rgb
        y += hgt
        if y >= size:
            break
    return canvas


def study(name, objects, args, scratch):
    info, _ = numbers(objects, args.metres)
    info["name"], info["objects"] = name, [o.name.replace("_study_", "") for o in objects]
    lo = np.min([np.array(o.matrix_world) @ np.array([*v, 1.0]) for o in objects for v in o.bound_box], axis=0)[:3]
    hi = np.max([np.array(o.matrix_world) @ np.array([*v, 1.0]) for o in objects for v in o.bound_box], axis=0)[:3]
    centre, radius = (lo + hi) / 2.0, float(np.linalg.norm(hi - lo)) / 2.0 * 1.05
    s = args.size
    painted = shots(objects, ["three_quarter", "three_quarter_back"], s, centre, radius, scratch, "TEXTURE", "FLAT")
    lit = shots(objects, ["three_quarter"], s, centre, radius, scratch, "TEXTURE", "STUDIO")
    form = shots(objects, ["three_quarter"], s, centre, radius, scratch, "SINGLE", "STUDIO")
    wire = shots(objects, ["three_quarter"], s, centre, radius, scratch, wire=True)
    smooth = variant(objects, flat=False)
    flat = variant(objects, flat=True)
    plain = shots(smooth, ["three_quarter"], s, centre, radius, scratch, "SINGLE", "STUDIO")
    faceted = shots(flat, ["three_quarter"], s, centre, radius, scratch, "SINGLE", "STUDIO")
    for ob in smooth + flat:
        me = ob.data
        bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.meshes.remove(me)
    rows = [[painted[0], lit[0], form[0], wire[0], uv_panel(objects, s)],
            [painted[1], plain[0], faceted[0], palette_panel(info, s), np.full((s, s, 3), 0.17, dtype=np.float32)]]
    labels = [["as painted", "lit", "form (its normals)", "wire, %d tris" % info["triangles"], "texture and UVs"],
              ["back, as painted", "form, plain smooth", "form, flat", "colours by area", ""]]
    _sheet(rows, labels, os.path.join(args.out, safe(name) + ".png"))
    with open(os.path.join(args.out, safe(name) + ".json"), "w") as f:
        json.dump(info, f, indent=1)
    return info


def safe(name):
    return re.sub(r"[^A-Za-z0-9_-]+", "_", name).strip("_")


def main():
    args = parse()
    os.makedirs(args.out, exist_ok=True)
    if not bpy.data.filepath:                  # nothing opened: the factory scene's cube, light and camera go
        for ob in list(bpy.data.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
    for path in args.imports:
        if path.lower().endswith(".fbx"):
            bpy.ops.import_scene.fbx(filepath=path)
        elif path.lower().endswith((".glb", ".gltf")):
            bpy.ops.import_scene.gltf(filepath=path)
        elif path.lower().endswith(".obj"):
            bpy.ops.wm.obj_import(filepath=path)
    files = texture_files(args.textures)
    relink(files)
    give_textures(files)
    scratch = os.path.join(args.out, "_scratch")
    os.makedirs(scratch, exist_ok=True)
    for name in args.names:
        name, _, pattern = name.partition("=") if "=" in name else (name, "", name)
        rx = re.compile(pattern + r"$")
        found = [o for o in bpy.data.objects if o.type == "MESH" and rx.match(o.name)]
        if not found:
            print("STUDY", name, "not found")
            continue
        objects = copies(found)
        info = study(name, objects, args, scratch)
        sh, ed = info["shading"], info["edges_by_length"]
        print("STUDY %s: %d tris, %s studs; smooth %.0f%%, custom %s, lean large/small %.0f/%.0f deg; edges %s; kinds %s; "
              "texels/stud %s; sat %.2f val %.2f (p10-p90 %s); colours %s" % (
                  name, info["triangles"], info["size_studs"], 100 * sh["smooth_share"], sh["custom_normals"],
                  sh["lean_large_faces_deg"], sh["lean_small_faces_deg"], ed, info["face_kinds_by_area"],
                  info.get("texels_per_stud_painted_median"), info["saturation_mean"], info["value_mean"],
                  info["value_p10_p90"], " ".join("%s:%.0f%%" % (c["hex"], 100 * c["share"]) for c in info["colours"][:5])))
        for ob in objects:
            me = ob.data
            bpy.data.objects.remove(ob, do_unlink=True)
            bpy.data.meshes.remove(me)
    if os.path.isdir(scratch) and not os.listdir(scratch):
        os.rmdir(scratch)


main()
