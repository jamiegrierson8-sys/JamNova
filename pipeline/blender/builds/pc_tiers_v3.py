"""The PCs, third version (C69, C70): a ladder of ten, each built after a picture the user supplied and
finished as one painted mesh, with glass and geometry that must glow as meshes of their own.

    1 retro beige office · 2 black office tower · 3 budget gaming · 4 white minimalist · 5 panoramic RGB
    6 industrial armoured · 7 water-cooled · 8 open frame · 9 radioactive reactor · 10 quantum

Made the way the cameras' tenth version was (`camera_tiers_v10`), and each PC has files of its own:

    pc_v3_tNN.py        `pc()` builds the editable source with the kit, as parts coloured from the PC's
                        swatch atlas; `paint(p, c)` paints the finished texture on a
                        `jamnova_paint.Painter`; optional WEIGHTS (room in the texture per part)
    pc_v3_tNN_art.py    run with `uv run`: writes the PC's swatch atlas and its pictures (fans, boards,
                        vents, marks) with `pc_v3_artlib`
    pc_v3_parts.py      what PCs share: fans, boards, memory, cards, tubes, glass

This file is what they share besides: the frame and helpers of the approved builds (imported read
only), the cells of the atlas, and the three steps of making a PC:

    import pc_tiers_v3 as K
    K.build(5)       # the source parts, in collection JamNova_pc-tier-05-v3
    K.finish(5)      # the painted article: the main mesh, plus Glass and Neon meshes, one texture
    K.export(5)      # the raw GLB for `jamnova prep`

Parts are named for what happens to them. `Glass*` is see-through: it hides nothing while the texture
is painted and leaves the main mesh, to be given transparency in Studio. `NeonA*`, `NeonB*` leave the
main mesh too, to be given Neon. `Lit*` and `FanDisc*` stay, and are painted lit.

In Roblox (tried with tier 5, C70): the pane keeps its painted texture and takes Transparency (a
PC's `GLASS`, 0.7 unless it says otherwise); the Neon meshes read best with Material Neon, their
texture removed and a plain colour, which each PC gives as `NEON = {"A": (r, g, b), "B": ...}`.

Authored in the approved PC's units and frame (front towards +X, the glass side towards -Y), built at
the same scale: three units are two studs.
"""
import importlib
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import camera_tiers_v10 as c10   # noqa: E402  (the cameras' build: helpers only, read only)
import pc_v3_palette as pal      # noqa: E402
from camera_tiers_v10 import (FA, FF, FK, FX, UP, Frame, arc, bake, bench, box, ccw, cutrect, disc, edged, inset, jp, kit, knob,  # noqa: E402,F401
                              lathe, ngon, prism, radial, rect, ribbed, ring, rrect, slab, stud, v1)
from camera_tiers_v3 import at, chamfer, common, cut  # noqa: E402,F401

SCALE = c10.SCALE
TEXTURES = os.path.join(common.ROOT, "assets", "textures", "pc-tiers-v3")
MARGIN = 0.0025
DOWN = Frame((0, 0, 0), (0, 0, -1), up=(0, 1, 0))          # looking up at an underside: p(-x, y, -z)
NAMES = {1: "retro beige office", 2: "black office tower", 3: "budget gaming", 4: "white minimalist", 5: "panoramic RGB",
         6: "industrial armoured", 7: "water-cooled", 8: "open frame", 9: "radioactive reactor", 10: "quantum"}

BLACK, GRAPHITE, GUNMETAL, STEEL, ALU, WHITE, RUBBER, PCB, GOLD, COPPER, DARK = (
    pal.CELL[n] for n in ("BLACK", "GRAPHITE", "GUNMETAL", "STEEL", "ALU", "WHITE", "RUBBER", "PCB", "GOLD", "COPPER", "DARK"))
X = [pal.CELL[f"X{i}"] for i in range(21)]                 # the free cells: each PC names its own


# --------------------------------------------------------------------------- a PC and its files
def slug(n):
    return f"pc-tier-{n:02d}-v3"


def prefix(n):
    return f"PC{n:02d}v3"


def module(n):
    name = f"pc_v3_t{n:02d}"
    return importlib.reload(sys.modules[name]) if name in sys.modules else importlib.import_module(name)


def atlas(n):
    """The PC's swatch atlas as a Blender image (read again from disk)."""
    image = bpy.data.images.load(os.path.join(TEXTURES, f"{slug(n)}-atlas.png"), check_existing=True)
    image.reload()
    return image


def art(n, name):
    """The path of one of the PC's pictures."""
    return os.path.join(TEXTURES, f"t{n:02d}", f"{name}.png")


def skin(n):
    name = f"JamNova_PCTier{n:02d}v3"
    image = atlas(n)
    return bpy.data.materials.get(name) or kit.atlas_material(name, image)


class Body(v1.Body):
    """A solid that parts sit in, as the cameras' is; the floors and walls of its pockets take
    `floor` (a paint) where one is given, and are dark otherwise."""

    def __init__(self, owner, group, bm, paint, floor=None):
        super().__init__(owner, group, bm, paint)
        self.floor = floor or kit.flat(DARK, 0.5)

    def close(self):
        bm = cut(self.bm, bench.pieces(*self.holes)) if self.holes else self.bm
        pockets, paint, floor = self.pockets, self.paint, self.floor

        def uv(co, n, c):
            for fr, face, x0, x1, y0, y1, depth in pockets:
                rel = c - fr.o
                if face - depth - 0.01 < rel.dot(fr.n) < face - 0.004 and x0 < rel.dot(fr.r) < x1 and y0 < rel.dot(fr.u) < y1:
                    return floor(co, n, c)
            return paint(co, n, c)
        self.owner.add(self.group, uv, bm)


class PC(v1.Thing):
    """One PC being drawn. Besides its parts it collects painting jobs: a part that carries a picture
    says so where it is built, with the same numbers, and `jobs` lays them on when the time comes."""

    def __init__(self, n, top):
        super().__init__(slug(n), prefix(n), top)
        self.tier, self._jobs = n, {"colour": [], "lit": []}

    def art(self, name):
        return art(self.tier, name)

    def body(self, group, bm, paint, floor=None):
        self.bodies.append(Body(self, group, bm, paint, floor))
        return self.bodies[-1]

    def job(self, stage, fn):
        """`fn(p)` to run on the painter: stage "colour" before light and shadow, "lit" after (what glows)."""
        self._jobs[stage].append(fn)

    def picture(self, stage, group, fr, cx, cy, w, h, name, depth=None, tol=0.05, cos=0.5, amount=1.0, mode="over", turn=0.0):
        """Lay picture `name` on the faces of `group` that look out of drawing plane `fr` (at `depth`, if given)."""
        def lay(p):
            mask = p.part(group) & p.facing(tuple(fr.n), cos)
            if depth is not None:
                mask &= np.abs(p.plane(fr)[2] - depth) < tol
            p.decal(mask, fr, cx, cy, w, h, self.art(name), amount, mode, turn)
        self.job(stage, lay)


def jobs(p, c, stage):
    for fn in c._jobs[stage]:
        fn(p)


# --------------------------------------------------------------------------- shared drawing
def band(points, width):
    """A strip of constant width along a line of points (a light line with jogs in it), as an outline."""
    pts = [Vector(q) for q in points]
    left, right = [], []
    for i, q in enumerate(pts):
        a = (q - pts[i - 1]).normalized() if i else None
        b = (pts[i + 1] - q).normalized() if i < len(pts) - 1 else None
        if a is None or b is None:
            t = a or b
            n = Vector((-t.y, t.x))
            off = n * (width / 2)
        else:
            n = (Vector((-a.y, a.x)) + Vector((-b.y, b.x))).normalized()
            off = n * (width / 2 / max(n.dot(Vector((-a.y, a.x))), 0.3))
        left.append(tuple(q + off))
        right.append(tuple(q - off))
    return ccw(left + right[::-1])


def slab_cut(outline, y0, y1, e=0.03, cuts=()):
    """A side profile (x, z) extruded across the PC, as `slab`, with corners of its plan sliced off
    before the edges are folded: `cuts` are (normal, distance from the middle)."""
    bm = prism(FA, outline, -y1, -y0)
    for normal, d in cuts:
        bm = kit.trim(bm, Frame((0, 0, 0), normal), d)
    return chamfer(bm, width=e) if e else bm


def sheet(points, soft=False):
    """An open sheet of four-sided faces, one for each run of four points: a pane of glass, drawn
    counter-clockwise as it is seen. One-sided: a game draws its front and nothing behind."""
    bm = bmesh.new()
    for quad in points:
        bm.faces.new([bm.verts.new(q) for q in quad])
    bm.normal_update()
    for e in bm.edges:
        e.smooth = soft
    return bm


def pane(fr, outline, d):
    """A flat pane of glass in a drawing plane."""
    bm = bmesh.new()
    bm.faces.new([bm.verts.new(fr.p(x, y, d)) for x, y in outline])
    bm.normal_update()
    return bm


def bolt(fr, x, y, d, r=0.05, sides=8):
    """A screw head standing on a face."""
    return lathe(fr, x, y, [(r, d - 0.01), (r, d + r * 0.35), (r * 0.72, d + r * 0.6), (0.0, d + r * 0.6)], sides=sides)


def thumbscrew(fr, x, y, d, r=0.075):
    """The knurled screw that holds a glass panel: a low drum with a domed cap."""
    return lathe(fr, x, y, [(r, d - 0.01), (r, d + 0.05), (r * 0.80, d + 0.075), (r * 0.5, d + 0.09), (0.0, d + 0.09)], sides=12)


# --------------------------------------------------------------------------- painting
def shade(p, occlusion=0.75, light=0.20, edge=0.26, width=0.022, mask=None):
    """The finish every PC starts from: painted shadow where parts meet, a gentle key light, a fine
    caught line along edges (fine: at the cameras' first width every plate read as outlined, C67)."""
    m = p.mask if mask is None else mask
    p.occlude(occlusion, mask=m)
    p.light(amount=light, mask=m)
    p.edges(width, edge, mask=m)


def lit(p):
    """The texels painted as light: what leaves as Neon, and what stays but glows."""
    names = [n for n in set(p.names) if n.startswith(("Neon", "Lit", "FanDisc"))]
    return p.part(*names) if names else np.zeros_like(p.mask)


def glass(p, tint=(0.035, 0.04, 0.07), sky=(0.55, 0.70, 1.0), streaks=((-0.9, 0.16, 0.50), (-0.35, 0.05, 0.32), (1.1, 0.24, 0.26)), top=0.16):
    """Paint the panes: a dark tint, the sky caught towards the top, and slanted streaks of
    reflection (where along the pane, how wide, how strong). In the game the pane is mostly clear,
    so what is painted here lies over the inside as a faint veil: the streaks are the glass."""
    names = [n for n in set(p.names) if n.startswith("Glass")]
    if not names:
        return
    g = p.part(*names)
    P = p.P[g]
    z0, z1 = P[:, 2].min(), P[:, 2].max()
    c = np.broadcast_to(np.array(tint, dtype=np.float64), (len(P), 3)).copy()
    c = 1.0 - (1.0 - c) * (1.0 - np.array(sky) * (top * jp.smooth(0.35, 1.0, (P[:, 2] - z0) / max(z1 - z0, 1e-6)))[:, None])
    s = (P[:, 0] + P[:, 1] - P[:, 2]) / math.sqrt(3.0)
    s = s - (s.min() + s.max()) / 2
    for where, width, amount in streaks:
        k = np.exp(-((s - where) / width) ** 2)
        c = 1.0 - (1.0 - c) * (1.0 - amount * k[:, None])
    p.colour[g] = c


# --------------------------------------------------------------------------- building, finishing, export
def build(n):
    """Build PC n's source parts at the origin. Returns their triangle count."""
    thing = module(n).pc()
    a = thing.a
    m = Matrix.Scale(SCALE, 4) @ Matrix.Translation(thing.shift)
    groups = {f"{a.prefix}_{name}": [piece.placed(m) for piece in pieces] for name, pieces in a.groups.items()}
    report = kit.build_objects(a.collection, groups, {}, uv="swatch", material=skin(n), materials={})
    for ob in bpy.data.collections[a.collection].objects:
        ob["jn_home"] = [v for row_ in ob.matrix_world for v in row_]
    bpy.context.view_layer.update()
    return sum(report.values())


def objects(n):
    return list(bpy.data.collections[f"JamNova_{slug(n)}"].objects)


def split_of(names):
    """Which parts leave the main mesh, by their names: {"GlassPane": [...], "NeonGlowA": [...]}
    (the finished meshes are <prefix>_GlassPane, <prefix>_NeonGlowA: not the names of any source part)."""
    out = {}
    for name in sorted(set(names)):
        if name.startswith("Glass"):
            out.setdefault("GlassPane", []).append(name)
        elif name.startswith("Neon"):
            out.setdefault("NeonGlow" + name.split("_")[0][4:], []).append(name)
    return out


def finish(n, size=2048, out=1024, samples=32):
    """Paint PC n down: its parts joined, unwrapped and painted by its `paint`. Returns the finished
    objects, main mesh first; they live in collection JamNova_<slug>-final and the texture is written
    to assets/textures/pc-tiers-v3/<slug>.png."""
    mod = module(n)
    thing = mod.pc()                                    # drawn again for its painting jobs; nothing is built from it
    weights = {"Glass*": 0.5, "Neon*": 0.4, **getattr(mod, "WEIGHTS", {})}     # Neon is a plain colour in the game: its texture is a fallback
    p = jp.Painter(objects(n), prefix(n), atlas(n), size=size, scale=SCALE, weights=weights, samples=samples, margin=MARGIN, clear=["Glass*"])
    mod.paint(p, thing)
    done = p.finish(TEXTURES, slug(n), out=out, split=split_of(p.names), collection=f"JamNova_{slug(n)}-final")
    bpy.context.view_layer.update()
    return done


def final(n):
    return list(bpy.data.collections[f"JamNova_{slug(n)}-final"].objects)


def triangles(obs):
    return sum(len(p.vertices) - 2 for o in obs for p in o.data.polygons)


def export(n):
    """The finished PC as a raw GLB (texture inside), ready for `jamnova prep --keep-parts`."""
    path = os.path.join(common.ROOT, "assets", "generated", "blender", slug(n), f"{slug(n)}.glb")
    return bake.export_glb(final(n), path, tangents=False)


VIEWS = [("glass side, front", (1, -1.25, 0.55)), ("front", (1.6, -0.45, 0.40)), ("glass side", (0.25, -1.6, 0.30)), ("from above", (0.7, -0.9, 1.5)),
         ("far side, back", (-1, 1.1, 0.5)), ("back", (-1.5, -0.6, 0.45))]


def shots(n, views=None, size=640, source=False, light="FLAT", glass=0.30, radius=None, scratch=None):
    """Pictures of PC n (finished, or its source parts) from named directions, one array each.
    Glass is shown as clear as `glass` says (0 hides it). Light "FLAT" shows the texture exactly as
    painted, which is near what a game shows; "STUDIO" shades the form and halves the brightness.
    `radius` fixes how much is in view (the same for several PCs shows their sizes truly)."""
    import jamnova_session as js
    obs = objects(n) if source else final(n)
    kept = {}
    for ob in obs:                                      # for the pictures only: the pane's material is made see-through
        if "_Glass" in ob.name and ob.data.materials:
            kept[ob] = ob.data.materials[0]
            clear = kept[ob].copy()
            clear.diffuse_color = (*clear.diffuse_color[:3], glass)
            ob.data.materials[0] = clear
    if not glass:
        obs = [ob for ob in obs if ob not in kept]
    try:
        pts = np.array([o.matrix_world @ Vector(c) for o in obs for c in o.bound_box])
        lo, hi = pts.min(axis=0), pts.max(axis=0)
        radius = radius or float(np.linalg.norm(hi - lo)) / 2 * 0.92
        scratch = os.path.join(scratch or TEXTURES, f"_shots{n:02d}")          # its own folder: several PCs may be pictured at once
        os.makedirs(scratch, exist_ok=True)
        return js._shots(obs, [d for _, d in views or VIEWS], "material", size, (lo + hi) / 2, radius, scratch, light=light)
    finally:
        for ob, mat in kept.items():
            clear = ob.data.materials[0]
            ob.data.materials[0] = mat
            bpy.data.materials.remove(clear)


def look(n, path, views=None, size=640, source=False, per_row=3, light="FLAT", glass=0.30):
    """The same pictures as one sheet, each with its view's name."""
    import jamnova_session as js
    views = views or VIEWS
    got = shots(n, views, size, source, light, glass, scratch=os.path.dirname(path))
    rows = [got[i:i + per_row] for i in range(0, len(got), per_row)]
    return js._sheet(rows, [[v[0] for v in views[i:i + per_row]] for i in range(0, len(views), per_row)], path)
