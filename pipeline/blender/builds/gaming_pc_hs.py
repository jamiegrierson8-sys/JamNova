"""JamNova gaming PC, hard-surface test: the same tower as version 5, in another approach.

Run in the live Blender (started with `bin/jamnova blender`):

    import sys, importlib
    sys.path.insert(0, "<JamNova>/pipeline/blender/builds")
    import gaming_pc_hs; importlib.reload(gaming_pc_hs)
    print(gaming_pc_hs.build())

Why it exists (ART_STYLE C29, C30): version 5 (`gaming_pc.py`, approved, untouched) is in the
moulded-toy approach, which the user found "slightly too bubbly, rounded and toy-like". This is the
test of the dark hard-surface approach on the same subject, at the same size and with the same
features (cut corner with the screen, side and front glass, roof fans, lit internals), so the two
can be compared directly. "Be careful not to overcorrect": complexity is kept, but placed.

What carries the asset, and gets the geometry: the fans (nine, one design), the lit interior,
and the vent and port fields. Everything else is a plain, sharp plane.

Decisions, each with its reason:
- Raw corners everywhere. One bevel: a flat chamfer round the roof, the outline the gameplay
  camera sees. The 45-degree corner is the one bold planar cut.
- Square fan frames with round openings: roundness only where the function is round.
- Sides by form (C30): 16 on the lit fan openings and the exhaust (the identity rings), 12 on the
  graphics card's wells, the pump cap and the button, 8 on hubs, tubes and fittings.
- Glass and screen are inset planes; vents and ports are real holes with a dark or metal backing.
- Flat colour per object, no UVs. The screen is print, so it alone is textured (the desk set's
  atlas, read, never rewritten).
- Two light colours instead of a spectrum: cyan for the perimeter (fans, underglow, button),
  magenta for the core (memory, tubes, graphics card, pump).
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import desk_set_common as common  # noqa: E402  (not reloaded here: LESSONS rule 45)
from desk_set_common import (Asset, Frame, Piece, UP, at, chamfer, cut, fillet, inset, kit, lathe, ngon,  # noqa: E402
                             pipe, placement, prism, rect, ring, solid)

SLUG, PREFIX = "gaming-pc-hs", "PCH"
SCALE = 2 / 3                                   # authored at version 5's size, built at the set's scale

# Flat part colours (sRGB, opacity): a graphite shell over a near-black cavity (they must separate at a
# squint: LESSONS rule 35), one light neutral, two lights.
COLOURS = {
    "Case": ("#414858", 1.0),
    "Case_Dark": ("#0C0E12", 1.0),
    "Metal": ("#8A919E", 1.0),
    "Internals": ("#1F232B", 1.0),
    "Components": ("#121419", 1.0),
    "Glass": ("#0B1018", 0.3),
    "Glow_Primary": ("#19E6FF", 1.0),
    "Glow_Secondary": ("#FF2EC4", 1.0),
    "Fan_Rotor": ("#3D4556", 1.0),
}

# --------------------------------------------------------------------------- dimensions
X0, X1, Y0, Y1 = -1.5, 1.5, -1.0, 1.0
CORNER = 0.75
FOOT = [(X0, Y0), (X1 - CORNER, Y0), (X1, Y0 + CORNER), (X1, Y1), (X0, Y1)]   # counter-clockwise
WALL = 0.12
INNER = inset(FOOT, WALL)
Z_BODY, Z_FLOOR = 0.30, 0.37
Z_ROOF, Z_TOP = 2.75, 2.95
Z_TRAY = 2.80                                   # the roof fans stand on this; their tops stop 0.03 short of the roof
ZC = 1.55                                       # centre line of the windows and the screen
SIDE_WIN = (-0.35, 1.90, 2.10)                  # centre, width, height of the opening in the -Y face
FRONT_WIN = (0.35, 0.90, 2.10)
ROOF_FANS = (-0.84, -0.08, 0.68)
FAN = 0.37                                      # half the side of a fan frame
SCR_W, SCR_H = common.PC_SCR_W, common.PC_SCR_H

FA = Frame((0, 0, 0), (0, -1, 0))                  # the window side:  p(x, z, depth towards -Y)
FX = Frame((0, 0, 0), (1, 0, 0))                   # the fan front:    p(y, z, depth towards +X)
FK = Frame((0, 0, 0), (-1, 0, 0))                  # the back:         p(-y, z, depth towards -X)
FF = Frame((0, 0, 0), (0, 1, 0))                   # the far side:     p(-x, z, depth towards +Y)
FS = Frame(((FOOT[1][0] + FOOT[2][0]) / 2, (FOOT[1][1] + FOOT[2][1]) / 2, 0), (1, -1, 0))   # the screen face


def pieces(*solids):
    return kit.to_bm([Piece.of(s) for s in solids])


def square(half, sides):
    """A square drawn with as many points as an n-gon, in the same order, so the two make a ring."""
    out = []
    for k in range(sides):
        a = 2 * math.pi * k / sides
        s = half / max(abs(math.cos(a)), abs(math.sin(a)))
        out.append((s * math.cos(a), s * math.sin(a)))
    return out


def slanted(cx, cz, length, height):
    """A slot whose ends are cut at 45 degrees."""
    h = height / 2
    return [(cx - length / 2 - h, cz - h), (cx + length / 2 - h, cz - h), (cx + length / 2 + h, cz + h), (cx - length / 2 + h, cz + h)]


# --------------------------------------------------------------------------- the fan
def fan_parts():
    """One fan along +Z: a square frame with a round opening, a light ring inside the opening, and
    a rotor of seven flat blades on an eight-sided hub."""
    frame = ring(UP, square(FAN, 16), ngon(0, 0, 0.31, 16), 0.0, 0.12)
    light = ring(UP, ngon(0, 0, 0.31, 16), ngon(0, 0, 0.262, 16), 0.02, 0.09)

    hub = lathe(UP, 0, 0, [(0.09, 0.012), (0.09, 0.085), (0.06, 0.105), (0.0, 0.105)], sides=8)
    r0, r1, sweep, zc, thick, pitch = 0.07, 0.25, 0.55, 0.058, 0.026, 0.022
    blades = bmesh.new()
    for blade in range(7):
        base = 2 * math.pi * blade / 7
        rows = []
        for t, half in ((0.0, 0.034), (1.0, 0.058)):            # along the blade, half chord
            r = r0 + (r1 - r0) * t
            mid = base - sweep * t
            row = []
            for side in (1, -1):
                a = mid + side * half / r
                for up in (1, -1):
                    row.append(blades.verts.new((r * math.cos(a), r * math.sin(a), zc + side * pitch + up * thick / 2)))
            rows.append(row)
        a, c = rows
        blades.faces.new((a[0], a[2], c[2], c[0]))
        blades.faces.new((a[1], c[1], c[3], a[3]))
        blades.faces.new((a[0], c[0], c[1], a[1]))
        blades.faces.new((a[2], a[3], c[3], c[2]))
        blades.faces.new((a[0], a[1], a[3], a[2]))
        blades.faces.new((c[0], c[2], c[3], c[1]))
    return Piece.of(frame), Piece.of(light), [Piece.of(hub), Piece.of(solid(blades))]


# --------------------------------------------------------------------------- the model
def make():
    a = Asset(SLUG, PREFIX)

    def add(name, *items):
        a.add(name, None, *items)

    # ---- stance: two skids, a recessed plinth, a line of light in the gap under the body
    add("Metal", prism(UP, rect(-1.16, 0.0, 0.24, 1.84), 0.0, 0.12), prism(UP, rect(1.14, 0.25, 0.24, 1.34), 0.0, 0.12))
    add("Case_Dark", prism(UP, inset(FOOT, 0.16), 0.10, 0.33), prism(UP, INNER, 0.31, Z_FLOOR))
    add("Glow_Primary", ring(UP, inset(FOOT, 0.04), inset(FOOT, 0.17), 0.245, 0.31))

    # ---- body: one sharp shell. Every opening is a real hole, cut in one pass; none touches another
    #      or an inner corner (LESSONS rule 51).
    (sx, sw, sh), (fy, fw, fh) = SIDE_WIN, FRONT_WIN
    holes = [prism(FA, rect(sx, ZC, sw, sh), 0.6, 1.3),                              # side window
             prism(FX, rect(fy, ZC, fw, fh), 1.1, 1.8),                              # front window
             prism(FS, rect(0, ZC, SCR_W + 0.02, SCR_H + 0.02), -0.05, 0.4),         # screen pocket
             prism(FK, ngon(0, 2.06, 0.27, 16), 1.2, 1.8)]                           # exhaust
    holes += [prism(FK, rect(x, z, 0.18, 0.12), 1.2, 1.8) for x in (-0.62, 0.62) for z in (1.86, 2.06, 2.26)]      # ports
    holes += [prism(FK, rect(0, z, 1.10, 0.09), 1.2, 1.8) for z in (1.02, 1.20, 1.38, 1.56)]                       # card slots
    holes += [prism(FK, rect(x, z, 0.15, 0.15), 1.2, 1.8) for x in (-0.42, -0.14, 0.14, 0.42) for z in (0.56, 0.80)]  # supply grille
    holes += [prism(FF, slanted(-0.30 + 0.10 * k, 1.00 + 0.20 * k, 1.50, 0.09), 0.6, 1.3) for k in range(7)]       # far-side louvres
    add("Case", cut(ring(UP, FOOT, INNER, Z_BODY, Z_ROOF), pieces(*holes)))

    # what shows through the holes
    add("Case_Dark", prism(FK, rect(-0.62, 2.06, 0.30, 0.64), 1.345, 1.385), prism(FK, rect(0.62, 2.06, 0.30, 0.64), 1.345, 1.385),
        prism(FK, rect(0, 0.68, 1.10, 0.50), 1.345, 1.385), prism(FF, rect(0, 1.60, 2.40, 1.50), 0.845, 0.885))
    add("Metal", prism(FK, rect(0, 1.29, 1.24, 0.72), 1.345, 1.385))
    add("Case_Dark", prism(FK, rect(0, 1.29, 1.30, 0.78), 1.31, 1.35))          # so the metal shows from outside only

    # ---- roof: a slab with one flat chamfer, a tray cut through it for the fans, two port pockets
    roof = chamfer(prism(UP, FOOT, Z_ROOF, Z_TOP), width=0.09, where=at(UP, Z_TOP))
    ports = [rect(1.26, y, 0.10, 0.20) for y in (0.10, 0.36)]
    roof = cut(roof, pieces(prism(UP, rect(-0.08, 0.0, 2.30, 0.78), 2.5, 3.2), *[prism(UP, p, Z_TOP - 0.05, 3.2) for p in ports]))
    add("Case", roof)
    add("Case_Dark", prism(UP, rect(-0.08, 0.0, 2.40, 0.88), 2.72, Z_TRAY), *[prism(UP, p, Z_TOP - 0.08, Z_TOP - 0.025) for p in ports])
    add("Metal", lathe(UP, 1.26, 0.68, [(0.085, Z_TOP - 0.02), (0.085, Z_TOP + 0.035)], sides=12))
    add("Glow_Primary", lathe(UP, 1.26, 0.68, [(0.05, Z_TOP + 0.02), (0.05, Z_TOP + 0.065)], sides=12))

    # ---- carry rails: flat bars on 45-degree legs, clear of the roof (version 5's handles, squared)
    for x0, x1, y in ((-1.05, 1.05, 0.58), (-1.05, 0.50, -0.58)):
        z0, h, t, w = Z_TOP - 0.03, 0.25, 0.07, 0.10
        bar = [(x0, z0), (x0 + w, z0), (x0 + w + h - t, z0 + h - t), (x1 - w - h + t, z0 + h - t), (x1 - w, z0), (x1, z0),
               (x1 - h, z0 + h), (x0 + h, z0 + h)]
        add("Metal", prism(FA, bar, -y - 0.06, -y + 0.06))

    # ---- glass and screen: inset planes
    add("Glass", prism(FA, rect(sx, ZC, sw + 0.06, sh + 0.06), 0.92, 0.95), prism(FX, rect(fy, ZC, fw + 0.06, fh + 0.06), 1.42, 1.45))
    # one thin frame of light inside the side window: what version 5's wide strip did, as a line
    add("Glow_Secondary", ring(FA, rect(sx, ZC, sw + 0.04, sh + 0.04), rect(sx, ZC, sw - 0.12, sh - 0.12), 0.86, 0.905))
    # four hex thumbscrews hold the side glass: the one cluster of small parts on the outside
    add("Metal", *[lathe(FA, sx + dx * (sw / 2 - 0.13), ZC + dz * (sh / 2 - 0.13), [(0.06, 0.88), (0.06, 0.99)], sides=6)
                   for dx in (-1, 1) for dz in (-1, 1)])
    a.add("Screen", common.screen_uv(FS, 0, ZC, SCR_W, SCR_H, common.SCREEN_PC, upright=True),
          prism(FS, rect(0, ZC, SCR_W + 0.02, SCR_H + 0.02), -0.07, -0.025))

    # ---- fans: one asset, seven places; its rotor alone in the graphics card's two wells
    frame, light, rotor = fan_parts()
    fans = [((x, 0.0, Z_TRAY), (0, 0, 1), 1.0) for x in ROOF_FANS]
    fans += [((1.25, fy, ZC + dz), (1, 0, 0), 0.9) for dz in (-0.69, 0.0, 0.69)]
    fans += [((-1.25, 0.0, 2.06), (-1, 0, 0), 0.8)]
    matrices = [placement(*fan) for fan in fans]
    for m in matrices:
        add("Case_Dark", frame.placed(m))
        add("Glow_Primary", light.placed(m))
    GPU_Z, GPU_FANS = 1.22, (-0.73, 0.01)
    matrices += [placement(FA.p(x, GPU_Z, 0.225), (0, -1, 0), 0.95) for x in GPU_FANS]
    a.instances["Fan_Rotor"] = (rotor, matrices)

    # ---- interior, laid out for the side window (x -1.30 to 0.60, z 0.50 to 2.60): large plain shapes
    shroud = [(-1.34, -0.80), (0.66, -0.80), (1.10, -0.36), (1.10, 0.80), (-1.34, 0.80)]
    add("Internals", prism(UP, shroud, 0.36, 0.86), prism(FA, rect(-0.10, 1.70, 2.30, 1.72), -0.84, -0.78))    # supply shroud, board

    # graphics card: a metal plate that shows as a light rim, a dark cover with one diagonal cut and
    # two wells, a lit bar along its top, and the slab that plugs it into the board
    add("Metal", prism(FA, rect(-0.46, GPU_Z, 1.84, 0.70), -0.16, -0.10))
    cover = prism(FA, [(-1.14, 0.91), (0.20, 0.91), (0.42, 1.13), (0.42, 1.53), (-1.14, 1.53)], -0.12, 0.34)
    add("Components", cut(cover, pieces(*[prism(FA, ngon(x, GPU_Z, 0.255, 12), 0.22, 0.6) for x in GPU_FANS])),
        prism(FA, rect(-0.36, 1.00, 1.20, 0.10), -0.78, -0.11))
    add("Glow_Secondary", prism(FA, rect(-0.36, 1.555, 1.56, 0.09), 0.25, 0.37))     # a line along its top front edge

    # pump: a square block, a turned cap, a lit disc
    PX, PZ, TY = -0.95, 1.98, 0.60
    add("Components", prism(FA, rect(PX, PZ, 0.50, 0.50), -0.78, -0.50))
    add("Metal", lathe(FA, PX, PZ, [(0.19, -0.51), (0.19, -0.43)], sides=12))
    add("Glow_Secondary", lathe(FA, PX, PZ, [(0.12, -0.45), (0.12, -0.40)], sides=12))

    # two coolant tubes: straight out of the block through a fitting, one clean bend about a shared
    # centre, straight up into the roof through another fitting
    for z0, xv, bend in ((2.09, -0.43, 0.10), (1.87, -0.21, 0.32)):
        tube = pipe(fillet([(PX + 0.23, TY, z0), (xv, TY, z0), (xv, TY, 2.73)], bend, 4), 0.055, sides=8)
        add("Glow_Secondary", common.soft(tube))
        add("Metal", lathe(FX, TY, z0, [(0.085, PX + 0.24), (0.085, PX + 0.33)], sides=8),
            lathe(UP, xv, TY, [(0.085, 2.63), (0.085, 2.73)], sides=8))

    # memory: four sticks, each with a lit edge
    for x in (-0.03, 0.11, 0.25, 0.39):
        add("Components", prism(FA, rect(x, 1.94, 0.09, 0.52), -0.78, -0.50))
        add("Glow_Secondary", prism(FA, rect(x, 1.94, 0.07, 0.48), -0.50, -0.455))

    # a heatsink above the pump: five plain fins
    add("Metal", *[prism(FA, rect(-1.20 + 0.125 * k, 2.44, 0.07, 0.22), -0.78, -0.54) for k in range(5)])
    return a


def build(scale=SCALE):
    """Flat-coloured objects, no UVs; the screen (print) is the one textured object."""
    a = make()
    s = Matrix.Scale(scale, 4)
    name = lambda n: f"{PREFIX}_{n}"                                              # noqa: E731
    mats = {n: kit.flat_material(f"JamNova_{PREFIX}_{n}", colour, alpha) for n, (colour, alpha) in COLOURS.items()}
    flat = {name(n): [p.placed(s) for p in ps] for n, ps in a.groups.items() if n != "Screen"}
    instances = {name(n): (ps, [s @ m for m in ms]) for n, (ps, ms) in a.instances.items()}
    report = kit.build_objects(a.collection, flat, instances, material=mats["Fan_Rotor"],
                               materials={name(n): mats[n] for n in a.groups if n != "Screen"})
    # The screen reuses the desk set's atlas as it is in this file; it is painted afresh only if absent.
    skin = bpy.data.materials.get("JamNova_DeskSet") or common.skin()
    tmp = a.collection + "_screen"
    report.update(kit.build_objects(tmp, {name("Screen"): [p.placed(s) for p in a.groups["Screen"]]}, uv="swatch", material=skin))
    main, side = bpy.data.collections[a.collection], bpy.data.collections[tmp]
    for ob in list(side.objects):
        side.objects.unlink(ob)
        main.objects.link(ob)
    bpy.data.collections.remove(side)
    for ob in main.objects:
        ob["jn_home"] = [v for row in ob.matrix_world for v in row]
    bpy.context.view_layer.update()
    return report
