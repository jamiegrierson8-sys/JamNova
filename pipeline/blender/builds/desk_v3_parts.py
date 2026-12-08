"""What the desks share (C72): monitors, keyboards, mice, mats. Each is drawn into a desk as groups
named `G_...`, so it is painted into the equipment's texture, and each says where its pictures go.

Everything takes a place on the desk (x, y, z of the surface it stands on) and a `yaw` in degrees:
0 faces the user (who sits at -y); a positive yaw turns the thing's face towards -x, as a screen on
the right of the desk is turned in. Sizes are studs.

The mouse keeps the size of the approved desk's (0.58 x 0.90 x 0.34: C44 made that a strict rule).
"""
import math

import numpy as np

import desk_tiers_v3 as D
import desk_v3_palette as pal
from desk_tiers_v3 import Frame, ccw, chamfer, common, cutrect, kit, lathe, prism, rect, ring, rrect

MOUSE = (0.58, 0.90, 0.335)


# --------------------------------------------------------------------------- places
def face(x, y, z, yaw=0.0):
    """The drawing plane of something that faces the user: p(across, up, towards the user)."""
    a = math.radians(yaw)
    return Frame((x, y, z), (-math.sin(a), -math.cos(a), 0.0))


def top(x, y, z, yaw=0.0):
    """The drawing plane of something lying on the desk, seen from above: p(across, away from the user, up)."""
    a = math.radians(yaw)
    return Frame((x, y, z), (0, 0, 1), up=(math.sin(a), math.cos(a), 0.0))


def side(x, y, z, yaw=0.0):
    """The side elevation of something lying on the desk: p(away from the user, up, across)."""
    a = math.radians(yaw)
    return Frame((x, y, z), (math.cos(a), -math.sin(a), 0.0))


# --------------------------------------------------------------------------- monitors
def monitor(c, x, y, z, w, h, pic, yaw=0.0, lift=0.55, t=0.12, bezel=0.06, chin=0.0, stand="foot", tag="", shell=None, trim=None, metal=None,
            foot=None, led=True, tilt_back=0.0, bulge=True):
    """A flat screen facing the user: a shell `w` by `h` (bezel included) whose lower edge is `lift`
    above the surface at z, the picture `pic` on its screen, and a stand ("foot", "arm" or None).
    `tag` names its groups apart (G_Screen<tag>) when a desk has several. `chin` is extra bezel
    under the screen. Returns its drawing plane and the screen's centre and size in it."""
    fr = face(x, y, z, yaw)
    shell = shell or c.t(D.BLACK, 0.45, 0.85)
    trim = trim or c.t(D.GRAPHITE, 0.40, 0.80)
    metal = metal or c.t(D.GUNMETAL, 0.40, 0.85)
    cz = lift + h / 2
    add = c.add
    add("G_Mon", shell, chamfer(prism(fr, rect(0, cz, w, h), -t, 0.0), width=0.02))
    sw, sh, scz = w - 2 * bezel, h - 2 * bezel - chin, cz + chin / 2
    add("G_Mon", trim, ring(fr, rect(0, cz, w, h), rect(0, scz, sw, sh), -0.005, 0.028))
    add("G_Screen" + tag, kit.flat(D.DARK, 0.6), prism(fr, rect(0, scz, sw + 0.01, sh + 0.01), -0.01, 0.016))      # clear of the shell's face on the largest desks
    c.picture("lit", "G_Screen" + tag, fr, 0, scz, sw, sh, pic, depth=0.016, tol=0.01, cos=0.9)
    if bulge:
        add("G_Mon", shell, chamfer(prism(fr, cutrect(0, cz, w * 0.52, h * 0.56, 0.08), -t - 0.10, -t + 0.01), width=0.03))
    if led and (chin or bezel >= 0.05):
        add("G_Lit_Led", kit.flat(D.WHITE, 0.95), prism(fr, rect(w / 2 - 0.14, cz - h / 2 + (bezel + chin) / 2, 0.05, 0.022), 0.02, 0.044))     # well clear of the bezel's face
    back = -t - (0.10 if bulge else 0.0)
    if stand == "foot":
        fw = foot or min(1.3, w * 0.42)
        add("G_Stand", metal, chamfer(prism(fr, rect(0, (cz + 0.04) / 2, 0.26, cz - 0.04), back - 0.07, back + 0.01), width=0.015))
        add("G_Stand", metal, chamfer(prism(fr, cutrect(0, 0.035, fw, 0.07, 0.02), back - 0.34, 0.16), width=0.015))
    elif stand == "arm":
        add("G_Stand", metal, chamfer(prism(fr, rect(0, cz, 0.34, 0.34), back - 0.07, back + 0.01), width=0.02))
        add("G_Stand", metal, lathe(top(*fr.p(0, 0, back - 0.16), yaw), 0, 0, [(0.065, 0.0), (0.065, cz + 0.10), (0.0, cz + 0.10)], sides=10))
        add("G_Stand", metal, chamfer(prism(fr, rect(0, cz, 0.12, 0.16), back - 0.20, back - 0.05), width=0.012))
        add("G_Stand", metal, chamfer(prism(fr, cutrect(0, 0.06, 0.36, 0.12, 0.02), back - 0.30, back - 0.02), width=0.015))
    return {"fr": fr, "cz": scz, "w": sw, "h": sh, "back": back}


def keyboard(c, x, y, z, w=2.9, d=1.1, layout="tkl", pic="keys", yaw=0.0, front=0.10, back=0.24, margin=0.07, key=0.085, case=None, caps=None,
             glow=None, lit=False, row_gap=0.14, tag=""):
    """A keyboard lying on the surface at z, its middle at (x, y): a wedge-shaped case and, for each
    run of keys in each row of `layout`, a bar that the picture `pic` (drawn by `A.keys` with the
    same layout) turns into keys. `glow` names a picture laid on a lit plate under the keys, seen
    between them; `lit` lays the keys' own picture as light (keys that shine through)."""
    rows = pal.LAYOUTS[layout] if isinstance(layout, str) else layout
    fs, ft = side(x, y, z, yaw), top(x, y, z, yaw)
    case = case or c.t(D.GRAPHITE, 0.40, 0.80)
    caps = caps or kit.flat(D.BLACK, 0.55)
    zc = lambda v: front + (back - front) * (v + d / 2) / d                          # noqa: E731  the case's top at v
    c.add("G_Kb" + tag, case, chamfer(prism(fs, ccw([(-d / 2, 0.0), (d / 2, 0.0), (d / 2, back), (-d / 2, front)]), -w / 2, w / 2), width=0.018))
    wk, dk = w - 2 * margin, d - 2 * margin
    if glow:
        c.add("G_Lit_Kb" + tag, kit.flat(D.DARK, 0.9), prism(fs, ccw([(-dk / 2 - 0.01, zc(-dk / 2) - 0.02), (dk / 2 + 0.01, zc(dk / 2) - 0.02), (dk / 2 + 0.01, zc(dk / 2) + 0.012),
                                                                    (-dk / 2 - 0.01, zc(-dk / 2) + 0.012)]), -wk / 2 - 0.01, wk / 2 + 0.01))
        c.picture("lit", "G_Lit_Kb" + tag, ft, 0, 0, wk + 0.02, dk + 0.02, glow, cos=0.6)
    units = max(sum(abs(k) for k in row) for row in rows)
    u, pitch = wk / units, dk / len(rows)
    g = pitch * row_gap
    for r, row in enumerate(rows):
        v1 = dk / 2 - r * pitch - g / 2
        v0 = v1 - pitch + g
        base0, base1 = zc(v0) + 0.004, zc(v1) + 0.004
        outline = ccw([(v0, base0), (v1, base1), (v1 - 0.012, base1 + key), (v0 + 0.012, base0 + key)])
        runs, pos, start = [], 0.0, None
        for k in list(row) + [-0.0001]:
            if k < 0:
                if start is not None:
                    runs.append((start, pos))
                    start = None
                pos -= k
            else:
                start = pos if start is None else start
                pos += k
        for a, b in runs:
            x0, x1 = -wk / 2 + a * u + u * 0.05, -wk / 2 + b * u - u * 0.05
            # (the side plane's depth runs across the keyboard, towards +x of the keyboard)
            c.add("G_Keys" + tag, caps, prism(fs, outline, x0, x1))
    c.picture("lit" if lit else "colour", "G_Keys" + tag, ft, 0, 0, wk, dk, pic, cos=0.6)
    return {"top": ft, "side": fs, "w": wk, "d": dk}


# --------------------------------------------------------------------------- mice
def _arch(a, h, n=9, e=0.62, lift=0.0):
    """Half a rounded outline, flat underneath: from the right foot over the back to the left foot."""
    pts = []
    for i in range(n):
        th = math.pi * i / (n - 1)
        pts.append((a * math.cos(th), lift + h * math.sin(th) ** e))
    return pts


def mouse(c, x, y, z, yaw=0.0, size=MOUSE, body=None, accent=None, wheel=None, tag="", light=None, seams=True):
    """A mouse on the surface at z, its middle at (x, y), pointing away from the user: a lofted
    shell with a wheel; the split between its buttons is painted. `light` names a group
    (`G_Lit_Mouse`, `NeonA_Mouse`) for a lit strip round its tail."""
    W, L, H = size
    fl = Frame(tuple(top(x, y, z, yaw).p(0, -L / 2, 0)), tuple(top(x, y, z, yaw).u))      # along its length, from the tail
    body = body or c.t(D.BLACK, 0.45, 0.90)
    sections = [(0.34, 0.20, 0.0), (0.72, 0.62, 0.05), (0.96, 0.92, 0.20), (1.0, 1.0, 0.40), (0.96, 0.90, 0.62), (0.88, 0.66, 0.84), (0.72, 0.42, 0.97), (0.50, 0.24, 1.0)]
    c.add("G_Mouse" + tag, body, common.soft(kit.loft(fl, [(_arch(W / 2 * a, H * hh), L * dd) for a, hh, dd in sections], soft=True)))
    fs = side(x, y, z, yaw)
    c.add("G_MouseWheel" + tag, wheel or accent or kit.flat(D.RUBBER, 0.9), lathe(Frame(tuple(fs.p(L * 0.27, H * 0.62, -0.035)), tuple(fs.n)), 0, 0, [(0.075, 0.0), (0.075, 0.07), (0.0, 0.07)], sides=12))
    if light:
        c.add(light, accent or kit.flat(D.WHITE, 0.9), common.soft(kit.loft(fl, [(_arch(W / 2 * a + 0.006, 0.05, lift=0.015), L * dd) for a, hh, dd in sections[1:4]], soft=True)))
    if seams:
        ft = top(x, y, z, yaw)

        def lay(p):
            if not D.has(p, "G_Mouse" + tag):
                return
            m = p.part("G_Mouse" + tag)
            px, py, _ = p.plane(ft)
            D.jp.seam(p, m & (py > L * 0.02), px, 0.0, width=0.010, depth=0.55)                    # between the two buttons
            D.jp.seam(p, m & (np.abs(px) < W * 0.5), py + 0.10 * (np.abs(px) / (W / 2)) ** 2, L * 0.0, width=0.010, depth=0.45)   # where the buttons end
        c.job("colour", lay)
    return {"top": top(x, y, z, yaw)}


# --------------------------------------------------------------------------- mats
def mat(c, x, y, z, w, d, pic=None, yaw=0.0, t=0.03, r=0.10, paint=None, tag="", edge=None):
    """A mouse mat or desk mat on the surface at z; `pic` is laid on its top. `edge` is the paint of
    a stitched or lit rim, a hair wider (give a `Neon...` or `G_Lit...` group as (group, paint))."""
    ft = top(x, y, z, yaw)
    c.add("G_Mat" + tag, paint or c.t(D.FELT, 0.35, 0.75), prism(ft, rrect(0, 0, w, d, r), 0.0, t))
    if edge:
        group, epaint = edge
        c.add(group, epaint, prism(ft, rrect(0, 0, w + 0.05, d + 0.05, r + 0.025), -0.012, t * 0.6))     # its underside not in the mat's plane
    if pic:
        c.picture("colour", "G_Mat" + tag, ft, 0, 0, w, d, pic, depth=t, tol=0.01, cos=0.8)
    return {"top": ft}
