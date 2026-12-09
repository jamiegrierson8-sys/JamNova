"""Camera stand tier 9 (C77): the hazard rig for the radioactive camera.

The camera was rebuilt as reactor equipment, so its stand is what the lab had to hand: a squat
yellow waste barrel with a bolted lid that does not quite seal (green light leaks from the seam,
and something has run down the side into a puddle), and bolted to the lid a heavy two-link arm
with lead collars and knurled clamps that ends in a clawed cradle. A hose of the same lit fluid
climbs the arm from the barrel to feed the camera's tank. A pressure gauge sits in the red; a
warning beacon turns.

What matters, in order: the yellow barrel with its black chevrons and our three-leaf mark (what
it is, from across the room), the cranked arm and the glowing hose (the silhouette, and the pair
with the camera's tank and pipe), then the leak, the gauge and the beacon (the joke).

The camera looks along +X and sits in the cradle; its bottom centre is ATTACH["Camera"]. Its
tank is on its -Y side, which is the side the hose comes up. The stand does not include the camera.
"""
import math
import sys

import numpy as np

import pc_v3_parts as PP
import props_v1 as H
from props_v1 import FA, FF, UP, Frame, box, chamfer, jp, kit, lathe, prism, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "stands", "camera-stand-09-v1", "STAND09", 4.9
HAZ, TOXIC, IRON, LEAD, COPPER, HOT, DIAL, HOSE = (H.X[i] for i in range(8))
NEON = {"A": (120, 255, 40)}                                      # the colour of its Neon mesh in Roblox (0 to 255, as the desks and PCs write it): the PC 9's green
GLASS = 0.55                                                     # the hose's sleeve
R = 1.20                                                         # the barrel
RIM, LID = 1.84, 1.93                                            # the barrel's rim, the lid's underside (the seam between)
LIDTOP = 2.06
CAM = 4.30                                                       # the cradle's pad: the camera's bottom
S, E, W = (-0.50, 2.74), (-1.36, 3.56), (-0.30, 3.98)            # shoulder, elbow, wrist, as (x, z) in the plane y = 0
GAUGE = Frame((0.60, -0.58, LIDTOP + 0.42), (0.80, -0.10, 0.59))
BEACON = (0.52, 0.66)
LEAK = math.radians(-44)                                         # where round the barrel the leak runs down
ATTACH = {"Camera": dict(at=(0.0, 0.0, CAM), yaw=0.0, note="the camera's bottom centre; it looks along +X")}
WITH = [dict(slug="camera-tier-09-v10", attach="Camera")]
WEIGHTS = {"Barrel": 1.25, "Lid": 1.0, "Gauge": 1.8, "Links": 1.0, "Cradle": 0.9, "Foot": 0.5, "Lit_Beacon": 1.2, "NeonA_Hose": 0.15, "NeonA_Seam": 0.15, "NeonA_Puddle": 0.15, "GlassHose": 0.5}
INFO = dict(tier=9, name="Hazard rig", category="camera stand", camera="camera-tier-09-v10",
            notes="A leaking waste barrel with a two-link clamp arm; the camera sits in the clawed cradle. STAND09_NeonGlowA is the fluid in the hose, the lid's seam and the puddle; STAND09_GlassPane is the hose's sleeve.")
VIEWS = [("front right", (1.0, -0.8, 0.45)), ("back left", (-0.9, 0.9, 0.5)), ("side", (0.1, -1.0, 0.25)), ("above", (0.6, -0.5, 1.2))]
VIEWS_WITH = VIEWS


def beam(a, b, w0, w1):
    """The outline, in the elevation (x, z), of a bar from a to b that is w0 wide at a and w1 at b."""
    dx, dz = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dz)
    px, pz = -dz / n, dx / n
    return [(a[0] - px * w0 / 2, a[1] - pz * w0 / 2), (b[0] - px * w1 / 2, b[1] - pz * w1 / 2), (b[0] + px * w1 / 2, b[1] + pz * w1 / 2), (a[0] + px * w0 / 2, a[1] + pz * w0 / 2)]


def joint(c, x, z, r, half, iron, lead, copper):
    """A clamp joint on the y axis: a lead drum between two cheeks, a knurled knob and a lever on +Y."""
    c.add("Collars", lead, lathe(FA, x, z, [(r * 0.70, -half - 0.04), (r, -half), (r, half), (r * 0.70, half + 0.04)], sides=14))
    c.add("Knobs", copper, lathe(FF, -x, z, [(r * 0.50, half + 0.02), (r * 0.50, half + 0.10), (r * 0.82, half + 0.12), (r * 0.82, half + 0.26), (r * 0.60, half + 0.30), (0.0, half + 0.30)], sides=12))
    c.add("Bolts", iron, lathe(FA, x, z, [(r * 0.42, half + 0.02), (r * 0.42, half + 0.12), (r * 0.28, half + 0.15), (0.0, half + 0.15)], sides=6))


def make():
    c = H.Asset(MOD)
    add = c.add
    haz, haz_d = c.t(HAZ, 0.45, 0.95), c.t(HAZ, 0.25, 0.70)
    iron, iron_d = c.t(IRON, 0.40, 0.90), c.t(IRON, 0.15, 0.55)
    lead, copper = c.t(LEAD, 0.35, 0.85), c.t(COPPER, 0.40, 0.95)
    black, rubber = c.t(H.BLACK, 0.40, 0.85), c.t(H.RUBBER, 0.35, 0.80)
    neon = kit.flat(TOXIC, 0.80)

    # the barrel: a rubber foot, two rolled hoops, a beaded rim; a lid held off it by its bolts
    add("Foot", rubber, lathe(UP, 0, 0, [(R + 0.07, 0.0), (R + 0.07, 0.13), (R + 0.02, 0.17), (0.0, 0.17)], sides=24))
    prof = [(R - 0.02, 0.15), (R, 0.24)]
    for z in (0.58, 1.42):
        prof += [(R, z - 0.07), (R + 0.055, z - 0.03), (R + 0.055, z + 0.03), (R, z + 0.07)]
    prof += [(R, RIM - 0.12), (R + 0.06, RIM - 0.08), (R + 0.06, RIM - 0.01), (R - 0.03, RIM), (R - 0.10, RIM - 0.04), (0.0, RIM - 0.04)]
    add("Barrel", haz, lathe(UP, 0, 0, prof, sides=28))
    add("NeonA_Seam", neon, lathe(UP, 0, 0, [(R - 0.07, RIM - 0.05), (R - 0.07, LID + 0.01)], sides=28))                # a band only: its ends are inside the rim and the lid
    add("Lid", haz, lathe(UP, 0, 0, [(R + 0.02, LID), (R + 0.09, LID + 0.02), (R + 0.09, LID + 0.09), (R + 0.01, LID + 0.12), (R - 0.14, LID + 0.10), (R - 0.22, LIDTOP), (0.0, LIDTOP + 0.03)], sides=28))
    for k in range(8):                                                   # the lid's bolts: long ones, down through lugs on the rim
        a = math.radians(22.5 + 45 * k)
        x, y = (R + 0.02) * math.cos(a), (R + 0.02) * math.sin(a)
        add("Bolts", iron_d, lathe(UP, x, y, [(0.05, RIM - 0.20), (0.05, LID + 0.10), (0.095, LID + 0.10), (0.095, LID + 0.17), (0.06, LID + 0.20), (0.0, LID + 0.20)], sides=6))
        add("Lugs", haz_d, chamfer(prism(UP, [(x + 0.13 * math.cos(a + t) * s, y + 0.13 * math.sin(a + t) * s) for t, s in ((-0.9, 1.0), (0.9, 1.0), (math.pi - 0.5, 1.6), (math.pi + 0.5, 1.6))], RIM - 0.17, RIM - 0.09), width=0.015))
    add("Bung", iron, lathe(UP, -0.10, -0.74, [(0.17, LIDTOP - 0.02), (0.17, LIDTOP + 0.07), (0.12, LIDTOP + 0.09), (0.12, LIDTOP + 0.13), (0.0, LIDTOP + 0.13)], sides=6))

    # the arm: a bolted pedestal, two tapering links, a lead clamp joint at shoulder, elbow and wrist
    add("Pedestal", iron, lathe(UP, S[0], 0, [(0.50, LIDTOP - 0.03), (0.50, LIDTOP + 0.07), (0.36, LIDTOP + 0.12), (0.30, S[1] - 0.20), (0.0, S[1] - 0.20)], sides=14))
    for k in range(5):
        a = math.radians(36 + 72 * k)
        add("Bolts", iron_d, lathe(UP, S[0] + 0.42 * math.cos(a), 0.42 * math.sin(a), [(0.05, LIDTOP + 0.05), (0.05, LIDTOP + 0.12), (0.0, LIDTOP + 0.13)], sides=6))
    add("Collars", lead, lathe(UP, S[0], 0, [(0.37, LIDTOP + 0.24), (0.41, LIDTOP + 0.27), (0.41, LIDTOP + 0.40), (0.37, LIDTOP + 0.43)], sides=14))
    for y in (-0.235, 0.235):                                            # the shoulder's fork
        add("Pedestal", iron, chamfer(prism(FA, [(S[0] - 0.20, S[1] - 0.36), (S[0] + 0.20, S[1] - 0.36), (S[0] + 0.17, S[1] + 0.06), (S[0], S[1] + 0.20), (S[0] - 0.17, S[1] + 0.06)], -y - 0.055, -y + 0.055), width=0.02))
    add("Links", iron, chamfer(prism(FA, beam(S, E, 0.44, 0.34), -0.170, 0.170), width=0.035))
    for y in (-0.215, 0.215):                                            # the forearm is a pair of plates either side of the first link
        add("Links", iron, chamfer(prism(FA, beam(E, W, 0.34, 0.26), -y - 0.05, -y + 0.05), width=0.022))
    add("Links", iron_d, v1.rod((-0.86, -0.21, 3.757), (-0.86, 0.21, 3.757), 0.065, sides=8))        # a spacer between them
    joint(c, S[0], S[1], 0.31, 0.30, iron_d, lead, copper)
    joint(c, E[0], E[1], 0.29, 0.275, iron_d, lead, copper)
    joint(c, W[0], W[1], 0.215, 0.275, iron_d, lead, copper)
    # a strut that takes the weight: a piston from the pedestal to the first link
    add("Strut", c.t(H.STEEL, 0.45, 0.95), v1.rod((-0.30, 0.0, 2.34), (-0.78, 0.0, 3.04), 0.045, sides=8))
    add("Strut", lead, v1.rod((-0.30, 0.0, 2.34), (-0.56, 0.0, 2.72), 0.075, sides=8))

    # the cradle: a neck, a plate with a rubber pad, four claws with copper thumbscrews
    add("Cradle", iron, chamfer(prism(FA, [(W[0] - 0.13, W[1] - 0.10), (W[0] + 0.15, W[1] - 0.10), (0.26, CAM - 0.11), (-0.34, CAM - 0.11)], -0.16, 0.16), width=0.02))
    add("Cradle", iron, chamfer(prism(UP, H.cutrect(0, 0, 1.36, 2.06, 0.16), CAM - 0.13, CAM - 0.03), width=0.025))
    add("Pad", rubber, prism(UP, H.cutrect(0, 0, 1.20, 1.84, 0.12), CAM - 0.04, CAM))
    for sy in (-1, 1):
        for x in (-0.36, 0.36):
            fr = Frame((x, 0, 0), (1, 0, 0)) if sy > 0 else Frame((x, 0, 0), (-1, 0, 0))            # the claw's profile, seen along x: (y outwards, z)
            q = [(0.93, CAM - 0.12), (1.13, CAM - 0.12), (1.17, CAM + 0.14), (1.08, CAM + 0.28), (0.975, CAM + 0.28), (0.975, CAM + 0.18), (1.03, CAM + 0.12), (1.03, CAM - 0.02), (0.93, CAM - 0.02)]
            add("Claws", iron_d, chamfer(prism(fr, q, -0.07, 0.07), width=0.015))
            add("Knobs", copper, lathe(Frame((x, sy * 1.15, CAM + 0.05), (0, sy, 0)), 0, 0, [(0.035, -0.02), (0.035, 0.06), (0.085, 0.06), (0.085, 0.13), (0.0, 0.14)], sides=8))

    # the hose: lit fluid from a port low on the barrel, up the arm to a nozzle by the camera's tank
    port = (-0.52, -R - 0.02, 0.98)
    add("Port", copper, lathe(Frame((port[0], -R + 0.06, port[2]), (0, -1, 0)), 0, 0, [(0.16, 0.0), (0.16, 0.10), (0.115, 0.13), (0.115, 0.24), (0.0, 0.24)], sides=10))
    path = [(port[0], port[1] - 0.10, port[2]), (port[0], -1.62, 0.98), (-0.70, -1.60, 2.05), (-0.62, -0.40, 2.62), (-1.28, -0.37, 3.30), (-1.52, -0.37, 3.72), (-0.74, -0.37, 4.04), (-0.34, -0.60, 4.06), (0.02, -0.62, CAM - 0.09)]
    PP.tube(c, "NeonA_Hose", neon, path, 0.050, radius=0.26, sides=6, steps=4)
    PP.tube(c, "GlassHose", kit.flat(HOSE, 0.75), [path[0][:1] + (path[0][1] + 0.03,) + path[0][2:]] + path[1:-1] + [path[-1][:2] + (path[-1][2] - 0.02,)], 0.088, radius=0.26, sides=8, steps=4)
    for a, b, t in ((1, 2, 0.5), (3, 4, 0.5), (5, 6, 0.55)):                                         # clips that hold it: lead rings round the hose
        p0 = [path[a][i] + (path[b][i] - path[a][i]) * (t - 0.04) for i in range(3)]
        p1 = [path[a][i] + (path[b][i] - path[a][i]) * (t + 0.04) for i in range(3)]
        add("Clips", lead, v1.rod(p0, p1, 0.118, sides=8))
    add("Clips", iron_d, v1.rod((-0.95, -0.37, 3.30), (-0.95, -0.12, 3.20), 0.035, sides=6), v1.rod((-1.13, -0.37, 3.88), (-1.13, -0.20, 3.80), 0.035, sides=6))
    add("Port", copper, lathe(Frame((0.02, -0.62, CAM - 0.26), (0, 0, 1)), 0, 0, [(0.125, 0.0), (0.125, 0.10), (0.105, 0.15)], sides=8))
    # what leaked: a puddle on the floor under the seam's low side
    cx, cy = (R + 0.36) * math.cos(LEAK), (R + 0.36) * math.sin(LEAK)
    blob = []
    for k in range(14):
        a = 2 * math.pi * k / 14
        r = 0.40 * (1 + 0.22 * math.sin(3 * a + 0.6) + 0.12 * math.sin(5 * a))
        blob.append((cx + r * math.cos(a) * 1.15, cy + r * math.sin(a)))
    add("NeonA_Puddle", neon, chamfer(prism(UP, blob, 0.006, 0.042), width=0.012))

    # the gauge: on a copper stub, tilted to be read; its needle well into the red
    stub = (0.50, -0.56, LIDTOP)
    add("Port", copper, v1.rod((stub[0], stub[1], LIDTOP - 0.03), (stub[0], stub[1], LIDTOP + 0.36), 0.07, sides=8), lathe(UP, stub[0], stub[1], [(0.12, LIDTOP - 0.02), (0.12, LIDTOP + 0.06), (0.07, LIDTOP + 0.08)], sides=6))
    add("GaugeCase", iron_d, lathe(GAUGE, 0, 0, [(0.26, -0.20), (0.31, -0.16), (0.31, 0.0), (0.345, 0.0), (0.345, 0.05), (0.305, 0.07), (0.295, 0.0), (0.0, 0.0)], sides=20))
    add("Gauge", kit.flat(DIAL, 0.80), lathe(GAUGE, 0, 0, [(0.272, -0.02), (0.272, 0.036), (0.0, 0.036)], sides=20))

    # the beacon: an amber dome in a wire cage
    bx, by = BEACON
    add("BeaconBase", black, lathe(UP, bx, by, [(0.24, LIDTOP - 0.03), (0.24, LIDTOP + 0.08), (0.20, LIDTOP + 0.12), (0.20, LIDTOP + 0.20), (0.0, LIDTOP + 0.20)], sides=14))
    add("Lit_Beacon", kit.flat(HOT, 0.85), lathe(UP, bx, by, [(0.17, LIDTOP + 0.19), (0.17, LIDTOP + 0.42), (0.12, LIDTOP + 0.53), (0.0, LIDTOP + 0.57)], sides=14))
    for k in range(4):
        a = math.radians(45 + 90 * k)
        dx, dy = math.cos(a), math.sin(a)
        add("Cage", c.t(H.STEEL, 0.40, 0.90), kit.pipe(kit.fillet([(bx + 0.215 * dx, by + 0.215 * dy, LIDTOP + 0.17), (bx + 0.215 * dx, by + 0.215 * dy, LIDTOP + 0.50), (bx + 0.05 * dx, by + 0.05 * dy, LIDTOP + 0.66)], 0.10, steps=3), 0.018, sides=5))
    add("Cage", c.t(H.STEEL, 0.40, 0.90), lathe(UP, bx, by, [(0.075, LIDTOP + 0.63), (0.075, LIDTOP + 0.69), (0.0, LIDTOP + 0.70)], sides=8))
    return c.done()


def leaf_mark(u, v, s):
    """Our hazard mark, s across, at (u, v) from its middle: three leaves round an open ring. Returns a mask."""
    r, a = np.hypot(u, v) / (s / 2), np.arctan2(v, u)
    out = (r > 0.14) & (r < 0.24)
    for k in range(3):
        t = math.radians(90 + 120 * k)
        along = (u * math.cos(t) + v * math.sin(t)) / (s / 2)
        across = (-u * math.sin(t) + v * math.cos(t)) / (s / 2)
        out |= (((along - 0.64) / 0.34) ** 2 + (across / (0.10 + 0.30 * np.clip((along - 0.30) / 0.5, 0, 1) * np.clip((1.0 - along) / 0.25, 0, 1) ** 0.6)) ** 2 < 1.0) & (along > 0.30)
    return out


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    ang, rad = np.arctan2(y, x), np.hypot(x, y)
    barrel, lid = H.part(p, "Barrel"), H.part(p, "Lid", "Lugs")
    side = barrel & (rad > R - 0.03) & (np.abs(p.N[..., 2]) < 0.6)
    ironwork = H.part(p, "Links", "Pedestal", "Cradle", "Claws", "Bolts", "Bung", "GaugeCase")

    # the barrel: hazard yellow; a belt of black chevrons; our mark on a black lozenge, facing the way the camera looks
    p.vary(barrel | lid, 0.035, 0.7, seed=3, warm=0.10)
    u, v = ang * R, z - 1.00
    near = np.hypot(u, v)
    belt = side & (z > 0.80) & (z < 1.20) & (near > 0.40)
    stripe = np.floor((ang * R + (z - 0.80) * 1.0) / 0.26) % 2 == 0
    p.fill(belt & stripe, (0.07, 0.07, 0.08))
    p.fill(side & (near > 0.40) & (((z > 0.775) & (z < 0.80)) | ((z > 1.20) & (z < 1.225))), (0.07, 0.07, 0.08))
    plate = side & (near < 0.335)
    p.fill(plate, (0.07, 0.07, 0.08))
    p.fill(plate & leaf_mark(u, v + 0.015, 0.60), (1.0, 0.80, 0.10))
    # the same mark, small, stencilled on the lid in front of the arm
    top = H.part(p, "Lid") & p.facing((0, 0, 1), 0.8)
    p.fill(top & leaf_mark(-(y - 0.05), x - 0.56, 0.58), (0.09, 0.08, 0.08))

    # iron: worn plate, bare at the edges; lightening slots painted on the links; lead and copper told apart by value
    p.vary(ironwork, 0.05, 0.35, seed=5, warm=0.12)
    links = H.part(p, "Links") & (p.facing((0, 1, 0), 0.8) | p.facing((0, -1, 0), 0.8))
    for a, b, n in ((S, E, 2), (E, W, 2)):
        dx, dz = b[0] - a[0], b[1] - a[1]
        length = math.hypot(dx, dz)
        t = ((x - a[0]) * dx + (z - a[1]) * dz) / length
        w = ((x - a[0]) * -dz + (z - a[1]) * dx) / length
        for k in range(n):
            mid = length * (0.34 + 0.32 * k)
            p.fill(links & (np.abs(t - mid) < 0.12) & (np.abs(w) < 0.07), (0.10, 0.09, 0.09))
            p.fill(links & (np.hypot(np.abs(t - mid) - 0.12, w) < 0.07), (0.10, 0.09, 0.09))
    jp.brushed(p, H.part(p, "Collars", "Clips"), axis=2, amount=0.06)
    knobs = H.part(p, "Knobs")
    jp.ribs(p, knobs & (np.abs(p.N[..., 1]) < 0.5), axis=0, pitch=0.05, colour=(0.35, 0.16, 0.08), amount=0.5)       # knurling
    # the gauge: a pale face, ticks, a red sector, a black needle hard over
    face = H.part(p, "Gauge") & p.facing(tuple(GAUGE.n), 0.8)
    if face.any():
        gx, gy, _ = p.plane(GAUGE)
        gr, ga = np.hypot(gx, gy) / 0.272, np.degrees(np.arctan2(gx, gy))                                             # 0 straight up, clockwise positive
        sweep = np.abs(ga) < 128
        p.fill(face & sweep & (gr > 0.66) & (gr < 0.88) & (ga > 52), (0.86, 0.13, 0.08))
        p.fill(face & sweep & (gr > 0.66) & (gr < 0.88) & (ga > 8) & (ga <= 52), (0.98, 0.72, 0.10))
        tick = np.abs(((ga + 128) / 32 + 0.5) % 1.0 - 0.5) < 0.07
        p.fill(face & sweep & tick & (gr > 0.60) & (gr < 0.92), (0.10, 0.10, 0.11))
        needle = math.radians(104)
        nt = gx * math.sin(needle) + gy * math.cos(needle)
        nw = gx * math.cos(needle) - gy * math.sin(needle)
        p.fill(face & (nt > -0.06) & (nt < 0.235) & (np.abs(nw) < 0.022 * (1 - nt / 0.30)), (0.08, 0.07, 0.08))
        p.fill(face & (gr < 0.15), (0.08, 0.07, 0.08))
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.72, light=0.20, edge=0.12)
    p.edges(0.022, 0.30, mask=ironwork | H.part(p, "Collars", "Knobs", "Port", "Cage", "Strut", "Clips"))
    p.edges(0.03, 0.22, mask=barrel | lid, colour=(0.72, 0.70, 0.66))                                                 # paint worn to bare steel on the hoops and rim

    # what is lit: the fluid, and the beacon; their light on what is near
    lit = H.lit(p)
    p.colour[lit] = p.base[lit]
    beacon = H.part(p, "Lit_Beacon")
    if beacon.any():
        bz = (z - LIDTOP - 0.19) / 0.38
        hot = np.clip(1.25 - 1.6 * np.abs(bz - 0.45), 0, 1)
        p.colour[beacon] = np.clip(np.array([1.0, 0.42, 0.06])[None, :] * (0.55 + 0.45 * hot[beacon])[:, None] + np.array([0.0, 0.42, 0.20])[None, :] * (hot[beacon] ** 3)[:, None], 0, 1)
    H.jobs(p, c, "lit")
    sleeve = H.part(p, "GlassHose")
    p.colour[sleeve] = p.base[sleeve]
    p.add(sleeve, (0.9, 1.0, 0.8), 0.55 * np.clip(p.N[..., 2], 0, 1) ** 3)
    rest = ~lit & ~sleeve
    # the leak: fluid run down the barrel from the seam to the puddle, painted lit
    da = np.angle(np.exp(1j * (ang - LEAK)))
    wob = 0.035 * np.sin(z * 9.0) + 0.02 * np.sin(z * 23.0 + 1.0)
    run = side & rest & (np.abs(da * R - wob) < 0.035 + 0.06 * np.clip((z - 1.45) / 0.4, 0, 1) + 0.05 * np.clip((0.40 - z) / 0.25, 0, 1))
    run |= side & rest & (np.abs((da - 0.16) * R + wob) < 0.022) & (z > 1.02)
    run |= (barrel | H.part(p, "Foot")) & rest & (np.abs(da * R) < 0.10) & (z < 0.26)
    p.colour[run] = np.array([0.50, 0.98, 0.10])
    green = (0.45, 1.0, 0.12)
    p.spill(H.part(p, "NeonA_Seam"), green, radius=0.34, amount=0.80, onto=rest & (barrel | lid | H.part(p, "Bolts", "Lugs")), points=500)
    p.spill(H.part(p, "NeonA_Puddle") | run, green, radius=0.45, amount=0.55, onto=rest & (barrel | H.part(p, "Foot")), points=400)
    p.spill(H.part(p, "NeonA_Hose"), green, radius=0.30, amount=0.50, onto=rest & ~run, points=700)
    p.spill(beacon, (1.0, 0.45, 0.10), radius=0.55, amount=0.55, onto=rest & (lid | H.part(p, "BeaconBase", "Cage", "Pedestal", "GaugeCase")), points=200)
