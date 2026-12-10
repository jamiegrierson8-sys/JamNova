"""Hero B (C93): soft upholstered furniture. A channel-tufted tub chair in mustard velvet.

One idea: a horseshoe shell of plump vertical channels, cupping a deep seat cushion. Everything
else serves it: a welt that draws the shell's top line, a tailored boxed cushion with a welted
seam, short walnut legs with brass shoes that lift it off the floor so the soft mass reads as
furniture rather than a heap.

What the study taught that this demonstrates: soft is a silhouette and a shading, not a
density (the channels are a swept section whose valleys are sewn lines, not a subdivided
mesh); cushions read as separate masses with dark gaps between them; hard against soft
explains both (walnut and brass under velvet); and light that shifts hue keeps a shaded
mustard rich (orange-brown) instead of olive.

The sitter looks to +Y; the back is at -Y. The origin is on the floor under the middle of the seat.
"""
import math
import sys

import numpy as np

import jamnova_soft as F
import jamnova_material as M
import props_v1 as H
from props_v1 import UP, Frame, jp, kit

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "c93-heroes", "c93-hero-b-tubchair-v1", "C93B", 3.55
VELVET, WALNUT, BRASS = H.X[0], H.X[1], H.X[2]

R, YC, YF = 1.46, -0.22, 1.30        # the shell's centre line: radius of its back, the arc's centre, the arms' front ends
T_BASE = 0.64                        # the shell's thickness up to the seat
OUT = T_BASE / 2                     # its outside face, from the centre line
RAKE = 0.26                          # how far the inside back leans out from the seat to the roll (less on the arms)
B0 = 0.74                            # the shell's underside (and the legs' tops)
H_BACK, H_ARM = 3.52, 2.82           # the shell's top at the back and at the arm ends
SEAT0, SEAT1 = 1.42, 2.00            # the seat cushion
CHANNELS = 13
PER = 6                              # path points to a channel
BULGE = 0.08
LIGHT = (-0.45, 0.35, 0.82)          # the painted key light: above and to the right as one faces the chair (it faces +Y)

WEIGHTS = {"Shell": 1.3, "Seat": 1.2, "Apron": 0.8, "Welt*": 0.6, "Leg*": 0.7, "Shoe*": 0.5, "Deck": 0.2}
ATTACH = {"Seat": dict(at=(0.0, 0.10, 2.06), yaw=0.0, note="the sitter's hips; looks to +Y")}
INFO = dict(name="Mustard tub chair", category="chair",
            notes="A channel-tufted horseshoe tub chair in mustard velvet, a welted boxed cushion, walnut legs with brass shoes.")
VIEWS = [("front left", (-0.75, 1.0, 0.45)), ("front", (0.0, 1.0, 0.22)), ("side", (1.0, 0.05, 0.25)),
         ("back right", (0.8, -1.0, 0.5)), ("above", (0.25, 0.6, 1.3)), ("front right, low", (0.85, 1.0, 0.08))]


# --------------------------------------------------------------------------- the shell's line
def centre_line(n):
    """n points evenly spaced along the shell's centre line: up the left arm to the back, round
    it, and out along the right arm. Returns the points and how far along each lies (0..1)."""
    straight, arc = YF - YC, math.pi * R
    total = 2 * straight + arc
    pts = []
    for k in range(n):
        d = total * k / (n - 1)
        if d <= straight:
            pts.append((-R, YF - d, 0.0))
        elif d <= straight + arc:
            a = math.pi + (d - straight) / R
            pts.append((R * math.cos(a), YC + R * math.sin(a), 0.0))
        else:
            pts.append((R, YC + (d - straight - arc), 0.0))
    return pts, [k / (n - 1) for k in range(n)]


def rake(s):
    """How far the inside leans out between the seat and the roll at s: most across the back."""
    return RAKE * math.sin(math.pi * s) ** 0.8


def roll(s):
    """The radius of the rolled top at s: fat on the arms, slimmer across the back."""
    return (T_BASE - rake(s)) / 2


def top(s):
    """The height of the roll's centre along the line: highest at the back, falling to the arms."""
    return H_ARM - roll(s) + (H_BACK - H_ARM) * math.sin(math.pi * s) ** 1.4


def inside(s, b):
    """The inside face's offset from the centre line at height b (negative: towards the seat),
    before the channels: the full thickness up to the seat, then leaning back to the roll."""
    lean = min(1.0, max(0.0, (b - SEAT0) / max(top(s) - SEAT0, 1e-6)))
    return OUT - T_BASE + rake(s) * lean


def channel(s):
    """How far the inside stands out at s: plump channels whose valleys are sewn (sharp)."""
    return BULGE * abs(math.sin(math.pi * CHANNELS * s)) ** 0.55


N_OUT, N_ARC, N_IN = 3, 7, 9
SECTION = [(0.0, 0.0)] * (N_OUT + N_ARC + N_IN)              # a template: `wall` draws every point


def section(s, j):
    """Point j of the shell's section at s, as (out from the centre line, height)."""
    hc, r = top(s), roll(s)
    if j < N_OUT:                                                           # the outside, foot to roll
        return OUT, B0 + (hc - B0) * j / (N_OUT - 1)
    if j < N_OUT + N_ARC:                                                   # the rolled top
        t = math.pi * (j - N_OUT + 1) / (N_ARC + 1)
        return OUT - r + r * math.cos(t), hc + r * math.sin(t)
    k = j - N_OUT - N_ARC                                                   # the inside, roll to foot
    b = hc - (hc - B0) * (k / (N_IN - 1)) ** 1.15
    env = jp.smooth(SEAT0 + 0.05, SEAT1 + 0.25, b) * (1.0 - jp.smooth(hc - 0.45, hc - 0.02, b))
    return inside(s, b) - channel(s) * env, b


def wall(n_line):
    """The shell: its section swept along the centre line, the inside pushed out into channels;
    each arm ends in a flat front panel, as tailored arms do."""
    pts, run = centre_line(n_line)
    return F.sweep(pts, SECTION, up=(0, 0, 1), ends="flat", shape=lambda i, _s, j, _a, _b: section(run[i], j))


RB = R - OUT - 0.05                  # the cushion's half width, and the radius of its back
SEAT_FRONT = YF + 0.04


def seat_plan(u, v):
    """The cushion's plan: square in front, round behind, fitting inside the shell with a gap."""
    if v < 0:
        return u * RB * math.sqrt(max(0.0, 1.0 - v * v / 2.0)), YC + v * RB * math.sqrt(max(0.0, 1.0 - u * u / 2.0))
    return u * RB, YC + v * (SEAT_FRONT - YC)


APRON_W, APRON_FRONT, APRON_D, BOW = 2.32, 1.27, 0.30, 0.04


def apron_plan(u, v):
    """The front under the seat: bowed a little forward in plan, its ends tucked into the arms."""
    return u * APRON_W / 2, APRON_FRONT - APRON_D / 2 + v * APRON_D / 2 + BOW * (1.0 - u * u)


def deck_outline(n=12):
    """The board closing the shell from below, inside its walls and behind the front: counter-clockwise."""
    r, front = R - OUT - 0.03, APRON_FRONT - APRON_D
    return [(r, front), (-r, front)] + [(r * math.cos(a), YC + r * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, n + 1)]


LEGS = [(sx * 1.40, 1.02) for sx in (-1, 1)] + [(sx * 1.07, -1.12) for sx in (-1, 1)]


def leg_axis(x, y):
    splay = math.radians(6.0)
    out = np.array([np.sign(x), 0.6 * np.sign(y + 0.15), 0.0])
    out /= np.linalg.norm(out)
    v = np.array([out[0] * math.sin(splay), out[1] * math.sin(splay), -math.cos(splay)])
    return v / np.linalg.norm(v)


def make():
    c = H.Asset(MOD)
    add = c.add
    cloth = c.t(VELVET, 0.34, 0.58, top=0.08)
    piping = c.t(WALNUT, 0.12, 0.30)                  # contrast piping: the tailored lines drawn in the legs' dark brown

    shell = wall(CHANNELS * PER + 1)
    # the channels' valleys are sewn: shade them as hard lines on the inside
    bm = shell.bm
    bm.verts.ensure_lookup_table()
    n = len(SECTION)
    seams = []
    for k in range(1, CHANNELS):                       # (the inside's points of the section, roll to foot)
        i = k * PER
        for j in range(N_OUT + N_ARC + 1, n - 2):
            e = bm.edges.get((bm.verts[i * n + j], bm.verts[i * n + j + 1]))
            if e is not None:
                seams.append(e)
    for face in bm.faces:                              # the arms' front panels: flat, their edges crisp under the welt
        if len(face.verts) == n:
            seams.extend(face.edges)
    shell.sharp(seams)
    c.soft("Shell", cloth, shell)

    # the welt along the top's outer edge, and round the foot
    pts, run = centre_line(61)
    T3, U3, S3 = F.frames(np.array(pts), False, (0, 0, 1))
    upper = [tuple(np.array(q) + S3[k] * (OUT - 0.004) + U3[k] * (top(s) + 0.025)) for k, (q, s) in enumerate(zip(pts, run))]
    foot = [tuple(np.array(q) + S3[k] * (OUT + 0.005) + U3[k] * (B0 + 0.03)) for k, q in enumerate(pts)]
    c.soft("WeltTop", piping, F.sweep(upper, F.circle(0.036, 5), up=(0, 0, 1), ends="round", end_steps=2))
    c.soft("WeltFoot", piping, F.sweep(foot, F.circle(0.034, 5), up=(0, 0, 1), ends="round", end_steps=2))
    for name, k, s in (("WeltArmL", 0, 0.0), ("WeltArmR", -1, 1.0)):         # piping round each arm's front panel
        outline = [section(s, j) for j in range(len(SECTION))]
        line = [tuple(np.array(pts[k]) + S3[k] * a + U3[k] * b) for a, b in outline]
        c.soft(name, piping, F.sweep(F.spline(line, closed=False, levels=1), F.circle(0.036, 5), ends="round", end_steps=2))

    # the seat: a boxed cushion, crowned and filled, its top seam welted
    seat, edges = F.pillow(2 * RB, SEAT_FRONT - (YC - RB), SEAT1 - SEAT0, plan=seat_plan, rounding=0.14, crown=0.11,
                           belly=0.035, seam=0.9, inner=(3, 3), at=(0.0, 0.0, SEAT0), levels=1)
    c.soft("Seat", c.t(VELVET, 0.42, 0.64, top=0.10), seat)
    c.soft("WeltSeat", piping, F.sweep(edges[1][::3], F.circle(0.034, 5), closed=True))         # the seam is already smooth
    # the front under the seat, between the arms, and a board that closes the shell from below
    apron, _ = F.pillow(APRON_W, APRON_D, SEAT0 - B0 + 0.008, plan=apron_plan, rounding=0.08, crown=0.0, belly=0.02,
                        seam=0.6, at=(0.0, 0.0, B0 + 0.012), levels=1)
    c.soft("Apron", c.t(VELVET, 0.28, 0.46), apron)
    add("Deck", c.t(WALNUT, 0.05, 0.10), kit.prism(UP, deck_outline(), B0 + 0.01, B0 + 0.05))

    # the legs: short, tapered, splayed; brass shoes
    for k, (x, y) in enumerate(LEGS):
        nrm = leg_axis(x, y)
        length = (B0 + 0.04) / -nrm[2]
        fr = Frame((x, y, B0 + 0.04), tuple(nrm), up=(0.0, 1.0, 0.0))
        add(f"Leg{k}", c.t(WALNUT, 0.30, 0.65), kit.lathe(fr, 0.0, 0.0, [(0.0, -0.001), (0.115, 0.0), (0.11, 0.05), (0.078, length - 0.14), (0.0, length - 0.139)], sides=12, soft=True))
        add(f"Shoe{k}", c.t(BRASS, 0.35, 0.85), kit.lathe(fr, 0.0, 0.0, [(0.0, length - 0.14), (0.085, length - 0.14), (0.085, length - 0.131), (0.073, length - 0.012), (0.064, length), (0.0, length + 0.001)], sides=12, soft=True))
    return c.done()


def paint(p, c):
    """Velvet over the soft parts (`jamnova_material.fabric`), its channels sewn with a fine
    crease; walnut drawn along each leg; then light that shifts hue, so the mustard turns to
    orange-brown in its valleys and never to olive, and the pile's sheen along every turn of
    the form (`sheen`): deep colour in the faces, light along the rolls, welts and edges."""
    soft = H.part(p, "Shell", "Seat", "Apron")
    M.fabric(p, soft, "velvet", seed=11)
    shell = H.part(p, "Shell")
    pts, run = centre_line(CHANNELS * PER + 1)
    T3, U3, S3 = F.frames(np.array(pts), False, (0, 0, 1))
    for k in range(1, CHANNELS):                                               # the sewn line between channels
        i = k * PER
        s = run[i]
        line = [tuple(np.array(pts[i]) + S3[i] * inside(s, b) + U3[i] * b) for b in np.linspace(SEAT1 - 0.1, top(s) - 0.05, 8)]
        M.crease(p, shell, line, width=0.035, depth=0.30, lip=0.10, ends=0.12, light=LIGHT)
    seat = H.part(p, "Seat")
    P = p.P[seat]
    for sx in (-1, 1):                                                         # where the sitter's weight pulls the cushion
        line = []
        for x, y in ((sx * 0.98, 1.26), (sx * 0.78, 1.04), (sx * 0.52, 0.86), (sx * 0.30, 0.78)):
            near = (np.abs(P[:, 0] - x) < 0.05) & (np.abs(P[:, 1] - y) < 0.05)
            line.append((x, y, float(P[near, 2].max()) if near.any() else SEAT1))
        M.crease(p, seat, line, width=0.08, depth=0.09, lip=0.08, ends=0.45, light=LIGHT)
    for k, (x, y) in enumerate(LEGS):
        M.carved(p, H.part(p, f"Leg{k}"), axis=tuple(leg_axis(x, y)), pitch=0.08, knots=0.0, seed=30 + k, lip=0.05,
                 contrast=0.35, breaks=0.6)
    H.jobs(p, c, "colour")
    p.occlude(0.80)
    M.ramp(p, p.mask, light=LIGHT, amount=0.22, sky=0.10, shift=0.045, warm=0.10, rich=0.28, pale=0.10)
    M.sheen(p, soft, amount=0.24, lo=0.7, hi=5.0, colour=(1.0, 0.93, 0.74), deep=0.25, light=LIGHT)
    jp.gloss(p, H.part(p, "Shoe*"), LIGHT, power=10.0, amount=0.5)
    M.sheen(p, H.part(p, "Welt*"), amount=0.14, lo=2.0, hi=20.0, colour=(1.0, 0.86, 0.66), light=LIGHT)   # the piping's round catches light
    p.edges(0.018, 0.08, mask=H.part(p, "Leg*", "Shoe*"))
