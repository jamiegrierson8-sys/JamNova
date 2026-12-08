"""Pictures for the PCs' third version, drawn with Pillow outside Blender (C69): fans, circuit boards,
vent meshes, ports, marks, fluid. Each PC has a small script of its own (`pc_v3_tNN_art.py`, run with
`uv run`) that calls these with its own colours and writes PNGs to `assets/textures/pc-tiers-v3/tNN/`,
plus that PC's swatch atlas. In Blender the pictures are laid on the model by projection
(`jamnova_paint.Painter.decal`).

The drawing tools are the cameras' (`camera_v10_artlib`); what is added here is what a PC is made of.
Everything is drawn at twice the size and reduced. Colours are (r, g, b) 0-255. Marks are our own: no
real maker's name or logo is drawn.
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw

import camera_v10_artlib as C
import pc_v3_palette as pal
from camera_v10_artlib import (SS, bands, blur, disc, font, from_array, grid, lerp, line, new, over, poly, rounded,  # noqa: F401
                               screen_gloss, smooth, text, trefoil)

OUT = os.path.join(C.ROOT, "assets", "textures", "pc-tiers-v3")


# --------------------------------------------------------------------------- files
def folder(tier):
    path = os.path.join(OUT, f"t{tier:02d}")
    os.makedirs(path, exist_ok=True)
    return path


def save(tier, name, image):
    """Reduce a picture drawn at SS times its size and write it."""
    w, h = image.size
    path = os.path.join(folder(tier), f"{name}.png")
    image.resize((w // SS, h // SS), Image.LANCZOS).save(path)
    print(path, (w // SS, h // SS))
    return path


def atlas(tier, cells=None, size=512):
    """The PC's swatch atlas: the shared cells of `pc_v3_palette`, and {name: (dark, light)} of its own.
    Square, as the unwrap takes its proportions from the image a mesh carries."""
    colours = {**pal.COMMON, **(cells or {})}
    unknown = set(colours) - set(pal.CELL)
    assert not unknown, f"no such cells: {sorted(unknown)}"
    cw, ch = size // pal.GRID[0], size // pal.GRID[1]
    px = np.zeros((size, size, 3))
    t = 1.0 - (np.arange(ch) + 0.5) / ch                              # light at the top of a cell
    for name, (col, row) in pal.CELL.items():
        dark, light = (np.array(c, dtype=float) for c in colours.get(name, pal.SPARE))
        y0 = (pal.GRID[1] - 1 - row) * ch
        px[y0:y0 + ch, col * cw:(col + 1) * cw] = (dark + (light - dark) * t[:, None])[:, None, :]
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, f"pc-tier-{tier:02d}-v3-atlas.png")
    Image.fromarray(np.clip(px, 0, 255).astype(np.uint8), "RGB").save(path)
    print(path)
    return path


# --------------------------------------------------------------------------- small tools
def arr(image):
    return np.asarray(image).astype(float)


def img(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def screen(c, colour, k):
    """Lighten colours c (.., 3) with a colour by k (..): light added, never past white."""
    return 255.0 - (255.0 - c) * (1.0 - (np.asarray(colour, dtype=float) / 255.0) * k[..., None])


def paste(base, top, cx, cy, w):
    """Lay picture `top` on `base`, its middle at (cx, cy) of the base (0..1, y up), `w` of the base's width wide."""
    W, H = base.size
    tw = max(1, round(w * W))
    th = max(1, round(tw * top.size[1] / top.size[0]))
    t = top.resize((tw, th), Image.LANCZOS)
    base.alpha_composite(t, (round(cx * W - tw / 2), round((1 - cy) * H - th / 2)))
    return base


# --------------------------------------------------------------------------- fans
def fan(size=256, ring=((255, 60, 220), (80, 160, 255)), blade=((30, 26, 52), (214, 190, 255)), well=(7, 7, 12),
        hub=(20, 20, 28), cap=(150, 156, 172), blades=9, sweep=1.0, duty=0.62, lit=True, glow=0.7, turn=0.0):
    """A fan seen square on, filling the picture: swept blades in a dark well, a hub with a bright
    cap, and (lit) a ring of light round the rim that falls on the blades. `ring` is one colour or
    two (it runs from the first, upper left, to the second, lower right). Clear outside the circle."""
    im = new(size, size)
    x, y = grid(im)
    x, y = x * 2 - 1, y * 2 - 1
    r, a = np.hypot(x, y), np.arctan2(y, x)
    ring = (ring, ring) if isinstance(ring[0], (int, float)) else ring
    across = smooth(-0.9, 0.9, (x - y) / 1.414)                       # 0 upper left .. 1 lower right
    ringcol = lerp(ring[0], ring[1], across)
    c = np.broadcast_to(np.array(well, dtype=float), (*r.shape, 3)).copy()
    f = ((a + math.radians(turn) + sweep * r * 1.6) * blades / (2 * math.pi)) % 1.0
    k = smooth(0.0, 0.05, f) * (1 - smooth(duty - 0.05, duty, f)) * smooth(0.22, 0.26, r) * (1 - smooth(0.86, 0.89, r))
    shade = 0.62 + 0.38 * (1 - f / duty)                              # each blade lighter along its leading edge
    bladecol = lerp(blade[0], blade[1], smooth(0.20, 0.92, r) if lit else smooth(0.0, 1.6, r)) * shade[..., None]
    c = c + (bladecol - c) * k[..., None]
    if lit:
        c = screen(c, ringcol, glow * np.exp(-((0.92 - r) / 0.30) ** 2) * (r < 0.93) * (0.45 + 0.55 * k))
        band = smooth(0.875, 0.90, r)
        core = np.exp(-((r - 0.945) / 0.03) ** 2)
        c = c + (lerp(ringcol, (255, 255, 255), 0.55 * core) - c) * band[..., None]
    else:
        c = c + (np.array(hub, dtype=float) * 1.5 - c) * smooth(0.875, 0.90, r)[..., None]
    hubk = 1 - smooth(0.225, 0.25, r)
    hubcol = lerp(hub, np.array(hub) * 2.2 + 14, smooth(-0.3, 0.3, y - x))          # the hub: a dark disc lit from the upper left
    c = c + (hubcol - c) * hubk[..., None]
    capk = 1 - smooth(0.095, 0.115, r)
    c = c + (lerp(np.array(cap) * 0.55, cap, smooth(-0.12, 0.12, y - x)) - c) * capk[..., None]
    return from_array(c, (1 - smooth(0.985, 1.0, r)) * 255)


# --------------------------------------------------------------------------- circuit boards
def pcb(w, h, base=((10, 13, 22), (24, 31, 48)), trace=(34, 48, 76), pad=(118, 128, 150), chip=(7, 7, 11), accent=None,
        seed=1, groups=11, slots=(), sockets=(), chips=9, clear=()):
    """A circuit board seen square on: runs of parallel traces that turn at 45 degrees and end in
    pads, chips, a few capacitors; `slots` [(x0, y0, x1, y1)] are long connectors and `sockets`
    [(cx, cy, size)] square ones; `clear` rectangles are left bare (something stands there). All
    0..1, y up. Bold and sparse: it is read from a few studs away, not inspected."""
    im = new(w, h)
    x, y = grid(im)
    im = from_array(lerp(base[0], base[1], smooth(0.0, 1.0, y * 0.6 + x * 0.4)))
    W, H = im.size
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(seed)
    px = lambda u, v: (u * W, (1 - v) * H)                                              # noqa: E731
    busy = [tuple(c) for c in clear] + [tuple(s) for s in slots] + [(cx - s / 2, cy - s * W / H / 2, cx + s / 2, cy + s * W / H / 2) for cx, cy, s in sockets]
    free = lambda u, v, m=0.0: not any(x0 - m < u < x1 + m and y0 - m < v < y1 + m for x0, y0, x1, y1 in busy)   # noqa: E731
    lw = max(2, round(0.0085 * W))
    s = 0.02 * W                                                                        # between neighbouring traces
    for _ in range(groups):
        n = int(rng.integers(3, 7))
        u0, v0 = rng.uniform(0.04, 0.80), rng.uniform(0.06, 0.94)
        sx, sy = rng.choice([-1, 1]), rng.choice([-1, 1])
        l1, l2, l3 = rng.uniform(0.10, 0.34) * W, rng.uniform(0.05, 0.14) * W, rng.uniform(0.05, 0.30) * W
        x0, y0 = u0 * W, (1 - v0) * H
        for k in range(n):
            o = k * s
            a = (x0, y0 + o * sy)
            b = (x0 + sx * (l1 - 0.414 * o), y0 + o * sy)
            l2k = l2 - 0.586 * o
            c_ = (b[0] + sx * l2k, b[1] - sy * l2k)
            e = (c_[0], y0 - sy * (l2 + l3))
            d.line([a, b, c_, e], fill=(*trace, 255), width=lw, joint="curve")
            for p in (a, e):
                d.ellipse((p[0] - lw * 1.1, p[1] - lw * 1.1, p[0] + lw * 1.1, p[1] + lw * 1.1), fill=(*pad, 255))
    for x0, y0, x1, y1 in clear:                                                        # bare where something stands
        a, b = px(x0, y1), px(x1, y0)
        d.rectangle((*a, *b), fill=tuple(int(v) for v in lerp(base[0], base[1], np.array(0.35))) + (255,))
    for _ in range(chips):
        u, v = rng.uniform(0.06, 0.94), rng.uniform(0.06, 0.94)
        cw, chh = rng.uniform(0.035, 0.085), rng.uniform(0.035, 0.085) * W / H
        if not free(u, v, 0.05):
            continue
        a, b = px(u - cw / 2, v + chh / 2), px(u + cw / 2, v - chh / 2)
        d.rectangle((a[0] - lw, a[1], b[0] + lw, b[1]), fill=(*pad, 255))                  # its legs, either side
        d.rectangle((*a, *b), fill=(*chip, 255), outline=tuple(min(255, v + 34) for v in chip) + (255,), width=max(1, lw // 2))
        d.ellipse((a[0] + lw, a[1] + lw, a[0] + lw * 2.4, a[1] + lw * 2.4), fill=(*pad, 255))
    for _ in range(chips):
        u, v = rng.uniform(0.05, 0.95), rng.uniform(0.05, 0.95)
        if not free(u, v, 0.04):
            continue
        c0, rr = px(u, v), rng.uniform(0.012, 0.02) * W
        d.ellipse((c0[0] - rr, c0[1] - rr, c0[0] + rr, c0[1] + rr), fill=(*pad, 255))
        d.pieslice((c0[0] - rr, c0[1] - rr, c0[0] + rr, c0[1] + rr), 300, 120, fill=tuple(int(v * 0.45) for v in pad) + (255,))
    for x0, y0, x1, y1 in slots:
        a, b = px(x0, y1), px(x1, y0)
        d.rounded_rectangle((*a, *b), radius=lw, fill=(*chip, 255), outline=tuple(min(255, v + 40) for v in chip) + (255,), width=max(1, lw // 2))
        long_x = (x1 - x0) * W > (y1 - y0) * H
        m = (a[1] + b[1]) / 2 if long_x else (a[0] + b[0]) / 2
        seg = (a[0] + lw * 2, m, b[0] - lw * 2, m) if long_x else (m, a[1] + lw * 2, m, b[1] - lw * 2)
        d.line(seg, fill=(*(accent or pad), 255), width=max(2, lw // 2))
    for cx, cy, sz in sockets:
        hw = sz / 2
        a, b = px(cx - hw, cy + hw * W / H), px(cx + hw, cy - hw * W / H)
        d.rectangle((*a, *b), fill=(*chip, 255), outline=(*pad, 255), width=lw)
        d.rectangle((a[0] + lw * 3, a[1] + lw * 3, b[0] - lw * 3, b[1] - lw * 3), outline=tuple(int(v * 0.5) for v in pad) + (255,), width=max(1, lw // 2))
    if accent:
        for _ in range(5):
            u, v = rng.uniform(0.08, 0.92), rng.uniform(0.08, 0.92)
            if free(u, v, 0.03):
                c0 = px(u, v)
                d.ellipse((c0[0] - lw * 1.3, c0[1] - lw * 1.3, c0[0] + lw * 1.3, c0[1] + lw * 1.3), fill=(*accent, 255))
    return im


# --------------------------------------------------------------------------- vents
def _hex(X, Y, cell):
    """Distance from the nearest centre of a honeycomb (as its apothem measures it), and the offsets."""
    a, b = cell, cell * math.sqrt(3)
    best = None
    for ox, oy in ((0.0, 0.0), (a / 2, b / 2)):
        dx = (X - ox + a / 2) % a - a / 2
        dy = (Y - oy + b / 2) % b - b / 2
        dist = np.maximum(np.abs(dx), np.abs(dx) / 2 + np.abs(dy) * (math.sqrt(3) / 2))
        best = (dist, dx, dy) if best is None else tuple(np.where(dist < best[0], v, o) for v, o in zip((dist, dx, dy), best))
    return best


def hexmesh(w, h, cell=0.075, web=(30, 32, 42), hole=(5, 5, 9), wall=0.24, lights=(), ambient=None, clear=False):
    """A honeycomb vent seen square on: dark holes in a web, each with a lit lower lip. `lights`
    [(cx, cy, radius, colour, strength)] glow behind it and show through the holes (and catch the
    web a little); `ambient` (colour, strength) lights every hole. With `clear`, the web is
    left transparent, to lie over whatever the panel already is."""
    im = new(w, h)
    x, y = grid(im)
    X, Y = x, y * h / w
    dist, dx, dy = _hex(X, Y, cell)
    edge = cell / 2 * (1 - wall)
    inhole = 1 - smooth(edge - cell * 0.03, edge + cell * 0.03, dist)
    behind = np.broadcast_to(np.array(hole, dtype=float), (*x.shape, 3)).copy()
    if ambient:
        behind = screen(behind, ambient[0], np.full(x.shape, float(ambient[1])))
    for cx, cy, rad, colour, strength in lights:
        behind = screen(behind, colour, strength * np.exp(-(np.hypot(X - cx, Y - cy * h / w) / rad) ** 2))
    behind = behind * (0.55 + 0.45 * smooth(-edge, edge * 0.6, -dy))[..., None]          # the upper part of each hole is in the web's shadow
    webcol = np.broadcast_to(np.array(web, dtype=float), (*x.shape, 3)) * (0.86 + 0.30 * smooth(-edge, edge, dy) * smooth(edge, edge + cell * 0.10, dist))[..., None]
    for cx, cy, rad, colour, strength in lights:
        webcol = screen(webcol, colour, 0.22 * strength * np.exp(-(np.hypot(X - cx, Y - cy * h / w) / rad) ** 2))
    c = webcol + (behind - webcol) * inhole[..., None]
    return from_array(c, inhole * 255 if clear else None)


def holes(w, h, cols, rows, hole=(6, 6, 10), lip=(70, 72, 84), fill=0.62, round_=False, lights=()):
    """A grid of punched holes on a clear ground (square, or round): dark, with a light lower lip."""
    im = new(w, h)
    x, y = grid(im)
    fx, fy = (x * cols) % 1.0 - 0.5, (y * rows) % 1.0 - 0.5
    dist = np.hypot(fx, fy) if round_ else np.maximum(np.abs(fx), np.abs(fy))
    k = 1 - smooth(fill / 2 - 0.05, fill / 2 + 0.03, dist)
    c = np.broadcast_to(np.array(hole, dtype=float), (*x.shape, 3)).copy()
    for cx, cy, rad, colour, strength in lights:
        c = screen(c, colour, strength * np.exp(-(np.hypot(x - cx, (y - cy) * h / w) / rad) ** 2))
    lipk = smooth(fill / 2 - 0.16, fill / 2 - 0.02, -fy) * (dist < fill / 2)
    c = c + (np.array(lip, dtype=float) - c) * (0.8 * lipk)[..., None]
    return from_array(c, k * 255)


def slats(w, h, n, slot=(5, 5, 9), lip=(92, 96, 110), share=0.5, upright=False, lights=(), ambient=None):
    """Slots across a clear ground (a louvred vent): each a dark slot with a caught lower lip."""
    im = new(w, h)
    x, y = grid(im)
    t, s = (x, y) if upright else (y, x)
    f = (t * n) % 1.0
    k = smooth(0.5 - share / 2 - 0.04, 0.5 - share / 2 + 0.04, f) * (1 - smooth(0.5 + share / 2 - 0.04, 0.5 + share / 2 + 0.04, f))
    ends = smooth(0.0, 0.03, s) * (1 - smooth(0.97, 1.0, s))
    c = np.broadcast_to(np.array(slot, dtype=float), (*x.shape, 3)).copy()
    if ambient:
        c = screen(c, ambient[0], np.full(x.shape, float(ambient[1])))
    for cx, cy, rad, colour, strength in lights:
        c = screen(c, colour, strength * np.exp(-(np.hypot(x - cx, (y - cy) * h / w) / rad) ** 2))
    lipk = np.exp(-((f - (0.5 - share / 2 + 0.07)) / 0.05) ** 2)
    c = c + (np.array(lip, dtype=float) - c) * (0.85 * lipk)[..., None]
    return from_array(c, k * ends * 255)


# --------------------------------------------------------------------------- light
def glowbar(w, h, colour, hot=(255, 255, 255), core=0.55, upright=False, ends=0.06):
    """A lit strip: its colour, hotter along the middle, soft at the ends."""
    im = new(w, h)
    x, y = grid(im)
    across, along = (x, y) if upright else (y, x)
    c = lerp(colour, hot, core * np.exp(-((across - 0.5) / 0.22) ** 2))
    c = c * (0.80 + 0.20 * smooth(0.0, ends * 2, along) * (1 - smooth(1 - ends * 2, 1.0, along)))[..., None]
    return from_array(c)


def sweep(w, h, stops, upright=False):
    """Colours running one into the next along a strip (a rainbow of light)."""
    im = new(w, h)
    x, y = grid(im)
    t = (y if upright else x) * (len(stops) - 1)
    i = np.clip(np.floor(t).astype(int), 0, len(stops) - 2)
    s = np.array(stops, dtype=float)
    return from_array(s[i] + (s[i + 1] - s[i]) * (t - i)[..., None])


def fluid(w=256, h=448, seed=4, bubbles=24, colour=(245, 255, 190)):
    """Over a tank's lit fluid: rising bubbles and the tube's own reflection, on a clear ground."""
    im = new(w, h)
    rng = np.random.default_rng(seed)
    d = ImageDraw.Draw(im)
    W, H = im.size
    for _ in range(bubbles):
        bx, by, br = rng.uniform(0.12, 0.88), rng.uniform(0.05, 0.95), rng.uniform(0.014, 0.042)
        d.ellipse(((bx - br) * W, by * H - br * W, (bx + br) * W, by * H + br * W), outline=(*colour, 210), width=max(2, int(br * W * 0.28)))
        d.ellipse(((bx - br * 0.5) * W, by * H - br * 0.6 * W, (bx - br * 0.1) * W, by * H - br * 0.2 * W), fill=(255, 255, 255, 230))
    x, y = grid(im)
    streak = np.exp(-((x - 0.20) / 0.05) ** 2) * 150 + np.exp(-((x - 0.84) / 0.03) ** 2) * 80
    im.alpha_composite(from_array(np.full((*x.shape, 3), 255.0), streak * smooth(0.02, 0.12, y) * (1 - smooth(0.88, 0.98, y))))
    return im


# --------------------------------------------------------------------------- marks, ports, dials
def crown(size=256, colour=(255, 255, 255)):
    """Our mark for the best machines: a plain crown of three points. Clear ground."""
    im = new(size, size)
    poly(im, [(0.12, 0.26), (0.88, 0.26), (0.95, 0.70), (0.71, 0.50), (0.50, 0.80), (0.29, 0.50), (0.05, 0.70)], (*colour, 255))
    return poly(im, [(0.12, 0.14), (0.88, 0.14), (0.88, 0.21), (0.12, 0.21)], (*colour, 255))


def bolt(size=96, colour=(150, 156, 170), slot=True):
    """A screw head seen square on: a domed disc lit from the upper left, a cross cut in it. Clear ground."""
    im = new(size, size)
    x, y = grid(im)
    x, y = x * 2 - 1, y * 2 - 1
    r = np.hypot(x, y)
    c = lerp(np.array(colour) * 0.55, np.minimum(np.array(colour) * 1.35, 255), smooth(-0.9, 0.9, (y - x) / 1.414))
    c = c * (1 - 0.35 * smooth(0.70, 1.0, r))[..., None]
    if slot:
        cut = ((np.abs(x) < 0.11) | (np.abs(y) < 0.11)) & (r < 0.60)
        c = c * np.where(cut, 0.30, 1.0)[..., None]
    return from_array(c, (1 - smooth(0.90, 1.0, r)) * 255)


def ports(w=256, h=72, usb=2, jacks=((80, 200, 110), (230, 120, 160)), body=(10, 10, 14)):
    """A strip of front sockets on a clear ground: blue-tongued data ports, then round audio jacks."""
    im = new(w, h)
    n = usb + len(jacks)
    step = 1.0 / n
    for i in range(usb):
        cx = step * (i + 0.5)
        rounded(im, cx - step * 0.36, 0.26, cx + step * 0.36, 0.74, 0.012, (*body, 255))
        rounded(im, cx - step * 0.28, 0.44, cx + step * 0.28, 0.62, 0.006, (48, 110, 235, 255))
        rounded(im, cx - step * 0.28, 0.56, cx + step * 0.28, 0.62, 0.004, (120, 170, 255, 255))
    for j, colour in enumerate(jacks):
        cx = step * (usb + j + 0.5)
        disc(im, cx, 0.5, step * 0.26, (*colour, 255))
        disc(im, cx, 0.5, step * 0.15, (*body, 255))
    return im


def gauge(size=256, face=(180, 255, 80), dark=(16, 40, 8), needle=(20, 30, 10), value=0.68):
    """A round lit dial: ticks round the rim, a needle, a hub."""
    im = new(size, size)
    x, y = grid(im)
    x, y = x * 2 - 1, y * 2 - 1
    r = np.hypot(x, y)
    c = lerp(np.array(face) * 0.72, face, smooth(-0.8, 0.8, y))
    c = lerp(c, np.minimum(np.array(face) * 1.25 + 30, 255), np.exp(-(r / 0.5) ** 2) * 0.5)
    im = from_array(c, (1 - smooth(0.97, 1.0, r)) * 255)
    for k in range(9):
        a = math.radians(225 - 270 * k / 8)
        line(im, [(0.5 + 0.34 * math.cos(a), 0.5 + 0.34 * math.sin(a)), (0.5 + 0.43 * math.cos(a), 0.5 + 0.43 * math.sin(a))], (*dark, 255), 0.03 if k % 2 == 0 else 0.018)
    a = math.radians(225 - 270 * value)
    line(im, [(0.5, 0.5), (0.5 + 0.36 * math.cos(a), 0.5 + 0.36 * math.sin(a))], (*needle, 255), 0.045)
    disc(im, 0.5, 0.5, 0.07, (*needle, 255))
    return im


def stripes(w, h, period=0.6, colours=((255, 176, 10), (28, 26, 30)), angle=45.0):
    """Hazard stripes, a little lighter towards the top."""
    im = bands(w, h, list(colours), angle, period)
    x, y = grid(im)
    a = arr(im)
    a[..., :3] *= (0.88 + 0.18 * smooth(0.0, 1.0, y))[..., None]
    return img(a)


# --------------------------------------------------------------------------- whole faces
def behind_mesh(w, h, fans, cell=0.06, web=(30, 32, 42), wall=0.26, ground=(5, 5, 9)):
    """A honeycomb vent with fans seen through it: `fans` [(picture, cx, cy, width as a share of w)]."""
    im = new(w, h, ground)
    for picture, cx, cy, fw in fans:
        paste(im, picture, cx, cy, fw)
    a = arr(im)
    a[..., :3] *= 0.80                                                # what lies behind is in shade
    im = img(a)
    return over(im, _web(w, h, cell, web, wall))


def _web(w, h, cell, web, wall):
    """Only the web of a honeycomb, on a clear ground, lit along its lower rims."""
    im = new(w, h)
    x, y = grid(im)
    dist, dx, dy = _hex(x, y * h / w, cell)
    edge = cell / 2 * (1 - wall)
    k = smooth(edge - cell * 0.03, edge + cell * 0.03, dist)
    c = np.broadcast_to(np.array(web, dtype=float), (*x.shape, 3)) * (0.86 + 0.34 * smooth(-edge, edge, dy) * smooth(edge, edge + cell * 0.10, dist))[..., None]
    return from_array(c, k * 255)


def rear_panel(w, h, plate=((20, 22, 28), (46, 50, 60)), metal=(120, 126, 140), dark=(5, 5, 8), glow=None, fan=(0.66, 0.72, 0.17)):
    """The back of a tower seen square on: the board's sockets in a bright plate, a fan grille
    beside it, the card slots below, the supply at the foot. `glow` is the colour of light inside."""
    im = new(w, h)
    x, y = grid(im)
    im = from_array(lerp(plate[0], plate[1], smooth(0.0, 1.0, y)))
    m, dk = (*metal, 255), (*dark, 255)
    rounded(im, 0.09, 0.55, 0.33, 0.92, 0.012, m)                                         # the sockets' plate
    for k, (x0, x1, yy) in enumerate(((0.12, 0.20, 0.86), (0.23, 0.30, 0.86), (0.12, 0.30, 0.79), (0.12, 0.20, 0.72), (0.23, 0.30, 0.72), (0.12, 0.30, 0.65))):
        rounded(im, x0, yy - 0.022 * w / h, x1, yy + 0.022 * w / h, 0.005, (48, 110, 235, 255) if k in (1, 3) else dk)
    for k in range(3):
        disc(im, 0.14 + k * 0.07, 0.585, 0.022, [(80, 200, 110, 255), (230, 120, 160, 255), (90, 160, 240, 255)][k])
        disc(im, 0.14 + k * 0.07, 0.585, 0.011, dk)
    fx, fy, fr = fan                                                                      # the fan's grille: rings and a cross
    disc(im, fx, fy, fr, dk)
    if glow:
        lit = new(w, h)
        disc(lit, fx, fy, fr * 0.85, (*glow, 120))
        over(im, blur(lit, w * 0.03))
    for rr in (1.0, 0.72, 0.44):
        d = ImageDraw.Draw(im)
        W, H = im.size
        d.ellipse(((fx - fr * rr) * W, (1 - fy) * H - fr * rr * W, (fx + fr * rr) * W, (1 - fy) * H + fr * rr * W), outline=m, width=max(2, round(0.010 * W)))
    for a in (45, 135):
        ca, sa = math.cos(math.radians(a)) * fr, math.sin(math.radians(a)) * fr * w / h
        line(im, [(fx - ca, fy - sa), (fx + ca, fy + sa)], m, 0.010)
    disc(im, fx, fy, fr * 0.2, m)
    for k in range(6):                                                                     # the card slots
        yy = 0.47 - k * 0.042
        rounded(im, 0.09, yy - 0.014, 0.60, yy + 0.014, 0.004, m)
        rounded(im, 0.11, yy - 0.006, 0.58, yy + 0.006, 0.002, dk)
    rounded(im, 0.09, 0.03, 0.91, 0.19, 0.010, (*[int(v * 0.6) for v in metal], 255))      # the supply
    supply = hexmesh(int(w * 0.52), int(h * 0.12), cell=0.07, web=tuple(int(v * 0.6) for v in metal), hole=dark)
    paste(im, supply, 0.40, 0.11, 0.52)
    rounded(im, 0.72, 0.06, 0.88, 0.16, 0.006, dk)
    rounded(im, 0.755, 0.085, 0.845, 0.135, 0.004, (*[int(v * 0.35) for v in metal], 255))
    return im


def side_panel(w, h, plate=((24, 26, 34), (56, 60, 72)), seam=(8, 8, 12), vent=None, screws=(150, 156, 170)):
    """The closed side of a tower seen square on: a plain panel with a pressed border, four
    screws, and (with `vent` = (x0, y0, x1, y1, picture)) a vent let into it."""
    im = new(w, h)
    x, y = grid(im)
    c = lerp(plate[0], plate[1], smooth(0.0, 1.0, y * 0.8 + x * 0.2))
    edge = np.minimum(np.minimum(x, 1 - x) * w / h, np.minimum(y, 1 - y))
    c = c * (1 - 0.45 * np.exp(-((edge - 0.045) / 0.006) ** 2))[..., None]                 # the pressed border: a dark line and a light one inside it
    c = c + (255 - c) * (0.10 * np.exp(-((edge - 0.058) / 0.006) ** 2))[..., None]
    im = from_array(c)
    if vent:
        x0, y0, x1, y1, picture = vent
        paste(im, picture, (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0)
    b = bolt(64, screws)
    for cx, cy in ((0.04, 0.06), (0.96, 0.06), (0.04, 0.94), (0.96, 0.94)):
        paste(im, b, cx, cy, 0.035)
    return im
