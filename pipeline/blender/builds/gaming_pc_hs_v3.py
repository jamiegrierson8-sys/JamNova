"""JamNova gaming PC, hard-surface benchmark, refined (v3): the revision with six finishing touches.

Run in the live Blender (started with `bin/jamnova blender`):

    import sys, importlib
    sys.path.insert(0, "<JamNova>/pipeline/blender/builds")
    import gaming_pc_hs_v3; importlib.reload(gaming_pc_hs_v3)
    print(gaming_pc_hs_v3.build())

Why it exists (ART_STYLE C32): the revision (`gaming_pc_hs_v2.py`, kept as it is) is "easily the
strongest version so far" and "our new artistic benchmark, with a few minor refinements". "These
are minor finishing touches. Do not substantially change the silhouette, proportions, bevel
treatment or overall artistic direction." This file is the revision with only these changes:

- top handles: each foot turns out into a flat tab, bolted to a steel mount that is seated in a
  pocket in the roof (the same seat-and-seam as every other plate);
- fans: lighter blades, a darker hub under its bright cap, darker struts behind;
- inside: the graphics card in gunmetal, the supply cover in graphite, memory and pump in the
  component colour, the board deeper, so each part has its own value and a slight hue of its own;
- back: the plate beside the board is an IO shield (two ports, a network port, two jacks), the
  one opposite is a vent; four screws hold the exhaust fan; the card's bracket (two slots) has
  ports and a vent between blank covers; the supply has a grille, a socket, a switch and four screws;
- base: the plate is thinner and stands 0.17 off the floor on taller skids with visible pads;
- surface: a slightly longer fall of value down the shell and the panel, the base a step darker
  than the roof.

The principle the user named to carry forward: angular structural components, rounded
functional components.
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import desk_set_common as common  # noqa: E402  (not reloaded here: LESSONS rule 45)
from desk_set_common import (ALU, BLADE, BOARD, CAPS, COMPONENT, COOLANT, CYAN, DARK, FRAMES, RUBBER, SHELL, STEEL,  # noqa: E402
                             Asset, Frame, Piece, UP, along, at, cell_uv, chamfer, cut, cutrect, fillet, fuse, inset, kit,
                             lathe, ngon, pipe, placement, prism, rect, ring, solid, spec_uv, tri)

SLUG, PREFIX = "gaming-pc-hs-v3", "PCH3"
SCALE = 2 / 3                                   # authored at version 5's size, built at the set's scale

# --------------------------------------------------------------------------- dimensions
X0, X1, Y0, Y1 = -1.5, 1.5, -1.0, 1.0
CORNER = 0.75
FOOT = [(X0, Y0), (X1 - CORNER, Y0), (X1, Y0 + CORNER), (X1, Y1), (X0, Y1)]   # counter-clockwise
WALL = 0.12
INNER = inset(FOOT, WALL)
Z_BASE0, Z_BASE1 = 0.17, 0.25                   # the base plate, clear of the floor; a line of light above it
Z_BODY, Z_FLOOR = 0.30, 0.37
Z_GAP = 2.71                                    # the shell stops here: a shadow gap under the roof
Z_ROOF, Z_TOP = 2.75, 2.95
Z_TRAY = 2.80
ZC = 1.55                                       # centre line of the windows and the screen
ZP = (Z_BODY + Z_GAP) / 2                       # centre line of the shell's faces
SIDE_WIN = (-0.35, 1.90, 2.10)                  # centre, width, height of the opening in the -Y face
FRONT_WIN = (0.35, 0.90, 2.10)
WIN_CUT = 0.10                                  # the windows' corners are cut at 45 degrees
ROOF_FANS = (-0.84, -0.08, 0.68)
FAN, FAN_R = 0.37, 0.315                        # half the side of a fan frame; its round opening
SCR_W, SCR_H = common.PC_SCR_W, common.PC_SCR_H
EDGE = 0.035                                    # the chamfer down every vertical corner of the chassis

FA = Frame((0, 0, 0), (0, -1, 0))                  # the window side:  p(x, z, depth towards -Y)
FX = Frame((0, 0, 0), (1, 0, 0))                   # the fan front:    p(y, z, depth towards +X)
FK = Frame((0, 0, 0), (-1, 0, 0))                  # the back:         p(-y, z, depth towards -X)
FF = Frame((0, 0, 0), (0, 1, 0))                   # the far side:     p(-x, z, depth towards +Y)
FS = Frame(((FOOT[1][0] + FOOT[2][0]) / 2, (FOOT[1][1] + FOOT[2][1]) / 2, 0), (1, -1, 0))   # the screen face
FACES = [(Vector((0, -1, 0)), 1.0), (Vector((0, 1, 0)), 1.0), (Vector((1, 0, 0)), 1.5), (Vector((-1, 0, 0)), 1.5),
         (Vector((1, -1, 0)).normalized(), Vector(FS.o).dot(Vector((1, -1, 0)).normalized()))]


# --------------------------------------------------------------------------- colour: mappings into the atlas
def tone(cell, z0, z1, lo=0.45, hi=0.85, top=0.10):
    """A narrow stretch of a gradient between two heights: a plane keeps one value, the asset one light."""
    def uv(co, n, c):
        h = min(max((co.z - z0) / ((z1 - z0) or 1.0), 0.0), 1.0)
        return cell_uv(cell, lo + (hi - lo) * h + top * n.normalized().z)
    return uv


def body(cell, lo, hi, top=0.10):
    """Mapped by height over the whole tower, so separate pieces of the chassis share one fall of light."""
    return tone(cell, 0.0, Z_TOP, lo, hi, top)


def flat(cell, t, top=0.0):
    return lambda co, n, c: cell_uv(cell, t + top * n.normalized().z)


def sweep(fr, cx, cy, s0, s1, phase=0.0, rim=0.5):
    """A stretch of the spectrum running round a centre and back again (no seam)."""
    def uv(co, n, c):
        rel = co - fr.o
        turn = math.atan2(rel.dot(fr.u) - cy, rel.dot(fr.r) - cx) / (2 * math.pi)
        return spec_uv(s0 + (s1 - s0) * tri(turn + phase), 0.5 if n.normalized().dot(fr.n) > 0.5 else rim)
    return uv


def shell_uv(co, n, c):
    """Gunmetal outside; dark where a face looks into the cavity or is the floor of a pocket."""
    n = n.normalized()                              # a piece placed with a scale hands over a scaled normal
    if abs(n.z) < 0.5:
        if n.x * c.x + n.y * c.y < 0:
            return cell_uv(DARK, 0.3 + 0.4 * co.z / Z_TOP)
        for axis, d in FACES:
            if n.dot(axis) > 0.97 and c.dot(axis) < d - 0.02:
                return cell_uv(DARK, 0.5)
    return P_SHELL(co, n, c)


P_SHELL = body(SHELL, 0.64, 0.96)
P_CAP = body(CAPS, 0.48, 0.80)
P_BASE = flat(CAPS, 0.36, 0.10)                 # the base plate: a step darker than the roof
P_PANEL = body(FRAMES, 0.27, 0.48)
P_TRIM = body(STEEL, 0.45, 0.78)
P_PLATE = body(STEEL, 0.32, 0.62)
P_BOARD = body(BOARD, 0.10, 0.42)               # deeper, so what stands on the board separates from it
P_FRAME = flat(RUBBER, 0.55, 0.35)              # fan frames: the face that looks out is the lighter one


def roof_uv(co, n, c):
    """Graphite; dark on the floors of the pockets that the control plate and the handle mounts sit in."""
    if n.normalized().z > 0.9 and Z_ROOF + 0.02 < c.z < Z_TOP - 0.02:
        return cell_uv(DARK, 0.5)
    return P_CAP(co, n, c)


# --------------------------------------------------------------------------- shapes
def pieces(*solids):
    return kit.to_bm([Piece.of(s) for s in solids])


def cut_square(half, c, sides):
    """A square with its corners cut by c, drawn with as many points as an n-gon, in the same order."""
    out = []
    for k in range(sides):
        a = 2 * math.pi * k / sides
        ca, sa = abs(math.cos(a)), abs(math.sin(a))
        s = min(half / max(ca, sa), (2 * half - c) / (ca + sa))
        out.append((s * math.cos(a), s * math.sin(a)))
    return out


def slanted(cx, cz, length, height):
    """A slot whose ends are cut at 45 degrees."""
    h = height / 2
    return [(cx - length / 2 - h, cz - h), (cx + length / 2 - h, cz - h), (cx + length / 2 + h, cz + h), (cx - length / 2 + h, cz + h)]


def spoke(cx, cy, angle, r0, r1, w):
    """A flat bar from r0 to r1 out of a centre."""
    c, s = math.cos(angle), math.sin(angle)
    return [(cx + r * c - o * s, cy + r * s + o * c) for r, o in ((r0, -w / 2), (r1, -w / 2), (r1, w / 2), (r0, w / 2))]


def upright(e):
    """Edge test: a vertical corner of the chassis outline."""
    a, b = (v.co for v in e.verts)
    return abs(a.x - b.x) < 1e-4 and abs(a.y - b.y) < 1e-4 and any(abs(a.x - x) < 1e-4 and abs(a.y - y) < 1e-4 for x, y in FOOT)


def sunk(fr, outline, d0, d1, slots, width, paint, depth=0.035):
    """A plate with slots sunk into its face, as one piece: floors and walls of the slots are painted
    dark, the rims of plate and slots take one small chamfer (version 5's `slotted`, any colour)."""
    bm = chamfer(cut(prism(fr, outline, d0, d1), pieces(*[prism(fr, s, d1 - depth, d1 + 0.1) for s in slots])),
                 width=width, where=at(fr, d1))
    boxes = [(min(p[0] for p in s) - 1e-3, max(p[0] for p in s) + 1e-3, min(p[1] for p in s) - 1e-3, max(p[1] for p in s) + 1e-3)
             for s in slots]

    def uv(co, n, c):
        rel = c - fr.o
        x, y, d = rel.dot(fr.r), rel.dot(fr.u), rel.dot(fr.n)
        if d < d1 - width * 0.75 and any(x0 < x < x1 and y0 < y < y1 for x0, x1, y0, y1 in boxes):
            return cell_uv(DARK, 0.5 if n.normalized().dot(fr.n) > 0.9 else 0.2)
        return paint(co, n, c)
    return Piece.of(bm, uv)


def plate(fr, outline, d0, d1, width):
    return chamfer(prism(fr, outline, d0, d1), width=width, where=at(fr, d1))


# --------------------------------------------------------------------------- the fan
def rotor_uv(co, n, c):
    """A bright cap on a near-black hub; blades a clear step lighter than hub and housing, lightest at the tips."""
    r, n = math.hypot(c.x, c.y), n.normalized()
    if r < 0.056 and c.z > 0.11:
        return cell_uv(ALU, 0.82)
    if r < 0.097:
        return cell_uv(RUBBER, 0.12 + 0.3 * max(n.z, 0.0))
    return cell_uv(FRAMES, 0.40 + 0.30 * (math.hypot(co.x, co.y) - 0.09) / 0.165 + 0.10 * n.z)


def fan_parts():
    """One fan along +Z. The frame is square with cut corners and a round opening, four struts and
    a motor boss behind the rotor; a light ring lines the opening; the rotor is one piece, seven
    swept blades fused to a turned hub."""
    n = 24
    frame = chamfer(ring(UP, cut_square(FAN, FAN * (1 - math.tan(math.radians(30))), n), ngon(0, 0, FAN_R, n), 0.0, 0.12), width=0.015, where=at(UP, 0.12))
    back = [prism(UP, spoke(0, 0, math.radians(a), 0.05, 0.335, 0.055), 0.0, 0.024) for a in (45, 135, 225, 315)]
    back.append(lathe(UP, 0, 0, [(0.085, 0.0), (0.085, 0.028)], sides=16))
    light = chamfer(ring(UP, ngon(0, 0, 0.31, n), ngon(0, 0, 0.262, n), 0.02, 0.10), width=0.018, where=at(UP, 0.10))

    r0, r1, turn, zc, thick, pitch = 0.08, 0.252, 0.75, 0.066, 0.02, 0.024
    sections = ((0.0, 0.026), (0.3, 0.042), (0.65, 0.056), (1.0, 0.050))     # (along the blade, half chord)
    blades = bmesh.new()
    for blade in range(7):
        base = 2 * math.pi * blade / 7
        rows = []
        for t, half in sections:
            r = r0 + (r1 - r0) * t
            mid = base - turn * t * t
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
    hub = lathe(UP, 0, 0, [(0.095, 0.03), (0.095, 0.10), (0.08, 0.118), (0.05, 0.118), (0.05, 0.127), (0.0, 0.127)], sides=16)
    rotor = fuse(hub, solid(blades))
    return ([Piece.of(frame, P_FRAME)] + [Piece.of(b, flat(RUBBER, 0.15)) for b in back], Piece.of(light), Piece.of(rotor, rotor_uv))


# --------------------------------------------------------------------------- the model
def make():
    a = Asset(SLUG, PREFIX)
    add = a.add
    (sx, sw, sh), (fy, fw, fh) = SIDE_WIN, FRONT_WIN

    # ---- stance: two steel skids on rubber pads, a base plate, a line of light between plate and body
    #      The plate stands 0.17 off the floor: the skids are tall enough to read as feet, and each
    #      rests on two rubber pads a little wider than itself.
    skid = tone(STEEL, 0.04, 0.18, 0.30, 0.70)
    add("Metal_Dark", skid, chamfer(prism(FX, [(-0.78, 0.04), (0.78, 0.04), (0.92, 0.18), (-0.92, 0.18)], -1.29, -1.03), width=0.02),
        chamfer(prism(FX, [(-0.26, 0.04), (0.78, 0.04), (0.92, 0.18), (-0.40, 0.18)], 1.01, 1.27), width=0.02))
    add("Rubber", RUBBER, *[chamfer(prism(UP, rect(x, y, 0.32, 0.30), 0.0, 0.05), width=0.015, where=at(UP, 0.05))
                            for x, y in ((-1.16, -0.56), (-1.16, 0.56), (1.14, -0.04), (1.14, 0.56))])
    base = chamfer(prism(UP, FOOT, Z_BASE0, Z_BASE1), width=EDGE, where=upright)
    add("Case_Frame", P_BASE, chamfer(base, width=0.03, where=at(UP, Z_BASE0)))
    add("Glow_Base", sweep(UP, 0, 0, 0.0, 0.5, phase=0.1), ring(UP, inset(FOOT, 0.05), inset(FOOT, 0.18), Z_BASE1 - 0.01, Z_BODY + 0.01))
    add("Case_Dark", DARK, prism(UP, INNER, Z_BODY + 0.01, Z_FLOOR))

    # ---- body: one sharp shell with a narrow chamfer down each corner. Windows and the exhaust are
    #      holes; plates and the screen sit in shallow pockets, so each has a seam round it. One pass;
    #      no cutter touches another or an inner corner (LESSONS rules 44, 51).
    shell = chamfer(ring(UP, FOOT, INNER, Z_BODY, Z_GAP), width=EDGE, where=upright)
    holes = [prism(FA, cutrect(sx, ZC, sw, sh, WIN_CUT), 0.6, 1.3),                       # side window
             prism(FX, cutrect(fy, ZC, fw, fh, WIN_CUT), 1.1, 1.8),                       # front window
             prism(FS, rect(0, ZC, SCR_W + 0.02, SCR_H + 0.02), -0.05, 0.4),              # screen pocket
             prism(FK, ngon(0, 2.06, 0.30, 24), 1.2, 1.8),                                # exhaust
             prism(FK, rect(-0.66, 2.06, 0.34, 0.70), 1.45, 1.8),                         # two port plates
             prism(FK, rect(0.66, 2.06, 0.34, 0.70), 1.45, 1.8),
             prism(FK, rect(0, 1.27, 1.34, 0.74), 1.45, 1.8),                             # card slots
             prism(FK, rect(0, 0.62, 1.34, 0.44), 1.45, 1.8),                             # power supply
             prism(FF, cutrect(0, ZP, 2.70, 2.10, 0.12), 0.95, 1.3)]                      # far-side panel
    add("Case_Shell", shell_uv, cut(shell, pieces(*holes)))
    add("Case_Dark", DARK, ring(UP, inset(FOOT, 0.035), inset(FOOT, 0.17), Z_GAP - 0.02, Z_ROOF + 0.01))    # the shadow gap

    # ---- roof: a darker cap, one wide flat chamfer round its top (the outline the gameplay camera
    #      sees), a tray for the fans, a pocket for the controls
    roof = chamfer(prism(UP, FOOT, Z_ROOF, Z_TOP), width=EDGE, where=upright)
    chamfer(roof, width=0.07, where=at(UP, Z_TOP))
    RAILS = ((-1.05, 1.00, 0.58), (-1.05, 0.50, -0.58))                  # x0, x1, y of each carry rail
    MOUNTS = [(x, y) for x0, x1, y in RAILS for x in (x0 + 0.09, x1 - 0.09)]
    roof = cut(roof, pieces(prism(UP, rect(-0.08, 0.0, 2.30, 0.78), 2.5, 3.2), prism(UP, rect(1.26, 0.40, 0.24, 0.86), Z_TOP - 0.04, 3.2),
                            *[prism(UP, cutrect(x, y, 0.32, 0.24, 0.05), Z_TOP - 0.04, 3.2) for x, y in MOUNTS]))
    chamfer(roof, width=0.02, where=lambda e: all(abs(v.co.z - Z_TOP) < 1e-4 and abs(v.co.x + 0.08) < 1.16 and abs(v.co.y) < 0.40
                                                   for v in e.verts))                 # the tray's rim catches a line of light
    add("Case_Frame", roof_uv, roof)
    add("Case_Dark", DARK, prism(UP, rect(-0.08, 0.0, 2.40, 0.88), 2.72, Z_TRAY))
    add("Metal_Dark", None, sunk(UP, rect(1.26, 0.40, 0.20, 0.82), Z_TOP - 0.05, Z_TOP + 0.012,
                                 [rect(1.26, 0.12, 0.10, 0.18), rect(1.26, 0.36, 0.10, 0.18)], 0.012, flat(STEEL, 0.62), depth=0.03))
    add("Glow_Button", CYAN, lathe(UP, 1.26, 0.66, [(0.105, Z_TOP), (0.105, Z_TOP + 0.032)], sides=16))
    add("Metal_Light", ALU, lathe(UP, 1.26, 0.66, [(0.075, Z_TOP), (0.075, Z_TOP + 0.05), (0.06, Z_TOP + 0.066), (0.0, Z_TOP + 0.066)], sides=16))

    # ---- carry rails: one flat bar each, bent as a bolted handle is: a tab at each end lying on a
    #      steel mount, a 45-degree leg, the grip. The mounts are seated in pockets in the roof like
    #      every other plate; a hex bolt holds each tab down.
    for x0, x1, y in RAILS:
        zt, H, t, L = Z_TOP + 0.01, 0.21, 0.07, 0.13
        w = t * math.sqrt(2)
        a0, a1 = x0 + L, x1 - L                                           # where the outer face of each leg leaves its tab
        bar = [(x0, zt), (a0 + w - t, zt), (a0 + w + H - 2 * t, zt + H - t), (a1 - w - H + 2 * t, zt + H - t), (a1 - w + t, zt), (x1, zt),
               (x1, zt + t), (a1, zt + t), (a1 - H + t, zt + H), (a0 + H - t, zt + H), (a0, zt + t), (x0, zt + t)]
        add("Metal_Light", ALU, chamfer(prism(FA, bar, -y - 0.06, -y + 0.06), width=0.016))
        add("Metal_Dark", flat(STEEL, 0.30, 0.25), *[lathe(UP, x, y, [(0.042, zt + t - 0.01), (0.042, zt + t + 0.03)], sides=6)
                                                     for x in (x0 + 0.06, x1 - 0.06)])
    add("Metal_Dark", P_PLATE, *[plate(UP, cutrect(x, y, 0.28, 0.20, 0.04), Z_TOP - 0.035, Z_TOP + 0.02, 0.012) for x, y in MOUNTS])

    # ---- windows: a slim steel trim seated in the opening, glass behind it, a line of light behind that
    for fr, (cx, w, h), face in ((FA, SIDE_WIN, 1.0), (FX, FRONT_WIN, 1.5)):
        trim = ring(fr, cutrect(cx, ZC, w + 0.09, h + 0.09, WIN_CUT + 0.026), cutrect(cx, ZC, w - 0.05, h - 0.05, WIN_CUT - 0.015),
                    face - 0.035, face + 0.03)
        add("Trim", P_TRIM, chamfer(trim, width=0.02, where=at(fr, face + 0.03)))
        add("Glass", None, prism(fr, rect(cx, ZC, w + 0.06, h + 0.06), face - 0.08, face - 0.05))
    add("Glow_Accents", sweep(FA, sx, ZC, 0.45, 0.85),
        ring(FA, cutrect(sx, ZC, sw + 0.04, sh + 0.04, WIN_CUT + 0.01), cutrect(sx, ZC, sw - 0.12, sh - 0.12, WIN_CUT - 0.035), 0.86, 0.905))
    a.materials["Glass"] = kit.flat_material(f"JamNova_{PREFIX}_Glass", "#0B1018", 0.3)

    # ---- screen on the 45-degree face, in its pocket, with the same trim
    trim = ring(FS, cutrect(0, ZC, SCR_W + 0.12, SCR_H + 0.12, 0.08), cutrect(0, ZC, SCR_W - 0.04, SCR_H - 0.04, 0.03), -0.03, 0.03)
    add("Trim", P_TRIM, chamfer(trim, width=0.02, where=at(FS, 0.03)))
    add("Screen", common.screen_uv(FS, 0, ZC, SCR_W, SCR_H, common.SCREEN_PC, upright=True),
        prism(FS, rect(0, ZC, SCR_W + 0.02, SCR_H + 0.02), -0.07, -0.025))

    # ---- far side (+Y): one removable panel in its pocket, a step lighter than the shell. The test's
    #      slanted louvres are sunk into it, with a line of light in a groove and two thumbscrews.
    louvres = [slanted(-0.30 + 0.10 * k, 1.00 + 0.20 * k, 1.50, 0.09) for k in range(7)]
    add("Case_Panels", None, sunk(FF, cutrect(0, ZP, 2.65, 2.05, 0.10), 0.94, 1.015, louvres + [rect(0, 0.72, 1.70, 0.10)], 0.018, P_PANEL))
    add("Glow_Accents", along((1, 0, 0), -0.83, 0.83, 0.5, 0.0, facing=(0, 1, 0)), prism(FF, rect(0, 0.72, 1.66, 0.05), 0.975, 1.004))
    add("Metal_Light", ALU, *[lathe(FF, 1.20, z, [(0.075, 1.0), (0.075, 1.045), (0.055, 1.05), (0.055, 1.09)], sides=12) for z in (0.80, 2.30)])

    # ---- back (-X): three zones on the centre line (version 5's layout), every plate in a pocket.
    #      Exhaust with a trim ring and a guard (a cross and a ring) between two port plates; card slots with a
    #      column of screws; the supply's honeycomb and socket.
    add("Trim", P_TRIM, chamfer(ring(FK, ngon(0, 2.06, 0.36, 24), ngon(0, 2.06, 0.27, 24), 1.465, 1.53), width=0.02, where=at(FK, 1.53)))
    add("Metal_Dark", P_PLATE, *[prism(FK, spoke(0, 2.06, math.radians(ang), 0.06, 0.31, 0.055), 1.45, 1.49) for ang in (45, 135, 225, 315)],
        ring(FK, ngon(0, 2.06, 0.205, 24), ngon(0, 2.06, 0.155, 24), 1.45, 1.512),
        lathe(FK, 0, 2.06, [(0.085, 1.44), (0.085, 1.515), (0.06, 1.535), (0.0, 1.535)], sides=16))
    #      Laid out as the hardware is. The plate on the board's side is the IO shield: two ports, a
    #      network port, two jacks. The one opposite is a vent. Four screws hold the exhaust fan. The
    #      graphics card's bracket takes the two middle slots, level with the card: a row of ports
    #      and a row of vents; the slots above and below are blank. Each bracket is screwed at the end
    #      away from the board. The supply has its grille, a socket, a switch and a screw in each corner.
    io = [rect(-0.66, 2.29, 0.17, 0.09), rect(-0.66, 2.16, 0.17, 0.09), rect(-0.66, 2.01, 0.14, 0.11),
          ngon(-0.725, 1.85, 0.042, 10), ngon(-0.595, 1.85, 0.042, 10)]
    card = [rect(-0.09, 1.54, 1.00, 0.09), rect(-0.09, 1.00, 1.00, 0.09)]
    card += [rect(x, 1.36, 0.24, 0.09) for x in (-0.45, -0.13, 0.19)] + [slanted(x, 1.18, 0.08, 0.08) for x in (-0.49, -0.28, -0.07, 0.14, 0.35)]
    grille = [ngon(x, 0.70, 0.065, 6) for x in (-0.45, -0.285, -0.12, 0.045)] + [ngon(x, 0.545, 0.065, 6) for x in (-0.3675, -0.2025, -0.0375)]
    add("Metal_Dark", None,
        sunk(FK, rect(-0.66, 2.06, 0.30, 0.66), 1.44, 1.515, io, 0.012, P_PLATE),
        sunk(FK, rect(0.66, 2.06, 0.30, 0.66), 1.44, 1.515, [slanted(0.66, z, 0.09, 0.08) for z in (1.85, 1.99, 2.13, 2.27)], 0.012, P_PLATE),
        sunk(FK, rect(0, 1.27, 1.30, 0.70), 1.44, 1.515, card, 0.012, P_PLATE),
        sunk(FK, rect(0, 0.62, 1.30, 0.40), 1.44, 1.515, grille + [cutrect(0.27, 0.62, 0.17, 0.22, 0.04)], 0.012, P_PLATE))
    add("Metal_Light", ALU, *[lathe(FK, 0.54, z, [(0.04, 1.50), (0.04, 1.548)], sides=6) for z in (1.00, 1.18, 1.36, 1.54)],
        *[lathe(FK, x, 2.06 + dz, [(0.04, 1.49), (0.04, 1.533)], sides=6) for x in (-0.33, 0.33) for dz in (-0.33, 0.33)],
        *[lathe(FK, x, 0.62 + dz, [(0.035, 1.50), (0.035, 1.545)], sides=6) for x in (-0.585, 0.585) for dz in (-0.135, 0.135)],
        plate(FK, rect(0.45, 0.62, 0.09, 0.16), 1.50, 1.545, 0.015))

    # ---- fans: one asset, seven places; its rotor alone in the graphics card's two wells
    frame, light, rotor = fan_parts()
    fans = [((x, 0.0, Z_TRAY), (0, 0, 1), 1.0) for x in ROOF_FANS]
    fans += [((1.25, fy, ZC + dz), (1, 0, 0), 0.9) for dz in (-0.69, 0.0, 0.69)]
    fans += [((-1.25, 0.0, 2.06), (-1, 0, 0), 0.8)]
    matrices = [placement(*fan) for fan in fans]
    for i, m in enumerate(matrices):
        add("Fan_Frames", None, *[p.placed(m) for p in frame])
        add("Glow_Fan_Rings", None, light.painted(sweep(UP, 0, 0, 0.0, 0.5, phase=0.17 * i)).placed(m))
    GPU_Z, GPU_FANS = 1.22, (-0.73, 0.01)
    matrices += [placement(FA.p(x, GPU_Z, 0.20), (0, -1, 0), 0.95) for x in GPU_FANS]
    a.instances["Fan_Rotor"] = ([rotor], matrices)

    # Everything inside is laid out for the side window: x -1.30 to 0.60, z 0.50 to 2.60.

    # ---- power supply cover along the floor: its face is one plate with three slanted slots and a
    #      line of light in a groove
    cover = [(-1.34, -0.80), (0.66, -0.80), (1.10, -0.36), (1.10, 0.80), (-1.34, 0.80)]
    P_COVER = tone(CAPS, 0.36, 0.86, 0.30, 0.62)                         # the supply cover: graphite, the darkest of the three
    add("Components_Dark", P_COVER, chamfer(prism(UP, cover, Z_FLOOR - 0.01, 0.86), width=0.04, where=at(UP, 0.86)))
    add("Components_Dark", None, sunk(FA, rect(-0.34, 0.60, 1.94, 0.40), 0.79, 0.85,
                                      [slanted(-0.98 + 0.26 * k, 0.60, 0.10, 0.12) for k in range(3)] + [rect(0.12, 0.60, 0.84, 0.10)],
                                      0.015, P_COVER, depth=0.028))
    add("Glow_Accents", along((1, 0, 0), -0.28, 0.52, 0.5, 0.9, facing=(0, -1, 0)), prism(FA, rect(0.12, 0.60, 0.80, 0.05), 0.81, 0.845))

    # ---- motherboard
    add("Motherboard", P_BOARD, plate(FA, rect(-0.10, 1.70, 2.30, 1.72), -0.84, -0.78, 0.02))

    # ---- graphics card: a steel plate that reaches the back wall, a dark cover with cut corners and
    #      two wells, an aluminium bridge between the fans, a top bar carrying a line of light, and
    #      two cables from its end to the board
    def gpu_uv(co, n, c):
        if -c.y < 0.325 and min(math.hypot(c.x - x, c.z - GPU_Z) for x in GPU_FANS) < 0.265:
            return cell_uv(DARK, 0.5 if n.normalized().y < -0.9 else 0.25)
        return tone(SHELL, 0.91, 1.53, 0.42, 0.74)(co, n, c)             # the card: gunmetal, a step lighter and cooler than its neighbours

    add("Metal_Dark", P_PLATE, plate(FA, rect(-0.46, GPU_Z, 1.84, 0.70), -0.16, -0.10, 0.02))
    shroud = prism(FA, [(-1.14, 0.91), (0.20, 0.91), (0.42, 1.13), (0.42, 1.53), (-0.98, 1.53), (-1.14, 1.37)], -0.12, 0.34)
    shroud = cut(shroud, pieces(*[prism(FA, ngon(x, GPU_Z, 0.26, 16), 0.20, 0.6) for x in GPU_FANS]))
    add("Components_Dark", gpu_uv, chamfer(shroud, width=0.03, where=at(FA, 0.34)))
    add("Components_Dark", COMPONENT, prism(FA, rect(-0.36, 1.00, 1.20, 0.10), -0.78, -0.11),
        plate(FA, rect(-0.36, 1.59, 1.56, 0.12), -0.12, 0.30, 0.025), prism(FA, rect(0.46, 1.43, 0.10, 0.18), -0.10, 0.10))
    add("Metal_Light", ALU, plate(FA, rect(-0.36, GPU_Z, 0.10, 0.44), 0.30, 0.365, 0.02))
    add("Glow_Accents", along((1, 0, 0), -1.06, 0.34, 0.5, 0.9, facing=(0, -1, 0)), plate(FA, rect(-0.36, 1.59, 1.40, 0.06), 0.29, 0.335, 0.015))
    for z, x in ((1.47, 0.78), (1.39, 0.69)):
        cable = pipe(fillet([(0.50, 0.0, z), (x, 0.0, z), (x, 0.79, z)], 0.12, 5), 0.034, sides=10)
        add("Cables", flat(FRAMES, 0.55, 0.15), common.soft(cable))

    # ---- pump: a bracket with four screws, a turned head with a lit ring and an aluminium cap, and a
    #      manifold beside it that the tubes leave from
    PX, PZ, TY = -0.93, 1.99, 0.30
    add("Metal_Dark", STEEL, plate(FA, cutrect(PX, PZ, 0.56, 0.56, 0.10), -0.78, -0.66, 0.025),
        chamfer(prism(FA, rect(PX + 0.29, PZ, 0.14, 0.40), -0.70, -0.20), width=0.03))
    add("Metal_Light", ALU, *[lathe(FA, PX + dx, PZ + dz, [(0.04, -0.67), (0.04, -0.615)], sides=6) for dx in (-0.2, 0.2) for dz in (-0.2, 0.2)])
    add("Components_Dark", COMPONENT, lathe(FA, PX, PZ, [(0.215, -0.67), (0.215, -0.50), (0.19, -0.47), (0.0, -0.47)], sides=16))
    add("Glow_Accents", sweep(FA, PX, PZ, 0.45, 0.9), lathe(FA, PX, PZ, [(0.165, -0.48), (0.165, -0.44)], sides=16))
    add("Metal_Light", ALU, lathe(FA, PX, PZ, [(0.115, -0.45), (0.115, -0.41), (0.095, -0.39), (0.0, -0.39)], sides=16))

    # ---- radiator under the roof fans; two coolant tubes: straight out of the manifold through a
    #      fitting, one clean bend about a shared centre, straight up into the radiator
    add("Components_Dark", flat(RUBBER, 0.6, 0.2), chamfer(prism(UP, rect(-0.08, 0.0, 2.36, 0.80), 2.46, 2.70), width=0.03, where=at(UP, 2.46)))
    MX = PX + 0.36
    for z0, xv, bend in ((2.09, -0.37, 0.10), (1.89, -0.17, 0.30)):
        tube = pipe(fillet([(MX - 0.02, TY, z0), (xv, TY, z0), (xv, TY, 2.48)], bend, 6), 0.06, sides=12)
        add("Tubes", COOLANT, common.soft(tube))
        add("Metal_Light", ALU, lathe(FX, TY, z0, [(0.105, MX - 0.01), (0.105, MX + 0.05), (0.086, MX + 0.07), (0.086, MX + 0.10)], sides=12),
            lathe(UP, xv, TY, [(0.086, 2.35), (0.086, 2.38), (0.105, 2.40), (0.105, 2.47)], sides=12))

    # ---- memory: a socket block, four sticks with a chamfered spreader, a light bar on each
    add("Rubber", RUBBER, prism(FA, rect(0.18, 1.94, 0.64, 0.62), -0.79, -0.74))
    for i, x in enumerate((-0.03, 0.11, 0.25, 0.39)):
        add("Components_Dark", COMPONENT, plate(FA, rect(x, 1.94, 0.10, 0.54), -0.76, -0.52, 0.02))
        add("Glow_RAM", along((0, 0, 1), 1.71, 2.17, 0.45 + 0.07 * i, 0.72 + 0.07 * i, facing=(0, -1, 0)),
            plate(FA, rect(x, 1.94, 0.06, 0.46), -0.53, -0.465, 0.012))

    # ---- a second heatsink over the memory: a steel bar with three slanted grooves (the louvres' motif),
    #      so the board carries an L of metal round the processor as a real one does
    add("Metal_Dark", None, sunk(FA, rect(0.18, 2.36, 0.64, 0.15), -0.78, -0.66, [slanted(0.02 + 0.16 * k, 2.36, 0.05, 0.08) for k in range(3)],
                                 0.018, tone(STEEL, 2.28, 2.44, 0.45, 0.8), depth=0.03))

    # ---- a finned heatsink over the pump
    add("Metal_Dark", STEEL, prism(FA, rect(PX, 2.33, 0.60, 0.16), -0.78, -0.64),
        *[plate(FA, rect(PX - 0.24 + 0.16 * k, 2.33, 0.09, 0.16), -0.65, -0.50, 0.02) for k in range(4)])
    return a


def build(scale=SCALE):
    """As `Asset.build`, but the desk set's material is taken as it is in the file: the atlas is
    only painted afresh if the material is missing."""
    a = make()
    s = Matrix.Scale(scale, 4)
    name = lambda n: f"{PREFIX}_{n}"                                              # noqa: E731
    skin = bpy.data.materials.get("JamNova_DeskSet") or common.skin()
    groups = {name(n): [p.placed(s) for p in ps] for n, ps in a.groups.items()}
    instances = {name(n): (ps, [s @ m for m in ms]) for n, (ps, ms) in a.instances.items()}
    report = kit.build_objects(a.collection, groups, instances, uv="swatch", material=skin,
                               materials={name(n): m for n, m in a.materials.items()})
    for ob in bpy.data.collections[a.collection].objects:
        ob["jn_home"] = [v for row in ob.matrix_world for v in row]
    bpy.context.view_layer.update()
    return report
