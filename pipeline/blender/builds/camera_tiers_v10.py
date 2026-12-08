"""The cameras, tenth version (C61, C62): a ladder of ten, each built after a picture the user supplied
and finished as one painted mesh.

    1 disposable · 2 compact · 3 bridge · 4 reflex · 5 camcorder · 6 instant · 7 security
    8 steampunk · 9 radioactive · 10 futuristic                       (no stands yet)

Each camera has files of its own, because each has its own construction (C62):

    camera_v10_tNN.py       `camera()` builds the editable source with the kit, as parts coloured from
                            the camera's swatch atlas; `paint(p)` paints the finished texture on a
                            `jamnova_paint.Painter`; optional WEIGHTS (room in the texture per part)
                            and SPLIT (parts that leave the main mesh, e.g. geometry that must glow)
    camera_v10_tNN_art.py   run with `uv run`: writes the camera's swatch atlas and its pictures (lens
                            glass, display contents, marks) with `camera_v10_artlib`

This file is what they share: the frame and helpers of the approved build (imported read only), a few
shapes, and the three steps of making a camera:

    import camera_tiers_v10 as c10
    c10.build(9)       # the source parts, in collection JamNova_camera-tier-09-v10
    c10.finish(9)      # the painted article: one mesh (plus any SPLIT), one texture
    c10.export(9)      # the raw GLB for `jamnova prep`

Authored in the approved build's units and frame (lens towards +X, the grip side towards -Y), built at
the same scale.
"""
import importlib
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import camera_tiers_v3 as ct     # noqa: E402  (the approved build: helpers and colours only, read only)
from camera_tiers_v3 import (ALU, BLACK, CREAM, DARK, FA, FF, FK, FX, GLASS, GOLD, GRAPHITE, GREEN, NAVY, RED, RUBBER, SKY, STEEL, TAN,  # noqa: E402,F401
                             UP, WHITE, YELLOW, Frame, bench, box, ccw, cutrect, dial, disc, kit, knob, lathe, ngon, prism, rect, ribbed,
                             ring, slab, v1)
import jamnova_bake as bake      # noqa: E402
import jamnova_paint as jp       # noqa: E402
from jamnova_surface import Surface  # noqa: E402,F401

SCALE = ct.SCALE
inset = kit.inset
TEXTURES = os.path.join(ct.common.ROOT, "assets", "textures", "camera-tiers-v10")
MARGIN = 0.0025     # between pieces of the unwrap, as a share of the texture: 5 texels where it is painted, 2.5 as delivered. These
                    # cameras are many small parts, and at the painter's usual 0.004 the gaps took a tenth of the texture (C67)


# --------------------------------------------------------------------------- a camera and its files
def slug(n):
    return f"camera-tier-{n:02d}-v10"


def module(n):
    name = f"camera_v10_t{n:02d}"
    return importlib.reload(sys.modules[name]) if name in sys.modules else importlib.import_module(name)


def atlas(n):
    """The camera's swatch atlas as a Blender image (read again from disk)."""
    image = bpy.data.images.load(os.path.join(TEXTURES, f"{slug(n)}-atlas.png"), check_existing=True)
    image.reload()
    return image


def art(n, name):
    """The path of one of the camera's pictures."""
    return os.path.join(TEXTURES, f"t{n:02d}", f"{name}.png")


def skin(n):
    name = f"JamNova_CameraTier{n:02d}v10"
    image = atlas(n)
    return bpy.data.materials.get(name) or kit.atlas_material(name, image)


def Cam(n, top):
    c = v1.Thing(slug(n), f"CAM{n:02d}v10", top)
    c.tier = n
    return c


# --------------------------------------------------------------------------- shared drawing
def edged(paint, cell, t=0.97):
    """A paint whose chamfers are light. A face counts as a chamfer when it faces no axis squarely."""
    return lambda co, n, c: kit.cell_uv(cell, t) if max(abs(n.x), abs(n.y), abs(n.z)) < 0.97 else paint(co, n, c)


def stud(fr, x, y, r, d, sides=6):
    """A rivet head: a low dome, cheap enough to use by the dozen."""
    h = r * 0.7
    return lathe(fr, x, y, [(r, d - h * 0.3), (r, d + h * 0.4), (r * 0.6, d + h)], sides=sides)


def radial(x, y, turn):
    """A drawing plane looking out from an upright axis at (x, y): p(across, height, distance out)."""
    a = math.radians(turn)
    return Frame((x, y, 0.0), (math.cos(a), math.sin(a), 0.0))


def arc(cx, cy, r, a0, a1, steps=8):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / steps)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / steps))) for k in range(steps + 1)]


def rrect(cx, cy, w, h, r, steps=4):
    """A rectangle with round corners, counter-clockwise."""
    out = []
    for sx, sy, a in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        out += arc(cx + sx * (w / 2 - r), cy + sy * (h / 2 - r), r, a, a + 90, steps)[:-1]
    return out


def standard(p, occlusion=0.75, light=0.20, edge=0.30, width=0.035):
    """The finish every camera starts from: painted shadow where parts meet, a gentle key light,
    a caught line along edges. A camera's own `paint` goes on from here."""
    p.occlude(occlusion)
    p.light(amount=light)
    p.edges(width, edge)


# --------------------------------------------------------------------------- building, finishing, export
def _build(thing, scale=SCALE):
    a = thing.a
    m = Matrix.Scale(scale, 4) @ Matrix.Translation(thing.shift)
    name = lambda n: f"{a.prefix}_{n}"                                              # noqa: E731
    groups = {name(n): [p.placed(m) for p in ps] for n, ps in a.groups.items()}
    report = kit.build_objects(a.collection, groups, {}, uv="swatch", material=skin(thing.tier), materials={})
    for ob in bpy.data.collections[a.collection].objects:
        ob["jn_home"] = [v for row_ in ob.matrix_world for v in row_]
    return sum(report.values())


def build(n):
    """Build camera n's source parts at the origin. Returns their triangle count."""
    tris = _build(module(n).camera())
    bpy.context.view_layer.update()
    return tris


def objects(n):
    return list(bpy.data.collections[f"JamNova_{slug(n)}"].objects)


def finish(n, size=2048, out=1024, samples=32):
    """Paint camera n down: its parts joined, unwrapped and painted by its `paint`. Returns the
    finished objects, main mesh first; they live in collection JamNova_<slug>-final and the texture
    is written to assets/textures/camera-tiers-v10/<slug>.png."""
    mod = module(n)
    p = jp.Painter(objects(n), f"CAM{n:02d}v10", atlas(n), size=size, scale=SCALE, weights=getattr(mod, "WEIGHTS", None), samples=samples, margin=MARGIN)
    mod.paint(p)
    done = p.finish(TEXTURES, slug(n), out=out, split=getattr(mod, "SPLIT", None), collection=f"JamNova_{slug(n)}-final")
    bpy.context.view_layer.update()
    return done


def final(n):
    return list(bpy.data.collections[f"JamNova_{slug(n)}-final"].objects)


def triangles(obs):
    return sum(len(p.vertices) - 2 for o in obs for p in o.data.polygons)


def export(n):
    """The finished camera as a raw GLB (texture inside), ready for `jamnova prep --keep-parts`."""
    path = os.path.join(ct.common.ROOT, "assets", "generated", "blender", slug(n), f"{slug(n)}.glb")
    return bake.export_glb(final(n), path, tangents=False)


def look(n, path, views=None, size=640, mode="material", source=False, per_row=2, light="STUDIO"):
    """Pictures of camera n (finished, or its source parts) from named directions, as one sheet.
    The viewer's studio light shows a painted texture about half as bright as it is; light="FLAT"
    shows it exactly as painted."""
    import numpy as np
    import jamnova_session as js
    obs = objects(n) if source else final(n)
    views = views or [("front", (1, -0.55, 0.38)), ("front, far side", (1, 0.8, 0.55)), ("back", (-1, -0.5, 0.45)), ("back, far side", (-1, 0.7, 0.5))]
    pts = np.array([o.matrix_world @ Vector(c) for o in obs for c in o.bound_box])
    lo, hi = pts.min(axis=0), pts.max(axis=0)
    radius = float(np.linalg.norm(hi - lo)) / 2 * 0.95
    shots = js._shots(obs, [d for _, d in views], mode, size, (lo + hi) / 2, radius, os.path.dirname(path), light=light)
    rows = [shots[i:i + per_row] for i in range(0, len(shots), per_row)]
    return js._sheet(rows, [[v[0] for v in views[i:i + per_row]] for i in range(0, len(views), per_row)], path)
