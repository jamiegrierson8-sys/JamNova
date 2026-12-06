"""JamNova PC tiers: nine towers that read as one upgrade path, from an old office box to a showpiece.

    pc-tier-01 .. 03   low-end: beige, grey, white; boxy, slot vents, plain fronts
    pc-tier-04 .. 06   mid-range: black cases, blue or red accents, mesh and angles, the first lit fans
    pc-tier-07 .. 09   high-end: glass, visible components, lit memory, cards and cooling

Run in the live Blender (started with `bin/jamnova blender`):

    import sys, importlib
    sys.path.insert(0, "<JamNova>/pipeline/blender/builds")
    import pc_tiers; importlib.reload(pc_tiers)
    pc_tiers.build("pc-tier-01")      # one tower, in its own collection, placed in the row
    pc_tiers.build_all()
    pc_tiers.export_all()             # raw GLBs for `jamnova prep`

The benchmark is gaming PC version 5 (gaming_pc.py, approved "perfect", not touched by this file):
the same kit, the same single wide chamfer, the same gradient-swatch method, the same fan, feet,
light bars and slotted panels, authored at the same size and built at the same SCALE. The towers
have their own atlas because they need colours the desk set has none of (beige, office grey, case
black, red, blue, gold): it is laid out exactly like the desk set's, the cells the shared parts
use are in the same places, and only the ten furniture cells are repainted.

Every tower is built at the origin with its front panel towards +X and its show side towards -Y,
like version 5.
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
import desk_set_common as common  # noqa: E402

importlib.reload(common)                     # the one place this session reloads the shared module
from desk_set_common import *  # noqa: E402,F401,F403
from desk_set_common import kit  # noqa: E402
import gaming_pc  # noqa: E402

importlib.reload(gaming_pc)                  # so its pieces are made of the classes just reloaded

SCALE = gaming_pc.SCALE                      # 2/3, as version 5 in the desk set
FX, FK, FA, FF = R, L, F, B                  # front (+X), back (-X), show side (-Y), far side (+Y)
FAN_R = gaming_pc.FAN_R

# --------------------------------------------------------------------------- colour: the tiers' atlas
ATLAS = os.path.join(common.ROOT, "assets", "textures", "pc-tiers", "pc-tiers-atlas.png")
GREEN, GOLD = (0, 2), (4, 2)
BEIGE, BEIGE_DARK, OLDGREY, OLDGREY_DARK, OFFWHITE, BLACK, RED, BLUE = [(c, 1) for c in range(8)]
CELLS = dict(common.CELLS)
CELLS.update({
    GREEN: ("#A8F7A0", "#2FA84A"),               # a power light
    GOLD: ("#EED28E", "#96682A", 0.10),          # the showpiece's trim
    BEIGE: ("#F0E4C0", "#C4AE7C", 0.04),         # yellowed bezel plastic
    BEIGE_DARK: ("#D8CEB2", "#9E9170", 0.04),    # the painted steel cover behind it
    OLDGREY: ("#D2D6DC", "#8E96A6", 0.05),       # office grey
    OLDGREY_DARK: ("#A4AAB6", "#636B7C", 0.05),
    OFFWHITE: ("#F6F6F2", "#C6C9D4", 0.04),      # a clean white office case
    BLACK: ("#33363F", "#101118", 0.07),         # case black: never pure
    RED: ("#FF8D7C", "#D61F38"),                 # red light and trim
    BLUE: ("#8CC2FF", "#2458F0"),                # blue light and trim
})
_SKIN = None


def skin():
    """The tiers' one material; paints the atlas the first time it is asked for."""
    global _SKIN
    if _SKIN is None:
        os.makedirs(os.path.dirname(ATLAS), exist_ok=True)
        image = kit.write_atlas(ATLAS, CELLS, [(SPECTRUM, common.paint_spectrum), (SCREEN_PC, common.paint_pc_screen)])
        _SKIN = kit.atlas_material("JamNova_PCTiers", image)
        print("[pc-tiers] atlas:", ATLAS)
    return _SKIN


class Tier(Asset):
    """An Asset that wears the tiers' atlas and is built at the towers' scale."""

    def build(self, scale=SCALE):
        s = Matrix.Scale(scale, 4)
        name = lambda n: f"{self.prefix}_{n}"                                   # noqa: E731
        groups = {name(n): [p.placed(s) for p in pieces] for n, pieces in self.groups.items()}
        instances = {name(n): (pieces, [s @ m for m in ms]) for n, (pieces, ms) in self.instances.items()}
        materials = {name(n): m for n, m in self.materials.items()}
        report = kit.build_objects(self.collection, groups, instances, uv="swatch", material=skin(), materials=materials)
        for ob in bpy.data.collections[self.collection].objects:
            ob["jn_home"] = [v for row in ob.matrix_world for v in row]
        bpy.context.view_layer.update()
        return report


# --------------------------------------------------------------------------- outlines
def corners(points, segs=3):
    """An outline from (x, y, radius) corners (as in desk_set.py): one radius per corner, 0 keeps it sharp."""
    out, n = [], len(points)
    for i in range(n):
        p, r = Vector(points[i][:2]), points[i][2]
        d1 = (Vector(points[i - 1][:2]) - p).normalized()
        d2 = (Vector(points[(i + 1) % n][:2]) - p).normalized()
        theta = d1.angle(d2)
        if r <= 0 or theta > math.pi - 1e-3:
            out.append((p.x, p.y))
            continue
        turn = (math.pi - theta) * (1.0 if d2.x * d1.y - d2.y * d1.x >= 0 else -1.0)
        c = p + (d1 + d2).normalized() * (r / math.sin(theta / 2))
        start = p + d1 * (r / math.tan(theta / 2))
        a0 = math.atan2(start.y - c.y, start.x - c.x)
        steps = max(1, round(segs * abs(turn) / (math.pi / 2)))
        out.extend((c.x + r * math.cos(a0 + turn * k / steps), c.y + r * math.sin(a0 + turn * k / steps)) for k in range(steps + 1))
    return out


def shrunk(outline, w, h, d):
    """The outline of a w x h shape drawn in by d on every side (the front section of a moulded panel)."""
    return scaled(outline, (w - 2 * d) / w, (h - 2 * d) / h)


def grid(cx, cy, cols, rows, w, h, gx, gy, r=0.04):
    """A block of chunky rounded slots, cols x rows, gx and gy apart."""
    return [rrect(cx + (i - (cols - 1) / 2) * gx, cy + (j - (rows - 1) / 2) * gy, w, h, r, segs=1)
            for i in range(cols) for j in range(rows)]


def rows_of(cx, cy, n, w, h, gap, r=0.04):
    """n horizontal slots stacked about (cx, cy)."""
    return grid(cx, cy, 1, n, w, h, 0.0, gap, r)


def cols_of(cx, cy, n, w, h, gap, r=0.04):
    """n vertical slots side by side about (cx, cy)."""
    return grid(cx, cy, n, 1, w, h, gap, 0.0, r)


def edges_at(fr, *depths):
    tests = [at(fr, d) for d in depths]
    return lambda e: any(t(e) for t in tests)


# --------------------------------------------------------------------------- shared parts
def pad(x, y, r=0.19, h=0.13):
    """A rubber pad foot for the office towers."""
    return Piece.of(lathe(UP, x, y, [(r * 0.8, 0.0), (r, h * 0.35), (r, h)]), RUBBER)


def button(fr, cx, cy, r, d, cell):
    """A round push button standing out of a surface at depth d."""
    return Piece.of(lathe(fr, cx, cy, [(r, d - 0.02), (r, d + 0.045), (r * 0.72, d + 0.08), (0.0, d + 0.08)]), cell)


def back_office(add, depth, W, H, z0=0.30):
    """The back of an office tower: a galvanised plate carrying the supply's grille, a port plate and card slots."""
    top = H - 0.12
    zc = (z0 + top) / 2
    add("Metal", OLDGREY, plate(FK, rrect(0, zc, W - 0.24, top - z0, 0.06, segs=1), depth - 0.03, depth + 0.04, 0.03))
    s = depth + 0.04
    add("Metal", None, slotted(FK, rrect(0, top - 0.42, W - 0.50, 0.54, 0.08), s - 0.02, s + 0.075,
                               rows_of(0, top - 0.42, 3, W - 0.82, 0.09, 0.15), 0.025, OLDGREY_DARK))
    add("Metal", None, io_plate(FK, -(W / 2 - 0.40), zc - 0.22, s, cell=OLDGREY_DARK))
    add("Metal", None, slotted(FK, rrect(0.20, zc - 0.22, W - 0.86, 0.64, 0.07), s - 0.02, s + 0.075,
                               rows_of(0.20, zc - 0.22, 3, W - 1.08, 0.09, 0.19), 0.025, OLDGREY_DARK))


def back_gaming(add, depth, W, H, z0=0.50, cell=CAPS, compact=False):
    """Version 5's back on a tower: an exhaust ring with a turned boss between two port plates, a row of
    card slots, the supply plate with a bolt at each end. Everything on the centre line."""
    top = H - 0.20
    zc, w = (z0 + top) / 2, W - 0.30
    add("Case_Panels", cell, plate(FK, rrect(0, zc, w, top - z0, 0.16), depth - 0.03, depth + 0.05, 0.035))
    s, zf = depth + 0.05, top - (0.40 if compact else 0.45)
    zk, zs = (zf - 0.60, z0 + 0.27) if compact else (zf - 0.72, z0 + 0.36)       # card slots, supply plate
    hk = 0.34 if compact else 0.40
    add("Case_Trim", FRAMES, chamfer(ring(FK, ngon(0, zf, 0.29), ngon(0, zf, 0.19), s - 0.02, s + 0.085), width=0.025, where=at(FK, s + 0.085)))
    add("Case_Dark", DARK, lathe(FK, 0, zf, [(0.20, s - 0.02), (0.20, s + 0.04), (0.0, s + 0.04)]))
    add("Metal_Light", ALU, lathe(FK, 0, zf, [(0.12, s), (0.12, s + 0.095), (0.085, s + 0.12), (0.0, s + 0.12)]))
    add("Metal_Dark", None, io_plate(FK, -(w / 2 - 0.22), zf, s), io_plate(FK, w / 2 - 0.22, zf, s))
    add("Components_Dark", None, slotted(FK, rrect(0, zk, w - 0.30, hk, 0.10), s - 0.02, s + 0.075,
                                         cols_of(0, zk, 5 if w > 1.5 else 4, 0.11, hk - 0.16, 0.21, 0.045), 0.025, COMPONENT))
    add("Metal_Dark", None, slotted(FK, rrect(0, zs, w - 0.30, hk + 0.04, 0.10), s - 0.02, s + 0.075,
                                    rows_of(0, zs, 2, w - 0.80, 0.10, 0.17, 0.045), 0.025, STEEL))
    add("Metal_Light", ALU, *[stud(FK, x, zs, 0.055, s + 0.075) for x in (-(w / 2 - 0.27), w / 2 - 0.27)])


def mirror(poly):
    """The outline mirrored in x, still counter-clockwise."""
    return [(-x, y) for x, y in reversed(poly)]


def fans(a, spots, housing=CAPS, light=None):
    """Version 5's fan at each (position, normal, scale): housings and light rings merge into the case's
    groups, the rotors share one mesh. `light` is a cell, or a function of the fan's index giving a mapping."""
    body, ring_, rotor = gaming_pc.fan_parts()
    matrices = [placement(*spot) for spot in spots]
    for i, m in enumerate(matrices):
        a.add("Case_Trim", None, body.painted(housing).placed(m))
        a.add("Glow_Fan_Rings", None, ring_.painted(light(i) if callable(light) else light).placed(m))
    a.instances["Fan_Rotor"] = ([rotor], matrices)


# --------------------------------------------------------------------------- 1: beige office tower
def pc01():
    """Tier 1, low-end. A nineties beige box: a moulded bezel with two drive bays, a floppy slot and a
    slot vent in front of a plain painted cover on rubber pads. Geometry kept simple on purpose."""
    a = Tier("pc-tier-01", "PC01")
    add = a.add
    W, H = 1.5, 2.72
    XB, XF = -1.30, 1.02                           # back of the cover; where the bezel starts
    cx, D = (XB + XF) / 2, XF - XB

    for x in (XB + 0.34, XF - 0.20):
        for y in (-0.50, 0.50):
            add("Rubber", None, pad(x, y))
    add("Metal", STEEL, chamfer(prism(UP, rrect(cx, 0, D - 0.08, W - 0.10, 0.06), 0.10, 0.38), width=0.04, where=at(UP, 0.10)))
    add("Case", BEIGE_DARK, chamfer(prism(UP, rrect(cx, 0, D, W, 0.08), 0.30, H), width=0.07))

    # ---- the bezel: thicker than the cover, a little taller and wider, drawn in towards its face
    bw, bh, bz = W + 0.10, H - 0.02, (0.10 + H + 0.06) / 2
    o = rrect(0, bz, bw, bh, 0.12)
    bezel = loft(FX, [(o, XF - 0.05), (o, XF + 0.20), (shrunk(o, bw, bh, 0.06), XF + 0.30)])
    add("Bezel", BEIGE, chamfer(bezel, width=0.045, where=edges_at(FX, XF + 0.30, XF - 0.05)))
    s = XF + 0.30

    # ---- two drive bays (one with a tray), the floppy drive, power button and light, the slot vent
    add("Bezel_Bays", None, slotted(FX, rrect(0, 2.33, 1.16, 0.34, 0.05, segs=1), s - 0.02, s + 0.075,
                                    [rrect(0, 2.38, 0.90, 0.09, 0.035, segs=1)], 0.03, BEIGE_DARK))
    add("Bezel_Bays", OLDGREY, chamfer(prism(FX, rect(0.38, 2.24, 0.18, 0.09), s + 0.04, s + 0.11), width=0.025))
    add("Bezel_Bays", BEIGE_DARK, plate(FX, rrect(0, 1.92, 1.16, 0.34, 0.05, segs=1), s - 0.03, s + 0.06, 0.03))
    add("Bezel_Bays", None, slotted(FX, rrect(-0.16, 1.51, 0.84, 0.30, 0.05, segs=1), s - 0.02, s + 0.075,
                                    [rrect(-0.16, 1.54, 0.58, 0.09, 0.035, segs=1)], 0.03, BEIGE_DARK))
    add("Buttons", None, button(FX, 0.47, 1.51, 0.12, s, OLDGREY))
    add("Glow_Power", GREEN, stud(FX, 0.47, 1.21, 0.06, s))
    add("Bezel", None, slotted(FX, rrect(-0.12, 0.72, 1.00, 0.76, 0.07), s - 0.02, s + 0.075,
                               rows_of(-0.12, 0.72, 4, 0.72, 0.09, 0.16), 0.03, BEIGE))
    add("Metal", ALU, plate(FX, rrect(0.53, 0.50, 0.22, 0.22, 0.04, segs=1), s - 0.03, s + 0.045, 0.02))

    # ---- both sides: a stamped slot vent low towards the back; screws on the back edge
    for fr, sx in ((FA, 1), (FF, -1)):
        add("Case", None, slotted(fr, rrect(-0.52 * sx, 0.98, 0.92, 0.74, 0.08), W / 2 - 0.02, W / 2 + 0.075,
                                  cols_of(-0.52 * sx, 0.98, 4, 0.10, 0.48, 0.18), 0.03, BEIGE_DARK))
        add("Metal", STEEL, *[stud(fr, (XB + 0.10) * sx, z, 0.055, W / 2) for z in (0.62, 2.40)])
    back_office(add, -XB, W, H)
    return a


# --------------------------------------------------------------------------- 2: grey office tower
def pc02():
    """Tier 2, low-end. A turn-of-the-century grey tower: a bulging bezel with a dark arched inlay and a
    big round power button, a stamped side panel, and two stabiliser bars for feet."""
    a = Tier("pc-tier-02", "PC02")
    add = a.add
    W, H = 1.5, 2.56
    XB, XF = -1.30, 0.92
    cx, D = (XB + XF) / 2, XF - XB

    for x in (XB + 0.42, XF - 0.20):
        low, high = rrect(x, 0, 0.48, 2.06, 0.12), rrect(x, 0, 0.38, 1.84, 0.10)
        add("Trim", OLDGREY_DARK, chamfer(loft(UP, [(low, 0.0), (low, 0.10), (high, 0.22)]), width=0.03, where=at(UP, 0.22)))
    add("Case", OLDGREY_DARK, chamfer(prism(UP, rrect(cx, 0, D, W, 0.08), 0.16, H), width=0.07))

    # ---- the bezel bulges forwards and stands a little taller than the cover
    front, hw = 1.36, W / 2 + 0.05
    o = corners([(XF - 0.06, -hw, 0.0), (front, -hw, 0.34), (front, hw, 0.34), (XF - 0.06, hw, 0.0)], segs=4)
    about = (XF - 0.06, 0.0)
    bezel = loft(UP, [(scaled(o, 0.96, about=about), 0.08), (o, 0.40), (o, 2.22), (scaled(o, 0.93, about=about), H + 0.10)])
    add("Bezel", OLDGREY, chamfer(bezel, width=0.05, where=edges_at(UP, 0.08, H + 0.10)))
    s = front

    # ---- the dark arched inlay: drive, power button, light
    inlay = corners([(-0.40, 0.80, 0.10), (0.40, 0.80, 0.10), (0.40, 2.12, 0.36), (-0.40, 2.12, 0.36)], segs=4)
    add("Inlay", CAPS, plate(FX, inlay, s - 0.03, s + 0.05, 0.035))
    s2 = s + 0.05
    add("Inlay", None, slotted(FX, rrect(0, 1.72, 0.62, 0.28, 0.05, segs=1), s2 - 0.02, s2 + 0.065,
                               [rrect(0, 1.75, 0.44, 0.09, 0.035, segs=1)], 0.025, OLDGREY_DARK, depth=0.03))
    add("Buttons", None, button(FX, 0, 1.24, 0.17, s2, ALU))
    add("Glow_Power", GREEN, stud(FX, 0, 0.96, 0.06, s2))
    add("Bezel", None, slotted(FX, rrect(0, 0.56, 0.86, 0.30, 0.10), s - 0.02, s + 0.075,
                               rows_of(0, 0.56, 1, 0.60, 0.10, 0.0), 0.03, OLDGREY))

    # ---- sides: a stamped panel with cut corners; the show side has a slot vent
    for fr, sx in ((FA, 1), (FF, -1)):
        add("Case", OLDGREY_DARK, plate(fr, round_poly(cutrect(-0.20 * sx, 1.38, 1.70, 1.66, 0.28), 0.04, segs=1),
                                         W / 2 - 0.03, W / 2 + 0.05, 0.04))
    add("Case", None, slotted(FA, rrect(-0.42, 0.98, 0.80, 0.56, 0.07), W / 2 + 0.03, W / 2 + 0.125,
                              rows_of(-0.42, 0.98, 3, 0.56, 0.09, 0.15), 0.03, OLDGREY_DARK))
    back_office(add, -XB, W, H, z0=0.34)
    return a


# --------------------------------------------------------------------------- 3: white office tower
def pc03():
    """Tier 3, low-end. A newer white office tower: taller and cleaner, on a dark plinth under an
    overhanging lid, with a grey port strip and a block of square vents on the front."""
    a = Tier("pc-tier-03", "PC03")
    add = a.add
    W, H = 1.6, 2.96
    XB, XF = -1.35, 1.20
    cx, D = (XB + XF) / 2, XF - XB

    add("Base", OLDGREY_DARK, chamfer(prism(UP, rrect(cx, 0, D - 0.26, W - 0.26, 0.08), 0.0, 0.28), width=0.05, where=at(UP, 0.0)))
    add("Case", OFFWHITE, chamfer(prism(UP, rrect(cx, 0, D, W, 0.10), 0.20, H - 0.10), width=0.06, where=at(UP, 0.20)))
    wide, narrow = rrect(cx, 0, D + 0.10, W + 0.10, 0.13), rrect(cx, 0, D - 0.04, W - 0.04, 0.10)
    lid = loft(UP, [(wide, H - 0.15), (wide, H - 0.05), (narrow, H)])
    add("Case", OFFWHITE, chamfer(lid, width=0.03, where=at(UP, H - 0.15)))

    # ---- front: a panel standing a step proud, a grey strip of ports and the power button, a slim
    #      drive, and a block of square vents
    s = XF
    add("Case", OFFWHITE, plate(FX, rrect(0, 1.52, 1.36, 2.40, 0.09), s - 0.03, s + 0.05, 0.035))
    s1 = s + 0.05
    add("Trim", None, slotted(FX, rrect(-0.44, 1.62, 0.30, 1.96, 0.08), s1 - 0.02, s1 + 0.075,
                              rows_of(-0.44, 2.10, 3, 0.16, 0.09, 0.20), 0.03, OLDGREY_DARK))
    add("Buttons", None, button(FX, -0.44, 1.10, 0.10, s1 + 0.075, ALU))
    add("Glow_Power", GREEN, stud(FX, -0.44, 0.84, 0.055, s1 + 0.075))
    add("Trim", None, slotted(FX, rrect(0.22, 2.36, 0.84, 0.44, 0.07), s1 - 0.02, s1 + 0.075,
                              [rrect(0.22, 2.40, 0.62, 0.09, 0.035, segs=1)], 0.03, OLDGREY))
    add("Case", None, slotted(FX, rrect(0.22, 1.20, 0.84, 1.52, 0.07), s1 - 0.02, s1 + 0.075,
                              grid(0.22, 1.20, 2, 5, 0.26, 0.16, 0.36, 0.27), 0.03, OFFWHITE))

    # ---- sides: a square-holed vent on the show side, a plain stamped panel on the other
    add("Case", None, slotted(FA, rrect(0.28, 1.28, 1.16, 0.98, 0.08), W / 2 - 0.02, W / 2 + 0.075,
                              grid(0.28, 1.28, 3, 3, 0.24, 0.17, 0.33, 0.28), 0.03, OFFWHITE))
    add("Case", OFFWHITE, plate(FF, rrect(0, 1.52, 2.10, 2.20, 0.10), W / 2 - 0.03, W / 2 + 0.04, 0.035))
    back_office(add, -XB, W, H, z0=0.34)
    return a


# --------------------------------------------------------------------------- 4: black mesh tower
def hexes(cx, cy, r, gx, gy, rows, wide=3):
    """A honeycomb of chunky hexagonal holes: rows of `wide` and `wide - 1` alternately."""
    out = []
    for j in range(rows):
        n = wide if j % 2 == 0 else wide - 1
        for i in range(n):
            out.append(kit.ngon(cx + (i - (n - 1) / 2) * gx, cy + (j - (rows - 1) / 2) * gy, r, sides=6))
    return out


def pc04():
    """Tier 4, mid-range. The first gaming case: a tall black tower with its top front corner cut away for
    the controls, a honeycomb mesh front, slot vents in the roof and small blue lights."""
    a = Tier("pc-tier-04", "PC04")
    add = a.add
    W, H = 1.7, 3.0
    XB, XF, CUT = -1.40, 1.30, 0.46

    for x in (XB + 0.36, XF - 0.36):
        add("Case_Panels", CAPS, chamfer(prism(UP, rrect(x, 0, 0.46, W + 0.08, 0.10), 0.0, 0.24), width=0.05, where=at(UP, 0.0)))
    side = round_poly([(XB, 0.16), (XF, 0.16), (XF, H - CUT), (XF - CUT, H), (XB, H)], 0.10)
    add("Case", BLACK, chamfer(prism(FA, side, -W / 2, W / 2), width=0.07, where=edges_at(FA, -W / 2, W / 2)))

    # ---- front: a honeycomb mesh in a chunky frame, a blue bar under it
    s = XF
    add("Case_Panels", None, slotted(FX, rrect(0, 1.46, W - 0.24, 1.96, 0.12), s - 0.02, s + 0.075,
                                     hexes(0, 1.46, 0.15, 0.38, 0.29, 6), 0.035, SHELL))
    add("Glow_Accents", BLUE, chamfer(prism(FX, rrect(0, 0.31, 1.06, 0.12, 0.04, segs=1), s - 0.02, s + 0.06), width=0.025, where=at(FX, s + 0.06)))

    # ---- the cut corner carries the controls: two ports and a power button in a blue ring
    fs = Frame((XF - CUT / 2, 0, H - CUT / 2), (1, 0, 1), up=(-1, 0, 1))
    add("Case_Panels", None, slotted(fs, rrect(0, 0, 1.16, 0.40, 0.08), -0.02, 0.075,
                                     [rrect(x, 0, 0.18, 0.11, 0.04, segs=1) for x in (-0.36, -0.10)], 0.03, CAPS))
    add("Glow_Accents", BLUE, chamfer(kit.ring(fs, kit.ngon(0.30, 0, 0.15), kit.ngon(0.30, 0, 0.09), 0.05, 0.105), width=0.02, where=at(fs, 0.105)))
    add("Buttons", None, button(fs, 0.30, 0, 0.085, 0.075, ALU))

    # ---- roof: five slot vents behind the controls
    add("Case_Panels", None, slotted(UP, rrect(-0.38, 0, 1.56, W - 0.44, 0.12), H - 0.02, H + 0.075,
                                     cols_of(-0.38, 0, 5, 0.13, W - 0.84, 0.27, 0.05), 0.035, CAPS))

    # ---- sides: an angular stamped panel; the show side carries a blue bar along its foot
    panel = [(XB + 0.22, 0.44), (XF - 0.58, 0.44), (XF - 0.22, 0.80), (XF - 0.22, 2.22), (XF - 0.64, 2.64), (XB + 0.22, 2.64)]
    add("Case_Panels", SHELL, plate(FA, round_poly(panel, 0.05, segs=1), W / 2 - 0.03, W / 2 + 0.05, 0.04))
    add("Case_Panels", SHELL, plate(FF, round_poly(mirror(panel), 0.05, segs=1), W / 2 - 0.03, W / 2 + 0.05, 0.04))
    add("Glow_Accents", BLUE, chamfer(prism(FA, rrect(-0.30, 0.66, 1.30, 0.11, 0.04, segs=1), W / 2 + 0.03, W / 2 + 0.105), width=0.025, where=at(FA, W / 2 + 0.105)))
    back_gaming(add, -XB, W, H, z0=0.42)
    return a


# --------------------------------------------------------------------------- 5: red angular tower
def slashes(cx, cy, n, w, h, rise, gap):
    """n slanted slots stacked about (cx, cy): each w wide, h thick, rising by `rise` from left to right."""
    out = []
    for j in range(n):
        y = cy + (j - (n - 1) / 2) * gap
        out.append([(cx - w / 2, y - rise / 2 - h / 2), (cx + w / 2, y + rise / 2 - h / 2),
                    (cx + w / 2, y + rise / 2 + h / 2), (cx - w / 2, y - rise / 2 + h / 2)])
    return out


def pc05():
    """Tier 5, mid-range. An aggressive black case: a prow-shaped front with slanted vents that meet in
    chevrons, a red light down the nose with a plain diamond mark, a red belt round a stepped base, and
    a red slash across an angular side panel."""
    a = Tier("pc-tier-05", "PC05")
    add = a.add
    W, H = 1.8, 3.10
    XB, XS, XN, NOSE = -1.40, 1.06, 1.50, 0.36               # back, where the prow starts, the nose, its half width
    plan = [(XB, -W / 2), (XS, -W / 2), (XN, -NOSE), (XN, NOSE), (XS, W / 2), (XB, W / 2)]
    o = round_poly(plan, 0.09)
    O = (0.0, 0.0)

    # ---- stepped base with a red belt; body; a roof that leans in
    base = loft(UP, [(scaled(o, 1.05, about=O), 0.0), (scaled(o, 1.05, about=O), 0.14), (scaled(o, 0.97, about=O), 0.36)])
    add("Case_Panels", CAPS, chamfer(base, width=0.04, where=at(UP, 0.0)))
    add("Glow_Belt", RED, chamfer(kit.ring(UP, scaled(o, 1.025, about=O), scaled(o, 0.93, about=O), 0.34, 0.44), width=0.022))
    add("Case", BLACK, prism(UP, o, 0.40, 2.82))
    roof = loft(UP, [(scaled(o, 1.04, about=O), 2.78), (scaled(o, 1.04, about=O), 2.90), (scaled(o, 0.88, about=O), H)])
    add("Case_Panels", CAPS, chamfer(roof, width=0.04, where=edges_at(UP, 2.78, H)))
    add("Case_Panels", None, slotted(UP, rrect(-0.30, 0, 1.40, 1.06, 0.12), H - 0.02, H + 0.075,
                                     [[(x - 0.20, -0.36), (x - 0.06, -0.36), (x + 0.20, 0.36), (x + 0.06, 0.36)] for x in (-0.72, -0.44, -0.16, 0.12)],
                                     0.035, CAPS))

    # ---- the prow: slanted vents on both cheeks, rising towards the nose
    for sy in (-1, 1):
        mid = ((XS + XN) / 2, sy * (W / 2 + NOSE) / 2, 0.0)
        cheek = Frame(mid, (W / 2 - NOSE, sy * (XN - XS), 0.0))
        add("Case_Panels", None, slotted(cheek, rrect(0, 1.60, 0.50, 2.04, 0.09), -0.02, 0.075,
                                         slashes(0, 1.60, 6, 0.30, 0.11, -0.14 * sy, 0.30), 0.03, SHELL))

    # ---- the nose: a red light bar in two lengths, a diamond mark between them, the power button on top
    s = XN
    for z0, z1 in ((0.62, 1.34), (1.94, 2.62)):
        add("Glow_Accents", RED, chamfer(prism(FX, rrect(0, (z0 + z1) / 2, 0.15, z1 - z0, 0.05, segs=1), s - 0.02, s + 0.07),
                                         width=0.03, where=at(FX, s + 0.07)))
    diamond = [(0.0, 1.38), (0.23, 1.64), (0.0, 1.90), (-0.23, 1.64)]
    add("Metal_Light", ALU, plate(FX, diamond, s - 0.03, s + 0.06, 0.03))
    add("Glow_Accents", RED, plate(FX, scaled(diamond, 0.48, about=(0.0, 1.64)), s + 0.03, s + 0.10, 0.025))

    # ---- sides: an angular panel with a red slash; the far side has the panel and three slot vents
    panel = [(XB + 0.24, 0.62), (0.52, 0.62), (0.92, 1.10), (0.92, 2.56), (XB + 0.66, 2.56), (XB + 0.24, 2.08)]
    add("Case_Panels", SHELL, plate(FA, round_poly(panel, 0.05, segs=1), W / 2 - 0.03, W / 2 + 0.05, 0.04))
    add("Case_Panels", SHELL, plate(FF, round_poly(mirror(panel), 0.05, segs=1), W / 2 - 0.03, W / 2 + 0.05, 0.04))
    slash = [(-0.62, 0.92), (-0.38, 0.92), (0.40, 2.26), (0.16, 2.26)]
    add("Glow_Accents", RED, plate(FA, slash, W / 2 + 0.03, W / 2 + 0.105, 0.03))
    add("Case_Panels", None, slotted(FF, rrect(0.20, 1.58, 1.20, 0.72, 0.09), W / 2 + 0.03, W / 2 + 0.125,
                                     rows_of(0.20, 1.58, 3, 0.86, 0.11, 0.20, 0.045), 0.03, SHELL))
    add("Buttons", None, button(UP, 0.92, 0, 0.09, H, ALU))
    back_gaming(add, -XB, W, H - 0.10, z0=0.56)
    return a


# --------------------------------------------------------------------------- 6: blue cube with handles
def holes(cx, cy, r, gx, gy, rows, wide):
    """Round holes in staggered rows (10 sides each, like everything round)."""
    out = []
    for j in range(rows):
        n = wide if j % 2 == 0 else wide - 1
        for i in range(n):
            out.append(kit.ngon(cx + (i - (n - 1) / 2) * gx, cy + (j - (rows - 1) / 2) * gy, r))
    return out


def pc06():
    """Tier 6, mid-range. A stocky black cube you could carry to a tournament: two arched handles, turned
    feet, round-holed side panels and, for the first time, two big blue-lit fans showing in the front."""
    a = Tier("pc-tier-06", "PC06")
    add = a.add
    W, H = 2.2, 2.50
    XB, XF = -1.30, 1.30
    o = rrect(0, 0, XF - XB, W, 0.22)
    O = (0.0, 0.0)

    for x in (XB + 0.36, XF - 0.36):
        for y in (-W / 2 + 0.36, W / 2 - 0.36):
            add("Metal_Dark", None, foot(x, y))
    base = loft(UP, [(scaled(o, 0.94, about=O), 0.18), (o, 0.30), (o, 0.46), (scaled(o, 0.97, about=O), 0.56)])
    add("Case_Panels", CAPS, chamfer(base, width=0.05, where=at(UP, 0.18)))
    add("Glow_Belt", BLUE, chamfer(kit.ring(UP, scaled(o, 1.02, about=O), scaled(o, 0.93, about=O), 0.33, 0.43), width=0.022))
    add("Case", BLACK, prism(UP, scaled(o, 0.97, about=O), 0.52, H - 0.20))
    cap = loft(UP, [(scaled(o, 0.97, about=O), H - 0.26), (o, H - 0.16), (o, H - 0.08), (scaled(o, 0.93, about=O), H)])
    add("Case_Panels", CAPS, chamfer(cap, width=0.05, where=at(UP, H)))

    # ---- front: two big fans side by side in a deep frame, a strip of round holes above and below
    s = (XF - XB) / 2 * 0.97
    zf, big = 1.36, 1.30
    add("Case_Dark", DARK, plate(FX, rrect(0, zf, 1.94, 1.02, 0.10), s - 0.03, s + 0.03, 0.02))
    frame = kit.ring(FX, rrect(0, zf, 2.02, 1.10, 0.20), rrect(0, zf, 1.84, 0.96, 0.14), s - 0.03, s + 0.13)
    add("Case_Panels", CAPS, chamfer(frame, width=0.05, where=at(FX, s + 0.13)))
    fans(a, [((s + 0.03, y, zf), (1, 0, 0), big) for y in (-0.47, 0.47)], housing=CAPS, light=BLUE)
    for z in (0.67, 2.06):
        add("Case_Panels", None, slotted(FX, rrect(0, z, 1.60, 0.22, 0.09), s - 0.02, s + 0.075,
                                         [kit.ngon(y, z, 0.075) for y in (-0.60, -0.36, -0.12, 0.12, 0.36, 0.60)], 0.025, CAPS))
    add("Buttons", None, button(FX, 0.92, 2.06, 0.075, s, ALU))

    # ---- sides: round-holed panels
    for fr in (FA, FF):
        add("Case_Panels", None, slotted(fr, rrect(0, 1.34, 2.06, 1.44, 0.16), W / 2 * 0.97 - 0.02, W / 2 * 0.97 + 0.075,
                                         holes(0, 1.34, 0.125, 0.36, 0.31, 4, 5), 0.035, SHELL))

    # ---- roof: two arched handles on collars, three slot vents between them
    for x in (-0.84, 0.84):
        add("Metal_Dark", STEEL, pipe(fillet([(x, -0.66, H - 0.06), (x, -0.66, H + 0.30), (x, 0.66, H + 0.30), (x, 0.66, H - 0.06)], 0.17, 4), 0.09))
        add("Metal_Light", ALU, *[collar(UP, x, y, 0.09, H + 0.025, 0.07, 0.045) for y in (-0.66, 0.66)])
    add("Case_Panels", None, slotted(UP, rrect(0, 0, 1.06, 1.50, 0.12), H - 0.02, H + 0.075,
                                     cols_of(0, 0, 3, 0.13, 1.10, 0.28, 0.05), 0.035, CAPS))
    back_gaming(add, s, W, H, z0=0.56, compact=True)
    return a


# --------------------------------------------------------------------------- high-end: lights and components
class Lights:
    """Light mappings kept to one stretch of the set's spectrum strip, so a tower can glow in one mood
    (0-0.3 ice, 0.45-0.9 violet to magenta, 0-1 everything) without a new colour on the atlas."""

    def __init__(self, s0, s1):
        self.s0, self.s1 = s0, s1

    def around(self, fr, cx, cy, phase=0.0, rim=0.5):
        s0, s1 = self.s0, self.s1

        def uv(co, n, c):
            rel = co - fr.o
            turn = math.atan2(rel.dot(fr.u) - cy, rel.dot(fr.r) - cx) / (2 * math.pi)
            return spec_uv(s0 + (s1 - s0) * tri(turn + phase), 0.5 if n.dot(fr.n) > 0.5 else rim)
        return uv

    def along(self, axis, lo, hi, flip=False, facing=None):
        a, b = (self.s1, self.s0) if flip else (self.s0, self.s1)
        return along(axis, lo, hi, a, b, facing=facing)

    def ring(self, i):
        return self.around(UP, 0, 0, phase=0.17 * i)

    def bar(self, fr, cx, cy, w, h, d0, d1, vertical=False):
        return light_bar(fr, cx, cy, w, h, d0, d1, self.s0, self.s1, vertical)


def shell_uv(cell, z0, z1):
    """A body shell: its colour outside, dark where a face looks into the cavity (version 5's way: no lining)."""
    def uv(co, n, c):
        t = (co.z - z0) / (z1 - z0)
        if abs(n.z) < 0.5 and n.x * c.x + n.y * c.y < 0:
            return cell_uv(DARK, 0.25 + 0.5 * t)
        return cell_uv(cell, t * (1 - kit.TOP_LIGHT) + kit.TOP_LIGHT * (0.5 + 0.5 * n.z))
    return uv


def window(a, fr, cx, zc, w, h, face, cell, strip=None, fat=0.28, r=0.12):
    """Version 5's window: a raised frame, optionally one continuous light strip inside it, glass."""
    frame = kit.ring(fr, rrect(cx, zc, w + fat, h + fat - 0.04, 0.20), rrect(cx, zc, w - 0.08, h - 0.08, r - 0.04), face - 0.04, face + 0.07)
    a.add("Case_Frames", cell, chamfer(frame, width=0.055 if fat > 0.24 else 0.04, where=at(fr, face + 0.07)))
    if strip is not None:
        band = kit.ring(fr, rrect(cx, zc, w + 0.04, h + 0.04, r + 0.02), rrect(cx, zc, w - 0.27, h - 0.27, 0.03), face - 0.09, face - 0.02)
        a.add("Glow_Window_Strip", strip, chamfer(band, width=0.02, where=at(fr, face - 0.02)))
    a.add("Glass", None, prism(fr, rect(cx, zc, w + 0.06, h + 0.06), face - 0.12, face - 0.09))
    a.materials["Glass"] = kit.flat_material("JamNova_Glass", "#141C2B", 0.3)


def board(a, cx, cz, w, h, bd):
    """The motherboard: its face is at depth bd of the show side; everything else stands on it."""
    a.add("Motherboard", BOARD, chamfer(prism(FA, rrect(cx, cz, w, h, 0.08), bd - 0.065, bd), width=0.03, where=at(FA, bd)))


def memory(a, xs, cz, bd, glow):
    """Memory sticks with a fat light bar each (one modelled, the rest copies), as in version 5."""
    stick = Piece.of(block(FA, rrect(0, cz, 0.13, 0.46, 0.03, segs=1), bd - 0.01, bd + 0.19))
    bar = Piece.of(chamfer(prism(FA, rrect(0, cz, 0.09, 0.36, 0.03, segs=1), bd + 0.18, bd + 0.225), width=0.02, where=at(FA, bd + 0.225)))
    for i, x in enumerate(xs):
        a.add("Components_Dark", COMPONENT, stick.placed(Matrix.Translation((x, 0, 0))))
        a.add("Glow_RAM", glow(i), bar.placed(Matrix.Translation((x, 0, 0))))


def pump(a, px, pz, bd, glow, trim=ALU):
    """Version 5's pump: a chamfered plate, a turned body with a waist and a flange, a glowing cap."""
    q = lambda d: bd + 0.66 + d                                                       # noqa: E731  (version 5's depths)
    a.add("Metal_Dark", STEEL, chamfer(prism(FA, rrect(px, pz, 0.52, 0.52, 0.10), q(-0.67), q(-0.50)), width=0.05, where=at(FA, q(-0.50))))
    a.add("Metal_Light", trim, lathe(FA, px, pz, [(0.21, q(-0.52)), (0.21, q(-0.45)), (0.165, q(-0.41)), (0.165, q(-0.35)),
                                                  (0.205, q(-0.31)), (0.205, q(-0.27)), (0.165, q(-0.235)), (0.0, q(-0.235))]))
    a.add("Glow_Accents", glow, lathe(FA, px, pz, [(0.12, q(-0.25)), (0.12, q(-0.215)), (0.085, q(-0.195)), (0.0, q(-0.195))]))


def manifold(a, px, pz, bd, trim=ALU):
    """A block on the pump's side with two port nuts; returns (port x, tube plane y, upper z, lower z)."""
    q = lambda d: bd + 0.66 + d                                                       # noqa: E731
    mx, ty = px + 0.42, -q(-0.30)
    a.add("Metal_Dark", STEEL, chamfer(prism(FA, rrect(mx - 0.12, pz, 0.24, 0.52, 0.05, segs=1), q(-0.62), q(-0.20)), width=0.045))
    for z in (pz + 0.11, pz - 0.11):
        a.add("Metal_Light", trim, lathe(FX, ty, z, [(0.105, mx - 0.03), (0.105, mx + 0.055), (0.082, mx + 0.08), (0.082, mx + 0.09)]))
    return mx, ty, pz + 0.11, pz - 0.11


def card(a, cx, cz, bd, length, fan_xs, strip, fan_scale=0.72):
    """Version 5's graphics card: a steel core with cut corners, a dark cover with the fans sunk into it,
    an aluminium backplate that overhangs, a top bar carrying a light strip. Returns the fans' places."""
    q = lambda d: bd + 0.66 + d                                                       # noqa: E731

    def wells(lip=0.0):
        return kit.to_bm([Piece.of(prism(FA, kit.ngon(cx + x, cz + 0.01, FAN_R * fan_scale + 0.005 + lip), q(0.23), q(0.6))) for x in fan_xs])
    core = chamfer(prism(FA, round_poly(cutrect(cx, cz, length, 0.66, 0.12), 0.03, segs=1), q(-0.13), q(0.30)), width=0.07)
    a.add("Metal_Dark", STEEL, cut(core, wells()))
    cover = cut(prism(FA, round_poly(cutrect(cx, cz + 0.01, length - 0.14, 0.56, 0.16), 0.03, segs=1), q(0.26), q(0.38)), wells(0.035))
    a.add("Components_Dark", COMPONENT, chamfer(cover, width=0.04, where=at(FA, q(0.38))))
    a.add("Metal_Light", ALU, chamfer(prism(FA, rrect(cx, cz, length + 0.08, 0.74, 0.06, segs=1), q(-0.19), q(-0.12)), width=0.03))
    a.add("Components_Dark", COMPONENT, chamfer(prism(FA, rrect(cx, cz + 0.385, length + 0.04, 0.15, 0.05, segs=1), q(-0.16), q(0.34)), width=0.04))
    a.add("Glow_Accents", strip, chamfer(prism(FA, rrect(cx, cz + 0.385, length - 0.26, 0.09, 0.03, segs=1), q(0.32), q(0.367)),
                                         width=0.018, where=at(FA, q(0.367))))
    return [(FA.p(cx + x, cz + 0.01, q(0.23)), (0, -1, 0), fan_scale) for x in fan_xs]


def air_cooler(a, cx, cz, bd, glow, cell):
    """A tower cooler: a block on the board, four fat fins, a cover plate carrying a light ring."""
    a.add("Metal_Dark", STEEL, chamfer(prism(FA, rrect(cx, cz, 0.40, 0.40, 0.06), bd - 0.01, bd + 0.17), width=0.04, where=at(FA, bd + 0.17)))
    for k in range(4):
        fin = prism(FA, rrect(cx, cz - 0.225 + 0.15 * k, 0.64, 0.10, 0.03, segs=1), bd + 0.14, bd + 0.60)
        a.add("Metal_Light", ALU, chamfer(fin, width=0.028))
    a.add("Components_Light", cell, chamfer(prism(FA, rrect(cx, cz, 0.50, 0.50, 0.08), bd + 0.57, bd + 0.68), width=0.04, where=at(FA, bd + 0.68)))
    a.add("Glow_Accents", glow, chamfer(kit.ring(FA, kit.ngon(cx, cz, 0.18), kit.ngon(cx, cz, 0.105), bd + 0.66, bd + 0.725), width=0.02, where=at(FA, bd + 0.725)))


def roof(a, o, zc_, spots_x, cap_cell, deck_plan, deck_cell):
    """Version 5's roof: a cap that bellies out and tucks back in, fan wells sunk through a raised deck.
    Returns (the deck's top, the fans' places)."""
    O = (0.0, 0.0)
    z_well, z_cap, z_deck = zc_ + 0.10, zc_ + 0.23, zc_ + 0.27

    def wells(lip=0.0):
        return kit.to_bm([Piece.of(prism(UP, kit.ngon(x, 0.0, FAN_R + 0.005 + lip), z_well, z_deck + 0.3)) for x in spots_x])
    cap = loft(UP, [(scaled(o, 0.955, about=O), zc_), (o, zc_ + 0.08), (o, zc_ + 0.14), (scaled(o, 0.94, about=O), z_cap)])
    chamfer(cap, width=0.08, where=at(UP, z_cap))
    chamfer(cap, width=0.04, where=at(UP, zc_))
    if spots_x:
        cap = cut(cap, wells())
    a.add("Case_Caps", cap_cell, crease(cap, edges_at(UP, zc_ + 0.08, zc_ + 0.14)))
    deck = prism(UP, deck_plan, z_cap, z_deck)
    if spots_x:
        deck = cut(deck, wells(0.02))
    a.add("Case_Frames", deck_cell, chamfer(deck, width=0.03, where=at(UP, z_deck)))
    return z_deck, [((x, 0.0, z_well), (0, 0, 1), 1.0) for x in spots_x]


# --------------------------------------------------------------------------- 7: white glass tower
def pc07():
    """Tier 7, high-end. The first showcase build: a white tower on two skids with smoked glass on the
    side and the front, three ice-lit fans, and the parts on show: board, tower cooler, lit memory, a
    two-fan graphics card over a white shroud. One cool colour of light."""
    a = Tier("pc-tier-07", "PC07")
    add = a.add
    lit = Lights(0.0, 0.30)
    W, X1 = 1.8, 1.35
    D, O = 2 * X1, (0.0, 0.0)
    ZB, ZC = 0.56, 2.72
    zc, INS, WALL = (ZB + ZC) / 2, 0.07, 0.17
    face_y, face_x = W / 2 - INS, X1 - INS
    bd = -(face_y - WALL - 0.065)
    o = rrect(0, 0, D, W, 0.20)

    for x in (-0.86, 0.86):
        add("Case_Frames", FRAMES, chamfer(prism(UP, rrect(x, 0, 0.44, W - 0.14, 0.10), 0.0, 0.30), width=0.05, where=at(UP, 0.0)))
    base = loft(UP, [(scaled(o, 0.93, about=O), 0.20), (scaled(o, 0.985, about=O), 0.30), (scaled(o, 0.985, about=O), 0.46), (scaled(o, 0.955, about=O), ZB)])
    add("Case", WHITE, chamfer(base, width=0.06, where=edges_at(UP, 0.20, ZB)))

    side, front = (-0.19, 1.76, 1.84), (0.0, 1.04, 1.84)    # the side opening stops 0.04 short of the back wall's inner corner:
    #                                                          cut through that corner, it left a zero-area triangle (L-046)
    shell = kit.ring(UP, rrect(0, 0, D - 2 * INS, W - 2 * INS, 0.13), rrect(0, 0, D - 2 * (INS + WALL), W - 2 * (INS + WALL), 0.02), ZB - 0.06, ZC + 0.06)
    cutters = kit.to_bm([Piece.of(prism(FA, rrect(side[0], zc, side[1], side[2], 0.12), 0.4, 1.2)),
                         Piece.of(prism(FX, rrect(front[0], zc, front[1], front[2], 0.12), 0.9, 1.8))])
    add("Case", shell_uv(WHITE, ZB, ZC), cut(shell, cutters))
    floor = rrect(0, 0, D - 2 * (INS + WALL) + 0.04, W - 2 * (INS + WALL) + 0.04, 0.02)
    add("Case_Dark", DARK, prism(UP, floor, ZB - 0.01, ZB + 0.04), prism(UP, floor, ZC - 0.04, ZC + 0.01))
    window(a, FA, side[0], zc, side[1], side[2], face_y, WHITE, fat=0.22)
    window(a, FX, front[0], zc, front[1], front[2], face_x, WHITE, fat=0.22)

    # ---- roof: a plain cap, a slotted vent, the power button in a light ring
    z_deck, _ = roof(a, o, ZC, (), WHITE, rrect(0, 0, D - 0.60, W - 0.60, 0.14), WHITE)
    add("Case", None, slotted(UP, rrect(-0.22, 0, 1.50, W - 0.72, 0.10), z_deck - 0.02, z_deck + 0.075,
                              cols_of(-0.22, 0, 5, 0.13, W - 1.08, 0.27, 0.05), 0.035, WHITE))
    add("Glow_Accents", lit.around(UP, 0.86, 0), chamfer(kit.ring(UP, kit.ngon(0.86, 0, 0.15), kit.ngon(0.86, 0, 0.09), z_deck - 0.02, z_deck + 0.05), width=0.02, where=at(UP, z_deck + 0.05)))
    add("Buttons", None, button(UP, 0.86, 0, 0.085, z_deck + 0.02, ALU))

    # ---- front: three fans on a dark plate behind the glass
    add("Case_Dark", DARK, chamfer(prism(FX, rrect(0, zc, 0.80, 1.96, 0.08), face_x - 0.36, face_x - 0.26), width=0.03, where=at(FX, face_x - 0.26)))
    spots = [((face_x - 0.26, 0.0, z), (1, 0, 0), 0.80) for z in (zc - 0.57, zc, zc + 0.57)]

    # ---- inside, laid out for the side window: shroud with a light strip, board, cooler, memory, card
    add("Components_Light", WHITE, chamfer(prism(UP, rrect(-0.115, 0.0, 1.95, 1.24, 0.08), ZB + 0.005, ZB + 0.36), width=0.08, where=at(UP, ZB + 0.36)))
    add("Glow_Accents", lit.along((1, 0, 0), -1.0, 0.5, facing=(0, -1, 0)),
        chamfer(prism(FA, rrect(-0.25, ZB + 0.24, 1.50, 0.09, 0.03, segs=1), 0.605, 0.647), width=0.018, where=at(FA, 0.647)))
    board(a, -0.24, 1.80, 1.72, 1.60, bd)
    air_cooler(a, -0.56, 2.14, bd, lit.around(FA, -0.56, 2.14), WHITE)
    memory(a, (0.08, 0.25), 2.14, bd, lambda i: lit.along((0, 0, 1), 1.96, 2.32, flip=bool(i), facing=(0, -1, 0)))
    spots += card(a, -0.24, 1.31, bd, 1.50, (-0.36, 0.36), lit.along((1, 0, 0), -0.86, 0.38, flip=True, facing=(0, -1, 0)))
    fans(a, spots, housing=WHITE, light=lit.ring)

    # ---- far side: a slotted panel with a light bar; back as version 5
    add("Case", None, slotted(FF, rrect(0, zc, 2.24, 1.90, 0.18), face_y - 0.04, face_y + 0.07,
                              rows_of(0, zc + 0.48, 3, 1.44, 0.11, 0.18, 0.05), 0.035, WHITE))
    add("Glow_Accents", None, lit.bar(FF, 0, zc - 0.38, 1.30, 0.11, face_y + 0.05, face_y + 0.12))
    back_gaming(add, face_x, W, ZC + 0.14, z0=ZB + 0.08, cell=WHITE)
    return a


# --------------------------------------------------------------------------- 8: black angular showcase
def pc08():
    """Tier 8, high-end. A black showcase with its front corners cut away, standing on two angular
    bridges under two angular carry rails: two very large fans behind the front glass, two more in the
    roof, a liquid cooler whose tubes rise to them, four lit memory sticks and a three-fan card.
    Violet to magenta light, a light belt round the base and a light strip round the side window."""
    a = Tier("pc-tier-08", "PC08")
    add = a.add
    lit = Lights(0.45, 0.92)
    W, X0, X1, C = 1.9, -1.40, 1.45, 0.34
    O = (0.0, 0.0)
    ZB, ZC = 0.60, 2.76
    zc, INS, WALL = (ZB + ZC) / 2, 0.07, 0.17
    face_y, face_x = W / 2 - INS, X1 - INS
    bd = -(face_y - WALL - 0.065)
    plan = [(X0, -W / 2), (X1 - C, -W / 2), (X1, -W / 2 + C), (X1, W / 2 - C), (X1 - C, W / 2), (X0, W / 2)]
    o = round_poly(plan, 0.10)

    # ---- two bridges, a base that bellies out with a light belt at its widest
    for x in (-0.90, 0.92):
        add("Case_Caps", CAPS, chamfer(prism(FX, [(-1.07, 0.0), (1.07, 0.0), (0.90, 0.42), (-0.90, 0.42)], x - 0.24, x + 0.24), width=0.05))
    base = loft(UP, [(scaled(o, 0.93, about=O), 0.26), (scaled(o, 0.985, about=O), 0.36), (scaled(o, 0.985, about=O), 0.50), (scaled(o, 0.955, about=O), ZB)])
    add("Case_Caps", CAPS, chamfer(base, width=0.06, where=edges_at(UP, 0.26, ZB)))
    add("Glow_Base_Band", lit.around(UP, 0, 0, phase=0.1), chamfer(kit.ring(UP, scaled(o, 1.02, about=O), scaled(o, 0.94, about=O), 0.385, 0.475), width=0.022))

    # ---- body shell with a window in the side and one in the front
    body = inset(plan, INS)
    side, front = (-0.20, 1.92, 1.84), (0.0, 0.86, 1.84)
    shell = kit.ring(UP, round_poly(body, 0.05, segs=4), round_poly(inset(body, WALL), 0.02, segs=4), ZB - 0.06, ZC + 0.06)   # 4: the 45-degree corners split evenly
    cutters = kit.to_bm([Piece.of(prism(FA, rrect(side[0], zc, side[1], side[2], 0.12), 0.4, 1.2)),
                         Piece.of(prism(FX, rrect(front[0], zc, front[1], front[2], 0.12), 1.0, 1.9))])
    add("Case", shell_uv(BLACK, ZB, ZC), cut(shell, cutters))
    floor = inset(body, WALL - 0.02)
    add("Case_Dark", DARK, prism(UP, floor, ZB - 0.01, ZB + 0.04), prism(UP, floor, ZC - 0.04, ZC + 0.01))
    window(a, FA, side[0], zc, side[1], side[2], face_y, FRAMES, strip=lit.around(FA, side[0], zc))
    window(a, FX, front[0], zc, front[1], front[2], face_x, FRAMES, fat=0.22)

    # ---- roof: two fans in wells, two angular rails
    z_deck, spots = roof(a, o, ZC, (-0.66, 0.20), CAPS, round_poly(inset(plan, 0.30), 0.12), FRAMES)
    outer = [(-1.22, z_deck - 0.10), (1.02, z_deck - 0.10), (0.76, z_deck + 0.40), (-0.96, z_deck + 0.40)]
    inner = [(-1.00, z_deck + 0.06), (0.82, z_deck + 0.06), (0.66, z_deck + 0.26), (-0.84, z_deck + 0.26)]
    for d in (0.50, -0.50):
        add("Metal_Light", ALU, chamfer(kit.ring(FA, outer, inner, d - 0.08, d + 0.08), width=0.035))
    add("Buttons", None, button(UP, 0.92, 0, 0.085, z_deck, ALU))

    # ---- front: two very large fans on a dark plate
    add("Case_Dark", DARK, chamfer(prism(FX, rrect(0, zc, 0.92, 1.96, 0.08), face_x - 0.42, face_x - 0.32), width=0.03, where=at(FX, face_x - 0.32)))
    spots += [((face_x - 0.32, 0.0, z), (1, 0, 0), 1.18) for z in (zc - 0.47, zc + 0.47)]

    # ---- inside: shroud with a light strip, board, pump and manifold, two tubes to the roof, memory, card
    shroud = round_poly([(-1.14, -0.66), (0.58, -0.66), (0.94, -0.30), (0.94, 0.68), (-1.14, 0.68)], 0.08)
    add("Components_Dark", COMPONENT, chamfer(prism(UP, shroud, ZB + 0.005, ZB + 0.36), width=0.08, where=at(UP, ZB + 0.36)))
    add("Glow_Accents", lit.along((1, 0, 0), -1.05, 0.45, facing=(0, -1, 0)),
        chamfer(prism(FA, rrect(-0.30, ZB + 0.24, 1.50, 0.09, 0.03, segs=1), 0.645, 0.687), width=0.018, where=at(FA, 0.687)))
    board(a, -0.28, 1.84, 1.74, 1.62, bd)
    px, pz = -0.80, 2.14
    pump(a, px, pz, bd, lit.around(FA, px, pz))
    mx, ty, zu, zl = manifold(a, px, pz, bd)
    for z0, xv, bend in ((zu, mx + 0.32, 0.16), (zl, mx + 0.54, 0.38)):
        add("Tubes", COOLANT, pipe(fillet([(mx - 0.04, ty, z0), (xv, ty, z0), (xv, ty, ZC)], bend, 6), 0.065))
        add("Metal_Light", ALU, lathe(UP, xv, ty, [(0.085, ZC - 0.13), (0.12, ZC - 0.10), (0.12, ZC - 0.02)]))
    memory(a, (0.30, 0.45, 0.60, 0.75), 2.10, bd, lambda i: lit.along((0, 0, 1), 1.92, 2.28, flip=bool(i % 2), facing=(0, -1, 0)))
    spots += card(a, -0.24, 1.36, bd, 1.72, (-0.50, 0.0, 0.50), lit.along((1, 0, 0), -0.97, 0.49, flip=True, facing=(0, -1, 0)), fan_scale=0.60)
    fans(a, spots, housing=CAPS, light=lit.ring)

    # ---- far side and back
    add("Case_Frames", None, slotted(FF, rrect(0.02, zc, 2.36, 1.92, 0.18), face_y - 0.04, face_y + 0.07,
                                     rows_of(0.02, zc + 0.50, 3, 1.50, 0.11, 0.18, 0.05), 0.035))
    add("Case", BLACK, plate(FF, rrect(0.02, zc - 0.36, 1.76, 0.90, 0.14), face_y + 0.04, face_y + 0.125, 0.035))
    add("Glow_Accents", None, lit.bar(FF, 0.02, zc - 0.36, 1.30, 0.11, face_y + 0.09, face_y + 0.16))
    back_gaming(add, -X0 - INS, W, ZC + 0.14, z0=ZB + 0.08)
    return a


# --------------------------------------------------------------------------- 9: the showpiece
def pc09():
    """Tier 9, high-end: the prestige build. A tall gunmetal tower on a stepped pedestal, held by four
    corner pillars that rise past the roof into gold finials and carry a gold crown rail. Glass on the
    side and the front with a light strip round each; a coolant reservoir standing on show behind the
    front glass, hard tubes from the pump, two graphics cards, four lit memory sticks, three fans in
    the roof. The whole spectrum of the set's light, and its only gold."""
    a = Tier("pc-tier-09", "PC09")
    add = a.add
    lit = Lights(0.0, 1.0)
    W, X1 = 2.1, 1.40
    D, O = 2 * X1, (0.0, 0.0)
    ZB, ZC = 0.62, 3.14
    zc, INS, WALL = 1.87, 0.07, 0.17
    face_y, face_x = W / 2 - INS, X1 - INS
    bd = -(face_y - WALL - 0.065)
    o = rrect(0, 0, D, W, 0.16)

    # ---- pedestal: a plinth, a gold line, a base that bellies out with the light belt at its widest
    plinth = loft(UP, [(scaled(o, 1.08, about=O), 0.0), (scaled(o, 1.08, about=O), 0.12), (scaled(o, 1.01, about=O), 0.22)])
    add("Case_Caps", CAPS, chamfer(plinth, width=0.04, where=at(UP, 0.0)))
    add("Trim_Gold", GOLD, chamfer(kit.ring(UP, scaled(o, 1.035, about=O), scaled(o, 0.95, about=O), 0.195, 0.26), width=0.02))
    base = loft(UP, [(scaled(o, 0.95, about=O), 0.24), (scaled(o, 0.985, about=O), 0.33), (scaled(o, 0.985, about=O), 0.52), (scaled(o, 0.955, about=O), ZB)])
    add("Case_Caps", CAPS, chamfer(base, width=0.06, where=at(UP, ZB)))
    add("Glow_Base_Band", lit.around(UP, 0, 0, phase=0.1), chamfer(kit.ring(UP, scaled(o, 1.02, about=O), scaled(o, 0.94, about=O), 0.38, 0.47), width=0.022))
    # the controls sit on the base's front, proud of the belt (as on version 5): two ports and a gold button
    bx = X1 * 0.985
    add("Case_Frames", None, slotted(FX, rrect(0, 0.425, 0.74, 0.25, 0.08), bx - 0.03, bx + 0.10,
                                     [rrect(y, 0.425, 0.17, 0.09, 0.035, segs=1) for y in (-0.22, 0.0)], 0.025, depth=0.03))
    add("Trim_Gold", GOLD, lathe(FX, 0.22, 0.425, [(0.075, bx + 0.08), (0.075, bx + 0.125), (0.05, bx + 0.145), (0.0, bx + 0.145)]))

    # ---- body shell, windows with a light strip round each
    side, front = (0.0, 1.88, 2.34), (0.0, 1.12, 2.34)
    shell = kit.ring(UP, rrect(0, 0, D - 2 * INS, W - 2 * INS, 0.09), rrect(0, 0, D - 2 * (INS + WALL), W - 2 * (INS + WALL), 0.02), ZB - 0.06, ZC + 0.06)
    cutters = kit.to_bm([Piece.of(prism(FA, rrect(side[0], zc, side[1], side[2], 0.12), 0.5, 1.3)),
                         Piece.of(prism(FX, rrect(front[0], zc, front[1], front[2], 0.12), 1.0, 1.8))])
    add("Case_Shell", shell_uv(SHELL, ZB, ZC), cut(shell, cutters))
    floor = rrect(0, 0, D - 2 * (INS + WALL) + 0.04, W - 2 * (INS + WALL) + 0.04, 0.02)
    add("Case_Dark", DARK, prism(UP, floor, ZB - 0.01, ZB + 0.04), prism(UP, floor, ZC - 0.04, ZC + 0.01))
    window(a, FA, side[0], zc, side[1], side[2], face_y, FRAMES, strip=lit.around(FA, side[0], zc), fat=0.24)
    window(a, FX, front[0], zc, front[1], front[2], face_x, FRAMES, strip=lit.around(FX, front[0], zc, phase=0.35), fat=0.24)

    # ---- roof: three fans in wells
    z_deck, spots = roof(a, o, ZC, (-0.76, 0.0, 0.76), CAPS, rrect(0, 0, D - 0.62, W - 0.74, 0.14), FRAMES)

    # ---- four pillars: flared feet, gold collars, gold finials; a gold crown rail between their heads
    PX, PY, top = X1 - 0.05, W / 2 - 0.04, z_deck + 0.36
    sq = lambda x, y, k: rrect(x, y, 0.28 * k, 0.28 * k, 0.07 * k)                    # noqa: E731
    for x in (-PX, PX):
        for y in (-PY, PY):
            pillar = loft(UP, [(sq(x, y, 1.36), 0.10), (sq(x, y, 1.36), 0.24), (sq(x, y, 1.0), 0.66), (sq(x, y, 0.92), top - 0.16), (sq(x, y, 0.70), top)])
            add("Case_Caps", CAPS, chamfer(pillar, width=0.04, where=at(UP, 0.10)))
            for z in (0.74, ZC + 0.02):
                add("Trim_Gold", GOLD, chamfer(kit.ring(UP, sq(x, y, 1.32), sq(x, y, 0.80), z - 0.05, z + 0.05), width=0.022))
            add("Trim_Gold", GOLD, lathe(UP, x, y, [(0.10, top - 0.02), (0.15, top + 0.04), (0.15, top + 0.10), (0.085, top + 0.18), (0.0, top + 0.18)]))
    rail_o, rail_i = rrect(0, 0, 2 * PX + 0.12, 2 * PY + 0.12, 0.10), rrect(0, 0, 2 * PX - 0.12, 2 * PY - 0.12, 0.05)
    add("Trim_Gold", GOLD, chamfer(kit.ring(UP, rail_o, rail_i, top - 0.20, top - 0.10), width=0.025))

    # ---- the reservoir, on show behind the front glass: coolant between two gold caps, a fill tube to the roof
    RX, RY = 0.84, 0.04
    add("Trim_Gold", GOLD, lathe(UP, RX, RY, [(0.25, ZB + 0.02), (0.25, ZB + 0.12), (0.20, ZB + 0.17), (0.20, ZB + 0.26)]),
        lathe(UP, RX, RY, [(0.20, 2.36), (0.20, 2.44), (0.25, 2.49), (0.25, 2.58), (0.12, 2.58)]))
    add("Tubes", COOLANT, lathe(UP, RX, RY, [(0.165, ZB + 0.22), (0.165, 2.40)]))
    for z in (1.22, 1.82):
        add("Metal_Light", ALU, collar(UP, RX, RY, 0.165, z, 0.07, 0.035))

    # ---- inside: a light strip along the floor, board, pump, hard tubes, memory, two cards
    add("Glow_Accents", lit.along((1, 0, 0), -1.0, 0.5, facing=(0, -1, 0)),
        chamfer(prism(FA, rrect(-0.30, ZB + 0.12, 1.50, 0.16, 0.04, segs=1), 0.60, 0.69), width=0.025))
    board(a, -0.32, 1.88, 1.66, 2.36, bd)
    px, pz = -0.84, 2.74
    pump(a, px, pz, bd, lit.around(FA, px, pz), trim=GOLD)
    mx, ty, zu, zl = manifold(a, px, pz, bd, trim=GOLD)
    add("Tubes", COOLANT, pipe(fillet([(mx - 0.04, ty, zu), (RX, ty, zu), (RX, RY, zu), (RX, RY, 2.56)], 0.12, 5), 0.065))
    add("Trim_Gold", GOLD, lathe(UP, RX, RY, [(0.12, 2.58), (0.12, 2.64), (0.09, 2.67), (0.09, 2.68)]))
    add("Tubes", COOLANT, pipe(fillet([(mx - 0.04, ty, zl), (0.34, ty, zl), (0.34, ty, 2.24)], 0.14, 5), 0.065))
    memory(a, (0.02, 0.17, 0.32, 0.47), 2.74, bd, lambda i: lit.along((0, 0, 1), 2.56, 2.92, flip=bool(i % 2), facing=(0, -1, 0)))
    for k, gz in enumerate((1.06, 1.90)):
        spots += card(a, -0.34, gz, bd, 1.56, (-0.36, 0.36), lit.along((1, 0, 0), -0.99, 0.31, flip=bool(k), facing=(0, -1, 0)))
    fans(a, spots, housing=FRAMES, light=lit.ring)

    # ---- far side and back
    add("Case_Frames", None, slotted(FF, rrect(0, zc, 2.20, 2.30, 0.18), face_y - 0.04, face_y + 0.07,
                                     rows_of(0, zc + 0.62, 3, 1.44, 0.11, 0.18, 0.05), 0.035))
    add("Case_Shell", SHELL, plate(FF, rrect(0, zc - 0.38, 1.70, 1.00, 0.14), face_y + 0.04, face_y + 0.125, 0.035))
    add("Glow_Accents", None, lit.bar(FF, 0, zc - 0.38, 1.24, 0.11, face_y + 0.09, face_y + 0.16))
    add("Trim_Gold", GOLD, *[stud(FF, x, z, 0.055, face_y + 0.125) for x in (-0.68, 0.68) for z in (zc - 0.70, zc - 0.06)])
    back_gaming(add, face_x, W, ZC + 0.14, z0=ZB + 0.10)
    return a


# --------------------------------------------------------------------------- building, viewing, export
MAKERS = {
    "pc-tier-01": pc01,
    "pc-tier-02": pc02,
    "pc-tier-03": pc03,
    "pc-tier-04": pc04,
    "pc-tier-05": pc05,
    "pc-tier-06": pc06,
    "pc-tier-07": pc07,
    "pc-tier-08": pc08,
    "pc-tier-09": pc09,
}
ROW_STEP = (2.7, 2.7)                         # the row runs diagonally, so a three-quarter view shows every front and side
ROW_AT = (0.0, 0.0)


def row():
    """Stand the towers that exist in one row, lowest tier first, with version 5 (if present) after the last."""
    slugs = [s for s in MAKERS if f"JamNova_{s}" in bpy.data.collections]
    if "JamNova_gaming-pc" in bpy.data.collections:
        slugs.append("gaming-pc")
    for i, slug in enumerate(slugs):
        k = i if slug != "gaming-pc" else 10
        place(slug, (ROW_AT[0] + k * ROW_STEP[0], ROW_AT[1] + k * ROW_STEP[1], 0.0))
    bpy.context.view_layer.update()
    return slugs


def build(slug):
    report = MAKERS[slug]().build()
    row()
    return sum(report.values())


def build_all():
    return {slug: build(slug) for slug in MAKERS}


def names(slug):
    return [ob.name for ob in objects(slug)]


def export_all():
    return [export_raw(slug) for slug in MAKERS]
