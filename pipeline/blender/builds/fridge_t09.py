"""Fridge tier 9 (C77): the cryo capsule of the food laboratory.

An upright white tank with a domed head and a cooling stack on top, standing over a ring of
light. Its door is one tall lozenge: a white hoop round a bulging canopy of tinted glass, ringed
in cyan, through which the cold white inside shows: three frosted shelves each with a lit edge,
two frosted drawers under a glass cover, a cryo box in the head with a ring of cold light.

What matters, in order: the glowing lozenge on the white tank and the stack on its head (what it
is, from across the room), the inside seen through the glass (it is a fridge, and a rich one), the
door that swings open on shelves the game can use.

The front is at -Y, the back flat against the wall at y = 0; 3.7 wide in the 4.0 slot, 2.80 deep
with its canopy, 8.30 tall. The door (FRIDGE09_Door, the hoop with its bins, and FRIDGE09_GlassDoor,
its canopy: turn them together) hinges at the right and opens to 95 degrees inside the slot.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, UP, box, chamfer, jp, kit, lathe, prism, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "fridges", "fridge-tier-09-v1", "FRIDGE09", 8.3
SHELL, SEAM, GRAPH, CYAN, HOT, LINER, METAL, DARK, FROST = (H.X[i] for i in range(9))
NEON = {"A": (60, 228, 250)}
GLASS = 0.5
HW, D = 1.85, 2.46                                              # half the width; the tank's front, as a depth towards -Y
Z0, Z1, ZD = 0.34, 6.90, 7.86                                   # the tank: bottom, where the dome starts, its top
MID = (0.0, -1.2)                                               # the tank's axis
DZ, DW, DH, DR = 3.90, 3.40, 6.24, 1.25                         # the door: middle height, width, height, corner radius
IW, IH, IR = 2.76, 5.60, 0.93                                   # the canopy's opening in the hoop
C0, C1, CW, CD = 1.02, 6.82, 2.90, 2.00                         # the inside: floor, roof, width, depth
COVER = 1.95
SHELVES = (2.95, 3.95, 4.95)
CRYO = 5.95                                                     # the floor of the cryo box
BINS = (2.20, 3.30, 4.40)
HINGE = (1.62, -D - 0.01, 0.0)
MOVING = {"Door": dict(parts=["Door*"], at=HINGE, axis=(0, 0, 1), open=92, range=(0, 95), note="the door's white hoop with its bins; hinged on the right"),
          "GlassDoor": dict(parts=["GlassDoor*"], at=HINGE, axis=(0, 0, 1), open=92, range=(0, 95), glass=True,
                            note="the door's glass canopy: it turns with FRIDGE09_Door, on the same hinge")}
ATTACH = {**{f"Shelf{i + 1}": dict(at=(0.0, -1.16, z + 0.012), yaw=0.0, note="on a frosted shelf; 2.8 wide, 1.4 deep, 0.9 clear") for i, z in enumerate(SHELVES)},
          "Crisper": dict(at=(0.0, -1.16, COVER + 0.012), yaw=0.0, note="on the glass over the drawers; 0.9 clear"),
          **{f"Door{i + 1}": dict(at=(0.0, -D + 0.24, z + 0.05), yaw=0.0, note="in a bin of FRIDGE09_Door (given with the door shut; it moves with the door)") for i, z in enumerate(BINS)},
          "Freezer": dict(at=(0.30, -1.30, CRYO + 0.012), yaw=0.0, note="in the cryo box in the head; 0.75 clear")}
WEIGHTS = {"Body": 0.8, "Door": 1.2, "GlassDoor_Canopy": 1.2, "Door_Bin": 0.45, "Shelf": 0.4, "Cover": 0.4, "Crisper": 0.7, "CryoPlate": 0.4, "Plinth": 0.3, "Ledge": 0.4,
           "Stack": 0.7, "Door_Status": 1.6}
INFO = dict(tier=9, name="Cryo capsule fridge", category="fridge", slot="4.0 x 2.9; 8.30 tall",
            notes="FRIDGE09_Door (the hoop and its bins) and FRIDGE09_GlassDoor (its see-through canopy) turn together about the vertical axis at x = 1.62 "
                  "(0 to 95 degrees). Inside 2.9 wide, 2.0 deep: the glass over two drawers, three frosted shelves, a cryo box in the head.")
VIEWS = [("front left", (-0.7, -1.0, 0.35)), ("front right", (0.8, -1.0, 0.3)), ("side", (-1.0, -0.25, 0.25)), ("above", (-0.3, -0.7, 1.2))]


def plan(hw, d, rf, rb, n=6):
    """The tank's plan: round corners at the front, nearly square ones at the wall; counter-clockwise."""
    out = []
    for cx, cy, r, a0 in ((-hw + rf, -d + rf, rf, 180), (hw - rf, -d + rf, rf, 270), (hw - rb, -rb, rb, 0), (-hw + rb, -rb, rb, 90)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return out


def arch(z0, z1, w, rt, rb, n=6):
    """A front outline with small corners below and big round shoulders above; counter-clockwise."""
    out = []
    for cx, cz, r, a0 in ((-w / 2 + rb, z0 + rb, rb, 180), (w / 2 - rb, z0 + rb, rb, 270), (w / 2 - rt, z1 - rt, rt, 0), (-w / 2 + rt, z1 - rt, rt, 90)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            out.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return out


def loz(w, h, r, segs=8):
    return kit.rrect(0.0, DZ, w, h, r, segs)


def make():
    c = H.Asset(MOD)
    add = c.add
    shell, seam, graph = c.t(SHELL, 0.45, 0.95), c.t(SEAM, 0.40, 0.90), c.t(GRAPH, 0.30, 0.85)
    metal, liner, dark, frost = c.t(METAL, 0.40, 0.95), c.t(LINER, 0.50, 0.98), c.t(DARK, 0.30, 0.70), c.t(FROST, 0.45, 0.95)
    cyan, hot = kit.flat(CYAN, 0.80), kit.flat(HOT, 0.85)
    hx = CW / 2

    # the tank: round-fronted, a domed head; the inside is cut into its front
    P = plan(HW, D, 0.55, 0.12)
    k = lambda s: kit.scaled(P, s, about=MID)
    tank = kit.loft(UP, [(k(0.80), Z0), (k(0.93), Z0 + 0.10), (P, Z0 + 0.36), (P, Z1), (k(0.985), Z1 + 0.30), (k(0.94), Z1 + 0.55), (k(0.85), Z1 + 0.75), (k(0.70), Z1 + 0.89), (k(0.52), ZD)])
    body = c.body("Body", tank, shell, floor=liner)
    body.pocket(FA, D, arch(C0, C1, CW, 0.90, 0.20), depth=CD)
    # its foot, and the ring of light it stands over
    add("Plinth", dark, prism(UP, k(0.76), 0.0, Z0 + 0.03))
    add("NeonA_Base", cyan, prism(UP, k(0.785), 0.215, 0.32))
    # the cooling stack on its head
    mx, my = MID
    s0 = ZD - 0.10
    prof = [(0.56, s0), (0.56, s0 + 0.18)]
    for i in range(3):                                                    # three fins
        zf = s0 + 0.18 + i * 0.12
        prof += [(0.92, zf), (0.92, zf + 0.05), (0.46, zf + 0.05), (0.46, zf + 0.12)]
    prof = prof[:-1] + [(0.40, s0 + 0.47), (0.40, s0 + 0.525), (0.0, s0 + 0.525)]
    add("Stack", metal, lathe(UP, mx, my, prof, sides=24))
    add("Lit_Cap", cyan, lathe(UP, mx, my, [(0.22, s0 + 0.51), (0.22, s0 + 0.54), (0.0, s0 + 0.54)], sides=16))

    # inside: a glass cover over two frosted drawers, three frosted shelves each with a lit edge, a strip of light down each side
    y0, y1 = -D + 0.50, -D + CD - 0.02
    for z in SHELVES + (COVER, CRYO):
        name = "Cover" if z == COVER else "CryoPlate" if z == CRYO else "Shelf"
        for sx in (-1, 1):
            add("Ledge", seam, box(sx * hx - 0.06, sx * hx + 0.012, y0 + 0.04, y1, z - 0.11, z - 0.04, e=0.0))
        add(name, frost, box(-hx + 0.015, hx - 0.015, y0, y1 + 0.03, z - 0.05, z, e=0.0))
        add("Lit_Edge", hot, box(-hx + 0.03, hx - 0.03, y0 - 0.035, y0 + 0.02, z - 0.075, z + 0.014, e=0.0))
    for sx in (-1, 1):
        add("Crisper", frost, chamfer(box(sx * 0.70 - 0.66, sx * 0.70 + 0.66, y0 + 0.02, y1 - 0.02, C0 - 0.01, COVER - 0.10, e=0.0), width=0.03))
        add("CrisperGrip", seam, chamfer(box(sx * 0.70 - 0.42, sx * 0.70 + 0.42, y0 - 0.04, y0 + 0.04, COVER - 0.34, COVER - 0.22, e=0.0), width=0.015))
        add("Lit_Strip", hot, box(sx * hx - 0.03, sx * hx + 0.012, -D + 0.20, -D + 0.27, COVER + 0.30, CRYO - 0.35, e=0.0))
    # the cryo box in the head: a ring of cold light on its back wall, a block of ice
    back = D - CD
    add("Lit_Cryo", cyan, H.ring(FA, kit.ngon(0.0, CRYO + 0.45, 0.30, 20), kit.ngon(0.0, CRYO + 0.45, 0.22, 20), back - 0.01, back + 0.035))
    add("Ice", frost, chamfer(box(-1.05, -0.35, -D + 0.75, -D + 1.30, CRYO - 0.01, CRYO + 0.16, e=0.0), width=0.02))

    # the door: a white hoop; inside it three bins; a grip and a status band on its left
    d0, d1 = D - 0.006, D + 0.14
    lo, li = loz(DW, DH, DR), loz(IW, IH, IR)
    add("Door", shell, chamfer(H.ring(FA, lo, li, d0, d1), width=0.03))
    add("Door_Glow", cyan, H.ring(FA, loz(IW + 0.012, IH + 0.012, IR + 0.006), loz(IW - 0.11, IH - 0.11, IR - 0.055), d1 - 0.035, d1 + 0.02))
    for z in BINS:
        add("Door_Bin", frost, box(-IW / 2 + 0.005, IW / 2 - 0.005, -D - 0.03, -D + 0.42, z, z + 0.045, e=0.0))
        add("Door_Bin", frost, box(-IW / 2 + 0.02, IW / 2 - 0.02, -D + 0.39, -D + 0.435, z + 0.015, z + 0.24, e=0.0))
        for sx in (-1, 1):
            add("Door_Bin", frost, box(sx * (IW / 2) - 0.035, sx * (IW / 2) + 0.035, -D - 0.015, -D + 0.45, z + 0.03, z + 0.26, e=0.0))
    gx = -(DW + IW) / 4
    add("Door_Status", kit.flat(GRAPH, 0.25), chamfer(box(gx - 0.085, gx + 0.085, -d1 - 0.014, -d1 + 0.01, 4.55, 5.75, e=0.0), width=0.008))
    for pz in (3.14, 4.16):
        add("Door_Grip", metal, lathe(FA, gx, pz, [(0.04, d1 - 0.01), (0.04, d1 + 0.07), (0.0, d1 + 0.07)], sides=8))
    add("Door_Grip", metal, v1.rod((gx, -d1 - 0.062, 3.0), (gx, -d1 - 0.062, 4.3), 0.036, sides=8))

    # its canopy: tinted glass that swells out of the hoop
    k2 = lambda sx, sy: kit.scaled(li, sx, sy, about=(0.0, DZ))
    add("GlassDoor_Canopy", graph, kit.loft(FA, [(k2(1.012, 1.006), D + 0.03), (k2(1.012, 1.006), D + 0.10), (li, d1 + 0.012), (k2(0.90, 0.955), d1 + 0.10), (k2(0.66, 0.84), d1 + 0.16), (k2(0.34, 0.70), d1 + 0.185)]))
    return c.done()


def gloss(p, mask, seed=3):
    """White gloss: even, with a soft band of the room's light down it."""
    p.vary(mask, 0.010, 1.4, seed=seed)
    p.sheen(mask, (1.0, -0.5, 0.0), -1.1, 0.45, amount=0.10)


def shade(p, occlusion=0.62, light=0.14, edge=0.07):
    """Light and shadow, the shadow cool and clean (the shared shade turns white lilac)."""
    p.occlude(occlusion, tint=(0.40, 0.47, 0.55))
    p.light(amount=light)
    p.edges(0.02, edge)


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    fwd = p.facing((0, -1, 0), 0.7)
    body = H.part(p, "Body")
    front = y < -D + 0.03
    inside = body & (np.abs(x) < CW / 2 + 0.02) & (z > C0 - 0.02) & (z < C1 + 0.02) & ~front
    shell = (body & ~inside) | H.part(p, "Door")
    liner = inside | H.part(p, "Ledge", "CrisperGrip")

    gloss(p, shell)
    skin = body & ~inside
    for zs in (0.90, 6.84):                                                   # two fine seams round the tank
        jp.seam(p, skin, z, zs, width=0.008, depth=0.16)
    side = skin & (np.abs(p.N[..., 0]) > 0.8) & (z > 1.30) & (z < 2.30) & (y > -1.75) & (y < -0.45)
    jp.ribs(p, side, axis=2, pitch=0.20, colour=(0.30, 0.36, 0.42), amount=0.70)      # vent slots low on each side
    # the inside: cold white, bluer towards the back; frost in the cryo box
    p.vary(liner, 0.012, 0.8, seed=5)
    p.tint(inside, (0.84, 0.93, 0.99), 0.25)
    cryo = inside & (z > CRYO - 0.02)
    if cryo.any():
        P = p.P[cryo]
        n = jp.noise(P, 0.18, 6)
        fr = np.clip(0.35 + 0.5 * np.clip(1 - (C1 - P[:, 2]) / 0.5, 0, 1) + 0.6 * (n - 0.5), 0, 1)
        col = np.array([0.66, 0.82, 0.93])[None, :] * (1 - fr[:, None]) + np.array([0.96, 0.99, 1.0])[None, :] * fr[:, None]
        p.colour[cryo] = np.clip(col, 0, 1)
    frosted = H.part(p, "Shelf", "Cover", "CryoPlate", "Crisper", "Ice", "Door_Bin")
    p.vary(frosted, 0.03, 0.5, seed=8)
    p.tint(H.part(p, "Crisper") & (z > COVER - 0.24), (1.0, 1.0, 1.0), 0.4)
    # the canopy: tinted glass, lighter towards its head, two streaks of the room down it
    can = H.part(p, "GlassDoor_Canopy")
    if can.any():
        P = p.P[can]
        v = np.clip((P[:, 2] - 0.8) / 6.2, 0, 1)
        t = P[:, 0] + 0.22 * P[:, 2]
        streak = np.clip(1 - np.abs(t - 0.35) / 0.30, 0, 1) * 0.20 + np.clip(1 - np.abs(t - 1.05) / 0.09, 0, 1) * 0.16
        col = np.array([0.05, 0.11, 0.15])[None, :] + (np.array([0.16, 0.30, 0.36]) - np.array([0.05, 0.11, 0.15]))[None, :] * v[:, None]
        back_ = p.N[can][:, 1] > 0.3                                          # its inner face stays plain
        col = np.clip(col + np.where(back_, 0.0, streak)[:, None] * np.array([0.70, 0.88, 1.0]), 0, 1)
        p.colour[can] = col
    p.fill(H.part(p, "Door_Grip", "Stack"), (0.80, 0.83, 0.86))
    stack = H.part(p, "Stack")
    p.tint(stack & (np.abs(p.N[..., 2]) < 0.3) & (np.hypot(x - MID[0], y - MID[1]) < 0.50), (0.45, 0.52, 0.58), 0.8)      # the core between the fins falls dark
    H.jobs(p, c, "colour")

    shade(p)
    p.edges(0.016, 0.25, mask=H.part(p, "Door_Grip", "Stack"))

    status = H.part(p, "Door_Status")
    lit = H.lit(p) | H.part(p, "Door_Glow")
    p.colour[lit] = p.base[lit]
    p.fill(H.part(p, "Lit_Edge", "Lit_Strip"), (0.90, 0.98, 1.0))
    face = status & fwd                                                       # the status band: six marks, four of them lit
    if face.any():
        P = p.P[face]
        u = (P[:, 2] - 4.61) / (1.08 / 6)
        k = np.floor(u)
        mark = (np.abs(u - k - 0.5) < 0.34) & (k >= 0) & (k < 6) & (np.abs(P[:, 0] + (DW + IW) / 4) < 0.05)
        col = p.colour[face]
        col[mark & (k < 4)] = np.array([0.35, 0.92, 1.0])
        col[mark & (k >= 4)] = np.array([0.08, 0.26, 0.32])
        p.colour[face] = col
    H.jobs(p, c, "lit")
    rest = ~lit & ~status
    p.spill(H.part(p, "Lit_Strip", "Lit_Edge"), (0.80, 0.96, 1.0), radius=2.4, amount=0.45, onto=rest & (inside | frosted | H.part(p, "Ledge", "CrisperGrip")), points=500)
    p.spill(H.part(p, "Lit_Cryo"), (0.30, 0.90, 1.0), radius=1.2, amount=0.60, onto=rest & (cryo | H.part(p, "CryoPlate", "Ice")), points=200)
    p.spill(H.part(p, "Door_Glow"), (0.30, 0.90, 1.0), radius=0.26, amount=0.45, onto=rest & H.part(p, "Door", "GlassDoor_Canopy"), points=500)
    p.spill(H.part(p, "NeonA_Base"), (0.30, 0.90, 1.0), radius=0.50, amount=0.50, onto=rest & (shell | H.part(p, "Plinth")), points=300)
    p.spill(H.part(p, "Lit_Cap"), (0.30, 0.90, 1.0), radius=0.30, amount=0.45, onto=rest & stack, points=100)
