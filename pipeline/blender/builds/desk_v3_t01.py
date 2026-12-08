"""Tier 1, the starter desk (after the first desk of the earlier collection).

A cheap pine table and a hand-me-down computer: what matters, in order, is the fat beige monitor
with its teal desktop, the honest pine (two boards, tapered legs, one drawer), and the red desk
lamp that gives the setup a silhouette and a pool of warm light. Then the small things: a beige
keyboard, a two-button mouse on a blue foam mat, a mug of pencils, a sticky note.

Nothing leaves as Neon. The equipment (monitor, keyboard, mouse, mat) is `G_...`; the lamp, the mug
and the desk are the furniture.
"""
import numpy as np

import desk_tiers_v3 as D
import desk_v3_parts as P
from desk_tiers_v3 import TOP, UP, box, chamfer, cutrect, kit, lathe, prism, rect, ring, v1

N = 1
MAT, RED, KEYGREY, BULB, MUG = D.X[0], D.X[1], D.X[2], D.X[3], D.X[4]
W, DEP, THICK = 6.2, 2.9, 0.17                                   # the top
X1, Y1 = W / 2, DEP / 2
LEG, IN = 0.30, 0.16                                             # a leg's width at the top, and how far it stands in from the edge
APRON = 0.42
MON = (-0.55, 0.42, -7.0)                                        # the monitor: x, y, yaw
LAMP = (2.42, 0.86)
WEIGHTS = {"G_Screen": 1.6, "G_Keys": 1.5, "G_Crt": 0.9, "Top": 1.0, "Legs": 0.7, "Stretch": 0.6, "Rail": 0.6, "Apron": 0.8, "Under": 0.3}


def desk():
    c = D.Desk(N, 5.2)
    add = c.add
    pine, pine_d = c.t(D.PINE, 0.30, 0.82), c.t(D.PINE, 0.12, 0.54)
    beige, grey = c.t(D.BEIGE, 0.22, 0.80), c.t(KEYGREY, 0.35, 0.85)
    red, steel = c.t(RED, 0.35, 0.90), c.t(D.STEEL, 0.35, 0.90)

    # the table: two boards, an apron with one drawer, tapered legs, an H of stretchers
    z0 = TOP - THICK
    add("Top", pine, chamfer(prism(UP, D.rrect(0, 0, W, DEP, 0.10, steps=2), z0, TOP), width=0.03))
    lx, ly = X1 - IN - LEG / 2, Y1 - IN - LEG / 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            add("Legs", pine_d, chamfer(kit.loft(UP, [(rect(sx * lx, sy * ly, LEG * 0.66, LEG * 0.66), 0.0), (rect(sx * lx, sy * ly, LEG, LEG), z0 - APRON * 0.55), (rect(sx * lx, sy * ly, LEG, LEG), z0 + 0.01)]), width=0.02))
    a0 = z0 - APRON
    front = c.body("Apron", box(-lx, lx, -ly - 0.05, -ly + 0.05, a0, z0 + 0.01, e=0.0), pine)
    front.seat("Drawer", D.FA, ly + 0.05, cutrect(0.0, a0 + APRON / 2, 2.3, APRON - 0.12, 0.03), c.t(D.PINE, 0.40, 0.90), depth=0.03, proud=0.035)
    add("Knob", steel, lathe(D.FA, 0.0, a0 + APRON / 2, [(0.05, ly + 0.07), (0.05, ly + 0.13), (0.085, ly + 0.15), (0.085, ly + 0.185), (0.0, ly + 0.185)], sides=10))
    add("Apron", pine, box(-lx, lx, ly - 0.05, ly + 0.05, a0, z0 + 0.01, e=0.0))
    for sx in (-1, 1):
        add("Apron", pine, box(sx * lx - 0.05, sx * lx + 0.05, -ly + 0.05, ly - 0.05, a0 + 0.006, z0 + 0.01, e=0.0))
        add("Stretch", pine_d, box(sx * lx - 0.06, sx * lx + 0.06, -ly, ly, 0.52, 0.72, e=0.015))
    add("Rail", pine_d, box(-lx, lx, -0.07, 0.07, 0.54, 0.70, e=0.015))

    # the monitor: a deep beige box that tapers behind, on a turning foot
    mx, my, yaw = MON
    fr = P.face(mx, my, TOP, yaw)
    mw, mh, lift = 2.36, 1.98, 0.24
    cz = lift + mh / 2
    scz, sw, sh = cz + 0.10, 1.82, 1.40
    add("G_Crt", beige, chamfer(prism(fr, cutrect(0, cz, mw, mh, 0.06), -0.50, 0.0), width=0.03))
    add("G_Crt", beige, kit.loft(fr, [(rect(0, cz - 0.10, 1.36, 1.12), -1.42), (rect(0, cz, mw - 0.22, mh - 0.20), -0.49)]))
    add("G_Crt", c.t(D.BEIGE, 0.30, 0.80), ring(fr, rect(0, scz, sw + 0.26, sh + 0.26), rect(0, scz, sw, sh), -0.005, 0.045))
    add("G_Screen", kit.flat(D.DARK, 0.6), prism(fr, rect(0, scz, sw + 0.01, sh + 0.01), -0.01, 0.010))
    c.picture("lit", "G_Screen", fr, 0, scz, sw, sh, "screen", depth=0.010, tol=0.01, cos=0.9)
    add("G_Crt", grey, prism(fr, rect(0.80, lift + 0.16, 0.20, 0.09), -0.01, 0.03), prism(fr, rect(0.52, lift + 0.16, 0.11, 0.09), -0.01, 0.025), prism(fr, rect(0.36, lift + 0.16, 0.11, 0.09), -0.01, 0.025))
    add("G_Lit_Led", kit.flat(MAT, 0.95), prism(fr, rect(1.00, lift + 0.16, 0.05, 0.05), -0.01, 0.02))
    add("G_Crt", grey, lathe(P.top(*fr.p(0, 0, -0.62), yaw), 0, 0, [(0.62, 0.0), (0.62, 0.07), (0.40, 0.15), (0.40, lift + 0.02), (0.0, lift + 0.02)], sides=14))
    add("G_Note", kit.flat(BULB, 0.75), prism(fr, rect(-0.86, lift + 0.21, 0.30, 0.30), -0.005, 0.012))
    c.picture("colour", "G_Note", fr, -0.86, lift + 0.21, 0.30, 0.30, "note", depth=0.012, tol=0.01, cos=0.9)

    # keyboard, mouse and mat
    P.keyboard(c, mx + 0.05, -0.82, TOP, w=2.62, d=1.02, layout="tkl", case=beige, caps=kit.flat(D.BEIGE, 0.70), front=0.11, back=0.27, key=0.08)
    P.mat(c, 1.86, -0.70, TOP, 1.62, 1.34, pic="mat", paint=c.t(MAT, 0.35, 0.80), r=0.12, yaw=-4)
    P.mouse(c, 1.80, -0.72, TOP + 0.03, yaw=-6, size=(0.54, 0.88, 0.33), body=beige, wheel=kit.flat(KEYGREY, 0.5))
    import pc_v3_parts as PP
    PP.tube(c, "G_Cable", c.t(KEYGREY, 0.30, 0.70), [(1.76, -0.28, TOP + 0.05), (1.70, 0.30, TOP + 0.035), (1.10, 0.86, TOP + 0.035), (0.50, 1.20, TOP + 0.035)], 0.028, radius=0.30, sides=6)

    # the lamp: a weighted foot, two arms, a red shade turned down onto the desk
    bx, by = LAMP
    add("Lamp", red, lathe(UP, bx, by, [(0.40, TOP - 0.012), (0.40, TOP + 0.06), (0.30, TOP + 0.12), (0.10, TOP + 0.15), (0.0, TOP + 0.15)], sides=16))
    elbow, head = (bx + 0.10, by + 0.30, TOP + 1.30), (bx - 0.86, by - 0.26, TOP + 1.86)
    add("LampArm", steel, v1.rod((bx, by, TOP + 0.12), elbow, 0.040, sides=8), v1.rod(elbow, head, 0.040, sides=8))
    add("Lamp", red, lathe(UP, elbow[0], elbow[1], [(0.075, elbow[2] - 0.07), (0.075, elbow[2] + 0.07), (0.0, elbow[2] + 0.07)], sides=8))
    aim = D.Frame(head, (-0.42, -0.30, -0.86))
    add("Lamp", red, lathe(aim, 0, 0, [(0.10, -0.16), (0.14, 0.02), (0.36, 0.42), (0.34, 0.42), (0.13, 0.05), (0.0, 0.05)], sides=16))
    add("Lit_Bulb", kit.flat(BULB, 0.95), lathe(aim, 0, 0, [(0.12, 0.05), (0.17, 0.22), (0.12, 0.36), (0.0, 0.40)], sides=10))

    # a mug of pencils
    ux, uy = -2.46, 0.74
    add("Mug", c.t(MUG, 0.0, 1.0), lathe(UP, ux, uy, [(0.20, TOP - 0.012), (0.22, TOP + 0.44), (0.19, TOP + 0.44), (0.17, TOP + 0.10), (0.0, TOP + 0.10)], sides=12))
    add("Mug", c.t(MUG, 0.0, 1.0), chamfer(prism(D.FA, ring_c(ux + 0.30, TOP + 0.23), -uy - 0.035, -uy + 0.035), width=0.01))
    for i, (dx, dy, lean, col) in enumerate(((-0.05, 0.03, (-0.10, 0.04), BULB), (0.06, -0.04, (0.12, -0.02), RED), (0.0, 0.07, (0.02, 0.12), MAT))):
        add("Pencils", kit.flat(col, 0.7), v1.rod((ux + dx, uy + dy, TOP + 0.14), (ux + dx + lean[0], uy + dy + lean[1], TOP + 0.78), 0.028, sides=6))
    return c.done()


def ring_c(cx, cz, r=0.13):
    """The outline of a mug's handle: a C, in the front elevation."""
    return [(cx - 0.10, cz - r), (cx, cz - r), (cx + 0.07, cz - r * 0.5), (cx + 0.07, cz + r * 0.5), (cx, cz + r), (cx - 0.10, cz + r)]


def paint(p, c):
    jp = D.jp
    top, legs = p.part("Top"), D.part(p, "Legs")
    board = D.part(p, "Apron", "Drawer")
    beige = D.part(p, "G_Crt", "G_Kb", "G_Mouse")

    # what things are made of
    D.wood(p, top, axis=0, seed=3)
    D.wood(p, board | D.part(p, "Rail"), axis=0, seed=8)
    D.wood(p, legs, axis=2, seed=5, lines=3.5)
    D.wood(p, D.part(p, "Stretch"), axis=1, seed=6, lines=3.5)
    jp.seam(p, top & p.facing((0, 0, 1), 0.8), p.P[..., 1], 0.02, width=0.012, depth=0.45)        # two boards make the top
    p.vary(beige, 0.03, 0.9, seed=3, warm=0.08)
    if D.has(p, "G_Crt"):                                                                        # vent slots over the tube
        crt = p.part("G_Crt")
        fr = P.face(MON[0], MON[1], TOP, MON[2])
        x, y, d = p.plane(fr)
        jp.ribs(p, crt & p.facing((0, 0, 1), 0.5) & (d < -0.62) & (d > -1.25) & (np.abs(x) < 0.50), axis=0, pitch=0.11, colour=(0.36, 0.33, 0.27), amount=0.8)
    D.jobs(p, c, "colour")

    # light and shadow; the edges are left quiet (wood and plastic do not glint)
    D.shade(p, occlusion=0.75, light=0.22, edge=0.10)
    p.edges(0.018, 0.20, mask=D.part(p, "Knob", "LampArm"))

    # what is lit
    lit = D.lit(p)
    p.colour[lit] = p.base[lit]
    D.jobs(p, c, "lit")
    rest = ~lit
    p.spill(p.part("Lit_Bulb"), (1.0, 0.82, 0.45), radius=2.6, amount=0.55, onto=rest & D.part(p, "Top", "G_Mat", "G_Kb", "G_Keys", "Mug", "Lamp"), points=400)
    if D.has(p, "G_Screen"):
        p.spill(p.part("G_Screen"), (0.45, 0.95, 1.0), radius=0.9, amount=0.20, onto=rest & D.part(p, "G_Kb", "G_Keys", "Top", "G_Crt"), points=500)
