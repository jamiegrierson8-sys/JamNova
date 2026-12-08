"""The painted cameras still build, build the same, and show a game no defect (the collection of
ten: C63, C64; corrected after it was seen in Roblox, C67).

    python3 pipeline/blender/tests/run.py cameras
    JAMNOVA_CAMERAS_ONLY=9,10 python3 pipeline/blender/tests/run.py cameras        only these tiers

Slow (about a minute a camera), so it is not part of the ordinary run: it runs only when named.
Run it after a change to `jamnova_paint`, `jamnova_bake`, the kit, or anything the cameras' own
scripts import.

Every camera is made again from its scripts alone, into a temporary folder: its art script
writes its swatch atlas and pictures, `camera_tiers_v10` builds its parts, paints them down and
exports the result. Each piece is compared with what was stored when the collection was
accepted: pictures and the finished texture pixel for pixel, the export point for point
(positions, normals, UVs, objects, placement). Nothing stored is written to. Each finished
camera is then inspected (`jamnova_inspect`): no surfaces in one plane, no back faces in view, no
loose pieces, and thin texture only where its own script gave a part under half the room.

What was stored is git-ignored and exists only where the cameras were built:

    <store>/assets/textures/camera-tiers-v10/          pictures, atlases, finished textures
    <store>/assets/generated/blender/camera-tier-NN-v10/camera-tier-NN-v10.glb
    <store>/assets/textures/camera-tiers-v3/           the atlas the art scripts start from

<store> is this checkout, or the folder named by JAMNOVA_CAMERAS (a backup laid out the same
way). The art scripts need Pillow, which Blender's Python lacks: they are run with `uv`.
"""
import os
import shutil
import subprocess
import sys
import tempfile

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import harness
import jamnova_inspect as ji

BLENDER_DIR = os.path.dirname(HERE)
BUILDS = os.path.join(BLENDER_DIR, "builds")
sys.path.insert(0, BUILDS)

T = harness.Run("cameras")
ONLY = [int(v) for v in os.environ.get("JAMNOVA_CAMERAS_ONLY", "").replace(",", " ").split()] or list(range(1, 11))
TEXTURES, EXPORTS, BASE = ("assets", "textures", "camera-tiers-v10"), ("assets", "generated", "blender"), ("assets", "textures", "camera-tiers-v3")

store = next((f for f in (os.environ.get("JAMNOVA_CAMERAS"), harness.ROOT) if f and os.path.isdir(os.path.join(f, *TEXTURES))
              and os.path.isdir(os.path.join(f, *EXPORTS))), None)
print(f"[cameras] stored collection: {store or 'none found'}; tiers {ONLY}")
if not T.check("the stored collection is found (this checkout, or JAMNOVA_CAMERAS)", store is not None):
    T.done()
stored_textures = os.path.join(store, *TEXTURES)
scratch = tempfile.TemporaryDirectory()
made = os.path.join(scratch.name, "textures")
os.makedirs(made)


def pixels(path):
    image = bpy.data.images.load(path, check_existing=False)
    image.colorspace_settings.name = "Non-Color"
    w, h = image.size
    px = np.empty(w * h * 4, dtype=np.float32)
    image.pixels.foreach_get(px)
    bpy.data.images.remove(image)
    return (w, h), px


def same_picture(a, b):
    """None if two PNGs hold the same pixels, else what differs."""
    if not os.path.exists(b):
        return "not stored"
    (sa, pa), (sb, pb) = pixels(a), pixels(b)
    if sa != sb:
        return f"{sa} made, {sb} stored"
    worst = float(np.abs(pa - pb).max())
    return None if worst < 0.5 / 255 else f"differs by up to {worst * 255:.0f} of 255 in {100 * float((np.abs(pa - pb) > 0.5 / 255).mean()):.2f}% of values"


T.section("the art scripts write the same atlases and pictures")
runner = ("import os, runpy, sys\n"
          "sys.path.insert(0, sys.argv[1])\n"
          "import camera_v10_artlib as A\n"
          "A.OUT, A.BASE_ATLAS = sys.argv[2], sys.argv[3]\n"
          "for n in sys.argv[4:]:\n"
          "    runpy.run_path(os.path.join(sys.argv[1], f'camera_v10_t{int(n):02d}_art.py'), run_name='__main__')\n")
uv = shutil.which("uv") or os.path.expanduser("~/.local/bin/uv")
base_atlas = os.path.join(store, *BASE, "camera-tiers-v3-atlas.png")
T.check("the atlas the art scripts start from is stored", os.path.exists(base_atlas), f"({base_atlas})")
run = subprocess.run([uv, "run", "--no-project", "--with", "pillow", "--with", "numpy", "python", "-c", runner, BUILDS, made, base_atlas, *map(str, ONLY)],
                     capture_output=True, text=True)
T.check("the art scripts run (uv, Pillow)", run.returncode == 0, f"({run.stderr[-600:]})")
for n in ONLY:
    names = [f"camera-tier-{n:02d}-v10-atlas.png"] + sorted(os.path.join(f"t{n:02d}", f) for f in os.listdir(os.path.join(stored_textures, f"t{n:02d}")) if f.endswith(".png"))
    off = {name: why for name in names for why in [same_picture(os.path.join(made, name), os.path.join(stored_textures, name))
                                                    if os.path.exists(os.path.join(made, name)) else "not made"] if why}
    extra = sorted(set(os.listdir(os.path.join(made, f"t{n:02d}"))) - {os.path.basename(x) for x in names}) if os.path.isdir(os.path.join(made, f"t{n:02d}")) else []
    T.check(f"tier {n}: its atlas and {len(names) - 1} pictures are as stored", not off and not extra, f"({off}; made but not stored: {extra})")

T.section("each camera built, painted and exported from its scripts")
import camera_tiers_v10 as c10

c10.TEXTURES = made                                   # read the pictures just made; write the finished texture beside them
for n in ONLY:
    slug = c10.slug(n)
    c10.build(n)
    obs = c10.finish(n)
    path = c10.bake.export_glb(obs, os.path.join(scratch.name, f"{slug}.glb"), tangents=False)
    kept = os.path.join(store, *EXPORTS, slug, f"{slug}.glb")
    if not T.check(f"tier {n}: its stored export exists", os.path.exists(kept), f"({kept})"):
        continue
    T.equal(f"tier {n}: the export holds the same objects, points, normals and UVs", harness.compare(harness.read_glb(path), harness.read_glb(kept)), None)
    T.equal(f"tier {n}: the finished texture is as stored, pixel for pixel", same_picture(os.path.join(made, f"{slug}.png"), os.path.join(stored_textures, f"{slug}.png")), None)
    T.equal(f"tier {n}: one mesh" + (" and its pipe" if n == 9 else ""), sorted(o.name for o in obs), [f"CAM{n:02d}v10"] + ([f"CAM{n:02d}v10_Neon"] if n == 9 else []))
    r = ji.inspect(obs, texture=1024)
    asked = min(getattr(c10.module(n), "WEIGHTS", {}).values(), default=1.0) < 0.5
    T.equal(f"tier {n}: inspected, it shows a game no defect", [f for f in r["findings"] if not (asked and f.startswith("thin texture"))], [])
    T.check(f"tier {n}: within Roblox's 20,000 triangles a mesh", all(len(o.data.loop_triangles) <= 20000 for o in obs), f"({r['triangles']})")

scratch.cleanup()
T.done()
