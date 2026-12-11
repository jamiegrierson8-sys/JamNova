"""The benchmark sheet: the standard of quality the user expects, in one picture (C101).

    Blender -b --factory-startup --python pipeline/blender/benchmark_sheet.py -- OUT_DIR
    uv run --no-project --with pillow python pipeline/blender/benchmark_sheet.py --assemble OUT_DIR

Renders each benchmark asset from its stored, approved export (in `<main checkout>/backups/`),
alone and framed the same way, from the elevated three-quarter view a player has, in neutral
light and Roblox-like colour (Neon parts glow in their game colour, as in Roblox). The second
command lays the tiles out and labels them: `art/references/benchmark/benchmark-sheet.png`.
It shows a standard of quality, not a style or a theme to copy.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
BACKUPS = os.environ.get("JAMNOVA_BACKUPS", "/Users/0mushy/JamNova/backups")
SHEET = os.path.join(ROOT, "art", "references", "benchmark", "benchmark-sheet.png")

D = os.path.join(BACKUPS, "2026-12-08-painted-desks")
C = os.path.join(BACKUPS, "2026-12-08-painted-cameras-c67", "assets", "roblox-ready")
P = os.path.join(BACKUPS, "2026-12-10-approved-props-store", "assets", "generated", "blender")
DESK_NEON = os.path.join(D, "desk-tiers-v3-studio.json")

# (tile name, label, GLB, view: from the front-left and above; the families face different ways)
ASSETS = [
    ("lava-desk", "Lava desk (desk-tier-10-v3), C90", os.path.join(D, "exports", "desk-tier-10-v3", "desk-tier-10-v3.glb"), "desk"),
    ("inferno-throne", "Inferno Throne (chair-tier-10-v1), C90", os.path.join(P, "chair-tier-10-v1", "chair-tier-10-v1.glb"), "chair"),
    ("futuristic-desk", "Futuristic desk (desk-tier-09-v3), C93", os.path.join(D, "exports", "desk-tier-09-v3", "desk-tier-09-v3.glb"), "desk"),
    ("luxury-desk", "Luxury desk (desk-tier-08-v3), C93", os.path.join(D, "exports", "desk-tier-08-v3", "desk-tier-08-v3.glb"), "desk"),
    ("camera-06", "Instant camera (camera-tier-06-v10)", os.path.join(C, "camera-tier-06-v10", "camera-tier-06-v10.glb"), "camera"),
    ("camera-08", "Steampunk camera (camera-tier-08-v10)", os.path.join(C, "camera-tier-08-v10", "camera-tier-08-v10.glb"), "camera"),
    ("camera-09", "Radioactive camera (camera-tier-09-v10)", os.path.join(C, "camera-tier-09-v10", "camera-tier-09-v10.glb"), "camera"),
    ("camera-10", "Futuristic camera (camera-tier-10-v10)", os.path.join(C, "camera-tier-10-v10", "camera-tier-10-v10.glb"), "camera"),
]
VIEWS = {"desk": (-0.6, -1.0, 0.75), "chair": (-0.6, 1.0, 0.75), "camera": (1.0, 0.6, 0.75)}   # the elevated three-quarter view
TILE = (900, 720)


def neon_colours():
    """Game colours of Neon meshes, from the records the installs used."""
    out = {}
    if os.path.exists(DESK_NEON):
        for meshes in json.load(open(DESK_NEON)).values():
            out.update({n: [c / 255 for c in m["Color"]] for n, m in meshes.items() if m.get("Material") == "Neon"})
    for slug in os.listdir(P) if os.path.isdir(P) else []:
        path = os.path.join(P, slug, slug + ".props.json")
        if os.path.exists(path):
            out.update({m["name"]: [c / 255 for c in m["colour"]] for m in json.load(open(path))["meshes"] if m.get("colour")})
    return out


def render(out_dir):
    import bpy
    from mathutils import Vector
    neon = neon_colours()
    os.makedirs(out_dir, exist_ok=True)
    for name, _, glb, kind in ASSETS:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = bpy.context.scene
        bpy.ops.import_scene.gltf(filepath=glb)
        obs = [o for o in sc.objects if o.type == "MESH"]
        for o in obs:
            if "Neon" in o.name or o.name.endswith("Pipe"):
                base = o.name.split(".")[0]
                rgb = neon.get(base)
                mat = bpy.data.materials.new(base + "_neon")
                mat.use_nodes = True
                bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
                if rgb is None:        # no record: the mean of its own texture
                    img = next((n.image for m in o.data.materials if m and m.node_tree for n in m.node_tree.nodes if n.type == "TEX_IMAGE"), None)
                    px = list(img.pixels) if img else [1, 1, 1, 1]
                    rgb = [sum(px[i::4]) / (len(px) / 4) for i in range(3)]
                bsdf.inputs["Base Color"].default_value = (*rgb, 1)
                bsdf.inputs["Emission Color"].default_value = (*rgb, 1)
                bsdf.inputs["Emission Strength"].default_value = 2.0
                o.data.materials.clear()
                o.data.materials.append(mat)
        lo = Vector((min(v[i] for o in obs for v in ((o.matrix_world @ Vector(c)) for c in o.bound_box)) for i in range(3)))
        hi = Vector((max(v[i] for o in obs for v in ((o.matrix_world @ Vector(c)) for c in o.bound_box)) for i in range(3)))
        centre, radius = (lo + hi) / 2, (hi - lo).length / 2
        cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
        sc.collection.objects.link(cam)
        cam.data.lens = 50
        d = Vector(VIEWS[kind]).normalized()
        cam.location = centre + d * radius * 3.4
        cam.rotation_euler = (centre - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.camera = cam
        sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
        sun.data.energy = 3.0
        sun.rotation_euler = (0.75, 0.15, -0.6)
        sc.collection.objects.link(sun)
        world = bpy.data.worlds.new("w")
        world.use_nodes = True
        world.node_tree.nodes["Background"].inputs[0].default_value = (0.42, 0.44, 0.47, 1)
        world.node_tree.nodes["Background"].inputs[1].default_value = 1.0
        sc.world = world
        engines = [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
        sc.render.engine = next(e for e in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE") if e in engines)
        sc.view_settings.view_transform = "Standard"
        sc.render.resolution_x, sc.render.resolution_y = TILE
        sc.render.filepath = os.path.join(out_dir, name + ".png")
        bpy.ops.render.render(write_still=True)
        print("TILE", name)


def assemble(out_dir):
    from PIL import Image, ImageDraw, ImageFont
    cols, w, h, band = 4, TILE[0] // 2, TILE[1] // 2, 34
    rows = (len(ASSETS) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * w, rows * (h + band) + 60), (30, 32, 36))
    d = ImageDraw.Draw(sheet)
    try:
        f, big = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 17), ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 24)
    except OSError:
        f = big = ImageFont.load_default()
    d.text((14, 16), "The benchmark: the standard of quality expected (not a style or theme to copy)", fill=(235, 235, 235), font=big)
    for i, (name, label, _, _) in enumerate(ASSETS):
        x, y = (i % cols) * w, 60 + (i // cols) * (h + band)
        sheet.paste(Image.open(os.path.join(out_dir, name + ".png")).convert("RGB").resize((w, h), Image.LANCZOS), (x, y))
        d.text((x + 10, y + h + 8), label, fill=(225, 225, 225), font=f)
    os.makedirs(os.path.dirname(SHEET), exist_ok=True)
    sheet.save(SHEET)
    print("SHEET", SHEET)


if "--assemble" in sys.argv:
    assemble(sys.argv[sys.argv.index("--assemble") + 1])
else:
    render(sys.argv[sys.argv.index("--") + 1])
