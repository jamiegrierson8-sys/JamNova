"""Build JamNova_Master_Asset_Library.blend from the finished GLB exports.

Run:  <blender> -b --factory-startup --python build_master.py -- <worktree>

Reads only; writes only assets/blender/JamNova_Master_Asset_Library.blend.
"""
import bpy, json, os, re, sys, math
import numpy as np
from mathutils import Vector, Matrix

ROOT = sys.argv[sys.argv.index("--") + 1]
GEN = os.path.join(ROOT, "assets/generated/blender")
READY = os.path.join(ROOT, "assets/roblox-ready")
BLEND = os.path.join(ROOT, "assets/blender")
OUT = os.path.join(BLEND, "JamNova_Master_Asset_Library.blend")
CATALOGUE = os.path.join(ROOT, "art/production/creator-house/catalogue.json")

def tiers(fmt):
    return [fmt % i for i in range(1, 11)]

PC_NAMES = ["Retro Beige", "Office Tower", "Budget Gaming", "White Minimalist", "Panoramic RGB",
            "Industrial Armoured", "Water-Cooled", "Open Frame", "Reactor", "Quantum"]
DESK_NAMES = ["Starter", "Student", "Modern Gaming", "Pro Gaming", "Streamer", "Creator Studio",
              "Battlestation", "Luxury", "Cyber", "Inferno"]
CAM_NAMES = ["Disposable", "Compact", "Bridge", "Reflex", "Camcorder", "Instant", "Security",
             "Steampunk", "Radioactive", "Futuristic"]
FOODS = ["apple", "banana", "carrot", "cucumber", "orange", "pear", "potato", "strawberry",
         "tomato", "watermelon"]
CAKES = ["book", "burger", "camera", "controller", "duck", "mug", "phone", "pot", "sneaker", "soap"]

# (top-level collection, category label, [(family, slugs, tiered)])
PLAN = [
    ("01 Equipment", "Equipment", [
        ("PCs", tiers("pc-tier-%02d-v3"), True),
        ("Desks", tiers("desk-tier-%02d-v3"), True),
        ("Desks, Split (each item separate)", tiers("desk-tier-%02d-v3-split"), True),
        ("Chairs", tiers("chair-tier-%02d-v1"), True),
        ("Cameras", tiers("camera-tier-%02d-v10"), True),
        ("Camera Stands", tiers("camera-stand-%02d-v1"), True)]),
    ("02 Kitchen Appliances", "Kitchen Appliances", [
        ("Ovens", tiers("oven-tier-%02d-v1"), True),
        ("Fridges", tiers("fridge-tier-%02d-v1"), True)]),
    ("03 Kitchen Units", "Kitchen Units", [
        ("Counters", tiers("counter-tier-%02d-v1"), True),
        ("Islands", tiers("island-tier-%02d-v1"), True)]),
    ("04 Food", "Food", [
        ("Fruit and Vegetables", ["food-%s-v1" % f for f in FOODS], False)]),
    ("05 Baking", "Baking", [
        ("Baking Ingredients", ["baking-ingredients-v1"], False),
        ("Baked Goods", ["baking-goods-v1"], False)]),
    ("06 Real or Cake", "Real or Cake", [
        ("Real-or-Cake Props", ["cake-%s-v1" % c for c in CAKES], False)]),
    ("07 Kitchenware", "Kitchenware", [
        ("Kitchen Tools and Cookware", ["kitchenware-tools-v1"], False),
        ("Tableware, Storage and Small Appliances", ["kitchenware-table-v1"], False)]),
    ("08 Furniture and Decorations", "Furniture and Decorations", [
        ("Recording Room", ["room-recording-floor-v1", "room-recording-wall-v1"], False),
        ("Vlog Room", ["room-vlog-floor-v1", "room-vlog-wall-v1"], False),
        ("Room Extras", ["room-extras-v1"], False)]),
    ("09 Architecture", "Architecture", [
        ("House Openings Kit", ["house-openings-v1"], False),
        ("House Porch Kit", ["house-porch-v1"], False)]),
    ("90 Awaiting Verdict (not approved)", "Awaiting Verdict (not approved)", [
        ("Gaming Chairs (awaiting verdict)", ["gaming-chair-v3", "gaming-chair-v4"], False)]),
]
AWAITING = {"gaming-chair-v3", "gaming-chair-v4"}

SOURCES = [("cameras-source.blend", "Cameras (source parts)", "camera-tier-%02d-v10"),
           ("pcs-source.blend", "PCs (source parts)", "pc-tier-%02d-v3"),
           ("desks-source.blend", "Desks (source parts)", "desk-tier-%02d-v3")]

LOG = []
def log(*a):
    s = " ".join(str(x) for x in a)
    LOG.append(s)
    print("[master]", s, flush=True)

# ---------------------------------------------------------------- metadata
catalogue = {a["slug"]: a for a in json.load(open(CATALOGUE))["assets"]}
studio = {}
for f in ("pc-tiers-v3-studio.json", "desk-tiers-v3-studio.json"):
    studio.update(json.load(open(os.path.join(GEN, f))))
# Hand settings recorded in the reviews, for the assets with no props manifest.
EXTRA_NEON = {"CAM09v10_Neon": [165, 245, 35]}   # camera-tiers-v10/review.md, "To set by hand"
CHAIR_IDS = {  # gaming-chair-v3/v4 review.md (model and texture uploads)
    "gaming-chair-v3": {"roblox_model": "72335849009367", "roblox_texture": "131204372416402"},
    "gaming-chair-v4": {"roblox_model": "93359875598181", "roblox_texture": "123629058614940"},
}

def glb_path(slug):
    if slug in AWAITING:
        return os.path.join(READY, slug, slug + ".glb")
    return os.path.join(GEN, slug, slug + ".glb")

def load_meta(slug):
    """Return dict(info, meshes{name: entry}, manifest_source)."""
    p = os.path.join(GEN, slug, slug + ".props.json")
    if os.path.exists(p) and slug not in AWAITING:
        d = json.load(open(p))
        return {"info": d.get("info", {}), "meshes": {m["name"]: dict(m) for m in d["meshes"]},
                "order": [m["name"] for m in d["meshes"]],
                "manifest": os.path.relpath(p, ROOT), "derived": False}
    # Painted equipment and gaming chairs: roblox-ready manifest + recorded Roblox settings.
    mp = os.path.join(READY, slug, slug + ".manifest.json")
    d = json.load(open(mp))
    st = studio.get(slug, {})
    meshes = {}
    for m in d["meshes"]:
        n = m["name"]
        e = {"name": n, "triangles": m.get("triangles")}
        s = st.get(n, {})
        if s.get("Material") == "Neon" or n in EXTRA_NEON:
            e["role"] = "neon"
            e["colour"] = s.get("Color") or EXTRA_NEON[n]
        elif n.endswith("_Light") and slug in AWAITING:
            e["role"] = "neon"
            e["note"] = ("lit through an emissive mask on the colour texture in Roblox "
                         "(SurfaceAppearance EmissiveMaskContent, strength 1.5); the mask is not in this file")
        elif "Glass" in n:
            e["role"] = "glass"
            if "Transparency" in s:
                e["transparency"] = s["Transparency"]
        else:
            e["role"] = "main"
            if n.endswith("_Gear"):
                e["note"] = "the equipment on the desk, on its own texture"
            elif slug == "gaming-chair-v4" and n != "CHAIRv4":
                e["note"] = "split from the chair only to keep each mesh under Roblox's 20,000-triangle limit"
        meshes[n] = e
    num = re.search(r"-(\d\d)-v", slug)
    tier = int(num.group(1)) if num else None
    if slug.startswith("pc-"):
        name, cat = "PC %02d %s" % (tier, PC_NAMES[tier - 1]), "pc"
    elif slug.startswith("desk-"):
        name, cat = "Desk %02d %s" % (tier, DESK_NAMES[tier - 1]), "desk"
    elif slug.startswith("camera-tier"):
        name, cat = "Camera %02d %s" % (tier, CAM_NAMES[tier - 1]), "camera"
    else:
        name, cat = "Gaming chair %s" % slug[-2:], "gaming chair"
    notes = ("Painted hero asset: one texture per mesh family. There is no props manifest for it; "
             "mesh roles are read from the mesh names, neon colours and glass transparency from the "
             "settings recorded when it was installed in Roblox.")
    if slug in AWAITING:
        notes = ("AWAITING THE USER'S VERDICT, NOT APPROVED. " + notes)
    info = {"tier": tier, "name": name, "category": cat, "notes": notes}
    return {"info": info, "meshes": meshes, "order": [m["name"] for m in d["meshes"]],
            "manifest": os.path.relpath(mp, ROOT), "derived": True}

# ---------------------------------------------------------------- helpers
def srgb_to_lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def bsdf_of(mat):
    return next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")

def image_node_of(mat):
    return next((n for n in mat.node_tree.nodes if n.type == "TEX_IMAGE"), None)

_mat_cache = {}
def glass_material(base, transparency):
    key = (base.name, "glass", round(transparency, 3))
    if key in _mat_cache:
        return _mat_cache[key]
    m = base.copy()  # shares the same image datablock
    m.name = "%s_Glass_T%02d" % (base.name, round(transparency * 100))
    b = bsdf_of(m)
    b.inputs["Alpha"].default_value = 1.0 - transparency
    for attr, val in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
        try:
            setattr(m, attr, val)
        except Exception:
            pass
    try:
        m.use_transparency_overlap = True
    except Exception:
        pass
    m.diffuse_color[3] = 1.0 - transparency
    m["roblox_transparency"] = transparency
    _mat_cache[key] = m
    return m

def neon_material(base, colour):
    key = (base.name, "neon", tuple(colour) if colour else None)
    if key in _mat_cache:
        return _mat_cache[key]
    m = base.copy()
    b = bsdf_of(m)
    if colour:
        m.name = "%s_Neon_%02X%02X%02X" % (base.name, *colour)
        lin = [srgb_to_lin(c) for c in colour]
        b.inputs["Emission Color"].default_value = (*lin, 1.0)
        b.inputs["Emission Strength"].default_value = 3.0
        m.diffuse_color = (*lin, 1.0)
        m["roblox_neon_colour"] = list(colour)
    else:
        m.name = "%s_Light" % base.name
        img = image_node_of(m)
        if img:
            m.node_tree.links.new(img.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = 1.5
    _mat_cache[key] = m
    return m

def mesh_bounds(objs):
    lo = np.full(3, np.inf); hi = np.full(3, -np.inf)
    for o in objs:
        n = len(o.data.vertices)
        if not n:
            continue
        co = np.empty(n * 3, dtype=np.float64)
        o.data.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        mw = np.array(o.matrix_world)
        co = co @ mw[:3, :3].T + mw[:3, 3]
        lo = np.minimum(lo, co.min(0)); hi = np.maximum(hi, co.max(0))
    return lo, hi

def set_origin(obj, origin_asset, parent_local):
    """Move obj's origin to origin_asset (asset coords) without moving its vertices.
    obj is currently at identity in asset coordinates. parent_local is the parent's
    position in asset coordinates."""
    o = Vector(origin_asset)
    if o.length > 0:
        obj.data.transform(Matrix.Translation(-o))
        obj.data.update()
    obj.location = o - Vector(parent_local)

def new_empty(name, coll, display="PLAIN_AXES", size=0.5):
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = display
    e.empty_display_size = size
    coll.objects.link(e)
    return e

def set_list_prop(idb, key, val):
    if val is None:
        return
    idb[key] = [float(x) for x in val]

# ---------------------------------------------------------------- scene
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = "JamNova Master Asset Library"
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 1.0
root = scene.collection

def new_coll(name, parent):
    c = bpy.data.collections.new(name)
    parent.children.link(c)
    return c

def layer_coll(coll, lc=None):
    lc = lc or bpy.context.view_layer.layer_collection
    if lc.collection == coll:
        return lc
    for ch in lc.children:
        r = layer_coll(coll, ch)
        if r:
            return r
    return None

assets = {}          # slug -> dict
mismatches = []

for top, cat_label, families in PLAN:
    tc = new_coll(top, root)
    for family, slugs, tiered in families:
        fc = new_coll(family, tc)
        for slug in slugs:
            meta = load_meta(slug)
            info = meta["info"]
            if tiered:
                tier = info.get("tier") or int(re.search(r"-(\d\d)-", slug).group(1))
                cname = "%s / Tier %02d - %s" % (family, tier, info.get("name", slug))
                coll = new_coll(cname, fc)
            else:
                coll = fc
            bpy.context.view_layer.active_layer_collection = layer_coll(coll)
            before = set(bpy.data.objects)
            path = glb_path(slug)
            bpy.ops.import_scene.gltf(filepath=path)
            new = [o for o in bpy.data.objects if o not in before]
            nonmesh = [o for o in new if o.type != "MESH"]
            assert not nonmesh, (slug, [o.name for o in nonmesh])
            for o in new:
                assert o.parent is None and o.matrix_world == Matrix.Identity(4), (slug, o.name)
            # names -> manifest entries
            objs = {}
            for o in new:
                clean = re.sub(r"\.\d{3}$", "", o.name)
                o["export_name"] = clean
                objs[clean] = o
            # The roblox-ready copy names a lone mesh after the slug; the generated GLB keeps
            # the house name (PC01v3, CAM01v10). Same mesh: map it.
            if slug in meta["meshes"] and slug not in objs:
                extra = [n for n in objs if n not in meta["meshes"]]
                if len(extra) == 1:
                    e = meta["meshes"].pop(slug)
                    e["name"] = extra[0]
                    e["roblox_ready_name"] = slug
                    meta["meshes"][extra[0]] = e
                    log("name", slug, "-> GLB node", extra[0])
            if set(objs) != set(meta["meshes"]):
                mismatches.append((slug, sorted(set(meta["meshes"]) - set(objs)),
                                   sorted(set(objs) - set(meta["meshes"]))))
            # free the slug's own name for the Empty
            for clean, o in objs.items():
                if clean == slug:
                    m = re.match(r"(pc|camera)-tier-(\d\d)-(v\d+)", slug)
                    o.name = ("PC%s%s" if m.group(1) == "pc" else "CAM%s%s") % (m.group(2), m.group(3))
                    o.data.name = o.name
                else:
                    o.name = clean
            lo, hi = mesh_bounds(new)
            bounds = {n: mesh_bounds([o]) for n, o in objs.items()}
            assets[slug] = dict(meta=meta, objs=objs, coll=coll, top=top, cat=cat_label, bounds=bounds,
                                family=family, lo=lo, hi=hi, glb=os.path.relpath(path, ROOT))
            log("imported", slug, len(new), "meshes")

# ---------------------------------------------------------------- hierarchy, origins, props, materials
for slug, A in assets.items():
    meta, objs, coll = A["meta"], A["objs"], A["coll"]
    info = meta["info"]
    se = new_empty(slug, coll, "PLAIN_AXES", 1.0)
    A["empty"] = se
    se["slug"] = slug
    se["tier"] = info.get("tier") if info.get("tier") is not None else 0
    se["name"] = info.get("name", slug)
    se["category"] = A["cat"]
    se["family"] = A["family"]
    se["notes"] = info.get("notes", "")
    if info.get("category"):
        se["manifest_category"] = info["category"]
    for k in ("slot", "desk"):
        if info.get(k):
            se[k] = str(info[k])
    if info.get("cut"):
        se["cut"] = json.dumps(info["cut"])
    se["approved"] = slug not in AWAITING
    se["source_glb"] = A["glb"]
    se["manifest"] = meta["manifest"]
    if slug in CHAIR_IDS:
        for k, v in CHAIR_IDS[slug].items():
            se[k] = v
    cat_meshes = {m["name"]: m for m in catalogue.get(slug, {}).get("meshes", [])}

    entries = meta["meshes"]
    modules = {}  # module key -> (empty, place)
    prefix_of = {}
    for n, e in entries.items():
        if e["role"] == "module":
            key = n.split("_", 1)[1]
            place = e.get("place", [0, 0, 0])
            me = new_empty("%s_%s" % (slug, key), coll, "ARROWS", 0.4)
            me.parent = se
            me.location = Vector(place)
            me["slug"] = slug
            me["module"] = key
            me["place"] = [float(x) for x in place]
            modules[key] = (me, Vector(place))
    # the module each non-module part belongs to
    def owner(n, e):
        if e["role"] == "module":
            return n.split("_", 1)[1]
        if e.get("of") in modules:
            return e["of"]
        if e.get("of") == "Main":       # a set's own glow: it stays with the main mesh
            return None
        if modules and e["role"] in ("neon", "glass", "moving"):
            lo, hi = A["bounds"][n]
            hits = []
            for mk, (me_, pl) in modules.items():
                mname = next(x for x in entries if entries[x]["role"] == "module" and x.split("_", 1)[1] == mk)
                mlo, mhi = A["bounds"][mname]
                if all(mlo[i] - 0.05 <= lo[i] and hi[i] <= mhi[i] + 0.05 for i in range(3)):
                    hits.append(mk)
            if len(hits) == 1:
                e["of_inferred"] = hits[0]
                return hits[0]
        return None

    for n, o in objs.items():
        e = entries.get(n, {"role": "main"})
        role = e["role"]
        mk = owner(n, e)
        if mk:
            parent, pl = modules[mk]
        else:
            parent, pl = se, Vector((0, 0, 0))
        # origin
        if role == "moving" and e.get("hinge"):
            origin = Vector(e["hinge"])
        elif mk:
            origin = pl          # module meshes, and the parts that belong to a module
        else:
            origin = Vector((0, 0, 0))
        o.parent = parent
        o.matrix_parent_inverse = Matrix.Identity(4)
        set_origin(o, origin, pl)
        # properties
        o["role"] = role
        o["slug"] = slug
        if mk:
            o["module"] = mk
        if e.get("of"):
            o["of"] = e["of"]
        if e.get("of_inferred"):
            o["of_inferred"] = e["of_inferred"]
        if role == "module":
            set_list_prop(o, "place", e.get("place"))
        if role == "moving":
            set_list_prop(o, "hinge", e.get("hinge"))
            set_list_prop(o, "axis", e.get("axis"))
            set_list_prop(o, "range", e.get("range"))
            set_list_prop(o, "shift", e.get("shift"))
        if "transparency" in e:
            o["transparency"] = float(e["transparency"])
        if e.get("colour"):
            o["colour"] = [int(c) for c in e["colour"]]
        if e.get("note"):
            o["note"] = e["note"]
        if e.get("roblox_ready_name"):
            o["roblox_ready_name"] = e["roblox_ready_name"]
        if e.get("triangles") is not None:
            o["triangles"] = int(e["triangles"])
        rb = cat_meshes.get(n, {}).get("roblox")
        if rb:
            if rb.get("mesh"):
                o["roblox_mesh_id"] = str(rb["mesh"])
            if rb.get("texture"):
                o["roblox_texture_id"] = str(rb["texture"])
        # materials
        if "transparency" in e or role == "glass":
            t = float(e.get("transparency", 0.5))
            if "transparency" not in e:
                o["transparency_assumed"] = t
            for i, m in enumerate(o.data.materials):
                if m and bsdf_of(m).inputs["Alpha"].default_value >= 0.999:
                    o.data.materials[i] = glass_material(m, t)
        elif role == "neon":
            for i, m in enumerate(o.data.materials):
                if m:
                    o.data.materials[i] = neon_material(m, e.get("colour"))
        if role == "glass" or "transparency" in e:
            o.visible_shadow = False

# ---------------------------------------------------------------- layout
GAP_MIN = 3.0
BAND_GAP = 12.0
y = 0.0
label_coll = new_coll("99 Labels (viewport only)", root)
LABEL_X = -6.0
grid_max_x = 0.0

def add_label(text, x, y, size):
    cu = bpy.data.curves.new("Label " + text, "FONT")
    cu.body = text
    cu.size = size
    cu.align_x = "RIGHT"
    ob = bpy.data.objects.new("LABEL " + text, cu)
    ob.location = (x, y, 0)
    ob.hide_render = False
    label_coll.objects.link(ob)
    return ob

for top, cat_label, families in PLAN:
    add_label(top, LABEL_X - 4, y + 2, 6.0)
    y += 10.0
    for family, slugs, tiered in families:
        widths = [assets[s]["hi"][0] - assets[s]["lo"][0] for s in slugs]
        depths = [assets[s]["hi"][1] - assets[s]["lo"][1] for s in slugs]
        wmax = max(widths); dmax = max(depths)
        pitch = wmax + max(GAP_MIN, 0.15 * wmax)
        row_y0 = y
        for i, s in enumerate(slugs):
            A = assets[s]
            cx = i * pitch + pitch / 2.0
            ox = cx - (A["lo"][0] + A["hi"][0]) / 2.0
            oy = row_y0 - A["lo"][1]           # front edge of every asset on the row line
            A["empty"].location = (ox, oy, 0.0)
            grid_max_x = max(grid_max_x, i * pitch + pitch)
        add_label(family, LABEL_X, row_y0 + min(dmax, 6) / 2.0, 2.0 if dmax < 20 else 3.0)
        y = row_y0 + dmax + max(GAP_MIN + 2.0, 0.25 * dmax)
    y += BAND_GAP
log("grid extent x 0..%.1f, y 0..%.1f" % (grid_max_x, y))

# ---------------------------------------------------------------- editable sources
src_top = new_coll("95 Editable Sources", root)
sources_note = []
sy = -40.0
for fname, cname, slugfmt in SOURCES:
    path = os.path.join(BLEND, fname)
    fam = new_coll(cname, src_top)
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.collections = list(src.collections)
    loaded = [c for c in dst.collections if c is not None]
    # only top-level tier collections ("... parts")
    tier_colls = [c for c in loaded if c.name.endswith(" parts")]
    tier_colls.sort(key=lambda c: c.name)
    # measure, then offset each tier in a row in front of the grid (-Y)
    widths = []
    for c in tier_colls:
        meshes = [o for o in c.all_objects if o.type == "MESH"]
        junk = [o for o in c.all_objects if o.type != "MESH"]
        for j in junk:
            bpy.data.objects.remove(j)
        widths.append(mesh_bounds(meshes))
    wmax = max(hi[0] - lo[0] for lo, hi in widths)
    dmax = max(hi[1] - lo[1] for lo, hi in widths)
    pitch = wmax + max(GAP_MIN, 0.15 * wmax)
    for i, c in enumerate(tier_colls):
        fam.children.link(c)
        m = re.search(r"(\d\d)", c.name)
        slug = slugfmt % int(m.group(1))
        pe = new_empty("%s (source parts)" % slug, c, "PLAIN_AXES", 0.8)
        pe["slug"] = slug
        pe["source_file"] = os.path.relpath(path, ROOT)
        pe["notes"] = ("Part-level editable source on the shared gradient atlas. The Roblox-ready "
                       "mesh is the painted, joined version under the same slug in 01 Equipment.")
        for o in list(c.objects):
            if o.type == "MESH" and o.parent is None:
                mw = o.matrix_world.copy()
                o.parent = pe
                o.matrix_parent_inverse = Matrix.Identity(4)
                o.matrix_basis = mw
        lo, hi = widths[i]
        pe.location = (i * pitch + pitch / 2.0 - (lo[0] + hi[0]) / 2.0, sy - hi[1], 0.0)
    add_label(cname, LABEL_X, sy - dmax / 2.0, 2.0)
    sources_note.append("%s: %d tier collections, %d meshes" %
                        (cname, len(tier_colls), sum(len([o for o in c.all_objects if o.type == "MESH"]) for c in tier_colls)))
    sy -= dmax + 10.0
add_label("95 Editable Sources (excluded from the view layer)", LABEL_X - 4, -30.0, 4.0)
lc = layer_coll(src_top)
lc.exclude = True
for lib in list(bpy.data.libraries):
    bpy.data.libraries.remove(lib)
log(*sources_note)

# ---------------------------------------------------------------- README
README = """JamNova Master Asset Library
============================

Every finished production asset of the JamNova Roblox game, in one file. Nothing here is
linked: all meshes, materials and textures are inside this .blend.

UNITS AND AXES
  1 Blender unit = 1 Roblox stud. Z is up. Each asset's front faces -Y (towards you when you
  look from the Front view). In Roblox, +Y here becomes -Z.

COLLECTIONS (Outliner)
  01 Equipment ............ PCs, Desks, Chairs, Cameras, Camera Stands (10 tiers each); Desks,
                            Split: the same ten desks with the furniture and every desk-top
                            item a separate module (C85)
  02 Kitchen Appliances ... Ovens, Fridges (10 tiers each)
  03 Kitchen Units ........ Counters (each a set of six modules), Islands (10 tiers each)
  04 Food ................. ten choppable foods: a whole mesh plus five cut pieces (P1-P5)
  05 Baking ............... ingredients and baked goods: sets of modules
  06 Real or Cake ......... ten props: a whole mesh plus two cut halves (P1, P2)
  07 Kitchenware .......... tools and cookware; tableware, storage and small appliances
  08 Furniture and Decorations ... recording room, vlog room, room extras (sets of modules)
  09 Architecture ......... house openings kit and porch kit (sets of modules)
  90 Awaiting Verdict (not approved) ... gaming chairs v3 and v4. NOT approved: do not
                            treat them as part of the library until the user decides.
  95 Editable Sources ..... the part-level build scenes of the Cameras, PCs and Desks. It is
                            EXCLUDED from the view layer so the file opens light: tick the
                            checkbox beside it in the Outliner to bring it in. It sits in front
                            of the main grid (negative Y).
  99 Labels ............... text labels on the ground, for finding your way only.
  Tiered families have one subcollection per tier, e.g. "Counters / Tier 01 - ...".

THE LAYOUT
  Categories run in bands from front to back; within a family the tiers run left to right,
  tier 1 on the left. The sets keep their modules where they were authored, side by side.

EMPTIES AND HIERARCHY
  Every asset has one parent Empty named by its slug (e.g. "oven-tier-03-v1"), placed at the
  asset's origin, which is its placement point in Roblox (usually the middle of its footprint
  on the floor). Everything in the asset is a child of it.
  Sets of modules (counters, rooms, baking, kitchenware, house kits) also have one Empty per
  module, named "<slug>_<Module>" (e.g. "counter-tier-01-v1_Sink"), at the module's placement
  point. Under it are the module's mesh and the moving, glass and neon parts that belong to it.
  Never join meshes: each mesh is a separate MeshPart in Roblox.

OBJECT ORIGINS (pivots)
  - a moving part with a hinge (doors, leaves, a turntable): the hinge point;
  - a module mesh, and the parts that belong to a module: the module's placement point;
  - anything else: the asset origin.
  Only the origin was moved; no vertex was moved from where the export put it.

ROLES (custom property "role" on every mesh; see Object Properties > Custom Properties)
  main    the body of the asset (or a part of it on its own texture, e.g. a desk's _Gear)
  module  one interchangeable piece of a set; property "place" = its placement point
  moving  moves in the game: "hinge" (point), "axis", "range" (degrees) for doors; "shift"
          for cut food pieces, which sit in place and together complete the whole mesh
  glass   see-through; "transparency" is the Roblox Transparency (0 opaque, 1 invisible).
          It has its own copy of the asset material with alpha blending.
  neon    glows in Roblox (Material Neon); "colour" is the Roblox colour (0-255). It has its
          own copy of the asset material with an emission in that colour.
  Other properties: "export_name" (the mesh's name in the exported GLB), "roblox_mesh_id" and
  "roblox_texture_id" (where the asset has been uploaded), "triangles", "note".
  On each slug Empty: slug, tier, name, category, family, notes, approved, source_glb.

TEXTURES
  Each asset has one painted texture (desks have two: the desk and the equipment), shared by
  all its meshes. All images are packed into this file.

EXPORTING ONE ASSET
  1. In the Outliner, right-click the asset's slug Empty > Select Hierarchy (or a module
     Empty, for one module).
  2. File > Export > glTF 2.0 (.glb) or FBX, and tick "Selected Objects" (glTF: Include >
     Limit to > Selected Objects).
  3. Keep the scale at 1.0: units are studs. For glTF keep "+Y Up" on.
  The parent Empty exports as an empty node; Roblox ignores it. Moving the slug Empty moves
  the whole asset; the asset's own origin is the Empty's position.

EDITABLE SOURCES
  Only the Cameras, PCs and Desks have part-level sources here. They use the plain gradient
  atlas, not the painted texture: the painted, Roblox-ready meshes are made from them by
  joining, unwrapping and painting. Every other asset is here only as its Roblox-ready
  export; its build script lives in the project's pipeline/blender/builds/.
"""
txt = bpy.data.texts.new("README")
txt.write(README)

# ---------------------------------------------------------------- viewport niceties
for scr in bpy.data.screens:
    for area in scr.areas:
        if area.type == "VIEW_3D":
            for sp in area.spaces:
                if sp.type == "VIEW_3D":
                    sp.clip_end = 5000.0
                    try:
                        sp.region_3d.view_location = (grid_max_x / 2.0, y / 2.0, 0.0)
                        sp.region_3d.view_distance = max(grid_max_x, y) * 1.1
                    except Exception as ex:
                        log("view framing skipped", ex)
                    sp.shading.color_type = "TEXTURE"
        if area.type == "TEXT_EDITOR":
            for sp in area.spaces:
                if sp.type == "TEXT_EDITOR":
                    sp.text = txt

# ---------------------------------------------------------------- finish
for _ in range(3):
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
for img in list(bpy.data.images):
    if img.users == 0 or img.name in ("Render Result", "Viewer Node"):
        bpy.data.images.remove(img)
bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection
# The split desks carry the same textures as the desks they were split from: one copy of each.
for im in list(bpy.data.images):
    m = re.match(r"(.+)\.\d{3}$", im.name)
    base = bpy.data.images.get(m.group(1)) if m else None
    if base and tuple(base.size) == tuple(im.size) and base.pixels[:4096] == im.pixels[:4096]:
        im.user_remap(base)
        bpy.data.images.remove(im)
        log("texture shared", base.name)
bpy.ops.file.pack_all()
assert len(bpy.data.libraries) == 0, list(bpy.data.libraries)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True, relative_remap=False)
log("saved", OUT, os.path.getsize(OUT))
log("mismatches", mismatches)
json.dump({"log": LOG, "mismatches": mismatches,
           "inferred": {s: {n: e["of_inferred"] for n, e in A["meta"]["meshes"].items() if e.get("of_inferred")}
                        for s, A in assets.items()}},
          open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_log.json"), "w"), indent=1)
