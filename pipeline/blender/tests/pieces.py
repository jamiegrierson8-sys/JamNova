"""Test pieces shared by the toolkit tests. Each is of my own design, made from nothing with the
toolkit itself: not an asset, and not copied from any reference pack.

    housing   a hard-surface shell with its features worked into one surface (jamnova_surface)
    grip      the right-hand grip of a camera, shaped like clay (jamnova_organic)
"""
import math

import numpy as np

from jamnova_organic import Clay, ellipsoid
from jamnova_surface import Surface

UP, X = (0, 0, 1), (1, 0, 0)


def housing():
    """One body using the operations together, in the order that keeps the surface clean: the
    side outline first (custom construction), then the overall taper, then the chamfers that run
    the length of an edge, then the seam, then the features on each face. A test piece of my own
    design, not an asset."""
    # the side outline (y, z); the front is at -y
    outline = [(-0.80, 0.00), (-0.80, 0.34), (-0.62, 1.05), (-0.30, 1.40), (0.45, 1.40), (0.80, 1.10), (0.80, 0.00)]
    s = Surface.loft([[(x, y, z) for y, z in outline] for x in (-1.2, 1.2)])
    # Name the faces of the shell before anything else. Names survive every later step, where
    # "the face that points this way" stops being one face (a seam's own slope pointed the same
    # way as the rear of this piece, and was picked up with it, until the faces were named).
    s.tag(s.faces(facing=(0, -0.97, 0.24), angle=8), "front")
    s.tag(s.faces(facing=UP, angle=5), "deck")
    s.tag(s.faces(facing=(0, 0.65, 0.76), angle=8), "rear")
    s.taper(s.bm.verts, along=UP, to=0.86, axes=X)                          # narrower towards the top
    for side in (-1, 1):                                                    # each end: a wide hard chamfer
        end = s.faces(facing=(side, 0, 0), angle=25)
        s.bevel(s.edges(border_of=end, where=lambda e: max(v.co.z for v in e.verts) > 0.01), 0.11, shade="hard")
    s.groove(s.cut_plane((0, 0, 0.17), UP), 0.05, 0.03)                     # a seam right round the plinth
    inside, rim, _ = s.lip(s.tagged("front"), width=0.07, height=0.045, margin=0.07)   # a bezel on the front ...
    screen, _, _ = s.recess(inside, depth=0.09, slope=0.05)                 # ... and a sunken panel in it
    s.tag(screen, "screen")
    s.tag(rim, "bezel")
    boss, _, _ = s.protrude(s.tagged("deck"), height=0.12, margin=0.12, taper=0.07)    # a boss on the deck ...
    socket, _, _ = s.recess(boss, depth=0.07, margin=0.09)                  # ... with a socket in it
    s.tag(socket, "socket")
    xs = [-0.66, -0.50, -0.26, -0.10, 0.10, 0.26, 0.50, 0.66]               # vents in the rear slope
    for x in xs:
        s.cut_plane((x, 0, 0), X, faces=s.tagged("rear"))
    slots = s.faces(tag="rear", where=lambda f: any(a < f.calc_center_median().x < b for a, b in zip(xs[0::2], xs[1::2])))
    vents, _, _ = s.recess(slots, depth=0.05, margin=0.035)
    s.tag(vents, "vents")
    s.sharp_by_angle(25)
    s.clean()
    return s


def grip(detail=0.03):
    """The right-hand grip of a camera, modelled the way a sculptor would: mass first, then the
    big moves, then the features, relaxing as it goes. The camera body would join it on its +x
    side; the fingers wrap the front (-y). A test piece of my own design, not an asset."""
    core = Surface.box((0.86, 0.60, 1.50), centre=(0, 0.02, 0.75))
    core.bevel(core.edges(along=(0, 0, 1)), 0.2, segments=3, shade="soft")             # a rounded plan
    c = Clay([core,
              ellipsoid((-0.06, -0.30, 0.68), (0.40, 0.27, 0.62)),                     # the swell the fingers wrap
              ellipsoid((0.04, 0.31, 1.06), (0.30, 0.12, 0.32))],                      # a pad under the thumb
             detail=detail, smooth=10)
    c.grab((0, -0.35, 1.5), 0.75, (0, 0.06, -0.16))                                    # the shoulder slopes down to the front
    c.grab((-0.43, 0, 0.75), 0.9, (-0.05, 0, 0), facing=(-1, 0, 0))                    # the outer side swells into the palm
    c.slice((0, 0, 0.03), (0, 0, -1))                                                  # it stands on a flat base
    c.slice((0.40, 0, 0), (1, 0, 0))                                                   # and meets the camera body on a flat face
    c.flatten((0.04, 0.42, 1.06), 0.3, strength=0.7, facing=(0, 1, 0))                 # the thumb pad, pressed flatter
    for z in (0.40, 0.70, 1.00):                                                       # three finger grooves across the front
        across = c.trace([(-0.50, -0.20, z), (-0.30, -0.60, z), (0.0, -0.65, z), (0.26, -0.55, z)])
        c.crease(across, radius=0.13, depth=0.045, falloff="smooth")
    tips = c.trace([(0.42, -0.30, 0.30), (0.44, -0.33, 0.70), (0.42, -0.30, 1.10)])
    c.crease(tips, radius=0.2, depth=0.07, falloff="smooth")                           # a channel for the fingertips
    c.smooth(repeat=2, keep_volume=True)
    return c
