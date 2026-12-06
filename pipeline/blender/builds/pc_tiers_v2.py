"""JamNova PC tiers, second build: the nine progression towers remade in the approved style.

    pc-tier-01-v2 .. 03-v2   low-end: beige, grey, white office boxes; plain fronts, slot vents
    pc-tier-04-v2 .. 06-v2   mid-range: black cases, blue or red light, mesh and angles, the first lit fans
    pc-tier-07-v2 .. 09-v2   high-end: glass, parts on show, lit memory, cards and cooling

Run in the live Blender (started with `bin/jamnova blender`):

    import sys, importlib
    sys.path.insert(0, "<JamNova>/pipeline/blender/builds")
    import pc_tiers_v2; importlib.reload(pc_tiers_v2)
    pc_tiers_v2.build("pc-tier-01-v2")     # one tower, in its own collection, placed in the row
    pc_tiers_v2.build_all()

Why it exists (ART_STYLE C29, C34): the first nine (`pc_tiers.py`, kept as built) were judged
technically sound but "slightly too bubbly, rounded and toy-like", and are to be "updated to the
new style", "considering extremely closely the PC that I called perfect": the approved benchmark
`gaming-pc-hs-v3` (`gaming_pc_hs_v3.py`, not edited by this file; `art/references/BENCHMARK.md`).

What is taken from the benchmark, for every tower (approach: dark hard-surface, finished part by
part; the office boxes are the same grammar in light colours):

- structure is angular: one sharp planar chassis per tower, a narrow folded chamfer down its
  corners, a darker lid over a shadow gap with one wider flat chamfer; no bulge, taper or
  rounded plan corner anywhere;
- function is round: fans, buttons, screws, pump, tubes and fittings, with the benchmark's own
  side counts; the fan is the benchmark's fan (`gaming_pc_hs_v3.fan_parts`), unchanged;
- parts sit in the form: every plate in a pocket with a seam, every vent sunk into a one-piece
  plate, windows with a slim trim, light as thin lines in grooves;
- a stance: skids, feet or a plinth, and a line of shadow or light under the body;
- a back laid out as the hardware is;
- colour as value steps: narrow stretches of a swatch per part, one fall of light per tower.

What carries the progression (C28, kept): colour (beige, grey, white; black with blue, red, blue;
white glass, black with violet light, gunmetal with gold and the whole spectrum), light (a power
LED; thin lines; the first lit fans; one cool band; a warm band; everything), openings (slots;
mesh; an open fan front; glass), and one silhouette idea each.

Every tower is authored at the benchmark's size and built at its SCALE, front towards +X and the
show side towards -Y. The towers wear the first build's atlas (`assets/textures/pc-tiers/`),
which this file only reads.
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
from desk_set_common import (ALU, BOARD, CAPS, COMPONENT, COOLANT, CYAN, DARK, FRAMES, RUBBER, SHELL, STEEL,  # noqa: E402
                             Asset, Frame, Piece, UP, along, at, cell_uv, chamfer, cut, cutrect, fillet, inset, kit,
                             lathe, ngon, pipe, placement, prism, rect, ring)
import gaming_pc_hs_v3 as bench  # noqa: E402  (read only: the approved benchmark's fan, plates and mappings)

SCALE = bench.SCALE                             # 2/3, as the benchmark
EDGE = bench.EDGE                               # the chamfer down every vertical corner of a chassis
WALL = bench.WALL
SCR_W, SCR_H = common.PC_SCR_W, common.PC_SCR_H

FA = Frame((0, 0, 0), (0, -1, 0))               # the show side:  p(x, z, depth towards -Y)
FF = Frame((0, 0, 0), (0, 1, 0))                # the far side:   p(-x, z, depth towards +Y)
FX = Frame((0, 0, 0), (1, 0, 0))                # the front:      p(y, z, depth towards +X)
FK = Frame((0, 0, 0), (-1, 0, 0))               # the back:       p(-y, z, depth towards -X)

# --------------------------------------------------------------------------- colour: the tiers' atlas (read, never painted)
ATLAS = os.path.join(common.ROOT, "assets", "textures", "pc-tiers", "pc-tiers-atlas.png")
GREEN, GOLD = (0, 2), (4, 2)
BEIGE, BEIGE_DARK, OLDGREY, OLDGREY_DARK, OFFWHITE, BLACK, RED, BLUE = [(c, 1) for c in range(8)]


def skin():
    """The tiers' one material, as it is in the file; otherwise made from the atlas on disk."""
    mat = bpy.data.materials.get("JamNova_PCTiers")
    if mat is None:
        mat = kit.atlas_material("JamNova_PCTiers", bpy.data.images.load(ATLAS, check_existing=True))
    return mat


class Lights:
    """A tower's band of the spectrum: the benchmark's light scheme, squeezed into lo..hi."""

    def __init__(self, lo, hi):
        self.lo, self.hi = lo, hi

    def s(self, v):
        return self.lo + (self.hi - self.lo) * v

    def bar(self, axis, a, b, s0, s1, facing):
        return along(axis, a, b, self.s(s0), self.s(s1), facing=facing)

    def turn(self, fr, cx, cy, s0, s1, phase=0.0):
        return bench.sweep(fr, cx, cy, self.s(s0), self.s(s1), phase=phase)


# --------------------------------------------------------------------------- shapes
def louvres(cx, z0, n, length, lean=0.10, pitch=0.20, h=0.09):
    """The benchmark's slanted louvres: n slots climbing and leaning."""
    return [bench.slanted(cx - lean * (n - 1) / 2 + lean * k, z0 + pitch * k, length, h) for k in range(n)]


def mirror(poly):
    """The outline mirrored in x, still counter-clockwise."""
    return [(-x, y) for x, y in reversed(poly)]


def slash(xa, za, xb, zb, w):
    """A leaning bar from (xa, za) to (xb, zb), w wide."""
    return [(xa, za), (xa + w, za), (xb + w, zb), (xb, zb)]


def vertical(e):
    a, b = (v.co for v in e.verts)
    return abs(a.x - b.x) < 1e-4 and abs(a.y - b.y) < 1e-4


def sunk_into(bm, fr, d1, slots, paint, lip=0.012, depth=0.04, dark=DARK):
    """Pockets and slots sunk into the face (at depth d1 of fr) of a solid that is already shaped:
    one piece, the rims of the openings chamfered, their floors and walls painted dark."""
    bm = cut(bm, bench.pieces(*[prism(fr, s, d1 - depth, d1 + 0.1) for s in slots]))
    boxes = [(min(p[0] for p in s) - 1e-3, max(p[0] for p in s) + 1e-3, min(p[1] for p in s) - 1e-3, max(p[1] for p in s) + 1e-3)
             for s in slots]

    def where(v):
        rel = v - fr.o
        return rel.dot(fr.r), rel.dot(fr.u), rel.dot(fr.n)

    def inside(x, y):
        return any(x0 <= x <= x1 and y0 <= y <= y1 for x0, x1, y0, y1 in boxes)

    def rim(e):
        for v in e.verts:
            x, y, d = where(v.co)
            if abs(d - d1) > 1e-4 or not inside(x, y):
                return False
        return True

    chamfer(bm, width=lip, where=rim)

    def uv(co, n, c):
        x, y, d = where(c)
        if d < d1 - lip * 0.75 - 1e-4 and inside(x, y):
            return cell_uv(dark, 0.5 if n.normalized().dot(fr.n) > 0.9 else 0.2)
        return paint(co, n, c)
    return Piece.of(bm, uv)


# --------------------------------------------------------------------------- the chassis every tower shares
class Tower:
    """The benchmark's chassis as a kit: a sharp shell extruded from a plan outline, a darker lid over
    a shadow gap, pockets for seated plates, windows with a slim trim, the benchmark's fan."""

    def __init__(self, slug, prefix, hx, hy, top, shell, cap, *, foot=None, hollow=True, lid=0.20, lid_edge=0.07, lid_front=0.0,
                 base=(0.17, 0.25), body=0.30, shell_v=(0.64, 0.96), cap_v=(0.48, 0.80), trim=(STEEL, 0.45, 0.78),
                 panel=(FRAMES, 0.27, 0.48), plate=(STEEL, 0.32, 0.62), dark=DARK):
        self.a = Asset(slug, prefix)
        self.add, self.slug, self.prefix = self.a.add, slug, prefix
        self.hx, self.hy, self.top, self.ztop = hx, hy, top, top
        self.foot = foot or [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]            # counter-clockwise
        self.inner = inset(self.foot, WALL)
        self.cx = sum(p[0] for p in self.foot) / len(self.foot)
        self.cy = sum(p[1] for p in self.foot) / len(self.foot)
        self.hollow, self.lid, self.lid_edge, self.lid_front, self.dark = hollow, lid, lid_edge, lid_front, dark
        self.zb0, self.zb1 = base
        self.zbody, self.zfloor = body, body + 0.07
        self.zroof = top - lid
        self.zgap = self.zroof - 0.04 if lid else top
        self.zp = (self.zbody + self.zgap) / 2                                      # centre line of the shell's faces
        self.holes, self.roof_holes, self.roof_rims, self.rotors, self._fan = [], [], [], [], None
        self.P_SHELL, self.P_CAP = self.tone(shell, *shell_v), self.tone(cap, *cap_v)
        self.P_TRIM, self.P_PANEL, self.P_PLATE = self.tone(*trim), self.tone(*panel), self.tone(*plate)
        self.P_BASE = kit.flat(cap, 0.36, 0.10)                                     # the base plate: a step darker than the lid
        self.faces = []
        for i, (x0, y0) in enumerate(self.foot):
            x1, y1 = self.foot[(i + 1) % len(self.foot)]
            n = Vector((y1 - y0, x0 - x1, 0)).normalized()                          # outward, for a counter-clockwise outline
            self.faces.append((n, n.dot(Vector((x0, y0, 0)))))

    # ---- colour
    def tone(self, cell, lo, hi, top=0.10):
        """Mapped by height over the whole tower, so separate pieces share one fall of light."""
        return kit.tone(cell, 0.0, self.top, lo, hi, top)

    def shell_uv(self, co, n, c):
        """The shell's colour outside; dark where a face looks into the cavity or is the floor of a pocket."""
        n = n.normalized()
        if abs(n.z) < 0.5:
            if n.x * (c.x - self.cx) + n.y * (c.y - self.cy) < 0:
                return cell_uv(self.dark, 0.3 + 0.4 * co.z / self.top)
            for axis, d in self.faces:
                if n.dot(axis) > 0.97 and c.dot(axis) < d - 0.02:
                    return cell_uv(self.dark, 0.5)
        elif n.z > 0.9 and self.zbody + 0.1 < c.z < self.zgap - 0.02:
            return cell_uv(self.dark, 0.5)
        return self.P_SHELL(co, n, c)

    def roof_uv(self, co, n, c):
        """The lid's colour; dark on the floors of the pockets cut into it."""
        if n.normalized().z > 0.9 and self.zroof + 0.02 < c.z < self.ztop - 0.02:
            return cell_uv(self.dark, 0.5)
        return self.P_CAP(co, n, c)

    def upright(self, e):
        """Edge test: a vertical corner of the chassis outline."""
        a, b = (v.co for v in e.verts)
        return vertical(e) and any(abs(a.x - x) < 1e-4 and abs(a.y - y) < 1e-4 for x, y in self.foot)

    # ---- stance
    def skids(self, spans, cell=STEEL):
        """A steel skid across the tower at each (x, y0, y1), on two rubber pads a little wider than itself."""
        zt = self.zb0 + 0.01
        paint = kit.tone(cell, 0.04, zt, 0.30, 0.70)
        for x, y0, y1 in spans:
            self.add("Metal_Dark", paint, chamfer(prism(FX, [(y0 + 0.14, 0.04), (y1 - 0.14, 0.04), (y1, zt), (y0, zt)], x - 0.13, x + 0.13), width=0.02))
            self.add("Rubber", RUBBER, *[chamfer(prism(UP, rect(x, y, 0.32, 0.30), 0.0, 0.05), width=0.015, where=at(UP, 0.05))
                                         for y in (y0 + 0.36, y1 - 0.36)])

    def base_plate(self, paint=None, group="Case_Frame"):
        base = chamfer(prism(UP, self.foot, self.zb0, self.zb1), width=EDGE, where=self.upright)
        self.add(group, paint or self.P_BASE, chamfer(base, width=0.03, where=at(UP, self.zb0)))

    def base_line(self, light=None):
        """The band between base and body: a line of light, or a line of shadow."""
        band = ring(UP, inset(self.foot, 0.05), inset(self.foot, 0.18), self.zb1 - 0.01, self.zbody + 0.01)
        self.add("Glow_Base" if light else "Case_Dark", light or self.dark, band)

    # ---- parts that sit in the shell
    def seat(self, group, fr, face, outline, paint, slots=None, holes=None, depth=0.05, proud=0.015, width=0.012, sdepth=0.035):
        """A plate in a pocket with a seam all round (the benchmark's plates). With slots it is one
        piece with the slots sunk into it. `holes` is the cut list of the solid it sits in."""
        (self.holes if holes is None else holes).append(prism(fr, inset(outline, -0.02), face - depth, face + 0.3))
        d0, d1 = face - depth - 0.01, face + proud
        if slots:
            self.add(group, None, bench.sunk(fr, outline, d0, d1, slots, width, paint, depth=sdepth))
        else:
            self.add(group, paint, bench.plate(fr, outline, d0, d1, width))

    def panel(self, fr, cx, width, slots, paint=None, line=None, screws=True, group="Case_Panels"):
        """One removable side panel in its pocket, a step away from the shell in value: slots sunk
        into it, an optional line of light in a groove near its foot, two thumbscrews at the rear."""
        hy, h = self.hy, self.zgap - self.zbody - 0.31
        lz = self.zbody + 0.42
        self.holes.append(prism(fr, cutrect(cx, self.zp, width, h, 0.12), hy - 0.05, hy + 0.3))
        slots = list(slots) + ([rect(cx, lz, width - 1.0, 0.10)] if line else [])
        outline = cutrect(cx, self.zp, width - 0.05, h - 0.05, 0.10)
        if slots:
            self.add(group, None, bench.sunk(fr, outline, hy - 0.06, hy + 0.015, slots, 0.018, paint or self.P_PANEL))
        else:
            self.add(group, paint or self.P_PANEL, bench.plate(fr, outline, hy - 0.06, hy + 0.015, 0.018))
        if line:
            self.add("Glow_Accents", line, prism(fr, rect(cx, lz, width - 1.04, 0.05), hy - 0.025, hy + 0.004))
        if screws:
            sx = cx + (width / 2 - 0.15) * (1 if fr is FF else -1)                  # towards the back
            self.add("Metal_Light", ALU, *[lathe(fr, sx, z, [(0.075, hy), (0.075, hy + 0.045), (0.055, hy + 0.05), (0.055, hy + 0.09)], sides=12)
                                           for z in (self.zp - 0.70, self.zp + 0.80)])

    def window(self, fr, face, cx, cz, w, h, c=0.10, glow=None, glass=True, group="Trim", trim=None):
        """An opening with a slim trim seated in it, glass behind the trim, a line of light behind that."""
        self.holes.append(prism(fr, cutrect(cx, cz, w, h, c), face - 0.4, face + 0.3))
        frame = ring(fr, cutrect(cx, cz, w + 0.09, h + 0.09, c + 0.026), cutrect(cx, cz, w - 0.05, h - 0.05, c - 0.015), face - 0.035, face + 0.03)
        self.add(group, trim or self.P_TRIM, chamfer(frame, width=0.02, where=at(fr, face + 0.03)))
        if glass:
            self.add("Glass", None, prism(fr, rect(cx, cz, w + 0.06, h + 0.06), face - 0.08, face - 0.05))
            self.a.materials["Glass"] = kit.flat_material(f"JamNova_{self.prefix}_Glass", "#0B1018", 0.3)
        if glow:
            self.add("Glow_Accents", glow, ring(fr, cutrect(cx, cz, w + 0.04, h + 0.04, c + 0.01), cutrect(cx, cz, w - 0.12, h - 0.12, c - 0.035),
                                               face - 0.14, face - 0.095))

    def groove(self, fr, face, outline, strip, light, holes=None):
        """A line of light lying in a groove cut for it."""
        (self.holes if holes is None else holes).append(prism(fr, outline, face - 0.035, face + 0.3))
        self.add("Glow_Accents", light, prism(fr, strip, face - 0.025, face + 0.004))

    def fans(self, spots, light):
        """The benchmark's fan at each (position, normal, scale); `light(i)` paints the ring of fan i."""
        if self._fan is None:
            self._fan = bench.fan_parts()
        frame, ring_, _ = self._fan
        for spot in spots:
            m = placement(*spot)
            self.add("Fan_Frames", None, *[p.placed(m) for p in frame])
            self.add("Glow_Fan_Rings", None, ring_.painted(light(len(self.rotors))).placed(m))
            self.rotors.append(m)

    # ---- on the lid
    def controls(self, x, y, glow=CYAN):
        """The benchmark's control plate in its pocket: two ports and a round lit button under an aluminium cap."""
        zt = self.ztop
        self.seat("Metal_Dark", UP, zt, rect(x, y, 0.20, 0.82), kit.flat(STEEL, 0.62), slots=[rect(x, y - 0.28, 0.10, 0.18), rect(x, y - 0.04, 0.10, 0.18)],
                  holes=self.roof_holes, depth=0.04, proud=0.012, sdepth=0.03)
        self.add("Glow_Button", glow, lathe(UP, x, y + 0.26, [(0.105, zt), (0.105, zt + 0.032)], sides=16))
        self.add("Metal_Light", ALU, lathe(UP, x, y + 0.26, [(0.075, zt), (0.075, zt + 0.05), (0.06, zt + 0.066), (0.0, zt + 0.066)], sides=16))

    def roof_vent(self, cx, cy, w, h, n, paint=None):
        """A vent plate seated in the lid: n slots sunk into one piece."""
        step = (w - 0.30) / max(n - 1, 1)
        self.seat("Case_Panels", UP, self.ztop, rect(cx, cy, w, h), paint or self.P_PANEL,
                  slots=[rect(cx + step * (i - (n - 1) / 2), cy, 0.10, h - 0.28) for i in range(n)],
                  holes=self.roof_holes, depth=0.04, proud=0.012, sdepth=0.03)

    def tray(self, xs, light, y=0.0):
        """The benchmark's fan tray: a well through the lid, its rim catching a line of light, fans on a dark floor."""
        x0, x1 = min(xs) - 0.39, max(xs) + 0.39
        cx, w = (x0 + x1) / 2, x1 - x0
        self.roof_holes.append(prism(UP, rect(cx, y, w, 0.78), self.zroof - 0.25, self.ztop + 0.25))
        self.roof_rims.append(lambda e: all(abs(v.co.z - self.ztop) < 1e-4 and abs(v.co.x - cx) < w / 2 + 0.01 and abs(v.co.y - y) < 0.40
                                            for v in e.verts))
        self.add("Case_Dark", self.dark, prism(UP, rect(cx, y, w + 0.10, 0.88), self.zroof - 0.03, self.zroof + 0.05))
        self.fans([((x, y, self.zroof + 0.05), (0, 0, 1), 1.0) for x in xs], light)
        return cx, w

    def handles(self, rails, bar=ALU, group="Metal_Light"):
        """The benchmark's carry rails: one flat bar each, bent as a bolted handle is, each tab on a
        steel mount seated in a pocket in the lid and held by a hex bolt."""
        z0 = self.ztop
        mounts = [(x, y) for x0, x1, y in rails for x in (x0 + 0.09, x1 - 0.09)]
        self.roof_holes += [prism(UP, cutrect(x, y, 0.32, 0.24, 0.05), z0 - 0.04, z0 + 0.25) for x, y in mounts]
        for x0, x1, y in rails:
            zt, h, th, tab = z0 + 0.01, 0.21, 0.07, 0.13
            w = th * math.sqrt(2)
            a0, a1 = x0 + tab, x1 - tab
            outline = [(x0, zt), (a0 + w - th, zt), (a0 + w + h - 2 * th, zt + h - th), (a1 - w - h + 2 * th, zt + h - th), (a1 - w + th, zt), (x1, zt),
                       (x1, zt + th), (a1, zt + th), (a1 - h + th, zt + h), (a0 + h - th, zt + h), (a0, zt + th), (x0, zt + th)]
            self.add(group, bar, chamfer(prism(FA, outline, -y - 0.06, -y + 0.06), width=0.016))
            self.add("Metal_Dark", kit.flat(STEEL, 0.30, 0.25), *[lathe(UP, x, y, [(0.042, zt + th - 0.01), (0.042, zt + th + 0.03)], sides=6)
                                                                  for x in (x0 + 0.06, x1 - 0.06)])
        self.add("Metal_Dark", self.P_PLATE, *[bench.plate(UP, cutrect(x, y, 0.28, 0.20, 0.04), z0 - 0.035, z0 + 0.02, 0.012) for x, y in mounts])

    # ---- shell and lid, cut once
    def close(self):
        solid_ = ring(UP, self.foot, self.inner, self.zbody, self.zgap) if self.hollow else prism(UP, self.foot, self.zbody, self.zgap)
        shell = chamfer(solid_, width=EDGE, where=self.upright)
        if not self.lid:
            chamfer(shell, width=EDGE, where=at(UP, self.zgap))
        if self.holes:
            shell = cut(shell, bench.pieces(*self.holes))                           # one pass; no cutter touches another
        self.add("Case_Shell", self.shell_uv, shell)
        if self.hollow:
            self.add("Case_Dark", self.dark, prism(UP, self.inner, self.zbody + 0.01, self.zfloor))
        if self.lid:
            self.add("Case_Dark", self.dark, ring(UP, inset(self.foot, 0.035), inset(self.foot, 0.17), self.zgap - 0.02, self.zroof + 0.01))
            hx, hy, f = self.hx, self.hy, self.lid_front
            if f:                                                                   # a lid whose front edge is one wide designed slope
                roof = prism(FA, [(-hx, self.zroof), (hx, self.zroof), (hx, self.ztop - f), (hx - f, self.ztop), (-hx, self.ztop)], -hy, hy)
            else:
                roof = prism(UP, self.foot, self.zroof, self.ztop)
            chamfer(roof, width=EDGE, where=self.upright)
            chamfer(roof, width=self.lid_edge, where=lambda e: all(abs(v.co.z - self.ztop) < 1e-4 for v in e.verts)
                    and not (f and all(v.co.x > hx - f - 0.01 for v in e.verts)))
            if self.roof_holes:
                roof = cut(roof, bench.pieces(*self.roof_holes))
            for where in self.roof_rims:
                chamfer(roof, width=0.02, where=where)
            self.add("Case_Frame", self.roof_uv, roof)
        if self.rotors:
            self.a.instances["Fan_Rotor"] = ([self._fan[2]], self.rotors)
        return self.a


# --------------------------------------------------------------------------- backs
def back_office(t):
    """The back of an office tower, laid out as the hardware is: the supply at the top (a slot grille
    and its socket, a screw in each corner), below it the board's IO shield and the card slots with
    their column of screws. Each is a galvanised plate seated in the cover."""
    f, zs = t.hx, t.zgap - 0.46
    paint = kit.tone(STEEL, 0.0, t.top, 0.40, 0.72)
    t.seat("Metal", FK, f, rect(0, zs, 1.20, 0.56), paint,
           slots=[rect(-0.20, zs + dz, 0.56, 0.08) for dz in (-0.15, 0.0, 0.15)] + [cutrect(0.36, zs, 0.17, 0.22, 0.04)])
    zm = zs - 0.82
    t.seat("Metal", FK, f, rect(-0.36, zm, 0.30, 0.84), paint,
           slots=[rect(-0.36, zm + 0.28, 0.17, 0.09), rect(-0.36, zm + 0.13, 0.17, 0.09), rect(-0.36, zm - 0.03, 0.14, 0.11),
                  ngon(-0.36, zm - 0.19, 0.045, 10), ngon(-0.36, zm - 0.31, 0.045, 10)])
    t.seat("Metal", FK, f, rect(0.22, zm, 0.62, 0.84), paint, slots=[rect(0.17, zm + dz, 0.42, 0.09) for dz in (-0.27, -0.09, 0.09, 0.27)])
    t.add("Screws", kit.flat(ALU, 0.6, 0.2), *[lathe(FK, 0.47, zm + dz, [(0.04, f), (0.04, f + 0.048)], sides=6) for dz in (-0.27, -0.09, 0.09, 0.27)],
          *[lathe(FK, x, zs + dz, [(0.035, f), (0.035, f + 0.045)], sides=6) for x in (-0.53, 0.53) for dz in (-0.21, 0.21)])


def back_gaming(t, z_ex, fan=None, brackets=1):
    """The benchmark's back: three zones on the centre line, every plate in a pocket. An exhaust (a lit
    fan behind a trim ring and a guard, or a grille) between the board's IO shield and a vent; the
    graphics card's bracket level with the card, screwed at the end away from the board; the supply
    with its grille, socket, switch and a screw in each corner."""
    f, add, P = t.hx, t.add, t.P_PLATE
    if fan:
        t.holes.append(prism(FK, ngon(0, z_ex, 0.30, 24), f - 0.3, f + 0.3))
        add("Trim", t.P_TRIM, chamfer(ring(FK, ngon(0, z_ex, 0.36, 24), ngon(0, z_ex, 0.27, 24), f - 0.035, f + 0.03), width=0.02, where=at(FK, f + 0.03)))
        add("Metal_Dark", P, *[prism(FK, bench.spoke(0, z_ex, math.radians(a), 0.06, 0.31, 0.055), f - 0.05, f - 0.01) for a in (45, 135, 225, 315)],
            ring(FK, ngon(0, z_ex, 0.205, 24), ngon(0, z_ex, 0.155, 24), f - 0.05, f + 0.012),
            lathe(FK, 0, z_ex, [(0.085, f - 0.06), (0.085, f + 0.015), (0.06, f + 0.035), (0.0, f + 0.035)], sides=16))
        t.fans([((-(f - 0.25), 0.0, z_ex), (-1, 0, 0), 0.8)], fan)
        add("Metal_Light", ALU, *[lathe(FK, x, z_ex + dz, [(0.04, f - 0.01), (0.04, f + 0.033)], sides=6) for x in (-0.33, 0.33) for dz in (-0.33, 0.33)])
    else:
        hexes = [ngon(0.165 * (i - 1) + (0.0825 if j % 2 else 0.0) - 0.04, z_ex + 0.155 * (j - 1), 0.065, 6) for j in range(3) for i in range(3 - j % 2)]
        t.seat("Metal_Dark", FK, f, cutrect(0, z_ex, 0.62, 0.66, 0.06), P, slots=hexes)
    io = [rect(-0.66, z_ex + 0.23, 0.17, 0.09), rect(-0.66, z_ex + 0.10, 0.17, 0.09), rect(-0.66, z_ex - 0.05, 0.14, 0.11),
          ngon(-0.725, z_ex - 0.21, 0.042, 10), ngon(-0.595, z_ex - 0.21, 0.042, 10)]
    t.seat("Metal_Dark", FK, f, rect(-0.66, z_ex, 0.30, 0.66), P, slots=io)
    t.seat("Metal_Dark", FK, f, rect(0.66, z_ex, 0.30, 0.66), P, slots=[bench.slanted(0.66, z_ex + dz, 0.09, 0.08) for dz in (-0.21, -0.07, 0.07, 0.21)])
    for k in range(brackets):
        zc = z_ex - 0.79 - 0.80 * k
        card = [rect(-0.09, zc + 0.27, 1.00, 0.09), rect(-0.09, zc - 0.27, 1.00, 0.09)]
        card += [rect(x, zc + 0.09, 0.24, 0.09) for x in (-0.45, -0.13, 0.19)] + [bench.slanted(x, zc - 0.09, 0.08, 0.08) for x in (-0.49, -0.28, -0.07, 0.14, 0.35)]
        t.seat("Metal_Dark", FK, f, rect(0, zc, 1.30, 0.70), P, slots=card)
        add("Metal_Light", ALU, *[lathe(FK, 0.54, zc + dz, [(0.04, f), (0.04, f + 0.048)], sides=6) for dz in (-0.27, -0.09, 0.09, 0.27)])
    zs = 0.62 if brackets > 1 else z_ex - 1.44
    grille = [ngon(x, zs + 0.08, 0.065, 6) for x in (-0.45, -0.285, -0.12, 0.045)] + [ngon(x, zs - 0.075, 0.065, 6) for x in (-0.3675, -0.2025, -0.0375)]
    t.seat("Metal_Dark", FK, f, rect(0, zs, 1.30, 0.40), P, slots=grille + [cutrect(0.27, zs, 0.17, 0.22, 0.04)])
    add("Metal_Light", ALU, *[lathe(FK, x, zs + dz, [(0.035, f), (0.035, f + 0.045)], sides=6) for x in (-0.585, 0.585) for dz in (-0.135, 0.135)],
        bench.plate(FK, rect(0.45, zs, 0.09, 0.16), f, f + 0.045, 0.015))


# --------------------------------------------------------------------------- what the glass shows (the benchmark's interior)
def interior(t, L, gpus=1, gpu_fans=2, cooler="pump", corner=False, cover=CAPS, radiator=None):
    """The benchmark's parts, laid out for the side window: the supply cover along the floor, the
    board, one or two graphics cards with their fans in wells, memory in a socket, heatsinks, and
    either the pump with its two tubes rising to a radiator or an air cooler with a lit fan.
    Everything above the first card rides up with the lid, so a taller tower holds more."""
    add = t.add
    up = t.zroof - 2.75                                                             # how much taller than the benchmark
    floor = [(-1.34, -0.80), (0.66, -0.80), (1.10, -0.36), (1.10, 0.80), (-1.34, 0.80)] if corner else [(-1.34, -0.80), (0.84, -0.80), (0.84, 0.80), (-1.34, 0.80)]
    P_COVER = kit.tone(cover, 0.36, 0.86, 0.30, 0.62)
    add("Supply_Cover", P_COVER, chamfer(prism(UP, floor, t.zfloor - 0.01, 0.86), width=0.04, where=at(UP, 0.86)))
    add("Supply_Cover", None, bench.sunk(FA, rect(-0.34, 0.60, 1.94, 0.40), 0.79, 0.85,
                                         [bench.slanted(-0.98 + 0.26 * k, 0.60, 0.10, 0.12) for k in range(3)] + [rect(0.12, 0.60, 0.84, 0.10)],
                                         0.015, P_COVER, depth=0.028))
    add("Glow_Accents", L.bar((1, 0, 0), -0.28, 0.52, 0.5, 0.9, (0, -1, 0)), prism(FA, rect(0.12, 0.60, 0.80, 0.05), 0.81, 0.845))
    add("Motherboard", t.tone(BOARD, 0.10, 0.42), bench.plate(FA, rect(-0.10, 1.70 + up / 2, 2.30, 1.72 + up), -0.84, -0.78, 0.02))

    # ---- graphics cards: a steel plate, a cover with cut corners and wells, bridges between the fans,
    #      a top bar carrying a line of light, two cables from its end to the board
    xs, well = ((-0.73, 0.01), 0.26) if gpu_fans == 2 else ((-0.86, -0.36, 0.14), 0.215)
    for g in range(gpus):
        gz = 1.22 + 0.78 * g

        def gpu_uv(co, n, c, gz=gz):
            if -c.y < 0.325 and min(math.hypot(c.x - x, c.z - gz) for x in xs) < well + 0.005:
                return cell_uv(DARK, 0.5 if n.normalized().y < -0.9 else 0.25)
            return kit.tone(SHELL, gz - 0.31, gz + 0.31, 0.42, 0.74)(co, n, c)

        add("Metal_Dark", t.P_PLATE, bench.plate(FA, rect(-0.46, gz, 1.84, 0.70), -0.16, -0.10, 0.02))
        shroud = prism(FA, [(-1.14, gz - 0.31), (0.20, gz - 0.31), (0.42, gz - 0.09), (0.42, gz + 0.31), (-0.98, gz + 0.31), (-1.14, gz + 0.15)], -0.12, 0.34)
        shroud = cut(shroud, bench.pieces(*[prism(FA, ngon(x, gz, well, 16), 0.20, 0.6) for x in xs]))
        add("Components_Dark", gpu_uv, chamfer(shroud, width=0.03, where=at(FA, 0.34)))
        add("Components_Dark", COMPONENT, prism(FA, rect(-0.36, gz - 0.22, 1.20, 0.10), -0.78, -0.11),
            bench.plate(FA, rect(-0.36, gz + 0.37, 1.56, 0.12), -0.12, 0.30, 0.025), prism(FA, rect(0.46, gz + 0.21, 0.10, 0.18), -0.10, 0.10))
        add("Metal_Light", ALU, *[bench.plate(FA, rect((a + b) / 2, gz, 0.10 if gpu_fans == 2 else 0.06, 0.44), 0.30, 0.365, 0.02) for a, b in zip(xs, xs[1:])])
        add("Glow_Accents", L.bar((1, 0, 0), -1.06, 0.34, 0.5, 0.9, (0, -1, 0)), bench.plate(FA, rect(-0.36, gz + 0.37, 1.40, 0.06), 0.29, 0.335, 0.015))
        for z, x in ((gz + 0.25, 0.78), (gz + 0.17, 0.69)):
            cable = pipe(fillet([(0.50, 0.0, z), (x, 0.0, z), (x, 0.79, z)], 0.12, 5), 0.034, sides=10)
            add("Cables", kit.flat(FRAMES, 0.55, 0.15), common.soft(cable))
        t.rotors += [placement(FA.p(x, gz, 0.20), (0, -1, 0), 0.95 * well / 0.26) for x in xs]

    PX, PZ, TY = -0.93, 1.99 + up, 0.30
    if cooler == "pump":
        # ---- pump: a bracket with four screws, a turned head with a lit ring and an aluminium cap, a manifold
        add("Metal_Dark", STEEL, bench.plate(FA, cutrect(PX, PZ, 0.56, 0.56, 0.10), -0.78, -0.66, 0.025),
            chamfer(prism(FA, rect(PX + 0.29, PZ, 0.14, 0.40), -0.70, -0.20), width=0.03))
        add("Metal_Light", ALU, *[lathe(FA, PX + dx, PZ + dz, [(0.04, -0.67), (0.04, -0.615)], sides=6) for dx in (-0.2, 0.2) for dz in (-0.2, 0.2)])
        add("Components_Dark", COMPONENT, lathe(FA, PX, PZ, [(0.215, -0.67), (0.215, -0.50), (0.19, -0.47), (0.0, -0.47)], sides=16))
        add("Glow_Accents", L.turn(FA, PX, PZ, 0.45, 0.9), lathe(FA, PX, PZ, [(0.165, -0.48), (0.165, -0.44)], sides=16))
        add("Metal_Light", ALU, lathe(FA, PX, PZ, [(0.115, -0.45), (0.115, -0.41), (0.095, -0.39), (0.0, -0.39)], sides=16))
        # ---- radiator under the roof fans; two tubes: straight out of the manifold through a fitting,
        #      one clean bend about a shared centre, straight up into the radiator
        rx, rw = radiator
        zr = t.zroof
        add("Components_Dark", kit.flat(RUBBER, 0.6, 0.2), chamfer(prism(UP, rect(rx, 0.0, rw, 0.80), zr - 0.29, zr - 0.05), width=0.03, where=at(UP, zr - 0.29)))
        MX = PX + 0.36
        for z0, xv, bend in ((PZ + 0.10, -0.37, 0.10), (PZ - 0.10, -0.17, 0.30)):
            tube = pipe(fillet([(MX - 0.02, TY, z0), (xv, TY, z0), (xv, TY, zr - 0.27)], bend, 6), 0.06, sides=12)
            add("Tubes", COOLANT, common.soft(tube))
            add("Metal_Light", ALU, lathe(FX, TY, z0, [(0.105, MX - 0.01), (0.105, MX + 0.05), (0.086, MX + 0.07), (0.086, MX + 0.10)], sides=12),
                lathe(UP, xv, TY, [(0.086, zr - 0.40), (0.086, zr - 0.37), (0.105, zr - 0.35), (0.105, zr - 0.28)], sides=12))
        add("Metal_Dark", STEEL, prism(FA, rect(PX, 2.33 + up, 0.60, 0.16), -0.78, -0.64),
            *[bench.plate(FA, rect(PX - 0.24 + 0.16 * k, 2.33 + up, 0.09, 0.16), -0.65, -0.50, 0.02) for k in range(4)])
    else:
        # ---- air cooler: a base on the board, a stack of fins on a core, the benchmark's fan facing the glass
        add("Metal_Dark", STEEL, bench.plate(FA, cutrect(PX, PZ, 0.56, 0.56, 0.10), -0.78, -0.70, 0.025), prism(FA, rect(PX, PZ, 0.30, 0.30), -0.71, -0.42))
        add("Metal_Dark", kit.tone(STEEL, PZ - 0.3, PZ + 0.3, 0.45, 0.80),
            *[bench.plate(FA, cutrect(PX, PZ, 0.60, 0.60, 0.08), d, d + 0.045, 0.012) for d in (-0.67, -0.59, -0.51, -0.43)])
        t.fans([(tuple(FA.p(PX, PZ, -0.375)), (0, -1, 0), 0.72)], lambda i: L.turn(UP, 0, 0, 0.0, 0.5, 0.3))

    # ---- memory: a socket block, four sticks with a chamfered spreader, a light bar on each; a second heatsink over them
    add("Rubber", RUBBER, prism(FA, rect(0.18, 1.94 + up, 0.64, 0.62), -0.79, -0.74))
    for i, x in enumerate((-0.03, 0.11, 0.25, 0.39)):
        add("Components_Dark", COMPONENT, bench.plate(FA, rect(x, 1.94 + up, 0.10, 0.54), -0.76, -0.52, 0.02))
        add("Glow_RAM", L.bar((0, 0, 1), 1.71 + up, 2.17 + up, 0.45 + 0.07 * i, 0.72 + 0.07 * i, (0, -1, 0)),
            bench.plate(FA, rect(x, 1.94 + up, 0.06, 0.46), -0.53, -0.465, 0.012))
    add("Metal_Dark", None, bench.sunk(FA, rect(0.18, 2.36 + up, 0.64, 0.15), -0.78, -0.66, [bench.slanted(0.02 + 0.16 * k, 2.36 + up, 0.05, 0.08) for k in range(3)],
                                       0.018, kit.tone(STEEL, 2.28 + up, 2.44 + up, 0.45, 0.8), depth=0.03))


# --------------------------------------------------------------------------- 1: beige office tower
def pc01():
    """Tier 1, low-end. A nineties beige box. Structure: a folded steel cover and a moulded front bezel
    standing off it on a seam. Function: a round power button and its light. Identity: the bezel with
    two drive bays, a floppy drive and a slot vent. Stance: rubber pads under a dark rail."""
    t = Tower("pc-tier-01-v2", "PC01v2", 1.25, 0.75, 2.70, BEIGE_DARK, BEIGE_DARK, hollow=False, lid=0, base=(0.07, 0.15), body=0.19, shell_v=(0.45, 0.85))
    add, hx, hy, top = t.add, t.hx, t.hy, t.top
    add("Rubber", RUBBER, *[chamfer(prism(UP, rect(x, y, 0.30, 0.26), 0.0, 0.08), width=0.015, where=at(UP, 0.0)) for x in (-0.90, 0.90) for y in (-0.48, 0.48)])
    t.base_plate(kit.flat(OLDGREY_DARK, 0.25, 0.10), group="Metal")
    t.base_line()

    # ---- the bezel: a slab a little taller and wider than the cover, a dark seam between the two,
    #      one designed chamfer round its face; bays, drive and vents are sunk into it
    s, z0, z1 = hx + 0.17, 0.11, top + 0.04
    zc, h, w = (z0 + z1) / 2, z1 - z0, 2 * hy + 0.08
    add("Case_Dark", DARK, prism(FX, rect(0, (t.zbody + top) / 2, 2 * hy - 0.08, top - t.zbody - 0.08), hx - 0.01, hx + 0.04))
    pockets = [rect(0, 2.32, 1.14, 0.32), rect(0, 1.94, 1.14, 0.32), rect(-0.15, 1.57, 0.84, 0.30), rect(0.52, 0.44, 0.24, 0.20)]
    vents = [rect(-0.12, 0.44 + 0.16 * k, 0.78, 0.08) for k in range(5)]
    bezel = chamfer(prism(FX, rect(0, zc, w, h), hx + 0.03, s), width=0.045, where=at(FX, s))
    add("Bezel", None, sunk_into(bezel, FX, s, pockets + vents, t.tone(BEIGE, 0.55, 0.92)))
    P_BAY = t.tone(BEIGE_DARK, 0.50, 0.85)
    add("Bezel_Bays", None, bench.sunk(FX, rect(0, 2.32, 1.10, 0.28), s - 0.045, s + 0.012, [rect(0, 2.37, 0.86, 0.08)], 0.012, P_BAY, depth=0.03),
        bench.sunk(FX, rect(-0.15, 1.57, 0.80, 0.26), s - 0.045, s + 0.012, [rect(-0.21, 1.63, 0.56, 0.08)], 0.012, P_BAY, depth=0.03))
    add("Bezel_Bays", P_BAY, bench.plate(FX, rect(0, 1.94, 1.10, 0.28), s - 0.045, s + 0.012, 0.012))
    add("Buttons", kit.flat(OLDGREY, 0.70, 0.10), bench.plate(FX, rect(0.38, 2.255, 0.14, 0.08), s, s + 0.04, 0.012),
        bench.plate(FX, rect(0.13, 1.51, 0.12, 0.07), s, s + 0.04, 0.012),
        lathe(FX, 0.50, 1.57, [(0.10, s - 0.01), (0.10, s + 0.045), (0.075, s + 0.06), (0.0, s + 0.06)], sides=16))
    add("Glow_Power", GREEN, lathe(FX, 0.50, 1.33, [(0.045, s - 0.01), (0.045, s + 0.03)], sides=12))
    add("Metal_Light", ALU, bench.plate(FX, cutrect(0.52, 0.44, 0.20, 0.16, 0.03), s - 0.045, s + 0.012, 0.012))

    # ---- sides: a stamped vent plate low towards the back, two screws on the rear edge
    for fr, sx in ((FA, -1), (FF, 1)):
        cx = 0.52 * sx
        t.seat("Case_Vents", fr, hy, rect(cx, 0.95, 0.84, 0.64), t.tone(BEIGE_DARK, 0.22, 0.50),
               slots=[rect(cx + 0.18 * (i - 1.5), 0.95, 0.08, 0.44) for i in range(4)])
        add("Screws", kit.flat(ALU, 0.6, 0.2), *[lathe(fr, (hx - 0.12) * sx, z, [(0.04, hy - 0.005), (0.04, hy + 0.035)], sides=6) for z in (0.55, 2.35)])
    back_office(t)
    return t.close()


# --------------------------------------------------------------------------- 2: grey office tower
def pc02():
    """Tier 2, low-end. A turn-of-the-century grey tower. Structure: a folded cover; a wedge-fronted
    bezel (its chin and brow cut back as flat planes: the silhouette idea); two flip-out stabiliser
    bars. Function: a large round power button in a well. Identity: the dark inlay down the bezel."""
    t = Tower("pc-tier-02-v2", "PC02v2", 1.20, 0.75, 2.55, OLDGREY_DARK, OLDGREY_DARK, hollow=False, lid=0, base=(0.10, 0.16), body=0.20, shell_v=(0.30, 0.66))
    add, hx, hy, top = t.add, t.hx, t.hy, t.top
    bar = [(-0.98, 0.0), (0.98, 0.0), (0.98, 0.05), (0.90, 0.13), (-0.90, 0.13), (-0.98, 0.05)]
    add("Feet", kit.flat(OLDGREY_DARK, 0.12, 0.25), *[chamfer(prism(FX, bar, x - 0.17, x + 0.17), width=0.015) for x in (-0.78, 0.78)])
    t.base_plate(kit.flat(OLDGREY_DARK, 0.20, 0.10), group="Metal")
    t.base_line()

    # ---- the bezel: one profile across the whole front, its face a flat plane between two slopes
    s = hx + 0.30
    profile = [(hx + 0.03, 0.14), (hx + 0.10, 0.14), (s, 0.34), (s, top - 0.16), (hx + 0.14, top), (hx + 0.03, top)]
    add("Case_Dark", DARK, prism(FX, rect(0, (t.zbody + top) / 2, 2 * hy - 0.08, top - t.zbody - 0.08), hx - 0.01, hx + 0.04))
    bezel = chamfer(prism(FA, profile, -(hy + 0.04), hy + 0.04), width=0.03, where=at(FX, s))
    add("Bezel", None, sunk_into(bezel, FX, s, [inset(cutrect(0, 1.40, 0.74, 1.62, 0.10), -0.02)], t.tone(OLDGREY, 0.55, 0.92)))
    add("Inlay", None, bench.sunk(FX, cutrect(0, 1.40, 0.74, 1.62, 0.10), s - 0.045, s + 0.012,
                                  [rect(0, 1.96, 0.50, 0.08), ngon(0, 1.42, 0.19, 16), rect(-0.12, 0.80, 0.14, 0.08), rect(0.12, 0.80, 0.14, 0.08)],
                                  0.012, t.tone(CAPS, 0.45, 0.80), depth=0.03))
    add("Buttons", ALU, lathe(FX, 0, 1.42, [(0.14, s - 0.03), (0.14, s + 0.02), (0.11, s + 0.04), (0.0, s + 0.04)], sides=16))
    add("Glow_Power", GREEN, lathe(FX, 0, 1.06, [(0.045, s), (0.045, s + 0.04)], sides=12))

    # ---- sides: one removable panel each, a step lighter; three slots on the show side
    paint = t.tone(OLDGREY_DARK, 0.55, 0.88)
    t.panel(FA, 0, 2 * hx - 0.30, [rect(-0.40, 0.84 + 0.16 * k, 0.60, 0.08) for k in range(3)], paint=paint)
    t.panel(FF, 0, 2 * hx - 0.30, [], paint=paint)
    back_office(t)
    return t.close()


# --------------------------------------------------------------------------- 3: white office tower
def pc03():
    """Tier 3, low-end. A newer white office tower: taller and cleaner. Structure: a folded shell on a
    plinth set back, a flat grey lid over a shadow gap (the first lid: the silhouette idea). Function:
    a round power button. Identity: the front panel with its port strip, slim drive and square vents."""
    t = Tower("pc-tier-03-v2", "PC03v2", 1.28, 0.78, 2.95, OFFWHITE, OLDGREY, hollow=False, lid=0.16, lid_edge=0.05, base=(0.0, 0.22), body=0.26,
              shell_v=(0.42, 0.78), cap_v=(0.40, 0.70))
    add, hx, top, zp = t.add, t.hx, t.top, t.zp
    add("Base", kit.flat(FRAMES, 0.15, 0.10), chamfer(prism(UP, inset(t.foot, 0.10), 0.0, 0.23), width=EDGE, where=vertical))
    t.base_line()

    # ---- front: one panel in a pocket, a step lighter; the vents are sunk into it, strip and drive sit in it
    h = t.zgap - t.zbody - 0.24
    t.holes.append(prism(FX, cutrect(0, zp, 1.40, h + 0.04, 0.10), hx - 0.05, hx + 0.3))
    grid = [rect(0.20 + 0.30 * (i - 1), 0.70 + 0.30 * j, 0.18, 0.18) for i in range(3) for j in range(4)]
    add("Case_Panels", None, bench.sunk(FX, cutrect(0, zp, 1.36, h, 0.08), hx - 0.06, hx + 0.015,
                                        grid + [rect(-0.42, 1.50, 0.26, 1.90), rect(0.20, 2.32, 0.84, 0.20)], 0.018, t.tone(OFFWHITE, 0.72, 0.98)))
    P_STRIP = t.tone(OLDGREY_DARK, 0.35, 0.68)
    add("Trim", None, bench.sunk(FX, rect(-0.42, 1.50, 0.22, 1.86), hx - 0.03, hx + 0.03,
                                 [rect(-0.42, 2.24, 0.12, 0.08), rect(-0.42, 2.08, 0.12, 0.08), ngon(-0.42, 1.90, 0.045, 10), ngon(-0.42, 1.76, 0.045, 10)],
                                 0.012, P_STRIP, depth=0.03),
        bench.sunk(FX, rect(0.20, 2.32, 0.80, 0.16), hx - 0.03, hx + 0.03, [rect(0.20, 2.33, 0.62, 0.07)], 0.012, t.tone(OLDGREY, 0.50, 0.80), depth=0.03))
    add("Buttons", ALU, lathe(FX, -0.42, 1.36, [(0.085, hx + 0.02), (0.085, hx + 0.065), (0.065, hx + 0.08), (0.0, hx + 0.08)], sides=16))
    add("Glow_Power", GREEN, lathe(FX, -0.42, 1.14, [(0.045, hx + 0.02), (0.045, hx + 0.06)], sides=12))

    # ---- sides: a removable panel each; a field of square holes on the show side
    paint = t.tone(OFFWHITE, 0.60, 0.92)
    t.panel(FA, 0, 2 * hx - 0.30, [rect(-0.52 + 0.30 * i, 0.82 + 0.30 * j, 0.18, 0.18) for i in range(3) for j in range(3)], paint=paint)
    t.panel(FF, 0, 2 * hx - 0.30, [], paint=paint)
    back_office(t)
    return t.close()


# --------------------------------------------------------------------------- 4: black mesh tower
def pc04():
    """Tier 4, mid-range. The first gaming case. Structure: a tall black shell on skids, a thick lid
    whose front edge is one wide slope (the silhouette idea). Function: the round power button.
    Identity: a honeycomb front panel, louvred sides and thin blue lines of light."""
    t = Tower("pc-tier-04-v2", "PC04v2", 1.35, 0.95, 3.00, BLACK, RUBBER, hollow=False, lid=0.30, lid_front=0.20,
              shell_v=(0.66, 1.0), cap_v=(0.18, 0.50), panel=(FRAMES, 0.12, 0.32))
    add, hx, top, zp = t.add, t.hx, t.top, t.zp
    LIGHT = kit.flat(BLUE, 0.60, 0.20)
    t.skids([(-1.01, -0.87, 0.87), (1.01, -0.87, 0.87)])
    t.base_plate()
    t.base_line()

    # ---- front: a honeycomb panel in its pocket, a line of light in a groove under the mesh
    h = t.zgap - t.zbody - 0.30
    hexes = [ngon(0.26 * i - (0.39 if j % 2 else 0.52), 0.98 + 0.225 * j, 0.105, 6) for j in range(7) for i in range(4 if j % 2 else 5)]
    t.holes.append(prism(FX, cutrect(0, zp, 1.54, h + 0.04, 0.12), hx - 0.05, hx + 0.3))
    add("Case_Panels", None, bench.sunk(FX, cutrect(0, zp, 1.50, h, 0.10), hx - 0.06, hx + 0.015, hexes + [rect(0, 0.66, 1.10, 0.10)], 0.018, t.P_PANEL))
    add("Glow_Accents", LIGHT, prism(FX, rect(0, 0.66, 1.06, 0.05), hx - 0.025, hx + 0.004))

    # ---- sides: the benchmark's louvred panel on the far side; a shorter field and a blue line on the show side
    t.panel(FF, 0, 2 * hx - 0.30, louvres(0, 0.98, 7, 1.30, lean=0.09))
    t.panel(FA, 0, 2 * hx - 0.30, louvres(-0.10, 1.40, 4, 1.10, lean=0.09), line=LIGHT)

    # ---- lid: a line of light in a groove along the slope, a vent plate, the controls
    slope = Frame((hx - 0.10, 0, top - 0.10), (1, 0, 1), up=(-1, 0, 1))
    t.groove(slope, 0.0, rect(0, 0, 1.30, 0.10), rect(0, 0, 1.26, 0.05), LIGHT, holes=t.roof_holes)
    t.roof_vent(-0.35, 0.0, 1.30, 1.10, 5)
    t.controls(0.78, 0.30, BLUE)
    back_gaming(t, 2.05)
    return t.close()


# --------------------------------------------------------------------------- 5: red angular tower
def pc05():
    """Tier 5, mid-range. An aggressive black case. Structure: the plan drawn to a prow, two flat
    cheeks meeting a narrow nose (the silhouette idea). Function: the power button. Identity: chevron
    louvres on the cheeks, a red line down the nose, a red slash across the side, a red line at the foot."""
    foot = [(-1.35, -1.0), (0.90, -1.0), (1.50, -0.14), (1.50, 0.14), (0.90, 1.0), (-1.35, 1.0)]
    t = Tower("pc-tier-05-v2", "PC05v2", 1.35, 1.0, 3.10, BLACK, RUBBER, foot=foot, hollow=False, shell_v=(0.66, 1.0), cap_v=(0.18, 0.50), panel=(FRAMES, 0.12, 0.32))
    add, zp = t.add, t.zp
    LIGHT = kit.flat(RED, 0.60, 0.20)
    t.skids([(-1.01, -0.92, 0.92), (0.55, -0.92, 0.92)])
    t.base_plate()
    t.base_line(LIGHT)

    # ---- cheeks: a panel in a pocket on each, its louvres leaning towards the nose
    h = t.zgap - t.zbody - 0.31
    for sgn in (-1, 1):
        cheek = Frame((1.20, sgn * 0.57, 0), (0.86, sgn * 0.60, 0))
        slots = [bench.slanted(0, 0.95 + 0.25 * k, 0.40, 0.09) for k in range(7)]
        t.seat("Case_Panels", cheek, 0.0, cutrect(0, zp, 0.78, h, 0.08), t.P_PANEL, slots=slots if sgn < 0 else [mirror(s) for s in slots], width=0.018)
    t.groove(FX, 1.50, rect(0, zp, 0.10, h), rect(0, zp, 0.06, h - 0.04), LIGHT)

    # ---- sides: the slash on the show side, louvres and a line on the far side
    xa, za, xb, zb = -0.86, 0.85, -0.06, 2.25
    t.panel(FA, -0.225, 1.95, [slash(xa, za, xb, zb, 0.13)])
    add("Glow_Accents", LIGHT, prism(FA, [(xa + 0.047, za + 0.03), (xa + 0.117, za + 0.03), (xb + 0.083, zb - 0.03), (xb + 0.013, zb - 0.03)], t.hy - 0.025, t.hy + 0.004))
    t.panel(FF, 0.225, 1.95, louvres(0.225, 1.05, 7, 1.00, lean=0.08), line=LIGHT)

    t.roof_vent(-0.45, 0.0, 1.20, 1.20, 5)
    t.controls(0.55, 0.30, RED)
    back_gaming(t, 2.21)
    return t.close()


# --------------------------------------------------------------------------- 6: blue cube with handles
def pc06():
    """Tier 6, mid-range. A stocky black cube you could carry to a tournament. Structure: a wide shell
    on four corner blocks; two bolted carry rails (the silhouette idea). Function: the first lit fans,
    two large ones in an open, trimmed front. Identity: the fans, the rails, slotted slate panels."""
    t = Tower("pc-tier-06-v2", "PC06v2", 1.30, 1.15, 2.75, BLACK, RUBBER, shell_v=(0.66, 1.0), cap_v=(0.18, 0.50), panel=(FRAMES, 0.30, 0.55))
    add, hx, zp = t.add, t.hx, t.zp
    LIGHT = kit.flat(BLUE, 0.60, 0.20)
    block = kit.tone(STEEL, 0.04, 0.18, 0.30, 0.70)
    for x in (-0.94, 0.94):
        for y in (-0.80, 0.80):
            add("Metal_Dark", block, chamfer(prism(UP, cutrect(x, y, 0.46, 0.46, 0.08), 0.04, t.zb0 + 0.01), width=0.02, where=at(UP, 0.04)))
            add("Rubber", RUBBER, chamfer(prism(UP, rect(x, y, 0.34, 0.34), 0.0, 0.05), width=0.015, where=at(UP, 0.05)))
    t.base_plate()
    t.base_line(LIGHT)

    # ---- front: an open, trimmed bay with the two fans against a dark bulkhead; an intake plate below it
    zf = 1.68
    t.window(FX, hx, 0.0, zf, 1.96, 1.04, glass=False)
    t.fans([((hx - 0.25, y, zf), (1, 0, 0), 1.15) for y in (-0.47, 0.47)], lambda i: LIGHT)
    add("Case_Dark", DARK, prism(FX, rect(0, zf, 2 * t.hy - 0.30, 1.50), hx - 0.52, hx - 0.46))
    t.seat("Case_Panels", FX, hx, cutrect(0, 0.74, 1.96, 0.46, 0.08), t.P_PANEL, slots=[bench.slanted(0.22 * (k - 3.5), 0.74, 0.10, 0.24) for k in range(8)], width=0.018)
    for fr in (FA, FF):
        t.panel(fr, 0, 2 * hx - 0.30, [rect(cx, 0.92 + 0.25 * k, 0.80, 0.09) for cx in (-0.52, 0.52) for k in range(5)])

    t.handles(((-0.95, 0.95, 0.78), (-0.95, 0.95, -0.78)))
    t.roof_vent(-0.20, 0.0, 1.30, 0.90, 5)
    t.controls(0.95, -0.15, BLUE)
    back_gaming(t, 2.05, fan=lambda i: LIGHT)
    return t.close()


# --------------------------------------------------------------------------- 7: white glass tower
def pc07():
    """Tier 7, high-end. The first showcase build. Structure: a white shell with a grey lid, on skids.
    Function: three lit fans behind front glass, an air cooler with its own fan, a two-fan card.
    Identity: glass on the side and the front, the parts on show, one cool band of light."""
    t = Tower("pc-tier-07-v2", "PC07v2", 1.5, 1.0, 2.95, OFFWHITE, OLDGREY, shell_v=(0.66, 1.0), cap_v=(0.38, 0.70), trim=(ALU, 0.45, 0.80),
              panel=(OFFWHITE, 0.78, 1.0))
    L, ZC = Lights(0.0, 0.22), 1.55
    fan = lambda i: L.turn(UP, 0, 0, 0.0, 0.5, 0.17 * i)                              # noqa: E731
    t.skids([(-1.16, -0.92, 0.92), (1.14, -0.92, 0.92)])
    t.base_plate(kit.flat(OLDGREY_DARK, 0.45, 0.10))
    t.base_line(L.turn(UP, 0, 0, 0.0, 0.5, 0.1))

    t.window(FA, 1.0, -0.20, ZC, 2.20, 2.10, glow=L.turn(FA, -0.20, ZC, 0.45, 0.85))
    t.window(FX, 1.5, 0.0, ZC, 0.90, 2.10)
    t.fans([((1.25, 0.0, ZC + dz), (1, 0, 0), 0.9) for dz in (-0.69, 0.0, 0.69)], fan)
    t.panel(FF, 0, 2.70, louvres(0, 1.00, 7, 1.50), line=L.bar((1, 0, 0), -0.83, 0.83, 0.5, 0.0, (0, 1, 0)))
    t.roof_vent(-0.25, 0.0, 1.90, 0.96, 7)
    t.controls(1.26, 0.30, CYAN)
    back_gaming(t, 2.06, fan=fan)
    interior(t, L, cooler="air", cover=OLDGREY)
    return t.close()


# --------------------------------------------------------------------------- 8: black angular showcase
def pc08():
    """Tier 8, high-end. A black showcase. Structure: both front corners of the plan cut away (the
    silhouette idea), the body carried on two outrigger skids. Function: two very large fans behind
    the front glass, two in the roof, a pump whose tubes rise to them, a three-fan card.
    Identity: the fans and the lit interior; violet to magenta light, a line down each cut corner."""
    foot = [(-1.5, -1.0), (1.15, -1.0), (1.5, -0.65), (1.5, 0.65), (1.15, 1.0), (-1.5, 1.0)]
    t = Tower("pc-tier-08-v2", "PC08v2", 1.5, 1.0, 3.10, BLACK, RUBBER, foot=foot, shell_v=(0.66, 1.0), cap_v=(0.18, 0.50), panel=(FRAMES, 0.12, 0.32))
    L, ZC = Lights(0.5, 0.9), 1.625
    fan = lambda i: L.turn(UP, 0, 0, 0.0, 0.5, 0.17 * i)                              # noqa: E731
    t.skids([(-1.16, -1.18, 1.18), (0.80, -1.18, 1.18)])
    t.base_plate()
    t.base_line(L.turn(UP, 0, 0, 0.0, 0.5, 0.1))

    t.window(FA, 1.0, -0.25, ZC, 2.10, 2.25, glow=L.turn(FA, -0.25, ZC, 0.45, 0.85))
    t.window(FX, 1.5, 0.0, ZC, 0.96, 2.10)
    t.fans([((1.25, 0.0, ZC + dz), (1, 0, 0), 1.2) for dz in (-0.47, 0.47)], fan)
    for sgn in (-1, 1):
        corner = Frame((1.325, sgn * 0.825, 0), (1, sgn, 0))
        t.groove(corner, 0.0, rect(0, ZC, 0.10, 2.10), rect(0, ZC, 0.06, 2.06), L.bar((0, 0, 1), ZC - 1.05, ZC + 1.05, 0.2, 0.9, tuple(corner.n)))
    t.panel(FF, 0.175, 2.35, louvres(0.175, 1.05, 7, 1.30), line=L.bar((1, 0, 0), -0.85, 0.50, 0.5, 0.0, (0, 1, 0)))

    cx, w = t.tray((-0.70, 0.06), fan)
    t.controls(0.86, -0.15, CYAN)
    back_gaming(t, 2.21, fan=fan)
    interior(t, L, gpu_fans=3, radiator=(cx, w + 0.06))
    return t.close()


# --------------------------------------------------------------------------- 9: the showpiece
def pc09():
    """Tier 9, high-end: the prestige build, the benchmark's own design grown. Structure: the
    benchmark's shell with its 45-degree corner, a storey taller, on a stepped plinth (the silhouette
    idea). Function: three large front fans, three in the roof, a pump and tubes, two graphics cards.
    Identity: the screen on the cut corner, gold trims and rails, the whole spectrum of light."""
    C = 0.75
    foot = [(-1.5, -1.0), (1.5 - C, -1.0), (1.5, -1.0 + C), (1.5, 1.0), (-1.5, 1.0)]
    t = Tower("pc-tier-09-v2", "PC09v2", 1.5, 1.0, 3.73, SHELL, CAPS, foot=foot, base=(0.13, 0.25), trim=(GOLD, 0.40, 0.85))
    add = t.add
    L, ZC = Lights(0.0, 1.0), 1.94
    fan = lambda i: L.turn(UP, 0, 0, 0.0, 0.5, 0.17 * i)                              # noqa: E731
    P_GOLD = t.P_TRIM

    # ---- plinth: two flat steps, the upper one a band of gold, then the line of light
    step = chamfer(prism(UP, inset(foot, -0.14), 0.0, 0.14), width=EDGE, where=vertical)
    add("Case_Frame", t.P_BASE, chamfer(step, width=0.03, where=at(UP, 0.14)))
    add("Trim_Gold", kit.tone(GOLD, 0.0, 0.25, 0.35, 0.75), chamfer(prism(UP, inset(foot, -0.045), 0.13, 0.25), width=EDGE, where=vertical))
    t.base_line(L.turn(UP, 0, 0, 0.0, 0.5, 0.1))

    t.window(FA, 1.0, -0.35, ZC, 1.90, 2.88, glow=L.turn(FA, -0.35, ZC, 0.45, 0.85), group="Trim_Gold")
    t.window(FX, 1.5, 0.35, ZC, 0.90, 2.88, group="Trim_Gold")
    t.fans([((1.25, 0.35, ZC + dz), (1, 0, 0), 1.15) for dz in (-0.92, 0.0, 0.92)], fan)

    # ---- the screen on the 45-degree face, in its pocket, with the same trim
    FS = Frame(((foot[1][0] + foot[2][0]) / 2, (foot[1][1] + foot[2][1]) / 2, 0), (1, -1, 0))
    t.holes.append(prism(FS, rect(0, ZC, SCR_W + 0.02, SCR_H + 0.02), -0.05, 0.4))
    trim = ring(FS, cutrect(0, ZC, SCR_W + 0.12, SCR_H + 0.12, 0.08), cutrect(0, ZC, SCR_W - 0.04, SCR_H - 0.04, 0.03), -0.03, 0.03)
    add("Trim_Gold", P_GOLD, chamfer(trim, width=0.02, where=at(FS, 0.03)))
    add("Screen", common.screen_uv(FS, 0, ZC, SCR_W, SCR_H, common.SCREEN_PC, upright=True), prism(FS, rect(0, ZC, SCR_W + 0.02, SCR_H + 0.02), -0.07, -0.025))

    t.panel(FF, 0, 2.70, louvres(0, 1.10, 9, 1.50, pitch=0.22), line=L.bar((1, 0, 0), -0.83, 0.83, 0.5, 0.0, (0, 1, 0)))
    cx, w = t.tray((-0.84, -0.08, 0.68), fan)
    t.controls(1.26, 0.40, CYAN)
    t.handles(((-1.05, 1.00, 0.58), (-1.05, 0.50, -0.58)), bar=P_GOLD, group="Trim_Gold")
    back_gaming(t, 2.84, fan=fan, brackets=2)
    interior(t, L, gpus=2, corner=True, radiator=(cx, w + 0.06))
    return t.close()


# --------------------------------------------------------------------------- building, viewing, export
MAKERS = {
    "pc-tier-01-v2": pc01,
    "pc-tier-02-v2": pc02,
    "pc-tier-03-v2": pc03,
    "pc-tier-04-v2": pc04,
    "pc-tier-05-v2": pc05,
    "pc-tier-06-v2": pc06,
    "pc-tier-07-v2": pc07,
    "pc-tier-08-v2": pc08,
    "pc-tier-09-v2": pc09,
}
ROW_STEP = (2.7, 2.7)                           # the row runs diagonally, so a three-quarter view shows every front and side
BENCHMARK = "gaming-pc-hs-v3"


def row():
    """Stand the towers that exist in one row, lowest tier first, with the benchmark (if present) after the last."""
    slugs = [s for s in MAKERS if f"JamNova_{s}" in bpy.data.collections]
    for slug in slugs:
        k = list(MAKERS).index(slug)
        common.place(slug, (k * ROW_STEP[0], k * ROW_STEP[1], 0.0))
    if f"JamNova_{BENCHMARK}" in bpy.data.collections:
        common.place(BENCHMARK, (9.6 * ROW_STEP[0], 9.6 * ROW_STEP[1], 0.0))
    bpy.context.view_layer.update()
    return slugs


def build(slug, scale=SCALE):
    """As the benchmark's `build`: the tower in its own collection, wearing the tiers' atlas as it is."""
    a = MAKERS[slug]()
    s = Matrix.Scale(scale, 4)
    name = lambda n: f"{a.prefix}_{n}"                                              # noqa: E731
    groups = {name(n): [p.placed(s) for p in ps] for n, ps in a.groups.items()}
    instances = {name(n): (ps, [s @ m for m in ms]) for n, (ps, ms) in a.instances.items()}
    report = kit.build_objects(a.collection, groups, instances, uv="swatch", material=skin(),
                               materials={name(n): m for n, m in a.materials.items()})
    for ob in bpy.data.collections[a.collection].objects:
        ob["jn_home"] = [v for row_ in ob.matrix_world for v in row_]
    bpy.context.view_layer.update()
    row()
    return sum(report.values())


def build_all():
    return {slug: build(slug) for slug in MAKERS}


def names(slug):
    return [ob.name for ob in common.objects(slug)]


def export_all():
    return [common.export_raw(slug) for slug in MAKERS]
