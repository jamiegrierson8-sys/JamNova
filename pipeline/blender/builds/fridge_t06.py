"""Fridge tier 6 (C77): the chef's reach-in.

A restaurant reach-in brought home: a tall brushed-steel cabinet on four castors. Its upper door
is a steel frame round one big pane of glass, so the lit shelves, the wire racks on the door and
two crates of vegetables show from across the room; below it a solid steel half door shuts the
freezer. Over the doors a louvred hood hides the compressor and carries the read-out: two cold
blue figures, one for the fridge and one for the freezer. Both handles are steel bars in orange
grips, the orange of the range's door.

What matters, in order: the glowing glass door in a steel tower (what it is, from across the room),
the orange grips and blue read-out (the kitchen it belongs to), the inside that the game uses.

The front is at -Y, the back flat against the wall at y = 0; 3.72 wide in the 4.0 slot, 2.80 deep
with its handles, 7.95 tall. Both doors hinge at their right edge (+x) and open to 100 degrees
without leaving the slot.
"""
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, UP, Frame, box, chamfer, jp, kit, lathe, prism, rect, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "fridges", "fridge-tier-06-v1", "FRIDGE06", 7.95
METAL, ENAMEL, IRON, LINER, LED, SCREEN, PANE, FROST = (H.X[i] for i in range(8))
HW, BASE, TOPZ = 1.86, 0.50, 7.95
D, DD = 2.44, 2.60                                              # the carcass's front and the doors' face, as depths towards -Y
C0, C1, CW, CD = 2.86, 7.16, 3.20, 2.05                         # the fridge's inside: floor, roof, width, depth
F0, F1, FD = 0.80, 2.50, 2.00                                   # the freezer's inside
COVER = 3.42                                                    # the shelf over the crates
SHELVES = (4.36, 5.30, 6.24)
RACKS = (3.25, 4.45, 5.65)                                      # the wire racks on the glass door
PLATE = 1.62                                                    # the freezer's shelf
DOOR = (2.72, 7.22)                                             # the glass door, bottom to top
LOW = (0.62, 2.66)                                              # the freezer door
HOOD = (7.27, 7.93)
HINGE = (HW - 0.02, -D, 0.0)
DISP = (-1.08, 7.60, 1.16, 0.34)                                # the read-out: middle, width, height
GLASS = 0.7
MOVING = {"Door": dict(parts=["Door*"], at=HINGE, axis=(0, 0, 1), open=95, range=(0, 100), note="the fridge door's steel frame, with its wire racks; hinged on the right"),
          "DoorGlass": dict(parts=["Pane*"], at=HINGE, axis=(0, 0, 1), open=95, range=(0, 100), glass=True, note="the fridge door's glass: it turns with FRIDGE06_Door (same hinge)"),
          "Freezer": dict(parts=["Freezer*"], at=HINGE, axis=(0, 0, 1), open=95, range=(0, 100), note="the freezer door (the lower one); hinged on the right")}
ATTACH = {**{f"Shelf{i + 1}": dict(at=(0.0, -1.16, z + 0.012), yaw=0.0, note="on a wire shelf; 3.1 wide, 1.5 deep, 0.9 clear") for i, z in enumerate(SHELVES)},
          "Crisper": dict(at=(0.0, -1.16, COVER + 0.012), yaw=0.0, note="on the shelf over the crates; 0.9 clear"),
          **{f"Door{i + 1}": dict(at=(0.0, -2.19, z + 0.05), yaw=0.0, note="in a wire rack of FRIDGE06_Door (given with the door shut; it moves with the door)") for i, z in enumerate(RACKS)},
          "Freezer": dict(at=(0.45, -1.3, PLATE + 0.012), yaw=0.0, note="on the freezer's shelf; 0.8 clear")}
WEIGHTS = {"Body": 0.6, "Door": 1.1, "Freezer": 1.3, "Hood": 1.3, "Grille": 1.2, "Lit_Display": 2.6, "Pane": 0.5, "Door_Liner": 0.4, "Freezer_Liner": 0.4, "Door_Rack": 0.5,
           "Shelf": 0.45, "Cover": 0.45, "Crate": 1.0, "Cold_Drawer": 0.7, "Cold_Plate": 0.35, "Castor": 0.4, "Ledge": 0.3, "Cowl": 0.6}
INFO = dict(tier=6, name="Chef's glass-door reach-in", category="fridge", slot="4.0 x 2.9; 7.95 tall",
            notes="FRIDGE06_Door (the upper door's steel frame and wire racks), FRIDGE06_DoorGlass (its glass, see-through, the same hinge) and FRIDGE06_Freezer (the lower door) "
                  "turn about the vertical axis at their right edge (0 to 100 degrees); turn Door and DoorGlass together. Inside 3.2 wide, 2.05 deep; three wire shelves and the shelf over the crates. "
                  "The read-out shows 3 (fridge) and -18 (freezer).")
VIEWS = [("front left", (-0.7, -1.0, 0.35)), ("front right", (0.8, -1.0, 0.3)), ("side", (-1.0, -0.25, 0.25)), ("above", (-0.3, -0.7, 1.2))]

LO, HI = np.array([0.33, 0.34, 0.36]), np.array([0.93, 0.94, 0.95])


def grip(x, y, z0, z1):
    """An upright steel bar on two posts with a thick sleeve round its middle; returns (bar pieces, sleeve)."""
    bar = [v1.rod((x, y - 0.13, z0), (x, y - 0.13, z1), 0.042, sides=10)] + \
          [box(x - 0.03, x + 0.03, y - 0.13, y + 0.01, pz - 0.05, pz + 0.05, e=0.0) for pz in (z0 + 0.14, z1 - 0.14)]
    return bar, v1.rod((x, y - 0.13, z0 + 0.34), (x, y - 0.13, z1 - 0.34), 0.062, sides=12)


def make():
    c = H.Asset(MOD)
    add = c.add
    steel, steel2 = c.t(METAL, 0.45, 0.95), c.t(METAL, 0.30, 0.80)
    orange, iron = c.t(ENAMEL, 0.45, 0.95), c.t(IRON, 0.25, 0.75)
    liner, pane, frost = c.t(LINER, 0.55, 0.98), c.t(PANE, 0.50, 0.95), c.t(FROST, 0.45, 0.95)
    hx = CW / 2

    # the cabinet on four castors; the fridge and the freezer are cut into its front
    body = c.body("Body", chamfer(box(-HW, HW, -D, 0.0, BASE, TOPZ, e=0.0), width=0.025), steel, floor=liner)
    body.pocket(FA, D, rect(0, (C0 + C1) / 2, CW, C1 - C0), depth=CD)
    body.pocket(FA, D, rect(0, (F0 + F1) / 2, CW, F1 - F0), depth=FD)
    for sx in (-1, 1):
        for y in (-D + 0.36, -0.36):
            x = sx * (HW - 0.32)
            add("Castor", steel2, box(x - 0.15, x + 0.15, y - 0.15, y + 0.15, 0.43, BASE + 0.02, e=0.0))
            for s2 in (-1, 1):
                a, b = sorted((x + s2 * 0.075, x + s2 * 0.105))
                add("Castor", steel2, box(a, b, y - 0.09, y + 0.09, 0.10, 0.44, e=0.0))
            add("Castor", steel2, v1.rod((x - 0.115, y, 0.17), (x + 0.115, y, 0.17), 0.03, sides=6))
            add("Wheel", iron, lathe(Frame((x - 0.062, y, 0.17), (1, 0, 0)), 0, 0, [(0.0, 0.0), (0.15, 0.0), (0.17, 0.02), (0.17, 0.104), (0.15, 0.124), (0.0, 0.124)], sides=14))

    # the hood over the doors: louvres across it, the read-out at its left
    hood = c.body("Hood", chamfer(box(-HW + 0.012, HW - 0.012, -DD, -D + 0.01, HOOD[0], HOOD[1], e=0.0), width=0.02), steel)
    hood.seat("Grille", FA, DD, H.cutrect(0.62, (HOOD[0] + HOOD[1]) / 2, 2.10, 0.44, 0.04), steel2, depth=0.03, proud=-0.008)
    dx, dz, dw, dh = DISP
    add("Lit_Display", kit.flat(SCREEN, 0.3), box(dx - dw / 2, dx + dw / 2, -DD - 0.012, -DD + 0.01, dz - dh / 2, dz + dh / 2, e=0.0))
    add("Bezel", steel2, H.ring(FA, kit.rrect(dx, dz, dw + 0.16, dh + 0.14, 0.06, 2), kit.rrect(dx, dz, dw - 0.02, dh - 0.02, 0.03, 2), DD - 0.01, DD + 0.03))

    # inside the fridge: wire shelves on ledges, two crates under the lowest, a strip of light down each side, the fan's cowl
    y0, y1 = -D + 0.52, -D + CD - 0.02
    for z in SHELVES + (COVER,):
        name = "Cover" if z == COVER else "Shelf"
        for sx in (-1, 1):
            add("Ledge", liner, box(sx * hx - 0.06, sx * hx + 0.012, y0 + 0.04, y1, z - 0.11, z - 0.04, e=0.0))
        add(name, steel2, box(-hx + 0.015, hx - 0.015, y0, y1 + 0.03, z - 0.05, z, e=0.0))
        add(name + "Lip", steel, v1.rod((-hx - 0.006, y0, z - 0.012), (hx + 0.006, y0, z - 0.012), 0.032, sides=6))
    for sx in (-1, 1):
        add("Crate", pane, chamfer(box(sx * 0.80 - 0.74, sx * 0.80 + 0.74, y0 + 0.04, y1 - 0.04, C0 - 0.01, COVER - 0.10, e=0.0), width=0.035))
        add("Lit_Strip", kit.flat(LED, 0.95), box(sx * hx - 0.035, sx * hx + 0.012, -D + 0.22, -D + 0.30, COVER + 0.20, C1 - 0.20, e=0.0))
    add("Cowl", liner, chamfer(box(-0.95, 0.95, -D + CD - 0.10, -D + CD + 0.012, C1 - 0.62, C1 - 0.10, e=0.0), width=0.03))

    # inside the freezer: a frosted drawer, a shelf above it with an ice tray
    add("Cold_Drawer", frost, chamfer(box(-hx + 0.05, hx - 0.05, -D + 0.42, -D + FD - 0.04, F0 - 0.01, PLATE - 0.12, e=0.0), width=0.03))
    add("Cold_Grip", liner, chamfer(box(-0.70, 0.70, -D + 0.36, -D + 0.44, PLATE - 0.40, PLATE - 0.28, e=0.0), width=0.015))
    add("Cold_Plate", liner, box(-hx - 0.012, hx + 0.012, -D + 0.40, -D + FD + 0.012, PLATE - 0.05, PLATE, e=0.0))
    add("Ice", frost, chamfer(box(-1.15, -0.15, -D + 0.60, -D + 1.15, PLATE - 0.01, PLATE + 0.14, e=0.0), width=0.02))

    # the fridge door: a steel frame round a pane of glass; a gasket behind it; three wire racks across its inside
    d0 = D - 0.006
    zc, zh = (DOOR[0] + DOOR[1]) / 2, DOOR[1] - DOOR[0]
    add("Door", steel, H.ring(FA, kit.rrect(0, zc, 2 * HW - 0.04, zh, 0.05, 2), kit.rrect(0, zc, 2 * HW - 0.64, zh - 0.60, 0.07, 2), d0, DD))
    add("Pane", pane, box(-HW + 0.30, HW - 0.30, -DD + 0.05, -DD + 0.085, DOOR[0] + 0.28, DOOR[1] - 0.28, e=0.0))
    ic, ih = (C0 + C1) / 2, C1 - C0
    add("Door_Liner", iron, H.ring(FA, kit.rrect(0, ic, CW - 0.10, ih - 0.10, 0.07, 2), kit.rrect(0, ic, CW - 0.36, ih - 0.36, 0.05, 2), D - 0.10, D + 0.01))
    for z in RACKS:
        add("Door_Rack", steel2, box(-1.435, 1.435, -D + 0.085, -D + 0.44, z, z + 0.035, e=0.0))
        for sx in (-1, 1):
            a, b = sorted((sx * 1.40, sx * 1.45))
            add("Door_Rack", steel2, box(a, b, -D + 0.10, -D + 0.425, z + 0.01, z + 0.385, e=0.0))
        for dz_ in (0.20, 0.34):
            add("Door_Rack", steel2, v1.rod((-1.42, -D + 0.42, z + dz_), (1.42, -D + 0.42, z + dz_), 0.022, sides=6))
    bar, sleeve = grip(-HW + 0.17, -DD, 3.95, 5.95)
    add("Door_Handle", steel, *bar)
    add("Door_Grip", orange, sleeve)

    # the freezer door: a steel slab, its plug, its handle
    add("Freezer", steel, chamfer(box(-HW + 0.02, HW - 0.02, -DD, -d0, LOW[0], LOW[1], e=0.0), width=0.02))
    add("Freezer_Liner", liner, chamfer(prism(FA, kit.rrect(0, (F0 + F1) / 2, CW - 0.14, F1 - F0 - 0.14, 0.08, 2), D - 0.10, D + 0.01), width=0.02))
    bar, sleeve = grip(-HW + 0.17, -DD, 1.05, 2.35)
    add("Freezer_Handle", steel, *bar)
    add("Freezer_Grip", orange, sleeve)
    return c.done()


def steel(p, mask, grain=0, lift=0.0):
    """Brushed stainless, painted by what it mirrors: tops bright, undersides dark, sides a step down; a fine brush along `grain`."""
    if not mask.any():
        return
    n = p.N[mask]
    t = 0.50 + 0.12 * np.clip(n[:, 2], 0, 1) - 0.34 * np.clip(-n[:, 2], 0, 1) - 0.12 * np.abs(n[:, 0]) + lift
    p.colour[mask] = LO[None, :] + (HI - LO)[None, :] * np.clip(t, 0, 1)[:, None]
    jp.brushed(p, mask, axis=grain, amount=0.014)


def sheen(p, mask, coord, a, b, bands=((0.22, 0.13, 0.13), (0.72, 0.10, 0.10), (0.46, 0.07, -0.11))):
    """Soft reflections on a big steel plate: light and dark bands across `coord` between a and b, each (middle, width, amount)."""
    if not mask.any():
        return
    u = (coord[mask] - a) / (b - a)
    k = sum(amt * np.exp(-((u - m) / w) ** 2) for m, w, amt in bands)
    p.colour[mask] = np.clip(p.colour[mask] * (1 + k)[:, None], 0, 1)


def glint(p, mask, s, bars):
    """Crisp reflections on a steel top: bars across s (one number per texel), each (middle, half width, amount), their edges sharp."""
    if not mask.any():
        return
    k = sum(amt * np.clip((hw - np.abs(s[mask] - m)) / 0.025, 0, 1) for m, hw, amt in bars)
    p.colour[mask] = np.clip(p.colour[mask] * (1 + k)[:, None], 0, 1)


SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abfgcd", "-": "g", " ": ""}


def digits(p, mask, text, cx, cz, h, colour, off=None):
    """Seven-segment figures on the texels of `mask` (in the x-z plane): `text` centred on (cx, cz), each figure h tall. Unlit segments show faintly in `off`."""
    if not mask.any():
        return
    w, pitch, t = 0.50 * h, 0.74 * h, 0.13 * h
    x, z = p.P[mask][:, 0], p.P[mask][:, 2]
    seg = dict(a=(0, h / 2 - t / 2, w / 2, t / 2), g=(0, 0, w / 2, t / 2), d=(0, -h / 2 + t / 2, w / 2, t / 2), f=(-w / 2 + t / 2, h / 4, t / 2, h / 4), b=(w / 2 - t / 2, h / 4, t / 2, h / 4),
               e=(-w / 2 + t / 2, -h / 4, t / 2, h / 4), c=(w / 2 - t / 2, -h / 4, t / 2, h / 4))
    col = p.colour[mask]
    x0 = cx - pitch * (len(text) - 1) / 2
    for i, ch in enumerate(text):
        u, v = x - (x0 + i * pitch), z - cz
        for name, (sx, sz, hw, hh) in seg.items():
            m = (np.abs(u - sx) < hw * 0.92) & (np.abs(v - sz) < hh * 0.92)
            if name in SEG.get(ch, ""):
                col[m] = np.array(colour)
            elif off is not None:
                col[m] = np.array(off)
    p.colour[mask] = col


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    fwd, up = p.facing((0, -1, 0), 0.8), p.facing((0, 0, 1), 0.7)
    body = H.part(p, "Body")
    front = y < -D + 0.03
    fridge = body & (np.abs(x) < CW / 2 + 0.02) & (z > C0 - 0.02) & (z < C1 + 0.02) & ~front
    freezer = body & (np.abs(x) < CW / 2 + 0.02) & (z > F0 - 0.02) & (z < F1 + 0.02) & ~front
    liner = fridge | H.part(p, "Freezer_Liner", "Ledge", "Cold_Grip", "Cold_Plate", "Cowl")

    # steel, by what it mirrors; soft upright reflections on the doors, the hood and the sides
    metal = (body & ~fridge & ~freezer) | H.part(p, "Door", "Freezer", "Hood", "Bezel", "Door_Handle", "Freezer_Handle", "Castor", "Door_Rack", "Shelf", "Cover", "ShelfLip", "CoverLip", "Grille")
    steel(p, metal)
    for name in ("Freezer", "Hood", "Door"):
        sheen(p, H.part(p, name) & fwd, x, -HW, HW, bands=((0.20, 0.12, 0.14), (0.70, 0.09, 0.10), (0.44, 0.07, -0.12), (0.90, 0.05, -0.08)))
    sheen(p, body & (np.abs(p.N[..., 0]) > 0.8), y, -D, 0.0, bands=((0.30, 0.20, 0.12), (0.72, 0.10, -0.09)))
    glint(p, body & up & (z > TOPZ - 0.01), x + 0.6 * y, ((-0.90, 0.20, 0.15), (-0.50, 0.045, 0.12), (0.60, 0.25, -0.09)))
    lowf = H.part(p, "Freezer") & fwd                                      # the freezer door: a pressed panel
    if lowf.any():
        d = np.minimum(np.minimum(x[lowf] + HW - 0.02, HW - 0.02 - x[lowf]), np.minimum(z[lowf] - LOW[0], LOW[1] - z[lowf]))
        groove, lip = np.exp(-((d - 0.20) / 0.016) ** 2), np.exp(-((d - 0.235) / 0.014) ** 2)
        col = p.colour[lowf] * (1 - 0.34 * groove)[:, None]
        p.colour[lowf] = 1 - (1 - col) * (1 - 0.22 * lip)[:, None]
    p.tint(body & front & (np.abs(z - (LOW[1] + DOOR[0]) / 2) < 0.07), (0.25, 0.25, 0.27), 0.75)      # the gaps between the doors and under the hood
    p.tint(body & front & (np.abs(z - (DOOR[1] + HOOD[0]) / 2) < 0.06), (0.25, 0.25, 0.27), 0.75)
    back = H.part(p, "Freezer") & p.facing((0, 1, 0), 0.8)
    p.fill(back, (0.90, 0.91, 0.92))
    p.fill(back & (np.abs(x) < CW / 2 + 0.12) & (z > F0 - 0.12) & (z < F1 + 0.12), (0.22, 0.22, 0.24))  # its gasket
    # the hood's louvres
    gr = H.part(p, "Grille") & fwd
    if gr.any():
        v = ((z[gr] - HOOD[0]) / 0.072) % 1.0
        p.colour[gr] = np.clip(p.colour[gr] * (0.36 + 0.70 * v)[:, None], 0, 1)
    # the liner: clean white, a breath of blue; the fan's cowl has slots
    p.vary(liner, 0.012, 0.8, seed=5)
    p.tint(fridge, (0.90, 0.95, 0.99), 0.18)
    cowl = H.part(p, "Cowl") & fwd
    p.tint(cowl & (np.abs(x) < 0.75) & (((z - C1 + 0.62) / 0.085) % 1.0 < 0.42) & (z > C1 - 0.56) & (z < C1 - 0.16), (0.30, 0.34, 0.40), 0.8)
    # wire shelves: bars from front to back, the gaps between them dark
    wire = H.part(p, "Shelf", "Cover") & (up | p.facing((0, 0, -1), 0.7))
    if wire.any():
        bar = np.abs(((x[wire] + CW / 2) / 0.16) % 1.0 - 0.5) < 0.24
        cross = np.abs(((y[wire] + D) / 0.50) % 1.0 - 0.5) < 0.07
        col = p.colour[wire]
        col[~(bar | cross)] = col[~(bar | cross)] * 0.50
        p.colour[wire] = col
    # the crates: clear plastic, what is in them a soft blur of colour (oranges in one, greens in the other)
    crate = H.part(p, "Crate")
    if crate.any():
        P = p.P[crate]
        n1, n2 = jp.noise(P, 0.22, 4), jp.noise(P + 3.1, 0.12, 9)
        left = P[:, 0] < 0
        veg = np.where(left[:, None], np.array([0.96, 0.52, 0.12]), np.array([0.36, 0.66, 0.24]))
        veg = veg * (0.80 + 0.40 * n2)[:, None]
        full = (P[:, 2] < C0 + 0.30 + 0.10 * n1)
        col = np.where(full[:, None], veg * 0.78 + np.array([0.90, 0.96, 0.98]) * 0.22, np.array([0.86, 0.93, 0.96]))
        rim = P[:, 2] > COVER - 0.17
        col[rim] = np.array([0.95, 0.98, 0.99])
        p.colour[crate] = np.clip(col, 0, 1)
    # the freezer: frost in its corners and round its mouth
    if freezer.any():
        P = p.P[freezer]
        edge_ = np.minimum(np.minimum(CW / 2 - np.abs(P[:, 0]), np.minimum(P[:, 2] - F0, F1 - P[:, 2])), 3.0)
        mouth = np.clip(1 - (P[:, 1] + D) / 0.7, 0, 1)
        n = jp.noise(P, 0.18, 6)
        fr = np.clip(0.30 + 0.7 * mouth + 0.5 * np.clip(1 - edge_ / 0.25, 0, 1) + 0.6 * (n - 0.5), 0, 1)
        col = np.array([0.74, 0.84, 0.93])[None, :] * (1 - fr[:, None]) + np.array([0.97, 0.99, 1.0])[None, :] * fr[:, None]
        p.colour[freezer] = np.clip(col, 0, 1)
    frosted = H.part(p, "Cold_Drawer")
    p.vary(frosted, 0.03, 0.5, seed=8)
    ice = H.part(p, "Ice") & up
    if ice.any():
        P = p.P[ice]
        u, v = (P[:, 0] + 1.15) / 0.2, (P[:, 1] + D - 0.60) / 0.275
        cell = (np.abs(u % 1.0 - 0.5) < 0.36) & (np.abs(v % 1.0 - 0.5) < 0.36)
        col = p.colour[ice]
        col[cell] = col[cell] * 0.25 + np.array([0.95, 0.98, 1.0]) * 0.75
        p.colour[ice] = col
    # the glass: pale, with two slanting streaks of reflection and a brighter rim
    glass = H.part(p, "Pane")
    if glass.any():
        P = p.P[glass]
        t = P[:, 0] + 0.55 * P[:, 2]
        streak = np.clip(1 - np.abs(t - 2.2) / 0.34, 0, 1) * 0.55 + np.clip(1 - np.abs(t - 2.95) / 0.10, 0, 1) * 0.45
        col = np.array([0.56, 0.72, 0.80])[None, :] * (1 - streak[:, None]) + np.array([1.0, 1.0, 1.0])[None, :] * streak[:, None]
        p.colour[glass] = np.clip(col, 0, 1)
    p.vary(H.part(p, "Door_Grip", "Freezer_Grip"), 0.02, 0.6, seed=3)
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.68, light=0.16, edge=0.10)
    p.edges(0.02, 0.26, mask=H.part(p, "Door", "Freezer", "Hood", "Bezel", "Door_Handle", "Freezer_Handle", "Castor", "Door_Rack", "ShelfLip", "CoverLip"))

    lit = H.lit(p)
    p.colour[lit] = p.base[lit]
    disp = H.part(p, "Lit_Display") & fwd
    dx, dz, dw, dh = DISP
    ice_blue, dim = (0.62, 0.92, 1.0), (0.05, 0.08, 0.10)
    digits(p, disp, "3", dx - 0.30, dz, 0.22, ice_blue, off=dim)
    digits(p, disp, "-18", dx + 0.23, dz, 0.22, ice_blue, off=dim)
    p.fill(disp & (np.abs(x - (dx - 0.085)) < 0.008) & (np.abs(z - dz) < dh / 2 - 0.05), (0.20, 0.30, 0.36))      # a rule between the two figures
    p.fill(disp & (np.hypot(x - (dx - 0.19), z - (dz + 0.08)) < 0.02), ice_blue)                                 # a degree mark
    H.jobs(p, c, "lit")
    rest = ~lit
    p.spill(H.part(p, "Lit_Strip"), (1.0, 0.97, 0.88), radius=3.0, amount=0.50,
            onto=rest & (fridge | crate | H.part(p, "Ledge", "Shelf", "Cover", "ShelfLip", "CoverLip", "Cowl", "Door_Rack")), points=400)
    p.spill(H.part(p, "Lit_Display"), (0.55, 0.88, 1.0), radius=0.25, amount=0.30, onto=rest & H.part(p, "Bezel", "Hood"), points=80)
