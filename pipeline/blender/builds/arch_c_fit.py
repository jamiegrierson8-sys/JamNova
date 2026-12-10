"""Architectural experiment C (C82), "The Loft Garage": the FIT. Everything set into or hung on the
shell (`arch_c_shell`, same coordinates and pivot): the two orange portal rafters with their bolted
haunches, the factory window (a grid of thick dark mullions, painted daylight, a steel lintel with
the one cyan Neon line under it), the half-open yellow roller shutter in its hazard-striped frame
under a heavy roll box, the slate duct that runs along the back wall and climbs out over the
roofline in a gooseneck, and the concrete copings on the walls.
"""
import math
import sys

import bmesh
import numpy as np
from mathutils import Vector

import props_v1 as H
from props_v1 import Frame, box, chamfer, jp, prism, rect, ring

import arch_c_shell as S

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "arch-study", "arch-c-fit-v1", "ARCHCF", 26.0
TEXTURE = 1024
STEEL, CHAR, CONC, HAZ, DUCT, PANE, NEONC, BLACK = (H.X[i] for i in range(8))
NEON = {"A": (0.25, 0.95, 1.0)}

ATTACH = S.ATTACH
WITH = S.WITH
WEIGHTS = {"Lamp_*": 1.0, "LitBulb": 0.5, "Rafter*": 0.75, "Haunch*": 0.8, "Win_*": 1.1, "LitPane": 1.0, "Lintel": 0.9, "NeonA*": 0.2,
           "Shut_*": 1.25, "Haz_*": 1.3, "Duct*": 0.75, "Coping*": 0.45}
INFO = dict(name="Loft garage fit (experiment C)", category="architecture study",
            notes="Window, shutter, rafters, duct, copings and the neon line of scene C. Same pivot as arch-c-shell-v1.")
CENTRE, RADIUS, VIEWS = S.CENTRE, S.RADIUS, S.VIEWS

FRONT, SIDE = S.FRONT, S.SIDE
BACKF = Frame((0, 0, 0), (0, 1, 0))           # p(-x, z, d) with d = y
D, RF, RT, RW = 2.2, 2.1, 0.55, 0.45          # the rafters: depth, flange width, flange and web thickness


def bx(x0, x1, y0, y1, z0, z1, w=0.0):
    return S.bx(x0, x1, y0, y1, z0, z1, w)


def rot(v, a, b):
    """v turned by the rotation that takes direction a to direction b."""
    a, b = a.normalized(), b.normalized()
    axis = a.cross(b)
    if axis.length < 1e-9:
        return v.copy()
    ang = a.angle(b)
    from mathutils import Matrix
    return Matrix.Rotation(ang, 3, axis.normalized()) @ v


def sweep(path, profile, side, scale=1.0, split=False):
    """A closed tube along a polyline with mitred corners: profile [(a, b)] in (side, up) at each
    point, the frame carried round the corners without twist."""
    pts = [Vector(p) for p in path]
    tans = [(pts[i + 1] - pts[i]).normalized() for i in range(len(pts) - 1)]
    sides = [Vector(side).normalized()]
    for i in range(1, len(tans)):
        sides.append(rot(sides[-1], tans[i - 1], tans[i]))
    bm = bmesh.new()
    rings = []
    for i, P in enumerate(pts):
        k = min(i, len(tans) - 1)
        t, s = tans[k], sides[k]
        u = t.cross(s)
        if 0 < i < len(pts) - 1:
            m = (tans[i - 1] + tans[i]).normalized()
        else:
            m = t
        ring_ = []
        for a, b in profile:
            q = P + s * (a * scale) + u * (b * scale)
            q = q + t * (-(q - P).dot(m) / t.dot(m))
            ring_.append(bm.verts.new(q))
        rings.append(ring_)
    n = len(profile)
    if split:                                                      # one solid per straight run, meeting at the mitres
        out = []
        for r0, r1 in zip(rings, rings[1:]):
            b = bmesh.new()
            a0, a1 = [b.verts.new(v.co) for v in r0], [b.verts.new(v.co) for v in r1]
            b.faces.new(a0)
            b.faces.new(a1[::-1])
            for i in range(n):
                j = (i + 1) % n
                b.faces.new((a0[i], a0[j], a1[j], a1[i]))
            bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
            out.append(b)
        bm.free()
        return out
    bm.faces.new(rings[0])
    bm.faces.new(rings[-1][::-1])
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def iprofile(w, d, tf, tw):
    h, e = w / 2, d / 2
    return [(-h, -e), (h, -e), (h, -e + tf), (tw / 2, -e + tf), (tw / 2, e - tf), (h, e - tf), (h, e), (-h, e),
            (-h, e - tf), (-tw / 2, e - tf), (-tw / 2, -e + tf), (-h, -e + tf)]


def octo(h, c):
    return [(h - c, -h), (h, -(h - c)), (h, h - c), (h - c, h), (-(h - c), h), (-h, h - c), (-h, -(h - c)), (-(h - c), -h)]


def make():
    c = H.Asset(MOD)
    rafters(c)
    window(c)
    shutter(c)
    duct(c)
    copings(c)
    lamps(c)
    return c.done()


# --------------------------------------------------------------------------- the rafters
def rafters(c):
    orange, deep = c.t(STEEL, 0.5, 0.95), c.t(STEEL, 0.3, 0.7)
    zr = S.RAFTER
    for yc in S.FRAMES:
        a, b = -14.4, 14.3
        c.add("Rafter", orange, sweep([(a, yc, zr(a) + D / 2), (b, yc, zr(b) + D / 2)], iprofile(RF, D, RT, RW), (0, 1, 0)))
        c.add("Rafter_End", deep, sweep([(b - 0.02, yc, zr(b) + D / 2), (b + 0.22, yc, zr(b) + D / 2 + 0.035)], [(-1.15, -1.2), (1.15, -1.2), (1.15, 1.2), (-1.15, 1.2)], (0, 1, 0)))
        # the knees: a bolted gusset plate and a raking flange under the rafter, beside each column
        for xi, run in ((S.COLS_X[0] + S.CD / 2, 3.8), (S.COLS_X[1] - S.CD / 2, -3.8)):
            xo = xi + run
            drop = 2.7
            tri = [(xi, zr(xi) + 0.35), (xi, zr(xi) - drop), (xo, zr(xo) + 0.35)]
            c.add("Haunch", orange, prism(FRONT, H.ccw(tri), -(yc + 0.36), -(yc - 0.36)))
            line = [(xi, zr(xi) - drop), (xo, zr(xo) + 0.2)]
            c.add("Haunch_Flange", orange, prism(FRONT, H.ccw(H.band(line, 0.55)), -(yc + 0.95), -(yc - 0.95)))
            for f, below in ((0.12, 0.65), (0.35, 0.65), (0.58, 0.62), (0.12, 1.65)):
                bxp = xi + run * f
                bzp = zr(bxp) - below
                c.add("Haunch_Bolt", deep, S.hexbolt(FRONT, bxp, bzp, -(yc - 0.36), r=0.22, h=0.18))
                c.add("Haunch_Bolt", deep, S.hexbolt(BACKF, -bxp, bzp, yc + 0.36, r=0.22, h=0.18))


# --------------------------------------------------------------------------- the factory window
def window(c):
    x0, x1, z0, z1 = S.WIN
    cx, cz, w, h = (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0
    ch = c.t(CHAR, 0.4, 0.9)
    # the frame as four bars (no island with a hole in it): jambs, then head and foot standing a hair deeper
    c.add("Win_Frame", ch, bx(x0, x0 + 1.0, 24.75, 25.75, z0 + 0.5, z1 - 0.5), bx(x1 - 1.0, x1, 24.75, 25.75, z0 + 0.5, z1 - 0.5))
    c.add("Win_Frame", ch, bx(x0 + 0.06, x1 - 0.06, 24.69, 25.81, z1 - 1.0, z1), bx(x0 + 0.06, x1 - 0.06, 24.69, 25.81, z0, z0 + 1.0))
    ix0, ix1, iz0, iz1 = x0 + 1.0, x1 - 1.0, z0 + 1.0, z1 - 1.0
    for k in (1, 2, 3):
        xm = ix0 + k * (ix1 - ix0) / 4
        c.add("Win_Mullion", ch, bx(xm - 0.42, xm + 0.42, 24.85, 25.68, iz0 - 0.1, iz1 + 0.1))
    for k in (1, 2):
        zm = iz0 + k * (iz1 - iz0) / 3
        c.add("Win_Transom", ch, bx(ix0 - 0.1, ix1 + 0.1, 24.95, 25.6, zm - 0.36, zm + 0.36))
    c.add("LitPane", kit_flat(PANE, 0.7), bx(ix0 - 0.1, ix1 + 0.1, 25.42, 25.52, iz0 - 0.1, iz1 + 0.1))
    # a chunky concrete sill, and over the head a steel lintel with the neon line under it
    sill = bx(x0 - 0.5, x1 + 0.5, 23.25, 24.7, z0 - 0.85, z0 + 0.15)
    c.add("Win_Sill", c.t(CONC, 0.4, 0.8), chamfer(sill, width=0.16, where=H.at(H.UP, z0 + 0.15)))
    c.add("Lintel", c.t(STEEL, 0.5, 0.95), sweep([(x0 - 1.2, 23.98, z1 + 0.66), (x1 + 1.2, 23.98, z1 + 0.66)], iprofile(1.25, 1.32, 0.3, 0.3), (0, 1, 0)))
    c.add("NeonA_Line", kit_flat(NEONC, 0.6), bx(x0 - 0.8, x1 + 0.8, 23.45, 23.75, S.NEON_Z - 0.14, z1 + 0.0))
    for xe in (x0 - 0.95, x1 + 0.95):
        c.add("Lintel_Cap", c.t(CHAR, 0.2, 0.5), bx(xe - 0.18, xe + 0.18, 23.38, 23.9, S.NEON_Z - 0.24, z1 + 0.02))


def kit_flat(cell, t):
    return H.kit.flat(cell, t)


# --------------------------------------------------------------------------- the roller shutter
def shutter(c):
    y0, y1, zh = S.DOOR
    yellow, deep = c.t(HAZ, 0.45, 0.9), c.t(HAZ, 0.3, 0.7)
    # the hazard frame: two posts and a head standing proud of the brick
    for ya, yb in ((y0 - 1.0, y0 + 0.15), (y1 - 0.15, y1 + 1.0)):
        c.add("Haz_Post", yellow, bx(-14.35, -13.2, ya, yb, 0.0, zh, w=0.08))
    c.add("Haz_Head", yellow, bx(-14.35, -13.05, y0 - 1.0, y1 + 1.0, zh, zh + 1.2, w=0.08))
    # the curtain: ribbed slats, rolled up to half height
    zb, zt, pitch = 6.9, zh + 0.4, 0.8
    o = [(-15.05, zb), (-14.62, zb)]
    z = zb
    while z + pitch <= zt + 1e-6:
        o += [(-14.40, z + 0.14), (-14.40, z + pitch - 0.24), (-14.62, z + pitch - 0.08), (-14.62, z + pitch)]
        z += pitch
    o += [(-14.62, zt), (-15.05, zt)]
    c.add("Shut_Curtain", yellow, prism(FRONT, H.ccw(o), -(y1 + 0.1), -(y0 - 0.1)))
    c.add("Shut_Rail", c.t(BLACK, 0.3, 0.8), bx(-15.2, -14.2, y0 - 0.1, y1 + 0.1, 6.35, 6.95, w=0.08))
    for yh in (y0 + 2.2, y1 - 2.2):                                       # two chunky pull handles
        c.add("Shut_Handle", c.t(BLACK, 0.2, 0.7), prism(FRONT, H.ccw([(-14.2, 6.45), (-13.75, 6.45), (-13.75, 6.85), (-14.2, 6.85)]), -(yh + 0.55), -(yh - 0.55)))
    # the roll box over the head
    prof = [(-14.35, zh + 1.2), (-13.2, zh + 1.2), (-12.7, zh + 1.7), (-12.7, zh + 2.5), (-13.15, zh + 2.95), (-14.35, zh + 2.95)]
    c.add("Shut_Box", c.t(CHAR, 0.35, 0.85), prism(FRONT, H.ccw(prof), -(y1 + 0.85), -(y0 - 0.85)))


# --------------------------------------------------------------------------- the duct
DUCT_PATH = [(-12.0, 25.2, 17.1), (-12.0, 23.0, 17.1), (8.4, 23.0, 17.1), (9.9, 23.0, 18.6),
             (9.9, 23.0, 23.3), (11.2, 23.0, 24.6), (13.2, 23.0, 24.6)]


def duct(c):
    slate = c.t(DUCT, 0.4, 0.9)
    for seg in sweep(DUCT_PATH, octo(0.9, 0.34), (1, 0, 0), split=True):
        c.add("Duct", slate, seg)
    band = c.t(DUCT, 0.55, 1.0)
    for x in (-7.0, -1.5, 4.0):
        c.add("Duct_Band", band, sweep([(x - 0.2, 23.0, 17.1), (x + 0.2, 23.0, 17.1)], octo(1.0, 0.38), (0, 1, 0)))
    c.add("Duct_Band", band, sweep([(-12.0, 23.95, 17.1), (-12.0, 23.65, 17.1)], octo(1.02, 0.38), (1, 0, 0)))
    c.add("Duct_Band", band, sweep([(9.9, 23.0, 20.6), (9.9, 23.0, 21.0)], octo(1.0, 0.38), (0, 1, 0)))
    c.add("Duct_Mouth", band, sweep([(12.9, 23.0, 24.6), (13.45, 23.0, 24.6)], octo(1.12, 0.42), (0, 1, 0)))
    # hangers: flat straps from the duct's underside back to the wall
    for x in (-4.3, 1.3, 6.9):
        c.add("Duct_Strap", c.t(CHAR, 0.3, 0.7), bx(x - 0.25, x + 0.25, 22.6, 24.3, 15.95, 16.3))


# --------------------------------------------------------------------------- copings
def copings(c):
    conc = c.t(CONC, 0.5, 0.95)
    c.add("Coping_L", conc, bx(-16.75, -13.65, 1.8, 24.6, S.LEFT_TOP, S.LEFT_TOP + 0.85, w=0.12))
    bt = S.BACK_TOP
    o = [(-16.95, bt(-16.95) - 0.05), (12.5, bt(12.5) - 0.05), (12.5, bt(12.5) + 0.8), (-16.95, bt(-16.95) + 0.8)]
    c.add("Coping_B", conc, chamfer(prism(FRONT, H.ccw(o), -26.75, -23.65), width=0.12))


# --------------------------------------------------------------------------- pendant lamps
def lamps(c):
    ch = c.t(CHAR, 0.3, 0.8)
    yc = S.FRAMES[1]
    for x in S.LAMPS_X:
        top = S.RAFTER(x) + 0.1
        c.add("Lamp_Rod", ch, bx(x - 0.1, x + 0.1, yc - 0.1, yc + 0.1, S.LAMP_Z + 1.6, top))
        fr = Frame((x, yc, 0.0), (0, 0, 1), up=(0, 1, 0))
        z0 = S.LAMP_Z
        c.add("Lamp_Shade", ch, H.lathe(fr, 0, 0, [(0.0, z0 + 1.85), (0.42, z0 + 1.85), (0.5, z0 + 1.55), (1.6, z0 + 0.12), (1.6, z0), (0.0, z0)], sides=8))
        c.add("LitBulb", kit_flat(PANE, 0.9), H.lathe(fr, 0, 0, [(0.0, z0 + 0.04), (1.42, z0 + 0.04), (1.42, z0 - 0.06), (0.0, z0 - 0.06)], sides=8))


# --------------------------------------------------------------------------- paint
def paint(p, c):
    P, N = p.P, p.N

    def part(*names):
        return H.part(p, *names)

    def put(mask, col):
        p.colour[mask] = np.clip(col, 0.0, 1.0)

    # steel: orange, calm
    steel = part("Rafter*", "Haunch*", "Lintel*")
    p.vary(steel, 0.03, 2.0, seed=11, warm=0.02)
    p.tint(part("Haunch_Bolt", "Rafter_End"), np.array([0.6, 0.45, 0.42]), 1.0)
    # hazard: black and yellow chevrons pointing into the opening
    haz = part("Haz_*")
    if haz.any():
        Q = P[haz]
        ym = (S.DOOR[0] + S.DOOR[1]) / 2
        s = ((np.abs(Q[:, 1] - ym) + Q[:, 2]) / 1.3) % 1.0
        black = s < 0.5
        col = p.colour[haz].copy()
        col[black] = np.array([0.07, 0.06, 0.09])
        put(haz, col)
    # the curtain: yellow slats, a little dirtier towards the bottom; the rail striped
    cur = part("Shut_Curtain")
    p.gradient(cur, 2, 6.9, 13.0, dark=0.86, bright=1.04)
    p.vary(cur, 0.04, 1.5, seed=3, warm=0.03)
    rail = part("Shut_Rail")
    if rail.any():
        Q = P[rail]
        stripe = ((Q[:, 1] + Q[:, 2] * 0.0) / 0.9) % 1.0 < 0.5
        col = p.colour[rail].copy()
        col[stripe & (N[rail][:, 0] > 0.5)] = np.array([0.98, 0.78, 0.12])
        put(rail, col)
    box_ = part("Shut_Box")
    if box_.any():                                                        # a yellow band along its lower edge
        Q = P[box_]
        band = (Q[:, 2] < S.DOOR[2] + 1.95) & (Q[:, 2] > S.DOOR[2] + 1.55) & (N[box_][:, 0] > 0.3)
        col = p.colour[box_].copy()
        st = ((Q[:, 1] + Q[:, 2]) / 0.8) % 1.0 < 0.5
        col[band & st] = np.array([0.98, 0.78, 0.12])
        col[band & ~st] = np.array([0.06, 0.05, 0.08])
        put(box_, col)
    # the window: dark steel; the panes painted daylight, one old replaced pane a different tint
    pane = part("LitPane")
    if pane.any():
        Q = P[pane]
        t = np.clip((Q[:, 2] - 7.1) / 6.6, 0, 1)
        low, high = np.array([1.0, 0.93, 0.74]), np.array([0.82, 0.93, 1.0])
        col = low[None] * (1 - t)[:, None] + high[None] * t[:, None]
        diag = (Q[:, 0] * 0.8 + Q[:, 2])
        glint = np.clip(1 - np.abs(((diag + 0.3) % 4.4) - 2.2) / 0.35, 0, 1) * 0.5 + np.clip(1 - np.abs(((diag + 1.4) % 4.4) - 2.2) / 0.12, 0, 1) * 0.35
        col = col + glint[:, None] * np.array([0.10, 0.08, 0.06])
        ix0, ix1, iz0, iz1 = S.WIN[0] + 1.0, S.WIN[1] - 1.0, S.WIN[2] + 1.0, S.WIN[3] - 1.0
        ci = np.floor((Q[:, 0] - ix0) / ((ix1 - ix0) / 4))
        cj = np.floor((Q[:, 2] - iz0) / ((iz1 - iz0) / 3))
        odd = (ci == 1) & (cj == 2) | (ci == 3) & (cj == 0)
        col[odd] = col[odd] * np.array([0.78, 0.92, 0.88])
        put(pane, col)
    bulb = part("LitBulb")
    if bulb.any():
        Q = P[bulb]
        r = np.min([np.hypot(Q[:, 0] - x, Q[:, 1] - S.FRAMES[1]) for x in S.LAMPS_X], axis=0)
        g = np.clip(1 - r / 1.45, 0, 1)
        put(bulb, np.array([1.0, 0.72, 0.36])[None] * (1 - g)[:, None] + np.array([1.0, 0.97, 0.85])[None] * g[:, None])
    winm = part("Win_Frame", "Win_Mullion", "Win_Transom")
    p.vary(winm, 0.03, 1.0, seed=5)
    # the duct: slate, brushed along its runs
    du = part("Duct*")
    p.vary(du, 0.03, 2.5, seed=9)
    jp.brushed(p, part("Duct"), axis=0, amount=0.05)
    mouth = part("Duct_Mouth")
    if mouth.any():
        Q = P[mouth]
        inside = (N[mouth][:, 0] > 0.9) & (np.hypot(Q[:, 1] - 23.0, Q[:, 2] - 24.6) < 0.85)
        col = p.colour[mouth].copy()
        col[inside] = np.array([0.05, 0.04, 0.07])
        put(mouth, col)
    end = part("Duct")
    if end.any():
        Q = P[end]
        cap = (N[end][:, 0] > 0.9) & (Q[:, 0] > 13.0)
        col = p.colour[end].copy()
        col[cap] = np.array([0.05, 0.04, 0.07])
        put(end, col)
    conc = part("Coping*", "Win_Sill")
    p.vary(conc, 0.05, 1.2, seed=4)
    # the neon itself
    neon = part("NeonA*")
    put(neon, np.array([0.55, 1.0, 1.0]))
    H.jobs(p, c, "colour")

    # light and shadow
    pane = pane | bulb
    p.occlude(0.85, tint=(0.36, 0.30, 0.55), gamma=1.1, mask=p.mask & ~pane & ~neon)
    p.light(direction=(0.35, -0.55, 0.76), amount=0.2, sky=0.14, mask=p.mask & ~pane & ~neon)
    up = (N[..., 2] > 0.8) & part("Rafter*", "Haunch*", "Lintel*", "Coping*", "Win_Sill", "Duct*", "Haz_*", "Shut_*")
    p.add(up, np.array([1.0, 0.72, 0.38]), 0.25)
    down = (N[..., 2] < -0.6) & ~neon
    p.tint(down, np.array([0.55, 0.5, 0.78]), 0.45)
    raf = part("Rafter", "Haunch", "Haunch_Flange")
    if raf.any():                                                          # the beams' sides: light along the top, dark along the foot
        Q = P[raf]
        h = np.clip((Q[:, 2] - S.RAFTER(Q[:, 0]) + 2.7) / (D + 2.7), 0, 1)
        put(raf, p.colour[raf] * (0.72 + 0.36 * h)[:, None])
    p.edges(0.10, 0.45, mask=p.mask & ~pane & ~neon, colour=(1.0, 0.82, 0.6))
    # the window's frame catches the daylight on its inner edges; the neon's cyan on what is near
    p.spill(neon, (0.25, 0.95, 1.0), radius=2.6, amount=0.85, onto=p.mask & ~neon & ~pane, points=900)
    p.spill(neon, (0.25, 0.95, 1.0), radius=1.6, amount=0.35, onto=part("LitPane"), points=600)
    rim = part("Lamp_Shade") & (P[..., 2] < S.LAMP_Z + 0.5)
    p.add(rim, np.array([1.0, 0.7, 0.35]), 0.35)
