"""JamNova session: an asset worked on in steps, in the Blender that is open.

The other modules build. This one is for working the way an artist does: make a move, look,
correct one place, try an alternative, go back. It is a choice, not a requirement. A part that
is clear in the head is still quickest written whole, as a script; a form that has to be found
by looking is better found in steps. Both end as the same thing, a script that builds the asset.

    s = Session("reflex-camera")        attach to (or start) a session in this Blender file
    s.step("block out the body", code)  run a piece of code as the next step, and keep it
    s.undo()                            take the last step back
    s.checkpoint("blocked")             give the present state a name
    s.restore("blocked")                go back to a named state; the journal goes back with it
    s.checkpoints()                     the named states there are
    s.look(...)                         a picture of the work as it stands
    s.outside(code)                     bring in a reference to stand beside the work: not the
                                        session's, not in the journal, left alone by going back
    s.compare("before", "now")          the same views of two or more states, side by side
    s.overlay(picture, view)            the work and a reference picture laid over each other
    s.find_view(picture)                the view from which the work best matches a picture
    s.section(point, normal)            the profile of a cut through the work
    s.measure(a, b)                     distances between points and objects, or along a ray
                                        (these four only look: optional aids, never required)
    s.rebuild()                         make the file what the journal says (after editing the
                                        journal by hand, or in a new Blender)
    s.verify()                          replay the journal in a clean background Blender and
                                        compare the result with what is here

The journal (`journal.py` in the session's folder) is the asset's build script, written a step
at a time. Each `# %%` cell is a step; the `setup` cell runs before every step and holds the
imports and any numbers the steps share. Every step runs on its own, so it finds what earlier
steps made by name: `Surface.of("Body")`, `Clay.of("Grip")`, `bpy.data.objects["Lens"]`. That is
what makes going back possible, and it is all "opening existing geometry" needs.

The journal is the truth and the Blender file is a copy of it. So:
  - a step that fails leaves no trace: the file is put back as it was;
  - the file may not be changed between steps except by a step (it is checked, and said);
  - editing the journal by hand and calling `rebuild()` re-runs only from the first step that
    changed: change a proportion early on, and the later corrections are made again on top;
  - `verify()` proves the journal alone reproduces the geometry, materials and object state.

What a session owns is everything in the file that was not there when it started: objects,
meshes, materials, images, collections. Anything already in the file (a reference model, a
picture) is left alone, and is not part of the asset. One session to a Blender file. A
checkpoint holds what is in the Blender file; a file a step writes to disk is not taken back.

Alternatives. Give a state a name, try one form, name it, `restore` the first, try another,
name it, and `compare` the names: same views, same scale, one row each. `restore` the one to
keep. The others stay as checkpoints, each with the journal that made it.

`replay(journal)` runs a journal in the file that is open: an asset's build script calls it.
Tests: pipeline/blender/tests/test_session.py.
"""
import hashlib
import json
import linecache
import math
import os
import pickle
import re
import shutil
import subprocess
import sys
import tempfile
import time
import traceback

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from jamnova_surface import TAG_LAYER, WRITTEN, digest  # noqa: E402

KINDS = ("objects", "meshes", "curves", "materials", "images", "collections", "node_groups", "textures", "lights", "cameras")
MARK = "jn_session"            # a text in the Blender file: which session it holds and what was there before it
KEPT = 8                       # how many of the latest steps keep their own stored state, for going back at once
CELL = re.compile(r"^# %% ?(.*)$", re.M)
HEAD = '''"""Journal of {name}: how it was made, one step at a time.

Each `# %%` cell is a step. `setup` runs before every step, and every step runs on its own:
what earlier steps made is found by name. `jamnova_session.replay(<this file>)` builds it again.
"""
'''
SETUP = '''import math

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

import jamnova_bake as bake
import jamnova_kit as kit
from jamnova_organic import Clay, ball, capsule, ellipsoid, limb
from jamnova_surface import Surface
'''
VIEWS = {"front": (0, -1, 0), "back": (0, 1, 0), "right": (1, 0, 0), "left": (-1, 0, 0), "top": (0, 0, 1),
         "bottom": (0, 0, -1), "three_quarter": (0.8, -1, 0.55), "three_quarter_back": (-0.8, 1, 0.55)}
BACKDROP = (0.17, 0.18, 0.20)
_MIX = np.random.default_rng(7).uniform(-1.0, 1.0, (8, 12))      # fixed blends of a mesh's columns


# ---------------------------------------------------------------------- the journal
def _parse(text):
    """A journal's text as (head, setup, [(title, code)])."""
    parts = CELL.split(text)
    cells = [(parts[i].strip(), parts[i + 1].strip("\n")) for i in range(1, len(parts), 2)]
    setup = "\n".join(body for title, body in cells if title == "setup")
    steps = [(re.sub(r"^\d+[:.]?\s*", "", title), body) for title, body in cells if title != "setup"]
    return parts[0], setup, steps


def _compose(head, setup, steps):
    out = [head.rstrip("\n"), "", "# %% setup", setup.strip("\n"), ""]
    for i, (title, code) in enumerate(steps, 1):
        out += ["", f"# %% {i}: {title}", code.strip("\n"), ""]
    return "\n".join(out)


def _run(setup, code, label, folder):
    """Run one step: the setup, then its code, with nothing left over from any other step."""
    scope = {"__name__": "__journal__", "ROOT": ROOT, "SESSION": folder}
    for source, name in ((setup, "<setup>"), (code, label)):
        linecache.cache[name] = (len(source), None, source.splitlines(True), name)     # so an error shows its line
        exec(compile(source, name, "exec"), scope)
    if bpy.context.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    bpy.context.view_layer.update()


def replay(journal, upto=None):
    """Run a journal's steps, in order, in the Blender file that is open. This is a session's
    journal used as a build script. Returns how many steps ran."""
    _, setup, steps = _parse(open(journal, encoding="utf-8").read())
    steps = steps if upto is None else steps[:upto]
    for i, (title, code) in enumerate(steps, 1):
        _run(setup, code, f"<step {i}: {title}>", os.path.dirname(os.path.abspath(journal)))
    return len(steps)


# ---------------------------------------------------------------------- what is in the file
def _blocks():
    """Every datablock of the kinds a session keeps, as (kind, block). The toolkit's own
    temporaries, render results and linked libraries are not anyone's."""
    for kind in KINDS:
        for block in getattr(bpy.data, kind):
            if block.library is None and not block.name.startswith("_jn_") and not (kind == "images" and block.source == "VIEWER"):
                yield kind, block


def _mark():
    text = bpy.data.texts.get(MARK)
    return json.loads(text.as_string()) if text is not None else None


def _set_mark(mark):
    text = bpy.data.texts.get(MARK) or bpy.data.texts.new(MARK)
    text.clear()
    text.write(json.dumps(mark))


def _key(setup, steps):
    return hashlib.sha1(json.dumps([setup, [code for _, code in steps]]).encode()).hexdigest()


# ---------------------------------------------------------------------- describing a state
def _plain(value):
    """A Blender value as plain numbers, text and lists."""
    if isinstance(value, bpy.types.ID):
        return {"is": value.name}
    if hasattr(value, "to_dict"):
        return _plain(value.to_dict())
    if isinstance(value, dict):
        return {str(k): _plain(v) for k, v in value.items()}
    if isinstance(value, (str, bool, int, float)) or value is None:
        return value
    if isinstance(value, (set, frozenset)):
        return sorted(_plain(v) for v in value)
    if hasattr(value, "__len__"):
        return [_plain(v) for v in value]
    return repr(value)


def _settings(block, skip=()):
    """The plain settings of a Blender struct: its own numbers, switches and choices."""
    out = {}
    for prop in block.bl_rna.properties:
        if prop.identifier in skip or prop.identifier == "rna_type" or prop.is_readonly or prop.type in {"POINTER", "COLLECTION"}:
            continue
        out[prop.identifier] = _plain(getattr(block, prop.identifier))
    return out


_NODE_LAYOUT = ("name", "label", "location", "location_absolute", "width", "height", "select", "hide", "color",
                "use_custom_color", "show_options", "show_preview", "show_texture", "warning_propagation")
_ID_NOISE = ("name", "use_fake_user", "use_extra_user", "tag")


def _mesh_state(mesh, arrays):
    n = len(mesh.vertices)
    co = np.empty(n * 3, dtype=np.float32)
    mesh.vertices.foreach_get("co", co)
    co = co.reshape(n, 3)
    state = {"digest": digest(mesh), "points": n, "faces": len(mesh.polygons), "triangles": len(mesh.loops) - 2 * len(mesh.polygons),
             "low": [float(v) for v in co.min(axis=0)] if n else None, "high": [float(v) for v in co.max(axis=0)] if n else None,
             "materials": [m.name if m else None for m in mesh.materials],
             "attributes": sorted(f"{a.name}:{a.domain}:{a.data_type}" for a in mesh.attributes if not a.name.startswith("."))}
    if arrays and len(mesh.loops):
        corner = np.empty(len(mesh.loops), dtype=np.int32)
        mesh.loops.foreach_get("vertex_index", corner)
        normal = np.empty(len(mesh.loops) * 3, dtype=np.float32)
        mesh.corner_normals.foreach_get("vector", normal)
        uv = np.zeros(len(mesh.loops) * 2, dtype=np.float32)
        if mesh.uv_layers.active is not None:
            mesh.uv_layers.active.uv.foreach_get("vector", uv)
        state["_rows"] = np.hstack([co[corner], normal.reshape(-1, 3), uv.reshape(-1, 2)]).astype(np.float64)
        ends = np.empty(len(mesh.edges) * 2, dtype=np.int32)
        mesh.edges.foreach_get("vertices", ends)
        hard = np.empty(len(mesh.edges), dtype=bool)
        mesh.edges.foreach_get("use_edge_sharp", hard)
        ends = ends.reshape(-1, 2)[hard]
        state["_hard"] = ((co[ends[:, 0]] + co[ends[:, 1]]) / 2).astype(np.float64)
        centre = np.empty(len(mesh.polygons) * 3, dtype=np.float32)
        mesh.polygons.foreach_get("center", centre)
        named = np.zeros(len(mesh.polygons), dtype=np.int32)
        if mesh.attributes.get(TAG_LAYER) is not None:
            mesh.attributes[TAG_LAYER].data.foreach_get("value", named)
        state["_names"] = np.hstack([centre.reshape(-1, 3), named[:, None]]).astype(np.float64)
    return state


def _object_state(ob, scene):
    return {"type": ob.type, "data": ob.data.name if ob.data is not None else None,
            "matrix": [float(v) for row in ob.matrix_world for v in row],
            "parent": ob.parent.name if ob.parent is not None else None,
            "in": sorted("/" if c == scene.collection else c.name for c in ob.users_collection),
            "slots": [slot.material.name if slot.material else None for slot in ob.material_slots],
            "modifiers": [[m.type, m.name, _settings(m, ("name", "show_expanded", "is_active"))] for m in ob.modifiers],
            "properties": {key: _plain(value) for key, value in ob.items()},
            "hidden": [ob.hide_viewport, ob.hide_render]}


def _material_state(material):
    state = {"settings": _settings(material, _ID_NOISE), "nodes": {}, "links": []}
    tree = material.node_tree
    if tree is not None:
        for node in tree.nodes:
            entry = {"type": node.bl_idname, "settings": _settings(node, _NODE_LAYOUT),
                     "inputs": {s.identifier: _plain(s.default_value) for s in node.inputs if hasattr(s, "default_value") and not s.is_linked}}
            if hasattr(node, "image"):
                entry["image"] = node.image.name if node.image is not None else None
            state["nodes"][node.name] = entry
        state["links"] = sorted([l.from_node.name, l.from_socket.identifier, l.to_node.name, l.to_socket.identifier] for l in tree.links)
    return state


def _image_state(image, arrays):
    w, h = image.size
    state = {"size": [w, h], "colour_space": image.colorspace_settings.name, "pixels": None}
    if w and h:
        px = np.empty(w * h * 4, dtype=np.float32)
        image.pixels.foreach_get(px)
        px = np.clip(np.rint(px.reshape(-1, 4) * 255.0), 0, 255).astype(np.uint8)
        px = px if image.depth in (32, 64, 128) else px[:, :3]          # an image with no alpha has none worth comparing
        state["pixels"] = hashlib.sha1(px.tobytes()).hexdigest()
        if arrays:
            state["_pixels"] = px
    return state


def fingerprint(blocks, arrays=False):
    """Everything these datablocks are, as plain data: each object's place, parent, collections,
    materials, modifiers and properties; each mesh, point for point; each material's settings
    and nodes; each image's pixels. `digest` is one code for all of it: two states with the same
    code are the same. With `arrays`, the meshes and images also carry what `differences` needs
    to compare two states that should match but were not made in the same Blender."""
    scene = bpy.context.scene
    bpy.context.view_layer.update()          # an object moved a moment ago is read where it is, not where it was
    out = {"objects": {}, "meshes": {}, "materials": {}, "images": {}, "collections": {}, "other": []}
    for kind, block in blocks:
        if kind == "objects":
            out["objects"][block.name] = _object_state(block, scene)
        elif kind == "meshes":
            out["meshes"][block.name] = _mesh_state(block, arrays)
        elif kind == "materials":
            out["materials"][block.name] = _material_state(block)
        elif kind == "images":
            out["images"][block.name] = _image_state(block, arrays)
        elif kind == "collections":
            out["collections"][block.name] = {"objects": sorted(o.name for o in block.objects), "children": sorted(c.name for c in block.children)}
        else:
            out["other"].append(f"{kind}/{block.name}")
    out["other"].sort()
    out["digest"] = hashlib.sha1(json.dumps(_bare(out), sort_keys=True).encode()).hexdigest()
    return out


def _bare(value):
    """A fingerprint without its arrays."""
    if isinstance(value, dict):
        return {k: _bare(v) for k, v in value.items() if not k.startswith("_")}
    return value


def _unlike(x, y, tolerance, path="", skip=()):
    """Where two plain structures differ; numbers within `tolerance` count as alike."""
    if isinstance(x, dict) and isinstance(y, dict):
        out = []
        for key in sorted(set(x) | set(y)):
            if key in skip or key.startswith("_"):
                continue
            if key not in x or key not in y:
                out.append(f"{path}/{key}: only {'here' if key in x else 'in the other'}")
            else:
                out += _unlike(x[key], y[key], tolerance, f"{path}/{key}", skip)
        return out
    if isinstance(x, list) and isinstance(y, list):
        if len(x) != len(y):
            return [f"{path}: {len(x)} entries here, {len(y)} in the other"]
        return [d for i, (p, q) in enumerate(zip(x, y)) for d in _unlike(p, q, tolerance, f"{path}[{i}]", skip)]
    if isinstance(x, float) and isinstance(y, (int, float)) or isinstance(y, float) and isinstance(x, (int, float)):
        return [] if abs(x - y) <= tolerance else [f"{path}: {x:.6g} here, {y:.6g} in the other"]
    return [] if x == y else [f"{path}: {x!r} here, {y!r} in the other"]


def differences(here, other, tolerance=1e-5):
    """What differs between two fingerprints made with `arrays=True`, as (differences, notes).
    No differences means the same objects with the same placement and settings, the same
    geometry (points and UVs within `tolerance` studs, normals within 0.001), the same
    materials and the same pixels. A mesh may hold its points in another order (the toolkit
    walks sets, so the order is not the same from run to run); that is a note, not a difference."""
    if here["digest"] == other["digest"]:
        return [], ["identical, value for value and in the same order"]
    out, notes = [], []
    for kind in ("objects", "materials", "collections"):
        out += _unlike(here[kind], other[kind], max(tolerance, 1e-6), kind, skip=(WRITTEN,))
    out += _unlike(here["other"], other["other"], tolerance, "other")
    for kind in ("meshes", "images"):
        for name in sorted(set(here[kind]) | set(other[kind])):
            if name not in here[kind] or name not in other[kind]:
                out.append(f"{kind}/{name}: only {'here' if name in here[kind] else 'in the other'}")
    for name in sorted(set(here["meshes"]) & set(other["meshes"])):
        a, b = here["meshes"][name], other["meshes"][name]
        if a["digest"] == b["digest"]:
            continue
        found = _unlike(a, b, tolerance, f"meshes/{name}", skip=("digest", "low", "high"))
        if not found and "_rows" in a and "_rows" in b:
            columns = (("_rows", (("points", slice(0, 3), tolerance), ("normals", slice(3, 6), 1e-3), ("UVs", slice(6, 8), tolerance))),
                       ("_hard", (("hard edges", slice(0, 3), tolerance),)), ("_names", (("named faces", slice(0, 4), tolerance),)))
            for key, parts in columns:
                p, q = a[key], b[key]
                if p.shape != q.shape:
                    found.append(f"meshes/{name}: {key[1:]} {p.shape[0]} here, {q.shape[0]} in the other")
                    continue
                if not len(p):
                    continue
                gaps = np.abs(np.sort(p, axis=0) - np.sort(q, axis=0)).max(axis=0)
                for what, cols, limit in parts:
                    if gaps[cols].max() > limit:
                        found.append(f"meshes/{name}: {what} differ by up to {gaps[cols].max():.6f}")
                mix = _MIX[:p.shape[1]]
                if not found and np.abs(np.sort(p @ mix, axis=0) - np.sort(q @ mix, axis=0)).max() > 8 * max(tolerance, 1e-3):
                    found.append(f"meshes/{name}: the same values, differently combined")
        out += found
        if not found:
            notes.append(f"meshes/{name}: the same geometry, with its points in another order")
    for name in sorted(set(here["images"]) & set(other["images"])):
        a, b = here["images"][name], other["images"][name]
        found = _unlike(a, b, tolerance, f"images/{name}", skip=("pixels",))
        if not found and a["pixels"] != b["pixels"]:
            if "_pixels" not in a or "_pixels" not in b:
                found.append(f"images/{name}: pixels differ")
            else:
                gap = np.abs(a["_pixels"].astype(np.int16) - b["_pixels"].astype(np.int16))
                if gap.max() > 1:
                    found.append(f"images/{name}: pixels differ by up to {int(gap.max())} of 255 ({(gap.max(axis=1) > 1).mean():.2%} of them)")
                else:
                    notes.append(f"images/{name}: pixels agree to within 1 of 255")
        out += found
    return out, notes


def _extent(state, names=None):
    """The box round the mesh objects of a fingerprint, in the scene: (low, high), or None."""
    low, high = np.full(3, np.inf), np.full(3, -np.inf)
    for name, ob in state["objects"].items():
        mesh = state["meshes"].get(ob["data"]) if ob["type"] == "MESH" else None
        if mesh is None or mesh["low"] is None or not ob["in"] or (names is not None and name not in names):
            continue
        m = np.array(ob["matrix"]).reshape(4, 4)
        l, h = mesh["low"], mesh["high"]
        corners = np.array([[x, y, z, 1.0] for x in (l[0], h[0]) for y in (l[1], h[1]) for z in (l[2], h[2])]) @ m.T
        low, high = np.minimum(low, corners[:, :3].min(axis=0)), np.maximum(high, corners[:, :3].max(axis=0))
    return (low.tolist(), high.tolist()) if np.isfinite(low).all() else None


def _lines(state):
    """One code per object for everything about it (its mesh included), and what to say of it."""
    out = {}
    for name, ob in state["objects"].items():
        mesh = state["meshes"].get(ob["data"]) if ob["type"] == "MESH" else None
        code = hashlib.sha1(json.dumps([_bare(ob), _bare(mesh)], sort_keys=True).encode()).hexdigest()
        box = _extent({"objects": {name: ob}, "meshes": state["meshes"]})
        size = " x ".join(f"{b - a:.2f}" for a, b in zip(*box)) if box else ""
        out[name] = (code, mesh["triangles"] if mesh else 0, size)
    return out


def _changes(before, after):
    a, b = _lines(before), _lines(after)
    rows = []
    for name in sorted(set(a) | set(b)):
        if name not in b:
            rows.append(f"  - {name}: removed")
        elif name not in a:
            rows.append(f"  + {name}: {b[name][1]:,} triangles, {b[name][2]}")
        elif a[name][0] != b[name][0]:
            was = f"{a[name][1]:,} to " if a[name][1] != b[name][1] else ""
            size = b[name][2] if a[name][2] == b[name][2] else f"{a[name][2]} to {b[name][2]}"
            rows.append(f"  ~ {name}: {was}{b[name][1]:,} triangles, {size}")
    other = [f"  {mark} {kind} {name}" for kind in ("materials", "images") for mark, names in
             (("+", set(after[kind]) - set(before[kind])), ("-", set(before[kind]) - set(after[kind])),
              ("~", {n for n in set(after[kind]) & set(before[kind]) if _bare(after[kind][n]) != _bare(before[kind][n])}))
             for name in sorted(names)]
    total = sum(v[1] for v in b.values())
    return "\n".join(rows + other + [f"  now {len(b)} objects, {total:,} triangles" if rows or other else "  nothing changed"])


# ---------------------------------------------------------------------- pictures
def _read_image(path):
    image = bpy.data.images.load(path)
    try:
        w, h = image.size
        px = np.empty(w * h * 4, dtype=np.float32)
        image.pixels.foreach_get(px)
        return px.reshape(h, w, 4)
    finally:
        bpy.data.images.remove(image)


def _shots(objects, views, mode, size, centre, radius, scratch, light="STUDIO", lens_mm=None):
    """One picture per view of these objects alone, each (size, size, 3) with row 0 at the
    bottom, all from the same distance. They are rendered in a scene of their own, so nothing
    in the scene on screen is selected, hidden or re-rendered, and it works with no window.
    `light` "STUDIO" shades the form (and shows a painted texture about half as bright as it is);
    "FLAT" shows colours exactly as painted, with no light of the viewer's. `lens_mm` (mm, on a 36 mm
    sensor) shoots in perspective from the distance that frames the work, for matching a photograph
    or a painting in perspective; the default, None, is the orthographic view."""
    if mode not in ("solid", "material", "wire"):
        raise ValueError('mode is "solid" (form alone, one grey), "material" (colours and textures) or "wire" (edges over the form)')
    scene = bpy.data.scenes.new("_jn_look")
    lens = bpy.data.cameras.new("_jn_look")
    camera = bpy.data.objects.new("_jn_look", lens)
    wires = []
    try:
        for ob in objects:
            scene.collection.objects.link(ob)
            if mode == "wire" and ob.type == "MESH":
                wire = ob.copy()
                wire.name = "_jn_look_wire"
                frame = wire.modifiers.new("_jn_look", "WIREFRAME")
                frame.thickness, frame.use_replace, frame.use_even_offset, frame.offset = radius * 0.006, True, False, 0.0
                wire.color = (0.02, 0.02, 0.02, 1.0)
                scene.collection.objects.link(wire)
                wires.append(wire)
        scene.collection.objects.link(camera)
        scene.camera = camera
        lens.type, lens.ortho_scale, lens.clip_start, lens.clip_end = "ORTHO", radius * 2.0, radius * 0.01, radius * 10.0
        away = radius * 4.0
        if lens_mm is not None:
            away = radius * float(lens_mm) / lens.sensor_width * 2.0
            lens.type, lens.lens, lens.sensor_fit, lens.clip_end = "PERSP", float(lens_mm), "HORIZONTAL", away + radius * 10.0
        render = scene.render
        render.engine = "BLENDER_WORKBENCH"
        render.resolution_x = render.resolution_y = size
        render.resolution_percentage = 100
        render.film_transparent = True
        render.image_settings.file_format, render.image_settings.color_mode = "PNG", "RGBA"
        render.filepath = os.path.join(scratch, "_jn_shot.png")
        scene.view_settings.view_transform = "Standard"
        scene.display.render_aa = "8"
        shading = scene.display.shading
        shading.light, shading.show_cavity, shading.cavity_type = light, light != "FLAT", "BOTH"
        shading.show_shadows, shading.show_backface_culling = False, True     # a face turned inside out shows as a hole, as in Roblox
        shading.color_type = {"solid": "SINGLE", "material": "TEXTURE", "wire": "OBJECT"}[mode]
        shading.single_color = (0.8, 0.8, 0.8)
        out = []
        for view in views:
            eye = Vector(VIEWS[view] if isinstance(view, str) else view).normalized()
            camera.matrix_world = Matrix.Translation(Vector(centre) + eye * away) @ eye.to_track_quat("Z", "Y").to_matrix().to_4x4()
            bpy.ops.render.render(write_still=True, scene=scene.name)
            shot = _read_image(render.filepath)
            out.append(shot[..., :3] * shot[..., 3:] + np.array(BACKDROP, dtype=np.float32) * (1.0 - shot[..., 3:]))
        return out
    finally:
        for wire in wires:
            bpy.data.objects.remove(wire, do_unlink=True)
        bpy.data.objects.remove(camera, do_unlink=True)
        bpy.data.cameras.remove(lens)
        bpy.data.scenes.remove(scene)
        if os.path.exists(os.path.join(scratch, "_jn_shot.png")):
            os.remove(os.path.join(scratch, "_jn_shot.png"))


def _sheet(rows, labels, path, gap=6):
    """Rows of pictures as one image with a caption in each picture's corner."""
    import blf
    import imbuf

    size = rows[0][0].shape[0]
    across, down = max(len(r) for r in rows), len(rows)
    width, height = across * size + (across + 1) * gap, down * size + (down + 1) * gap
    canvas = np.empty((height, width, 3), dtype=np.float32)
    canvas[:] = np.array(BACKDROP, dtype=np.float32) * 0.55
    places = []
    for r, row in enumerate(rows):
        for c, shot in enumerate(row):
            x, y = gap + c * (size + gap), height - (r + 1) * (size + gap)          # row 0 of the image is its bottom
            canvas[y:y + size, x:x + size] = shot
            places.append((x, y, labels[r][c]))
    pixels = np.dstack([np.clip(np.rint(canvas * 255.0), 0, 255), np.full((height, width, 1), 255.0)]).astype(np.uint8)
    sheet = imbuf.new((width, height))
    with sheet.with_buffer(write=True) as buffer:
        np.asarray(buffer)[:] = pixels
    with blf.bind_imbuf(0, sheet):
        blf.size(0, max(11, size // 22))
        for x, y, text in places:
            for dx, dy, colour in ((1, -1, (0, 0, 0, 1)), (0, 0, (1, 1, 1, 1))):
                blf.color(0, *colour)
                blf.position(0, x + 8 + dx, y + size - max(11, size // 22) - 6 + dy, 0)
                blf.draw_buffer(0, text)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    imbuf.write(sheet, filepath=path)
    return path


def _name(view):
    return view.replace("_", " ") if isinstance(view, str) else "from " + ", ".join(f"{v:g}" for v in view)


# ---------------------------------------------------------------------- inspection aids (C102): overlay, section, measure
# Optional, read-only aids for looking. None of them steps, stores or changes the work.
def _silhouette(rgb, alpha=None, threshold=0.12):
    """Where the subject of a picture is: its alpha if it has one, else what differs from the
    colour of its border."""
    if alpha is not None and alpha.min() < 0.99:
        return alpha > 0.5
    border = np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]])
    return np.abs(rgb - np.median(border, axis=0)).max(axis=2) > threshold


def _box(mask):
    ys, xs = np.nonzero(mask)
    if not len(xs):
        return None
    return float(xs.min()), float(ys.min()), float(xs.max() + 1), float(ys.max() + 1)


def _place(picture, size, scale, shift):
    """`picture` resampled onto a size x size canvas: canvas pixel p shows picture pixel
    (p - shift) / scale (bilinear). Outside the picture is NaN."""
    h, w = picture.shape[:2]
    ys, xs = np.mgrid[0:size, 0:size].astype(np.float64)
    u, v = (xs + 0.5 - shift[0]) / scale - 0.5, (ys + 0.5 - shift[1]) / scale - 0.5
    inside = (u >= -0.5) & (u <= w - 0.5) & (v >= -0.5) & (v <= h - 0.5)
    u, v = np.clip(u, 0, w - 1), np.clip(v, 0, h - 1)
    x0, y0 = np.floor(u).astype(int), np.floor(v).astype(int)
    x1, y1 = np.minimum(x0 + 1, w - 1), np.minimum(y0 + 1, h - 1)
    fx, fy = (u - x0)[..., None], (v - y0)[..., None]
    out = (picture[y0, x0] * (1 - fx) * (1 - fy) + picture[y0, x1] * fx * (1 - fy)
           + picture[y1, x0] * (1 - fx) * fy + picture[y1, x1] * fx * fy)
    out[~inside] = np.nan
    return out


def _outline(mask):
    inner = mask.copy()
    inner[1:] &= mask[:-1]
    inner[:-1] &= mask[1:]
    inner[:, 1:] &= mask[:, :-1]
    inner[:, :-1] &= mask[:, 1:]
    return mask & ~inner


def _fit(work_mask, picture, threshold):
    """Lay the reference over the work: one uniform scale (its proportions are never stretched),
    the boxes of the two silhouettes matched in area and centred on each other."""
    size = work_mask.shape[0]
    ref_mask = _silhouette(picture[..., :3], picture[..., 3] if picture.shape[2] > 3 else None, threshold)
    a, b = _box(work_mask), _box(ref_mask)
    if a is None or b is None:
        raise ValueError("nothing was found to align: the work or the reference shows no subject "
                         "(for a reference on a busy background, give it a plain or transparent one, or align=False)")
    scale = math.sqrt(((a[2] - a[0]) * (a[3] - a[1])) / ((b[2] - b[0]) * (b[3] - b[1])))
    shift = ((a[0] + a[2]) / 2 - (b[0] + b[2]) / 2 * scale, (a[1] + a[3]) / 2 - (b[1] + b[3]) / 2 * scale)
    return scale, shift, ref_mask


def _agreement(work_mask, ref_mask):
    a, b = _box(work_mask), _box(ref_mask)
    aspect = lambda box: (box[2] - box[0]) / max(box[3] - box[1], 1e-9)
    union = (work_mask | ref_mask).sum()
    return {"aspect_work": round(aspect(a), 3), "aspect_reference": round(aspect(b), 3),
            "aspect_ratio": round(aspect(a) / aspect(b), 3),
            "overlap": round(float((work_mask & ref_mask).sum() / max(union, 1)), 3)}


def _nice(span):
    step = 10 ** math.floor(math.log10(max(span, 1e-9) / 6))
    return next(step * k for k in (1, 2, 5, 10) if span / (step * k) <= 10)


def _world_mesh(ob, depsgraph):
    """The object as the game will see it (modifiers applied), as a bmesh in world space."""
    bm = bmesh.new()
    evaluated = ob.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh()
    try:
        bm.from_mesh(mesh)
    finally:
        evaluated.to_mesh_clear()
    bm.transform(ob.matrix_world)
    return bm


def _tree(ob, depsgraph):
    from mathutils.bvhtree import BVHTree
    bm = _world_mesh(ob, depsgraph)
    try:
        return BVHTree.FromBMesh(bm), [v.co.copy() for v in bm.verts]
    finally:
        bm.free()


# ---------------------------------------------------------------------- the session
class Session:
    """A piece of work in the Blender file that is open: its journal, its stored states and its
    pictures live in `folder` (default: assets/blender/work/<name>/, which git ignores)."""

    def __init__(self, name, folder=None):
        self.name = name
        self.folder = os.path.abspath(folder or os.path.join(ROOT, "assets", "blender", "work", name))
        self.journal = os.path.join(self.folder, "journal.py")
        for sub in ("checkpoints", "looks"):
            os.makedirs(os.path.join(self.folder, sub), exist_ok=True)
        if not os.path.exists(self.journal):
            self._write(HEAD.format(name=name), SETUP, [])
        mark = _mark()
        if mark is not None and os.path.abspath(mark["folder"]) != self.folder:
            raise RuntimeError(f"this Blender file already holds the session in {mark['folder']}. A file holds one "
                               "session: open another Blender file for this one.")
        if mark is not None:
            self.baseline = set(mark["baseline"])
            return
        # A file this session has not been in: everything in it now is not the session's.
        self.baseline = {f"{kind}/{block.name}" for kind, block in _blocks()}
        _set_mark({"folder": self.folder, "baseline": sorted(self.baseline), "digest": None, "steps": None, "lines": {}})
        _, setup, steps = self._read()
        if steps:
            print(self.rebuild())                       # the journal has work this file does not hold yet
        else:
            self._keep(setup, [])

    # ------------------------------------------------------------------ journal and stored states
    def _read(self):
        return _parse(open(self.journal, encoding="utf-8").read())

    def _write(self, head, setup, steps):
        scratch = self.journal + ".part"
        with open(scratch, "w", encoding="utf-8") as fh:
            fh.write(_compose(head, setup, steps))
        os.replace(scratch, self.journal)

    def _paths(self, label):
        base = os.path.join(self.folder, "checkpoints", label)
        return base + ".blend", base + ".json"

    def _note(self, label):
        path = self._paths(label)[1]
        return json.load(open(path, encoding="utf-8")) if os.path.exists(path) else None

    def _stored(self):
        for file in sorted(os.listdir(os.path.join(self.folder, "checkpoints"))):
            if file.endswith(".json"):
                yield file[:-5], self._note(file[:-5])

    def owned(self):
        """What the session has made: every datablock in the file that was not there before it."""
        return [(kind, block) for kind, block in _blocks() if f"{kind}/{block.name}" not in self.baseline]

    def _links(self, owned):
        """Where the session's objects and collections hang in the scene, outside the session's
        own collections: a stored state is put back in the same places."""
        scene = bpy.context.scene
        mine = {block.name for kind, block in owned if kind == "collections"}
        links = {}
        for kind, block in owned:
            if kind == "objects":
                homes = ["/" if c == scene.collection else c.name for c in block.users_collection
                         if c == scene.collection or (c.name not in mine and c.name in bpy.data.collections)]
            elif kind == "collections":
                homes = (["/"] if scene.collection.children.get(block.name) == block else []) + \
                        [c.name for c in bpy.data.collections if c.name not in mine and c.children.get(block.name) == block]
            else:
                continue
            if homes:
                links[f"{kind}/{block.name}"] = homes
        return links

    def _save(self, label, owned, note):
        blend, path = self._paths(label)
        for kind, block in owned:                       # painted pixels live only in memory until an image is packed
            if kind == "images" and block.source == "GENERATED" and block.packed_file is None and block.has_data:
                block.pack()
        note = dict(note, links=self._links(owned), fake=[f"{kind}/{block.name}" for kind, block in owned if block.use_fake_user])
        if owned:
            bpy.data.libraries.write(blend, {block for _, block in owned}, fake_user=True, compress=True)
        elif os.path.exists(blend):
            os.remove(blend)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(note, fh)

    def _load(self, label):
        """Replace everything the session owns with a stored state."""
        blend, _ = self._paths(label)
        note = self._note(label)
        if note is None:
            raise ValueError(f"there is no stored state named {label!r}")
        bpy.data.batch_remove([block for _, block in self.owned()])
        if os.path.exists(blend):
            with bpy.data.libraries.load(blend, link=False) as (src, dst):
                listing = {kind: list(getattr(src, kind)) for kind in dir(src) if isinstance(getattr(src, kind), list) and getattr(src, kind)}
                for kind, names in listing.items():
                    setattr(dst, kind, list(names))             # Blender turns the list it is given into the datablocks
            for kind, names in listing.items():
                for name, block in zip(names, getattr(dst, kind)):
                    # Something the session's work uses but does not own (a material that was
                    # in the file before it) came along in the stored state. The file's own
                    # one is the one to use.
                    if block is not None and block.name != name:
                        local = getattr(bpy.data, kind).get(name)
                        if local is not None:
                            block.user_remap(local)
                            getattr(bpy.data, kind).remove(block)
            scene = bpy.context.scene
            for key, homes in note["links"].items():
                kind, name = key.split("/", 1)
                block = getattr(bpy.data, kind).get(name)
                for home in homes:
                    parent = scene.collection if home == "/" else bpy.data.collections.get(home)
                    members = None if parent is None else parent.objects if kind == "objects" else parent.children
                    if block is not None and members is not None and members.get(name) is None:
                        members.link(block)
            for key in note["fake"]:
                kind, name = key.split("/", 1)
                getattr(bpy.data, kind)[name].use_fake_user = True
        bpy.context.view_layer.update()
        return note

    def _keep(self, setup, steps):
        """The file now holds what `steps` make: store it as the state after that many steps,
        and note in the file what it holds."""
        owned = self.owned()
        state = fingerprint(owned)
        label = f"@{len(steps)}"
        self._save(label, owned, {"setup": setup, "steps": steps, "digest": state["digest"], "extent": _extent(state),
                                  "triangles": sum(v[1] for v in _lines(state).values()), "made": time.strftime("%Y-%m-%d %H:%M:%S"), "note": ""})
        _set_mark({"folder": self.folder, "baseline": sorted(self.baseline), "digest": state["digest"], "steps": _key(setup, steps),
                   "lines": {name: line[0] for name, line in _lines(state).items()}})
        for other, _ in list(self._stored()):          # states of steps long past, or of steps since taken back
            if other.startswith("@") and other[1:].isdigit() and (int(other[1:]) > len(steps) or 0 < int(other[1:]) <= len(steps) - KEPT):
                for path in self._paths(other):
                    if os.path.exists(path):
                        os.remove(path)
        return state

    def _goto(self, setup, steps, fresh=False):
        """Make the file hold what these steps make, as cheaply as possible: start from the
        stored state that shares the longest run of steps, and run only the rest."""
        codes = [code for _, code in steps]
        best, shared = None, -1
        for label, note in ([] if fresh else self._stored()):
            theirs = [code for _, code in note["steps"]]
            if note["setup"] == setup and theirs == codes[:len(theirs)] and len(theirs) > shared:
                best, shared = label, len(theirs)
        if best is None:
            bpy.data.batch_remove([block for _, block in self.owned()])
            shared = 0
        else:
            self._load(best)
        ran = []
        self._keep(setup, steps[:shared])
        for i in range(shared, len(steps)):
            title, code = steps[i]
            try:
                _run(setup, code, f"<step {i + 1}: {title}>", self.folder)
                self._clashes()
            except BaseException:
                self._load(f"@{i}")                     # the file holds the steps before this one, whole
                self._keep(setup, steps[:i])
                raise
            self._keep(setup, steps[:i + 1])
            ran.append(i + 1)
        return {"from": best, "ran": ran}

    def _clashes(self):
        for kind, block in self.owned():
            stem = re.sub(r"\.\d{3,}$", "", block.name)
            if stem != block.name and f"{kind}/{stem}" in self.baseline:
                raise RuntimeError(f"the step made something Blender had to call {block.name!r}, because the file already held "
                                   f"{stem!r} from before the session. A journal has to make the same names wherever it "
                                   "runs: give one of them another name.")

    def _must_match(self, setup, steps):
        """The file must be as the journal left it; returns its state."""
        mark, state = _mark(), fingerprint(self.owned())
        if mark["steps"] != _key(setup, steps):
            raise RuntimeError("the journal is not the one this file was built from (it was edited, or the file was). "
                               "rebuild() makes the file what the journal says.")
        if mark["digest"] != state["digest"]:
            now = {name: line[0] for name, line in _lines(state).items()}
            changed = sorted(name for name in set(now) | set(mark["lines"]) if now.get(name) != mark["lines"].get(name))
            raise RuntimeError("the file is not as the last step left it: something changed it outside a step"
                               + (f" ({', '.join(changed[:8])})" if changed else " (a material, an image or a collection)")
                               + ". rebuild() puts it back as the journal says; to keep the change, make it in a step.")
        return state

    # ------------------------------------------------------------------ working
    def step(self, title, code):
        """Run `code` as the next step and add it to the journal. If it fails, the file is put
        back exactly as it was and the journal is not touched. Returns what changed."""
        if CELL.search(code):
            raise ValueError("a step's code cannot hold a line that starts '# %%': that begins a new step in the journal")
        head, setup, steps = self._read()
        before = self._must_match(setup, steps)
        began = time.time()
        try:
            _run(setup, code, f"<step {len(steps) + 1}: {title}>", self.folder)
            self._clashes()
        except BaseException:
            self._load(f"@{len(steps)}")
            raise
        steps.append((" ".join(title.split()), code.strip("\n")))
        self._write(head, setup, steps)
        after = self._keep(setup, steps)
        return f"step {len(steps)}: {title}  ({time.time() - began:.2f} s)\n{_changes(before, after)}"

    def undo(self):
        """Take the last step back. Its code is kept in `undone.py` in the session's folder."""
        head, setup, steps = self._read()
        if not steps:
            raise ValueError("there is no step to take back")
        title, code = steps[-1]
        with open(os.path.join(self.folder, "undone.py"), "a", encoding="utf-8") as fh:
            fh.write(f"\n# %% taken back {time.strftime('%Y-%m-%d %H:%M')}: {title}\n{code}\n")
        result = self._goto(setup, steps[:-1])
        self._write(head, setup, steps[:-1])
        return f"took back step {len(steps)}: {title}" + (f" (re-ran steps {result['ran']})" if result["ran"] else "")

    def outside(self, code):
        """Run code that is not part of the asset: bring a reference into the file to stand
        beside the work (`look(beside=...)`). What it makes is not the session's: it is not in
        the journal, going back leaves it alone, and its names get the prefix "ref." so that
        nothing a step makes can meet them. It may add beside the work, not change it.
        Returns the names of the objects it made."""
        _, setup, steps = self._read()
        self._must_match(setup, steps)
        before = {(kind, block.name) for kind, block in _blocks()}
        _run(setup, code, "<outside>", self.folder)
        made = [(kind, block) for kind, block in _blocks() if (kind, block.name) not in before]
        for _, block in made:
            if not block.name.startswith("ref."):
                block.name = "ref." + block.name
        self.baseline |= {f"{kind}/{block.name}" for kind, block in made}
        _set_mark(dict(_mark(), baseline=sorted(self.baseline)))
        self._must_match(setup, steps)
        return [block.name for kind, block in made if kind == "objects"]

    def checkpoint(self, name, note=""):
        """Give the present state a name, to come back to or to compare with."""
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 ._-]*", name):
            raise ValueError("a checkpoint's name is letters, digits, spaces, dots, dashes and underscores")
        head, setup, steps = self._read()
        self._must_match(setup, steps)
        self._copy(f"@{len(steps)}", name, note)
        return f"checkpoint {name!r}: {len(steps)} steps"

    def _copy(self, source, target, note=None):
        for a, b in zip(self._paths(source), self._paths(target)):
            if os.path.exists(a):
                shutil.copyfile(a, b)
            elif os.path.exists(b):
                os.remove(b)
        if note is not None:
            kept = self._note(target)
            kept["note"] = note
            with open(self._paths(target)[1], "w", encoding="utf-8") as fh:
                json.dump(kept, fh)

    def restore(self, name):
        """Go back to a named state. The journal goes back with it, to the steps that made that
        state. The state being left stays for a while as "~last"."""
        note = self._note(name)
        if note is None:
            raise ValueError(f"there is no checkpoint named {name!r}; there are: {', '.join(n for n, _ in self._stored()) or 'none'}")
        head, setup, steps = self._read()
        if name != "~last" and self._note(f"@{len(steps)}") is not None and _mark()["steps"] == _key(setup, steps):
            self._copy(f"@{len(steps)}", "~last")
        self._load(name)
        self._write(head, note["setup"], note["steps"])
        state = self._keep(note["setup"], note["steps"])
        if state["digest"] != note["digest"]:
            raise RuntimeError(f"{name!r} did not come back exactly as it was stored. The file holds what the stored state "
                               "gives; rebuild(fresh=True) builds it from the journal instead.")
        return f"restored {name!r}: {len(note['steps'])} steps, {note['triangles']:,} triangles"

    def checkpoints(self):
        """The named states: [(name, steps, triangles, note, made)], the present one marked."""
        _, setup, steps = self._read()
        here = _key(setup, steps)
        rows = [(name, len(note["steps"]), note["triangles"], note["note"], note["made"], _key(note["setup"], note["steps"]) == here)
                for name, note in self._stored() if not name.startswith("@")]
        return sorted(rows, key=lambda row: row[4])

    def rebuild(self, fresh=False):
        """Make the file hold what the journal says. After the journal is edited by hand, only
        the steps from the first changed one are run again; `fresh` runs every step."""
        _, setup, steps = self._read()
        began = time.time()
        result = self._goto(setup, steps, fresh)
        start = f"from the stored state {result['from']!r}" if result["from"] else "from nothing"
        return (f"rebuilt {self.name}: {len(steps)} steps, {start}, " +
                (f"ran steps {result['ran'][0]} to {result['ran'][-1]}" if result["ran"] else "no step needed running") +
                f" ({time.time() - began:.2f} s)")

    def verify(self, tolerance=1e-5):
        """Replay the journal in a clean background Blender and compare what it makes with what
        is here. Returns {"same", "differences", "notes", "steps", "seconds"}."""
        _, setup, steps = self._read()
        here = fingerprint(self.owned(), arrays=True)
        with tempfile.TemporaryDirectory() as scratch:
            theirs, result = os.path.join(scratch, "here.pickle"), os.path.join(scratch, "result.json")
            with open(theirs, "wb") as fh:
                pickle.dump(here, fh)
            began = time.time()
            run = subprocess.run([bpy.app.binary_path, "-b", "--factory-startup", "--python-exit-code", "1", "--python", os.path.abspath(__file__),
                                  "--", "verify", self.journal, theirs, result, repr(tolerance)], capture_output=True, text=True)
            if run.returncode == 0 and os.path.exists(result):
                out = json.load(open(result, encoding="utf-8"))
            else:
                tail = "\n".join((run.stdout + run.stderr).splitlines()[-25:])
                out = {"same": False, "differences": [f"the clean Blender did not finish:\n{tail}"], "notes": [], "replayed": 0}
        out.update(steps=len(steps), seconds=round(time.time() - began, 2))
        return out

    # ------------------------------------------------------------------ looking
    def _targets(self, names, beside):
        mine = [block for kind, block in self.owned() if kind == "objects" and block.users_collection and not block.hide_render
                and block.type in {"MESH", "CURVE", "FONT"} and (names is None or block.name in names)]
        return mine + [bpy.data.objects[name] for name in beside if bpy.data.objects[name] not in mine]

    @staticmethod
    def _named(names, seen):
        lost = sorted(set(names or ()) - seen)
        if lost:
            raise ValueError(f"nothing being looked at is named {', '.join(lost)}")

    def _frame(self, boxes):
        boxes = [np.array(box) for box in boxes if box is not None]
        if not boxes:
            raise ValueError("there is nothing to look at yet")
        low, high = np.min([b[0] for b in boxes], axis=0), np.max([b[1] for b in boxes], axis=0)
        return (low + high) / 2.0, max(float(np.linalg.norm(high - low)) / 2.0 * 1.12, 1e-3)

    def _beside(self, beside):
        boxes = []
        for name in beside:
            ob = bpy.data.objects[name]
            corners = np.array([ob.matrix_world @ Vector(c) for c in ob.bound_box])
            boxes.append((corners.min(axis=0).tolist(), corners.max(axis=0).tolist()))
        return boxes

    def look(self, views=("three_quarter", "front", "right", "top"), mode="solid", size=384, objects=None, beside=(), to=None):
        """A picture of the work as it stands: one tile per view, every tile at the same scale.
        `views` are names (front, back, left, right, top, bottom, three_quarter,
        three_quarter_back: where the eye is) or directions from the work towards the eye.
        `mode`: "solid" for the form alone, "material" for colours and textures, "wire" for the
        edges. `objects` limits it to some of the session's objects; `beside` adds objects that
        are not the session's (a reference standing next to the work). Returns the file."""
        _, setup, steps = self._read()
        state = fingerprint(self.owned())
        looks, targets = os.path.join(self.folder, "looks"), self._targets(objects, beside)
        self._named(objects, {ob.name for ob in targets})
        centre, radius = self._frame([_extent(state, objects)] + self._beside(beside))
        tiles = _shots(targets, views, mode, size, centre, radius, looks)
        path = to or os.path.join(looks, f"{len(steps):03d}-{mode}.png")
        return _sheet([tiles], [[f"step {len(steps)}: {_name(v)}" for v in views]], path)

    def compare(self, *names, views=("three_quarter", "front", "right", "top"), mode="solid", size=320, objects=None, beside=(), to=None):
        """The same views of two or more states, one row each, all at one scale: `names` are
        checkpoints, "now", or "before" (the state before the last step). With no names:
        before and now. For two states a third row marks what differs between them, and the
        share of each view that differs is returned with the file, as (file, {view: share})."""
        names = names or ("before", "now")
        _, setup, steps = self._read()
        self._must_match(setup, steps)
        now = f"@{len(steps)}"
        labels = []
        for name in names:
            label = now if name == "now" else name
            if name == "before":
                codes = [code for _, code in steps[:-1]]
                label = next((l for l, n in self._stored() if n["setup"] == setup and [c for _, c in n["steps"]] == codes), None)
                if not steps or label is None:
                    raise ValueError("there is no stored state from before the last step")
            if self._note(label) is None:
                raise ValueError(f"there is no checkpoint named {name!r}")
            labels.append(label)
        centre, radius = self._frame([self._note(label)["extent"] for label in labels] + self._beside(beside))
        looks, rows, held, seen = os.path.join(self.folder, "looks"), [], now, set()
        try:
            for label in labels:
                if label != held:
                    self._load(label)
                    held = label
                targets = self._targets(objects, beside)
                seen |= {ob.name for ob in targets}
                rows.append(_shots(targets, views, mode, size, centre, radius, looks))
        finally:
            if held != now:
                self._load(now)
            if fingerprint(self.owned())["digest"] != _mark()["digest"]:
                raise RuntimeError("the present state did not come back exactly after comparing; rebuild() restores it from the journal")
        self._named(objects, seen)
        captions = [[f"{name}: {_name(v)}" for v in views] for name in names]
        shares = {}
        if len(rows) == 2:
            marked = []
            for view, a, b in zip(views, rows[0], rows[1]):
                differs = np.abs(a - b).max(axis=2) > 0.04
                tile = np.repeat(b.mean(axis=2, keepdims=True), 3, axis=2) * 0.45
                tile[differs] = (1.0, 0.25, 0.65)
                marked.append(tile)
                shares[_name(view)] = round(float(differs.mean()), 4)
            rows.append(marked)
            captions.append([f"differs: {share:.1%}" for share in shares.values()])
        path = to or os.path.join(looks, f"{len(steps):03d}-{'-vs-'.join(n.replace(' ', '_') for n in names)}-{mode}.png")
        return _sheet(rows, captions, path), shares

    # ------------------------------------------------------------------ inspection aids (C102)
    # Optional tools for looking, to reach for when a question needs them. They read the work and
    # never change it, the journal or the checkpoints.
    def _cut_targets(self, objects, beside):
        targets = [ob for ob in self._targets(objects, beside) if ob.type == "MESH"]
        self._named(objects, {ob.name for ob in targets})
        if not targets:
            raise ValueError("there is nothing to look at yet")
        return targets

    def overlay(self, reference, view="front", lens=None, objects=None, beside=(), mode="solid", size=512,
                opacity=0.5, align=True, threshold=0.12, to=None):
        """The work and a reference picture laid over each other, from one view, for checking
        fidelity when working from that picture: silhouette, proportion, where parts sit.

        A comparison is only as good as its match of viewpoint. Use the picture's own view: `view`
        is a name or a direction towards the eye (as in `look`), and `lens` (mm) shoots in
        perspective for a photograph or a perspective painting; `find_view` searches for it.
        Read the returned agreement before reading the picture: an `aspect_ratio` far from 1
        or a low `overlap` most often means the angle or lens differs, not the design.

        `align` lays the reference on with one uniform scale, the two silhouettes matched in
        size and centred (its proportions are never stretched); False shows it as it is, fitted
        to the frame. The reference's subject is found from its alpha, else by its difference
        (`threshold`) from the colour of its border: a reference on a busy background aligns
        badly. The sheet: reference, work, the two blended at `opacity`, and both outlines
        (reference magenta, work cyan). Returns (file, agreement).

        This measures likeness to one picture. Where the work interprets a reference rather
        than follows it, a difference is not an error: judge it by looking (GUIDE, "Read the
        picture, then interpret it")."""
        picture = _read_image(os.path.abspath(reference))
        targets = self._cut_targets(objects, beside)
        centre, radius = self._frame(self._beside([ob.name for ob in targets]))
        looks = os.path.join(self.folder, "looks")
        work = _shots(targets, [view], mode, size, centre, radius, looks, lens_mm=lens)[0]
        work_mask = np.abs(work - np.array(BACKDROP, dtype=np.float32)).max(axis=2) > 0.01
        if align:
            scale, shift, ref_mask = _fit(work_mask, picture, threshold)
        else:
            h, w = picture.shape[:2]
            scale = size / max(h, w)
            shift = ((size - w * scale) / 2, (size - h * scale) / 2)
            ref_mask = _silhouette(picture[..., :3], picture[..., 3] if picture.shape[2] > 3 else None, threshold)
        placed = _place(picture, size, scale, shift)
        mask = np.nan_to_num(_place(ref_mask[..., None].astype(np.float64), size, scale, shift)[..., 0]) > 0.5
        rgb, alpha = placed[..., :3], (placed[..., 3:] if picture.shape[2] > 3 else np.ones_like(placed[..., :1]))
        backdrop = np.array(BACKDROP)
        ref_tile = np.where(np.isnan(rgb), backdrop, np.nan_to_num(rgb) * np.nan_to_num(alpha) + backdrop * (1 - np.nan_to_num(alpha)))
        blend = work * (1 - opacity) + ref_tile * opacity
        lines = np.repeat(work.mean(axis=2, keepdims=True), 3, axis=2) * 0.5
        lines[_outline(mask)] = (1.0, 0.25, 0.65)
        lines[_outline(work_mask)] = (0.2, 0.85, 1.0)
        agreement = _agreement(work_mask, mask) if mask.any() else {"overlap": 0.0}
        agreement.update(view=_name(view), lens=lens, aligned=bool(align))
        tiles = [ref_tile.astype(np.float32), work, blend.astype(np.float32), lines.astype(np.float32)]
        captions = ["reference", f"work: {_name(view)}" + (f", {lens:g} mm" if lens else ""), f"blend {opacity:.0%}",
                    f"outlines: overlap {agreement['overlap']:.0%}"]
        _, _, steps = self._read()
        path = to or os.path.join(looks, f"{len(steps):03d}-overlay-{os.path.splitext(os.path.basename(reference))[0]}.png")
        return _sheet([tiles], [captions], path), agreement

    def find_view(self, reference, near="front", spread=30.0, lens=None, objects=None, beside=(), threshold=0.12):
        """The view from which the work's silhouette best matches a reference picture's: views
        around `near` (degrees of `spread` either way, turning and tilting) are scored by
        overlap. A start for `overlay`, not a verdict: a difference in the design also moves
        the score, so look at the overlay it gives. Returns (direction, overlap, view name
        nearest it)."""
        picture = _read_image(os.path.abspath(reference))
        targets = self._cut_targets(objects, beside)
        centre, radius = self._frame(self._beside([ob.name for ob in targets]))
        start = Vector(VIEWS[near] if isinstance(near, str) else near).normalized()
        yaw0, pitch0 = math.atan2(start.y, start.x), math.asin(max(-1.0, min(1.0, start.z)))
        best = (None, -1.0)
        for coarse in (True, False):
            step = spread / 2 if coarse else spread / 6
            if not coarse:
                yaw0, pitch0 = math.atan2(best[0][1], best[0][0]), math.asin(best[0][2])
            dirs = []
            for dy in (-2, -1, 0, 1, 2):
                for dp in (-2, -1, 0, 1, 2):
                    yaw, pitch = yaw0 + math.radians(dy * step), max(-1.55, min(1.55, pitch0 + math.radians(dp * step)))
                    dirs.append((math.cos(pitch) * math.cos(yaw), math.cos(pitch) * math.sin(yaw), math.sin(pitch)))
            shots = _shots(targets, dirs, "solid", 128, centre, radius, os.path.join(self.folder, "looks"), lens_mm=lens)
            for d, shot in zip(dirs, shots):
                work_mask = np.abs(shot - np.array(BACKDROP, dtype=np.float32)).max(axis=2) > 0.01
                if not work_mask.any():
                    continue
                scale, shift, ref_mask = _fit(work_mask, picture, threshold)
                placed = np.nan_to_num(_place(ref_mask[..., None].astype(np.float64), 128, scale, shift)[..., 0]) > 0.5
                score = _agreement(work_mask, placed)["overlap"]
                if score > best[1]:
                    best = (tuple(round(c, 4) for c in d), score)
        direction = Vector(best[0])
        nearest = max(VIEWS, key=lambda k: Vector(VIEWS[k]).normalized().dot(direction))
        return best[0], best[1], nearest

    def section(self, point, normal, objects=None, beside=(), size=512, to=None):
        """A cut through the work: the profile where a plane through `point`, facing `normal`,
        crosses each object (modifiers applied), drawn flat on a grid of round studs, one
        colour an object, seen from the side `normal` points to (as `look` from that direction
        sees it). Shows what a picture of the outside cannot: a wall's thickness, a
        loft's cross-section, how deep a recess goes, where parts meet inside.
        Returns (file, {object: (across, up)}), the extent of each profile in studs; `up` is
        along world Z as it lies in the plane (along Y when the plane is level)."""
        n = Vector(normal).normalized()
        o = Vector(point)
        up = Vector((0, 0, 1)) - n * n.z
        if up.length < 1e-6:
            up = Vector((0, 1, 0)) - n * n.y
        up.normalize()
        across = up.cross(n)
        depsgraph = bpy.context.evaluated_depsgraph_get()
        cuts, extents = {}, {}
        for ob in self._cut_targets(objects, beside):
            bm = _world_mesh(ob, depsgraph)
            try:
                made = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-6, plane_co=o, plane_no=n)
                cut = [e for e in made["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
                flat = np.array([[((v.co - o).dot(across), (v.co - o).dot(up)) for v in e.verts] for e in cut]).reshape(-1, 2, 2)
            finally:
                bm.free()
            if len(flat):
                cuts[ob.name] = flat
                span = flat.reshape(-1, 2).max(axis=0) - flat.reshape(-1, 2).min(axis=0)
                extents[ob.name] = (round(float(span[0]), 4), round(float(span[1]), 4))
        if not cuts:
            raise ValueError(f"the plane through {tuple(o)} facing {tuple(n)} crosses nothing being looked at")
        every = np.concatenate([c.reshape(-1, 2) for c in cuts.values()])
        low, high = every.min(axis=0), every.max(axis=0)
        span = float(max(high - low)) * 1.35 or 1.0
        mid = (low + high) / 2 + np.array([0.0, float(max(high - low)) * 0.06])     # room for the caption above
        scale = size / span
        to_px = lambda q: (q - mid) * scale + size / 2
        canvas = np.empty((size, size, 3), dtype=np.float32)
        canvas[:] = BACKDROP
        grid = _nice(span)
        for axis in (0, 1):
            for line in np.arange(math.ceil((mid[axis] - span / 2) / grid) * grid, mid[axis] + span / 2, grid):
                p = int(round((line - mid[axis]) * scale + size / 2))
                if 0 <= p < size:
                    tint = 0.36 if abs(line) < grid * 1e-6 else 0.26
                    if axis == 0:
                        canvas[:, p] = tint
                    else:
                        canvas[p, :] = tint
        colours = [(1.0, 0.78, 0.25), (0.35, 0.85, 1.0), (1.0, 0.4, 0.6), (0.55, 1.0, 0.45), (0.8, 0.6, 1.0), (1.0, 1.0, 1.0)]
        for i, flat in enumerate(cuts.values()):
            colour = colours[i % len(colours)]
            for a, b in flat:
                pa, pb = to_px(a), to_px(b)
                count = int(np.ceil(np.abs(pb - pa).max() * 2)) + 2
                t = np.linspace(0.0, 1.0, count)[:, None]
                px = np.rint(pa + (pb - pa) * t).astype(int)
                for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
                    x, y = px[:, 0] + dx, px[:, 1] + dy
                    keep = (x >= 0) & (x < size) & (y >= 0) & (y < size)
                    canvas[y[keep], x[keep]] = colour
        _, _, steps = self._read()
        path = to or os.path.join(self.folder, "looks", f"{len(steps):03d}-section.png")
        caption = f"section: grid {grid:g} studs"
        return _sheet([[canvas]], [[caption]], path), extents

    def measure(self, a, b=None, objects=None, beside=()):
        """Distances, in studs, from the work as the game will see it (modifiers applied).
        - two points: the straight distance and its x, y, z parts;
        - a point and an object, or two objects: the nearest distance between their surfaces
          (from each one's vertices to the other's faces) and the two nearest points; for two
          objects also whether they cross, and the gap between their boxes along x, y and z;
        - `a` a point and `b` a direction ("dir", (x, y, z)): where a ray from the point first
          meets the work, what it meets and how far, or None.
        Points are (x, y, z); objects are names."""
        depsgraph = bpy.context.evaluated_depsgraph_get()
        if isinstance(b, tuple) and len(b) == 2 and b[0] == "dir":
            best = None
            for ob in self._cut_targets(objects, beside):
                tree, _ = _tree(ob, depsgraph)
                hit, _, _, distance = tree.ray_cast(Vector(a), Vector(b[1]).normalized())
                if hit is not None and (best is None or distance < best["distance"]):
                    best = {"object": ob.name, "point": tuple(round(c, 5) for c in hit), "distance": round(distance, 5)}
            return best
        point = lambda x: not isinstance(x, str)
        if point(a) and point(b):
            d = Vector(b) - Vector(a)
            return {"distance": round(d.length, 5), "dx": round(d.x, 5), "dy": round(d.y, 5), "dz": round(d.z, 5)}
        if point(a):
            a, b = b, a
        if a not in bpy.data.objects or (not point(b) and b not in bpy.data.objects):
            raise ValueError(f"there is no object named {a if a not in bpy.data.objects else b!r}")
        tree_a, verts_a = _tree(bpy.data.objects[a], depsgraph)
        if point(b):
            at, _, _, distance = tree_a.find_nearest(Vector(b))
            return {"distance": round(distance, 5), "nearest": tuple(round(c, 5) for c in at)}
        tree_b, verts_b = _tree(bpy.data.objects[b], depsgraph)
        best = (math.inf, None, None)
        for verts, tree, flip in ((verts_a, tree_b, False), (verts_b, tree_a, True)):
            for v in verts:
                at, _, _, distance = tree.find_nearest(v)
                if at is not None and distance < best[0]:
                    best = (distance, at, v) if flip else (distance, v, at)
        crossing = bool(tree_a.overlap(tree_b))
        lo_a, hi_a = np.min(verts_a, axis=0), np.max(verts_a, axis=0)
        lo_b, hi_b = np.min(verts_b, axis=0), np.max(verts_b, axis=0)
        gap = np.maximum(lo_b - hi_a, lo_a - hi_b)
        return {"distance": 0.0 if crossing else round(best[0], 5), "crossing": crossing,
                "nearest": (tuple(round(c, 5) for c in best[1]), tuple(round(c, 5) for c in best[2])),
                "box_gap": {k: round(float(g), 5) for k, g in zip("xyz", gap)}}

    def __str__(self):
        _, setup, steps = self._read()
        mark = _mark()
        state = fingerprint(self.owned())
        lines = [f"session {self.name}: {len(steps)} steps, {len(state['objects'])} objects, "
                 f"{sum(v[1] for v in _lines(state).values()):,} triangles; journal {self.journal}"]
        if mark["steps"] != _key(setup, steps) or mark["digest"] != state["digest"]:
            lines.append("  the file is NOT as the journal says: rebuild() to put it right")
        lines += [f"  {i}. {title}" for i, (title, _) in enumerate(steps, 1)]
        for name, count, triangles, note, made, here in self.checkpoints():
            lines.append(f"  checkpoint {name!r}: {count} steps, {triangles:,} triangles{' (the present state)' if here else ''}{' - ' + note if note else ''}")
        return "\n".join(lines)


# ---------------------------------------------------------------------- replaying in a clean Blender
def _verify_main(journal, theirs, result, tolerance):
    bpy.data.batch_remove([block for _, block in list(_blocks())])          # an empty file: nothing a journal's names can meet
    out = {"same": False, "differences": [], "notes": [], "replayed": 0}
    try:
        out["replayed"] = replay(journal)
    except Exception as error:                                              # noqa: BLE001 - whatever a step raises is the finding
        where = next((f.filename[1:-1] for f in reversed(traceback.extract_tb(error.__traceback__)) if f.filename.startswith("<step")), "a step")
        out["differences"] = [f"{where} does not run in a clean Blender ({type(error).__name__}: {error}). "
                              "A journal can use only what its own steps make."]
    else:
        with open(theirs, "rb") as fh:
            here = pickle.load(fh)
        out["differences"], out["notes"] = differences(here, fingerprint(list(_blocks()), arrays=True), float(tolerance))
        out["same"] = not out["differences"]
    with open(result, "w", encoding="utf-8") as fh:
        json.dump(out, fh)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if argv[:1] == ["verify"]:
        _verify_main(*argv[1:5])
