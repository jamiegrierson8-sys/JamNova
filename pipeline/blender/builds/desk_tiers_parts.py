"""Parts the desk tiers share (C43): a display built round a painted screen, three kinds of stand, a
keyboard laid out from rows of keys, a mouse on the approved mouse's sections, a mat.

The approved desk setup (`desk_setup_v4.py`, with `desk_setup_v3.py` under it) is the benchmark and is
imported read-only: its frames, its `Thing`, its small helpers. What it builds with fixed sizes and
colours (display, keyboard, mouse) is written again here with those as arguments, so each tier can be
a different object and not a recolour. Nothing approved is edited.
"""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import desk_set_common as common  # noqa: E402  (not reloaded here: LESSONS rule 45)
from desk_set_common import ALU, CAPS, DARK, RUBBER, STEEL, Frame, UP, along, at, chamfer, cut, cutrect, kit, lathe, ngon, prism, rect, ring  # noqa: E402
import pc_tiers_v2 as tiers      # noqa: E402  (read only)
import camera_tiers_v2 as v2     # noqa: E402  (helpers only)
import desk_setup_v3 as v3       # noqa: E402  (read only)
import desk_setup_v4 as v4       # noqa: E402  (read only: the approved setup)
import desk_tiers_layout as layout  # noqa: E402

SCALE = v3.SCALE
F, B, R, L = v3.F, v3.B, v3.R, v3.L             # front p(x, z) to -Y; back p(-x, z); right p(y, z); left p(-y, z)
Thing, box, knob, disc, rod, badge, pin, profile, ccw, slots_row = v3.Thing, v3.box, v3.knob, v3.disc, v3.rod, v3.badge, v3.pin, v3.profile, v3.ccw, v3.slots_row
GLASS, WHITE, CREAM, TAN, RED, COAT, BLACK, GRAPHITE, VIOLET, INDIGO, LIGHT = (v3.GLASS, v3.WHITE, v3.CREAM, v3.TAN, v3.RED, v3.COAT, v3.BLACK,
                                                                           v3.GRAPHITE, v3.VIOLET, v3.INDIGO, v3.LIGHT)
WALNUT, PINE, GOLD, OFFWHITE = (3, 3), (7, 3), (0, 1), (4, 1)     # painted by desk_tiers_atlas.py; OFFWHITE only below tier 5
inset = kit.inset


def skin(tier):
    name = f"JamNova_DeskTier{tier:02d}"
    mat = bpy.data.materials.get(name)
    if mat is None:
        path = os.path.join(common.ROOT, "assets", "textures", "desk-tiers", f"desk-tier-{tier:02d}-atlas.png")
        mat = kit.atlas_material(name, bpy.data.images.load(path, check_existing=True))
    return mat


def spike(x, y, z0, z1, r, lean=(0.0, 0.0), sides=5, tip=0.22, turn=0.0):
    """A shard: a prism that narrows to a small flat tip, leaning."""
    ring_ = lambda cx, cy, rr: [(cx + rr * math.cos(math.radians(turn + 360 * k / sides)), cy + rr * math.sin(math.radians(turn + 360 * k / sides)))  # noqa: E731
                                for k in range(sides)]
    return kit.loft(UP, [(ring_(x, y, r), z0), (ring_(x + lean[0], y + lean[1], r * tip), z1)])


# --------------------------------------------------------------------------- displays
def display(c, tier, key, zc, chin=0.46, rim=0.09, bez=0.16, face=0.22, back=0.20, corner=0.10, shell=(GRAPHITE, 0.22, 0.58),
            bezel=(BLACK, 0.25, 0.55), light=LIGHT, mark=True, button=True, trim=None):
    """A display built round its painted screen: a shell, a bezel plate seated in it with the window sunk in,
    the screen deep in the window, and on the chin the mark, a line (lit, or `trim`) and the power button."""
    ww, wh = layout.window(tier, key)
    W, H = ww + 2 * (rim + bez), wh + chin + rim + 2 * bez
    zb = zc - H / 2
    sh = c.body("Shell", chamfer(prism(F, cutrect(0, zc, W, H, corner), -back, face), width=0.04), c.t(*shell))
    bz0, bz1 = zb + chin, zc + H / 2 - rim
    wz = (bz0 + bz1) / 2
    sh.seat("Bezel", F, face, cutrect(0, wz, W - 2 * rim, bz1 - bz0, max(0.05, corner - 0.586 * rim)), c.t(*bezel), slots=[rect(0, wz, ww, wh)], depth=0.17, sdepth=0.12, width=0.015)
    g = face - 0.085
    c.add("Screen", v4.screen_uv(F, 0, wz, ww - 0.03, wh - 0.03, layout.region(tier, key)), prism(F, rect(0, wz, ww - 0.03, wh - 0.03), g - 0.07, g))
    zl = zb + chin / 2 + 0.01
    if mark:
        badge(sh, F, face, -W / 2 + 0.52, zl, c.t(STEEL, 0.30, 0.60))
    if light or trim:
        w = min(1.5, W - 1.7)
        sh.line("Glow" if light else "Trim", F, face, 0.0, zl, w, 0.13, along((1, 0, 0), -w / 2, w / 2, *light) if light else c.t(*trim))
    if button:
        c.add("Buttons", c.t(ALU, 0.50, 0.90), knob(F, W / 2 - 0.36, zl, face - 0.02, 0.075, 0.06, sides=12))
    return sh, W, H


def housing(c, zc, hw, hz, hd, back=0.20, paint=(CAPS, 0.45, 0.85), vents=True, ports=True):
    """The block behind a display: vents sunk in its top, a port plate low on its back. Returns (body, its back y)."""
    y1 = back + hd
    hs = c.body("Housing", box(-hw, hw, back, y1, zc + hz[0], zc + hz[1], c=0.12, e=0, top=0.05, bottom=0.05), c.t(*paint))
    plate = c.t(STEEL, 0.12, 0.38)
    if vents:
        n = int((2 * hw - 0.8) / 0.5)
        hs.seat("Vents", UP, zc + hz[1], cutrect(0, back + hd / 2, 2 * hw - 0.7, hd - 0.20, 0.04), plate,
                slots=[rect((k - (n - 1) / 2) * 0.5, back + hd / 2, 0.30, hd - 0.34) for k in range(n)], sdepth=0.04)
    if ports:
        w = min(2.2, 2 * hw - 0.5)
        k = max(2, int(w / 0.5))
        hs.seat("Ports", B, y1, cutrect(0, zc + hz[0] + 0.33, w, 0.34, 0.05), plate,
                slots=[rect((i - (k - 1) / 2) * (w - 0.4) / (k - 1), zc + hz[0] + 0.33, 0.26, 0.14) for i in range(k)])
    return hs, y1


def stand_neck(c, yb, zc, bw=2.9, bd=1.86, bc=0.42, metal=(STEEL, 0.35, 0.75), bright=(ALU, 0.50, 0.92), dark=(CAPS, 0.55, 0.95), neck=(GRAPHITE, 0.45, 0.85)):
    """The approved monitor's stand: a hinge barrel, a raked neck with a cable slot, a cut-corner base with a slotted inlay."""
    zh = zc - 0.20
    c.add("Stand_Metal", c.t(*metal), box(-0.34, 0.34, yb - 0.04, yb + 0.16, zh - 0.26, zh + 0.26, e=0.03))
    c.add("Hinge", c.t(RUBBER, 0.25, 0.60), lathe(R, yb + 0.24, zh, [(0.17, -0.52), (0.20, -0.49), (0.20, 0.49), (0.17, 0.52)], sides=16))
    c.add("Stand_Bright", c.t(*bright), disc(R, yb + 0.24, zh, 0.52, 0.56, 0.12), disc(L, -(yb + 0.24), zh, 0.52, 0.56, 0.12))
    bm = profile(R, [(yb + 0.04, 0.14), (yb + 0.60, 0.14), (yb + 0.68, zh + 0.30), (yb + 0.32, zh + 0.30)], -0.36, 0.36, 0.04)
    c.add("Stand", c.t(*neck), cut(bm, prism(F, cutrect(0, max(0.85, 0.38 * zh), 0.30, min(0.66, 0.3 * zh), 0.06), -(yb + 1.1), -(yb - 0.4))))
    c.add("Stand_Metal", c.t(*metal), box(-0.46, 0.46, yb - 0.04, yb + 0.70, 0.13, 0.30, e=0.03, top=0.04))
    base = c.body("Base", chamfer(prism(UP, cutrect(0, yb - 0.24, bw, bd, bc), 0.0, 0.15), width=0.035, where=at(UP, 0.15)), c.t(*dark))
    base.seat("Base_Plate", UP, 0.15, cutrect(0, yb - 0.64, min(1.5, bw - 1.2), 0.44, 0.06), c.t(STEEL, 0.12, 0.38), slots=slots_row(0, yb - 0.64, 4, 0.30, 0.10, 0.20))


def clamp(c, yb, zc, metal=(STEEL, 0.35, 0.75), bright=(ALU, 0.50, 0.92), dark=(CAPS, 0.55, 0.95)):
    """The block that holds a display on a round column, with its dial."""
    yc = yb + 0.42
    c.add("Stand_Metal", c.t(*metal), box(-0.22, 0.22, yb - 0.04, yc - 0.20, zc - 0.18, zc + 0.18, e=0.03))
    c.add("Stand", c.t(*dark), box(-0.30, 0.30, yc - 0.27, yc + 0.27, zc - 0.30, zc + 0.30, c=0.08, e=0, top=0.04, bottom=0.04))
    v2.dial(c, "Stand_Bright", c.t(*bright), R, yc, zc, 0.30, 0.15, 0.14, n=8)


def stand_pole(c, yb, zc, foot=1.72, fc=0.50, top=None, metal=(STEEL, 0.35, 0.75), bright=(ALU, 0.50, 0.92), dark=(CAPS, 0.55, 0.95), sides=12, r=0.16):
    """The approved upright monitor's stand: a round column through a clamp block with a dial, a cut-square foot. Any height."""
    yc, zt = yb + 0.42, (top if top is not None else zc + 0.80)
    clamp(c, yb, zc, metal, bright, dark)
    c.add("Stand_Bright", c.t(*bright), lathe(UP, 0, yc, [(r, 0.12), (r, zt), (r - 0.03, zt + 0.04)], sides=sides))
    c.add("Stand_Metal", c.t(*metal), lathe(UP, 0, yc, [(r + 0.20, 0.13), (r + 0.20, 0.22), (r + 0.11, 0.30)], sides=sides))
    base = c.body("Base", chamfer(prism(UP, cutrect(0, yc - 0.40, foot, foot, fc), 0.0, 0.15), width=0.035, where=at(UP, 0.15)), c.t(*dark))
    base.seat("Base_Plate", UP, 0.15, cutrect(0, yc - 0.40 - foot * 0.2, 0.9, 0.34, 0.05), c.t(STEEL, 0.12, 0.38),
              slots=slots_row(0, yc - 0.40 - foot * 0.2, 3, 0.26, 0.08, 0.16))


def stand_vee(c, yb, zc, spread=1.7, reach=1.5, metal=(STEEL, 0.35, 0.75), bright=(ALU, 0.50, 0.92), dark=(CAPS, 0.55, 0.95), neck=(GRAPHITE, 0.45, 0.85)):
    """A gaming stand: the hinged neck over one chevron foot whose two arms reach forward."""
    zh = zc - 0.20
    c.add("Stand_Metal", c.t(*metal), box(-0.34, 0.34, yb - 0.04, yb + 0.16, zh - 0.26, zh + 0.26, e=0.03))
    c.add("Hinge", c.t(RUBBER, 0.25, 0.60), lathe(R, yb + 0.24, zh, [(0.17, -0.52), (0.20, -0.49), (0.20, 0.49), (0.17, 0.52)], sides=16))
    c.add("Stand_Bright", c.t(*bright), disc(R, yb + 0.24, zh, 0.52, 0.56, 0.12), disc(L, -(yb + 0.24), zh, 0.52, 0.56, 0.12))
    c.add("Stand", c.t(*neck), profile(R, [(yb + 0.02, 0.14), (yb + 0.62, 0.14), (yb + 0.66, zh + 0.30), (yb + 0.32, zh + 0.30)], -0.30, 0.30, 0.04))
    f = yb - reach
    foot = [(-spread - 0.22, f), (-spread + 0.22, f), (0.0, yb - 0.10), (spread - 0.22, f), (spread + 0.22, f), (0.46, yb + 0.74), (-0.46, yb + 0.74)]
    c.add("Base", c.t(*dark), chamfer(prism(UP, ccw(foot), 0.0, 0.17), width=0.035, where=at(UP, 0.17)))
    c.add("Stand_Metal", c.t(*metal), box(-0.40, 0.40, yb - 0.02, yb + 0.68, 0.15, 0.31, e=0.03, top=0.04))


STANDS = {"neck": stand_neck, "pole": stand_pole, "vee": stand_vee}


def monitor(tier, key, suffix="", zc=2.95, top=None, house=(1.9, (-1.05, 1.15), 0.46), house_paint=(CAPS, 0.45, 0.85), vents=True, ports=True,
            stand="neck", stand_kw=None, extra=None, **look):
    """One display on its stand: `monitor-tier-NN` (suffix `-b`, `-l`, … for a tier's further screens)."""
    ww, wh = layout.window(tier, key)
    H = wh + look.get("chin", 0.46) + look.get("rim", 0.09) + 2 * look.get("bez", 0.16)
    c = Thing(f"monitor-tier-{tier:02d}{suffix}", f"MON{tier:02d}{suffix.replace('-', '').upper()}", top or zc + H / 2 + 0.3)
    sh, W, H = display(c, tier, key, zc, **look)
    hs, yb = housing(c, zc, house[0], house[1], house[2], look.get("back", 0.20), house_paint, vents, ports)
    if stand:
        STANDS[stand](c, yb, zc, **(stand_kw or {}))
    if extra:
        extra(c, sh, hs, W, H, zc, yb)
    return c.done()


# --------------------------------------------------------------------------- keyboards
def keyboard(tier, rows, U=0.25, light=LIGHT, dial=True, mark=True, case=(CAPS, 0.45, 0.95), plate=(GRAPHITE, 0.46, 0.30), alpha=(CREAM, 0.62, 0.38),
             mod=(STEEL, 0.12, 0.30), hot=(VIOLET, 0.40, 0.40), HF=0.27, HB=0.47, lift=1.0, corner=0.07, brow=0.75, rest=None, extra=None):
    """The approved keyboard's construction (a wedge tub, a top plate, separate caps standing in a well) for any layout.
    rows: the front row first; an entry is a width in units (a dark key), (width, "a") a light key, (width, "h") an
    accent key, or a negative width (a gap). rest: (depth, paint) for a wrist rest in front."""
    width = lambda e: abs(e[0] if isinstance(e, tuple) else e)                      # noqa: E731
    n, total = len(rows), max(sum(width(e) for e in r) for r in rows)
    HW, D = total * U / 2 + 0.25, len(rows) * U + brow
    YF, YB = -D / 2, D / 2
    c = Thing(f"keyboard-tier-{tier:02d}", f"KEYB{tier:02d}", HB + 0.33)
    a = math.atan2(HB - HF, D)
    K = Frame((0, 0, (HF + HB) / 2), (0, -math.sin(a), math.cos(a)), up=(0, math.cos(a), math.sin(a)))   # the tilted top
    ky = lambda y: y / math.cos(a)                                                 # noqa: E731

    tub = [(YF + 0.07, 0.03), (YB - 0.05, 0.03), (YB, 0.08), (YB, HB - 0.06), (YF, HF - 0.06), (YF, 0.10)]
    c.add("Case", c.t(*case), profile(R, tub, -HW, HW, 0.03))
    top = c.body("Top_Plate", chamfer(prism(K, cutrect(0, 0, 2 * HW - 0.12, ky(D) - 0.12, corner), -0.13, 0.0), width=0.03, where=at(K, 0.0)), kit.flat(*plate))
    c.add("Pads", kit.flat(RUBBER, 0.30, 0.0), *[box(sx * (HW - 0.45) - 0.2, sx * (HW - 0.45) + 0.2, y - 0.09, y + 0.09, 0.0, 0.05, e=0)
                                               for sx in (-1, 1) for y in (YF + 0.22, YB - 0.22)])
    c.add("Port", c.t(STEEL, 0.40, 0.80), box(-0.24, 0.24, YB - 0.03, YB + 0.06, 0.16, 0.32, e=0.02))

    yk = ky(YF + 0.19 + n * U / 2)
    top.pocket(K, 0.0, rect(0, yk, total * U + 0.10, n * U + 0.10), depth=0.09)
    paints = {"a": ("Keys_Light", kit.flat(*alpha)), "h": ("Keys_Accent", kit.flat(*hot)), "d": ("Keys_Dark", kit.flat(*mod))}

    def cap(x, y, w, h):
        bw, bd = w * U - 0.05, U - 0.05
        sections = [(rect(x, y, bw, bd), -0.10), (rect(x, y, bw, bd), 0.05), (rect(x, y, bw - 0.045, bd - 0.045), h)]
        return kit.Piece.of(kit.crease(kit.loft(K, sections), lambda e: True))

    for r, row in enumerate(rows):
        x, off = -total * U / 2, abs(r - (n - 1) / 2) / max(1.0, (n - 1) / 2)
        for e in row:
            w, kind = (e if isinstance(e, tuple) else (e, "d"))
            if w > 0:
                name, paint = paints[kind]
                c.add(name, paint, cap(x + w * U / 2, yk + (r - (n - 1) / 2) * U, w, lift * (0.105 + 0.033 * off)))
            x += abs(w) * U

    kb = ky(YB - 0.265)
    if mark:
        badge(top, K, 0.0, -HW + 0.48, kb, c.t(STEEL, 0.30, 0.60))
    if light:
        w = min(1.7, 2 * HW - 2.3)
        top.line("Glow", K, 0.0, 0.0, kb, w, 0.13, along((1, 0, 0), -w / 2, w / 2, *light))
    if dial:
        v2.dial(c, "Knob", c.t(ALU, 0.50, 0.92), K, HW - 0.45, kb, 0.0, 0.16, 0.19, n=10)
    if rest:
        d, paint = rest
        y1 = YF - 0.10
        c.add("Rest", c.t(*paint), profile(R, [(y1 - d, 0.0), (y1, 0.0), (y1, HF - 0.03), (y1 - d + 0.16, 0.13), (y1 - d, 0.09)], -HW, HW, 0.035))
    if extra:
        extra(c, top, K, HW, YF, YB, HB, kb)
    return c.done()


def keys(spec):
    """Rows from a compact string: 'a' a light key, 'd' a dark key, 'h' an accent key, each followed by its width in
    quarter units when not 1 (a6 = 1.5 units), '_' a quarter-unit gap; rows separated by '/' , the front row first."""
    out = []
    for row in spec.split("/"):
        items, i = [], 0
        row = row.strip()
        while i < len(row):
            ch, j = row[i], i + 1
            while j < len(row) and row[j].isdigit():
                j += 1
            q = int(row[i + 1:j]) / 4 if j > i + 1 else 1.0
            if ch == "_":
                items.append(-(q if j > i + 1 else 0.25))
            elif ch != " ":
                items.append((q, ch))
            i = j
        out.append(items)
    return out


# --------------------------------------------------------------------------- mice
MOUSE = v4.MOUSE                                 # the approved mouse's sections
ACROSS, RISE = v4.ACROSS, v4.RISE


def mouse(tier, sx=1.0, sy=1.0, sz=1.0, rest=0.128, thumbs=2, mode=True, seam=LIGHT, chassis=(RUBBER, 0.20, 0.62), palm=(GRAPHITE, 0.55, 0.95),
          buttons=(GRAPHITE, 0.40, 0.78), thumb=(STEEL, 0.40, 0.80), base=(STEEL, 0.18, 0.45), accent=(VIOLET, 0.45, 0.30), wheel=(ALU, 0.45, 0.92),
          belt=None, glide=True, extra=None):
    """The approved mouse's form (a chassis with a belly and a thumb rest, a palm cover and two button plates over it
    along a hard shoulder line) with its size, its parts and its colours as arguments. seam: a lit seam, or None for a
    plain dark one; belt: light for the base flange; rest: how far the thumb rest stands out (0 for a symmetric mouse)."""
    c = Thing(f"mouse-tier-{tier:02d}", f"MOUSE{tier:02d}", 0.70 * sz)
    rows = tuple((d * sy, w * sx, h * sz, hs * sz) for d, w, h, hs in MOUSE)
    Z0, DROP, LIP, G, END = 0.085, 0.06, 0.035, 0.085, 0.870 * sy

    def dims(d):
        w, h, hs = v3.spline(rows, max(-END, min(END, d)))
        e = max(0.0, abs(d) - END) / 0.035
        return w * (1 - 0.16 * e), h * (1 - 0.25 * e), hs * (1 - 0.25 * e)

    def crown(d, t, lower=0.0):
        w, h, hs = dims(d)
        f = next(f0 + (f1 - f0) * (abs(t) - t0) / (t1 - t0) for (t0, f0), (t1, f1) in zip(RISE, RISE[1:]) if abs(t) <= t1 + 1e-9)
        return (0.86 * w * t, Z0 + hs + (h - hs) * f - lower)

    ledge = lambda d: rest * max(0.0, 1 - ((d / sy - 0.07) / 0.52) ** 2)             # noqa: E731
    skirt = lambda d: 0.012 + 0.11 * dims(d)[2]                                      # noqa: E731

    def wall(d):
        w, h, hs = dims(d)
        return [(0.90 * w, Z0), (w + ledge(d), Z0 + 0.38 * hs), (0.95 * w, Z0 + 0.72 * hs)]

    def body(d):
        w, h, hs = dims(d)
        low = DROP + 0.2 * max(0.0, abs(d) / sy - 0.6)
        return (wall(d) + [crown(d, t, low) for t in ACROSS] + [(-0.95 * w, Z0 + 0.72 * hs), (-w, Z0 + 0.38 * hs), (-0.90 * w, Z0)])

    def cover(d, sink=0.0, tuck=0.0):
        w, h, hs = dims(d)
        xs, zs = 0.86 * w + LIP - tuck, Z0 + hs - sink
        return [(xs, zs - skirt(d)), (xs, zs + 0.006)] + [crown(d, t, sink) for t in ACROSS[1:-1]] + [(-xs, zs + 0.006), (-xs, zs - skirt(d))]

    def button(d, side):
        w, h, hs = dims(d)
        xs, zs = 0.86 * w + LIP, Z0 + hs
        pts = [(xs, zs - skirt(d)), (xs, zs + 0.006)] + [crown(d, t) for t in (0.88, 0.74, 0.60, 0.45, G / (0.86 * w))] + [(G, zs - skirt(d))]
        return pts if side > 0 else tiers.mirror(pts)

    def plate(d, proud):
        (ax, az), (bx, bz) = wall(d)[1:]
        run = math.hypot(bx - ax, bz - az)
        tx, tz = (bx - ax) / run, (bz - az) / run
        at_ = lambda s, out: (ax + tx * s * run + tz * out, az + tz * s * run - tx * out)      # noqa: E731
        s0, s1, k = 0.20, 0.84, 0.022
        return [at_(s0, -0.04), at_(s0, proud - k), at_(s0 + k / run, proud), at_(s1 - k / run, proud), at_(s1, proud - k), at_(s1, -0.04)]

    M = B                                                                           # p(x towards the thumb side (-X), z, depth towards +Y)
    S = lambda ds: tuple(d * sy for d in ds)                                           # noqa: E731
    loft = lambda fn, ds: kit.loft(M, [(fn(d), d) for d in ds], soft=True)             # noqa: E731
    mid = (-0.82, -0.766, -0.70, -0.61, -0.522, -0.42, -0.31, -0.209, -0.10)
    fwd = (0.09, 0.174, 0.27, 0.36, 0.44, 0.522, 0.60, 0.68, 0.748, 0.81)
    whole, back, front = S((-0.875,) + mid + (0.0,) + fwd + (0.875,)), S((-0.90, -0.87) + mid) + (-0.03,), (0.03,) + S(fwd + (0.87, 0.90))
    c.add("Body", c.t(*chassis), v4.lines(loft(body, whole), 17, (1, 2, 3, 13, 14, 15)))
    c.add("Palm", c.t(*palm), v4.lines(loft(cover, back), 13, (1, 5, 7, 11)))
    for side in (1, -1):
        c.add("Buttons", c.t(*buttons), v4.lines(loft(lambda d: button(d, side), front), 8, (1, 5, 6) if side > 0 else (6, 2, 1)))
    c.add("Glow" if seam else "Seam", along((1, 0, 0), -0.55 * sx, 0.55 * sx, *seam) if seam else kit.flat(DARK, 0.6),
          loft(lambda d: cover(d, sink=0.02, tuck=0.012), (-0.03, 0.03)))

    top = lambda d: Z0 + dims(d)[1]                                                  # noqa: E731
    dw = 0.45 * sy
    c.add("Wheel", c.t(*wheel), lathe(R, dw, top(dw) - DROP - 0.02, [(0.085, -0.068), (0.137, -0.046), (0.137, 0.046), (0.085, 0.068)], sides=16))
    if mode:
        dm = 0.165 * sy
        c.add("Accent", kit.flat(*accent), chamfer(prism(UP, cutrect(0, dm, 0.11, 0.20, 0.02), top(dm) - DROP - 0.03, top(dm) + 0.02),
                                                 width=0.015, where=at(UP, top(dm) + 0.02)))
    spans = {0: (), 2: ((-0.33, -0.03), (0.03, 0.33)), 3: ((-0.40, -0.16), (-0.12, 0.12), (0.16, 0.40))}[thumbs]
    for d0, d1 in spans:
        d0, d1 = d0 * sy, d1 * sy
        ds = (d0, d0 + 0.035, d0 + (d1 - d0) * 0.35, d0 + (d1 - d0) * 0.65, d1 - 0.035, d1)
        c.add("Thumb", c.t(*thumb), kit.loft(M, [(plate(d, 0.010 if d in (d0, d1) else 0.045), d) for d in ds]))

    under = S((-0.87,) + mid + (0.0,) + fwd + (0.87,))
    under = (under[0] - 0.035,) + under + (under[-1] + 0.035,)
    plan = lambda k, ds: [(k * dims(d)[0], d) for d in ds] + [(-k * dims(d)[0], d) for d in reversed(ds)]    # noqa: E731
    flange = chamfer(prism(UP, plan(0.975, under), 0.035, Z0 + 0.03), width=0.025, where=at(UP, Z0 + 0.03))
    c.add("Glow" if belt else "Base", along((0, 1, 0), -0.9 * sy, 0.9 * sy, *belt) if belt else c.t(*base), flange)
    if glide:                                   # without it, `extra` builds what the mouse stands on
        c.add("Glide", kit.flat(RUBBER, 0.15, 0.0), prism(UP, plan(0.80, under[1:-1]), 0.0, 0.05))
    if extra:
        extra(c, dims, Z0)
    return c.done()


# --------------------------------------------------------------------------- mats
def mat(tier, outline, paint=(INDIGO, 0.42, 0.20), edge=None, light=None, extra=None):
    """A mat: a thin slab; with `edge` a lower rim of another colour round it, with `light` that rim is lit."""
    c = Thing(f"mousemat-tier-{tier:02d}", f"MAT{tier:02d}", 0.2)
    outline = ccw(list(outline))
    c.add("Mat", kit.flat(*paint), chamfer(prism(UP, outline, 0.0, 0.045), width=0.02, where=at(UP, 0.045)))
    if edge or light:
        xs = [p[0] for p in outline]
        c.add("Glow" if light else "Edge", along((1, 0, 0), min(xs), max(xs), *light) if light else kit.flat(*edge),
              ring(UP, inset(outline, -0.07), outline, 0.0, 0.026))
    if extra:
        extra(c)
    return c.done()
