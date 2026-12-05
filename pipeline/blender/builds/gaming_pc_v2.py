"""Procedural low-poly gaming PC, Roblox style (JamNova) — version 2.

Run inside Blender:
    exec(compile(open("<JamNova>/pipeline/blender/builds/gaming_pc.py").read(), "gaming_pc.py", "exec"))

Conventions (see art/ART_STYLE.md)
- Units are studs (1 Blender unit = 1 stud). The tower is 3 x 2 x 3 studs, base centred on the origin.
- One object per colour, so every object becomes a single-colour MeshPart in Roblox
  (Glass can be made transparent, GlowGreen / GlowBlue can be set to Neon).
- Flat base colours only: no textures, no emission, no lights.
- Designed for the gameplay camera first: the roof carries the three glowing fans.
- Silhouette is a sandwich: roof cap and base overhang the glass body, both chamfered.
- Nothing smaller than 0.1 stud. Anything the camera can see edge-on outside the case has
  real depth (pucks, raised chamfered plates, a recessed screen). Flat layers stacked STEP
  apart are used only behind the glass and for the picture on the screen.
- Every face is built with an explicit outward direction (Roblox culls back faces).

Version 1 (flat sticker details, dotted LEDs, plain roof) is kept in art/references as the
"before": see art/LESSONS_LEARNED.md.
"""
import math

import bmesh
import bpy
from mathutils import Vector

SLUG = "gaming-pc"
COLLECTION = "JamNova_gaming-pc"
STEP = 0.02
SEG = 16  # sides on the round parts

# name: (sRGB hex, alpha)
PALETTE = {
    "Case": ("#2B2F38", 1.0),        # outer shell: charcoal, never pure black, so its planes still read
    "CaseDark": ("#14161B", 1.0),    # inside of the case and recesses: the dark the glows sit on
    "Internals": ("#3A404B", 1.0),
    "Metal": ("#AEB6C2", 1.0),
    "White": ("#F2F5F7", 1.0),
    "Glass": ("#1E2F38", 0.22),      # smoked: a light tint turns milky over a dark interior
    "GlowGreen": ("#3DFF5E", 1.0),
    "GlowBlue": ("#3F62FF", 1.0),
    "Screen": ("#0E4A52", 1.0),
    "ScreenUI": ("#35B3C7", 1.0),
}

# Plain footprint: a 3 x 2 rectangle with the front-left corner cut off (that panel is the screen).
X0, X1, Y0, Y1 = -1.5, 1.5, -1.0, 1.0
CHAMFER = 0.75
FOOT = [(X0, Y0), (X1 - CHAMFER, Y0), (X1, Y0 + CHAMFER), (X1, Y1), (X0, Y1)]
# Roof cap and base use the same outline with the three square corners chamfered too.
K = 0.12
OUTER = [(X0 + K, Y0), (X1 - CHAMFER, Y0), (X1, Y0 + CHAMFER), (X1, Y1 - K),
         (X1 - K, Y1), (X0 + K, Y1), (X0, Y1 - K), (X0, Y0 + K)]
BODY_INSET = 0.08     # the glass body sits this far inside the cap and base
GLASS_INSET = 0.11    # and the glass a little further in, so the posts frame it
WALL = 0.18
Z_FEET, Z_SKIRT, Z_BASE, Z_CAP, Z_BEVEL, Z_TOP = 0.14, 0.26, 0.60, 2.50, 2.72, 2.88  # rims add 0.12


# --------------------------------------------------------------------------- helpers
def hex_linear(code: str):
    code = code.lstrip("#")
    srgb = [int(code[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]


def inset(poly, d):
    """Offset a counter-clockwise convex polygon inwards by d."""
    out = []
    n = len(poly)
    for i in range(n):
        p0, p1, p2 = Vector(poly[i - 1]), Vector(poly[i]), Vector(poly[(i + 1) % n])
        e1, e2 = (p1 - p0).normalized(), (p2 - p1).normalized()
        a = p1 + Vector((-e1.y, e1.x)) * d
        b = p1 + Vector((-e2.y, e2.x)) * d
        denom = e1.x * e2.y - e1.y * e2.x
        t = ((b.x - a.x) * e2.y - (b.y - a.y) * e2.x) / denom
        out.append(tuple(a + e1 * t))
    return out


class Frame:
    """A drawing plane: x runs to the viewer's right, y up, d out of the surface."""

    def __init__(self, origin, normal, up=(0, 0, 1)):
        self.o = Vector(origin)
        self.n = Vector(normal).normalized()
        self.u = Vector(up).normalized()
        self.r = self.u.cross(self.n).normalized()

    def p(self, x, y, d=0.0):
        return self.o + self.r * x + self.u * y + self.n * d


class Part:
    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()

    def _finish(self, face, hint, smooth=False):
        face.normal_update()
        if face.normal.dot(Vector(hint)) < 0:
            face.normal_flip()
        face.smooth = smooth
        return face

    def face(self, pts, hint):
        return self._finish(self.bm.faces.new([self.bm.verts.new(Vector(p)) for p in pts]), hint)

    def box(self, lo, hi, skip=""):
        x0, y0, z0 = lo
        x1, y1, z1 = hi
        sides = {
            "-x": ([(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], (-1, 0, 0)),
            "+x": ([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], (1, 0, 0)),
            "-y": ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], (0, -1, 0)),
            "+y": ([(x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)], (0, 1, 0)),
            "-z": ([(x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)], (0, 0, -1)),
            "+z": ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1)),
        }
        for key, (pts, hint) in sides.items():
            if key not in skip.split():
                self.face(pts, hint)

    def prism(self, poly, z0, z1, top=True, bottom=True, poly_top=None):
        upper = poly_top or poly
        n = len(poly)
        for i in range(n):
            j = (i + 1) % n
            a, b, at, bt = poly[i], poly[j], upper[i], upper[j]
            hint = (b[1] - a[1], -(b[0] - a[0]), 0)
            self.face([(a[0], a[1], z0), (b[0], b[1], z0), (bt[0], bt[1], z1), (at[0], at[1], z1)], hint)
        if top:
            self.face([(p[0], p[1], z1) for p in upper], (0, 0, 1))
        if bottom:
            self.face([(p[0], p[1], z0) for p in poly], (0, 0, -1))

    def rect(self, fr, cx, cy, w, h, d=0.0):
        x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
        self.face([fr.p(x0, y0, d), fr.p(x1, y0, d), fr.p(x1, y1, d), fr.p(x0, y1, d)], fr.n)

    def disc(self, fr, cx, cy, r, segs, d=0.0, rot=0.0):
        pts = [fr.p(cx + r * math.cos(rot + math.tau * i / segs), cy + r * math.sin(rot + math.tau * i / segs), d)
               for i in range(segs)]
        self.face(pts, fr.n)

    def slab(self, fr, cx, cy, w, h, d0, d1, skip="back"):
        """A box standing on a frame: back at depth d0, front at d1."""
        x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
        sides = {
            "front": ([fr.p(x0, y0, d1), fr.p(x1, y0, d1), fr.p(x1, y1, d1), fr.p(x0, y1, d1)], fr.n),
            "back": ([fr.p(x0, y0, d0), fr.p(x1, y0, d0), fr.p(x1, y1, d0), fr.p(x0, y1, d0)], -fr.n),
            "left": ([fr.p(x0, y0, d0), fr.p(x0, y0, d1), fr.p(x0, y1, d1), fr.p(x0, y1, d0)], -fr.r),
            "right": ([fr.p(x1, y0, d0), fr.p(x1, y0, d1), fr.p(x1, y1, d1), fr.p(x1, y1, d0)], fr.r),
            "bottom": ([fr.p(x0, y0, d0), fr.p(x1, y0, d0), fr.p(x1, y0, d1), fr.p(x0, y0, d1)], -fr.u),
            "top": ([fr.p(x0, y1, d0), fr.p(x1, y1, d0), fr.p(x1, y1, d1), fr.p(x0, y1, d1)], fr.u),
        }
        for key, (pts, hint) in sides.items():
            if key not in skip.split():
                self.face(pts, hint)

    def plate(self, fr, cx, cy, w, h, height, bevel, d=0.0):
        """Raised panel with chamfered sides: real depth for five quads."""
        x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
        a0, a1, b0, b1 = x0 + bevel, x1 - bevel, y0 + bevel, y1 - bevel
        t = d + height
        self.face([fr.p(a0, b0, t), fr.p(a1, b0, t), fr.p(a1, b1, t), fr.p(a0, b1, t)], fr.n)
        self.face([fr.p(x0, y0, d), fr.p(x1, y0, d), fr.p(a1, b0, t), fr.p(a0, b0, t)], -fr.u)
        self.face([fr.p(x0, y1, d), fr.p(x1, y1, d), fr.p(a1, b1, t), fr.p(a0, b1, t)], fr.u)
        self.face([fr.p(x0, y0, d), fr.p(x0, y1, d), fr.p(a0, b1, t), fr.p(a0, b0, t)], -fr.r)
        self.face([fr.p(x1, y0, d), fr.p(x1, y1, d), fr.p(a1, b1, t), fr.p(a1, b0, t)], fr.r)

    def recess_border(self, fr, cx, cy, w, h, depth, border, d=0.0):
        """The four sloped faces of a picture-frame recess; returns the inner (cx, cy, w, h, d)."""
        x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
        a0, a1, b0, b1 = x0 + border, x1 - border, y0 + border, y1 - border
        t = d - depth
        self.face([fr.p(x0, y0, d), fr.p(x1, y0, d), fr.p(a1, b0, t), fr.p(a0, b0, t)], fr.n)
        self.face([fr.p(x0, y1, d), fr.p(x1, y1, d), fr.p(a1, b1, t), fr.p(a0, b1, t)], fr.n)
        self.face([fr.p(x0, y0, d), fr.p(x0, y1, d), fr.p(a0, b1, t), fr.p(a0, b0, t)], fr.n)
        self.face([fr.p(x1, y0, d), fr.p(x1, y1, d), fr.p(a1, b1, t), fr.p(a1, b0, t)], fr.n)
        return cx, cy, w - 2 * border, h - 2 * border, t

    def ring(self, fr, cx, cy, r_in, r_out, segs, d=0.0):
        """Flat annulus facing out of the frame."""
        for i in range(segs):
            a0, a1 = math.tau * i / segs, math.tau * (i + 1) / segs
            self.face([fr.p(cx + r_in * math.cos(a0), cy + r_in * math.sin(a0), d),
                       fr.p(cx + r_out * math.cos(a0), cy + r_out * math.sin(a0), d),
                       fr.p(cx + r_out * math.cos(a1), cy + r_out * math.sin(a1), d),
                       fr.p(cx + r_in * math.cos(a1), cy + r_in * math.sin(a1), d)], fr.n)

    def tube(self, fr, cx, cy, r, segs, d0, d1, inward=False):
        """Cylinder wall only (smooth shaded); cap it with disc(). inward=True faces the axis."""
        angles = [math.tau * i / segs for i in range(segs)]
        back = [self.bm.verts.new(fr.p(cx + r * math.cos(a), cy + r * math.sin(a), d0)) for a in angles]
        front = [self.bm.verts.new(fr.p(cx + r * math.cos(a), cy + r * math.sin(a), d1)) for a in angles]
        for i in range(segs):
            j = (i + 1) % segs
            mid = angles[i] + math.pi / segs
            hint = (fr.r * math.cos(mid) + fr.u * math.sin(mid)) * (-1.0 if inward else 1.0)
            self._finish(self.bm.faces.new([back[i], back[j], front[j], front[i]]), hint, smooth=True)


def box_uv(bm, scale=0.25):
    """Plain box-mapped UVs (4 studs per tile) so the parts are texture-ready."""
    layer = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        axis = max(range(3), key=lambda i: abs(f.normal[i]))
        i, j = ((1, 2), (0, 2), (0, 1))[axis]
        for loop in f.loops:
            loop[layer].uv = (loop.vert.co[i] * scale, loop.vert.co[j] * scale)


# --------------------------------------------------------------------------- the model
def make_parts():
    P = {name: Part(name) for name in PALETTE}
    case, dark, internals, metal, white = P["Case"], P["CaseDark"], P["Internals"], P["Metal"], P["White"]
    glass, glow, blue, screen, ui = P["Glass"], P["GlowGreen"], P["GlowBlue"], P["Screen"], P["ScreenUI"]

    BODY = inset(FOOT, BODY_INSET)
    GL = inset(FOOT, GLASS_INSET)
    bx0, by0 = BODY[0]                      # back / glass-side faces of the body
    bx1, by1 = BODY[3]                      # front / far faces
    xin, yin = bx0 + WALL, by1 - WALL       # inner faces of the back and far walls
    rad0, rad1 = 1.10, 1.20                 # radiator wall the front fans sit on
    fan_x = (-0.83, -0.07, 0.69)            # the three roof fans

    def blades(fr, cx, cy, r, d, count=5):
        for k in range(count):
            a = math.tau * k / count
            glow.face([
                fr.p(cx + r * 0.24 * math.cos(a), cy + r * 0.24 * math.sin(a), d),
                fr.p(cx + r * 0.72 * math.cos(a + 0.25), cy + r * 0.72 * math.sin(a + 0.25), d),
                fr.p(cx + r * 0.72 * math.cos(a + 0.85), cy + r * 0.72 * math.sin(a + 0.85), d),
            ], fr.n)

    def fan(fr, cx, cy, r, d, depth=0.08):
        """Behind glass: frame, glowing ring, dark disc, pinwheel blades, hub (stacked flats)."""
        internals.slab(fr, cx, cy, 2 * r + 0.06, 2 * r + 0.06, d, d + depth)
        top = d + depth
        glow.disc(fr, cx, cy, r, SEG, top + STEP)
        dark.disc(fr, cx, cy, r * 0.78, SEG, top + 2 * STEP)
        blades(fr, cx, cy, r, top + 3 * STEP)
        dark.disc(fr, cx, cy, r * 0.26, 8, top + 4 * STEP)

    # ---- shell: glowing plinth, chamfered base, chamfered roof cap ---------
    glow.prism(inset(FOOT, 0.20), 0.0, Z_FEET, top=False)
    case.prism(inset(OUTER, 0.10), Z_FEET, Z_SKIRT, top=False, poly_top=OUTER)
    case.prism(OUTER, Z_SKIRT, Z_BASE, bottom=False)
    case.prism(OUTER, Z_CAP, Z_BEVEL, top=False)
    case.prism(OUTER, Z_BEVEL, Z_TOP, bottom=False, poly_top=inset(OUTER, 0.16))

    # ---- body walls: charcoal outside, dark inside -------------------------
    def wall(part, pts, hint):
        part.face([(x, y, z) for (x, y), z in zip(pts, (Z_BASE, Z_BASE, Z_CAP, Z_CAP))], hint)

    wall(case, [(bx0, by1), (bx1, by1), (bx1, by1), (bx0, by1)], (0, 1, 0))        # far side
    wall(case, [(bx0, by0), (bx0, by1), (bx0, by1), (bx0, by0)], (-1, 0, 0))       # back
    wall(case, [(bx0, by0), (xin, by0), (xin, by0), (bx0, by0)], (0, -1, 0))       # rear post
    wall(case, [(bx1, yin), (bx1, by1), (bx1, by1), (bx1, yin)], (1, 0, 0))        # front-right post
    wall(dark, [(xin, by0), (xin, yin), (xin, yin), (xin, by0)], (1, 0, 0))        # inside of the back
    wall(dark, [(xin, yin), (bx1, yin), (bx1, yin), (xin, yin)], (0, -1, 0))       # inside of the far side
    dark.face([(x, y, Z_BASE + STEP) for x, y in GL], (0, 0, 1))                    # floor
    dark.face([(x, y, Z_CAP - STEP) for x, y in GL], (0, 0, -1))                    # ceiling
    dark.box((rad0, -0.14, Z_BASE), (rad1, yin, Z_CAP), skip="+z -z +y")           # radiator

    # ---- glass (side and front), set back so the posts frame it -----------
    gy, gx = GL[0][1], GL[2][0]
    glass.face([(xin, gy, Z_BASE), (GL[1][0], gy, Z_BASE), (GL[1][0], gy, Z_CAP), (xin, gy, Z_CAP)], (0, -1, 0))
    glass.face([(gx, GL[2][1], Z_BASE), (gx, yin, Z_BASE), (gx, yin, Z_CAP), (gx, GL[2][1], Z_CAP)], (1, 0, 0))

    # ---- corner screen: recessed into a chunky bezel ----------------------
    b, c = Vector(BODY[1]), Vector(BODY[2])
    mid = (b + c) / 2
    corner = Vector((1, -1, 0)).normalized()
    FS = Frame((mid.x, mid.y, 0), corner)
    sw, zc, zh = (c - b).length, (Z_BASE + Z_CAP) / 2, Z_CAP - Z_BASE
    case.slab(FS, 0, zc, sw, zh, -0.14, 0.0, skip="top bottom front back")
    dark.rect(Frame(FS.p(0, 0, -0.14), -corner), 0, zc, sw, zh)                    # back of the bezel
    _, _, iw, ih, sd = case.recess_border(FS, 0, zc, sw, zh, 0.05, 0.10)
    screen.rect(FS, 0, zc, iw, ih, sd)
    d = sd + STEP                                                                  # the picture: big blocks only
    for x in (-0.26, 0.0, 0.26):
        ui.rect(FS, x, 2.20, 0.21, 0.20, d)                                        # clock
    white.rect(FS, -0.30, 1.93, 0.16, 0.14, d)                                     # widget
    ui.rect(FS, 0.09, 1.93, 0.52, 0.14, d)
    glow.disc(FS, 0.0, 1.57, 0.20, 8, d, rot=math.pi / 8)                          # avatar placeholder
    glow.rect(FS, 0.0, 1.28, 0.48, 0.18, d)
    white.rect(FS, -0.26, 1.02, 0.22, 0.12, d)                                     # weather
    ui.rect(FS, 0.13, 1.02, 0.44, 0.12, d)
    for x, part in ((-0.27, white), (0.0, ui), (0.27, glow)):
        part.rect(FS, x, 0.79, 0.17, 0.14, d)                                      # dock

    # ---- front I/O on the base: raised, with a lit power button -----------
    m = (Vector(OUTER[1]) + Vector(OUTER[2])) / 2
    FIO = Frame((m.x, m.y, 0), corner)
    io_z = (Z_SKIRT + Z_BASE) / 2
    glow.tube(FIO, 0.0, io_z, 0.09, 8, 0.0, 0.04)
    glow.disc(FIO, 0.0, io_z, 0.09, 8, 0.04)
    metal.plate(FIO, -0.30, io_z, 0.14, 0.14, 0.03, 0.02)
    for x in (0.27, 0.42):
        metal.plate(FIO, x, io_z, 0.10, 0.18, 0.03, 0.02)                          # ports

    # ---- interior, seen through the side glass (d = -y) -------------------
    FA = Frame((0, 0, 0), (0, -1, 0))
    shroud_top = 0.98
    internals.box((xin, 0.14, Z_BASE), (rad0, yin, shroud_top), skip="-z +y -x +x")      # PSU shroud
    for z in (0.72, 0.86):
        glow.rect(FA, -0.92, z, 0.36, 0.08, -0.14 + STEP)                          # shroud vents
    internals.slab(FA, -0.10, 1.64, 2.00, 1.32, -yin, -yin + 0.06, skip="back bottom")   # motherboard
    board = -yin + 0.06
    dark.slab(FA, -0.30, 1.85, 0.56, 0.56, board, board + 0.18)                    # CPU block
    glow.disc(FA, -0.30, 1.85, 0.23, SEG, board + 0.18 + STEP)                     # pump ring
    dark.disc(FA, -0.30, 1.85, 0.14, 8, board + 0.18 + 2 * STEP)
    dark.slab(FA, -0.82, 1.85, 0.20, 0.60, board, board + 0.10)                    # VRM heatsink
    for x in (0.20, 0.38, 0.56):
        glow.slab(FA, x, 1.85, 0.11, 0.60, board, board + 0.14)                    # RAM
    metal.slab(FA, -0.10, 1.29, 1.80, 0.62, -0.44, -0.20)                          # graphics card
    for x in (-0.52, 0.30):
        white.disc(FA, x, 1.29, 0.25, SEG, -0.20 + STEP)                           # its two fans
        dark.disc(FA, x, 1.29, 0.20, SEG, -0.20 + 2 * STEP)
        metal.disc(FA, x, 1.29, 0.07, 8, -0.20 + 3 * STEP)
    glow.rect(Frame((0, 0, 1.60), (0, 0, 1), up=(0, 1, 0)), -0.10, 0.32, 1.40, 0.10, STEP)   # card light strip

    fan(Frame((xin, 0, 0), (1, 0, 0)), -0.30, 1.90, 0.30, 0.0)                     # rear exhaust fan
    FB = Frame((rad1, 0, 0), (1, 0, 0))
    for z in (0.917, 1.55, 2.183):                                                 # three front fans
        fan(FB, 0.26, z, 0.28, 0.0)

    # ---- roof fans: the read from the gameplay camera ---------------------
    FU = Frame((0, 0, Z_TOP), (0, 0, 1), up=(0, 1, 0))
    # The fans live in the roof cap. Version 2 first also hung their bodies under the ceiling,
    # but seen from the front they sat right behind the LED strip and the two merged into one
    # confusing outline, so the space under the roof is left quiet.
    for wx in fan_x:
        # A real recess, not stacked flats: on the roof the camera sees these edge-on.
        glow.tube(FU, wx, 0.0, 0.34, SEG, 0.0, 0.12)           # outside of the glowing rim
        glow.ring(FU, wx, 0.0, 0.265, 0.34, SEG, 0.12)         # its top
        glow.tube(FU, wx, 0.0, 0.265, SEG, 0.04, 0.12, inward=True)   # its inside wall
        dark.disc(FU, wx, 0.0, 0.265, SEG, 0.04)               # recessed fan floor
        blades(FU, wx, 0.0, 0.34, 0.04 + STEP)                 # sheltered by the rim
        dark.tube(FU, wx, 0.0, 0.09, 8, 0.04, 0.10)            # hub
        dark.disc(FU, wx, 0.0, 0.09, 8, 0.10)

    # ---- blue LED strips: chunky dashes, not dots -------------------------
    def dashes(fr, x_a, y_a, x_b, y_b, count, w, h, depth):
        for i in range(count):
            t = (i + 0.5) / count
            blue.rect(fr, x_a + (x_b - x_a) * t, y_a + (y_b - y_a) * t, w, h, depth)

    back, front = -gy - 0.10, -gy - 0.06                       # just behind the side glass
    dark.slab(FA, -0.30, 2.42, 1.76, 0.12, back, front, skip="back top")
    dashes(FA, -1.18, 2.42, 0.58, 2.42, 6, 0.20, 0.08, front + STEP)
    dark.slab(FA, xin + 0.06, 1.47, 0.12, 1.62, back, front, skip="back left")
    dashes(FA, xin + 0.06, 0.66, xin + 0.06, 2.28, 6, 0.08, 0.20, front + STEP)
    FX = Frame((0, 0, 0), (1, 0, 0))
    dark.slab(FX, yin - 0.06, 1.55, 0.12, 1.78, rad1, 1.29, skip="back right")
    dashes(FX, yin - 0.06, 0.66, yin - 0.06, 2.44, 6, 0.08, 0.20, 1.29 + STEP)

    # ---- back panel: raised chamfered plates (viewer's right is -y) -------
    FK = Frame((bx0, 0, 0), (-1, 0, 0))
    internals.plate(FK, 0.30, 1.90, 0.74, 0.74, 0.04, 0.06)                        # exhaust
    dark.disc(FK, 0.30, 1.90, 0.26, SEG, 0.04 + STEP)
    internals.disc(FK, 0.30, 1.90, 0.09, 8, 0.04 + 2 * STEP)
    metal.plate(FK, -0.44, 1.90, 0.28, 0.74, 0.05, 0.05)                           # I/O shield
    for z in (1.40, 1.20):
        internals.plate(FK, -0.07, z, 1.02, 0.13, 0.04, 0.03)                      # expansion slots
    internals.plate(FK, -0.07, 0.88, 1.02, 0.40, 0.05, 0.05)                       # power supply
    metal.rect(FK, -0.36, 0.88, 0.22, 0.20, 0.05 + STEP)

    # ---- far side: one raised panel with three chunky vents ---------------
    FF = Frame((0, by1, 0), (0, 1, 0))
    internals.plate(FF, 0.0, zc, 2.30, 1.50, 0.05, 0.08)
    for i in range(3):
        dark.rect(FF, 0.50, 1.13 + i * 0.22, 0.90, 0.11, 0.05 + STEP)
    return P


# --------------------------------------------------------------------------- scene
def material(name, code, alpha):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    try:
        mat.use_nodes = True
    except Exception:
        pass
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    rgb = hex_linear(code)
    values = {"Base Color": (*rgb, 1.0), "Roughness": 0.7, "Metallic": 0.0, "Alpha": alpha}
    for sock in bsdf.inputs:
        if sock.identifier in values:
            sock.default_value = values[sock.identifier]
    mat.diffuse_color = (*rgb, alpha)
    mat.use_backface_culling = True   # draw it the way Roblox does: back faces are invisible
    if alpha < 1.0:
        for attr, value in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
            try:
                setattr(mat, attr, value)
            except Exception:
                pass
    return mat


def build():
    scene = bpy.context.scene
    col = bpy.data.collections.get(COLLECTION)
    if col is None:
        col = bpy.data.collections.new(COLLECTION)
        scene.collection.children.link(col)
    for ob in list(col.objects):                      # rebuild only what this script made
        mesh = ob.data
        bpy.data.objects.remove(ob, do_unlink=True)
        if mesh and mesh.users == 0:
            bpy.data.meshes.remove(mesh)

    report = {}
    for name, part in make_parts().items():
        bm = part.bm
        if not bm.faces:
            bm.free()
            continue
        bm.normal_update()
        box_uv(bm)
        mesh = bpy.data.meshes.new(name)
        bm.to_mesh(mesh)
        tris = sum(len(f.verts) - 2 for f in bm.faces)
        bm.free()
        mesh.materials.append(material(name, *PALETTE[name]))
        ob = bpy.data.objects.new(name, mesh)
        col.objects.link(ob)
        report[ob.name] = tris
    bpy.context.view_layer.update()   # otherwise view_layer.objects still lists the removed objects as None
    return report


if __name__ == "__main__" or True:
    result = build()
    print("parts:", result)
    print("total triangles:", sum(result.values()))
