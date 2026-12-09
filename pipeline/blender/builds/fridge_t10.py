"""Fridge tier 10 (C77): the cosmic kitchen's fridge, a nebula vault.

A tall arched cabinet of midnight-indigo enamel sown with stars, shut by one great door framed in
gold. The door is opened by a gold vault wheel; round the wheel, on a gold orbit, ride the eight
phases of the moon in pearl, full at the top and new at the bottom; in the arch above hangs a
pearl crescent. A gold star stands on the crown. Inside is the cold of space: a pale blue-white
liner lit by a strip of cold light down each side, its back wall a nebula with a crescent lamp in it, three
glass shelves edged in gold, two salad drawers under a glass cover, and at the bottom, under a
frosted pane, the freezer: a shelf and a drawer rimmed with frost.

What matters, in order: the arch with its gold frame and the wheel in its ring of moons (what it
is, from across the room), the star-sown indigo and the constellation line low on the door (the
kitchen it belongs to), the cold lit inside (the game's use of it).

The front is at -Y, the back flat against the wall at y = 0; 3.7 wide in the 4.0 slot, 2.84 deep
with its wheel, 7.85 to the crown of the arch (8.4 with the star). The door hinges at its right
edge and opens to 100 degrees without leaving the slot.
"""
import math
import sys

import numpy as np

import oven_t10 as O
import props_v1 as H
from oven_t10 import EMBER, FIRE, GLASSC, GOLDC, ICE, INDIGO, LINER, LZ, MOON, SHADOW, ball, circle, crescent, star  # noqa: F401
from props_v1 import FA, UP, Frame, box, chamfer, jp, kit, lathe, prism, rect, ring, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "fridges", "fridge-tier-10-v1", "FRIDGE10", 8.45
NEON = {"A": (196, 230, 255)}
HW, ZS, RZ = 1.85, 6.25, 1.60                                   # half the width, where the arch springs, its rise
D, DD = 2.40, 2.56                                              # the carcass's front and the door's face, as depths towards -Y
C0, C1, CW, CD = 0.60, 7.00, 3.10, 2.00                         # the inside: floor, roof, width, depth
PLATE, PANE = 1.25, 2.10                                        # the freezer's shelf; the frosted pane over the freezer
COVER = 2.92                                                    # the glass over the salad drawers
SHELVES = (3.97, 5.02, 6.07)
BINS = (3.20, 4.40, 5.60)
WHEEL, ORBIT, MOONR = (0.0, 3.95), 1.34, 0.215                  # the wheel's middle; the moons' orbit; a moon's radius
CRES = (0.0, 6.62, 0.60)                                        # the crescent in the arch
HINGE = (HW - 0.02, -D, 0.0)
MOVING = {"Door": dict(parts=["Door*"], at=HINGE, axis=(0, 0, 1), open=95, range=(0, 100), note="the one door; hinged on the right")}
ATTACH = {**{f"Shelf{i + 1}": dict(at=(0.0, -1.20, z + 0.012), yaw=0.0, note="on a glass shelf; 3.0 wide, 1.45 deep, 0.9 clear") for i, z in enumerate(SHELVES)},
          "Crisper": dict(at=(0.0, -1.20, COVER + 0.012), yaw=0.0, note="on the glass over the salad drawers; 0.95 clear"),
          **{f"Door{i + 1}": dict(at=(0.0, -2.12, z + 0.05), yaw=0.0, note="in a bin of FRIDGE10_Door (given with the door shut; it moves with the door)") for i, z in enumerate(BINS)},
          "Freezer": dict(at=(0.0, -1.20, PLATE + 0.012), yaw=0.0, note="on the freezer's shelf, under the frosted pane; 0.8 clear")}
WEIGHTS = {"Body": 0.7, "Door": 1.4, "Door_Moon": 1.6, "Hoop": 0.5, "Foot": 0.4, "Door_Crescent": 1.4, "Door_Liner": 0.45, "Door_Bin": 0.45, "Shelf": 0.35, "Cover": 0.35, "Pane": 0.4,
           "Crisper": 0.6, "Cold_Drawer": 0.6, "Cold_Plate": 0.35, "Plinth": 0.25, "Ledge": 0.3}
INFO = dict(tier=10, name="Nebula vault fridge", category="fridge", slot="4.0 x 2.9; 7.85 tall (8.4 with its star)",
            notes="FRIDGE10_Door turns about the vertical axis at its right edge (0 to 100 degrees). Inside 3.1 wide, 2.0 deep: three glass shelves, "
                  "the glass over the salad drawers, and the freezer's shelf at the bottom. FRIDGE10_NeonGlowA is the crescent lamp on the back wall.")
VIEWS = [("front left", (-0.7, -1.0, 0.35)), ("front right", (0.8, -1.0, 0.3)), ("side", (-1.0, -0.25, 0.25)), ("above", (-0.3, -0.7, 1.2))]
PHASES = (0.5, 0.625, 0.75, 0.875, 0.0, 0.125, 0.25, 0.375)     # clockwise from the top


def arch(hw, z0, zs, rz, n=28):
    """A front outline: straight sides from z0 to zs, a half ellipse over them. Counter-clockwise."""
    return [(-hw, z0), (hw, z0)] + [(hw * math.cos(math.pi * k / n), zs + rz * math.sin(math.pi * k / n)) for k in range(n + 1)]


def moons():
    for k, ph in enumerate(PHASES):
        a = math.pi / 2 - 2 * math.pi * k / 8
        yield WHEEL[0] + ORBIT * math.cos(a), WHEEL[1] + ORBIT * math.sin(a), ph


def make():
    c = H.Asset(MOD)
    add = c.add
    indigo, gold_, dark = c.t(INDIGO, 0.22, 0.72), c.t(GOLDC, 0.45, 0.95), c.t(SHADOW, 0.3, 0.8)
    liner, glass, frost, pearl = c.t(LINER, 0.55, 0.98), c.t(GLASSC, 0.50, 0.95), c.t(ICE, 0.35, 0.90), c.t(MOON, 0.55, 0.98)
    hx = CW / 2

    # the cabinet: an arched carcass on a recessed plinth; the inside cut into its front
    add("Plinth", dark, box(-HW + 0.06, HW - 0.06, -2.26, -0.05, 0.0, 0.37, e=0.0))
    body = c.body("Body", chamfer(prism(FA, arch(HW, 0.34, ZS, RZ), 0.0, D), width=0.02), indigo, floor=liner)
    body.pocket(FA, D, rect(0, (C0 + C1) / 2, CW, C1 - C0), depth=CD)

    for d in (0.10, D - 0.36):                                      # two gold hoops round the cabinet, and a gold foot rail
        add("Hoop", gold_, ring(FA, arch(HW + 0.028, 0.36, ZS, RZ + 0.028, 32), arch(HW - 0.05, 0.38, ZS, RZ - 0.05, 32), d, d + 0.16))
    add("Foot", gold_, chamfer(box(-HW - 0.035, HW + 0.035, -D + 0.03, -0.02, 0.30, 0.44, e=0.0), width=0.015))
    # the crown: a gold star on a short stem
    fs = Frame((0.0, -1.20, 0.0), (0, -1, 0))
    add("Crown", gold_, lathe(UP, 0.0, -1.20, [(0.13, ZS + RZ - 0.03), (0.13, ZS + RZ + 0.03), (0.045, ZS + RZ + 0.08), (0.045, ZS + RZ + 0.20), (0.0, ZS + RZ + 0.20)], sides=12))
    add("Crown", gold_, prism(fs, star(0.0, ZS + RZ + 0.36, 0.25, points=4, waist=0.34), -0.03, 0.03))

    # inside: glass shelves on ledges, each edged in gold; salad drawers under a glass cover; the freezer under a frosted pane
    y0, y1 = -D + 0.50, -D + CD - 0.02
    for z in SHELVES + (COVER, PANE):
        name = "Cover" if z == COVER else "Pane" if z == PANE else "Shelf"
        for sx in (-1, 1):
            add("Ledge", liner, box(sx * hx - 0.06, sx * hx + 0.012, y0 + 0.04, y1, z - 0.11, z - 0.04, e=0.0))
        add(name, frost if z == PANE else glass, box(-hx + 0.015, hx - 0.015, y0, y1 + 0.03, z - 0.05, z, e=0.0))
        add("ShelfTrim", gold_, box(-hx + 0.03, hx - 0.03, y0 - 0.035, y0 + 0.02, z - 0.075, z + 0.014, e=0.0))
    for sx in (-1, 1):
        add("Crisper", frost, chamfer(box(sx * 0.78 - 0.74, sx * 0.78 + 0.74, y0 + 0.02, y1 - 0.02, PANE - 0.01, COVER - 0.10, e=0.0), width=0.03))
        add("Grip", gold_, chamfer(box(sx * 0.78 - 0.45, sx * 0.78 + 0.45, y0 - 0.04, y0 + 0.04, COVER - 0.36, COVER - 0.25, e=0.0), width=0.015))
        add("Lit_Strip", kit.flat(ICE, 0.95), box(sx * hx - 0.03, sx * hx + 0.012, -D + 0.20, -D + 0.27, COVER + 0.20, C1 - 0.25, e=0.0))
    add("Cold_Drawer", frost, chamfer(box(-hx + 0.05, hx - 0.05, -D + 0.42, -D + CD - 0.04, C0 - 0.01, PLATE - 0.12, e=0.0), width=0.03))
    add("Grip", gold_, chamfer(box(-0.65, 0.65, -D + 0.36, -D + 0.44, PLATE - 0.36, PLATE - 0.25, e=0.0), width=0.015))
    add("Cold_Plate", liner, box(-hx - 0.012, hx + 0.012, -D + 0.40, -D + CD + 0.012, PLATE - 0.05, PLATE, e=0.0))
    back = D - CD
    add("NeonA_Lamp", kit.flat(ICE, 0.95), prism(FA, crescent(0.0, (SHELVES[2] + C1) / 2 + 0.03, 0.36, turn=20), back - 0.012, back + 0.045))

    # the door: an arched slab framed in gold; a pearl crescent in the arch; the wheel in its ring of moons; liner and bins behind
    d0 = D - 0.006
    add("Door", indigo, chamfer(prism(FA, arch(HW - 0.02, 0.44, ZS, RZ - 0.02), d0, DD), width=0.022))
    add("Door_Trim", gold_, ring(FA, arch(HW - 0.13, 0.55, ZS, RZ - 0.13), arch(HW - 0.215, 0.635, ZS, RZ - 0.215), DD - 0.012, DD + 0.032))
    add("Door_Crescent", pearl, chamfer(prism(FA, crescent(CRES[0], CRES[1], CRES[2], turn=24), DD - 0.012, DD + 0.05), width=0.015))
    add("Door_Orbit", gold_, ring(FA, circle(WHEEL[0], WHEEL[1], ORBIT + 0.02, 56), circle(WHEEL[0], WHEEL[1], ORBIT - 0.02, 56), DD - 0.012, DD + 0.02))
    for mx, mz, _ in moons():
        add("Door_Moon", pearl, lathe(FA, mx, mz, [(MOONR, DD - 0.012), (MOONR, DD + 0.024), (MOONR * 0.72, DD + 0.05), (0.0, DD + 0.062)], sides=18))
    wx, wz = WHEEL
    add("Door_Hub", gold_, lathe(FA, wx, wz, [(0.44, DD - 0.012), (0.44, DD + 0.04), (0.24, DD + 0.08), (0.24, DD + 0.205), (0.30, DD + 0.225), (0.30, DD + 0.255), (0.17, DD + 0.262)], sides=20))
    add("Door_Gem", pearl, lathe(FA, wx, wz, [(0.185, DD + 0.245), (0.15, DD + 0.285), (0.0, DD + 0.305)], sides=16, soft=True))
    add("Door_Wheel", gold_, ring(FA, circle(wx, wz, 0.84, 40), circle(wx, wz, 0.715, 40), DD + 0.125, DD + 0.215))
    for k in range(6):
        a = math.pi / 6 + math.pi * k / 3
        ca, sa = math.cos(a), math.sin(a)
        add("Door_Wheel", gold_, v1.rod((wx + 0.17 * ca, -DD - 0.17, wz + 0.17 * sa), (wx + 0.74 * ca, -DD - 0.17, wz + 0.74 * sa), 0.045, sides=8))
        add("Door_Wheel", gold_, ball((wx + 0.94 * ca, -DD - 0.17, wz + 0.94 * sa), 0.095, sides=10, n=5))
        add("Door_Wheel", gold_, v1.rod((wx + 0.82 * ca, -DD - 0.17, wz + 0.82 * sa), (wx + 0.92 * ca, -DD - 0.17, wz + 0.92 * sa), 0.04, sides=6))
    for z in (1.10, 3.95, 6.00):                                    # hinge barrels down the right edge
        add("Door_Hinge", gold_, lathe(UP, HW - 0.035, -DD + 0.03, [(0.05, z - 0.20), (0.05, z + 0.20), (0.0, z + 0.20)], sides=8))
    add("Door_Kick", gold_, chamfer(box(-HW + 0.215, HW - 0.215, -DD - 0.03, -DD + 0.012, 0.635, 0.80, e=0.0), width=0.012))
    add("Door_Liner", liner, chamfer(prism(FA, kit.rrect(0, (C0 + C1) / 2, CW - 0.14, C1 - C0 - 0.16, 0.08, 2), D - 0.12, D + 0.01), width=0.02))
    for z in BINS:
        add("Door_Bin", liner, box(-1.40, 1.40, -D + 0.10, -D + 0.46, z, z + 0.05, e=0.0))
        for sx in (-1, 1):
            add("Door_Bin", liner, box(sx * 1.40 - 0.03, sx * 1.40 + 0.03, -D + 0.108, -D + 0.452, z + 0.01, z + 0.36, e=0.0))
        add("Door_BinFront", glass, box(-1.39, 1.39, -D + 0.43, -D + 0.47, z + 0.02, z + 0.335, e=0.0))
        add("Door_BinRail", gold_, box(-1.41, 1.41, -D + 0.412, -D + 0.488, z + 0.30, z + 0.35, e=0.0))
    return c.done()


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    fwd = p.facing((0, -1, 0), 0.8)
    body, door = H.part(p, "Body"), H.part(p, "Door")
    front = y < -D + 0.03
    inside = body & (np.abs(x) < CW / 2 + 0.02) & (z > C0 - 0.02) & (z < C1 + 0.02) & ~front
    liner = inside | H.part(p, "Door_Liner", "Door_Bin", "Ledge", "Cold_Plate")
    back = door & p.facing((0, 1, 0), 0.8)

    # the enamel and its stars; the constellation line crosses the door low down, edge to edge
    O.enamel(p, (body & ~inside) | (door & ~back), seed=5)
    face = door & fwd
    O.inlay(p, face, x, z, [(-2.0, LZ), (-1.10, LZ), (-0.55, 2.02), (0.20, 1.72), (0.62, 1.16), (1.25, LZ), (2.0, LZ)])
    for sx, sz, r in ((-1.05, 5.55, 0.10), (1.12, 5.72, 0.075), (-1.18, 2.52, 0.07), (1.30, 2.35, 0.09), (0.95, 7.05, 0.07), (-0.80, 7.20, 0.085)):
        O.spark(p, face, x, z, sx, sz, r)
    # the door's back: pale, a grey seal round the opening
    p.fill(back, (0.90, 0.93, 0.97))
    seal = back & (np.abs(x) < CW / 2 + 0.12) & (z > C0 - 0.12) & (z < C1 + 0.12)
    p.fill(seal, (0.50, 0.54, 0.62))
    # the moons, each in its phase; the crescent
    m = H.part(p, "Door_Moon")
    for mx, mz, ph in moons():
        O.moon(p, m, x, z, mx, mz, MOONR - 0.012, ph)
    cres = H.part(p, "Door_Crescent", "Door_Gem")
    if cres.any():
        P = p.P[cres]
        maria = jp.noise(P, 0.30, 5)
        p.colour[cres] = np.clip(np.array([0.97, 0.94, 0.84])[None, :] * (1.0 - 0.12 * (maria > 0.62))[:, None], 0, 1)
    # the liner: a cold, pale blue-white, bluer towards the back; frost round the freezer
    p.vary(liner, 0.012, 0.8, seed=5)
    p.fill(liner, (0.84, 0.92, 1.0), 0.55)
    p.tint(inside, (0.72, 0.88, 1.0), 0.20)
    cold = inside & (z < PANE)
    if cold.any():
        P = p.P[cold]
        edge_ = np.minimum(CW / 2 - np.abs(P[:, 0]), np.minimum(P[:, 2] - C0, PANE - P[:, 2]))
        mouth = np.clip(1 - (P[:, 1] + D) / 0.7, 0, 1)
        fr = np.clip(0.25 + 0.7 * mouth + 0.5 * np.clip(1 - edge_ / 0.25, 0, 1) + 0.6 * (jp.noise(P, 0.18, 6) - 0.5), 0, 1)
        p.colour[cold] = np.clip(np.array([0.66, 0.80, 0.95])[None, :] * (1 - fr[:, None]) + np.array([0.97, 0.99, 1.0])[None, :] * fr[:, None], 0, 1)
    # the back wall above the freezer: a nebula, pale cloud in deep blue, its own stars
    wall = inside & p.facing((0, -1, 0), 0.8) & (y > -D + CD - 0.06) & (z > PANE)
    if wall.any():
        P = p.P[wall]
        cloud = np.clip((jp.noise(P, 1.3, 31) * 0.65 + jp.noise(P, 0.45, 32) * 0.35 - 0.36) / 0.34, 0, 1)
        core = np.clip((cloud - 0.72) / 0.28, 0, 1)[:, None]
        col = np.array([0.05, 0.09, 0.27])[None, :] * (1 - cloud[:, None]) + np.array([0.22, 0.46, 0.84])[None, :] * cloud[:, None]
        p.colour[wall] = np.clip(col * (1 - core) + np.array([0.82, 0.94, 1.0])[None, :] * core, 0, 1)
        O.starfield(p, wall, cell=0.36, density=0.6, seed=33, size=1.2, colour=(0.92, 0.97, 1.0))
    edge = H.part(p, "Shelf", "Cover", "Pane") & (y < -D + 0.56)
    p.fill(edge, (0.90, 0.96, 1.0), 0.5)
    frosted = H.part(p, "Crisper", "Cold_Drawer", "Pane")
    p.vary(frosted, 0.03, 0.5, seed=8)
    O.gold(p, H.part(p, "Crown", "ShelfTrim", "Grip", "Door_Trim", "Door_Orbit", "Door_Hub", "Door_Wheel", "Door_Hinge", "Door_Kick", "Door_BinRail", "Hoop", "Foot"))
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.66, light=0.16, edge=0.08)
    p.edges(0.02, 0.30, mask=H.part(p, "Crown", "Hoop", "Door_Trim", "Door_Orbit", "Door_Hub", "Door_Wheel", "Door_Hinge", "Door_Kick"))

    lit = H.lit(p)
    p.colour[lit] = p.base[lit]
    H.jobs(p, c, "lit")
    rest = ~lit
    glass = H.part(p, "Shelf", "Cover", "Door_BinFront")
    p.spill(H.part(p, "Lit_Strip"), (0.86, 0.95, 1.0), radius=3.0, amount=0.50, onto=rest & ((inside & ~wall) | glass | H.part(p, "Ledge", "Crisper")), points=400)
    p.spill(H.part(p, "NeonA_Lamp"), (0.80, 0.93, 1.0), radius=0.8, amount=0.55, onto=rest & inside, points=120)
