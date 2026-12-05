"""Style test for the primary references (art/references/PRIMARY.md): the desk set's speaker rebuilt
in the angular, broad-chamfered, hand-painted language. A study, not a delivered asset.

Version 2 (ART_STYLE C21): the cabinet is a restrained box; the stylisation is in what makes a
speaker a speaker (oversized, layered drivers) and every detail has a job (carry handles, bass
port, terminals, volume knob). Version 1 (hourglass body, thick cap and plinth) is style_study_v1.py.

    import sys, importlib
    sys.path.insert(0, "<JamNova>/pipeline/blender"); sys.path.insert(0, "<JamNova>/pipeline/blender/builds")
    import style_study; importlib.reload(style_study); style_study.build()
"""
import importlib
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
for path in (HERE, os.path.dirname(HERE)):
    if path not in sys.path:
        sys.path.insert(0, path)
import jamnova_kit as kit  # noqa: E402

importlib.reload(kit)
import jamnova_paint as paint  # noqa: E402

importlib.reload(paint)
from jamnova_kit import UP, Frame, Piece, chamfer, cut, facet, hoop, lathe, loft, ngon, prism  # noqa: E402

COLLECTION = "JamNova_style-study"
TEXTURE = os.path.join(ROOT, "assets", "textures", "style-study", "style-study.png")
print("[style-study] texture:", TEXTURE)

B = Frame((0, 0, 0), (0, 1, 0))


def cutrect(cx, cy, w, h, c):
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
    return [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]


def lean(p0, p1, out):
    """Drawing plane on a leaning wall that runs from p0 up to p1 and faces roughly `out`."""
    p0, p1, out = Vector(p0), Vector(p1), Vector(out)
    up = (p1 - p0).normalized()
    return Frame(tuple((p0 + p1) / 2), tuple((out - out.dot(up) * up).normalized()), up=tuple(up))


def chip(point, along, r=0.04, length=(0.075, 0.05)):
    """Cutter for a nick in an edge: a diamond across the edge that tapers to nothing both ways,
    longer one way than the other so it looks struck, not machined."""
    fr = Frame(tuple(point), tuple(along))
    d = lambda k: [(r * k, 0), (0, r * k), (-r * k, 0), (0, -r * k)]
    return Piece.of(loft(fr, [(d(0.12), -length[0]), (d(1.0), 0.0), (d(0.12), length[1])]))


def P(colour, kind="plastic", **more):
    return dict(colour=colour, kind=kind, **more)


BODY = P("#4B479E", marks=0.2)
TRIM = P("#29244F")
BEZEL = P("#A9A3D6", "metal")
RUBBER = P("#1B1838", edge=0.5)
CONE = P("#C2417F")
GLOW = P("#3DF2FF", "glow")
METAL = P("#C9CEE6", "metal")


def speaker():
    """1.08 x 0.94 x 1.63. A stout, plain cabinet with broad cut corners; the drivers carry the character."""
    groups = {}

    def add(name, spec, *items):
        for item in items:
            piece = item if isinstance(item, Piece) else Piece.of(item)
            groups.setdefault(name, []).append(piece.painted(spec))

    def soft(bm):
        return Piece.of(bm, soft=True)

    # ---- cabinet: cut-corner plan, walls two per cent in from base to top, one broad flat chamfer
    # round the top. No cap, no plinth slab: a thin recessed base lifts it off the floor.
    z0, z1 = 0.13, 1.50
    body = loft(UP, [(cutrect(0, 0, 1.04, 0.86, 0.115), 0.07), (cutrect(0, 0, 1.08, 0.90, 0.12), z0),
                     (cutrect(0, 0, 1.04, 0.87, 0.12), z1), (cutrect(0, 0, 0.90, 0.73, 0.09), 1.58)])
    F = lean((0, -0.45, z0), (0, -0.435, z1), (0, -1, 0))             # front
    R = lean((0, 0.45, z0), (0, 0.435, z1), (0, 1, 0))                # rear
    sides = [lean((s * 0.54, 0, z0), (s * 0.52, 0, z1), (s, 0, 0)) for s in (1, -1)]
    yw, yt, yh, yp, yc, knob = -0.245, 0.365, 0.30, 0.28, -0.30, (0.0, -0.15)

    holes = [Piece.of(prism(F, cutrect(0, 0, 0.74, 1.22, 0.08), -0.18, 0.3)),          # behind the baffle
             Piece.of(prism(R, ngon(0, yp, 0.135), -0.14, 0.3)),                       # bass port
             Piece.of(prism(R, cutrect(0, yc, 0.34, 0.22, 0.05), -0.06, 0.3)),         # terminal cup
             Piece.of(prism(UP, ngon(*knob, 0.14), 1.53, 1.9))]                        # knob well
    holes += [Piece.of(prism(S, cutrect(0, yh, 0.42, 0.26, 0.07), -0.11, 0.3)) for S in sides]   # handle pockets
    add("Body", BODY, facet(cut(body, kit.to_bm(holes))))
    add("Trim", TRIM, facet(prism(UP, cutrect(0, 0, 1.00, 0.82, 0.10), 0.0, 0.10)))

    # ---- baffle: a dark plate set into the front, pierced for the two drivers
    baffle = prism(F, cutrect(0, 0, 0.75, 1.23, 0.082), -0.07, -0.03)
    wells = kit.to_bm([Piece.of(prism(F, ngon(0, yw, 0.295), -0.2, 0.2)), Piece.of(prism(F, ngon(0, yt, 0.165), -0.2, 0.2))])
    add("Trim", TRIM, facet(cut(baffle, wells)))

    # ---- woofer, the feature pushed furthest: nearly the full width of the baffle, in five layers.
    # Chamfered flange, a light ring sunk inside it, a rolled surround (the one smooth form), a
    # faceted cone and a domed cap.
    add("Bezel", BEZEL, facet(hoop(F, 0, yw, [(0.275, -0.10), (0.335, -0.10), (0.335, 0.012), (0.315, 0.035), (0.29, 0.035), (0.275, 0.018)])))
    add("Glow", GLOW, hoop(F, 0, yw, [(0.232, -0.12), (0.28, -0.12), (0.28, -0.012), (0.232, -0.012)]))
    add("Rubber", RUBBER, soft(hoop(F, 0, yw, [(0.17, -0.09), (0.238, -0.09), (0.238, -0.03), (0.224, 0.005), (0.203, 0.018),
                                               (0.184, 0.005), (0.17, -0.035)], soft=True)))
    add("Cone", CONE, facet(lathe(F, 0, yw, [(0.176, -0.155), (0.176, -0.045), (0.08, -0.13), (0.0, -0.13)])))
    add("Bezel", BEZEL, soft(lathe(F, 0, yw, [(0.072, -0.14), (0.072, -0.112), (0.052, -0.09), (0.0, -0.078)], soft=True)))

    # ---- tweeter: a flange, a faceted horn and a dome
    add("Bezel", BEZEL, facet(hoop(F, 0, yt, [(0.145, -0.10), (0.20, -0.10), (0.20, 0.008), (0.184, 0.026), (0.158, 0.026), (0.145, 0.01)])))
    add("Rubber", RUBBER, facet(lathe(F, 0, yt, [(0.15, -0.15), (0.15, -0.02), (0.06, -0.10), (0.0, -0.10)])))
    add("Cone", CONE, soft(lathe(F, 0, yt, [(0.066, -0.11), (0.066, -0.085), (0.048, -0.058), (0.0, -0.044)], soft=True)))

    # ---- sides: a carry handle, a bar across a pocket
    for S in sides:
        add("Trim", TRIM, chamfer(prism(S, cutrect(0, yh, 0.43, 0.08, 0.012), -0.09, -0.008), width=0.02, where=kit.at(S, -0.008)))

    # ---- rear, on the centre line: a flared bass port above a terminal cup with two posts
    add("Trim", TRIM, facet(hoop(R, 0, yp, [(0.095, -0.13), (0.172, -0.13), (0.172, 0.0), (0.155, 0.02), (0.125, 0.02), (0.095, -0.03)])))
    add("Rubber", RUBBER, lathe(R, 0, yp, [(0.10, -0.15), (0.10, -0.11), (0.0, -0.11)]))
    add("Bezel", BEZEL, facet(prism(R, cutrect(0, yc, 0.35, 0.23, 0.052), -0.08, -0.035)))
    for x, spec, name in ((-0.085, CONE, "Cone"), (0.085, RUBBER, "Rubber")):
        add(name, spec, facet(lathe(R, x, yc, [(0.052, -0.05), (0.052, -0.012), (0.038, 0.0), (0.038, 0.024), (0.0, 0.024)])))

    # ---- top: a volume knob in a lit well, where the gameplay camera sees it
    add("Glow", GLOW, lathe(UP, *knob, [(0.145, 1.50), (0.145, 1.548), (0.0, 1.548)]))
    add("Metal", METAL, facet(lathe(UP, *knob, [(0.10, 1.52), (0.10, 1.60), (0.082, 1.63), (0.0, 1.63)])))
    return groups


def build(at=(7.0, 0.0, 0.0), size=1024):
    report = kit.build_objects(COLLECTION, speaker(), uv="paint")
    objects = list(bpy.data.collections[COLLECTION].objects)
    for ob in objects:
        ob.matrix_world = Matrix.Translation(at)
    bpy.context.view_layer.update()
    paint.handpaint(objects, TEXTURE, size=size, name="style-study")
    return report
