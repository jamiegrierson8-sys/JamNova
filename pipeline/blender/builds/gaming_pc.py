"""JamNova gaming PC, version 4: rebuilt from shaped forms with the modelling kit, coloured and textured.

Run in the live Blender (started with `bin/jamnova blender`):

    import sys, importlib
    sys.path.insert(0, "<JamNova>/pipeline/blender/builds")
    import gaming_pc; importlib.reload(gaming_pc)
    print(gaming_pc.build()); gaming_pc.export_raw()

Version 3 (neutral grey, straight extrusions) is kept as gaming_pc_v3.py.

What changed from version 3, following art/references/MODELS.md and TEXTURES.md:
- Shaped forms: base and cap are lofts that belly out and tuck in, feet / pump / hubs / fittings are
  turned profiles, the graphics card has cut corners, heatsink fins taper.
- One wide chamfer per piece instead of multi-segment bevels; far fewer, larger pieces.
- Silhouette: two carry rails on the roof, a light bar belting the base, flared feet.
- Joints are banded: collars on the rails and tubes.
- Colour (asked for on this asset only): one gradient atlas, each piece in one swatch mapped by
  height; a spectrum strip for the RGB parts; a drawn screen. Objects are still split by colour.

Units are studs. 3 wide (X) x 2 deep (Y) x 3 tall (Z), base at the origin.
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
sys.path.insert(0, os.path.dirname(HERE))
import jamnova_kit as kit  # noqa: E402

importlib.reload(kit)
from jamnova_kit import (Frame, Piece, UP, at, bezier, block, chamfer, collar, cut, fuse, inset, lathe, loft,  # noqa: E402
                         ngon, on_circles, placement, prism, rect, ring, round_poly, rrect, scaled, solid, tube)

SLUG = "gaming-pc"
COLLECTION = "JamNova_gaming-pc"
ATLAS = os.path.join(ROOT, "assets", "textures", SLUG, "gaming-pc-atlas.png")
RAW = os.path.join(ROOT, "assets", "generated", "blender", SLUG, "gaming-pc.glb")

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
SCR_W, SCR_H = 0.62, 1.80                       # the visible screen

BODY = inset(FOOT, BODY_INSET)
FA = Frame((0, 0, 0), (0, -1, 0))                  # the window side:  p(x, z, depth towards -Y)
FX = Frame((0, 0, 0), (1, 0, 0))                   # the fan front:    p(y, z, depth towards +X)
FK = Frame((0, 0, 0), (-1, 0, 0))                  # the back:         p(-y, z, depth towards -X)
FF = Frame((0, 0, 0), (0, 1, 0))                   # the far side:     p(-x, z, depth towards +Y)
FS = Frame(((BODY[1][0] + BODY[2][0]) / 2, (BODY[1][1] + BODY[2][1]) / 2, 0), (1, -1, 0))   # screen face
FIO = Frame(((FOOT[1][0] + FOOT[2][0]) / 2, (FOOT[1][1] + FOOT[2][1]) / 2, 0), (1, -1, 0))  # base, same corner

# --------------------------------------------------------------------------- colour: one atlas
# 8 x 4 cells of vertical gradients (light top, darker hue-shifted bottom, optional painted glint).
SHELL, CAPS, DARK, FRAMES, ALU, RUBBER, BOARD, COMPONENT = [(c, 3) for c in range(8)]
WHITE, CYAN, MAGENTA, COOLANT, BLADE, STEEL = (1, 2), (2, 2), (3, 2), (5, 2), (6, 2), (7, 2)
CELLS = {
    SHELL: ("#4B556C", "#1D2233", 0.05),        # gunmetal body
    CAPS: ("#353B4C", "#141722", 0.08),         # graphite cap and base
    DARK: ("#161927", "#07080E"),               # cavity, slots
    FRAMES: ("#8892AE", "#3A4262", 0.10),       # satin slate frames and panels
    ALU: ("#DCE5F0", "#62718D", 0.12),          # brushed aluminium
    RUBBER: ("#24262E", "#0C0D12", 0.03),
    BOARD: ("#3B4196", "#1A1C4C", 0.03),        # indigo circuit board
    COMPONENT: ("#3E3E58", "#171726", 0.07),    # shrouds, memory
    WHITE: ("#F6F8FF", "#AAB6E6", 0.04),
    CYAN: ("#8DF8FF", "#1AA0F0"),
    MAGENTA: ("#FF8ADF", "#C41CA0"),
    COOLANT: ("#63F2FF", "#8E50FF"),            # coolant tubes: cyan running down to violet
    BLADE: ("#5A6488", "#1E2338", 0.05),        # smoked fan blades
    STEEL: ("#95A1B8", "#3C465E", 0.10),        # heatsinks, card core
}
SPECTRUM = (0.0, 0.25, 1.0, 0.5)                # u0, v0, u1, v1: the RGB sweep, bright along its middle
SCREEN = (0.0, 0.0, 0.5, 0.25)                  # the drawn display (screen height runs along U)
STOPS = ("#19E6FF", "#2D7BFF", "#8A3CFF", "#FF2EC4", "#FF5C8A")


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


def paint_screen(u, v):
    """An abstract performance dashboard: gauge, bars, two cards. No text, no brands."""
    import numpy as np
    w, h = SCR_W, SCR_H
    x, y = v * w, u * h
    img = np.array(kit.hex_rgb("#0A1030")) + (np.array(kit.hex_rgb("#26104C")) - np.array(kit.hex_rgb("#0A1030"))) * (y / h)[..., None]

    def mix(colour, mask):
        nonlocal img
        colour = np.array(kit.hex_rgb(colour)) if isinstance(colour, str) else colour
        img = img + (colour - img) * mask[..., None]

    def box(cx, cy, bw, bh, r):
        dx, dy = np.abs(x - cx) - (bw / 2 - r), np.abs(y - cy) - (bh / 2 - r)
        d = np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0) - r
        return np.clip(0.5 - d / 0.008, 0, 1)

    gx, gy = w / 2, h * 0.76
    rr, ang = np.hypot(x - gx, y - gy), np.arctan2(y - gy, x - gx)
    band = np.clip(0.5 - (np.abs(rr - 0.175) - 0.04) / 0.008, 0, 1)
    sweep = ((np.pi * 1.25 - ang) % (2 * np.pi)) / (1.5 * np.pi)          # 0-1 clockwise over 270 degrees
    mix("#1C2556", band * (sweep <= 1.0))
    mix(spectrum_rgb(sweep / 0.74), band * (sweep <= 0.74))
    mix("#EAF6FF", np.clip(0.5 - (rr - 0.065) / 0.008, 0, 1))
    for i, bar in enumerate((0.24, 0.40, 0.31, 0.17)):
        mix(spectrum_rgb(np.full_like(x, i / 3)), box(0.11 + i * 0.133, h * 0.33 + bar / 2, 0.095, bar, 0.035))
    for cy, colour, fill in ((h * 0.20, "#19E6FF", 0.24), (h * 0.10, "#FF2EC4", 0.34)):
        mix("#1C2556", box(w / 2, cy, 0.48, 0.13, 0.045))
        mix(colour, box(w / 2 - 0.20 + fill / 2, cy, fill, 0.055, 0.025))
    mix("#EAF6FF", box(w / 2, h * 0.94, 0.22, 0.055, 0.027))
    mix("#05070F", 1 - box(w / 2, h / 2, w - 0.04, h - 0.04, 0.08))        # dark bezel
    glint = np.clip(1 - np.abs(x / w + y / h * 1.2 - 1.6) / 0.10, 0, 1) * 0.07
    return img + glint[..., None]


def spec_uv(s, t=0.5):
    s = min(max(s, 0.0), 1.0)
    return (SPECTRUM[0] + (0.03 + 0.94 * s) * (SPECTRUM[2] - SPECTRUM[0]),
            SPECTRUM[1] + (0.2 + 0.6 * t) * (SPECTRUM[3] - SPECTRUM[1]))


def cell_uv(cell, t):
    t = min(max(t, 0.0), 1.0)
    return ((cell[0] + 0.5) / 8, (cell[1] + 0.07 + 0.86 * t) / 4)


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


def screen_uv(co, n, c):
    rel = co - FS.o
    sx = min(max(rel.dot(FS.r) / SCR_W + 0.5, 0.0), 1.0)
    sy = min(max((rel.dot(FS.u) - (ZC - SCR_H / 2)) / SCR_H, 0.0), 1.0)
    return (SCREEN[0] + (0.01 + 0.98 * sy) * (SCREEN[2] - SCREEN[0]), SCREEN[1] + (0.02 + 0.96 * sx) * (SCREEN[3] - SCREEN[1]))


def rotor_uv(co, n, c):
    """Aluminium hub, smoked blades that lighten towards the tips."""
    r = math.hypot(c.x, c.y)
    if r < 0.098:
        return cell_uv(ALU, co.z / 0.14 * 0.7 + 0.3 * (0.5 + 0.5 * n.z))
    return cell_uv(BLADE, (math.hypot(co.x, co.y) - 0.10) / 0.15 * 0.7 + 0.3 * (0.5 + 0.5 * n.z))


# --------------------------------------------------------------------------- small builders
def plate(fr, outline, d0, d1, width):
    """A panel standing out of a surface: prism with its front rim chamfered."""
    return chamfer(prism(fr, outline, d0, d1), width=width, where=at(fr, d1))


def slotted(fr, outline, d0, d1, slots, width):
    """A panel with real slots cut through it and a dark floor behind them. Returns (panel, floor)."""
    cutter = kit.to_bm([Piece.of(prism(fr, s, d0 - 0.1, d1 + 0.1)) for s in slots])
    xs = [p[0] for s in slots for p in s]
    ys = [p[1] for s in slots for p in s]
    floor = prism(fr, rect((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, max(xs) - min(xs) + 0.06, max(ys) - min(ys) + 0.06),
                  d0 + 0.01, d1 - 0.035)
    panel = chamfer(cut(prism(fr, outline, d0, d1), cutter), width=width, where=at(fr, d1))   # slot rims included
    return panel, floor


def cutrect(cx, cy, w, h, c):
    """A rectangle with its corners cut at 45 degrees."""
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
    return [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]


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


def roof_wells():
    return kit.to_bm([Piece.of(prism(UP, ngon(x, 0.0, FAN_R + 0.005), Z_WELL, Z_DECK + 0.3)) for x in ROOF_FANS])


def gpu_wells():
    return kit.to_bm([Piece.of(prism(FA, ngon(x, GPU_Z + 0.01, FAN_R * GPU_FAN_SCALE + 0.005), 0.23, 0.6)) for x in GPU_FANS])


def window_holes():
    (sx, sw, sh), (fy, fw, fh) = SIDE_WIN, FRONT_WIN
    return kit.to_bm([Piece.of(prism(FA, rrect(sx, ZC, sw, sh, WIN_R), 0.5, 1.2)),
                      Piece.of(prism(FX, rrect(fy, ZC, fw, fh, WIN_R), 1.0, 1.7))])


def rail(x0, x1, y):
    """A carry rail: a round bar that rises out of the roof, runs level and dives back in."""
    z0, zt, r = 2.80, 2.93, 0.17
    path = bezier((x0, z0), (x0, zt - 0.03), (x0 + 0.04, zt), (x0 + r, zt), 4)
    path += bezier((x1 - r, zt), (x1 - 0.04, zt), (x1, zt - 0.03), (x1, z0), 4)
    return tube(path, 0.07, y)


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
def make_parts():
    """Returns ({object name: [pieces]}, rotor piece, [rotor matrices])."""
    groups = {}

    def add(name, swatch, *items):
        for item in items:
            piece = item if isinstance(item, Piece) else Piece.of(item)
            groups.setdefault(name, []).append(piece if swatch is None else piece.painted(swatch))

    outline = round_poly(FOOT, R_OUT)

    # ---- base: bellies out and tucks back in; a light bar belts it at its widest
    base = loft(UP, [(scaled(outline, 0.93, about=O), Z_BASE0), (scaled(outline, 0.985, about=O), 0.25),
                     (scaled(outline, 0.985, about=O), 0.42), (scaled(outline, 0.955, about=O), Z_BASE1)])
    chamfer(base, width=0.06, where=lambda e: at(UP, Z_BASE0)(e) or at(UP, Z_BASE1)(e))
    add("Case_Caps", CAPS, base)
    belt = ring(UP, outline, scaled(outline, 0.94, about=O), 0.29, 0.38)
    add("Glow_Base_Band", around(UP, 0, 0, phase=0.1, rim=0.5), chamfer(belt, width=0.022))

    # ---- cap: the same idea upside down, with the fan wells sunk into it, and a raised deck
    cap = loft(UP, [(scaled(outline, 0.955, about=O), Z_CAP0), (outline, 2.68), (outline, 2.74),
                    (scaled(outline, 0.94, about=O), Z_CAP1)])
    chamfer(cap, width=0.08, where=at(UP, Z_CAP1))
    chamfer(cap, width=0.04, where=at(UP, Z_CAP0))
    add("Case_Caps", CAPS, cut(cap, roof_wells()))
    deck = cut(prism(UP, round_poly(inset(FOOT, 0.30), 0.14), Z_CAP1 - 0.02, Z_DECK), roof_wells())
    add("Case_Frames", FRAMES, chamfer(deck, width=0.03, where=at(UP, Z_DECK)))

    # ---- carry rails with a collar at each foot
    for x0, x1, y in ((-1.05, 1.05, 0.58), (-1.05, 0.50, -0.58)):
        add("Metal_Light", ALU, rail(x0, x1, y))
        add("Metal_Light", ALU, *[collar(UP, x, y, 0.07, Z_DECK + 0.025, 0.06, 0.04) for x in (x0, x1)])

    # ---- feet: turned, flared towards the floor
    foot = Piece.of(lathe(UP, 0, 0, [(0.23, 0.0), (0.30, 0.05), (0.30, 0.10), (0.25, 0.15), (0.25, 0.24)]))
    for x, y in ((-1.12, -0.62), (-1.12, 0.62), (1.12, 0.62), (0.86, -0.38)):
        add("Metal_Dark", STEEL, foot.placed(Matrix.Translation((x, y, 0))))

    # ---- body shell with the two window openings, and its dark lining
    shell = ring(UP, round_poly(BODY, R_OUT - BODY_INSET), round_poly(inset(BODY, WALL), 0.02), Z_BASE1 - 0.06, Z_CAP0 + 0.06)
    add("Case_Shell", SHELL, cut(shell, window_holes()))
    liner = ring(UP, round_poly(inset(BODY, WALL), 0.02), round_poly(inset(BODY, WALL + 0.015), 0.02), Z_BASE1, Z_CAP0)
    add("Case_Dark", DARK, cut(liner, window_holes()))
    floor = inset(BODY, WALL + 0.005)
    add("Case_Dark", DARK, prism(UP, floor, Z_BASE1 - 0.01, Z_BASE1 + 0.015), prism(UP, floor, Z_CAP0 - 0.015, Z_CAP0 + 0.01))

    # ---- windows: chunky raised frame, one continuous light strip, glass
    for fr, (cx, w, h), face, phase in ((FA, SIDE_WIN, FACE_Y, 0.0), (FX, FRONT_WIN, FACE_X, 0.35)):
        frame = ring(fr, rrect(cx, ZC, w + 0.28, h + 0.24, 0.20), rrect(cx, ZC, w - 0.03, h - 0.03, WIN_R - 0.015),
                     face - 0.04, face + 0.07)
        add("Case_Frames", FRAMES, chamfer(frame, width=0.055, where=at(fr, face + 0.07)))
        strip = ring(fr, rrect(cx, ZC, w + 0.04, h + 0.04, WIN_R + 0.02), rrect(cx, ZC, w - 0.20, h - 0.20, 0.03),
                     face - 0.09, face - 0.02)
        add("Glow_Window_Strip", around(fr, cx, ZC, phase), chamfer(strip, width=0.02, where=at(fr, face - 0.02)))
        add("Glass", None, prism(fr, rect(cx, ZC, w + 0.06, h + 0.06), face - 0.12, face - 0.09))

    # ---- screen on the 45-degree face
    frame = ring(FS, rrect(0, ZC, 0.86, SCR_H + 0.22, 0.20), rrect(0, ZC, SCR_W, SCR_H, 0.105), -0.04, 0.07)
    add("Case_Frames", FRAMES, chamfer(frame, width=0.055, where=at(FS, 0.07)))
    add("Screen", screen_uv, prism(FS, rrect(0, ZC, SCR_W + 0.04, SCR_H + 0.04, 0.11), -0.02, 0.012))

    # ---- far side (+Y): layered panels, three real vent slots
    panel, slots_floor = slotted(FF, rrect(0, ZC, 2.36, 2.02, 0.20), 0.88, 0.96,
                                 [rrect(0.30, z, 1.30, 0.11, 0.05, segs=1) for z in (1.86, 2.06, 2.26)], 0.035)
    add("Case_Frames", FRAMES, panel, plate(FF, rrect(0.30, 1.16, 1.50, 0.86, 0.14), 0.94, 0.995, 0.03))
    add("Case_Dark", DARK, slots_floor)

    # ---- back (-X): panel, exhaust ring with a turned boss, I/O shield, slotted supply plate
    add("Case_Frames", FRAMES, plate(FK, rrect(0, ZC, 1.50, 2.02, 0.20), 1.38, 1.46, 0.035))
    add("Case_Frames", FRAMES, chamfer(ring(FK, ngon(0.20, 2.02, 0.33), ngon(0.20, 2.02, 0.21), 1.44, 1.50),
                                       width=0.025, where=at(FK, 1.50)))
    add("Metal_Light", ALU, lathe(FK, 0.20, 2.02, [(0.13, 1.44), (0.13, 1.475), (0.09, 1.50), (0.0, 1.50)]))
    shield, shield_floor = slotted(FK, rrect(-0.42, 2.02, 0.36, 0.62, 0.08), 1.44, 1.495,
                                   [rrect(-0.42, z, 0.20, 0.10, 0.04, segs=1) for z in (1.85, 2.02, 2.19)], 0.025)
    add("Metal_Dark", STEEL, shield)
    add("Case_Dark", DARK, shield_floor)
    supply, supply_floor = slotted(FK, rrect(0.0, 0.98, 1.10, 0.54, 0.12), 1.44, 1.495,
                                   [rrect(0.0, z, 0.74, 0.10, 0.045, segs=1) for z in (0.89, 1.07)], 0.025)
    add("Case_Frames", FRAMES, supply)
    add("Case_Dark", DARK, supply_floor)

    # ---- control panel on the base's angled face: it sits over the light bar; two ports, power button
    controls, ports = slotted(FIO, rrect(0, 0.335, 0.74, 0.25, 0.08), -0.03, 0.035,
                              [rrect(x, 0.335, 0.17, 0.09, 0.035, segs=1) for x in (-0.22, 0.0)], 0.025)
    add("Case_Frames", FRAMES, controls)
    add("Case_Dark", DARK, ports)
    add("Glow_Accents", CYAN, lathe(FIO, 0.22, 0.335, [(0.075, 0.02), (0.075, 0.058), (0.05, 0.078), (0.0, 0.078)]))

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

    # Everything inside is laid out for what the side window shows: X from -1.10 to 0.42, Z from 0.76 to 2.34.

    # ---- power supply shroud along the floor, with a light strip along its face
    shroud = round_poly([(-1.22, -0.70), (0.62, -0.70), (1.04, -0.28), (1.04, 0.72), (-1.22, 0.72)], 0.08)
    add("Components_Dark", COMPONENT, chamfer(prism(UP, shroud, Z_BASE1 + 0.005, 0.86), width=0.08, where=at(UP, 0.86)))
    add("Glow_Accents", along((1, 0, 0), -1.15, 0.55, 0.0, 1.0, facing=(0, -1, 0)),
        chamfer(prism(FA, rrect(-0.30, 0.74, 1.70, 0.09, 0.03, segs=1), 0.685, 0.727), width=0.018, where=at(FA, 0.727)))

    # ---- motherboard
    add("Motherboard", BOARD, chamfer(prism(FA, rrect(-0.10, 1.71, 2.20, 1.66, 0.08), -0.725, -0.66), width=0.03, where=at(FA, -0.66)))

    # ---- pump: chamfered plate, a turned body with a waist and a flange, a glowing cap
    add("Metal_Dark", STEEL, chamfer(prism(FA, rrect(-0.62, 1.98, 0.52, 0.52, 0.10), -0.67, -0.50), width=0.05, where=at(FA, -0.50)))
    add("Metal_Light", ALU, lathe(FA, -0.62, 1.98, [(0.21, -0.52), (0.21, -0.45), (0.165, -0.41), (0.165, -0.35),
                                                     (0.205, -0.31), (0.205, -0.27), (0.165, -0.235), (0.0, -0.235)]))
    add("Glow_Accents", CYAN, lathe(FA, -0.62, 1.98, [(0.12, -0.25), (0.12, -0.215), (0.085, -0.195), (0.0, -0.195)]))

    # ---- two coolant tubes sweeping from the pump's side up to the roof, collared at both ends
    k = 0.5523                                            # Bezier handle length for a quarter ellipse
    for z0, x1 in ((2.06, -0.22), (1.90, -0.05)):
        x0, z1 = -0.47, 2.60
        path = bezier((x0, z0), (x0 + k * (x1 - x0), z0), (x1, z1 - k * (z1 - z0)), (x1, z1), 10)
        add("Tubes", COOLANT, tube(path, 0.075, 0.33))
        add("Metal_Light", ALU, collar(FX, 0.33, z0, 0.075, x0 + 0.07, 0.08, 0.035),
            lathe(UP, x1, 0.33, [(0.085, 2.48), (0.12, 2.51), (0.12, 2.61)]))

    # ---- three memory sticks with a fat light bar each (one modelled, two copies)
    stick = Piece.of(block(FA, rrect(0, 1.98, 0.13, 0.54, 0.03, segs=1), -0.67, -0.47))
    bar = Piece.of(chamfer(prism(FA, rrect(0, 1.98, 0.09, 0.44, 0.03, segs=1), -0.48, -0.435), width=0.02, where=at(FA, -0.435)))
    for i, x in enumerate((0.09, 0.245, 0.40)):
        add("Components_Dark", COMPONENT, stick.placed(Matrix.Translation((x, 0, 0))))
        add("Glow_RAM", along((0, 0, 1), 1.76, 2.20, i * 0.3, i * 0.3 + 0.4, facing=(0, -1, 0)),
            bar.placed(Matrix.Translation((x, 0, 0))))

    # ---- two heatsinks: beside the pump and above it
    add("Metal_Dark", STEEL, *heatsink(-1.02, 2.04, 0.24, 0.80, 4, vertical=False))
    add("Metal_Dark", STEEL, *heatsink(-0.62, 2.41, 0.58, 0.24, 3, vertical=True))

    # ---- graphics card: steel core with cut corners, a dark cover with the fans sunk into it,
    #      an aluminium backplate that overhangs, a top bar carrying a light strip
    core = chamfer(prism(FA, round_poly(cutrect(-0.36, GPU_Z, 1.56, 0.66, 0.12), 0.03, segs=1), -0.13, 0.30), width=0.07)
    add("Metal_Dark", STEEL, cut(core, gpu_wells()))
    cover = cut(prism(FA, round_poly(cutrect(-0.36, GPU_Z + 0.01, 1.42, 0.56, 0.16), 0.03, segs=1), 0.26, 0.38), gpu_wells())
    add("Components_Dark", COMPONENT, chamfer(cover, width=0.04, where=at(FA, 0.38)))   # well rims included
    add("Metal_Light", ALU, chamfer(prism(FA, rrect(-0.36, GPU_Z, 1.64, 0.74, 0.06, segs=1), -0.19, -0.12), width=0.03))
    add("Components_Dark", COMPONENT, chamfer(prism(FA, rrect(-0.36, 1.605, 1.60, 0.15, 0.05, segs=1), -0.16, 0.34), width=0.04))
    add("Glow_Accents", along((1, 0, 0), -1.01, 0.29, 1.0, 0.0, facing=(0, -1, 0)),
        chamfer(prism(FA, rrect(-0.36, 1.605, 1.30, 0.09, 0.03, segs=1), 0.32, 0.367), width=0.018, where=at(FA, 0.367)))

    return groups, rotor, matrices


# --------------------------------------------------------------------------- scene
def build():
    groups, rotor, matrices = make_parts()
    os.makedirs(os.path.dirname(ATLAS), exist_ok=True)
    image = kit.write_atlas(ATLAS, CELLS, [(SPECTRUM, paint_spectrum), (SCREEN, paint_screen)])
    skin = kit.atlas_material("JamNova_GamingPC", image)
    glass = kit.flat_material("JamNova_Glass", "#141C2B", 0.3)
    report = kit.build_objects(COLLECTION, groups, {"Fan_Rotor": ([rotor], matrices)}, uv="swatch",
                               material=skin, materials={"Glass": glass})
    return report


def export_raw():
    """Write the unprepared GLB (Y up, studs) that `jamnova prep` takes."""
    col = bpy.data.collections[COLLECTION]
    bpy.ops.object.select_all(action="DESELECT")
    for ob in col.objects:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = col.objects[0]
    bpy.ops.export_scene.gltf(filepath=RAW, export_format="GLB", use_selection=True, export_apply=True, export_yup=True)
    return RAW
