"""The vlogging room's furnishings, the FLOOR set (C77): one SET of painted modules sharing a texture.

A bright little studio in sage, white, birch, coral and warm yellow, and one saturated accent: the
backdrop's roll of electric-blue paper. What a player remembers is the coral sofa on the blue sweep
between two lights.

Modules (each its own mesh and Model; `place` is its origin, in this file's coordinates):

    Backdrop   Back_*   two stands and a crossbar 12 wide, 9 high; blue paper sweeps down and 8.6 forward
    Sofa       Sofa_*   a two-seat coral sofa 8 wide, 3.4 deep, with a striped and a dotted cushion
    Table      Tab_*    a low birch filming table 5 x 3, 1.5 high, with a shelf of magazines
    RingLight  Ring_*   a ring light on a tripod, 7.2 high (the tube is Neon: ROOMC_NeonGlowA)
    Softbox    Soft_*   a softbox on a tripod, 8 high, tipped a little down
    Display    Disp_*   a product plinth with a yellow cove; its turntable (Turn_*) turns
    Parcels    Parc_*   three boxes and a postal tube for unboxing
    (main mesh)         a tabletop microphone

-Y is the front; z up; studs. The backdrop and the sofa have their backs at y = 0; the table, the
lights, the plinth and the parcels stand free, centred on their origins.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, FX, UP, Frame, box, chamfer, jp, kit, lathe, prism, rect, ring, soft, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "furnishings", "room-vlog-floor-v1", "ROOMC", 9.0
TEXTURE = 1024
BLUE, CORAL, YELLOW, CREAM, BIRCH, SAGE, KRAFT, WARM, METAL, FOREST, TERRA, PINK = (H.X[i] for i in range(12))

MX, BX, SX, TX, RX, QX, DX, PX = 0.0, 13.0, 31.0, 45.0, 55.0, 64.0, 73.0, 82.0      # where each is drawn along x
NEON = {"A": (255, 240, 214)}
MOVING = {"Backdrop": dict(parts=["Back_*"], place=(BX, 0.0, 0.0)),
          "Sofa": dict(parts=["Sofa_*"], place=(SX, 0.0, 0.0)),
          "Table": dict(parts=["Tab_*"], place=(TX, 0.0, 0.0)),
          "RingLight": dict(parts=["Ring_*", "LitRing*"], place=(RX, 0.0, 0.0)),
          "Softbox": dict(parts=["Soft_*", "LitSoft*"], place=(QX, 0.0, 0.0)),
          "Turntable": dict(parts=["Turn_*"], at=(DX, 0.0, 0.0), axis=(0, 0, 1), range=(0, 360), of="Display",
                            note="the plinth's top turns about the vertical axis through the plinth's middle"),
          "Display": dict(parts=["Disp_*"], place=(DX, 0.0, 0.0)),
          "Parcels": dict(parts=["Parc_*"], place=(PX, 0.0, 0.0))}
TURN_Z = 2.68                                                    # the turntable's top
ATTACH = {"Product": dict(at=(DX, 0.0, TURN_Z), yaw=0.0, note="on the turntable (Display); the cove behind it is 1.6 high, 1.56 wide inside"),
          "Seat1": dict(at=(SX - 1.7, -2.0, 1.86), yaw=0.0, note="left seat of the sofa: the sitter's hips, looking to -Y"),
          "Seat2": dict(at=(SX + 1.7, -2.0, 1.86), yaw=0.0, note="right seat of the sofa"),
          "Top": dict(at=(TX, 0.0, 1.5), yaw=0.0, note="middle of the filming table's top (5 x 3, kept clear)"),
          "TopLeft": dict(at=(TX - 1.5, 0.0, 1.5), yaw=0.0, note="left third of the table top"),
          "TopRight": dict(at=(TX + 1.5, 0.0, 1.5), yaw=0.0, note="right third of the table top"),
          "Phone": dict(at=(RX, -0.2, 5.95), yaw=0.0, note="the middle of the ring light, in its clamp"),
          "Subject": dict(at=(BX, -5.0, 0.08), yaw=0.0, note="on the paper sweep, where whoever is filmed stands or the sofa goes")}
WEIGHTS = {"Mic*": 2.4, "LitMic*": 2.0, "Back_Paper": 0.2, "Back_*": 0.55, "Sofa_Throw*": 1.25, "Sofa_Blanket": 1.0, "Sofa_*": 0.9, "Tab_Top": 1.1, "Tab_Mag*": 1.5,
           "Ring_*": 0.75, "LitRing*": 0.9, "Soft_Box": 0.6, "Soft_*": 0.7, "LitSoft*": 0.55, "Disp_*": 0.8, "Turn_*": 1.1, "Parc_*": 1.3}
INFO = dict(name="Vlogging room: floor pieces", category="studio furnishings",
            modules="Backdrop: 12.1 wide, 9.0 high, back at y = 0; the blue paper is 10.4 wide and lies on the floor from y = -2.6 to y = -8.6; "
                    "stand it against the middle of the back wall. "
                    "Sofa: 8.0 wide, 3.4 deep, 3.5 high, back at y = 0; stand it on the paper about 4.5 in front of the wall, or against a side wall. "
                    "Table: 5.0 x 3.0, top at 1.5, centred on its origin; in front of the sofa or under the softbox as a filming table. "
                    "RingLight: 7.2 high, feet within a radius of 1.6, centred on its origin, faces -Y; beside the camera, facing the subject. "
                    "Softbox: 8.0 high, feet within 1.8, centred, its face (3.1 x 2.4) looks to -Y and 12 degrees down; to one side of the backdrop, turned towards the subject. "
                    "Display: plinth 2.04 across, turntable top at 2.68, cove to 4.3, centred, faces -Y; beside the table or in front of the backdrop. "
                    "Parcels: 3.1 x 2.3, 2.75 high, centred on its origin; beside the table. "
                    "Main (the microphone): 0.92 across, 1.82 high; on the table.",
            notes="A set: every module is its own mesh sharing one texture. ROOMC_NeonGlowA (the ring light's tube) belongs to RingLight: "
                  "put it in that Model. ROOMC_Turntable turns about the plinth's axis. The softbox, the ring's diffuser and the microphone's lamp are painted lit.")
VIEWS = [("front left", (-0.5, -1.0, 0.45)), ("front right", (0.5, -1.0, 0.45)), ("back", (0.3, 1.0, 0.45)), ("above", (0.2, -0.45, 1.3))]


def tn(cell, z0, z1, a, b):
    """A cell toned over one module's own height."""
    return kit.tone(cell, z0, z1, a, b, 0.10)


def tilted(origin, normal):
    """A drawing plane looking along `normal`, its up as near to z as it can be."""
    n = np.array(normal, dtype=float)
    n /= np.linalg.norm(n)
    u = np.array([0.0, 0.0, 1.0]) - n[2] * n
    u /= np.linalg.norm(u)
    return Frame(tuple(origin), tuple(n), up=tuple(u))


def turned(outline, a, cx, cy):
    """A plan outline turned by `a` degrees and moved to (cx, cy)."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in outline]


def tripod(c, pre, cx, cy, hub, reach, top, phase=90.0, lock=None):
    """A light stand: three legs from a hub, struts from a lower collar, a two-part column to `top`."""
    add = c.add
    met, met_d = tn(METAL, 0, top, 0.34, 0.66), tn(METAL, 0, top, 0.12, 0.40)
    add(pre + "Stand", met, v1.rod((cx, cy, 0.42), (cx, cy, hub + 1.75), 0.095, sides=10), v1.rod((cx, cy, hub + 1.6), (cx, cy, top), 0.066, sides=10))
    add(pre + "Hub", met_d, lathe(UP, cx, cy, [(0.13, hub - 0.2), (0.19, hub - 0.14), (0.19, hub + 0.16), (0.13, hub + 0.22)], sides=12),
        lathe(UP, cx, cy, [(0.15, 0.62), (0.15, 0.86)], sides=12))
    for k in range(3):
        a = math.radians(phase + 120 * k)
        ca, sa = math.cos(a), math.sin(a)
        foot = (cx + reach * ca, cy + reach * sa, 0.07)
        head = (cx + 0.11 * ca, cy + 0.11 * sa, hub)
        add(pre + "Legs", met, v1.rod(head, foot, 0.062, sides=8))
        mid = tuple(head[i] + (foot[i] - head[i]) * 0.52 for i in range(3))
        add(pre + "Legs", met_d, v1.rod((cx + 0.09 * ca, cy + 0.09 * sa, 0.74), mid, 0.036, sides=6))
        add(pre + "Feet", tn(H.BLACK, 0, 0.3, 0.45, 0.8), lathe(UP, foot[0], foot[1], [(0.12, 0.0), (0.12, 0.10), (0.075, 0.16), (0.0, 0.16)], sides=10))
    z = hub + 1.68 if lock is None else lock
    add(pre + "Lock", tn(CORAL, z - 0.2, z + 0.2, 0.5, 0.8), lathe(UP, cx, cy, [(0.14, z - 0.13), (0.155, z - 0.09), (0.155, z + 0.09), (0.14, z + 0.13)], sides=12),
        v1.rod((cx + 0.10, cy, z), (cx + 0.36, cy, z), 0.05, sides=8))


# --------------------------------------------------------------------------- the microphone (the main mesh)
def microphone(c):
    add, x = c.add, MX
    dark, met = tn(H.GRAPHITE, 0, 1.9, 0.30, 0.75), tn(METAL, 0, 1.9, 0.40, 0.85)
    add("MicBase", dark, lathe(UP, x, 0, [(0.46, 0.0), (0.46, 0.07), (0.40, 0.13), (0.0, 0.13)], sides=20))
    add("MicStem", met, v1.rod((x, 0.0, 0.09), (x, 0.0, 0.62), 0.055, sides=10))
    add("MicYoke", dark, box(x - 0.43, x + 0.43, -0.09, 0.09, 0.56, 0.68, e=0.03),
        box(x - 0.42, x - 0.33, -0.07, 0.07, 0.60, 1.24, e=0.02), box(x + 0.33, x + 0.42, -0.07, 0.07, 0.60, 1.24, e=0.02))
    for s in (-1, 1):
        a, b = sorted((x + s * 0.30, x + s * 0.53))
        add("MicBolt", tn(CORAL, 1.0, 1.3, 0.5, 0.85), lathe(FX, 0.0, 1.13, [(0.085, a), (0.085, b)], sides=10))
    add("MicBody", tn(CORAL, 0.8, 1.4, 0.42, 0.78), lathe(UP, x, 0, [(0.0, 0.80), (0.20, 0.82), (0.285, 0.92), (0.285, 1.34)], sides=16))
    add("MicBand", tn(CREAM, 1.2, 1.5, 0.55, 0.9), lathe(UP, x, 0, [(0.305, 1.30), (0.305, 1.40)], sides=16))
    add("MicGrille", tn(METAL, 1.3, 1.9, 0.50, 0.95), lathe(UP, x, 0, [(0.29, 1.36), (0.29, 1.62), (0.235, 1.76), (0.12, 1.82), (0.0, 1.82)], sides=16))
    add("MicKnob", dark, lathe(FA, x, 1.02, [(0.07, 0.27), (0.07, 0.325), (0.05, 0.34), (0.0, 0.34)], sides=10))
    add("LitMicDot", kit.flat(WARM, 0.6), lathe(FA, x, 1.20, [(0.04, 0.27), (0.04, 0.31)], sides=8))


# --------------------------------------------------------------------------- the backdrop
ROLL_Y, ROLL_Z, ROLL_R, BEND = -0.92, 8.60, 0.30, 1.40


def paper_profile(t=0.025):
    """The paper's side profile (y, z): down from the roll's front, round a bend, forward on the floor."""
    y_hang = ROLL_Y - ROLL_R
    yc, zc = y_hang - BEND, BEND + 0.055

    def side(d):
        pts = [(y_hang + d, ROLL_Z)]
        for k in range(9):
            a = -math.pi / 2 * k / 8
            pts.append((yc + (BEND + d) * math.cos(a), zc + (BEND + d) * math.sin(a)))
        pts.append((-8.6, zc - (BEND + d)))
        return pts
    return side(t) + side(-t)[::-1]


def backdrop(c):
    add, x = c.add, BX
    met, met_d = tn(METAL, 0, 9, 0.34, 0.66), tn(METAL, 0, 9, 0.12, 0.40)
    for s in (-1, 1):
        ux = x + s * 5.78
        add("Back_Foot", met_d, box(ux - 0.15, ux + 0.15, -1.92, -0.04, 0.035, 0.17, e=0.04, top=0.03))
        add("Back_Foot", tn(H.BLACK, 0, 0.3, 0.45, 0.8), box(ux - 0.19, ux + 0.19, -1.98, -1.70, 0.0, 0.21, e=0.05), box(ux - 0.19, ux + 0.19, -0.26, 0.0, 0.0, 0.21, e=0.05))
        add("Back_Post", met, v1.rod((ux, ROLL_Y, 0.10), (ux, ROLL_Y, 4.9), 0.115, sides=10), v1.rod((ux, ROLL_Y, 4.7), (ux, ROLL_Y, 8.96), 0.08, sides=10))
        add("Back_Post", met_d, v1.rod((ux, -1.80, 0.12), (ux, ROLL_Y - 0.03, 1.5), 0.045, sides=6), v1.rod((ux, -0.14, 0.12), (ux, ROLL_Y + 0.03, 1.5), 0.045, sides=6))
        add("Back_Lock", tn(CORAL, 4.5, 5.1, 0.5, 0.8), lathe(UP, ux, ROLL_Y, [(0.15, 4.72), (0.17, 4.77), (0.17, 4.93), (0.15, 4.98)], sides=12),
            v1.rod((ux, ROLL_Y - 0.10, 4.85), (ux, ROLL_Y - 0.40, 4.85), 0.05, sides=8))
        add("Back_Hook", met_d, box(ux - 0.13, ux + 0.13, ROLL_Y - 0.17, ROLL_Y + 0.17, ROLL_Z - 0.22, ROLL_Z + 0.11, e=0.03))
        add("Back_Bag", tn(H.GRAPHITE, 0, 0.7, 0.25, 0.7), box(ux - 0.46, ux + 0.46, -1.62, -1.12, 0.12, 0.50, e=0.13, top=0.12),
            box(ux - 0.46, ux + 0.46, -0.72, -0.22, 0.12, 0.50, e=0.13, top=0.12), box(ux - 0.30, ux + 0.30, -1.20, -0.64, 0.19, 0.31, e=0.05))
    add("Back_Bar", met, lathe(FX, ROLL_Y, ROLL_Z, [(0.07, x - 6.04), (0.07, x + 6.04)], sides=10))
    add("Back_Core", tn(KRAFT, 8, 9, 0.35, 0.75), lathe(FX, ROLL_Y, ROLL_Z, [(0.145, x - 5.42), (0.145, x + 5.42)], sides=12))
    add("Back_Roll", tn(BLUE, 8.2, 9.0, 0.40, 0.72), lathe(FX, ROLL_Y, ROLL_Z, [(ROLL_R, x - 5.27), (ROLL_R, x + 5.27)], sides=16))
    add("Back_Paper", tn(BLUE, 0, 9, 0.52, 0.80), prism(FX, paper_profile(), x - 5.2, x + 5.2))
    for s in (-1, 1):                                                  # gaffer tape holds the paper's front corners down
        a, b = sorted((x + s * 4.55, x + s * 5.36))
        add("Back_Tape", tn(CREAM, 0, 0.2, 0.55, 0.85), box(a, b, -8.74, -8.40, 0.0, 0.105, e=0.0))


# --------------------------------------------------------------------------- the sofa
def sofa(c):
    add, x = c.add, SX
    body, body_d, body_l = tn(CORAL, 0, 3.6, 0.36, 0.64), tn(CORAL, 0, 3.6, 0.22, 0.50), tn(CORAL, 0, 3.6, 0.46, 0.76)
    for sx in (-3.45, 3.45):
        for y in (-3.0, -0.45):
            add("Sofa_Legs", tn(BIRCH, 0, 0.6, 0.35, 0.8), lathe(UP, x + sx, y, [(0.10, 0.0), (0.12, 0.05), (0.19, 0.56)], sides=10))
    add("Sofa_Base", body_d, box(x - 3.86, x + 3.86, -3.26, -0.06, 0.46, 1.30, e=0.14, bottom=0.08))
    add("Sofa_Back", body, box(x - 3.30, x + 3.30, -0.82, 0.0, 0.52, 3.46, e=0.18, top=0.20))
    for s in (-1, 1):
        a, b = sorted((x + s * 3.12, x + s * 4.0))
        add("Sofa_Arm", body, box(a, b, -3.40, -0.02, 0.50, 2.56, e=0.22, top=0.24))
    for s in (-1, 1):
        cx = x + s * 1.58
        c.soft("Sofa_Seat", body_l, soft.cushion(UP, kit.rrect(cx, -2.02, 3.08, 2.62, 0.30, 3), 1.24, 1.82, back=0.08, front=0.17, bulge=0.045, n=16, levels=1))
        c.soft("Sofa_Pad", body_l, soft.cushion(FA, kit.rrect(cx, 2.66, 3.06, 1.66, 0.34, 3), 0.76, 1.30, back=0.08, front=0.18, bulge=0.055, n=16, levels=1))
    # two cushions thrown into the corners: a striped yellow square, a dotted white round
    f = tilted((x - 2.42, -1.42, 2.38), (0.42, -0.80, 0.42))
    c.soft("Sofa_ThrowA", tn(YELLOW, 1.6, 3.2, 0.45, 0.85), soft.cushion(f, kit.rrect(0, 0, 1.50, 1.50, 0.22, 3), -0.19, 0.19, back=0.11, front=0.11, bulge=0.07, n=16, levels=1))
    # a sage blanket folded over the right arm
    add("Sofa_Blanket", tn(SAGE, 1.2, 2.7, 0.45, 0.82), box(x + 3.065, x + 4.055, -3.05, -1.95, 1.22, 2.615, e=0.0, top=0.27))
    g = tilted((x + 2.50, -1.40, 2.34), (-0.40, -0.82, 0.40))
    c.soft("Sofa_ThrowB", tn(CREAM, 1.6, 3.2, 0.5, 0.9), soft.cushion(g, kit.ngon(0, 0, 0.80, 16), -0.18, 0.18, back=0.11, front=0.11, bulge=0.07, n=16, levels=1))


# --------------------------------------------------------------------------- the filming table
def table(c):
    add, x = c.add, TX
    birch, birch_d = tn(BIRCH, 0, 1.5, 0.45, 0.80), tn(BIRCH, 0, 1.5, 0.28, 0.62)
    add("Tab_Top", tn(BIRCH, 0, 1.5, 0.34, 0.60), chamfer(prism(UP, kit.rrect(x, 0, 5.0, 3.0, 0.55, 4), 1.33, 1.50), width=0.035))
    add("Tab_Apron", tn(CREAM, 0, 1.5, 0.45, 0.85), prism(UP, kit.rrect(x, 0, 4.36, 2.36, 0.30, 3), 1.10, 1.35))
    for sx in (-1, 1):
        for sy in (-1, 1):
            head, foot = (x + sx * 1.92, sy * 0.94, 1.14), (x + sx * 2.28, sy * 1.28, 0.0)
            add("Tab_Legs", birch_d, v1.rod(head, tuple(foot[i] + (head[i] - foot[i]) * 0.07 for i in range(3)), 0.115, sides=10))
            tip = tuple(foot[i] + (head[i] - foot[i]) * 0.24 for i in range(3))
            add("Tab_Socks", tn(CREAM, 0, 0.4, 0.5, 0.9), v1.rod(tip, (foot[0], foot[1], -0.001), 0.132, sides=10))
    add("Tab_Shelf", birch_d, chamfer(prism(UP, kit.rrect(x, 0, 4.50, 2.50, 0.22, 3), 0.44, 0.55), width=0.025))
    mags = [(0.0, CORAL, 1.30, 0.96), (7.0, BLUE, 1.24, 0.92), (-6.0, YELLOW, 1.18, 0.88)]
    for k, (a, cell, w, d) in enumerate(mags):
        add(f"Tab_Mag{k}", tn(cell, 0.5, 0.8, 0.5, 0.85), prism(UP, turned(rect(0, 0, w, d), a, x - 1.05, -0.1), 0.54 + 0.055 * k, 0.60 + 0.055 * k))
    add("Tab_Box", tn(SAGE, 0.5, 1.1, 0.45, 0.8), box(x + 0.55, x + 1.55, -0.52, 0.48, 0.54, 1.02, e=0.06, top=0.04))
    add("Tab_BoxLid", tn(CREAM, 0.9, 1.2, 0.5, 0.9), box(x + 0.50, x + 1.60, -0.57, 0.53, 0.96, 1.08, e=0.07, top=0.03))


# --------------------------------------------------------------------------- the ring light
RING_Z = 5.95


def ringlight(c):
    add, x = c.add, RX
    tripod(c, "Ring_", x, 0.0, 1.75, 1.5, 4.86)
    shell = tn(CREAM, 4.6, 7.2, 0.45, 0.85)
    dark = tn(H.GRAPHITE, 4.6, 7.2, 0.3, 0.75)
    add("Ring_Head", dark, lathe(UP, x, 0, [(0.12, 4.62), (0.17, 4.66), (0.17, 4.80), (0.12, 4.86)], sides=10), box(x - 0.24, x + 0.24, -0.15, 0.145, 4.72, 4.90, e=0.04))
    add("Ring_Shell", shell, ring(FA, kit.ngon(x, RING_Z, 1.22, 28), kit.ngon(x, RING_Z, 0.80, 28), -0.13, 0.10))
    add("LitRingFace", kit.flat(WARM, 0.55), ring(FA, kit.ngon(x, RING_Z, 1.15, 28), kit.ngon(x, RING_Z, 0.87, 28), 0.06, 0.135))
    add("NeonA_Tube", kit.flat(WARM, 0.9), ring(FA, kit.ngon(x, RING_Z, 1.07, 28), kit.ngon(x, RING_Z, 0.95, 28), 0.11, 0.165))
    add("Ring_Dial", tn(CORAL, 4.7, 5.0, 0.5, 0.85), lathe(FA, x, 4.81, [(0.075, 0.10), (0.075, 0.20), (0.055, 0.215), (0.0, 0.215)], sides=10))
    # the phone clamp in the middle, on a bent arm from the bottom of the ring
    add("Ring_Arm", dark, v1.rod((x, 0.0, RING_Z - 0.84), (x, -0.02, RING_Z - 0.26), 0.045, sides=8))
    add("Ring_Clamp", dark, box(x - 0.36, x + 0.36, -0.10, 0.06, RING_Z - 0.30, RING_Z - 0.18, e=0.03),
        box(x - 0.42, x - 0.31, -0.13, 0.07, RING_Z - 0.33, RING_Z + 0.10, e=0.03), box(x + 0.31, x + 0.42, -0.13, 0.07, RING_Z - 0.33, RING_Z + 0.10, e=0.03))


# --------------------------------------------------------------------------- the softbox
TILT = math.radians(12)
SOFT_F = tilted((QX, -1.12, 6.90), (0.0, -math.cos(TILT), -math.sin(TILT)))


def softbox(c):
    add, x, f = c.add, QX, SOFT_F
    tripod(c, "Soft_", x, 0.0, 1.95, 1.7, 6.42)
    dark = tn(H.GRAPHITE, 5.8, 8.0, 0.3, 0.75)
    cloth = tn(H.BLACK, 5.4, 8.1, 0.40, 0.85)
    add("Soft_Knuckle", dark, box(x - 0.17, x + 0.17, -0.17, 0.17, 6.26, 6.80, e=0.05))
    add("Soft_Knob", tn(CORAL, 6.2, 6.8, 0.5, 0.85), lathe(FX, 0.0, 6.48, [(0.15, x + 0.14), (0.15, x + 0.30), (0.11, x + 0.34), (0.0, x + 0.34)], sides=12))
    add("Soft_Lamp", dark, lathe(f, 0, 0, [(0.30, -1.62), (0.42, -1.54), (0.42, -0.86)], sides=14))
    add("Soft_Box", cloth, kit.loft(f, [(kit.rrect(0, 0, 0.96, 0.82, 0.14, 3), -0.94), (kit.rrect(0, 0, 3.02, 2.32, 0.20, 3), 0.44)]))
    add("Soft_Rim", tn(CREAM, 5.6, 8.1, 0.5, 0.9), ring(f, kit.rrect(0, 0, 3.10, 2.40, 0.22, 3), kit.rrect(0, 0, 2.74, 2.04, 0.14, 3), 0.36, 0.62))
    add("LitSoftFace", kit.flat(WARM, 0.62), prism(f, kit.rrect(0, 0, 2.80, 2.10, 0.15, 3), 0.40, 0.55))


# --------------------------------------------------------------------------- the product display
def display(c):
    add, x = c.add, DX
    white = tn(CREAM, 0, 2.7, 0.42, 0.86)
    add("Disp_Plinth", white, lathe(UP, x, 0, [(1.02, 0.0), (1.02, 0.14), (0.95, 0.20), (0.95, 2.34), (1.0, 2.40), (1.0, 2.56), (0.0, 2.56)], sides=28))
    add("Turn_Top", tn(BIRCH, 2.4, 2.8, 0.5, 0.9), lathe(UP, x, 0, [(0.76, 2.50), (0.76, 2.64), (0.72, TURN_Z), (0.0, TURN_Z)], sides=28))
    add("Turn_Rim", tn(CORAL, 2.4, 2.8, 0.5, 0.85), lathe(UP, x, 0, [(0.79, 2.53), (0.79, 2.60)], sides=28))
    arc_o = [(x + 0.90 * math.cos(a), 0.90 * math.sin(a)) for a in np.linspace(math.radians(12), math.radians(168), 15)]
    arc_i = [(x + 0.84 * math.cos(a), 0.84 * math.sin(a)) for a in np.linspace(math.radians(168), math.radians(12), 15)]
    add("Disp_Cove", tn(YELLOW, 2.5, 4.3, 0.50, 0.88), prism(UP, arc_o + arc_i, 2.50, 4.30))


# --------------------------------------------------------------------------- the parcels
BOXES = {"A": (PX - 0.28, 0.05, 8.0, 2.30, 1.70, 0.0, 1.36),          # centre x, y, turn, width, depth, z0, z1
         "B": (PX - 0.10, 0.0, -13.0, 1.52, 1.16, 1.35, 2.22),
         "C": (PX - 0.32, -0.04, 21.0, 0.94, 0.70, 2.21, 2.75)}


def parcels(c):
    add = c.add
    cells = {"A": KRAFT, "B": CREAM, "C": YELLOW}
    for k, (cx, cy, a, w, d, z0, z1) in BOXES.items():
        add("Parc_" + k, tn(cells[k], z0, z1, 0.45, 0.82), chamfer(prism(UP, turned(rect(0, 0, w, d), a, cx, cy), z0, z1), width=0.025))
    add("Parc_Tube", tn(KRAFT, 0, 0.5, 0.4, 0.8), v1.rod((PX + 1.07, -1.0, 0.24), (PX + 1.07, 1.0, 0.24), 0.24, sides=14))
    add("Parc_Caps", tn(CREAM, 0, 0.5, 0.5, 0.9), v1.rod((PX + 1.07, -1.08, 0.24), (PX + 1.07, -0.94, 0.24), 0.262, sides=14),
        v1.rod((PX + 1.07, 0.94, 0.24), (PX + 1.07, 1.08, 0.24), 0.262, sides=14))


def make():
    c = H.Asset(MOD)
    microphone(c)
    backdrop(c)
    sofa(c)
    table(c)
    ringlight(c)
    softbox(c)
    display(c)
    parcels(c)
    return c.done()


# --------------------------------------------------------------------------- paint
INK = np.array([0.30, 0.20, 0.13])


def local(P, cx, cy, a):
    """Plan coordinates in a box turned by `a` degrees about (cx, cy)."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    dx, dy = P[:, 0] - cx, P[:, 1] - cy
    return dx * c + dy * s, -dx * s + dy * c


def put(p, mask, sel, colour, amount=1.0):
    """Mix `colour` into the texels of `mask` picked by `sel` (an array over the mask's texels)."""
    col = p.colour[mask]
    t = np.asarray(sel, dtype=float)[:, None] * amount
    p.colour[mask] = np.clip(col * (1 - t) + np.array(colour) * t, 0, 1)


def parcel(p, key, tape, label=True, arrows=False, sticker=None):
    cx, cy, a, w, d, z0, z1 = BOXES[key]
    m = H.part(p, "Parc_" + key)
    if not m.any():
        return
    P, N = p.P[m], p.N[m]
    u, v = local(P, cx, cy, a)
    nu, nv = local(N + np.array([cx, cy, 0.0]), cx, cy, a)
    top = N[:, 2] > 0.7
    ends = np.abs(nu) > 0.7
    front = nv < -0.7
    # the flaps' joint and the tape along it, running over the ends
    strip = (np.abs(v) < 0.13) & (top | (ends & (P[:, 2] > z1 - 0.36)))
    put(p, m, strip, tape, 0.86)
    put(p, m, strip & (np.abs(np.abs(v) - 0.13) < 0.016), tape * 0.8, 0.6)
    if label:                                                        # an address label on the front: lines of writing and a bar code, no words
        lu, lz, lw, lh = -w * 0.14, z0 + (z1 - z0) * 0.56, min(0.84, w * 0.44), min(0.50, (z1 - z0) * 0.56)
        inside = front & (np.abs(u - lu) < lw / 2) & (np.abs(P[:, 2] - lz) < lh / 2)
        put(p, m, inside, (0.97, 0.96, 0.92))
        ru, rz = (u - lu) / lw + 0.5, (P[:, 2] - lz) / lh + 0.5
        lines = inside & (ru > 0.08) & (ru < 0.62) & (rz > 0.5) & (np.modf(rz * 6.2)[0] < 0.42)
        put(p, m, lines, (0.26, 0.27, 0.32), 0.8)
        bars = inside & (ru > 0.08) & (ru < 0.92) & (rz > 0.10) & (rz < 0.40) & (np.modf(ru * 17.0 + 0.5 * np.sin(ru * 61.0))[0] < 0.5)
        put(p, m, bars, (0.14, 0.14, 0.17), 0.9)
        put(p, m, inside & (np.hypot((ru - 0.80) * lw, (rz - 0.72) * lh) < 0.075), np.array([0.90, 0.36, 0.30]))
    if arrows:                                                       # two "this way up" arrows printed on the end
        e = ends & (nu > 0)
        zc = z0 + (z1 - z0) * 0.5
        for vc in (-0.34, -0.02):
            dv, dz = v - vc, P[:, 2] - zc
            head = (dz > 0.0) & (dz < 0.22) & (np.abs(dv) < (0.22 - dz) * 0.62)
            stem = (dz > -0.26) & (dz <= 0.0) & (np.abs(dv) < 0.045)
            put(p, m, e & (head | stem), INK, 0.78)
        put(p, m, e & (np.abs(P[:, 2] - (zc - 0.34)) < 0.022) & (v > -0.50) & (v < 0.14), INK, 0.78)
    if sticker is not None:                                          # a round sticker on the front
        su, sz, col = sticker
        put(p, m, front & (np.hypot(u - su, P[:, 2] - sz) < 0.17), col)
        put(p, m, front & (np.hypot(u - su, P[:, 2] - sz) < 0.075), (0.99, 0.97, 0.92))


def paint(p, c):
    part = lambda *names: H.part(p, *names)                           # noqa: E731
    X, Y, Z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    # ---- the backdrop: clean paper, a touch lighter where the sweep catches the light
    paper = part("Back_Paper")
    if paper.any():
        P = p.P[paper]
        lift = jp.smooth(3.2, 0.0, P[:, 2]) * jp.smooth(-9.0, -2.0, P[:, 1]) * 0.10
        p.colour[paper] = np.clip(p.colour[paper] * (1.0 + lift[:, None]), 0, 1)
    bag = part("Back_Bag")
    jp.seam(p, bag, Y, -1.37, width=0.02, depth=0.4)
    jp.seam(p, bag, Y, -0.47, width=0.02, depth=0.4)
    # ---- the sofa: woven coral, a striped cushion and a dotted one
    cloth = part("Sofa_Base", "Sofa_Back", "Sofa_Arm", "Sofa_Seat", "Sofa_Pad")
    soft.weave(p, cloth, seed=5)
    p.vary(cloth, 0.03, 1.2, seed=8)
    a = part("Sofa_ThrowA")
    if a.any():
        P = p.P[a]
        s = (P[:, 0] - P[:, 2] * 0.45) / 0.34
        put(p, a, np.modf(s - np.floor(s / 1.0) * 0.0 + 100.0)[0] < 0.34, (0.99, 0.97, 0.90), 0.92)
    b = part("Sofa_ThrowB")
    if b.any():
        P = p.P[b]
        gx, gz = (P[:, 0] + P[:, 1] * 0.5) / 0.36, (P[:, 2] - P[:, 1] * 0.4) / 0.36
        gx = gx + 0.5 * (np.floor(gz) % 2)
        put(p, b, np.hypot(np.modf(gx + 100)[0] - 0.5, np.modf(gz + 100)[0] - 0.5) < 0.23, (0.93, 0.40, 0.33), 0.95)
    bl = part("Sofa_Blanket")
    if bl.any():
        P = p.P[bl]
        put(p, bl, np.abs(np.modf((P[:, 1] + 10) / 0.36)[0] - 0.5) < 0.11, (0.97, 0.95, 0.88), 0.9)
        put(p, bl, (P[:, 2] < 1.34) & (np.modf((P[:, 1] + 10) / 0.06)[0] < 0.45), (0.97, 0.95, 0.88), 0.9)          # a fringe along the hem
    H.wood(p, part("Sofa_Legs"), axis=2, seed=2, lines=1.6, strength=0.3)
    # ---- the table: birch boards, magazines with covers of blocks, a storage box
    H.wood(p, part("Tab_Top", "Tab_Shelf"), axis=0, seed=4, lines=1.5, strength=0.34)
    H.wood(p, part("Tab_Legs"), axis=2, seed=6, lines=1.5, strength=0.3)
    top = part("Tab_Top") & p.facing((0, 0, 1), 0.8)
    for yb in (-0.75, 0.0, 0.75):
        jp.seam(p, top, Y, yb, width=0.016, depth=0.28)
    for k, (ang, block) in enumerate(((0.0, (0.99, 0.95, 0.86)), (7.0, (1.0, 0.84, 0.36)), (-6.0, (0.20, 0.42, 0.86)))):
        m = part(f"Tab_Mag{k}")
        if m.any():
            u, v = local(p.P[m], TX - 1.05, -0.1, ang)
            up = p.N[m][:, 2] > 0.7
            put(p, m, up & (v > 0.12) & (np.abs(u) < 0.48) & (v < 0.34), block)                    # a title block, no letters
            put(p, m, up & (np.hypot(u + 0.12, v + 0.10) < 0.21), block)
            put(p, m, up & (np.abs(u - 0.33) < 0.11) & (np.abs(v + 0.16) < 0.13), np.array(block) * 0.8)
            put(p, m, ~up, (0.96, 0.95, 0.92), 0.75)                                               # the pages' edges
    lid = part("Tab_BoxLid")
    put(p, lid, (p.N[lid][:, 1] < -0.7) & (np.abs(p.P[lid][:, 0] - (TX + 1.05)) < 0.16) & (np.abs(p.P[lid][:, 2] - 1.02) < 0.028), (0.80, 0.56, 0.30))
    # ---- the lights: black cloth with seams to the corners, warm faces
    box_ = part("Soft_Box")
    if box_.any():
        q = p.P[box_] - np.array(SOFT_F.o)
        u, v = q @ np.array(SOFT_F.r), q @ np.array(SOFT_F.u)
        diag = np.abs(np.abs(u) * (2.32 / 3.02) - np.abs(v))
        put(p, box_, diag < 0.035, (0.62, 0.62, 0.66), 0.55)
    for name, f_o, f_r, f_u, w, h in (("LitSoftFace", np.array(SOFT_F.o), np.array(SOFT_F.r), np.array(SOFT_F.u), 2.8, 2.1),):
        m = part(name)
        if m.any():
            q = p.P[m] - f_o
            u, v = q @ f_r, q @ f_u
            r = np.hypot(u / (w / 2), v / (h / 2))
            col = jp.mix(np.array([1.0, 0.99, 0.94]), np.array([0.99, 0.90, 0.72]), np.clip(r, 0, 1)[:, None] ** 2.2)
            inner = (np.abs(u) < w * 0.27) & (np.abs(v) < h * 0.27)                                # the inner baffle shows as a brighter square
            p.colour[m] = np.clip(col + 0.03 * inner[:, None], 0, 1)
    face = part("LitRingFace")
    if face.any():
        P = p.P[face]
        r = np.hypot(P[:, 0] - RX, P[:, 2] - RING_Z)
        t = np.clip(np.abs(r - 1.01) / 0.14, 0, 1)
        p.colour[face] = jp.mix(np.array([1.0, 0.99, 0.95]), np.array([0.99, 0.91, 0.74]), t[:, None] ** 1.5)
    # ---- the plinth: a coral band, a yellow line; the turntable's mark; the cove fades up
    pl = part("Disp_Plinth")
    put(p, pl, (np.abs(p.P[pl][:, 2] - 1.98) < 0.11), (0.93, 0.42, 0.34))
    put(p, pl, (np.abs(p.P[pl][:, 2] - 1.76) < 0.035), (0.99, 0.80, 0.30))
    tt = part("Turn_Top")
    if tt.any():
        P = p.P[tt]
        r = np.hypot(P[:, 0] - DX, P[:, 1])
        up = p.N[tt][:, 2] > 0.7
        put(p, tt, up & (np.abs(r - 0.60) < 0.012), INK, 0.45)
        put(p, tt, up & (np.hypot(P[:, 0] - DX, P[:, 1] + 0.60) < 0.05), (0.93, 0.42, 0.34))
    H.wood(p, tt, axis=0, seed=9, lines=1.6, strength=0.25)
    # ---- the parcels
    parcel(p, "A", np.array([0.86, 0.74, 0.54]), arrows=True, sticker=(0.72, 0.42, np.array([0.93, 0.40, 0.33])))
    parcel(p, "B", np.array([0.93, 0.42, 0.34]), sticker=(0.50, 1.62, np.array([0.45, 0.62, 0.47])))
    parcel(p, "C", np.array([0.98, 0.97, 0.93]), label=False)
    tube = part("Parc_Tube")
    put(p, tube, np.abs(np.modf((p.P[tube][:, 1] + np.arctan2(p.P[tube][:, 2] - 0.24, p.P[tube][:, 0] - PX - 1.07) * 0.11 + 10) / 0.7)[0] - 0.5) < 0.03, INK, 0.3)
    p.vary(part("Parc_A", "Parc_Tube"), 0.03, 0.8, seed=4)
    # ---- the microphone: a ribbed grille
    g = part("MicGrille")
    if g.any():
        P = p.P[g]
        ang = np.arctan2(P[:, 1], P[:, 0] - MX)
        mesh = (np.modf(P[:, 2] / 0.045)[0] < 0.4) | ((np.modf((ang / (2 * np.pi)) * 34 + 10)[0] < 0.35) & (P[:, 2] < 1.63))
        put(p, g, mesh, (0.22, 0.23, 0.27), 0.6)
    H.jobs(p, c, "colour")
    lit = H.lit(p)
    keep = p.colour[lit].copy()
    H.shade(p, occlusion=0.75, light=0.22, edge=0.10)
    p.colour[lit] = keep
    H.jobs(p, c, "lit")
    if part("LitSoftFace").any():
        p.spill(part("LitSoftFace"), (1.0, 0.92, 0.72), radius=0.5, amount=0.35, onto=part("Soft_Rim"))
    if part("LitRingFace").any():
        p.spill(part("LitRingFace"), (1.0, 0.92, 0.72), radius=0.4, amount=0.35, onto=part("Ring_Shell", "Ring_Clamp"))


# for judging each module alone: {label: (source parts, finished meshes)}
LOOKS = {"mic": (["Mic*", "LitMic*"], [""]), "backdrop": (["Back_*"], ["Backdrop"]), "sofa": (["Sofa_*"], ["Sofa"]), "table": (["Tab_*"], ["Table"]),
         "ring": (["Ring_*", "LitRing*", "NeonA*"], ["RingLight", "NeonGlowA"]), "softbox": (["Soft_*", "LitSoft*"], ["Softbox"]),
         "display": (["Disp_*", "Turn_*"], ["Display", "Turntable"]), "parcels": (["Parc_*"], ["Parcels"])}
