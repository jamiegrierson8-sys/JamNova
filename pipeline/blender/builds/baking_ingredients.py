"""Baking set A (C77): ingredients and mixtures.

One asset, thirteen modules and a small main mesh (one egg), sharing one texture. The kitchenware's
palette (cream, coral, teal) on kraft paper, white paper, grey pulp, butter and chocolate; chunky
and a little larger than life, to read in a hand one stud wide.

Each module is drawn standing on z = 0 with its placement point under the middle of its base, in
two rows (y = 0 and y = 4), three studs apart:

    front row (y = 0)                              back row (y = 4)
    x = 0   Main: Egg (lying along x)              x = 1.5   Flour (a kraft sack, rolled open)
    x = 3   EggCracked (two shells, white, yolk)   x = 4.5   Sugar (a paper bag and a scoop)
    x = 6   EggBox (open, six eggs)                x = 7.5   Milk (a gable carton)
    x = 9   Butter (on its wrapper, a slice cut)   x = 10.5  DoughBall
    x = 12  Chocolate (half out of its wrapper)    x = 13.5  CookieDough
    x = 15  ChocChips (a small bowl)               x = 16.5  BatterFill (fits KWAREA_Bowl at In_Bowl)
    x = 18  FlourPile                              x = 19.5  DoughFill  (fits KWAREA_Bowl at In_Bowl)

BatterFill and DoughFill follow the inside of the kitchenware mixing bowl (0.015 clear of its wall):
put their placement point on the bowl's In_Bowl point.
"""
import math
import sys

import numpy as np
from mathutils import Matrix, Vector

import props_v1 as H
from props_v1 import UP, Frame, box, chamfer, jp, kit, lathe, prism, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "baking", "baking-ingredients-v1", "BAKEA", 1.5
KRAFT, FLOUR, CREAM, CORAL, TEAL, SHELL, YOLK, BUTTER, CHOC, DOUGH, COOKIE, BATTER, PULP, PAPER, INK = (H.X[i] for i in range(15))

AT = dict(Egg=(0.0, 0.0), EggCracked=(3.0, 0.0), EggBox=(6.0, 0.0), Butter=(9.0, 0.0), Chocolate=(12.0, 0.0), ChocChips=(15.0, 0.0), FlourPile=(18.0, 0.0),
          Flour=(1.5, 4.0), Sugar=(4.5, 4.0), Milk=(7.5, 4.0), DoughBall=(10.5, 4.0), CookieDough=(13.5, 4.0), BatterFill=(16.5, 4.0), DoughFill=(19.5, 4.0))
PARTS = dict(EggCracked="Crack_*", EggBox="Box_*", Butter="Butter_*", Chocolate="Choc_*", ChocChips="Chips_*", FlourPile="Pile_*", Flour="Sack_*",
             Sugar="Sugar_*", Milk="Milk_*", DoughBall="Boule_*", CookieDough="Cookie_*", BatterFill="Batter_*", DoughFill="Knead_*")
FLOATING = 1                                                     # the egg: the main mesh is one solid, with nothing to touch (split in two it showed a seam)
MOVING = {label: dict(parts=[q], place=(AT[label][0], AT[label][1], 0.0)) for label, q in PARTS.items()}


def _at(label, dx=0.0, dy=0.0, z=0.0):
    return (AT[label][0] + dx, AT[label][1] + dy, z)


BUTTER_Y = 0.20                                                  # the block stands this far back on its wrapper
ATTACH = {
    "Grip_Egg": dict(at=_at("Egg", z=0.20), yaw=0.0, note="BAKEA (main mesh): the middle of the egg (0.56 long along x, 0.40 across)"),
    "Grip_Flour": dict(at=_at("Flour", z=0.70), yaw=0.0, note="BAKEA_Flour: the middle of the sack (1.14 x 0.74, 1.49 tall); its label faces -Y"),
    "Grip_Sugar": dict(at=_at("Sugar", z=0.48), yaw=0.0, note="BAKEA_Sugar: the middle of the bag (1.0 x 0.7, 0.94 tall; the scoop reaches 1.53); its label faces -Y"),
    "Grip_EggBox": dict(at=_at("EggBox", z=0.15), yaw=0.0, note="BAKEA_EggBox: the middle of the tray (1.5 x 1.0 x 0.30; the open lid stands behind, to 1.27)"),
    "Grip_Butter": dict(at=_at("Butter", -0.16, BUTTER_Y, 0.22), yaw=0.0, note="BAKEA_Butter: the middle of the block (0.92 x 0.54 x 0.41)"),
    "Grip_Milk": dict(at=_at("Milk", z=0.60), yaw=0.0, note="BAKEA_Milk: the middle of the carton (0.62 square, 1.47 tall); its mark faces -Y"),
    "Grip_Chocolate": dict(at=_at("Chocolate", 0.38, 0.0, 0.09), yaw=0.0, note="BAKEA_Chocolate: the middle of the wrapped half (the bar lies along x, bare squares at -x)"),
    "Grip_ChocChips": dict(at=_at("ChocChips", z=0.22), yaw=0.0, note="BAKEA_ChocChips: the middle of the bowl (0.94 across, 0.44 tall; chips to 0.64)"),
    "Grip_DoughBall": dict(at=_at("DoughBall", z=0.32), yaw=0.0, note="BAKEA_DoughBall: the middle of the ball (1.0 across, 0.64 tall)"),
    "Grip_CookieDough": dict(at=_at("CookieDough", z=0.26), yaw=0.0, note="BAKEA_CookieDough: the middle of the ball (0.66 across, 0.52 tall)"),
    "On_BatterFill": dict(at=_at("BatterFill", z=0.58), yaw=0.0, note="BAKEA_BatterFill: the top of the batter (1.4 across), where a whisk or spoon stands; the module's own "
                                                                      "placement point goes on KWAREA_Bowl's In_Bowl"),
    "On_DoughFill": dict(at=_at("DoughFill", z=0.72), yaw=0.0, note="BAKEA_DoughFill: the top of the dough; the module's own placement point goes on KWAREA_Bowl's In_Bowl"),
    "On_FlourPile": dict(at=_at("FlourPile", z=0.32), yaw=0.0, note="BAKEA_FlourPile: the top of the heap (1.2 across, its dusting 1.5), where dough is put down"),
}
INFO = dict(name="Baking: ingredients and mixtures", category="baking",
            notes="Thirteen modules and the main mesh (one egg), each its own mesh with its placement point under the middle of its base. "
                  "Sizes (w x d x h): Egg 0.56 x 0.40 x 0.40; EggCracked 1.25 x 0.75 x 0.35; EggBox 1.5 x 1.0 x 0.64 (1.27 with its open lid, 1.3 deep); "
                  "Butter 1.6 x 1.2 x 0.42; Chocolate 1.52 x 0.73 x 0.17 (its sleeve reaches 0.022 below the placement point); ChocChips 0.94 across x 0.64; FlourPile 1.5 across x 0.32 (the heap 1.2); Flour 1.2 x 0.82 x 1.49; "
                  "Sugar 1.03 x 0.73 x 1.53 with its scoop; Milk 0.62 x 0.62 x 1.47; DoughBall 1.0 across x 0.64; CookieDough 0.66 across x 0.52; "
                  "BatterFill 1.41 across x 0.58; DoughFill 1.3 across x 0.72 (both shaped to the inside of KWAREA_Bowl).",
            gameplay="Egg, EggCracked, Flour, Sugar, Butter, Milk, Chocolate, ChocChips (ingredients, held: Grip_*); DoughBall, CookieDough (mixtures, held or put down); "
                     "BatterFill, DoughFill (shown inside the mixing bowl: their placement point on KWAREA In_Bowl); FlourPile (on the worktop: On_FlourPile).",
            decorative="EggBox (its six eggs and open lid are fixed); the scoop in the sugar is fixed.")
VIEWS = [("front", (0.0, -1.0, 0.55)), ("front left", (-0.7, -1.0, 0.6)), ("back right", (0.7, 1.0, 0.7)), ("above", (0.0, -0.25, 1.0))]
WEIGHTS = {"Sack_Body": 1.25, "Sugar_Bag": 1.2, "Milk_Carton": 1.25, "Choc_Wrap": 1.3, "Choc_Sq": 1.2, "Egg_Shell": 1.3}

# the mixing bowl's inside, from its In_Bowl point (kitchenware_tools: the Bowl's inner profile less 0.13), 0.015 clear
BOWL = [(0.0, 0.0), (0.44, 0.0), (0.455, 0.02), (0.655, 0.27)]
BATTER_P = BOWL + [(0.705, 0.40), (0.69, 0.435), (0.56, 0.47), (0.30, 0.495), (0.0, 0.505)]
KNEAD_P = BOWL[:3] + [(0.60, 0.20), (0.64, 0.29), (0.63, 0.38), (0.56, 0.48), (0.44, 0.57), (0.27, 0.635), (0.10, 0.66), (0.0, 0.665)]
MOUND_P = [(0.415, 0.33), (0.38, 0.42), (0.26, 0.50), (0.12, 0.545), (0.0, 0.555)]              # the chips in their bowl
COOKIE_P = [(0.0, 0.0), (0.16, 0.0), (0.27, 0.05), (0.33, 0.17), (0.33, 0.30), (0.25, 0.44), (0.12, 0.51), (0.0, 0.52)]
SHELL_A = [(0.0, 0.0), (0.10, 0.012), (0.165, 0.06), (0.195, 0.15), (0.19, 0.25), (0.168, 0.25), (0.172, 0.15), (0.145, 0.07), (0.09, 0.035), (0.0, 0.025)]
SHELL_B = [(0.0, 0.0), (0.08, 0.02), (0.14, 0.08), (0.18, 0.18), (0.185, 0.26), (0.165, 0.26), (0.16, 0.18), (0.12, 0.09), (0.07, 0.045), (0.0, 0.03)]
EGGS = [(dx, dy) for dy in (-0.23, 0.23) for dx in (-0.47, 0.0, 0.47)]
CHIP_SPOTS = [(0.30, 0.3 + 2 * math.pi * k / 7) for k in range(7)] + [(0.15, 0.9 + 2 * math.pi * k / 4) for k in range(4)] + [(0.0, 0.0)]
COOKIE_SPOTS = [(2, 0.4), (2, 2.5), (2, 4.6), (3, 1.3), (3, 3.3), (3, 5.5), (4, 0.2), (4, 2.2), (4, 4.3), (5, 1.2), (5, 3.4), (5, 5.4), (6, 0.5), (6, 3.7)]
SQ_X, SQ_Y, SQ_PX, SQ_PY = -0.61, -0.22, 0.24, 0.22              # the chocolate's first square, and the pitch


def shell_matrix(profile, tilt, turn, at):
    """A half shell (drawn opening upwards at the origin) tipped over by `tilt` about y, turned about z, resting at `at`."""
    a = math.radians(tilt)
    low = min(-r * abs(math.sin(a)) + d * math.cos(a) for r, d in profile)
    return Matrix.Translation((at[0], at[1], 0.014 - low)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(a, 4, "Y")


SHELLS = {"A": shell_matrix(SHELL_A, -58.0, 30.0, _at("EggCracked", -0.44, 0.10)), "B": shell_matrix(SHELL_B, 52.0, -25.0, _at("EggCracked", 0.47, 0.08))}


# --------------------------------------------------------------------------- drawing helpers
def fa(y0):
    """The show side at y0: p(x, z, depth towards -Y)."""
    return Frame((0, y0, 0), (0, -1, 0))


def T(cell, z1, lo=0.40, hi=0.95, z0=0.0, top=0.10):
    """A cell toned over one module's own height (not the whole set's)."""
    return kit.tone(cell, z0, z1, lo, hi, top)


def rr(cx, cy, w, h, r, segs=3):
    return kit.rrect(cx, cy, w, h, r, segs)


def move(bm, m):
    for v in bm.verts:
        v.co = m @ v.co
    return bm


def lump(bm, cx, cy, amp, seed, z0=0.0, zw=0.2):
    """Kneaded, not turned: push a round solid in and out about its axis, more with height above z0."""
    for v in bm.verts:
        dx, dy, z = v.co.x - cx, v.co.y - cy, v.co.z
        w = min(max((z - z0) / zw, 0.0), 1.0)
        t = math.atan2(dy, dx) if dx * dx + dy * dy > 1e-9 else 0.0
        f = 1 + amp * w * (0.6 * math.sin(3 * t + seed) + 0.4 * math.sin(5 * t + 2.3 * seed + 5 * z))
        v.co.x, v.co.y = cx + dx * f, cy + dy * f
        if dx * dx + dy * dy > 1e-9:
            v.co.z = z * (1 + 0.5 * amp * w * math.sin(2 * t + 1.7 * seed))
    return bm


def egg(length, rad, n=7, k=0.16, base=0.0):
    """An egg on its blunt end: (radius, height) from the axis at the bottom to the axis at the top."""
    out = []
    for i in range(n + 1):
        t = math.pi * i / n
        out.append((max(rad * math.sin(t) * (1 + k * math.cos(t)), 0.0), base + length / 2 * (1 - math.cos(t))))
    out[0], out[-1] = (0.0, base), (0.0, base + length)
    return out


def height(profile, r):
    for (r0, z0), (r1, z1) in zip(profile, profile[1:]):
        if r0 != r1 and min(r0, r1) <= r <= max(r0, r1):
            return z0 + (z1 - z0) * (r - r0) / (r1 - r0)
    return profile[-1][1]


def jag(bm, above, sides=12, hi=0.035, lo=-0.025):
    """A broken edge: the rim of a turned shell, up and down by turns."""
    for v in bm.verts:
        if v.co.z > above:
            k = round(math.atan2(v.co.y, v.co.x) / (2 * math.pi / sides))
            v.co.z += hi if k % 2 else lo
    return bm


def cookie_spot(i, a):
    """A point on the cookie dough's surface and the way out of it there."""
    r, z = COOKIE_P[i]
    n = Vector((math.cos(a) * r / 0.33 ** 2, math.sin(a) * r / 0.33 ** 2, (z - 0.26) / 0.26 ** 2)).normalized()
    return Vector((AT["CookieDough"][0] + r * math.cos(a), AT["CookieDough"][1] + r * math.sin(a), z)), n, (-math.sin(a), math.cos(a), 0.0)


def make():
    c = H.Asset(MOD)
    add = c.add

    # ---------------------------------------------------------------- Main: one egg, lying along x
    x, y = AT["Egg"]
    prof = egg(0.56, 0.20, n=10, k=0.24, base=-0.28)
    lie = Matrix.Translation((x, y, 0.20)) @ Matrix.Rotation(math.radians(90), 4, "Y")
    add("Egg_Shell", T(SHELL, 0.40, 0.45, 0.95), move(lathe(UP, 0.0, 0.0, prof, sides=16), lie))      # one closed solid, alone in the main mesh: FLOATING

    # ---------------------------------------------------------------- EggCracked: the white, the yolk, two half shells
    x, y = AT["EggCracked"]
    blob = []
    for k in range(24):
        t = 2 * math.pi * k / 24
        r = 0.40 + 0.05 * math.cos(2 * t) + 0.03 * math.sin(5 * t + 1.0) + 0.025 * math.sin(3 * t)
        blob.append((x + 0.02 + 1.15 * r * math.cos(t), y - 0.05 + 0.9 * r * math.sin(t)))
    add("Crack_White", T(FLOUR, 0.1, 0.80, 0.98), chamfer(prism(UP, blob, 0.0, 0.045), width=0.02))
    add("Crack_Yolk", T(YOLK, 0.15, 0.55, 0.98), lathe(UP, x + 0.03, y - 0.07, [(0.15, 0.03), (0.145, 0.075), (0.10, 0.125), (0.0, 0.145)], sides=12))
    for key, prof, rim in (("A", SHELL_A, 0.2), ("B", SHELL_B, 0.21)):
        add(f"Crack_Shell{key}", T(SHELL, 0.35, 0.50, 0.95), move(jag(lathe(UP, 0.0, 0.0, prof, sides=12), rim), SHELLS[key]))

    # ---------------------------------------------------------------- EggBox: a pulp tray of six, its lid standing open behind
    x, y = AT["EggBox"]
    pulp = T(PULP, 0.7, 0.40, 0.92)
    add("Box_Tray", pulp, kit.loft(UP, [(rr(x, y, 1.40, 0.90, 0.10), 0.0), (rr(x, y, 1.50, 1.00, 0.12), 0.24), (rr(x, y, 1.50, 1.00, 0.12), 0.30)]))
    for dx, dy in EGGS:
        add("Box_Egg", T(SHELL, 0.64, 0.50, 0.95, z0=0.25), lathe(UP, x + dx, y + dy, egg(0.50, 0.185, n=6, base=0.14)[2:], sides=10))
    for s in (-1, 1):
        add("Box_Peg", pulp, lathe(UP, x + s * 0.235, y, [(0.085, 0.29), (0.045, 0.46), (0.0, 0.48)], sides=6))
    lid = Frame((x, y + 0.49, 0.285), (0.0, 0.9848, -0.1736), up=(0.0, 0.1736, 0.9848))      # hinged along the back, thrown 100 degrees open
    add("Box_Lid", T(PULP, 1.3, 0.40, 0.92), kit.loft(lid, [(rr(0, 0.5, 1.30, 0.80, 0.08), 0.28), (rr(0, 0.5, 1.40, 0.90, 0.10), 0.0), (rr(0, 0.5, 1.50, 1.00, 0.12), 0.0),
                                                           (rr(0, 0.5, 1.46, 0.96, 0.12), 0.26), (rr(0, 0.5, 1.36, 0.86, 0.10), 0.32)]))

    # ---------------------------------------------------------------- Butter: a block on its opened wrapper, a slice leaning on the cut end
    x, y = AT["Butter"]
    by = y + BUTTER_Y
    paper = T(CREAM, 0.4, 0.70, 0.98)
    add("Butter_Wrap", paper, prism(UP, rr(x, y, 1.50, 1.10, 0.05), 0.0, 0.022))
    add("Butter_FlapB", paper, move(box(-0.75, 0.75, 0.0, 0.34, -0.011, 0.011, e=0.0), Matrix.Translation((x, y + 0.535, 0.011)) @ Matrix.Rotation(math.radians(72), 4, "X")))
    add("Butter_FlapL", paper, move(box(-0.30, 0.0, -0.52, 0.52, -0.011, 0.011, e=0.0), Matrix.Translation((x - 0.74, y, 0.011)) @ Matrix.Rotation(math.radians(65), 4, "Y")))
    add("Butter_Block", T(BUTTER, 0.42, 0.50, 0.95), chamfer(box(x - 0.62, x + 0.30, by - 0.27, by + 0.27, 0.012, 0.42, e=0.0), width=0.03))
    add("Butter_Slice", T(BUTTER, 0.42, 0.55, 0.98), move(chamfer(box(-0.045, 0.045, -0.27, 0.27, 0.0, 0.40, e=0.0), width=0.02),
                                                          Matrix.Translation((x + 0.47, by, 0.03)) @ Matrix.Rotation(math.radians(-20), 4, "Y")))

    # ---------------------------------------------------------------- Chocolate: squares at -x, foil, then the paper sleeve
    x, y = AT["Chocolate"]
    choc = T(CHOC, 0.17, 0.50, 0.95)
    add("Choc_Bar", choc, box(x - 0.74, x + 0.70, y - 0.33, y + 0.33, 0.0, 0.075, e=0.0))
    for i in range(3):
        for j in range(3):
            cx, cy = x + SQ_X + i * SQ_PX, y + SQ_Y + j * SQ_PY
            add("Choc_Sq", choc, chamfer(box(cx - 0.10, cx + 0.10, cy - 0.095, cy + 0.095, 0.06, 0.135, e=0.0), width=0.022))
    add("Choc_Foil", T(H.GOLD, 0.17, 0.55, 0.98), box(x - 0.14, x + 0.10, y - 0.345, y + 0.345, -0.011, 0.15, e=0.0))
    add("Choc_Wrap", T(CORAL, 0.17, 0.55, 0.95), chamfer(box(x - 0.02, x + 0.78, y - 0.365, y + 0.365, -0.022, 0.17, e=0.0), width=0.015))
    c.picture("colour", "Choc_Wrap", UP, x + 0.42, y, 0.52, 0.52, "choc")

    # ---------------------------------------------------------------- ChocChips: a small bowl, heaped
    x, y = AT["ChocChips"]
    add("Chips_Bowl", T(TEAL, 0.44, 0.45, 0.95), lathe(UP, x, y, [(0.0, 0.0), (0.25, 0.0), (0.28, 0.03), (0.27, 0.06), (0.42, 0.26), (0.47, 0.40), (0.47, 0.44), (0.435, 0.44),
                                                                 (0.41, 0.36), (0.30, 0.20), (0.0, 0.16)], sides=18))
    add("Chips_Mound", T(CHOC, 0.6, 0.35, 0.80, z0=0.3), lathe(UP, x, y, MOUND_P, sides=14))
    for r, a in CHIP_SPOTS:
        h = height(MOUND_P, r) if r else 0.555
        add("Chips_Chip", T(CHOC, 0.65, 0.55, 0.98, z0=0.3), lathe(UP, x + r * math.cos(a), y + r * math.sin(a), [(0.062, h - 0.02), (0.048, h + 0.03), (0.014, h + 0.07), (0.0, h + 0.085)],
                                                                 sides=6))

    # ---------------------------------------------------------------- FlourPile: a low heap for the worktop
    x, y = AT["FlourPile"]
    spilt = []
    for k in range(30):
        t = 2 * math.pi * k / 30
        r = 0.68 + 0.06 * math.sin(3 * t + 0.4) + 0.04 * math.sin(5 * t + 2.0)
        spilt.append((x + r * math.cos(t), y + 0.92 * r * math.sin(t)))
    add("Pile_Dust", T(FLOUR, 0.05, 0.80, 0.90), prism(UP, spilt, 0.0, 0.014))
    add("Pile_Body", T(FLOUR, 0.32, 0.80, 0.99), lump(lathe(UP, x, y, [(0.0, 0.006), (0.56, 0.006), (0.60, 0.012), (0.56, 0.05), (0.47, 0.12), (0.35, 0.20), (0.22, 0.27), (0.10, 0.31), (0.0, 0.32)], sides=24),
                                                      x, y, 0.09, 1.3, z0=-1.0, zw=0.5))

    # ---------------------------------------------------------------- Flour: a kraft sack, its top rolled open
    x, y = AT["Flour"]
    add("Sack_Body", T(KRAFT, 1.45, 0.45, 0.95), kit.loft(UP, [(rr(x, y, 1.00, 0.60, 0.06), 0.0), (rr(x, y, 1.08, 0.68, 0.08), 0.05), (rr(x, y, 1.14, 0.74, 0.10), 0.55),
                                                               (rr(x, y, 1.10, 0.70, 0.09), 1.02), (rr(x, y, 1.04, 0.66, 0.08), 1.19), (rr(x, y, 1.13, 0.75, 0.12), 1.20),
                                                               (rr(x, y, 1.18, 0.80, 0.14), 1.245), (rr(x, y, 1.18, 0.80, 0.14), 1.30), (rr(x, y, 1.13, 0.75, 0.12), 1.35),
                                                               (rr(x, y, 1.05, 0.67, 0.09), 1.36), (rr(x, y, 0.98, 0.60, 0.07), 1.32), (rr(x, y, 0.96, 0.58, 0.06), 1.24)]))
    add("Sack_Flour", T(FLOUR, 1.5, 0.75, 0.99, z0=1.2), kit.loft(UP, [(rr(x, y, 0.97, 0.59, 0.06), 1.25), (rr(x, y, 0.94, 0.56, 0.15), 1.33), (rr(x, y, 0.82, 0.47, 0.19), 1.40),
                                                                       (rr(x, y, 0.60, 0.33, 0.15), 1.455), (rr(x, y, 0.32, 0.17, 0.08), 1.485), (rr(x, y, 0.10, 0.06, 0.028), 1.495)]))
    c.picture("colour", "Sack_Body", fa(y), x, 0.72, 0.66, 0.66, "wheat", cos=0.3)

    # ---------------------------------------------------------------- Sugar: a white paper bag, its top folded down, a scoop standing in it
    x, y = AT["Sugar"]
    add("Sugar_Bag", T(PAPER, 0.95, 0.50, 0.97), kit.loft(UP, [(rr(x, y, 0.86, 0.56, 0.06), 0.0), (rr(x, y, 0.94, 0.64, 0.08), 0.05), (rr(x, y, 1.00, 0.70, 0.10), 0.45),
                                                               (rr(x, y, 0.96, 0.66, 0.09), 0.72), (rr(x, y, 1.03, 0.73, 0.11), 0.72), (rr(x, y, 1.03, 0.73, 0.11), 0.94),
                                                               (rr(x, y, 0.86, 0.56, 0.06), 0.94), (rr(x, y, 0.86, 0.56, 0.06), 0.84)]))
    add("Sugar_Mound", T(FLOUR, 1.06, 0.80, 0.99, z0=0.8), kit.loft(UP, [(rr(x, y, 0.87, 0.57, 0.06), 0.85), (rr(x, y, 0.84, 0.54, 0.14), 0.94), (rr(x, y, 0.72, 0.44, 0.18), 1.00),
                                                                         (rr(x, y, 0.50, 0.29, 0.13), 1.045), (rr(x, y, 0.24, 0.13, 0.06), 1.065), (rr(x, y, 0.08, 0.05, 0.022), 1.07)]))
    aim = Vector((0.42, -0.10, 0.52)).normalized()
    o = Vector((x + 0.02, y, 1.02))
    steel = T(H.STEEL, 1.5, 0.45, 1.0)
    cup = Frame(tuple(o), tuple(-aim), up=tuple(Vector((0.0, 1.0, 0.0)).cross(aim).normalized()))
    add("Sugar_Scoop", steel, lathe(cup, 0, 0, [(0.0, -0.14), (0.15, -0.14), (0.17, -0.11), (0.17, 0.16), (0.145, 0.16), (0.145, -0.10), (0.0, -0.11)], sides=12))
    add("Sugar_Neck", steel, v1.rod(tuple(o + aim * 0.12), tuple(o + aim * 0.36), 0.035, sides=8))
    add("Sugar_Grip", T(H.PINE, 1.5, 0.55, 0.92, z0=1.1), v1.rod(tuple(o + aim * 0.32), tuple(o + aim * 0.66), 0.065, sides=8))
    c.picture("colour", "Sugar_Bag", fa(y), x, 0.38, 0.50, 0.50, "cubes", cos=0.3)

    # ---------------------------------------------------------------- Milk: a gable carton with a screw cap
    x, y = AT["Milk"]
    add("Milk_Carton", T(PAPER, 1.47, 0.50, 0.98), kit.loft(UP, [(rr(x, y, 0.58, 0.58, 0.05), 0.0), (rr(x, y, 0.62, 0.62, 0.06), 0.03), (rr(x, y, 0.62, 0.62, 0.06), 1.10),
                                                                 (rr(x, y, 0.62, 0.06, 0.025), 1.36), (rr(x, y, 0.62, 0.06, 0.025), 1.47)]))
    slope = Frame((x, y - 0.17 + 0.0068, 1.23 - 0.0073), (0.0, -0.680, 0.733), up=(0.0, 0.733, 0.680))
    add("Milk_Cap", T(CORAL, 1.47, 0.55, 0.95, z0=1.1), lathe(slope, 0, 0, [(0.105, 0.0), (0.105, 0.07), (0.085, 0.09), (0.0, 0.09)], sides=10))
    c.picture("colour", "Milk_Carton", fa(y), x, 0.66, 0.44, 0.44, "drop", cos=0.5)

    # ---------------------------------------------------------------- DoughBall: bread dough, floured
    x, y = AT["DoughBall"]
    add("Boule_Body", T(DOUGH, 0.64, 0.40, 0.80), lump(lathe(UP, x, y, [(0.0, 0.0), (0.30, 0.0), (0.42, 0.06), (0.49, 0.17), (0.50, 0.29), (0.46, 0.42), (0.37, 0.53), (0.24, 0.60), (0.10, 0.635), (0.0, 0.64)],
                                                             sides=18), x, y, 0.06, 0.6, z0=0.03))
    add("Boule_Fold", T(DOUGH, 0.64, 0.40, 0.80), lathe(UP, x - 0.10, y + 0.06, [(0.33, 0.40), (0.32, 0.50), (0.26, 0.59), (0.15, 0.655), (0.05, 0.68), (0.0, 0.685)], sides=14))

    # ---------------------------------------------------------------- CookieDough: a ball studded with chips
    x, y = AT["CookieDough"]
    add("Cookie_Body", T(COOKIE, 0.52, 0.50, 0.97), lump(lathe(UP, x, y, COOKIE_P, sides=14), x, y, 0.035, 2.1, z0=0.03))
    for i, a in COOKIE_SPOTS[::1]:
        if (i, a) in COOKIE_SPOTS[1::2] and i in (2, 6):          # (some are only painted)
            continue
        at, n, up = cookie_spot(i, a)
        add("Cookie_Chip", T(CHOC, 0.6, 0.55, 0.98), lathe(Frame(tuple(at - n * 0.035), tuple(n), up=up), 0, 0, [(0.075, 0.0), (0.066, 0.05), (0.036, 0.078), (0.0, 0.082)], sides=6))

    # ---------------------------------------------------------------- BatterFill and DoughFill: the mixing bowl's contents
    x, y = AT["BatterFill"]
    add("Batter_Body", T(BATTER, 0.58, 0.50, 0.97), lathe(UP, x, y, BATTER_P, sides=20))
    add("Batter_Peak", T(BATTER, 0.58, 0.50, 0.97), lathe(UP, x, y, [(0.15, 0.485), (0.12, 0.525), (0.045, 0.565), (0.0, 0.58)], sides=12))      # where the spoon left it
    x, y = AT["DoughFill"]
    add("Knead_Body", T(DOUGH, 0.66, 0.40, 0.80), lump(lathe(UP, x, y, KNEAD_P, sides=20), x, y, 0.055, 4.0, z0=0.22))
    add("Knead_Fold", T(DOUGH, 0.66, 0.40, 0.80), lathe(UP, x + 0.14, y - 0.08, [(0.37, 0.42), (0.36, 0.52), (0.30, 0.61), (0.18, 0.68), (0.06, 0.71), (0.0, 0.715)], sides=14))
    return c.done()


# --------------------------------------------------------------------------- painting
def mirror(p, mask):
    """Polished steel, painted by what it mirrors (as the kitchenware's)."""
    if not mask.any():
        return
    n = p.N[mask]
    nz = n[:, 2]

    def step(a, b, v):
        t = np.clip((v - a) / (b - a), 0, 1)
        return t * t * (3 - 2 * t)
    sky, horizon, ground = np.array([0.90, 0.93, 0.97]), np.array([0.36, 0.39, 0.45]), np.array([0.68, 0.67, 0.67])
    col = horizon[None, :] + (sky - horizon)[None, :] * step(-0.02, 0.35, nz)[:, None] + (ground - horizon)[None, :] * step(0.12, 0.55, -nz)[:, None]
    band = 0.5 + 0.5 * np.cos(2 * np.arctan2(n[:, 1], n[:, 0]) - 0.9)
    upright = (1 - step(0.15, 0.5, np.abs(nz))) * 0.85
    col = col * (1 - upright)[:, None] + (horizon[None, :] + (sky - horizon)[None, :] * band[:, None]) * upright[:, None]
    p.colour[mask] = np.clip(col, 0, 1)


def gloss(p, mask, amount=0.45, power=9.0, light=(-0.45, -0.62, 0.64)):
    """One soft highlight where the surface faces the window."""
    if not mask.any():
        return
    l = np.array(light) / np.linalg.norm(light)
    s = np.clip(p.N[mask] @ l, 0, 1) ** power
    p.colour[mask] = 1 - (1 - p.colour[mask]) * (1 - amount * s)[:, None]


def form(p, mask, shadow, amount, lo=-0.4, hi=0.9, light=(-0.45, -0.62, 0.64)):
    """Painted light on a matt heap: its colour towards `shadow` where it turns from the window
    (fully where the surface meets the light at `lo` or less, not at all at `hi` or more)."""
    if not mask.any():
        return
    l = np.array(light) / np.linalg.norm(light)
    w = np.clip((hi - p.N[mask] @ l) / (hi - lo), 0, 1) * amount
    p.colour[mask] = p.colour[mask] * (1 - w)[:, None] + np.array(shadow)[None, :] * w[:, None]


def mottle(p, mask, size, seed, amount):
    if mask.any():
        p.colour[mask] = np.clip(p.colour[mask] * (1 - amount + 2 * amount * jp.noise(p.P[mask], size, seed))[:, None], 0, 1)


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    nx, ny, nz = p.N[..., 0], p.N[..., 1], p.N[..., 2]
    up = nz > 0.5
    M = lambda *names: H.part(p, *names)      # noqa: E731
    cream, coral, teal, ink, white = (0.97, 0.93, 0.82), (0.90, 0.33, 0.25), (0.20, 0.62, 0.62), (0.16, 0.15, 0.18), (0.99, 0.98, 0.95)
    brown, deep = (0.36, 0.20, 0.12), (0.22, 0.12, 0.07)

    def polar(label):
        cx, cy = AT[label]
        ex, ey = x - cx, y - cy
        r = np.hypot(ex, ey)
        return r, (nx * ex + ny * ey) / np.maximum(r, 1e-6), np.arctan2(ey, ex)

    def ell(a, b, ca, cb, ra, rb):
        return ((a - ca) / ra) ** 2 + ((b - cb) / rb) ** 2 < 1.0

    # the egg, and the eggs in their box: two of the six are pale
    ex, ey = AT["EggBox"]
    eggs = M("Box_Egg")
    for dx, dy in (EGGS[2], EGGS[3]):
        p.tint(eggs & (np.hypot(x - ex - dx, y - ey - dy) < 0.22), (0.98, 0.94, 0.86), 0.75)

    # the egg box: grey pulp, a dark socket under each egg, a cream label with three eggs on its front
    tray, lid = M("Box_Tray"), M("Box_Lid")
    mottle(p, tray | lid | M("Box_Peg"), 0.05, 2, 0.05)
    for dx, dy in EGGS:
        p.tint(tray & up & (z > 0.29) & (np.hypot(x - ex - dx, y - ey - dy) < 0.225), (0.24, 0.28, 0.34), 0.50)
    front = tray & (ny < -0.6) & (z > 0.06) & (z < 0.21)
    p.fill(front & (np.abs(x - ex) < 0.44), cream)
    for k, col in ((-1, coral), (0, (0.93, 0.66, 0.16)), (1, coral)):
        p.fill(front & ell(x, z, ex + 0.24 * k, 0.135, 0.05, 0.058), col)
    p.tint(lid & (ny < -0.3), (0.30, 0.34, 0.40), 0.22)                # the hollow of the lid

    # the cracked egg: shells white inside, a glossy white, a yolk
    for key in ("A", "B"):
        cc = SHELLS[key] @ Vector((0.0, 0.0, 0.16))
        sh = M(f"Crack_Shell{key}")
        inside = ((x - cc.x) * nx + (y - cc.y) * ny + (z - cc.z) * nz) < 0.0
        p.fill(sh & inside, (0.98, 0.96, 0.90))
    cx, cy = AT["EggCracked"]
    wh = M("Crack_White")
    p.fill(wh, (0.97, 0.97, 0.93))
    p.tint(wh & up & (np.hypot(x - cx - 0.03, y - cy + 0.07) < 0.24), (1.0, 0.93, 0.66), 0.22)

    # butter: scored on top, paler where it is cut; parchment with a coral line and striped flaps
    cx, cy = AT["Butter"]
    block, slab = M("Butter_Block"), M("Butter_Slice")
    for k in range(1, 5):
        p.tint(block & up & (np.abs(x - (cx - 0.62 + 0.184 * k)) < 0.008), (0.80, 0.56, 0.12), 0.45)
    p.tint(block & (nx > 0.7), (1.0, 0.96, 0.72), 0.45)
    p.tint(slab & (np.abs(nx) > 0.5), (1.0, 0.96, 0.72), 0.45)
    wrap, fb, fl = M("Butter_Wrap"), M("Butter_FlapB"), M("Butter_FlapL")
    p.fill(wrap | fb | fl, (0.97, 0.95, 0.89))
    ax, ay = np.abs(x - cx), np.abs(y - cy)
    p.fill(wrap & up & (((ax > 0.64) & (ax < 0.68) & (ay < 0.48)) | ((ay > 0.44) & (ay < 0.48) & (ax < 0.68))), coral)
    p.fill(fb & (ny > 0.3) & (np.mod((x + z) / 0.14, 1.0) < 0.5), coral)
    p.fill(fl & (nx < -0.3) & (np.mod((y + z) / 0.14, 1.0) < 0.5), coral)
    p.fill(fb & (ny < -0.3) & (z > 0.25) & (z < 0.285), coral)
    p.fill(fl & (nx > 0.3) & (z > 0.20) & (z < 0.235), coral)

    # chocolate: an inset line on each square; crinkled foil; a coral sleeve with a cream end and a teal line
    cx, cy = AT["Chocolate"]
    sq = M("Choc_Sq") & (nz > 0.9)
    du = np.abs(np.mod(x - (cx + SQ_X) + SQ_PX / 2, SQ_PX) - SQ_PX / 2)
    dv = np.abs(np.mod(y - (cy + SQ_Y) + SQ_PY / 2, SQ_PY) - SQ_PY / 2)
    edge = np.maximum(du - 0.052, dv - 0.047)
    p.tint(sq & (edge > -0.014) & (edge < 0.0), (0.66, 0.42, 0.26), 0.55)
    foil = M("Choc_Foil")
    if foil.any():
        p.colour[foil] = np.clip(p.colour[foil] * (0.90 + 0.16 * np.sin(y[foil] * 70.0 + 3.0 * np.sin(x[foil] * 40.0)))[:, None], 0, 1)
    sleeve = M("Choc_Wrap")
    p.fill(sleeve & (x < cx + 0.08), cream)
    p.fill(sleeve & (x > cx + 0.10) & (x < cx + 0.125), teal)
    p.fill(sleeve & (x > cx + 0.715) & (x < cx + 0.74), cream)

    # the bowl of chips: teal outside with a cream band, cream inside; painted chips between the modelled ones
    r, out, ang = polar("ChocChips")
    cx, cy = AT["ChocChips"]
    bowl = M("Chips_Bowl")
    p.fill(bowl & ((out < -0.2) | (z > 0.435) | (up & (z > 0.1))), cream)
    p.fill(bowl & (out > 0.3) & (z > 0.31) & (z < 0.35), cream)
    mound = M("Chips_Mound")
    p.fill(mound, deep)
    for i in range(30):
        rr_, a = 0.40 * math.sqrt((i + 0.5) / 30), i * 2.39996
        d = np.hypot(x - cx - rr_ * math.cos(a), y - cy - rr_ * math.sin(a))
        p.fill(mound & (d < 0.045), brown)
        p.fill(mound & (d < 0.014), (0.52, 0.32, 0.20))

    # flour: the sack's bands, creases and paler roll; the heaps
    cx, cy = AT["Flour"]
    sack = M("Sack_Body")
    wall = sack & (z < 1.19) & (nz < 0.5)
    p.fill(wall & (z > 0.10) & (z < 0.24), teal)
    p.fill(wall & (z > 0.27) & (z < 0.295), coral)
    p.tint(wall & (np.abs(nx) > 0.7) & (np.abs(y - cy) < 0.012), (0.42, 0.28, 0.14), 0.40)
    for s in (-1, 1):                                                 # a fold running up from each side crease
        p.tint(wall & (np.abs(nx) > 0.7) & (z > 0.80) & (np.abs((y - cy) - s * (z - 0.80) * 0.45) < 0.010), (0.42, 0.28, 0.14), 0.30)
    back = wall & (ny > 0.7)
    d = np.hypot(x - cx, z - 0.72)
    p.fill(back & (d < 0.22), teal)
    p.fill(back & (d < 0.16), cream)
    p.tint(sack & (z > 1.195), (1.0, 0.92, 0.76), 0.40)
    p.tint(sack & (z > 1.21) & (np.abs(x - cx) < 0.495) & (np.abs(y - cy) < 0.305), (0.55, 0.38, 0.20), 0.25)
    mottle(p, M("Sack_Flour", "Pile_Body", "Pile_Dust"), 0.09, 4, 0.025)
    form(p, M("Sack_Flour"), (0.70, 0.75, 0.84), 0.60, lo=0.0, hi=0.9)
    form(p, M("Pile_Body"), (0.68, 0.73, 0.83), 0.72, lo=0.25, hi=0.88)
    dust = M("Pile_Dust")
    if dust.any():                                                    # sifted: paler specks on a greyer film
        f = jp.noise(p.P[dust], 0.05, 8)
        p.colour[dust] = np.array([0.72, 0.75, 0.82])[None, :] + np.clip((f - 0.45) / 0.3, 0, 1)[:, None] * np.array([0.12, 0.11, 0.08])[None, :]

    # sugar: a white bag with coral stripes and a coral fold; sparkling sugar
    cx, cy = AT["Sugar"]
    bag = M("Sugar_Bag")
    wall = bag & (z < 0.72) & (nz < 0.5) & (z > 0.06)
    p.fill(wall & (np.abs(ny) >= np.abs(nx)) & (np.mod((x - cx) / 0.20 + 0.15, 1.0) < 0.30), coral)
    p.fill(wall & (np.abs(nx) > np.abs(ny)) & (np.mod((y - cy) / 0.20 + 0.15, 1.0) < 0.30), coral)
    p.fill(bag & (z > 0.715), coral)
    p.fill(bag & (z > 0.80) & (np.abs(x - cx) < 0.436) & (np.abs(y - cy) < 0.286), (0.97, 0.97, 0.98))
    sugar = M("Sugar_Mound")
    if sugar.any():
        f = jp.noise(p.P[sugar], 0.03, 3)
        p.colour[sugar] = np.clip(np.array([0.99, 0.99, 0.98])[None, :] * np.where(f > 0.74, 0.86, np.where(f < 0.22, 0.93, 1.0))[:, None], 0, 1)
    H.wood(p, M("Sugar_Grip"), axis=0, seed=3, lines=3.0, strength=0.35)
    mirror(p, M("Sugar_Scoop", "Sugar_Neck"))
    form(p, M("Sugar_Mound"), (0.72, 0.78, 0.88), 0.45, lo=0.1, hi=0.9)

    # milk: a white carton, teal foot and gable, cow spots
    cx, cy = AT["Milk"]
    carton = M("Milk_Carton")
    p.fill(carton & (z < 0.16), teal)
    p.fill(carton & (z > 1.105) & (z < 1.365), teal)
    body = carton & (z > 0.19) & (z < 1.07)
    spots = [(-0.13, 0.42, 0.12, 0.10), (-0.05, 0.48, 0.09, 0.12), (0.15, 0.74, 0.10, 0.14), (0.10, 0.84, 0.12, 0.08), (-0.14, 0.97, 0.11, 0.07), (0.19, 0.30, 0.07, 0.06)]
    for ca, cz, ra, rb in spots:
        p.fill(body & (np.abs(nx) > 0.7) & ell((y - cy) * np.sign(nx), z, ca, cz, ra, rb), ink)
        p.fill(body & (ny > 0.7) & ell(x - cx, z, -ca, cz, ra, rb), ink)
    for ca, cz, ra, rb in ((-0.20, 0.99, 0.10, 0.07), (-0.24, 0.92, 0.06, 0.08), (0.21, 0.30, 0.09, 0.07), (0.25, 0.37, 0.05, 0.07)):
        p.fill(body & (ny < -0.7) & ell(x - cx, z, ca, cz, ra, rb), ink)

    # dough: a dusting of flour on top, a fold
    for label, part, top, seed in (("DoughBall", "Boule_*", 0.64, 7), ("DoughFill", "Knead_*", 0.66, 11)):
        cx, cy = AT[label]
        dough = M(part)
        if dough.any():
            f = jp.noise(p.P[dough], 0.10, seed)
            w = np.clip((nz[dough] - 0.45) / 0.45, 0, 1) * (0.30 + 0.30 * np.clip((f - 0.30) / 0.4, 0, 1))
            p.colour[dough] = p.colour[dough] * (1 - w)[:, None] + np.array(white)[None, :] * w[:, None]
        fold = np.abs((y - cy) - 0.05 - 0.10 * np.sin((x - cx) * 5.0 + seed)) < 0.012
        p.tint(dough & fold & (z > top * 0.62) & (np.abs(x - cx) < 0.36), (0.66, 0.50, 0.32), 0.50)

    form(p, M("Boule_*", "Knead_*"), (0.70, 0.52, 0.34), 0.55, lo=-0.4, hi=0.9)

    # cookie dough: painted chips between the modelled ones, a little brown sugar
    cookie = M("Cookie_Body")
    if cookie.any():
        f = jp.noise(p.P[cookie], 0.03, 5)
        p.colour[cookie] = np.clip(p.colour[cookie] * np.where(f > 0.80, 0.86, 1.0)[:, None], 0, 1)
    for i, a in COOKIE_SPOTS:
        at, n, _ = cookie_spot(i, a + 0.9)
        p.fill(cookie & ((x - at.x) ** 2 + (y - at.y) ** 2 + (z - at.z) ** 2 < 0.042 ** 2), deep)

    # batter: a spiral left by the spoon
    r, out, ang = polar("BatterFill")
    batter = M("Batter_*")
    top = batter & (nz > 0.3) & (z > 0.38) & (r < 0.64)
    s = np.mod(r / 0.16 - ang / (2 * math.pi), 1.0)
    p.tint(top & (s < 0.42), (1.0, 0.95, 0.76), 0.55)
    p.tint(top & (s > 0.42) & (s < 0.56), (0.78, 0.54, 0.22), 0.40)
    p.tint(batter & (nz > 0.3) & (r > 0.66), (0.78, 0.54, 0.22), 0.30)

    H.jobs(p, c, "colour")
    H.shade(p, occlusion=0.70, light=0.16, edge=0.10)
    gloss(p, M("Egg_Shell", "Box_Egg", "Crack_ShellA", "Crack_ShellB", "Butter_Block", "Butter_Slice", "Chips_Bowl", "Milk_Carton", "Milk_Cap", "Batter_Body", "Batter_Peak", "Choc_Wrap"), amount=0.40)
    gloss(p, M("Crack_Yolk", "Crack_White", "Choc_Sq", "Choc_Bar", "Chips_Chip", "Cookie_Chip", "Choc_Foil"), amount=0.65, power=10.0)
    p.edges(0.02, 0.25, mask=M("Sugar_Scoop"))
