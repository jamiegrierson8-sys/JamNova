# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Tier 1, the retro beige office PC: its swatch atlas and its pictures.

    uv run pipeline/blender/builds/pc_v3_t01_art.py
"""
import math

import numpy as np
from PIL import ImageDraw

import camera_v10_artlib as C
import pc_v3_artlib as A

T = 1
INK = (86, 62, 34)                                       # what is printed or moulded dark on beige


def vents(w=184, h=440, rows=13):
    """Two columns of slots pressed in the side: each dark, with a light lower lip."""
    im = A.new(w, h)
    col = A.slats(int(w * 0.44), h, rows, slot=(52, 38, 22), lip=(255, 244, 206), share=0.46)
    A.paste(im, col, 0.24, 0.5, 0.44)
    A.paste(im, col, 0.76, 0.5, 0.44)
    return im


def power(size=128):
    """The power sign: a ring open at the top, a bar through the gap."""
    im = A.new(size, size)
    d = ImageDraw.Draw(im)
    W = im.size[0]
    d.arc((W * 0.24, W * 0.26, W * 0.76, W * 0.78), -60, 240, fill=(*INK, 255), width=round(W * 0.075))
    A.line(im, [(0.5, 0.52), (0.5, 0.80)], (*INK, 255), 0.075)
    return im


def drive(w=368, h=168):
    """The disc drive's face: the tray's outline as a fine dark line, a small dark window for its lamp."""
    im = A.new(w, h)
    d = ImageDraw.Draw(im)
    W, H = im.size
    d.rounded_rectangle((W * 0.035, H * 0.10, W * 0.965, H * 0.56), radius=W * 0.012, outline=(120, 108, 88, 255), width=max(2, round(W * 0.006)))
    A.line(im, [(0.05, 0.47), (0.95, 0.47)], (255, 252, 236, 150), 0.004)
    A.rounded(im, 0.64, 0.16, 0.69, 0.24, 0.004, (70, 54, 34, 255))
    return im


def badge(w=96, h=60):
    """A small sticker, as these machines carried: teal, our pulse mark in cream."""
    im = A.new(w, h)
    A.rounded(im, 0.0, 0.0, 1.0, 1.0, 0.10, (30, 120, 128, 255))
    A.rounded(im, 0.04, 0.06, 0.96, 0.94, 0.08, (40, 150, 150, 255))
    A.paste(im, C.zigzag_mark(96, (250, 240, 210)), 0.5, 0.5, 0.52)
    return im


if __name__ == "__main__":
    A.atlas(T, {"X0": ((40, 190, 30), (190, 255, 110)),         # GLOW   the power lamp
                "X1": ((142, 120, 84), (222, 202, 158)),        # CASE   painted steel, yellowed
                "X2": ((158, 134, 92), (236, 218, 172)),        # BEZEL  the moulded front, a shade lighter and warmer
                "X3": ((168, 156, 132), (240, 232, 208)),       # DRIVE  the disc drive: greyer, it yellowed less
                "X4": ((48, 42, 38), (112, 100, 90))})          # FLOPPY the diskette drive
    A.save(T, "vents", vents())
    A.save(T, "power", power())
    A.save(T, "drive", drive())
    A.save(T, "badge", badge())
    A.save(T, "rear", A.rear_panel(288, 624, plate=((132, 120, 100), (196, 186, 164)), metal=(214, 208, 194), dark=(30, 24, 18)))
