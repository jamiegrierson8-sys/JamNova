"""Camera tier 4, ninth version: a new interpretation of the approved third version (C60).

The approved camera (`camera_tiers_v3.cam04`, never edited) is the design: its sizes, its parts, their
order of importance and its colours are kept. What changes is how a few of those parts are made, where
making them better is a gain for the look:

  - the grip is one moulded shape (rounded front corners, a finger hook under a sloped shutter deck,
    a crisp chamfer round the deck), where the approved one is a block,
  - the prism housing is the approved block, kept: a tapered one and one with a collar were built
    beside it and looked weaker,
  - small hardware is drawn as what it is: a hot shoe with rails, strap lugs with an eye,
  - the body gets a base plate and one seam under its top cover.

    import camera_tier_04_v9 as cam; cam.build()

Slug `camera-tier-04-v9`; object prefix `CAM04v9_`. Authored in the approved build's units and frame
(lens towards +X, grip towards -Y), built at the same scale.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import camera_tiers_v3 as ct     # noqa: E402  (the approved build: helpers and colours only, read only)
from camera_tiers_v3 import (ALU, DARK, FA, FF, FK, FX, GRAPHITE, RUBBER, SKY, STEEL, UP, Frame, badge, bench, box, cutrect, dial,  # noqa: E402
                             disc, glass, kit, knob, lathe, prism, rect, ring, screen, slab, v1)
from jamnova_surface import Surface  # noqa: E402

SLUG, PREFIX = "camera-tier-04-v9", "CAM04v9"
Z0, ZT, LY, LZ = 0.0, 1.50, 0.24, 0.72          # the approved camera's foot, body top and lens axis
SEAM_Z, SEAM_W = 1.14, 0.022                    # the line under the top cover


def lined(paint, test):
    """A paint with its panel lines dark: `test(centre)` says whether a face lies in a line."""
    return lambda co, n, c: kit.cell_uv(DARK, 0.5) if test(c) else paint(co, n, c)


# --------------------------------------------------------------------------- the grip
def grip_plan(front, z, r_out=0.13, r_in=0.17, steps=4):
    """The grip seen from above at height z (a number, or a function of x for a sloped top): square at
    the back where it stands in the body, rounded at the two front corners."""
    zz = z if callable(z) else (lambda x: z)
    y_out, y_in, back = -1.17, -0.50, 0.16
    pts = [(back, y_in), (back, y_out + 0.10), (back + 0.10, y_out)]
    for k in range(steps + 1):                                   # the outer front corner
        a = -math.pi / 2 + (math.pi / 2) * k / steps
        pts.append((front - r_out + r_out * math.cos(a), y_out + r_out + r_out * math.sin(a)))
    for k in range(steps + 1):                                   # the corner beside the lens
        a = (math.pi / 2) * k / steps
        pts.append((front - r_in + r_in * math.cos(a), y_in - r_in + r_in * math.sin(a)))
    return [(x, y, zz(x)) for x, y in pts]


def grip_surface():
    """One moulded grip: the head carries the shutter deck, which falls towards the front; under the
    head the front steps back, so a finger hooks beneath it."""
    deck = lambda x: ZT - 0.08 - 0.13 * max(0.0, x - 0.46) / 0.54            # noqa: E731
    rings = [grip_plan(0.95, Z0 + 0.03), grip_plan(0.95, Z0 + 1.00), grip_plan(1.00, Z0 + 1.07),
             grip_plan(1.00, lambda x: deck(x) - 0.05), grip_plan(0.95, deck, r_out=0.08, r_in=0.12)]
    s = Surface.loft(rings)
    s.face_outwards()
    s.sharp_by_angle(35)            # the corners stay round, the hook stays soft, the edge of the deck is a crisp chamfer
    return s


# --------------------------------------------------------------------------- the body
def body_surface():
    """The approved body block, with one line round it under the top cover."""
    s = Surface(box(-0.46, 0.46, -1.10, 1.10, Z0 + 0.04, ZT, c=0.10, top=0.04, bottom=0.03))
    s.cut_plane((0, 0, SEAM_Z), (0, 0, 1))
    s.groove(s.edges(where=lambda e: all(abs(v.co.z - SEAM_Z) < 1e-4 for v in e.verts)), SEAM_W, 0.02)
    s.sharp_by_angle(40)
    return s


# --------------------------------------------------------------------------- the camera
def cam04():
    c = v1.Thing(SLUG, PREFIX, 2.2)
    add = c.add
    P, P_GRIP = c.t(GRAPHITE, 0.45, 0.95), c.t(RUBBER, 0.25, 0.70)
    P_TRIM, P_KEY, P_EDGE, P_PAD = c.t(ALU, 0.45, 0.85), c.t(ALU, 0.30, 0.70), c.t(STEEL, 0.20, 0.55), c.t(RUBBER, 0.0, 0.35)
    z0, zt, ly, lz = Z0, ZT, LY, LZ

    in_seam = lambda c: abs(c.z - SEAM_Z) <= SEAM_W / 2 + 0.003                              # noqa: E731
    body = c.body("Body", body_surface()._finished(), lined(P, in_seam))
    add("Body_Dark", DARK, box(-0.42, 0.42, -1.06, 1.06, z0, z0 + 0.06, c=0.09))                 # the base plate: a dark line under the body

    grip = c.body("Grip", grip_surface()._finished(), P_GRIP)
    grip.seat("Grip_Pad", FX, 0.95, cutrect(-0.855, z0 + 0.55, 0.34, 0.78, 0.06), P_PAD,
              slots=[rect(-0.855, z0 + 0.55 + dz, 0.20, 0.08) for dz in (-0.24, -0.08, 0.08, 0.24)], sdepth=0.03)
    grip.seat("Card_Door", FA, 1.17, cutrect(0.54, z0 + 0.64, 0.32, 0.76, 0.05), P_PAD, slots=[rect(0.54, z0 + 0.90, 0.16, 0.08)], sdepth=0.025)

    hump = c.body("Prism", slab([(-0.50, zt - 0.03), (0.72, zt - 0.03), (0.72, zt + 0.30), (0.46, zt + 0.56), (-0.50, zt + 0.56)], ly - 0.44, ly + 0.44), P)   # the approved housing, as it is
    badge(hump, FX, 0.72, ly, zt + 0.13, P_TRIM)
    add("Metal_Light", P_TRIM, bench.plate(UP, rect(-0.12, ly, 0.40, 0.36), zt + 0.55, zt + 0.575, 0.010),          # the hot shoe: a plate,
        *[box(-0.32, 0.08, ly + s * 0.18 - 0.035, ly + s * 0.18 + 0.035, zt + 0.57, zt + 0.60, e=0.012) for s in (-1, 1)],   # its two rails
        box(0.03, 0.08, ly - 0.15, ly + 0.15, zt + 0.57, zt + 0.60, e=0.012))                                         # and the stop at the front
    add("Lens_Mount", P_TRIM, lathe(FX, ly, lz, [(0.72, 0.44), (0.72, 0.53), (0.69, 0.56)], sides=32))
    add("Grip", c.t(RUBBER, 0.10, 0.50), ring(FK, cutrect(-ly, zt + 0.27, 0.56, 0.40, 0.07), cutrect(-ly, zt + 0.27, 0.34, 0.20, 0.025), 0.48, 0.64))
    add("Lens_Glass", glass(zt, zt + 0.5), prism(FK, rect(-ly, zt + 0.27, 0.36, 0.22), 0.49, 0.54))
    dial(c, "Dials", P_EDGE, UP, -0.04, 0.89, zt, 0.19, 0.14, n=10, cap=P_TRIM)

    # the shutter button, on the sloped deck of the grip
    n = Vector((0.13, 0.0, 0.54)).normalized()
    sx, sy = 0.74, -0.84
    deck = Frame((sx, sy, zt - 0.08 - 0.13 * (sx - 0.46) / 0.54), tuple(n), up=(0, 1, 0))
    add("Metal_Light", P_TRIM, disc(deck, 0, 0, -0.01, 0.035, 0.17))
    add("Buttons", P_KEY, knob(deck, 0, 0, 0.035, 0.12, 0.08))

    add("Buttons", P_KEY, knob(FX, 0.94, z0 + 0.26, 0.46, 0.09, 0.06, 12),
        disc(FK, 0.80, z0 + 0.52, 0.46, 0.49, 0.16), knob(FK, 0.80, z0 + 0.52, 0.49, 0.07, 0.035, 12),
        knob(FK, 0.80, z0 + 0.20, 0.46, 0.08, 0.045, 12), knob(FK, 0.80, z0 + 0.86, 0.46, 0.08, 0.045, 12))
    screen(c, body, FK, 0.46, -0.16, z0 + 0.60, 1.30, 0.86, z0, zt, ui="info")
    body.seat("Grip_Pad", FK, 0.46, cutrect(0.80, zt - 0.17, 0.36, 0.20, 0.04), P_PAD, slots=[rect(0.80 + dx, zt - 0.17, 0.08, 0.12) for dx in (-0.08, 0.08)], sdepth=0.025)
    body.seat("Ports", FF, 1.10, cutrect(0.0, z0 + 0.62, 0.52, 0.76, 0.05), P_PAD, slots=[rect(0.0, z0 + 0.90, 0.20, 0.08)], sdepth=0.025)
    for fr in (FA, FF):                                                                             # strap lugs: a block with an eye
        add("Metal_Light", None, bench.sunk(fr, cutrect(0.0, zt - 0.18, 0.18, 0.20, 0.03), 1.09, 1.22, [rect(0.0, zt - 0.18, 0.07, 0.11)], 0.012, P_TRIM, depth=0.05))
    add("Accent", kit.flat(SKY, 0.55), knob(FX, -0.30, zt - 0.20, 0.46, 0.07, 0.04, 12))

    bt = lambda cell, lo, hi: kit.tone(cell, lz - 0.7, lz + 0.7, lo, hi, 0.0)                      # noqa: E731
    ct.lens(c, ly, lz, 0.56, [(0.16, 0.62, bt(GRAPHITE, 0.0, 0.40), "plain"), (0.36, 0.67, bt(RUBBER, 0.10, 0.55), "ribs"), (0.08, 0.64, bt(ALU, 0.55, 1.0), "ring"),
                              (0.20, 0.61, bt(GRAPHITE, 0.0, 0.40), "plain"), (0.07, 0.635, bt(SKY, 0.20, 0.75), "ring"), (0.12, 0.60, bt(GRAPHITE, 0.0, 0.40), "plain")], rim=0.16, glass=0.64, sides=32)
    return c.done()


# --------------------------------------------------------------------------- building, export
def build():
    """Build the camera at the origin, at the approved build's scale. Returns its triangle count."""
    tris = ct._build(cam04())
    bpy.context.view_layer.update()
    return tris


def objects():
    return list(bpy.data.collections[f"JamNova_{SLUG}"].objects)


def export():
    return ct.common.export_raw(SLUG)
