"""The house's porch kit (C77): one SET of painted modules that share a texture, and a mailbox.

A craftsman porch in cream, white, honey timber and warm grey stone. What a player remembers is
the gable: scalloped cream shingles, a round window lit warm behind four panes, an A of honey
timber framing it, and a brass star where the barge boards meet. The same star is on the mailbox.

Modules (each its own mesh and its own Model; `place` is its origin, in this file's coordinates):

    PorchPost   Post_*   a stone pier, a timber post, two cove brackets; 10.0 from the deck to the beam
    PorchSteps  Step_*   10 wide, three treads climbing 1.0 over a depth of 3, cheek walls with caps
    GableTruss  Truss_*  a triangle 16 wide and 6 high, 0.6 thick, the round window in its middle
    Chimney     Chim_*   a stone stack 3.2 x 2.4 and 9.0 tall with a stepped cap and two pots
    (main mesh)          the mailbox, coral-red on a timber post

Each is drawn at its own place along x, apart from the others so none shadows its neighbour.
-Y is the outside (the street side); z is up; studs.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, FX, UP, box, chamfer, jp, kit, lathe, prism, rect, ring

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "house", "house-porch-v1", "HOUSEB", 10.0
TEXTURE = 1024
STONE, CREAM, TRIM, TIMBER, CORAL, TERRA, BRASS, WARM = (H.X[i] for i in range(8))        # (not GLOW: that name is a switch of props_v1)

MX, SX, TX, PX, CX = 0.0, 12.0, 31.0, 47.0, 57.0            # where each is drawn along x
WZ = 2.1                                                     # the round window's centre above the truss's base
MOVING = {"PorchPost": dict(parts=["Post_*"], place=(PX, 0.0, 0.0)),
          "PorchSteps": dict(parts=["Step_*"], place=(SX, 0.0, 0.0)),
          "GableTruss": dict(parts=["Truss_*"], place=(TX, 0.0, 0.0)),
          "Chimney": dict(parts=["Chim_*"], place=(CX, 0.0, 0.0))}
WEIGHTS = {"Truss_Pane": 1.6, "Truss_Ring": 1.3, "Truss_Bars": 1.3, "Truss_Star": 1.6, "Truss_Infill": 1.25, "Truss_Tie": 1.2, "Truss_King": 1.2,
           "Truss_Strut": 1.2, "Truss_Barge": 1.1, "Truss_Key": 1.3, "Box*": 1.7, "Door": 1.8, "Plate": 1.9, "Flag": 1.5, "MPost": 1.3, "MFoot": 1.2,
           "Chim_Stack": 0.85, "Chim_Stones": 0.85, "Step_Stone": 0.8, "Step_Cheek": 0.9}
INFO = dict(name="Porch kit", category="house trim",
            modules="PorchPost: 4.0 wide over its brackets, pier 1.6 square (cap 1.9), 10.0 tall; origin at the middle of its foot on the deck. "
                    "PorchSteps: 10.0 wide, 3.0 deep, from z = -1.0 (the ground) to z = 0 (the top tread, level with the deck), cheek caps to 0.55; origin at the middle of the top tread's back edge; it descends to -Y. "
                    "GableTruss: a triangle 16.0 wide and 6.0 high (slope 3 in 4), from y = 0 (front) to y = 0.6; origin at the middle of its base on its front plane. "
                    "Chimney: stack 3.2 x 2.4, cap 3.8 x 3.0, 9.0 tall to the pots' rims; origin at the middle of its foot (sink the foot into the roof). "
                    "Mailbox (the main mesh): 1.5 wide, 2.4 deep, 4.9 tall; origin at the middle of its post's foot on the ground; its door faces -Y, its flag is on +X.",
            notes="A set: every module is its own mesh sharing one texture. The round window is painted lit and opaque. The star is brass, without digits.")
# The set is a strip 60 long, so its sheet looks along it at a slant (a square view from the front crops the ends). No RADIUS here:
# `H.shots` would use it for a single module too (`only=`), and show the module as a speck.
VIEWS = [("front left", (-0.55, -1.0, 0.45)), ("front right", (0.55, -1.0, 0.45)), ("left end", (-1.0, -0.5, 0.35)),
         ("back left", (-0.5, 1.0, 0.4)), ("back right", (0.5, 1.0, 0.4)), ("above", (0.35, -0.45, 1.3))]


def tn(cell, z0, z1, a, b):
    """A cell toned over one module's own height (the modules differ too much in height to share one fall)."""
    return kit.tone(cell, z0, z1, a, b, 0.10)


def star(cx, cy, r, inner=0.44):
    out = []
    for k in range(10):
        a = math.pi / 2 + k * math.pi / 5
        q = r if k % 2 == 0 else r * inner
        out.append((cx + q * math.cos(a), cy + q * math.sin(a)))
    return out


# --------------------------------------------------------------------------- the mailbox (the main mesh)
def mailbox(c):
    add, x = c.add, MX
    tim, tim_d = tn(TIMBER, 0, 5, 0.40, 0.66), tn(TIMBER, 0, 5, 0.26, 0.54)
    coral, coral_l = tn(CORAL, 3.4, 4.9, 0.44, 0.70), tn(CORAL, 3.4, 4.9, 0.62, 0.86)
    add("MFoot", tn(STONE, 0, 0.4, 0.30, 0.54), box(x - 0.48, x + 0.48, -0.48, 0.48, 0.0, 0.32, e=0.06, top=0.07))
    add("MPost", tim_d, box(x - 0.27, x + 0.27, -0.27, 0.27, 0.24, 3.42, e=0.045))
    add("MPost", tim_d, prism(FX, [(-0.19, 2.25), (-0.19, 2.72), (-0.86, 3.42), (-1.10, 3.42), (-1.10, 3.20)], x - 0.14, x + 0.14))     # a brace to the street
    add("MPost", tim, box(x - 0.82, x + 0.82, -1.22, 1.22, 3.34, 3.52, e=0.04))
    arch = [(-0.66, 3.44), (0.66, 3.44)] + [(0.66 * math.cos(a), 4.18 + 0.66 * math.sin(a)) for a in np.linspace(0.0, math.pi, 11)]
    arch = [(x + a, b) for a, b in arch]
    add("Box", coral, prism(FA, arch, -1.06, 1.06))
    add("BoxBand", tn(TRIM, 3.4, 4.9, 0.50, 0.80), prism(FA, kit.scaled(arch, 1.10, 1.05, about=(x, 3.44)), -1.00, -0.84),            # two bands, as a strapped box
        prism(FA, kit.scaled(arch, 1.10, 1.05, about=(x, 3.44)), 0.78, 0.94))
    add("Door", coral_l, prism(FA, kit.scaled(arch, 0.84, 0.84, about=(x, 4.10)), 0.98, 1.13))
    add("Plate", tn(BRASS, 3.6, 4.4, 0.30, 0.58), prism(FA, kit.rrect(x, 3.98, 0.56, 0.56, 0.08, 2), 1.05, 1.20))
    add("Plate", tn(BRASS, 3.6, 4.4, 0.66, 0.92), prism(FA, star(x, 3.97, 0.21), 1.12, 1.27))
    add("Plate", tn(BRASS, 4.3, 4.8, 0.55, 0.95), lathe(FA, x, 4.52, [(0.05, 1.05), (0.05, 1.20), (0.09, 1.22), (0.09, 1.28), (0.0, 1.31)], sides=8))
    # the flag, up: there is post
    add("Plate", tn(BRASS, 3.7, 4.1, 0.50, 0.90), lathe(FX, -0.34, 3.92, [(0.13, x + 0.60), (0.13, x + 0.74), (0.07, x + 0.80), (0.0, x + 0.81)], sides=10))
    flag = tn(TRIM, 3.9, 5.0, 0.52, 0.84)
    add("Flag", flag, box(x + 0.67, x + 0.75, -0.40, -0.28, 3.90, 4.92, e=0.0))
    add("Flag", flag, box(x + 0.62, x + 0.80, -0.34, 0.24, 4.50, 4.87, e=0.0))


# --------------------------------------------------------------------------- the porch post
def post(c):
    add, x = c.add, PX
    stone, stone_l = tn(STONE, 0, 2.6, 0.24, 0.50), tn(STONE, 0, 2.6, 0.42, 0.66)
    tim, tim_d, tim_l = tn(TIMBER, 2.6, 10, 0.38, 0.64), tn(TIMBER, 2.6, 10, 0.26, 0.52), tn(TIMBER, 2.6, 10, 0.46, 0.72)
    add("Post_Pier", stone, box(x - 0.80, x + 0.80, -0.80, 0.80, 0.10, 2.30, e=0.06))
    add("Post_Pier", stone, box(x - 0.89, x + 0.89, -0.89, 0.89, 0.0, 0.40, e=0.06, top=0.05))
    for x0, x1, y0, y1, k in ((-0.36, 0.36, -0.875, -0.6, 1), (0.6, 0.875, 0.04, 0.72, 2), (-0.875, -0.6, -0.72, -0.04, 2), (-0.36, 0.36, 0.6, 0.875, 1)):
        add("Post_Stones", stone_l, box(x + x0, x + x1, y0, y1, k * 0.575 + 0.04, (k + 1) * 0.575 - 0.04, e=0.035))     # whole blocks of the painted courses
    add("Post_Cap", stone_l, box(x - 0.96, x + 0.96, -0.96, 0.96, 2.22, 2.60, e=0.05, top=0.09))
    add("Post_Foot", tim_d, box(x - 0.57, x + 0.57, -0.57, 0.57, 2.52, 2.98, e=0.04, top=0.07))
    add("Post_Shaft", tim, box(x - 0.40, x + 0.40, -0.40, 0.40, 2.90, 9.60, e=0.05))
    add("Post_Neck", tim_d, box(x - 0.475, x + 0.475, -0.475, 0.475, 9.22, 9.60, e=0.03))
    add("Post_Capital", tim_l, box(x - 0.60, x + 0.60, -0.60, 0.60, 9.52, 10.0, e=0.04, bottom=0.07))
    for s in (-1, 1):                                                    # a cove bracket each way along x
        cove = [(2.0 - 1.30 * math.cos(t), 8.40 + 1.22 * math.sin(t)) for t in np.linspace(math.pi / 2, 0.0, 8)]
        outline = [(0.30, 9.92), (2.0, 9.92)] + cove + [(0.30, 8.40)]
        add("Post_Bracket", tim_d, prism(FA, [(x + s * a, b) for a, b in outline], -0.29, 0.29))


# --------------------------------------------------------------------------- the porch steps
def steps(c):
    add, x = c.add, SX
    stone, stone_l = tn(STONE, -1.0, 0.6, 0.24, 0.50), tn(STONE, -1.0, 0.6, 0.42, 0.66)
    tim = tn(TIMBER, -1.0, 0.2, 0.40, 0.66)
    tops = (0.0, -1 / 3, -2 / 3)
    prof = [(-0.13, -1.0), (-0.13, tops[0] - 0.08), (-0.87, tops[0] - 0.08), (-0.87, tops[1] - 0.08), (-1.87, tops[1] - 0.08), (-1.87, tops[2] - 0.08),
            (-2.87, tops[2] - 0.08), (-2.87, -1.0)]
    add("Step_Stone", stone, prism(FX, prof, x - 4.40, x + 4.40))
    for k, top in enumerate(tops):
        add("Step_Tread", tim, box(x - 4.38, x + 4.38, -(k + 1) + 0.05, 0.0 if k == 0 else -k + 0.21, top - 0.17, top, e=0.0, top=0.03))
    for s in (-1, 1):
        a, b = sorted((x + s * 4.30, x + s * 4.94))
        ca, cb = sorted((x + s * 4.21, x + s * 5.0))
        wall = [(-0.05, -1.05), (-0.05, 0.37), (-1.60, 0.37), (-1.60, -0.30), (-2.94, -0.30), (-2.94, -1.05)]      # one stepped block: a hair into the ground
        add("Step_Cheek", stone, chamfer(prism(FX, wall, a, b), width=0.04))
        add("Step_Cap", stone_l, box(ca, cb, -1.69, 0.0, 0.31, 0.55, e=0.04, top=0.06), box(ca, cb, -3.0, -1.52, -0.37, -0.12, e=0.04, top=0.06))


# --------------------------------------------------------------------------- the gable truss
def truss(c):
    add, x = c.add, TX
    at = lambda pts: [(x + a, b) for a, b in pts]                         # noqa: E731
    cream = tn(CREAM, 0, 6, 0.42, 0.70)
    trim, trim_l = tn(TRIM, 0, 6, 0.48, 0.76), tn(TRIM, 0, 6, 0.60, 0.86)
    tim, tim_d, tim_l = tn(TIMBER, 0, 6, 0.38, 0.64), tn(TIMBER, 0, 6, 0.28, 0.54), tn(TIMBER, 0, 6, 0.46, 0.72)
    # Depths are -y: the front plane is 0, the back -0.6. From the front: star 0, key 0.06, barge 0.12, tie 0.18, king post 0.24,
    # struts 0.30, the shingled board 0.40 to 0.60. Whatever is let into the board ends inside it at a depth of its own (0.45, 0.50
    # or 0.55): the inspection counts hidden faces too, and at this set's size takes faces 0.04 apart for one plane.
    add("Truss_Infill", cream, prism(FA, at([(-7.753, 0.06), (7.753, 0.06), (0.0, 5.875)]), -0.60, -0.40))
    add("Truss_Barge", trim, prism(FA, at([(-8.0, 0.0), (-6.75, 0.0), (0.0, 5.0625), (6.75, 0.0), (8.0, 0.0), (0.0, 6.0)]), -0.55, -0.12))
    add("Truss_Key", trim_l, prism(FA, at([(-1.16, 5.055), (0.0, 4.46), (1.16, 5.055), (0.0, 5.925)]), -0.34, -0.06))
    add("Truss_Star", tn(BRASS, 4.8, 5.6, 0.50, 0.86), prism(FA, at(star(0.0, 5.17, 0.40)), -0.19, 0.0))
    add("Truss_Tie", tim, prism(FA, at([(-6.66, 0.0), (6.66, 0.0), (6.00, 0.70), (-6.00, 0.70)]), -0.50, -0.18))
    add("Truss_King", tim_l, prism(FA, at([(-0.31, 3.86), (0.0, 3.52), (0.31, 3.86), (0.31, 5.50), (-0.31, 5.50)]), -0.45, -0.24))
    for s in (-1, 1):
        p0, p1 = (3.45, 0.55), (0.18, 4.60)
        L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        n = (-(p1[1] - p0[1]) / L * 0.26, (p1[0] - p0[0]) / L * 0.26)
        pts = [(p0[0] + n[0], p0[1] + n[1]), (p0[0] - n[0], p0[1] - n[1]), (p1[0] - n[0], p1[1] - n[1]), (p1[0] + n[0], p1[1] + n[1])]
        add("Truss_Strut", tim_d, prism(FA, at([(s * a, b) for a, b in pts]), -0.55, -0.30))
    # the round window: a white surround, four panes of warm light behind a cross
    add("Truss_Ring", trim_l, chamfer(ring(FA, at(kit.ngon(0.0, WZ, 1.26, 24)), at(kit.ngon(0.0, WZ, 0.96, 24)), -0.50, -0.22), width=0.03))
    add("Truss_Pane", kit.flat(WARM, 0.7), lathe(FA, x, WZ, [(1.02, -0.45), (1.02, -0.34)], sides=24))
    b, r = 0.075, 1.0
    cross = [(-b, -r), (b, -r), (b, -b), (r, -b), (r, b), (b, b), (b, r), (-b, r), (-b, b), (-r, b), (-r, -b), (-b, -b)]
    add("Truss_Bars", trim_l, prism(FA, at([(a, WZ + q) for a, q in cross]), -0.55, -0.28))


# --------------------------------------------------------------------------- the chimney
def chimney(c):
    add, x = c.add, CX
    stone, stone_l, stone_d = tn(STONE, 0, 9, 0.24, 0.52), tn(STONE, 0, 9, 0.42, 0.66), tn(STONE, 0, 9, 0.10, 0.32)
    add("Chim_Stack", stone, box(x - 1.60, x + 1.60, -1.20, 1.20, 0.0, 7.80, e=0.07))
    # proud stones: whole blocks of the painted courses (course k is 0.78 tall; odd courses have a block in the middle of each face)
    proud = [(-0.75, 0.75, -1.275, -1.0, 3), (0.05, 1.52, -1.275, -1.0, 6), (-1.52, -0.05, -1.275, -1.0, 8),
             (1.4, 1.675, -0.55, 0.55, 1), (1.4, 1.675, 0.05, 1.12, 4), (1.4, 1.675, -0.55, 0.55, 7),
             (-1.675, -1.4, -0.55, 0.55, 5), (-1.675, -1.4, -1.12, -0.05, 2), (-0.75, 0.75, 1.0, 1.275, 5), (0.05, 1.52, 1.0, 1.275, 2)]
    for x0, x1, y0, y1, k in proud:
        add("Chim_Stones", stone_l, box(x + x0, x + x1, y0, y1, k * 0.78 + 0.05, (k + 1) * 0.78 - 0.05, e=0.04))
    add("Chim_Band", stone, box(x - 1.74, x + 1.74, -1.34, 1.34, 7.42, 7.86, e=0.05, bottom=0.08))
    add("Chim_Cap", stone_l, box(x - 1.90, x + 1.90, -1.50, 1.50, 7.78, 8.20, e=0.05, top=0.10))
    add("Chim_Crown", stone_d, box(x - 1.42, x + 1.42, -0.98, 0.98, 8.12, 8.42, e=0.05, top=0.10))
    terra = tn(TERRA, 8.3, 9.0, 0.36, 0.78)
    for s in (-1, 1):
        add("Chim_Pot", terra, lathe(UP, x + s * 0.68, 0.0, [(0.40, 8.34), (0.31, 8.82), (0.41, 8.85), (0.41, 9.0), (0.28, 9.0), (0.28, 8.74)], sides=12))


def make():
    c = H.Asset(MOD)
    mailbox(c)
    post(c)
    steps(c)
    truss(c)
    chimney(c)
    return c.done()


# --------------------------------------------------------------------------- paint
JOINT = np.array([0.34, 0.31, 0.30])


def blocks(p, mask, z0, course, lx, ly, ox, joint=0.05, seed=1, depth=0.72):
    """Coursed stone on the upright faces of `mask`: large blocks with soft joints and a tone to each
    block. `lx`, `ly` are the block's length on faces that run along x and along y; `ox` centres them."""
    P, N = p.P[mask], p.N[mask]
    up = np.abs(N[:, 2]) > 0.6
    alongx = np.abs(N[:, 1]) >= np.abs(N[:, 0])                           # a face looking along y runs along x
    h = np.where(alongx, P[:, 0] - ox, P[:, 1])
    length = np.where(alongx, lx, ly)
    q = (P[:, 2] - z0) / course
    k = np.floor(q)
    u = h / length + 0.5 * (k % 2)
    j = np.floor(u)
    dz = np.minimum(q - k, 1 - (q - k)) * course
    dh = np.minimum(u - j, 1 - (u - j)) * length
    groove = (1.0 - jp.smooth(joint * 0.35, joint, np.minimum(dz, dh))) * ~up
    face = np.where(alongx, np.sign(N[:, 1]) * 3.0, np.sign(N[:, 0]) * 7.0)
    r = np.modf(np.abs(np.sin(k * 12.9898 + j * 78.233 + face * 3.7 + seed * 1.37) * 43758.5453))[0]
    r2 = np.modf(r * 17.31)[0]
    tone = np.where(up, 1.0, 0.88 + 0.22 * r)
    col = p.colour[mask] * tone[:, None]
    col = col * np.where(up[:, None], 1.0, np.stack([1 + 0.035 * (r2 - 0.5), np.ones_like(r2), 1 - 0.045 * (r2 - 0.5)], axis=1))
    p.colour[mask] = np.clip(jp.mix(col, JOINT, (groove * depth)[:, None]), 0, 1)


def shingles(p, mask, rh=0.62, w=0.90):
    """Fish-scale shingles in paint: each row laps the one below with a round foot and a soft shadow."""
    P = p.P[mask]
    xx, z = P[:, 0] - TX, P[:, 2]
    r = np.floor(z / rh)
    u = xx / w + 0.5 * (r % 2)
    j = np.floor(u)
    du, v = (u - j - 0.5) * w, z - r * rh
    foot = w / 2 - np.sqrt(np.maximum((w / 2) ** 2 - du ** 2, 0.0))        # the round foot's height above the row's line
    d = v - foot                                                          # above the foot: on this shingle; below: the row beneath shows
    below = d < 0
    jj = np.where(below, np.floor(xx / w + 0.5 * ((r - 1) % 2)), j)
    rr = np.where(below, r - 1, r)
    t = np.modf(np.abs(np.sin(rr * 31.7 + jj * 57.3) * 4375.85))[0]
    col = p.colour[mask] * (0.94 + 0.10 * t)[:, None] * np.where(rr % 3 == 0, 0.93, 1.0)[:, None]      # every third row a shade deeper
    shadow = np.where(below, 1.0 - jp.smooth(0.0, 0.17, -d), 0.0)          # cast on the row beneath, under each foot
    lip = np.where(below, 0.0, 1.0 - jp.smooth(0.0, 0.07, d))
    col = jp.mix(col, np.array([0.52, 0.41, 0.30]), (0.62 * shadow)[:, None])
    col = 1.0 - (1.0 - col) * (1.0 - 0.35 * lip[:, None])
    p.colour[mask] = np.clip(col, 0, 1)


def paint(p, c):
    part = lambda *names: H.part(p, *names)                               # noqa: E731
    # stone: big blocks, soft joints
    blocks(p, part("Post_Pier"), 0.0, 0.575, 0.80, 0.80, PX, seed=2)
    blocks(p, part("Chim_Stack"), 0.0, 0.78, 1.60, 1.20, CX, joint=0.06, seed=5)
    blocks(p, part("Chim_Band"), 7.42 - 0.78, 0.78, 1.74, 1.34, CX, joint=0.05, seed=8, depth=0.5)
    blocks(p, part("Step_Cheek"), -1.0 - 0.02, 0.47, 0.64, 0.78, SX + 4.62, seed=3)
    blocks(p, part("Step_Stone"), -1.0 - 0.08 - 1 / 3, 1 / 3, 1.10, 1.0, SX, joint=0.04, seed=4, depth=0.6)
    caps = part("Post_Cap", "Step_Cap", "Chim_Cap", "Chim_Crown", "MFoot", "Post_Stones", "Chim_Stones")
    p.vary(caps, 0.05, 0.9, seed=4, warm=0.04)
    p.vary(part("Post_Pier", "Chim_Stack", "Step_Cheek", "Step_Stone"), 0.03, 1.6, seed=9)
    # timber: broad calm grain
    H.wood(p, part("Post_Shaft", "Post_Foot", "Post_Neck", "Post_Capital", "MPost", "Truss_King", "Truss_Strut"), axis=2, seed=5, lines=1.6, strength=0.42)
    H.wood(p, part("Post_Bracket", "Truss_Tie", "Step_Tread"), axis=0, seed=8, lines=1.5, strength=0.42)
    tread = part("Step_Tread") & p.facing((0, 0, 1), 0.8)
    for k in range(3):                                                     # each tread is two boards
        jp.seam(p, tread, p.P[..., 1], -k - 0.47, width=0.022, depth=0.45)
    for xb in (-2.2, 2.2):
        jp.seam(p, part("Step_Tread"), p.P[..., 0], SX + xb, width=0.018, depth=0.30)
    # the gable: shingles, white boards, the lit window
    shingles(p, part("Truss_Infill") & p.facing((0, -1, 0), 0.8))
    p.vary(part("Truss_Barge", "Truss_Key", "Truss_Ring", "BoxBand", "Flag"), 0.02, 1.2, seed=6)
    pane = part("Truss_Pane")
    if pane.any():
        P = p.P[pane]
        dx, dz = P[:, 0] - TX, P[:, 2] - WZ
        r = np.sqrt(dx ** 2 + (dz + 0.25) ** 2) / 1.25                    # the light sits low, like a lamp in the room
        col = jp.mix(np.array([1.0, 0.95, 0.72]), np.array([0.97, 0.63, 0.26]), np.clip(r, 0, 1)[:, None] ** 1.4)
        streak = np.exp(-((dx + dz - 0.55) / 0.16) ** 2) + 0.6 * np.exp(-((dx + dz - 0.95) / 0.07) ** 2)      # a painted reflection across the glass
        p.colour[pane] = np.clip(col + 0.16 * streak[:, None], 0, 1)
    p.vary(part("Box", "Door"), 0.025, 0.8, seed=3)
    pots = part("Chim_Pot")
    soot = pots & p.facing((0, 0, 1), 0.8) & (p.P[..., 2] < 8.9)
    p.fill(soot, (0.10, 0.08, 0.08), 0.92)
    p.fill(pots & (np.hypot(p.P[..., 0] - CX - np.sign(p.P[..., 0] - CX) * 0.68, p.P[..., 1]) < 0.30) & (p.P[..., 2] < 8.99), (0.14, 0.10, 0.09), 0.75)
    H.jobs(p, c, "colour")
    lit = p.colour[pane].copy()
    H.shade(p, occlusion=0.75, light=0.22, edge=0.10)
    p.colour[pane] = lit
    if pane.any():
        p.spill(pane, (1.0, 0.74, 0.36), radius=0.7, amount=0.45, onto=part("Truss_Ring", "Truss_Bars", "Truss_Infill", "Truss_King"))
