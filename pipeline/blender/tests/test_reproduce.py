"""The approved assets still build, and build the same.

Every approved build script is run with the toolkit as it stands, and each asset it makes is
exported the way the script itself exports it (to a temporary folder) and compared, point for
point, with the export stored when the asset was approved:

    <checkout>/assets/generated/blender/<slug>/<slug>.glb

Those stored exports are git-ignored: they exist only where the assets were built. They are
looked for in this checkout, then in the repository's main checkout (a worktree has none of its
own), or in the folder named by JAMNOVA_STORED. Nothing is written there. An asset with no
stored export is reported as not compared, and the test fails if nothing could be compared at
all: a run that compared nothing has proved nothing.

The builds also read atlas images from assets/textures/, which is git-ignored in the same way.
Atlas folders missing from this checkout are copied in from the one that holds the exports.

One known difference is allowed, and only that one: see NORMALS_PREDATE_THE_KIT.
"""
import importlib
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import harness

BLENDER_DIR = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(BLENDER_DIR))
sys.path.insert(0, os.path.join(BLENDER_DIR, "builds"))

T = harness.Run("reproduce")

# module, how it builds everything, how its assets are exported ("SLUG": the one asset named by
# the module's SLUG; "export_all": the module's own export_all()). Order follows their imports.
APPROVED = [
    ("gaming_pc_hs_v2", "build", "SLUG"),
    ("gaming_pc_hs_v3", "build", "SLUG"),
    ("pc_tiers_v2", "build_all", "export_all"),
    ("camera_tiers_v3", "build_all", "export_all"),
    ("desk_setup_v4", "build_all", "export_all"),
    ("desk_tiers_v2", "build_all", "export_all"),
    ("desk_set", "build_all", "export_all"),
]


# Nine assets of the first desk set were exported on 5 December 2026 at 02:10. The kit's shading
# normals were changed later that night (the chair, exported at 03:35, is identical to its
# stored export), and those nine were not exported again. Rebuilt with the kit of any date
# since, they have exactly the stored points, triangles and UVs, and normals that differ by up
# to 0.3 in a component. Found on 7 December 2026, and shown to be the same with the kit as
# committed before this test existed. The stored exports are the approved ones and stay as they
# are; for these nine the test holds points and UVs to the stored export, not normals.
NORMALS_PREDATE_THE_KIT = {"gaming-desk", "gaming-pc", "monitor", "keyboard", "mouse", "headset", "wall-shelf",
                           "desk-lamp", "speaker"}


def stored_root():
    """The checkout that holds the stored exports."""
    named = os.environ.get("JAMNOVA_STORED")
    candidates = [named] if named else [ROOT]
    if not named:
        listing = subprocess.run(["git", "-C", ROOT, "worktree", "list", "--porcelain"], capture_output=True, text=True).stdout
        candidates += [line[9:] for line in listing.splitlines() if line.startswith("worktree ")]
    for folder in candidates:
        if folder and os.path.isdir(os.path.join(folder, "assets", "generated", "blender")):
            return folder
    return None


def borrow_atlases(store):
    """Copy atlas folders this checkout lacks from the checkout that holds the stored exports."""
    if not store or os.path.samefile(store, ROOT):
        return []
    source, here = os.path.join(store, "assets", "textures"), os.path.join(ROOT, "assets", "textures")
    copied = []
    if os.path.isdir(source):
        os.makedirs(here, exist_ok=True)
        for name in sorted(os.listdir(source)):
            if os.path.isdir(os.path.join(source, name)) and not os.path.exists(os.path.join(here, name)):
                shutil.copytree(os.path.join(source, name), os.path.join(here, name))
                copied.append(name)
    return copied


def read_glb(path):
    """Every mesh object in a GLB: its points, normals, UVs, triangle count and placement."""
    data = open(path, "rb").read()
    length = struct.unpack_from("<I", data, 8)[0]
    offset, chunks = 12, {}
    while offset < length:
        size, kind = struct.unpack_from("<I4s", data, offset)
        chunks[kind] = data[offset + 8: offset + 8 + size]
        offset += 8 + size
    gltf, blob = json.loads(chunks[b"JSON"]), chunks[b"BIN\x00"]
    kinds = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
    widths = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}

    def accessor(index):
        a = gltf["accessors"][index]
        view = gltf["bufferViews"][a["bufferView"]]
        kind, width = np.dtype(kinds[a["componentType"]]), widths[a["type"]]
        assert view.get("byteStride") in (None, kind.itemsize * width), "interleaved data is not expected from Blender"
        start = view.get("byteOffset", 0) + a.get("byteOffset", 0)
        return np.frombuffer(blob, dtype=kind, count=a["count"] * width, offset=start).reshape(a["count"], width)

    out = {}
    for node in gltf.get("nodes", []):
        if "mesh" not in node:
            continue
        parts = gltf["meshes"][node["mesh"]]["primitives"]
        rows = []
        for part in parts:
            attributes = part["attributes"]
            position = accessor(attributes["POSITION"])
            normal = accessor(attributes["NORMAL"]) if "NORMAL" in attributes else np.zeros_like(position)
            uv = accessor(attributes["TEXCOORD_0"]) if "TEXCOORD_0" in attributes else np.zeros((len(position), 2), np.float32)
            rows.append(np.hstack([position, normal, uv]).astype(np.float64))
        placement = [node.get(key) for key in ("translation", "rotation", "scale")]
        out[node["name"]] = {"rows": np.vstack(rows), "parts": len(parts),
                             "triangles": sum(len(accessor(part["indices"])) // 3 for part in parts), "placement": placement}
    return out


_MIX = np.random.default_rng(7).uniform(-1.0, 1.0, (8, 16))      # fixed blends of the eight columns


def compare(built, stored, tolerance=1e-4, normals=True):
    """None if two exports hold the same objects with the same geometry, else what differs.
    `normals=False` leaves the normals out of the comparison.

    The order of points in a mesh is not the same from one run to the next (the builds walk
    sets), so rows are not compared one by one. Each column is sorted and compared, and so are
    sixteen fixed blends of the columns: two meshes that agree in all of those hold the same
    points with the same normals and UVs, in whatever order."""
    if sorted(built) != sorted(stored):
        return f"different objects: only built {sorted(set(built) - set(stored))[:4]}, only stored {sorted(set(stored) - set(built))[:4]}"
    for name in built:
        a, b = built[name], stored[name]
        if (a["triangles"], a["parts"], a["rows"].shape) != (b["triangles"], b["parts"], b["rows"].shape):
            return (f"{name}: {a['triangles']} triangles and {len(a['rows'])} points built, "
                    f"{b['triangles']} and {len(b['rows'])} stored")
        pa, pb = [[v for part in o["placement"] for v in (part or [])] for o in (a, b)]
        if len(pa) != len(pb) or any(abs(x - y) > tolerance for x, y in zip(pa, pb)):
            return f"{name}: placed differently"
        ra, rb = a["rows"], b["rows"]
        if not len(ra):
            continue
        if not normals:
            ra, rb = ra.copy(), rb.copy()
            ra[:, 3:6] = rb[:, 3:6] = 0.0
        gaps = np.abs(np.sort(ra, axis=0) - np.sort(rb, axis=0)).max(axis=0)
        off = [f"{what} by up to {gaps[cols].max():.4f}" for what, cols in (("points", slice(0, 3)), ("normals", slice(3, 6)), ("UVs", slice(6, 8)))
               if gaps[cols].max() > tolerance]
        if off:
            return f"{name}: differs in " + ", ".join(off)
        blend = np.abs(np.sort(ra @ _MIX, axis=0) - np.sort(rb @ _MIX, axis=0)).max()
        if blend > tolerance * 8:
            return f"{name}: the same values, differently combined (by up to {blend:.4f})"
    return None


T.section("the kit's own self-test")
import jamnova_kit as kit

kit._selftest()
T.check("kit self-test passes", True)
for stray in [c for c in bpy.data.collections if c.name.startswith("_jn_selftest")]:
    for ob in list(stray.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.collections.remove(stray)

T.section("approved assets rebuilt and compared with their stored exports")
import desk_set_common as common

store = stored_root()
scratch = tempfile.TemporaryDirectory()


def to_scratch(slug):
    return os.path.join(scratch.name, f"{slug}.glb")


print(f"[reproduce] stored exports: {os.path.join(store, 'assets', 'generated', 'blender') if store else 'none found'}")
print(f"[reproduce] atlas folders copied in from there: {borrow_atlases(store) or 'none needed'}")

compared, same, absent, different = 0, 0, [], []
for module_name, build, export in APPROVED:
    module = importlib.import_module(module_name)
    getattr(module, build)()
    # The scripts export to assets/generated/ in their own checkout. Here they export to a
    # scratch folder instead. This is set just before each export because a build script may
    # reload the shared module (desk_set does), which would put the real path back.
    common.raw_path = to_scratch
    paths = [common.export_raw(module.SLUG)] if export == "SLUG" else list(getattr(module, export)())
    outside = [p for p in paths if os.path.dirname(os.path.abspath(p)) != os.path.abspath(scratch.name)]
    if outside:
        raise RuntimeError(f"{module_name} exported outside the scratch folder: {outside}")
    slugs = [os.path.basename(p)[:-4] for p in paths]
    module_same = 0
    for slug, path in zip(slugs, paths):
        kept = os.path.join(store, "assets", "generated", "blender", slug, f"{slug}.glb") if store else None
        if not kept or not os.path.exists(kept):
            absent.append(slug)
            continue
        compared += 1
        difference = compare(read_glb(path), read_glb(kept), normals=slug not in NORMALS_PREDATE_THE_KIT)
        if difference is None:
            same += 1
            module_same += 1
        else:
            different.append(f"{slug} ({difference})")
    triangles = sum(sum(o["triangles"] for o in read_glb(p).values()) for p in paths)
    T.check(f"{module_name}: builds and exports {len(slugs)} asset(s)", len(slugs) > 0 and triangles > 0)
    print(f"[reproduce] {module_name}: {len(slugs)} assets, {triangles} triangles, {module_same} identical to stored")

T.check("there were stored exports to compare with", compared > 0, "(none found: nothing was proved; build on the machine that holds them)")
T.equal("every asset compared is identical to its stored export (nine of the first desk set: in points and UVs)", different, [])
print(f"[reproduce] compared {compared}, identical {same}, different {len(different)}, no stored export for {len(absent)}: {absent[:12]}")

T.section("the superseded fourth PC still builds")
import gaming_pc_v4

report = gaming_pc_v4.build()
made = bpy.data.collections[gaming_pc_v4.COLLECTION].objects
T.check("gaming_pc_v4 builds", len(made) > 0 and all(len(o.data.polygons) > 0 for o in made), f"({report})")

scratch.cleanup()
T.done()
