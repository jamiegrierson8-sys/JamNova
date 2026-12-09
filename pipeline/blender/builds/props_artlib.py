# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Drawing for the art scripts of the creator-house run (C77): everything the desks' art library
has (screens, keys, windows, marks; `desk_v3_artlib`, read only), with files named by family and
slug instead of by desk tier. Run an art script with `uv run`:

    import props_artlib as A
    A.begin("ovens", "oven-tier-01-v1")
    A.atlas({"X0": ((170, 36, 30), (250, 96, 70))})        # the swatch atlas: shared cells plus the asset's own
    A.save("dial", picture)                                 # a picture, drawn at SS times its size
"""
import os

import numpy as np
from PIL import Image

import desk_v3_artlib as _D
import desk_v3_palette as pal
from desk_v3_artlib import *      # noqa: F401,F403
from desk_v3_artlib import C, SS  # noqa: F401

ROOT = C.ROOT
_at = {}


def begin(family, slug):
    _at["family"], _at["slug"] = family, slug
    os.makedirs(os.path.join(ROOT, "assets", "textures", family, slug), exist_ok=True)


def save(name, image, reduce=True):
    """Write a picture for the asset (reduced from SS times its size unless `reduce` is False)."""
    path = os.path.join(ROOT, "assets", "textures", _at["family"], _at["slug"], f"{name}.png")
    if reduce:
        w, h = image.size
        image = image.resize((max(1, w // SS), max(1, h // SS)), Image.LANCZOS)
    image.save(path)
    print(path, image.size)
    return path


def atlas(cells=None, size=512):
    """The asset's swatch atlas: the shared cells of `desk_v3_palette`, and {name: (dark, light)} of its own."""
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
    path = os.path.join(ROOT, "assets", "textures", _at["family"], f"{_at['slug']}-atlas.png")
    Image.fromarray(np.clip(px, 0, 255).astype(np.uint8), "RGB").save(path)
    print(path)
    return path
