"""Chair tier 4 (C77): the professional's chair, for the pro gaming desk (butcher block on charcoal
steel, violet light).

An engineered mesh chair, seen mostly from behind, so the back is the design: a brushed aluminium
SPINE rises from under the seat with a violet inlay down its middle, and reaches the slim back
frame with three pairs of ribs, like a skeleton. The tall back is a taut mesh; where the spine,
the ribs and the lumbar pad lie behind it they show through as shadow. A lumbar pad on a violet
dial, a padded headrest on its own stalk, T-arms with soft pads, a thick charcoal seat with violet
stitching, and a polished five-star base on large castors.

What matters, in order: the spine and ribs behind the mesh (the silhouette and the idea), the
polished base, the seat and its stitching. Violet is the one accent and nothing glows.

The sitter looks to +Y; the back is at -Y. The origin is on the floor under the middle of the seat.
"""
import math
import sys

import bmesh
import numpy as np
from mathutils import Vector

import props_v1 as H
from props_v1 import FK, FX, UP, Frame, box, chamfer, jp, kit, lathe, prism, soft, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "chairs", "chair-tier-04-v1", "CHAIR04", 5.65
VIOLET, CHAR, MESH, COMP = H.X[0], H.X[1], H.X[2], H.X[3]
SEAT = 2.06                                                     # the top of the seat pad at its middle
ZC, ZB, XA, POWER = 3.60, 1.20, 1.12, 3.2                       # the back: its middle height, half height, half width, squareness
ARM = 1.52                                                      # an arm's distance from the middle
RIBS = (3.42, 3.88, 4.34)                                       # where the ribs leave the spine
LUMBAR = 2.95
WEIGHTS = {"Mesh": 1.5, "Cushion": 1.4, "HeadPad": 1.3, "Spine": 1.4, "Ribs": 1.0, "Frame": 0.9, "Base": 1.0, "Lumbar": 0.9,
           "Pan": 0.5, "Mech": 0.4, "Wheel": 0.6, "Castor": 0.6, "Shroud": 0.5}
ATTACH = {"Seat": dict(at=(0.0, 0.08, SEAT), yaw=0.0, note="the sitter's hips; looks to +Y")}
INFO = dict(tier=4, name="Pro mesh chair", category="chair", desk="desk-tier-04-v3",
            notes="Ergonomic mesh chair: aluminium spine and ribs behind a mesh back, violet accents, polished five-star base. Arm pads top at 2.82.")
WITH = [dict(slug="desk-tier-04-v3", at=(0.0, 3.25, 0.0))]
VIEWS_WITH = [("at the desk, from behind", (-0.6, -1.0, 0.55)), ("from the side", (1.0, -0.25, 0.3)), ("from the front", (0.7, 1.0, 0.5))]
VIEWS = [("back right", (0.8, -1.0, 0.45)), ("front left", (-0.75, 1.0, 0.45)), ("side", (1.0, 0.05, 0.25)), ("behind", (0.05, -1.0, 0.25)), ("above", (0.25, 0.6, 1.3)), ("low behind", (-0.6, -1.0, 0.05))]


# --------------------------------------------------------------------------- the back's shape
def yb(z):
    """Where the back's middle line is at height z: leaning back as it rises, pushed forward at the lumbar."""
    t = max(0.0, (z - 2.4) / 2.4)
    return -1.16 - 0.44 * t ** 1.6 + 0.07 * math.exp(-((z - LUMBAR - 0.05) / 0.36) ** 2)


def ymesh(x, z):
    """The back's surface: it wraps round the sitter."""
    return yb(z) + 0.30 * (x / XA) ** 2


def half(z, grow=1.0):
    """Half the back's width at height z (a squarish oval, a little wider at the shoulders)."""
    v = min(1.0, abs(z - ZC) / (ZB * grow))
    return XA * grow * (1 + 0.05 * (z - ZC) / ZB) * (1 - v ** POWER) ** (1 / POWER)


def ys(z):
    """The spine's middle line behind the back."""
    return yb(z) - 0.27


# --------------------------------------------------------------------------- solids of our own
def crisp(bm, angle=32.0):
    bm.normal_update()
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle() > math.radians(angle):
            e.smooth = False
    return bm


def sweep(path, wide, sizes, closed=False, cut=0.25):
    """A bar of eight-sided section along a path. `wide` is the direction its width lies in (made square
    to the path); `sizes` is (width, thickness), or one such pair for every point."""
    pts = [Vector(p) for p in path]
    n = len(pts)
    bm = bmesh.new()
    rings = []
    for k in range(n):
        a = pts[(k - 1) % n] if (closed or k > 0) else pts[k]
        b = pts[(k + 1) % n] if (closed or k < n - 1) else pts[k]
        t = (b - a).normalized()
        nrm = t.cross(Vector(wide)).normalized()
        wv = nrm.cross(t).normalized()
        w, th = sizes[k] if isinstance(sizes, list) else sizes
        c = min(w, th) * cut
        prof = [(-w / 2 + c, -th / 2), (w / 2 - c, -th / 2), (w / 2, -th / 2 + c), (w / 2, th / 2 - c), (w / 2 - c, th / 2), (-w / 2 + c, th / 2), (-w / 2, th / 2 - c), (-w / 2, -th / 2 + c)]
        rings.append([bm.verts.new(pts[k] + wv * u + nrm * v) for u, v in prof])
    for k in range(n if closed else n - 1):
        r0, r1 = rings[k], rings[(k + 1) % n]
        for i in range(8):
            j = (i + 1) % 8
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    if not closed:
        bm.faces.new(rings[0])
        bm.faces.new(list(reversed(rings[-1])))
    return crisp(kit.solid(bm))


def membrane(nx=14, nz=18, thick=0.024, reach=0.975):
    """The mesh: a thin skin over the whole back, its border inside the frame."""
    bm = bmesh.new()
    front, back = [], []
    for j in range(nz + 1):
        z = ZC + ZB * reach * math.sin(math.pi / 2 * (2 * j / nz - 1))
        hw = half(z)
        rf, rb = [], []
        for i in range(nx + 1):
            x = hw * (2 * i / nx - 1)
            y = ymesh(x, z)
            rf.append(bm.verts.new((x, y + thick / 2, z)))
            rb.append(bm.verts.new((x, y - thick / 2, z)))
        front.append(rf)
        back.append(rb)
    for j in range(nz):
        for i in range(nx):
            bm.faces.new((front[j][i], front[j][i + 1], front[j + 1][i + 1], front[j + 1][i]))
            bm.faces.new((back[j][i], back[j + 1][i], back[j + 1][i + 1], back[j][i + 1]))
    for i in range(nx):
        bm.faces.new((front[0][i], back[0][i], back[0][i + 1], front[0][i + 1]))
        bm.faces.new((front[nz][i], front[nz][i + 1], back[nz][i + 1], back[nz][i]))
    for j in range(nz):
        bm.faces.new((front[j][0], front[j + 1][0], back[j + 1][0], back[j][0]))
        bm.faces.new((front[j][nx], back[j][nx], back[j + 1][nx], front[j + 1][nx]))
    return crisp(kit.solid(bm), 50)


def frame_path(n=48):
    out = []
    for k in range(n):
        a = 2 * math.pi * k / n
        cs, sn = math.cos(a), math.sin(a)
        z = ZC + ZB * math.copysign(abs(sn) ** (2 / POWER), sn)
        x = XA * (1 + 0.05 * (z - ZC) / ZB) * math.copysign(abs(cs) ** (2 / POWER), cs)
        out.append((x, ymesh(x, z), z))
    return out


def rib_path(z0, sx, n=7):
    """A rib from the spine out to the frame, bowed back so that it stands clear of the mesh."""
    z1 = z0 + 0.12
    x1 = sx * half(z1) * 0.985
    a = Vector((sx * 0.10, ys(z0), z0))
    b = Vector((x1, ymesh(x1, z1) - 0.035, z1))
    m = Vector((sx * 0.62, yb(z0 + 0.06) - 0.15, z0 + 0.07))
    return [(1 - t) ** 2 * a + 2 * t * (1 - t) * m + t ** 2 * b for t in (i / (n - 1) for i in range(n))]


# --------------------------------------------------------------------------- the chair
def make():
    c = H.Asset(MOD)
    add = c.add
    alu, alu_d = c.t(H.ALU, 0.45, 0.98), c.t(H.ALU, 0.30, 0.85)
    comp, comp_d = c.t(COMP, 0.14, 0.66), c.t(COMP, 0.04, 0.42)
    steel = c.t(H.STEEL, 0.45, 0.95)
    rubber = c.t(H.RUBBER, 0.25, 0.75)
    fabric = c.t(CHAR, 0.18, 0.70)
    violet = c.t(VIOLET, 0.35, 0.95)

    # the base: a polished hub, five tapering legs, large twin castors
    add("Base", alu, lathe(UP, 0, 0, [(0.25, 0.40), (0.32, 0.45), (0.32, 0.60), (0.25, 0.70), (0.0, 0.70)], sides=20))
    for k in range(5):
        a = math.radians(90 + 72 * k)
        d = Vector((math.cos(a), math.sin(a), 0))
        fr = Frame((0, 0, 0), d, up=(0, 0, 1))
        leg = kit.loft(fr, [(kit.rrect(0, 0.56, 0.36, 0.21, 0.06, 3), 0.18), (kit.rrect(0, 0.50, 0.27, 0.16, 0.05, 3), 1.00), (kit.rrect(0, 0.46, 0.22, 0.13, 0.04, 3), 1.50)])
        add("Base", alu, chamfer(leg, width=0.03))
        tip = d * 1.52
        add("Base", alu, lathe(UP, tip.x, tip.y, [(0.115, 0.36), (0.135, 0.40), (0.135, 0.52), (0.10, 0.57), (0.0, 0.57)], sides=14))
        add("Stem", steel, lathe(UP, tip.x, tip.y, [(0.04, 0.30), (0.04, 0.37), (0.0, 0.37)], sides=8))
        o = d * 1.62                                                          # the castor trails outwards; its axle runs across the leg
        ax = Frame((o.x, o.y, 0.0), Vector((-d.y, d.x, 0)), up=(0, 0, 1))
        hood = soft.corners([(-0.215, 0.17, 0.0), (-0.215, 0.26, 0.10), (0.0, 0.375, 0.12), (0.215, 0.26, 0.10), (0.215, 0.17, 0.0)], 3)
        add("Castor", comp_d, chamfer(prism(ax, soft.ccw(hood), -0.075, 0.075), width=0.02))
        for s in (1, -1):
            add("Wheel", rubber, lathe(ax, 0.0, 0.19, [(0.0, s * 0.07), (0.165, s * 0.07), (0.19, s * 0.095), (0.19, s * 0.175), (0.155, s * 0.20), (0.0, s * 0.20)], sides=14))
            add("WheelHub", alu, lathe(ax, 0.0, 0.19, [(0.095, s * 0.195), (0.095, s * 0.215), (0.06, s * 0.225), (0.0, s * 0.225)], sides=10))

    # the column and the mechanism under the seat
    add("Shroud", comp_d, lathe(UP, 0, 0, [(0.20, 0.66), (0.20, 0.88), (0.17, 0.93), (0.17, 1.10), (0.0, 1.10)], sides=18))
    add("Piston", steel, lathe(UP, 0, 0, [(0.095, 1.05), (0.095, 1.40), (0.0, 1.40)], sides=16))
    add("Mech", comp_d, box(-0.44, 0.44, -0.62, 0.48, 1.36, 1.60, c=0.10, e=0.03))
    add("Lever", comp, v1.rod((0.40, 0.18, 1.48), (1.08, 0.30, 1.50), 0.035, sides=8))
    add("Button", violet, chamfer(box(1.02, 1.24, 0.20, 0.40, 1.455, 1.525, e=0.0), width=0.015))

    # the seat: a shell and a thick pad
    pan = kit.rrect(0, 0.075, 2.42, 2.27, 0.30, 4)
    add("Pan", comp_d, kit.loft(UP, [(kit.rrect(0, 0.0, 1.70, 1.60, 0.30, 4), 1.56), (pan, 1.72), (pan, 1.83)]))
    pad = soft.cushion(UP, kit.rrect(0, 0.075, 2.50, 2.35, 0.34, 4), 1.80, SEAT - 0.03, back=0.05, front=0.15, bulge=0.035, n=30, levels=1)
    for v in pad.bm.verts:                                                    # contoured: a waterfall front, raised sides, a lift at the back
        k = max(0.0, min(1.0, (v.co.z - 1.84) / 0.18))
        fall = soft.smoothstep(0.55, 1.30, v.co.y)
        v.co.z += k * (-0.15 * fall + 0.07 * (abs(v.co.x) / 1.25) ** 2.2 * (1 - 0.6 * fall) + 0.05 * soft.smoothstep(-0.45, -1.10, v.co.y))
        v.co.y += k * 0.03 * fall
    c.soft("Cushion", fabric, pad)

    # the arms: a bracket from under the seat, a sleeve, a bright stem, a soft pad
    for sx in (-1, 1):
        x = sx * ARM
        add("ArmPost", comp, box(min(sx * 0.80, x + sx * 0.08), max(sx * 0.80, x + sx * 0.08), -0.12, 0.16, 1.585, 1.715, e=0.025))
        add("ArmPost", comp, box(x - 0.11, x + 0.11, -0.17, 0.21, 1.60, 2.42, e=0.03))
        add("ArmStem", alu, box(x - 0.07, x + 0.07, -0.11, 0.15, 2.40, 2.67, e=0.02))
        add("ArmPost", comp_d, chamfer(prism(UP, kit.rrect(x, 0.10, 0.30, 1.05, 0.10, 3), 2.63, 2.705), width=0.02))
        c.soft("ArmPad", rubber, soft.cushion(UP, kit.rrect(x, 0.10, 0.44, 1.32, 0.16, 3), 2.69, 2.80, back=0.03, front=0.05, bulge=0.02, n=24, levels=1))
        add("Button", violet, lathe(FX if sx > 0 else FK, sx * 0.02, 2.20, [(0.055, ARM + 0.10), (0.055, ARM + 0.14), (0.04, ARM + 0.15), (0.0, ARM + 0.15)], sides=10))

    # the spine: from the mechanism, back and up behind the mesh to the headrest
    low = [(0.0, -0.40, 1.47), (0.0, -1.02, 1.47), (0.0, -1.44, 1.72), (0.0, -1.50, 2.16), (0.0, ys(2.55), 2.55)]
    line = kit.fillet(low, 0.30, steps=5)
    zs = [2.55 + 0.15 * i for i in range(1, 16)]                              # up to 4.80
    line += [Vector((0.0, ys(z), z)) for z in zs]
    sizes = []
    for q in line:
        t = min(1.0, max(0.0, (q.z - 1.47) / (4.80 - 1.47)))
        sizes.append((0.50 - 0.20 * t, 0.15 - 0.045 * t))
    add("Spine", alu, sweep(line, (1, 0, 0), sizes))
    add("Frame", comp, chamfer(box(-0.20, 0.20, ys(2.45) - 0.02, ymesh(0, 2.42) + 0.01, 2.36, 2.52, e=0.0), width=0.03))     # the yoke under the back

    # the back: a slim frame, the mesh, three pairs of ribs
    add("Frame", comp, sweep(frame_path(), (0, 1, 0), (0.17, 0.105), closed=True))
    add("Mesh", c.t(MESH, 0.35, 0.90), membrane())
    for z0 in RIBS:
        for sx in (-1, 1):
            path = rib_path(z0, sx)
            n = len(path)
            add("Ribs", comp, sweep(path, (0, 0, 1), [(0.20 - 0.09 * i / (n - 1), 0.085 - 0.02 * i / (n - 1)) for i in range(n)]))

    # the lumbar pad, on a dial through the spine
    xs = [-0.78 + 1.56 * i / 10 for i in range(11)]
    add("Lumbar", comp_d, sweep([(x, ymesh(x, LUMBAR) - 0.075, LUMBAR) for x in xs], (0, 0, 1), (0.46, 0.10)))
    y0 = ys(LUMBAR)
    add("Lumbar", comp_d, lathe(Frame((0, 0, 0), (0, 1, 0), up=(0, 0, 1)), 0.0, LUMBAR, [(0.13, y0 - 0.02), (0.13, y0 + 0.19), (0.0, y0 + 0.19)], sides=14))
    dial = Frame((0, 0, 0), (0, -1, 0), up=(0, 0, 1))
    add("Dial", violet, lathe(dial, 0.0, LUMBAR, [(0.15, -y0 + 0.05), (0.15, -y0 + 0.15), (0.12, -y0 + 0.18), (0.0, -y0 + 0.18)], sides=12))
    add("DialCap", alu, lathe(dial, 0.0, LUMBAR, [(0.075, -y0 + 0.17), (0.075, -y0 + 0.20), (0.0, -y0 + 0.20)], sides=12))

    # the headrest: a stalk from the spine's top, a knuckle, a shell and a pad
    top = Vector((0.0, ys(4.80), 4.80))
    hy, hz = yb(4.8) + 0.05, 5.26                                             # the pad's back, its middle height
    stalk = kit.fillet([(0.0, top.y, 4.62), (0.0, top.y - 0.03, 5.06), (0.0, hy - 0.05, hz)], 0.16, steps=4)
    add("HeadStalk", alu_d, sweep(stalk, (1, 0, 0), (0.20, 0.075)))
    add("HeadShell", comp, lathe(FX, hy - 0.06, hz, [(0.085, -0.19), (0.085, 0.19), (0.0, 0.19)], sides=12))                  # the knuckle
    lean = math.radians(7)
    hf = Frame((0.0, hy, hz), (0.0, math.cos(lean), -math.sin(lean)), up=(0.0, math.sin(lean), math.cos(lean)))
    shape = soft.corners([(-0.80, -0.20, 0.16), (0.80, -0.20, 0.16), (0.86, 0.30, 0.20), (-0.86, 0.30, 0.20)], 3)
    add("HeadShell", comp, chamfer(prism(hf, kit.scaled(soft.ccw(shape), 0.94), -0.07, 0.05), width=0.025))
    c.soft("HeadPad", fabric, soft.cushion(hf, shape, 0.03, 0.20, back=0.04, front=0.09, bulge=0.035, n=32, levels=1))
    return c.done()


# --------------------------------------------------------------------------- paint
def _yb(z):
    t = np.clip((z - 2.4) / 2.4, 0, None)
    return -1.16 - 0.44 * t ** 1.6 + 0.07 * np.exp(-((z - LUMBAR - 0.05) / 0.36) ** 2)


def paint(p, c):
    mesh, cushion, head = H.part(p, "Mesh"), H.part(p, "Cushion"), H.part(p, "HeadPad")
    spine, base = H.part(p, "Spine"), H.part(p, "Base", "WheelHub", "ArmStem", "HeadStalk", "DialCap", "Stem", "Piston")
    comp = H.part(p, "Frame", "Ribs", "ArmPost", "HeadShell", "Pan", "Mech", "Castor", "Lumbar", "Shroud", "Lever")
    thread = np.array([0.56, 0.36, 0.98])

    # the mesh: a fine diagonal weave over a dark ground, a firmer band every so often; what lies
    # behind it (spine, ribs, lumbar pad) shows through as shadow, the gaps between as a little light
    if mesh.any():
        P = p.P[mesh]
        x, y, z = P[:, 0], P[:, 1], P[:, 2]
        k = 2 * np.pi / 0.062
        weave = 0.5 + 0.5 * np.sin((x + z) * k) * np.sin((x - z) * k)
        col = np.array([0.060, 0.062, 0.078])[None, :] + (np.array([0.25, 0.26, 0.31]) - np.array([0.060, 0.062, 0.078]))[None, :] * (weave ** 1.5)[:, None]
        band = np.exp(-((np.mod(z - 2.48, 0.46) - 0.23) / 0.035) ** 2)             # elastic bands across
        col = col * (1 + 0.30 * band)[:, None]
        behind = np.exp(-(x / 0.19) ** 4)                                             # the spine
        for z0 in RIBS:
            zr = z0 + 0.12 * np.clip((np.abs(x) - 0.10) / 1.0, 0, 1)
            behind = np.maximum(behind, np.exp(-((z - zr - 0.02) / 0.085) ** 4) * (np.abs(x) < 1.1))
        behind = np.maximum(behind, np.exp(-((z - LUMBAR) / 0.25) ** 6) * np.exp(-(x / 0.80) ** 8))
        front = p.N[mesh][:, 1] > 0.0
        open_ = np.where(front, 1.0 - behind, 0.0)                                    # from behind, nothing lies beyond it but the sitter
        col = col * (0.72 + 0.50 * open_)[:, None] + np.array([0.030, 0.026, 0.060])[None, :] * (open_ * (1 - weave))[:, None]
        p.colour[mesh] = np.clip(col, 0, 1)

    # fabric: a centre panel of spacer cloth between two sewn lines of violet thread
    for cloth, up, lo, hi in ((cushion, (0, 0, 1), -0.95, 1.12), (head, (0, 1, 0), None, None)):
        if not cloth.any():
            continue
        soft.weave(p, cloth, seed=5)
        P = p.P[cloth]
        x = P[:, 0]
        col = p.colour[cloth]
        if lo is not None:                                                            # the seat
            along, across, at = P[:, 1], np.abs(x), 0.80
            top = (p.N[cloth] @ np.array(up)) > 0.55
            panel = top & (across < at) & (along > lo) & (along < hi)
            dots = 0.5 + 0.5 * np.sin(x * 2 * np.pi / 0.085) * np.sin(along * 2 * np.pi / 0.085)
            col = np.where(panel[:, None], col * (1.10 + 0.16 * dots)[:, None], col)
            groove = top & (np.abs(across - at) < 0.022) & (along > lo) & (along < hi)
            col = np.where(groove[:, None], col * 0.55, col)
            for off in (-0.045, 0.045):
                dash = top & (np.abs(across - at - off) < 0.011) & (np.mod(along, 0.085) < 0.052) & (along > lo) & (along < hi)
                col = np.where(dash[:, None], thread[None, :], col)
            cross = top & (np.abs(along - hi) < 0.020) & (across < at)                # the panel's front seam
            col = np.where(cross[:, None], col * 0.55, col)
            dash = top & (np.abs(along - hi + 0.045) < 0.011) & (np.mod(x, 0.085) < 0.052) & (across < at - 0.03)
            col = np.where(dash[:, None], thread[None, :], col)
        else:                                                                         # the headrest: one sewn line round its face
            face = (p.N[cloth] @ np.array(up)) > 0.6
            zl = P[:, 2] - 5.26
            r = np.maximum(np.abs(x) / 0.70, np.abs(zl - 0.04) / 0.20)
            dash = face & (np.abs(r - 1.0) < 0.022) & (np.mod(np.where(np.abs(x) / 0.70 > np.abs(zl - 0.04) / 0.20, zl, x), 0.085) < 0.052)
            col = np.where(dash[:, None], thread[None, :], col)
        p.colour[cloth] = np.clip(col, 0, 1)

    # metal: polished, so it is told by what it mirrors: bright where it looks up at the sky or out
    # at the room, dark along its flanks; the spine brushed along its length
    upright = spine | H.part(p, "ArmStem", "HeadStalk", "DialCap")
    flat = base & ~upright
    for m, kind in ((flat, 0), (upright, 1)):
        if m.any():
            N = p.N[m]
            if kind == 0:
                v = 0.52 + 0.30 * N[:, 2] + 0.30 * np.exp(-((N[:, 2] - 0.80) / 0.22) ** 2) - 0.16 * np.exp(-((N[:, 2] + 0.05) / 0.25) ** 2)
            else:
                v = 0.50 + 0.42 * N[:, 1] ** 2 + 0.16 * N[:, 2] + 0.10 * np.exp(-((np.abs(N[:, 0]) - 0.7) / 0.2) ** 2)
            p.colour[m] = np.clip(p.colour[m] * v[:, None] * np.array([0.96, 0.985, 1.04]), 0, 1)
    jp.brushed(p, spine, axis=2, amount=0.09, seed=4)
    jp.brushed(p, flat, axis=2, amount=0.04, seed=7)
    if spine.any():
        rear = spine & (p.N[..., 1] < -0.45) & (p.P[..., 2] > 2.25)
        for z0 in np.arange(2.62, 4.75, 0.30):
            if abs(z0 - LUMBAR) > 0.22:
                jp.seam(p, rear, p.P[..., 2], float(z0), width=0.012, depth=0.50)
        inlay = rear & (np.abs(p.P[..., 0]) < 0.024) & (p.P[..., 2] < 4.74)
        gap = np.abs(p.P[..., 2] - LUMBAR) < 0.19
        p.colour[inlay & ~gap] = thread * np.array([0.92, 0.92, 1.0])
        edge = rear & (np.abs(np.abs(p.P[..., 0]) - 0.033) < 0.009) & (p.P[..., 2] < 4.74) & ~gap
        p.colour[edge] *= 0.45
    p.vary(comp, 0.035, 0.6, seed=3)
    lum = H.part(p, "Lumbar")
    if lum.any():                                                                     # the pad is ribbed across
        jp.ribs(p, lum & (p.N[..., 1] < -0.5) & (np.abs(p.P[..., 0]) > 0.17), axis=0, pitch=0.11, colour=(0.10, 0.10, 0.13), amount=0.55)
    dial = H.part(p, "Dial")
    if dial.any():                                                                    # a knurled rim
        P = p.P[dial]
        ang = np.arctan2(P[:, 2] - LUMBAR, P[:, 0])
        rim = np.hypot(P[:, 0], P[:, 2] - LUMBAR) > 0.125
        p.colour[dial] = np.where((rim & (np.sin(ang * 24) > 0.2))[:, None], p.colour[dial] * 0.62, p.colour[dial])
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.75, light=0.22, edge=0.08)
    p.edges(0.020, 0.30, mask=spine | base | H.part(p, "Piston", "Stem"))
    p.edges(0.016, 0.14, mask=H.part(p, "Frame", "Ribs", "ArmPost", "HeadShell"))
