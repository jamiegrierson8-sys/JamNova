"""Journal of reflex: how it was made, one step at a time.

Each `# %%` cell is a step. `setup` runs before every step, and every step runs on its own:
what earlier steps made is found by name. `jamnova_session.replay(<this file>)` builds it again.
"""

# %% setup
import math

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

import jamnova_bake as bake
import jamnova_kit as kit
from jamnova_organic import Clay, ball, capsule, ellipsoid, limb
from jamnova_surface import Surface

SHELL, DARK = "#8b929b", "#2a2e35"         # one neutral grey for every shell: this stage is about form
LOOKS = ("three_quarter", (-0.8, -1, 0.55), "front", "right", "top", (-0.7, 1, 0.5))


def ring_y(cx, cz, y, r, sides=8, turn=0.5):
    """A ring of points round an axis that runs along Y, at depth y. turn=0.5 puts a flat on top."""
    return [(cx + r * math.sin((i + turn) * math.tau / sides), y, cz + r * math.cos((i + turn) * math.tau / sides)) for i in range(sides)]


def lens_standin(cx, cz, y, r=0.44):
    """A plain stand-in for the lens, so that a shell reads as a camera. It is not the lens design."""
    steps = [(0.0, 1.08), (-0.12, 1.08), (-0.14, 1.0), (-0.50, 1.0), (-0.52, 1.12), (-0.72, 1.12), (-0.72, 0.9), (-0.62, 0.8)]
    lens = Surface.loft([ring_y(cx, cz, y + dy, r * k, 24) for dy, k in steps])
    lens.face_outwards()
    lens.sharp_by_angle(40)
    return lens.object("LensStandIn", material=kit.flat_material("StandInDark", DARK))


# %% 1: A: the faceted skin
# Shell A, "Facet": one skin lofted through cross-sections along the camera's width. Every section
# keeps the same edge directions (upright walls, 45-degree chamfers, one top slope), so each facet
# between two sections is a true plane; only heights, depths and the brow's lean change.
SLOPE = -0.176                                   # every top falls gently towards the back

def sect(x, zb, tf, yf, yb, lean, ct, cb=0.08):
    front_top = yf - lean + ct
    tb = tf + SLOPE * ((yb - ct) - front_top)
    belt = min(0.84, tf - ct - 0.02)
    return [(x, yf + cb, zb), (x, yf, zb + cb), (x, yf, belt), (x, yf - lean, tf - ct), (x, front_top, tf),
            (x, yb - ct, tb), (x, yb, tb - ct), (x, yb, zb + cb), (x, yb - cb, zb)]

ROWS = [  # x, foot, top, front y, back y, brow lean, top chamfer
    (-1.04, 0.16, 0.84, -0.46, 0.20, 0.08, 0.12),
    (-0.96, 0.00, 1.06, -0.62, 0.30, 0.08, 0.20),
    (-0.54, 0.00, 1.06, -0.62, 0.30, 0.08, 0.20),
    (-0.38, 0.00, 0.98, -0.32, 0.30, 0.00, 0.14),
    (-0.22, 0.00, 0.98, -0.32, 0.30, 0.00, 0.14),
    (-0.04, 0.00, 1.52, -0.32, 0.30, 0.18, 0.12),
    (0.34, 0.00, 1.52, -0.32, 0.30, 0.18, 0.12),
    (0.52, 0.00, 0.98, -0.32, 0.30, 0.00, 0.14),
    (0.80, 0.00, 0.96, -0.30, 0.29, 0.00, 0.14),
    (0.98, 0.10, 0.80, -0.18, 0.24, 0.00, 0.12),
    (1.06, 0.24, 0.66, -0.08, 0.16, 0.00, 0.08)]
body = Surface.loft([sect(*row) for row in ROWS])
body.face_outwards()
body.sharp_by_angle(25)
print(body.check())
body.object("Body", material=kit.flat_material("ShellGrey", SHELL))
lens_standin(0.15, 0.62, -0.42)


# %% 2: A: the mount collar
# The mount: an eight-sided collar grown out of the front, with a throat sunk into its face.
body = Surface.of("Body")
collar = Surface.loft([ring_y(0.15, 0.62, -0.10, 0.60), ring_y(0.15, 0.62, -0.40, 0.60), ring_y(0.15, 0.62, -0.47, 0.52)])
collar.face_outwards()
body.union(collar, tag="mount")
face = body.faces(tag="mount", facing=(0, -1, 0))
floor, walls, border = body.recess(face, depth=0.05, margin=0.06)
body.tag(floor, "throat")
body.sharp_by_angle(25)
print(body.check())
body.write()


# %% 3: A: screen wall, eyepiece, top pad
# The back takes a sunk screen wall under one straight line; the prism's back becomes the eyepiece;
# the prism's top carries a raised pad.
body = Surface.of("Body")
mid = lambda f: f.calc_center_median()
for z in (0.70, 0.86):
    body.cut_plane((0, 0, z), (0, 0, 1), faces=body.faces(facing=(0, 1, 0)))
lower = [f for f in body.faces(facing=(0, 1, 0)) if mid(f).z < 0.70 and -0.9 < mid(f).x < 0.76]
floor, walls, border = body.recess(lower, depth=0.05, margin=0.08, slope=0.03)
body.tag(floor, "screen wall")
eye = [f for f in body.faces(facing=(0, 1, 0)) if mid(f).z > 0.86 and -0.04 < mid(f).x < 0.34]
top, walls, border = body.protrude(eye, height=0.09, margin=0.05, taper=0.04)
body.tag(top, "eyepiece")
pad = [f for f in body.faces(where=lambda f: f.normal.z > 0.8) if -0.04 < mid(f).x < 0.34 and mid(f).z > 1.3]
top, walls, border = body.protrude(pad, height=0.04, margin=0.07)
body.tag(top, "top pad")
body.sharp_by_angle(25)
print(body.check())
body.write()
