"""Pictures for the cameras' tenth version, drawn with Pillow outside Blender (C62): lens glass,
display contents, marks, lettering, stripes. Each camera has a small script of its own
(`camera_v10_tNN_art.py`, run with `uv run`) that calls these and writes PNGs to
`assets/textures/camera-tiers-v10/tNN/`, plus that camera's swatch atlas. In Blender the pictures
are laid on the model by projection (`jamnova_paint.Painter.decal`).

Everything is drawn at twice the size and reduced, so edges are smooth. Colours are (r, g, b) 0-255.
Marks and lettering are our own: no real maker's name or logo is drawn.
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
BASE_ATLAS = os.path.join(ROOT, "assets", "textures", "camera-tiers-v3", "camera-tiers-v3-atlas.png")
OUT = os.path.join(ROOT, "assets", "textures", "camera-tiers-v10")
SS = 2                                             # drawn at this multiple, then reduced
FONTS = ("/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
         "/System/Library/Fonts/Helvetica.ttc")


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


def atlas(tier, cells):
    """The camera's swatch atlas: the approved third atlas with {(col, row): (dark, light)} repainted."""
    src = Image.open(BASE_ATLAS).convert("RGB")
    px = src.load()
    w, h = src.size[0] // 8, src.size[1] // 4
    tx, ty = 6 * w, src.size[1] - 2 * h                         # the red cell: the family's highlight band
    lum = [0.2126 * px[tx + w // 2, ty + j][0] + 0.7152 * px[tx + w // 2, ty + j][1] + 0.0722 * px[tx + w // 2, ty + j][2] for j in range(h)]
    lo, hi = min(lum), max(lum)
    share = [(v - lo) / (hi - lo) for v in lum]
    for (col, row), (dark, light) in cells.items():
        cx, cy = col * w, src.size[1] - (row + 1) * h
        for j in range(h):
            colour = tuple(round(dark[k] + (light[k] - dark[k]) * share[j]) for k in range(3))
            for i in range(w):
                px[cx + i, cy + j] = colour
    path = os.path.join(OUT, f"camera-tier-{tier:02d}-v10-atlas.png")
    src.save(path)
    print(path)
    return path


# --------------------------------------------------------------------------- drawing
def new(w, h, colour=(0, 0, 0, 0)):
    return Image.new("RGBA", (w * SS, h * SS), colour if len(colour) == 4 else (*colour, 255))


def grid(image):
    """x and y of every pixel, 0..1 across the picture, y up."""
    w, h = image.size
    x, y = np.meshgrid((np.arange(w) + 0.5) / w, 1.0 - (np.arange(h) + 0.5) / h)
    return x, y


def from_array(rgb, alpha=None):
    a = np.clip(rgb, 0, 255).astype(np.uint8)
    if alpha is None:
        alpha = np.full(a.shape[:2], 255.0)
    return Image.fromarray(np.dstack([a, np.clip(alpha, 0, 255).astype(np.uint8)]), "RGBA")


def smooth(lo, hi, x):
    t = np.clip((x - lo) / (hi - lo), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return np.asarray(a, dtype=float) + (np.asarray(b, dtype=float) - np.asarray(a, dtype=float)) * t[..., None]


def over(base, top):
    base.alpha_composite(top)
    return base


def blur(image, r):
    return image.filter(ImageFilter.GaussianBlur(r * SS))


def font(size):
    for path in FONTS:
        if os.path.exists(path):
            return ImageFont.truetype(path, size * SS)
    return ImageFont.load_default()


def text(image, xy, string, size, colour, anchor="mm"):
    """Lettering centred at xy (in final pixels, y down)."""
    ImageDraw.Draw(image).text((xy[0] * SS, xy[1] * SS), string, font=font(size), fill=colour, anchor=anchor)
    return image


def poly(image, points, colour):
    """A filled polygon; points 0..1 across the picture, y up."""
    w, h = image.size
    ImageDraw.Draw(image).polygon([(x * w, (1 - y) * h) for x, y in points], fill=colour)
    return image


def line(image, points, colour, width):
    """A round-ended stroke through points (0..1, y up); width as a share of the picture's width."""
    w, h = image.size
    pts = [(x * w, (1 - y) * h) for x, y in points]
    d = ImageDraw.Draw(image)
    d.line(pts, fill=colour, width=max(1, round(width * w)), joint="curve")
    r = width * w / 2
    for x, y in (pts[0], pts[-1]):
        d.ellipse((x - r, y - r, x + r, y + r), fill=colour)
    return image


def disc(image, cx, cy, r, colour):
    w, h = image.size
    ImageDraw.Draw(image).ellipse(((cx - r) * w, (1 - cy) * h - r * w, (cx + r) * w, (1 - cy) * h + r * w), fill=colour)
    return image


def rounded(image, x0, y0, x1, y1, r, colour):
    w, h = image.size
    ImageDraw.Draw(image).rounded_rectangle((x0 * w, (1 - y1) * h, x1 * w, (1 - y0) * h), radius=r * w, fill=colour)
    return image


# --------------------------------------------------------------------------- lens glass
def lens(size=512, deep=(8, 6, 26), body=(58, 34, 150), bloom=(150, 96, 255), rim=(16, 14, 40), flare=(120, 220, 255),
         glint=(255, 255, 255), rings=(0.74, 0.50), pupil=0.26, light=(-0.45, 0.50)):
    """Painted lens glass seen square on, filling the picture: a dark pupil, coloured depth round
    it, coating rings, a soft bloom on the lit side, a crescent of reflected sky, two glints and a
    faint counter-flare opposite. Opaque. `light` is where the light comes from (x, y)."""
    im = new(size, size)
    x, y = grid(im)
    x, y = x * 2 - 1, y * 2 - 1
    r = np.hypot(x, y)
    lx, ly = np.array(light) / np.hypot(*light)
    side = x * lx + y * ly                                       # +1 towards the light
    c = lerp(deep, body, smooth(pupil * 0.6, 0.78, r))           # depth: dark middle, colour outwards
    c = lerp(c, rim, smooth(0.80, 1.0, r))                       # and dark again at the edge
    c += np.array(bloom)[None, None, :] * (0.55 * smooth(-0.2, 0.9, side) * smooth(0.25, 0.6, r) * (1 - smooth(0.62, 0.95, r)))[..., None]
    for rr in rings:                                             # coating rings: a thin light line, lit side brighter
        c += np.array(bloom)[None, None, :] * (np.exp(-((r - rr) / 0.018) ** 2) * (0.25 + 0.45 * smooth(-0.6, 0.8, side)))[..., None]
    c = lerp(c, deep, 1 - smooth(pupil * 0.75, pupil, r))        # the pupil
    c = lerp(c, np.array(deep) * 0.4, 1 - smooth(pupil * 0.30, pupil * 0.62, r))
    cres = np.exp(-((r - 0.60) / 0.11) ** 2) * smooth(0.55, 0.95, side)       # the crescent of sky on the lit side
    c = c + (np.array(glint) - c) * (0.80 * cres)[..., None]
    back = np.exp(-((r - 0.66) / 0.05) ** 2) * smooth(0.60, 0.98, -side)      # the counter-flare
    c = c + (np.array(flare) - c) * (0.45 * back)[..., None]
    for gx, gy, gr, ga in ((lx * 0.40, ly * 0.40, 0.085, 1.0), (lx * 0.16 - ly * 0.10, ly * 0.16 + lx * 0.10, 0.04, 0.85)):
        g = 1 - smooth(gr * 0.7, gr, np.hypot(x - gx, y - gy))
        c = c + (np.array(glint) - c) * (ga * g)[..., None]
    return from_array(c)


def glass_panel(w, h, top=(250, 244, 214), bottom=(232, 168, 80), ribs=0, shine=0.5):
    """A lit window (a flash, a lamp): warm, brighter at the top, with a soft streak; `ribs`
    lines across it for a reflector."""
    im = new(w, h)
    x, y = grid(im)
    c = lerp(bottom, top, smooth(0.0, 1.0, y))
    if ribs:
        c *= (0.90 + 0.10 * np.cos(x * ribs * 2 * math.pi))[..., None]
    streak = np.exp(-(((x - y * 0.35) - 0.30) / 0.10) ** 2)
    c = c + (255 - c) * (shine * streak)[..., None]
    return from_array(c)


# --------------------------------------------------------------------------- displays and marks
def landscape(w=384, h=256, sky=((92, 170, 255), (188, 228, 255)), sun=(255, 214, 90), far=(78, 120, 196), near=(46, 78, 150),
              ground=(70, 170, 110), snow=(255, 255, 255)):
    """What a camera's display shows: sky, sun, two ranges of mountains, a foreground. Flat and
    bold, like the concept sheet's display."""
    im = new(w, h)
    x, y = grid(im)
    im = from_array(lerp(sky[1], sky[0], smooth(0.2, 1.0, y)))
    glow = new(w, h)
    disc(glow, 0.72, 0.74, 0.16, (*sun, 110))
    over(im, blur(glow, w * 0.03))
    disc(im, 0.72, 0.74, 0.085, (*sun, 255))
    poly(im, [(0.30, 0.0), (0.62, 0.62), (0.80, 0.34), (1.0, 0.56), (1.0, 0.0)], (*far, 255))
    poly(im, [(0.0, 0.0), (0.0, 0.30), (0.30, 0.78), (0.52, 0.36), (0.66, 0.0)], (*near, 255))
    poly(im, [(0.30, 0.78), (0.215, 0.64), (0.27, 0.66), (0.31, 0.60), (0.35, 0.67), (0.40, 0.63)], (*snow, 255))
    poly(im, [(0.62, 0.62), (0.565, 0.52), (0.61, 0.54), (0.645, 0.50), (0.69, 0.51)], (*snow, 235))
    poly(im, [(0.0, 0.0), (0.0, 0.14), (0.35, 0.20), (0.7, 0.10), (1.0, 0.17), (1.0, 0.0)], (*ground, 255))
    return im


def screen_gloss(im, amount=0.16):
    """A soft diagonal reflection across a display."""
    x, y = grid(im)
    streak = np.exp(-(((x + y * 0.6) - 0.62) / 0.16) ** 2) * amount + np.exp(-(((x + y * 0.6) - 0.95) / 0.05) ** 2) * amount * 0.7
    a = np.asarray(im).astype(float)
    a[..., :3] += (255 - a[..., :3]) * streak[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def mountain_mark(size=256, colour=(255, 255, 255)):
    """Our mark: a range of three peaks, the middle one tallest, drawn as one bold jagged band
    (the concept sheet's mark, C62). Transparent ground."""
    im = new(size, size)
    return poly(im, [(0.04, 0.26), (0.30, 0.60), (0.39, 0.50), (0.53, 0.82), (0.66, 0.58), (0.74, 0.66), (0.96, 0.30),
                     (0.78, 0.40), (0.72, 0.46), (0.64, 0.36), (0.54, 0.56), (0.42, 0.28), (0.31, 0.40)], (*colour, 255))


def zigzag_mark(size=256, colour=(255, 255, 255)):
    """Our second mark: one stroke, down-up-down-up, like a pulse."""
    im = new(size, size)
    return line(im, [(0.12, 0.30), (0.40, 0.62), (0.56, 0.42), (0.88, 0.76)], (*colour, 255), 0.10)


def bands(w, h, colours, angle=45.0, period=0.5, soft=0.0):
    """Diagonal bands of the given colours, repeating every `period` of the picture's width."""
    im = new(w, h)
    x, y = grid(im)
    a = math.radians(angle)
    t = (x * math.sin(a) - y * (h / w) * math.cos(a)) / period            # bands rise to the right at `angle`
    k = np.floor(t * len(colours)).astype(int) % len(colours)
    return from_array(np.array(colours, dtype=float)[k])


def trefoil(size=256, colour=(20, 30, 10)):
    """The radiation sign: a disc and three blades. Transparent ground."""
    im = new(size, size)
    w = im.size[0]
    d = ImageDraw.Draw(im)
    c, r = w / 2, w * 0.46
    for mid in (90, 210, 330):                                   # Pillow's angles run clockwise from 3 o'clock, y down
        d.pieslice((c - r, c - r, c + r, c + r), mid - 30, mid + 30, fill=(*colour, 255))
    d.ellipse((c - r * 0.30, c - r * 0.30, c + r * 0.30, c + r * 0.30), fill=(0, 0, 0, 0))
    d.ellipse((c - r * 0.20, c - r * 0.20, c + r * 0.20, c + r * 0.20), fill=(*colour, 255))
    return im
