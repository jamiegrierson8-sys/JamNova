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


# %% 1: C: profile, grip pod, prism housing and mount
# Shell C, "Deck": a wide, low camera made from one side profile run across its width and then
# worked like a block: the grip third pulled forward as a pod, a prism housing raised from the
# bonnet and deck together, the mount standing out of the sloped bonnet.
CX, CZ = 0.22, 0.47
PROFILE = [(-0.34, 0.0), (-0.42, 0.12), (-0.42, 0.40), (-0.14, 0.84), (0.26, 0.86), (0.36, 0.78), (0.42, 0.12), (0.34, 0.0)]
mid = lambda f: f.calc_center_median()

body = Surface.loft([[(x, y, z) for y, z in PROFILE] for x in (-1.15, 1.15)])
body.face_outwards()
body.cut_plane((-0.42, 0, 0), (1, 0, 0))
pod = [f for f in body.faces(where=lambda f: f.normal.y < -0.3) if mid(f).x < -0.42]
moved, sides = body.extrude(pod, by=(0, -0.26, 0))
body.scale(moved, (0.78, 1, 1))
body.tag(moved, "grip")
strip = lambda: body.faces(where=lambda f: f.normal.z > 0.4 and mid(f).x > -0.42)
for x in (-0.20, 0.64):
    body.cut_plane((x, 0, 0), (1, 0, 0), faces=strip())
hump = [f for f in strip() if -0.20 < mid(f).x < 0.64]
top, walls = body.extrude(hump, by=(0, -0.04, 0.28))
body.scale(top, (0.80, 1, 1))
body.tag(top, "tower top")
body.tag(walls, "tower")
mount = Surface.loft([ring_y(CX, CZ, 0.0, 0.48), ring_y(CX, CZ, -0.46, 0.48), ring_y(CX, CZ, -0.54, 0.41)])
mount.face_outwards()
body.union(mount, tag="mount")
body.sharp_by_angle(25)
print(body.check())
body.object("Body", material=kit.flat_material("ShellGrey", SHELL))
lens_standin(CX, CZ, -0.44, r=0.38)


# %% 2: C: cut shoulder, screen wall, eyepiece, front band
# The far shoulder is cut away on a diagonal; the rear wall takes a sunk screen; the tower's back
# becomes an eyepiece; the low front wall beside the mount takes a sunk band; a seam runs round the plinth.
body = Surface.of("Body")
mid = lambda f: f.calc_center_median()
cutter = Surface.box((1.2, 1.6, 0.5), centre=(1.15, 0, 0.87))
cutter.rotate(cutter.faces(), 44, (0, 1, 0), pivot=(1.15, 0, 0.87))
body.carve(cutter, tag="shoulder")
rear = lambda: body.faces(where=lambda f: f.normal.y > 0.9 and mid(f).z < 0.8)
for x in (-0.80, 0.56):
    body.cut_plane((x, 0, 0), (1, 0, 0), faces=rear())
screen = [f for f in rear() if -0.80 < mid(f).x < 0.56]
floor, walls, border = body.recess(screen, depth=0.05, margin=0.07, slope=0.03)
body.tag(floor, "screen wall")
eye = [f for f in body.faces(tag="tower", facing=(0, 1, 0), angle=30) if mid(f).z > 0.86]
top, walls, border = body.protrude(eye, height=0.07, margin=0.05, taper=0.03)
body.tag(top, "eyepiece")
band = [f for f in body.faces(facing=(0, -1, 0)) if mid(f).x > 0.5 and 0.1 < mid(f).z < 0.4 and mid(f).y > -0.45]
floor, walls, border = body.recess(band, depth=0.04, margin=0.06)
body.tag(floor, "front band")
body.sharp_by_angle(25)
print(body.check())
body.write()
