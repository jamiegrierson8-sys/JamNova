"""Tier 8, the luxury desk (after the eighth desk of the earlier collection, the user's favourite of it).

An executive's partner desk: old money, not bling. What matters, in order: the figured walnut with
its panels of burr, on every side; the top, bowed towards the sitter and inlaid with green leather
inside a line of brass; then the brass itself, kept to edges, feet, pulls and frames. On it: a
gilt-framed curved screen and two slim upright ones showing the markets in gold and green, a
banker's lamp with a green glass shade that throws a warm pool on the leather, an ivory keyboard in
a brass case, and three things a rich man keeps near: a globe, a decanter, a ledger.

Nothing leaves as Neon: nothing here glows that is not a screen or a lamp. The desk itself is the
furniture; the riser, the leather (as a desk mat is) and everything standing on the desk are
`G_...`: twelve studs of walnut starve the furniture's texture, and the two are about even so.
"""
import math

import numpy as np

import desk_tiers_v3 as D
import desk_v3_parts as P
from desk_tiers_v3 import FA, FF, FK, FX, TOP, UP, at, box, chamfer, cutrect, kit, lathe, prism, rect, ring, v1

N = 8
EMERALD, IVORY, BURL, SHADE, BULB, AMBER, SEA, CRYSTAL = (D.X[i] for i in range(8))
W = 12.4
BOW = 0.40                                                       # how far the front of the top swells towards the sitter
YF, YB = -1.75, 1.85                                             # the pedestals' front and back
PX0, PX1 = 3.05, 5.95                                            # a pedestal, from the kneehole to the end
CARC = TOP - 0.33                                                # the top of the carcass (the underside of the top's moulding)
LEATHER = (0.0, -0.62, 8.4, 2.5)                                 # the inlay: middle, width, depth
RISER = TOP + 0.44
LAMP = (-3.60, -0.24)
SHADE_C = (LAMP[1] - 0.08, TOP + 1.18)                           # the lamp shade's axis (y, z); it runs along x
GLOBE = (5.22, -0.02, TOP + 1.00, 0.58)                           # x, y, z of its middle, and its radius
TRAY = (5.00, -1.28)
CLOCK = (-5.22, 0.22, 14.0)
LEDGER = (-4.92, -1.30, 11.0)
DRAWERS = ((0.46, 1.06), (1.16, 1.76), (1.86, 2.48))
COLUMNS = [(sx * 5.87, y) for sx in (-1, 1) for y in (-1.67, 1.77)]      # three-quarter columns on the outer corners
WEIGHTS = {"G_Screen*": 1.35, "G_Keys": 1.5, "G_Dial": 2.2, "G_Ledger": 1.4, "G_Globe": 1.2, "G_Stand": 0.6, "G_Kb": 0.7, "G_Mon": 0.5, "G_Riser": 0.85,
           "G_Gold_Tray": 0.7, "G_Gold_Lamp": 0.85, "G_Pages": 0.5,
           "Soffit": 0.35, "Under": 0.15, "TopUnder": 0.75, "Plinth": 0.75, "Gold_Feet": 0.5, "Knee": 0.65, "Gold_Rail": 0.6,
           "Drawer*": 1.1, "Side*": 1.05, "Back*": 1.05}


def front_y(x):
    return -2.0 - BOW * (1.0 - (x / (W / 2)) ** 2)


def outline():
    """The top in plan: straight behind, bowed in front, its corners cut."""
    pts = [(-6.0 + 12.0 * i / 14, front_y(-6.0 + 12.0 * i / 14)) for i in range(15)]
    return D.ccw(pts + [(6.2, -1.82), (6.2, 2.0), (6.0, 2.2), (-6.0, 2.2), (-6.2, 2.0), (-6.2, -1.82)])


def lengths(outer, inner, runs, z0, z1, foot=None, crown=None):
    """A ring that runs round an outline, built as separate lengths that meet at mitres (`runs`
    are spans of the outline's points). As one ring it unwraps to hoops as large as the whole
    desk, which nothing else can share a place in the texture with; lengths unwrap to strips.
    `foot` and `crown` are other outer outlines for a sloped lower or upper edge."""
    n, made = len(outer), []
    for i0, i1 in runs:
        idx = [k % n for k in range(i0, i1 + 1)]

        def poly(o):
            return [o[k] for k in idx] + [inner[k] for k in reversed(idx)]
        if foot is not None:
            made.append(kit.loft(UP, [(poly(foot), z0), (poly(outer), z0 + 0.03), (poly(outer), z1)]))
        elif crown is not None:
            made.append(kit.loft(UP, [(poly(outer), z0), (poly(outer), z1 - 0.045), (poly(crown), z1)]))
        else:
            made.append(prism(UP, poly(outer), z0, z1))
    return made


ROUND = [(0, 14), (14, 17), (17, 18), (18, 21)]                  # the top's outline as four lengths: the bow, an end, the back, an end


def pull(c, fr, cx, cz, d, w=0.52, paint=None):
    """A brass drawer pull on a face at depth d: a back plate, two posts and a bar."""
    c.add("Gold_Pulls", paint, prism(fr, cutrect(cx, cz, w + 0.14, 0.18, 0.035), d - 0.006, d + 0.018))
    for s in (-1, 1):
        c.add("Gold_Pulls", paint, prism(fr, rect(cx + s * (w / 2 - 0.06), cz, 0.06, 0.11), d, d + 0.10))
    c.add("Gold_Pulls", paint, chamfer(prism(fr, rect(cx, cz, w, 0.06), d + 0.07, d + 0.13), width=0.012))


def panel(c, body, name, fr, face, shape, paint, pic, proud=0.035):
    """A raised panel of burr on a body's face. The face is cut away under it (the panel laps the
    hole all round, so the hole is never seen and is not kept): the wall under a panel would
    otherwise be carried in the texture twice. `shape` is (cx, cy, w, h, corner)."""
    cx, cy, w, h, k = shape
    body.pocket(fr, face, cutrect(cx, cy, w - 0.09, h - 0.09, k), 0.03)
    c.add(name, paint, chamfer(prism(fr, cutrect(cx, cy, w, h, k), face - 0.012, face + proud), width=0.014, where=at(fr, face + proud)))
    c.picture("colour", name, fr, cx, cy, w, h, pic, depth=face + proud, tol=0.012, cos=0.8)


def gilt_flat(c, x, y, z, w, h, pic, yaw, tag, shell, gold, lift=0.30, t=0.12, bezel=0.07):
    """A slim upright screen in a brass frame on a brass arm. (`P.monitor` with the frame a part of
    its own, and with the shell's face set back so that it does not lie just under the screen.)"""
    fr = P.face(x, y, z, yaw)
    cz = lift + h / 2
    sw, sh = w - 2 * bezel, h - 2 * bezel
    c.add("G_Mon", shell, chamfer(prism(fr, rect(0, cz, w, h), -t, -0.03), width=0.02))
    for a, b, wide in ((-1, 0, 0), (1, 0, 0), (0, -1, 1), (0, 1, 1)):          # the frame as four rails (as one ring it is a hoop in the texture)
        if wide:
            c.add("G_Gold_Frame", gold, prism(fr, rect(0, cz + b * (h / 2 - bezel / 2 + 0.0075), w + 0.03, bezel + 0.015), -0.045, 0.036))
        else:
            c.add("G_Gold_Frame", gold, prism(fr, rect(a * (w / 2 - bezel / 2 + 0.0075), cz, bezel + 0.015, sh), -0.045, 0.036))
    c.add("G_Screen" + tag, kit.flat(D.DARK, 0.6), prism(fr, rect(0, cz, sw + 0.012, sh + 0.012), -0.04, 0.008))
    c.picture("lit", "G_Screen" + tag, fr, 0, cz, sw, sh, pic, depth=0.008, tol=0.01, cos=0.9)
    back = -t - 0.10
    for b in (-1, 1):
        c.add("G_Gold_Frame", gold, prism(fr, rect(0, cz + b * (h / 2 - 0.14), w - 0.18, 0.06), -t - 0.014, -t + 0.006))
    c.add("G_Mon", shell, chamfer(prism(fr, cutrect(0, cz, w * 0.52, h * 0.56, 0.08), back, -t + 0.01), width=0.03))
    c.add("G_Stand", gold, chamfer(prism(fr, rect(0, cz, 0.34, 0.34), back - 0.07, back + 0.01), width=0.02))
    c.add("G_Stand", gold, lathe(P.top(*fr.p(0, 0, back - 0.16), yaw), 0, 0, [(0.065, 0.0), (0.065, cz + 0.12), (0.0, cz + 0.12)], sides=10))
    c.add("G_Stand", gold, chamfer(prism(fr, rect(0, cz, 0.12, 0.17), back - 0.21, back - 0.05), width=0.012))
    c.add("G_Stand", gold, lathe(P.top(*fr.p(0, 0, back - 0.16), yaw), 0, 0, [(0.20, 0.0), (0.20, 0.05), (0.11, 0.10), (0.0, 0.10)], sides=10))


def gilt_curved(c, x, y, z, w, h, pic, shell, gold, bend=34.0, n=7, lift=0.50, t=0.11, bezel=0.07, chin=0.06):
    """The wide curved screen in a brass frame. The shell and the frame's two rails are each
    one strip that follows the whole curve (built segment by segment, neighbours share planes at
    every joint), and the frame is a part of its own."""
    seg = w / n
    half = math.radians(bend / (n - 1)) / 2
    radius = seg / 2 / math.tan(half)
    cz = lift + h / 2
    sh, scz = h - 2 * bezel - chin, cz + chin / 2

    def strip(d0, d1, z0, z1, j0=0, j1=n):
        def pt(j, d):
            a, r = (j - n / 2) * 2 * half, (radius - d) / math.cos(half)
            return (x + r * math.sin(a), y - radius + r * math.cos(a))
        return prism(UP, D.ccw([pt(j, d0) for j in range(j0, j1 + 1)] + [pt(j, d1) for j in range(j1, j0 - 1, -1)]), z + z0, z + z1)

    c.add("G_Mon", shell, strip(-t, -0.03, cz - h / 2, cz + h / 2))
    c.add("G_Gold_Frame", gold, strip(-0.045, 0.034, cz + h / 2 - bezel, cz + h / 2 + 0.016), strip(-0.045, 0.034, cz - h / 2 - 0.016, cz - h / 2 + bezel + chin))
    c.add("G_Gold_Frame", gold, strip(-t - 0.014, -t + 0.006, cz - h / 2 + 0.11, cz - h / 2 + 0.17, 1, n - 1),
          strip(-t - 0.014, -t + 0.006, cz + h / 2 - 0.17, cz + h / 2 - 0.11, 1, n - 1))   # two lines of brass across its back (short of the ends, whose faces they would share)
    for i in range(n):
        k = i - (n - 1) / 2
        a = k * 2 * half
        fr = P.face(x + radius * math.sin(a), y - radius * (1 - math.cos(a)), z, math.degrees(a))
        left, right = (bezel if i == 0 else 0.0), (bezel if i == n - 1 else 0.0)
        if left or right:
            ex = -seg / 2 + bezel / 2 - 0.015 if left else seg / 2 - bezel / 2 + 0.015
            c.add("G_Gold_Frame", gold, prism(fr, rect(ex, cz, bezel + 0.03, h + 0.06), -0.06, 0.054))
        group = f"G_ScreenMc{i}"
        sx0, sx1 = -seg / 2 + left, seg / 2 - right
        c.add(group, kit.flat(D.DARK, 0.6), prism(fr, rect((sx0 + sx1) / 2, scz, sx1 - sx0, sh + 0.012), -0.04, 0.008))
        c.picture("lit", group, fr, -k * seg, scz, w - 2 * bezel, sh, pic, depth=0.008, tol=0.01, cos=0.9)
    fr = P.face(x, y, z, 0.0)
    c.add("G_Mon", shell, chamfer(prism(fr, cutrect(0, cz, w * 0.34, h * 0.56, 0.08), -t - 0.12, -t + 0.01), width=0.03))
    c.add("G_Gold_Frame", gold, prism(fr, D.ccw([(-0.17, cz - h / 2 + 0.03), (0.0, cz - h / 2 - 0.05), (0.17, cz - h / 2 + 0.03), (0.0, cz - h / 2 + 0.11)]), 0.02, 0.058))   # a lozenge under the screen
    back = -t - 0.12
    c.add("G_Stand", gold, chamfer(prism(fr, rect(0, (cz + 0.04) / 2, 0.30, cz - 0.04), back - 0.09, back + 0.01), width=0.015))
    c.add("G_Stand", gold, chamfer(prism(fr, cutrect(0, 0.03, 1.9, 0.08, 0.025), back - 0.38, 0.16), width=0.02))
    c.add("G_Stand", gold, chamfer(prism(fr, cutrect(0, 0.10, 0.9, 0.08, 0.02), back - 0.26, back + 0.10), width=0.015))


def arch(cy, cz, r, a0=-12.0, a1=192.0, n=10):
    return [(cy + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def desk():
    c = D.Desk(N, 6.1)
    add = c.add
    walnut, walnut_d = c.t(D.WALNUT, 0.30, 0.84), c.t(D.WALNUT, 0.08, 0.50)
    top_w = kit.flat(D.WALNUT, 0.66)
    gold, burl = c.t(D.GOLD, 0.22, 0.86), kit.flat(BURL, 0.6)
    ivory, dark = c.t(IVORY, 0.35, 0.95), c.t(D.BLACK, 0.40, 0.85)
    out = outline()

    # the top: a bowed slab, a fillet of brass under its edge, a moulding; green leather let in, inside a brass line
    slab = kit.loft(UP, [(kit.inset(out, 0.14), TOP - 0.16), (out, TOP - 0.16), (out, TOP - 0.035), (kit.inset(out, 0.035), TOP)])
    top = c.body("Top", slab, top_w)                               # (its underside is drawn in to a face the moulding hides)
    lea = cutrect(LEATHER[0], LEATHER[1], LEATHER[2], LEATHER[3], 0.22)
    top.seat("G_Leather", UP, TOP, lea, kit.flat(EMERALD, 0.50), depth=0.04, proud=-0.008)
    c.picture("colour", "G_Leather", UP, LEATHER[0], LEATHER[1], LEATHER[2], LEATHER[3], "tooling", depth=TOP - 0.008, tol=0.01, cos=0.8)
    top.pocket(UP, TOP, cutrect(0.0, 1.43, 10.4, 1.05, 0.10), 0.03)   # nothing of the top is kept under the riser
    add("G_Gold_Inlay", gold, *lengths(kit.inset(lea, -0.055), kit.inset(lea, 0.022), [(0, 2), (2, 4), (4, 6), (6, 8)], TOP - 0.03, TOP + 0.013))
    add("Gold_Edge", gold, *lengths(kit.inset(out, -0.03), kit.inset(out, 0.115), ROUND, TOP - 0.205, TOP - 0.145))
    add("TopUnder", walnut_d, *lengths(kit.inset(out, 0.09), [(px * 0.95, py * 0.75) for px, py in out], ROUND, TOP - 0.34, TOP - 0.10, foot=kit.inset(out, 0.12)))
    add("Soffit", walnut_d, box(-PX0 - 0.012, PX0 + 0.012, -1.95, 1.80, TOP - 0.31, TOP - 0.15, e=0.0))

    # two pedestals: three drawers between a pilaster and a column, a panel of burr on the end and behind
    for sx, tag in ((-1, "L"), (1, "R")):
        a, b = sorted((sx * PX0, sx * PX1))
        car = c.body("Carcass" + tag, box(a, b, YF, YB, 0.34, CARC + 0.04, e=0.0), walnut)
        dx, dw = sx * 4.465, 2.11
        for i, (z0, z1) in enumerate(DRAWERS):
            panel(c, car, f"Drawer{tag}{i}", FA, -YF, (dx, (z0 + z1) / 2, dw, z1 - z0, 0.03), burl, "burl-drawer", proud=0.04)
            pull(c, FA, dx, (z0 + z1) / 2, -YF + 0.04, paint=gold)
        fr, cx = (FX, 0.05) if sx > 0 else (FK, -0.05)
        panel(c, car, "Side" + tag, fr, PX1, (cx, 1.46, 2.74, 1.96, 0.04), burl, "burl-side")
        panel(c, car, "Back" + tag, FF, YB, (-sx * 4.335, 1.46, 2.37, 1.96, 0.04), burl, "burl-back")
        pa, pb = sorted((sx * (PX0 + 0.014), sx * (PX0 + 0.33)))
        add("Pilaster", walnut_d, box(pa, pb, YF - 0.05, YF + 0.02, 0.36, CARC, e=0.0))
        add("Gold_Trim", gold, box(pa - 0.02, pb + 0.02, YF - 0.08, YF - 0.006, 0.40, 0.53, e=0.0), box(pa - 0.02, pb + 0.02, YF - 0.08, YF - 0.006, CARC - 0.20, CARC - 0.06, e=0.0))
        la, lb = sorted((sx * (PX0 - 0.12), sx * (PX1 + 0.17)))
        pc, pw, pd = ((la + lb) / 2, (YF + YB) / 2), lb - la, YB - YF + 0.34
        add("Plinth", walnut_d, *lengths(D.ccw(rect(pc[0], pc[1], pw, pd)), D.ccw(rect(pc[0], pc[1], pw - 0.60, pd - 0.60)), [(0, 1), (1, 2), (2, 3), (3, 4)], 0.10, 0.36,
                                         crown=D.ccw(rect(pc[0], pc[1], pw - 0.09, pd - 0.09))))
        add("Under", walnut_d, box(pc[0] - pw / 2 + 0.28, pc[0] + pw / 2 - 0.28, pc[1] - pd / 2 + 0.28, pc[1] + pd / 2 - 0.28, 0.12, 0.345, e=0.0))   # shuts the carcass's floor in
        for fx in (la + 0.24, lb - 0.24):
            for fy in (YF + 0.07, YB - 0.07):
                add("Gold_Feet", gold, lathe(UP, fx, fy, [(0.0, 0.0), (0.13, 0.0), (0.19, 0.045), (0.19, 0.085), (0.12, 0.115), (0.0, 0.115)], sides=12))
    for x, y in COLUMNS:
        add("Column", walnut_d, lathe(UP, x, y, [(0.0, 0.47), (0.185, 0.47), (0.185, CARC - 0.14), (0.0, CARC - 0.14)], sides=16))
        add("Gold_Trim", gold, lathe(UP, x, y, [(0.0, 0.35), (0.24, 0.35), (0.24, 0.42), (0.205, 0.455), (0.205, 0.50), (0.0, 0.50)], sides=16),
            lathe(UP, x, y, [(0.0, CARC - 0.17), (0.205, CARC - 0.17), (0.205, CARC - 0.125), (0.24, CARC - 0.09), (0.24, CARC + 0.004), (0.0, CARC + 0.004)], sides=16))

    # between them: a pencil drawer under the top, a panel of burr behind the knees, a brass rail for the feet
    knee = c.body("Knee", box(-PX0 - 0.01, PX0 + 0.01, -1.70, -0.55, 2.24, CARC + 0.04, e=0.0), walnut)
    panel(c, knee, "Pencil", FA, 1.70, (0.0, 2.43, 5.70, 0.27, 0.03), burl, "burl-pencil")
    for x in (-1.55, 1.55):
        pull(c, FA, x, 2.43, 1.735, w=0.40, paint=gold)
    mod = c.body("Knee", box(-PX0 - 0.01, PX0 + 0.01, 1.50, 1.72, 0.50, CARC + 0.04, e=0.0), walnut)
    panel(c, mod, "Modesty", FF, 1.72, (0.0, 1.56, 5.50, 1.72, 0.05), burl, "burl-wide", proud=0.03)
    for sx in (-1, 1):                                               # a curved bracket in each corner of the kneehole
        pts = [(3.07, 2.27), (2.35, 2.27)] + [(2.35 + 0.66 * math.cos(math.radians(a)), 1.55 + 0.66 * math.sin(math.radians(a))) for a in range(90, -1, -15)] + [(3.07, 1.55)]
        add("Bracket", walnut_d, prism(FA, D.ccw([(sx * px, pz) for px, pz in pts]), 1.52, 1.68))
    add("Gold_Rail", gold, v1.rod((-PX0 - 0.02, -0.35, 0.62), (PX0 + 0.02, -0.35, 0.62), 0.065, sides=8))

    # ---- on the desk (the equipment's texture) ----
    # a low riser of walnut with a line of brass, for the screens
    riser = c.body("G_Riser", chamfer(prism(UP, cutrect(0.0, 1.43, 10.6, 1.25, 0.14), TOP - 0.012, RISER), width=0.03, where=at(UP, RISER)), c.t(D.WALNUT, 0.45, 0.90))
    for i, x in enumerate((-3.54, -1.18, 1.18, 3.54)):                # four small drawers of burr along its front
        panel(c, riser, f"G_RDrawer{i}", FA, -0.805, (x, TOP + 0.215, 2.16, 0.27, 0.03), burl, "burl-small", proud=0.03)
        add("G_Gold_Knobs", gold, lathe(FA, x, TOP + 0.215, [(0.0, -0.78), (0.035, -0.78), (0.035, -0.74), (0.06, -0.72), (0.06, -0.695), (0.0, -0.685)], sides=8))

    gilt_curved(c, 0.0, 1.64, RISER - 0.01, 6.0, 2.1, "main", dark, gold, bend=38.0, n=7, lift=0.42)
    for sx, tag, pic in ((-1, "L", "tickers"), (1, "R", "estate")):
        gilt_flat(c, sx * 4.6, 1.38, RISER - 0.01, 1.6, 2.6, pic, sx * 28, tag, dark, gold)

    lz = TOP - 0.02                                                  # things on the leather sink a hair into it
    P.keyboard(c, -0.35, -1.12, lz, w=3.4, d=1.2, layout="tkl", case=gold, caps=kit.flat(IVORY, 0.70), front=0.10, back=0.26)
    P.mouse(c, 2.45, -1.10, lz, yaw=-5, body=ivory, accent=gold, wheel=kit.flat(D.GOLD, 0.7), light="G_Gold_MouseTrim")

    # the banker's lamp: a brass foot and stem, a trough of green glass turned down on the desk
    lx, ly = LAMP
    sy, sz = SHADE_C
    add("G_Gold_Lamp", gold, chamfer(prism(UP, D.rrect(lx, ly + 0.16, 1.08, 0.70, 0.17, steps=4), TOP - 0.02, TOP + 0.07), width=0.025, where=at(UP, TOP + 0.07)),
        chamfer(prism(UP, D.rrect(lx, ly + 0.18, 0.70, 0.44, 0.13, steps=4), TOP + 0.06, TOP + 0.15), width=0.025, where=at(UP, TOP + 0.15)))
    stem = kit.fillet([(lx, sy + 0.50, TOP + 0.13), (lx, sy + 0.50, sz + 0.43), (lx, sy + 0.04, sz + 0.43)], 0.22, steps=5)
    add("G_Gold_Lamp", gold, D.common.soft(kit.pipe(stem, 0.052, sides=8)))
    add("G_Gold_Lamp", gold, lathe(UP, lx, sy + 0.50, [(0.0, TOP + 0.13), (0.10, TOP + 0.13), (0.10, TOP + 0.19), (0.075, TOP + 0.26), (0.0, TOP + 0.26)], sides=10))
    x0, x1 = lx - 0.88, lx + 0.88

    def shell(r):
        return arch(sy, sz, r, n=14) + arch(sy, sz, r - 0.045, n=14)[::-1]
    add("G_LampShade", kit.flat(SHADE, 0.34), kit.loft(FX, [(shell(0.30), x0), (shell(0.365), x0 + 0.07), (shell(0.40), x0 + 0.22), (shell(0.40), x1 - 0.22), (shell(0.365), x1 - 0.07), (shell(0.30), x1)]))
    for xe, s in ((x0, -1), (x1, 1)):
        add("G_Gold_Lamp", gold, prism(FX, arch(sy, sz, 0.322, n=14), *sorted((xe - s * 0.012, xe + s * 0.035))))
    add("G_Gold_Lamp", gold, prism(FX, rect(sy, sz + 0.395, 0.13, 0.06), x0 + 0.20, x1 - 0.20))       # the spine along the shade's back
    add("G_Lit_Bulb", kit.flat(BULB, 0.95), v1.rod((x0 + 0.03, sy, sz + 0.05), (x1 - 0.03, sy, sz + 0.05), 0.095, sides=8))
    add("G_Gold_Lamp", gold, v1.rod((lx + 0.50, sy - 0.26, sz + 0.20), (lx + 0.50, sy - 0.26, sz - 0.40), 0.016, sides=5),
        lathe(UP, lx + 0.50, sy - 0.26, [(0.0, sz - 0.48), (0.04, sz - 0.45), (0.04, sz - 0.40), (0.0, sz - 0.38)], sides=6))

    # a carriage clock, brass with an ivory dial
    fc = P.face(CLOCK[0], CLOCK[1], TOP - 0.012, CLOCK[2])
    add("G_Gold_Clock", gold, chamfer(prism(fc, rect(0, 0.06, 0.74, 0.12), -0.25, 0.25), width=0.025),
        chamfer(prism(fc, rect(0, 0.43, 0.58, 0.66), -0.18, 0.18), width=0.02),
        chamfer(prism(fc, rect(0, 0.79, 0.68, 0.09), -0.23, 0.23), width=0.025))
    add("G_Gold_Clock", gold, ring(fc, kit.ngon(0, 0.44, 0.245, 16), kit.ngon(0, 0.44, 0.195, 16), 0.165, 0.215))
    add("G_Dial", ivory, prism(fc, kit.ngon(0, 0.44, 0.205, 16), 0.15, 0.195))
    c.picture("colour", "G_Dial", fc, 0, 0.44, 0.41, 0.41, "dial", depth=0.195, tol=0.01, cos=0.8)
    handle = kit.fillet([tuple(fc.p(-0.17, 0.80, 0.0)), tuple(fc.p(-0.17, 0.98, 0.0)), tuple(fc.p(0.17, 0.98, 0.0)), tuple(fc.p(0.17, 0.80, 0.0))], 0.07, steps=3)
    add("G_Gold_Clock", gold, D.common.soft(kit.pipe(handle, 0.024, sides=6)))

    # a globe in a brass meridian
    gx, gy, gz, gr = GLOBE
    add("G_Gold_Globe", gold, lathe(UP, gx, gy, [(0.0, TOP - 0.012), (0.40, TOP - 0.012), (0.40, TOP + 0.05), (0.27, TOP + 0.10), (0.09, TOP + 0.16), (0.065, gz - gr - 0.10), (0.0, gz - gr - 0.10)], sides=12))
    add("G_Gold_Globe", gold, ring(D.Frame((gx, gy, gz), (0, -1, 0)), kit.ngon(0, 0, gr + 0.115, 24), kit.ngon(0, 0, gr + 0.05, 24), -0.035, 0.035))
    tilt = math.radians(23.0)
    ax = (math.sin(tilt), 0.0, math.cos(tilt))
    add("G_Gold_Globe", gold, v1.rod(tuple(g - (gr + 0.08) * q for g, q in zip((gx, gy, gz), ax)), tuple(g + (gr + 0.08) * q for g, q in zip((gx, gy, gz), ax)), 0.032, sides=6))
    add("G_Globe", kit.flat(SEA, 0.6), lathe(UP, gx, gy, [(gr * math.sin(math.pi * i / 14), gz - gr * math.cos(math.pi * i / 14)) for i in range(15)], sides=24, soft=True))

    # a decanter and two tumblers on a brass tray
    tx, ty = TRAY
    add("G_Gold_Tray", gold, chamfer(prism(UP, D.rrect(tx, ty, 1.50, 0.92, 0.18, steps=3), TOP - 0.012, TOP + 0.04), width=0.018, where=at(UP, TOP + 0.04)))
    z0 = TOP + 0.03
    crystal = kit.flat(CRYSTAL, 0.6)
    k = 1.32
    dprof = [(0.0, 0.0), (0.19, 0.0), (0.215, 0.06), (0.215, 0.40), (0.09, 0.54), (0.065, 0.66), (0.10, 0.69), (0.0, 0.69)]
    sprof = [(0.0, 0.68), (0.05, 0.68), (0.105, 0.78), (0.06, 0.88), (0.0, 0.90)]
    gprof = [(0.0, 0.0), (0.095, 0.0), (0.115, 0.22), (0.095, 0.22), (0.08, 0.10), (0.0, 0.10)]
    add("G_Crystal", crystal, lathe(UP, tx - 0.32, ty + 0.05, [(r * k, z0 + h * k) for r, h in dprof], sides=10), lathe(UP, tx - 0.32, ty + 0.05, [(r * k, z0 + h * k) for r, h in sprof], sides=10))
    for dx, dy in ((0.30, 0.21), (0.40, -0.20)):
        add("G_Crystal", crystal, lathe(UP, tx + dx, ty + dy, [(r * k, z0 + h * k) for r, h in gprof], sides=8))

    # a ledger and a pen
    ft = P.top(LEDGER[0], LEDGER[1], TOP - 0.012, LEDGER[2])
    add("G_Ledger", kit.flat(EMERALD, 0.5), prism(ft, D.rrect(0, 0, 0.86, 1.14, 0.04, steps=2), 0.0, 0.045), prism(ft, D.rrect(0, 0, 0.86, 1.14, 0.04, steps=2), 0.115, 0.16))
    add("G_Pages", ivory, prism(ft, rect(0.02, 0.0, 0.74, 1.04), 0.04, 0.12))
    c.picture("colour", "G_Ledger", ft, 0, 0, 0.86, 1.14, "ledger", depth=0.16, tol=0.01, cos=0.8)
    add("G_Gold_Pen", gold, v1.rod(tuple(ft.p(-0.22, -0.30, 0.185)), tuple(ft.p(0.20, 0.34, 0.185)), 0.030, sides=6))
    return c.done()


def rim_distance(xy, poly):
    """How far each point (n, 2) lies inside a polygon's nearest edge."""
    best = np.full(len(xy), 1.0e9)
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        ab = np.array([bx - ax, by - ay])
        t = np.clip(((xy - np.array([ax, ay])) @ ab) / (ab @ ab), 0.0, 1.0)
        best = np.minimum(best, np.linalg.norm(xy - (np.array([ax, ay]) + t[:, None] * ab), axis=1))
    return best


def paint(p, c):
    jp = D.jp
    z = p.P[..., 2]
    gold = D.part(p, "Gold*", "G_Gold*", "G_Stand", "G_Kb", "G_MouseWheel")
    panels = D.part(p, "Drawer*", "Side*", "Back*", "Pencil", "Modesty", "G_RDrawer*")
    leather = D.part(p, "G_Leather", "G_Ledger")
    top = D.part(p, "Top")

    # what things are made of
    D.wood(p, D.part(p, "Top", "TopUnder", "Soffit", "Under", "Plinth", "Knee", "Bracket", "G_Riser"), axis=0, seed=3, lines=2.0, strength=0.40)
    D.wood(p, D.part(p, "Carcass*", "Pilaster", "Column"), axis=2, seed=5, lines=2.4, strength=0.36)
    pil = D.part(p, "Pilaster")
    if pil.any():                                                    # flutes down the pilasters, and round the columns
        k = (np.sin(p.P[..., 0] * (2 * np.pi / 0.066)) > 0.15) & (z > 0.62) & (z < CARC - 0.30) & (p.N[..., 1] < -0.7)
        p.tint(pil, (0.50, 0.40, 0.34), 0.55 * k.astype(np.float64))
    col = D.part(p, "Column")
    for x, y in COLUMNS:
        m = col & (np.hypot(p.P[..., 0] - x, p.P[..., 1] - y) < 0.3)
        if m.any():
            k = (np.sin(np.arctan2(p.P[..., 1] - y, p.P[..., 0] - x) * 16.0) > 0.15) & (z > 0.62) & (z < CARC - 0.30)
            p.tint(m, (0.50, 0.40, 0.34), 0.55 * k.astype(np.float64))
    if leather.any():                                               # leather: a soft, slow mottle and a fine grain, no speckle
        q = p.P[leather]
        p.colour[leather] = np.clip(p.colour[leather] * (0.90 + 0.14 * jp.noise(q, 0.45, 4) + 0.08 * jp.noise(q, 0.05, 6))[:, None], 0.0, 1.0)
    up = p.facing((0, 0, 1), 0.9)
    edge = top & up
    if edge.any():                                                   # the top is cross-banded: a darker border, and a hair of brass inside it
        d = rim_distance(p.P[edge][:, :2], outline())
        cc = p.colour[edge]
        cc = cc * (1.0 - 0.34 * (1.0 - jp.smooth(0.27, 0.285, d)))[:, None]
        line = (jp.smooth(0.285, 0.295, d) * (1.0 - jp.smooth(0.325, 0.335, d)))[:, None]
        p.colour[edge] = cc + (np.array([0.86, 0.66, 0.28]) - cc) * line
    p.vary(gold, 0.04, 0.5, seed=2, warm=0.05)
    g = D.part(p, "G_Globe")
    if g.any():                                                      # land in pale gold on a green sea, and a few parallels
        q = p.P[g]
        n = jp.noise(q, 0.46, 5) * 0.62 + jp.noise(q, 0.17, 7) * 0.38
        land = jp.smooth(0.50, 0.545, n)[:, None]
        lat = (np.abs(((q[:, 2] - GLOBE[2]) / 0.19 + 0.5) % 1.0 - 0.5) < 0.035)[:, None]
        sea = p.colour[g] * (0.82 + 0.36 * jp.noise(q, 0.5, 9))[:, None]
        cgl = sea + (np.array([0.86, 0.70, 0.36]) * (0.85 + 0.3 * jp.noise(q, 0.08, 3))[:, None] - sea) * land
        p.colour[g] = np.clip(cgl + lat * (1.0 - land) * 0.10, 0.0, 1.0)
    cr = D.part(p, "G_Crystal")
    if cr.any():                                                     # what is in the decanter and the glasses
        near = np.hypot(p.P[..., 0] - (TRAY[0] - 0.32), p.P[..., 1] - (TRAY[1] + 0.05)) < 0.34
        level = np.where(near, TOP + 0.46, TOP + 0.185)
        full = cr & (z < level) & (z > TOP + 0.03)
        p.fill(full, tuple(v / 255.0 for v in (214, 128, 34)), 0.88)
        p.gradient(full, 2, TOP + 0.03, TOP + 0.46, dark=0.72, bright=1.15)
    D.jobs(p, c, "colour")

    # light and shadow. Wood and leather are left without glints; brass and cut glass catch the light
    D.shade(p, occlusion=0.74, light=0.20, edge=0.07)
    p.edges(0.016, 0.34, mask=gold, colour=(1.0, 0.95, 0.74))
    p.tint(gold, (0.74, 0.54, 0.30), 0.34 * np.clip(1.0 - np.abs(p.N[..., 2]), 0.0, 1.0))         # upright brass is deeper than brass that faces the sky
    jp.gloss(p, gold, (0.30, -0.55, 0.78), power=7.0, amount=0.34, colour=(1.0, 0.92, 0.62))
    jp.gloss(p, gold, (0.62, -0.76, 0.18), power=5.0, amount=0.16, colour=(1.0, 0.88, 0.56))
    p.tint(gold, (0.80, 0.62, 0.42), 0.28 * np.clip(-p.N[..., 2] * 1.4 + 0.1, 0.0, 1.0))        # brass that looks down reflects the dark floor
    if cr.any():
        p.edges(0.014, 0.55, mask=cr, colour=(1.0, 1.0, 1.0))
        jp.gloss(p, cr, (0.35, -0.6, 0.6), power=9.0, amount=0.55, colour=(1.0, 1.0, 1.0))
    p.sheen(top & up, (1.0, 0.45, 0.0), -3.1, 0.75, amount=0.10, colour=(1.0, 0.92, 0.80))     # the polish on the top: two soft reflections
    p.sheen(top & up, (1.0, 0.45, 0.0), 3.4, 0.40, amount=0.07, colour=(1.0, 0.92, 0.80))
    if panels.any():
        jp.gloss(p, panels, (0.25, -0.5, 0.82), power=3.0, amount=0.06, colour=(1.0, 0.9, 0.75))
    if g.any():
        jp.gloss(p, g, (0.35, -0.55, 0.75), power=12.0, amount=0.40, colour=(1.0, 1.0, 0.95))

    # what is lit
    lit = D.lit(p)
    p.colour[lit] = p.base[lit]
    D.jobs(p, c, "lit")
    rest = ~lit
    shade = D.part(p, "G_LampShade")
    if shade.any():                                                  # green glass lit from inside: white within, glowing without
        ry, rz = p.P[..., 1] - SHADE_C[0], z - SHADE_C[1]
        inward = (p.N[..., 1] * ry + p.N[..., 2] * rz) < 0
        p.fill(shade & inward, (1.0, 0.96, 0.82), 0.92)
        outer = shade & ~inward
        glow = np.clip(1.0 - (z - (SHADE_C[1] - 0.10)) / 0.50, 0.0, 1.0)           # brightest along its lower edge, where the light is
        p.gradient(outer, 2, SHADE_C[1] - 0.10, SHADE_C[1] + 0.40, dark=1.06, bright=0.70)
        p.add(outer, (0.25, 1.0, 0.60), 0.15 * glow)
        jp.gloss(p, outer, (0.05, -0.62, 0.78), power=40.0, amount=0.45, colour=(0.9, 1.0, 0.95))
        rest = rest & ~shade
    # the pool of light under the lamp (painted by place: in the furniture's pass the lamp is not there to throw it)
    pool = rest & D.part(p, "Top", "G_Leather", "G_Gold_Inlay", "G_Gold_Lamp", "G_Kb", "G_Keys", "G_Ledger", "G_Pages") & (z < TOP + 0.35)
    if pool.any():
        d2 = ((p.P[..., 0] - LAMP[0]) / 1.35) ** 2 + ((p.P[..., 1] - (SHADE_C[0] - 0.16)) / 0.95) ** 2
        p.add(pool, (1.0, 0.82, 0.44), 0.40 * np.exp(-d2) * np.clip(p.N[..., 2], 0.0, 1.0))
    bulb = D.part(p, "G_Lit_Bulb")
    if bulb.any():
        p.spill(bulb, (1.0, 0.84, 0.50), radius=1.4, amount=0.30, onto=rest & D.part(p, "G_Gold_Lamp", "G_Gold_Clock", "G_Kb"), points=400)
    screens = D.part(p, "G_Screen*")
    if screens.any():
        p.spill(screens, (1.0, 0.84, 0.52), radius=0.8, amount=0.20, onto=rest & D.part(p, "G_Riser", "G_RDrawer*", "G_Stand", "G_Gold_Frame", "G_Leather", "G_Keys"), points=700)
