"""Desk tier 1, fourth version (C87): the door desk. A revision candidate built beside the
approved `desk-tier-01-v3`, which it does not touch.

Comically rubbish, and told by its construction: the top is an old teal interior door laid flat,
its brass knob still on it, standing on two stacked yellow milk crates at one end and at the
other on a sawhorse that is too short, made up with phone books. A plank is nailed over a crack.
The equipment is a fat yellowed tube monitor on two pizza boxes with tape across a corner of its
screen, a keyboard with keys missing, a mouse on a scrap of cardboard, and a cup of noodles.

The user sits at -Y; the wall is +Y. The origin is on the floor under the middle of the top.
Equipment parts are `G_*` and leave as their own mesh (`DESK01v4_Gear`) sharing the texture.
"""
import math
import sys

import numpy as np

import desk_v3_parts as E          # the desks' keyboard and mouse (read only)
import props_v1 as H
from props_v1 import FA, UP, box, chamfer, jp, kit, prism, rect, ring, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "desks", "desk-tier-01-v4", "DESK01v4", 5.2
TEAL, YELLOW, CARD, TAPE, PURPLE, ORANGE = (H.X[i] for i in range(6))
TOP, THICK = 2.95, 0.22
UNDER = TOP - THICK
DX0, DX1, DY = -3.25, 3.55, 1.55                # the door: it overhangs its supports unevenly
CRATE = (-2.35, 0.0, 1.75, 1.55)                # the crates: centre x, y; width, depth
HORSE = 2.45                                    # the sawhorse's beam, along y at this x
MX, MY = -0.25, 0.80                            # the monitor
BASE = TOP + 0.24                               # the top of the pizza boxes
ZC = BASE + 1.02                                # the middle of the monitor's face
WEIGHTS = {"G_Screen": 2.6, "Door": 1.5, "G_Keys": 2.2, "G_Kb": 1.2, "Crate": 0.8, "Leg": 0.7, "Beam": 0.7}
MOVING = {"Gear": dict(parts=["G_*"], place=(0.0, 0.0, 0.0))}
ATTACH = {"PC": dict(at=(2.6, 0.6, TOP), yaw=0.0, note="a PC stands here, on the door over the sawhorse"),
          "Chair": dict(at=(0.0, -2.6, 0.0), yaw=0.0, note="the chair's origin; the sitter looks to +Y")}
INFO = dict(tier=1, name="Door desk", category="desk",
            notes="An old teal door on milk crates and a short sawhorse made up with phone books; a taped-up tube monitor on pizza boxes.")
WITH = [dict(slug="desk-tier-01-v3", at=(9.0, 0.0, 0.0))]
VIEWS_WITH = [("beside the approved tier 1", (-0.25, -1.0, 0.5)), ("from the wall side", (0.3, 1.0, 0.5))]
VIEWS = [("the user's side", (-0.6, -1.0, 0.5)), ("right", (0.8, -1.0, 0.45)), ("from the wall", (-0.7, 1.0, 0.5)), ("side", (-1.0, -0.15, 0.25)),
         ("above", (0.0, -0.45, 1.3)), ("far", (-0.5, -1.0, 0.4))]


def R(cx, cy, w, h, deg=0.0, ox=0.0, oy=0.0):
    """A rectangle w by h whose middle is (ox, oy) from (cx, cy), the whole turned `deg` about (cx, cy)."""
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    pts = [(ox - w / 2, oy - h / 2), (ox + w / 2, oy - h / 2), (ox + w / 2, oy + h / 2), (ox - w / 2, oy + h / 2)]
    return [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts]


def crate(c, z0, deg, paint, dark):
    """A plastic milk crate: three bands round four corner posts, a floor, a post in each long side."""
    cx, cy, w, d = CRATE
    h, t = 1.30, 0.10
    for a, b, grow in ((0.0, 0.20, 0.0), (0.56, 0.76, 0.0), (1.06, h, 0.05)):
        c.add("Crate", paint, ring(UP, R(cx, cy, w + grow, d + grow, deg), R(cx, cy, w - 2 * t, d - 2 * t, deg), z0 + a, z0 + b))
    c.add("Crate", dark, prism(UP, R(cx, cy, w - 0.06, d - 0.06, deg), z0 + 0.03, z0 + 0.09))
    for sx in (-1, 1):
        for sy in (-1, 1):
            c.add("Crate", paint, prism(UP, R(cx, cy, 0.26, 0.26, deg, sx * (w / 2 - 0.08), sy * (d / 2 - 0.08)), z0 + 0.01, z0 + h - 0.02))
    for sy in (-1, 1):
        c.add("Crate", paint, prism(UP, R(cx, cy, 0.22, 0.14, deg, 0.0, sy * (d / 2 - 0.02)), z0 + 0.01, z0 + h - 0.02))


def make():
    c = H.Asset(MOD)
    add = c.add
    teal = c.t(TEAL, 0.45, 0.92)
    yellow, yellow_d = c.t(YELLOW, 0.40, 0.95), kit.flat(YELLOW, 0.30)
    pine, pine_d = c.t(H.PINE, 0.40, 0.90), c.t(H.PINE, 0.25, 0.70)
    card, card_d = kit.flat(CARD, 0.75, top=0.12), kit.flat(CARD, 0.50, top=0.10)
    tape = kit.flat(TAPE, 0.80, top=0.10)
    steel = kit.flat(H.STEEL, 0.75, top=0.12)
    gold = kit.flat(H.GOLD, 0.80, top=0.15)
    beige, beige_d = c.t(H.BEIGE, 0.50, 0.95), c.t(H.BEIGE, 0.30, 0.70)

    # the top: a door, with its knob (both sides of it) and its hinges
    add("Door", teal, chamfer(prism(UP, R(0, 0, DX1 - DX0, 2 * DY, 0.0, (DX0 + DX1) / 2, 0.0), UNDER, TOP), width=0.03))
    kx, ky = 3.05, -1.05
    add("Knob", gold, kit.lathe(UP, kx, ky, [(0.24, TOP - 0.01), (0.24, TOP + 0.05), (0.10, TOP + 0.05), (0.10, TOP + 0.20), (0.22, TOP + 0.26),
                                             (0.27, TOP + 0.40), (0.20, TOP + 0.52), (0.0, TOP + 0.54)], sides=10))
    add("Knob", gold, kit.lathe(UP, kx, ky, [(0.0, UNDER - 0.50), (0.20, UNDER - 0.48), (0.27, UNDER - 0.36), (0.22, UNDER - 0.22), (0.10, UNDER - 0.16),
                                             (0.10, UNDER - 0.04), (0.24, UNDER - 0.04), (0.24, UNDER + 0.01)], sides=10))
    for hx in (-1.9, 1.5):
        add("Hinge", steel, prism(FA, rect(hx, TOP - 0.11, 0.55, 0.19), DY - 0.01, DY + 0.035))
        add("Hinge", steel, v1.rod((hx - 0.24, -DY - 0.03, TOP + 0.005), (hx + 0.24, -DY - 0.03, TOP + 0.005), 0.055, sides=6))
    # a plank nailed over a crack, not straight
    add("Patch", pine, chamfer(prism(UP, R(-2.45, 1.02, 1.55, 0.44, 17.0), TOP - 0.01, TOP + 0.085), width=0.02))
    for ox in (-0.58, 0.55):
        nx, ny = R(-2.45, 1.02, 0.01, 0.01, 17.0, ox, 0.06 if ox < 0 else -0.05)[0]
        add("Bolt", steel, H.bolt(UP, nx, ny, TOP + 0.085, r=0.055, sides=6))

    # one end: two milk crates, the upper one askew, and a folded card to make up the height
    crate(c, 0.0, 0.0, yellow, yellow_d)
    crate(c, 1.29, 9.0, yellow, yellow_d)
    add("Shim", card_d, prism(UP, R(CRATE[0], CRATE[1], 1.2, 0.9, -12.0), 2.58, UNDER + 0.01))

    # the other end: a sawhorse that is too short, and phone books
    add("Beam", pine, box(HORSE - 0.20, HORSE + 0.20, -1.32, 1.32, 1.32, 1.62, e=0.03))
    for sy in (-1, 1):
        y = sy * 1.02
        for sx in (-1, 1):
            leg = [(HORSE + sx * 0.02, 1.50), (HORSE + sx * 0.26, 1.50), (HORSE + sx * 0.84, 0.0), (HORSE + sx * 0.60, 0.0)]
            add("Leg", pine_d, prism(FA, H.ccw(leg), -y - 0.11, -y + 0.11))
        add("Leg", pine, box(HORSE - 0.52, HORSE + 0.52, y + sy * 0.10, y + sy * 0.17, 0.62, 0.82, e=0.0))
    z = 1.61
    for (w, d, deg, cover), dy in zip(((1.45, 1.10, 8.0, PURPLE), (1.30, 1.00, -11.0, ORANGE), (1.50, 1.12, 4.0, YELLOW), (1.20, 0.95, 14.0, PURPLE),
                                       (1.40, 1.05, -6.0, ORANGE)), (0.10, -0.05, 0.05, -0.08, 0.04)):
        t = 0.226
        add("Pages", kit.flat(H.WHITE, 0.80), prism(UP, R(HORSE, dy, w - 0.08, d - 0.08, deg), z + 0.02, z + t - 0.02))
        col = kit.flat(cover, 0.75, top=0.10)
        add("Book", col, prism(UP, R(HORSE, dy, w, d, deg), z, z + 0.04))
        add("Book", col, prism(UP, R(HORSE, dy, w, d, deg), z + t - 0.045, z + t - 0.005))
        add("Book", col, prism(UP, R(HORSE, dy, 0.09, d + 0.03, deg, -w / 2 + 0.025, 0.0), z + 0.02, z + t - 0.025))
        z += t

    # ---- the equipment (G_*)
    # two pizza boxes, and on them a fat tube monitor with tape over a cracked corner
    add("G_Pizza", card, prism(UP, R(MX, MY, 2.15, 2.05, 5.0), TOP - 0.01, TOP + 0.125))
    add("G_Pizza", card_d, prism(UP, R(MX, MY, 2.10, 2.0, -7.0), TOP + 0.115, BASE))
    add("G_Crt", beige_d, box(MX - 0.62, MX + 0.62, MY - 0.45, MY + 0.55, BASE - 0.01, BASE + 0.14, e=0.04))
    add("G_Crt", beige, box(MX - 1.08, MX + 1.08, MY - 0.72, MY - 0.05, BASE + 0.12, BASE + 1.92, e=0.07, top=0.05))
    add("G_Crt", beige_d, kit.loft(FA, [(rect(MX, ZC - 0.10, 1.25, 1.05), -(MY + 0.92)), (rect(MX, ZC, 2.02, 1.66), -(MY - 0.06))]))
    fy = MY - 0.72                                                         # the face of the monitor
    add("G_Screen", kit.flat(H.GRAPHITE, 0.5), prism(FA, kit.rrect(MX, ZC + 0.10, 1.74, 1.34, 0.16, 3), -fy - 0.01, -fy + 0.035))
    c.picture("lit", "G_Screen", FA, MX, ZC + 0.10, 1.74, 1.34, "screen", depth=-fy + 0.035, tol=0.01, cos=0.9)
    add("G_Knob", beige_d, v1.rod((MX + 0.80, fy + 0.01, BASE + 0.25), (MX + 0.80, fy - 0.05, BASE + 0.25), 0.07, sides=8))
    for i, deg in enumerate((38.0, -42.0)):
        add("G_Tape", tape, prism(FA, R(MX + 0.52, ZC - 0.30, 0.95, 0.20, deg), -fy + 0.03 + 0.012 * i, -fy + 0.05 + 0.012 * i))
    # a keyboard with keys missing (in its picture), one of them lying beside it; a mouse on a scrap of card
    E.keyboard(c, MX, -0.88, TOP, w=2.7, d=1.0, layout="75", pic="keys", case=beige_d, caps=kit.flat(H.BEIGE, 0.9), key=0.08, back=0.30)
    add("G_Cap", kit.flat(H.BEIGE, 0.9, top=0.1), prism(UP, R(1.28, -0.28, 0.15, 0.15, 25.0), TOP - 0.005, TOP + 0.08))
    add("G_Scrap", card, prism(UP, H.ccw([(1.45, -1.42), (2.62, -1.36), (2.50, -0.52), (1.95, -0.36), (1.50, -0.50)]), TOP - 0.005, TOP + 0.035))
    E.mouse(c, 2.0, -0.90, TOP + 0.035, yaw=-12.0, body=beige, wheel=kit.flat(H.GRAPHITE, 0.6))
    # a cup of noodles with a fork in it
    nx, ny = -2.55, -0.75
    add("G_Cup", kit.flat(H.WHITE, 0.85, top=0.1), kit.lathe(UP, nx, ny, [(0.21, TOP - 0.01), (0.31, TOP + 0.56), (0.35, TOP + 0.56), (0.35, TOP + 0.62),
                                                                         (0.27, TOP + 0.62), (0.25, TOP + 0.55), (0.0, TOP + 0.55)], sides=10))
    add("G_Fork", steel, v1.rod((nx + 0.05, ny, TOP + 0.52), (nx + 0.36, ny + 0.16, TOP + 1.12), 0.035, sides=6))
    return c.done()


def paint(p, c):
    door = H.part(p, "Door")
    top = door & (p.N[..., 2] > 0.8)
    x, y = p.P[..., 0], p.P[..., 1]
    p.vary(door, 0.03, 1.0, seed=3)
    for xa, xb in ((DX0 + 0.42, -0.25), (0.35, DX1 - 0.42)):               # two panels, as painted grooves, a shade darker inside
        inside = top & (x > xa) & (x < xb) & (np.abs(y) < 1.12)
        p.tint(inside, (0.78, 0.86, 0.86), 0.5)
        for v in (xa, xb):
            jp.seam(p, top & (np.abs(y) < 1.13), x, v, width=0.03, depth=0.38)
        for v in (-1.12, 1.12):
            jp.seam(p, top & (x > xa - 0.01) & (x < xb + 0.01), y, v, width=0.03, depth=0.38)
    jp.seam(p, top & (y > 0.2) & (x < -1.6), x + 0.25 * (y - 1.0), -2.40, width=0.022, depth=0.55)      # the crack under the plank
    p.chip(door, (0.80, 0.62, 0.40), width=0.045, cell=0.32, seed=5, amount=0.8)
    H.wood(p, H.part(p, "Patch", "Beam", "Leg"), axis=1, seed=6, lines=2.2, strength=0.30)
    p.vary(H.part(p, "Crate"), 0.03, 1.0, seed=7)
    p.vary(H.part(p, "G_Pizza", "G_Scrap", "Shim"), 0.05, 1.0, seed=8)
    pages = H.part(p, "Pages")
    p.vary(pages, 0.05, 1.0, seed=9)
    cup = H.part(p, "G_Cup")
    band = cup & (p.P[..., 2] > TOP + 0.16) & (p.P[..., 2] < TOP + 0.40) & (np.abs(p.N[..., 2]) < 0.5)
    p.colour[band] = np.array((0.95, 0.42, 0.10))
    H.jobs(p, c, "colour")
    H.shade(p, occlusion=0.72, light=0.22, edge=0.05)
    p.edges(0.018, 0.14, mask=H.part(p, "Bolt", "Knob", "Hinge"))
    lit = H.lit(p) | H.part(p, "G_Screen*")
    p.colour[lit] = p.base[lit]
    H.jobs(p, c, "lit")
    p.spill(p.part("G_Screen"), (0.85, 0.90, 1.0), radius=0.9, amount=0.12, onto=~lit & H.part(p, "G_Kb", "G_Keys", "Door", "G_Pizza"), points=400)
