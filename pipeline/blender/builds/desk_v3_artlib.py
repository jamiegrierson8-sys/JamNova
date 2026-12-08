"""Pictures for the desks' third version, drawn with Pillow outside Blender (C72): what a screen
shows, a keyboard's keys, mats. Each desk has a small script of its own (`desk_v3_tNN_art.py`, run
with `uv run`) that calls these with its own colours and writes PNGs to
`assets/textures/desk-tiers-v3/tNN/`, plus that desk's swatch atlas.

The drawing tools are the cameras' and the PCs' (`camera_v10_artlib`, `pc_v3_artlib`: everything
there is here too, as `A.fan`, `A.hexmesh`, `A.sweep`, `A.glowbar`, `A.crown` ...). Everything is
drawn at twice the size and reduced. Colours are (r, g, b) 0-255. Marks are our own: no real
maker's name, logo or interface is drawn.

Screens are built from a few pieces so that every desk's screens differ:

    im = A.ui(w, h, top, bottom)                      # a background
    A.window(im, x0, y0, x1, y1, ...)                 # a panel; then draw in it, 0..1 across the SCREEN, y up
    A.lines(...), A.bars(...), A.plot(...), A.donut(...), A.tiles(...), A.wave(...)
    A.screen_done(im)                                 # gloss and a faint vignette

and there are finished ones to start from: `desktop`, `game`, `code`, `dash`, `timeline`, `chat`.
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw

import camera_v10_artlib as C
import desk_v3_palette as pal
from camera_v10_artlib import (SS, bands, blur, disc, font, from_array, grid, landscape, lerp, line, new, over, poly, rounded,  # noqa: F401
                               screen_gloss, smooth, text, trefoil, zigzag_mark, mountain_mark)
from pc_v3_artlib import (arr, behind_mesh, bolt, crown, fan, fluid, gauge, glowbar, hexmesh, holes, img, paste, pcb, ports, screen, slats,  # noqa: F401
                          stripes, sweep)

OUT = os.path.join(C.ROOT, "assets", "textures", "desk-tiers-v3")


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
    """The desk's swatch atlas: the shared cells of `desk_v3_palette`, and {name: (dark, light)} of its own."""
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
    path = os.path.join(OUT, f"desk-tier-{tier:02d}-v3-atlas.png")
    Image.fromarray(np.clip(px, 0, 255).astype(np.uint8), "RGB").save(path)
    print(path)
    return path


def rgba(c, a=255):
    return (*c[:3], a)


def shade(c, k):
    return tuple(int(max(0, min(255, v * k))) for v in c[:3])


def blend(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# --------------------------------------------------------------------------- keyboards
# Key widths in units, back row first. The geometry (`desk_v3_parts.keyboard`) makes one bar a row,
# equally deep; this draws the keys on them, so both take `rows` and `gap` from the same numbers.
LAYOUTS = pal.LAYOUTS


def keys(w, h, layout="tkl", cap=((60, 62, 74), (96, 100, 116)), gap=(8, 8, 12), legend=(220, 224, 236), accent=None, accents=(), glow=None,
         row_gap=0.14, key_gap=0.10, round_=0.16, lit_legends=False, seed=1):
    """A keyboard's key field seen from above, filling the picture (the rows equally deep, back row
    at the top). `cap` is (dark, light) of a key top; `accents` lists (row, key) to draw in
    `accent` (escape, enter, arrows). `glow` lights the gaps between the keys: one colour, or a
    list of colours swept across. Negative widths in a layout are spaces. Legends are small light
    marks, not letters."""
    rows = LAYOUTS[layout] if isinstance(layout, str) else layout
    units = max(sum(abs(k) for k in row) for row in rows)
    im = new(w, h, gap)
    W, H = im.size
    if glow is not None:
        cols = [glow] if isinstance(glow[0], (int, float)) else list(glow)
        x, y = grid(im)
        t = x * (len(cols) - 1)
        i = np.clip(t.astype(int), 0, max(len(cols) - 2, 0))
        g = lerp(np.array(cols)[i], np.array(cols)[np.minimum(i + 1, len(cols) - 1)], t - i) if len(cols) > 1 else np.broadcast_to(np.array(cols[0], dtype=float), (*x.shape, 3))
        im = from_array(g * 0.85)
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(seed)
    pitch_y, u = H / len(rows), W / units
    for r, row in enumerate(rows):
        y0, y1 = r * pitch_y + pitch_y * row_gap / 2, (r + 1) * pitch_y - pitch_y * row_gap / 2
        x = 0.0
        for k, width in enumerate(row):
            if width < 0:
                d.rectangle((x * u, r * pitch_y, (x - width) * u, (r + 1) * pitch_y), fill=rgba(gap)) if glow is not None else None
                x -= width
                continue
            x0, x1 = x * u + u * key_gap / 2, (x + width) * u - u * key_gap / 2
            x += width
            base = accent if accent and (r, k) in accents else None
            lo, hi = (shade(base, 0.72), base) if base else cap
            rad = min(x1 - x0, y1 - y0) * round_
            d.rounded_rectangle((x0, y0, x1, y1), radius=rad, fill=rgba(lo))                    # the key's skirt
            ix, iy = (y1 - y0) * 0.10, (y1 - y0) * 0.07
            d.rounded_rectangle((x0 + ix, y0 + iy, x1 - ix, y1 - iy * 2.6), radius=rad, fill=rgba(hi))   # its top, nearer the back
            d.line((x0 + ix + rad, y0 + iy + 1, x1 - ix - rad, y0 + iy + 1), fill=rgba(blend(hi, (255, 255, 255), 0.22)), width=max(1, SS))
            if legend is not None and width < 3:
                lc = legend if not lit_legends else blend(legend, (255, 255, 255), 0.3)
                cx, cy = x0 + (x1 - x0) * (0.5 if width > 1.2 else 0.42), (y0 + y1) / 2 - iy * 1.6
                s = (y1 - y0) * 0.10
                kind = rng.integers(0, 3)
                if kind == 0:
                    d.line((cx - s, cy - s, cx - s, cy + s, cx + s, cy + s), fill=rgba(lc, 230), width=max(1, SS))
                elif kind == 1:
                    d.ellipse((cx - s, cy - s, cx + s, cy + s), outline=rgba(lc, 230), width=max(1, SS))
                else:
                    d.line((cx - s, cy, cx + s, cy), fill=rgba(lc, 230), width=max(1, SS + 1))
    return im


# --------------------------------------------------------------------------- screens: pieces
def ui(w, h, top=(40, 30, 90), bottom=(14, 12, 34), glow=None):
    """A screen's background: a vertical fall of colour, with an optional soft bloom (x, y, radius, colour)."""
    im = new(w, h)
    x, y = grid(im)
    im = from_array(lerp(bottom, top, smooth(0.0, 1.0, y)))
    if glow:
        gx, gy, gr, gc = glow
        g = new(w, h)
        disc(g, gx, gy, gr, rgba(gc, 150))
        over(im, blur(g, w * gr * 0.5))
    return im


def window(im, x0, y0, x1, y1, fill=(20, 20, 40), alpha=215, bar=None, r=0.012, border=None, dots=True):
    """A panel on a screen (0..1 across the picture, y up). `bar` colours a title bar along its top."""
    rounded(im, x0, y0, x1, y1, r, rgba(fill, alpha)) if border is None else (rounded(im, x0 - 0.004, y0 - 0.006, x1 + 0.004, y1 + 0.006, r, rgba(border)),
                                                                              rounded(im, x0, y0, x1, y1, r, rgba(fill, 255)))
    if bar:
        bh = 0.055
        W, H = im.size
        ImageDraw.Draw(im).rounded_rectangle((x0 * W, (1 - y1) * H, x1 * W, (1 - y1 + bh) * H), radius=r * W, fill=rgba(bar))
        if dots:
            for i, c in enumerate(((255, 96, 92), (255, 196, 60), (60, 210, 100))):
                disc(im, x0 + 0.018 + i * 0.022, y1 - bh / 2, 0.006, rgba(c))
    return im


def lines(im, x0, y0, x1, y1, n, colours=((120, 220, 255), (255, 120, 220), (200, 200, 220)), width=0.010, seed=1, indent=True, min_len=0.25):
    """Rows of short strokes, as text or code reads from a distance."""
    rng = np.random.default_rng(seed)
    for i in range(n):
        y = y1 - (i + 0.5) * (y1 - y0) / n
        x = x0 + (rng.integers(0, 3) * 0.035 if indent else 0.0)
        end = x0 + (x1 - x0) * rng.uniform(min_len, 1.0)
        while x < end - 0.02:
            seg = min(rng.uniform(0.03, 0.14) * (x1 - x0) * 2, end - x)
            line(im, [(x, y), (x + seg, y)], rgba(colours[rng.integers(0, len(colours))]), width)
            x += seg + 0.022
    return im


def bars(im, x0, y0, x1, y1, n, colours=((90, 200, 255), (160, 110, 255)), seed=2, gap=0.3, values=None):
    """A bar chart; colours run from the first (short) to the second (tall)."""
    rng = np.random.default_rng(seed)
    vals = values or [0.25 + 0.75 * abs(math.sin(i * 0.9 + seed)) * rng.uniform(0.6, 1.0) for i in range(n)]
    step = (x1 - x0) / n
    for i, v in enumerate(vals):
        rounded(im, x0 + i * step + step * gap / 2, y0, x0 + (i + 1) * step - step * gap / 2, y0 + (y1 - y0) * v, step * 0.12, rgba(blend(colours[0], colours[1], v)))
    return im


def plot(im, x0, y0, x1, y1, colour=(120, 255, 190), n=14, seed=3, width=0.008, fill=True, trend=0.5):
    """A line chart that wanders upward."""
    rng = np.random.default_rng(seed)
    v, pts = 0.25, []
    for i in range(n):
        v = float(np.clip(v + rng.uniform(-0.18, 0.18 + trend * 0.2), 0.08, 0.95))
        pts.append((x0 + (x1 - x0) * i / (n - 1), y0 + (y1 - y0) * v))
    if fill:
        poly(im, [(x0, y0)] + pts + [(x1, y0)], rgba(colour, 46))
    line(im, pts, rgba(colour), width)
    return im


def donut(im, cx, cy, r, colours=((255, 110, 210), (110, 190, 255), (255, 210, 90)), shares=(0.45, 0.33, 0.22), hole=0.58, back=(20, 20, 40)):
    """A ring chart."""
    W, H = im.size
    d = ImageDraw.Draw(im)
    box_ = ((cx - r) * W, (1 - cy) * H - r * W, (cx + r) * W, (1 - cy) * H + r * W)
    a = -90.0
    for c, s in zip(colours, shares):
        d.pieslice(box_, a, a + 360 * s - 3, fill=rgba(c))
        a += 360 * s
    disc(im, cx, cy, r * hole, rgba(back))
    return im


def tiles(im, x0, y0, x1, y1, cols, rows, colours, gap=0.25, r=0.2, seed=4, lit=0.6):
    """A grid of tiles (thumbnails, pads, a stream deck's keys); a share `lit` of them is coloured."""
    rng = np.random.default_rng(seed)
    sx, sy = (x1 - x0) / cols, (y1 - y0) / rows
    for j in range(rows):
        for i in range(cols):
            c = colours[rng.integers(0, len(colours))] if rng.uniform() < lit else (44, 46, 60)
            rounded(im, x0 + i * sx + sx * gap / 2, y0 + j * sy + sy * gap / 2, x0 + (i + 1) * sx - sx * gap / 2, y0 + (j + 1) * sy - sy * gap / 2, sx * r, rgba(c))
    return im


def wave(im, x0, y0, x1, y1, colour=(120, 220, 255), n=64, seed=5, mirror=True):
    """A sound's wave form: upright strokes of varying height about a middle line."""
    rng = np.random.default_rng(seed)
    cy, half = (y0 + y1) / 2, (y1 - y0) / 2
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        v = half * (0.12 + 0.88 * abs(math.sin(i * 0.37 + seed) * math.sin(i * 0.11 + 1.0)) * rng.uniform(0.5, 1.0))
        line(im, [(x, cy - (v if mirror else 0)), (x, cy + v)], rgba(colour), (x1 - x0) / n * 0.55)
    return im


def screen_done(im, gloss=0.10, vignette=0.25):
    """Finish a screen: darker towards the corners, a soft diagonal reflection."""
    x, y = grid(im)
    a = np.asarray(im).astype(float)
    v = 1.0 - vignette * smooth(0.45, 1.05, np.hypot((x - 0.5) * 1.6, (y - 0.5) * 1.6))
    a[..., :3] *= v[..., None]
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    return screen_gloss(out, gloss) if gloss else out


# --------------------------------------------------------------------------- screens: finished ones to start from
def desktop(w=448, h=300, sky=((70, 150, 255), (170, 220, 255)), accent=(255, 110, 200), bar=(22, 24, 40), ground=(70, 170, 110)):
    """A plain desktop: a landscape wallpaper, a task bar, one open window with text."""
    im = landscape(w, h, sky=sky, ground=ground)
    rounded(im, 0.0, 0.0, 1.0, 0.075, 0.0, rgba(bar, 235))
    for i, c in enumerate((accent, (255, 210, 90), (110, 220, 150), (230, 230, 240))):
        rounded(im, 0.03 + i * 0.05, 0.016, 0.06 + i * 0.05, 0.060, 0.006, rgba(c))
    window(im, 0.08, 0.20, 0.56, 0.88, fill=(244, 246, 252), alpha=245, bar=accent)
    lines(im, 0.11, 0.26, 0.53, 0.76, 7, colours=((70, 80, 110), (120, 130, 160)), width=0.011)
    return screen_done(im)


def game(w=448, h=260, sky=((255, 120, 170), (60, 40, 130)), sun=(255, 220, 120), far=(90, 60, 170), near=(40, 30, 100), ground=(30, 22, 70),
         hud=(120, 240, 255), accent=(255, 90, 160)):
    """A game in play: a wide landscape with a small interface over it (bars, a map, a crosshair)."""
    im = landscape(w, h, sky=(sky[1], sky[0]), sun=sun, far=far, near=near, ground=ground, snow=blend(far, (255, 255, 255), 0.6))
    rounded(im, 0.03, 0.90, 0.30, 0.935, 0.006, rgba((10, 10, 24), 170))
    rounded(im, 0.03, 0.90, 0.24, 0.935, 0.006, rgba(accent))
    rounded(im, 0.03, 0.85, 0.22, 0.88, 0.006, rgba((10, 10, 24), 170))
    rounded(im, 0.03, 0.85, 0.15, 0.88, 0.006, rgba(hud))
    disc(im, 0.90, 0.80, 0.075, rgba((10, 10, 24), 180))
    disc(im, 0.90, 0.80, 0.060, rgba(blend(hud, (10, 10, 24), 0.55)))
    disc(im, 0.905, 0.815, 0.010, rgba(accent))
    for i in range(5):
        rounded(im, 0.36 + i * 0.058, 0.03, 0.36 + i * 0.058 + 0.048, 0.115, 0.006, rgba((10, 10, 24), 170) if i != 1 else rgba(hud, 230))
    line(im, [(0.485, 0.5), (0.515, 0.5)], rgba((255, 255, 255), 220), 0.004)
    line(im, [(0.5, 0.475), (0.5, 0.525)], rgba((255, 255, 255), 220), 0.004)
    return screen_done(im)


def code(w=300, h=448, bg=((26, 22, 52), (14, 12, 30)), colours=((120, 220, 255), (255, 120, 220), (190, 255, 150), (210, 210, 230)), bar=(40, 34, 78), n=22, seed=3):
    """A text editor, upright or wide: a gutter, lines of coloured strokes."""
    im = ui(w, h, bg[0], bg[1])
    rounded(im, 0.0, 0.94, 1.0, 1.0, 0.0, rgba(bar))
    rounded(im, 0.0, 0.0, 0.10, 0.94, 0.0, rgba(shade(bar, 0.6)))
    for i in range(n):
        y = 0.91 - (i + 0.5) * 0.88 / n
        line(im, [(0.035, y), (0.065, y)], rgba((110, 110, 140)), 0.008)
    lines(im, 0.15, 0.03, 0.95, 0.91, n, colours=colours, width=0.012, seed=seed)
    return screen_done(im)


def dash(w=448, h=260, bg=((30, 26, 66), (14, 12, 34)), a=(110, 200, 255), b=(255, 110, 210), c=(255, 210, 90), panel=(24, 22, 50), seed=2):
    """A dashboard: a ring chart, bars, a line chart, a column of readings."""
    im = ui(w, h, bg[0], bg[1])
    window(im, 0.03, 0.52, 0.34, 0.95, fill=panel)
    donut(im, 0.185, 0.735, 0.085, colours=(b, a, c), back=panel)
    window(im, 0.37, 0.52, 0.97, 0.95, fill=panel)
    bars(im, 0.40, 0.56, 0.94, 0.90, 14, colours=(a, b), seed=seed)
    window(im, 0.03, 0.06, 0.62, 0.47, fill=panel)
    plot(im, 0.06, 0.10, 0.59, 0.43, colour=a, seed=seed)
    window(im, 0.65, 0.06, 0.97, 0.47, fill=panel)
    lines(im, 0.68, 0.10, 0.94, 0.43, 5, colours=(a, b, c), width=0.014, seed=seed, indent=False)
    return screen_done(im)


def timeline(w=448, h=260, bg=((34, 34, 44), (18, 18, 24)), a=(255, 150, 60), b=(90, 200, 255), c=(180, 120, 255), panel=(26, 26, 34), picture=None, seed=6):
    """An editing program: a preview (a picture, or a landscape), bins, and tracks of clips with a play head."""
    im = ui(w, h, bg[0], bg[1])
    view = picture or landscape(200, 120)
    vw = int(0.46 * im.size[0])
    view = view.resize((vw, int(vw * view.size[1] / view.size[0])))
    im.alpha_composite(view, (int(0.27 * im.size[0]), int(0.05 * im.size[1])))
    window(im, 0.02, 0.50, 0.25, 0.95, fill=panel)
    tiles(im, 0.03, 0.52, 0.24, 0.93, 3, 3, (a, b, c), seed=seed)
    window(im, 0.75, 0.50, 0.98, 0.95, fill=panel)
    wave(im, 0.77, 0.56, 0.96, 0.90, colour=b, n=22, seed=seed)
    rng = np.random.default_rng(seed)
    for t, col in enumerate((a, b, c, b)):
        y1 = 0.42 - t * 0.10
        rounded(im, 0.02, y1 - 0.08, 0.98, y1, 0.004, rgba(panel))
        x = 0.03 + rng.uniform(0, 0.08)
        while x < 0.90:
            seg = rng.uniform(0.06, 0.22)
            rounded(im, x, y1 - 0.07, min(x + seg, 0.97), y1 - 0.01, 0.006, rgba(col))
            x += seg + rng.uniform(0.01, 0.05)
    line(im, [(0.46, 0.03), (0.46, 0.45)], rgba((255, 255, 255)), 0.005)
    return screen_done(im)


def chat(w=300, h=448, bg=((36, 26, 70), (16, 12, 34)), colours=((255, 110, 210), (110, 200, 255), (255, 210, 90), (150, 255, 170)), text_=(210, 210, 230), n=12, seed=7,
         head=(60, 40, 120)):
    """A stream's chat, upright: a header, then messages (a name's coloured dot and stroke, then text)."""
    im = ui(w, h, bg[0], bg[1])
    rounded(im, 0.0, 0.92, 1.0, 1.0, 0.0, rgba(head))
    disc(im, 0.09, 0.96, 0.028, rgba((255, 70, 90)))
    line(im, [(0.17, 0.96), (0.55, 0.96)], rgba((240, 240, 250)), 0.022)
    rng = np.random.default_rng(seed)
    for i in range(n):
        y = 0.89 - (i + 0.5) * 0.86 / n
        c = colours[rng.integers(0, len(colours))]
        disc(im, 0.07, y, 0.022, rgba(c))
        name = rng.uniform(0.10, 0.22)
        line(im, [(0.14, y), (0.14 + name, y)], rgba(c), 0.020)
        line(im, [(0.18 + name, y), (0.18 + name + rng.uniform(0.15, 0.50), y)], rgba(text_), 0.018)
    return screen_done(im)
