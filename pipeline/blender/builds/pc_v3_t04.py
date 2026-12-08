"""Tier 4, the white minimalist gaming PC (after the user's fourth picture).

The calm one of the ladder: a single white hoop with soft corners (roof, front, base and back in one
piece) round a wide window, and almost nothing on it. In order of importance: the window and what
glows pale blue behind it (the big ring fan, the cooler and its loop of white tube, two fans under
the roof); the strip of lit mesh up each front corner, where the thick front panel is cut back;
then the white card, the combed white cables and the lit feet.

One colour of light. It leaves as NeonA, the pane as Glass. Fan blades, the board, the mesh strips,
the roof's vent and both closed faces are pictures. White stays white: cool grey in the shade, blue
only where the light falls.
"""
import numpy as np

import pc_tiers_v3 as K
import pc_v3_parts as P
from pc_tiers_v3 import DOWN, FA, FF, FK, FX, UP, band, box, cutrect, kit, ngon, prism, rect, ring, slab

N = 4
GLOW, SHELL, PART, SLEEVE = K.X[0], K.X[1], K.X[2], K.X[3]
X0, X1, Y0, Y1 = -1.55, 1.55, -0.85, 0.85
Z0, Z_TOP = 0.20, 3.10                                    # the hoop's underside and top
OPEN = (-1.37, 1.19, 0.42, 2.90)                          # the opening through the hoop: x0, x1, z0, z1 (the front wall is the thick one)
IN = 0.03                                                 # the pane and the far panel stand this far inside the hoop's rim
TRAY = 0.62                                               # the board's wall (y)
CUT = 0.13                                                # how far each front corner is cut back, for its strip of mesh
STRIP = (1.65, 0.15, 2.20)                                # the strips: their middle (z), width and height
FAN_Y = -0.10
ROOF_FANS = (-0.61, 0.11)
FRONT_FANS = (1.43, 2.17)
SHROUD = 1.00                                             # top of the supply's cover

NEON = {"A": (96, 184, 255)}                             # the colour of its Neon mesh in Roblox
WEIGHTS = {"FanDisc": 1.5, "Board": 1.1, "Vent*": 1.4, "Feet": 0.6, "Lit_Ram": 1.3, "Pump_Cap": 1.4}


def rrect(cx, cy, w, h, r, steps=4):
    """A rectangle with round corners, counter-clockwise, each corner a full quarter turn (so its sides lie square)."""
    out = []
    for sx, sy, a in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        out += K.arc(cx + sx * (w / 2 - r), cy + sy * (h / 2 - r), r, a, a + 90, steps)
    return out


def corners():
    """The two front corners as drawing planes looking out of them: (plane, depth of the cut face, middle of the face across)."""
    out = []
    for turn, y in ((-45.0, Y0), (45.0, Y1)):
        fr = K.radial(0.0, 0.0, turn)
        corner = K.Vector((X1, y, 0.0))
        out.append((fr, float(fr.n.dot(corner)) - CUT, float(fr.r.dot(corner))))
    return out


def pc():
    c = K.PC(N, Z_TOP)
    add = c.add
    P_SHELL, P_PANEL, P_PART = c.t(SHELL, 0.60, 0.97), c.t(SHELL, 0.40, 0.80), c.t(PART, 0.45, 0.98)
    P_TUBE, P_SLEEVE, P_STEEL, P_BLUE = c.t(SLEEVE, 0.55, 1.0), c.t(SLEEVE, 0.35, 0.90), c.t(K.STEEL, 0.40, 0.90), kit.flat(GLOW, 0.75)
    ox0, ox1, oz0, oz1 = OPEN
    ocx, ocz, ow, oh = (ox0 + ox1) / 2, (oz0 + oz1) / 2, ox1 - ox0, oz1 - oz0

    # the hoop: a soft-cornered side profile drawn across the PC, its rims rounded, its front corners cut back
    bm = kit.slab(FA, rrect((X0 + X1) / 2, (Z0 + Z_TOP) / 2, X1 - X0, Z_TOP - Z0, 0.24, steps=4), -Y1, -Y0, front=0.05, back=0.05)
    for fr, d, _ in corners():
        bm = kit.trim(bm, fr, d)
    shell = c.body("Shell", bm, P_SHELL, floor=kit.flat(K.STEEL, 0.22))                               # its recesses are grey, not black: nothing on it is outlined
    shell.holes.append(prism(FA, rrect(ocx, ocz, ow, oh, 0.07, steps=2), -Y1 - 0.2, -Y0 + 0.2))      # the opening (not a pocket: its walls stay white)
    sz, sw, sh = STRIP
    for fr, d, across in corners():                                                                   # a strip of lit mesh up each cut corner
        shell.seat("Vent_Front", fr, d, cutrect(across, sz, sw, sh, 0.04), kit.flat(K.DARK, 0.8), depth=0.04, proud=-0.012)
        c.picture("lit", "Vent_Front", fr, across, sz, sw, sh, "vent-front", depth=d - 0.012)
    shell.seat("Vent_Roof", UP, Z_TOP, cutrect(-0.25, 0.0, 1.60, 1.06, 0.10), kit.flat(K.DARK, 0.8), depth=0.04, proud=-0.012)
    c.picture("lit", "Vent_Roof", UP, -0.25, 0.0, 1.60, 1.06, "vent-roof", depth=Z_TOP - 0.012)
    c.picture("colour", "Shell", FK, 0.0, 1.65, 1.50, 2.30, "rear", depth=-X0, tol=0.02)
    c.picture("colour", "Shell", FX, 0.0, 0.70, 0.20, 0.20, "mark", depth=X1, tol=0.01)
    # on the roof, towards the front: the power button in a ring of light, and the sockets
    add("Button", P_PART, K.knob(UP, 1.06, -0.40, Z_TOP - 0.01, 0.072, 0.028, 16))
    add("Lit_Power", kit.flat(GLOW, 0.85), ring(UP, ngon(1.06, -0.40, 0.104, 16), ngon(1.06, -0.40, 0.076, 16), Z_TOP - 0.01, Z_TOP + 0.012))
    c.picture("colour", "Shell", UP, 1.06, 0.22, 0.46, 0.13, "ports", depth=Z_TOP, tol=0.01)

    # the feet, a line of light on each end of them and under the base between them
    foot = lambda x: slab([(x - 0.32, 0.24), (x - 0.20, 0.0), (x + 0.20, 0.0), (x + 0.32, 0.24)], -0.78, 0.78, e=0.02)   # noqa: E731
    add("Feet", c.t(PART, 0.50, 1.0), foot(-1.00), foot(1.00))
    for fr in (FA, FF):
        for x in (-1.00, 1.00):
            add("NeonA", P_BLUE, prism(fr, [(x - 0.215, 0.045), (x + 0.215, 0.045), (x + 0.250, 0.115), (x - 0.250, 0.115)], 0.76, 0.788))
    for y in (-0.75, 0.75):
        add("NeonA", P_BLUE, box(-0.60, 0.60, y - 0.03, y + 0.03, 0.13, Z0 + 0.012, e=0.0))

    # the far panel (the board's wall is its inside) and the pane
    add("Tray", P_PANEL, prism(FA, rect(ocx, ocz, ow + 0.16, oh + 0.12), -(Y1 - IN), -TRAY))
    c.picture("colour", "Tray", FF, -ocx, ocz, ow, oh, "side", depth=Y1 - IN)
    add("Glass", kit.flat(K.DARK, 0.5), K.pane(FA, rrect(ocx, ocz, ow + 0.06, oh + 0.06, 0.09, steps=2), -(Y0 + IN)))

    # inside. The supply's cover along the floor: plain, but for our mark
    add("Shroud", P_PART, box(ox0 - 0.03, ox1 + 0.03, -0.74, TRAY + 0.02, oz0 - 0.02, SHROUD, e=0.025))
    c.picture("colour", "Shroud", FA, 0.78, 0.69, 0.26, 0.26, "mark", depth=0.74, tol=0.02, cos=0.9)
    add("NeonA", P_BLUE, prism(FA, rect(ocx, SHROUD - 0.05, ow - 0.36, 0.030), 0.73, 0.752))                         # a line of light along its upper edge
    # the board on its wall, and what stands on it: the big fan, a cover, the cooler, the memory
    d = -TRAY
    P.board(c, FA, -0.305, 1.86, 1.97, 1.62, d)
    top = d + 0.04
    P.fan(c, FA, -0.90, 2.12, top, half=0.40, depth=0.24, pic="fan", frame=P_PART)
    add("Covers", P_PART, prism(FA, cutrect(-0.36, 2.12, 0.20, 0.76, 0.05), top, top + 0.28))
    add("NeonA", P_BLUE, prism(FA, rect(-0.36, 2.12, 0.036, 0.50), top + 0.27, top + 0.292))
    P.pump(c, FA, 0.04, 2.04, top, r=0.24, out=0.38, pic="cap", paint=P_PART)
    P.memory(c, FA, 0.52, 2.04, top, n=3, pitch=0.105, h=0.95, t=0.07, out=0.22, pic="ram", paint=P_PART)
    # the loop: two white tubes out of the cooler's side, round in front of the memory and up to the radiator's tank
    ty = -(top + 0.315)
    for z, x1, radius in ((1.90, 0.88, 0.34), (2.06, 0.72, 0.18)):
        P.tube(c, "Tubes", P_TUBE, [(0.20, ty, z), (x1, ty, z), (x1, ty, oz1 - 0.16)], 0.055, radius=radius, fit=P_STEEL, steps=5)
    add("Covers", P_PART, box(0.56, 1.12, FAN_Y - 0.36, 0.40, oz1 - 0.22, oz1 + 0.02, e=0.02))
    for x in ROOF_FANS:
        P.fan(c, DOWN, -x, FAN_Y, -oz1 - 0.01, half=0.355, depth=0.21, pic="fan", frame=P_PART)
    for z in FRONT_FANS:                                                                                            # two more inside the front panel, drawing in through its strips
        P.fan(c, FK, -FAN_Y, z, -ox1 - 0.01, half=0.355, depth=0.21, pic="fan", frame=P_PART)
    # the card, lying flat: its edge faces the glass, a line of light let into it
    add("Gpu", P_PART, box(ox0 - 0.03, 0.56, -0.44, TRAY - 0.02, 1.20, 1.46, e=0.03))
    c.picture("colour", "Gpu", FA, -0.42, 1.33, 1.96, 0.26, "gpu", depth=0.44, tol=0.02, cos=0.9)
    add("NeonA", P_BLUE, prism(FA, band([(-1.20, 1.285), (-0.74, 1.285), (-0.65, 1.375), (-0.05, 1.375), (0.04, 1.285), (0.34, 1.285)], 0.040), 0.43, 0.452))
    # white cables: the card's, combed and turned down into the cover
    P.bundle(c, "Cables", [P_TUBE, P_SLEEVE], [(0.50, -0.16, 1.33), (0.80, -0.16, 1.33), (0.80, -0.16, SHROUD - 0.02)], 4, 0.055, r=0.026,
             spread=(0, 0, 0), nest=[(0, 0, 1), (1, 0, 1), (1, 0, 0)], radius=0.14)
    add("Combs", c.t(PART, 0.25, 0.70), box(0.69, 0.91, -0.205, -0.115, 1.10, 1.14, e=0.0))
    return c.done()


def paint(p, c):
    jp = K.jp
    ox0, ox1, oz0, oz1 = OPEN
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    shell = p.part("Shell", "Tray", "Feet", "Button")
    plastic = p.part("Shroud", "Gpu", "Covers", "Pump", "Ram", "Fan", "Combs")
    soft = p.part("Tubes", "Cables")
    steel = p.part("Fittings")
    within = (x > ox0 - 0.02) & (x < ox1 + 0.02) & (z > oz0 - 0.02) & (z < oz1 + 0.02) & (np.abs(y) < Y1 - 0.02) & (y < TRAY + 0.02)   # the room behind the pane

    # colour first: a slow cool drift on the big plain faces; the front panel's join as a fine seam
    p.vary(shell, 0.022, 0.9, seed=4)
    K.jobs(p, c, "colour")
    outer = p.part("Shell") & ~within
    jp.seam(p, outer & (np.abs(p.N[..., 0]) < 0.5), x, ox1 - 0.02, width=0.012, depth=0.30)

    # light and shadow: shade on white is cool grey, never dirt
    cool = (0.52, 0.60, 0.78)
    p.occlude(0.50, tint=cool, mask=shell)
    p.occlude(0.62, tint=cool, mask=plastic | soft)
    p.occlude(0.72, mask=~(shell | plastic | soft))
    form = outer | p.part("Feet", "Button")                                                    # white has no room above it: its form is painted downwards,
    k = p.N[form] @ (np.array((0.45, -0.35, 0.82)) / np.linalg.norm((0.45, -0.35, 0.82)))      # faces turned from the key light go to cool grey, the roof stays white
    p.colour[form] = p.colour[form] * (1.0 - 0.30 * (1.0 - k)[:, None] * np.array((1.0, 0.93, 0.72)))
    p.light(amount=0.16, mask=~form)
    p.tint(shell & within, (0.58, 0.67, 0.88), 0.80)                                           # the room behind the pane is in shade: what is white in it stands out, and the light reads
    p.tint(p.part("Shroud"), (0.70, 0.77, 0.93), 0.55)
    back = p.part("Tray") & p.facing(FA.n, 0.5)                                                # the wall behind the board is the room's dark ground: the white parts stand off it
    p.tint(back, (0.50, 0.58, 0.76), 0.85)                                            # the room's own walls stand in shade
    p.edges(0.020, 0.30, mask=plastic | steel, colour=(1.0, 1.0, 1.0))
    p.edges(0.020, 0.18, mask=~(shell | plastic | steel | soft))
    jp.gloss(p, soft, (0.3, -0.8, 0.5), power=5.0, amount=0.22, colour=(1.0, 1.0, 1.0))

    # what is lit is painted lit
    lit = K.lit(p)
    p.colour[lit] = p.base[lit]
    K.jobs(p, c, "lit")
    neon = p.part("NeonA")
    p.add(neon, (0.92, 0.98, 1.0), 0.30 * (1.0 - jp.smooth(0.0, 0.03, np.where(np.isfinite(p.edge), p.edge, 1.0))))

    # and its light falls on what is near: freely inside, only a halo outside
    wall = ~(lit | p.part("Glass", "Vent*", "Pump_Cap"))
    inside = wall & (within | ~shell)
    blue = neon | p.part("Lit_Ram", "FanDisc")
    p.spill(blue, (0.32, 0.66, 1.0), radius=0.36, amount=0.62, onto=inside, points=900)
    p.spill(blue | p.part("Lit_Power"), (0.40, 0.72, 1.0), radius=0.09, amount=0.32, onto=wall & ~inside, points=900)
    p.spill(p.part("Vent_Front"), (0.40, 0.72, 1.0), radius=0.10, amount=0.30, onto=wall & shell & ~within, points=500, seed=6)
    K.glass(p, tint=(0.05, 0.065, 0.10), sky=(0.70, 0.84, 1.0))
