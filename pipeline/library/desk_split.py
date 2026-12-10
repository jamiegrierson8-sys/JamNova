"""Split each approved painted desk into its furniture and one mesh per desk-top item (C85).

    <blender> -b --factory-startup --python pipeline/library/desk_split.py -- <worktree> [NN ...]

Reads, and never changes:
  assets/generated/blender/desk-tier-NN-v3/desk-tier-NN-v3.glb   the approved export (geometry, UVs, normals, paint)
  assets/blender/desks-source.blend                              the part-level source, to tell which face is which part
  assets/generated/blender/desk-tiers-v3-studio.json             Neon colours and glass transparency
Writes, beside them:
  assets/generated/blender/desk-tier-NN-v3-split/desk-tier-NN-v3-split.glb and .props.json (props_v1, a set)
  .../desk-tier-NN-v3-split/check.png                             the items pulled apart, one colour each
  assets/generated/blender/desk-split-sheet.jpg and desk-split-report.json   all the desks run, on one sheet; the full report

Every face of the approved meshes is given to the source part nearest to it and kept exactly as it
is; faces are only regrouped into meshes, never moved, re-UVed or repainted. The furniture stays the
main mesh; each item is a module with its placement point under the middle of its base. An item
whose faces come from two textures or from Neon or glass keeps those as extra meshes in its Model.
Gear faces that belong to no item (fixtures such as the cyber desk's pylons) form the module
DeskFixtures, which stays with the desk.
"""
import bpy, bmesh, json, math, os, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ARGS = sys.argv[sys.argv.index("--") + 1:]
ROOT = ARGS[0]
ONLY = ARGS[1:]
GEN = os.path.join(ROOT, "assets/generated/blender")
SRC = os.path.join(ROOT, "assets/blender/desks-source.blend")
STUDIO = json.load(open(os.path.join(GEN, "desk-tiers-v3-studio.json")))

# Items per desk. Plain names are gear parts (G_<name>); "F:" names are parts of the furniture or
# Neon meshes. "?" lists parts given to the nearest item (or to DeskFixtures if none is near).
# "*" lists parts shared by several items: each face goes to the item it sits on.
# "LR" splits an item into Left and Right by the side of the desk its faces are on.
DESKS = {
 "01": {"Monitor": "Crt Screen Lit_Led Note", "Keyboard": "Kb Keys", "Mouse": "Mouse MouseWheel Cable", "DeskMat": "Mat",
        "Lamp": "F:Lamp F:LampArm F:Lit_Bulb", "PencilMug": "F:Mug F:Pencils"},
 "02": {"Monitor": "Mon Screen Stand Lit_Led", "Keyboard": "Kb Keys", "Mouse": "Mouse MouseWheel", "DeskMat": "Mat",
        "Books": "Books Bookend", "Cactus": "Cactus Pot", "PencilCup": "Cup Pencil", "Phone": "Phones PhoneStand",
        "Lamp": "F:Lamp F:Lit_Lamp", "Notebook": "Note Page", "StorageBox": "Case", "?": "Flower"},
 "03": {"Monitor": "Mon Screen Stand Lit_Led F:NeonA_Mon", "Speaker": "Speaker SpeakerFace LR", "Keyboard": "Kb Keys Lit_Kb",
        "Mouse": "Mouse MouseWheel Lit_Mouse", "DeskMat": "Mat MatRim", "Controller": "Pad PadKeys PadStick Lit_Pad",
        "Headset": "Headset HeadsetPad HeadsetRing", "CanHolder": "F:Can F:CanTop F:Cup"},
 "04": {"Monitors": "Mon ScreenA ScreenB Arm", "*": "Lit_Led", "Speaker": "Spk SpkCap SpkCone LR", "Subwoofer": "Sub", "Amp": "Amp Lit_Amp",
        "Keyboard": "Kb Keys Lit_Kb", "Mouse": "Mouse MouseWheel Lit_Mouse", "DeskMat": "Mat", "ControlPad": "Pad Lit_Pad",
        "Headset": "Headset HeadsetPad"},
 "05": {"Monitor": "Mon MonBack ScreenC ScreenM Stand Lit_Led",
        "LightRig": "Truss Mast Par Yoke Clamp Lattice Sign F:NeonA_Par F:NeonB_Par F:NeonB_Mast F:NeonA_Sign",
        "KeyLight": "KeyLight Lit_Key", "Webcam": "Cam Lit_Rec", "MicArm": "Boom Mic Pop PopMesh Lit_MicBand",
        "Mixer": "Mixer Knobs Lit_Mixer", "StreamDeck": "Deck Lit_Deck", "Keyboard": "Kb Keys Lit_Kb",
        "Mouse": "Mouse MouseWheel Lit_Mouse", "DeskMat": "Mat", "Mug": "Cup Lit_Cup", "Headset": "Headset Hook"},
 "06": {"Monitors": "Mon Bezel ScreenM ScreenS Stand Bar Lit_Bar Lit_Led", "Speaker": "SpkL SpkR SpkRing ConeL ConeR Tweet LR",
        "Plant": "Pot Leaves", "Microphone": "Mic MicGrille MicRing MicStand MicStem", "Tablet": "Tab TabKeys Pen PenTip Screen_T",
        "Headphones": "Hp HpPad HpStand", "Coffee": "Coffee Cup", "Keyboard": "Kb Keys", "Mouse": "Mouse MouseWheel",
        "DeskMat": "Mat", "MidiKeyboard": "Midi Piano Sharps Wheels Knobs", "DJController": "Ctl CtlTop Jog JogDot",
        "Webcam": "Cam CamLens CamTrim Tripod", "?": "Lit_Pads"},
 "07": {"Monitors": "Mon ScreenL ScreenR ScreenT ScreenMc0 ScreenMc1 ScreenMc2 ScreenMc3 ScreenMc4",
        "MicArm": "Boom Mic MicHead F:NeonA_Mic", "Drink": "Can CanTop Lit_Coaster", "Keyboard": "Kb Keys Rest",
        "Mouse": "Mouse MouseWheel F:NeonA_Mouse", "DeskMat": "Mat Lit_MatRim", "LightBar": "Bar BarFace",
        "HeadsetStand": "Headset HeadPad Stand", "Controller": "Pad Sticks Dock Lit_Dock",
        "MacroPad": "Console Dials Macro ScreenC F:NeonB_Console", "?": "F:NeonB_Cup"},
 "08": {"Monitors": "Mon ScreenL ScreenR ScreenMc0 ScreenMc1 ScreenMc2 ScreenMc3 ScreenMc4 ScreenMc5 ScreenMc6 Stand Gold_Frame",
        "Riser": "Riser RDrawer0 RDrawer1 RDrawer2 RDrawer3 Gold_Knobs", "Clock": "Gold_Clock Dial", "Globe": "Globe Gold_Globe",
        "Lamp": "Gold_Lamp LampShade Lit_Bulb", "Keyboard": "Kb Keys", "Mouse": "Mouse MouseWheel Gold_MouseTrim",
        "Blotter": "Leather Gold_Inlay", "PenTray": "Gold_Tray Gold_Pen", "Ledger": "Ledger Pages", "Crystal": "Crystal"},
 "09": {"HoloScreens": "Bracket Glass_B_L Glass_B_M0 Glass_B_M1 Glass_B_M2 Glass_B_M3 Glass_B_M4 Glass_B_R Glass_B_S "
                       "Glass_F_L Glass_F_M0 Glass_F_M1 Glass_F_M2 Glass_F_M3 Glass_F_M4 Glass_F_R Glass_F_S",
        "Keyboard": "Kb Keys Lit_Kb Lit_KbWing", "Mouse": "Mouse MouseFin MouseWheel F:NeonA_Mouse F:NeonA_MouseFin",
        "DeskMat": "Mat F:NeonA_Mat", "Projector": "F:Projector F:NeonA_Proj", "HoloPuck": "F:Puck F:NeonA_Puck",
        "Drone": "F:Drone F:NeonA_Drone", "?": "Lit_Console Lit_Gauge F:NeonA_Globe F:NeonB_Globe"},
 "10": {"Monitor": "Mon ScreenL ScreenM ScreenR ScreenT Stand Frame Talons Teeth", "Keyboard": "Kb Keys Lit_Kb KbRock",
        "Mouse": "Mouse MouseWheel F:NeonA_Mouse", "DeskMat": "Mat F:NeonA_Mat", "CrystalCluster": "Crystals Lit_Ember",
        "Orb": "OrbBase Lit_Orb"},
}
NEAR = 0.15      # a "?" part further than this from every item stays with the desk


def load_glb(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == "MESH"]
    for o in meshes:
        if o.parent:
            mw = o.matrix_world.copy()
            o.parent = None
            o.matrix_world = mw
    for o in new:
        if o.type != "MESH":
            bpy.data.objects.remove(o)
    return {o.name: o for o in meshes}


def select_faces(me, sel):
    me.polygons.foreach_set("select", sel)
    vsel, esel = [False] * len(me.vertices), [False] * len(me.edges)
    for p in me.polygons:
        if sel[p.index]:
            for v in p.vertices:
                vsel[v] = True
            for li in p.loop_indices:
                esel[me.loops[li].edge_index] = True
    me.vertices.foreach_set("select", vsel)
    me.edges.foreach_set("select", esel)


def source_parts(pre):
    with bpy.data.libraries.load(SRC, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n.startswith(pre + "_")]
    parts = {}
    for o in dst.objects:
        if o is None or o.type != "MESH":
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.transform(o.matrix_world)
        lo = Vector([min(v.co[k] for v in bm.verts) for k in range(3)])
        hi = Vector([max(v.co[k] for v in bm.verts) for k in range(3)])
        parts[o.name[len(pre) + 1:]] = (BVHTree.FromBMesh(bm), lo, hi)
        bm.free()
        bpy.data.meshes.remove(o.data)
    return parts


def gap(a, b):
    (alo, ahi), (blo, bhi) = a, b
    return math.sqrt(sum(max(0.0, blo[k] - ahi[k], alo[k] - bhi[k]) ** 2 for k in range(3)))


def split_desk(N):
    slug = f"desk-tier-{N}-v3"
    pre, out_pre = f"DESK{N}v3", f"DESK{N}S"
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    objs = load_glb(os.path.join(GEN, slug, slug + ".glb"))
    parts = source_parts(pre)
    table = DESKS[N]
    # part -> item
    owner, lr = {}, set()
    for item, spec in table.items():
        if item in ("?", "*"):
            continue
        for tok in spec.split():
            if tok == "LR":
                lr.add(item)
                continue
            key = tok[2:] if tok.startswith("F:") else "G_" + tok
            assert key in parts, f"{N}: no source part {key}"
            owner[key] = item
    item_box = {}
    for key, item in owner.items():
        _, lo, hi = parts[key]
        if item in item_box:
            a, b = item_box[item]
            item_box[item] = (Vector([min(a[k], lo[k]) for k in range(3)]), Vector([max(b[k], hi[k]) for k in range(3)]))
        else:
            item_box[item] = (lo.copy(), hi.copy())
    for tok in table.get("*", "").split():
        owner[("G_" + tok) if not tok.startswith("F:") else tok[2:]] = "*"
    near_log = []
    fallback = [("G_" + t) if not t.startswith("F:") else t[2:] for t in table.get("?", "").split()]
    fallback += [k for k in parts if k.startswith("G_") and k not in owner and k not in fallback]
    for key in fallback:
        assert key in parts, f"{N}: no source part {key}"
        _, lo, hi = parts[key]
        best = min(item_box, key=lambda it: gap((lo, hi), item_box[it]))
        d = gap((lo, hi), item_box[best])
        owner[key] = best if d <= NEAR else "DeskFixtures"
        near_log.append(f"{key[2:] if key.startswith('G_') else key} -> {owner[key]} ({d:.2f})")

    # which source parts each approved mesh may be made of
    def pool(mesh_name):
        suf = mesh_name[len(pre):]
        if suf == "":
            return [k for k in parts if not k.startswith("G_") and not k.startswith("Neon")]
        if suf == "_Gear":
            return [k for k in parts if k.startswith("G_")]
        if suf == "_Gear_GlassPane":
            return [k for k in parts if k.startswith("G_Glass")]
        if suf.startswith("_NeonGlow"):
            return [k for k in parts if k.startswith("Neon" + suf[-1])]
        raise ValueError(mesh_name)

    colours = {}
    for name, cfg in STUDIO[slug].items():
        if "Color" in cfg:
            colours[name] = cfg["Color"]
    glass_t = {name: cfg["Transparency"] for name, cfg in STUDIO[slug].items() if "Transparency" in cfg}

    report = {"desk": N, "fallback": near_log, "meshes": {}}
    outputs = []      # (object, role, item, extra)
    for mname, ob in sorted(objs.items()):
        me = ob.data
        cand = pool(mname)
        mw = ob.matrix_world
        labels, worst = [], 0.0
        verts = [mw @ v.co for v in me.vertices]
        for p in me.polygons:
            c = mw @ p.center
            pts = [c] + [verts[i] for i in p.vertices]
            best, bd = None, 1e9
            for k in cand:           # the part the whole face lies on: its farthest point is nearest
                tree = parts[k][0]
                d = 0.0
                for q in pts:
                    hit = tree.find_nearest(q, bd)
                    if hit[0] is None:
                        d = 1e9
                        break
                    d = max(d, hit[3])
                    if d >= bd:
                        break
                if d < bd:
                    best, bd = k, d
            worst = max(worst, bd)
            it = owner.get(best, "")            # "" stays with the mesh it came from
            if it == "*":                       # a part shared by several items: each face to the item it sits on
                it = min(item_box, key=lambda b: gap((c, c), item_box[b]))
            if it and it in lr:
                it += "Left" if c.x < 0 else "Right"
            labels.append(it)
        report["meshes"][mname] = {"faces": len(me.polygons), "worst_match": round(worst, 4)}
        names = sorted(set(labels))
        attr = me.attributes.new("grp", "INT", "FACE")
        attr.data.foreach_set("value", [names.index(l) for l in labels])
        # separate each item's faces into its own object
        bpy.ops.object.select_all(action="DESELECT")
        bpy.context.view_layer.objects.active = ob
        pieces = {}
        for gi, label in enumerate(names):
            if label == "":
                continue
            vals = [0] * len(ob.data.polygons)
            ob.data.attributes["grp"].data.foreach_get("value", vals)
            sel = [v == gi for v in vals]
            if all(sel):
                pieces[label] = ob
                continue
            select_faces(ob.data, sel)
            ob.select_set(True)
            bpy.context.view_layer.objects.active = ob
            bpy.ops.object.mode_set(mode="EDIT")
            bpy.ops.mesh.select_mode(use_extend=False, use_expand=False, type="FACE")
            bpy.ops.mesh.separate(type="SELECTED")
            bpy.ops.object.mode_set(mode="OBJECT")
            new = [o for o in bpy.context.selected_objects if o is not ob]
            assert len(new) == 1
            pieces[label] = new[0]
            new[0].select_set(False)
        if "" in names and ob not in pieces.values():
            pieces[""] = ob
        kind = mname[len(pre):]
        for label, o in pieces.items():
            if "grp" in o.data.attributes:
                o.data.attributes.remove(o.data.attributes["grp"])
            if kind == "":
                role = "main" if label == "" else "part"
            elif kind == "_Gear":
                role = "module"
                if label == "":
                    label = "DeskFixtures"
            elif kind == "_Gear_GlassPane":
                role = "glass"
                label = label or "DeskFixtures"
            else:
                role = "neon"
            outputs.append((o, role, label, kind, colours.get(mname), glass_t.get(mname)))
    # a furniture-texture or Neon piece of an item with no gear mesh becomes the item's module
    gear_items = {lab for (_, role, lab, kind, _, _) in outputs if kind == "_Gear"}
    final = []
    for o, role, label, kind, col, tr in outputs:
        if role == "part" and label not in gear_items:
            role = "module"
            gear_items.add(label)
        final.append([o, role, label, kind, col, tr])
    for row in final:                          # an item made only of Neon: its glow joins the desk
        if row[1] == "neon" and row[2] and row[2] not in gear_items:
            report.setdefault("neon_to_desk", []).append(row[2])
            row[2] = ""
    # name, and describe for props_v1
    meshes, used = [], set()
    for o, role, label, kind, col, tr in final:
        if role == "main":
            name = out_pre
        elif role == "module":
            name = f"{out_pre}_{label}"
        elif role == "part":
            name = f"{out_pre}_{label}F"
        elif role == "glass":
            name = f"{out_pre}_{label}Glass"
        else:
            name = f"{out_pre}_{label or 'Desk'}{kind.replace('_', '')}"
        assert name not in used, name
        used.add(name)
        o.name = name
        o.data.name = name
        vs = [o.matrix_world @ v.co for v in o.data.vertices]
        lo = [round(min(v[k] for v in vs), 4) for k in range(3)]
        hi = [round(max(v[k] for v in vs), 4) for k in range(3)]
        e = {"name": name, "triangles": sum(len(p.vertices) - 2 for p in o.data.polygons), "min": lo, "max": hi,
             "centre": [round((lo[k] + hi[k]) / 2, 4) for k in range(3)], "role": role}
        if role == "module":
            e["place"] = [0.0, 0.0, 0.0] if label == "DeskFixtures" else [e["centre"][0], e["centre"][1], lo[2]]
        if role in ("part", "glass") or (role == "neon" and label):
            e["of"] = label
        if role == "neon":
            e["colour"] = col
            if not label:
                e["of"] = "Main"            # the desk's own glow stays at the desk Model's root
        if role == "glass":
            e["transparency"] = tr
        meshes.append(e)
    # placement points of items: the gear module's, also used for its extra pieces' module
    objs_out = [row[0] for row in final]
    lo = [min(m["min"][k] for m in meshes) for k in range(3)]
    hi = [max(m["max"][k] for m in meshes) for k in range(3)]
    src_props = os.path.join(GEN, slug, slug + ".props.json")
    info = {"tier": int(N), "name": f"Desk tier {int(N)} (furniture and items apart)", "category": "desk",
            "notes": "The approved desk-tier-%s-v3, its equipment split into one module per item (C85). "
                     "Geometry, UVs and paint are the approved export's, unchanged. DeskFixtures stays with the desk." % N}
    props = {"slug": slug + "-split", "family": "desks", "prefix": out_pre, "info": info,
             "units": "studs; x right, y back (Roblox -Z after import), z up; the origin is the asset's placement point",
             "min": lo, "max": hi, "size": [round(hi[k] - lo[k], 4) for k in range(3)],
             "triangles": sum(m["triangles"] for m in meshes), "texture": 1024, "glow_mask": False, "attach": {}, "meshes": meshes}
    out = os.path.join(GEN, slug + "-split")
    os.makedirs(out, exist_ok=True)
    sys.path[:0] = [os.path.join(ROOT, "pipeline/blender")]
    import jamnova_bake as bake
    bake.export_glb(objs_out, os.path.join(out, slug + "-split.glb"), tangents=False)
    json.dump(props, open(os.path.join(out, slug + "-split.props.json"), "w"), indent=1)
    # the check: compare face and triangle totals with the approved export
    orig = json.load(open(os.path.join(ROOT, "assets/roblox-ready", slug, slug + ".manifest.json")))
    report["triangles_before"] = sum(m["triangles"] for m in orig["meshes"])
    report["triangles_after"] = props["triangles"]
    report["items"] = sorted({m["name"][len(out_pre) + 1:] for m in meshes if m["role"] == "module"})
    report["mesh_count"] = len(meshes)
    report["custom_normals"] = all(o.data.has_custom_normals for o in objs_out)
    render_check(objs_out, meshes, os.path.join(out, "check.png"))
    return report


def render_check(objs, meshes, path):
    import colorsys, random
    random.seed(4)
    sc = bpy.context.scene
    try:
        sc.render.engine = "BLENDER_WORKBENCH"
    except TypeError:
        pass
    sc.display.shading.color_type = "OBJECT"
    sc.display.shading.light = "STUDIO"
    sc.render.resolution_x, sc.render.resolution_y = 1100, 700
    sc.render.film_transparent = False
    byname = {m["name"]: m for m in meshes}
    groups = {}
    for o in objs:
        m = byname[o.name]
        key = m.get("of") or (m["name"] if m["role"] == "module" else "desk")
        if m["role"] in ("main",) or (m["role"] == "neon" and m.get("of") == "Main") or m["name"].endswith("_DeskFixtures"):
            key = "desk"
        groups.setdefault(key.split("_")[-1], []).append(o)
    for g, os_ in groups.items():
        h = random.random()
        col = (0.75, 0.75, 0.75, 1) if g == "desk" else (*colorsys.hsv_to_rgb(h, 0.75, 0.95), 1)
        if g != "desk":
            c = sum((sum(((o.matrix_world @ Vector(b)) for b in o.bound_box), Vector()) / 8 for o in os_), Vector()) / len(os_)
            push = Vector((c.x * 0.25, -1.2, 1.0))
        for o in os_:
            o.color = col
            if g != "desk":
                o.location += push
    bpy.context.view_layer.update()
    cam = bpy.data.objects.get("CheckCam") or bpy.data.objects.new("CheckCam", bpy.data.cameras.new("CheckCam"))
    if cam.name not in sc.collection.objects:
        sc.collection.objects.link(cam)
    allv = [o.matrix_world @ Vector(b) for o in objs for b in o.bound_box]
    lo = Vector([min(v[k] for v in allv) for k in range(3)])
    hi = Vector([max(v[k] for v in allv) for k in range(3)])
    ctr = (lo + hi) / 2
    span = max(hi.x - lo.x, hi.z - lo.z) * 1.15
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = span
    cam.location = ctr + Vector((0, -30, 12))
    cam.rotation_euler = (math.radians(68), 0, 0)
    sc.camera = cam
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def sheet(paths, out):
    """The desks' check pictures on one sheet, two across, so a run is judged from one image."""
    import numpy as np
    ims = []
    for f in paths:
        im = bpy.data.images.load(f)
        w, h = im.size
        ims.append(np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)[::2, ::2])
    h, w = ims[0].shape[:2]
    rows = (len(ims) + 1) // 2
    px = np.zeros((rows * h, 2 * w, 4), dtype=np.float32)
    px[..., 3] = 1
    for i, a in enumerate(ims):
        y0 = (rows - 1 - i // 2) * h
        px[y0:y0 + h, (i % 2) * w:(i % 2 + 1) * w] = a
    img = bpy.data.images.new("sheet", 2 * w, rows * h)
    img.pixels[:] = px.ravel()
    img.filepath_raw, img.file_format = out, "JPEG"
    img.save()


if __name__ == "__main__":
    todo = ONLY or sorted(DESKS)
    results = [split_desk(n) for n in todo]
    out = os.path.join(GEN, "desk-split-report.json")
    json.dump(results, open(out, "w"), indent=1)
    for r in results:      # one line a desk; the rest is in the report file
        flag = "" if r["triangles_before"] == r["triangles_after"] and r["custom_normals"] else "  <- CHECK"
        print(f"desk {r['desk']}: {r['triangles_after']}/{r['triangles_before']} triangles, {len(r['items'])} items, "
              f"{len(r['fallback'])} placed by nearness{flag}")
    pics = [os.path.join(GEN, f"desk-tier-{n}-v3-split", "check.png") for n in todo]
    sheet(pics, os.path.join(GEN, "desk-split-sheet.jpg"))
    print("sheet:", os.path.join(GEN, "desk-split-sheet.jpg"), "| report:", out)
