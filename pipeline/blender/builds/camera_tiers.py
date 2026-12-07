"""JamNova camera tiers: ten progression cameras, each with its own stand, in the approved style.

    camera-tier-01 .. 03   consumer: a disposable film camera, a compact digital, an instant camera
    camera-tier-04 .. 07   photography: an entry DSLR, a pro DSLR with grip and flash, a pro body on a
                           long telephoto, a medium-format studio camera
    camera-tier-08 .. 10   cinema: a compact cinema camera, a rigged production camera, a film-magazine flagship
    camera-stand-01 .. 10  the stand each one sits on: a post, small tripods, photo tripods, a gimbal head,
                           a studio column, video tripods, a dolly with a geared head

Run in the live Blender (started with `bin/jamnova blender`):

    import sys, importlib
    sys.path.insert(0, "<JamNova>/pipeline/blender/builds")
    import camera_tiers; importlib.reload(camera_tiers)
    camera_tiers.build(4)          # camera 4 and its stand, each in its own collection, placed in the grid
    camera_tiers.build_all()

Brief (ART_STYLE C37): "10 cameras, each progressively more valuable, sophisticated and geometrically
complex than the previous one", in "the artistic framework, modelling utilities and stylistic decisions
we established for the final PC assets"; "Each camera needs to be able to sit on a stand, so also model
a stand for each." References: `art/references/user/camera-tiers/` (six images: tiers 1, 2, 3, 4, 8, 9).

The grammar is the benchmark's (`gaming_pc_hs_v3.py`) as the PC tiers applied it (`pc_tiers_v2.py`); both
are imported read-only and not edited:

- structure is angular: every body, grip, handle, plate and bracket is a sharp planar block with a
  narrow folded chamfer; no bulge, no rounded plan corner;
- function is round: lenses, dials, buttons, rods, tubes, wheels, at the benchmark's side counts
  (24 for a lens, 16 or 12 for a knob, 6 for a bolt);
- parts sit in the form: screens, panels, flashes and badges are plates in pockets with a seam; vents
  and marks are sunk into one-piece plates;
- colour as value steps from one atlas (the PC tiers' atlas with a yellow and a lens-glass swatch:
  `camera_tiers_atlas.py`), each part a narrow stretch of one swatch;
- no real branding: every camera carries the same invented mark, two slanted bars on a small plate.

Every camera is authored at the PC's size and built at its SCALE, lens towards +X, the operator's
left (the show side) towards -Y, its mounting face on z = 0. Each stand's top plate is at HEIGHT[n].
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import desk_set_common as common  # noqa: E402  (not reloaded here: LESSONS rule 45)
from desk_set_common import (ALU, CAPS, CYAN, DARK, FRAMES, RUBBER, SHELL, STEEL, Asset, Frame, UP, along, at,  # noqa: E402
                             cell_uv, chamfer, cut, cutrect, inset, kit, lathe, ngon, prism, rect, ring)
import gaming_pc_hs_v3 as bench  # noqa: E402  (read only: plates, sunk plates, slanted slots)
import pc_tiers_v2 as tiers      # noqa: E402  (read only: sunk_into, louvres, vertical)

SCALE, EDGE = bench.SCALE, bench.EDGE
vertical = tiers.vertical

FA = Frame((0, 0, 0), (0, -1, 0))               # the show side:  p(x, z, depth towards -Y)
FF = Frame((0, 0, 0), (0, 1, 0))                # the far side:   p(-x, z, depth towards +Y)
FX = Frame((0, 0, 0), (1, 0, 0))                # the front:      p(y, z, depth towards +X)
FK = Frame((0, 0, 0), (-1, 0, 0))               # the back:       p(-y, z, depth towards -X)

# --------------------------------------------------------------------------- colour
ATLAS = os.path.join(common.ROOT, "assets", "textures", "camera-tiers", "camera-tiers-atlas.png")
YELLOW, GLASS = (0, 1), (5, 2)                  # the two swatches painted for the cameras
GREEN, WHITE, MAGENTA, GOLD = (0, 2), (1, 2), (3, 2), (4, 2)
OLDGREY, OLDGREY_DARK, OFFWHITE, BLACK, RED, BLUE = [(c, 1) for c in range(2, 8)]


def skin():
    mat = bpy.data.materials.get("JamNova_CameraTiers")
    if mat is None:
        mat = kit.atlas_material("JamNova_CameraTiers", bpy.data.images.load(ATLAS, check_existing=True))
    return mat


# --------------------------------------------------------------------------- shapes
def box(x0, x1, y0, y1, z0, z1, c=0.0, e=EDGE, top=0.0, bottom=0.0):
    """A sharp block: plan corners cut by c, vertical corners folded by e, optional chamfer round the top or foot."""
    cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    bm = prism(UP, cutrect(cx, cy, w, h, c) if c else rect(cx, cy, w, h), z0, z1)
    if e:
        chamfer(bm, width=e, where=vertical)
    if top:
        chamfer(bm, width=top, where=at(UP, z1))
    if bottom:
        chamfer(bm, width=bottom, where=at(UP, z0))
    return bm


def slab(outline, y0, y1, e=EDGE):
    """A side profile (x, z) extruded across the camera, every edge folded by e."""
    bm = prism(FA, outline, -y1, -y0)
    return chamfer(bm, width=e) if e else bm


def knob(fr, x, y, d, r, h, sides=16, lip=0.02):
    """A turned button or dial standing h off depth d; its lip stays narrow for its size."""
    lip = min(lip, r * 0.14, h * 0.4)
    return lathe(fr, x, y, [(r, d), (r, d + h - lip), (r - lip, d + h), (0.0, d + h)], sides=sides)


def disc(fr, x, y, d0, d1, r, sides=16):
    return lathe(fr, x, y, [(r, d0), (r, d1)], sides=sides)


def rod(p0, p1, r, sides=12):
    """A straight round bar between two points, capped."""
    p0, p1 = Vector(p0), Vector(p1)
    n = (p1 - p0).normalized()
    a = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
    right = a.cross(n).normalized()
    return lathe(Frame(tuple(p0), tuple(n), up=tuple(n.cross(right))), 0, 0, [(r, 0.0), (r, (p1 - p0).length)], sides=sides)


def tube(p0, p1, r, sides=10):
    """A rod whose ends are buried: shaded smooth, as the benchmark's tubes."""
    return common.soft(rod(p0, p1, r, sides))


# --------------------------------------------------------------------------- an asset and the solids parts sit in
class Body:
    """A solid that parts sit in. Pockets are collected and cut in one pass; their floors and walls are dark."""

    def __init__(self, owner, group, bm, paint):
        self.owner, self.group, self.bm, self.paint, self.holes, self.pockets = owner, group, bm, paint, [], []

    def pocket(self, fr, face, outline, depth=0.05, out=0.3):
        self.holes.append(prism(fr, outline, face - depth, face + out))
        xs, ys = [p[0] for p in outline], [p[1] for p in outline]
        self.pockets.append((fr, face, min(xs) - 0.005, max(xs) + 0.005, min(ys) - 0.005, max(ys) + 0.005, depth))

    def seat(self, group, fr, face, outline, paint, slots=None, depth=0.05, proud=0.015, width=0.012, sdepth=0.035, out=0.3):
        """A plate in a pocket with a seam all round (the benchmark's plates); with slots, one piece with the slots sunk in."""
        self.pocket(fr, face, inset(outline, -0.02), depth, out)
        d0, d1 = face - depth - 0.01, face + proud
        if slots:
            self.owner.add(group, None, bench.sunk(fr, outline, d0, d1, slots, width, paint, depth=sdepth))
        else:
            self.owner.add(group, paint, bench.plate(fr, outline, d0, d1, width))

    def line(self, group, fr, face, cx, cy, w, h, paint):
        """A strip lying in a groove cut for it (the benchmark's light lines; here also trim)."""
        self.pocket(fr, face, rect(cx, cy, w, h), 0.035)
        self.owner.add(group, paint, prism(fr, rect(cx, cy, w - 0.04, h - 0.04), face - 0.025, face + 0.004))

    def close(self):
        bm = cut(self.bm, bench.pieces(*self.holes)) if self.holes else self.bm
        pockets, paint = self.pockets, self.paint

        def uv(co, n, c):
            for fr, face, x0, x1, y0, y1, depth in pockets:
                rel = c - fr.o
                if face - depth - 0.01 < rel.dot(fr.n) < face - 0.004 and x0 < rel.dot(fr.r) < x1 and y0 < rel.dot(fr.u) < y1:
                    return cell_uv(DARK, 0.5)
            return paint(co, n, c)
        self.owner.add(self.group, uv, bm)


class Thing:
    """One asset being drawn: a camera or a stand."""

    def __init__(self, slug, prefix, top):
        self.a = Asset(slug, prefix)
        self.add, self.top, self.bodies, self.shift = self.a.add, top, [], (0.0, 0.0, 0.0)

    def t(self, cell, lo, hi, top=0.10):
        """Mapped by height over the whole asset, so separate pieces share one fall of light."""
        return kit.tone(cell, 0.0, self.top, lo, hi, top)

    def body(self, group, bm, paint):
        self.bodies.append(Body(self, group, bm, paint))
        return self.bodies[-1]

    def done(self):
        for b in self.bodies:
            b.close()
        return self


def Cam(n, top):
    return Thing(f"camera-tier-{n:02d}", f"CAM{n:02d}", top)


def badge(body, fr, face, cx, cz, paint, out=0.3):
    """The invented mark every camera carries: two slanted bars sunk into a small plate."""
    body.seat("Badge", fr, face, cutrect(cx, cz, 0.46, 0.22, 0.04), paint,
              slots=[bench.slanted(cx - 0.11, cz, 0.06, 0.10), bench.slanted(cx + 0.11, cz, 0.06, 0.10)], out=out, sdepth=0.03)


def lens(c, y, z, x, stages, rim=0.14, glass=0.62, sides=24):
    """A lens along +X from x. stages: [(length, radius or (r0, r1), paint, kind)], kind "plain", "grip"
    (raised bands), "gear" (a 12-sided ring, as a cine lens's), "ring" (a thin trim ring).
    It ends in a hollow front: a rim, a dark throat and coated glass. Returns the x of the front."""
    paint = None
    for length, r, paint, kind in stages:
        r0, r1 = r if isinstance(r, tuple) else (r, r)
        lip = min(0.025, length / 3)
        if kind == "grip":
            n = max(1, int(length / 0.25))
            w = length / (2 * n + 1)
            prof = [(r0 - 0.03, x)]
            for k in range(n):
                a = x + w * (2 * k + 1)
                prof += [(r0 - 0.03, a), (r0, a), (r0, a + w), (r0 - 0.03, a + w)]
            prof += [(r0 - 0.03, x + length)]
        else:
            prof = [(r0, x), (r1, x + length - lip), (r1 - lip, x + length)]
        c.add("Lens_Rings" if kind in ("ring", "gear") else "Lens_Barrel", paint, lathe(FX, y, z, prof, sides=sides))
        if kind == "gear":
            c.add("Lens_Rings", kit.tone(STEEL, z - r0, z + r0, 0.40, 0.80, 0.0), lathe(FX, y, z, [(r0 + 0.05, x + 0.04), (r0 + 0.05, x + length - 0.04)], sides=12))
        x += length
    R = r1
    c.add("Lens_Barrel", paint, ring(FX, ngon(y, z, R, sides), ngon(y, z, R - 0.06, sides), x - 0.02, x + rim))
    g, f = glass * R, x + max(rim - 0.09, 0.035)
    c.add("Body_Dark", DARK, lathe(FX, y, z, [(R - 0.05, x - 0.055), (R - 0.05, f)], sides=sides))
    c.add("Lens_Glass", kit.tone(GLASS, z - g, z + g, 0.10, 0.95, 0.0), lathe(FX, y, z, [(g, f - 0.02), (g, f + 0.02), (g * 0.6, f + 0.05), (0.0, f + 0.06)], sides=sides))
    return x + rim


def glass(lo, hi):
    return kit.tone(GLASS, lo, hi, 0.12, 0.70, 0.0)


# --------------------------------------------------------------------------- 1: disposable film camera
def cam01():
    """Tier 1. A single-use film camera: a black plastic shell in a yellow card sleeve. Structure: shell and
    sleeve. Function: a fixed lens, a flash, a viewfinder, a wind wheel. Identity: the yellow sleeve."""
    c = Cam(1, 1.10)
    add = c.add
    shell = c.body("Body", box(-0.28, 0.28, -0.95, 0.95, 0.0, 1.05, c=0.08), c.t(BLACK, 0.55, 0.95))
    sleeve = c.body("Sleeve", box(-0.305, 0.305, -0.60, 0.34, 0.03, 1.075, e=0.02), c.t(YELLOW, 0.55, 1.0))
    sleeve.seat("Body_Dark", FX, 0.305, cutrect(-0.22, 0.50, 0.66, 0.58, 0.12), c.t(BLACK, 0.30, 0.65))
    sleeve.line("Stripe", FX, 0.305, -0.13, 0.11, 0.80, 0.12, c.t(RED, 0.45, 0.85))
    sleeve.seat("Label", FK, 0.305, cutrect(0.13, 0.45, 0.66, 0.52, 0.04), c.t(OFFWHITE, 0.55, 1.0), slots=[rect(0.13, 0.45 + dz, 0.46, 0.07) for dz in (-0.14, 0.0, 0.14)], sdepth=0.02)
    lens(c, -0.22, 0.50, 0.32, [(0.06, 0.25, kit.flat(RUBBER, 0.6), "plain"), (0.10, 0.19, kit.flat(RUBBER, 0.8), "plain")], rim=0.10, glass=0.55, sides=16)
    sleeve.seat("Lens_Glass", FX, 0.305, rect(0.13, 0.92, 0.26, 0.17), glass(0.82, 1.02))
    sleeve.seat("Lens_Glass", FK, 0.305, rect(-0.13, 0.92, 0.26, 0.17), glass(0.82, 1.02))
    shell.seat("Flash", FX, 0.28, cutrect(0.61, 0.80, 0.40, 0.24, 0.04), kit.flat(WHITE, 0.85))
    badge(shell, FX, 0.28, 0.61, 0.40, c.t(RED, 0.40, 0.80))
    for z in (0.34, 0.52, 0.70):                                                    # finger grooves on the grip end
        shell.pocket(FX, 0.28, rect(-0.755, z, 0.18, 0.08), 0.035)
    add("Buttons", kit.flat(RUBBER, 0.75, 0.15), knob(UP, 0.0, -0.40, 1.075, 0.12, 0.06))
    sleeve.seat("Lens_Glass", UP, 1.075, rect(0.0, 0.10, 0.18, 0.20), glass(0.0, 1.0))
    add("Wheel", kit.flat(RUBBER, 0.85, 0.2), disc(FK, -0.68, 0.84, 0.26, 0.345, 0.17, 12))      # the wind wheel
    return c.done()


# --------------------------------------------------------------------------- 2: compact digital
def cam02():
    """Tier 2. A pocket digital camera. Structure: a slim silver slab. Function: a three-stage telescoping
    zoom, a flash, a rear screen. Identity: brushed silver and the stepped lens."""
    c = Cam(2, 1.10)
    add = c.add
    body = c.body("Body", box(-0.21, 0.21, -0.90, 0.90, 0.0, 1.05, c=0.07), c.t(OLDGREY, 0.40, 0.95))
    ly, lz = 0.14, 0.47
    bt = lambda cell, lo, hi: kit.tone(cell, lz - 0.45, lz + 0.45, lo, hi, 0.0)                    # noqa: E731
    lens(c, ly, lz, 0.21, [(0.05, 0.40, bt(ALU, 0.65, 1.0), "ring"), (0.13, 0.35, bt(STEEL, 0.45, 0.85), "plain"),
                           (0.12, 0.30, bt(STEEL, 0.55, 0.95), "plain"), (0.10, 0.25, bt(STEEL, 0.45, 0.85), "plain")], rim=0.10, glass=0.50)
    body.seat("Flash", FX, 0.21, cutrect(0.62, 0.90, 0.36, 0.14, 0.03), kit.flat(WHITE, 0.85))
    add("Body_Dark", DARK, knob(FX, -0.40, 0.88, 0.21, 0.06, 0.03, sides=12))
    badge(body, FX, 0.21, -0.60, 0.47, c.t(STEEL, 0.30, 0.60))
    add("Metal_Light", kit.flat(ALU, 0.9, 0.1), disc(UP, 0.0, -0.55, 1.05, 1.075, 0.17), knob(UP, 0.0, -0.55, 1.075, 0.11, 0.05))
    body.seat("Buttons", UP, 1.05, rect(0.0, -0.12, 0.14, 0.24), c.t(STEEL, 0.30, 0.60))
    body.seat("Screen", FK, 0.21, rect(0.20, 0.52, 1.14, 0.80), glass(0.1, 0.95))
    add("Buttons", c.t(STEEL, 0.30, 0.60), knob(FK, -0.63, 0.80, 0.21, 0.07, 0.035, 12), knob(FK, -0.63, 0.24, 0.21, 0.07, 0.035, 12),
        disc(FK, -0.63, 0.52, 0.21, 0.235, 0.15), knob(FK, -0.63, 0.52, 0.235, 0.07, 0.03, 12))
    add("Metal_Light", kit.flat(ALU, 0.8), box(-0.07, 0.07, 0.89, 0.98, 0.62, 0.80, e=0.02))    # strap lug
    return c.done()


# --------------------------------------------------------------------------- 3: instant camera
def cam03():
    """Tier 3. An instant-print camera. Structure: a white hood over a black film base, its back falling away.
    Function: a big fixed lens, a flash, a viewfinder, a red shutter button, the print slot. Identity: white
    over black, and a stripe of the spectrum over the top."""
    c = Cam(3, 1.75)
    add = c.add
    base = c.body("Body_Dark", box(-0.95, 0.95, -0.95, 0.95, 0.0, 0.42, e=0.03), c.t(BLACK, 0.50, 0.90))
    base.seat("Body_Dark", FX, 0.95, rect(0, 0.21, 1.50, 0.22), c.t(BLACK, 0.25, 0.50), slots=[rect(0, 0.21, 1.36, 0.09)])
    hood = c.body("Body", slab([(-0.95, 0.42), (0.95, 0.42), (0.95, 0.78), (0.62, 0.88), (0.62, 1.66), (-0.20, 1.66), (-0.95, 0.98)], -0.95, 0.95, 0.03),
                  c.t(OFFWHITE, 0.55, 1.0))
    bt = lambda cell, lo, hi: kit.tone(cell, 0.7, 1.7, lo, hi, 0.0)                                # noqa: E731
    lens(c, 0.0, 1.27, 0.62, [(0.08, 0.36, bt(BLACK, 0.40, 0.80), "plain"), (0.18, 0.31, bt(BLACK, 0.55, 0.95), "grip")], rim=0.12, glass=0.60)
    hood.seat("Flash", FX, 0.62, ngon(-0.66, 1.40, 0.19, 16), kit.flat(WHITE, 0.9))
    hood.seat("Lens_Glass", FX, 0.62, cutrect(0.64, 1.41, 0.32, 0.32, 0.06), glass(1.2, 1.65))
    hood.seat("Body_Dark", FX, 0.62, rect(0.64, 1.06, 0.30, 0.10), kit.flat(DARK, 0.6))
    add("Accent", kit.flat(RED, 0.65, 0.2), knob(FX, -0.66, 1.05, 0.62, 0.115, 0.05))
    badge(hood, FX, 0.95, -0.55, 0.60, c.t(ALU, 0.45, 0.85))
    hood.pocket(UP, 1.66, rect(0.21, 0.0, 0.70, 0.14), 0.035)
    add("Stripe", along((1, 0, 0), -0.12, 0.54, 0.0, 1.0, facing=(0, 0, 1)), prism(UP, rect(0.21, 0.0, 0.66, 0.10), 1.635, 1.664))
    add("Body_Dark", c.t(BLACK, 0.50, 0.90), box(-0.64, -0.30, 0.44, 0.76, 1.24, 1.60, e=0.02))   # the eyepiece
    return c.done()


# --------------------------------------------------------------------------- 4 to 6: the reflex cameras
def dslr(c, z0, pro=False):
    """A reflex body standing on z0: the block, the hand grip, the prism housing over the mount, dial, shoe,
    eyepiece and rear screen. Returns the lens axis (y, z) and the height of the hot shoe."""
    add = c.add
    P, P_GRIP, P_ALU = c.t(BLACK, 0.55, 0.95), c.t(RUBBER, 0.25, 0.60), c.t(ALU, 0.45, 0.85)
    zt, ly = z0 + 1.40, 0.08
    lz = z0 + 0.64
    body = c.body("Body", box(-0.42, 0.42, -1.05, 1.05, z0, zt, c=0.10, top=0.04), P)
    add("Grip", P_GRIP, box(0.20, 0.84, -1.09, -0.52, z0 + 0.03, zt - 0.10, c=0.10, top=0.05))
    hump = c.body("Body", slab([(-0.46, zt - 0.03), (0.60, zt - 0.03), (0.60, zt + 0.28), (0.38, zt + 0.50), (-0.46, zt + 0.50)], -0.38, 0.38), P)
    badge(hump, FX, 0.60, 0.0, zt + 0.125, P_ALU)
    add("Metal_Light", P_ALU, bench.plate(UP, rect(-0.10, 0.0, 0.36, 0.34), zt + 0.49, zt + 0.535, 0.012),
        lathe(FX, ly, lz, [(0.62, 0.40), (0.62, 0.47), (0.59, 0.50)], sides=24), knob(UP, 0.66, -0.80, zt - 0.10, 0.10, 0.05))
    add("Grip", P_GRIP, ring(FK, rect(0, zt + 0.24, 0.50, 0.36), rect(0, zt + 0.24, 0.30, 0.18), 0.44, 0.58))
    add("Lens_Glass", glass(zt, zt + 0.5), prism(FK, rect(0, zt + 0.24, 0.32, 0.20), 0.45, 0.50))
    add("Metal_Dark", c.t(STEEL, 0.30, 0.65), knob(UP, -0.05, 0.72, zt, 0.19, 0.13, sides=12), knob(FX, ly + 0.74, lz - 0.10, 0.42, 0.08, 0.05, 12),
        *[knob(FK, -0.80, z0 + dz, 0.42, r, 0.04, 12) for dz, r in ((0.98, 0.07), (0.66, 0.13), (0.34, 0.07))])
    body.seat("Screen", FK, 0.42, rect(0.14, z0 + 0.62, 1.20, 0.80), glass(z0, zt))
    add("Metal_Light", P_ALU, *[box(-0.08, 0.08, y, y + 0.09, zt - 0.24, zt - 0.08, e=0.02) for y in (-1.13, 1.04)])
    if pro:
        body.seat("Screen", UP, zt, rect(-0.04, -0.70, 0.44, 0.40), glass(-0.3, 0.3))
        add("Accent", kit.flat(RED, 0.6), knob(FX, -0.30, zt - 0.20, 0.42, 0.06, 0.03, 12))
    return ly, lz, zt + 0.535


def cam04():
    """Tier 4. An entry reflex camera with its kit zoom. Structure: body, grip and prism housing. Function:
    the first interchangeable lens, with a focus ring. Identity: the classic reflex outline."""
    c = Cam(4, 2.0)
    ly, lz, _ = dslr(c, 0.0)
    bt = lambda cell, lo, hi: kit.tone(cell, lz - 0.6, lz + 0.6, lo, hi, 0.0)                      # noqa: E731
    lens(c, ly, lz, 0.50, [(0.16, 0.54, bt(BLACK, 0.50, 0.90), "plain"), (0.34, 0.57, bt(RUBBER, 0.35, 0.75), "grip"),
                           (0.08, 0.53, bt(ALU, 0.50, 0.95), "ring"), (0.26, 0.51, bt(BLACK, 0.55, 0.95), "plain")], rim=0.14)
    return c.done()


def cam05():
    """Tier 5. A professional reflex outfit. Structure: the body on a battery grip, a flash gun in the shoe.
    Function: a fast zoom with two grip rings and a hood. Identity: tall, with the flash head over the lens."""
    c = Cam(5, 4.0)
    add = c.add
    P, P_GRIP = c.t(BLACK, 0.55, 0.95), c.t(RUBBER, 0.25, 0.60)
    add("Body", P, box(-0.40, 0.40, -1.03, 1.03, 0.0, 0.60, c=0.10))
    add("Body_Dark", DARK, box(-0.36, 0.36, -0.99, 0.99, 0.57, 0.69, e=0.0))
    add("Grip", P_GRIP, box(0.20, 0.80, -1.07, -0.50, 0.03, 0.56, c=0.08))
    ly, lz, zs = dslr(c, 0.66, pro=True)
    bt = lambda cell, lo, hi: kit.tone(cell, lz - 0.7, lz + 0.7, lo, hi, 0.0)                      # noqa: E731
    xf = lens(c, ly, lz, 0.50, [(0.14, 0.58, bt(BLACK, 0.50, 0.90), "plain"), (0.40, 0.63, bt(RUBBER, 0.35, 0.75), "grip"),
                                (0.08, 0.60, bt(GOLD, 0.45, 0.90), "ring"), (0.30, 0.60, bt(BLACK, 0.55, 0.95), "plain"),
                                (0.30, 0.65, bt(RUBBER, 0.35, 0.75), "grip")], rim=0.14)
    add("Lens_Hood", bt(BLACK, 0.40, 0.80), chamfer(ring(FX, ngon(ly, lz, 0.76, 24), ngon(ly, lz, 0.70, 24), xf - 0.12, xf + 0.34), width=0.02, where=at(FX, xf + 0.34)),
        ring(FX, ngon(ly, lz, 0.71, 24), ngon(ly, lz, 0.63, 24), xf - 0.095, xf - 0.04))
    # ---- the flash gun: a foot in the shoe, a body, a neck, a head with its diffuser seated in the front
    add("Metal_Dark", c.t(STEEL, 0.30, 0.65), box(-0.24, 0.04, -0.15, 0.15, zs - 0.01, zs + 0.12, e=0.02))
    gun = c.body("Flash_Body", box(-0.40, 0.10, -0.34, 0.34, zs + 0.10, zs + 0.82, c=0.06), P)
    gun.seat("Accent", FX, 0.10, rect(0, zs + 0.40, 0.44, 0.26), c.t(RED, 0.10, 0.35))
    gun.seat("Screen", FK, 0.40, rect(0, zs + 0.50, 0.46, 0.30), glass(zs, zs + 1.0))
    add("Body_Dark", DARK, box(-0.28, 0.02, -0.22, 0.22, zs + 0.80, zs + 0.90, e=0.0))
    head = c.body("Flash_Body", box(-0.34, 0.42, -0.44, 0.44, zs + 0.88, zs + 1.38, c=0.06, top=0.04), P)
    head.seat("Flash", FX, 0.42, cutrect(0, zs + 1.13, 0.72, 0.36, 0.05), kit.flat(WHITE, 0.85), slots=[rect(0, zs + 1.13 + dz, 0.56, 0.08) for dz in (-0.08, 0.08)], sdepth=0.02)
    return c.done()


def cam06():
    """Tier 6. A sports photographer's rig. Structure: a pro body hung on a long telephoto, carried by the
    lens's own foot. Function: the lens, with collar, focus ring and deep hood. Identity: the long white barrel."""
    c = Cam(6, 2.4)
    add = c.add
    c.shift = (-1.55, -0.08, 0.0)                                                     # the foot, not the body, stands on the stand
    ly, lz, _ = dslr(c, 0.33, pro=True)
    wt = lambda lo, hi: kit.tone(OFFWHITE, lz - 0.85, lz + 0.85, lo, hi, 0.0)                      # noqa: E731
    bt = lambda cell, lo, hi: kit.tone(cell, lz - 0.85, lz + 0.85, lo, hi, 0.0)                    # noqa: E731
    xf = lens(c, ly, lz, 0.50, [(0.12, 0.52, bt(ALU, 0.45, 0.90), "ring"), (0.58, 0.50, wt(0.55, 1.0), "plain"), (0.26, 0.60, bt(BLACK, 0.45, 0.85), "plain"),
                                (0.50, 0.56, bt(RUBBER, 0.35, 0.75), "grip"), (0.08, 0.58, bt(GOLD, 0.45, 0.90), "ring"),
                                (0.50, (0.56, 0.76), wt(0.55, 1.0), "plain"), (0.40, 0.78, wt(0.55, 1.0), "plain")], rim=0.14, glass=0.70)
    add("Lens_Hood", bt(BLACK, 0.40, 0.80), chamfer(ring(FX, ngon(ly, lz, 0.88, 24), ngon(ly, lz, 0.82, 24), xf - 0.14, xf + 0.52), width=0.02, where=at(FX, xf + 0.52)),
        ring(FX, ngon(ly, lz, 0.83, 24), ngon(ly, lz, 0.76, 24), xf - 0.11, xf - 0.05))
    add("Metal_Dark", c.t(STEEL, 0.30, 0.65), box(1.26, 1.44, ly - 0.13, ly + 0.13, 0.08, lz - 0.50, e=0.03), box(1.05, 2.05, ly - 0.20, ly + 0.20, 0.0, 0.11, c=0.05),
        knob(FA, 1.35, lz, 0.60 - ly, 0.09, 0.14, 12))
    return c.done()


# --------------------------------------------------------------------------- 7: medium-format studio camera
def cam07():
    """Tier 7. A medium-format studio camera. Structure: a cube of a body with a digital back, a prism finder
    on top and a side grip, each a separate block. Function: a leaf-shutter lens under a square shade, a wind
    crank. Identity: the modular cube, bright metal and black leatherette."""
    c = Cam(7, 2.3)
    add = c.add
    P, P_ALU, P_SKIN = c.t(OLDGREY, 0.30, 0.85), c.t(ALU, 0.45, 0.85), c.t(BLACK, 0.45, 0.85)
    add("Metal_Light", P_ALU, box(-0.70, 0.70, -0.60, 0.60, 0.0, 0.11, c=0.06))
    body = c.body("Body", box(-0.80, 0.80, -0.85, 0.85, 0.08, 1.70, c=0.08, top=0.04), P)
    for fr in (FA, FF):
        body.seat("Grip", fr, 0.85, cutrect(0, 0.89, 1.30, 1.30, 0.10), P_SKIN)
    body.seat("Metal_Light", FX, 0.80, cutrect(0, 0.92, 1.44, 1.38, 0.16), P_ALU)      # its pocket stops short of the top chamfer
    lz = 0.92
    bt = lambda cell, lo, hi: kit.tone(cell, lz - 0.7, lz + 0.7, lo, hi, 0.0)                      # noqa: E731
    xf = lens(c, 0.0, lz, 0.815, [(0.10, 0.66, bt(ALU, 0.50, 0.95), "ring"), (0.36, 0.60, bt(RUBBER, 0.35, 0.75), "grip"), (0.08, 0.63, bt(ALU, 0.50, 0.95), "ring"),
                                  (0.30, 0.58, bt(BLACK, 0.50, 0.90), "plain"), (0.12, 0.64, bt(ALU, 0.50, 0.95), "ring")], rim=0.14)
    P_SHADE = bt(BLACK, 0.40, 0.80)
    add("Lens_Hood", P_SHADE, cut(bench.plate(FX, cutrect(0, lz, 1.50, 1.42, 0.08), xf - 0.13, xf - 0.06, 0.015), lathe(FX, 0, lz, [(0.62, xf - 0.5), (0.62, xf + 0.3)], sides=24)),
        chamfer(ring(FX, rect(0, lz, 1.58, 1.50), rect(0, lz, 1.44, 1.36), xf - 0.23, xf + 0.42), width=0.02, where=at(FX, xf + 0.42)))
    # ---- the grip, the crank, the back, the finder
    add("Grip", P_SKIN, box(-0.35, 0.55, -1.22, -0.83, 0.20, 1.50, c=0.08, top=0.04))
    add("Accent", kit.flat(RED, 0.6, 0.2), knob(UP, 0.32, -1.03, 1.50, 0.10, 0.05))
    add("Metal_Light", P_ALU, disc(FF, 0.0, 0.89, 0.865, 0.94, 0.30, 24), knob(FF, 0.17, 0.89, 0.94, 0.075, 0.15, 12))
    back = c.body("Body_Dark", box(-1.12, -0.78, -0.78, 0.78, 0.14, 1.64, c=0.06), c.t(CAPS, 0.45, 0.85))
    back.seat("Screen", FK, 1.12, rect(0, 0.98, 1.20, 0.92), glass(0.4, 1.5))
    add("Buttons", c.t(STEEL, 0.30, 0.65), *[knob(FK, x, 0.32, 1.12, 0.07, 0.035, 12) for x in (-0.40, 0.0, 0.40)])
    finder = c.body("Body", slab([(-0.74, 1.66), (0.50, 1.66), (0.50, 1.86), (0.20, 2.16), (-0.74, 2.16)], -0.52, 0.52), P)
    badge(finder, FA, 0.52, -0.22, 1.90, P_ALU)
    add("Grip", P_SKIN, ring(FK, rect(0, 1.92, 0.52, 0.36), rect(0, 1.92, 0.32, 0.18), 0.72, 0.94))
    add("Lens_Glass", glass(1.7, 2.2), prism(FK, rect(0, 1.92, 0.34, 0.20), 0.73, 0.78))
    add("Metal_Light", P_ALU, bench.plate(UP, rect(-0.26, 0.0, 0.36, 0.34), 2.15, 2.195, 0.012))
    return c.done()


# --------------------------------------------------------------------------- 8 to 10: what the cinema cameras share
def rods(c, x0, x1, z, sep=0.30, r=0.065):
    """The two support rods under the lens."""
    c.add("Metal_Light", c.t(ALU, 0.50, 0.95), *[rod((x0, y, z), (x1, y, z), r) for y in (-sep, sep)])


def handle(c, x0, xp, x1, z, h=0.44, w=0.22, paint=None, holes=()):
    """A top handle in one piece: two posts (x0 and xp) under a bar that runs on to x1; mounting holes sunk in its top."""
    th = 0.13
    outline = [(x0, z), (x0 + 0.22, z), (x0 + 0.22, z + h - th), (xp - 0.22, z + h - th), (xp - 0.22, z), (xp, z)]
    outline += [(xp, z + h - th), (x1, z + h - th)] if x1 > xp + 0.05 else []
    outline += [(x1, z + h - 0.06), (x1 - 0.06, z + h), (x0 + 0.10, z + h), (x0, z + h - 0.10)]
    bm = chamfer(prism(FA, outline, -w / 2, w / 2), width=0.02)
    if holes:
        c.add("Handle", None, tiers.sunk_into(bm, UP, z + h, [ngon(x, 0.0, 0.055, 8) for x in holes], paint, depth=0.03))
    else:
        c.add("Handle", paint, bm)
    return z + h


def evf(c, x, y, z, arm_to, length=0.86):
    """An electronic viewfinder looking back along the camera: an arm from the handle, a body, a rubber eyecup."""
    P = c.t(BLACK, 0.50, 0.90)
    xb = x - length * 0.6
    c.add("Finder", P, box(xb, x + length * 0.4, y - 0.20, y + 0.20, z - 0.18, z + 0.18, c=0.035),
          box(x - 0.07, x + 0.07, min(y, arm_to), max(y, arm_to), z - 0.02, z + 0.11, e=0.02))
    c.add("Grip", c.t(RUBBER, 0.30, 0.65), ring(FK, ngon(-y, z, 0.25, 16), ngon(-y, z, 0.15, 16), -xb - 0.02, -xb + 0.26))
    c.add("Lens_Glass", glass(z - 0.2, z + 0.2), disc(FK, -y, z, -xb - 0.02, -xb + 0.08, 0.16))
    c.add("Glow_Tally", kit.flat(RED, 0.75), prism(FX, rect(y, z, 0.20, 0.12), x + length * 0.4 - 0.01, x + length * 0.4 + 0.02))


def battery(c, x, z0, z1, w=1.0, t=0.36):
    """A battery brick on the back plate at x: a seam, three charge lights."""
    c.add("Battery", c.t(BLACK, 0.40, 0.80), box(x - t, x - 0.04, -w / 2, w / 2, z0, z1, c=0.04))
    c.add("Body_Dark", DARK, box(x - 0.07, x + 0.01, -w / 2 + 0.07, w / 2 - 0.07, z0 + 0.07, z1 - 0.07, e=0.0))
    c.add("Glow_Status", kit.flat(GREEN, 0.7), *[prism(FA, rect(x - t / 2, z1 - 0.18 - 0.15 * k, 0.10, 0.08), w / 2 - 0.01, w / 2 + 0.02) for k in range(3)])


def antenna(c, x, y, z, h=0.75):
    c.add("Metal_Dark", c.t(RUBBER, 0.40, 0.80), lathe(UP, x, y, [(0.065, z - 0.01), (0.065, z + 0.10), (0.045, z + 0.13), (0.045, z + h), (0.0, z + h + 0.03)], sides=8))


def matte_box(c, y, z, x, w, h, d, top_flag=0.0, side_flags=0.0, hole=0.6):
    """A matte box round the front of the lens: a back plate the lens passes through, the shade, a filter
    stage with its tab, hinged flags."""
    P, P_STAGE = c.t(BLACK, 0.40, 0.80), c.t(STEEL, 0.25, 0.55)
    add = c.add
    add("Matte_Box", P, cut(bench.plate(FX, cutrect(y, z, w - 0.06, h - 0.06, 0.08), x + 0.05, x + 0.135, 0.015), lathe(FX, y, z, [(hole, x - 0.3), (hole, x + 0.5)], sides=24)),
        chamfer(ring(FX, rect(y, z, w, h), rect(y, z, w - 0.14, h - 0.14), x - 0.03, x + d), width=0.02, where=at(FX, x + d)))
    add("Metal_Dark", P_STAGE, ring(FX, rect(y, z, w + 0.09, h + 0.09), rect(y, z, w - 0.05, h - 0.05), x + 0.10, x + 0.30),
        box(x + 0.14, x + 0.26, y - 0.22, y + 0.22, z + h / 2 + 0.02, z + h / 2 + 0.16, e=0.02))
    xa, za = x + d - 0.06, z + h / 2 - 0.01
    if top_flag:
        add("Matte_Box", P, prism(FA, [(xa, za), (xa + top_flag, za + top_flag * 0.55), (xa + top_flag - 0.03, za + top_flag * 0.55 + 0.05), (xa - 0.03, za + 0.05)],
                                  -(y + w / 2 - 0.03), -(y - w / 2 + 0.03)))
        add("Metal_Light", c.t(ALU, 0.50, 0.95), *[knob(fr, sx * xa, za + 0.02, s * y + w / 2 - 0.02, 0.07, 0.10, 12) for fr, sx, s in ((FA, 1, -1), (FF, -1, 1))])
    if side_flags:
        for s in (-1, 1):
            ya = y + s * (w / 2 - 0.01)
            pts = [(xa, ya), (xa + side_flags, ya + s * side_flags * 0.5), (xa + side_flags - 0.03, ya + s * (side_flags * 0.5 + 0.05)), (xa - 0.03, ya + s * 0.05)]
            add("Matte_Box", P, prism(UP, pts[::-1] if s < 0 else pts, z - h / 2 + 0.04, z + h / 2 - 0.04))
    return x + d


def follow_focus(c, x, y, z, zr):
    """A follow focus on the show side: an arm up from the rod, a marked hand wheel."""
    c.add("Metal_Dark", c.t(STEEL, 0.30, 0.65), box(x - 0.09, x + 0.09, y - 0.10, -0.24, zr - 0.09, zr + 0.09, e=0.02), box(x - 0.06, x + 0.06, y - 0.07, y + 0.06, zr + 0.05, z + 0.12, e=0.02))
    c.add("Metal_Dark", c.t(BLACK, 0.45, 0.85), lathe(FA, x, z, [(0.25, -y + 0.08), (0.25, -y + 0.15), (0.21, -y + 0.17), (0.12, -y + 0.17), (0.12, -y + 0.27), (0.0, -y + 0.27)], sides=16))
    c.add("Accent", kit.flat(WHITE, 0.85), ring(FA, ngon(x, z, 0.285, 16), ngon(x, z, 0.20, 16), -y + 0.105, -y + 0.13))


def side_controls(c, body, face, cx, cz, paint, screen=True, w=1.50, h=1.14):
    """The operator's panel on the show side: a plate in its pocket, a small screen sunk into it, a row of
    keys, a jog wheel and the record button."""
    slots = [rect(cx - 0.36, cz + 0.22, 0.62, 0.42)] if screen else [bench.slanted(cx - 0.62 + 0.18 * k, cz + 0.30, 0.07, 0.12) for k in range(4)]
    body.seat("Case_Panels", FA, face, cutrect(cx, cz, w, h, 0.10), paint, slots=slots, width=0.018)
    f = face + 0.015
    if screen:
        c.add("Screen", glass(cz - 0.1, cz + 0.5), prism(FA, rect(cx - 0.36, cz + 0.22, 0.58, 0.38), f - 0.045, f - 0.014))
    c.add("Buttons", c.t(STEEL, 0.25, 0.55), *[bench.plate(FA, rect(cx - 0.60 + 0.16 * k, cz - 0.24, 0.11, 0.11), f - 0.005, f + 0.035, 0.012) for k in range(4)],
          knob(FA, cx + 0.36, cz + 0.22, f - 0.005, 0.16, 0.07, 16))
    c.add("Glow_Record", kit.flat(RED, 0.7, 0.1), knob(FA, cx + 0.36, cz - 0.24, f - 0.005, 0.10, 0.05, 12))
    c.add("Glow_Status", kit.flat(GREEN, 0.7), knob(FA, cx + 0.62, cz + 0.44, f - 0.005, 0.045, 0.025, 8))


def cheese(body, face, cx, cz, w, h, paint, cols=5, rows=3):
    """An accessory plate on the far side: rows of mounting holes sunk into one plate."""
    holes = [ngon(cx + (i - (cols - 1) / 2) * 0.24, cz + (j - (rows - 1) / 2) * 0.24, 0.055, 8) for i in range(cols) for j in range(rows)]
    body.seat("Metal_Dark", FF, face, cutrect(cx, cz, w, h, 0.10), paint, slots=holes, width=0.018, sdepth=0.03)


# --------------------------------------------------------------------------- 8: compact cinema camera
def cam08():
    """Tier 8. A compact digital cinema camera. Structure: a long body on a shoulder block, a top handle, a
    battery on the back, a viewfinder on an arm. Function: a cine prime with a gear ring, two support rods.
    Identity: the first camera you carry on a shoulder."""
    c = Cam(8, 2.4)
    add = c.add
    P, P_PANEL = c.t(CAPS, 0.50, 0.92), c.t(FRAMES, 0.25, 0.50)
    lz = 1.12
    add("Metal_Dark", c.t(STEEL, 0.30, 0.65), box(-0.90, 0.80, -0.42, 0.42, 0.0, 0.14, c=0.06))
    add("Grip", c.t(RUBBER, 0.30, 0.65), box(-0.80, 0.55, -0.50, 0.50, 0.12, 0.45, c=0.10))
    rods(c, 0.30, 2.20, 0.25)
    body = c.body("Body", box(-1.30, 0.70, -0.62, 0.62, 0.42, 1.82, c=0.10, top=0.05), P)
    add("Body", c.t(CAPS, 0.35, 0.70), box(0.66, 0.96, -0.50, 0.50, 0.56, 1.68, c=0.08))
    add("Metal_Light", c.t(ALU, 0.50, 0.95), lathe(FX, 0, lz, [(0.56, 0.94), (0.56, 1.02), (0.53, 1.05)], sides=24))
    bt = lambda cell, lo, hi: kit.tone(cell, lz - 0.8, lz + 0.8, lo, hi, 0.0)                      # noqa: E731
    lens(c, 0.0, lz, 1.05, [(0.12, 0.48, bt(ALU, 0.50, 0.95), "ring"), (0.26, 0.54, bt(BLACK, 0.50, 0.90), "plain"), (0.20, 0.55, bt(BLACK, 0.40, 0.80), "gear"),
                            (0.30, 0.58, bt(RUBBER, 0.35, 0.75), "grip"), (0.08, 0.60, bt(ALU, 0.50, 0.95), "ring"), (0.24, 0.60, bt(BLACK, 0.50, 0.90), "plain"),
                            (0.26, (0.60, 0.74), bt(BLACK, 0.55, 0.95), "plain")], rim=0.16, glass=0.66)
    side_controls(c, body, 0.62, -0.30, 1.25, P_PANEL, screen=False, h=0.90)
    badge(body, FA, 0.62, -0.30, 0.59, c.t(ALU, 0.45, 0.85))
    body.seat("Case_Panels", FF, 0.62, cutrect(0.30, 1.12, 1.50, 1.14, 0.10), P_PANEL, slots=tiers.louvres(0.30, 0.82, 4, 0.90, lean=0.08), width=0.018)
    zt = handle(c, -0.95, 0.45, 0.45, 1.80, paint=c.t(BLACK, 0.50, 0.90), holes=(-0.50, -0.25, 0.0))
    evf(c, 0.34, -0.94, zt - 0.20, arm_to=0.0)
    battery(c, -1.30, 0.52, 1.72)
    return c.done()


# --------------------------------------------------------------------------- 9: production cinema camera
def cam09():
    """Tier 9. A production cinema camera, rigged. Structure: a square body on a dovetail and bridge plate, a
    long handle reaching over the lens, an accessory plate, a battery and a wireless link on the back.
    Function: a cine lens inside a matte box with a flag, a follow focus, a viewfinder on an arm.
    Identity: the matte box, and equipment bolted to every side."""
    c = Cam(9, 2.9)
    add = c.add
    P, P_PANEL, P_BLACK = c.t(OLDGREY_DARK, 0.25, 0.70), c.t(CAPS, 0.40, 0.80), c.t(BLACK, 0.50, 0.90)
    lz = 1.22
    add("Metal_Dark", c.t(STEEL, 0.30, 0.65), box(-0.95, 1.60, -0.34, 0.34, 0.0, 0.14, c=0.05))
    add("Body_Dark", P_BLACK, box(-0.80, 0.92, -0.46, 0.46, 0.12, 0.43, c=0.08))
    rods(c, 0.40, 2.55, 0.27)
    body = c.body("Body", box(-1.00, 0.80, -0.72, 0.72, 0.40, 2.00, c=0.12, top=0.05), P)
    add("Body", c.t(CAPS, 0.40, 0.80), box(0.76, 1.00, -0.58, 0.58, 0.62, 1.82, c=0.08))
    add("Metal_Light", c.t(ALU, 0.50, 0.95), lathe(FX, 0, lz, [(0.58, 0.98), (0.58, 1.06), (0.55, 1.09)], sides=24))
    bt = lambda cell, lo, hi: kit.tone(cell, lz - 0.8, lz + 0.8, lo, hi, 0.0)                      # noqa: E731
    xf = lens(c, 0.0, lz, 1.09, [(0.12, 0.50, bt(ALU, 0.50, 0.95), "ring"), (0.22, 0.56, bt(BLACK, 0.50, 0.90), "plain"), (0.20, 0.57, bt(BLACK, 0.40, 0.80), "gear"),
                                 (0.28, 0.60, bt(RUBBER, 0.35, 0.75), "grip"), (0.20, 0.59, bt(BLACK, 0.40, 0.80), "gear"), (0.08, 0.62, bt(ALU, 0.50, 0.95), "ring"),
                                 (0.30, 0.62, bt(BLACK, 0.55, 0.95), "plain")], rim=0.16, glass=0.66)
    matte_box(c, 0.0, lz, xf - 0.20, 1.90, 1.50, 0.56, top_flag=0.55, hole=0.60)
    add("Metal_Dark", c.t(STEEL, 0.30, 0.65), box(xf - 0.14, xf + 0.08, -0.40, 0.40, 0.19, lz - 0.70, e=0.02))
    follow_focus(c, 1.51, -0.86, lz - 0.30, 0.27)
    side_controls(c, body, 0.72, -0.10, 1.32, P_PANEL, w=1.44)
    badge(body, FA, 0.72, -0.10, 0.56, c.t(ALU, 0.45, 0.85))
    cheese(body, 0.72, 0.10, 1.20, 1.40, 1.14, c.t(STEEL, 0.30, 0.65))
    zt = handle(c, -0.85, 0.62, 1.50, 1.98, paint=P_BLACK, holes=(-0.40, -0.15, 0.10, 0.85, 1.10))
    evf(c, 0.92, -1.06, zt - 0.20, arm_to=0.0)
    battery(c, -1.00, 0.55, 1.80, w=1.12, t=0.42)
    add("Body_Dark", P_BLACK, box(-0.96, -0.46, 0.24, 0.66, 1.98, 2.29, c=0.03))
    antenna(c, -0.71, 0.45, 2.29)
    return c.done()


# --------------------------------------------------------------------------- 10: the flagship
def cam10():
    """Tier 10. The flagship: a large-format studio film camera. Structure: a tall body under a twin-drum
    magazine, two batteries, a monitor on an arm, a wireless link with two aerials. Function: a long zoom with
    three geared rings driven by lens motors, a lens support, a wide matte box with top and side flags.
    Identity: the magazine's two drums, and gold on every trim."""
    c = Cam(10, 3.6)
    add = c.add
    P, P_PANEL, P_BLACK = c.t(CAPS, 0.50, 0.92), c.t(FRAMES, 0.25, 0.50), c.t(BLACK, 0.50, 0.90)
    P_GOLD, P_STEEL = c.t(GOLD, 0.40, 0.90), c.t(STEEL, 0.30, 0.65)
    lz = 1.32
    add("Metal_Dark", P_STEEL, box(-1.10, 2.20, -0.36, 0.36, 0.0, 0.14, c=0.05))
    add("Body_Dark", P_BLACK, box(-0.95, 1.02, -0.50, 0.50, 0.12, 0.46, c=0.08))
    rods(c, 0.50, 3.50, 0.27)
    body = c.body("Body", box(-1.20, 0.90, -0.80, 0.80, 0.43, 2.15, c=0.12, top=0.05), P)
    body.line("Trim_Gold", FA, 0.80, -0.40, 0.60, 1.20, 0.10, P_GOLD)
    body.line("Trim_Gold", FF, 0.80, 0.15, 0.60, 1.70, 0.10, P_GOLD)
    badge(body, FA, 0.80, 0.52, 0.60, P_GOLD)
    add("Body", c.t(CAPS, 0.35, 0.70), box(0.86, 1.10, -0.62, 0.62, 0.66, 1.98, c=0.08))
    add("Trim_Gold", P_GOLD, lathe(FX, 0, lz, [(0.62, 1.08), (0.62, 1.16), (0.59, 1.19)], sides=24))
    bt = lambda cell, lo, hi: kit.tone(cell, lz - 0.9, lz + 0.9, lo, hi, 0.0)                      # noqa: E731
    gears = []
    x, stages = 1.19, [(0.12, 0.52, bt(ALU, 0.50, 0.95), "ring"), (0.30, 0.60, bt(BLACK, 0.50, 0.90), "plain"), (0.22, 0.61, bt(BLACK, 0.40, 0.80), "gear"),
                       (0.36, 0.64, bt(RUBBER, 0.35, 0.75), "grip"), (0.08, 0.66, bt(GOLD, 0.45, 0.90), "ring"), (0.22, 0.63, bt(BLACK, 0.40, 0.80), "gear"),
                       (0.30, 0.66, bt(BLACK, 0.50, 0.90), "plain"), (0.22, 0.65, bt(BLACK, 0.40, 0.80), "gear"), (0.08, 0.68, bt(GOLD, 0.45, 0.90), "ring"),
                       (0.34, (0.68, 0.72), bt(BLACK, 0.55, 0.95), "plain")]
    for length, _, _, kind in stages:
        if kind == "gear":
            gears.append(x + length / 2)
        x += length
    xf = lens(c, 0.0, lz, 1.19, stages, rim=0.16, glass=0.68)
    matte_box(c, 0.0, lz, xf - 0.20, 2.30, 1.74, 0.62, top_flag=0.60, side_flags=0.50, hole=0.70)
    add("Metal_Dark", P_STEEL, box(xf - 0.14, xf + 0.08, -0.40, 0.40, 0.19, lz - 0.82, e=0.02), box(2.02, 2.20, -0.38, 0.38, 0.19, lz - 0.64, e=0.02))
    for xg in gears[:2]:                                                            # lens motors: a clamp on the rod, an arm, a drive
        add("Metal_Dark", P_STEEL, box(xg - 0.08, xg + 0.08, -0.96, -0.22, 0.20, 0.34, e=0.02), box(xg - 0.055, xg + 0.055, -0.935, -0.80, 0.30, lz - 0.02, e=0.02))
        add("Lens_Motor", P_BLACK, lathe(FX, -0.86, lz - 0.02, [(0.15, xg - 0.24), (0.15, xg + 0.10), (0.13, xg + 0.12)], sides=12))
        add("Trim_Gold", P_GOLD, lathe(FX, -0.86, lz - 0.02, [(0.165, xg + 0.115), (0.165, xg + 0.185)], sides=12))
    side_controls(c, body, 0.80, -0.15, 1.42, P_PANEL)
    cheese(body, 0.80, -0.16, 1.42, 1.10, 1.14, P_STEEL, cols=4)
    # ---- the magazine: a throat on the body, two drums (of unequal width, so no two faces share a plane), gold bands and hubs
    add("Magazine", P, box(-1.05, 0.58, -0.40, 0.40, 2.10, 2.52, c=0.08))
    for xd, hw in ((-0.72, 0.47), (0.24, 0.42)):
        zd = 2.80
        add("Magazine", c.t(CAPS, 0.55, 0.98), lathe(FA, xd, zd, [(0.61, -hw), (0.66, -hw + 0.05), (0.66, hw - 0.05), (0.61, hw)], sides=24))
        add("Trim_Gold", P_GOLD, *[lathe(FA, xd, zd, [(0.682, s * (hw - 0.17) - 0.04), (0.682, s * (hw - 0.17) + 0.04)], sides=24) for s in (-1, 1)],
            knob(FA, xd, zd, hw - 0.005, 0.15, 0.06), knob(FF, -xd, zd, hw - 0.005, 0.15, 0.06))
    # ---- back: two batteries; the wireless link and its aerials; viewfinder; monitor on an arm, facing the operator
    battery(c, -1.20, 0.52, 1.28, w=1.20, t=0.42)
    battery(c, -1.20, 1.34, 2.08, w=1.20, t=0.42)
    add("Body_Dark", P_BLACK, box(-1.06, -0.52, 0.78, 1.08, 1.50, 2.02, c=0.03))
    antenna(c, -0.93, 0.93, 2.02)
    antenna(c, -0.66, 0.93, 2.02)
    evf(c, 0.36, -1.14, 1.98, arm_to=-0.78)
    add("Monitor", P_BLACK, box(0.30, 0.42, 0.78, 1.26, 2.10, 2.22, e=0.02), box(0.28, 0.44, 1.14, 1.30, 2.14, 2.50, e=0.02))
    mon = c.body("Monitor", box(0.26, 0.46, 0.98, 2.22, 2.46, 3.20, c=0.05), P_BLACK)
    mon.seat("Screen", FK, -0.26, rect(-1.60, 2.83, 1.04, 0.56), glass(2.4, 3.3))
    add("Glow_Record", kit.flat(RED, 0.7), prism(FK, rect(-1.22, 3.00, 0.10, 0.10), -0.245, -0.235 + 0.01))
    badge(mon, FX, 0.46, 1.60, 2.83, P_GOLD)
    return c.done()


# --------------------------------------------------------------------------- stands
HEIGHT = {1: 2.3, 2: 2.5, 3: 2.7, 4: 3.5, 5: 3.8, 6: 3.9, 7: 4.2, 8: 4.5, 9: 4.8, 10: 5.0}
LEGS = (180.0, 60.0, -60.0)                     # one leg back, two forward: the front view is symmetrical


def Stand(n):
    return Thing(f"camera-stand-{n:02d}", f"STD{n:02d}", HEIGHT[n])


def plate(s, H, lx, ly, paint, th=0.10):
    """The mounting plate the camera stands on, its top at H."""
    s.add("Plate", paint, box(-lx / 2, lx / 2, -ly / 2, ly / 2, H - th, H, c=0.03))


def legs(s, zc, spread, r, *, rc=0.20, twin=False, knees=(0.55,), paint=None, metal=None, foot_z=0.0, mid=None, floor=False):
    """Three legs from a crown at zc to the floor: telescoping tubes with a lock at each knee, or the twin
    upper tubes of a video tripod; an optional mid or floor spreader."""
    add = s.add
    paint, metal = paint or s.t(BLACK, 0.45, 0.90), metal or s.t(ALU, 0.45, 0.90)
    P_RUBBER = kit.flat(RUBBER, 0.5, 0.2)
    off = r * 1.75 if twin else 0.0
    add("Crown", metal, lathe(UP, 0, 0, [(rc + r + 0.07, zc - 0.19), (rc + r + 0.07, zc - 0.03), (rc + r + 0.03, zc)], sides=12))
    for ang in LEGS:
        a = math.radians(ang)
        d, tn = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        p0, p1 = Vector((0, 0, zc - 0.09)) + d * rc, d * spread + Vector((0, 0, foot_z + 0.06))
        n = (p1 - p0).normalized()
        cuts = [p0] + [p0.lerp(p1, k) for k in knees] + [p1]
        if twin:
            pk = cuts[1]
            for o in (-off, off):
                add("Legs", paint, tube(p0 + tn * o, pk + tn * o, r))
            add("Leg_Locks", metal, *[rod(p - tn * (off + r + 0.05), p + tn * (off + r + 0.05), r * 1.45, 8) for p in (p0 - n * 0.02, pk)])
            add("Legs", paint, tube(pk, p1, r * 1.25))
        else:
            for i in range(len(cuts) - 1):
                add("Legs", paint, tube(cuts[i], cuts[i + 1], r * (1.0 - 0.20 * i)))
            add("Leg_Locks", metal, *[rod(p - n * 0.09, p + n * 0.09, r * 1.40, 10) for p in cuts[1:-1]])
        add("Feet", P_RUBBER, lathe(UP, p1.x, p1.y, [(r * 1.6, foot_z), (r * 1.6, foot_z + 0.10), (r * 1.25, foot_z + 0.17)], sides=10))
        if mid:
            q = p0.lerp(p1, (p0.z - mid) / (p0.z - p1.z))
            add("Spreader", metal, rod((0, 0, mid), q, 0.065, 8))
        if floor:
            add("Spreader", metal, rod((0, 0, foot_z + 0.09), p1, 0.07, 8))
    if mid:
        add("Spreader", metal, lathe(UP, 0, 0, [(0.16, mid - 0.07), (0.16, mid + 0.07)], sides=12))
    if floor:
        add("Spreader", metal, lathe(UP, 0, 0, [(0.18, foot_z + 0.02), (0.18, foot_z + 0.16)], sides=12))


def column(s, zc, ztop, r, metal):
    """A centre column through the crown, with its lock collar and knob."""
    s.add("Column", metal, lathe(UP, 0, 0, [(r, zc - 0.45), (r, ztop)], sides=12))
    s.add("Leg_Locks", s.t(BLACK, 0.45, 0.90), lathe(UP, 0, 0, [(r + 0.06, zc - 0.01), (r + 0.06, zc + 0.11)], sides=12), knob(FA, 0.0, zc + 0.05, r + 0.04, 0.06, 0.16, 12))


def ball_head(s, z0, H, r, paint, metal):
    """A ball head: a cup, the ball, a stem to the plate, a lock knob."""
    zb = z0 + 0.12 + r * 0.72
    s.add("Head", paint, lathe(UP, 0, 0, [(r + 0.07, z0 - 0.02), (r + 0.07, z0 + 0.10), (r + 0.02, z0 + 0.15)], sides=12), knob(FA, 0.0, z0 + 0.05, r + 0.05, 0.07, 0.17, 12))
    s.add("Metal_Light", metal, lathe(UP, 0, 0, [(0.0, zb - r), (r * 0.72, zb - r * 0.70), (r, zb), (r * 0.72, zb + r * 0.70), (r * 0.42, zb + r * 0.92), (r * 0.42, H - 0.08)], sides=12))


def pan_head(s, z0, H, paint, metal):
    """A photo pan-tilt head: a block, the tilt axle, the platform, one long handle to the rear."""
    s.add("Head", paint, box(-0.20, 0.20, -0.18, 0.18, z0 - 0.02, H - 0.20, c=0.03))
    s.add("Metal_Light", metal, disc(FA, 0.0, H - 0.22, -0.25, 0.25, 0.10, 12), box(-0.38, 0.38, -0.27, 0.27, H - 0.15, H, c=0.03))
    s.add("Handle", metal, rod((-0.12, 0.0, H - 0.24), (-0.80, 0.0, H - 0.52), 0.06, 8))
    s.add("Grip", kit.flat(RUBBER, 0.5, 0.2), rod((-0.72, 0.0, H - 0.487), (-1.22, 0.0, H - 0.693), 0.095, 10))


def fluid_head(s, zc, H, paint, metal, big=1.0, bars=(1,), trim=None):
    """A video fluid head: the bowl, the body with a drag disc each side, the sliding plate, pan bars with grips."""
    add = s.add
    b = 0.30 * big
    add("Head", s.t(STEEL, 0.30, 0.65), lathe(UP, 0, 0, [(0.25 * big, zc - 0.04), (0.33 * big, zc + 0.06), (0.33 * big, zc + 0.12), (0.27 * big, zc + 0.17)], sides=16))
    add("Head", paint, box(-b, b, -0.27 * big, 0.27 * big, zc + 0.14, H - 0.17, c=0.03))
    zm = (zc + 0.14 + H - 0.17) / 2
    for fr, sx in ((FA, 1), (FF, -1)):
        add("Metal_Light", trim or metal, lathe(fr, 0.0, zm, [(0.19 * big, 0.27 * big - 0.01), (0.19 * big, 0.27 * big + 0.07), (0.10, 0.27 * big + 0.07), (0.10, 0.27 * big + 0.15), (0.0, 0.27 * big + 0.15)], sides=16))
    add("Plate", metal, box(-0.62 * big, 0.62 * big, -0.24, 0.24, H - 0.19, H - 0.07, c=0.03), box(-0.50, 0.50, -0.19, 0.19, H - 0.09, H, c=0.03))
    for sgn in bars:
        p0, p1 = Vector((-0.16, sgn * (0.27 * big + 0.10), zm)), Vector((-1.40, sgn * 0.62 * big, zm - 0.52))
        add("Handle", metal, rod(p0, p0.lerp(p1, 0.70), 0.065, 8))
        add("Grip", kit.flat(RUBBER, 0.5, 0.2), rod(p0.lerp(p1, 0.64), p1, 0.105, 10))


def stand01():
    """A display post: a weighted disc, a slim column, a small plate."""
    s = Stand(1)
    H, P = HEIGHT[1], s.t(OLDGREY_DARK, 0.30, 0.75)
    s.add("Base", P, lathe(UP, 0, 0, [(0.72, 0.0), (0.72, 0.08), (0.62, 0.17), (0.0, 0.17)], sides=24))
    s.add("Column", s.t(OLDGREY, 0.40, 0.85), lathe(UP, 0, 0, [(0.20, 0.15), (0.20, 0.28), (0.11, 0.33), (0.11, H - 0.08)], sides=12))
    plate(s, H, 0.50, 0.90, P)
    return s.done()


def stand02():
    """A light travel tripod with a small ball head."""
    s = Stand(2)
    H = HEIGHT[2]
    legs(s, H - 0.60, 1.00, 0.095, rc=0.14)
    ball_head(s, H - 0.60, H, 0.17, s.t(BLACK, 0.45, 0.90), s.t(ALU, 0.45, 0.90))
    plate(s, H, 0.44, 0.80, s.t(BLACK, 0.45, 0.90))
    return s.done()


def stand03():
    """A travel tripod with a centre column and a ball head."""
    s = Stand(3)
    H, P, M = HEIGHT[3], s.t(BLACK, 0.45, 0.90), s.t(ALU, 0.45, 0.90)
    legs(s, H - 0.96, 1.15, 0.105, rc=0.17)
    column(s, H - 0.96, H - 0.61, 0.11, M)
    ball_head(s, H - 0.62, H, 0.18, P, M)
    plate(s, H, 0.80, 0.80, P)
    return s.done()


def stand04():
    """A photo tripod: two-section legs, a centre column, a pan-tilt head with its handle."""
    s = Stand(4)
    H, P, M = HEIGHT[4], s.t(BLACK, 0.45, 0.90), s.t(ALU, 0.45, 0.90)
    legs(s, H - 1.05, 1.50, 0.115, paint=M, metal=P)
    column(s, H - 1.05, H - 0.50, 0.12, M)
    pan_head(s, H - 0.50, H, P, M)
    return s.done()


def stand05():
    """A heavier photo tripod: three-section carbon legs with bright locks, a column, a large ball head."""
    s = Stand(5)
    H, P, M = HEIGHT[5], s.t(BLACK, 0.45, 0.90), s.t(ALU, 0.45, 0.90)
    legs(s, H - 1.16, 1.65, 0.13, rc=0.22, knees=(0.38, 0.70))
    column(s, H - 1.16, H - 0.72, 0.13, M)
    ball_head(s, H - 0.73, H, 0.24, P, M)
    plate(s, H, 0.70, 0.90, P)
    return s.done()


def stand06():
    """A tripod with a gimbal head for a long lens: an upright beside the lens, a swing arm, a cradle under its foot."""
    s = Stand(6)
    H, P, M = HEIGHT[6], s.t(BLACK, 0.45, 0.90), s.t(ALU, 0.45, 0.90)
    zc = H - 0.44
    legs(s, zc, 1.75, 0.14, rc=0.24, knees=(0.38, 0.70))
    s.add("Head", P, lathe(UP, 0, 0, [(0.30, zc - 0.02), (0.30, zc + 0.14), (0.26, zc + 0.18)], sides=16),
          box(-0.15, 0.15, -0.12, 1.04, zc + 0.14, zc + 0.30, c=0.03), box(-0.125, 0.125, 0.82, 1.015, zc + 0.28, H + 1.16, c=0.03, top=0.03))
    s.add("Metal_Light", M, lathe(FF, 0.0, H + 0.95, [(0.17, 0.62), (0.17, 1.12), (0.12, 1.12), (0.12, 1.22), (0.0, 1.22)], sides=16))
    s.add("Head", P, box(-0.10, 0.10, 0.64, 0.84, H - 0.09, H + 1.10, c=0.03))
    s.add("Plate", M, box(-0.58, 0.58, -0.26, 0.76, H - 0.12, H, c=0.03))
    return s.done()


def stand07():
    """A studio camera stand: a cross base on castors, a square column with a rail and a counterweight cap, a
    carriage with its hand wheel, and an arm that carries the camera."""
    s = Stand(7)
    H, P, M = HEIGHT[7], s.t(SHELL, 0.45, 0.92), s.t(ALU, 0.45, 0.90)
    P_STEEL = s.t(STEEL, 0.30, 0.70)
    yc, a, w, hc = 1.38, 1.25, 0.21, 0.22
    cross = [(-w, yc - a), (w, yc - a), (w, yc - w), (a, yc - w), (a, yc + w), (w, yc + w), (w, yc + a), (-w, yc + a), (-w, yc + w), (-a, yc + w), (-a, yc - w), (-w, yc - w)]
    s.add("Base", P_STEEL, chamfer(prism(UP, cross, 0.22, 0.46), width=0.03, where=at(UP, 0.46)))
    s.add("Wheels", kit.flat(RUBBER, 0.5, 0.2), *[disc(FA, x, 0.20, -yc - 0.09, -yc + 0.09, 0.20, 12) for x in (-a + 0.17, a - 0.17)],
          *[disc(FX, y, 0.20, -0.09, 0.09, 0.20, 12) for y in (yc - a + 0.17, yc + a - 0.17)])
    col = s.body("Column", box(-hc, hc, yc - hc, yc + hc, 0.44, H + 0.60, c=0.03), P)
    col.line("Rail", FX, hc, yc, (0.44 + H + 0.60) / 2, 0.14, H - 0.20, M)
    s.add("Carriage", P_STEEL, box(-0.24, 0.24, yc - 0.24, yc + 0.24, H + 0.58, H + 0.80, c=0.035, top=0.04))
    s.add("Carriage", P_STEEL, box(-0.31, 0.31, yc - 0.31, yc + 0.31, H - 0.70, H - 0.10, c=0.03))
    s.add("Metal_Light", M, lathe(FX, yc, H - 0.40, [(0.10, 0.30), (0.10, 0.37), (0.21, 0.37), (0.21, 0.43), (0.19, 0.45), (0.0, 0.45)], sides=16), knob(FX, yc + 0.13, H - 0.40, 0.44, 0.045, 0.12, 10))
    s.add("Arm", s.t(BLACK, 0.45, 0.90), box(-0.18, 0.18, -0.10, yc - 0.24, H - 0.54, H - 0.24, e=0.03), box(-0.27, 0.27, -0.25, 0.25, H - 0.30, H - 0.10, c=0.03))
    s.add("Plate", M, box(-0.45, 0.45, -0.32, 0.32, H - 0.12, H, c=0.03))
    return s.done()


def stand08():
    """A video tripod: twin-tube legs, a mid spreader, a fluid head with one pan bar."""
    s = Stand(8)
    H, P, M = HEIGHT[8], s.t(BLACK, 0.45, 0.90), s.t(ALU, 0.45, 0.90)
    legs(s, H - 0.78, 1.70, 0.085, rc=0.28, twin=True, mid=1.5)
    fluid_head(s, H - 0.78, H, P, M, big=1.10)
    return s.done()


def stand09():
    """A heavy cinema tripod: thicker twin-tube legs on a floor spreader, a large fluid head with two pan bars."""
    s = Stand(9)
    H, P, M = HEIGHT[9], s.t(BLACK, 0.45, 0.90), s.t(ALU, 0.45, 0.90)
    legs(s, H - 0.90, 1.90, 0.105, rc=0.33, twin=True, floor=True)
    fluid_head(s, H - 0.90, H, P, M, big=1.30, bars=(-1, 1))
    return s.done()


def stand10():
    """A studio dolly: three arms on large castors, a cinema tripod standing on them, a geared head with two gold hand wheels."""
    s = Stand(10)
    add = s.add
    H, P, M = HEIGHT[10], s.t(BLACK, 0.45, 0.90), s.t(ALU, 0.45, 0.90)
    P_GOLD, P_STEEL = s.t(GOLD, 0.40, 0.90), s.t(STEEL, 0.30, 0.70)
    spread, zc, big = 1.95, H - 0.98, 1.45
    for ang in LEGS:
        a = math.radians(ang)
        d, tn = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        pts = [d * 0.05 - tn * 0.17, d * (spread + 0.22) - tn * 0.17, d * (spread + 0.22) + tn * 0.17, d * 0.05 + tn * 0.17]
        add("Base", P_STEEL, chamfer(prism(UP, [(p.x, p.y) for p in pts], 0.36, 0.56), width=0.03, where=at(UP, 0.56)))
        e = d * (spread + 0.02) + Vector((0, 0, 0.25))
        add("Wheels", kit.flat(RUBBER, 0.5, 0.2), lathe(Frame(tuple(e - tn * 0.25), tuple(tn)), 0, 0, [(0.21, 0.0), (0.25, 0.04), (0.25, 0.46), (0.21, 0.50)], sides=12))
        add("Trim_Gold", P_GOLD, *[lathe(Frame(tuple(e), tuple(tn * sg)), 0, 0, [(0.11, 0.24), (0.11, 0.285), (0.0, 0.285)], sides=12) for sg in (-1, 1)])
    add("Trim_Gold", P_GOLD, lathe(UP, 0, 0, [(0.34, 0.34), (0.34, 0.60), (0.30, 0.64)], sides=12))
    legs(s, zc, spread, 0.115, rc=0.36, twin=True, foot_z=0.55, mid=2.0)
    fluid_head(s, zc, H, P, M, big=big, bars=(1,), trim=P_GOLD)
    zm = (zc + 0.14 + H - 0.17) / 2
    for fr, d0 in ((FA, 0.27 * big + 0.14), (FK, 0.30 * big - 0.01)):               # the hand wheels: tilt on the show side, pan at the back
        add("Trim_Gold", P_GOLD, disc(fr, 0.0, zm, d0 - 0.01, d0 + 0.09, 0.10, 12), lathe(fr, 0.0, zm, [(0.32, d0 + 0.08), (0.32, d0 + 0.14), (0.30, d0 + 0.16), (0.0, d0 + 0.16)], sides=16),
            knob(fr, 0.21, zm, d0 + 0.15, 0.06, 0.18, 10))
    return s.done()


# --------------------------------------------------------------------------- building, viewing, export
CAMERAS = {1: cam01, 2: cam02, 3: cam03, 4: cam04, 5: cam05, 6: cam06, 7: cam07, 8: cam08, 9: cam09, 10: cam10}
STANDS = {1: stand01, 2: stand02, 3: stand03, 4: stand04, 5: stand05, 6: stand06, 7: stand07, 8: stand08, 9: stand09, 10: stand10}
GRID = (6.4, 3.8)                               # studs between the two rows (X) and between neighbours (Y)


def slug(n, stand=False):
    return f"camera-stand-{n:02d}" if stand else f"camera-tier-{n:02d}"


def grid():
    """Stand what exists in two rows of five, every lens towards +X: tiers 1 to 5 in front, 6 to 10 behind,
    each camera on its own stand."""
    for n in CAMERAS:
        x, y = (GRID[0] if n <= 5 else 0.0), ((n - 1) % 5 - 2) * GRID[1]
        if f"JamNova_{slug(n, True)}" in bpy.data.collections:
            common.place(slug(n, True), (x, y, 0.0))
        if f"JamNova_{slug(n)}" in bpy.data.collections:
            common.place(slug(n), (x, y, HEIGHT[n] * SCALE))
    bpy.context.view_layer.update()


def _build(thing, scale=SCALE):
    a = thing.a
    m = Matrix.Scale(scale, 4) @ Matrix.Translation(thing.shift)
    name = lambda n: f"{a.prefix}_{n}"                                              # noqa: E731
    groups = {name(n): [p.placed(m) for p in ps] for n, ps in a.groups.items()}
    report = kit.build_objects(a.collection, groups, {}, uv="swatch", material=skin(), materials={})
    for ob in bpy.data.collections[a.collection].objects:
        ob["jn_home"] = [v for row_ in ob.matrix_world for v in row_]
    return sum(report.values())


def build(n, camera=True, stand=True):
    """Camera n and its stand, each in its own collection (so each exports on its own), placed in the grid."""
    out = {}
    if camera:
        out[slug(n)] = _build(CAMERAS[n]())
    if stand:
        out[slug(n, True)] = _build(STANDS[n]())
    bpy.context.view_layer.update()
    grid()
    return out


def build_all():
    out = {}
    for n in CAMERAS:
        out.update(build(n))
    return out


def names(n, stand=False):
    return [ob.name for ob in common.objects(slug(n, stand))]


def export_all():
    return [common.export_raw(slug(n, st)) for n in CAMERAS for st in (False, True)]
