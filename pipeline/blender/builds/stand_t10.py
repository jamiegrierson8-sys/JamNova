"""Camera stand tier 10 (C77): the anti-gravity gimbal for the futuristic camera.

Nothing holds the camera up. A low white disc on the floor carries a ring of blue light and an
eight-sided hub with a blue eye, the camera's own; from the eye a thin column of light rises through
three widening halos and gives out in mid air. Above it three slim white hoops hang round an empty middle, each at its own
tilt, a line of light along each one's inner edge; all three turn on one axle that is
only light. In the middle floats a small cradle plate, cut at the corners like the camera's
shell, with a line of light round its edge and a glow under it.

What matters, in order: the three hoops round the floating camera (the silhouette: an armillary,
6.5 studs tall); the light (ring, column, hoop edges, axle), spilt on white ceramic; the base and
cradle, in the camera's manner: white shell over blue slate, eight-sided housings, yellow frames.

The camera looks along +X and sits on the plate; its bottom centre is ATTACH["Camera"]. Every hoop
crosses the camera's front well above or below its lens. The stand does not include the camera.
Floating by design, five pieces (FLOATING): the three hoops, joined only by their axle of light; the
cradle; and the three halos of light round the column.
"""
import math
import sys

import numpy as np
from mathutils import Vector

import props_v1 as H
from props_v1 import UP, Frame, chamfer, jp, kit, lathe, prism, ring, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "stands", "camera-stand-10-v1", "STAND10", 6.6
SHELL, SLATE, SKY, YELLOW, DEEP = (H.X[i] for i in range(5))
NEON = {"A": (50, 210, 255)}                                     # 0 to 255, as the approved desks and PCs write theirs
AT = 3.66                                                        # the cradle's top: the camera's bottom
ZC = AT + 0.72                                                   # the middle of the camera: the hoops' centre
CEN = (0.0, 0.0, ZC)
BAND, WIDE = 0.10, 0.22                                          # a hoop's section: radial, axial


def _hoop(name, r, tilt, yaw, sides, nodes):
    """A hoop's frame: its plane holds the Y axis, tipped `tilt` degrees about it (positive: the top
    leans back), then turned `yaw` about the vertical."""
    t, y = math.radians(tilt), math.radians(yaw)
    n = Vector((math.cos(t) * math.cos(y), math.cos(t) * math.sin(y), math.sin(t)))
    u = Vector((-math.sin(t) * math.cos(y), -math.sin(t) * math.sin(y), math.cos(t)))
    return dict(name=name, r=r, fr=Frame(CEN, tuple(n), up=tuple(u)), sides=sides, nodes=nodes)


HOOPS = [_hoop("A", 2.09, 0.0, 0.0, 56, (0.0, 180.0)),           # upright, across the camera
         _hoop("B", 1.88, -42.0, 0.0, 52, (0.0, 180.0)),         # leaning forward: it passes over the camera in front, under it behind
         _hoop("C", 1.67, 52.0, 0.0, 48, (0.0, 180.0))]          # leaning back: it passes under the lens in front, over the camera behind
FLOATING = 5                                                     # the three hoops on their one axle of light; the cradle; three halos
ATTACH = {"Camera": dict(at=(0.0, 0.0, AT), yaw=0.0, note="the camera's bottom centre; it looks along +X")}
WITH = [dict(slug="camera-tier-10-v10", attach="Camera")]
WEIGHTS = {"Hoop*": 1.0, "Base": 1.0, "Hub": 1.1, "Plate": 1.1, "Lit_Eye": 1.6, "Under": 0.5}
INFO = dict(tier=10, name="Anti-gravity gimbal", category="camera stand", camera="camera-tier-10-v10",
            notes="Three floating hoops round a floating cradle plate; STAND10_NeonGlowA is every line of light. "
                  "The hoops and the plate touch nothing by design.")
VIEWS = [("front right", (1.0, -0.8, 0.40)), ("back left", (-0.9, 0.9, 0.5)), ("side", (0.08, -1.0, 0.18)), ("front", (1.0, 0.04, 0.12)), ("above", (0.5, -0.4, 1.2))]
VIEWS_WITH = VIEWS


def arcband(r0, r1, a0, a1, steps=4):
    """A piece of a ring from angle a0 to a1 (degrees) between radii r0 and r1, as an outline."""
    out = [(r1 * math.cos(math.radians(a0 + (a1 - a0) * i / steps)), r1 * math.sin(math.radians(a0 + (a1 - a0) * i / steps))) for i in range(steps + 1)]
    return out + [(r0 * math.cos(math.radians(a1 - (a1 - a0) * i / steps)), r0 * math.sin(math.radians(a1 - (a1 - a0) * i / steps))) for i in range(steps + 1)]


def make():
    c = H.Asset(MOD)
    add = c.add
    white, white_d = c.t(SHELL, 0.74, 0.98), c.t(SHELL, 0.50, 0.86)
    slate, yellow = c.t(SLATE, 0.35, 0.85), c.t(YELLOW, 0.55, 0.95)

    # the base: a white disc with a sunk slate floor, a ring of light in it, an eight-sided hub with a blue eye
    add("Base", white, lathe(UP, 0, 0, [(1.74, 0.0), (1.94, 0.09), (1.94, 0.20), (1.80, 0.33), (1.42, 0.33), (1.38, 0.29), (1.38, 0.20), (0.0, 0.20)], sides=48))
    add("Floor", slate, lathe(UP, 0, 0, [(1.39, 0.19), (1.39, 0.225), (0.0, 0.225)], sides=48))
    add("NeonA_BaseRing", kit.flat(SKY, 0.9), ring(UP, kit.ngon(0, 0, 1.24, 48), kit.ngon(0, 0, 1.13, 48), 0.215, 0.275))
    for k in range(3):                                               # yellow frames on the floor, between the ring and the hub
        a = 90 + 120 * k
        add("Frames", yellow, chamfer(prism(UP, arcband(0.92, 1.02, a - 24, a + 24, 6), 0.215, 0.285), width=0.012))
    hub = math.cos(math.radians(22.5))
    add("Hub", white, chamfer(lathe(Frame((0, 0, 0), (0, 0, 1), up=(math.sin(math.radians(22.5)), math.cos(math.radians(22.5)), 0)), 0, 0,
                                    [(0.84 / hub, 0.215), (0.84 / hub, 0.36), (0.70 / hub, 0.47), (0.46 / hub, 0.47), (0.43 / hub, 0.44), (0.43 / hub, 0.37), (0.0, 0.37)], sides=8), width=0.015))
    add("Well", slate, lathe(UP, 0, 0, [(0.44, 0.36), (0.44, 0.385), (0.30, 0.40), (0.0, 0.40)], sides=16))
    add("Lit_Eye", kit.flat(SKY, 0.85), lathe(UP, 0, 0, [(0.27, 0.39), (0.27, 0.42), (0.20, 0.455), (0.0, 0.47)], sides=16))
    for k in range(8):                                               # eight slate pads round the rim, in the camera's eight-sided manner
        a = 22.5 + 45 * k
        add("Pads", slate, chamfer(prism(UP, arcband(1.56, 1.70, a - 5, a + 5, 2), 0.32, 0.352), width=0.01))

    # the column of light: thin, giving out below the hoops
    add("NeonA_Column", kit.flat(SKY, 0.95), lathe(UP, 0, 0, [(0.055, 0.45), (0.04, 1.55), (0.0, 1.92)], sides=8))
    for z, r in ((0.84, 0.30), (1.27, 0.48), (1.74, 0.70)):         # three halos widening as they rise: the field that holds the hoops up
        add("NeonA_Halo", kit.flat(SKY, 0.95), ring(UP, kit.ngon(0, 0, r, 24), kit.ngon(0, 0, r - 0.05, 24), z - 0.018, z + 0.018))

    # the hoops: slim white bands, a line of light along the inner edge, slate couplings with yellow frames
    for h in HOOPS:
        fr, r, n, name = h["fr"], h["r"], h["sides"], h["name"]
        r0, r1 = r - BAND / 2, r + BAND / 2
        add(f"Hoop{name}", white, chamfer(ring(fr, kit.ngon(0, 0, r1, n), kit.ngon(0, 0, r0, n), -WIDE / 2, WIDE / 2), width=0.022))
        add(f"NeonA_Hoop{name}", kit.flat(SKY, 0.95), ring(fr, kit.ngon(0, 0, r0 + 0.012, n), kit.ngon(0, 0, r0 - 0.014, n), -0.035, 0.035))
        for a in h["nodes"]:
            add(f"Node{name}", slate, chamfer(prism(fr, arcband(r0 - 0.046, r1 + 0.034, a - 5.5, a + 5.5, 3), -WIDE / 2 - 0.035, WIDE / 2 + 0.035), width=0.018))
            for s in (-1, 1):
                add(f"Frame{name}", yellow, prism(fr, arcband(r0 - 0.030, r1 + 0.016, a + s * 7.2 - 0.9, a + s * 7.2 + 0.9, 1), -WIDE / 2 - 0.012, WIDE / 2 + 0.012))
        for a in (90.0, 270.0):                                      # a small slate inlay at the top and the foot
            add(f"Inlay{name}", slate, prism(fr, arcband(r1 - 0.03, r1 + 0.012, a - 9, a + 9, 4), -0.05, 0.05))
    for s in (-1, 1):                                                # the one axle of light all three hoops turn on, through their couplings
        add("NeonA_Axle", kit.flat(SKY, 0.95), v1.rod((0.0, s * 1.50, ZC), (0.0, s * 2.26, ZC), 0.032, sides=8))

    # the cradle: a plate cut at its corners, slate under it, a line of light round its edge, a glow beneath
    add("Plate", white, chamfer(prism(UP, H.cutrect(0, 0, 1.30, 1.90, 0.24), AT - 0.09, AT), width=0.02))
    add("NeonA_PlateEdge", kit.flat(SKY, 0.95), ring(UP, H.cutrect(0, 0, 1.326, 1.926, 0.25), H.cutrect(0, 0, 1.20, 1.80, 0.21), AT - 0.066, AT - 0.036))
    add("Under", slate, chamfer(prism(UP, H.cutrect(0, 0, 1.04, 1.56, 0.20), AT - 0.20, AT - 0.08), width=0.03))
    for sy in (-1, 1):
        add("Frames", yellow, prism(UP, H.cutrect(0, sy * 0.60, 0.80, 0.07, 0.02), AT - 0.212, AT - 0.19))
    add("Under", slate, lathe(Frame((0, 0, 0), (0, 0, 1), up=(math.sin(math.radians(22.5)), math.cos(math.radians(22.5)), 0)), 0, 0,
                              [(0.0, AT - 0.34), (0.26 / hub, AT - 0.34), (0.34 / hub, AT - 0.27), (0.34 / hub, AT - 0.19)], sides=8))
    add("NeonA_Glow", kit.flat(SKY, 0.95), lathe(UP, 0, 0, [(0.0, AT - 0.365), (0.19, AT - 0.365), (0.19, AT - 0.33)], sides=16))
    return c.done()


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    white = H.part(p, "Base", "Hub", "Hoop?", "Plate")
    slate = H.part(p, "Floor", "Well", "Pads", "Node?", "Inlay?", "Under")
    p.vary(white, 0.015, 0.9, seed=3)
    p.vary(slate, 0.03, 0.5, seed=5)

    # panel seams: eight round the base's rim, six along each hoop (ceramic is made in pieces)
    rim = H.part(p, "Base") & (np.hypot(x, y) > 1.40)
    a = np.arctan2(y, x)
    jp.seam(p, rim, ((a / (2 * np.pi) * 8) % 1.0 - 0.5) * (2 * np.pi * 1.8 / 8), 0.0, width=0.012, depth=0.30)
    for h in HOOPS:
        fr, mask = h["fr"], H.part(p, "Hoop" + h["name"])
        if not mask.any():
            continue
        px, py, _ = p.plane(fr)
        a = np.arctan2(py, px)
        jp.seam(p, mask, ((a / (2 * np.pi) * 6 + 0.25) % 1.0 - 0.5) * (2 * np.pi * h["r"] / 6), 0.0, width=0.016, depth=0.26)
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.65, light=0.20, edge=0.12)
    p.edges(0.014, 0.22, mask=slate | H.part(p, "Frames", "Frame?"))

    lit = H.lit(p)
    p.colour[lit] = p.base[lit]
    eye = H.part(p, "Lit_Eye")                                       # the eye: a white heart in a blue iris, as the camera's
    if eye.any():
        r = np.hypot(x[eye], y[eye]) / 0.27
        core = np.clip(1 - r / 0.45, 0, 1) ** 1.2
        ring_ = np.exp(-((r - 0.78) / 0.10) ** 2)
        col = np.array([0.02, 0.45, 0.95])[None, :] * (0.55 + 0.45 * (1 - r))[:, None] + core[:, None] * np.array([0.95, 0.75, 0.2]) + ring_[:, None] * np.array([0.25, 0.45, 0.10])
        p.colour[eye] = np.clip(col, 0, 1)
    H.jobs(p, c, "lit")
    rest = ~lit
    sky = (0.30, 0.82, 1.0)
    p.spill(H.part(p, "NeonA_Hoop?"), sky, radius=0.20, amount=0.55, onto=rest & H.part(p, "Hoop?", "Node?", "Inlay?", "Frame?"), points=900)
    p.spill(H.part(p, "NeonA_BaseRing"), sky, radius=0.55, amount=0.60, onto=rest & H.part(p, "Base", "Floor", "Hub", "Frames"), points=500)
    p.spill(H.part(p, "NeonA_Column", "NeonA_Halo", "Lit_Eye"), sky, radius=0.60, amount=0.45, onto=rest & H.part(p, "Hub", "Well", "Floor"), points=300)
    p.spill(H.part(p, "NeonA_PlateEdge", "NeonA_Glow"), sky, radius=0.30, amount=0.55, onto=rest & H.part(p, "Plate", "Under", "Frames"), points=400)
    p.spill(H.part(p, "NeonA_Axle"), sky, radius=0.25, amount=0.5, onto=rest & H.part(p, "Node?", "Hoop?"), points=200)
