"""The painted desk collection built again from its scripts, in one go (C72).

    Blender -b --factory-startup --python pipeline/blender/builds/desk_v3_collect.py
    ... desk_v3_collect.py -- 7 9             only these tiers (the collection files are then not written)
    ... desk_v3_collect.py -- --pictures      also the one-sided inspection sheet of each (slow)

For every desk: its parts are built, painted down, exported and inspected (`jamnova_inspect`), once
as it is and once without its glass (what stands behind a pane must be sound too). What it writes,
all git-ignored:

    assets/textures/desk-tiers-v3/<slug>.png, <slug>-gear.png   the finished textures (furniture, equipment)
    assets/generated/blender/<slug>/<slug>.glb            the raw export, for `jamnova prep --keep-parts`
    assets/generated/blender/desk-tiers-v3-inspect.txt      what the inspection measured
    assets/generated/blender/desk-tiers-v3-inspect/         the inspection sheets (--pictures)
    assets/generated/blender/desk-tiers-v3-studio.json      what Roblox Studio must be told: each mesh's material, colour, transparency
    assets/generated/blender/desk-tiers-v3-sheet.png        the ten side by side at one scale, from two sides
    assets/blender/desks.blend                            the ten finished, in a row, textures packed
    assets/blender/desks-source.blend                     their parts, one collection a desk

The art scripts' pictures must already be there (`desk_v3_tNN_art.py`, run with uv). It overwrites
what a previous run wrote: keep a copy of an accepted collection somewhere else first.
"""
import json
import os
import sys
import time

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import jamnova_inspect as ji         # noqa: E402
import jamnova_session as js         # noqa: E402
import desk_tiers_v3 as K            # noqa: E402

NAMES = {1: "Starter", 2: "Student", 3: "Modern Gaming", 4: "Pro Gaming", 5: "Streamer",
         6: "Creator Studio", 7: "Battlestation", 8: "Luxury", 9: "Cyber", 10: "Inferno"}
ROOT = K.common.ROOT
OUT = os.path.join(ROOT, "assets", "generated", "blender")
GAP = 2.0                             # studs between neighbours in desks.blend
SHEET = [("front left", (-0.75, -1.25, 0.75)), ("back", (0.6, 1.5, 0.6))]


def scene_of(name, collections):
    scene = bpy.data.scenes.new(name)
    for c in collections:
        for parent in [s.collection for s in bpy.data.scenes] + list(bpy.data.collections):
            if c.name in parent.children:
                parent.children.unlink(c)
        scene.collection.children.link(c)
    return scene


def write(path, scene):
    for image in {n.image for ob in scene.collection.all_objects for slot in ob.material_slots if slot.material and slot.material.node_tree
                  for n in slot.material.node_tree.nodes if n.type == "TEX_IMAGE" and n.image}:
        if not image.packed_file:
            image.pack()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.data.libraries.write(path, {scene}, compress=True)
    return path


def studio(n, obs):
    """What each of a desk's meshes is to be in Roblox Studio (see `desk_tiers_v3`)."""
    mod = K.module(n)
    neon, out = getattr(mod, "NEON", {}), {}
    for ob in obs:
        kind = ob.name[len(K.prefix(n)) + 1:]
        if kind.endswith("GlassPane"):
            out[ob.name] = {"Material": "SmoothPlastic", "Transparency": getattr(mod, "GLASS", 0.7), "CastShadow": False}
        elif kind.startswith("NeonGlow"):
            out[ob.name] = {"Material": "Neon", "Color": list(neon[kind[8:]]), "TextureID": ""}
        else:
            out[ob.name] = {"Material": "SmoothPlastic"}
    return out


def main(argv):
    pictures = "--pictures" in argv
    tiers = [int(a) for a in argv if a.isdigit()] or list(NAMES)
    lines, findings, settings, sizes = [], 0, {}, {}
    for n in tiers:
        began = time.time()
        K.build(n)
        obs = K.finish(n)
        K.export(n)
        settings[K.slug(n)] = studio(n, obs)
        pts = np.array([o.matrix_world @ Vector(c) for o in obs for c in o.bound_box])
        sizes[n] = pts.max(axis=0) - pts.min(axis=0)
        tris = ", ".join(f"{o.name} {K.triangles([o])}" for o in obs)
        for label, group in (("", obs), (" without its glass", [o for o in obs if "GlassPane" not in o.name])):
            if label and len(group) == len(obs):
                continue
            r = ji.inspect(group, texture=1024)
            meant = getattr(K.module(n), "FLOATING_BARE" if label else "FLOATING", getattr(K.module(n), "FLOATING", 0))
            loose = [f for f in r["findings"] if f.startswith("a piece touching nothing")]
            findings += len([f for f in r["findings"] if not f.startswith(("thin texture", "a piece touching nothing"))])
            findings += 0 if len(loose) == meant else len(loose)       # a desk says how many pieces it means to float (embers, what hangs on a pane)
            lines.append(ji.text(r, f"tier {n} {NAMES[n]}{label}") + (f"\n  ({meant} pieces float on purpose)" if meant else ""))
            print(lines[-1], flush=True)
            if pictures and not label:
                marks = [o["at"] for o in r["overlaps"]] + [e["at"] for e in r["exposed"]["places"][:6]]
                ji.picture(group, os.path.join(OUT, "desk-tiers-v3-inspect", f"tier-{n:02d}.png"), marks=marks)
        for ob in obs:                                   # how sharp each of the two textures is; a desk gives its hidden
            if ob.name not in (K.prefix(n), K.prefix(n) + "_Gear"):      # surfaces little on purpose, so thin places are noted, not counted
                continue
            t = ji.texels([ob], 1024)
            thin = [e for e in t["pieces"] if e["density"] < t["density"] * 0.4 and e["share"] >= 0.02]
            lines.append(f"  {ob.name}: {t['density']:.0f} texels per stud")
            lines += [f"  thin texture on {ob.name}: {e['density']:.0f} texels per unit against {t['density']:.0f}, at {e['where']}" for e in thin]
        lines.append(f"  meshes: {tris}; size {sizes[n][0]:.2f} x {sizes[n][1]:.2f} x {sizes[n][2]:.2f} studs")
        print(f"  ({time.time() - began:.0f} s)", flush=True)
    if tiers == list(NAMES):
        with open(os.path.join(OUT, "desk-tiers-v3-inspect.txt"), "w") as f:
            f.write("\n".join(lines) + "\n")
        with open(os.path.join(OUT, "desk-tiers-v3-studio.json"), "w") as f:
            json.dump(settings, f, indent=1)
        radius = max(float(np.linalg.norm(s)) for s in sizes.values()) / 2 * 0.95
        rows = [[K.shots(n, [view], 512, radius=radius, scratch=OUT)[0] for n in tiers[i:i + 5]] for view in SHEET for i in (0, 5)]
        labels = [[f"{n} {NAMES[n]}" for n in tiers[i:i + 5]] for _ in SHEET for i in (0, 5)]
        print("wrote", js._sheet(rows, labels, os.path.join(OUT, "desk-tiers-v3-sheet.png")))
        y = 0.0
        for n in tiers:                                   # in a row along +Y, each clear of the last
            obs = K.final(n)
            lo = min((o.matrix_world @ v.co).y for o in obs for v in o.data.vertices)
            hi = max((o.matrix_world @ v.co).y for o in obs for v in o.data.vertices)
            for o in obs:
                o.matrix_world = Matrix.Translation((0.0, y - lo, 0.0)) @ o.matrix_world
            y += hi - lo + GAP
            bpy.data.collections[f"JamNova_{K.slug(n)}-final"].name = f"Desk {n:02d} {NAMES[n]}"
            bpy.data.collections[f"JamNova_{K.slug(n)}"].name = f"Desk {n:02d} {NAMES[n]} parts"
        bpy.context.view_layer.update()
        done = scene_of("Desks", [bpy.data.collections[f"Desk {n:02d} {NAMES[n]}"] for n in tiers])
        parts = scene_of("Desk parts", [bpy.data.collections[f"Desk {n:02d} {NAMES[n]} parts"] for n in tiers])
        parts.view_layers[0].update()                     # a new scene has no layer tree until asked
        for child in parts.view_layers[0].layer_collection.children:
            child.exclude = not child.name.startswith("Desk 01")          # they share the origin: one shown at a time
        for scene in (done, parts):
            scene.unit_settings.system = "NONE"
        print("wrote", write(os.path.join(ROOT, "assets", "blender", "desks.blend"), done))
        print("wrote", write(os.path.join(ROOT, "assets", "blender", "desks-source.blend"), parts))
    print(f"[collect] {len(tiers)} desks, {findings} findings", flush=True)


main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
