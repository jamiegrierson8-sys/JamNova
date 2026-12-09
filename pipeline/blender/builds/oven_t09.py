"""Oven tier 9 (C77): the pod oven of the food laboratory.

A white gloss capsule that hovers over a line of light: round-shouldered, seamless, with one big
lozenge porthole of graphite glass ringed in cyan. A slab of black glass floats over it on a band
of light: the induction hob, four rings of light and nothing else. From the slab's back edge a
slim rail carries a pane of light: the read-out. A touch band over the door shows the heat in
big figures.

What matters, in order: the capsule with its glowing porthole (the silhouette and the idea, from
across the room), the floating slab and the pane of light over it (the future), the door that
drops open onto a bright chamber with a rack and a halo lamp (the game's use of it).

The front is at -Y, the back flat against the wall at y = 0; 3.8 wide in the 4.0 slot (the slab
3.92). The hob is level with the worktops at 3.20.
"""
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, FF, UP, box, chamfer, jp, kit, lathe, prism, rect, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "ovens", "oven-tier-09-v1", "OVEN09", 4.6
SHELL, SEAM, GRAPH, CYAN, HOT, LINER, METAL, DARK, HOLO = (H.X[i] for i in range(9))
NEON = {"A": (60, 228, 250)}
GLASS = 0.35
HW, FRONT, HOB = 1.90, -2.60, 3.20
P0, P1, PR = 0.30, 3.04, 0.55                                   # the pod: bottom, top, the radius of its shoulders
PZ = (P0 + P1) / 2
DZ, DW, DH, DR = 1.50, 3.36, 1.90, 0.80                         # the door: middle height, width, height, corner radius
C0, C1, CW, CD = 0.92, 2.14, 3.0, 2.20                          # the chamber: floor, roof, width, depth from the front
RACK = 1.22
HINGE = (0.0, FRONT - 0.06, DZ - DH / 2 + 0.04)
BAND = (2.72, 2.90, 0.30)                                       # the touch band: middle height, width, height
RINGS = [(-0.92, -1.86, 0.50), (0.92, -1.86, 0.40), (-0.92, -0.86, 0.40), (0.92, -0.86, 0.50)]
PANE = (HOB + 0.30, 2.20, 1.00)                                 # the read-out: its bottom, width, height
MOVING = {"Door": dict(parts=["Door*"], at=HINGE, axis=(1, 0, 0), open=84, range=(0, 84), note="drops forward and down")}
ATTACH = {"Tray": dict(at=(0.0, FRONT + 1.15, RACK + 0.03), yaw=0.0, note="a tray's middle, on the rack"),
          "Food": dict(at=(0.0, FRONT + 1.15, RACK + 0.06), yaw=0.0, note="food standing on the rack"),
          **{f"Pan{i + 1}": dict(at=(x, y, HOB + 0.02), yaw=0.0, note="on a ring of the glass hob") for i, (x, y, r) in enumerate(RINGS)}}
WEIGHTS = {"Body": 1.0, "Door": 1.2, "Door_Window": 1.2, "Lit_Panel": 1.8, "Hob": 1.1, "Glass_Holo": 1.6, "Rack": 0.5, "Plinth": 0.3, "Runners": 0.5, "Door_Liner": 0.5}
INFO = dict(tier=9, name="Pod oven with a floating glass hob", category="oven", slot="4.0 x 2.6; hob at 3.20; read-out to 4.52",
            notes="OVEN09_Door turns about the x axis at its bottom edge (0 to 84 degrees). The chamber is 3.0 wide, 2.2 deep, 1.22 high. "
                  "OVEN09_NeonGlowA is the band of light under the hob, the four rings and the line under the pod; OVEN09_GlassPane is the read-out.")
VIEWS = [("front left", (-0.7, -1.0, 0.5)), ("front right", (0.8, -1.0, 0.35)), ("above", (-0.2, -0.6, 1.3)), ("side", (1.0, -0.15, 0.3))]


def loz(cz, w, h, r, segs=8):
    return kit.rrect(0.0, cz, w, h, r, segs)


def make():
    c = H.Asset(MOD)
    add = c.add
    shell, seam, graph = c.t(SHELL, 0.45, 0.95), c.t(SEAM, 0.40, 0.90), c.t(GRAPH, 0.30, 0.75)
    metal, liner, dark = c.t(METAL, 0.40, 0.95), c.t(LINER, 0.45, 0.95), c.t(DARK, 0.30, 0.70)
    cyan, hot = kit.flat(CYAN, 0.80), kit.flat(HOT, 0.85)
    f = -FRONT

    # the pod: a round-shouldered capsule, its front edge rolled; the chamber is cut into its front
    out = kit.rrect(0.0, PZ, 2 * HW, P1 - P0, PR, 8)
    pod = kit.loft(FA, [(out, 0.0), (out, f - 0.18), (kit.scaled(out, 0.985, about=(0, PZ)), f - 0.07), (kit.scaled(out, 0.94, about=(0, PZ)), f)])
    body = c.body("Body", pod, shell, floor=liner)
    body.pocket(FA, f, kit.rrect(0.0, (C0 + C1) / 2, CW, C1 - C0, 0.16, 3), depth=CD)
    body.seat("Lit_Panel", FA, f, kit.rrect(0.0, BAND[0], BAND[1], BAND[2], 0.14, 4), kit.flat(GRAPH, 0.30), depth=0.03, proud=0.008)
    c.picture("lit", "Lit_Panel", FA, 0.0, BAND[0], BAND[1], BAND[2], "panel", depth=f + 0.008, tol=0.02, cos=0.9)
    # it stands on a recessed foot, a line of light all round it
    add("Plinth", dark, box(-1.45, 1.45, -2.26, -0.05, 0.0, 0.36, e=0.0))
    add("NeonA_Base", cyan, box(-1.485, 1.485, -2.295, -0.03, 0.225, 0.315, e=0.0))

    # the hob: a slab of black glass floating over the pod on a band of light; four rings of light
    add("Hob", graph, chamfer(prism(UP, kit.rrect(0.0, -1.31, 3.92, 2.60, 0.30, 5), 3.09, HOB), width=0.02))
    add("NeonA_Gap", cyan, prism(UP, kit.rrect(0.0, -1.31, 3.50, 2.24, 0.24, 5), 3.015, 3.10))
    for x, y, r in RINGS:
        add("NeonA_Ring", cyan, H.ring(UP, kit.ngon(x, y, r, 28), kit.ngon(x, y, r - 0.04, 28), HOB - 0.012, HOB + 0.012))

    # the read-out: a rail on the slab's back edge, two slim posts, a pane of light between them
    z0, pw, ph = PANE
    add("Emitter", shell, chamfer(box(-1.26, 1.26, -0.36, -0.06, HOB - 0.012, HOB + 0.13, e=0.0), width=0.03))
    add("Lit_Slot", cyan, box(-1.08, 1.08, -0.245, -0.165, HOB + 0.12, HOB + 0.142, e=0.0))
    for sx in (-1, 1):
        add("Posts", metal, v1.rod((sx * (pw / 2 + 0.018), -0.205, HOB + 0.12), (sx * (pw / 2 + 0.018), -0.205, z0 + ph + 0.03), 0.028, sides=8))
    add("Glass_Holo", kit.flat(HOLO, 0.55), box(-pw / 2, pw / 2, -0.220, -0.190, z0, z0 + ph, e=0.0))
    c.picture("lit", "Glass_Holo", FA, 0.0, z0 + ph / 2, pw, ph, "holo", cos=0.9)
    c.picture("lit", "Glass_Holo", FF, 0.0, z0 + ph / 2, pw, ph, "holo", cos=0.9)

    # the chamber: runners, a wire rack, a halo lamp on its back wall
    for sx in (-1, 1):
        add("Runners", seam, box(sx * CW / 2 - 0.07, sx * CW / 2 + 0.07, FRONT + 0.15, FRONT + CD - 0.10, RACK - 0.07, RACK - 0.02, e=0.0))
    y0, y1, rx = FRONT + 0.20, FRONT + CD - 0.16, CW / 2 - 0.03
    for y in (y0, y1):
        add("Rack", metal, v1.rod((-rx, y, RACK), (rx, y, RACK), 0.03, sides=6))
    for i in range(11):
        x = -rx + 0.12 + i * (2 * rx - 0.24) / 10
        add("Rack", metal, v1.rod((x, y0, RACK - 0.012), (x, y1, RACK - 0.012), 0.022 if i not in (0, 10) else 0.03, sides=6))
    back = f - CD
    add("Lit_Halo", hot, H.ring(FA, kit.ngon(0.0, 1.62, 0.46, 24), kit.ngon(0.0, 1.62, 0.36, 24), back - 0.01, back + 0.035))

    # the door: a lozenge of white gloss hinged along its bottom edge; a porthole of graphite glass in a ring of light
    d0, d1 = f - 0.006, f + 0.12
    lo = loz(DZ, DW, DH, DR)
    door = c.body("Door", kit.loft(FA, [(lo, d0), (lo, d1 - 0.05), (kit.scaled(lo, 0.975, about=(0, DZ)), d1)]), shell)
    door.seat("Door_Window", FA, d1, loz(DZ, 2.66, 1.20, 0.58), c.t(GRAPH, 0.30, 0.80), depth=0.04, proud=-0.012)
    add("Door_Glow", cyan, H.ring(FA, loz(DZ, 2.86, 1.40, 0.68), loz(DZ, 2.72, 1.26, 0.61), d1 - 0.01, d1 + 0.018))
    add("Door_Liner", liner, chamfer(prism(FA, kit.rrect(0.0, (C0 + C1) / 2, CW - 0.10, C1 - C0 - 0.10, 0.12, 3), d0 - 0.05, d0 + 0.01), width=0.02))
    zb = DZ + DH / 2 - 0.13                                               # a slim bar to pull it by
    for sx in (-1, 1):
        add("Door_Handle", metal, lathe(FA, sx * 0.62, zb, [(0.04, d1 - 0.01), (0.04, d1 + 0.07), (0.0, d1 + 0.07)], sides=8))
    add("Door_Handle", metal, v1.rod((-0.80, -d1 - 0.062, zb), (0.80, -d1 - 0.062, zb), 0.034, sides=8))
    return c.done()


def gloss(p, mask, seed=3):
    """White gloss: even, with a soft band of the room's light across it."""
    p.vary(mask, 0.010, 1.4, seed=seed)
    p.sheen(mask, (0.25, 0.0, 1.0), 2.35, 0.55, amount=0.10)


def glassy(p, mask, lo=(0.035, 0.045, 0.060), hi=(0.13, 0.17, 0.22), a=(1.0, 0.0, 0.9), at=(1.0, 1.9), z0=0.5, z1=3.3):
    """Black glass: darker at the foot, two slanted streaks of the room across it."""
    if not mask.any():
        return
    P = p.P[mask]
    v = np.clip((P[:, 2] - z0) / (z1 - z0), 0, 1)
    t = P[:, 0] * a[0] + P[:, 1] * a[1] + P[:, 2] * a[2]
    streak = np.clip(1 - np.abs(t - at[0]) / 0.22, 0, 1) * 0.22 + np.clip(1 - np.abs(t - at[1]) / 0.07, 0, 1) * 0.16
    col = np.array(lo)[None, :] + (np.array(hi) - np.array(lo))[None, :] * v[:, None]
    p.colour[mask] = np.clip(col + streak[:, None] * np.array([0.70, 0.86, 1.0]), 0, 1)


def shade(p, occlusion=0.62, light=0.14, edge=0.07):
    """Light and shadow, the shadow cool and clean (the shared shade turns white lilac)."""
    p.occlude(occlusion, tint=(0.40, 0.47, 0.55))
    p.light(amount=light)
    p.edges(0.02, edge)


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    fwd, up = p.facing((0, -1, 0), 0.8), p.facing((0, 0, 1), 0.8)
    body = H.part(p, "Body")
    inside = body & (np.abs(x) < CW / 2 + 0.02) & (z > C0 - 0.02) & (z < C1 + 0.02) & (y > FRONT + 0.03)
    liner = inside | H.part(p, "Door_Liner", "Runners")
    shell = (body & ~inside) | H.part(p, "Door", "Emitter")

    gloss(p, shell)
    side = body & ~inside & (np.abs(p.N[..., 0]) > 0.8)                       # two fine seams round the capsule's sides
    for zs in (0.86, 2.52):
        jp.seam(p, side, z, zs, width=0.007, depth=0.16)
    # the chamber: pale satin metal, ribbed walls, brighter towards the lamp
    p.vary(liner, 0.015, 0.8, seed=5)
    glassy(p, H.part(p, "Door_Liner"), at=(0.2, 1.1))                         # the porthole from within
    wall = inside & (np.abs(p.N[..., 0]) > 0.8)
    jp.ribs(p, wall, axis=2, pitch=0.16, colour=(0.16, 0.22, 0.28), amount=0.45)
    # glass: the porthole, the hob
    win = H.part(p, "Door_Window")
    glassy(p, win, at=(0.95, 1.85))
    if win.any():                                                             # the chamber's light, seen faintly through it
        P = p.P[win]
        g = np.exp(-((P[:, 0] / 0.9) ** 2 + ((P[:, 2] - DZ) / 0.42) ** 2))
        p.colour[win] = np.clip(p.colour[win] + g[:, None] * np.array([0.05, 0.22, 0.28]), 0, 1)
    hob = H.part(p, "Hob")
    p.fill(hob, (0.055, 0.065, 0.085))
    top = hob & up
    if top.any():
        P = p.P[top]
        col = p.colour[top]
        t = P[:, 0] * 0.8 + P[:, 1]
        col += (np.clip(1 - np.abs(t + 0.3) / 0.5, 0, 1) * 0.07 + np.clip(1 - np.abs(t + 1.9) / 0.14, 0, 1) * 0.06)[:, None] * np.array([0.75, 0.9, 1.0])
        for rx_, ry_, r in RINGS:                                             # a fine guide ring and a cross inside each ring of light
            d = np.hypot(P[:, 0] - rx_, P[:, 1] - ry_)
            guide = (np.abs(d - (r - 0.16)) < 0.008) | ((d < 0.07) & ((np.abs(P[:, 0] - rx_) < 0.008) | (np.abs(P[:, 1] - ry_) < 0.008)))
            col[guide] = np.array([0.36, 0.44, 0.52])
            halo = np.exp(-((d - r + 0.02) / 0.07) ** 2)
            col += halo[:, None] * np.array([0.03, 0.20, 0.24])
        p.colour[top] = np.clip(col, 0, 1)
    p.fill(H.part(p, "Posts", "Door_Handle", "Rack"), (0.80, 0.83, 0.86))
    H.jobs(p, c, "colour")

    shade(p)
    p.edges(0.016, 0.25, mask=H.part(p, "Posts", "Door_Handle", "Rack"))

    lit = H.lit(p) | H.part(p, "Door_Glow")
    p.colour[lit] = p.base[lit]
    halo = H.part(p, "Lit_Halo")
    p.fill(halo, (0.93, 0.99, 1.0))
    H.jobs(p, c, "lit")
    rest = ~lit
    p.spill(H.part(p, "Lit_Halo"), (0.72, 0.95, 1.0), radius=2.8, amount=0.75, onto=rest & ((liner & ~H.part(p, "Door_Liner")) | H.part(p, "Rack")), points=300)
    p.spill(H.part(p, "Door_Glow"), (0.30, 0.90, 1.0), radius=0.22, amount=0.45, onto=rest & H.part(p, "Door", "Door_Window"), points=400)
    p.spill(H.part(p, "NeonA_Gap"), (0.30, 0.90, 1.0), radius=0.45, amount=0.50, onto=rest & (shell | hob), points=400)
    p.spill(H.part(p, "NeonA_Base"), (0.30, 0.90, 1.0), radius=0.50, amount=0.50, onto=rest & (shell | H.part(p, "Plinth")), points=300)
    p.spill(H.part(p, "Lit_Slot"), (0.30, 0.90, 1.0), radius=0.30, amount=0.45, onto=rest & H.part(p, "Emitter", "Posts"), points=150)
