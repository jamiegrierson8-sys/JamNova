# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Tier 6, the industrial armoured PC: its swatch atlas and its pictures.

    uv run pipeline/blender/builds/pc_v3_t06_art.py
"""
import numpy as np

import pc_v3_artlib as A

T = 6
AMBER, HOT, EMBER, INK = (255, 150, 20), (255, 214, 110), (150, 52, 0), (20, 20, 24)
ORANGE = (244, 122, 12)


def gpu(w=400, h=96):
    """The card's edge: dark plate, a row of fins, a fine line of light along its foot."""
    im = A.new(w, h)
    x, y = A.grid(im)
    c = A.lerp((22, 23, 28), (56, 58, 66), A.smooth(0.0, 1.0, y))
    fins = (np.sin(x * 2 * np.pi * 30) > 0.2) & (x > 0.08) & (x < 0.58) & (y > 0.38) & (y < 0.84)
    c = c * np.where(fins, 0.45, 1.0)[..., None]
    im = A.from_array(c)
    glow = A.new(w, h)
    A.line(glow, [(0.06, 0.17), (0.94, 0.17)], (*AMBER, 255), 0.012)
    A.over(im, A.blur(glow, 3))
    return A.over(im, glow)


def chip(w=96, h=128):
    """A small lit panel on the board: rows of amber cells."""
    im = A.new(w, h, (26, 12, 2))
    for i in range(3):
        for j in range(5):
            x0, y0 = 0.14 + 0.26 * i, 0.10 + 0.17 * j
            A.rounded(im, x0, y0, x0 + 0.20, y0 + 0.11, 0.02, (*(HOT if (i + j) % 3 else AMBER), 255))
    return im


def stencil(w=192, h=112):
    """The machine's number, painted on in orange. Clear ground."""
    im = A.new(w, h)
    A.text(im, (w * 0.5, h * 0.5), "06", 92, (*ORANGE, 255))
    return im


def slots(w=288, h=176, n=7):
    """Upright slots lit from within, brightest at the foot."""
    im = A.new(w, h, (18, 19, 23))
    return A.over(im, A.slats(w, h, n, slot=(64, 22, 0), lip=(84, 88, 100), share=0.40, upright=True, ambient=(AMBER, 0.40),
                              lights=[(0.5, 0.10, 0.55, HOT, 0.85)]))


if __name__ == "__main__":
    A.atlas(T, {"X0": ((255, 118, 0), (255, 198, 56)),          # GLOW   amber light
                "X1": ((20, 22, 28), (72, 76, 90)),             # HULL   the dark steel of the box itself
                "X2": ((46, 50, 62), (142, 150, 170)),          # PLATE  bolted armour: a lighter, cool gunmetal
                "X3": ((196, 78, 0), (255, 148, 26)),           # ORANGE painted accents
                "X4": ((176, 86, 0), (255, 172, 44))})          # SLEEVE amber cable sleeving
    fan = A.fan(256, ring=(AMBER, HOT), blade=((52, 22, 2), (255, 190, 90)), cap=(96, 80, 60), blades=7, sweep=0.8)
    A.save(T, "fan", fan)
    A.save(T, "board", A.pcb(480, 448, base=((12, 10, 8), (32, 26, 20)), trace=(84, 54, 22), pad=(150, 130, 100), accent=AMBER, seed=6,
                             slots=[(0.30, 0.10, 0.74, 0.15)], sockets=[(0.60, 0.70, 0.16)], clear=[(0.0, 0.42, 0.50, 1.0), (0.62, 0.42, 0.86, 0.86)]))
    A.save(T, "gpu", gpu())
    A.save(T, "chip", chip())
    A.save(T, "stencil", stencil())
    A.save(T, "stripes", A.stripes(56, 264, period=1.7, colours=(ORANGE, INK)))
    A.save(T, "slots", slots())
    A.save(T, "vent-front", A.hexmesh(288, 176, cell=0.105, web=(46, 48, 56), wall=0.22, ambient=(EMBER, 0.45),
                                      lights=[(0.5, 0.12, 0.34, HOT, 1.0), (0.5, 0.45, 0.46, AMBER, 0.75)]))
    A.save(T, "vent-base", A.hexmesh(208, 120, cell=0.12, web=(44, 46, 54), ambient=(EMBER, 0.35), lights=[(0.5, 0.4, 0.40, AMBER, 0.85)]))
    A.save(T, "vent-top", A.behind_mesh(384, 224, [(fan, 0.30, 0.5, 0.50), (fan, 0.72, 0.5, 0.50)], cell=0.07, web=(44, 46, 54)))
    A.save(T, "rear", A.rear_panel(288, 360, plate=((20, 21, 26), (52, 54, 64)), glow=AMBER))
    A.save(T, "vent-hatch", A.hexmesh(256, 198, cell=0.085, web=(50, 52, 62), ambient=(EMBER, 0.40), lights=[(0.5, 0.35, 0.42, AMBER, 0.80)]))
