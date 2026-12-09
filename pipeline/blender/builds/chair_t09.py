"""Chair tier 9 (C77): the hover seat that goes with the cyber desk.

The cyber desk is heavy technology in deep navy, lit cold: cyan lines, white-hot cores, hexagonal
pads, things that float on threads of light. Its chair has no legs. A smooth egg of the same navy
wraps the sitter: full behind, swept down past an arm ledge to a low lip in front. It hangs over a
hexagonal pad with nothing between them but a hoop of cyan light and a short white-hot column
that stops short of it. Above the shell floats the headrest: a hexagonal plate in a halo of light.

What matters, in order: the gap (the seat floats: read it from the side and from behind), the
egg's swept rim traced in light, the halo, then the ribbed graphite padding with its cyan seams
and the two touch pads at the ends of the arms.

Cyan is NeonA, the column and the core under the shell are NeonB (as the desk). The sitter looks
to +Y; the origin is on the floor under the middle of the seat.
"""
import math
import sys

import bmesh
import numpy as np
from mathutils import Vector

import props_v1 as H
from props_v1 import UP, Frame, chamfer, jp, kit, lathe, prism, ring, soft

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "chairs", "chair-tier-09-v1", "CHAIR09", 5.7
GLOW, HOT, HULL, PLATE, PAD, PAD2 = (H.X[i] for i in range(6))
NEON = {"A": (40, 225, 255), "B": (215, 248, 255)}              # the desk's: cyan, and its white-hot cores
FLOATING = 1                                                     # the hoop of light under the shell (the shell and the headrest float too, as groups)
CY = -0.15                                                       # the egg's axis stands a little behind the seat's middle
ZM, Z1 = 2.60, 5.90                                              # the egg's widest height, and where it would close above
RO, ZO = 2.02, 1.15                                              # outside: widest radius, lowest point
RI, ZI = 1.90, 1.27                                              # inside
N, M = 56, 13                                                    # columns round the egg, rows up each wall
HEAD = (0.0, -1.22, 4.92)                                        # the headrest's middle
WEIGHTS = {"Shell": 1.0, "Pad*": 1.2, "Cushion": 1.2, "Head*": 1.1, "Base*": 0.7, "Deck": 0.5, "Neon*": 0.5}
ATTACH = {"Seat": dict(at=(0.0, 0.0, 2.08), yaw=0.0, note="the sitter's hips; looks to +Y")}
INFO = dict(tier=9, name="Hover seat", category="chair", desk="desk-tier-09-v3",
            notes="The shell (with cushions and arms), the hoop and the headrest touch nothing: they float over the base. "
                  "CHAIR09_NeonGlowA is cyan, CHAIR09_NeonGlowB near white.")
WITH = [dict(slug="desk-tier-09-v3", at=(0.0, 2.80, 0.0))]
VIEWS_WITH = [("at the desk, from behind", (-0.6, -1.0, 0.55)), ("from the side", (1.0, -0.25, 0.3)), ("from the front", (0.7, 1.0, 0.5))]
VIEWS = [("front left", (-0.75, 1.0, 0.45)), ("back right", (0.8, -1.0, 0.4)), ("side", (1.0, 0.0, 0.12)), ("back", (0.0, -1.0, 0.2)), ("above", (0.25, 0.6, 1.3)), ("below", (0.6, -0.8, -0.12))]


# --------------------------------------------------------------------------- the egg
def S(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def rim(a):
    """The height of the shell's rim at `a` degrees round from the back (0) to the front (180):
    full behind the sitter, a level ledge where the arms leave it, a low lip under the knees."""
    a = np.abs(a)
    return 4.35 - (4.35 - 2.95) * S((a - 35.0) / 65.0) - (2.95 - 1.78) * S((a - 104.0) / 36.0)


def egg(z, rmax, z0):
    """The egg's radius at height z."""
    k = np.where(z < ZM, (ZM - z) / (ZM - z0), (z - ZM) / (Z1 - ZM))
    return rmax * np.sqrt(np.clip(1 - k * k, 0.0, 1.0))


def at(a, r, z):
    """A point at `a` degrees round from the back, r from the axis."""
    t = math.radians(a)
    return Vector((r * math.sin(t), CY - r * math.cos(t), z))


def column(a, rmax, z0, top):
    """M points up one wall of the egg from just above its lowest point to height `top`, evenly along the wall."""
    bowl = ZM - z0
    tmax = math.acos(max(0.0, min(1.0, (ZM - top) / bowl))) if top < ZM else math.pi / 2
    length = tmax * bowl + max(0.0, top - ZM)
    out = []
    for j in range(1, M + 1):
        s = length * j / M
        z = ZM - bowl * math.cos(min(s / bowl, tmax)) if s <= tmax * bowl + 1e-9 else ZM + (s - tmax * bowl)
        out.append(at(a, float(egg(z, rmax, z0)), z))
    return out


def shell():
    """The egg as one closed skin: outside, a rounded rim, inside."""
    bm = bmesh.new()
    cols = []
    for i in range(N):
        a = 360.0 * i / N
        a = a - 360.0 if a > 180.0 else a
        top = float(rim(a))
        ro, ri = float(egg(top, RO, ZO)), float(egg(top, RI, ZI))
        pts = column(a, RO, ZO, top - 0.04) + [at(a, ro - 0.035, top), at(a, ri + 0.035, top)] + column(a, RI, ZI, top - 0.04)[::-1]
        cols.append([bm.verts.new(p) for p in pts])
    lo, hi = bm.verts.new((0.0, CY, ZO)), bm.verts.new((0.0, CY, ZI))
    for i in range(N):
        a, b = cols[i], cols[(i + 1) % N]
        for j in range(len(a) - 1):
            bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
        bm.faces.new((lo, b[0], a[0]))
        bm.faces.new((hi, a[-1], b[-1]))
    return kit.solid(bm)


def loop(points, r, sides=6):
    """A round bar along a closed line round the egg's axis (a line of light on the shell)."""
    bm = bmesh.new()
    n = len(points)
    rings = []
    for i, p in enumerate(points):
        t = (points[(i + 1) % n] - points[i - 1]).normalized()
        out = Vector((p.x, p.y - CY, 0.0))
        out = (out - t * t.dot(out)).normalized()
        up = t.cross(out)
        rings.append([bm.verts.new(p + (out * math.cos(2 * math.pi * k / sides) + up * math.sin(2 * math.pi * k / sides)) * r) for k in range(sides)])
    for i in range(n):
        a, b = rings[i], rings[(i + 1) % n]
        for k in range(sides):
            bm.faces.new((a[k], b[k], b[(k + 1) % sides], a[(k + 1) % sides]))
    return kit.solid(bm)


def bridge(rings):
    """A closed solid through rings of points, capped at both ends."""
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in r] for r in rings]
    n = len(vs[0])
    for a, b in zip(vs, vs[1:]):
        for k in range(n):
            bm.faces.new((a[k], b[k], b[(k + 1) % n], a[(k + 1) % n]))
    bm.faces.new(vs[0][::-1])
    bm.faces.new(vs[-1])
    return kit.solid(bm)


RIBS, PAD_A, PAD_Z = 5, 44.0, (2.14, 4.14)                       # the back pad: ribs, half its angle, from and to


def back_pad(nu=16, per=6):
    """The padding behind the sitter: it follows the inside of the egg, in level ribs."""
    nv = RIBS * per
    front, rear = [], []
    for j in range(nv + 1):
        v = j / nv
        z = PAD_Z[0] + (PAD_Z[1] - PAD_Z[0]) * v
        rib = abs(math.sin(math.pi * RIBS * v)) ** 0.42
        f, b = [], []
        for i in range(nu + 1):
            u = -1 + 2 * i / nu
            ri = float(egg(z, RI, ZI))
            th = 0.035 + 0.21 * (1 - abs(u) ** 5) ** 0.5 * (0.22 + 0.78 * rib) * (1 - (2 * v - 1) ** 8) ** 0.5
            f.append(at(u * PAD_A, ri - th, z))
            b.append(at(u * PAD_A, ri + 0.03, z))
        front.append(f)
        rear.append(b)
    bm = bmesh.new()
    F = [[bm.verts.new(p) for p in row] for row in front]
    B = [[bm.verts.new(p) for p in row] for row in rear]
    for j in range(nv):
        for i in range(nu):
            bm.faces.new((F[j][i], F[j][i + 1], F[j + 1][i + 1], F[j + 1][i]))
            bm.faces.new((B[j][i], B[j + 1][i], B[j + 1][i + 1], B[j][i + 1]))
        bm.faces.new((F[j][0], F[j + 1][0], B[j + 1][0], B[j][0]))
        bm.faces.new((F[j][nu], B[j][nu], B[j + 1][nu], F[j + 1][nu]))
    for i in range(nu):
        bm.faces.new((F[0][i], B[0][i], B[0][i + 1], F[0][i + 1]))
        bm.faces.new((F[nv][i], F[nv][i + 1], B[nv][i + 1], B[nv][i]))
    return kit.solid(bm)


ARM = [(-0.75, 1.80, 0.20, 0.30), (-0.20, 1.80, 0.40, 0.30), (0.25, 1.72, 0.46, 0.22), (0.60, 1.52, 0.44, 0.15), (0.76, 1.42, 0.40, 0.12), (0.84, 1.37, 0.26, 0.08)]   # y, x, width, depth: they hug the wall, then leave it
ARM_TOP = 2.76


def make():
    c = H.Asset(MOD)
    add = c.add
    hull, plate = c.t(HULL, 0.25, 0.88), c.t(PLATE, 0.28, 0.88)
    pad, pad2 = c.t(PAD, 0.30, 0.90), c.t(PAD2, 0.30, 0.92)
    cyan, hot = kit.flat(GLOW, 0.75), kit.flat(HOT, 0.85)
    centre = Vector((0.0, CY, ZM))

    # the shell: navy outside, graphite within
    def skin(co, n, k):
        return (hull if n.dot(co - centre) > 0 else pad)(co, n, k)
    add("Shell", skin, H.common.soft(shell()))
    angles = [360.0 * i / 96 - 180.0 for i in range(96)]
    add("NeonA_Rim", cyan, loop([at(a, (float(egg(rim(a), RO, ZO)) + float(egg(rim(a), RI, ZI))) / 2, float(rim(a)) + 0.012) for a in angles], 0.040))
    add("NeonA_Collar", cyan, loop([at(a, float(egg(rim(a) - 0.34, RO, ZO)) + 0.004, float(rim(a)) - 0.34) for a in angles], 0.026))
    # under it: a boss with a white-hot core, and a hoop of light on the skin
    add("ShellBoss", plate, lathe(UP, 0, CY, [(0.0, 1.07), (0.30, 1.07), (0.46, 1.13), (0.46, 1.22), (0.0, 1.22)], sides=18))
    add("NeonB_Core", hot, lathe(UP, 0, CY, [(0.0, 1.045), (0.20, 1.045), (0.20, 1.08), (0.0, 1.08)], sides=12))
    zr = 1.262
    # down its back: a spine of light from the collar to the hoop underneath, through a hexagonal node
    zs = [3.98 - (3.98 - 1.30) * i / 16 for i in range(17)]
    add("NeonA_Spine", cyan, kit.pipe([at(0.0, float(egg(z, RO, ZO)) + 0.004, z) for z in zs], 0.028, sides=6))
    zn = 3.05
    fn = Frame(tuple(at(0.0, float(egg(zn, RO, ZO)), zn)), (0.0, -0.99, 0.14), up=(0.0, 0.14, 0.99))
    add("Node", plate, chamfer(prism(fn, kit.ngon(0, 0, 0.30, 6), -0.06, 0.06), width=0.02))
    add("NeonB_Node", hot, prism(fn, kit.ngon(0, 0, 0.12, 6), 0.03, 0.078))
    add("NeonA_Under", cyan, loop([at(a, 0.80, zr) for a in [360.0 * i / 40 for i in range(40)]], 0.034))

    # the seat: a deck across the egg, a cushion on it, the ribbed pad behind
    add("Deck", pad, lathe(UP, 0, CY, [(float(egg(1.50, RI, ZI)) + 0.03, 1.50), (float(egg(1.755, RI, ZI)) + 0.03, 1.755)], sides=N))
    # (the cushion runs into the wall all round, so no slit is left beside it, and stops short of the front lip, which keeps its line of light)
    seat = []
    for i in range(72):
        t = math.radians(5.0 * i)
        r = (1.65 ** -6 + (max(0.0, -math.cos(t)) / 1.37) ** 6) ** (-1 / 6)        # a circle, flattened across the front, its corners easy
        seat.append((r * math.sin(t), CY - r * math.cos(t)))
    c.soft("Cushion", pad2, soft.cushion(UP, seat, 1.74, 2.03, back=0.06, front=0.13, bulge=0.06, n=48, levels=1))
    add("PadBack", pad2, H.common.soft(back_pad()))

    # the arms: slim blades that leave the shell at its ledge and end in a touch pad
    for sx in (-1, 1):
        rings = []
        for y, x, w, d in ARM:
            o = kit.rrect(sx * x, ARM_TOP - d / 2, w, d, min(w, d) * 0.3, 2)
            rings.append([Vector((px, y, pz)) for px, pz in o])
        add("Arms", hull, H.common.soft(bridge(rings)))
        add("NeonA_Touch", cyan, prism(UP, kit.ngon(sx * 1.45, 0.62, 0.135, 6), ARM_TOP - 0.012, ARM_TOP + 0.022))
        add("NeonA_ArmLine", cyan, prism(UP, [(sx * 1.74 - 0.02, -0.12), (sx * 1.74 + 0.02, -0.12), (sx * 1.60 + 0.02, 0.36), (sx * 1.60 - 0.02, 0.36)][::sx], ARM_TOP - 0.012, ARM_TOP + 0.012))

    # the headrest: a pad on a hexagonal plate, in a halo, floating over the shell
    fr = Frame(HEAD, (0.0, 0.985, -0.17), up=(0.0, 0.17, 0.985))
    add("HeadPlate", hull, chamfer(prism(fr, kit.ngon(0, 0, 0.72, 6), -0.11, 0.03), width=0.025))
    add("NeonA_Halo", cyan, ring(fr, kit.ngon(0, 0, 0.83, 28), kit.ngon(0, 0, 0.705, 28), -0.085, -0.03))
    add("NeonB_Halo", hot, prism(fr, kit.ngon(0, 0, 0.16, 6), -0.125, -0.10))
    c.soft("HeadPad", pad2, soft.cushion(fr, kit.rrect(0, 0, 1.02, 0.66, 0.26, 4), 0.01, 0.20, back=0.04, front=0.09, bulge=0.04, n=28, levels=1, convex=True))

    # the base: a low stepped hexagonal pad, an emitter, a short column of light, and one hoop hanging in the gap
    add("Base", hull, chamfer(prism(UP, kit.ngon(0, CY, 1.56, 6), 0.0, 0.13), width=0.035))
    add("BaseStep", plate, chamfer(prism(UP, kit.ngon(0, CY, 1.16, 6), 0.11, 0.24), width=0.03))
    add("NeonA_Base", cyan, ring(UP, kit.ngon(0, CY, 1.42, 6), kit.ngon(0, CY, 1.29, 6), 0.115, 0.152))
    add("BaseEmit", hull, lathe(UP, 0, CY, [(0.66, 0.23), (0.66, 0.29), (0.50, 0.37), (0.36, 0.37), (0.30, 0.31), (0.0, 0.31)], sides=18))
    add("NeonA_Emit", cyan, ring(UP, kit.ngon(0, CY, 0.83, 18), kit.ngon(0, CY, 0.74, 18), 0.23, 0.265))
    add("NeonB_Column", hot, lathe(UP, 0, CY, [(0.0, 0.30), (0.13, 0.30), (0.10, 0.52), (0.035, 0.76), (0.0, 0.76)], sides=10))
    add("NeonA_Hoop", cyan, ring(UP, kit.ngon(0, CY, 1.04, 32), kit.ngon(0, CY, 0.95, 32), 0.66, 0.71))
    return c.done()


# --------------------------------------------------------------------------- paint
def round_from_back(P):
    """Degrees round from the back, and distance from the axis, of points P."""
    x, y = P[:, 0], P[:, 1] - CY
    return np.degrees(np.arctan2(x, -y)), np.hypot(x, y)


CYAN = np.array([0.20, 0.92, 1.0])


def paint(p, c):
    shell_ = H.part(p, "Shell")
    out = shell_ & ((((p.P - np.array([0.0, CY, ZM])) * p.N).sum(-1)) > 0)
    inner = shell_ & ~out
    pads = H.part(p, "PadBack", "Cushion", "HeadPad")
    seams = np.zeros_like(p.mask)                                     # where a cyan seam is drawn, once the shadows are in

    # the hull: the collar under the rim a step lighter; a slow sheen, so the egg reads as lacquer
    if out.any():
        P, Nn = p.P[out], p.N[out]
        a, _ = round_from_back(P)
        d = rim(a) - P[:, 2]
        collar = (d < 0.34) & (d > -0.02)
        col = p.colour[out]
        col = np.where(collar[:, None], col * 1.45 + np.array([0.008, 0.015, 0.035]), col)
        L = np.array([-0.45, -0.55, 0.70])
        s = np.clip(Nn @ (L / np.linalg.norm(L)), 0, 1)
        col = col + (0.10 * s ** 3 + 0.16 * s ** 24)[:, None] * np.array([0.55, 0.80, 1.0])
        L2 = np.array([0.60, -0.50, 0.30])
        s2 = np.clip(Nn @ (L2 / np.linalg.norm(L2)), 0, 1)
        col = col + (0.07 * s2 ** 10)[:, None] * np.array([0.45, 0.85, 1.0])
        p.colour[out] = np.clip(col, 0, 1)
    arms = H.part(p, "Arms", "Base", "BaseStep", "BaseEmit", "HeadPlate", "ShellBoss", "Node")
    p.vary(arms, 0.04, 0.6, seed=4)

    # the lining: quilted in upright channels, a seam of light a hand below the rim
    if inner.any():
        P = p.P[inner]
        a, _ = round_from_back(P)
        soft.hide(p, inner, seed=5)
        ch = np.abs(((a + 7.5) % 15.0) - 7.5)                         # a channel every 15 degrees
        groove = np.exp(-(ch / 0.55) ** 2)
        puff = 1.0 + 0.10 * np.cos(ch / 7.5 * np.pi)
        p.colour[inner] = p.colour[inner] * (puff * (1 - 0.45 * groove))[:, None]
        d = rim(a) - P[:, 2]
        line = np.abs(d - 0.20) < 0.016
        idx = np.flatnonzero(inner.ravel())[line]
        seams.ravel()[idx] = True
    soft.hide(p, pads, seed=7)

    # cyan seams in the grooves between the back pad's ribs, round the cushion, across the headrest
    back = H.part(p, "PadBack")
    if back.any():
        P = p.P[back]
        v = (P[:, 2] - PAD_Z[0]) / (PAD_Z[1] - PAD_Z[0]) * RIBS
        a, _ = round_from_back(P)
        line = (np.abs(v - np.round(v)) < 0.03) & (np.round(v) > 0.5) & (np.round(v) < RIBS - 0.5) & (np.abs(a) < PAD_A * 0.93) & (p.N[back][:, 1] > 0.2)
        seams.ravel()[np.flatnonzero(back.ravel())[line]] = True
    cush = H.part(p, "Cushion")
    if cush.any():
        P = p.P[cush]
        line = (np.abs(np.abs(P[:, 0]) - 0.62) < 0.014) & (p.N[cush][:, 2] > 0.5) & (P[:, 1] > -0.75)
        seams.ravel()[np.flatnonzero(cush.ravel())[line]] = True
    head = H.part(p, "HeadPad")
    if head.any():
        P = p.P[head]
        line = (np.abs(P[:, 0]) < 0.012) & (p.N[head][:, 1] > 0.5)
        seams.ravel()[np.flatnonzero(head.ravel())[line]] = True
    H.jobs(p, c, "colour")

    # light and shadow
    H.shade(p, occlusion=0.70, light=0.20, edge=0.10)
    p.edges(0.016, 0.22, mask=H.part(p, "Base", "BaseStep", "BaseEmit", "HeadPlate"), colour=(0.55, 0.85, 1.0))

    # what is lit, and its light on what is near
    lit = H.lit(p)
    p.colour[lit] = p.base[lit]
    p.colour[seams] = CYAN
    H.jobs(p, c, "lit")
    rest = ~lit & ~seams
    cy = (0.25, 0.90, 1.0)
    p.spill(H.part(p, "NeonA_Base", "NeonA_Emit", "NeonB_Column"), cy, radius=0.5, amount=0.32, onto=rest & H.part(p, "Base*"), points=500)
    p.spill(H.part(p, "NeonA_Hoop", "NeonA_Under", "NeonB_Core", "NeonB_Column"), cy, radius=0.8, amount=0.36, onto=rest & (out | H.part(p, "ShellBoss")), points=600)
    p.spill(H.part(p, "NeonA_Rim", "NeonA_Collar"), cy, radius=0.38, amount=0.45, onto=rest & (shell_ | pads | H.part(p, "Arms")), points=900)
    p.spill(H.part(p, "NeonA_Halo", "NeonB_Halo"), cy, radius=0.6, amount=0.45, onto=rest & (H.part(p, "HeadPlate", "HeadPad") | shell_), points=300)
    p.spill(H.part(p, "NeonA_Spine", "NeonB_Node"), cy, radius=0.30, amount=0.45, onto=rest & (out | H.part(p, "Node")), points=300)
    p.spill(H.part(p, "NeonA_Touch", "NeonA_ArmLine"), cy, radius=0.35, amount=0.5, onto=rest & H.part(p, "Arms"), points=200)
    if seams.any():
        p.spill(seams, cy, radius=0.12, amount=0.30, onto=rest & (pads | inner), points=600)
