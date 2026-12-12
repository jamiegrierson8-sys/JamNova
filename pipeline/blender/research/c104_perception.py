"""C104: how the presentation of a picture changes what I can see. A blind test.

    python3 pipeline/blender/research/c104_perception.py --plan OUT          writes OUT/key.json (do not read it before answering)
    Blender -b --factory-startup --python pipeline/blender/research/c104_perception.py -- OUT
    uv run --no-project --with pillow python pipeline/blender/research/c104_perception.py --compose OUT
    python3 pipeline/blender/research/c104_perception.py --score OUT          reads OUT/answers.json beside the key

One parametric object (the deco microphone blockout of the concept experiment). Each trial
pairs the base with a variant in which one proportion changed by a random amount, or nothing
changed (catch trials). The pair is shown in one of four presentations:

    S  separate      two pictures, looked at one after the other
    P  paired        one picture, side by side, same scale and view
    D  paired + aid  side by side, plus the two outlines laid over each other (red / cyan)
    T  thumbnail     side by side at 128 px a tile

The question each time: what changed, which way, and on which side is it larger.
"""
import json
import os
import random
import sys

PARAMS = {  # name: base value (studs)
    "egg height": 0.59, "egg width": 0.38, "ring size": 0.55, "ring thickness": 0.07,
    "neck length": 0.6, "base radius": 0.72, "crest size": 0.35, "base height": 0.38,
}
FORMATS = "SPDT"
PER_FORMAT = 6
MAGS = (0.04, 0.08, 0.15)


def plan(out):
    os.makedirs(out, exist_ok=True)
    rnd = random.Random(int.from_bytes(os.urandom(8), "big"))
    trials = []
    for f in FORMATS:
        kinds = [None] + [rnd.choice(list(PARAMS)) for _ in range(PER_FORMAT - 1)]
        rnd.shuffle(kinds)
        for k in kinds:
            mag = rnd.choice(MAGS) * rnd.choice((-1, 1)) if k else 0.0
            trials.append(dict(format=f, param=k, change=mag, variant_side=rnd.choice("LR")))
    rnd.shuffle(trials)
    for i, t in enumerate(trials):
        t["id"] = "t%02d" % (i + 1)
    json.dump(trials, open(os.path.join(out, "key.json"), "w"), indent=1)
    print("planned", len(trials), "trials")


def build(p):
    import bpy
    import math

    def mat(rgb):
        m = bpy.data.materials.new("m"); m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = 0.45
        return m

    def put(o, rgb, smooth=True):
        o.data.materials.append(mat(rgb))
        for f in o.data.polygons:
            f.use_smooth = smooth
        return o

    GOLD, VELVET, BLACK, CHROME = (0.85, 0.58, 0.16), (0.45, 0.03, 0.12), (0.02, 0.02, 0.025), (0.62, 0.64, 0.68)
    bh = p["base height"]
    for i, (r, h) in enumerate([(1.0, 0.34), (0.83, 0.34), (0.64, 0.32)]):
        bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=r * p["base radius"], radius2=r * p["base radius"],
                                        depth=h * bh, location=(0, 0, (sum((0.34, 0.34, 0.32)[:i]) + h / 2) * bh))
        put(bpy.context.object, (VELVET, GOLD, BLACK)[i], smooth=False)
    nl = p["neck length"]
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, bh + nl / 2)); o = bpy.context.object
    o.scale = (0.12, 0.12, nl); put(o, GOLD, False)
    cz = bh + nl + p["egg height"] * 0.95
    bpy.ops.mesh.primitive_torus_add(major_radius=p["ring size"], minor_radius=p["ring thickness"],
                                     location=(0, 0, cz), rotation=(math.pi / 2, 0, 0))
    o = bpy.context.object; o.scale = (1.0, 1.3, 1.0); put(o, GOLD)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(0, 0, cz)); o = bpy.context.object
    o.scale = (p["egg width"], 0.24, p["egg height"]); put(o, CHROME)
    for k in range(5):
        z = cz + (k - 2) * p["egg height"] * 0.34
        bpy.ops.mesh.primitive_cylinder_add(radius=p["egg width"] * 0.8, depth=0.04, location=(0, -0.02, z))
        put(bpy.context.object, BLACK)
    top = cz + p["ring size"] * 1.3 + p["ring thickness"]
    for k in range(-2, 3):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, top + p["crest size"] / 2 - 0.05))
        o = bpy.context.object; o.scale = (0.06, 0.06, p["crest size"]); o.rotation_euler = (0, k * 0.35, 0)
        put(o, GOLD, False)


def render(out):
    import bpy
    from mathutils import Vector
    trials = json.load(open(os.path.join(out, "key.json")))
    sc = bpy.context.scene
    engines = [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    sc.render.engine = next(e for e in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE") if e in engines)
    sc.render.resolution_x = sc.render.resolution_y = 600
    sc.render.film_transparent = True
    sc.view_settings.view_transform = "Standard"
    jobs = [("base", dict(PARAMS))]
    for t in trials:
        q = dict(PARAMS)
        if t["param"]:
            q[t["param"]] *= 1 + t["change"]
        jobs.append((t["id"], q))
    for name, q in jobs:
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o)
        build(q)
        cam_d = bpy.data.cameras.new("cam"); cam_d.lens = 70
        cam = bpy.data.objects.new("cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
        target = Vector((0, 0, 1.2)); d = Vector((-0.4, -1.0, 0.45)).normalized()
        cam.location = target + d * 8.0
        cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
        sun_d = bpy.data.lights.new("sun", "SUN"); sun_d.energy = 3.5
        sun = bpy.data.objects.new("sun", sun_d); sc.collection.objects.link(sun); sun.rotation_euler = (0.7, 0.2, -0.6)
        sc.render.filepath = os.path.join(out, "raw", name + ".png")
        bpy.ops.render.render(write_still=True)


def compose(out):
    from PIL import Image, ImageChops, ImageDraw, ImageFont
    trials = json.load(open(os.path.join(out, "key.json")))
    f = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 20)
    raw = lambda n: Image.open(os.path.join(out, "raw", n + ".png")).convert("RGBA")

    def flat(im, size):
        b = Image.new("RGBA", im.size, (118, 122, 128, 255)); b.alpha_composite(im)
        return b.convert("RGB").resize((size, size), Image.LANCZOS)

    def label(im, text):
        d = ImageDraw.Draw(im); d.text((8, 6), text, fill=(240, 240, 240), font=f); return im

    os.makedirs(os.path.join(out, "show"), exist_ok=True)
    for t in trials:
        a, b = raw("base"), raw(t["id"])
        left, right = (b, a) if t["variant_side"] == "L" else (a, b)
        fm, tid = t["format"], t["id"]
        if fm == "S":
            label(flat(left, 450), "%s first" % tid).save(os.path.join(out, "show", tid + "-1.png"))
            label(flat(right, 450), "%s second" % tid).save(os.path.join(out, "show", tid + "-2.png"))
            continue
        size = 128 if fm == "T" else 450
        tiles = [flat(left, size), flat(right, size)]
        if fm == "D":
            la, ra = left.split()[3].point(lambda v: 255 if v > 40 else 0), right.split()[3].point(lambda v: 255 if v > 40 else 0)
            ov = Image.new("RGB", left.size, (245, 245, 245))
            ov.paste((230, 40, 40), mask=ImageChops.subtract(la, ra))
            ov.paste((30, 190, 220), mask=ImageChops.subtract(ra, la))
            ov.paste((60, 60, 60), mask=ImageChops.multiply(la, ra))
            tiles.append(ov.resize((size, size), Image.LANCZOS))
        sheet = Image.new("RGB", (size * len(tiles), size), (30, 32, 36))
        for i, tl in enumerate(tiles):
            sheet.paste(tl, (i * size, 0))
        if fm != "T":
            label(sheet, tid + ("   (third: left only red, right only cyan, both grey)" if fm == "D" else ""))
        sheet.save(os.path.join(out, "show", tid + ".png"))
    print("composed", len(trials))


def score(out):
    trials = {t["id"]: t for t in json.load(open(os.path.join(out, "key.json")))}
    answers = json.load(open(os.path.join(out, "answers.json")))
    rows, by = [], {}
    for tid, ans in sorted(answers.items()):
        t = trials[tid]
        truth_param = t["param"] or "none"
        larger = None
        if t["param"]:
            grows = t["change"] > 0
            larger = t["variant_side"] if grows else ("R" if t["variant_side"] == "L" else "L")
        p_ok = ans["param"] == truth_param
        s_ok = p_ok and (truth_param == "none" or ans.get("larger") == larger)
        by.setdefault(t["format"], []).append((p_ok, s_ok))
        rows.append("%s %s truth=%s %+.0f%% larger=%s | said %s larger=%s | %s" % (
            tid, t["format"], truth_param, t["change"] * 100, larger, ans["param"], ans.get("larger"),
            "OK" if s_ok else ("part right" if p_ok else "WRONG")))
    print("\n".join(rows))
    for fm in FORMATS:
        r = by.get(fm, [])
        print(fm, "what changed: %d/%d" % (sum(a for a, _ in r), len(r)), " and which way: %d/%d" % (sum(b for _, b in r), len(r)))


if "--plan" in sys.argv:
    plan(sys.argv[sys.argv.index("--plan") + 1])
elif "--compose" in sys.argv:
    compose(sys.argv[sys.argv.index("--compose") + 1])
elif "--score" in sys.argv:
    score(sys.argv[sys.argv.index("--score") + 1])
else:
    render(sys.argv[sys.argv.index("--") + 1])
