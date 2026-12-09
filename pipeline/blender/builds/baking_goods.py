"""Baking set B (C77): unbaked and baked goods, in before-and-after pairs.

One asset, fifteen modules and a small main mesh (the bitten cookie), sharing one texture. A raw and
a baked version are one form painted twice (the same tin, tray or paper; pale then golden), so a game
swaps one for the other in the oven. Sized to the kitchenware: the round tin is KWAREA's Tin
(1.56 across), the cookies' paper and the cupcake tray lie on its Tray (2.4 x 1.4).

Each module stands on z = 0 with its placement point under the middle of its base, 3.5 studs apart:

    front row (y = 0)                              back row (y = 4.5)
    x = 0     Main: Cookie (a bite out)            x = 1.75   CakeRaw (tin of batter)
    x = 3.5   CookiesRaw (six on paper)            x = 5.25   CakeBaked (risen sponge in the tin)
    x = 7     CookiesBaked                         x = 8.75   CakeIced (the hero: pink icing, chocolate drip)
    x = 10.5  Cupcake (iced, a cherry)             x = 12.25  CakeCut (a wedge taken out, towards -y)
    x = 14    CupcakesRaw (six-hole tray)          x = 15.75  LoafRaw (dough in a loaf tin)
    x = 17.5  CupcakesBaked                        x = 19.25  LoafBaked (risen loaf in the tin)
    x = 21    BreadSlice (lying flat)              x = 22.75  Loaf (turned out)
    x = 24.5  CakeSlice (the wedge on a plate)     x = 26.25  LoafSliced (three slices fanned to -x)
"""
import math
import sys

import bmesh
import numpy as np

import props_v1 as H
from props_v1 import UP, Frame, kit, lathe, prism, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "baking", "baking-goods-v1", "BAKEB", 1.3
BATTER, SPONGE, CRUST, DOUGH, PINK, CHOC, CREAM, BERRY, TIN, PAPER, COOKIE, CDOUGH = (H.X[i] for i in range(12))

ROW = 4.5
AT = dict(Cookie=(0.0, 0.0), CookiesRaw=(3.5, 0.0), CookiesBaked=(7.0, 0.0), Cupcake=(10.5, 0.0), CupcakesRaw=(14.0, 0.0), CupcakesBaked=(17.5, 0.0),
          BreadSlice=(21.0, 0.0), CakeSlice=(24.5, 0.0), CakeRaw=(1.75, ROW), CakeBaked=(5.25, ROW), CakeIced=(8.75, ROW), CakeCut=(12.25, ROW),
          LoafRaw=(15.75, ROW), LoafBaked=(19.25, ROW), Loaf=(22.75, ROW), LoafSliced=(26.25, ROW))
MOVING = {label: dict(parts=[label + "_*"], place=(at[0], at[1], 0.0)) for label, at in AT.items() if label != "Cookie"}

# the cake: one profile for the whole, the cut cake and the slice
R, ZB, ZT = 0.72, 0.068, 0.93                    # radius, underside, top of the icing (the glaze stands 0.02 above)
LIP = ZT - 0.08                                  # where the chocolate's lip hangs to
CAKE = [(0.0, ZB), (R - 0.012, ZB), (R, ZB + 0.02), (R, LIP), (R + 0.016, LIP), (R + 0.016, ZT - 0.02), (R - 0.03, ZT + 0.02), (0.0, ZT + 0.02)]
BORDER = [(R - 0.04, 0.064), (R + 0.07, 0.064), (R + 0.10, 0.115), (R + 0.065, 0.17), (R - 0.04, 0.185)]      # piped cream round the foot
WEDGE = (-120.0, -60.0)                          # the wedge taken out of CakeCut (degrees; towards the show side)
RING = 0.52                                      # the rosettes' circle
TIP = (AT["CakeSlice"][0] - 0.40, AT["CakeSlice"][1] - 0.23)      # the slice's point; it spans 0 to 60 degrees from here
DRIPS = [(8, 0.24), (37, 0.12), (66, 0.32), (92, 0.16), (121, 0.28), (150, 0.10), (178, 0.22), (207, 0.36), (236, 0.14), (262, 0.30), (293, 0.18), (322, 0.26),
         (345, 0.11)]                            # (degrees, how far below the lip)

# the loaf: one cross-section (y, z) for the loaf in its tin, turned out, sliced, and for a slice
LOAF = [(-0.38, 0.0), (0.38, 0.0), (0.415, 0.30), (0.43, 0.56), (0.50, 0.65), (0.505, 0.76), (0.45, 0.88), (0.32, 0.97), (0.16, 1.02), (0.0, 1.035), (-0.16, 1.02),
        (-0.32, 0.97), (-0.45, 0.88), (-0.505, 0.76), (-0.50, 0.65), (-0.43, 0.56), (-0.415, 0.30)]
TALL = 1.035
THICK = 0.14
SLICES = [("S1", AT["LoafSliced"][0] - 0.004, 36.0), ("S2", AT["LoafSliced"][0] - 0.15, 62.0), ("S3", AT["LoafSliced"][0] - 0.40, 90.0)]      # (part, pivot x, lean)
CUT_X = AT["LoafSliced"][0] + 0.097              # the sliced loaf's cut face
FLAT = AT["BreadSlice"][0] + TALL / 2               # the lone slice's pivot (it lies flat, crown to -x)
SLASHES = (-0.46, 0.0, 0.46)                     # the scores across a loaf's top

CUPS = [(sx * 0.74, sy * 0.33) for sy in (-1, 1) for sx in (-1, 0, 1)]
SPOTS = [(-0.70, -0.29), (0.0, -0.30), (0.70, -0.28), (-0.69, 0.29), (0.02, 0.30), (0.70, 0.29)]      # six cookies on the paper
CHIPS = [(0.09, 0.02), (-0.06, 0.08), (-0.04, -0.09), (0.03, -0.035)]
BITES = [(38.0, 0.345, 0.15), (64.0, 0.35, 0.135)]      # (degrees, distance, radius) of the two scallops of a bite
BITTEN = [(0.285, 0.0), (0.305, 0.035), (0.295, 0.085), (0.20, 0.125)]
BITE_CHIPS = [(-0.10, 0.06), (-0.03, -0.12), (0.10, -0.06), (-0.14, -0.07), (-0.02, 0.02), (0.05, 0.115)]

_cx, _cy = AT["CakeCut"]
ATTACH = {
    "On_CakeBaked": dict(at=(AT["CakeBaked"][0], ROW, 0.80), yaw=0.0, note="BAKEB_CakeBaked: the crown of the sponge (icing, a topping)"),
    "On_CakeIced": dict(at=(AT["CakeIced"][0], ROW, ZT + 0.02), yaw=0.0, note="BAKEB_CakeIced: the middle of the top, inside the ring of berries (a candle; 0.7 across is free)"),
    "On_CakeCut": dict(at=(_cx, _cy + 0.22, ZT + 0.02), yaw=0.0, note="BAKEB_CakeCut: the top, behind the missing wedge (a candle)"),
    "On_CakeSlice": dict(at=(TIP[0] + 0.24, TIP[1] + 0.14, ZT + 0.02), yaw=0.0, note="BAKEB_CakeSlice: the top of the slice, in front of its berry (a candle)"),
    "Under_CakeSlice": dict(at=(TIP[0], TIP[1], 0.08), yaw=0.0, note="BAKEB_CakeSlice: the wedge's point on the plate; the wedge spans 0 to 60 degrees from +x (it fills CakeCut's gap)"),
    "On_Cupcake": dict(at=(AT["Cupcake"][0], 0.0, 0.98), yaw=0.0, note="BAKEB_Cupcake: the tip of the icing, where the cherry sits (a candle, a topping)"),
    "On_Cookie": dict(at=(-0.03, -0.02, 0.125), yaw=0.0, note="BAKEB (the main mesh, the bitten cookie): the middle of its top"),
    "On_Loaf": dict(at=(AT["Loaf"][0], ROW, TALL), yaw=0.0, note="BAKEB_Loaf: the top of the crust"),
    "On_BreadSlice": dict(at=(AT["BreadSlice"][0] + 0.05, 0.0, THICK + 0.02), yaw=0.0, note="BAKEB_BreadSlice: the middle of the slice's upper face (butter, a topping; 0.6 across)"),
}
for _i, (_dx, _dy) in enumerate(CUPS):
    ATTACH[f"On_CupcakesBaked{_i + 1}"] = dict(at=(AT["CupcakesBaked"][0] + _dx, _dy, 0.75), yaw=0.0, note=f"BAKEB_CupcakesBaked: the crown of cupcake {_i + 1} (icing)")
INFO = dict(name="Baking: unbaked and baked goods", category="baking",
            notes="Fifteen modules and the main mesh, each with its placement point under the middle of its base. Sizes (w x d x h): CakeRaw, CakeBaked: a tin 1.56 across x 0.63 "
                  "(sponge to 0.80); CakeIced, CakeCut: board 1.94 across, cake 1.47 across x 0.95, berries to 1.25; CakeSlice: plate 1.44 across, wedge 0.74 long; "
                  "CupcakesRaw, CupcakesBaked: tray 2.4 x 1.4 x 0.54 (0.75 baked); Cupcake 0.62 across x 1.25; CookiesRaw, CookiesBaked: paper 2.16 x 1.16 (lies in the Tray); "
                  "LoafRaw, LoafBaked: tin 1.94 x 1.06 x 0.62 (loaf to 1.07); Loaf 1.72 x 1.01 x 1.04; LoafSliced 2.83 long; BreadSlice 1.04 x 1.01 x 0.14. "
                  "Main mesh BAKEB: Cookie, 0.6 across x 0.155, a bite out of it.",
            gameplay="Pairs to swap in the oven: CakeRaw > CakeBaked, CupcakesRaw > CupcakesBaked, CookiesRaw > CookiesBaked, LoafRaw > LoafBaked. "
                     "After: CakeBaked > CakeIced > CakeCut + CakeSlice; CupcakesBaked > Cupcake; CookiesBaked > Cookie; LoafBaked > Loaf > LoafSliced + BreadSlice.",
            decorative="Any of them, set out on a counter or a table.")
VIEWS = [("front", (0.0, -1.0, 0.55)), ("front left", (-0.7, -1.0, 0.6)), ("back right", (0.7, 1.0, 0.7)), ("above", (0.0, -0.25, 1.0))]
WEIGHTS = {"*_Tin": 0.5, "*_Tray": 0.5, "*_Cup": 0.45, "*_Paper": 0.55, "*_Board": 0.6, "*_Plate": 0.7, "CakeIced_Body": 1.2, "CakeCut_Body": 1.6, "CakeSlice_Body": 1.8,
           "LoafSliced_S?": 1.7, "LoafSliced_Loaf": 1.2, "BreadSlice_Body": 2.0, "Cookie_Body": 2.0, "*_Batter": 1.3, "*_Sponge": 1.3, "*_Top": 1.4, "*_Cookie": 1.4,
           "*_Dough": 1.3, "Cupcake_Icing": 1.4}
FLOATING = 2                                     # BreadSlice and Loaf: each is a module of one piece


# --------------------------------------------------------------------------- drawing helpers
def T(cell, z1, lo=0.40, hi=0.95, z0=0.0, top=0.10):
    """A cell toned over one module's own height (not the whole set's)."""
    return kit.tone(cell, z0, z1, lo, hi, top)


def rr(cx, cy, w, h, r, segs=3):
    return kit.rrect(cx, cy, w, h, r, segs)


def fx(x0):
    """Looking along +X from x0: p(y, z, depth towards +X)."""
    return Frame((x0, 0, 0), (1, 0, 0))


def sweep(cx, cy, profile, a0, a1, steps, loop=False):
    """A turned solid over part of a turn, with a flat cut face at each end (degrees). The profile [(radius, z), ...]
    starts and ends on the axis; with `loop` it is a closed outline clear of the axis (a ring)."""
    bm = bmesh.new()
    axis, cols = {}, []
    for k in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * k / steps)
        col = []
        for i, (r, z) in enumerate(profile):
            if r <= 1e-9:
                if i not in axis:
                    axis[i] = bm.verts.new((cx, cy, z))
                col.append(axis[i])
            else:
                col.append(bm.verts.new((cx + r * math.cos(a), cy + r * math.sin(a), z)))
        cols.append(col)
    n = len(profile)
    for a, b in zip(cols, cols[1:]):
        for i in range(n if loop else n - 1):
            j = (i + 1) % n
            face = []
            for v in (a[i], a[j], b[j], b[i]):
                if v not in face:
                    face.append(v)
            if len(face) >= 3:
                bm.faces.new(face)
    bm.faces.new(cols[0])
    bm.faces.new(cols[-1])
    return kit.solid(bm)


def star(cx, cy, r, lobes, turn=0.0, dip=0.8):
    """A piping nozzle's outline: `lobes` ridges, the valleys at `dip` of the radius."""
    out = []
    for k in range(2 * lobes):
        a = math.radians(turn) + math.pi * k / lobes
        q = r if k % 2 == 0 else r * dip
        out.append((cx + q * math.cos(a), cy + q * math.sin(a)))
    return out


def wobble(bm, cx, cy, amp, k=3, phase=0.0):
    """Push a turned solid a little out of round: nothing baked is a perfect circle."""
    for v in bm.verts:
        dx, dy = v.co.x - cx, v.co.y - cy
        a = math.atan2(dy, dx)
        s = 1 + amp * math.sin(k * a + phase) + 0.6 * amp * math.sin((k + 2) * a + 2.1 * phase)
        v.co.x, v.co.y = cx + dx * s, cy + dy * s
    return bm


def lean(bm, px, degrees):
    """Tip a slice drawn upright (its -x foot at px) over towards -x about that foot."""
    ca, sa = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    for v in bm.verts:
        d, zz = v.co.x - px, v.co.z
        v.co.x, v.co.z = px + d * ca - zz * sa, d * sa + zz * ca
    bm.normal_update()
    return bm


def bitten(cx, cy, radius):
    """A cookie's outline, a little out of round, with a two-scallop bite out of it (more points round the bite)."""
    out = []
    for a in [math.radians(d) for d in range(10, 91, 4)] + [math.radians(90 + 280.0 * k / 23) for k in range(1, 23)]:
        r = radius * (1 + 0.03 * math.sin(3 * a + 0.6) + 0.018 * math.sin(5 * a + 2.0))
        for deg, dist, br in BITES:
            phi = a - math.radians(deg)
            s = dist * math.sin(phi)
            if abs(s) < br and math.cos(phi) > 0:
                r = min(r, dist * math.cos(phi) - math.sqrt(br * br - s * s))
        out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return out


def loaf_outline(cy, z0=0.0, sy=1.0, st=1.0, tin=False):
    """The loaf's cross-section: sides shaped by the tin, a crown swelling over its rim. In the tin only the crown
    is drawn (from under the rim up), a touch wider so it beds into the tin's wall."""
    pts = [(-0.445, 0.45), (0.445, 0.45), (0.447, 0.56)] + LOAF[4:15] + [(-0.447, 0.56)] if tin else LOAF
    out = []
    for py, pz in pts:
        crown = pz > 0.57
        out.append((cy + py * (sy if crown or not tin else 1.0), z0 + (0.56 + (pz - 0.56) * st if crown else pz)))
    return out


def loaf(x0, x1, cy, z0=0.0, tin=False, cut=False):
    """A loaf from x0 to x1, its ends pulled in and down; `cut` leaves the x0 end a flat cut face."""
    ends = [(0.0, 0.86, 0.72), (0.05, 0.96, 0.90), (0.16, 1.0, 0.98), (0.36, 1.0, 1.0)]
    sections = [] if cut else [(loaf_outline(cy, z0, sy, st, tin), x0 + d) for d, sy, st in ends]
    if cut:
        sections.append((loaf_outline(cy, z0, 1.0, 1.0, tin), x0))
    sections += [(loaf_outline(cy, z0, sy, st, tin), x1 - d) for d, sy, st in reversed(ends)]
    return kit.loft(fx(0.0), sections)


def slice_at(px, cy, degrees, thick=THICK):
    return lean(prism(fx(0.0), loaf_outline(cy), px, px + thick), px, degrees)


def chip(cx, cy, z, flat=False):
    """A chunk of chocolate, each turned its own way and a little longer than wide."""
    if flat:
        bm = lathe(UP, cx, cy, [(0.047, z - 0.02), (0.042, z + 0.012), (0.016, z + 0.03), (0.0, z + 0.03)], sides=5)
    else:
        bm = lathe(UP, cx, cy, [(0.042, z - 0.02), (0.036, z + 0.016), (0.0, z + 0.04)], sides=5)
    turn = (cx * 37.0 + cy * 91.0) % (2 * math.pi)
    ca, sa = math.cos(turn), math.sin(turn)
    for v in bm.verts:
        dx, dy = (v.co.x - cx) * 1.2, (v.co.y - cy) * 0.88
        v.co.x, v.co.y = cx + dx * ca - dy * sa, cy + dx * sa + dy * ca
    return bm


def make():
    c = H.Asset(MOD)
    add = c.add
    dark = lambda z1: T(TIN, z1, 0.40, 0.90)      # noqa: E731

    # ---------------------------------------------------------------- Main: one cookie with a bite out
    x, y = AT["Cookie"]
    add("Cookie_Body", T(COOKIE, 0.13, 0.55, 0.95), kit.loft(UP, [(bitten(x, y, r), zz) for r, zz in BITTEN]))
    for dx, dy in BITE_CHIPS:
        rho = math.hypot(dx, dy)
        add("Cookie_Chip", T(CHOC, 0.16, 0.5, 0.9), chip(x + dx, y + dy, 0.123 - max(0.0, rho - 0.2) * 0.45, flat=True))

    # ---------------------------------------------------------------- CookiesRaw, CookiesBaked: six on a sheet of baking paper
    for label, baked in (("CookiesRaw", False), ("CookiesBaked", True)):
        x, y = AT[label]
        add(f"{label}_Paper", T(CREAM, 0.1, 0.6, 0.9), prism(UP, rr(x, y, 2.16, 1.16, 0.04, 2), 0.0, 0.02))
        for i, (sx, sy) in enumerate(SPOTS):
            cx, cy = x + sx, y + sy
            if baked:
                body = lathe(UP, cx, cy, [(0.22, 0.008), (0.262, 0.045), (0.25, 0.09), (0.17, 0.118), (0.0, 0.125)], sides=12)
                add(f"{label}_Cookie", T(COOKIE, 0.13, 0.55, 0.95), wobble(body, cx, cy, 0.035, 3, 1.3 * i))
            else:
                body = lathe(UP, cx, cy, [(0.13, 0.008), (0.19, 0.07), (0.195, 0.13), (0.15, 0.21), (0.07, 0.255), (0.0, 0.265)], sides=10)
                add(f"{label}_Dough", T(CDOUGH, 0.27, 0.5, 0.95), wobble(body, cx, cy, 0.03, 2, 1.7 * i))
            turn = math.radians(60 * i + 20)
            for dx, dy in CHIPS:
                rx, ry = dx * math.cos(turn) - dy * math.sin(turn), dx * math.sin(turn) + dy * math.cos(turn)
                rho = math.hypot(rx, ry)
                zc = 0.116 if baked else 0.13 + 0.135 * math.sqrt(1 - (rho / 0.2) ** 2) - 0.014
                add(f"{label}_Chip", T(CHOC, 0.3, 0.5, 0.9), chip(cx + rx, cy + ry, zc, flat=baked))

    # ---------------------------------------------------------------- Cupcake: pleated paper, a swirl of icing, a cherry
    x, y = AT["Cupcake"]
    add("Cupcake_Case", T(PAPER, 0.44, 0.45, 0.95), kit.loft(UP, [(star(x, y, 0.205, 12, dip=0.92), 0.0), (star(x, y, 0.31, 12, dip=0.92), 0.44), (star(x, y, 0.22, 12, dip=0.92), 0.44)]))
    add("Cupcake_Cake", T(SPONGE, 0.6, 0.5, 0.9, z0=0.4), lathe(UP, x, y, [(0.26, 0.40), (0.325, 0.47), (0.33, 0.53), (0.26, 0.60)], sides=12))
    swirl = [(0.20, 0.50, 0), (0.30, 0.53, 10), (0.31, 0.60, 22), (0.25, 0.66, 34), (0.26, 0.71, 46), (0.20, 0.78, 58), (0.20, 0.82, 70), (0.13, 0.89, 82), (0.12, 0.93, 94),
             (0.04, 0.99, 106)]
    add("Cupcake_Icing", T(CREAM, 1.0, 0.6, 0.98, z0=0.5), kit.loft(UP, [(star(x, y, r, 6, turn, 0.80), zz) for r, zz, turn in swirl]))
    add("Cupcake_Cherry", T(BERRY, 1.13, 0.5, 0.95, z0=0.95), lathe(UP, x, y, [(0.0, 0.955), (0.06, 0.97), (0.092, 1.03), (0.078, 1.09), (0.03, 1.125), (0.0, 1.12)], sides=10))
    add("Cupcake_Stem", T(CRUST, 1.25, 0.4, 0.7), v1.rod((x, y, 1.11), (x + 0.06, y - 0.02, 1.25), 0.013, sides=5))

    # ---------------------------------------------------------------- CupcakesRaw, CupcakesBaked: a six-hole tray, paper cases
    for label, baked in (("CupcakesRaw", False), ("CupcakesBaked", True)):
        x, y = AT[label]
        add(f"{label}_Tray", dark(0.42), kit.loft(UP, [(rr(x, y, 2.36, 1.36, 0.13), 0.355), (rr(x, y, 2.40, 1.40, 0.14), 0.375), (rr(x, y, 2.40, 1.40, 0.14), 0.405),
                                                      (rr(x, y, 2.36, 1.36, 0.13), 0.42)]))
        for dx, dy in CUPS:
            cx, cy = x + dx, y + dy
            add(f"{label}_Cup", dark(0.42), lathe(UP, cx, cy, [(0.0, 0.0), (0.21, 0.0), (0.225, 0.02), (0.285, 0.38)], sides=10))
            add(f"{label}_Case", T(PAPER, 0.54, 0.5, 0.95, z0=0.4), lathe(UP, cx, cy, [(0.27, 0.39), (0.315, 0.54), (0.285, 0.54), (0.275, 0.47)], sides=12))
            if baked:
                add(f"{label}_Top", T(SPONGE, 0.75, 0.5, 0.95, z0=0.5), lathe(UP, cx, cy, [(0.283, 0.45), (0.283, 0.50), (0.325, 0.555), (0.32, 0.61), (0.25, 0.69), (0.12, 0.74),
                                                                                         (0.0, 0.75)], sides=12))
            else:
                add(f"{label}_Batter", T(BATTER, 0.52, 0.6, 0.95, z0=0.4), lathe(UP, cx, cy, [(0.283, 0.45), (0.283, 0.49), (0.15, 0.505), (0.0, 0.51)], sides=12))

    # ---------------------------------------------------------------- BreadSlice: one slice, lying flat
    x, y = AT["BreadSlice"]
    add("BreadSlice_Body", T(CRUST, 0.2, 0.55, 0.9), slice_at(FLAT, y, 90.0))

    # ---------------------------------------------------------------- CakeRaw, CakeBaked: the kitchenware's round tin, filled
    for label, baked in (("CakeRaw", False), ("CakeBaked", True)):
        x, y = AT[label]
        floor = 0.50 if baked else 0.30
        add(f"{label}_Tin", dark(0.63), lathe(UP, x, y, [(0.0, 0.0), (0.73, 0.0), (0.75, 0.02), (0.75, 0.58), (0.78, 0.60), (0.78, 0.63), (0.69, 0.63), (0.69, floor)], sides=20))
        add(f"{label}_Clasp", T(H.STEEL, 0.63, 0.5, 0.95), H.box(x - 0.10, x + 0.10, y - 0.80, y - 0.72, 0.20, 0.44, e=0.0))
        if baked:
            add(f"{label}_Sponge", T(SPONGE, 0.8, 0.5, 0.95, z0=0.5), lathe(UP, x, y, [(0.70, 0.45), (0.70, 0.57), (0.665, 0.655), (0.52, 0.73), (0.27, 0.785), (0.0, 0.80)], sides=20))
        else:
            add(f"{label}_Batter", T(BATTER, 0.45, 0.6, 0.95, z0=0.3), lathe(UP, x, y, [(0.70, 0.25), (0.70, 0.40), (0.34, 0.412), (0.0, 0.418)], sides=20))

    # ---------------------------------------------------------------- CakeIced, CakeCut, CakeSlice: one cake, whole, cut, and its wedge on a plate
    pink, cream, berry = T(PINK, 0.95, 0.45, 0.95), T(CREAM, 1.15, 0.6, 0.98, z0=0.9), T(BERRY, 1.25, 0.5, 0.95, z0=1.0)

    def crown(label, cx, cy, degrees):
        """A rosette of cream on the top, a strawberry stood on it."""
        px, py = cx + RING * math.cos(math.radians(degrees)), cy + RING * math.sin(math.radians(degrees))
        z0 = ZT + 0.02
        add(f"{label}_Rosette", cream, kit.loft(UP, [(star(px, py, 0.12, 5, 0, 0.78), z0 - 0.02), (star(px, py, 0.135, 5, 14, 0.78), z0 + 0.035),
                                                     (star(px, py, 0.10, 5, 28, 0.78), z0 + 0.085), (star(px, py, 0.05, 5, 42, 0.78), z0 + 0.13)]))
        s0 = z0 + 0.10
        add(f"{label}_Berry", berry, lathe(UP, px, py, [(0.0, s0), (0.07, s0 + 0.01), (0.094, s0 + 0.06), (0.068, s0 + 0.13), (0.026, s0 + 0.185), (0.0, s0 + 0.195)], sides=8))

    for label in ("CakeIced", "CakeCut"):
        x, y = AT[label]
        add(f"{label}_Board", T(CREAM, 0.1, 0.55, 0.92), lathe(UP, x, y, [(0.0, 0.0), (0.92, 0.0), (0.97, 0.03), (0.97, 0.055), (0.94, 0.08), (0.0, 0.08)], sides=24))
        if label == "CakeIced":
            add(f"{label}_Body", pink, lathe(UP, x, y, CAKE, sides=24))
            add(f"{label}_Border", T(CREAM, 0.2, 0.6, 0.98), lathe(UP, x, y, BORDER, sides=24))
        else:
            add(f"{label}_Body", pink, sweep(x, y, CAKE, WEDGE[1], WEDGE[0] + 360.0, 20))
            add(f"{label}_Border", T(CREAM, 0.2, 0.6, 0.98), sweep(x, y, BORDER, WEDGE[1] + 2.5, WEDGE[0] + 357.5, 20, loop=True))
        for k in range(6):
            if label == "CakeIced" or k:
                crown(label, x, y, -90.0 + 60.0 * k)
    x, y = AT["CakeSlice"]
    add("CakeSlice_Plate", T(CREAM, 0.17, 0.55, 0.95), lathe(UP, x, y, [(0.0, 0.015), (0.44, 0.015), (0.50, 0.04), (0.70, 0.11), (0.72, 0.15), (0.68, 0.165), (0.50, 0.09),
                                                                     (0.0, 0.08)], sides=20),
        lathe(UP, x, y, [(0.0, 0.0), (0.42, 0.0), (0.45, 0.03), (0.0, 0.03)], sides=20))
    add("CakeSlice_Body", pink, sweep(TIP[0], TIP[1], CAKE, 0.0, 60.0, 4))
    add("CakeSlice_Border", T(CREAM, 0.2, 0.6, 0.98), sweep(TIP[0], TIP[1], BORDER, 2.5, 57.5, 4, loop=True))
    crown("CakeSlice", TIP[0], TIP[1], 30.0)

    # ---------------------------------------------------------------- LoafRaw, LoafBaked: a loaf tin of dough, then the risen loaf
    for label, baked in (("LoafRaw", False), ("LoafBaked", True)):
        x, y = AT[label]
        floor = 0.52 if baked else 0.30
        k = (0.62 - floor) / 0.32
        add(f"{label}_Tin", dark(0.62), kit.loft(UP, [(rr(x, y, 1.66, 0.80, 0.10), 0.0), (rr(x, y, 1.70, 0.84, 0.12), 0.03), (rr(x, y, 1.86, 0.98, 0.14), 0.56),
                                                     (rr(x, y, 1.94, 1.06, 0.16), 0.58), (rr(x, y, 1.94, 1.06, 0.16), 0.62), (rr(x, y, 1.76, 0.88, 0.11), 0.62),
                                                     (rr(x, y, 1.76 - 0.05 * k, 0.88 - 0.05 * k, 0.10), floor)]))
        if baked:
            add(f"{label}_Loaf", T(CRUST, 1.0, 0.5, 0.9, z0=0.5), loaf(x - 0.90, x + 0.90, y, z0=0.03, tin=True))
        else:
            add(f"{label}_Dough", T(DOUGH, 0.56, 0.6, 0.95, z0=0.3), kit.loft(UP, [(rr(x, y, 1.74, 0.86, 0.10), 0.27), (rr(x, y, 1.76, 0.875, 0.11), 0.44),
                                                                                  (rr(x, y, 1.66, 0.76, 0.16), 0.50), (rr(x, y, 1.30, 0.42, 0.16), 0.545)]))

    # ---------------------------------------------------------------- Loaf: turned out; LoafSliced: three slices fanned from its -x end
    x, y = AT["Loaf"]
    add("Loaf_Body", T(CRUST, 0.97, 0.5, 0.9), loaf(x - 0.86, x + 0.86, y))
    x, y = AT["LoafSliced"]
    add("LoafSliced_Loaf", T(CRUST, 0.97, 0.5, 0.9), loaf(CUT_X, CUT_X + 1.30, y, cut=True))
    for name, px, degrees in SLICES:
        add(f"LoafSliced_{name}", T(CRUST, 0.97, 0.5, 0.9), slice_at(px, y, degrees))
    return c.done()


# --------------------------------------------------------------------------- painting
PINKC, CHOCC, CREAMC, CORAL, TEAL, JAM = (0.98, 0.55, 0.66), (0.34, 0.17, 0.10), (0.99, 0.96, 0.88), (0.90, 0.33, 0.25), (0.20, 0.62, 0.62), (0.80, 0.11, 0.18)
SPRINKLE = [(1.0, 1.0, 0.96), (1.0, 0.60, 0.72), (0.36, 0.82, 0.80), (1.0, 0.84, 0.30)]
_rng = np.random.default_rng(21)
HOLES = []                                       # air holes of a slice, in its section (across, up, radius)
while len(HOLES) < 30:
    _a, _b, _r = _rng.uniform(-0.40, 0.40), _rng.uniform(0.09, 0.95), _rng.uniform(0.010, 0.021)
    if abs(_a) < (0.30 if _b < 0.6 else 0.36 - 0.9 * max(0.0, _b - 0.78)) and all(math.hypot(_a - h[0], _b - h[1]) > 0.07 for h in HOLES):
        HOLES.append((_a, _b, _r))


class Sel:
    """The texels of a mask, worked on as plain columns and put back with done()."""

    def __init__(self, p, mask):
        self.p, self.m = p, mask
        P, N = p.P[mask], p.N[mask]
        self.x, self.y, self.z = P[:, 0], P[:, 1], P[:, 2]
        self.nx, self.ny, self.nz = N[:, 0], N[:, 1], N[:, 2]
        self.c = np.array(p.colour[mask], dtype=np.float64)

    def polar(self, cx, cy, turn=0.0):
        ex, ey = self.x - cx, self.y - cy
        r = np.maximum(np.hypot(ex, ey), 1e-6)
        self.r, self.th = r, np.arctan2(ey, ex) + math.radians(turn)
        self.out = (self.nx * ex + self.ny * ey) / r
        self.ex, self.ey = r * np.cos(self.th), r * np.sin(self.th)
        return self

    def fill(self, m, colour, amount=1.0):
        a = amount[m][:, None] if isinstance(amount, np.ndarray) else amount
        self.c[m] = self.c[m] * (1 - a) + np.array(colour)[None, :] * a

    def all(self, colour, amount=1.0):
        self.fill(np.ones(self.x.shape, bool), colour, amount)

    def done(self):
        self.p.colour[self.m] = np.clip(self.c, 0, 1)


def wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


def step(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def gloss(p, mask, amount=0.45, power=9.0, light=(-0.45, -0.62, 0.64)):
    """The shine of icing and glaze: one soft highlight where the surface faces the window."""
    if not mask.any():
        return
    l = np.array(light) / np.linalg.norm(light)
    s = np.clip(p.N[mask] @ l, 0, 1) ** power
    p.colour[mask] = 1 - (1 - p.colour[mask]) * (1 - amount * s)[:, None]


def edge_distance(a, b, outline):
    d = np.full(a.shape, 9.0)
    n = len(outline)
    for i in range(n):
        (x0, y0), (x1, y1) = outline[i], outline[(i + 1) % n]
        ex, ey = x1 - x0, y1 - y0
        t = np.clip(((a - x0) * ex + (b - y0) * ey) / (ex * ex + ey * ey), 0, 1)
        d = np.minimum(d, np.hypot(a - (x0 + t * ex), b - (y0 + t * ey)))
    return d


def crumb(s, m, a, b):
    """A cut face of bread (a across, b up the section): pale crumb, air holes, the crust round it."""
    if not m.any():
        return
    d = edge_distance(a, b, LOAF)
    col = np.tile(np.array([0.95, 0.88, 0.73]), (a.size, 1))
    for hy, hz, hr in HOLES:
        hole = ((a - hy) / 1.5) ** 2 + (b - hz) ** 2 < hr * hr
        col[hole] = (0.82, 0.71, 0.53)
    col[d < 0.075] = (0.90, 0.78, 0.57)                           # the crumb browns towards the crust
    crust = np.array([0.74, 0.47, 0.20])[None, :] + (np.array([0.50, 0.26, 0.09]) - np.array([0.74, 0.47, 0.20]))[None, :] * step(0.45, 0.85, b)[:, None]
    rind = d < 0.05
    col[rind] = crust[rind]
    s.c[m] = col[m]


def crust(s, m, zz):
    """The outside of a loaf: golden where the tin shaped it, deep brown on the crown."""
    lo, hi, top = np.array([0.87, 0.63, 0.31]), np.array([0.60, 0.31, 0.11]), np.array([0.74, 0.43, 0.16])
    t = step(0.50, 0.70, zz)
    col = lo[None, :] + (hi - lo)[None, :] * t[:, None]
    col += (top - hi)[None, :] * step(0.86, 1.03, zz)[:, None]     # the very top a shade paler: it caught less of the oven's floor
    col *= (0.90 + 0.10 * step(0.0, 0.25, zz))[:, None]
    s.c[m] = col[m]


def slashes(s, m, cx, cy, half, width, colour, rim=None):
    """Three scores across a loaf's top, pointed at both ends."""
    ca, sa = math.cos(math.radians(62)), math.sin(math.radians(62))
    for dx in SLASHES:
        ex, ey = s.x - (cx + dx), s.y - cy
        along, across = ex * ca + ey * sa, -ex * sa + ey * ca
        taper = np.clip(1 - (along / half) ** 2, 0, 1)
        if rim:
            s.fill(m & (np.abs(across) < (width + 0.022) * taper + 0.0) & (np.abs(along) < half), rim)
        s.fill(m & (np.abs(across) < width * taper) & (np.abs(along) < half * 0.97), colour)


def cake_face(s, m, r, z):
    """A cut face of the cake: two layers of sponge, cream and jam between, icing round it, glaze on top."""
    if not m.any():
        return
    col = np.tile(np.array([0.98, 0.83, 0.47]), (r.size, 1))
    pores = jp_noise(np.stack([r * 1.0, z * 1.0, r * 0.0], axis=1), 0.03, 11)
    col[pores > 0.74] = (0.90, 0.70, 0.36)
    mid = (ZB + ZT) / 2 + 0.008 * np.sin(r * 26.0)
    col[np.abs(z - mid) < 0.05] = CREAMC
    col[np.abs(z - mid) < 0.016] = JAM
    col[z < ZB + 0.035] = (0.84, 0.58, 0.26)                      # the baked underside
    col[(z > mid + 0.05) & (z < mid + 0.068)] = (0.88, 0.64, 0.30)
    col[(r > R - 0.05) | (z > ZT - 0.045)] = PINKC
    col[(z > ZT - 0.012) | ((r > R - 0.002) & (z > LIP - 0.002))] = CHOCC
    s.c[m] = col[m]


def jp_noise(pts, cell, seed):
    return H.jp.noise(pts, cell, seed)


def paint_cake(p, label, cx, cy, turn, cuts):
    """The iced cake's body: pink icing, a chocolate glaze that drips, sprinkles; `cuts` are its cut faces (degrees),
    `turn` the angle of the whole cake that this piece's zero is (so the slice carries the drips and sprinkles it took)."""
    s = Sel(p, H.part(p, f"{label}_Body")).polar(cx, cy)
    face = np.zeros(s.x.shape, bool)
    for deg in cuts:
        a = math.radians(deg)
        off = (s.x - cx) * -math.sin(a) + (s.y - cy) * math.cos(a)
        face |= (np.abs(off) < 0.006) & (np.abs(s.nx * -math.sin(a) + s.ny * math.cos(a)) > 0.9) & ((s.x - cx) * math.cos(a) + (s.y - cy) * math.sin(a) > -0.01)
    skin = ~face
    th = s.th + math.radians(turn)
    s.fill(skin, PINKC)
    s.fill(skin & (s.z < ZB + 0.12) & (s.nz < 0.5), (0.93, 0.47, 0.60), 0.6 * (1 - step(ZB + 0.02, ZB + 0.12, s.z)))
    s.fill(skin & (s.z > LIP - 0.003), CHOCC)
    side = skin & (s.z <= LIP) & (s.out > 0.5)
    for deg, length in DRIPS:
        arc = wrap(th - math.radians(deg)) * R
        end = LIP - length
        drip = (np.abs(arc) < 0.05) & (s.z > end) | (arc * arc + (s.z - end) ** 2 < 0.058 ** 2)
        s.fill(side & drip, CHOCC)
        s.fill(side & (np.abs(arc + 0.022) < 0.009) & (s.z > end + 0.01) & (s.z < LIP - 0.03), (0.60, 0.36, 0.24), 0.8)      # a streak of light down each drip
    top = skin & (s.nz > 0.5) & (s.z > ZT)
    ex, ey = s.r * np.cos(th), s.r * np.sin(th)
    rng = np.random.default_rng(4)
    for k in range(34):
        rho, a, b = 0.07 + 0.31 * math.sqrt(rng.random()), rng.random() * 2 * math.pi, rng.random() * math.pi
        px, py = ex - rho * math.cos(a), ey - rho * math.sin(a)
        along, across = px * math.cos(b) + py * math.sin(b), -px * math.sin(b) + py * math.cos(b)
        s.fill(top & (np.abs(along) < 0.042) & (np.abs(across) < 0.014), SPRINKLE[k % 4])
    cake_face(s, face, s.r, s.z)
    s.done()
    b = Sel(p, H.part(p, f"{label}_Border")).polar(cx, cy)
    bead = np.abs(((np.degrees(b.th + math.radians(turn)) / 15.0) % 1.0) - 0.5)
    b.fill((bead > 0.40) & (b.out > 0.2), (0.80, 0.72, 0.58), 0.7)
    b.done()


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    M = lambda *names: H.part(p, *names)      # noqa: E731

    # ---- tins and the tray: dark non-stick, a paler rolled rim and top
    s = Sel(p, M("*_Tin"))
    s.fill((s.z > 0.585), (0.40, 0.42, 0.48), 0.75)
    s.fill((np.abs(s.z - 0.10) < 0.02) & (s.nz < 0.5) & (s.y > ROW - 0.9), (0.36, 0.38, 0.44), 0.7)
    s.done()
    s = Sel(p, M("*_Tray"))
    s.fill(s.nz > 0.5, (0.38, 0.40, 0.46), 0.75)
    s.done()

    # ---- cake batter: a pale spiral where the spatula left it; the sponge: golden, browner at the tin
    cx, cy = AT["CakeRaw"]
    s = Sel(p, M("CakeRaw_Batter")).polar(cx, cy)
    turn = (s.r / 0.17 - s.th / (2 * math.pi)) % 1.0
    s.fill((np.abs(turn - 0.5) < 0.17) & (s.r < 0.64) & (s.r > 0.03), (1.0, 0.96, 0.80), 0.75)
    s.fill((np.abs(turn - 0.76) < 0.045) & (s.r < 0.64) & (s.r > 0.06), (0.93, 0.78, 0.46), 0.7)
    s.done()
    cx, cy = AT["CakeBaked"]
    s = Sel(p, M("CakeBaked_Sponge")).polar(cx, cy)
    s.all((0.98, 0.76, 0.36))
    s.fill(s.r > 0.30, (0.80, 0.50, 0.20), step(0.30, 0.68, s.r) * 0.85)
    for a0, a1, rad in ((20, 150, 0.33), (200, 300, 0.24)):                       # where the crown split as it rose
        a = np.degrees(s.th) % 360
        rr_ = rad + 0.03 * np.sin(np.radians(a) * 5)
        on = (a > a0) & (a < a1)
        w = 0.030 * np.sin(np.pi * np.clip((a - a0) / (a1 - a0), 0, 1))
        s.fill(on & (np.abs(s.r - rr_) < w + 0.014), (0.74, 0.44, 0.17))
        s.fill(on & (np.abs(s.r - rr_) < w), (1.0, 0.90, 0.60))
    s.done()

    # ---- the iced cake, whole, cut and as a slice
    paint_cake(p, "CakeIced", *AT["CakeIced"], 0.0, ())
    paint_cake(p, "CakeCut", *AT["CakeCut"], 0.0, (WEDGE[1], WEDGE[0]))
    paint_cake(p, "CakeSlice", *TIP, WEDGE[0], (0.0, 60.0))
    for label in ("CakeIced", "CakeCut"):
        s = Sel(p, M(f"{label}_Board")).polar(*AT[label])
        s.fill((s.nz > 0.3) & (s.r > 0.85), CORAL)
        s.done()
    s = Sel(p, M("CakeSlice_Plate")).polar(*AT["CakeSlice"])
    rim = (s.nz > 0.2) & (s.z > 0.085)
    s.fill(rim & (s.r > 0.575) & (s.r < 0.665), CORAL)
    s.fill(rim & (s.r > 0.525) & (s.r < 0.545), TEAL)
    s.done()
    s = Sel(p, M("*_Berry"))
    s.fill(s.z < ZT + 0.165, (0.62, 0.05, 0.12), 0.5)
    s.done()

    # ---- cupcakes: striped paper; pale batter; domed golden tops
    for label in ("CupcakesRaw", "CupcakesBaked", "Cupcake"):
        s = Sel(p, M(f"{label}_Case"))
        centres = [AT[label]] if label == "Cupcake" else [(AT[label][0] + dx, AT[label][1] + dy) for dx, dy in CUPS]
        for cx, cy in centres:
            near = (np.abs(s.x - cx) < 0.36) & (np.abs(s.y - cy) < 0.33)
            th = np.arctan2(s.y - cy, s.x - cx)
            s.fill(near & (np.cos(12 * th) > 0.15) & (s.nz < 0.6), (1.0, 0.80, 0.72), 0.85)
        s.fill(s.nz > 0.6, (1.0, 0.86, 0.80), 0.8)
        s.done()
    for label, part in (("CupcakesRaw", "Batter"), ("CupcakesBaked", "Top")):
        s = Sel(p, M(f"{label}_{part}"))
        for dx, dy in CUPS:
            cx, cy = AT[label][0] + dx, AT[label][1] + dy
            near = (np.abs(s.x - cx) < 0.36) & (np.abs(s.y - cy) < 0.33)
            r = np.hypot(s.x - cx, s.y - cy)
            if part == "Batter":
                s.fill(near & (np.hypot(s.x - cx + 0.07, s.y - cy - 0.05) < 0.07), (1.0, 0.97, 0.82), 0.8)     # a dab of light on wet batter
            else:
                s.fill(near, (0.99, 0.78, 0.38))
                s.fill(near, (0.80, 0.50, 0.20), step(0.12, 0.33, r) * 0.9)
                s.fill(near & (np.abs(s.x - cx + 0.02) < 0.10) & (np.abs(s.y - cy - 0.3 * (s.x - cx)) < 0.022 * (1 - ((s.x - cx + 0.02) / 0.10) ** 2)), (1.0, 0.90, 0.60))
        s.done()
    cx, cy = AT["Cupcake"]
    s = Sel(p, M("Cupcake_Cake")).polar(cx, cy)
    s.all((0.90, 0.62, 0.28))
    s.done()
    s = Sel(p, M("Cupcake_Icing")).polar(cx, cy)
    rng = np.random.default_rng(9)
    for k in range(22):
        a, zz = rng.random() * 2 * math.pi, 0.57 + 0.36 * rng.random()
        s.fill((np.abs(wrap(s.th - a)) * s.r < 0.036) & (np.abs(s.z - zz) < 0.013) & (s.out > 0.1), SPRINKLE[1 + k % 3] if k % 4 else CORAL)
    s.done()
    s = Sel(p, M("Cupcake_Stem"))
    s.all((0.36, 0.44, 0.14))
    s.done()

    # ---- cookies: dough then golden, browner at the edge, a crack or two; the paper they lie on
    for label, part in (("CookiesRaw", "Dough"), ("CookiesBaked", "Cookie"), ("Cookie", "Body")):
        s = Sel(p, M(f"{label}_{part}"))
        spots = [(0.0, 0.0)] if label == "Cookie" else SPOTS
        for i, (sx, sy) in enumerate(spots):
            cx, cy = AT[label][0] + sx, AT[label][1] + sy
            near = (np.abs(s.x - cx) < 0.34) & (np.abs(s.y - cy) < 0.34)
            ex, ey = s.x - cx, s.y - cy
            r, th = np.hypot(ex, ey), np.arctan2(ey, ex)
            if part != "Dough":
                s.fill(near, (0.95, 0.72, 0.38))
                edge = 0.17 if label == "CookiesBaked" else 0.20
                s.fill(near, (0.74, 0.45, 0.18), step(edge - 0.05, edge + 0.07, r) * 0.9)
                for k in range(3):                                                    # cracks: short pale arcs
                    a0 = 0.9 + 2.1 * k + 0.7 * i
                    d = wrap(th - a0)
                    s.fill(near & (s.nz > 0.5) & (np.abs(d) < 0.55) & (np.abs(r - (0.10 + 0.035 * k + 0.03 * d)) < 0.016 * (1 - (d / 0.55) ** 2) + 0.006), (1.0, 0.86, 0.56))
            for k in range(0 if label == "Cookie" else 3):                            # chips under the surface
                a = 2.3 * k + 1.1 * i + 0.4
                rho = 0.145 if part != "Dough" else 0.12
                px, py = ex - rho * math.cos(a), ey - rho * math.sin(a)
                s.fill(near & (px * px + py * py < 0.032 ** 2), CHOCC)
        if label == "Cookie":                                                         # the bitten edge: paler crumb, a chip cut through
            cx, cy = AT["Cookie"]
            bite = np.zeros(s.x.shape, bool)
            for deg, dist, br in BITES:
                bx, by = cx + dist * math.cos(math.radians(deg)), cy + dist * math.sin(math.radians(deg))
                bite |= (np.hypot(s.x - bx, s.y - by) < br + 0.012)
            bite &= (np.abs(s.nz) < 0.5) & (np.hypot(s.x - cx, s.y - cy) < 0.285)
            s.fill(bite, (0.99, 0.84, 0.54))
            s.fill(bite & (s.z < 0.022), (0.80, 0.52, 0.22))
            s.fill(bite & (np.abs(s.z - 0.065) < 0.022) & (np.abs(wrap(np.arctan2(s.y - cy, s.x - cx) - math.radians(34))) < 0.10), CHOCC)
        s.done()
    for label in ("CookiesRaw", "CookiesBaked"):
        s = Sel(p, M(f"{label}_Paper"))
        s.all((0.95, 0.91, 0.82))
        if label == "CookiesBaked":
            for sx, sy in SPOTS:
                s.fill(np.hypot(s.x - AT[label][0] - sx, s.y - AT[label][1] - sy) < 0.325, (0.88, 0.80, 0.64), 0.8)
        s.done()

    # ---- bread: smooth dough scored three times; the crust; cut faces of crumb
    cx, cy = AT["LoafRaw"]
    s = Sel(p, M("LoafRaw_Dough"))
    slashes(s, s.nz > 0.3, cx, cy, 0.24, 0.022, (0.80, 0.68, 0.48))
    s.done()
    for label, part, z0 in (("LoafBaked", "Loaf", 0.03), ("Loaf", "Body", 0.0), ("LoafSliced", "Loaf", 0.0)):
        cx, cy = AT[label]
        if label == "LoafSliced":
            cx = CUT_X + 0.65 + 0.21
        s = Sel(p, M(f"{label}_{part}"))
        every = np.ones(s.x.shape, bool)
        crust(s, every, s.z - z0)
        slashes(s, (s.nz > 0.25) & (s.z - z0 > 0.75), cx, cy, 0.30, 0.05, (0.97, 0.85, 0.58), rim=(0.50, 0.25, 0.09))
        if label == "LoafSliced":
            crumb(s, (s.nx < -0.9) & (s.x < CUT_X + 0.006), s.y - cy, s.z)
        s.done()
    cy = AT["LoafSliced"][1]
    for name, px, degrees, part, yy in [(n, px, d, f"LoafSliced_{n}", cy) for n, px, d in SLICES] + [("Flat", FLAT, 90.0, "BreadSlice_Body", AT["BreadSlice"][1])]:
        ca, sa = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
        s = Sel(p, M(part))
        d, zz = (s.x - px) * ca + s.z * sa, -(s.x - px) * sa + s.z * ca            # across the slice's thickness, up its section
        crust(s, np.ones(s.x.shape, bool), zz)
        crumb(s, np.abs(s.nx * ca + s.nz * sa) > 0.7, s.y - yy, zz)
        s.done()

    H.jobs(p, c, "colour")
    H.shade(p, occlusion=0.70, light=0.16, edge=0.10)
    gloss(p, M("CakeIced_Body", "CakeCut_Body", "CakeSlice_Body") & (z > ZB + 0.02), amount=0.40)
    gloss(p, M("*_Berry", "Cupcake_Cherry"), amount=0.6, power=12.0)
    gloss(p, M("*_Batter"), amount=0.35, power=7.0)
    gloss(p, M("*_Rosette", "Cupcake_Icing", "*_Border", "*_Board", "*_Plate"), amount=0.25)
    del x, y
