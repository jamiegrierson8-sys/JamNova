# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Tier 9, the radioactive reactor PC: its swatch atlas and its pictures.

    uv run pipeline/blender/builds/pc_v3_t09_art.py
"""
import numpy as np
from PIL import Image

import pc_v3_artlib as A

T = 9
TOXIC, HOT, DEEP, INK = (140, 240, 20), (226, 255, 110), (10, 30, 6), (26, 58, 10)
YELLOW, BLACK = (255, 186, 14), (28, 26, 30)


def sign(size=256, ground=(232, 255, 120)):
    """The radiation sign on a soft lit disc: for the tank and the pump's cap."""
    im = A.new(size, size)
    x, y = A.grid(im)
    r = np.hypot(x * 2 - 1, y * 2 - 1)
    im = A.from_array(np.full((*r.shape, 3), 1.0) * np.array(ground), (1 - A.smooth(0.74, 1.0, r)) * 215)
    return A.paste(im, A.trefoil(256, INK), 0.5, 0.5, 0.78)


def cap(size=160):
    """The pump's cap: a lit yellow-green plate carrying the sign, darker towards its rim."""
    im = A.new(size, size)
    x, y = A.grid(im)
    r = np.hypot(x * 2 - 1, y * 2 - 1)
    im = A.from_array(A.lerp((238, 255, 130), (150, 220, 20), A.smooth(0.2, 1.0, r)))
    return A.paste(im, A.trefoil(256, INK), 0.5, 0.5, 0.70)


def label(w=368, h=144):
    """The warning plate: the sign, the word, a band of stripes along the foot."""
    im = A.new(w, h, YELLOW)
    x, y = A.grid(im)
    a = A.arr(im)
    a[..., :3] *= (0.86 + 0.18 * A.smooth(0.0, 1.0, y))[..., None]
    im = A.img(a)
    A.paste(im, A.stripes(w, int(h * 0.30), period=0.16, colours=(YELLOW, BLACK)), 0.5, 0.15, 1.0)
    A.paste(im, A.trefoil(128, BLACK), 0.105, 0.63, 0.15)
    A.text(im, (w * 0.585, h * 0.375), "RADIATION", 46, (*BLACK, 255))
    return im


def gpu(w=456, h=72):
    """The card's edge: dark plate, a row of fins, a small lit window."""
    im = A.new(w, h)
    x, y = A.grid(im)
    c = A.lerp((22, 26, 24), (52, 58, 54), A.smooth(0.0, 1.0, y))
    fins = (np.sin(x * 2 * np.pi * 38) > 0.2) & (x > 0.62) & (x < 0.95) & (y > 0.22) & (y < 0.78)
    c = c * np.where(fins, 0.45, 1.0)[..., None]
    return A.from_array(c)


def slots(w=160, h=256, n=7):
    """Upright slots lit from within, for the front."""
    im = A.new(w, h, (16, 18, 16))
    return A.over(im, A.slats(w, h, n, slot=(20, 60, 8), lip=(60, 66, 60), share=0.42, upright=True, ambient=(TOXIC, 0.55),
                              lights=[(0.5, 0.25, 0.45, HOT, 0.8)]))


if __name__ == "__main__":
    A.atlas(T, {"X0": ((92, 226, 0), (192, 255, 52)),           # GLOW   the lit fluid
                "X1": ((224, 140, 0), (255, 212, 34)),          # YELLOW hazard yellow, deeper at the foot
                "X2": ((34, 34, 38), (112, 112, 118)),          # IRON   armour plate: a cool, worn gunmetal
                "X3": ((10, 34, 10), (34, 82, 20)),             # DEEP   dark green glass
                "X4": ((70, 60, 54), (170, 150, 132))})         # PIPE   bare pipe: a warmer steel
    A.save(T, "fan", A.fan(256, ring=(TOXIC, (190, 255, 60)), blade=((14, 44, 6), (170, 250, 60)), cap=(60, 80, 50), blades=7, sweep=0.8))
    A.save(T, "board", A.pcb(512, 340, base=((6, 14, 8), (16, 34, 16)), trace=(30, 78, 26), pad=(110, 150, 96), accent=TOXIC, seed=9,
                             slots=[(0.30, 0.06, 0.74, 0.11)], sockets=[(0.545, 0.62, 0.20)], clear=[(0.0, 0.30, 0.36, 1.0), (0.70, 0.30, 0.86, 0.95)]))
    A.save(T, "cap", cap())
    A.save(T, "sign", sign())
    A.save(T, "fluid", A.fluid(256, 448, seed=4))
    A.save(T, "stripes", A.stripes(576, 56, period=0.11, colours=(YELLOW, BLACK)))
    A.save(T, "label", label())
    A.save(T, "gauge", A.gauge(192))
    A.save(T, "gpu", gpu())
    A.save(T, "slots", slots())
    A.save(T, "vent-top", A.hexmesh(256, 288, cell=0.10, web=(40, 42, 44), lights=[(0.5, 0.5, 0.42, TOXIC, 0.95)], ambient=(TOXIC, 0.25)))
    A.save(T, "rear", A.rear_panel(384, 384, plate=((24, 25, 28), (58, 58, 62)), glow=TOXIC))
    A.save(T, "side", A.side_panel(608, 320, plate=((30, 30, 34), (70, 70, 76)), vent=(0.62, 0.22, 0.90, 0.78, A.hexmesh(170, 180, cell=0.10, web=(44, 46, 48), ambient=(TOXIC, 0.35)))))
