"""Desk tier 2, fourth version (C87): the flat-pack desk, built properly. A revision candidate
built beside the approved `desk-tier-02-v3`, which it does not touch.

Brand-new budget furniture, proudly assembled: a thick birch top on a fat royal-blue steel frame
with its bolts showing, and a blue drawer pedestal with big sunflower-yellow handles (the one
thing a player remembers). The equipment is new and basic: one monitor, a pale keyboard, a mouse
on a yellow mat, a blue mug of pens.

The user sits at -Y; the wall is +Y. The origin is on the floor under the middle of the top.
Equipment parts are `G_*` and leave as their own mesh (`DESK02v4_Gear`) sharing the texture.
"""
import sys

import numpy as np

import desk_v3_parts as E          # the desks' monitor, keyboard, mouse and mat (read only)
import props_v1 as H
from props_v1 import FA, FK, FX, UP, Frame, box, chamfer, jp, kit, prism, ring, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "desks", "desk-tier-02-v4", "DESK02v4", 5.3
BLUE, YELLOW, BIRCH, GREY = H.X[0], H.X[1], H.X[2], H.X[3]
TOP, THICK = 2.95, 0.26
W, D = 7.3, 3.4
LEG, LX, LY = 0.46, -3.20, 1.22                 # the legs: how fat, and where
PED = (1.34, 3.42, -1.40, 1.44)                 # the pedestal's carcass: x0, x1, y0, y1
MON_X = -0.75
WEIGHTS = {"G_Screen": 2.6, "Top": 1.5, "G_Keys": 2.2, "G_Kb": 1.2, "Drawer": 1.2, "Handle": 1.2, "Ped": 0.7, "Plinth": 0.4, "Foot": 0.5}
MOVING = {"Gear": dict(parts=["G_*"], place=(0.0, 0.0, 0.0))}
ATTACH = {"PC": dict(at=(2.45, 0.35, TOP), yaw=0.0, note="a PC stands here, on the top over the pedestal"),
          "Chair": dict(at=(-0.75, -2.6, 0.0), yaw=0.0, note="the chair's origin; the sitter looks to +Y")}
INFO = dict(tier=2, name="Flat-pack desk", category="desk",
            notes="Birch top on a fat royal-blue frame, a blue pedestal with yellow handles; basic new equipment.")
WITH = [dict(slug="desk-tier-02-v3", at=(9.0, 0.0, 0.0))]
VIEWS_WITH = [("beside the approved tier 2", (-0.25, -1.0, 0.5)), ("from the wall side", (0.3, 1.0, 0.5))]
VIEWS = [("the user's side", (-0.6, -1.0, 0.5)), ("right", (0.8, -1.0, 0.45)), ("from the wall", (-0.7, 1.0, 0.5)), ("side", (-1.0, -0.15, 0.25)),
         ("above", (0.0, -0.45, 1.3)), ("far", (-0.5, -1.0, 0.4))]


def make():
    c = H.Asset(MOD)
    add = c.add
    blue, blue_l, blue_d = c.t(BLUE, 0.34, 0.86), c.t(BLUE, 0.62, 1.0), c.t(BLUE, 0.16, 0.62)
    yellow = kit.flat(YELLOW, 0.82, top=0.12)
    coal, coal_d = c.t(H.GRAPHITE, 0.30, 0.80), kit.flat(H.GRAPHITE, 0.25)
    steel = kit.flat(GREY, 0.80, top=0.12)
    under = TOP - THICK

    # the top: one thick board, round at the corners
    add("Top", c.t(BIRCH, 0.50, 0.90), chamfer(prism(UP, kit.rrect(0, 0, W, D, 0.22, 4), under, TOP), width=0.035))

    # the frame: two fat legs joined by a rail under the top and one near the floor; a crossbar to the pedestal
    for sy in (-1, 1):
        y = sy * LY
        add("Leg", blue, box(LX - LEG / 2, LX + LEG / 2, y - LEG / 2, y + LEG / 2, 0.10, under + 0.01, e=0.035))
        add("Foot", coal, box(LX - 0.29, LX + 0.29, y - 0.29, y + 0.29, 0.0, 0.16, e=0.06, top=0.04))
        for z in (0.62, 2.50):                                             # the bolts that hold the rails, big and proud
            add("Bolt", steel, H.bolt(FK, -y, z, -(LX - LEG / 2), r=0.11, sides=6))
    for z0, z1 in ((0.46, 0.78), (under - 0.30, under + 0.012)):
        add("Rail", blue_d, box(LX - 0.15, LX + 0.15, -LY + LEG / 2 - 0.01, LY - LEG / 2 + 0.01, z0, z1, e=0.02))
    add("Rail", blue_d, box(LX + LEG / 2 - 0.01, PED[0] + 0.01, LY - 0.15, LY + 0.15, 1.20, 1.56, e=0.02))
    add("Bolt", steel, H.bolt(H.FF, -LX, 1.38, LY + LEG / 2, r=0.11, sides=6))

    # the pedestal: a blue carcass on a dark plinth, three fat drawers, big yellow handles
    x0, x1, y0, y1 = PED
    add("Ped", c.t(BLUE, 0.20, 0.66), box(x0, x1, y0, y1, 0.13, under + 0.01, e=0.04))
    add("Plinth", coal_d, box(x0 + 0.09, x1 - 0.09, y0 + 0.09, y1 - 0.09, 0.0, 0.14, e=0.0))
    cx = (x0 + x1) / 2
    for z0, z1 in ((0.22, 1.06), (1.13, 1.83), (1.90, 2.60)):
        add("Drawer", blue_l, chamfer(box(x0 + 0.08, x1 - 0.08, y0 - 0.10, y0 + 0.01, z0, z1, e=0.0), width=0.025))
        zc = z1 - 0.30
        add("Handle", yellow, chamfer(box(cx - 0.58, cx + 0.58, y0 - 0.30, y0 - 0.09, zc - 0.13, zc + 0.13, e=0.0), width=0.05))
    for y in (y0 + 0.30, y1 - 0.30):                                       # cam fittings on the outer side
        for z in (0.42, 2.40):
            add("Bolt", steel, H.bolt(FX, y, z, x1, r=0.09, sides=6))

    # ---- the equipment (G_*): new, basic, tidy
    grey, grey_l = c.t(GREY, 0.45, 0.85), c.t(GREY, 0.70, 1.0)
    E.monitor(c, MON_X, 0.80, TOP, 3.1, 1.95, "screen", lift=0.50, t=0.16, bezel=0.15, chin=0.10, shell=c.t(H.GRAPHITE, 0.35, 0.80),
              trim=c.t(H.GRAPHITE, 0.45, 0.95), metal=c.t(H.GRAPHITE, 0.30, 0.75), foot=1.3)
    E.keyboard(c, MON_X, -0.82, TOP, w=2.5, d=0.92, layout="75", pic="keys", case=grey, caps=kit.flat(GREY, 0.9), key=0.075)
    E.mat(c, 1.15, -0.80, TOP, 1.35, 1.2, t=0.035, r=0.14, paint=kit.flat(YELLOW, 0.85))
    E.mouse(c, 1.15, -0.78, TOP + 0.03, body=grey_l, wheel=kit.flat(BLUE, 0.8))
    # a blue mug of pens
    mx, my = -2.85, 0.95
    add("G_Mug", kit.flat(BLUE, 0.80, top=0.1), kit.lathe(UP, mx, my, [(0.22, TOP - 0.01), (0.25, TOP + 0.52), (0.20, TOP + 0.52), (0.20, TOP + 0.44), (0.0, TOP + 0.44)], sides=14))
    fr = Frame((mx - 0.30, my - 0.06, TOP + 0.27), (-0.25, -1.0, 0.0))
    add("G_Mug", kit.flat(BLUE, 0.70), ring(fr, kit.rrect(0, 0, 0.30, 0.34, 0.10, 3), kit.rrect(0, 0, 0.15, 0.19, 0.05, 3), -0.045, 0.045))
    for (dx, dy, lean, h), paint in zip(((-0.08, 0.05, (-0.10, 0.06), 0.50), (0.07, 0.07, (0.12, 0.05), 0.42), (0.02, -0.08, (0.02, -0.12), 0.46)),
                                        (kit.flat(YELLOW, 0.9), kit.flat(H.GRAPHITE, 0.6), kit.flat(GREY, 0.95))):
        add("G_Pen", paint, v1.rod((mx + dx, my + dy, TOP + 0.43), (mx + dx + lean[0], my + dy + lean[1], TOP + 0.52 + h), 0.035, sides=6))
    return c.done()


def paint(p, c):
    top = H.part(p, "Top")
    blue = H.part(p, "Leg", "Rail", "Ped", "Drawer")
    H.wood(p, top, axis=0, seed=4, lines=1.8, strength=0.24)
    band = top & (np.abs(p.N[..., 2]) < 0.4)                               # the edge band: a clean darker strip
    p.tint(band, (0.74, 0.50, 0.30), 0.75)
    p.vary(blue, 0.03, 1.0, seed=5)
    side = H.part(p, "Ped") & (np.abs(p.N[..., 0]) > 0.8)                  # the carcass is panels: a seam near its front and back
    for y in (PED[2] + 0.10, PED[3] - 0.10):
        jp.seam(p, side, p.P[..., 1], y, width=0.012, depth=0.30)
    mat = H.part(p, "G_Mat") & (p.N[..., 2] > 0.8)
    if mat.any():                                                           # a stitched border round the mat
        e = np.minimum(0.675 - np.abs(p.P[..., 0] - 1.15), 0.60 - np.abs(p.P[..., 1] + 0.80))
        p.tint(mat & (e > 0.05) & (e < 0.085), (0.90, 0.62, 0.10), 0.7)
    H.jobs(p, c, "colour")
    H.shade(p, occlusion=0.72, light=0.22, edge=0.05)
    p.edges(0.018, 0.14, mask=H.part(p, "Bolt", "Handle"))
    lit = H.lit(p) | H.part(p, "G_Screen*", "G_Lit*")
    p.colour[lit] = p.base[lit]
    H.jobs(p, c, "lit")
    if H.has(p, "G_Screen"):
        p.spill(p.part("G_Screen"), (0.80, 0.90, 1.0), radius=1.0, amount=0.14, onto=~lit & H.part(p, "G_Kb", "G_Keys", "Top", "G_Stand"), points=400)
