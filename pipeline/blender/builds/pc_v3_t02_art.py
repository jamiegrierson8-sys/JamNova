# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Tier 2, the basic black office tower: its swatch atlas and its pictures.

    uv run pipeline/blender/builds/pc_v3_t02_art.py
"""
from PIL import ImageDraw

import camera_v10_artlib as C
import pc_v3_artlib as A

T = 2
INK = (176, 188, 214)                                    # what is printed pale on black plastic
GROOVE, CATCH = (5, 5, 8), (104, 112, 134)               # a moulded line: its shadow, and the light it catches


def drive(w=392, h=160):
    """The disc drive's face: the tray's door as a moulded line, its lamp's small window."""
    im = A.new(w, h)
    d = ImageDraw.Draw(im)
    W, H = im.size
    d.rounded_rectangle((W * 0.035, H * 0.12, W * 0.965, H * 0.56), radius=W * 0.010, outline=(*GROOVE, 255), width=max(2, round(W * 0.007)))
    A.line(im, [(0.045, 0.425), (0.955, 0.425)], (*CATCH, 150), 0.004)
    A.rounded(im, 0.07, 0.70, 0.93, 0.76, 0.004, (*GROOVE, 255))                          # the tray's slot
    A.line(im, [(0.07, 0.695), (0.93, 0.695)], (*CATCH, 130), 0.003)
    A.disc(im, 0.66, 0.24, 0.011, (*GROOVE, 255))
    return im


def eject(w=96, h=48):
    im = A.new(w, h)
    A.poly(im, [(0.34, 0.44), (0.66, 0.44), (0.50, 0.78)], (*INK, 255))
    A.line(im, [(0.34, 0.28), (0.66, 0.28)], (*INK, 255), 0.07)
    return im


def power(size=128):
    """The power sign: a ring open at the top, a bar through the gap."""
    im = A.new(size, size)
    d = ImageDraw.Draw(im)
    W = im.size[0]
    d.arc((W * 0.25, W * 0.27, W * 0.75, W * 0.77), -58, 238, fill=(*INK, 255), width=round(W * 0.07))
    A.line(im, [(0.5, 0.52), (0.5, 0.80)], (*INK, 255), 0.07)
    return im


def ports(w=320, h=96):
    """The sockets, in a strip of gloss black: a faint reflection across it."""
    im = A.new(w, h)
    A.paste(im, A.ports(288, 81, body=(4, 4, 7)), 0.5, 0.5, 0.90)
    return im


if __name__ == "__main__":
    A.atlas(T, {"X0": ((30, 190, 40), (170, 255, 120)),         # GLOW   the power lamp
                "X1": ((210, 120, 10), (255, 214, 96)),         # AMBER  the disc lamp
                "X2": ((24, 26, 33), (72, 77, 92)),             # CASE   painted steel: charcoal, cool
                "X3": ((33, 36, 45), (98, 104, 123)),           # FRAME  the moulded front: satin, a shade lighter
                "X4": ((15, 16, 21), (56, 60, 73))})            # PANEL  what sits in the front: darker, glossier
    A.save(T, "vent", A.holes(220, 284, 11, 14, hole=(4, 4, 7), lip=(92, 98, 118), fill=0.60))
    A.save(T, "drive", drive())
    A.save(T, "eject", eject())
    A.save(T, "power", power())
    A.save(T, "ports", ports())
    A.save(T, "mark", C.zigzag_mark(96, (132, 140, 162)))
    A.save(T, "rear", A.rear_panel(288, 696, plate=((17, 18, 23), (46, 49, 60)), metal=(126, 132, 150), dark=(4, 4, 7)))
