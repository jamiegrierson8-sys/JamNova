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


# %% 1: B: shroud body, wing, finder lid and grip column
# Shell B, "Shroud": the camera built round its lens. An eight-sided shroud runs the whole depth
# of the camera and is its body; one shallow wing stands at the back on the grip side and passes under the shroud as its foot; the finder is a lid
# along the shroud's top that ends as the eyepiece; the grip is a six-sided column with a sloped
# shutter deck, standing in front of the near wing.
CX, CZ = 0.26, 0.78

def lid(y, w, zb, zt, c=0.08):
    return [(CX - w, y, zb), (CX - w, y, zt - c), (CX - w + c, y, zt), (CX + w - c, y, zt), (CX + w, y, zt - c), (CX + w, y, zb)]

def ring_z(cx, cy, z, r, sides=6, tilt=0.0, deep=1.0):
    pts = [(r * math.cos(i * math.tau / sides), deep * r * math.sin(i * math.tau / sides)) for i in range(sides)]
    return [(cx + x, cy + y, z + tilt * y) for x, y in pts]

body = Surface.box((1.62, 0.5, 1.12), centre=(-0.29, 0.23, 0.56))
body.bevel(body.edges(along=(0, 0, 1)), 0.14, shade="hard")
shroud = Surface.loft([ring_y(CX, CZ, 0.54, 0.80), ring_y(CX, CZ, -0.30, 0.80), ring_y(CX, CZ, -0.48, 0.80), ring_y(CX, CZ, -0.56, 0.70)])
shroud.face_outwards()
body.union(shroud, tag="shroud")
finder = Surface.loft([lid(-0.44, 0.27, 1.40, 1.57), lid(-0.30, 0.30, 1.40, 1.67), lid(0.22, 0.28, 1.40, 1.67), lid(0.62, 0.22, 1.30, 1.58)])
finder.face_outwards()
body.union(finder, tag="lid")
grip = Surface.loft([ring_z(-0.84, -0.14, 0.0, 0.27, deep=1.25), ring_z(-0.84, -0.20, 0.78, 0.33, deep=1.25),
                     ring_z(-0.84, -0.26, 1.03, 0.33, tilt=0.30, deep=1.25), ring_z(-0.84, -0.26, 1.10, 0.25, tilt=0.30, deep=1.25)])
grip.face_outwards()
body.union(grip, tag="grip")
body.sharp_by_angle(25)
print(body.check())
body.object("Body", material=kit.flat_material("ShellGrey", SHELL))
lens_standin(CX, CZ, -0.40, r=0.42)


# %% 2: B: throat, screen, eyepiece
# The shroud's face sinks to a throat; its back takes a sunk screen; the lid's end becomes the eyepiece.
CX = 0.26
body = Surface.of("Body")
mid = lambda f: f.calc_center_median()
floor, walls, border = body.recess(body.faces(tag="shroud", facing=(0, -1, 0)), depth=0.06, margin=0.07)
body.tag(floor, "throat")
back = lambda: [f for f in body.faces(tag="shroud", facing=(0, 1, 0)) if mid(f).y > 0.5]
for point, normal in (((0, 0, 0.18), (0, 0, 1)), ((0, 0, 0.84), (0, 0, 1)), ((CX - 0.44, 0, 0), (1, 0, 0)), ((CX + 0.44, 0, 0), (1, 0, 0))):
    body.cut_plane(point, normal, faces=back())
screen = [f for f in back() if 0.18 < mid(f).z < 0.84 and abs(mid(f).x - CX) < 0.44]
floor, walls, border = body.recess(screen, depth=0.05, slope=0.03)
body.tag(floor, "screen wall")
eye = [f for f in body.faces(tag="lid", facing=(0, 1, 0)) if mid(f).y > 0.6]
floor, walls, border = body.recess(eye, depth=0.04, margin=0.04)
body.tag(floor, "eyepiece")
body.sharp_by_angle(25)
print(body.check())
body.write()
