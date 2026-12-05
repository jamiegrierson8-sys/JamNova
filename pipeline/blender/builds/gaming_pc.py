"""JamNova gaming PC, version 5: the tower of the desk set.

Run in the live Blender (started with `bin/jamnova blender`) through desk_set.py, or alone:

    import sys, importlib
    sys.path.insert(0, "<JamNova>/pipeline/blender/builds")
    import gaming_pc; importlib.reload(gaming_pc)
    print(gaming_pc.make().build(gaming_pc.SCALE))

Version 4 (approved in style and quality, 2026-12-05) is kept as gaming_pc_v4.py. Version 5 is the
user's refinement of it:
- the back and the far side are laid out symmetrically, in three tidy zones, with more to look at;
- turned parts get hard rings where their profile bends (the feet no longer melt into their caps);
- the coolant tubes leave a manifold beside the pump through two port nuts, straight, then bend;
- slots are sunk into their panels as one piece (no dark floor lying in the plane of another face),
  and the light bar is cut away behind the control panel: nothing left to z-fight;
- the carry rails stand clear of the roof, so they read as handles.
Palette, atlas and shared parts now come from desk_set_common.py. The model is authored at its old
size (3 x 2 x 3 studs plus the rails) and built at SCALE for the set.
"""
import importlib
import math
import os
import sys

import bmesh
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import desk_set_common as common  # noqa: E402,F401  (desk_set.py reloads it once for everyone)
from desk_set_common import *  # noqa: E402,F401,F403
from desk_set_common import kit  # noqa: E402

SLUG = "gaming-pc"
SCALE = 2 / 3                                   # the tower beside a 5-stud character: about 2 x 1.33 x 2.1 studs

# --------------------------------------------------------------------------- dimensions
X0, X1, Y0, Y1 = -1.5, 1.5, -1.0, 1.0
CORNER = 0.75
FOOT = [(X0, Y0), (X1 - CORNER, Y0), (X1, Y0 + CORNER), (X1, Y1), (X0, Y1)]   # counter-clockwise
O = (0.0, 0.0)
R_OUT = 0.24
BODY_INSET = 0.08
WALL = 0.18
Z_BASE0, Z_BASE1 = 0.15, 0.50
Z_CAP0, Z_CAP1, Z_DECK = 2.60, 2.83, 2.87       # the roof sits 0.13 lower than v3 to leave room for the rails
ZC = (Z_BASE1 + Z_CAP0) / 2
FACE_Y = -Y0 - BODY_INSET
FACE_X = X1 - BODY_INSET
WIN_H = 1.78
SIDE_WIN = (-0.34, 1.72, WIN_H)                 # centre, width, height of the opening in the -Y face
FRONT_WIN = (0.35, 0.72, WIN_H)
WIN_R = 0.12
FAN_R = 0.34
Z_WELL = 2.70
ROOF_FANS = (-0.84, -0.08, 0.68)
FRONT_FAN_SCALE = 0.76
FRONT_FANS = (ZC - 0.53, ZC, ZC + 0.53)
GPU_FANS = (-0.72, 0.0)
GPU_Z = 1.22
GPU_FAN_SCALE = 0.72
SCR_W, SCR_H = PC_SCR_W, PC_SCR_H                # the visible screen

BODY = inset(FOOT, BODY_INSET)
FA = Frame((0, 0, 0), (0, -1, 0))                  # the window side:  p(x, z, depth towards -Y)
FX = Frame((0, 0, 0), (1, 0, 0))                   # the fan front:    p(y, z, depth towards +X)
FK = Frame((0, 0, 0), (-1, 0, 0))                  # the back:         p(-y, z, depth towards -X)
FF = Frame((0, 0, 0), (0, 1, 0))                   # the far side:     p(-x, z, depth towards +Y)
FS = Frame(((BODY[1][0] + BODY[2][0]) / 2, (BODY[1][1] + BODY[2][1]) / 2, 0), (1, -1, 0))   # screen face
FIO = Frame(((FOOT[1][0] + FOOT[2][0]) / 2, (FOOT[1][1] + FOOT[2][1]) / 2, 0), (1, -1, 0))  # base, same corner

def rotor_uv(co, n, c):
    """Aluminium hub, smoked blades that lighten towards the tips."""
    r = math.hypot(c.x, c.y)
    if r < 0.098:
        return cell_uv(ALU, co.z / 0.14 * 0.7 + 0.3 * (0.5 + 0.5 * n.z))
    return cell_uv(BLADE, (math.hypot(co.x, co.y) - 0.10) / 0.15 * 0.7 + 0.3 * (0.5 + 0.5 * n.z))


# --------------------------------------------------------------------------- parts
def fan_parts():
    """One fan, modelled along +Z: housing, light ring, and a rotor fused into a single piece."""
    housing = chamfer(ring(UP, ngon(0, 0, FAN_R), ngon(0, 0, 0.262), 0.0, 0.13), width=0.03, where=at(UP, 0.13))
    light = chamfer(ring(UP, ngon(0, 0, 0.33), ngon(0, 0, 0.272), 0.10, 0.165), width=0.018, where=at(UP, 0.165))

    r0, r1, sweep, zc, thick, pitch = 0.07, 0.245, 0.85, 0.065, 0.034, 0.02
    sections = ((0.0, 0.030), (0.34, 0.056), (0.68, 0.062), (1.0, 0.044))    # (along the blade, half chord)
    blades = bmesh.new()
    for blade in range(5):
        base = 2 * math.pi * blade / 5
        rows = []
        for t, half in sections:
            r = r0 + (r1 - r0) * t
            mid = base - sweep * t * t
            row = []
            for side in (1, -1):
                a = mid + side * half / r
                for up in (1, -1):
                    row.append(blades.verts.new((r * math.cos(a), r * math.sin(a), zc + side * pitch + up * thick / 2)))
            rows.append(row)
        for a, c in zip(rows, rows[1:]):
            blades.faces.new((a[0], a[2], c[2], c[0]))
            blades.faces.new((a[1], c[1], c[3], a[3]))
            blades.faces.new((a[0], c[0], c[1], a[1]))
            blades.faces.new((a[2], a[3], c[3], c[2]))
        blades.faces.new((rows[0][0], rows[0][1], rows[0][3], rows[0][2]))
        blades.faces.new((rows[-1][0], rows[-1][2], rows[-1][3], rows[-1][1]))
    chamfer(solid(blades), width=0.011)
    hub = lathe(UP, 0, 0, [(0.10, 0.008), (0.10, 0.095), (0.07, 0.135), (0.0, 0.135)])
    rotor = fuse(hub, blades)
    return Piece.of(housing, FRAMES), Piece.of(light), Piece.of(rotor, rotor_uv)


def roof_wells(lip=0.0):
    """The fan wells; a layer cut with a wider `lip` steps back from the layer below instead of sharing its wall."""
    return kit.to_bm([Piece.of(prism(UP, ngon(x, 0.0, FAN_R + 0.005 + lip), Z_WELL, Z_DECK + 0.3)) for x in ROOF_FANS])


def gpu_wells(lip=0.0):
    return kit.to_bm([Piece.of(prism(FA, ngon(x, GPU_Z + 0.01, FAN_R * GPU_FAN_SCALE + 0.005 + lip), 0.23, 0.6)) for x in GPU_FANS])


def shell_uv(co, n, c):
    """The body shell: gunmetal outside, dark where a face looks into the cavity (no separate lining)."""
    if abs(n.z) < 0.5 and n.x * c.x + n.y * c.y < 0:
        return cell_uv(DARK, 0.25 + 0.5 * (co.z - Z_BASE1) / (Z_CAP0 - Z_BASE1))
    t = (co.z - Z_BASE1) / (Z_CAP0 - Z_BASE1)
    return cell_uv(SHELL, t * (1 - kit.TOP_LIGHT) + kit.TOP_LIGHT * (0.5 + 0.5 * n.z))


def window_holes():
    (sx, sw, sh), (fy, fw, fh) = SIDE_WIN, FRONT_WIN
    return kit.to_bm([Piece.of(prism(FA, rrect(sx, ZC, sw, sh, WIN_R), 0.5, 1.2)),
                      Piece.of(prism(FX, rrect(fy, ZC, fw, fh, WIN_R), 1.0, 1.7))])


def rail(x0, x1, y):
    """A carry handle: a round bar that rises out of the roof, runs level well clear of it and dives back in."""
    return pipe(fillet([(x0, y, 2.80), (x0, y, 3.06), (x1, y, 3.06), (x1, y, 2.80)], 0.13, 4), 0.07)


def heatsink(cx, cz, w, h, fins, vertical):
    """A chamfered block with a few fat fins that taper towards the viewer."""
    out = [chamfer(prism(FA, rrect(cx, cz, w, h, 0.05, segs=1), -0.67, -0.52), width=0.03, where=at(FA, -0.52))]
    span = (w if vertical else h) - 0.06
    step = span / fins
    for i in range(fins):
        o = -span / 2 + step * (i + 0.5)
        size = (step * 0.64, h - 0.07) if vertical else (w - 0.07, step * 0.64)
        centre = (cx + o, cz) if vertical else (cx, cz + o)
        out.append(block(FA, rect(centre[0], centre[1], size[0], size[1]), -0.54, -0.41, taper=0.82))
    return out


# --------------------------------------------------------------------------- the model
def make():
    """The tower as an Asset (authored size; build it with SCALE)."""
    a = Asset(SLUG, "PC")
    add = a.add

    outline = round_poly(FOOT, R_OUT)

    # ---- base: bellies out and tucks back in; a light bar belts it at its widest
    base = loft(UP, [(scaled(outline, 0.93, about=O), Z_BASE0), (scaled(outline, 0.985, about=O), 0.25),
                     (scaled(outline, 0.985, about=O), 0.42), (scaled(outline, 0.955, about=O), Z_BASE1)])
    chamfer(base, width=0.06, where=lambda e: at(UP, Z_BASE0)(e) or at(UP, Z_BASE1)(e))
    add("Case_Caps", CAPS, base)
    band = chamfer(ring(UP, scaled(outline, 1.02, about=O), scaled(outline, 0.94, about=O), 0.29, 0.38), width=0.022)
    band = cut(band, prism(FIO, rect(0, 0.335, 0.66, 0.30), -0.3, 0.2))        # the control panel takes its place there
    add("Glow_Base_Band", around(UP, 0, 0, phase=0.1, rim=0.5), band)

    # ---- cap: the same idea upside down, with the fan wells sunk into it, and a raised deck
    cap = loft(UP, [(scaled(outline, 0.955, about=O), Z_CAP0), (outline, 2.68), (outline, 2.74),
                    (scaled(outline, 0.94, about=O), Z_CAP1)])
    chamfer(cap, width=0.08, where=at(UP, Z_CAP1))
    chamfer(cap, width=0.04, where=at(UP, Z_CAP0))
    cap = cut(cap, roof_wells())
    add("Case_Caps", CAPS, crease(cap, lambda e: at(UP, 2.68)(e) or at(UP, 2.74)(e)))
    # the deck starts on the cap (no shared stretch of well wall) and its wells step back a little;
    # the three cutters must not touch each other or the boolean drops some of them
    deck = cut(prism(UP, round_poly(inset(FOOT, 0.30), 0.14), Z_CAP1, Z_DECK), roof_wells(0.02))
    add("Case_Frames", FRAMES, chamfer(deck, width=0.03, where=at(UP, Z_DECK)))

    # ---- carry rails with a collar at each foot
    for x0, x1, y in ((-1.05, 1.05, 0.58), (-1.05, 0.50, -0.58)):
        add("Metal_Light", ALU, rail(x0, x1, y))
        add("Metal_Light", ALU, *[collar(UP, x, y, 0.07, Z_DECK + 0.025, 0.06, 0.04) for x in (x0, x1)])

    # ---- feet: turned, flared towards the floor
    for x, y in ((-1.12, -0.62), (-1.12, 0.62), (1.12, 0.62), (0.86, -0.38)):
        add("Metal_Dark", None, foot(x, y))

    # ---- body shell with the two window openings, and its dark lining
    shell = ring(UP, round_poly(BODY, R_OUT - BODY_INSET), round_poly(inset(BODY, WALL), 0.02), Z_BASE1 - 0.06, Z_CAP0 + 0.06)
    add("Case_Shell", shell_uv, cut(shell, window_holes()))
    floor = inset(BODY, WALL - 0.02)
    add("Case_Dark", DARK, prism(UP, floor, Z_BASE1 - 0.01, Z_BASE1 + 0.04), prism(UP, floor, Z_CAP0 - 0.04, Z_CAP0 + 0.01))

    # ---- windows: chunky raised frame, one continuous light strip, glass
    for fr, (cx, w, h), face, phase in ((FA, SIDE_WIN, FACE_Y, 0.0), (FX, FRONT_WIN, FACE_X, 0.35)):
        frame = ring(fr, rrect(cx, ZC, w + 0.28, h + 0.24, 0.20), rrect(cx, ZC, w - 0.08, h - 0.08, WIN_R - 0.04),
                     face - 0.04, face + 0.07)
        add("Case_Frames", FRAMES, chamfer(frame, width=0.055, where=at(fr, face + 0.07)))
        strip = ring(fr, rrect(cx, ZC, w + 0.04, h + 0.04, WIN_R + 0.02), rrect(cx, ZC, w - 0.27, h - 0.27, 0.03),
                     face - 0.09, face - 0.02)
        add("Glow_Window_Strip", around(fr, cx, ZC, phase), chamfer(strip, width=0.02, where=at(fr, face - 0.02)))
        add("Glass", None, prism(fr, rect(cx, ZC, w + 0.06, h + 0.06), face - 0.12, face - 0.09))
    a.materials["Glass"] = kit.flat_material("JamNova_Glass", "#141C2B", 0.3)

    # ---- screen on the 45-degree face
    frame = ring(FS, rrect(0, ZC, 0.86, SCR_H + 0.22, 0.20), rrect(0, ZC, SCR_W, SCR_H, 0.105), -0.04, 0.07)
    add("Case_Frames", FRAMES, chamfer(frame, width=0.055, where=at(FS, 0.07)))
    add("Screen", screen_uv(FS, 0, ZC, SCR_W, SCR_H, SCREEN_PC, upright=True), prism(FS, rrect(0, ZC, SCR_W + 0.04, SCR_H + 0.04, 0.11), -0.02, 0.035))

    # ---- far side (+Y): everything on the centre line. Three vent slots sunk into the panel, a raised
    #      plate bolted at its corners, one light bar across it.
    add("Case_Frames", None, slotted(FF, rrect(0, ZC, 2.36, 2.02, 0.20), 0.88, 0.99,
                                     [rrect(0, z, 1.50, 0.11, 0.05, segs=1) for z in (1.94, 2.12, 2.30)], 0.035))
    add("Case_Shell", SHELL, plate(FF, rrect(0, 1.20, 1.76, 0.96, 0.14), 0.96, 1.045, 0.035))
    add("Glow_Accents", None, light_bar(FF, 0, 1.20, 1.30, 0.11, 1.01, 1.08))
    add("Metal_Light", ALU, *[stud(FF, x, z, 0.055, 1.045) for x in (-0.70, 0.70) for z in (0.90, 1.50)])

    # ---- back (-X): three zones on the centre line. Exhaust ring with a turned boss between two
    #      matching slotted plates; a row of expansion slots; the supply plate with a bolt at each end.
    add("Case_Frames", FRAMES, plate(FK, rrect(0, ZC, 1.56, 2.02, 0.20), 1.38, 1.46, 0.035))
    add("Case_Frames", FRAMES, chamfer(ring(FK, ngon(0, 2.06, 0.29), ngon(0, 2.06, 0.19), 1.44, 1.545),
                                       width=0.025, where=at(FK, 1.545)))
    add("Case_Dark", DARK, lathe(FK, 0, 2.06, [(0.20, 1.44), (0.20, 1.50), (0.0, 1.50)]))
    add("Metal_Light", ALU, lathe(FK, 0, 2.06, [(0.12, 1.46), (0.12, 1.555), (0.085, 1.58), (0.0, 1.58)]))
    add("Metal_Dark", None, io_plate(FK, -0.49, 2.06, 1.46), io_plate(FK, 0.49, 2.06, 1.46))
    add("Components_Dark", None, slotted(FK, rrect(0, 1.36, 1.24, 0.40, 0.10), 1.44, 1.535,
                                         [rrect(x, 1.36, 0.11, 0.24, 0.045, segs=1) for x in (-0.42, -0.21, 0.0, 0.21, 0.42)],
                                         0.025, COMPONENT))
    add("Metal_Dark", None, slotted(FK, rrect(0, 0.86, 1.24, 0.44, 0.10), 1.44, 1.535,
                                    [rrect(0, z, 0.74, 0.11, 0.045, segs=1) for z in (0.77, 0.95)], 0.025, STEEL))
    add("Metal_Light", ALU, stud(FK, -0.50, 0.86, 0.055, 1.535), stud(FK, 0.50, 0.86, 0.055, 1.535))

    # ---- control panel on the base's angled face, where the light bar was cut away: two ports sunk
    #      into it, power button
    add("Case_Frames", None, slotted(FIO, rrect(0, 0.335, 0.74, 0.25, 0.08), -0.03, 0.055,
                                     [rrect(x, 0.335, 0.17, 0.09, 0.035, segs=1) for x in (-0.22, 0.0)], 0.025, depth=0.03))
    add("Glow_Accents", CYAN, lathe(FIO, 0.22, 0.335, [(0.075, 0.03), (0.075, 0.078), (0.05, 0.098), (0.0, 0.098)]))

    # ---- fans: one asset, eight places
    housing, light, rotor = fan_parts()
    fans = [((x, 0.0, Z_WELL), (0, 0, 1), 1.0) for x in ROOF_FANS]
    fans += [((1.16, 0.35, z), (1, 0, 0), FRONT_FAN_SCALE) for z in FRONT_FANS]
    fans += [(FA.p(x, GPU_Z + 0.01, 0.23), (0, -1, 0), GPU_FAN_SCALE) for x in GPU_FANS]
    matrices = [placement(*fan) for fan in fans]
    for i, m in enumerate(matrices):
        add("Case_Frames", None, housing.placed(m))
        add("Glow_Fan_Rings", None, light.painted(around(UP, 0, 0, phase=0.17 * i)).placed(m))
    add("Case_Dark", DARK, chamfer(prism(FX, rrect(0.35, ZC, 0.76, 2.04, 0.08), 1.06, 1.16), width=0.03, where=at(FX, 1.16)))
    a.instances["Fan_Rotor"] = ([rotor], matrices)

    # Everything inside is laid out for what the side window shows: X from -1.10 to 0.42, Z from 0.76 to 2.34.

    # ---- power supply shroud along the floor, with a light strip along its face
    shroud = round_poly([(-1.22, -0.70), (0.62, -0.70), (1.04, -0.28), (1.04, 0.72), (-1.22, 0.72)], 0.08)
    add("Components_Dark", COMPONENT, chamfer(prism(UP, shroud, Z_BASE1 + 0.005, 0.86), width=0.08, where=at(UP, 0.86)))
    add("Glow_Accents", along((1, 0, 0), -1.15, 0.55, 0.0, 1.0, facing=(0, -1, 0)),
        chamfer(prism(FA, rrect(-0.30, 0.74, 1.70, 0.09, 0.03, segs=1), 0.685, 0.727), width=0.018, where=at(FA, 0.727)))

    # ---- motherboard
    add("Motherboard", BOARD, chamfer(prism(FA, rrect(-0.10, 1.71, 2.20, 1.66, 0.08), -0.725, -0.66), width=0.03, where=at(FA, -0.66)))

    # ---- pump: chamfered plate, a turned body with a waist and a flange, a glowing cap
    PX, PZ = -0.86, 1.98
    add("Metal_Dark", STEEL, chamfer(prism(FA, rrect(PX, PZ, 0.52, 0.52, 0.10), -0.67, -0.50), width=0.05, where=at(FA, -0.50)))
    add("Metal_Light", ALU, lathe(FA, PX, PZ, [(0.21, -0.52), (0.21, -0.45), (0.165, -0.41), (0.165, -0.35),
                                              (0.205, -0.31), (0.205, -0.27), (0.165, -0.235), (0.0, -0.235)]))
    add("Glow_Accents", CYAN, lathe(FA, PX, PZ, [(0.12, -0.25), (0.12, -0.215), (0.085, -0.195), (0.0, -0.195)]))

    # ---- a manifold on the pump's side with two ports. Each tube leaves its port nut straight and
    #      level, turns through one clean quarter bend and rises to a collared fitting in the roof;
    #      the two bends share a centre.
    TY, MX = 0.30, -0.44                                  # the tubes' plane; the manifold's port face
    add("Metal_Dark", STEEL, chamfer(prism(FA, rrect(MX - 0.12, PZ, 0.24, 0.52, 0.05, segs=1), -0.62, -0.20), width=0.045))
    for z0, xv, bend in ((2.09, -0.12, 0.16), (1.87, 0.10, 0.38)):
        add("Tubes", COOLANT, pipe(fillet([(MX - 0.04, TY, z0), (xv, TY, z0), (xv, TY, 2.60)], bend, 6), 0.065))
        add("Metal_Light", ALU, lathe(FX, TY, z0, [(0.105, MX - 0.03), (0.105, MX + 0.055), (0.082, MX + 0.08), (0.082, MX + 0.09)]),
            lathe(UP, xv, TY, [(0.085, 2.47), (0.12, 2.50), (0.12, 2.58)]))

    # ---- three memory sticks with a fat light bar each (one modelled, two copies)
    stick = Piece.of(block(FA, rrect(0, 1.94, 0.13, 0.46, 0.03, segs=1), -0.67, -0.47))
    bar = Piece.of(chamfer(prism(FA, rrect(0, 1.94, 0.09, 0.36, 0.03, segs=1), -0.48, -0.435), width=0.02, where=at(FA, -0.435)))
    for i, x in enumerate((0.11, 0.265, 0.42)):
        add("Components_Dark", COMPONENT, stick.placed(Matrix.Translation((x, 0, 0))))
        add("Glow_RAM", along((0, 0, 1), 1.76, 2.12, i * 0.3, i * 0.3 + 0.4, facing=(0, -1, 0)),
            bar.placed(Matrix.Translation((x, 0, 0))))

    # ---- one heatsink above the pump
    add("Metal_Dark", STEEL, *heatsink(PX, 2.41, 0.58, 0.24, 3, vertical=True))

    # ---- graphics card: steel core with cut corners, a dark cover with the fans sunk into it,
    #      an aluminium backplate that overhangs, a top bar carrying a light strip
    core = chamfer(prism(FA, round_poly(cutrect(-0.36, GPU_Z, 1.56, 0.66, 0.12), 0.03, segs=1), -0.13, 0.30), width=0.07)
    add("Metal_Dark", STEEL, cut(core, gpu_wells()))
    cover = cut(prism(FA, round_poly(cutrect(-0.36, GPU_Z + 0.01, 1.42, 0.56, 0.16), 0.03, segs=1), 0.26, 0.38), gpu_wells(0.035))
    add("Components_Dark", COMPONENT, chamfer(cover, width=0.04, where=at(FA, 0.38)))   # well rims included
    add("Metal_Light", ALU, chamfer(prism(FA, rrect(-0.36, GPU_Z, 1.64, 0.74, 0.06, segs=1), -0.19, -0.12), width=0.03))
    add("Components_Dark", COMPONENT, chamfer(prism(FA, rrect(-0.36, 1.605, 1.60, 0.15, 0.05, segs=1), -0.16, 0.34), width=0.04))
    add("Glow_Accents", along((1, 0, 0), -1.01, 0.29, 1.0, 0.0, facing=(0, -1, 0)),
        chamfer(prism(FA, rrect(-0.36, 1.605, 1.30, 0.09, 0.03, segs=1), 0.32, 0.367), width=0.018, where=at(FA, 0.367)))

    return a


def build():
    return make().build(SCALE)
