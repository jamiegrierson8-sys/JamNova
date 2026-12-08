"""JamNova method: decide each component, then measure what was built. Beside the kit; changes nothing in it.

NOT ADOPTED (C51, C55). A draft written for C50 and kept unchanged so that camera versions 6 and 7 still rebuild.
Its briefs, kinds and thresholds are not part of the working framework, and its figures are not targets
(art/GUIDE.md). Asked for by C50: "investigate why these weaknesses keep occurring and develop
reusable modelling techniques and decision-making principles to address them. Do not globally change our existing
geometry, smoothing or bevel defaults." So nothing here is a default and nothing is applied to a whole asset: every
answer is given for one component, and every figure is reported for one component.

Two halves (the reasons are in `art/archive/studies/modelling-method/findings.md`):

    brief, Brief, card      the seven questions of C50 point 4, answered for a component that carries the asset,
                            before it is modelled; a full brief with a question left out is an error
    minor                   the short form for a lesser component: its weight and whether it is one form
    TREATMENTS              starting points for the four controls C50 tells apart (curvature, bevel width, mesh
                            resolution, smooth shading), by what a component is; a place to start, never a rule
    thickness               how thick a piece really is (the wall a ray meets going in), for one piece
    measure, report         what was built, component by component: closed pieces, pieces pushed into pieces and how
                            deep, smooth forms pushed into smooth forms, slight free-standing pieces, how each is
                            shaded; checked against the briefs if given
    measure_file            the same for an exported file

The figures find faults; they do not prove quality (the same warning as `kit.audit`). A count is a question to
answer about one component, never a number to chase across an asset.

Kept light, as C51 asks: "The framework should facilitate better artistic judgement rather than introduce excessive
bureaucracy or rigid classifications." A full brief is for a component that carries the asset (a skull, an icing
layer, a chassis); a lesser one gets `minor` (a weight, one form or not) or nothing at all: "We do not need an
extensive decision-making process for every simple screw, button or minor detail." The kinds in TREATMENTS are
"useful starting points rather than restrictive classifications": a brief may name one, several, or none. And
"artistic quality remains the ultimate acceptance criterion": `measure` raises questions; whether an asset
succeeds is decided by looking at it beside the approved assets.
"""
import math

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

# Shares of the asset's longest dimension, so the figures mean the same at any scale.
FLOOR = 0.03                                    # ART_STYLE A4: nothing thinner than 3 % of the longest dimension
WEIGHT = {"fine": 0.03, "normal": 0.05, "heavy": 0.08}     # my proposal: the least thickness a brief may ask for
SLIGHT = (0.05, 5.0)                            # my proposal: thinner than 5 % and more than 5 times as long as thick,
FREE = 0.35                                     # and standing free: under 35 % of its surface against another piece
SINK = 0.004                                    # deeper than this is one piece pushed into another, not touching
BEND = math.radians(2.0)                        # an edge that turns less than this is flat

# How a treatment is expected to be shaded: the share of a component's bending edges that are smooth (0 all hard,
# 1 all smooth). My proposal, read off approved assets (benchmark PC case 0.00-0.02, approved cameras' bodies 0.01,
# the approved chair's fabric 0.92 against its frame 0.10, the approved mouse's body 0.77, lens barrels 0.32-0.46).
EXPECT = {"casing": (0.0, 0.35), "timber": (0.0, 0.35), "moulded shell": (0.5, 1.0), "cushion": (0.8, 1.0),
          "poured": (0.8, 1.0), "organic": (0.8, 1.0), "turned": (0.1, 0.9), "member": (0.0, 1.0)}

QUESTIONS = ("material", "nature", "surfaces", "sharp", "transitions", "weight", "technique")
NATURES = ("manufactured", "organic", "soft", "rigid", "fluid")          # C50's words

# What a component is -> where to start on each of the four controls, and the tool that makes it. C50: "Distinguish
# between geometric curvature, bevel width, mesh resolution and smooth shading. These are different tools that solve
# different problems." curvature = the shape itself (outline, section, silhouette); bevel = how wide an edge is
# broken (says how a thing is made); resolution = how many sides, rings or levels (only how true a curve looks);
# shading = which edges stay hard (changes no outline at all).
TREATMENTS = {
    "casing": dict(
        of="a manufactured rigid enclosure: a PC chassis, a camera body, a monitor back",
        curvature="planes; a curve only where one is designed (a wedge, a lean, one swept face)",
        bevel="narrow and by how it is made (kit.EDGES: cut, machined, folded, feature); wide only on a main outline",
        resolution="the least that holds the outline; no loops across flat faces",
        shading="hard above the kit's 40 degrees; chamfers carry the weighted normals",
        technique="kit prism / block / slab; kit.sunk, kit.seat, forms.recess for features that sit in it"),
    "moulded shell": dict(
        of="a manufactured smooth shell: a mouse, a controller, a helmet, a moulded seat back",
        curvature="double-curved, drawn as sections and a side profile; the outline is designed, not a ball",
        bevel="none on the shell: its panels are separated by cut seams, its openings by creased rims",
        resolution="enough sections for a clean outline, or one subdivision level over a drawn cage",
        shading="smooth; seams, rims and the foot edge hard",
        technique="forms.shell or forms.subdivide(hold=rims); forms.seam for panel lines; forms.recess for buttons"),
    "timber": dict(
        of="sawn or cast flat stock: a wooden tabletop, a shelf, a plank, a stone slab",
        curvature="broad flat faces; ends and corners square or one plain radius",
        bevel="restrained: one small chamfer, the same all round",
        resolution="the least; a plain box is a legitimate shape (A16)",
        shading="hard",
        technique="kit.block / kit.slab"),
    "cushion": dict(
        of="a soft filled thing: a seat pad, a headrest, a pillow, a wrist rest",
        curvature="pillowed: it bulges between its seams and is clearly rounder than the frame that holds it",
        bevel="none: the roundness is the form, not an edge treatment",
        resolution="one or two subdivision levels over a low cage",
        shading="smooth all over; only a stitched seam is hard",
        technique="forms.subdivide(hold=seams) or kit.loft(soft=True)"),
    "poured": dict(
        of="a fluid that set or is flowing: icing, glaze, melted chocolate, lava, slime, snow",
        curvature="flowing: a level top, a rounded shoulder, a rolled lip, runs that end in drops",
        bevel="none",
        resolution="columns enough for each run; rows enough for the shoulder and the lip",
        shading="smooth all over",
        technique="forms.columns + forms.pour; forms.glaze_ring over a ring; one surface, never tabs on a slab"),
    "organic": dict(
        of="a grown or carved form: a skull, a bone, a horn, a creature, a plant",
        curvature="a drawn silhouette first; smooth double curvature with defined features (ridges, rims, hollows)",
        bevel="none; a feature's rim is a creased loop",
        resolution="one subdivision level over a cage that already has the features",
        shading="smooth; feature rims hard or half-creased",
        technique="forms.polar + warp, sculpt, to_outline + recess, subdivide; teeth and jaw separate pieces"),
    "turned": dict(
        of="what turns, is gripped or looks through: a lens, a knob, a wheel, a reel, a pipe (A19)",
        curvature="a surface of revolution with a designed profile",
        bevel="a hard ring where the profile bends (the kit does it)",
        resolution="sides by size and role (kit.sides); more only where it is lit or carries the identity",
        shading="smooth round the turn, hard at the rings",
        technique="kit.lathe / kit.pipe / kit.collar"),
    "member": dict(
        of="what carries load or is held: a leg, a rail, a handle, a bracket, a strap",
        curvature="straight or one designed bend; its weight is its thickness, decided for this member",
        bevel="small, by its material",
        resolution="8 to 12 sides if round",
        shading="by its material",
        technique="kit.pipe / kit.prism / forms.sweep; check with thickness() before building"),
}


class Brief:
    """The decisions for one component, taken before it is modelled."""
    __slots__ = ("part", "treatment", "one") + QUESTIONS

    def __init__(self, part, treatment, one, answers):
        self.part, self.treatment, self.one = part, treatment, one
        for q in QUESTIONS:
            setattr(self, q, answers[q])


def brief(part, treatment=None, one=True, **answers):
    """Answer C50's seven questions for one component. `part` is the object's name, with or without the asset's prefix ("Skull" for "CAM07v6_Skull").

        material     what it represents ("set chocolate icing", "anodised aluminium", "bone")
        nature       one or more of NATURES, comma separated ("manufactured, rigid")
        surfaces     which are flat and which curved
        sharp        which edges stay sharp
        transitions  how its features run into each other and into its neighbours
        weight       "fine", "normal" or "heavy": the least thickness it may have (WEIGHT), for this component
        technique    how it is made, and why that suits the form
        one          True: one continuous form, expected as one closed surface. False: an assembly of separate things
        treatment    optional: a key of TREATMENTS, or several, where its four controls start; a starting point
                     that a component may combine or leave
    """
    missing = [q for q in QUESTIONS if not str(answers.get(q, "")).strip()]
    extra = [k for k in answers if k not in QUESTIONS]
    if missing or extra:
        raise ValueError(f"brief for {part!r}: unanswered {missing}, unknown {extra}")
    bad = [w.strip() for w in answers["nature"].split(",") if w.strip() not in NATURES]
    if bad:
        raise ValueError(f"brief for {part!r}: nature {bad} is not one of {NATURES}")
    if answers["weight"] not in WEIGHT:
        raise ValueError(f"brief for {part!r}: weight is one of {tuple(WEIGHT)}")
    return Brief(part, _kinds(part, treatment), one, answers)


def _kinds(part, treatment):
    """None, one kind or several: a component may combine kinds or belong to none."""
    kinds = () if treatment is None else (treatment,) if isinstance(treatment, str) else tuple(treatment)
    bad = [k for k in kinds if k not in TREATMENTS]
    if bad:
        raise ValueError(f"brief for {part!r}: {bad} not among {tuple(TREATMENTS)}")
    return kinds


def minor(part, weight="normal", one=True, treatment=None, note=""):
    """The short form, for a component that does not carry the asset: how heavy it should be, whether it is one
    form, and a word on it if there is one to say. Screws, buttons and trims need no brief at all."""
    if weight not in WEIGHT:
        raise ValueError(f"brief for {part!r}: weight is one of {tuple(WEIGHT)}")
    answers = dict.fromkeys(QUESTIONS, "")
    answers.update(weight=weight, technique=note)
    return Brief(part, _kinds(part, treatment), one, answers)


def card(briefs):
    """The briefs as a markdown table, for the asset's review."""
    head = ("Component", "Material", "Nature", "Flat or curved", "Sharp edges", "Transitions", "Weight", "Technique")
    rows = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for b in briefs:
        if not b.material:                                   # a minor component: not in the table
            continue
        form = "one form" if b.one else "assembly"
        rows.append("| " + " | ".join((f"{b.part} ({form})", b.material, b.nature, b.surfaces, b.sharp, b.transitions,
                                         b.weight, b.technique)) + " |")
    return "\n".join(rows)


# --------------------------------------------------------------------------- measuring
def _wmedian(pairs):
    pairs = sorted(pairs)
    total = sum(w for _, w in pairs)
    run = 0.0
    for v, w in pairs:
        run += w
        if run >= total * 0.5:
            return v
    return pairs[-1][0] if pairs else 0.0


def _thick(co, tris, bvh, limit=240):
    """Area-weighted median of the distance a ray travels inside the piece, cast inward from its faces: the wall
    of a shell, the thin way through a plate, the diameter of a rod. None if the piece is not closed enough."""
    step = max(1, len(tris) // limit)
    found = []
    for t in tris[::step]:
        a, b, c = (co[i] for i in t)
        n = (b - a).cross(c - a)
        area = n.length / 2
        if area < 1e-12:
            continue
        n.normalize()
        hit = bvh.ray_cast((a + b + c) / 3 - n * 1e-5, -n)
        if hit[0] is not None and hit[3] > 2e-5:
            found.append((hit[3], area))
    return _wmedian(found) if found else None


def thickness(bm):
    """How thick a piece is, in the units it is drawn in. For a builder, before the piece is built:
    `assert method.thickness(bm) >= 0.12`, decided for that piece."""
    bm.verts.ensure_lookup_table()
    bm.verts.index_update()
    co = [v.co.copy() for v in bm.verts]
    tris = [tuple(l.vert.index for l in tri) for tri in bm.calc_loop_triangles()]
    return _thick(co, tris, BVHTree.FromPolygons(co, tris))


def _long(points):
    """About the longest distance across a set of points."""
    c = sum(points, Vector()) / len(points)
    a = max(points, key=lambda p: (p - c).length_squared)
    b = max(points, key=lambda p: (p - a).length_squared)
    return (b - a).length


def _pieces(obj, dg, weld):
    """The closed pieces of one object, in world space, welded by position (an export splits vertices at hard
    edges and seams, so connection by index would cut one piece into many)."""
    ev = obj.evaluated_get(dg)
    me = ev.to_mesh()
    me.calc_loop_triangles()
    mw, rot = obj.matrix_world, obj.matrix_world.to_3x3().inverted().transposed()
    key, co, vid = {}, [], []
    for v in me.vertices:
        p = mw @ v.co
        k = (round(p.x / weld), round(p.y / weld), round(p.z / weld))
        if k not in key:
            key[k] = len(co)
            co.append(p)
        vid.append(key[k])
    normals = me.corner_normals
    parent = list(range(len(co)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    tris, corner = [], []
    for t in me.loop_triangles:
        ids = tuple(vid[i] for i in t.vertices)
        if len(set(ids)) < 3:
            continue
        tris.append(ids)
        corner.append(tuple((rot @ normals[i].vector).normalized() for i in t.loops))
        a, b, c = (root(i) for i in ids)
        parent[a] = parent[b] = c
    ev.to_mesh_clear()
    groups = {}
    for n, ids in enumerate(tris):
        groups.setdefault(root(ids[0]), []).append(n)
    out = []
    for members in groups.values():
        used = sorted({i for n in members for i in tris[n]})
        remap = {i: k for k, i in enumerate(used)}
        pco = [co[i] for i in used]
        ptris = [tuple(remap[i] for i in tris[n]) for n in members]
        # how its bending edges are shaded: smooth across (curved) or split (hard), by length
        edges = {}
        for n, t in zip(members, ptris):
            for k in range(3):
                a, b = t[k], t[(k + 1) % 3]
                edges.setdefault((min(a, b), max(a, b)), []).append((t, corner[n][k], corner[n][(k + 1) % 3], a))
        flat = curved = hard = 0.0
        for (a, b), uses in edges.items():
            if len(uses) != 2:
                continue
            length = (pco[a] - pco[b]).length
            (t1, n1a, n1b, s1), (t2, n2a, n2b, s2) = uses
            f1 = (pco[t1[1]] - pco[t1[0]]).cross(pco[t1[2]] - pco[t1[0]])
            f2 = (pco[t2[1]] - pco[t2[0]]).cross(pco[t2[2]] - pco[t2[0]])
            if f1.length < 1e-12 or f2.length < 1e-12:
                continue
            if f1.angle(f2) < BEND:
                flat += length
                continue
            # corner normals at the edge's first vertex, as each triangle sees it
            m1 = n1a if s1 == a else n1b
            m2 = n2a if s2 == a else n2b
            if m1.angle(m2) > BEND:
                hard += length
            else:
                curved += length
        bvh = BVHTree.FromPolygons(pco, ptris)
        lo = Vector((min(p.x for p in pco), min(p.y for p in pco), min(p.z for p in pco)))
        hi = Vector((max(p.x for p in pco), max(p.y for p in pco), max(p.z for p in pco)))
        probes = pco[::max(1, len(pco) // 300)] + [(pco[t[0]] + pco[t[1]] + pco[t[2]]) / 3
                                                   for t in ptris[::max(1, len(ptris) // 300)]]
        out.append(dict(object=obj.name, tris=len(ptris), co=pco, bvh=bvh, lo=lo, hi=hi, probes=probes,
                        thick=_thick(pco, ptris, bvh), long=_long(pco),
                        soft=round(curved / (curved + hard), 2) if curved + hard else None))
    return out


def _depth(a, b, near, mark):
    """How far piece a reaches into piece b: the deepest of a's probe points that lies inside b. Also marks the
    probe points of a that lie in b or within `near` of it (a's surface that is against another piece)."""
    deep = 0.0
    for k, p in enumerate(a["probes"]):
        if not all(b["lo"][i] - near <= p[i] <= b["hi"][i] + near for i in range(3)):
            continue
        loc, normal, _, dist = b["bvh"].find_nearest(p)
        if loc is None:
            continue
        inside = (p - loc).dot(normal) < 0
        if inside:
            deep = max(deep, dist)
        if inside or dist < near:
            mark.add(k)
    return deep


def _named(name, part):
    """Does an object carry this brief? Its name without the asset's prefix ("CAM07v6_") and without an import's
    ".001" is the part, or the whole name is."""
    base = name.rsplit(".", 1)[0] if name.rsplit(".", 1)[-1].isdigit() else name
    return part.lower() in (base.lower(), base.split("_", 1)[-1].lower())


def measure(objects, briefs=()):
    """What was built, component by component. Returns a dict:

        longest, tris, pieces                 of the whole asset (pieces = closed surfaces)
        objects   name -> pieces, tris, thick (thinnest piece, share of longest), soft (share of its bending edges
                  shaded smooth: 0 all hard, 1 all smooth), pushed (pairs of its own pieces sunk into each other)
        pushed    pairs of pieces sunk into each other deeper than SINK, with the depth (share of longest)
        blobs     the pairs of `pushed` where both pieces are smooth-shaded forms: one form faked with several
        slight    free-standing pieces thin for their length (SLIGHT, FREE): legs, handles, straps, rails, discs
        floor     free-standing pieces under FLOOR (ART_STYLE A4)
        plates    how many thin pieces lie against another piece (glass, screens, bezels): counted, not a fault
        shading   share of the asset's triangles in pieces that are hard, mixed, smooth
        questions things to answer, component by component; with briefs, also what does not match a brief
    """
    objects = [o for o in objects if o.type == "MESH"]
    dg = bpy.context.evaluated_depsgraph_get()
    corners = [o.matrix_world @ Vector(c) for o in objects for c in o.bound_box]
    longest = max(max(p[k] for p in corners) - min(p[k] for p in corners) for k in range(3))
    pieces = [p for o in objects for p in _pieces(o, dg, longest * 2e-5)]
    pushed, blobs, near = [], [], longest * 0.01
    for p in pieces:
        p["against"] = set()
    for i, a in enumerate(pieces):
        for b in pieces[i + 1:]:
            if any(a["lo"][k] - near > b["hi"][k] or b["lo"][k] - near > a["hi"][k] for k in range(3)):
                continue
            deep = max(_depth(a, b, near, a["against"]), _depth(b, a, near, b["against"])) / longest
            if deep > SINK and a["bvh"].overlap(b["bvh"]):
                pushed.append((a["object"], b["object"], round(deep, 3)))
                if (a["soft"] or 0) > 0.8 and (b["soft"] or 0) > 0.8:
                    blobs.append(pushed[-1])
    per, slight, floor, plates = {}, [], [], 0
    band = {"hard": 0, "mixed": 0, "smooth": 0}
    for p in pieces:
        o = per.setdefault(p["object"], dict(pieces=0, tris=0, thick=None, soft=[0.0, 0], pushed=0))
        o["pieces"] += 1
        o["tris"] += p["tris"]
        if p["soft"] is not None:
            o["soft"][0] += p["soft"] * p["tris"]
            o["soft"][1] += p["tris"]
            band["hard" if p["soft"] < 0.2 else "smooth" if p["soft"] > 0.8 else "mixed"] += p["tris"]
        if p["thick"] is not None:
            t = p["thick"] / longest
            o["thick"] = t if o["thick"] is None else min(o["thick"], t)
            free = len(p["against"]) / len(p["probes"]) < FREE
            if t < SLIGHT[0] and not free:
                plates += 1
            if t < FLOOR and free:
                floor.append((p["object"], round(t, 3)))
            if t < SLIGHT[0] and free and p["long"] / p["thick"] > SLIGHT[1]:
                slight.append((p["object"], round(t, 3), round(p["long"] / p["thick"], 1)))
    for a, b, _ in pushed:
        if a == b:
            per[a]["pushed"] += 1
    for o in per.values():
        o["soft"] = round(o["soft"][0] / o["soft"][1], 2) if o["soft"][1] else None
        o["thick"] = round(o["thick"], 3) if o["thick"] is not None else None
    tris = sum(p["tris"] for p in pieces)
    shaded = sum(band.values()) or 1
    result = dict(longest=round(longest, 3), tris=tris, pieces=len(pieces), objects=per, pushed=pushed, blobs=blobs,
                  slight=slight, floor=floor, plates=plates, shading={k: round(v / shaded, 2) for k, v in band.items()})
    questions = []
    top = max(result["shading"], key=result["shading"].get)
    if result["shading"][top] >= 0.9 and len(per) > 3:
        questions.append(f"{int(result['shading'][top] * 100)} % of the triangles are in {top} pieces: is every "
                         "component really the same kind of thing?")
    for b in briefs:
        hits = {n: o for n, o in per.items() if _named(n, b.part)}
        if not hits:
            questions.append(f"{b.part}: no object matches this brief")
        for n, o in hits.items():
            if b.one and o["pieces"] > 1:
                questions.append(f"{n}: briefed as one form, built as {o['pieces']} pieces ({o['pushed']} pushed "
                                 "into each other)")
            if b.treatment and o["soft"] is not None:
                lo, hi = min(EXPECT[k][0] for k in b.treatment), max(EXPECT[k][1] for k in b.treatment)
                if not lo <= o["soft"] <= hi:
                    questions.append(f"{n}: briefed {' + '.join(b.treatment)} (shaded {lo}-{hi} smooth), built {o['soft']}")
            if o["thick"] is not None and o["thick"] < WEIGHT[b.weight]:
                questions.append(f"{n}: briefed {b.weight} (at least {WEIGHT[b.weight]:.0%} of the longest "
                                 f"dimension), its thinnest piece is {o['thick']:.1%}")
    result["questions"] = questions
    return result


def report(result, name=""):
    """The measurement as a few lines of text."""
    r = result
    own = sum(1 for a, b, _ in r["pushed"] if a == b)
    lines = [f"{name}: {r['tris']} triangles, {len(r['objects'])} objects, {r['pieces']} closed pieces; "
             f"{len(r['pushed'])} pairs pushed into each other ({own} inside one object), {len(r['blobs'])} of them "
             f"smooth into smooth; {len(r['slight'])} slight free-standing pieces, {len(r['floor'])} under the A4 "
             f"floor, {r['plates']} thin plates on a surface; shading hard/mixed/smooth "
             f"{r['shading']['hard']}/{r['shading']['mixed']}/{r['shading']['smooth']}"]
    lines += ["  ? " + q for q in r["questions"]]
    return "\n".join(lines)


def measure_file(path, briefs=()):
    """Measure an exported file (.glb, .fbx, .obj): imported, measured, removed again."""
    import os
    import sys
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    import measure_models
    objects = measure_models.import_file(path)
    try:
        bpy.context.view_layer.update()
        return measure(objects, briefs)
    finally:
        measure_models.clear(objects)
