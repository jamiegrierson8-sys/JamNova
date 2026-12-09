"""Chair tier 7 (C77): the cockpit seat that goes with the elite battlestation.

The desk is a command post: matt black, blue gunmetal armour, cyan along the main wing, magenta
along the return. Its seat is the pilot's: you sit down INTO it. What matters, in order: the
winged silhouette (deep wings at the shoulders, the head and the thighs, on a pedestal that
stands on a twelve-sided floor plate with four hydraulic struts); the light (cyan along every
wing, round the plate and down the spine behind; magenta in the buckle, the stick and the vents
of the pack on its back); the five-point harness lying ready on black cushions piped in cyan;
the two arm pods (a stick on the right, a throttle and keys on the left).

It is seen mostly from behind, at the desk: the back carries bolted plates, a lit spine, a
power pack with glowing vents and a grab handle.

The sitter looks to +Y; the back is at -Y. The origin is on the floor under the middle of the seat.
Cyan leaves as NeonA, magenta as NeonB.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, FK, FX, UP, Frame, bolt, box, chamfer, jp, kit, lathe, prism, rect, ring, soft, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "chairs", "chair-tier-07-v1", "CHAIR07", 6.1
GLOW, GLOW2, ARMOUR, PAD, SHELL, BELT, PIPE = (H.X[i] for i in range(7))
NEON = {"A": (40, 220, 255), "B": (255, 50, 200)}
RAKE = math.radians(10.0)
BO = (0.0, -1.05, 1.85)                                          # where the back's front face meets the seat
BK = Frame(BO, (0.0, math.cos(RAKE), math.sin(RAKE)), up=(0.0, -math.sin(RAKE), math.cos(RAKE)))      # the back, seen by the sitter: p(-x, up the back, out to the sitter)
BB = Frame(BO, (0.0, -math.cos(RAKE), -math.sin(RAKE)), up=(0.0, -math.sin(RAKE), math.cos(RAKE)))    # the back, seen from behind: p(x, up the back, out behind)
REAR = 0.30                                                      # the back shell's thickness
SEAT_TOP = 2.06
# cushions: (frame, cx, cy, w, h, corner radius, d0, d1, bulge)
PADS = {"Seat": (UP, 0.0, 0.08, 2.36, 2.56, 0.30, 1.78, SEAT_TOP, 0.04),
        "Lumbar": (BK, 0.0, 0.56, 1.92, 1.08, 0.26, -0.02, 0.20, 0.035),
        "Mid": (BK, 0.0, 1.75, 1.76, 1.08, 0.26, -0.02, 0.20, 0.035),
        "Shoulder": (BK, 0.0, 2.94, 2.30, 1.08, 0.28, -0.02, 0.20, 0.035),
        "Head": (BK, 0.0, 4.24, 0.92, 0.66, 0.22, -0.02, 0.22, 0.05)}
WEIGHTS = {"Pad*": 1.3, "Belt*": 1.1, "Shell": 0.75, "Plate*": 1.1, "Wing*": 1.1, "Pod": 1.1, "PodTop": 1.2, "Pack": 1.0, "Base": 0.5, "BaseTop": 0.6, "Strut*": 0.5, "Column": 0.45,
           "Pan": 0.5, "PodArm": 0.6, "Spine": 0.8, "Neon*": 0.3}
ATTACH = {"Seat": dict(at=(0.0, 0.05, 2.10), yaw=0.0, note="the sitter's hips; looks to +Y")}
INFO = dict(tier=7, name="Cockpit seat", category="chair", desk="desk-tier-07-v3",
            notes="Armoured pilot's seat on a pedestal and floor plate; harness, arm pods (stick right, throttle left). NeonA cyan, NeonB magenta. "
                  "At the desk it stands at the desk's seat line (x = -0.4 in the desk's own drawing), its pods clear of the desk's edge.")
WITH = [dict(slug="desk-tier-07-v3", at=(0.4, 0.85, 0.0))]
VIEWS_WITH = [("at the desk, from behind", (-0.6, -1.0, 0.55)), ("from the side", (-1.0, -0.25, 0.3)), ("from above", (-0.2, -0.6, 1.2))]
VIEWS = [("front left", (-0.75, 1.0, 0.45)), ("back right", (0.8, -1.0, 0.5)), ("side", (1.0, 0.05, 0.25)), ("back", (-0.25, -1.0, 0.35)), ("above", (0.25, 0.6, 1.3)), ("front", (0.1, 1.0, 0.3))]


def strip(fr, a, b, w, d0, d1):
    """A flat strap from a to b (in the frame's plane), w wide, between depths d0 and d1."""
    (ax, ay), (bx, by) = a, b
    length = math.hypot(bx - ax, by - ay)
    nx, ny = -(by - ay) / length * w / 2, (bx - ax) / length * w / 2
    return prism(fr, [(ax - nx, ay - ny), (bx - nx, by - ny), (bx + nx, by + ny), (ax + nx, ay + ny)], d0, d1)


def mirror(outline):
    return [(-x, y) for x, y in reversed(outline)]


def make():
    c = H.Asset(MOD)
    add = c.add
    shell, shell_d = c.t(SHELL, 0.22, 0.72), c.t(SHELL, 0.08, 0.46)
    armour, armour_l = c.t(ARMOUR, 0.22, 0.72), c.t(ARMOUR, 0.36, 0.86)
    steel, dark = c.t(H.STEEL, 0.35, 0.90), c.t(H.DARK, 0.3, 0.7)
    pad = c.t(PAD, 0.35, 0.90)
    belt = c.t(BELT, 0.25, 0.70)
    cyan, pink = kit.flat(GLOW, 0.8), kit.flat(GLOW2, 0.8)

    # ------------------------------------------------------------------ the floor plate, the pedestal, the struts
    add("Base", shell, chamfer(prism(UP, kit.ngon(0, 0, 2.0, 12), 0.0, 0.13), width=0.035))
    add("BaseTop", armour, chamfer(prism(UP, kit.ngon(0, 0, 1.58, 12), 0.12, 0.27), width=0.04))
    add("NeonA_Base", cyan, ring(UP, kit.ngon(0, 0, 2.028, 12), kit.ngon(0, 0, 1.94, 12), 0.045, 0.095))
    for k in range(12):
        a = math.radians(30 * k + 15)
        add("Bolts", steel, bolt(UP, 1.76 * math.cos(a), 1.76 * math.sin(a), 0.13, r=0.055))
    add("Column", shell_d, lathe(UP, 0, 0, [(0.66, 0.26), (0.66, 0.44), (0.50, 0.56), (0.50, 0.96), (0.56, 1.0), (0.56, 1.08)], sides=12))
    add("Piston", steel, lathe(UP, 0, 0, [(0.36, 1.05), (0.36, 1.30)], sides=12))
    add("Column", armour, lathe(UP, 0, 0, [(0.62, 1.24), (0.86, 1.34), (0.86, 1.44)], sides=12))
    for k in range(4):                                                   # four hydraulic struts, on the diagonals
        a = math.radians(45 + 90 * k)
        ca, sa = math.cos(a), math.sin(a)
        foot, head = (1.34 * ca, 1.34 * sa, 0.30), (0.94 * ca, 0.94 * sa, 1.40)
        mid = tuple(f + (h - f) * 0.60 for f, h in zip(foot, head))
        add("Strut", shell_d, v1.rod(foot, mid, 0.115, sides=10))
        add("StrutRod", steel, v1.rod(tuple(f + (h - f) * 0.5 for f, h in zip(foot, head)), head, 0.06, sides=8))
        add("Strut", armour, chamfer(prism(UP, kit.ngon(1.36 * ca, 1.36 * sa, 0.20, 6), 0.26, 0.40), width=0.02))
        add("Strut", armour, chamfer(prism(UP, kit.ngon(0.93 * ca, 0.93 * sa, 0.17, 6), 1.33, 1.44), width=0.02))

    # ------------------------------------------------------------------ the seat: a pan between two thigh wings
    add("Pan", shell, box(-1.22, 1.22, -1.32, 1.30, 1.42, 1.80, c=0.14, e=0.03))
    add("Pan", armour, chamfer(prism(FA, [(-0.95, 1.50), (0.95, 1.50), (0.80, 1.74), (-0.80, 1.74)], -1.345, -1.28), width=0.02))      # a nose plate under the knees
    thigh = [(-1.42, 1.50), (1.22, 1.50), (1.42, 1.72), (1.42, 2.12), (1.04, 2.36), (-0.20, 2.47), (-0.86, 2.47), (-1.22, 3.02), (-1.52, 2.97)]
    add("WingThigh", armour, chamfer(prism(FX, thigh, 1.20, 1.46), width=0.035), chamfer(prism(FX, thigh, -1.46, -1.20), width=0.035))
    light = [(-0.74, 2.27), (-0.20, 2.27), (1.00, 2.16), (1.00, 2.235), (-0.20, 2.345), (-0.74, 2.345)]
    add("NeonA_Thigh", cyan, prism(FX, light, 1.45, 1.478), prism(FX, light, -1.478, -1.45))
    hub = (-0.74, 1.93)                                                  # the desk's lit hexagon, small, on each flank
    for fr in (FX, FK):
        yy = hub[0] if fr is FX else -hub[0]
        add("NeonA_Hub", cyan, ring(fr, kit.ngon(yy, hub[1], 0.21, 6), kit.ngon(yy, hub[1], 0.135, 6), 1.45, 1.478))
        add("Bolts", steel, bolt(fr, yy, hub[1], 1.46, r=0.06))
    for y, z in ((1.16, 1.74), (-1.20, 1.74), (-1.20, 2.70)):
        add("Bolts", steel, bolt(FX, y, z, 1.46, r=0.055), bolt(FK, -y, z, 1.46, r=0.055))

    # ------------------------------------------------------------------ the back: a shell, winged at the shoulders and the head
    right = [(1.20, -0.36), (1.20, 1.00), (1.05, 1.32), (1.05, 1.92), (1.45, 2.30), (1.45, 3.46), (1.14, 3.80), (0.74, 3.80), (0.62, 3.98), (0.62, 4.56), (0.40, 4.80)]
    out = right + [(-x, u) for x, u in reversed(right)]
    add("Shell", shell, chamfer(prism(BK, out, -REAR, 0.0), width=0.04))
    # the wings are swept plates standing forward of the shell, drawn in profile: (out to the sitter, up the back)
    shoulder = [(-0.04, 2.28), (0.52, 2.40), (0.90, 2.70), (0.90, 3.06), (0.56, 3.40), (-0.04, 3.48)]
    head = [(-0.04, 3.98), (0.34, 4.06), (0.54, 4.20), (0.54, 4.40), (-0.04, 4.58)]
    for sx in (-1, 1):
        side = Frame(BO, (sx, 0.0, 0.0), up=tuple(BK.u))                 # p(sx * out to the sitter, up the back, depth to the side)
        add("WingShoulder", armour, chamfer(prism(side, [(sx * d, u) for d, u in shoulder], 1.21, 1.47), width=0.035))
        add("NeonA_Shoulder", cyan, prism(BK, rect(sx * 1.34, 2.88, 0.075, 0.30), 0.89, 0.926))
        add("NeonA_Shoulder", cyan, prism(side, [(sx * d, u) for d, u in ((0.10, 3.30), (0.52, 3.26), (0.76, 3.04), (0.76, 3.12), (0.55, 3.335), (0.10, 3.375))], 1.46, 1.488))
        add("WingHead", armour, chamfer(prism(side, [(sx * d, u) for d, u in head], 0.46, 0.63), width=0.03))
        add("NeonA_Head", cyan, prism(BK, rect(sx * 0.545, 4.30, 0.055, 0.16), 0.53, 0.562))
        add("Bolts", steel, bolt(side, sx * 0.14, 2.56, 1.47, r=0.05))

    # behind: bolted plates, a lit spine, a power pack with glowing vents, a grab handle
    upper = [(-1.26, 2.38), (-0.36, 2.38), (-0.36, 3.62), (-0.98, 3.62), (-1.26, 3.34)]
    lower = [(-1.02, 1.20), (-0.36, 1.20), (-0.36, 2.08), (-0.90, 2.08), (-1.02, 1.82)]
    for o in (upper, mirror(upper), lower, mirror(lower)):
        add("PlateBack", armour, chamfer(prism(BB, o, REAR - 0.01, REAR + 0.06), width=0.02))
    for x, u in ((1.10, 2.54), (0.52, 2.54), (0.52, 3.46), (0.92, 3.46), (0.88, 1.36), (0.52, 1.36), (0.52, 1.92)):
        for sx in (-1, 1):
            add("Bolts", steel, bolt(BB, sx * x, u, REAR + 0.06, r=0.05))
    add("Spine", shell_d, chamfer(prism(BB, [(-0.25, 1.06), (0.25, 1.06), (0.25, 4.30), (0.14, 4.50), (-0.14, 4.50), (-0.25, 4.30)], REAR - 0.01, REAR + 0.15), width=0.03))
    for u in (1.62, 2.50, 3.38, 4.10):
        add("NeonA_Spine", cyan, prism(BB, rect(0.0, u, 0.13, 0.62 if u < 4 else 0.30), REAR + 0.14, REAR + 0.176))
    add("Pack", armour, chamfer(prism(BB, H.cutrect(0.0, 0.42, 1.90, 1.10, 0.14), REAR - 0.01, REAR + 0.34), width=0.035))
    add("Pack", shell_d, prism(BB, rect(0.0, 0.42, 0.44, 0.80), REAR + 0.33, REAR + 0.37))
    for sx in (-1, 1):
        add("PackVent", dark, prism(BB, rect(sx * 0.58, 0.42, 0.52, 0.56), REAR + 0.33, REAR + 0.352))
        for u in (0.24, 0.42, 0.60):
            add("NeonB_Vent", pink, prism(BB, rect(sx * 0.58, u, 0.42, 0.07), REAR + 0.342, REAR + 0.372))
    for sx in (-1, 1):
        for u in (-0.02, 0.86):
            add("Bolts", steel, bolt(BB, sx * 0.84, u, REAR + 0.34, r=0.05))
    handle = [BB.p(-0.34, 4.62, REAR - 0.04), BB.p(-0.34, 4.62, REAR + 0.15), BB.p(0.34, 4.62, REAR + 0.15), BB.p(0.34, 4.62, REAR - 0.04)]
    add("Handle", steel, kit.pipe(kit.fillet(handle, 0.07, steps=3), 0.05, sides=8))

    # ------------------------------------------------------------------ cushions
    for name, (fr, cx, cy, w, h, r, d0, d1, bulge) in PADS.items():
        n = 36 if name == "Seat" else 28
        c.soft("Pad" + name, pad, soft.cushion(fr, kit.rrect(cx, cy, w, h, r, 4), d0, d1, back=0.05, front=0.11, bulge=bulge, n=n, levels=1, convex=name == "Head"))

    # ------------------------------------------------------------------ the harness: five belts to one round buckle, lying ready
    by = -0.34                                                           # the buckle, on the seat
    for sx in (-1, 1):
        add("BeltShoulder", belt, strip(BK, (sx * 0.44, 3.30), (sx * 0.17, 0.10), 0.22, 0.08, 0.262))
        add("BeltShoulder", belt, strip(UP, (sx * 0.17, -1.02), (sx * 0.07, by), 0.22, 1.95, 2.138 + sx * 0.004))
        add("BeltLap", belt, strip(UP, (sx * 1.14, -0.62), (sx * 0.10, by), 0.22, 1.93, 2.122 + sx * 0.004))
        add("BeltFit", steel, chamfer(prism(BK, rect(sx * 0.44, 3.36, 0.34, 0.12), 0.06, 0.285), width=0.015))                        # the guide a shoulder belt comes through
        add("BeltFit", steel, chamfer(box(sx * 1.19 - 0.07, sx * 1.19 + 0.07, -0.80, -0.44, 1.90, 2.17, e=0.0), width=0.015))        # a lap belt's anchor
    add("BeltCrotch", belt, strip(UP, (0.0, by), (0.0, 1.02), 0.20, 1.91, 2.110))
    add("BeltFit", steel, chamfer(prism(UP, rect(0.0, 1.04, 0.32, 0.12), 1.89, 2.128), width=0.015))
    add("Buckle", steel, lathe(UP, 0.0, by, [(0.25, 2.08), (0.25, 2.165), (0.21, 2.20), (0.0, 2.20)], sides=16))
    add("NeonB_Buckle", pink, lathe(UP, 0.0, by, [(0.115, 2.19), (0.115, 2.228), (0.0, 2.228)], sides=12))

    # ------------------------------------------------------------------ the arm pods: a stick on the right, a throttle and keys on the left
    Z0, Z1 = 2.40, 2.80
    for sx in (-1, 1):
        cx = sx * 1.86
        add("Pod", armour_l, box(cx - 0.30, cx + 0.30, -0.78, 0.46, Z0, Z1, c=0.10, e=0.03))
        add("PodTop", dark, prism(UP, H.cutrect(cx, -0.16, 0.44, 1.04, 0.06), Z1 - 0.01, Z1 + 0.016))
        arm = [(1.44, 1.72), (1.62, 1.72), (2.02, Z0 + 0.02), (1.44, Z0 + 0.02)]
        add("PodArm", shell, chamfer(prism(FA, arm if sx > 0 else mirror(arm), -0.16, 0.50), width=0.025))
        add("NeonA_Pod", cyan, prism(FA, rect(cx, Z0 + 0.20, 0.36, 0.06), -0.49, -0.45))                                    # a line of light across the pod's nose
        add("Bolts", steel, bolt(FX if sx > 0 else FK, sx * -0.50, Z0 + 0.20, 2.16, r=0.045), bolt(FX if sx > 0 else FK, sx * 0.18, Z0 + 0.20, 2.16, r=0.045))
    # right: the stick
    cx, sy = 1.86, 0.06
    add("Stick", c.t(H.RUBBER, 0.3, 0.8), lathe(UP, cx, sy, [(0.19, Z1 + 0.006), (0.15, Z1 + 0.09), (0.075, Z1 + 0.14), (0.0, Z1 + 0.14)], sides=12))
    tip = (cx - 0.03, sy + 0.05, 3.26)
    add("Stick", steel, v1.rod((cx, sy, Z1 + 0.10), tip, 0.045, sides=8))
    grip = Frame(tip, (-0.06, 0.10, 1.0), up=(0.0, 1.0, -0.10))             # (an `up` square to the axis: the default, z, is all but along it)
    add("StickGrip", shell_d, lathe(grip, 0, 0, [(0.07, -0.06), (0.10, 0.02), (0.105, 0.24), (0.085, 0.32), (0.085, 0.33)], sides=10))
    add("NeonB_Stick", pink, lathe(grip, 0, 0, [(0.062, 0.31), (0.062, 0.375), (0.0, 0.375)], sides=10))
    for dx in (-0.10, 0.10):
        add("NeonB_Keys", pink, lathe(UP, cx + dx, -0.50, [(0.055, Z1 + 0.01), (0.055, Z1 + 0.045), (0.0, Z1 + 0.045)], sides=10))
    # left: the throttle in its slot, and six keys
    cx = -1.86
    add("PodSlot", c.t(H.BLACK, 0.2, 0.5), prism(UP, rect(cx - 0.09, 0.04, 0.10, 0.60), Z1 + 0.01, Z1 + 0.024))
    top = (cx - 0.09, 0.16, 3.14)
    add("Stick", steel, v1.rod((cx - 0.09, 0.02, Z1 + 0.005), top, 0.04, sides=8))
    add("StickGrip", shell_d, chamfer(box(cx - 0.26, cx + 0.08, 0.09, 0.23, 3.07, 3.21, e=0.03), width=0.02))
    add("NeonA_Throttle", cyan, prism(UP, rect(cx - 0.09, 0.16, 0.20, 0.05), 3.20, 3.226))
    for i in range(3):
        for j in range(2):
            add("Lit_Keys", kit.flat(GLOW if (i + j) % 2 == 0 else GLOW2, 0.85), chamfer(prism(UP, rect(cx + 0.08 + 0.12 * j - 0.0, -0.56 + 0.14 * i, 0.09, 0.10), Z1 + 0.01, Z1 + 0.04), width=0.012))
    return c.done()


def _rounded(x, y, cx, cy, w, h, r):
    """Signed distance to a rounded rectangle (negative inside)."""
    qx, qy = np.abs(x - cx) - (w / 2 - r), np.abs(y - cy) - (h / 2 - r)
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def paint(p, c):
    armour = H.part(p, "Wing*", "Plate*", "Pod", "Pack", "BaseTop")
    shell = H.part(p, "Shell", "Pan", "Base", "Spine", "PodArm", "Column", "Strut", "StickGrip")
    metal = H.part(p, "Bolts", "Piston", "StrutRod", "Buckle", "BeltFit", "Handle", "Stick")
    pads = H.part(p, "Pad*")
    belts = H.part(p, "Belt*") & ~H.part(p, "BeltFit")

    # what things are made of
    p.vary(armour, 0.03, 1.0, seed=5)
    p.vary(shell, 0.025, 1.3, seed=6)
    p.vary(pads, 0.035, 0.7, seed=4)
    # the wings are plates: one seam across each, and a paler chevron of rank on the thigh wings
    if H.has(p, "WingThigh"):
        w = p.part("WingThigh") & (np.abs(p.N[..., 0]) > 0.8)
        jp.seam(p, w, p.P[..., 1] - 0.5 * (p.P[..., 2] - 1.5), 0.55, width=0.012, depth=0.45)
    if H.has(p, "Shell"):                                                 # the shell's rear: a seam across the waist
        x, u, d = p.plane(BB)
        jp.seam(p, p.part("Shell") & (d > REAR - 0.02), u, 2.23, width=0.012, depth=0.45)
    # cushions: a centre panel between two seams, and cyan piping a little in from the edge
    for name, (fr, cx, cy, w, h, r, d0, d1, bulge) in PADS.items():
        if not H.has(p, "Pad" + name):
            continue
        m = p.part("Pad" + name)
        x, y, d = p.plane(fr)
        face = m & (d > d1 - 0.05)
        if name != "Head":
            for sx in (-1, 1):
                jp.seam(p, face, x, sx * 0.50, width=0.012, depth=0.5)
        dist = _rounded(x, y, cx, cy, w, h, r)
        line = np.exp(-((dist + 0.105) / 0.017) ** 2)
        pipe = np.array([0.10, 0.80, 0.95])
        sel = m & (line > 0.02)
        p.colour[sel] = p.colour[sel] * (1 - line[sel])[:, None] + pipe[None, :] * line[sel][:, None]
        groove = np.exp(-((dist + 0.135) / 0.012) ** 2) + np.exp(-((dist + 0.075) / 0.012) ** 2)      # the piping stands in a stitched channel
        sel = m & (groove > 0.02)
        p.colour[sel] = p.colour[sel] * (1 - 0.45 * np.clip(groove[sel], 0, 1))[:, None]
    # webbing: fine ribs across the belt, a darker woven edge
    if belts.any():
        P = p.P[belts]
        rib = 0.94 + 0.06 * np.sin((P[:, 1] * 0.94 + P[:, 2] * 0.34) * (2 * np.pi / 0.045))
        p.colour[belts] = np.clip(p.colour[belts] * rib[:, None], 0, 1)
    H.jobs(p, c, "colour")

    # light and shadow; only the armour and the metal catch light on their edges
    H.shade(p, occlusion=0.75, light=0.20, edge=0.08)
    p.edges(0.018, 0.16, mask=armour, colour=(0.82, 0.92, 1.0))
    p.edges(0.014, 0.22, mask=metal)

    # what is lit, and where its light falls
    lit = H.lit(p)
    p.colour[lit] = p.base[lit]
    H.jobs(p, c, "lit")
    edge = np.where(np.isfinite(p.edge), p.edge, 1.0)
    for name, hot in (("NeonA*", (0.85, 1.0, 1.0)), ("NeonB*", (1.0, 0.86, 1.0))):
        m = H.part(p, name)
        if m.any():
            p.add(m, hot, 0.30 * (1.0 - jp.smooth(0.0, 0.03, edge)))
    rest = ~lit
    a, b = H.part(p, "NeonA*"), H.part(p, "NeonB*")
    for src, col, seed in ((a, (0.20, 0.88, 1.0), 3), (b, (1.0, 0.22, 0.80), 5)):
        if src.any():
            p.spill(src, col, radius=0.42, amount=0.36, onto=rest, points=1200, seed=seed)
            p.spill(src, col, radius=0.12, amount=0.34, onto=rest, points=1200, seed=seed + 1)
    keys = H.part(p, "Lit_Keys")
    if keys.any():
        p.spill(keys, (0.62, 0.50, 1.0), radius=0.16, amount=0.30, onto=rest & H.part(p, "PodTop", "Pod"), points=200, seed=9)
