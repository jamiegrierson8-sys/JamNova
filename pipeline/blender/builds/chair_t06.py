"""Chair tier 6 (C77): the creator studio's lounge chair, to go with the white and oak desk.

Not a gaming chair. A design-classic swivel lounge chair: three shells of bent oak plywood (seat,
back, headrest), each holding a deep channelled cushion of tan leather with an amber welt; two
polished spines behind that carry the headrest over the back; leather-topped arms on polished
brackets that tie the seat to the back; a polished five-star base on glides. One ring of the
desk's amber light under the seat (NeonA).

What matters, in order: the three plywood shells seen from behind and from the side (the
silhouette, and the ply lines on their edges); the tan leather, plump and channelled, with its
amber welt; the polished metal that holds it all apart.

The sitter looks to +Y; the back is at -Y. The origin is on the floor under the middle of the seat.
"""
import math
import sys

import bmesh
import numpy as np
from mathutils import Vector

import pc_v3_parts as PP
import props_v1 as H
from props_v1 import UP, Frame, chamfer, jp, js, kit, lathe, prism, rect, soft, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "chairs", "chair-tier-06-v1", "CHAIR06", 5.2
OAK, TAN, AMBER, GLOW = H.X[0], H.X[1], H.X[2], H.X[3]
NEON = {"A": (255, 150, 50)}
TH = 0.085                                                      # the plywood
WEIGHTS = {"Pad*": 1.3, "ArmPad": 1.2, "Shell*": 1.1, "Welt*": 0.7, "Metal*": 0.7, "Glide": 0.4, "Spacer": 0.4}
ATTACH = {"Seat": dict(at=(0.0, 0.10, 2.13), yaw=0.0, note="the sitter's hips; looks to +Y; the seat leans back 6 degrees")}
INFO = dict(tier=6, name="Studio lounge chair", category="chair", desk="desk-tier-06-v3",
            notes="Bent oak plywood shells, channelled tan leather with an amber welt, polished five-star base. CHAIR06_NeonGlowA is a thin amber ring under the seat.")
WITH = [dict(slug="desk-tier-06-v3", at=(0.0, 3.75, 0.0))]       # the seat front 0.4 under the keyboard tray, the arms short of it
VIEWS_WITH = [("at the desk, from behind", (-0.6, -1.0, 0.55)), ("from the side", (1.0, -0.25, 0.3)), ("from the front", (0.7, 1.0, 0.5))]
VIEWS = [("front left", (-0.75, 1.0, 0.45)), ("back right", (0.8, -1.0, 0.5)), ("side", (1.0, 0.05, 0.25)), ("above", (0.25, 0.6, 1.3)), ("behind", (0.0, -1.0, 0.3)), ("below", (0.6, 0.8, -0.35))]


def tilt(deg):
    return math.sin(math.radians(deg)), math.cos(math.radians(deg))


class Shell:
    """A moulded plywood shell: a rounded rectangle 2 hw by 2 hl in its frame, dished by `f(u, v)`
    (u across, v along, each -1 to 1; the depth is towards the sitter)."""

    def __init__(self, fr, hw, hl, f):
        self.fr, self.hw, self.hl, self.f = fr, hw, hl, f

    def d(self, a, b):
        return self.f(np.asarray(a, dtype=float) / self.hw, np.asarray(b, dtype=float) / self.hl)

    def normal(self, a, b, e=1e-3):
        """The surface's normal, in the frame's own axes (arrays in, arrays out)."""
        da = (self.d(a + e, b) - self.d(a - e, b)) / (2 * e)
        db = (self.d(a, b + e) - self.d(a, b - e)) / (2 * e)
        n = np.stack([-da, -db, np.ones_like(da)], axis=-1)
        return n / np.linalg.norm(n, axis=-1, keepdims=True)

    def point(self, a, b, off=0.0):
        n = self.normal(a, b)
        return self.fr.p(a + float(n[0]) * off, b + float(n[1]) * off, float(self.d(a, b)) + float(n[2]) * off)

    def at(self, x, b, off=0.0):
        """As `point`, but across by the world's x (a frame that leans back runs the other way)."""
        return self.point(x * self.fr.r[0], b, off)

    def solid(self, nu=14, nv=12, k=0.8):
        bm = bmesh.new()
        grid = [[(self.hw * s * math.sqrt(1 - k * t * t / 2), self.hl * t * math.sqrt(1 - k * s * s / 2))
                 for s in np.linspace(-1, 1, nu + 1)] for t in np.linspace(-1, 1, nv + 1)]
        top = [[bm.verts.new(self.point(a, b, TH / 2)) for a, b in row] for row in grid]
        bot = [[bm.verts.new(self.point(a, b, -TH / 2)) for a, b in row] for row in grid]
        for j in range(nv):
            for i in range(nu):
                bm.faces.new((top[j][i], top[j][i + 1], top[j + 1][i + 1], top[j + 1][i]))
                bm.faces.new((bot[j][i], bot[j + 1][i], bot[j + 1][i + 1], bot[j][i + 1]))
        per = [(0, i) for i in range(nu)] + [(j, nu) for j in range(nv)] + [(nv, i) for i in range(nu, 0, -1)] + [(j, 0) for j in range(nv, 0, -1)]
        for (j0, i0), (j1, i1) in zip(per, per[1:] + per[:1]):
            bm.faces.new((top[j0][i0], bot[j0][i0], bot[j1][i1], top[j1][i1]))
        for f in bm.faces:
            f.smooth = True
        return kit.solid(bm)


class Pad:
    """A channelled leather cushion lying in a shell: it follows the shell's dish, rolls over at its
    edge and is drawn in along `lines` (heights in the shell's frame)."""

    def __init__(self, shell, hw, hl, r, high, lines, low=0.16):
        self.sh, self.hw, self.hl, self.r, self.high, self.lines, self.low = shell, hw, hl, r, high, lines, low

    def half(self, s):
        e = abs(s) - (self.hl - self.r)
        return self.hw if e <= 0 else self.hw - self.r + math.sqrt(max(self.r ** 2 - e ** 2, 0.0))

    def front(self, x, s):
        edge = max(0.0, min(self.half(s) - abs(x), self.hl - abs(s)))
        roll = self.low + (1 - self.low) * math.sin(math.pi / 2 * min(edge / 0.30, 1.0)) ** 0.75
        ch = 1.0
        for sk in self.lines:
            ch -= 0.42 * math.exp(-((s - sk) / 0.06) ** 2) * min(edge / 0.22, 1.0)
        return float(self.sh.d(x, s)) + TH / 2 + self.high * roll * ch

    def surface(self, nx=13, ns=13):
        """The cushion as one surface (after `soft.moulded`, whose back is flat: this one's back lies
        inside the shell's sheet, following its dish, so nothing shows behind the plywood)."""
        ss = set(np.round(np.linspace(-self.hl, self.hl, ns), 4))
        for sk in self.lines:
            ss = {s for s in ss if abs(s - sk) > 0.11} | {sk - 0.075, sk, sk + 0.075}
        rows = []
        for s in sorted(ss):
            w = self.half(s)
            xs = [w * math.sin(math.pi / 2 * t) for t in np.linspace(-1, 1, nx)]      # gathered towards the edges, where it rolls
            rows.append((s, [(x, self.front(x, s)) for x in xs]))
        fr, pts, faces = self.sh.fr, [], []

        def add(x, s, d):
            pts.append(tuple(fr.p(x, s, d)))
            return len(pts) - 1

        n, m = len(rows), nx
        F = [[add(x, s, d) for x, d in xs] for s, xs in rows]
        B = [[add(x, s, float(self.sh.d(x, s))) for x, _ in xs] for s, xs in rows]
        for i in range(n - 1):
            for j in range(m - 1):
                faces.append([F[i][j], F[i][j + 1], F[i + 1][j + 1], F[i + 1][j]])
                faces.append([B[i][j], B[i + 1][j], B[i + 1][j + 1], B[i][j + 1]])
        per = ([(0, j) for j in range(m - 1)] + [(i, m - 1) for i in range(n - 1)] + [(n - 1, j) for j in range(m - 1, 0, -1)] + [(i, 0) for i in range(n - 1, 0, -1)])
        a, b = [F[i][j] for i, j in per], [B[i][j] for i, j in per]
        k = len(per)
        for q in range(k):
            faces.append([a[q], a[(q + 1) % k], b[(q + 1) % k], b[q]])
        surf = js.Surface.from_data(pts, faces)
        surf.face_outwards()
        for f in surf.bm.faces:
            f.smooth = True
        return surf

    def rim(self, n=40):
        """The cushion's edge, as points round it and the frame's normal: where the welt lies."""
        out = soft.resample(soft.ccw(kit.rrect(0, 0, 2 * self.hw, 2 * self.hl, self.r, 5)), n)
        return [self.sh.fr.p(x, s, self.front(x * 0.999, s * 0.999) - 0.012) for x, s in out]

    def channel(self, sk, n=24):
        w = self.half(sk) - 0.16
        return np.array([tuple(self.sh.fr.p(x, sk, self.front(x, sk))) for x in np.linspace(-w, w, n)])


def loop(points, r, sides=5):
    """A round cord through a closed ring of points: a welt."""
    P = [Vector(p) for p in points]
    n = len(P)
    rings = []
    centre = sum(P, Vector()) / n
    for k in range(n):
        t = (P[(k + 1) % n] - P[k - 1]).normalized()
        out = (P[k] - centre)
        b1 = (out - t * out.dot(t)).normalized()
        b2 = t.cross(b1)
        rings.append([tuple(P[k] + (b1 * math.cos(a) + b2 * math.sin(a)) * r) for a in np.linspace(0, 2 * math.pi, sides, endpoint=False)])
    s = js.Surface.loft(rings, caps=False, wrap=True)
    for f in s.bm.faces:
        f.smooth = True
    return s


def _seat(u, v):
    return 0.40 * np.abs(u) ** 3 + np.where(v < 0, 0.22, -0.10) * np.abs(v) ** 3


def _back(u, v):
    return 0.46 * np.abs(u) ** 2.6 + np.where(v < 0, 0.12, -0.06) * np.abs(v) ** 3


def _head(u, v):
    return 0.34 * np.abs(u) ** 2.6 + np.where(v < 0, 0.05, -0.05) * np.abs(v) ** 3


S6, C6 = tilt(6)
S16, C16 = tilt(16)
S12, C12 = tilt(12)
SEAT = Shell(Frame((0.0, 0.15, 1.70), (0.0, -S6, C6), up=(0.0, C6, S6)), 1.50, 1.42, _seat)
BACK = Shell(Frame((0.0, -1.60, 2.96), (0.0, C16, S16), up=(0.0, -S16, C16)), 1.42, 0.98, _back)
HEAD = Shell(Frame((0.0, -2.03, 4.58), (0.0, C12, S12), up=(0.0, -S12, C12)), 1.22, 0.56, _head)
PADS = {"Seat": Pad(SEAT, 1.22, 1.16, 0.34, 0.40, (-0.40, 0.34)),
        "Back": Pad(BACK, 1.14, 0.76, 0.30, 0.32, (-0.24, 0.26)),
        "Head": Pad(HEAD, 0.98, 0.40, 0.22, 0.26, (0.0,))}
SHELLS = {"Seat": SEAT, "Back": BACK, "Head": HEAD}
S4, C4 = tilt(4)
ARM = {sx: Frame((sx * 1.66, -0.15, 2.50), (0.0, S4, C4), up=(0.0, C4, -S4)) for sx in (-1, 1)}


def make():
    c = H.Asset(MOD)
    add = c.add
    oak, tan, amber = c.t(OAK, 0.30, 0.86), c.t(TAN, 0.30, 0.86), c.t(AMBER, 0.40, 0.90)
    alu, alu_d, dark = c.t(H.ALU, 0.35, 0.95), c.t(H.ALU, 0.20, 0.70), c.t(H.RUBBER, 0.25, 0.60)

    # the three shells and what lies in them
    for name, sh in SHELLS.items():
        add("Shell" + name, oak, sh.solid())
        pad = PADS[name]
        c.soft("Pad" + name, tan, pad.surface())
        c.soft("Welt" + name, amber, loop(pad.rim(), 0.034))

    # two polished spines behind: they carry the headrest over the back
    off = -(TH / 2 + 0.075)
    for sx in (-1, 1):
        line = [BACK.at(sx * 0.5, -0.42, off), BACK.at(sx * 0.5, 0.30, off), BACK.at(sx * 0.5, 0.84, off), HEAD.at(sx * 0.5, -0.42, off), HEAD.at(sx * 0.5, 0.22, off)]
        yz = [(q.y, q.z) for q in line]
        left, right = [], []
        for i, (y, z) in enumerate(yz):
            a, b = yz[max(i - 1, 0)], yz[min(i + 1, len(yz) - 1)]
            t = Vector((b[0] - a[0], b[1] - a[1])).normalized()
            left.append((y - t.y * 0.026, z + t.x * 0.026))
            right.append((y + t.y * 0.026, z - t.x * 0.026))
        add("MetalSpine", alu, chamfer(prism(H.FX, left + right[::-1], sx * 0.5 - 0.085, sx * 0.5 + 0.085), width=0.012))
        for sh, b in ((BACK, -0.26), (BACK, 0.62), (HEAD, -0.26), (HEAD, 0.10)):
            add("Spacer", dark, v1.rod(sh.at(sx * 0.5, b, -0.02), sh.at(sx * 0.5, b, off + 0.01), 0.085, sides=10))
            add("MetalBolt", alu, v1.rod(sh.at(sx * 0.5, b, off - 0.01), sh.at(sx * 0.5, b, off - 0.06), 0.05, sides=8))

    # the arms: a leather pad on a plywood blade, on a polished bracket from under the seat, tied to the back
    for sx in (-1, 1):
        fr = ARM[sx]
        add("ArmBlade", oak, chamfer(prism(fr, kit.rrect(0, 0, 0.40, 1.60, 0.18, 3), -0.085, 0.02), width=0.015))
        c.soft("ArmPad", tan, soft.cushion(fr, kit.rrect(0, 0, 0.44, 1.66, 0.20, 3), 0.0, 0.17, back=0.04, front=0.07, bulge=0.03, n=14, levels=1, convex=True))
        s0 = SEAT.at(sx * 0.95, 0.30)
        PP.tube(c, "MetalArm", alu, [tuple(s0), (sx * 1.25, s0.y, 1.64), (sx * 1.69, s0.y, 1.64), tuple(fr.p(sx * 0.03, s0.y + 0.15, -0.05))], 0.055, radius=0.24, sides=8)
        add("MetalArm", alu, v1.tube(fr.p(0.0, -0.66, -0.05), BACK.at(sx * 1.33, -0.42), 0.05, sides=8))

    # under the seat: a head on the column, four arms into the shell, a ring of amber light
    add("MetalHead", alu, lathe(UP, 0, 0, [(0.20, 1.26), (0.22, 1.40), (0.36, 1.52), (0.36, 1.655)], sides=14))
    for sx in (-1, 1):
        for b in (-0.62, 0.70):
            add("MetalSpider", alu_d, v1.tube((sx * 0.14, 0.16 if b > 0 else -0.16, 1.46), SEAT.at(sx * 0.86, b, -0.01), 0.06, sides=8))      # each from its own place in the head
    add("NeonA_Ring", kit.flat(GLOW, 0.9), lathe(UP, 0, 0, [(0.27, 1.222), (0.27, 1.252)], sides=18))

    # the base: a column, a hub, five tapered legs on glides
    add("MetalColumn", alu, lathe(UP, 0, 0, [(0.155, 0.62), (0.155, 0.98), (0.115, 1.00), (0.115, 1.28)], sides=12))
    add("MetalHub", alu, lathe(UP, 0, 0, [(0.25, 0.33), (0.31, 0.40), (0.31, 0.58), (0.19, 0.67), (0.0, 0.67)], sides=14))
    for k in range(5):
        a = math.radians(90 + 72 * k)
        fr = Frame((0, 0, 0), (math.cos(a), math.sin(a), 0.0), up=(0, 0, 1))
        add("MetalLegs", alu, chamfer(kit.loft(fr, [(rect(0, 0.47, 0.21, 0.24), 0.10), (rect(0, 0.36, 0.17, 0.17), 0.85), (rect(0, 0.245, 0.13, 0.11), 1.47), (rect(0, 0.225, 0.09, 0.07), 1.56)]), width=0.02))
        add("Glide", dark, lathe(UP, 1.44 * math.cos(a), 1.44 * math.sin(a), [(0.10, 0.0), (0.125, 0.05), (0.125, 0.10), (0.05, 0.21)], sides=10))
    return c.done()


def paint(p, c):
    shells = H.part(p, "Shell*", "ArmBlade")
    leather = H.part(p, "Pad*", "ArmPad")
    metal = H.part(p, "Metal*")

    # plywood: pale oak on its faces, the plies on its edges
    H.wood(p, H.part(p, "ShellSeat", "ArmBlade"), axis=1, seed=3, lines=1.5, strength=0.32)
    H.wood(p, H.part(p, "ShellBack", "ShellHead"), axis=2, seed=7, lines=1.5, strength=0.32)
    for name, sh in SHELLS.items():
        m = H.part(p, "Shell" + name)
        if not m.any():
            continue
        x, y, d = (q[m] for q in p.plane(sh.fr))
        n = sh.normal(x, y)
        world = n[:, :1] * np.array(sh.fr.r) + n[:, 1:2] * np.array(sh.fr.u) + n[:, 2:3] * np.array(sh.fr.n)
        edge = np.abs((p.N[m] * world).sum(axis=1)) < 0.55
        t = (d - sh.d(x, y)) * n[:, 2] / TH + 0.5                    # 0 at the back of the sheet, 1 at its face
        ply = np.where((np.floor(np.clip(t, 0, 0.999) * 7) % 2) == 0, 1.0, 0.56)
        col = p.colour[m]
        col[edge] = np.clip(col[edge] * 0.95 * ply[edge][:, None], 0, 1)
        p.colour[m] = col
    for sx in (-1, 1):                                              # and on the arm blades
        m = H.part(p, "ArmBlade") & (p.P[..., 0] * sx > 0)
        if m.any():
            x, y, d = (q[m] for q in p.plane(ARM[sx]))
            edge = np.abs(p.N[m] @ np.array(ARM[sx].n)) < 0.55
            ply = np.where((np.floor(np.clip((d + 0.085) / 0.105, 0, 0.999) * 7) % 2) == 0, 1.0, 0.56)
            col = p.colour[m]
            col[edge] = np.clip(col[edge] * 0.95 * ply[edge][:, None], 0, 1)
            p.colour[m] = col

    # leather: a soft grain, a little deeper in the channels, a row of cream stitches each side of them
    if leather.any():
        P, N = p.P[leather], p.N[leather]
        grain = jp.noise(P, 0.020, 4) * 0.6 + jp.noise(P + 0.37, 0.045, 6) * 0.4            # fine, faint: aniline leather, not suede
        slow = jp.noise(P, 0.6, 5)
        L = np.array([-0.30, 0.35, 0.89])
        sheen = np.clip(N @ (L / np.linalg.norm(L)), 0, 1) ** 7                               # the soft shine of a plump hide, on what looks up and forward
        col = p.colour[leather] * (0.95 + 0.10 * (grain - 0.5))[:, None] * (0.95 + 0.10 * slow)[:, None]
        p.colour[leather] = np.clip(col + (0.20 * sheen)[:, None] * np.array([1.0, 0.84, 0.66]), 0, 1)
    for name, pad in PADS.items():
        m = H.part(p, "Pad" + name)
        for sk in pad.lines:
            line = pad.channel(sk)
            idx, dist, _ = soft.near_line(p, m, line, 0.10)
            if len(idx):
                p.colour[idx[:, 0], idx[:, 1]] *= (0.62 + 0.38 * np.clip(dist / 0.10, 0, 1) ** 0.8)[:, None]
            soft.stitches(p, m, line, 0.06, pitch=0.05, width=0.008, colour=(0.96, 0.84, 0.60), amount=0.8)

    # polished aluminium: the room in it (light above, a dark line at the horizon)
    if metal.any():
        nz = p.N[metal][:, 2]
        k = 0.60 + 0.58 * soft.smoothstep(-0.35, 0.65, nz) - 0.22 * np.exp(-((nz + 0.08) / 0.13) ** 2)
        p.colour[metal] = np.clip(p.colour[metal] * k[:, None] * np.array([1.0, 1.0, 1.02]), 0, 1)
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.75, light=0.22, edge=0.10)
    p.edges(0.018, 0.30, mask=metal)

    lit = H.lit(p)
    p.colour[lit] = p.base[lit]
    H.jobs(p, c, "lit")
    if lit.any():
        p.spill(lit, (1.0, 0.62, 0.22), radius=0.9, amount=0.40, onto=~lit & H.part(p, "Metal*", "ShellSeat"), points=200)
