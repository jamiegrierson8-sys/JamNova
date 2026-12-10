"""Chair tier 1, second candidate (C87): the broken garden chair.

A one-piece moulded plastic patio chair in tomato red, chunky and squat, at the end of its life.
One front leg has snapped off and a broom is taped to the stump, bristles on the floor, as the new
leg (the thing a player remembers). The middle slat of the back is gone, bridged by a cross of
silver tape; one arm has snapped from its post and hangs. An old striped sofa cushion, too big and
askew, is held on with a bungee cord.

The sitter looks to +Y; the back is at -Y. The origin is on the floor under the middle of the seat.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import UP, FA, FX, Frame, box, chamfer, jp, kit, prism, rect, ring, soft, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "chairs", "chair-tier-01-v2", "CHAIR01v2", 4.6
RED, TAPE, MUSTARD, TEAL = H.X[0], H.X[1], H.X[2], H.X[3]
S0, S1 = 1.50, 1.78                                             # the seat shell: underside, top
SW, SY0, SY1 = 1.60, -1.40, 1.36                                # its half width, back and front edges
LEAN = math.radians(13)
YAW = math.radians(8)                                           # the cushion sits askew
CY = 0.30                                                       # the cushion's middle
WEIGHTS = {"Cushion": 1.6, "Back": 1.2, "Tape": 1.2, "Broom": 1.1, "Legs": 0.8}
ATTACH = {"Seat": dict(at=(0.0, 0.05, 2.10), yaw=0.0, note="the sitter's hips; looks to +Y")}
INFO = dict(tier=1, name="Broken garden chair", category="chair", desk="desk-tier-01-v3",
            notes="Red plastic patio chair: a broom taped on for a leg, a taped back, a hanging arm, a strapped-on sofa cushion.")
WITH = [dict(slug="desk-tier-01-v3", at=(0.0, 2.75, 0.0))]
VIEWS_WITH = [("at the desk, from behind", (-0.6, -1.0, 0.55)), ("from the side", (1.0, -0.25, 0.3)), ("from the front", (0.7, 1.0, 0.5))]
VIEWS = [("front right", (0.8, 1.0, 0.45)), ("back left", (-0.8, -1.0, 0.5)), ("side", (1.0, 0.05, 0.25)), ("front left", (-0.9, 1.0, 0.4)), ("above", (0.25, 0.6, 1.3)), ("far", (1.0, 1.0, 0.5))]
BACK = Frame((0.0, -1.22, S0 + 0.02), (0.0, math.cos(LEAN), math.sin(LEAN)), up=(0.0, -math.sin(LEAN), math.cos(LEAN)))


def turned(o, cx, cy, a):
    return [(cx + (x - cx) * math.cos(a) - (y - cy) * math.sin(a), cy + (x - cx) * math.sin(a) + (y - cy) * math.cos(a)) for x, y in o]


def strip(a, b, w):
    """A straight strip of width w from a to b, as an outline."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy)
    px, py = -dy / n * w / 2, dx / n * w / 2
    return [(a[0] - px, a[1] - py), (b[0] - px, b[1] - py), (b[0] + px, b[1] + py), (a[0] + px, a[1] + py)]


def make():
    c = H.Asset(MOD)
    add = c.add
    red, red_d, red_l = c.t(RED, 0.34, 0.92), c.t(RED, 0.16, 0.66), c.t(RED, 0.48, 1.0)
    tape, pine = c.t(TAPE, 0.45, 0.95), c.t(H.PINE, 0.30, 0.85)

    # the seat shell
    add("Seat", red, chamfer(prism(UP, kit.rrect(0, (SY0 + SY1) / 2, 2 * SW, SY1 - SY0, 0.42, 3), S0, S1), width=0.06))

    # three good legs: fat, tapered, splayed
    def leg(sx, sy):
        x, y = sx * 1.22, (1.0 if sy > 0 else -1.04)
        return chamfer(kit.loft(UP, [(rect(x + sx * 0.36, y + sy * 0.34, 0.36, 0.36), 0.0), (rect(x, y, 0.60, 0.60), S0 + 0.02)]), width=0.035)
    add("Legs", red_d, leg(-1, 1), leg(-1, -1), leg(1, -1))
    # the fourth snapped: a stump with a torn end (drawn in the front plane, x across, z up)
    stump = [(0.94, S0 + 0.02), (0.99, 1.10), (1.10, 0.94), (1.20, 1.08), (1.31, 0.86), (1.42, 1.05), (1.53, 0.98), (1.52, S0 + 0.02)]
    add("Legs", red_d, chamfer(prism(FA, stump[::-1], -1.28, -0.72), width=0.03))

    # a broom taped to the stump stands in for it: handle, head, bristles on the floor
    top, foot = (1.26, 1.44, S0 - 0.03), (1.62, 1.66, 0.66)
    add("Broom", pine, v1.rod(top, foot, 0.14, sides=8))
    add("BroomHead", c.t(TEAL, 0.25, 0.8), chamfer(box(1.02, 2.18, 1.44, 1.90, 0.56, 0.82, e=0.0), width=0.04))
    add("Bristles", c.t(MUSTARD, 0.2, 0.9), kit.loft(UP, [(rect(1.60, 1.67, 1.18, 0.70), 0.0), (rect(1.60, 1.67, 1.12, 0.62), 0.14), (rect(1.60, 1.67, 1.02, 0.34), 0.57)]))
    # fat wraps of tape round stump and handle together
    add("Tape", tape, box(0.90, 1.57, 0.68, 1.62, 1.20, 1.46, c=0.10, e=0.0))
    add("Tape", tape, box(0.925, 1.545, 0.705, 1.595, 1.07, 1.29, c=0.10, e=0.0))

    # the back: one moulded frame with a fan of slats; the middle one is gone
    n = 36
    outer = [(-1.36, 0.0), (1.36, 0.0), (1.74, 2.35), (1.66, 2.72)] + [(1.5 - 3.0 * i / 8, 2.86 + 0.16 * (1 - (1 - 2 * i / 8) ** 2)) for i in range(9)] + [(-1.66, 2.72), (-1.74, 2.35)]
    inner = [(-0.92, 0.72), (0.92, 0.72), (1.24, 2.20), (1.05, 2.40), (-1.05, 2.40), (-1.24, 2.20)]
    add("Back", red, chamfer(ring(BACK, H.by_angle(outer, n, centre=(0, 1.5)), H.by_angle(inner, n, centre=(0, 1.5)), -0.14, 0.14), width=0.05))
    for sx in (-1, 1):
        add("Slats", red_l, prism(BACK, strip((sx * 0.50, 0.66), (sx * 0.74, 2.46), 0.30), -0.08, 0.08))
    add("Slats", red_l, prism(BACK, [(-0.16, 0.66), (0.16, 0.66), (0.17, 1.06), (0.08, 0.92), (0.0, 1.14), (-0.09, 0.95), (-0.17, 1.02)], -0.08, 0.08),
        prism(BACK, [(0.19, 2.46), (-0.19, 2.46), (-0.19, 2.16), (-0.08, 2.24), (0.02, 2.08), (0.10, 2.22), (0.19, 2.14)], -0.08, 0.08))
    # a cross of tape over the hole, wrapped right round the slats either side
    add("Tape", tape, prism(BACK, strip((-0.86, 1.02), (0.92, 2.02), 0.34), -0.095, 0.095))
    add("Tape", tape, prism(BACK, strip((0.84, 1.00), (-0.90, 2.06), 0.34), -0.11, 0.11))

    # the arms. +x is whole: rest and front post in one moulding
    arm = [(-1.62, 2.46), (0.72, 2.46), (0.84, S1 - 0.10), (1.28, S1 - 0.10), (1.32, 2.58), (1.14, 2.82), (-1.70, 2.82)]
    add("Arms", red, chamfer(prism(FX, arm, 1.24, 1.66), width=0.05))
    # -x has snapped from its post and hangs from the back
    post = [(0.84, S1 - 0.10), (1.28, S1 - 0.10), (1.31, 2.18), (1.20, 2.04), (1.10, 2.30), (0.98, 2.08), (0.87, 2.22)]
    add("Arms", red, chamfer(prism(FX, post, -1.66, -1.24), width=0.04))
    a, py, pz = math.radians(-38), -1.52, 2.62
    hang = [(-0.20, -0.18), (1.95, -0.18), (2.08, -0.02), (1.90, 0.02), (2.02, 0.18), (-0.20, 0.18)]
    hang = [(py + x * math.cos(a) - z * math.sin(a), pz + x * math.sin(a) + z * math.cos(a)) for x, z in hang]
    add("Arms", red, chamfer(prism(FX, hang, -1.68, -1.26), width=0.04))

    # the cushion: off an old sofa, too big, askew, hanging over the front
    pad = turned(kit.rrect(0, CY, 2.56, 2.70, 0.34, 4), 0, CY, YAW)
    c.soft("Cushion", c.t(MUSTARD, 0.45, 0.95), soft.cushion(UP, pad, S1 - 0.01, S1 + 0.30, back=0.10, front=0.14, bulge=0.05, n=32, levels=1, convex=True))
    # the bungee that holds it on
    line = [(-1.66, 0.30, S0 - 0.04), (-1.32, 0.30, 2.04), (-0.70, 0.30, 2.165), (0.70, 0.30, 2.165), (1.36, 0.30, 2.04), (1.66, 0.30, S0 - 0.04)]
    for p0, p1 in zip(line, line[1:]):
        add("Bungee", c.t(H.DARK, 0.3, 0.8), v1.rod(p0, p1, 0.07, sides=6))
    return c.done()


def paint(p, c):
    plastic = H.part(p, "Seat", "Legs", "Back", "Slats", "Arms")
    p.vary(plastic, amount=0.05, cell=0.9, seed=4)
    p.gradient(plastic, 2, 0.0, HEIGHT, dark=0.88, bright=1.04)            # sun-faded towards the top
    back = H.part(p, "Back") & p.facing(tuple(BACK.n), 0.8)
    p.sheen(back, (0.5, 0.0, 1.0), 3.6, 0.5, amount=0.14)

    cushion = H.part(p, "Cushion")
    if cushion.any():                                                     # broad sofa stripes, running front to back
        P = p.P[cushion]
        u = (P[:, 0]) * math.cos(YAW) + (P[:, 1] - CY) * math.sin(YAW)
        k = np.floor(u / 0.32 + 0.5).astype(int) % 4
        mustard, teal, cream = np.array([0.96, 0.72, 0.16]), np.array([0.10, 0.62, 0.60]), np.array([0.98, 0.93, 0.80])
        col = np.where((k == 0)[:, None], teal, np.where((k == 2)[:, None], cream if False else mustard, mustard))
        fine = np.abs(u / 0.32 + 0.5 - np.floor(u / 0.32 + 0.5) - 0.5) < 0.09
        col = np.where(((k == 2) & fine)[:, None], cream, col)
        thread = 0.95 + 0.08 * jp.noise(P * np.array([6.0, 1.0, 1.0]), 0.02, 3)
        p.colour[cushion] = np.clip(col * thread[:, None], 0, 1)

    tape = H.part(p, "Tape")
    jp.brushed(p, tape, axis=0, amount=0.07, seed=9)
    leg_tape = tape & (p.P[..., 2] < 1.45)
    jp.seam(p, leg_tape, p.P[..., 2], 1.285, width=0.012, depth=0.6)
    H.wood(p, H.part(p, "Broom"), axis=2, seed=5, lines=3.5)
    br = H.part(p, "Bristles")
    if br.any():
        P = p.P[br]
        s = jp.noise(P * np.array([1.0, 1.0, 0.08]), 0.045, 6)
        p.colour[br] = np.clip(p.colour[br] * (0.74 + 0.42 * s)[:, None], 0, 1)
    bg = H.part(p, "Bungee")
    if bg.any():                                                          # a yellow fleck twisting along the cord
        P = p.P[bg]
        t = np.floor((np.abs(P[:, 0]) * 1.0 + P[:, 2]) / 0.11) % 2 == 0
        p.colour[bg] = np.where(t[:, None], np.array([0.98, 0.80, 0.14]), np.array([0.13, 0.14, 0.18]))
    H.jobs(p, c, "colour")
    H.shade(p, occlusion=0.72, light=0.28, edge=0.05)
