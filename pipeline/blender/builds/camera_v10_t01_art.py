# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Tier 1, the disposable camera: its swatch atlas and its pictures.

    uv run pipeline/blender/builds/camera_v10_t01_art.py
"""
import math

import numpy as np

import camera_v10_artlib as A

T = 1
MARK = (240, 238, 250)                                  # the printed marks: a cool white


def lens():
    """Purple glass: a dark pupil, violet depth, a crescent of sky and two glints."""
    return A.lens(512, deep=(12, 6, 34), body=(74, 40, 176), bloom=(168, 112, 255), rim=(20, 14, 46), flare=(120, 190, 255),
                  rings=(0.74, 0.50), pupil=0.25)


def flash(w=320, h=216):
    """The flash, lit: a hot heart, the reflector's facets either side of it, ribs down the lens."""
    im = A.new(w, h)
    x, y = A.grid(im)
    c = A.lerp((240, 150, 52), (255, 222, 140), A.smooth(0.0, 1.0, y))
    tri = np.abs(((y * 3.0) % 1.0) - 0.5) * 2.0                                    # the reflector's zigzag sides
    inner = 1 - A.smooth(0.30, 0.34, np.abs(x - 0.5) + 0.07 * tri)
    c = c + (np.array((255, 232, 150)) - c) * (0.75 * inner)[..., None]
    core = np.exp(-(((x - 0.5) / 0.26) ** 2 + ((y - 0.52) / 0.30) ** 2))
    c = c + (np.array((255, 248, 204)) - c) * (0.95 * core)[..., None]
    c *= (0.95 + 0.05 * np.cos(x * 11 * 2 * math.pi))[..., None]                   # ribs
    rim = A.smooth(0.0, 0.10, np.minimum(np.minimum(x, 1 - x) * (w / h), np.minimum(y, 1 - y)))
    c *= (0.74 + 0.26 * rim)[..., None]                                            # darker where the glass meets its frame
    streak = np.exp(-(((x - y * 0.35) - 0.16) / 0.05) ** 2)
    c = c + (255 - c) * (0.35 * streak)[..., None]
    return A.from_array(c)


def pane(w=192, h=112):
    """The viewfinder's little window: purple glass with a streak of sky across it."""
    im = A.new(w, h)
    x, y = A.grid(im)
    c = A.lerp((20, 12, 52), (92, 60, 190), A.smooth(0.0, 1.0, y * 0.7 + x * 0.3))
    streak = np.exp(-(((x - y * 0.5) - 0.22) / 0.10) ** 2)
    c = c + (np.array((214, 196, 255)) - c) * (0.70 * streak)[..., None]
    rim = A.smooth(0.0, 0.12, np.minimum(np.minimum(x, 1 - x) * (w / h), np.minimum(y, 1 - y)))
    c *= (0.55 + 0.45 * rim)[..., None]
    return A.from_array(c)


def count(size=256):
    """The mark on the front: how many pictures it holds, inside finder brackets."""
    im = A.new(size, size)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = 0.5 + sx * 0.38, 0.5 + sy * 0.34
            A.line(im, [(cx, cy - sy * 0.17), (cx, cy), (cx - sx * 0.17, cy)], (*MARK, 255), 0.065)
    A.text(im, (size * 0.5, size * 0.52), "27", 118, (*MARK, 255))
    return im


def film(w=384, h=256):
    """The mark on the back: a frame of film, its perforations down both sides."""
    im = A.new(w, h)
    ink = (*MARK, 255)
    A.rounded(im, 0.02, 0.03, 0.98, 0.97, 0.03, ink)
    A.rounded(im, 0.055, 0.085, 0.945, 0.915, 0.012, (0, 0, 0, 0))
    for x0 in (0.105, 0.795):                                                       # the perforations
        for k in range(4):
            y0 = 0.15 + k * 0.19
            A.rounded(im, x0, y0, x0 + 0.10, y0 + 0.125, 0.012, ink)
    A.rounded(im, 0.255, 0.15, 0.745, 0.85, 0.012, ink)                             # the frame itself, as an outline
    A.rounded(im, 0.290, 0.20, 0.710, 0.80, 0.008, (0, 0, 0, 0))
    return im


if __name__ == "__main__":
    A.atlas(T, {(0, 1): ((240, 140, 0), (255, 204, 28)),       # YELLOW the front: a warm yellow, orange at the foot
                (5, 1): ((10, 10, 15), (50, 47, 72)),          # INK    the shell: black that leans to violet
                (6, 1): ((206, 22, 58), (255, 66, 86)),        # RED    the sweep
                (5, 2): ((26, 14, 66), (116, 78, 220)),        # GLASS  purple glass
                (1, 2): ((244, 176, 84), (255, 244, 206))})    # FLASH  the lit window
    A.save(T, "lens", lens())
    A.save(T, "flash", flash())
    A.save(T, "pane", pane())
    A.save(T, "count", count())
    A.save(T, "film", film())
