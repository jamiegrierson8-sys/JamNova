"""Tier 9, the radioactive camera (after the user's picture captioned "RADIOACTIVE CAMERA").

A reflex camera rebuilt as reactor equipment. In order of importance: the lens, whose glass is lit
green and carries the radiation sign; the tank of lit fluid where the grip was, piped over to the top;
the armoured prism housing with its lit window; then worn iron plate, hazard yellow, copper fittings.

The pipe is the one part that leaves the main mesh (SPLIT), so it can be given Neon in Studio (C62).
Everything else that is lit is painted lit. Stripes, signs and the readout are pictures, not geometry.
"""
import math

from mathutils import Vector

import camera_tiers_v10 as c10
from camera_tiers_v10 import (BLACK, DARK, FF, FK, FX, GRAPHITE, RUBBER, STEEL, UP, YELLOW, Frame, bench, box, ccw, cutrect, disc, edged, inset,
                              kit, knob, lathe, ngon, prism, radial, rect, ribbed, ring, stud)

N = 9
TOXIC, HOT, DEEP, COPPER, WORN, RUST, IRON = (0, 2), (2, 2), (6, 2), (4, 2), (1, 1), (3, 2), (2, 1)      # this camera's cells (camera_v10_t09_art.py)
LY, LZ = 0.36, 0.74                                                     # the lens axis
TX, TY, TR = 0.10, -1.30, 0.33                                          # the tank's axis and the radius of its glass
LENS_R, GLASS = 0.70, 0.72 * 0.70                                       # the lens's front radius and its glass
_SLOPE = Vector((0.46, 0.0, 0.28)).normalized()
FW = Frame((0.48, LY, 1.85), tuple(_SLOPE), up=(-_SLOPE.z, 0.0, _SLOPE.x))   # the prism housing's sloping front
WIN = [(-0.26, -0.14), (0.26, -0.14), (0.20, 0.15), (-0.20, 0.15)]
SIGN_TURN = -38.0                                                       # where round the tank its sign faces

WEIGHTS = {"Lens_Glass": 2.4, "Screen": 2.6, "Hazard": 1.8, "Fluid": 1.4, "Lit": 1.4, "Rivets": 0.6, "Lens_Grip": 0.7, "Dial": 0.8}
SPLIT = {"Neon": ["Pipe"]}


def camera():
    c = c10.Cam(N, 2.2)
    add = c.add
    P_CORE = c.t(GRAPHITE, 0.10, 0.50)
    P_PLATE = c.t(WORN, 0.40, 0.86)
    corner = lambda n: abs(n.z) < 0.3 and abs(n.x) > 0.3 and abs(n.y) > 0.3                                     # noqa: E731
    P_BELT = lambda co, n, c_: kit.cell_uv(YELLOW, 0.85) if corner(n) else P_PLATE(co, n, c_)                  # noqa: E731  (the belts' corner posts are painted yellow)
    P_PLATE_DK = c.t(WORN, 0.12, 0.52)
    P_HUMP = c.t(WORN, 0.22, 0.62)
    P_COPPER, P_RIVET, P_RUST = c.t(COPPER, 0.40, 0.95), kit.flat(IRON, 0.93), c.t(RUST, 0.45, 0.90)
    P_TOXIC, P_YEL = c.t(TOXIC, 0.50, 1.0), c.t(YELLOW, 0.70, 1.0)
    rivets = lambda fr, d, spots, r=0.05: add("Rivets", P_RIVET, *[stud(fr, x, y, r, d) for x, y in spots])    # noqa: E731

    # the body: a dark core between two belts of armour plate
    body = c.body("Body", box(-0.46, 0.46, -0.90, 1.05, 0.20, 1.30, c=0.06), P_CORE)
    top = c.body("Armour_Top", box(-0.52, 0.52, -0.96, 1.11, 1.16, 1.54, c=0.12, e=0.03, top=0.06, bottom=0.04), P_BELT)
    foot = c.body("Armour_Foot", box(-0.52, 0.52, -0.96, 1.11, 0.0, 0.32, c=0.12, e=0.03, top=0.05, bottom=0.03), P_BELT)
    body.seat("Hazard", FX, 0.46, rect(-0.63, 0.74, 0.46, 0.76), P_YEL, depth=0.04)             # the striped panels are plates; their stripes are painted
    body.seat("Hazard", FK, 0.46, rect(-0.86, 0.74, 0.20, 0.70), P_YEL, depth=0.04)
    top.seat("Lit", FX, 0.52, cutrect(-0.63, 1.35, 0.34, 0.10, 0.025), P_TOXIC, depth=0.04, proud=0.0)
    foot.seat("Lit", FX, 0.52, cutrect(-0.63, 0.16, 0.34, 0.10, 0.025), P_TOXIC, depth=0.04, proud=0.0)
    foot.seat("Lit", FK, 0.52, cutrect(-0.14, 0.16, 0.50, 0.09, 0.025), P_TOXIC, depth=0.04, proud=0.0)
    rivets(FX, 0.52, [(-0.86, 1.25), (-0.40, 1.25), (-0.86, 0.24), (-0.40, 0.24)])
    rivets(FF, 1.11, [(sx * 0.36, z) for sx in (-1, 1) for z in (1.35, 0.16)])
    rivets(FK, 0.52, [(sx, z) for sx in (-0.98, -0.34, 0.30, 0.86) for z in (1.35, 0.16)])
    rivets(UP, 1.54, [(-0.38, 1.00), (0.38, 1.00), (-0.38, -0.86), (0.40, -0.40)], r=0.045)

    # the tank where the grip was: lit fluid between two bolted caps, on a spine, piped over to the top
    cap = lambda z0, z1: lathe(UP, TX, TY, [(TR + 0.01, z0), (TR + 0.07, z0 + 0.04), (TR + 0.07, z1 - 0.04), (TR + 0.01, z1)], sides=24)   # noqa: E731
    add("Tank_Caps", P_PLATE, cap(0.08, 0.40), cap(1.04, 1.32))
    add("Tank_Caps", P_PLATE_DK, lathe(UP, TX, TY, [(0.24, 0.02), (0.27, 0.05), (0.27, 0.10)], sides=24),
        box(-0.18, 0.38, -1.01, -0.84, 0.36, 1.08, e=0.02))                                                    # the foot, and the spine it stands against (its sides run on into the body, past their bevel)
    add("Fluid", kit.tone(TOXIC, 0.40, 1.04, 0.30, 1.0, 0.0), lathe(UP, TX, TY, [(TR, 0.39), (TR, 1.05)], sides=24))
    for turn in (-148.0, -104.0, -60.0, -16.0, 28.0):
        rivets(radial(TX, TY, turn), TR + 0.07, [(0.0, 0.24), (0.0, 1.18)], r=0.048)
    add("Fittings", P_COPPER, lathe(UP, TX, TY, [(0.25, 1.31), (0.25, 1.37), (0.21, 1.41), (0.21, 1.47), (0.17, 1.50)], sides=20),
        lathe(UP, TX, -0.74, [(0.23, 1.53), (0.23, 1.59), (0.19, 1.63), (0.19, 1.68), (0.16, 1.71)], sides=20))
    path = kit.fillet([(TX, TY, 1.44), (TX, TY, 1.94), (TX, -0.74, 1.94), (TX, -0.74, 1.62)], 0.25, steps=6)
    add("Pipe", kit.tone(TOXIC, 1.40, 2.08, 0.45, 1.0, 0.0), kit.pipe(path, 0.125, sides=12))
    mid = Frame((TX, (TY - 0.74) / 2, 1.94), (0, 1, 0))                                                         # the joint at the top of the arch
    add("Fittings", P_COPPER, lathe(mid, 0, 0, [(0.135, -0.11), (0.17, -0.09), (0.17, 0.09), (0.135, 0.11)], sides=16))

    # the top: the dial, the armoured prism housing with its lit window, the shutter button
    add("Dial", P_COPPER, ribbed(UP, -0.04, -0.37, 0.25, 14, 1.54, 1.70, depth=0.04, inner=0.12))
    add("Dial", c.t(COPPER, 0.65, 1.0), lathe(UP, -0.04, -0.37, [(0.19, 1.52), (0.19, 1.735), (0.165, 1.76), (0.0, 1.76)], sides=20))
    add("Dial_Mark", kit.flat(DARK, 0.4), prism(UP, rect(-0.04, -0.37, 0.05, 0.22), 1.755, 1.772))
    hump = c.body("Prism", kit.loft(UP, [(cutrect(0.06, LY, 1.12, 0.92, 0.10), 1.50), (cutrect(0.06, LY, 1.12, 0.92, 0.10), 1.62),
                                         (cutrect(-0.08, LY, 0.84, 0.60, 0.08), 2.08)]), P_HUMP)
    hump.seat("Lit", FW, 0.0, WIN, kit.tone(TOXIC, 1.6, 2.05, 0.45, 1.0, 0.0), depth=0.07, proud=-0.03)
    add("Prism_Frame", P_PLATE, ring(FW, inset(WIN, -0.085), inset(WIN, -0.02), 0.0, 0.04))
    rivets(FW, 0.04, [(-0.31, -0.19), (0.31, -0.19), (-0.24, 0.20), (0.24, 0.20)], r=0.032)
    add("Prism_Frame", P_PLATE, bench.plate(UP, cutrect(-0.10, LY, 0.52, 0.40, 0.05), 2.07, 2.115, 0.015))   # the hatch on top
    rivets(UP, 2.115, [(-0.10 + sx * 0.19, LY + sy * 0.13) for sx in (-1, 1) for sy in (-1, 1)], r=0.032)
    add("Eyecup", c.t(RUBBER, 0.10, 0.50), ring(FK, cutrect(-LY, 1.80, 0.50, 0.36, 0.07), cutrect(-LY, 1.80, 0.30, 0.18, 0.025), 0.45, 0.60))
    add("Lit", P_TOXIC, prism(FK, rect(-LY, 1.80, 0.32, 0.20), 0.46, 0.51))
    add("Buttons", c.t(STEEL, 0.30, 0.70), disc(UP, 0.14, 0.96, 1.53, 1.575, 0.14))
    add("Button_Cap", kit.flat(YELLOW, 0.80), knob(UP, 0.14, 0.96, 1.575, 0.10, 0.075))

    # the lens: a short, heavy barrel; the glass is one dome, painted
    bt = lambda cell, lo, hi: kit.tone(cell, LZ - 0.75, LZ + 0.75, lo, hi, 0.0)                                 # noqa: E731
    x = 0.50
    for length, r, paint_, kind, group in ((0.10, 0.70, bt(WORN, 0.35, 0.85), "plain", "Lens_Mount"), (0.12, 0.62, bt(GRAPHITE, 0.0, 0.40), "plain", "Lens_Barrel"),
                                           (0.32, 0.68, bt(RUBBER, 0.10, 0.60), "ribs", "Lens_Grip"), (0.09, 0.645, bt(COPPER, 0.35, 1.0), "plain", "Lens_Rings"),
                                           (0.22, (0.64, 0.70), bt(IRON, 0.25, 0.80), "plain", "Lens_Front")):
        r0, r1 = r if isinstance(r, tuple) else (r, r)
        lip = min(0.03, length / 3)
        if kind == "ribs":
            add(group, paint_, ribbed(FX, LY, LZ, r0, 16, x, x + length, depth=0.045, inner=0.16))
        else:
            add(group, paint_, lathe(FX, LY, LZ, [(r0 - lip, x), (r0, x + lip), (r1, x + length - lip), (r1 - lip, x + length)], sides=32))
        x += length
    R, D, g = LENS_R, x + 0.14, GLASS
    add("Lens_Front", bt(IRON, 0.25, 0.80), ring(FX, ngon(LY, LZ, R, 32), ngon(LY, LZ, R - 0.06, 32), x - 0.02, D))
    add("Lens_Front", bt(IRON, 0.45, 0.95), ring(FX, ngon(LY, LZ, R + 0.028, 32), ngon(LY, LZ, R - 0.03, 32), D - 0.075, D + 0.012))   # a bead round the front
    add("Body_Dark", DARK, lathe(FX, LY, LZ, [(R - 0.055, x - 0.055), (R - 0.055, D - 0.13)], sides=32))
    add("Lens_Rings", bt(COPPER, 0.35, 1.0), ring(FX, ngon(LY, LZ, R - 0.055, 32), ngon(LY, LZ, R - 0.13, 32), D - 0.085, D - 0.05))
    add("Lens_Bezel", bt(GRAPHITE, 0.0, 0.45), ring(FX, ngon(LY, LZ, R - 0.125, 32), ngon(LY, LZ, g - 0.01, 32), D - 0.145, D - 0.11))
    add("Lens_Glass", kit.tone(TOXIC, LZ - g, LZ + g, 0.30, 1.0, 0.0), lathe(FX, LY, LZ, [(g, D - 0.125), (g, D - 0.10), (g * 0.80, D - 0.062)], sides=32))
    a0, a1 = math.radians(52), math.radians(128)                                                                # the clamp over the mount
    arc = lambda r, rev: [(LY + r * math.cos(a0 + (a1 - a0) * (8 - k if rev else k) / 8), LZ + r * math.sin(a0 + (a1 - a0) * (8 - k if rev else k) / 8)) for k in range(9)]   # noqa: E731
    add("Clamp", P_RUST, bench.plate(FX, ccw(arc(0.80, False) + arc(0.69, True)), 0.50, 0.78, 0.02))
    rivets(FX, 0.78, [(LY + 0.745 * math.cos(math.radians(a)), LZ + 0.745 * math.sin(math.radians(a))) for a in (66, 114)], r=0.036)

    # the back: a readout (its contents a picture), its keys; the far side: a bolted hatch
    body.seat("Screen_Bezel", FK, 0.46, cutrect(-0.14, 0.74, 1.06, 0.70, 0.05), c.t(BLACK, 0.20, 0.50), slots=[rect(-0.14, 0.74, 0.92, 0.56)], depth=0.065, sdepth=0.06)
    add("Screen", kit.flat(DEEP, 0.4), prism(FK, rect(-0.14, 0.74, 0.89, 0.53), 0.417, 0.445))
    add("Buttons", P_COPPER, *[knob(FK, 0.64, z, 0.46, 0.085, 0.05, 12) for z in (0.50, 0.74, 0.98)])
    body.seat("Hatch", FF, 1.05, cutrect(0.0, 0.74, 0.62, 0.66, 0.07), P_PLATE, slots=[rect(0.0, 0.92, 0.26, 0.07)], sdepth=0.03)
    rivets(FF, 1.065, [(sx * 0.23, 0.74 + sz * 0.25) for sx in (-1, 1) for sz in (-1, 1)], r=0.036)
    return c.done()


def paint(p):
    art = lambda name: c10.art(N, name)                                                                        # noqa: E731
    iron = p.part("Armour_*", "Tank_Caps", "Prism", "Prism_Frame", "Hatch", "Lens_Mount", "Lens_Front", "Rivets", "Clamp")
    copper = p.part("Fittings", "Dial", "Lens_Rings", "Buttons")
    lit = p.part("Fluid", "Lit", "Lens_Glass", "Pipe")
    hazard = p.part("Hazard")
    posts = p.part("Armour_*") & (p.base[..., 0] > 0.75) & (p.base[..., 2] < 0.35)                             # the belts' yellow corner posts
    bare = (0.17, 0.15, 0.15)

    # colour first: what each surface is, before any light falls on it
    p.vary(iron & ~posts, 0.09, 0.32, warm=0.12)
    bloom = 0.72 * c10.jp.noise(p.P, 0.42, 21) + 0.28 * c10.jp.noise(p.P, 0.085, 22)                       # rust blooms here and there on the plate:
    rust = c10.jp.smooth(0.58, 0.69, bloom)                                                                    # patches with an edge to them, broken up finely (C67)
    p.tint(iron & ~posts, (1.0, 0.70, 0.46), 0.52 * rust)
    p.vary(copper, 0.07, 0.18, seed=9)
    p.tint(copper, (1.0, 0.80, 0.62), 0.5)                                                                     # a redder, deeper copper
    p.decal(hazard & p.facing(FX.n), FX, -0.63, 0.74, 0.46, 0.76, art("stripes"))
    p.decal(hazard & p.facing(FK.n), FK, -0.86, 0.74, 0.20, 0.70, art("stripes-small"))
    p.chip(hazard, bare, width=0.045, cell=0.09, scatter=0.05)                                                 # paint worn off at the edges, a few flecks elsewhere
    p.chip(posts, bare, width=0.05, cell=0.08, seed=8, scatter=0.08)

    # then light and shadow
    p.occlude(0.75, mask=~hazard)
    p.occlude(0.40, mask=hazard)                                                                               # the striped plates sit in a recess: keep their colour
    p.occlude(0.28, tint=(0.50, 0.33, 0.18), gamma=0.75, mask=iron)                                            # grime gathers in iron's hollows (close in: not a halo round every rivet)
    p.occlude(0.22, tint=(0.35, 0.80, 0.62), gamma=0.5, mask=copper)                                           # and verdigris in copper's
    p.light(amount=0.22)
    studs = p.part("Rivets")                                                                                   # caught edges: a fine line, worn wider only here and there.
    p.edges(0.024, 0.34, mask=iron & ~posts & ~studs, wear=0.5, cell=0.16)                                     # (C67: at 0.040 and worn everywhere, every plate read as outlined)
    p.edges(0.016, 0.28, mask=studs)
    p.edges(0.022, 0.45, mask=copper, colour=(1.0, 0.93, 0.80))
    p.edges(0.024, 0.22, mask=~(iron | copper | lit))

    # what is lit is painted lit: no shadow falls on it
    p.colour[lit] = p.base[lit]
    glass = p.part("Lens_Glass")
    p.decal(glass, FX, LY, LZ, GLASS * 2, GLASS * 2, art("lens"))
    fluid = p.part("Fluid")
    p.gradient(fluid, 2, 0.39, 1.05, 0.80, 1.12)
    for turn in (SIGN_TURN, SIGN_TURN + 180.0):                                                                # bubbles and the tube's reflection, both sides
        fr = radial(TX, TY, turn)
        p.decal(fluid & p.facing(fr.n, 0.0), fr, 0.0, 0.72, TR * 2, 0.66, art("fluid"), 0.8)
    fr = radial(TX, TY, SIGN_TURN)
    p.decal(fluid & p.facing(fr.n, 0.25), fr, 0.0, 0.72, 0.50, 0.50, art("sign"))
    p.occlude(0.28, tint=(0.25, 0.55, 0.10), mask=fluid)                                                       # a little depth at their rims, in green
    window = p.part("Lit") & p.facing(FW.n, 0.95)
    p.decal(window, FW, 0.0, 0.005, 0.52, 0.29, art("window"))
    slots = p.part("Lit") & ~window
    p.add(slots, (0.9, 1.0, 0.6), 0.35)
    p.decal(p.part("Screen") & p.facing(FK.n), FK, -0.14, 0.74, 0.89, 0.53, art("screen"))

    # and its light falls on what is near
    p.spill(lit, (0.55, 1.0, 0.15), radius=0.18, amount=0.30, onto=~(p.part("Screen", "Hazard") | copper))
