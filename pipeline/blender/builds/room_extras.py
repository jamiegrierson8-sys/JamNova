"""Room extras: what fills the empty floor of the vlogging room, the kitchen and the recording room.
One SET of painted modules sharing a texture, in the family of the vlogging room's coral sofa and
birch table (`room_vlog_floor`): coral, cream, teal, birch, sage and mustard.

Modules (each its own mesh and Model; `place` is its origin, in this file's coordinates):

    VlogRug      VRug_*   a kilim-style rug 16 x 10 (fringes on the short ends), 0.12 thick
    Armchair     Arm_*    a rounded coral tub chair 4.3 wide, 3.5 deep, 3.4 high, with a teal cushion
    SideTable    Side_*   a round birch table 2.2 across, top at 2.4, with a lit lamp, a mug, magazines
    FloorLamp    Lamp_*   an arched floor lamp 6.9 high, its shade painted lit
    DiningTable  Din_*    a kitchen table 7 x 4, top at 3.0, with a fruit bowl
    DiningChair  Chr_*    one chair to match, seat at 1.9, facing -y
    KitchenRug   KRug_*   a round rug 11 across, 0.12 thick
    Cabinet      Cab_*    a storage unit 7.2 x 1.7 x 6.5: doors below, six open cubbies above (back to +y)
    Awards       Awd_*    a wall shelf 5 wide with three invented awards and a milestone card (back on y = 0)
    (main mesh)           a teal pouf, 2.3 across, 1.35 high

-Y is the front; z up; studs. Every module is centred on its place point on the floor, except the
awards shelf, whose place point is the middle of its back on the wall.
"""
import math
import sys

import bmesh
import numpy as np
from mathutils import Vector

import props_v1 as H
from props_v1 import FA, FX, UP, Frame, box, chamfer, jp, kit, lathe, prism, rect, soft, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "furnishings", "room-extras-v1", "ROOME", 7.0
TEXTURE = 2048                                                    # at 1024 the rugs' tops came to 33 texels a stud and the rest to 16
CORAL, CREAM, TEAL, BIRCH, SAGE, MUSTARD, METAL, WARM, FOREST, TERRA, HONEY, GEM, SILVER, GOLDEN, BLUE = (H.X[i] for i in range(15))

MX, RX, AX, TX, LX, DX, CX, KX, BX, WX = 0.0, 14.0, 30.0, 43.0, 56.0, 70.0, 84.0, 98.0, 114.0, 128.0      # where each is drawn along x
AWZ = 4.6                                                         # the awards shelf is drawn at wall height: the middle of its back
MOVING = {"VlogRug": dict(parts=["VRug_*"], place=(RX, 0.0, 0.0)),
          "Armchair": dict(parts=["Arm_*"], place=(AX, 0.0, 0.0)),
          "SideTable": dict(parts=["Side_*", "LitSide*"], place=(TX, 0.0, 0.0)),
          "FloorLamp": dict(parts=["Lamp_*", "LitLamp*"], place=(LX, 0.0, 0.0)),
          "DiningTable": dict(parts=["Din_*"], place=(DX, 0.0, 0.0)),
          "DiningChair": dict(parts=["Chr_*"], place=(CX, 0.0, 0.0)),
          "KitchenRug": dict(parts=["KRug_*"], place=(KX, 0.0, 0.0)),
          "Cabinet": dict(parts=["Cab_*"], place=(BX, 0.0, 0.0)),
          "Awards": dict(parts=["Awd_*"], place=(WX, 0.0, AWZ))}
ATTACH = {"ArmSeat": dict(at=(AX, -0.35, 1.86), yaw=0.0, note="the armchair's seat: the sitter's hips, looking to -Y"),
          "ChairSeat": dict(at=(CX, 0.0, 1.92), yaw=0.0, note="the dining chair's seat, looking to -Y"),
          "DiningTop": dict(at=(DX, 0.0, 3.0), yaw=0.0, note="middle of the dining table's top (7 x 4); the fruit bowl stands here"),
          "SideTop": dict(at=(TX, 0.0, 2.4), yaw=0.0, note="middle of the side table's top")}
WEIGHTS = {"VRug_Top": 1.4, "VRug_Under": 0.12, "VRug_Fringe": 0.5, "KRug_Top": 1.4, "KRug_Under": 0.12, "Din_Top": 1.5, "Din_Slab": 0.4,
           "Arm_Throw": 1.2, "Arm_*": 0.85, "Side_Top": 1.1, "Side_Mag*": 1.3, "Side_*": 0.9, "LitSide*": 0.7, "Lamp_*": 0.7, "LitLamp*": 0.7,
           "Din_*": 0.8, "Chr_*": 0.8, "Cab_Game*": 1.5, "Cab_Flat*": 1.4, "Cab_Door": 1.0, "Cab_Body": 0.6, "Cab_Back": 0.55, "Cab_Board": 0.6,
           "Cab_Side": 0.6, "Cab_*": 1.0, "Awd_Card": 3.0, "Awd_Silver": 1.6, "Awd_Gold": 1.6, "Awd_Gem": 1.6, "Awd_*": 1.0, "Pouf*": 1.2}
INFO = dict(name="Room extras", category="room furnishings",
            modules="VlogRug: 16.0 x 10.0 with its fringes, 0.12 thick, centred on its origin; under the sofa and table of the vlogging room. "
                    "Armchair: 4.3 wide, 3.5 deep, 3.4 high, centred, faces -Y, seat at 1.86. "
                    "SideTable: 2.2 across, top at 2.4, lamp to 3.84, centred; beside the armchair. "
                    "FloorLamp: 4.2 x 1.7, 6.9 high, centred between its base (at -1.25 in x) and its shade (at +1.3). "
                    "DiningTable: 7.0 x 4.0, top at 3.0, centred. DiningChair: 2.0 x 1.95, seat 1.9, back to 4.15, centred, faces -Y; four copies round the table. "
                    "KitchenRug: 11.0 across, 0.12 thick, centred. "
                    "Cabinet: 7.2 wide, 1.7 deep (knobs 0.1 more), 6.5 high, centred, its back at y = +0.85 against a wall. "
                    "Awards: 5.0 wide, 0.72 deep, 2.2 high; its back is the plane y = 0 and its origin the middle of that back (the shelf's top is 0.4 below it). "
                    "Main (the pouf): 2.3 across, 1.35 high.",
            notes="A set: every module is its own mesh sharing one texture. The lamp shades are painted lit (no Neon parts).")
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
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in outline]


def arc(cx, cy, r, a0, a1, n):
    return [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)]


def ball(x, y, z, r, sides=10, steps=5):
    prof = [(0.0 if k in (0, steps) else r * math.sin(math.pi * k / steps), z - r * math.cos(math.pi * k / steps)) for k in range(steps + 1)]
    return lathe(UP, x, y, prof, sides=sides)


def leg(x, y, h=0.56):
    return lathe(UP, x, y, [(0.10, 0.0), (0.12, 0.05), (0.19, h)], sides=10)


# --------------------------------------------------------------------------- the pouf (the main mesh)
def pouf(c):
    c.add("PoufBody", tn(TEAL, 0, 1.4, 0.08, 0.40),
          lathe(UP, MX, 0, [(0.86, 0.0), (1.06, 0.14), (1.15, 0.48), (1.15, 0.86), (1.05, 1.20), (0.84, 1.33), (0.0, 1.36)], sides=20))
    c.add("PoufBand", tn(CREAM, 0.5, 0.9, 0.55, 0.9), lathe(UP, MX, 0, [(1.165, 0.60), (1.175, 0.67), (1.165, 0.74)], sides=20))
    c.add("PoufButton", tn(CORAL, 1.3, 1.45, 0.5, 0.85), lathe(UP, MX, 0, [(0.17, 1.34), (0.17, 1.38), (0.10, 1.42), (0.0, 1.42)], sides=12))


# --------------------------------------------------------------------------- the vlogging room's rug
RUG_HX, RUG_HY = 7.6, 5.0


def vlog_rug(c):
    add, x = c.add, RX
    add("VRug_Top", kit.flat(CREAM, 0.85), prism(UP, kit.rrect(x, 0, 2 * RUG_HX, 2 * RUG_HY, 0.25, 3), 0.05, 0.12))
    add("VRug_Under", kit.flat(CORAL, 0.3), prism(UP, kit.rrect(x, 0, 2 * RUG_HX - 0.04, 2 * RUG_HY - 0.04, 0.24, 3), 0.0, 0.06))
    for s in (-1, 1):
        for k in range(23):
            y = -4.4 + 0.4 * k
            a, b = x + s * (RUG_HX - 0.05), x + s * (RUG_HX + 0.40)
            add("VRug_Fringe", kit.flat(CREAM, 0.7), prism(UP, soft.ccw([(a, y - 0.15), (b, y - 0.10), (b, y + 0.10), (a, y + 0.15)]), 0.008, 0.066))


# --------------------------------------------------------------------------- the armchair
def shell(x):
    """The tub: one upholstered wall swept round the seat, low at the arms, rising to the back."""
    st = [(1.8, y, 0.0, 1.0) for y in np.linspace(-1.80, 0.35, 5)]
    for a in np.linspace(0, 90, 6)[1:]:
        ra = math.radians(a)
        st.append((0.75 + 1.05 * math.cos(ra), 0.35 + 1.05 * math.sin(ra), -math.sin(ra), math.cos(ra)))
    st.append((0.0, 1.40, -1.0, 0.0))
    for a in np.linspace(90, 180, 6):
        ra = math.radians(a)
        st.append((-0.75 + 1.05 * math.cos(ra), 0.35 + 1.05 * math.sin(ra), -math.sin(ra), math.cos(ra)))
    st += [(-1.8, y, 0.0, -1.0) for y in np.linspace(0.35, -1.80, 5)[1:]]
    a, zb, rings = 0.41, 0.50, []
    for px, py, tx, ty in st:
        zt = 2.60 + 0.92 * float(jp.smooth(-0.4, 1.2, py))
        ex, ey = -ty, tx                                             # towards the seat
        sec = [(-a + 0.12, zb), (a - 0.12, zb), (a, zb + 0.16), (a, zt - 0.30), (a - 0.22, zt), (-a + 0.22, zt), (-a, zt - 0.30), (-a, zb + 0.16)]
        rings.append([(x + px + u * ex, py + u * ey, v) for u, v in sec])
    s = soft.js.Surface.loft(rings, caps=True)
    bmesh.ops.triangulate(s.bm, faces=[f for f in s.bm.faces if len(f.verts) > 4], quad_method="BEAUTY", ngon_method="BEAUTY")
    s.subdivide(1)
    return s


def armchair(c):
    add, x = c.add, AX
    body, body_d, body_l = tn(CORAL, 0, 3.6, 0.36, 0.64), tn(CORAL, 0, 3.6, 0.22, 0.50), tn(CORAL, 0, 3.6, 0.46, 0.76)
    for lx, ly in ((-1.5, -1.25), (1.5, -1.25), (-1.3, 1.0), (1.3, 1.0)):
        add("Arm_Legs", tn(BIRCH, 0, 0.6, 0.35, 0.8), leg(x + lx, ly))
    base = [(x + 2.06, -1.56)] + arc(x + 0.75, 0.35, 1.31, 0, 90, 6) + arc(x - 0.75, 0.35, 1.31, 90, 180, 6) + [(x - 2.06, -1.56)]
    add("Arm_Base", body_d, chamfer(prism(UP, base, 0.46, 1.30), width=0.06))
    c.soft("Arm_Shell", body, shell(x))
    c.soft("Arm_Seat", body_l, soft.cushion(UP, kit.rrect(x, -0.30, 2.84, 2.66, 0.30, 3), 1.24, 1.82, back=0.08, front=0.17, bulge=0.045, n=14, levels=1))
    c.soft("Arm_Pad", body_l, soft.cushion(FA, kit.rrect(x, 2.48, 2.50, 1.50, 0.42, 3), -1.10, -0.60, back=0.08, front=0.18, bulge=0.055, n=14, levels=1))
    f = tilted((x + 0.50, 0.30, 2.40), (-0.22, -0.84, 0.46))
    c.soft("Arm_Throw", tn(TEAL, 1.6, 3.2, 0.45, 0.85), soft.cushion(f, kit.rrect(0, 0, 1.30, 1.30, 0.20, 3), -0.17, 0.17, back=0.10, front=0.10, bulge=0.07, n=12, levels=1))
    return f


THROW_F = tilted((AX + 0.50, 0.30, 2.40), (-0.22, -0.84, 0.46))


# --------------------------------------------------------------------------- the side table
LAMP_S = (TX - 0.36, 0.30)
MUG = (TX + 0.42, -0.46)
MAGS = [(18.0, CORAL, 0.78, 0.56), (-9.0, MUSTARD, 0.72, 0.52)]
MAG_C = (TX + 0.44, 0.34)


def sidetable(c):
    add, x = c.add, TX
    birch_d = tn(BIRCH, 0, 2.4, 0.28, 0.62)
    add("Side_Top", tn(BIRCH, 0, 2.4, 0.34, 0.60), lathe(UP, x, 0, [(1.05, 2.22), (1.10, 2.26), (1.10, 2.36), (1.06, 2.40), (0.0, 2.40)], sides=28))
    add("Side_Apron", tn(CREAM, 0, 2.4, 0.45, 0.85), lathe(UP, x, 0, [(0.80, 2.00), (0.80, 2.24)], sides=20))
    for k in range(3):
        a = math.radians(90 + 120 * k)
        ca, sa = math.cos(a), math.sin(a)
        head, foot = (x + 0.62 * ca, 0.62 * sa, 2.06), (x + 0.98 * ca, 0.98 * sa, 0.0)
        add("Side_Legs", birch_d, v1.rod(head, tuple(foot[i] + (head[i] - foot[i]) * 0.05 for i in range(3)), 0.10, sides=10))
        tip = tuple(foot[i] + (head[i] - foot[i]) * 0.18 for i in range(3))
        add("Side_Socks", tn(CREAM, 0, 0.4, 0.5, 0.9), v1.rod(tip, (foot[0], foot[1], -0.001), 0.116, sides=10))
    lx, ly = LAMP_S
    add("Side_LampBase", tn(TEAL, 2.4, 3.2, 0.40, 0.85), lathe(UP, lx, ly, [(0.25, 2.39), (0.31, 2.46), (0.34, 2.64), (0.22, 2.90), (0.10, 3.02), (0.07, 3.24)], sides=14))
    add("LitSideShade", kit.flat(WARM, 0.6), lathe(UP, lx, ly, [(0.58, 3.14), (0.40, 3.84), (0.0, 3.84)], sides=16))
    mx, my = MUG
    add("Side_Mug", tn(CORAL, 2.4, 2.8, 0.5, 0.85), lathe(UP, mx, my, [(0.15, 2.39), (0.17, 2.42), (0.17, 2.74), (0.0, 2.74)], sides=12))
    hp = [(mx + 0.15, my, 2.50), (mx + 0.30, my, 2.52), (mx + 0.30, my, 2.65), (mx + 0.15, my, 2.67)]
    for a, b in zip(hp, hp[1:]):
        add("Side_Mug", tn(CORAL, 2.4, 2.8, 0.5, 0.85), v1.rod(a, b, 0.032, sides=6))
    for k, (a, cell, w, d) in enumerate(MAGS):
        add(f"Side_Mag{k}", tn(cell, 2.4, 2.6, 0.5, 0.85), prism(UP, turned(rect(0, 0, w, d), a, *MAG_C), 2.39 + 0.05 * k, 2.45 + 0.05 * k))


# --------------------------------------------------------------------------- the floor lamp
SHADE = (LX + 1.20, 0.0)


def floorlamp(c):
    add, x = c.add, LX
    met = tn(METAL, 0, 7, 0.34, 0.70)
    add("Lamp_Base", tn(CREAM, 0, 0.3, 0.45, 0.88), lathe(UP, x - 1.25, 0, [(0.85, 0.0), (0.85, 0.13), (0.78, 0.21), (0.0, 0.21)], sides=24))
    add("Lamp_Collar", tn(CORAL, 0.1, 0.7, 0.5, 0.8), lathe(UP, x - 1.25, 0, [(0.17, 0.19), (0.17, 0.48), (0.12, 0.56)], sides=12))
    cx0, cz0, r = x - 0.016, 5.55, 1.234
    path = [(Vector((x - 1.25, 0.15)), Vector((0.0, 1.0))), (Vector((x - 1.25, cz0)), Vector((0.0, 1.0)))]
    for a in np.linspace(180, 10, 13)[1:]:
        ra = math.radians(a)
        path.append((Vector((cx0 + r * math.cos(ra), cz0 + r * math.sin(ra))), Vector((math.sin(ra), -math.cos(ra)))))
    add("Lamp_Stem", met, kit.tube(path, 0.075, 0.0))
    sx, sy = SHADE
    add("Lamp_Cap", tn(CORAL, 5.5, 5.9, 0.5, 0.8), lathe(UP, sx, sy, [(0.17, 5.60), (0.17, 5.76), (0.11, 5.82), (0.0, 5.82)], sides=12))
    add("LitLampShade", kit.flat(WARM, 0.6), lathe(UP, sx, sy, [(0.95, 5.00), (0.86, 5.38), (0.56, 5.63), (0.14, 5.71), (0.0, 5.71)], sides=20))


# --------------------------------------------------------------------------- the dining table and chair
BOWL = (DX - 0.1, 0.05)
FRUIT = [(-0.30, -0.12, 3.50, 0.27, CORAL), (0.28, -0.20, 3.49, 0.26, MUSTARD), (0.04, 0.32, 3.50, 0.27, MUSTARD), (-0.02, -0.02, 3.86, 0.25, CORAL), (0.42, 0.22, 3.47, 0.22, FOREST)]


def dining(c):
    add, x = c.add, DX
    add("Din_Top", tn(HONEY, 0, 3, 0.42, 0.68), chamfer(prism(UP, kit.rrect(x, 0, 7.0, 4.0, 0.5, 4), 2.88, 3.0), width=0.03))
    add("Din_Slab", tn(HONEY, 0, 3, 0.25, 0.48), prism(UP, kit.rrect(x, 0, 6.92, 3.92, 0.47, 4), 2.80, 2.90))
    add("Din_Apron", tn(CREAM, 0, 3, 0.45, 0.85), prism(UP, kit.rrect(x, 0, 6.1, 3.1, 0.3, 3), 2.52, 2.82))
    for sx in (-1, 1):
        for sy in (-1, 1):
            head, foot = (x + sx * 2.80, sy * 1.30, 2.60), (x + sx * 2.98, sy * 1.46, 0.0)
            add("Din_Legs", tn(HONEY, 0, 3, 0.30, 0.60), v1.rod(head, tuple(foot[i] + (head[i] - foot[i]) * 0.05 for i in range(3)), 0.16, sides=10))
            tip = tuple(foot[i] + (head[i] - foot[i]) * 0.16 for i in range(3))
            add("Din_Socks", tn(CREAM, 0, 0.5, 0.5, 0.9), v1.rod(tip, (foot[0], foot[1], -0.001), 0.18, sides=10))
    bx, by = BOWL
    add("Din_Bowl", tn(CREAM, 3.0, 3.4, 0.5, 0.92), lathe(UP, bx, by, [(0.36, 2.99), (0.42, 3.02), (0.80, 3.30), (0.84, 3.37), (0.74, 3.37), (0.0, 3.26)], sides=20))
    for k, (fx, fy, fz, r, cell) in enumerate(FRUIT):
        add(f"Din_Fruit{k}", tn(cell, fz - r, fz + r, 0.45, 0.85), ball(bx + fx, by + fy, fz, r))


def chair(c):
    add, x = c.add, CX
    wood, wood_d = tn(HONEY, 0, 4.2, 0.40, 0.70), tn(HONEY, 0, 4.2, 0.26, 0.56)
    add("Chr_Seat", wood, chamfer(prism(UP, kit.rrect(x, 0, 2.0, 1.9, 0.32, 3), 1.60, 1.76), width=0.03))
    c.soft("Chr_Pad", tn(SAGE, 1.6, 2.0, 0.5, 0.82), soft.cushion(UP, kit.rrect(x, -0.02, 1.84, 1.72, 0.30, 3), 1.74, 1.90, back=0.04, front=0.09, bulge=0.035, n=12, levels=1))
    for s in (-1, 1):
        add("Chr_Legs", wood_d, v1.rod((x + s * 0.78, -0.72, 1.66), (x + s * 0.88, -0.86, 0.0), 0.095, sides=8))
        add("Chr_Legs", wood_d, v1.rod((x + s * 0.80, 0.76, 1.70), (x + s * 0.88, 0.90, 0.0), 0.095, sides=8))
        add("Chr_Posts", wood, v1.rod((x + s * 0.80, 0.76, 1.62), (x + s * 0.80, 0.76, 4.02), 0.085, sides=8))
    for r0, r1, half, z0, z1 in ((2.42, 2.27, 23.5, 3.22, 4.14), (2.38, 2.29, 21.0, 2.42, 2.66)):
        outline = arc(x, 0.98 - 2.40, r0, 90 - half, 90 + half, 9) + arc(x, 0.98 - 2.40, r1, 90 + half, 90 - half, 9)
        add("Chr_Back", wood, chamfer(prism(UP, outline, z0, z1), width=0.025))


# --------------------------------------------------------------------------- the kitchen's rug
def kitchen_rug(c):
    c.add("KRug_Top", kit.flat(CREAM, 0.85), prism(UP, kit.ngon(KX, 0, 5.5, 48), 0.05, 0.12))
    c.add("KRug_Under", kit.flat(SAGE, 0.3), prism(UP, kit.ngon(KX, 0, 5.48, 48), 0.0, 0.06))


# --------------------------------------------------------------------------- the cabinet
COLS = (-2.27, 0.0, 2.27)                                        # the cubbies' middles
DOORS = (-2.58, -0.86, 0.86, 2.58)
FLOOR1, FLOOR2 = 2.74, 4.56
GAMES = [(-0.80, 1.28, CORAL), (-0.53, 1.28, TEAL), (-0.26, 1.18, MUSTARD), (0.01, 1.28, BLUE), (0.28, 1.22, CREAM), (0.55, 1.10, FOREST)]
FLATS = [(6.0, BLUE, 1.30), (-8.0, CORAL, 1.24), (4.0, MUSTARD, 1.16)]


def cabinet(c):
    add, x = c.add, BX
    white, white_d = tn(CREAM, 0, 6.5, 0.50, 0.90), tn(CREAM, 0, 6.5, 0.30, 0.70)
    for lx in (-3.1, 0.0, 3.1):
        for ly in (-0.5, 0.5):
            add("Cab_Legs", tn(BIRCH, 0, 0.6, 0.35, 0.8), leg(x + lx, ly, 0.52))
    add("Cab_Body", white_d, box(x - 3.44, x + 3.44, -0.76, 0.826, 0.48, FLOOR1, e=0.0))
    for dx in DOORS:
        add("Cab_Door", tn(TEAL, 0.4, 2.8, 0.42, 0.72), box(x + dx - 0.83, x + dx + 0.83, -0.85, -0.74, 0.56, 2.66, e=0.04))
    for dx, s in ((DOORS[0], 1), (DOORS[1], -1), (DOORS[2], 1), (DOORS[3], -1)):
        add("Cab_Knob", tn(BIRCH, 1.8, 2.1, 0.5, 0.9), lathe(FA, x + dx + s * 0.62, 2.0, [(0.06, 0.84), (0.09, 0.89), (0.09, 0.93), (0.0, 0.95)], sides=10))
    for s in (-1, 1):
        a, b = sorted((x + s * 3.36, x + s * 3.50))
        add("Cab_Side", white, box(a, b, -0.82, 0.838, 0.50, 6.36, e=0.0))
        a, b = sorted((x + s * 1.06, x + s * 1.18))
        add("Cab_Board", white, box(a, b, -0.805, 0.72, 2.72, 6.38, e=0.0))
    add("Cab_Board", white, box(x - 3.38, x + 3.38, -0.79, 0.72, 4.44, FLOOR2, e=0.0))
    add("Cab_Back", tn(SAGE, 2.7, 6.4, 0.40, 0.66), box(x - 3.40, x + 3.40, 0.70, 0.814, 2.70, 6.37, e=0.0))
    add("Cab_Top", tn(BIRCH, 6.2, 6.6, 0.45, 0.72), box(x - 3.58, x + 3.58, -0.88, 0.85, 6.34, 6.50, e=0.04))
    # lower left: an invented console and its pad
    cx = x + COLS[0]
    add("Cab_Console", tn(CREAM, FLOOR1, 3.1, 0.6, 0.95), box(cx - 0.85, cx + 0.85, -0.60, 0.45, FLOOR1 - 0.01, 3.08, e=0.07))
    add("Cab_Pad", tn(CORAL, 3.0, 3.3, 0.5, 0.85), box(cx - 0.40, cx + 0.40, -0.42, -0.10, 3.07, 3.21, e=0.09),
        box(cx - 0.50, cx - 0.26, -0.56, -0.16, 3.072, 3.19, e=0.07), box(cx + 0.26, cx + 0.50, -0.56, -0.16, 3.072, 3.19, e=0.07))
    # lower middle: game boxes, spines out
    for k, (gx, h, cell) in enumerate(GAMES):
        add(f"Cab_Game{k}", tn(cell, FLOOR1, FLOOR1 + h, 0.42, 0.80), box(x + gx, x + gx + 0.22, -0.64, 0.36, FLOOR1 - 0.01, FLOOR1 + h, e=0.0))
    # lower right: a basket
    cx = x + COLS[2]
    add("Cab_Basket", tn(MUSTARD, FLOOR1, 3.9, 0.42, 0.80), box(cx - 0.86, cx + 0.86, -0.68, 0.50, FLOOR1 - 0.01, 3.84, e=0.12))
    # upper left: a plant
    cx, py = x + COLS[0], -0.12
    add("Cab_Pot", tn(TERRA, FLOOR2, 5.2, 0.45, 0.85), lathe(UP, cx, py, [(0.28, FLOOR2 - 0.01), (0.40, 5.02), (0.45, 5.04), (0.45, 5.13), (0.0, 5.13)], sides=14))
    for k in range(7):
        a = math.radians(20 + 51.4 * k)
        h = (1.05, 0.82, 0.96, 0.74, 1.0, 0.86, 0.92)[k]
        lean = 0.34 if k % 2 else 0.2
        f = tilted((cx + 0.16 * math.cos(a), py + 0.16 * math.sin(a), 5.06), (math.cos(a + 1.2), math.sin(a + 1.2), 0.0))
        tip = lean * h
        blade = [(-0.11, 0.0), (0.11, 0.0), (0.17 + tip * 0.45, h * 0.5), (tip, h), (-0.15 + tip * 0.45, h * 0.5)]
        add("Cab_Leaf", tn(FOREST, 5.0, 6.2, 0.35, 0.9), prism(f, blade, -0.02, 0.02))
    # upper middle: a headset on its stand
    cx, hy = x + COLS[1], -0.12
    dark = tn(H.GRAPHITE, FLOOR2, 6.1, 0.3, 0.8)
    add("Cab_Stand", dark, lathe(UP, cx, hy, [(0.42, FLOOR2 - 0.01), (0.42, 4.62), (0.36, 4.67), (0.0, 4.67)], sides=16), box(cx - 0.22, cx + 0.22, hy - 0.10, hy + 0.10, 5.92, 6.02, e=0.03))
    add("Cab_StandRod", tn(METAL, FLOOR2, 6.1, 0.4, 0.85), v1.rod((cx, hy, 4.64), (cx, hy, 5.95), 0.05, sides=8))
    band = [(cx + 0.56 * math.cos(math.radians(a)), hy, 5.45 + 0.56 * math.sin(math.radians(a))) for a in np.linspace(-8, 188, 9)]
    for a, b in zip(band, band[1:]):
        add("Cab_Band", tn(TEAL, 5.3, 6.1, 0.45, 0.85), v1.rod(a, b, 0.055, sides=6))
    for s in (-1, 1):
        a, b = sorted((cx + s * 0.44, cx + s * 0.66))
        add("Cab_Cups", tn(TEAL, 5.0, 5.7, 0.4, 0.8), lathe(FX, hy, 5.36, [(0.21, a), (0.28, a + 0.05), (0.28, b - 0.05), (0.21, b)], sides=14))
        a, b = sorted((cx + s * 0.36, cx + s * 0.46))
        add("Cab_Cushion", tn(CREAM, 5.0, 5.7, 0.5, 0.9), lathe(FX, hy, 5.36, [(0.24, a), (0.24, b)], sides=14))
    # upper right: games lying flat, and a little speaker
    cx = x + COLS[2]
    for k, (a, cell, w) in enumerate(FLATS):
        add(f"Cab_Flat{k}", tn(cell, FLOOR2, 5.3, 0.45, 0.82), prism(UP, turned(rect(0, 0, w, 0.96), a, cx - 0.32, -0.14), FLOOR2 - 0.01 + 0.22 * k, FLOOR2 + 0.225 + 0.22 * k))
    add("Cab_Speaker", tn(CORAL, FLOOR2, 5.4, 0.42, 0.8), box(cx + 0.50, cx + 1.00, -0.52, 0.0, FLOOR2 - 0.01, 5.32, e=0.07))


# --------------------------------------------------------------------------- the awards shelf
S = AWZ - 0.40                                                   # the shelf's top
AWARDS = (WX - 1.80, WX - 0.62, WX + 0.56)
AW_Z = S + 0.72
CARD = (WX + 1.74, S + 0.76, 0.82, 1.27)                         # the card's middle (x, z), width, height


def glyph(cx, zc, d):
    return prism(FA, [(cx - 0.13, zc - 0.20), (cx + 0.22, zc), (cx - 0.13, zc + 0.20)], d - 0.012, d + 0.035)


def awards(c):
    add, x = c.add, WX
    add("Awd_Rail", tn(CREAM, S - 0.3, S + 0.5, 0.5, 0.9), box(x - 2.42, x + 2.42, -0.08, 0.0, S - 0.30, S + 0.34, e=0.0))
    add("Awd_Board", tn(BIRCH, S - 0.2, S, 0.45, 0.72), box(x - 2.5, x + 2.5, -0.72, -0.012, S - 0.16, S, e=0.04))
    for s in (-1, 1):
        add("Awd_Bracket", tn(CORAL, S - 0.7, S, 0.45, 0.8), prism(FX, [(-0.014, AWZ - 1.1), (-0.014, S - 0.15), (-0.60, S - 0.15)], x + s * 1.85 - 0.06, x + s * 1.85 + 0.06))
    for k, cx in enumerate(AWARDS):
        add("Awd_Stand", tn(HONEY, S, S + 0.2, 0.3, 0.6), box(cx - 0.42, cx + 0.42, -0.54, -0.18, S - 0.01, S + 0.17, e=0.04),
            box(cx - 0.09, cx + 0.09, -0.39, -0.31, S + 0.10, S + 0.46, e=0.0))
    cx = AWARDS[0]
    add("Awd_Silver", tn(SILVER, AW_Z - 0.6, AW_Z + 0.6, 0.40, 0.92), lathe(FA, cx, AW_Z, [(0.50, 0.29), (0.54, 0.31), (0.54, 0.39), (0.50, 0.41)], sides=24))
    add("Awd_Glyph", kit.flat(CREAM, 0.95), glyph(cx, AW_Z, 0.41))
    cx = AWARDS[1]
    add("Awd_Gold", tn(GOLDEN, AW_Z - 0.6, AW_Z + 0.6, 0.40, 0.92), chamfer(prism(FA, kit.ngon(cx, AW_Z, 0.60, 6), 0.29, 0.41), width=0.03))
    add("Awd_Glyph", kit.flat(CREAM, 0.95), glyph(cx, AW_Z, 0.41))
    cx = AWARDS[2]
    add("Awd_Gem", tn(GEM, AW_Z - 0.6, AW_Z + 0.6, 0.30, 0.95),
        kit.loft(FA, [(kit.ngon(cx, AW_Z, 0.40, 8), 0.24), (kit.ngon(cx, AW_Z, 0.58, 8), 0.34), (kit.ngon(cx, AW_Z, 0.42, 8), 0.44)]))
    add("Awd_Glyph", kit.flat(CREAM, 0.95), glyph(cx, AW_Z, 0.44))
    kx, kz, kw, kh = CARD
    add("Awd_Frame", tn(BIRCH, S, AWZ + 1.1, 0.4, 0.8), box(kx - kw / 2 - 0.09, kx + kw / 2 + 0.09, -0.36, -0.22, S - 0.01, AWZ + 1.1, e=0.03),
        box(kx - 0.2, kx + 0.2, -0.24, -0.07, S - 0.008, S + 0.30, e=0.0))
    add("Awd_Card", kit.flat(CREAM, 0.95), box(kx - kw / 2, kx + kw / 2, -0.374, -0.30, kz - kh / 2, kz + kh / 2, e=0.0))
    c.picture("colour", "Awd_Card", FA, kx, kz, kw, kh, "card")


def make():
    c = H.Asset(MOD)
    pouf(c)
    vlog_rug(c)
    armchair(c)
    sidetable(c)
    floorlamp(c)
    dining(c)
    chair(c)
    kitchen_rug(c)
    cabinet(c)
    awards(c)
    return c.done()


# --------------------------------------------------------------------------- paint
C_CORAL, C_CREAM, C_TEAL = np.array([0.92, 0.41, 0.33]), np.array([0.91, 0.86, 0.75]), np.array([0.06, 0.45, 0.48])
C_SAGE, C_MUST, C_INK = np.array([0.47, 0.60, 0.47]), np.array([0.84, 0.58, 0.13]), np.array([0.26, 0.20, 0.17])


def put(p, mask, sel, colour, amount=1.0):
    """Mix `colour` into the texels of `mask` picked by `sel` (an array over the mask's texels)."""
    if not mask.any():
        return
    col = p.colour[mask]
    t = np.asarray(sel, dtype=float)[:, None] * amount
    p.colour[mask] = np.clip(col * (1 - t) + np.array(colour) * t, 0, 1)


def frac(a):
    return a - np.floor(a)


def paint_vlog_rug(p):
    m = H.part(p, "VRug_Top")
    if not m.any():
        return
    P = p.P[m]
    u, v = P[:, 0] - RX, P[:, 1]
    au, av = np.abs(u), np.abs(v)
    col = np.tile(C_CREAM, (len(u), 1))
    for uc in (-3.75, 0.0, 3.75):                                    # three stepped diamonds down the middle
        d = np.abs(u - uc) / 1.8 + av / 2.5
        for lim, cc in ((1.0, C_CORAL), (0.76, C_CREAM), (0.58, C_TEAL), (0.32, C_CREAM), (0.16, C_CORAL)):
            col[d < lim] = cc
    for uc in (-1.875, 1.875):
        d = np.abs(u - uc) / 0.62 + np.abs(av - 2.2) / 0.62
        col[d < 1.0] = C_TEAL
        col[d < 0.42] = C_CREAM
    e = np.minimum(RUG_HX - au, RUG_HY - av)                         # how far in from the edge
    col[e < 1.95] = C_CREAM
    s = np.where((RUG_HY - av) < (RUG_HX - au), au, av)
    tw = np.abs(2 * frac(s / 0.9 + 0.25) - 1)
    col[(e >= 1.10) & (e < 1.80) & ((e - 1.10) / 0.70 < tw)] = C_TEAL   # a band of teal teeth
    col[(e >= 1.80) & (e < 1.95)] = C_CORAL
    col[(e >= 0.78) & (e < 0.98)] = C_TEAL
    col[e < 0.58] = C_CORAL
    p.colour[m] = col
    p.vary(m, 0.035, 0.9, seed=3)
    fr = H.part(p, "VRug_Fringe")
    put(p, fr, frac(p.P[fr][:, 1] / 0.05) < 0.3, (0.80, 0.74, 0.62), 0.6)


def paint_kitchen_rug(p):
    m = H.part(p, "KRug_Top")
    if not m.any():
        return
    P = p.P[m]
    u, v = P[:, 0] - KX, P[:, 1]
    r, th = np.hypot(u, v), np.arctan2(v, u)
    col = np.tile(C_CREAM, (len(u), 1))
    k = th / (2 * np.pi) * 12
    arc_ = (frac(k) - 0.5) * 2 * np.pi * r / 12
    t = np.clip((r - 1.55) / 2.25, 0, 1)
    petal = (r > 1.55) & (r < 3.80) & (np.abs(arc_) < 0.56 * np.sin(np.pi * t) ** 0.8)
    col[petal] = C_SAGE
    col[petal & (np.abs(arc_) < 0.045) & (t > 0.14) & (t < 0.86)] = C_CREAM
    arc2 = (frac(k + 0.5) - 0.5) * 2 * np.pi * r / 12
    col[np.hypot(arc2, r - 3.45) < 0.20] = C_MUST                    # a dot between each pair of petals
    col[r < 1.30] = C_SAGE
    col[r < 1.14] = C_CREAM
    col[r < 0.92] = C_MUST
    col[(r > 4.02) & (r < 4.22)] = C_MUST
    k2 = th / (2 * np.pi) * 28
    arc3 = (frac(k2) - 0.5) * 2 * np.pi * r / 28
    scallop = np.hypot(arc3, r - 4.98) < 0.50
    col[r > 4.50] = C_SAGE
    col[(r > 4.30) & scallop] = C_SAGE
    col[(r > 4.30) & (np.hypot(arc3, r - 4.98) < 0.20)] = C_CREAM
    col[r > 5.30] = C_MUST
    p.colour[m] = col
    p.vary(m, 0.035, 0.9, seed=5)


def paint(p, c):
    part = lambda *names: H.part(p, *names)                           # noqa: E731
    Y, Z = p.P[..., 1], p.P[..., 2]
    paint_vlog_rug(p)
    paint_kitchen_rug(p)
    # ---- the pouf: knitted ribs
    m = part("PoufBody")
    if m.any():
        P = p.P[m]
        ang = np.arctan2(P[:, 1], P[:, 0] - MX)
        arc_ = (frac(ang / (2 * np.pi) * 10) - 0.5) * 2 * np.pi * np.maximum(np.hypot(P[:, 0] - MX, P[:, 1]), 0.2) / 10
        put(p, m, np.abs(arc_) < 0.035, (0.02, 0.22, 0.26), 0.55)                                    # ten gores' seams
    # ---- the armchair: the sofa's woven coral; a teal cushion with cream chevrons
    cloth = part("Arm_Base", "Arm_Shell", "Arm_Seat", "Arm_Pad")
    soft.weave(p, cloth, seed=5)
    p.vary(cloth, 0.03, 1.2, seed=8)
    m = part("Arm_Throw")
    if m.any():
        q = p.P[m] - np.array(THROW_F.o)
        u, v = q @ np.array(THROW_F.r), q @ np.array(THROW_F.u)
        put(p, m, frac((v + np.abs(u) * 0.8) / 0.34) < 0.36, C_CREAM, 0.92)
    H.wood(p, part("Arm_Legs", "Cab_Legs"), axis=2, seed=2, lines=1.6, strength=0.3)
    # ---- the side table
    H.wood(p, part("Side_Top"), axis=0, seed=4, lines=1.5, strength=0.34)
    H.wood(p, part("Side_Legs"), axis=2, seed=6, lines=1.5, strength=0.3)
    m = part("Side_Mug")
    if m.any():
        P = p.P[m]
        rr = np.hypot(P[:, 0] - MUG[0], P[:, 1] - MUG[1])
        put(p, m, (p.N[m][:, 2] > 0.7) & (rr < 0.135), (0.36, 0.22, 0.14))
        put(p, m, (np.abs(P[:, 2] - 2.60) < 0.035) & (rr > 0.16) & (rr < 0.18), C_CREAM)
    m = part("Side_LampBase")
    put(p, m, np.abs(p.P[m][:, 2] - 2.70) < 0.03, C_CREAM, 0.9) if m.any() else None
    for k, (ang, block) in enumerate(((18.0, C_CREAM), (-9.0, C_TEAL))):
        m = part(f"Side_Mag{k}")
        if m.any():
            cc, ss = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            dx, dy = p.P[m][:, 0] - MAG_C[0], p.P[m][:, 1] - MAG_C[1]
            u, v = dx * cc + dy * ss, -dx * ss + dy * cc
            up = p.N[m][:, 2] > 0.7
            put(p, m, up & (v > 0.08) & (v < 0.20) & (np.abs(u) < 0.29), block)
            put(p, m, up & (np.hypot(u + 0.06, v + 0.08) < 0.12), block)
            put(p, m, ~up, (0.96, 0.95, 0.92), 0.75)
    # ---- the dining table and the chair: warm boards
    H.wood(p, part("Din_Top", "Din_Slab"), axis=0, seed=7, lines=1.4, strength=0.36)
    top = part("Din_Top") & p.facing((0, 0, 1), 0.8)
    for yb in (-1.2, -0.4, 0.4, 1.2):
        jp.seam(p, top, Y, yb, width=0.018, depth=0.30)
    H.wood(p, part("Din_Legs", "Chr_Legs", "Chr_Posts"), axis=2, seed=9, lines=1.5, strength=0.3)
    H.wood(p, part("Chr_Seat", "Chr_Back"), axis=0, seed=11, lines=1.5, strength=0.3)
    soft.weave(p, part("Chr_Pad"), seed=3)
    m = part("Din_Bowl")
    if m.any():
        P = p.P[m]
        put(p, m, (P[:, 2] > 3.33) & (np.hypot(P[:, 0] - BOWL[0], P[:, 1] - BOWL[1]) > 0.75), C_CORAL)
        put(p, m, np.abs(P[:, 2] - 3.14) < 0.035, C_TEAL)
    for k, (fx, fy, fz, r, cell) in enumerate(FRUIT):
        m = part(f"Din_Fruit{k}")
        if m.any():
            P = p.P[m]
            d = np.hypot(P[:, 0] - BOWL[0] - fx, P[:, 1] - BOWL[1] - fy)
            put(p, m, (P[:, 2] > fz) & (d < 0.045), C_INK, 0.8)                                    # the stalk's dimple
    # ---- the cabinet: panelled doors, printed spines, a console, a basket
    m = part("Cab_Door")
    if m.any():
        P = p.P[m]
        front = p.N[m][:, 1] < -0.7
        for dx in DOORS:
            u, z = np.abs(P[:, 0] - (BX + dx)), np.abs(P[:, 2] - 1.61)
            line = ((np.abs(u - 0.62) < 0.022) & (z < 0.86)) | ((np.abs(z - 0.84) < 0.022) & (u < 0.64))
            put(p, m, front & line, (0.03, 0.30, 0.34), 0.7)
            inner = front & (u < 0.60) & (z < 0.82)
            put(p, m, inner, (0.30, 0.74, 0.74), 0.16)
    for k, (gx, h, cell) in enumerate(GAMES):
        m = part(f"Cab_Game{k}")
        if m.any():
            P = p.P[m]
            front = p.N[m][:, 1] < -0.7
            light = C_CREAM if k != 4 else C_CORAL
            put(p, m, front & (np.abs(P[:, 2] - (FLOOR1 + h - 0.22)) < 0.07), light)
            put(p, m, front & (np.hypot(P[:, 0] - (BX + gx + 0.11), P[:, 2] - (FLOOR1 + 0.26)) < 0.07), light)
            put(p, m, front & (np.abs(P[:, 0] - (BX + gx + 0.11)) < 0.03) & (P[:, 2] > FLOOR1 + 0.48) & (P[:, 2] < FLOOR1 + h - 0.40), light, 0.8)
            put(p, m, p.N[m][:, 2] > 0.7, (0.96, 0.95, 0.92), 0.5)
    for k, (ang, cell, w) in enumerate(FLATS):
        m = part(f"Cab_Flat{k}")
        if m.any():
            P = p.P[m]
            zc = FLOOR2 + 0.11 + 0.22 * k
            side = np.abs(p.N[m][:, 2]) < 0.5
            put(p, m, side & (np.abs(P[:, 2] - zc) < 0.035) & (frac(P[:, 0] / 0.9 + 0.2 * k) < 0.55), C_CREAM, 0.95)
            up = p.N[m][:, 2] > 0.7
            put(p, m, up & (np.hypot(P[:, 0] - (BX + COLS[2] - 0.32), P[:, 1] + 0.14) < 0.26), C_CREAM)
    m = part("Cab_Console")
    if m.any():
        P = p.P[m]
        cx = BX + COLS[0]
        front, up = p.N[m][:, 1] < -0.7, p.N[m][:, 2] > 0.7
        put(p, m, front & (np.abs(P[:, 2] - 2.93) < 0.022) & (np.abs(P[:, 0] - cx + 0.2) < 0.42), C_INK, 0.85)
        put(p, m, front & (np.hypot(P[:, 0] - cx - 0.58, P[:, 2] - 2.93) < 0.05), C_MUST)
        put(p, m, up & (P[:, 0] > cx + 0.30) & (P[:, 0] < cx + 0.62), C_TEAL)
    m = part("Cab_Pad")
    if m.any():
        P = p.P[m]
        cx = BX + COLS[0]
        up = p.N[m][:, 2] > 0.7
        for ox, col in ((-0.22, C_CREAM), (0.22, C_TEAL)):
            put(p, m, up & (np.hypot(P[:, 0] - cx - ox, P[:, 1] + 0.26) < 0.065), col)
    m = part("Cab_Basket")
    if m.any():
        P = p.P[m]
        cx = BX + COLS[2]
        put(p, m, frac(P[:, 2] / 0.16) < 0.22, (0.70, 0.46, 0.10), 0.5)
        front = p.N[m][:, 1] < -0.7
        put(p, m, front & (np.abs(P[:, 0] - cx) < 0.36) & (np.abs(P[:, 2] - 3.22) < 0.17), C_CREAM)
        put(p, m, front & (np.abs(P[:, 0] - cx) < 0.24) & (np.abs(P[:, 2] - 3.22) < 0.025), C_INK, 0.7)
        put(p, m, front & (np.abs(P[:, 0] - cx) < 0.26) & (np.abs(P[:, 2] - 3.62) < 0.05), C_INK, 0.8)
    m = part("Cab_Speaker")
    if m.any():
        P = p.P[m]
        cx = BX + COLS[2] + 0.75
        front = p.N[m][:, 1] < -0.7
        for zc, r in ((4.86, 0.17), (5.14, 0.08)):
            d = np.hypot(P[:, 0] - cx, P[:, 2] - zc)
            put(p, m, front & (d < r), C_CREAM)
            put(p, m, front & (d < r * 0.5), C_INK, 0.8)
    m = part("Cab_Pot")
    if m.any():
        P = p.P[m]
        put(p, m, (p.N[m][:, 2] > 0.7) & (np.hypot(P[:, 0] - BX - COLS[0], P[:, 1] + 0.12) < 0.40), (0.24, 0.17, 0.13))
        put(p, m, np.abs(P[:, 2] - 4.78) < 0.03, C_CREAM, 0.9)
    H.wood(p, part("Cab_Top", "Awd_Board", "Awd_Frame", "Awd_Stand"), axis=0, seed=13, lines=1.5, strength=0.3)
    # ---- the awards: a sheen on the metals, facets on the gem
    for name in ("Awd_Silver", "Awd_Gold"):
        m = part(name)
        if m.any():
            P = p.P[m]
            front = p.N[m][:, 1] < -0.7
            cx = AWARDS[0] if name == "Awd_Silver" else AWARDS[1]
            d = np.hypot(P[:, 0] - cx, P[:, 2] - AW_Z)
            sheen = np.clip(1 - np.abs((P[:, 0] - cx) + (P[:, 2] - AW_Z) - 0.12) / 0.16, 0, 1)
            put(p, m, front * sheen, (1.0, 1.0, 0.98), 0.55)
            put(p, m, front & (np.abs(d - 0.40) < 0.018), C_INK, 0.35)
    m = part("Awd_Gem")
    if m.any():
        P = p.P[m]
        ang = np.arctan2(P[:, 2] - AW_Z, P[:, 0] - AWARDS[2])
        kf = np.floor((ang + np.pi + np.pi / 8) / (np.pi / 4)) % 2
        rim = np.abs(p.N[m][:, 1]) < 0.9
        put(p, m, rim & (kf > 0.5), (1.0, 1.0, 1.0), 0.30)
        put(p, m, rim & (kf < 0.5), (0.20, 0.10, 0.50), 0.22)
    H.jobs(p, c, "colour")
    # ---- the lit shades: warm, brighter towards the lamp's mouth
    lit = H.lit(p)
    m = part("LitSideShade")
    if m.any():
        t = np.clip((p.P[m][:, 2] - 3.14) / 0.70, 0, 1)
        p.colour[m] = jp.mix(np.array([1.0, 0.97, 0.86]), np.array([0.98, 0.84, 0.60]), t[:, None] ** 1.3)
    m = part("LitLampShade")
    if m.any():
        t = np.clip((p.P[m][:, 2] - 5.00) / 0.70, 0, 1)
        col = jp.mix(np.array([1.0, 0.97, 0.86]), np.array([0.97, 0.80, 0.54]), t[:, None] ** 1.2)
        down = p.N[m][:, 2] < -0.7
        r = np.hypot(p.P[m][:, 0] - SHADE[0], p.P[m][:, 1] - SHADE[1])
        col[down] = jp.mix(np.array([1.0, 1.0, 0.95]), np.array([1.0, 0.92, 0.72]), np.clip(r[down] / 0.95, 0, 1)[:, None] ** 2)
        p.colour[m] = col
    keep = p.colour[lit].copy()
    H.shade(p, occlusion=0.75, light=0.22, edge=0.10)
    p.colour[lit] = keep
    H.jobs(p, c, "lit")
    if part("LitSideShade").any():
        p.spill(part("LitSideShade"), (1.0, 0.90, 0.68), radius=0.9, amount=0.35, onto=part("Side_Top", "Side_LampBase", "Side_Mug"))
    if part("LitLampShade").any():
        p.spill(part("LitLampShade"), (1.0, 0.90, 0.68), radius=0.5, amount=0.35, onto=part("Lamp_Cap", "Lamp_Stem"))
    p.edges(0.03, 0.30, mask=part("Awd_Silver", "Awd_Gold", "Awd_Gem"))


# for judging each module alone: {label: (source parts, finished meshes, views)}
V3, VR = (-0.6, -1.0, 0.5), (0.7, 0.9, 0.5)
LOOKS = {"vrug": (["VRug_*"], ["VlogRug"], [("above", (0.0, -0.25, 1.0)), ("low", (-0.6, -1.0, 0.35))]),
         "armchair": (["Arm_*"], ["Armchair"], [("front", V3), ("back", VR)]),
         "sidetable": (["Side_*", "LitSide*"], ["SideTable"], [("front", V3), ("above", (0.4, -0.7, 0.9))]),
         "lamp": (["Lamp_*", "LitLamp*"], ["FloorLamp"], [("front", (-0.3, -1.0, 0.25)), ("below", (0.6, -0.8, -0.25))]),
         "dining": (["Din_*"], ["DiningTable"], [("front", V3), ("above", (0.3, -0.5, 1.0))]),
         "chair": (["Chr_*"], ["DiningChair"], [("front", V3), ("back", VR)]),
         "krug": (["KRug_*"], ["KitchenRug"], [("above", (0.0, -0.25, 1.0)), ("low", (-0.6, -1.0, 0.35))]),
         "cabinet": (["Cab_*"], ["Cabinet"], [("front", (-0.35, -1.0, 0.3)), ("right", (0.8, -0.8, 0.45))]),
         "awards": (["Awd_*"], ["Awards"], [("front", (-0.25, -1.0, 0.25)), ("right", (0.9, -0.7, 0.4))]),
         "pouf": (["Pouf*"], [""], [("front", V3), ("above", (0.3, -0.5, 1.0))])}
