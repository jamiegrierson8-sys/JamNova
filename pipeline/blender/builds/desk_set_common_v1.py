"""JamNova desk set: the palette, atlas and components every asset in the set shares.

One 1024 px atlas and one material for the whole family (textures were asked for on this set):
rows 1-3 are gradient swatches, the lower quarter holds the spectrum strip for the lights and the
two drawn screens. An `Asset` collects pieces by colour group, builds them into the collection
`JamNova_<slug>` with a name prefix, and remembers where each object belongs so the family can be
laid out for viewing and still be exported from the origin.

Family language: graphite / gunmetal / slate, aluminium, warm wood, one violet accent, and a
cyan-to-magenta spectrum on every light; one wide chamfer; light bars that belt a base; turned
feet; real cut slots; collars at joints.
"""
import importlib
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
if os.path.dirname(HERE) not in sys.path:
    sys.path.insert(0, os.path.dirname(HERE))
import jamnova_kit as kit  # noqa: E402

importlib.reload(kit)
from jamnova_kit import (Frame, Piece, UP, at, bevel, block, chamfer, collar, crease, cut, fillet, fuse, inset,  # noqa: E402,F401
                         lathe, loft, ngon, pipe, placement, prism, rect, ring, round_poly, rrect, scaled, solid, stud)

ATLAS = os.path.join(ROOT, "assets", "textures", "desk-set", "desk-set-atlas.png")

# Drawing planes shared by every asset: the front of an asset faces -Y.
F = Frame((0, 0, 0), (0, -1, 0))        # front:  p(x, z, depth towards -Y)
B = Frame((0, 0, 0), (0, 1, 0))         # back:   p(-x, z, depth towards +Y)
R = Frame((0, 0, 0), (1, 0, 0))         # right:  p(y, z, depth towards +X)
L = Frame((0, 0, 0), (-1, 0, 0))        # left:   p(-y, z, depth towards -X)

# --------------------------------------------------------------------------- colour: one atlas
SHELL, CAPS, DARK, FRAMES, ALU, RUBBER, BOARD, COMPONENT = [(c, 3) for c in range(8)]
LAMP, WHITE, CYAN, MAGENTA, PAD, COOLANT, BLADE, STEEL = [(c, 2) for c in range(8)]
WOOD, WOOD2, WOOD_DARK, FABRIC, ACCENT, KEY_LIGHT, KEY_DARK, MAT = [(c, 1) for c in range(8)]
CELLS = {
    SHELL: ("#4B556C", "#1D2233", 0.05),        # gunmetal bodies
    CAPS: ("#353B4C", "#141722", 0.08),         # graphite caps, bases, legs
    DARK: ("#161927", "#07080E"),               # cavities, slots
    FRAMES: ("#8892AE", "#3A4262", 0.10),       # satin slate frames and panels
    ALU: ("#DCE5F0", "#62718D", 0.12),          # brushed aluminium
    RUBBER: ("#2A2C36", "#0C0D12", 0.03),
    BOARD: ("#3B4196", "#1A1C4C", 0.03),        # indigo circuit board
    COMPONENT: ("#3E3E58", "#171726", 0.07),    # shrouds, memory
    LAMP: ("#FFF8DC", "#FFC872"),               # warm lamp light
    WHITE: ("#F6F8FF", "#AAB6E6", 0.04),
    CYAN: ("#8DF8FF", "#1AA0F0"),
    MAGENTA: ("#FF8ADF", "#C41CA0"),
    PAD: ("#CDD2EC", "#7A82B4", 0.04),          # pale pillows
    COOLANT: ("#63F2FF", "#8E50FF"),            # coolant tubes: cyan running down to violet
    BLADE: ("#5A6488", "#1E2338", 0.05),        # smoked fan blades
    STEEL: ("#95A1B8", "#3C465E", 0.10),        # feet, heatsinks, brackets
    WOOD: ("#D9A05E", "#96592F", 0.04),         # warm desk wood
    WOOD2: ("#EBBD7C", "#AC6C3C", 0.04),        # the lighter plank and drawer fronts
    WOOD_DARK: ("#9A5C35", "#55301F", 0.03),    # carcass
    FABRIC: ("#464C63", "#191B27", 0.03),       # charcoal upholstery
    ACCENT: ("#9A66FF", "#4722AE", 0.05),       # the violet accent: bolsters, modifier keys
    KEY_LIGHT: ("#EEF0FC", "#9CA5D8", 0.04),
    KEY_DARK: ("#5A6286", "#272B44", 0.05),
    MAT: ("#2C2F5E", "#14152E", 0.03),          # desk mat
}
SPECTRUM = (0.0, 0.125, 1.0, 0.25)              # u0, v0, u1, v1: the RGB sweep, bright along its middle
SCREEN_PC = (0.0, 0.0, 0.5, 0.125)              # the tower's display (its height runs along U)
SCREEN_MON = (0.5, 0.0, 1.0, 0.125)             # the monitor's display
STOPS = ("#19E6FF", "#2D7BFF", "#8A3CFF", "#FF2EC4", "#FF5C8A")
PC_SCR_W, PC_SCR_H = 0.62, 1.80
MON_SCR_W, MON_SCR_H = 3.18, 1.63


def spectrum_rgb(s):
    import numpy as np
    stops = np.array([kit.hex_rgb(c) for c in STOPS])
    xs = np.linspace(0, 1, len(stops))
    s = np.clip(s, 0, 1)
    return np.stack([np.interp(s, xs, stops[:, i]) for i in range(3)], axis=-1)


def paint_spectrum(x, y):
    import numpy as np
    colour = spectrum_rgb(x)
    core = np.exp(-((y - 0.5) / 0.2) ** 2)[..., None]
    return colour * (0.70 + 0.30 * core) + 0.32 * core * (1 - colour)


class _Canvas:
    """A few soft-edged shapes on a gradient: enough for an abstract screen. No text, no brands."""

    def __init__(self, x, y, w, h, bottom, top):
        import numpy as np
        self.np, self.x, self.y, self.w, self.h = np, x, y, w, h
        a, b = np.array(kit.hex_rgb(bottom)), np.array(kit.hex_rgb(top))
        self.img = a + (b - a) * (y / h)[..., None]

    def mix(self, colour, mask):
        np = self.np
        colour = np.array(kit.hex_rgb(colour)) if isinstance(colour, str) else colour
        self.img = self.img + (colour - self.img) * mask[..., None]

    def box(self, cx, cy, bw, bh, r, soft=0.008):
        np = self.np
        dx, dy = np.abs(self.x - cx) - (bw / 2 - r), np.abs(self.y - cy) - (bh / 2 - r)
        d = np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0) - r
        return np.clip(0.5 - d / soft, 0, 1)

    def gauge(self, gx, gy, radius, thick, fill, soft=0.008):
        np = self.np
        rr, ang = np.hypot(self.x - gx, self.y - gy), np.arctan2(self.y - gy, self.x - gx)
        band = np.clip(0.5 - (np.abs(rr - radius) - thick / 2) / soft, 0, 1)
        sweep = ((np.pi * 1.25 - ang) % (2 * np.pi)) / (1.5 * np.pi)      # 0-1 clockwise over 270 degrees
        self.mix("#1C2556", band * (sweep <= 1.0))
        self.mix(spectrum_rgb(sweep / fill), band * (sweep <= fill))
        self.mix("#EAF6FF", np.clip(0.5 - (rr - radius * 0.37) / soft, 0, 1))

    def finish(self, margin, r, glint=0.07):
        np = self.np
        self.mix("#05070F", 1 - self.box(self.w / 2, self.h / 2, self.w - margin, self.h - margin, r))
        shine = np.clip(1 - np.abs(self.x / self.w + self.y / self.h * 1.2 - 1.6) / 0.10, 0, 1) * glint
        return self.img + shine[..., None]


def paint_pc_screen(u, v):
    """The tower's display: a gauge, bars and two cards."""
    import numpy as np
    w, h = PC_SCR_W, PC_SCR_H
    c = _Canvas(v * w, u * h, w, h, "#0A1030", "#26104C")
    c.gauge(w / 2, h * 0.76, 0.175, 0.08, 0.74)
    for i, bar in enumerate((0.24, 0.40, 0.31, 0.17)):
        c.mix(spectrum_rgb(np.full_like(c.x, i / 3)), c.box(0.11 + i * 0.133, h * 0.33 + bar / 2, 0.095, bar, 0.035))
    for cy, colour, fill in ((h * 0.20, "#19E6FF", 0.24), (h * 0.10, "#FF2EC4", 0.34)):
        c.mix("#1C2556", c.box(w / 2, cy, 0.48, 0.13, 0.045))
        c.mix(colour, c.box(w / 2 - 0.20 + fill / 2, cy, fill, 0.055, 0.025))
    c.mix("#EAF6FF", c.box(w / 2, h * 0.94, 0.22, 0.055, 0.027))
    return c.finish(0.04, 0.08)


def paint_monitor_screen(u, v):
    """The monitor: a dim home screen. One big gauge, a column of cards, a dock of five tiles."""
    import numpy as np
    w, h = MON_SCR_W, MON_SCR_H
    c = _Canvas(u * w, v * h, w, h, "#070B22", "#1C0F3E")
    soft = 0.02                                     # this region is stretched: keep the edges soft
    c.gauge(w * 0.30, h * 0.58, 0.40, 0.15, 0.68, soft)
    for i, (fill, colour) in enumerate(((0.80, "#19E6FF"), (0.52, "#8A3CFF"), (0.66, "#FF2EC4"))):
        cy = h * (0.78 - i * 0.20)
        c.mix("#1C2556", c.box(w * 0.70, cy, 1.10, 0.20, 0.07, soft))
        c.mix(colour, c.box(w * 0.70 - 0.48 + fill * 0.48, cy, fill * 0.96, 0.09, 0.04, soft))
    for i in range(5):
        c.mix(spectrum_rgb(np.full_like(c.x, i / 4)), c.box(w / 2 + (i - 2) * 0.30, h * 0.11, 0.20, 0.11, 0.04, soft))
    return c.finish(0.06, 0.10, glint=0.05)


_SKIN = None


def skin():
    """The set's one material; paints the atlas the first time it is asked for."""
    global _SKIN
    if _SKIN is None:
        os.makedirs(os.path.dirname(ATLAS), exist_ok=True)
        image = kit.write_atlas(ATLAS, CELLS, [(SPECTRUM, paint_spectrum), (SCREEN_PC, paint_pc_screen),
                                               (SCREEN_MON, paint_monitor_screen)])
        _SKIN = kit.atlas_material("JamNova_DeskSet", image)
        print("[desk-set] atlas:", ATLAS)
    return _SKIN


# --------------------------------------------------------------------------- mappings
def spec_uv(s, t=0.5):
    s = min(max(s, 0.0), 1.0)
    return (SPECTRUM[0] + (0.03 + 0.94 * s) * (SPECTRUM[2] - SPECTRUM[0]),
            SPECTRUM[1] + (0.2 + 0.6 * t) * (SPECTRUM[3] - SPECTRUM[1]))


def cell_uv(cell, t):
    t = min(max(t, 0.0), 1.0)
    return ((cell[0] + 0.5) / 8, (cell[1] + 0.07 + 0.86 * t) / 4)


def shade(cell, lo, hi):
    """The kit's height mapping as a function, for pieces that mix it with something else."""
    def uv(co, n, c):
        t = (co.z - lo) / ((hi - lo) or 1.0)
        return cell_uv(cell, t * (1 - kit.TOP_LIGHT) + kit.TOP_LIGHT * (0.5 + 0.5 * n.z))
    return uv


def tri(x):
    x %= 1.0
    return 2 * x if x < 0.5 else 2 - 2 * x


def around(fr, cx, cy, phase=0.0, rim=0.5):
    """Spectrum running round a centre and back again (no seam). Faces looking out of the frame take
    the bright middle of the strip, the others its darker edge."""
    def uv(co, n, c):
        rel = co - fr.o
        turn = math.atan2(rel.dot(fr.u) - cy, rel.dot(fr.r) - cx) / (2 * math.pi)
        return spec_uv(tri(turn + phase), 0.5 if n.dot(fr.n) > 0.5 else rim)
    return uv


def along(axis, lo, hi, s0=0.0, s1=1.0, facing=None):
    """Spectrum running along an axis between two coordinates."""
    axis = Vector(axis)

    def uv(co, n, c):
        s = (co.dot(axis) - lo) / (hi - lo)
        return spec_uv(s0 + (s1 - s0) * s, 0.5 if facing is None or n.dot(Vector(facing)) > 0.5 else 0.12)
    return uv


def screen_uv(fr, cx, cy, w, h, region, upright=False):
    """A drawn screen: the rectangle w x h centred on (cx, cy) of a frame fills an atlas region.
    `upright` lays the screen's height along the region's width (the tower's tall display)."""
    def uv(co, n, c):
        rel = co - fr.o
        sx = min(max((rel.dot(fr.r) - cx) / w + 0.5, 0.0), 1.0)
        sy = min(max((rel.dot(fr.u) - cy) / h + 0.5, 0.0), 1.0)
        a, b = (sy, sx) if upright else (sx, sy)
        return (region[0] + (0.01 + 0.98 * a) * (region[2] - region[0]), region[1] + (0.03 + 0.94 * b) * (region[3] - region[1]))
    return uv


# --------------------------------------------------------------------------- shared components
def plate(fr, outline, d0, d1, width):
    """A panel standing out of a surface: prism with its front rim chamfered."""
    return chamfer(prism(fr, outline, d0, d1), width=width, where=at(fr, d1))


def slotted(fr, outline, d0, d1, slots, width, cell=FRAMES, depth=0.035):
    """A panel with slots sunk into its face, as ONE piece: the slots' floors and walls are painted
    dark, so there is no separate floor to z-fight with whatever lies behind the panel. Keep the
    slot floor (d1 - depth) at least 0.03 in front of the surface the panel sits on."""
    cutter = kit.to_bm([Piece.of(prism(fr, s, d1 - depth, d1 + 0.1)) for s in slots])
    bm = chamfer(cut(prism(fr, outline, d0, d1), cutter), width=width, where=at(fr, d1))   # slot rims included
    zs = [v.co.z for v in bm.verts]
    main = shade(cell, min(zs), max(zs))
    boxes = [(min(p[0] for p in s) - 1e-3, max(p[0] for p in s) + 1e-3, min(p[1] for p in s) - 1e-3, max(p[1] for p in s) + 1e-3)
             for s in slots]

    def uv(co, n, c):
        rel = c - fr.o
        x, y, d = rel.dot(fr.r), rel.dot(fr.u), rel.dot(fr.n)
        if d < d1 - width * 0.75 and any(x0 < x < x1 and y0 < y < y1 for x0, x1, y0, y1 in boxes):
            return cell_uv(DARK, 0.55 if n.dot(fr.n) > 0.9 else 0.2)
        return main(co, n, c)
    return Piece.of(bm, uv)


def cutrect(cx, cy, w, h, c):
    """A rectangle with its corners cut at 45 degrees."""
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
    return [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]


def foot(x, y, scale=1.0, z=0.0):
    """The set's levelling foot: a turned puck with a crisp flare (0.30 radius, 0.25 tall at scale 1)."""
    puck = lathe(UP, 0, 0, [(0.24, 0.0), (0.30, 0.06), (0.30, 0.13), (0.24, 0.19), (0.24, 0.25)])
    return Piece.of(puck, STEEL).placed(Matrix.Translation((x, y, z)) @ Matrix.Scale(scale, 4))


def belt(outer, inner, z0, z1, phase=0.0, centre=(0.0, 0.0), width=0.02):
    """A light bar belting a base at its widest: the family's signature."""
    return Piece.of(chamfer(ring(UP, outer, inner, z0, z1), width=width), around(UP, centre[0], centre[1], phase))


def light_bar(fr, cx, cy, w, h, d0, d1, s0=0.0, s1=1.0, vertical=False):
    """A fat, chamfered light strip lying on a surface, the spectrum running along its length."""
    bar = chamfer(prism(fr, rrect(cx, cy, w, h, min(w, h) * 0.32, segs=1), d0, d1), width=min(w, h) * 0.2, where=at(fr, d1))
    axis = fr.u if vertical else fr.r
    mid = fr.o.dot(axis) + (cy if vertical else cx)
    half = (h if vertical else w) / 2
    return Piece.of(bar, along(axis, mid - half, mid + half, s0, s1, facing=fr.n))


def io_plate(fr, cx, cy, d, w=0.26, h=0.64, cell=STEEL):
    """A small steel plate with three slots: the tower's rear plates, reused on the monitor and speaker."""
    return slotted(fr, rrect(cx, cy, w, h, 0.07), d - 0.02, d + 0.075,
                   [rrect(cx, cy + o, w * 0.58, 0.11, 0.04, segs=1) for o in (-0.19, 0.0, 0.19)], 0.022, cell)


def soft(bm, swatch=None):
    """A cushion: every edge shades smooth."""
    return Piece.of(bm, swatch, soft=True)


# --------------------------------------------------------------------------- assets
class Asset:
    """Pieces of one asset, grouped by the colour they would get in Roblox."""

    def __init__(self, slug, prefix):
        self.slug, self.prefix, self.collection = slug, prefix, f"JamNova_{slug}"
        self.groups, self.instances, self.materials = {}, {}, {}

    def add(self, name, swatch, *items):
        for item in items:
            piece = Piece.of(item) if isinstance(item, bmesh.types.BMesh) else item
            self.groups.setdefault(name, []).append(piece if swatch is None else piece.painted(swatch))

    def build(self, scale=1.0):
        s = Matrix.Scale(scale, 4)
        fit = (lambda p: p.placed(s)) if scale != 1.0 else (lambda p: p)
        name = lambda n: f"{self.prefix}_{n}"                                   # noqa: E731
        groups = {name(n): [fit(p) for p in pieces] for n, pieces in self.groups.items()}
        instances = {name(n): (pieces, [s @ m for m in ms]) for n, (pieces, ms) in self.instances.items()}
        materials = {name(n): m for n, m in self.materials.items()}
        report = kit.build_objects(self.collection, groups, instances, uv="swatch", material=skin(), materials=materials)
        for ob in bpy.data.collections[self.collection].objects:
            ob["jn_home"] = [v for row in ob.matrix_world for v in row]
        bpy.context.view_layer.update()
        return report


def objects(slug):
    return list(bpy.data.collections[f"JamNova_{slug}"].objects)


def _home(ob):
    flat = list(ob["jn_home"])
    return Matrix([flat[i * 4:i * 4 + 4] for i in range(4)])


def place(slug, pos=(0, 0, 0), turn=0.0):
    """Move a built asset for the family view. Its exported position is unaffected."""
    m = Matrix.Translation(pos) @ Matrix.Rotation(math.radians(turn), 4, "Z")
    for ob in objects(slug):
        ob.matrix_world = m @ _home(ob)


def raw_path(slug):
    return os.path.join(ROOT, "assets", "generated", "blender", slug, f"{slug}.glb")


def export_raw(slug):
    """Write the unprepared GLB (Y up, studs, asset at the origin) that `jamnova prep` takes."""
    obs = objects(slug)
    kept = [ob.matrix_world.copy() for ob in obs]
    for ob in obs:
        ob.matrix_world = _home(ob)
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action="DESELECT")
    for ob in obs:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    path = raw_path(slug)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True, export_yup=True)
    for ob, m in zip(obs, kept):
        ob.matrix_world = m
    bpy.context.view_layer.update()
    return path


def check(slug):
    """The figures the gate reads: size, triangles, the kit's audit and any near-coplanar faces."""
    obs = objects(slug)
    kept = [ob.matrix_world.copy() for ob in obs]
    for ob in obs:
        ob.matrix_world = _home(ob)
    bpy.context.view_layer.update()
    pts = [ob.matrix_world @ Vector(c) for ob in obs for c in ob.bound_box]
    size = tuple(round(max(p[i] for p in pts) - min(p[i] for p in pts), 2) for i in range(3))
    tris = sum(sum(len(p.vertices) - 2 for p in ob.data.polygons) for ob in obs)
    figures, warnings = kit.audit(obs)
    fights = kit.coplanar(obs)
    for ob, m in zip(obs, kept):
        ob.matrix_world = m
    bpy.context.view_layer.update()
    return {"size": size, "objects": len(obs), "triangles": tris, "audit": figures, "warnings": warnings, "coplanar": fights}
