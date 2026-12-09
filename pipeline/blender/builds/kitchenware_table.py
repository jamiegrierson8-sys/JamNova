"""Kitchenware set B (C77): tableware, storage and small appliances.

One asset, sixteen modules and a small main mesh, sharing one texture. Warm cream enamel and china
with coral-red trim, a little teal, pale wood, steel painted by what it mirrors; chunky and a
little larger than life so each thing reads from 15 studs in a hand one stud wide.

Each module is drawn standing on z = 0 with its placement point under the middle of its base, in
two rows (y = 0 and y = 4), three studs apart:

    front row (y = 0)                         back row (y = 4)
    x = 0   Main: salt and pepper on a tray   x = 1.5   Container (a storage tub)
    x = 3   Plate                             x = 4.5   ContainerLid
    x = 6   PlateStack                        x = 7.5   Mixer (stand mixer; its head points to -x)
    x = 9   ServingDish                       x = 10.5  MixerBowl
    x = 12  Mug                               x = 13.5  Blender (the base)
    x = 15  CupSaucer                         x = 16.5  BlenderJug (+ BlenderJugGlass, its see-through wall)
    x = 18  Glass (see-through)               x = 19.5  Toaster
    x = 21  Jar (a canister with a cork)      x = 22.5  Kettle

Things that come apart are separate modules whose placement points meet an ATTACH point: the
MixerBowl stands on ATTACH["Bowl"], the BlenderJug on ATTACH["Jug"], the ContainerLid on
ATTACH["Lid"].
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import UP, Frame, box, chamfer, jp, kit, lathe, prism, rect, ring, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "kitchenware", "kitchenware-table-v1", "KWAREB", 2.3
CREAM, CORAL, TEAL, AQUA, FROST, CORK, TOAST, CRUST, INK = (H.X[i] for i in range(9))
GLASS = 0.45

AT = dict(Main=(0.0, 0.0), Plate=(3.0, 0.0), PlateStack=(6.0, 0.0), ServingDish=(9.0, 0.0), Mug=(12.0, 0.0), CupSaucer=(15.0, 0.0), Glass=(18.0, 0.0),
          Jar=(21.0, 0.0), Container=(1.5, 4.0), ContainerLid=(4.5, 4.0), Mixer=(7.5, 4.0), MixerBowl=(10.5, 4.0), Blender=(13.5, 4.0),
          BlenderJug=(16.5, 4.0), Toaster=(19.5, 4.0), Kettle=(22.5, 4.0))
PARTS = dict(Plate="Plate_*", PlateStack="Stack_*", ServingDish="Dish_*", Mug="Mug_*", CupSaucer="Cup_*", Glass="Tumbler_*", Jar="Jar_*",
             Container="Tub_*", ContainerLid="Lid_*", Mixer="Mixer_*", MixerBowl="Bowl_*", Blender="Blender_*", BlenderJug="Jug_*",
             Toaster="Toaster_*", Kettle="Kettle_*")
MOVING = {label: dict(parts=[q], place=(AT[label][0], AT[label][1], 0.0)) for label, q in PARTS.items()}
MOVING["Glass"]["glass"] = True
MOVING["BlenderJugGlass"] = dict(parts=["JugPane_*"], glass=True, of="BlenderJug", note="the jug's see-through wall; belongs to BlenderJug (same origin)")

SEAT = (AT["Mixer"][0] - 0.45, AT["Mixer"][1], 0.22)             # where the mixer's bowl stands
COLLAR = 0.86                                                    # the top of the blender's base
ATTACH = {
    "Bowl": dict(at=SEAT, yaw=0.0, note="KWAREB_Mixer: the MixerBowl's placement point when it is on the mixer"),
    "Jug": dict(at=(AT["Blender"][0], AT["Blender"][1], COLLAR), yaw=0.0, note="KWAREB_Blender: the BlenderJug's placement point when it is on the base"),
    "Lid": dict(at=(AT["Container"][0], AT["Container"][1], 0.63), yaw=0.0, note="KWAREB_Container: the ContainerLid's placement point when the tub is shut"),
    "Store": dict(at=(AT["Container"][0], AT["Container"][1], 0.09), yaw=0.0, note="KWAREB_Container: the tub's floor (1.0 x 0.6 inside, 0.5 deep)"),
    "Mix": dict(at=(AT["MixerBowl"][0], AT["MixerBowl"][1], 0.10), yaw=0.0, note="KWAREB_MixerBowl: the bowl's floor (1.1 across at the rim, 0.75 deep)"),
    "Blend": dict(at=(AT["BlenderJug"][0], AT["BlenderJug"][1], 0.22), yaw=0.0, note="KWAREB_BlenderJug: the jug's floor (0.7 across at the top, 0.9 deep)"),
    "Serve": dict(at=(AT["Plate"][0], AT["Plate"][1], 0.10), yaw=0.0, note="KWAREB_Plate: the middle of the plate (0.9 across inside the rim)"),
    "Dish": dict(at=(AT["ServingDish"][0], AT["ServingDish"][1], 0.10), yaw=0.0, note="KWAREB_ServingDish: the dish's floor (1.3 x 0.8)"),
    "Drink": dict(at=(AT["Mug"][0], AT["Mug"][1], 0.09), yaw=0.0, note="KWAREB_Mug: the mug's floor (0.47 across inside, 0.6 deep)"),
}
INFO = dict(name="Tableware, storage and small appliances", category="kitchenware",
            notes="Sixteen modules, each its own mesh with its placement point under the middle of its base. "
                  "Sizes (w x d x h): Plate 1.56 across x 0.22; PlateStack 1.56 x 0.49; ServingDish 2.52 x 1.4 x 0.34; Mug 0.62 across (0.85 with handle) x 0.70; "
                  "CupSaucer 1.02 across x 0.47; Glass 0.54 across x 0.80; Jar 0.84 across x 1.16; Container 1.68 x 0.98 x 0.63; ContainerLid 1.44 x 1.04 (1.18 with its tab) x 0.15; "
                  "Mixer 2.3 x 1.25 x 2.27; MixerBowl 1.28 across (1.47 deep with its handle) x 0.86; Blender base 1.1 across (1.18 deep with its dial) x 0.86; BlenderJug 0.92 x 0.92 (1.3 with handle) x 1.34; "
                  "Toaster 1.5 x 0.89 x 1.16 with its toast; Kettle 1.41 x 1.12 x 1.18. Main mesh KWAREB: salt and pepper on a pine tray, 1.0 x 0.52 x 0.62.",
            gameplay="Plate, ServingDish (food is put on them: Serve, Dish); Mug, CupSaucer, Glass (held, filled: Drink); Container and ContainerLid (opened, filled: Lid, Store); "
                     "Mixer and MixerBowl (the bowl comes off: Bowl, Mix); Blender and BlenderJug (the jug comes off: Jug, Blend).",
            decorative="PlateStack, Jar (its cork is fixed), Toaster (its two slices are fixed), Kettle, the salt and pepper tray.")
VIEWS = [("front", (0.0, -1.0, 0.55)), ("front left", (-0.7, -1.0, 0.6)), ("back right", (0.7, 1.0, 0.7)), ("above", (0.0, -0.25, 1.0))]
WEIGHTS = {"Mixer_*": 1.15, "Blender_*": 1.15, "Toaster_*": 1.1, "Kettle_*": 1.1}


# --------------------------------------------------------------------------- drawing helpers
def fa(y0):
    """The show side at y0: p(x, z, depth towards -Y)."""
    return Frame((0, y0, 0), (0, -1, 0))


def fx(x0=0.0):
    """Looking along +X from x0: p(y, z, depth towards +X)."""
    return Frame((x0, 0, 0), (1, 0, 0))


def T(cell, z1, lo=0.40, hi=0.95, z0=0.0, top=0.10):
    """A cell toned over one module's own height (not the whole set's)."""
    return kit.tone(cell, z0, z1, lo, hi, top)


def rr(cx, cy, w, h, r, segs=3):
    return kit.rrect(cx, cy, w, h, r, segs)


def cee(cx, cz, ro, ri, a0, a1, n=9, sx=1.0):
    """The outline of a C: an arc of radius ro from a0 to a1 (degrees), back along radius ri."""
    out = []
    for k in range(n):
        a = math.radians(a0 + (a1 - a0) * k / (n - 1))
        out.append((cx + sx * ro * math.cos(a), cz + ro * math.sin(a)))
    for k in range(n):
        a = math.radians(a1 + (a0 - a1) * k / (n - 1))
        out.append((cx + sx * ri * math.cos(a), cz + ri * math.sin(a)))
    return out


def oval(cx, cy, rx, ry, n):
    return [(cx + rx * math.cos(2 * math.pi * k / n), cy + ry * math.sin(2 * math.pi * k / n)) for k in range(n)]


def stretch(bm, cx, sx):
    """Widen a turned solid along x about cx: a round dish becomes an oval one."""
    for v in bm.verts:
        v.co.x = cx + (v.co.x - cx) * sx
    return bm


def make():
    c = H.Asset(MOD)
    add = c.add
    steel = lambda z1: T(H.STEEL, z1, 0.45, 1.0)      # noqa: E731

    # ---------------------------------------------------------------- Main: salt and pepper on a pine tray
    x, y = AT["Main"]
    add("Tray", T(H.PINE, 0.1, 0.55, 0.85), chamfer(prism(UP, rr(x, y, 1.0, 0.52, 0.12), 0.0, 0.075), width=0.02))
    for name, sx, cell in (("Salt", -0.23, CORAL), ("Pepper", 0.23, TEAL)):
        add(f"{name}_Body", T(CREAM, 0.6), lathe(UP, x + sx, y, [(0.0, 0.06), (0.15, 0.06), (0.17, 0.11), (0.14, 0.40), (0.11, 0.47), (0.0, 0.47)], sides=12))
        add(f"{name}_Cap", T(cell, 0.62, z0=0.4), lathe(UP, x + sx, y, [(0.118, 0.455), (0.125, 0.50), (0.10, 0.60), (0.0, 0.625)], sides=12))

    # ---------------------------------------------------------------- Plate
    x, y = AT["Plate"]
    add("Plate_Body", T(CREAM, 0.22, 0.55, 0.95), lathe(UP, x, y, [(0.0, 0.015), (0.44, 0.015), (0.50, 0.04), (0.76, 0.14), (0.78, 0.20), (0.74, 0.22), (0.46, 0.11), (0.0, 0.10)], sides=24),
        lathe(UP, x, y, [(0.0, 0.0), (0.42, 0.0), (0.45, 0.03), (0.0, 0.03)], sides=24))                 # the foot it stands on

    # ---------------------------------------------------------------- PlateStack: four plates, nested
    x, y = AT["PlateStack"]
    prof = [(0.0, 0.0), (0.44, 0.0), (0.50, 0.04)]
    for i in range(3):
        z = 0.09 * i
        prof += [(0.76, 0.14 + z), (0.78, 0.165 + z), (0.78, 0.20 + z)]
        if i < 2:
            prof += [(0.725, 0.215 + z)]
    prof += [(0.72, 0.41), (0.45, 0.32), (0.0, 0.32)]                                                # (ends inside the top plate)
    top = [(0.0, 0.27), (0.44, 0.27), (0.50, 0.31), (0.76, 0.41), (0.78, 0.435), (0.78, 0.47), (0.74, 0.49), (0.46, 0.38), (0.0, 0.37)]
    add("Stack_Body", T(CREAM, 0.49, 0.50, 0.95), lathe(UP, x, y, prof, sides=24), lathe(UP, x, y, top, sides=24))

    # ---------------------------------------------------------------- ServingDish: an oval dish with two lugs
    x, y = AT["ServingDish"]
    dish = lathe(UP, x, y, [(0.0, 0.0), (0.40, 0.0), (0.46, 0.04), (0.66, 0.24), (0.70, 0.30), (0.70, 0.34), (0.635, 0.34), (0.57, 0.26), (0.40, 0.11), (0.0, 0.10)], sides=24)
    add("Dish_Body", T(TEAL, 0.34, 0.45, 0.95), stretch(dish, x, 1.57))
    for s in (-1, 1):
        add("Dish_Lug", T(TEAL, 0.34, 0.45, 0.95), chamfer(box(x + s * 1.15 - 0.11, x + s * 1.15 + 0.11, y - 0.24, y + 0.24, 0.235, 0.318, e=0.0), width=0.03))

    # ---------------------------------------------------------------- Mug
    x, y = AT["Mug"]
    add("Mug_Body", T(CORAL, 0.70, 0.40, 0.95), lathe(UP, x, y, [(0.0, 0.0), (0.27, 0.0), (0.30, 0.03), (0.31, 0.70), (0.24, 0.70), (0.235, 0.10), (0.0, 0.09)], sides=18))
    add("Mug_Handle", T(CORAL, 0.70, 0.40, 0.95), prism(fa(y), cee(x + 0.30, 0.37, 0.23, 0.125, -100, 100, 9, sx=1.0), -0.06, 0.06))

    # ---------------------------------------------------------------- CupSaucer
    x, y = AT["CupSaucer"]
    add("Cup_Saucer", T(CREAM, 0.47, 0.50, 0.95), lathe(UP, x, y, [(0.0, 0.0), (0.26, 0.0), (0.30, 0.03), (0.50, 0.085), (0.51, 0.13), (0.47, 0.14), (0.28, 0.085), (0.0, 0.08)], sides=20))
    add("Cup_Body", T(CREAM, 0.47, 0.50, 0.95), lathe(UP, x, y, [(0.0, 0.07), (0.15, 0.07), (0.17, 0.10), (0.26, 0.30), (0.28, 0.47), (0.215, 0.47), (0.195, 0.30), (0.12, 0.165), (0.0, 0.155)], sides=18))
    add("Cup_Handle", T(CREAM, 0.47, 0.50, 0.95), prism(fa(y), cee(x + 0.235, 0.33, 0.115, 0.055, -100, 100, 7), -0.045, 0.045))

    # ---------------------------------------------------------------- Glass: a tumbler with a heavy foot (see-through)
    x, y = AT["Glass"]
    add("Tumbler_Body", T(AQUA, 0.80, 0.35, 0.95), lathe(UP, x, y, [(0.0, 0.02), (0.20, 0.02), (0.213, 0.05), (0.27, 0.80), (0.205, 0.80), (0.165, 0.13), (0.0, 0.12)], sides=16),
        lathe(UP, x, y, [(0.0, 0.0), (0.215, 0.0), (0.23, 0.045), (0.0, 0.045)], sides=16))               # its heavy foot

    # ---------------------------------------------------------------- Jar: a canister with a cork
    x, y = AT["Jar"]
    add("Jar_Body", T(CREAM, 1.16, 0.45, 0.95), lathe(UP, x, y, [(0.0, 0.0), (0.36, 0.0), (0.41, 0.05), (0.42, 0.78), (0.39, 0.88), (0.35, 0.92), (0.33, 0.97), (0.0, 0.97)], sides=20))
    add("Jar_Cork", T(CORK, 1.16, 0.45, 0.95, z0=0.9), lathe(UP, x, y, [(0.27, 0.95), (0.295, 1.03), (0.305, 1.12), (0.27, 1.16), (0.0, 1.16)], sides=16))
    c.picture("colour", "Jar_Body", fa(y), x, 0.52, 0.42, 0.315, "label", cos=0.3)

    # ---------------------------------------------------------------- Container and its lid
    x, y = AT["Container"]
    add("Tub_Body", T(FROST, 0.63, 0.45, 0.95), kit.loft(UP, [(rr(x, y, 1.12, 0.72, 0.12), 0.0), (rr(x, y, 1.20, 0.80, 0.14), 0.05), (rr(x, y, 1.30, 0.90, 0.16), 0.54),
                                                            (rr(x, y, 1.38, 0.98, 0.18), 0.56), (rr(x, y, 1.38, 0.98, 0.18), 0.63), (rr(x, y, 1.16, 0.76, 0.12), 0.63),
                                                            (rr(x, y, 1.06, 0.66, 0.10), 0.09)]))
    for s in (-1, 1):
        add("Tub_Grip", T(FROST, 0.63, 0.45, 0.95), chamfer(box(x + s * 0.74 - 0.10, x + s * 0.74 + 0.10, y - 0.22, y + 0.22, 0.555, 0.613, e=0.0), width=0.02))
    x, y = AT["ContainerLid"]
    add("Lid_Body", T(CORAL, 0.15, 0.55, 0.92), kit.loft(UP, [(rr(x, y, 1.40, 1.00, 0.18), 0.0), (rr(x, y, 1.44, 1.04, 0.19), 0.04), (rr(x, y, 1.44, 1.04, 0.19), 0.10),
                                                            (rr(x, y, 1.38, 0.98, 0.18), 0.15), (rr(x, y, 1.22, 0.82, 0.14), 0.15), (rr(x, y, 1.16, 0.76, 0.12), 0.095)]))
    add("Lid_Tab", T(CREAM, 0.15, 0.6, 0.95), chamfer(box(x - 0.20, x + 0.20, y - 0.66, y - 0.50, 0.025, 0.085, e=0.0), width=0.025))

    # ---------------------------------------------------------------- Mixer: base, leaning column, a fat head pointing to -x
    x, y = AT["Mixer"]
    coral = T(CORAL, 2.25, 0.35, 0.95)
    add("Mixer_Base", coral, kit.loft(UP, [(rr(x, y, 2.26, 1.21, 0.34, 4), 0.0), (rr(x, y, 2.30, 1.25, 0.36, 4), 0.05), (rr(x, y, 2.30, 1.25, 0.36, 4), 0.12), (rr(x, y, 2.18, 1.13, 0.30, 4), 0.17)]))
    add("Mixer_Seat", steel(2.25), lathe(UP, SEAT[0], y, [(0.44, 0.15), (0.44, 0.195), (0.40, 0.22), (0.0, 0.22)], sides=20))
    add("Mixer_Column", coral, kit.loft(UP, [(rr(x + 0.70, y, 0.70, 0.84, 0.24, 4), 0.14), (rr(x + 0.68, y, 0.60, 0.74, 0.22, 4), 0.55), (rr(x + 0.64, y, 0.58, 0.72, 0.22, 4), 1.10),
                                             (rr(x + 0.60, y, 0.64, 0.80, 0.24, 4), 1.50)]))
    head = [(-1.06, 0.34, 0.30, 0.12, 1.74), (-0.98, 0.66, 0.60, 0.24, 1.75), (-0.62, 0.90, 0.82, 0.34, 1.77), (0.25, 1.00, 0.94, 0.40, 1.80), (0.80, 0.94, 0.88, 0.36, 1.80),
            (1.00, 0.76, 0.70, 0.30, 1.80), (1.08, 0.44, 0.40, 0.16, 1.79)]
    add("Mixer_Head", coral, kit.loft(fx(), [(rr(y, cz, w, h, r, 4), x + dx) for dx, w, h, r, cz in head]))
    add("Mixer_Nose", steel(2.25), lathe(fx(), y, 1.74, [(0.19, x - 1.03), (0.19, x - 1.085), (0.15, x - 1.115), (0.0, x - 1.115)][::-1], sides=14))
    add("Mixer_Knob", T(CREAM, 2.25, 0.6, 0.98), lathe(fa(y), x + 0.42, 1.80, [(0.17, 0.44), (0.17, 0.55), (0.13, 0.60), (0.0, 0.60)], sides=14))
    add("Mixer_Lock", T(CREAM, 2.25, 0.6, 0.98), lathe(fa(y), x + 0.66, 0.82, [(0.085, 0.33), (0.085, 0.41), (0.06, 0.44), (0.0, 0.44)], sides=10))
    bx = SEAT[0]
    add("Mixer_Hub", steel(2.25), lathe(UP, bx, y, [(0.11, 1.24), (0.15, 1.29), (0.15, 1.40)], sides=12))
    add("Mixer_Shaft", steel(2.25), v1.rod((bx, y, 0.99), (bx, y, 1.30), 0.055, sides=8))
    add("Mixer_Beater", steel(2.25), ring(fa(y), oval(bx, 0.74, 0.28, 0.30, 16), oval(bx, 0.74, 0.20, 0.22, 16), -0.035, 0.035))
    add("Mixer_Beater", steel(2.25), box(bx - 0.035, bx + 0.035, y - 0.022, y + 0.022, 0.47, 1.01, e=0.0))

    # ---------------------------------------------------------------- MixerBowl: steel, a handle at the front
    x, y = AT["MixerBowl"]
    add("Bowl_Body", steel(0.86), lathe(UP, x, y, [(0.0, 0.0), (0.33, 0.0), (0.36, 0.05), (0.33, 0.10), (0.52, 0.42), (0.62, 0.80), (0.64, 0.86), (0.595, 0.86), (0.565, 0.80),
                                                   (0.46, 0.42), (0.27, 0.13), (0.0, 0.10)], sides=24))
    grip = [(-0.58, 0.80), (-0.76, 0.80), (-0.83, 0.73), (-0.83, 0.50), (-0.76, 0.42), (-0.50, 0.42), (-0.50, 0.51), (-0.72, 0.51), (-0.74, 0.54), (-0.74, 0.69), (-0.72, 0.71),
            (-0.58, 0.71)]                                        # both ends stop inside the bowl's wall
    add("Bowl_Handle", steel(0.86), prism(fx(), [(y + py, pz) for py, pz in grip], x - 0.055, x + 0.055))

    # ---------------------------------------------------------------- Blender: the base
    x, y = AT["Blender"]
    add("Blender_Base", T(CORAL, COLLAR, 0.35, 0.95), lathe(UP, x, y, [(0.0, 0.0), (0.50, 0.0), (0.55, 0.06), (0.55, 0.15), (0.48, 0.48), (0.38, 0.70), (0.37, 0.79), (0.0, 0.79)], sides=24))
    add("Blender_Collar", steel(COLLAR), lathe(UP, x, y, [(0.31, 0.77), (0.34, 0.80), (0.34, COLLAR), (0.0, COLLAR)], sides=20))
    add("Blender_Dial", T(CREAM, COLLAR, 0.6, 0.98), lathe(fa(y), x, 0.31, [(0.17, 0.47), (0.17, 0.585), (0.13, 0.63), (0.0, 0.63)], sides=14))

    # ---------------------------------------------------------------- BlenderJug: collar, blade, glass wall, lid, handle
    x, y = AT["BlenderJug"]
    add("Jug_Base", T(INK, 1.34, 0.45, 0.95), lathe(UP, x, y, [(0.0, 0.0), (0.29, 0.0), (0.32, 0.04), (0.32, 0.13), (0.27, 0.18), (0.0, 0.18)], sides=20))
    add("JugPane_Body", T(AQUA, 1.34, 0.35, 0.95), kit.loft(UP, [(rr(x, y, 0.50, 0.50, 0.14, 4), 0.13), (rr(x, y, 0.84, 0.84, 0.22, 4), 1.12), (rr(x, y, 0.72, 0.72, 0.18, 4), 1.12),
                                                               (rr(x, y, 0.40, 0.40, 0.10, 4), 0.22)]))
    add("Jug_Blade", steel(1.34), lathe(UP, x, y, [(0.06, 0.17), (0.06, 0.30), (0.0, 0.32)], sides=8))
    add("Jug_Blade", steel(1.34), box(x - 0.16, x + 0.16, y - 0.035, y + 0.035, 0.21, 0.275, e=0.0))
    add("Jug_Blade", steel(1.34), box(x - 0.035, x + 0.035, y - 0.16, y + 0.16, 0.195, 0.255, e=0.0))
    add("Jug_Lid", T(CORAL, 1.34, 0.45, 0.95, z0=0.9), kit.loft(UP, [(rr(x, y, 0.88, 0.88, 0.23, 4), 1.10), (rr(x, y, 0.92, 0.92, 0.24, 4), 1.14), (rr(x, y, 0.92, 0.92, 0.24, 4), 1.19),
                                                                    (rr(x, y, 0.80, 0.80, 0.20, 4), 1.24)]))
    add("Jug_Cap", T(CREAM, 1.34, 0.6, 0.98), lathe(UP, x, y, [(0.18, 1.22), (0.20, 1.26), (0.17, 1.33), (0.0, 1.34)], sides=14))
    hx = x
    handle = [(hx + 0.36, 1.07), (hx + 0.72, 1.07), (hx + 0.80, 0.99), (hx + 0.80, 0.52), (hx + 0.72, 0.42), (hx + 0.275, 0.42), (hx + 0.275, 0.55), (hx + 0.63, 0.55),
              (hx + 0.67, 0.60), (hx + 0.67, 0.89), (hx + 0.63, 0.94), (hx + 0.36, 0.94)]
    add("Jug_Handle", T(CORAL, 1.34, 0.40, 0.95), prism(fa(y), handle, -0.075, 0.075))

    # ---------------------------------------------------------------- Toaster: two slots, two slices
    x, y = AT["Toaster"]
    body = c.body("Toaster_Body", kit.loft(UP, [(rr(x, y, 1.22, 0.66, 0.20, 4), 0.05), (rr(x, y, 1.36, 0.80, 0.27, 4), 0.22), (rr(x, y, 1.36, 0.80, 0.27, 4), 0.68),
                                                (rr(x, y, 1.24, 0.68, 0.22, 4), 0.88)]), T(CREAM, 0.9, 0.45, 0.95), floor=kit.flat(INK, 0.35))
    for s in (-1, 1):
        body.pocket(UP, 0.88, rect(x - 0.04, y + s * 0.165, 0.96, 0.16), depth=0.44)
    add("Toaster_Foot", T(INK, 0.9, 0.4, 0.8), prism(UP, rr(x, y, 1.18, 0.62, 0.18), 0.0, 0.075))
    for s, lift in ((-1, 0.0), (1, -0.07)):
        bread = [(-0.36, 0.46), (0.36, 0.46), (0.36, 0.86), (0.41, 0.93), (0.41, 1.02), (0.34, 1.10), (0.18, 1.15), (0.0, 1.16), (-0.18, 1.15), (-0.34, 1.10), (-0.41, 1.02),
                 (-0.41, 0.93), (-0.36, 0.86)]
        add("Toaster_Toast", T(TOAST, 1.16, 0.5, 0.9, z0=0.4), prism(fa(y + s * 0.165), [(x - 0.04 + px, pz + lift) for px, pz in bread], -0.045, 0.045))
    add("Toaster_Lever", T(CORAL, 0.9, 0.55, 0.95), chamfer(box(x + 0.655, x + 0.82, y - 0.11, y + 0.11, 0.52, 0.62, e=0.0), width=0.03))
    add("Toaster_Dial", T(CORAL, 0.9, 0.55, 0.95), lathe(fa(y), x + 0.40, 0.42, [(0.115, 0.385), (0.115, 0.455), (0.085, 0.49), (0.0, 0.49)], sides=12))

    # ---------------------------------------------------------------- Kettle: a stovetop kettle, its spout to -x
    x, y = AT["Kettle"]
    teal = T(TEAL, 1.14, 0.35, 0.95)
    add("Kettle_Body", teal, lathe(UP, x, y, [(0.0, 0.0), (0.44, 0.0), (0.53, 0.06), (0.56, 0.22), (0.50, 0.52), (0.36, 0.72), (0.25, 0.77)], sides=24))
    add("Kettle_Lid", steel(1.14), lathe(UP, x, y, [(0.275, 0.745), (0.275, 0.80), (0.12, 0.875), (0.0, 0.875)], sides=20))
    add("Kettle_Knob", T(H.PINE, 1.14, 0.5, 0.9), lathe(UP, x, y, [(0.045, 0.85), (0.10, 0.92), (0.10, 0.975), (0.05, 1.0), (0.0, 1.0)], sides=12))
    spout = Frame((x - 0.36, y, 0.40), (-0.78, 0.0, 0.62), up=(0.62, 0.0, 0.78))
    add("Kettle_Spout", teal, lathe(spout, 0, 0, [(0.16, 0.0), (0.105, 0.44), (0.105, 0.50)], sides=12))
    add("Kettle_Tip", steel(1.14), lathe(spout, 0, 0, [(0.115, 0.47), (0.115, 0.535), (0.08, 0.545), (0.0, 0.545)], sides=12))
    add("Kettle_Handle", steel(1.14), prism(fa(y), cee(x, 0.64, 0.50, 0.41, -14, 194, 15), -0.06, 0.06))
    add("Kettle_Grip", T(H.PINE, 1.14, 0.5, 0.9), prism(fa(y), cee(x, 0.64, 0.535, 0.378, 58, 122, 7), -0.09, 0.09))
    return c.done()


# --------------------------------------------------------------------------- painting
def mirror(p, mask):
    """Polished steel, painted by what it mirrors: pale sky on what looks up, the warm worktop on what looks down,
    a dark horizon between; upright surfaces carry light and dark bands round them, and one bright streak."""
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
    streak = np.clip(n[:, 0] * -0.55 + n[:, 1] * -0.83, 0, 1) ** 10 * (1 - np.abs(nz))
    p.colour[mask] = np.clip(1 - (1 - col) * (1 - 0.65 * streak)[:, None], 0, 1)


def gloss(p, mask, amount=0.45, power=9.0, light=(-0.45, -0.62, 0.64)):
    """The shine of enamel: one soft highlight where the surface faces the window."""
    if not mask.any():
        return
    l = np.array(light) / np.linalg.norm(light)
    s = np.clip(p.N[mask] @ l, 0, 1) ** power
    p.colour[mask] = 1 - (1 - p.colour[mask]) * (1 - amount * s)[:, None]


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    nz = p.N[..., 2]
    up = nz > 0.5
    M = lambda *names: H.part(p, *names)      # noqa: E731
    cream, coral, teal, ink = (0.97, 0.93, 0.82), (0.90, 0.33, 0.25), (0.20, 0.62, 0.62), (0.16, 0.15, 0.18)

    def polar(label, dx=0.0, sx=1.0):
        """Distance from a module's axis, and how far the surface looks away from it (-1 inwards, 1 outwards)."""
        cx, cy = AT[label][0] + dx, AT[label][1]
        ex, ey = (x - cx) / sx, y - cy
        r = np.hypot(ex, ey)
        out = (p.N[..., 0] * ex + p.N[..., 1] * ey) / np.maximum(r, 1e-6)
        return r, out

    # salt and pepper on their tray
    H.wood(p, M("Tray"), axis=0, seed=5, lines=2.2, strength=0.40)
    for name, sx in (("Salt", -0.23), ("Pepper", 0.23)):
        body = M(f"{name}_Body")
        p.fill(body & (z > 0.14) & (z < 0.19), coral if name == "Salt" else teal)
        cap = M(f"{name}_Cap") & (z > 0.585)
        for k in range(3):
            a = 2 * math.pi * k / 3 + 0.5
            hx, hy = AT["Main"][0] + sx + 0.045 * math.cos(a), AT["Main"][1] + 0.045 * math.sin(a)
            p.fill(cap & ((x - hx) ** 2 + (y - hy) ** 2 < 0.016 ** 2), ink)

    # the plate and the stack: a coral band and a fine teal line on the rim
    for label, part, top in (("Plate", "Plate_Body", 0.0), ("PlateStack", "Stack_Body", 0.27)):
        r, _ = polar(label)
        m = M(part) & (nz > 0.2) & (z > top + 0.09)
        p.fill(m & (r > 0.60) & (r < 0.705), coral)
        p.fill(m & (r > 0.545) & (r < 0.565), teal)
    r, out = polar("PlateStack")
    p.fill(M("Stack_Body") & (r > 0.772) & (out > 0.7), coral)

    # the serving dish: teal outside, cream inside
    r, out = polar("ServingDish", sx=1.57)
    inside = M("Dish_Body") & (nz > 0.12) & (z > 0.05)
    p.fill(inside, cream)
    p.tint(inside & (r < 0.58), (0.86, 0.78, 0.62), 0.10)
    p.fill(M("Dish_Body") & (nz > 0.9) & (z > 0.33), (0.99, 0.96, 0.88))

    # the mug: coral enamel, cream inside and on the rim, two cream lines at its foot
    r, out = polar("Mug")
    mug = M("Mug_Body")
    p.fill(mug & ((out < -0.3) | (up & (r < 0.26) & (z < 0.3)) | (z > 0.69)), cream)
    p.fill(mug & (out > 0.5) & (((z > 0.09) & (z < 0.14)) | ((z > 0.175) & (z < 0.20))), cream)

    # cup and saucer: cream china, a coral band, a teal line
    r, out = polar("CupSaucer")
    p.fill(M("Cup_Body") & (out > 0.3) & (z > 0.365) & (z < 0.43), coral)
    p.fill(M("Cup_Body") & (out > 0.3) & (z > 0.33) & (z < 0.345), teal)
    p.fill(M("Cup_Saucer") & (nz > 0.2) & (r > 0.385) & (r < 0.465), coral)
    p.fill(M("Cup_Saucer") & (nz > 0.2) & (r > 0.345) & (r < 0.36), teal)

    # glass: pale, a white rim, a heavier foot
    for part, label, rim, foot in (("Tumbler_Body", "Glass", 0.77, 0.13), ("JugPane_Body", "BlenderJug", 1.07, 0.24)):
        g = M(part)
        p.tint(g & (z < foot), (0.45, 0.78, 0.82), 0.45)
        p.fill(g & (z > rim), (0.97, 0.99, 1.0))
    jx, jy = AT["BlenderJug"]
    front = M("JugPane_Body") & (p.N[..., 1] < -0.6) & (x > jx - 0.24) & (x < jx - 0.04)
    for k, zk in enumerate((0.42, 0.58, 0.74, 0.90)):
        p.fill(front & (np.abs(z - zk) < 0.014) & (x < jx - (0.10 if k % 2 else 0.04)), (1.0, 1.0, 1.0))

    # the jar: a teal band between coral lines; cork with a few dark flecks
    r, out = polar("Jar")
    jar = M("Jar_Body") & (out > 0.5)
    p.fill(jar & (z > 0.27) & (z < 0.77), teal)
    p.fill(jar & (((z > 0.235) & (z < 0.27)) | ((z > 0.77) & (z < 0.805))), coral)
    cork = M("Jar_Cork")
    if cork.any():
        f = jp.noise(p.P[cork] * 1.0, 0.07, 4)
        p.colour[cork] = np.clip(p.colour[cork] * np.where(f > 0.72, 0.78, 1.0)[:, None], 0, 1)

    # the tub: frosted plastic, a shade deeper inside; its lid with a paler panel
    r, out = polar("Container")
    p.tint(M("Tub_Body") & (z < 0.62) & ((nz > 0.5) | (np.abs(x - AT["Container"][0]) < 0.575) & (np.abs(y - AT["Container"][1]) < 0.375)) & (z > 0.06), (0.62, 0.80, 0.76), 0.22)
    lx, ly = AT["ContainerLid"]
    p.tint(M("Lid_Body") & up & (np.abs(x - lx) < 0.57) & (np.abs(y - ly) < 0.37), (1.0, 0.62, 0.50), 0.45)

    # the mixer: coral enamel, a cream band round the head, cream knobs, steel underneath
    mx, my = AT["Mixer"]
    p.fill(M("Mixer_Head") & (x > mx - 0.83) & (x < mx - 0.70), cream)
    knob = M("Mixer_Knob") & (p.N[..., 1] < -0.8)
    p.fill(knob & (np.abs(x - (mx + 0.42)) < 0.022) & (z > 1.80), ink)
    for k in range(3):                                           # three speed marks above the knob
        a = math.radians(50 + 40 * k)
        p.fill(M("Mixer_Head") & (p.N[..., 1] < -0.5) & ((x - (mx + 0.42 + 0.27 * math.cos(a))) ** 2 + (z - (1.80 + 0.27 * math.sin(a))) ** 2 < 0.03 ** 2), cream)
    p.fill(M("Mixer_Base") & up & (np.hypot(x - SEAT[0], y - SEAT[1]) < 0.50), (0.72, 0.22, 0.18))

    # the blender: coral base with a cream waist, a cream dial
    bx, by = AT["Blender"]
    r, out = polar("Blender")
    p.fill(M("Blender_Base") & (z > 0.50) & (z < 0.585), cream)
    dial = M("Blender_Dial") & (p.N[..., 1] < -0.8)
    p.fill(dial & (np.abs(x - bx) < 0.022) & (z > 0.31), ink)
    for k in range(5):
        a = math.radians(30 + 30 * k)
        p.fill(M("Blender_Base") & (out > 0.3) & (y < by) & ((x - (bx + 0.26 * math.cos(a))) ** 2 + (z - (0.31 + 0.26 * math.sin(a))) ** 2 < (0.022 + 0.004 * k) ** 2), cream)

    # the toaster: cream, a coral line round it, a steel top; toast with a crust
    tx, ty = AT["Toaster"]
    toaster = M("Toaster_Body")
    r, out = polar("Toaster")
    p.fill(toaster & (z > 0.24) & (z < 0.30) & (nz < 0.5), coral)
    top = toaster & up & (z > 0.87)
    p.fill(top, (0.80, 0.82, 0.85))
    jp.brushed(p, top, axis=0, amount=0.07)
    p.fill(toaster & (x > tx + 0.60) & (np.abs(y - ty) < 0.035) & (z > 0.30) & (z < 0.70) & (p.N[..., 0] > 0.5), ink)
    dial = M("Toaster_Dial") & (p.N[..., 1] < -0.8)
    p.fill(dial & (np.abs(x - (tx + 0.40)) < 0.018) & (z > 0.42), cream)
    toast = M("Toaster_Toast")
    face = toast & (np.abs(p.N[..., 1]) > 0.7)
    if face.any():
        P = p.P[face]
        d = np.clip(np.minimum(0.40 - np.abs(P[:, 0] - (tx - 0.04)), np.minimum(1.12 - P[:, 2], 1.0)) / 0.10, 0, 1)      # how far inside the crust
        crumb = np.array([0.93, 0.74, 0.42])[None, :] * (0.94 + 0.10 * jp.noise(P, 0.05, 6))[:, None]
        p.colour[face] = np.clip(np.array([0.60, 0.36, 0.16])[None, :] * (1 - d)[:, None] + crumb * d[:, None], 0, 1)
    p.fill(toast & ~face, (0.62, 0.38, 0.17))

    # the kettle: teal enamel, a cream line at its shoulder, a dark mouth to the spout
    r, out = polar("Kettle")
    p.fill(M("Kettle_Body") & (z > 0.50) & (z < 0.545) & (out > 0.2), cream)
    p.fill(M("Kettle_Tip") & (p.N[..., 0] < -0.6) & (p.N[..., 2] > 0.5), ink)
    H.wood(p, M("Kettle_Grip", "Kettle_Knob"), axis=0, seed=3, lines=3.0, strength=0.35)

    # steel
    mirror(p, M("Mixer_Seat", "Mixer_Nose", "Mixer_Hub", "Mixer_Shaft", "Mixer_Beater", "Bowl_Body", "Bowl_Handle", "Blender_Collar", "Jug_Blade", "Kettle_Lid", "Kettle_Tip",
                "Kettle_Handle"))
    r, out = polar("MixerBowl")
    inside = M("Bowl_Body") & ((out < -0.1) | (up & (r < 0.5)))
    p.colour[inside] = p.colour[inside] * np.array([0.90, 0.91, 0.93])
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.70, light=0.16, edge=0.10)
    gloss(p, M("Mixer_Head", "Mixer_Column", "Mixer_Base", "Blender_Base", "Kettle_Body", "Kettle_Spout", "Mug_Body", "Mug_Handle", "Jar_Body", "Toaster_Body", "Dish_Body",
               "Jug_Lid", "Jug_Handle", "Lid_Body", "Cup_Body", "Salt_Body", "Pepper_Body", "Salt_Cap", "Pepper_Cap"))
    gloss(p, M("Tumbler_Body", "JugPane_Body"), amount=0.75, power=10.0)
    p.edges(0.02, 0.25, mask=M("Mixer_Beater", "Bowl_Body", "Blender_Collar", "Kettle_Handle", "Kettle_Lid"))
