"""Camera stand tier 7 (C77): the surveillance mast for the security camera.

The security camera came off a car park wall, so its stand is the car park's too, brought indoors:
a galvanised steel pole set in a tyre full of concrete, a bracket arm with a brace ending in the
round plate the camera's own foot bolts to, a grey junction box under a rain lid with a conduit
clipped down the pole, a yellow warning plate with a watching eye, a ring of anti-climb spikes
nobody will ever need in a living room, a coil of spare cable on a hook, a red light on top.

What matters, in order: the tyre, the pole and the arm (the silhouette: a street mast in a room),
the yellow eye plate (the colour, and the joke), the box, conduit and cable (the over-engineering).

The camera looks along +X and stands on the round plate; its bottom centre is ATTACH["Camera"]
(the camera's foot is 0.093 behind the middle of its box, so the plate is too). The pole stops
below the camera's rear screen. The stand does not include the camera.
"""
import math
import sys

import numpy as np

import pc_v3_parts as PP
import props_v1 as H
from props_v1 import FA, FX, UP, Frame, box, chamfer, jp, kit, lathe, prism, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "stands", "camera-stand-07-v1", "STAND07", 4.5
CONCRETE, YELLOW, BOXGREY, RED, TEAL, GALV, TYRE = (H.X[i] for i in range(7))
PX, PR = -0.25, 0.13                                             # the pole: where, and its radius
AZ = 4.30                                                        # the top of the mounting plate
PLX = 0.47                                                       # the plate's middle
SLAB = 0.59                                                      # the concrete's top, about
SIGN = (1.80, 1.00, 0.86)                                        # the warning plate: middle height, width, height
SX = PX + 0.155                                                  # its face
BOX = (2.55, 3.30, 0.34)                                         # the junction box: bottom, top, half width
NEON = {"A": (255, 48, 36)}
ATTACH = {"Camera": dict(at=(PLX + 0.093, 0.0, AZ), yaw=0.0, note="the camera's bottom centre; it looks along +X; its round foot sits on the plate")}
WITH = [dict(slug="camera-tier-07-v10", attach="Camera")]
WEIGHTS = {"Sign": 2.4, "Box": 1.2, "BoxDoor": 1.5, "Tyre": 0.9, "Concrete": 0.8, "Pole": 0.9, "Coil": 0.6, "Spikes": 0.6, "Anchors": 0.6}
INFO = dict(tier=7, name="Surveillance mast", category="camera stand", camera="camera-tier-07-v10",
            notes="A pole in a concrete-filled tyre; the camera's foot sits on the round plate at the end of the arm. STAND07_NeonGlowA is the red light.")
VIEWS = [("front right", (1.0, -0.8, 0.45)), ("back left", (-0.9, 0.9, 0.5)), ("side", (0.1, -1.0, 0.25)), ("above", (0.6, -0.5, 1.2))]
VIEWS_WITH = VIEWS


def coil(x0, top, r, turns, pitch, n=18):
    """Cable wound in loops that hang from `top`: one helix along -X, so no loop lies on another."""
    out = []
    for k in range(int(n * turns) + 1):
        t = k / n
        a = math.radians(78 + 360 * t)
        rr = r + 0.022 * math.sin(2.3 * t + 0.6)
        out.append((x0 - pitch * t, rr * math.cos(a) + 0.015 * math.sin(4.1 * t), top - rr + rr * math.sin(a)))
    return out


def make():
    c = H.Asset(MOD)
    add = c.add
    galv, galv_d, galv_l = c.t(GALV, 0.36, 0.76), c.t(GALV, 0.22, 0.60), c.t(GALV, 0.50, 0.88)
    black = c.t(H.BLACK, 0.45, 0.90)
    grey = c.t(BOXGREY, 0.45, 0.92)
    teal = c.t(TEAL, 0.45, 0.90)

    # the ballast: a tyre lying flat, filled with concrete
    tyre = [(0.74, 0.08), (0.90, 0.0), (1.12, 0.0), (1.27, 0.07), (1.33, 0.20), (1.33, 0.42), (1.27, 0.55), (1.12, 0.62), (0.90, 0.62), (0.74, 0.54)]
    add("Tyre", kit.tone(TYRE, 0.0, 0.62, 0.30, 0.85, 0.10), lathe(UP, 0, 0, tyre, sides=28, soft=True))
    add("Concrete", kit.tone(CONCRETE, 0.3, 0.62, 0.45, 0.90, 0.10), lathe(UP, 0, 0, [(0.80, 0.30), (0.80, 0.548), (0.72, 0.578), (0.35, SLAB + 0.004), (0.0, SLAB + 0.008)], sides=24))

    # the pole on its base plate: four anchor bolts, a socket, four gussets
    add("Plate", galv_d, chamfer(box(PX - 0.31, PX + 0.31, -0.31, 0.31, SLAB - 0.02, SLAB + 0.065, c=0.07, e=0.0), width=0.015))
    for sx in (-1, 1):
        for sy in (-1, 1):
            add("Anchors", galv_l, lathe(UP, PX + sx * 0.215, sy * 0.215, [(0.058, SLAB + 0.055), (0.058, SLAB + 0.11), (0.028, SLAB + 0.11), (0.028, SLAB + 0.17), (0.0, SLAB + 0.17)], sides=6))
    add("Pole", galv, lathe(UP, PX, 0, [(PR, SLAB + 0.03), (PR, AZ - 0.07), (PR + 0.035, AZ - 0.07), (PR + 0.035, AZ - 0.02), (PR - 0.03, AZ + 0.01), (0.0, AZ + 0.01)], sides=14))
    add("Socket", galv_d, lathe(UP, PX, 0, [(PR + 0.07, SLAB + 0.05), (PR + 0.07, SLAB + 0.27), (PR + 0.025, SLAB + 0.31), (PR - 0.02, SLAB + 0.31)], sides=14))
    fin = [(-0.40, SLAB + 0.05), (0.40, SLAB + 0.05), (0.40, SLAB + 0.10), (PR + 0.01, SLAB + 0.50), (-PR - 0.01, SLAB + 0.50), (-0.40, SLAB + 0.10)]
    add("Gussets", galv, prism(Frame((PX, 0.0, 0.0), (0.7071, 0.7071, 0.0)), fin, -0.022, 0.022))
    add("Gussets", galv, prism(Frame((PX, 0.0, 0.0), (0.7071, -0.7071, 0.0)), [(u, v - 0.012) for u, v in fin], -0.022, 0.022))

    # the warning plate, clamped to the pole with two bands
    zc, w, h = SIGN
    add("Sign", c.t(YELLOW, 0.50, 0.95), chamfer(prism(FX, kit.rrect(0, zc, w, h, 0.07, 3), SX - 0.04, SX), width=0.008))
    for z in (zc - 0.26, zc + 0.26):
        add("Bands", galv_d, lathe(UP, PX, 0, [(PR + 0.028, z - 0.04), (PR + 0.028, z + 0.04)], sides=14))
        for sy in (-1, 1):
            add("Rivets", galv_l, H.bolt(FX, sy * 0.40, z, SX, r=0.032, sides=8))

    # the junction box under its rain lid: a door with a seam, two hinges, a teal quarter-turn latch
    z0, z1, hw = BOX
    bx0, bx1 = PX + 0.09, PX + 0.44
    body = c.body("Box", chamfer(box(bx0, bx1, -hw, hw, z0, z1, e=0.0), width=0.025), grey)
    body.seat("BoxDoor", FX, bx1, H.cutrect(0, (z0 + z1) / 2, 2 * hw - 0.12, z1 - z0 - 0.13, 0.04), c.t(BOXGREY, 0.55, 1.0), depth=0.03, proud=0.018)
    add("Lid", galv_d, chamfer(prism(FA, [(bx0 - 0.03, z1 - 0.01), (bx1 + 0.07, z1 - 0.01), (bx1 + 0.07, z1 + 0.03), (bx0 - 0.03, z1 + 0.12)], -hw - 0.05, hw + 0.05), width=0.012))
    add("Latch", teal, lathe(FX, hw - 0.14, (z0 + z1) / 2, [(0.055, bx1 + 0.012), (0.055, bx1 + 0.045), (0.035, bx1 + 0.06), (0.0, bx1 + 0.06)], sides=10))
    add("Latch", c.t(TEAL, 0.25, 0.60), box(bx1 + 0.055, bx1 + 0.075, hw - 0.155, hw - 0.125, (z0 + z1) / 2 - 0.045, (z0 + z1) / 2 + 0.045, e=0.0))
    for z in (z0 + 0.16, z1 - 0.16):
        add("Hinges", galv_d, v1.rod((bx1 + 0.012, -hw + 0.035, z - 0.07), (bx1 + 0.012, -hw + 0.035, z + 0.07), 0.028, sides=6))
    add("Gland", black, lathe(FA, PX + 0.27, z0 + 0.50, [(0.062, hw - 0.01), (0.062, hw + 0.05), (0.045, hw + 0.08), (0.0, hw + 0.08)], sides=8))
    add("Gland", galv_d, lathe(UP, PX + 0.27, 0.19, [(0.062, z0 - 0.07), (0.062, z0 + 0.01)], sides=8))

    # the conduit: out of the box's floor, back to the pole, down its side under three saddles, into the plate
    PP.tube(c, "Conduit", galv_l, [(PX + 0.27, 0.19, z0 - 0.02), (PX + 0.27, 0.19, z0 - 0.16), (PX + 0.02, PR + 0.05, z0 - 0.30), (PX + 0.02, PR + 0.05, SLAB + 0.04)], 0.042, radius=0.12, sides=8)
    for z in (0.98, 1.34, 1.80):
        add("Saddles", galv_d, chamfer(box(PX - 0.06, PX + 0.10, PR - 0.02, PR + 0.105, z - 0.035, z + 0.035, e=0.0), width=0.012))
    add("Saddles", galv_d, lathe(UP, PX + 0.02, PR + 0.05, [(0.066, SLAB + 0.055), (0.066, SLAB + 0.115)], sides=8))

    # anti-climb spikes: a collar, seven spikes (none where the brace is)
    add("Collar", galv_d, lathe(UP, PX, 0, [(PR + 0.035, 3.50), (PR + 0.06, 3.53), (PR + 0.06, 3.65), (PR + 0.035, 3.68)], sides=14))
    for k in range(1, 8):
        a = math.radians(45 * k)
        d = (math.cos(a), math.sin(a), -0.22)
        n = math.sqrt(sum(v * v for v in d))
        fr = Frame((PX + (PR + 0.03) * math.cos(a), (PR + 0.03) * math.sin(a), 3.60), tuple(v / n for v in d))
        add("Spikes", galv_l, lathe(fr, 0, 0, [(0.040, 0.0), (0.030, 0.10), (0.0, 0.34)], sides=5))

    # the bracket: a clamp block on the pole, a box arm, a brace, the round plate with a web under it
    add("Clamp", galv_d, chamfer(box(PX - 0.20, PX + 0.20, -0.20, 0.20, AZ - 0.33, AZ - 0.09, c=0.05, e=0.0), width=0.015))
    for sy in (-1, 1):
        for z in (AZ - 0.27, AZ - 0.15):
            add("Rivets", galv_l, v1.rod((PX - 0.10, sy * 0.19, z), (PX - 0.10, sy * 0.226, z), 0.036, sides=6))
    add("Arm", galv, chamfer(box(PX + 0.10, PLX + 0.20, -0.085, 0.085, AZ - 0.285, AZ - 0.115, e=0.0), width=0.015))
    add("Brace", galv, chamfer(prism(FA, [(PX + 0.08, 3.44), (PLX + 0.12, AZ - 0.27), (PLX - 0.08, AZ - 0.27), (PX + 0.08, 3.66)], -0.036, 0.036), width=0.01))
    add("Mount", kit.flat(GALV, 0.56), lathe(UP, PLX, 0, [(0.0, AZ - 0.128), (0.36, AZ - 0.128), (0.50, AZ - 0.085), (0.50, AZ - 0.02), (0.475, AZ), (0.0, AZ)], sides=24))
    for k in range(6):                                                   # the heads of the bolts that come up through the plate, round its rim
        a = math.radians(30 + 60 * k)
        add("Rivets", galv_d, v1.rod((PLX + 0.41 * math.cos(a), 0.41 * math.sin(a), AZ - 0.095), (PLX + 0.41 * math.cos(a), 0.41 * math.sin(a), AZ - 0.152), 0.036, sides=6))

    # the red light on the pole's cap
    add("Cap", black, lathe(UP, PX, 0, [(0.105, AZ - 0.005), (0.105, AZ + 0.05), (0.0, AZ + 0.05)], sides=12))
    add("NeonA_Beacon", kit.flat(RED, 0.9), lathe(UP, PX, 0, [(0.078, AZ + 0.04), (0.078, AZ + 0.12), (0.05, AZ + 0.175), (0.0, AZ + 0.19)], sides=10))

    # the feed: a black cable out of the box's side, drooping, up and along to the plate
    PP.tube(c, "Cable", black, [(PX + 0.27, -hw - 0.05, z0 + 0.50), (PX + 0.27, -hw - 0.26, z0 + 0.50), (PX + 0.30, -hw - 0.26, z0 + 0.12), (PX + 0.42, -0.50, 3.70), (PLX - 0.16, -0.20, AZ - 0.34), (PLX - 0.02, -0.02, AZ - 0.34), (PLX - 0.02, -0.02, AZ - 0.11)],
            0.034, radius=0.16, sides=6)

    # spare cable: three loops on a hook behind the pole, held with a teal tie
    hz = 2.40
    add("Hook", galv_d, v1.rod((PX - 0.10, 0.0, hz), (PX - 0.50, 0.0, hz), 0.032, sides=6), v1.rod((PX - 0.50, 0.0, hz - 0.02), (PX - 0.50, 0.0, hz + 0.14), 0.032, sides=6))
    add("Coil", black, H.common.soft(kit.pipe(coil(PX - 0.19, hz + 0.045, 0.42, 3.12, 0.082), 0.036, sides=6)))
    add("Tie", teal, chamfer(box(PX - 0.475, PX - 0.165, -0.04, 0.04, hz + 0.045 - 0.905, hz + 0.045 - 0.785, e=0.0), width=0.012))
    return c.done()


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    r, ang = np.hypot(x, y), np.arctan2(y, x)
    steel = H.part(p, "Pole", "Plate", "Socket", "Gussets", "Bands", "Lid", "Saddles", "Collar", "Spikes", "Clamp", "Arm", "Brace", "Mount", "Conduit", "Hook", "Anchors", "Rivets", "Hinges")

    # galvanised steel: broad pale spangle, a little cooler in its darker patches
    p.vary(steel, 0.085, 0.13, seed=5, warm=-0.05)
    p.vary(steel, 0.04, 0.035, seed=9)
    jp.brushed(p, H.part(p, "Pole", "Conduit"), axis=2, amount=0.05)

    # the tyre: ribs on its wall, a tread of chevrons round it, dust where it meets the floor
    tyre = H.part(p, "Tyre")
    if tyre.any():
        P = p.P[tyre]
        rr, aa, zz = np.hypot(P[:, 0], P[:, 1]), np.arctan2(P[:, 1], P[:, 0]), P[:, 2]
        col = p.colour[tyre]
        tread = rr > 1.255
        u = aa * 34 / (2 * np.pi) + 0.9 * np.abs(zz - 0.31) / 0.22                      # chevrons: grooves that lean both ways from the middle
        groove = tread & ((u % 1.0) < 0.30)
        groove |= tread & (np.abs(np.abs(zz - 0.31) - 0.105) < 0.016)                 # two grooves all the way round
        col[groove] *= 0.42
        wall = (~tread) & (zz > 0.40)
        rib = wall & ((np.abs(rr - 1.20) < 0.012) | (np.abs(rr - 0.99) < 0.012))
        col[rib] = np.clip(col[rib] * 1.55 + 0.02, 0, 1)
        dash = wall & (np.abs(rr - 1.095) < 0.040) & (((aa * 22 / (2 * np.pi)) % 1.0) < 0.55)   # a ring of moulded blocks where a maker's name would be
        col[dash] = np.clip(col[dash] * 1.35 + 0.015, 0, 1)
        dust = np.clip(1 - zz / 0.16, 0, 1)[:, None] * 0.22
        col = col * (1 - dust) + np.array([0.52, 0.50, 0.47]) * dust
        p.colour[tyre] = col
    # the concrete: trowelled, speckled, a few pale stones, darker round the pole
    con = H.part(p, "Concrete")
    if con.any():
        P = p.P[con]
        col = p.colour[con] * (0.95 + 0.12 * (jp.noise(P, 0.22, 3) - 0.5))[:, None]
        rr = np.hypot(P[:, 0], P[:, 1])
        swirl = 0.5 + 0.5 * np.sin(rr * 46 + 2.2 * np.arctan2(P[:, 1], P[:, 0]) + 3.0 * jp.noise(P, 0.3, 8))
        col *= (0.965 + 0.05 * swirl)[:, None]
        speck = jp.noise(P, 0.028, 12)
        col = np.where((speck > 0.83)[:, None], col * 0.6 + np.array([0.86, 0.84, 0.80]) * 0.4, col)
        col = np.where((speck < 0.12)[:, None], col * 0.82, col)
        near = np.clip(1 - (np.hypot(P[:, 0] - PX, P[:, 1]) - 0.30) / 0.22, 0, 1)[:, None] * 0.16
        p.colour[con] = np.clip(col * (1 - near), 0, 1)

    # the warning plate: a black line round it, a watching eye, a band of stripes; plain steel behind
    sign = H.part(p, "Sign")
    if sign.any():
        zc, w, h = SIGN
        front = sign & p.facing((1, 0, 0), 0.7)
        back = sign & ~p.facing((1, 0, 0), 0.2)
        p.fill(back, (0.55, 0.58, 0.62))
        P = p.P[front]
        u, v = P[:, 1], P[:, 2] - zc
        ink = np.zeros(len(P), dtype=bool)
        ex, ey = np.abs(u) - (w / 2 - 0.045), np.abs(v) - (h / 2 - 0.045)                # the border
        ink |= (np.maximum(ex, ey) < 0.0) & (np.maximum(ex, ey) > -0.034)
        band = (v < -h / 2 + 0.225) & (v > -h / 2 + 0.085) & (np.abs(u) < w / 2 - 0.085)  # hazard stripes along the foot
        ink |= band & ((((u + v) / 0.125) % 1.0) < 0.5)
        ev = v - 0.07                                                                    # the eye: an almond, an iris, a spark; three lashes of scan
        lid = 0.175 * (1 - (u / 0.36) ** 2)
        f = np.abs(ev) / np.maximum(lid, 1e-6)
        ink |= (np.abs(u) < 0.36) & (f < 1.0) & ((f > 0.70) | (lid < 0.035))
        iris = np.hypot(u, ev)
        ink |= (iris < 0.102)
        ink &= ~(np.hypot(u - 0.036, ev - 0.036) < 0.030)
        for a in (-34, 0, 34):
            s, co = math.sin(math.radians(a)), math.cos(math.radians(a))
            along, across = u * s + ev * co, u * co - ev * s
            ink |= (along > 0.205) & (along < 0.262) & (np.abs(across) < 0.019)
        col = p.colour[front]
        col[ink] = np.array([0.07, 0.07, 0.08])
        p.colour[front] = col

    # the junction box: louvres low on the door, a teal label strip above them
    door = H.part(p, "BoxDoor") & p.facing((1, 0, 0), 0.8)
    if door.any():
        z0, z1, hw = BOX
        jp.ribs(p, door & (z > z0 + 0.14) & (z < z0 + 0.30) & (np.abs(y + 0.04) < 0.17), axis=2, pitch=0.05, colour=(0.30, 0.33, 0.36), amount=0.85)
        label = door & (np.abs(z - (z1 - 0.19)) < 0.035) & (np.abs(y + 0.05) < 0.16)
        p.fill(label, (0.16, 0.62, 0.64))
    p.vary(H.part(p, "Box", "BoxDoor"), 0.03, 0.4, seed=4)
    top = H.part(p, "Mount") & p.facing((0, 0, 1), 0.9)
    if top.any():
        P = p.P[top]
        rr, aa = np.hypot(P[:, 0] - PLX, P[:, 1]), np.arctan2(P[:, 1], P[:, 0] - PLX)
        col = p.colour[top] * (1.0 + 0.05 * np.sin(rr * 150))[:, None]                 # turned
        col[(rr > 0.425) & (rr < 0.452)] = np.array([0.10, 0.10, 0.12])                # the gasket round the camera's foot
        col[rr < 0.055] = np.array([0.08, 0.08, 0.10])                                 # the hole the cable comes up through
        da = np.abs(((aa - math.radians(30)) % math.radians(60)) - math.radians(30))
        col[np.hypot(rr - 0.32, 0.32 * da) < 0.026] = np.array([0.12, 0.12, 0.14])   # six tapped holes
        p.colour[top] = np.clip(col, 0, 1)
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.75, light=0.22, edge=0.10)
    p.edges(0.016, 0.26, mask=steel)

    lit = H.lit(p)
    p.colour[lit] = p.base[lit]
    H.jobs(p, c, "lit")
    if H.has(p, "NeonA_Beacon"):
        p.spill(H.part(p, "NeonA_Beacon"), (1.0, 0.22, 0.14), radius=0.75, amount=0.55, onto=~lit & H.part(p, "Cap", "Pole", "Clamp", "Arm", "Mount", "Rivets"), points=120)
