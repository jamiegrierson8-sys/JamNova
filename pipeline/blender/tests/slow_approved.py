"""Every approved and judged painted asset still builds, and builds the same (C99).

    python3 pipeline/blender/tests/run.py approved
    JAMNOVA_APPROVED_ONLY="desk_v3_t10 chair_t10 c93_*" python3 pipeline/blender/tests/run.py approved

Slow (about 45 minutes for the 141 at JAMNOVA_JOBS=4), so it runs only when named, like `cameras`, whose
ten painted cameras it does not repeat. Together with `reproduce` (the earlier, atlas-coloured
approved assets) and `cameras` it covers every asset `art/REFERENCES.md` lists as approved or
judged. Run it after a change to anything an approved asset imports: the kit, `jamnova_paint`,
`jamnova_bake`, `jamnova_soft`, `jamnova_material`, `props_v1`, the desk, PC or camera modules
and their art libraries. A change that alters an approved asset's output is not allowed: keep
the old route or version the behaviour (CLAUDE.md).

What is covered, by name (`JAMNOVA_APPROVED_ONLY` takes these, with wildcards):

    desk_v3_t01 .. desk_v3_t10     the painted desks (C73), the lava desk among them (C90)
    pc_v3_t01 .. pc_v3_t10         the painted PCs (C71)
    every props_v1 module           the creator house (C79 milestone; the Inferno Throne,
                                    chair_t10, is the C90 benchmark), the C93 heroes (C94), the
                                    C87 candidates and the C82-C84 room studies (judged), as
                                    listed in the store's MODULES.txt

The unwrap cache is off (the default since C100). Each asset is made again from its scripts alone in a temporary root, so nothing stored is
written to: its art script draws its atlas and pictures (with uv, for Pillow), then Blender
builds its parts, paints them down and exports. Compared with the store: the finished textures
embedded in the export, pixel for pixel (a difference of one level in 255 is rounding and
passes); the export's objects, points, normals and UVs
(`harness.compare`); for props_v1 assets also the manifest, and whether the GLB is the same
byte for byte (reported; the order of points may differ between runs without any change).
The finished textures are read from the stored GLB, not from loose PNGs beside it: a later
`--fast` run can overwrite those at half size (it did for oven_t01 and stand_t02). The pictures
and atlas the art script draws are compared too, and a difference is reported, not failed: they
are working files, and one the build uses changes the export's textures. (The arch_a_fit atlas
in the store differs from what its script draws, and its export is byte for byte the same.)

KNOWN lists the differences found when the test was first run (2026-12-11), each with its
cause; only those comparisons of those assets are let through, the way `reproduce` allows the
first desk set's normals.

The stores are git-ignored copies outside the repository, found in `backups/` of any checkout
of this repository (or named by JAMNOVA_DESKS, JAMNOVA_PCS, JAMNOVA_PROPS):

    2026-12-08-painted-desks/      raw/<slug>.glb, textures/ (as approved, C73)
    2026-12-08-painted-pcs/        raw/<slug>.glb, textures/ (as approved, C71)
    2026-12-10-approved-props-store/   assets/generated/blender/<slug>/, assets/textures/<family>/,
                                   MODULES.txt (frozen on 2026-12-10 from the exports that match
                                   the creator-house checkout where the milestone was approved)
"""
import filecmp
import fnmatch
import json
import os
import shutil
import subprocess
import sys
import tempfile

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import harness  # noqa: E402

BLENDER_DIR = os.path.dirname(HERE)
BUILDS = os.path.join(BLENDER_DIR, "builds")
sys.path.insert(0, BUILDS)

T = harness.Run("approved")
ONLY = os.environ.get("JAMNOVA_APPROVED_ONLY", "").replace(",", " ").split()


def wanted(name):
    return not ONLY or any(fnmatch.fnmatch(name, p) for p in ONLY)


def backups():
    """Every checkout's backups/ folder: this one first, then the others git knows."""
    found = [os.path.join(harness.ROOT, "backups")]
    listing = subprocess.run(["git", "-C", harness.ROOT, "worktree", "list", "--porcelain"], capture_output=True, text=True).stdout
    found += [os.path.join(line[9:], "backups") for line in listing.splitlines() if line.startswith("worktree ")]
    return [f for f in found if os.path.isdir(f)]


def store(env, name):
    for folder in [os.environ.get(env)] + [os.path.join(b, name) for b in backups()]:
        if folder and os.path.isdir(folder):
            return folder
    return None


DESKS, PCS, PROPS = (store("JAMNOVA_DESKS", "2026-12-08-painted-desks"), store("JAMNOVA_PCS", "2026-12-08-painted-pcs"),
                     store("JAMNOVA_PROPS", "2026-12-10-approved-props-store"))
print(f"[approved] stores: desks {DESKS}; PCs {PCS}; props {PROPS}; only {ONLY or 'all'}", flush=True)

# ---------------------------------------------------------------- one temporary root for everything made
scratch = tempfile.TemporaryDirectory()
TMP = scratch.name
TEX = os.path.join(TMP, "assets", "textures")
os.makedirs(TEX)

import desk_set_common as common  # noqa: E402

common.ROOT = TMP      # before any build module is imported: every path they write is under TMP

# what was stored, copied in so that pictures one asset reads from another family are there; each
# asset's own pictures are removed before its art script runs, so a picture it fails to draw is missed
copies = {"desk-tiers-v3": DESKS and os.path.join(DESKS, "textures"), "pc-tiers-v3": PCS and os.path.join(PCS, "textures")}
if PROPS:
    for fam in os.listdir(os.path.join(PROPS, "assets", "textures")):
        copies[fam] = os.path.join(PROPS, "assets", "textures", fam)
for fam, src in copies.items():
    if src and os.path.isdir(src):
        shutil.copytree(src, os.path.join(TEX, fam))
base_atlas = os.path.join(harness.ROOT, "assets", "textures", "camera-tiers-v3", "camera-tiers-v3-atlas.png")
if not os.path.exists(os.path.join(TEX, "camera-tiers-v3")) and os.path.exists(base_atlas):
    os.makedirs(os.path.join(TEX, "camera-tiers-v3"))
    shutil.copy(base_atlas, os.path.join(TEX, "camera-tiers-v3"))

UV = shutil.which("uv") or os.path.expanduser("~/.local/bin/uv")
RUNNER = ("import os, runpy, sys\n"
          "sys.path.insert(0, sys.argv[1])\n"
          "import camera_v10_artlib as C\n"
          "root = sys.argv[2]\n"
          "C.ROOT = root\n"
          "C.OUT = os.path.join(root, 'assets', 'textures', 'camera-tiers-v10')\n"
          "C.BASE_ATLAS = os.path.join(root, 'assets', 'textures', 'camera-tiers-v3', 'camera-tiers-v3-atlas.png')\n"
          "for path in sys.argv[3:]:\n"
          "    runpy.run_path(path, run_name='__main__')\n")


def draw(art_script):
    """Run one art script into the temporary root. None on success, else the end of its error."""
    r = subprocess.run([UV, "run", "--no-project", "--with", "pillow", "--with", "numpy", "python", "-c", RUNNER, BUILDS, TMP,
                        os.path.join(BUILDS, art_script)], capture_output=True, text=True, cwd=BUILDS)
    return None if r.returncode == 0 else r.stderr[-800:]


def pixels(path):
    image = bpy.data.images.load(path, check_existing=False)
    image.colorspace_settings.name = "Non-Color"
    w, h = image.size
    px = np.empty(w * h * 4, dtype=np.float32)
    image.pixels.foreach_get(px)
    bpy.data.images.remove(image)
    return (w, h), px


ROUNDING = 1.5 / 255         # one level in 255 either way: rounding, not a change

KNOWN = {
    # The approved export (9 Dec, 14:39) was made from a state of counter_t01.py that was never
    # committed: the committed script builds deterministically with 4 triangles fewer (meshes 3
    # and 5), so its UVs and texture differ. The approved export is what is in Roblox.
    "counter_t01": {"export", "manifest", "textures"},
    # The stored manifest (9 Dec, 12:39) predates f503a70, which stopped writing `shift` (the pose
    # a cut piece is painted in) to manifests. The export is byte for byte the same.
    "food_apple": {"manifest"},
    # Blender's packing by true outline gives this desk's main mesh one of two UV layouts for the
    # same input, from run to run, with or without the unwrap cache (TOOLKIT, "Not yet tested").
    "desk_v3_t05": {"export", "textures"},
}


def same_picture(made, stored):
    """None if two PNGs hold the same pixels, else what differs."""
    if not os.path.exists(made):
        return "not made"
    (sa, pa), (sb, pb) = pixels(made), pixels(stored)
    if sa != sb:
        return f"{sa} made, {sb} stored"
    worst = float(np.abs(pa - pb).max())
    return None if worst < ROUNDING else f"differs by up to {worst * 255:.0f} of 255 in {100 * float((np.abs(pa - pb) > ROUNDING).mean()):.2f}% of values"


def pictures(label, stored_dir, made_dir, names):
    found = {n: same_picture(os.path.join(made_dir, n), os.path.join(stored_dir, n)) for n in names}
    stale = sorted(n for n, why in found.items() if why == "not made")
    if stale:
        print(f"[approved] {label}: stored but no longer drawn (not used, or the export would differ): {stale}", flush=True)
    off = {n: why for n, why in found.items() if why and why != "not made"}
    if off:
        print(f"[approved] {label}: drawn pictures that differ from the store (the export decides): {off}", flush=True)


def differences(made, kept, at=""):
    """Where two JSON values differ, as short paths with both values."""
    if isinstance(made, dict) and isinstance(kept, dict):
        return [d for k in sorted(set(made) | set(kept)) for d in differences(made.get(k), kept.get(k), f"{at}.{k}")]
    if isinstance(made, list) and isinstance(kept, list) and len(made) == len(kept):
        return [d for i, (m, k) in enumerate(zip(made, kept)) for d in differences(m, k, f"{at}[{i}]")]
    return [] if made == kept else [f"{at or '.'}: made {str(made)[:80]}, stored {str(kept)[:80]}"]


def embedded(glb, folder):
    """The images inside a GLB, written out as files, in the GLB's order."""
    import struct
    data = open(glb, "rb").read()
    n = struct.unpack("<I", data[12:16])[0]
    doc = json.loads(data[20:20 + n])
    binary = data[20 + n + 8:]
    os.makedirs(folder, exist_ok=True)
    out = []
    for i, image in enumerate(doc.get("images", [])):
        view = doc["bufferViews"][image["bufferView"]]
        path = os.path.join(folder, f"{i}.png")
        open(path, "wb").write(binary[view.get("byteOffset", 0):view.get("byteOffset", 0) + view["byteLength"]])
        out.append(path)
    return out


def pngs(folder, sub):
    root = os.path.join(folder, sub)
    return sorted(os.path.join(sub, f) for f in os.listdir(root) if f.endswith(".png")) if os.path.isdir(root) else []


# ---------------------------------------------------------------- what is to be made
jobs = []          # (kind, name, n or None, slug, family, stored textures, stored GLB, stored manifest or None)
for kind, stored, art_prefix, family, fmt in (("desk", DESKS, "desk_v3_t", "desk-tiers-v3", "desk-tier-{:02d}-v3"),
                                              ("PC", PCS, "pc_v3_t", "pc-tiers-v3", "pc-tier-{:02d}-v3")):
    names = [n for n in range(1, 11) if wanted(f"{art_prefix}{n:02d}")]
    if names and not T.check(f"the stored {kind}s are found (backups/, or JAMNOVA_{kind.upper()}S)", stored is not None):
        continue
    for n in names:
        slug = fmt.format(n)
        jobs.append((kind, f"{art_prefix}{n:02d}", n, slug, family, os.path.join(stored, "textures"),
                     os.path.join(stored, "raw", f"{slug}.glb"), None, f"t{n:02d}"))
if not T.check("the props store is found (backups/2026-12-10-approved-props-store, or JAMNOVA_PROPS)", PROPS is not None):
    rows = []
else:
    rows = [line.split() for line in open(os.path.join(PROPS, "MODULES.txt")) if line.strip()]
for name, slug, family, *_ in rows:
    if wanted(name):
        kept = os.path.join(PROPS, "assets", "generated", "blender", slug)
        jobs.append(("props", name, None, slug, family, os.path.join(PROPS, "assets", "textures", family),
                     os.path.join(kept, f"{slug}.glb"), os.path.join(kept, f"{slug}.props.json"), slug))
print(f"[approved] {len(jobs)} assets to make", flush=True)

# ---------------------------------------------------------------- 1. the art scripts, one after another (quick)
T.section("the art scripts draw the same atlases and pictures")
drawn = set()
for kind, name, n, slug, family, stored_tex, *_ , sub in jobs:
    made_tex = os.path.join(TEX, family)
    own = pngs(stored_tex, sub) + ([f"{slug}-atlas.png"] if os.path.exists(os.path.join(stored_tex, f"{slug}-atlas.png")) else [])
    if not os.path.exists(os.path.join(BUILDS, f"{name}_art.py")):
        drawn.add(name)
        continue
    shutil.rmtree(os.path.join(made_tex, sub), ignore_errors=True)
    for f in own:
        if os.path.exists(os.path.join(made_tex, f)):
            os.remove(os.path.join(made_tex, f))
    err = draw(f"{name}_art.py")
    if T.check(f"{name}: the art script runs", err is None, f"({err})"):
        pictures(name, stored_tex, made_tex, own)
        drawn.add(name)

# ---------------------------------------------------------------- 2. each asset built in a Blender of its own, a few at once
T.section("each asset built, painted and exported from its scripts")
WORKER = ("import os, sys\n"
          "sys.path[:0] = [sys.argv[-4], os.path.dirname(sys.argv[-4])]\n"
          "import desk_set_common as common\n"
          "common.ROOT = sys.argv[-3]\n"
          "kind, name = sys.argv[-2], sys.argv[-1]\n"
          "if kind == 'props':\n"
          "    import props_v1 as H\n"
          "    mod = H.module(name); H.build(mod); H.finish(mod); H.export(mod)\n"
          "else:\n"
          "    K = __import__('desk_tiers_v3' if kind == 'desk' else 'pc_tiers_v3')\n"
          "    n = int(name[-2:]); K.build(n); obs = K.finish(n)\n"
          "    K.bake.export_glb(obs, os.path.join(common.ROOT, 'made', K.slug(n) + '.glb'), tangents=False)\n")
worker = os.path.join(TMP, "worker.py")
open(worker, "w").write(WORKER)
os.makedirs(os.path.join(TMP, "made"), exist_ok=True)
os.makedirs(os.path.join(TMP, "logs"), exist_ok=True)
BLENDER = bpy.app.binary_path


def make(job):
    kind, name = job[0], job[1]
    with open(os.path.join(TMP, "logs", f"{name}.log"), "w") as log:
        r = subprocess.run([BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "--python", worker, "--",
                            BUILDS, TMP, kind, name], stdout=log, stderr=subprocess.STDOUT, text=True)
    return r.returncode


import concurrent.futures as cf  # noqa: E402

todo = [j for j in jobs if j[1] in drawn]
with cf.ThreadPoolExecutor(max_workers=int(os.environ.get("JAMNOVA_JOBS", 3))) as ex:
    codes = dict(zip([j[1] for j in todo], ex.map(make, todo)))

for kind, name, n, slug, family, stored_tex, kept_glb, kept_manifest, sub in todo:
    tail = open(os.path.join(TMP, "logs", f"{name}.log"), errors="replace").read()[-1200:]
    if not T.check(f"{name}: builds, paints and exports", codes[name] == 0, f"({tail})"):
        continue
    glb = (os.path.join(TMP, "assets", "generated", "blender", slug, f"{slug}.glb") if kind == "props"
           else os.path.join(TMP, "made", f"{slug}.glb"))
    if not T.check(f"{name}: its stored export exists", os.path.exists(kept_glb), f"({kept_glb})"):
        continue
    known = KNOWN.get(name, set())

    def verdict(what, label, got, want):
        if what in known:
            if got != want:
                print(f"[approved] {name}: known difference ({what}), allowed: {got}", flush=True)
            return True
        return T.equal(label, got, want)

    verdict("export", f"{name}: the export holds the same objects, points, normals and UVs",
            harness.compare(harness.read_glb(glb), harness.read_glb(kept_glb)), None)
    if kept_manifest:
        made_manifest = os.path.join(os.path.dirname(glb), f"{slug}.props.json")
        verdict("manifest", f"{name}: the manifest is as stored", differences(json.load(open(made_manifest)), json.load(open(kept_manifest))), [])
    made_img, kept_img = embedded(glb, os.path.join(TMP, "img", name, "made")), embedded(kept_glb, os.path.join(TMP, "img", name, "kept"))
    if T.equal(f"{name}: the export carries as many textures as stored", len(made_img), len(kept_img)):
        for i, (a, b) in enumerate(zip(made_img, kept_img)):
            verdict("textures", f"{name}: texture {i} of the export is as stored, pixel for pixel", same_picture(a, b), None)
    print(f"[approved] {slug}: byte-identical export: {filecmp.cmp(glb, kept_glb, shallow=False)}", flush=True)

scratch.cleanup()
T.done()
