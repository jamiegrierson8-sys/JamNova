"""Style test for the primary references (art/references/PRIMARY.md): the desk set's speaker rebuilt
in the angular, broad-chamfered, hand-painted language. A study, not a delivered asset.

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
from jamnova_kit import UP, Frame, Piece, chamfer, cut, facet, lathe, loft, ngon, prism, ring  # noqa: E402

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


BODY = P("#5750D8")
TRIM = P("#29244F")
BEZEL = P("#B4A6FF", "metal")
DARK = P("#15122B", flat=True)
CAP = P("#3DF2FF", "glow")
TOP = P("#F23D9B")
GLOW = P("#3DF2FF", "glow")
METAL = P("#C9D2FF", "metal")


def speaker():
    """1.14 x 1.06 x 1.62. A waisted cabinet between a flared plinth and a heavy overhanging cap."""
    groups = {}

    def add(name, spec, *items):
        for item in items:
            piece = item if isinstance(item, Piece) else Piece.of(item)
            groups.setdefault(name, []).append(piece.painted(spec))

    # ---- three masses: plinth, waisted body, cap. Cut corners, broad flat chamfers, every edge hard.
    plinth = loft(UP, [(cutrect(0, 0, 1.06, 0.98, 0.14), 0.0), (cutrect(0, 0, 1.06, 0.98, 0.14), 0.10),
                       (cutrect(0, 0, 0.92, 0.84, 0.12), 0.21)])
    nicks = kit.to_bm([chip((0.24, -0.49, 0.10), (1, 0, 0)), chip((-0.53, 0.12, 0.10), (0, 1, 0), r=0.035)])
    add("Trim", TRIM, facet(cut(plinth, nicks)))
    waist, z0, z1, z2 = (0.78, 0.72), 0.16, 0.66, 1.26
    body = loft(UP, [(cutrect(0, 0, 0.92, 0.84, 0.12), z0), (cutrect(0, 0, *waist, 0.10), z1), (cutrect(0, 0, 0.96, 0.88, 0.12), z2)])

    # the two leaning front walls, each with its own drawing plane
    def wall(ya, za, yb, zb):
        up = Vector((0, yb - ya, zb - za)).normalized()
        return Frame((0, (ya + yb) / 2, (za + zb) / 2), (0, -up.z, up.y), up=up)
    low, high = wall(-0.42, z0, -0.36, z1), wall(-0.36, z1, -0.44, z2)
    holes = [Piece.of(prism(low, ngon(0, 0.0, 0.155), -0.09, 0.3)), Piece.of(prism(high, ngon(0, -0.10, 0.095), -0.08, 0.3))]
    # inset panels on the lower side and back walls: depth instead of a trim laid on top
    for s in (1, -1):
        fr = lean((s * 0.46, 0, z0), (s * 0.39, 0, z1), (s, 0, 0))
        holes.append(Piece.of(prism(fr, cutrect(0, 0, 0.36, 0.25, 0.06), -0.05, 0.3)))
    holes.append(Piece.of(prism(lean((0, 0.42, z0), (0, 0.36, z1), (0, 1, 0)), cutrect(0, 0, 0.44, 0.25, 0.06), -0.05, 0.3)))
    wells = kit.to_bm(holes)
    add("Body", BODY, facet(cut(body, wells)))
    cap = loft(UP, [(cutrect(0, 0, 0.98, 0.90, 0.12), 1.22), (cutrect(0, 0, 1.14, 1.06, 0.16), 1.35),
                    (cutrect(0, 0, 1.14, 1.06, 0.16), 1.47), (cutrect(0, 0, 0.98, 0.90, 0.13), 1.58)])
    nicks = kit.to_bm([chip((-0.26, -0.53, 1.47), (1, 0, 0), r=0.045), chip((0.57, 0.16, 1.47), (0, 1, 0)),
                       chip((0.20, 0.53, 1.35), (-1, 0, 0), r=0.035)])
    add("Trim", TRIM, facet(cut(cap, nicks)))
    add("Accent", TOP, chamfer(prism(UP, cutrect(0, 0, 0.82, 0.74, 0.10), 1.55, 1.62), width=0.03, where=kit.at(UP, 1.62)))

    # ---- drivers: a cut-corner bezel round each well, a dark cone with a bright cap
    for fr, y, r, size in ((low, 0.0, 0.155, (0.44, 0.42)), (high, -0.10, 0.095, (0.32, 0.30))):
        outer = cutrect(0, y, size[0], size[1], size[1] * 0.30)
        inner = cutrect(0, y, 2 * r + 0.01, 2 * r + 0.01, r * 0.58)
        add("Bezel", BEZEL, chamfer(ring(fr, outer, inner, -0.02, 0.045), width=0.028, where=kit.at(fr, 0.045)))
        add("Dark", DARK, lathe(fr, 0, y, [(r + 0.01, -0.085), (r + 0.01, -0.06), (r * 0.42, -0.025), (0.0, -0.025)]))
        add("Accent", CAP, lathe(fr, 0, y, [(r * 0.44, -0.04), (r * 0.44, -0.01), (r * 0.26, 0.012), (0.0, 0.012)]))
    add("Glow", GLOW, chamfer(prism(high, cutrect(0, 0.17, 0.40, 0.085, 0.03), -0.02, 0.035), width=0.02, where=kit.at(high, 0.035)))

    # ---- sides: a wedge grip on each upper wall; back: a plate with two bolts
    for s in (1, -1):
        up = Vector((s * 0.09, 0, 0.60)).normalized()
        side = Frame((s * 0.435, 0, 0.96), (s * up.z, 0, -s * up.x), up=up)
        add("Trim", TRIM, chamfer(prism(side, [(-0.22, -0.11), (0.22, -0.11), (0.15, 0.11), (-0.15, 0.11)], -0.03, 0.055),
                                  width=0.035, where=kit.at(side, 0.055)))
    up = Vector((0, 0.08, 0.60)).normalized()
    back = Frame((0, 0.40, 0.96), (0, up.z, -up.y), up=up)
    add("Bezel", BEZEL, chamfer(prism(back, cutrect(0, 0, 0.46, 0.34, 0.08), -0.03, 0.04), width=0.028, where=kit.at(back, 0.04)))
    for x in (-0.13, 0.13):
        add("Metal", METAL, lathe(back, x, 0, [(0.055, 0.02), (0.055, 0.06), (0.035, 0.08), (0.0, 0.08)]))
    return groups


def build(at=(7.0, 0.0, 0.0), size=1024):
    report = kit.build_objects(COLLECTION, speaker(), uv="paint")
    objects = list(bpy.data.collections[COLLECTION].objects)
    for ob in objects:
        ob.matrix_world = Matrix.Translation(at)
    bpy.context.view_layer.update()
    paint.handpaint(objects, TEXTURE, size=size, name="style-study")
    return report
