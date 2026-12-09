# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The RGB racing chair (C74): its swatch atlas and its pictures.

    cd pipeline/blender/builds && uv run -q chair_v3_art.py

Writes to assets/textures/gaming-chair-v3/: the atlas, and in art/ the pictures the paint lays on
(our own mark in place of the reference's maker's name, the stitched chevrons of the back).
"""
import os

import numpy as np
from PIL import Image

import desk_v3_artlib as A
import desk_v3_palette as pal

OUT = os.path.join(A.C.ROOT, "assets", "textures", "gaming-chair-v3")
SLUG = "gaming-chair-v3"

CELLS = {                                         # (dark, light), as they should look
    "X0": ((7, 7, 10), (46, 46, 56)),             # LEATHER  black PU leather
    "X1": ((22, 23, 27), (70, 72, 80)),           # FABRIC   the charcoal centre panels
    "X2": ((96, 170, 12), (190, 252, 74)),        # LIME     stitching
    "X3": ((210, 210, 220), (255, 255, 255)),     # LED      the light strips (painted over)
    "X4": ((12, 12, 16), (62, 64, 72)),           # PLASTIC  the moulded black parts
    "X5": ((12, 12, 15), (52, 52, 58)),           # PAD      the arm pads' soft skin
    "X6": ((30, 32, 40), (98, 102, 116)),         # SLATE    the inner arm posts, the lever tips
}


def atlas(size=512):
    """The chair's swatch atlas: the desks' shared cells, and the chair's own."""
    colours = {**pal.COMMON, **CELLS}
    cw, ch = size // pal.GRID[0], size // pal.GRID[1]
    px = np.zeros((size, size, 3))
    t = 1.0 - (np.arange(ch) + 0.5) / ch
    for name, (col, row) in pal.CELL.items():
        dark, light = (np.array(c, dtype=float) for c in colours.get(name, pal.SPARE))
        y0 = (pal.GRID[1] - 1 - row) * ch
        px[y0:y0 + ch, col * cw:(col + 1) * cw] = (dark + (light - dark) * t[:, None])[:, None, :]
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, f"{SLUG}-atlas.png")
    Image.fromarray(np.clip(px, 0, 255).astype(np.uint8), "RGB").save(path)
    print(path)


def save(name, image):
    w, h = image.size
    os.makedirs(os.path.join(OUT, "art"), exist_ok=True)
    path = os.path.join(OUT, "art", f"{name}.png")
    image.resize((w // A.SS, h // A.SS), Image.LANCZOS).save(path)
    print(path, (w // A.SS, h // A.SS))


def mark(size=256, colour=(196, 200, 210)):
    """Our mark embroidered: the pulse stroke, with a darker thread line under it so it sits in the
    leather rather than on it."""
    im = A.new(size, size)
    A.line(im, [(0.12, 0.27), (0.40, 0.59), (0.56, 0.39), (0.88, 0.73)], (0, 0, 0, 150), 0.13)
    A.line(im, [(0.12, 0.30), (0.40, 0.62), (0.56, 0.42), (0.88, 0.76)], (*colour, 255), 0.10)
    A.line(im, [(0.14, 0.315), (0.40, 0.61), (0.56, 0.43), (0.86, 0.755)], (*A.shade(colour, 1.18), 255), 0.025)
    return im


def chevrons(w=248, h=520, colour=(150, 232, 40)):
    """Three stitched chevrons for the back's centre panel, as the reference has them: a flat top with
    its ends turned down, the lowest the widest. 0..1 across the panel, y up."""
    im = A.new(w, h)
    for y, half in ((0.70, 0.40), (0.55, 0.43), (0.40, 0.46)):
        pts = [(0.5 - half, y - 0.050), (0.5 - half * 0.55, y), (0.5 + half * 0.55, y), (0.5 + half, y - 0.050)]
        A.line(im, [(x, yy - 0.006) for x, yy in pts], (0, 0, 0, 140), 0.024)          # the thread's shadow
        A.line(im, pts, (*colour, 255), 0.016)
    return im


def emboss(size=256):
    """The mark pressed into the back's leather: dark where it is sunk, a light lip below."""
    im = A.new(size, size)
    pts = [(0.10, 0.30), (0.40, 0.64), (0.56, 0.42), (0.90, 0.78)]
    A.line(im, [(x, y - 0.018) for x, y in pts], (90, 92, 104, 120), 0.12)
    A.line(im, pts, (0, 0, 0, 210), 0.11)
    return im


if __name__ == "__main__":
    atlas()
    save("mark", mark())
    save("chevrons", chevrons())
    save("emboss", emboss())
