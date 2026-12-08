"""Tier 5, the streamer desk (after the fifth desk of the earlier collection, the broadcast desk).

A small studio where a show is made. In order of importance: the rig over the desk (two masts, a
truss, two soft key lights and the LIVE sign in pink light); the acoustic wall behind with its
hexagonal light panels in teal and pink; then the walnut desk itself with its black frame and
pedestals, and what a streamer works with: the game on the main screen with the chat upright
beside it, a microphone on a boom arm, a mixer, a stream deck, a camera on the screen.

The pink light leaves as NeonA (sign, light lines, some panels, one colour spot), the teal as
NeonB (panels, the masts' lines, the other spot). The key lights, the screens and the lit keys stay
and are painted lit.

The rig (masts, truss, lights, sign) is named as equipment (G_...): it is broadcast equipment, and
the furniture's texture, which carries a 10.6 stud top and a wall as wide, had no room for it.
Faces of which only a rim shows are cut with `tuck`, and the monitors are drawn by `monitor` here
rather than `P.monitor`: both for reasons given where they are defined.
"""
import bmesh
import numpy as np
from mathutils import Vector

import desk_tiers_v3 as D
import desk_v3_parts as P
from desk_tiers_v3 import FA, FF, TOP, UP, Frame, box, ccw, chamfer, cutrect, kit, lathe, ngon, prism, rect, ring, v1

N = 5
PINK, TEAL, KEY, MATC, FELT2, REC, CUP = (D.X[i] for i in range(7))
NEON = {"A": (255, 60, 170), "B": (50, 235, 220)}
X1, Y0, Y1 = 5.3, -2.0, 2.0                                       # the top: half its width, its front and back
SCOOP = 0.35                                                      # how far the front is cut in at the seat
THICK = 0.24
PED = (3.0, 4.9, -1.35, 1.55)                                     # a pedestal: x0, x1 (mirrored for the left), y0, y1
MAST_X, MAST_Y, MAST_TOP = 4.95, 1.72, 6.95
CHORD_Z, RIDGE_Z = 6.95, 7.38                                     # the truss: its two lower chords, its ridge
WALL = (1.80, 1.90, TOP + 3.3)                                    # the acoustic wall: front, back, top
RISER = TOP + 0.40
MIXER, DECK = (-3.75, -0.98, -14.0), (3.62, -1.12, 14.0)          # x, y, yaw
HEXES = [(-4.25, 1.30, "B"), (-4.25, 2.114, "B"), (-3.545, 0.893, "A"), (-3.545, 1.707, "B"), (-3.545, 2.521, "A"),
         (4.25, 1.20, "B"), (4.25, 2.014, "A"), (4.25, 2.828, "B"), (3.545, 2.421, "B")]      # x, height over the top, which light
WEIGHTS = {"G_Screen*": 1.25, "G_Keys": 1.3, "G_Lit_Deck": 1.3, "G_Lit_Mixer": 1.3, "G_Mat": 1.0, "G_Mon": 0.8, "G_Stand": 0.6, "G_Boom": 0.8,
           "G_Headset": 0.8, "G_Hook": 0.6, "G_Cup": 0.8, "G_Kb": 0.9, "G_Mixer": 0.9, "G_Deck": 0.9,
           "G_Truss": 0.7, "G_Lattice": 0.42, "G_MonBack": 0.4, "G_Mast": 0.7, "G_Clamp": 0.6, "G_KeyLight": 0.8, "G_Lit_Key": 0.9, "G_Yoke": 0.6, "G_Sign": 0.9, "G_Par": 0.8,
           "Top": 1.0, "TopUnder": 0.3, "Wall": 0.9, "WallBack": 0.22, "Sub": 0.2, "Ped*": 0.62, "Plinth": 0.35, "Modesty": 0.28, "Battens": 0.35,
           "Riser": 0.85, "Rack": 1.3, "Rail": 0.5, "HexRim": 0.7}


def aimed(o, target):
    """A drawing plane at `o` whose face looks at `target`, its up squared to it."""
    n = (Vector(target) - Vector(o)).normalized()
    up = (Vector((0, 0, 1)) - n * n.z).normalized()
    return Frame(tuple(o), tuple(n), up=tuple(up))


def tuck(bm, normal, inset):
    """Inset the largest face looking along `normal`. A face of which only the rim shows (the rest
    lies inside another part) is otherwise kept whole by the painter and given room in the texture:
    the top's underside took a quarter of it. Cut like this, its buried middle is dropped."""
    bm.normal_update()
    n = Vector(normal)
    f = max((f for f in bm.faces if f.normal.dot(n) > 0.99), key=lambda f: f.calc_area())
    bmesh.ops.inset_individual(bm, faces=[f], thickness=inset, use_even_offset=True)
    return bm


def desk():
    c = D.Desk(N, 8.1)
    add = c.add
    walnut, walnut_l = c.t(D.WALNUT, 0.25, 0.85), c.t(D.WALNUT, 0.50, 0.90)
    truss = c.t(D.GUNMETAL, 0.15, 0.66)
    black, graphite = c.t(D.BLACK, 0.40, 0.95), c.t(D.GRAPHITE, 0.30, 0.85)
    gun, steel = c.t(D.GUNMETAL, 0.35, 0.90), c.t(D.STEEL, 0.40, 0.90)
    pink, teal = kit.flat(PINK, 0.75), kit.flat(TEAL, 0.75)

    # ---- the desk: a walnut top scooped at the seat, on a black frame and two pedestals
    z0 = TOP - THICK
    outline = [(-X1 + 0.35, Y0), (-2.65, Y0), (-2.25, Y0 + SCOOP), (2.25, Y0 + SCOOP), (2.65, Y0), (X1 - 0.35, Y0), (X1, Y0 + 0.35),
               (X1, Y1 - 0.25), (X1 - 0.25, Y1), (-X1 + 0.25, Y1), (-X1, Y1 - 0.25), (-X1, Y0 + 0.35)]
    add("Top", walnut_l, tuck(chamfer(prism(UP, outline, z0 + 0.06, TOP), width=0.035, where=D.at(UP, TOP)), (0, 0, -1), 0.10))
    under = [(x * 0.994, -1.625 if abs(y - (Y0 + SCOOP)) < 1e-6 else y * 0.985) for x, y in outline]           # its underside, apart and a step in: it needs little room in the texture
    add("TopUnder", walnut, chamfer(prism(UP, under, z0, z0 + 0.07), width=0.03, where=D.at(UP, z0)))
    add("Sub", black, box(-X1 + 0.3, X1 - 0.3, -1.5, 1.7, TOP - 0.46, z0 + 0.01, e=0.02))
    for x0, x1 in ((-2.1, 2.1), (-4.7, -2.75), (2.75, 4.7)):                                   # the pink line under the front edge
        add("NeonA_Front", pink, box(x0, x1, -1.56, -1.49, TOP - 0.40, TOP - 0.29, e=0.0))
    px0, px1, py0, py1 = PED
    pz1 = TOP - 0.45
    for sx in (-1, 1):
        xa, xb = (px0, px1) if sx > 0 else (-px1, -px0)
        cx = (xa + xb) / 2
        ped = c.body("PedR" if sx > 0 else "PedL", box(xa, xb, py0, py1, 0.09, pz1, e=0.03), black)
        add("Plinth", graphite, box(xa + 0.08, xb - 0.08, py0 + 0.08, py1 - 0.08, 0.0, 0.10, e=0.0))
        if sx > 0:                                                                            # three drawers
            for i, cz in enumerate((0.52, 1.27, 2.02)):
                ped.seat("Drawer", FA, -py0, cutrect(cx, cz, 1.62, 0.66, 0.03), walnut, depth=0.03, proud=0.035)
                pull(c, steel, cx, cz + 0.10, -py0 + 0.035)
        else:                                                                                 # a rack, a vent, one drawer
            ped.seat("Rack", FA, -py0, cutrect(cx, 1.92, 1.62, 0.88, 0.03), kit.flat(D.GRAPHITE, 0.4), depth=0.03, proud=0.02)
            c.picture("lit", "Rack", FA, cx, 1.92, 1.62, 0.88, "rack", depth=-py0 + 0.02, tol=0.01, cos=0.9)
            ped.seat("Vent", FA, -py0, cutrect(cx, 1.17, 1.62, 0.46, 0.03), kit.flat(D.DARK, 0.8), depth=0.04, proud=-0.012)
            c.picture("lit", "Vent", FA, cx, 1.17, 1.62, 0.46, "vent", depth=-py0 - 0.012, tol=0.01, cos=0.9)
            ped.seat("Drawer", FA, -py0, cutrect(cx, 0.52, 1.62, 0.66, 0.03), walnut, depth=0.03, proud=0.035)
            pull(c, steel, cx, 0.62, -py0 + 0.035)
    add("Modesty", black, box(-px0 - 0.01, px0 + 0.01, 1.35, 1.45, 0.9, pz1 + 0.01, e=0.0))
    add("NeonB_Back", teal, box(-2.8, 2.8, 1.325, 1.36, 1.80, 1.90, e=0.0))
    add("Rail", steel, v1.rod((-px0 - 0.02, 0.55, 0.52), (px0 + 0.02, 0.55, 0.52), 0.07, sides=8))

    # ---- the acoustic wall behind, and its panels of light
    wy0, wy1, wz = WALL
    wm = (wy0 + wy1) / 2
    add("Wall", kit.flat(FELT2, 0.5), tuck(box(-MAST_X + 0.06, MAST_X - 0.06, wy0, wm + 0.01, TOP - 0.01, wz, e=0.0), (0, 1, 0), 0.12))
    add("WallBack", kit.flat(FELT2, 0.4), box(-MAST_X + 0.09, MAST_X - 0.09, wm, wy1, TOP - 0.012, wz - 0.006, e=0.0))
    c.picture("colour", "Wall", FA, 0, (TOP + wz) / 2, 2 * MAST_X - 0.22, wz - TOP, "panel-front", depth=-wy0, tol=0.01, cos=0.9)
    c.picture("colour", "WallBack", FF, 0, (TOP + wz) / 2, 2 * MAST_X - 0.22, wz - TOP, "panel-back", depth=wy1, tol=0.01, cos=0.9)
    add("Cap", walnut, box(-MAST_X + 0.05, MAST_X - 0.05, wy0 - 0.03, wy1 + 0.03, wz - 0.01, wz + 0.07, e=0.015))
    for x in (-3.6, -1.2, 1.2, 3.6):
        add("Battens", gun, box(x - 0.09, x + 0.09, wy1 - 0.01, wy1 + 0.07, TOP + 0.02, wz - 0.02, e=0.015))
    add("Battens", black, box(-MAST_X + 0.2, MAST_X - 0.2, wy1 + 0.06, wy1 + 0.20, TOP + 0.45, TOP + 0.75, e=0.02))
    for x, h, which in HEXES:
        add("HexRim", black, prism(FA, ngon(x, TOP + h, 0.455, 6), -wy0 - 0.01, -wy0 + 0.03))
        add(f"Neon{which}_Hex", pink if which == "A" else teal, prism(FA, ngon(x, TOP + h, 0.40, 6), -wy0, -wy0 + 0.065))

    # ---- the rig: two masts clamped to the top, a three-chord truss, two key lights, the sign
    for sx in (-1, 1):
        mx = sx * MAST_X
        add("G_Mast", black, box(mx - 0.12, mx + 0.12, MAST_Y - 0.12, MAST_Y + 0.12, TOP - 0.01, MAST_TOP, e=0.02))
        add("G_Clamp", gun, box(mx - 0.20, mx + 0.20, MAST_Y - 0.22, Y1 + 0.06, TOP - 0.50, TOP + 0.16, e=0.02))
        add("G_Clamp", gun, box(mx - 0.21, mx + 0.21, MAST_Y - 0.50, MAST_Y + 0.31, MAST_TOP - 0.10, MAST_TOP + 0.07, e=0.02))
        add("NeonB_Mast", teal, box(mx - 0.045, mx + 0.045, MAST_Y - 0.145, MAST_Y - 0.11, TOP + 0.50, MAST_TOP - 0.35, e=0.0))
    yf, yb = MAST_Y - 0.22, MAST_Y + 0.22
    for y, z in ((yf, CHORD_Z), (yb, CHORD_Z), (MAST_Y, RIDGE_Z)):
        add("G_Truss", truss, v1.rod((-MAST_X - 0.25, y, z), (MAST_X + 0.25, y, z), 0.055, sides=6))
    rise = ((MAST_Y - yf) ** 2 + (RIDGE_Z - CHORD_Z) ** 2) ** 0.5
    for sy_ in (-1, 1):                                                                        # the lattice of the two sloping sides: one zigzag bar each
        n, up = (0.0, sy_ * (RIDGE_Z - CHORD_Z) / rise, (MAST_Y - yf) / rise), (0.0, -sy_ * (MAST_Y - yf) / rise, (RIDGE_Z - CHORD_Z) / rise)
        fr = Frame((0.0, MAST_Y, RIDGE_Z), n, up=up)
        add("G_Lattice", truss, prism(fr, D.band([(-5.0 + 0.5 * k, 0.0 if k % 2 else -rise) for k in range(21)], 0.065), -0.028, 0.028))
    add("G_Lattice", truss, prism(UP, D.band([(-5.0 + 0.5 * k, yf if k % 2 else yb) for k in range(21)], 0.065), CHORD_Z - 0.028, CHORD_Z + 0.028))
    for sx in (-1, 1):                                                                        # the key lights, turned down onto the seat
        o = (sx * 3.65, 1.30, 6.40)
        fr = aimed(o, (sx * 1.1, -1.2, TOP + 0.5))
        add("G_KeyLight", black, chamfer(prism(fr, cutrect(0, 0, 1.22, 0.88, 0.07), -0.30, 0.0), width=0.025))
        add("G_KeyLight", graphite, ring(fr, rect(0, 0, 1.22, 0.88), rect(0, 0, 1.04, 0.70), -0.01, 0.05))
        add("G_Lit_Key", kit.flat(KEY, 0.9), prism(fr, rect(0, 0, 1.05, 0.71), -0.03, 0.02))
        c.picture("lit", "G_Lit_Key", fr, 0, 0, 1.04, 0.70, "softbox", depth=0.02, tol=0.01, cos=0.9)
        add("G_KeyLight", black, kit.loft(fr, [(rect(0, 0.448, 1.08, 0.03), -0.02), (rect(0, 0.62, 1.08, 0.03), 0.24)]))      # a visor (four doors hid the lit face)
        back = fr.p(0, 0, -0.26)
        add("G_Yoke", gun, v1.rod((sx * 3.65, yf, CHORD_Z), tuple(back), 0.045, sides=6))
        add("G_Yoke", gun, box(sx * 3.65 - 0.10, sx * 3.65 + 0.10, yf - 0.09, yf + 0.09, CHORD_Z - 0.09, CHORD_Z + 0.09, e=0.015))
    for x, which in ((-1.78, "B"), (1.62, "A")):
        o = (x, yf - 0.16, CHORD_Z - 0.38)
        fr = aimed(o, (x * 1.3, -7.0, TOP + 1.9))
        add("G_Par", black, lathe(fr, 0, 0, [(0.0, -0.27), (0.11, -0.27), (0.15, -0.21), (0.16, 0.14), (0.195, 0.22), (0.195, 0.27), (0.158, 0.27), (0.158, 0.215), (0.0, 0.215)], sides=14))
        add("Neon%s_Par" % which, pink if which == "A" else teal, lathe(fr, 0, 0, [(0.0, 0.20), (0.15, 0.20), (0.15, 0.235), (0.0, 0.235)], sides=14))
        add("G_Yoke", gun, v1.rod((x, yf, CHORD_Z), tuple(fr.p(0, 0, -0.10)), 0.04, sides=6))
        add("G_Yoke", gun, box(x - 0.09, x + 0.09, yf - 0.085, yf + 0.085, CHORD_Z - 0.085, CHORD_Z + 0.085, e=0.015))
        add("G_Yoke", gun, ring(fr, ngon(0, 0, 0.215, 14), ngon(0, 0, 0.15, 14), -0.13, -0.07))
    sz0, sz1, sy = RIDGE_Z + 0.02, RIDGE_Z + 0.66, MAST_Y - 0.13                                 # the sign, standing on the ridge
    szc = (sz0 + sz1) / 2
    add("G_Sign", black, box(-1.06, 1.06, sy, sy + 0.24, sz0, sz1, e=0.03))
    add("G_Sign", gun, ring(FA, rect(0, szc, 2.20, sz1 - sz0 + 0.07), rect(0, szc, 1.92, sz1 - sz0 - 0.18), -sy - 0.03, -sy + 0.045))
    for outline_ in live(szc):
        add("NeonA_Sign", pink, prism(FA, outline_, -sy - 0.01, -sy + 0.04))

    # ---- on the desk: a riser, the two screens, the camera
    add("Blocks", walnut, box(-2.75, -2.40, 0.50, 1.62, TOP - 0.01, RISER - 0.09, e=0.02), box(2.05, 2.40, 0.50, 1.62, TOP - 0.01, RISER - 0.09, e=0.02))
    add("Riser", black, box(-3.0, 2.65, 0.36, 1.74, RISER - 0.10, RISER, e=0.03))
    add("NeonA_Riser", pink, box(-2.9, 2.55, 0.325, 0.37, RISER - 0.085, RISER - 0.015, e=0.0))
    m = monitor(c, -0.18, 1.02, RISER - 0.01, 4.4, 2.5, "game", lift=0.42, tag="M", foot=1.5, shell_group="G_MonBack")
    fr = m["fr"]
    top_ = 0.42 + 2.5
    add("G_Cam", black, chamfer(prism(fr, cutrect(0, top_ + 0.09, 0.56, 0.22, 0.05), -0.15, 0.07), width=0.015))
    add("G_Cam", gun, lathe(fr, 0, top_ + 0.09, [(0.082, 0.05), (0.082, 0.105), (0.055, 0.12), (0.0, 0.12)], sides=12))
    add("G_Lit_Rec", kit.flat(REC, 0.9), prism(fr, rect(0.20, top_ + 0.09, 0.045, 0.045), 0.05, 0.085))
    monitor(c, 3.42, 0.78, TOP - 0.01, 1.75, 2.85, "chat", yaw=24, lift=0.36, tag="C", stand="arm")

    # ---- keyboard, mouse, mat
    P.mat(c, 0.25, -0.74, TOP - 0.008, 6.3, 1.62, pic="mat", paint=c.t(MATC, 0.30, 0.75), t=0.038, r=0.10)
    P.keyboard(c, -0.45, -0.86, TOP + 0.022, w=3.3, d=1.16, layout="75", glow="kbglow", case=black, caps=kit.flat(D.WHITE, 0.55), front=0.10, back=0.26)
    P.mouse(c, 2.05, -0.84, TOP + 0.022, yaw=-5, body=c.t(D.WHITE, 0.55, 1.0), wheel=kit.flat(PINK, 0.6), light="G_Lit_Mouse", accent=kit.flat(PINK, 0.8))

    # ---- the microphone on its boom arm, clamped to the left end
    bx, by = -4.72, 0.55
    add("G_Boom", gun, box(bx - 0.14, bx + 0.14, by - 0.16, by + 0.16, TOP - 0.01, TOP + 0.14, e=0.02))
    j0, j1, j2 = (bx, by, TOP + 0.50), (-4.20, 0.25, TOP + 2.35), (-2.72, -0.62, TOP + 1.92)
    add("G_Boom", gun, lathe(UP, bx, by, [(0.06, TOP + 0.12), (0.06, TOP + 0.52), (0.0, TOP + 0.52)], sides=8))
    add("G_Boom", graphite, v1.rod(j0, j1, 0.048, sides=6), v1.rod(j1, j2, 0.048, sides=6))
    for j in (j0, j1, j2):
        add("G_Boom", black, lathe(Frame(j, (0.5, 0.86, 0.0)), 0, 0, [(0.095, -0.07), (0.095, 0.07), (0.0, 0.07)], sides=8))
    mx_, my_ = j2[0], j2[1]
    mz1 = j2[2] - 0.05
    add("G_Mic", black, lathe(UP, mx_, my_, [(0.0, mz1 - 1.02), (0.16, mz1 - 1.00), (0.20, mz1 - 0.93), (0.20, mz1 - 0.32), (0.12, mz1 - 0.25), (0.12, mz1), (0.0, mz1)], sides=12))
    add("G_Lit_MicBand", kit.flat(PINK, 0.85), lathe(UP, mx_, my_, [(0.228, mz1 - 0.565), (0.228, mz1 - 0.50), (0.0, mz1 - 0.50)], sides=12))
    add("G_Mic", gun, ring(UP, ngon(mx_, my_, 0.31, 12), ngon(mx_, my_, 0.265, 12), mz1 - 0.44, mz1 - 0.35))                     # the shock mount's hoop
    for a in range(4):                                                                        # and its four ties
        ang = np.pi / 4 + a * np.pi / 2
        add("G_Mic", gun, v1.rod((mx_ + 0.17 * np.cos(ang), my_ + 0.17 * np.sin(ang), mz1 - 0.395), (mx_ + 0.29 * np.cos(ang), my_ + 0.29 * np.sin(ang), mz1 - 0.395), 0.022, sides=4))
    pf = Frame((mx_ + 0.24, my_ - 0.36, mz1 - 0.68), (0.55, -0.83, 0.0))                       # the pop filter, between the mic and the mouth
    add("G_Pop", gun, ring(pf, ngon(0, 0, 0.27, 12), ngon(0, 0, 0.235, 12), -0.02, 0.02))
    add("G_PopMesh", kit.flat(D.GRAPHITE, 0.45), prism(pf, ngon(0, 0, 0.24, 12), -0.008, 0.008))
    c.picture("colour", "G_PopMesh", pf, 0, 0, 0.48, 0.48, "pop", depth=0.008, tol=0.01, cos=0.8)
    add("G_Pop", gun, v1.rod(tuple(pf.p(0, 0.25, 0.0)), (mx_, my_, mz1 - 0.28), 0.022, sides=4))

    # ---- the mixer and the stream deck: two small consoles turned towards the seat
    console(c, *MIXER, w=1.5, d=1.0, front=0.13, back=0.38, group="G_Mixer", lit="G_Lit_Mixer", pic="mixer", paint=graphite)
    ft = P.top(MIXER[0], MIXER[1], TOP - 0.01, MIXER[2])
    zc = lambda v: 0.13 + 0.25 * (v + 0.5)                                                    # noqa: E731
    for i, v in enumerate((0.45, 0.30, 0.52, 0.38, 0.25)):
        u = 0.10 + i * 0.12
        lx, ly, ky = (u - 0.5) * 1.38, (v - 0.5) * 0.88, (0.82 - 0.5) * 0.88
        at = P.top(*ft.p(lx, ly, 0.0), MIXER[2])
        add("G_Knobs", steel, prism(at, rect(0, 0, 0.10, 0.055), zc(ly) - 0.005, zc(ly) + 0.065))
        at = P.top(*ft.p(lx, ky, 0.0), MIXER[2])
        add("G_Knobs", kit.flat(D.BLACK, 0.8), lathe(at, 0, 0, [(0.05, zc(ky) - 0.005), (0.05, zc(ky) + 0.075), (0.036, zc(ky) + 0.09), (0.0, zc(ky) + 0.09)], sides=8))
    console(c, *DECK, w=1.22, d=0.84, front=0.12, back=0.44, group="G_Deck", lit="G_Lit_Deck", pic="deck", paint=black)
    add("G_Cup", c.t(CUP, 0.2, 1.0), lathe(UP, 4.62, -0.20, [(0.15, TOP - 0.01), (0.18, TOP + 0.55), (0.15, TOP + 0.57), (0.0, TOP + 0.57)], sides=12))
    add("G_Cup", kit.flat(PINK, 0.7), v1.rod((4.62, -0.20, TOP + 0.50), (4.70, -0.14, TOP + 0.84), 0.022, sides=5))
    hy, hz, hx = -0.55, TOP - 1.02, X1 + 0.10
    add("G_Hook", gun, prism(FA, [(4.86, TOP - 0.56), (hx + 0.11, TOP - 0.56), (hx + 0.11, TOP - 0.40), (hx + 0.05, TOP - 0.40), (hx + 0.05, TOP - 0.47), (4.86, TOP - 0.47)], -hy - 0.05, -hy + 0.05))
    outer, inner = D.arc(hy, hz, 0.50, 8, 172, 10), D.arc(hy, hz, 0.43, 8, 172, 10)
    add("G_Headset", black, prism(D.FX, outer + inner[::-1], hx - 0.07, hx + 0.03))
    for sy_ in (-1, 1):
        cup = Frame((hx - 0.02, hy + sy_ * 0.36, hz - 0.02), (0.0, float(sy_), 0.0))
        add("G_Headset", black, lathe(cup, 0, 0, [(0.25, -0.05), (0.25, 0.10), (0.20, 0.16), (0.0, 0.16)], sides=12))
        add("G_Lit_Cup", kit.flat(PINK, 0.85), lathe(cup, 0, 0, [(0.13, 0.155), (0.13, 0.18), (0.0, 0.18)], sides=12))
        add("G_Headset", kit.flat(MATC, 0.5), lathe(cup, 0, 0, [(0.22, -0.11), (0.22, -0.04), (0.0, -0.04)], sides=12))
    return c.done()


def monitor(c, x, y, z, w, h, pic, yaw=0.0, lift=0.55, t=0.12, bezel=0.06, stand="foot", tag="", foot=None, shell_group="G_Mon"):
    """`P.monitor`, with the screen, its frame and its lamp standing further off the shell (0.016,
    0.034, 0.052): at the shared part's 0.008 the inspection of an asset this large (which allows
    1/1500 of its size) reports the screen and the shell behind it as surfaces in one plane."""
    fr = P.face(x, y, z, yaw)
    shell, trim, metal = c.t(D.BLACK, 0.45, 0.85), c.t(D.GRAPHITE, 0.40, 0.80), c.t(D.GUNMETAL, 0.40, 0.85)
    cz = lift + h / 2
    sw, sh = w - 2 * bezel, h - 2 * bezel
    c.add(shell_group, shell, chamfer(prism(fr, rect(0, cz, w, h), -t, 0.0), width=0.02))
    c.add("G_Mon", trim, ring(fr, rect(0, cz, w, h), rect(0, cz, sw, sh), -0.005, 0.034))
    c.add("G_Screen" + tag, kit.flat(D.DARK, 0.6), prism(fr, rect(0, cz, sw + 0.01, sh + 0.01), -0.01, 0.016))
    c.picture("lit", "G_Screen" + tag, fr, 0, cz, sw, sh, pic, depth=0.016, tol=0.01, cos=0.9)
    c.add(shell_group, shell, chamfer(prism(fr, cutrect(0, cz, w * 0.52, h * 0.56, 0.08), -t - 0.10, -t + 0.01), width=0.03))
    c.add("G_Lit_Led", kit.flat(D.WHITE, 0.95), prism(fr, rect(w / 2 - 0.14, cz - h / 2 + bezel / 2, 0.05, 0.022), 0.02, 0.052))
    back = -t - 0.10
    if stand == "foot":
        fw = foot or min(1.3, w * 0.42)
        c.add("G_Stand", metal, chamfer(prism(fr, rect(0, (cz + 0.04) / 2, 0.26, cz - 0.04), back - 0.07, back + 0.01), width=0.015))
        c.add("G_Stand", metal, chamfer(prism(fr, cutrect(0, 0.035, fw, 0.07, 0.02), back - 0.34, 0.16), width=0.015))
    else:
        c.add("G_Stand", metal, chamfer(prism(fr, rect(0, cz, 0.34, 0.34), back - 0.07, back + 0.01), width=0.02))
        c.add("G_Stand", metal, lathe(P.top(*fr.p(0, 0, back - 0.16), yaw), 0, 0, [(0.065, 0.0), (0.065, cz + 0.10), (0.0, cz + 0.10)], sides=10))
        c.add("G_Stand", metal, chamfer(prism(fr, rect(0, cz, 0.12, 0.16), back - 0.20, back - 0.05), width=0.012))
        c.add("G_Stand", metal, chamfer(prism(fr, cutrect(0, 0.06, 0.36, 0.12, 0.02), back - 0.30, back - 0.02), width=0.015))
    return {"fr": fr}


def pull(c, paint, cx, cz, face, w=0.86):
    """A bar handle on a drawer front at depth `face` of the front elevation."""
    y = -face
    for sx in (-1, 1):
        c.add("Pulls", paint, box(cx + sx * (w / 2 - 0.07) - 0.03, cx + sx * (w / 2 - 0.07) + 0.03, y - 0.085, y + 0.01, cz - 0.025, cz + 0.025, e=0.0))
    c.add("Pulls", paint, box(cx - w / 2, cx + w / 2, y - 0.125, y - 0.07, cz - 0.035, cz + 0.035, e=0.012))


def console(c, x, y, yaw, w, d, front, back, group, lit, pic, paint):
    """A small sloping console on the desk: a wedge, and on its slope a lit plate carrying a picture."""
    fs, ft = P.side(x, y, TOP - 0.01, yaw), P.top(x, y, TOP - 0.01, yaw)
    zc = lambda v: front + (back - front) * (v + d / 2) / d                                   # noqa: E731
    c.add(group, paint, chamfer(prism(fs, ccw([(-d / 2, 0.0), (d / 2, 0.0), (d / 2, back), (-d / 2, front)]), -w / 2, w / 2), width=0.02))
    m = 0.06
    a, b = -d / 2 + m, d / 2 - m
    c.add(lit, kit.flat(D.DARK, 0.9), prism(fs, ccw([(a, zc(a) - 0.02), (b, zc(b) - 0.02), (b, zc(b) + 0.012), (a, zc(a) + 0.012)]), -w / 2 + m, w / 2 - m))
    c.picture("lit", lit, ft, 0, 0, w - 2 * m, d - 2 * m, pic, cos=0.6)


def live(zc, h=0.36, s=0.085, x=-0.80):
    """The outlines of a dot and the letters L, I, V, E, in the front elevation."""
    z0, z1 = zc - h / 2, zc + h / 2
    out = [ngon(x + 0.02, zc, 0.095, 12)]
    x += 0.26
    out.append([(x, z0), (x + 0.25, z0), (x + 0.25, z0 + s), (x + s, z0 + s), (x + s, z1), (x, z1)])                          # L
    x += 0.35
    out.append(rect(x + s / 2, zc, s, h))                                                                                    # I
    x += 0.185
    out.append([(x + 0.115, z0), (x + 0.205, z0), (x + 0.32, z1), (x + 0.23, z1), (x + 0.16, z0 + 0.15), (x + 0.09, z1), (x, z1)])   # V
    x += 0.42
    m0, m1 = zc - s / 2, zc + s / 2
    out.append([(x, z0), (x + 0.25, z0), (x + 0.25, z0 + s), (x + s, z0 + s), (x + s, m0), (x + 0.21, m0), (x + 0.21, m1), (x + s, m1),
                (x + s, z1 - s), (x + 0.25, z1 - s), (x + 0.25, z1), (x, z1)])                                                # E
    return out


def paint(p, c):
    jp = D.jp
    top = D.part(p, "Top")
    walnut = D.part(p, "Drawer", "Blocks", "Cap", "TopUnder")
    black = D.part(p, "Sub", "Ped*", "Plinth", "Modesty", "G_Mast", "Riser", "G_Sign", "G_KeyLight", "G_Par", "HexRim", "WallBack", "G_Mon", "G_MonBack", "G_Kb", "G_Deck", "G_Mixer", "G_Mic", "G_Cam")
    metal = D.part(p, "G_Truss", "G_Lattice", "G_Clamp", "Battens", "G_Yoke", "Rail", "Pulls", "G_Boom", "G_Stand", "G_Pop", "G_Knobs")

    # what things are made of
    D.wood(p, top, axis=0, seed=4, lines=2.4, strength=0.55)
    D.wood(p, walnut, axis=0, seed=9, lines=3.0, strength=0.5)
    p.vary(black, 0.035, 0.7, seed=3)
    jp.brushed(p, metal, axis=0, amount=0.05)
    if D.has(p, "G_Mic"):                                                                     # the microphone's grille
        mic = p.part("G_Mic")
        z = p.P[..., 2]
        zt = z[mic].max()
        jp.ribs(p, mic & (z < zt - 0.40) & (z > zt - 0.92) & (np.abs(p.N[..., 2]) < 0.5), axis=2, pitch=0.05, colour=(0.50, 0.52, 0.62), amount=0.5)
    D.jobs(p, c, "colour")

    # light and shadow: edges stay quiet, a little more on the metal
    D.shade(p, occlusion=0.72, light=0.20, edge=0.10)
    p.edges(0.016, 0.16, mask=metal, colour=(0.85, 0.90, 1.0))

    # what is lit
    lit = D.lit(p)
    p.colour[lit] = p.base[lit]
    D.jobs(p, c, "lit")
    for name, hot in (("NeonA*", (1.0, 0.86, 0.96)), ("NeonB*", (0.86, 1.0, 0.98))):
        m = D.part(p, name)
        p.add(m, hot, 0.28 * (1.0 - jp.smooth(0.0, 0.04, np.where(np.isfinite(p.edge), p.edge, 1.0))))

    # and its light on what is near
    rest = ~lit
    pinkc, tealc = (1.0, 0.24, 0.66), (0.20, 0.92, 0.86)
    front = p.facing((0, -1, 0), 0.0) | p.facing((0, 0, 1), 0.3)
    wall = D.part(p, "Wall", "HexRim", "Cap", "G_Mast") & front
    p.spill(D.part(p, "NeonA_Hex"), pinkc, radius=0.55, amount=0.60, onto=rest & wall, points=500)
    p.spill(D.part(p, "NeonB_Hex"), tealc, radius=0.55, amount=0.55, onto=rest & wall, points=700, seed=5)
    p.spill(D.part(p, "NeonA_Sign"), pinkc, radius=0.20, amount=0.38, onto=rest & D.part(p, "G_Sign", "G_Truss", "G_Lattice"), points=500)
    p.spill(D.part(p, "NeonA_Front", "NeonA_Riser"), pinkc, radius=0.40, amount=0.50, onto=rest & D.part(p, "Top", "Sub", "Ped*", "Riser", "Blocks", "Drawer", "G_Mat", "G_Kb"), points=700, seed=7)
    p.spill(D.part(p, "NeonA_Par"), pinkc, radius=0.30, amount=0.55, onto=rest & D.part(p, "G_Par", "G_Yoke", "G_Truss", "G_Lattice"), points=200, seed=21)
    p.spill(D.part(p, "NeonB_Par"), tealc, radius=0.30, amount=0.55, onto=rest & D.part(p, "G_Par", "G_Yoke", "G_Truss", "G_Lattice"), points=200, seed=22)
    p.spill(D.part(p, "NeonB_Mast", "NeonB_Back"), tealc, radius=0.35, amount=0.50, onto=rest & D.part(p, "G_Mast", "Modesty", "Ped*", "Wall", "G_Clamp") & front, points=700, seed=9)
    p.spill(D.part(p, "G_Lit_Key"), (1.0, 0.90, 0.72), radius=3.1, amount=0.38, onto=rest & D.part(p, "Top", "G_Mat", "G_Kb", "G_Keys", "G_Mouse", "G_Mixer", "G_Deck", "G_Mic", "G_Boom", "Riser"), points=300)
    p.spill(D.part(p, "G_Lit_Key"), (1.0, 0.90, 0.72), radius=0.5, amount=0.45, onto=rest & D.part(p, "G_KeyLight", "G_Yoke", "G_Truss", "G_Lattice"), points=300)
    p.spill(D.part(p, "G_Screen*"), (0.85, 0.55, 1.0), radius=1.0, amount=0.22, onto=rest & D.part(p, "Riser", "Top", "G_Kb", "G_Keys", "G_Mat", "G_Mon", "G_Stand"), points=700, seed=11)
    p.spill(D.part(p, "G_Lit_Kb", "G_Lit_Deck", "G_Lit_Mixer", "G_Lit_Mouse"), (1.0, 0.45, 0.85), radius=0.22, amount=0.40, onto=rest & D.part(p, "G_Mat", "Top", "G_Kb", "G_Deck", "G_Mixer", "G_Mouse"), points=700, seed=13)
