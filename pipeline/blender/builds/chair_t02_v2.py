"""Chair tier 2, second version (C87): the budget task chair, for the birch desk on a royal-blue frame.

New, cheap and sound: a fat royal-blue seat pad and a squarish back pad, each on a charcoal
plastic shell; one chunky bent spine; a short gas column in a fat bellows; a wide five-star base
on big single casters. One sunflower-yellow lever sticks out of its side, and a yellow tag is on
the back shell. What a player remembers: fat blue pads on a stout dark base with the yellow lever.

The sitter looks to +Y; the back is at -Y. The origin is on the floor under the middle of the seat.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, FX, UP, Frame, box, chamfer, jp, js, kit, lathe, prism, rect, soft, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "chairs", "chair-tier-02-v2", "CHAIR02v2", 4.7
BLUE, YELLOW, CHARCOAL, LIGHT = H.X[0], H.X[1], H.X[2], H.X[3]
SEAT_Y = 0.10
PAN, TOPZ = 1.46, 2.08                                          # under the seat's shell; the cushion's top edge
B0, B1 = 2.62, 4.50                                             # the back pad, bottom and top
ARM = 1.52                                                      # a caster's distance from the column
TAG = (0.0, 4.02, 0.92, 0.26)                                   # the yellow tag on the back shell: x, z, width, height
WEIGHTS = {"Cushion": 1.4, "Pad": 1.4, "Shell": 1.3, "Arms": 0.8, "Wheels": 0.6, "Hoods": 0.5, "Bellows": 0.8, "Mech": 0.4}
ATTACH = {"Seat": dict(at=(0.0, 0.10, 2.14), yaw=0.0, note="the sitter's hips; looks to +Y")}
INFO = dict(tier=2, name="Budget task chair", category="chair", desk="desk-tier-02-v4",
            notes="Fat royal-blue pads on charcoal shells, a five-star base on big casters; one yellow height lever.")
WITH = [dict(slug="desk-tier-02-v3", at=(0.25, 2.40, 0.0))]
VIEWS_WITH = [("at the desk, from behind", (-0.6, -1.0, 0.55)), ("from the side", (1.0, -0.25, 0.3)), ("from the front", (0.7, 1.0, 0.5))]
VIEWS = [("front left", (-0.75, 1.0, 0.45)), ("back right", (0.8, -1.0, 0.5)), ("side", (1.0, 0.05, 0.25)), ("back", (0.0, -1.0, 0.3)), ("above", (0.25, 0.6, 1.3)), ("low", (-0.9, -0.6, 0.12))]


def back_y(z):
    """Where the back pad's middle is at height z: it leans away from the sitter."""
    return -1.20 - 0.16 * (z - B0) / (B1 - B0)


def curved(hw, z0, z1, thick, bow, behind=0.0, nx=7, levels=1):
    """A pad bowed a little round the sitter, rounded at every edge by one smoothing."""
    rings = []
    for t, f, g in ((0.0, 0.74, 0.45), (0.06, 0.93, 0.88), (0.22, 1.0, 1.0), (0.78, 1.0, 1.0), (0.94, 0.93, 0.88), (1.0, 0.74, 0.45)):
        z = z0 + (z1 - z0) * t
        w, d = hw * f, thick * g
        xs = [-w + 2 * w * i / (nx - 1) for i in range(nx)]
        yc = lambda x: back_y(z) - behind + bow * (x / hw) ** 2                       # noqa: E731
        rings.append([(x, yc(x) - d / 2, z) for x in xs] + [(x, yc(x) + d / 2, z) for x in reversed(xs)])
    s = js.Surface.loft(rings, caps=True)
    import bmesh
    bmesh.ops.triangulate(s.bm, faces=[f for f in s.bm.faces if len(f.verts) > 4], quad_method="BEAUTY", ngon_method="BEAUTY")
    s.subdivide(levels)
    return s


def rounded(line, times=2):
    """A bent line with its corners cut: the spine is one moulded bar."""
    for _ in range(times):
        out = [line[0]]
        for (x0, y0), (x1, y1) in zip(line, line[1:]):
            out += [(x0 * 0.75 + x1 * 0.25, y0 * 0.75 + y1 * 0.25), (x0 * 0.25 + x1 * 0.75, y0 * 0.25 + y1 * 0.75)]
        line = out + [line[-1]]
    return line


def make():
    c = H.Asset(MOD)
    add = c.add
    char, char_d = c.t(CHARCOAL, 0.25, 0.72), c.t(CHARCOAL, 0.10, 0.50)
    blue, yellow = c.t(BLUE, 0.30, 0.88), c.t(YELLOW, 0.45, 0.95)
    light, rubber = c.t(LIGHT, 0.35, 0.90), c.t(H.RUBBER, 0.45, 1.0)

    # the base: five fat arms from a stout hub, each on one big caster
    add("Hub", char_d, lathe(UP, 0, 0, [(0.40, 0.40), (0.52, 0.47), (0.52, 0.72), (0.44, 0.80), (0.0, 0.80)], sides=10))
    for k in range(5):
        a = math.radians(90 + 72 * k)
        n = (math.cos(a), math.sin(a), 0.0)
        fr = Frame((0, 0, 0), n, up=(0, 0, 1))
        add("Arms", char, chamfer(kit.loft(fr, [(rect(0, 0.60, 0.56, 0.36), 0.25), (rect(0, 0.58, 0.48, 0.25), 0.95), (rect(0, 0.565, 0.42, 0.21), ARM + 0.13)]), width=0.045))
        add("Hoods", char_d, chamfer(prism(fr, rect(0, 0.44, 0.50, 0.21), ARM - 0.22, ARM + 0.21), width=0.04))
        axle = Frame((n[0] * ARM, n[1] * ARM, 0.26), (-n[1], n[0], 0.0))
        add("Wheels", rubber, lathe(axle, 0, 0, [(0.0, -0.18), (0.19, -0.18), (0.26, -0.11), (0.26, 0.11), (0.19, 0.18), (0.0, 0.18)], sides=10))
        add("Caps", light, lathe(axle, 0, 0, [(0.0, -0.20), (0.115, -0.20), (0.115, 0.20), (0.0, 0.20)], sides=8))

    # the gas lift, short, in a fat bellows
    folds, z0, z1 = 3, 0.79, 1.30
    prof = [(0.27, z0 - 0.02)]
    for i in range(folds):
        a, b = z0 + (z1 - z0) * i / folds, z0 + (z1 - z0) * (i + 1) / folds
        prof += [(0.42, a + (b - a) * 0.5), (0.27, b)]
    add("Bellows", char_d, lathe(UP, 0, 0, prof + [(0.0, z1)], sides=10))
    add("Collar", light, lathe(UP, 0, 0, [(0.29, z1 - 0.03), (0.29, z1 + 0.07), (0.0, z1 + 0.07)], sides=10))

    # the mechanism under the seat, and the one yellow lever (on the side away from a desk's drawers)
    add("Mech", char_d, box(-0.56, 0.56, -0.66, 0.60, 1.33, 1.50, e=0.05))
    add("Lever", yellow, v1.rod((-0.45, 0.20, 1.415), (-1.66, 0.32, 1.385), 0.07, sides=8))
    add("Paddle", yellow, chamfer(prism(UP, kit.rrect(-1.84, 0.335, 0.56, 0.44, 0.14, 2), 1.315, 1.455), width=0.03))

    # the seat: a plastic shell and the fat cushion in it
    add("SeatShell", char, chamfer(prism(UP, kit.rrect(0, SEAT_Y, 2.78, 2.66, 0.60, 3), PAN, PAN + 0.20), width=0.06))
    c.soft("Cushion", blue, soft.cushion(UP, kit.rrect(0, SEAT_Y, 2.68, 2.56, 0.56, 3), PAN + 0.13, TOPZ, back=0.10, front=0.16, bulge=0.06, n=24, levels=1, convex=True))

    # the spine: one chunky bar from the mechanism, round behind the seat and up the back
    line = rounded([(-0.45, 1.44), (-1.30, 1.44), (-1.78, 1.72), (-1.78, 2.70), (-1.66, 3.42)], times=1)
    add("Spine", char_d, chamfer(prism(FX, H.band(line, 0.24), -0.30, 0.30), width=0.05))
    yp = -back_y(3.30)
    add("Spine", char_d, chamfer(prism(FA, kit.rrect(0.0, 3.30, 0.92, 0.56, 0.12, 2), yp + 0.30, yp + 0.44), width=0.035))     # its plate on the shell

    # the back: a plastic shell, and the pad that stands proud of it all round
    c.soft("Shell", char, curved(1.10, B0 + 0.13, B1 - 0.13, 0.20, 0.10, behind=0.25, levels=1))
    c.soft("Pad", blue, curved(1.24, B0, B1, 0.44, 0.12, levels=1))
    return c.done()


def paint(p, c):
    fabric = H.part(p, "Cushion", "Pad")
    plastic = H.part(p, "SeatShell", "Shell", "Arms", "Hub", "Spine", "Hoods", "Mech", "Bellows")
    seat, pad, shell = H.part(p, "Cushion"), H.part(p, "Pad"), H.part(p, "Shell")
    x, z = p.P[..., 0], p.P[..., 2]

    # what things are made of
    soft.weave(p, fabric, seed=7)
    p.vary(fabric, 0.015, 0.9, seed=5)
    p.tint(fabric & p.facing((0, 0, -1), 0.3), (0.55, 0.60, 0.85), 0.45)                              # the underside, a tone darker
    jp.seam(p, seat & ~p.facing((0, 0, 1), 0.75), z, PAN + 0.36, width=0.016, depth=0.38)            # the seam round the cushion's side
    jp.seam(p, pad & p.facing((0, -1, 0), 0.0) & (np.abs(x) > 1.0), np.abs(x), 1.10, width=0.014, depth=0.30)
    p.vary(plastic, 0.02, 0.9, seed=3)

    # the yellow tag on the back shell: a rounded label, with a darker line round it
    tx, tz, tw, th = TAG
    dx, dz = np.abs(x - tx) - (tw / 2 - th / 2), np.abs(z - tz)
    d = np.where(dx > 0, np.hypot(np.maximum(dx, 0), dz), dz) - th / 2
    back = shell & p.facing((0, -1, 0), 0.5)
    p.fill(back & (d < 0.022), (0.05, 0.055, 0.075))
    p.fill(back & (d < 0.0), (1.0, 0.76, 0.12))
    p.fill(back & (d < -0.045) & (d > -0.07), (0.86, 0.56, 0.04))
    H.jobs(p, c, "colour")

    # light and shadow; charcoal has no tone of its own, so its light is painted a little stronger
    H.shade(p, occlusion=0.75, light=0.22, edge=0.05)
    p.edges(0.02, 0.06, mask=plastic)
