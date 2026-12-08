"""The desks, third version (C72): the ten desk setups made again the way the painted cameras and
PCs were. The earlier desks (`desk_tiers_v2`, `desk_setup_v4`) are the references and are not touched.

    1 starter · 2 student · 3 modern gaming · 4 pro gaming (wood and steel) · 5 streamer
    6 creator studio · 7 elite battlestation · 8 luxury · 9 cyber · 10 inferno

Each desk has files of its own, as each PC has (`pc_tiers_v3`, whose helpers this uses read only):

    desk_v3_tNN.py        `desk()` builds the editable source with the kit; `paint(p, c)` paints it
    desk_v3_tNN_art.py    run with `uv run`: its swatch atlas and its pictures (screens, keys, grain)
    desk_v3_parts.py      what desks share: monitors, keyboards, mice, mats
    desk_v3_artlib.py     drawing for the art scripts: screens, keys

    import desk_tiers_v3 as D
    D.build(5)       # the source parts, in collection JamNova_desk-tier-05-v3
    D.finish(5)      # the painted article
    D.export(5)      # the raw GLB for `jamnova prep`

A setup is too large for one texture to stay sharp, so it is finished as TWO painted meshes with a
texture each: the furniture (`DESK05v3`) and the equipment on it (`DESK05v3_Gear`). Which is which
goes by the part's name: groups named `G_...` are equipment (`G_Mon`, `G_Screen`, `G_Keys`,
`G_Mouse`, `G_Mat`, ...); everything else is furniture. Both are painted with the whole setup
present, so a monitor's foot still shades the top it stands on and nothing hidden is kept.

Other names, as on the PCs: `NeonA*`, `NeonB*` leave as meshes of their own for Material Neon (each
desk gives their colours as NEON); `Glass*` and `G_Glass*` are see-through and leave as
`_GlassPane` and `_Gear_GlassPane`; `Lit*`, `G_Lit*`, `G_Screen*` and `FanDisc*` stay and are
painted lit.

Authored in STUDS (scale 1): x across the desk, the user sits at -y and looks towards +y, z up.
The desk top is at TOP (2.95, the approved desks' height). `FA` draws the front elevation
p(x, z, depth towards the user).
"""
import fnmatch
import importlib
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import pc_tiers_v3 as K          # noqa: E402  (the PCs' build: helpers only, read only)
import desk_v3_palette as pal    # noqa: E402
from pc_tiers_v3 import (DOWN, FA, FF, FK, FX, UP, Body, Frame, arc, at, bake, band, bench, bolt, box, ccw, chamfer, common, cut, cutrect,  # noqa: E402,F401
                         disc, edged, inset, jobs, jp, kit, knob, lathe, ngon, pane, prism, radial, rect, ribbed, ring, rrect, sheet,
                         slab, slab_cut, stud, v1)

SCALE = 1.0
TOP = 2.95                                                   # the height of a desk top, in studs
TEXTURES = os.path.join(common.ROOT, "assets", "textures", "desk-tiers-v3")
MARGIN = 0.0025
NAMES = {1: "starter", 2: "student", 3: "modern gaming", 4: "pro gaming", 5: "streamer",
         6: "creator studio", 7: "elite battlestation", 8: "luxury", 9: "cyber", 10: "inferno"}
GEAR = "G_*"                                                 # the parts that go to the equipment's mesh and texture
SMALL = 0.04                                                 # how much room the other half takes while one half is painted

CELL = pal.CELL
X = [pal.CELL[f"X{i}"] for i in range(pal.FREE)]             # the free cells: each desk names its own
(BLACK, GRAPHITE, GUNMETAL, STEEL, ALU, WHITE, RUBBER, DARK, GOLD, PINE, OAK, WALNUT, BEIGE, FELT) = (
    pal.CELL[n] for n in ("BLACK", "GRAPHITE", "GUNMETAL", "STEEL", "ALU", "WHITE", "RUBBER", "DARK", "GOLD", "PINE", "OAK", "WALNUT", "BEIGE", "FELT"))


# --------------------------------------------------------------------------- a desk and its files
def slug(n):
    return f"desk-tier-{n:02d}-v3"


def prefix(n):
    return f"DESK{n:02d}v3"


def module(n):
    name = f"desk_v3_t{n:02d}"
    return importlib.reload(sys.modules[name]) if name in sys.modules else importlib.import_module(name)


def atlas(n):
    image = bpy.data.images.load(os.path.join(TEXTURES, f"{slug(n)}-atlas.png"), check_existing=True)
    image.reload()
    return image


def art(n, name):
    return os.path.join(TEXTURES, f"t{n:02d}", f"{name}.png")


def skin(n):
    name = f"JamNova_DeskTier{n:02d}v3"
    return bpy.data.materials.get(name) or kit.atlas_material(name, atlas(n))


class Desk(v1.Thing):
    """One setup being drawn. As a PC, it collects painting jobs: a part that carries a picture
    says so where it is built, and `jobs(p, c, stage)` lays them on when the time comes."""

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
            if not has(p, group):                       # (the part may have been wholly hidden and removed)
                return
            mask = p.part(group) & p.facing(tuple(fr.n), cos)
            if depth is not None:
                mask &= np.abs(p.plane(fr)[2] - depth) < tol
            p.decal(mask, fr, cx, cy, w, h, self.art(name), amount, mode, turn)
        self.job(stage, lay)


def has(p, *patterns):
    return any(fnmatch.fnmatch(n, q) for n in p.names for q in patterns)


def part(p, *patterns):
    """`p.part`, but empty where nothing matches (shared code asks for parts a desk may not have)."""
    return p.part(*patterns) if has(p, *patterns) else np.zeros_like(p.mask)


# --------------------------------------------------------------------------- painting
def shade(p, occlusion=0.72, light=0.20, edge=0.14, width=0.020, mask=None):
    """The finish a desk starts from: painted shadow where parts meet, a gentle key light, and a
    caught line along edges that is kept faint (C72: on the PCs the highlights were at times too
    prominent; material is to be told by its surface, not by an outline)."""
    m = p.mask if mask is None else mask
    p.occlude(occlusion, mask=m)
    p.light(amount=light, mask=m)
    if edge:
        p.edges(width, edge, mask=m)


def wood(p, mask, axis=0, seed=3, lines=2.6, strength=0.5):
    """Wood at a desk's size: `jp.wood` with broad, calm grain along `axis` (0 x, 1 y, 2 z). At
    the cameras' numbers a table top comes out striped like a zebra; keep it quiet, and tell
    boards apart with `jp.seam`."""
    if mask.any():
        jp.wood(p, mask, axis=axis, seed=seed, lines=lines, strength=strength)


def lit(p):
    """The texels painted as light: what leaves as Neon, and what stays but glows."""
    return part(p, "Neon*", "Lit*", "FanDisc*", "G_Lit*", "G_Screen*")


def glass(p, **kw):
    """Paint every pane (`Glass*`, `G_Glass*`) as the PCs' panes are."""
    names = list(p.names)
    try:                                                # K.glass looks for names that start with Glass
        p.names = [n[2:] if n.startswith("G_Glass") else n for n in names]
        K.glass(p, **kw)
    finally:
        p.names = names


# --------------------------------------------------------------------------- building, finishing, export
def build(n):
    """Build desk n's source parts at the origin. Returns their triangle count."""
    thing = module(n).desk()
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


def _is_gear(name):
    return fnmatch.fnmatch(name, GEAR)


def split_of(names, gear):
    """Which parts leave the mesh being painted. Painting the furniture: the equipment is dropped,
    the panes and the lights leave as meshes of their own. Painting the equipment: the furniture
    and every light are dropped (the lights left with the furniture), its panes leave."""
    out = {"Drop": []}
    for name in sorted(set(names)):
        neon = name.startswith("Neon") or name.startswith("G_Neon")
        if gear:
            if neon or not _is_gear(name):
                out["Drop"].append(name)
            elif name.startswith("G_Glass"):
                out.setdefault("GlassPane", []).append(name)
        elif neon:
            out.setdefault("NeonGlow" + name.split("_")[1 if name.startswith("G_") else 0][4:], []).append(name)
        elif _is_gear(name):
            out["Drop"].append(name)
        elif name.startswith("Glass"):
            out.setdefault("GlassPane", []).append(name)
    return {k: v for k, v in out.items() if v}


def finish(n, size=2048, out=1024, samples=32, halves=("desk", "gear")):
    """Paint desk n down, twice over the whole setup: once for the furniture's mesh and texture,
    once for the equipment's. Returns the finished objects, the furniture first; they live in
    collection JamNova_<slug>-final; textures <slug>.png and <slug>-gear.png."""
    mod = module(n)
    done = []
    names = [o.name.split("_", 1)[1] for o in objects(n)]
    for half in halves:
        gear = half == "gear"
        if gear and not any(_is_gear(x) and not x.startswith("G_Neon") for x in names):
            continue
        thing = mod.desk()                               # drawn again for its painting jobs; nothing is built from it
        other = {x: SMALL for x in sorted(set(names)) if _is_gear(x) != gear and not x.startswith(("Neon", "G_Neon"))}
        # the first pattern that matches a part wins: the other half by exact name, then the desk's own, then the defaults
        ordered = {**other, **getattr(mod, "WEIGHTS", {}), "Glass*": 0.5, "G_Glass*": 0.5, "Neon*": 0.3, "G_Neon*": 0.3}
        for x in other:
            ordered[x] = SMALL
        name = prefix(n) + ("_Gear" if gear else "")
        p = jp.Painter(objects(n), name, atlas(n), size=size, scale=SCALE, weights=ordered, samples=samples, margin=MARGIN,
                       clear=["Glass*", "G_Glass*"])
        p.half = half
        mod.paint(p, thing)
        made = p.finish(TEXTURES, slug(n) + ("-gear" if gear else ""), out=out, split=split_of(p.names, gear), collection=f"JamNova_{slug(n)}-final")
        for ob in made:
            if ob.name.endswith("_Drop"):
                bpy.data.objects.remove(ob, do_unlink=True)
            else:
                done.append(ob)
    bpy.context.view_layer.update()
    return done


def final(n):
    return list(bpy.data.collections[f"JamNova_{slug(n)}-final"].objects)


def triangles(obs):
    return sum(len(p.vertices) - 2 for o in obs for p in o.data.polygons)


def export(n):
    """The finished setup as a raw GLB (textures inside), ready for `jamnova prep --keep-parts`."""
    path = os.path.join(common.ROOT, "assets", "generated", "blender", slug(n), f"{slug(n)}.glb")
    return bake.export_glb(final(n), path, tangents=False)


VIEWS = [("front left", (-0.75, -1.25, 0.75)), ("front", (0.0, -1.6, 0.55)), ("front right", (0.9, -1.1, 0.6)), ("from above", (0.0, -0.75, 1.6)),
         ("back", (0.6, 1.5, 0.6)), ("seated", (0.0, -1.5, 0.95))]


def shots(n, views=None, size=640, source=False, light="FLAT", glass=0.30, radius=None, scratch=None, centre=None):
    """Pictures of desk n (finished, or its source parts) from named directions, one array each.
    Light "FLAT" shows the texture exactly as painted, which is near what a game shows; "STUDIO"
    shades the form. `radius` and `centre` fix what is in view (a close look at the keyboard)."""
    import jamnova_session as js
    obs = objects(n) if source else final(n)
    kept = {}
    for ob in obs:
        if "Glass" in ob.name and ob.data.materials:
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
        scratch = os.path.join(scratch or TEXTURES, f"_shots{n:02d}")
        os.makedirs(scratch, exist_ok=True)
        return js._shots(obs, [d for _, d in views or VIEWS], "material", size, Vector(centre) if centre else (lo + hi) / 2, radius, scratch, light=light)
    finally:
        for ob, mat in kept.items():
            clear = ob.data.materials[0]
            ob.data.materials[0] = mat
            bpy.data.materials.remove(clear)


def look(n, path, views=None, size=640, source=False, per_row=3, light="FLAT", glass=0.30, radius=None, centre=None):
    """The same pictures as one sheet, each with its view's name."""
    import jamnova_session as js
    views = views or VIEWS
    got = shots(n, views, size, source, light, glass, radius=radius, scratch=os.path.dirname(path), centre=centre)
    rows = [got[i:i + per_row] for i in range(0, len(got), per_row)]
    return js._sheet(rows, [[v[0] for v in views[i:i + per_row]] for i in range(0, len(views), per_row)], path)
