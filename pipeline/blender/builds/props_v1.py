"""One build module for every asset family of the creator-house run (C77): chairs, camera stands,
ovens, fridges, counters, food, kitchenware, furniture, architecture. It is the desks' way of
working (`desk_tiers_v3`, whose helpers this uses read only) with nothing desk-shaped left in it,
and three things the desks did not need: parts that MOVE (a door on its hinge, a lid, the pieces
of a cut apple), places to ATTACH things (where a camera sits on its stand, a tray in an oven),
and a written MANIFEST of both for the game's programmers.

An asset is one module `builds/<name>.py` and its art script `builds/<name>_art.py`:

    FAMILY = "ovens"                    # the folder its textures live in, and its collection
    SLUG, PREFIX = "oven-tier-01-v1", "OVEN01"
    HEIGHT = 3.4                        # the height tones are mapped over
    def make(): c = H.Asset(MODULE); ...; return c.done()
    def paint(p, c): ...

    optional:
    WEIGHTS = {"Screen": 1.6}           # room in the texture, as the desks'
    NEON = {"A": (r, g, b)}             # parts NeonA* leave as <PREFIX>_NeonGlowA, for Material Neon
    GLASS = 0.5                         # transparency for parts *Glass* (they leave as <PREFIX>_GlassPane)
    MOVING = {"Door": dict(parts=["Door*"], at=(x, y, z), axis=(1, 0, 0), open=95, range=(0, 95)),
              "P1": dict(parts=["P1*"], shift=(1.5, 0, 0))}
                                        # each entry leaves as a mesh of its own, <PREFIX>_<Label>, sharing the
                                        # one texture. It is PAINTED in its open pose (turned `open` degrees
                                        # about the hinge, or moved by `shift`), so what the closed door hides is
                                        # kept, lit and painted; it is EXPORTED closed, where the script drew it.
                                        # `glass=True` on an entry makes it see-through (a door's window).
                                        # An entry with `place=(x, y, z)` and no hinge is a MODULE of a set (a
                                        # counter unit, a pan of a pan set): drawn where it is to be painted, it
                                        # leaves as its own mesh and becomes its own Model in Roblox, whose pivot
                                        # is `place`. A moving part of a module names it: `of="Sink"`.
    ATTACH = {"Camera": dict(at=(x, y, z), yaw=0.0, note="...")}      # written to the manifest
    TEXTURE, PAINT = 1024, 2048         # the written and the painted size
    GLOW = True                         # also write <slug>-glow.png from the lit texels (or from p.glow)
    FLOATING = 0                        # pieces meant to touch nothing
    EDGES = "shading"                   # painted edges only where the shading breaks (C108): new work should
                                        # set it, so economical round forms are not outlined; absent = "angle"
    VIEWS, CENTRE, RADIUS               # for the working pictures
    INFO = dict(tier=1, name="...", category="...", notes="...")      # for the catalogue

Parts named `Lit*` and `Screen*` stay in the mesh and are painted lit (`H.lit`). Authored in STUDS,
z up. Which way an asset faces is its family's convention (art/production/creator-house/STANDARDS.md).

    import props_v1 as H
    mod = H.module("oven_t01")
    H.build(mod); H.finish(mod); H.export(mod)      # parts, the painted article, the raw GLB and manifest
"""
import fnmatch
import importlib
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import desk_tiers_v3 as D        # noqa: E402  (the desks' build: helpers only, read only)
import desk_v3_palette as pal    # noqa: E402
import jamnova_surface as js     # noqa: E402,F401
import soft_v1 as soft           # noqa: E402,F401
from desk_tiers_v3 import (DOWN, FA, FF, FK, FX, UP, Body, Frame, K, arc, at, bake, band, bench, bolt, box, ccw, chamfer, common, cut,  # noqa: E402,F401
                           cutrect, disc, edged, glass, has, inset, jobs, jp, kit, knob, lathe, ngon, pane, part, prism, radial, rect,
                           ribbed, ring, rrect, shade, sheet, slab, slab_cut, stud, v1, wood)

ROOT = common.ROOT
MARGIN = 0.0025
CELL = pal.CELL
X = [pal.CELL[f"X{i}"] for i in range(pal.FREE)]             # the free cells: each asset names its own
(BLACK, GRAPHITE, GUNMETAL, STEEL, ALU, WHITE, RUBBER, DARK, GOLD, PINE, OAK, WALNUT, BEIGE, FELT) = (
    pal.CELL[n] for n in ("BLACK", "GRAPHITE", "GUNMETAL", "STEEL", "ALU", "WHITE", "RUBBER", "DARK", "GOLD", "PINE", "OAK", "WALNUT", "BEIGE", "FELT"))
RUN = os.path.join(ROOT, "assets", "generated", "props-run")  # working pictures (git-ignored)


# --------------------------------------------------------------------------- an asset and its files
def module(name):
    if not isinstance(name, str):
        return name
    return importlib.reload(sys.modules[name]) if name in sys.modules else importlib.import_module(name)


def folder(mod):
    return os.path.join(ROOT, "assets", "textures", mod.FAMILY)


def art(mod, name):
    return os.path.join(folder(mod), mod.SLUG, f"{name}.png")


def atlas(mod):
    image = bpy.data.images.load(os.path.join(folder(mod), f"{mod.SLUG}-atlas.png"), check_existing=True)
    image.reload()
    return image


def skin(mod):
    name = f"JamNova_{mod.PREFIX}_src"
    return bpy.data.materials.get(name) or kit.atlas_material(name, atlas(mod))


class Asset(v1.Thing):
    """One asset being drawn. Besides its parts it collects painting jobs, as a desk does: a part
    that carries a picture says so where it is built, and `jobs(p, c, stage)` lays them on."""

    def __init__(self, mod, top=None):
        mod = module(mod)
        super().__init__(mod.SLUG, mod.PREFIX, top or mod.HEIGHT)
        self.mod, self._jobs = mod, {"colour": [], "lit": []}

    def art(self, name):
        return art(self.mod, name)

    def body(self, group, bm, paint, floor=None):
        self.bodies.append(Body(self, group, bm, paint, floor))
        return self.bodies[-1]

    def soft(self, group, paint, surface):
        """Add a `Surface` (a cushion, a moulding, piping) as a part."""
        self.add(group, paint, surface.piece())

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


def by_angle(outline, n, centre=(0.0, 0.0), start=-math.pi):
    """A closed outline resampled as n points by angle about `centre` (the furthest crossing of each
    ray). Two outlines resampled alike pair point for point, which is what `ring` wants: a hole of
    any star-shaped form (a heart, a keyhole, a star) in a plate of any other."""
    cx, cy = centre
    pts = [(x - cx, y - cy) for x, y in outline]
    out = []
    for k in range(n):
        a = start + 2 * math.pi * k / n
        dx, dy = math.cos(a), math.sin(a)
        best = None
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            ex, ey = x1 - x0, y1 - y0
            den = dx * ey - dy * ex
            if abs(den) < 1e-12:
                continue
            t = (x0 * ey - y0 * ex) / den
            u = (x0 * dy - y0 * dx) / den
            if t > 0 and -1e-9 <= u <= 1 + 1e-9 and (best is None or t > best):
                best = t
        assert best is not None, "the centre is not inside the outline"
        out.append((cx + dx * best, cy + dy * best))
    return out


def lit(p):
    """The texels painted as light: what leaves as Neon, and what stays but glows."""
    return part(p, "Neon*", "Lit*", "Screen*", "FanDisc*")


# --------------------------------------------------------------------------- moving parts
def _moving(mod):
    return getattr(mod, "MOVING", {}) or {}


def pose(entry, sign=1.0):
    """The matrix that takes a moving part from where it was drawn (closed) to its painting pose."""
    m = Matrix.Identity(4)
    if entry.get("open") and "at" in entry:
        o = Vector(entry["at"])
        m = Matrix.Translation(o) @ Matrix.Rotation(math.radians(entry["open"]) * sign, 4, Vector(entry.get("axis", (0, 0, 1)))) @ Matrix.Translation(-o)
    if entry.get("shift"):
        m = Matrix.Translation(Vector(entry["shift"]) * sign) @ m
    return m


def _label_of(mod, name):
    for label, entry in _moving(mod).items():
        if any(fnmatch.fnmatch(name, q) for q in entry["parts"]):
            return label
    return None


# --------------------------------------------------------------------------- building, finishing, export
def build(mod):
    """Build the asset's source parts where the script draws them. Returns their triangle count."""
    mod = module(mod)
    thing = mod.make()
    a = thing.a
    m = Matrix.Translation(thing.shift)
    groups = {f"{a.prefix}_{name}": [piece.placed(m) for piece in pieces] for name, pieces in a.groups.items()}
    report = kit.build_objects(a.collection, groups, {}, uv="swatch", material=skin(mod), materials={})
    for ob in bpy.data.collections[a.collection].objects:
        ob["jn_home"] = [v for row_ in ob.matrix_world for v in row_]
    bpy.context.view_layer.update()
    return sum(report.values())


def objects(mod):
    return list(bpy.data.collections[f"JamNova_{module(mod).SLUG}"].objects)


def final(mod):
    return list(bpy.data.collections[f"JamNova_{module(mod).SLUG}-final"].objects)


def sides(radius, role="part", seen=None, error=None):
    """Sides for a round form, from how far its outline may miss a circle where it is seen (C108): a start; then look.

    `kit.sides`: role "part" (0.6 px), "hero" (0.35 px: a lit ring, the signature, a large
    outline seen edge-on) or "fastener"; `seen` pixels per stud at play distance (40, desk
    equipment from the player's camera); `error` overrides the pixels. Parts that meet share a
    count. Not a rule: give more where the outline leads, fewer where it is hidden or face-on.
    """
    return kit.sides(radius, role, seen=kit.SEEN if seen is None else seen, error=error)


def triangles(obs):
    return sum(len(p.vertices) - 2 for o in obs for p in o.data.polygons)


def _split(mod, names):
    out = {}
    for name in sorted(set(names)):
        label = _label_of(mod, name)
        if label:
            out.setdefault(label, []).append(name)
        elif name.startswith("Neon"):
            out.setdefault("NeonGlow" + name.split("_")[0][4:], []).append(name)
        elif "Glass" in name:
            out.setdefault("GlassPane", []).append(name)
    return out


def finish(mod, size=None, out=None, samples=32):
    """Paint the asset down. Moving parts are painted in their open pose and put back where they were
    drawn. Returns the finished objects, the main mesh first; they live in collection
    JamNova_<slug>-final and share the texture <slug>.png."""
    mod = module(mod)
    out = out or getattr(mod, "TEXTURE", 1024)
    size = size or getattr(mod, "PAINT", out * 2)
    obs = objects(mod)
    names = [o.name.split("_", 1)[1] for o in obs]
    posed = {}
    for i, (ob, name) in enumerate(zip(obs, names)):
        label = _label_of(mod, name)
        if label:
            m = pose(_moving(mod)[label])
            if m != Matrix.Identity(4):
                posed[i] = m
                ob.matrix_world = m @ ob.matrix_world
    bpy.context.view_layer.update()
    clear = ["*Glass*"] + [q for entry in _moving(mod).values() if entry.get("glass") for q in entry["parts"]]
    weights = {**getattr(mod, "WEIGHTS", {}), "*Glass*": 0.5, "Neon*": 0.3}
    try:
        p = jp.Painter(obs, mod.PREFIX, atlas(mod), size=size, scale=1.0, weights=weights, samples=samples, margin=getattr(mod, "MARGIN", MARGIN), clear=clear,
                       edges=getattr(mod, "EDGES", "angle"))
    finally:
        for i, m in posed.items():
            obs[i].matrix_world = m.inverted() @ obs[i].matrix_world
        bpy.context.view_layer.update()
    # the joined mesh takes the first part's origin, which a posed part has moved: put the mesh, and what
    # every texel knows of its place, into the world's own coordinates
    w = p.ob.matrix_world.copy()
    if w != Matrix.Identity(4):
        wm = np.array(w)
        p.P = p.P @ wm[:3, :3].T + wm[:3, 3]
        p.N = p.N @ wm[:3, :3].T
        p.ob.data.transform(w)
        p.ob.matrix_world = Matrix.Identity(4)
        p.ob.data.update()
    # every texel is told where it lies with the part closed, so pictures and paint are placed by the script's own numbers
    for i, m in posed.items():
        mine = p.id == i
        if mine.any():
            inv = np.array(m.inverted())
            P = p.P[mine]
            p.P[mine] = P @ inv[:3, :3].T + inv[:3, 3]
            p.N[mine] = p.N[mine] @ inv[:3, :3].T
    mod.paint(p, mod.make())
    if getattr(mod, "GLOW", False):
        glow = getattr(p, "glow", None)
        soft.glow_mask(p, lit(p) if glow is None else glow, folder(mod), mod.SLUG, out=out)
    _home(p, posed)
    made = p.finish(folder(mod), mod.SLUG, out=out, split=_split(mod, p.names), collection=f"JamNova_{mod.SLUG}-final")
    for ob in list(made):                                   # a moving part's mesh takes its label's name, even where a source part had it
        base, _, tail = ob.name.rpartition(".")
        if base and tail.isdigit():
            other = bpy.data.objects.get(base)
            if other is not None and other is not ob:
                other.name = base + "_src"
            ob.name = base
    bpy.context.view_layer.update()
    knife = getattr(mod, "CUT", None)
    if knife is not None:                                   # a cuttable: the pieces shade as the whole does
        got = final(mod)
        knife.match_normals(next(o for o in got if o.name == mod.PREFIX), [o for o in got if o.name.startswith(mod.PREFIX + "_P")])
    return made


def _home(p, posed):
    """Put the posed parts' points (and their normals, where the mesh carries its own) back where they were drawn."""
    if not posed:
        return
    mesh = p.ob.data
    of_vertex = p._of_vertex()
    co = bake._positions(mesh).astype(np.float64)
    normals = None
    if mesh.has_custom_normals:
        normals = np.array([c.vector[:] for c in mesh.corner_normals], dtype=np.float64)
        loops = np.empty(len(mesh.loops), dtype=np.int32)
        mesh.loops.foreach_get("vertex_index", loops)
    for i, m in posed.items():
        inv = np.array(m.inverted())
        mine = of_vertex == i
        co[mine] = co[mine] @ inv[:3, :3].T + inv[:3, 3]
        if normals is not None:
            lm = mine[loops]
            normals[lm] = normals[lm] @ inv[:3, :3].T
    mesh.vertices.foreach_set("co", co.astype(np.float32).ravel())
    if normals is not None:
        mesh.normals_split_custom_set([tuple(n) for n in normals])
    mesh.update()


def manifest(mod):
    """What a programmer needs to know about the finished asset, as a dict (and written beside the export)."""
    mod = module(mod)
    obs = final(mod)
    pts = np.array([o.matrix_world @ Vector(c) for o in obs for c in o.bound_box])
    lo, hi = pts.min(axis=0), pts.max(axis=0)
    meshes = []
    for o in obs:
        b = np.array([o.matrix_world @ Vector(c) for c in o.bound_box])
        label = o.name[len(mod.PREFIX) + 1:] if o.name != mod.PREFIX else ""
        entry = {"name": o.name, "triangles": triangles([o]), "min": [round(float(v), 4) for v in b.min(axis=0)], "max": [round(float(v), 4) for v in b.max(axis=0)]}
        entry["centre"] = [round(float(v), 4) for v in (b.min(axis=0) + b.max(axis=0)) / 2]
        if label.startswith("NeonGlow"):
            entry["role"] = "neon"
            entry["colour"] = list(getattr(mod, "NEON", {}).get(label[8:], (1, 1, 1)))
        elif label == "GlassPane":
            entry["role"], entry["transparency"] = "glass", getattr(mod, "GLASS", 0.5)
        elif label in _moving(mod):
            e = _moving(mod)[label]
            entry["role"] = "module" if "place" in e else "moving"       # a module of a set: placed on its own (`place` is its placement point)
            if "place" in e:
                entry["place"] = list(e["place"])
            for k in ("at", "axis", "range", "note", "of"):               # (`shift` is only the pose a part is painted in)
                if k in e:
                    entry["hinge" if k == "at" else k] = list(e[k]) if isinstance(e[k], (tuple, list)) else e[k]
            if e.get("glass"):
                entry["transparency"] = getattr(mod, "GLASS", 0.5)
        else:
            entry["role"] = "main"
        meshes.append(entry)
    return {"slug": mod.SLUG, "family": mod.FAMILY, "prefix": mod.PREFIX, "info": getattr(mod, "INFO", {}),
            "units": "studs; x right, y back (Roblox -Z after import), z up; the origin is the asset's placement point",
            "min": [round(float(v), 4) for v in lo], "max": [round(float(v), 4) for v in hi], "size": [round(float(v), 4) for v in hi - lo],
            "triangles": triangles(obs), "texture": getattr(mod, "TEXTURE", 1024), "glow_mask": bool(getattr(mod, "GLOW", False)),
            "attach": getattr(mod, "ATTACH", {}), "meshes": meshes}


def export(mod):
    """The finished asset as a raw GLB (texture inside) and its manifest, ready for `jamnova prep --keep-parts`."""
    mod = module(mod)
    base = os.path.join(ROOT, "assets", "generated", "blender", mod.SLUG)
    path = bake.export_glb(final(mod), os.path.join(base, f"{mod.SLUG}.glb"), tangents=False)
    with open(os.path.join(base, f"{mod.SLUG}.props.json"), "w") as f:
        json.dump(manifest(mod), f, indent=1)
    return path


# --------------------------------------------------------------------------- pictures
VIEWS = [("front left", (-0.85, -1.25, 0.70)), ("front", (0.0, -1.6, 0.45)), ("front right", (0.95, -1.1, 0.6)),
         ("side", (1.6, 0.0, 0.35)), ("back", (0.6, 1.5, 0.6)), ("from above", (0.0, -0.6, 1.6))]


def shots(mod, views=None, size=640, source=False, light="FLAT", glass_alpha=0.30, radius=None, scratch=None, centre=None, opened=False, only=None):
    """Pictures of the asset (finished, or its source parts) from named directions, one array each.
    Light "FLAT" shows the texture exactly as painted, near what a game shows; "STUDIO" shades the
    form. `opened` shows moving parts in their open pose. `only` keeps objects whose names match."""
    import jamnova_session as jses
    mod = module(mod)
    obs = objects(mod) if source else final(mod)
    if only:
        obs = [o for o in obs if any(fnmatch.fnmatch(o.name, q) for q in only)]
    kept, moved = {}, []
    for ob in obs:
        if "Glass" in ob.name and ob.data.materials:
            kept[ob] = ob.data.materials[0]
            clear = kept[ob].copy()
            clear.diffuse_color = (*clear.diffuse_color[:3], glass_alpha)
            ob.data.materials[0] = clear
    if opened:
        for ob in obs:
            name = ob.name[len(mod.PREFIX) + 1:]
            label = name if name in _moving(mod) else _label_of(mod, name)
            if label:
                m = pose(_moving(mod)[label])
                ob.matrix_world = m @ ob.matrix_world
                moved.append((ob, m))
        bpy.context.view_layer.update()
    try:
        pts = np.array([o.matrix_world @ Vector(c) for o in obs for c in o.bound_box])
        lo, hi = pts.min(axis=0), pts.max(axis=0)
        radius = radius or getattr(mod, "RADIUS", None) or float(np.linalg.norm(hi - lo)) / 2 * 0.92
        centre = centre or getattr(mod, "CENTRE", None)
        scratch = os.path.join(scratch or RUN, f"_shots_{mod.SLUG}")
        os.makedirs(scratch, exist_ok=True)
        return jses._shots(obs, [d for _, d in views or getattr(mod, "VIEWS", VIEWS)], "material", size, Vector(centre) if centre else (lo + hi) / 2, radius, scratch, light=light)
    finally:
        for ob, m in moved:
            ob.matrix_world = m.inverted() @ ob.matrix_world
        for ob, mat in kept.items():
            clear = ob.data.materials[0]
            ob.data.materials[0] = mat
            bpy.data.materials.remove(clear)
        bpy.context.view_layer.update()


def look(mod, path, views=None, per_row=3, **kw):
    """The same pictures as one sheet, each with its view's name."""
    import jamnova_session as jses
    mod = module(mod)
    views = views or getattr(mod, "VIEWS", VIEWS)
    got = shots(mod, views, scratch=os.path.dirname(path), **kw)
    rows = [got[i:i + per_row] for i in range(0, len(got), per_row)]
    return jses._sheet(rows, [[v[0] for v in views[i:i + per_row]] for i in range(0, len(views), per_row)], path)


def company(mod):
    """Bring in the approved assets this one is used with (module-level `WITH`), where they would
    stand: `WITH = [dict(slug="desk-tier-01-v3", at=(0, 2.6, 0), yaw=0)]`, or `attach="Camera"` in
    place of `at` to stand it on one of the asset's own attach points. They are read from
    assets/roblox-ready (the exports the game uses) and are for pictures only. Returns the objects."""
    mod = module(mod)
    out = []
    for entry in getattr(mod, "WITH", []) or []:
        path = os.path.join(ROOT, "assets", "roblox-ready", entry["slug"], entry["slug"] + ".glb")
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=path)
        new = [o for o in bpy.data.objects if o not in before]
        at_ = entry.get("at") or mod.ATTACH[entry["attach"]]["at"]
        yaw = entry.get("yaw", mod.ATTACH[entry["attach"]].get("yaw", 0.0) if "attach" in entry else 0.0)
        m = Matrix.Translation(Vector(at_)) @ Matrix.Rotation(math.radians(yaw), 4, "Z")
        for o in new:
            if o.parent is None:
                o.matrix_world = m @ o.matrix_world
        out += [o for o in new if o.type == "MESH"]
    bpy.context.view_layer.update()
    return out


def look_with(mod, path, views=None, size=640, per_row=3):
    """The finished asset in company (`company`), as one sheet."""
    import jamnova_session as jses
    mod = module(mod)
    obs = final(mod) + company(mod)
    views = views or getattr(mod, "VIEWS_WITH", None) or getattr(mod, "VIEWS", VIEWS)
    pts = np.array([o.matrix_world @ Vector(c) for o in obs for c in o.bound_box])
    lo, hi = pts.min(axis=0), pts.max(axis=0)
    scratch = os.path.join(os.path.dirname(path), f"_shots_{mod.SLUG}_with")
    os.makedirs(scratch, exist_ok=True)
    got = jses._shots(obs, [d for _, d in views], "material", size, (lo + hi) / 2, float(np.linalg.norm(hi - lo)) / 2 * 0.92, scratch, light="FLAT")
    rows = [got[i:i + per_row] for i in range(0, len(got), per_row)]
    return jses._sheet(rows, [[v[0] for v in views[i:i + per_row]] for i in range(0, len(views), per_row)], path)


def inspect(mod, texture=None):
    """`jamnova_inspect` on the finished asset as exported (moving parts closed). Returns (report, text)."""
    import jamnova_inspect as ji
    mod = module(mod)
    obs = final(mod)
    # A set is drawn as a strip of modules many studs long, and the inspection's "one plane" tolerance grows
    # with the size of what it is given. Each module is seen on its own in the game, so a set is judged
    # with the tolerance of an asset 12 studs across (0.008), not of the whole strip.
    is_set = any("place" in e for e in getattr(mod, "MOVING", {}).values()) if isinstance(getattr(mod, "MOVING", None), dict) else \
        any("place" in e for e in getattr(mod, "MOVING", []) if isinstance(e, dict))
    r = ji.inspect(obs, texture=texture or getattr(mod, "TEXTURE", 1024), gap=12 / 1500 if is_set else None)
    return r, ji.text(r, mod.SLUG)
