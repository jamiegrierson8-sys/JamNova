# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Tier 5, the panoramic RGB PC: its swatch atlas and its pictures.

    uv run pipeline/blender/builds/pc_v3_t05_art.py
"""
import numpy as np

import camera_v10_artlib as C
import pc_v3_artlib as A

T = 5
PINK, VIOLET, BLUE, CYAN = (255, 64, 232), (150, 96, 255), (70, 150, 255), (96, 214, 255)


def gpu(w=588, h=202):
    """The card's face between its fans: dark shroud, lighter angled plates, two fine lines of light."""
    im = A.new(w, h)
    x, y = A.grid(im)
    im = A.from_array(A.lerp((20, 21, 28), (44, 46, 58), A.smooth(0.0, 1.0, y)))
    for x0 in (0.0, 0.335, 0.655):                                   # angled plates between the fans
        A.poly(im, [(x0 + 0.005, 0.0), (x0 + 0.055, 0.0), (x0 + 0.020, 0.36), (x0 + 0.055, 0.64), (x0 + 0.020, 1.0), (x0 + 0.005, 1.0)], (70, 74, 90, 255))
    A.poly(im, [(0.955, 0.0), (1.0, 0.0), (1.0, 1.0), (0.955, 1.0), (0.985, 0.5)], (70, 74, 90, 255))
    glow = A.new(w, h)
    A.line(glow, [(0.03, 0.045), (0.97, 0.045)], (*PINK, 255), 0.007)
    A.line(glow, [(0.03, 0.955), (0.97, 0.955)], (*VIOLET, 255), 0.007)
    A.over(im, A.blur(glow, 3))
    return A.over(im, glow)


def cap():
    """The pump's cap: black glass, our pulse mark lit on it."""
    im = A.new(160, 160, (8, 8, 14))
    mark = C.zigzag_mark(160, (236, 200, 255))
    A.over(im, A.blur(C.zigzag_mark(160, VIOLET), 5))
    A.paste(im, mark, 0.5, 0.5, 0.78)
    return C.screen_gloss(im, 0.14)


if __name__ == "__main__":
    A.atlas(T, {"X0": ((214, 28, 200), (255, 122, 246)),        # GLOW   the pink light
                "X1": ((30, 128, 255), (124, 222, 255)),        # GLOW2  the blue light
                "X2": ((112, 28, 144), (226, 112, 255))})       # SLEEVE violet cable sleeving
    fan_a = A.fan(256, ring=(PINK, VIOLET), blade=((34, 20, 60), (236, 176, 255)))
    fan_b = A.fan(256, ring=(CYAN, VIOLET), blade=((18, 28, 66), (176, 220, 255)), turn=20)
    A.save(T, "fan-a", fan_a)
    A.save(T, "fan-b", fan_b)
    A.save(T, "fan-gpu", A.fan(192, lit=False, blade=((20, 20, 27), (74, 76, 92)), blades=11, cap=(170, 150, 220)))
    A.save(T, "board", A.pcb(448, 448, accent=PINK, seed=5, slots=[(0.06, 0.06, 0.70, 0.10), (0.06, 0.16, 0.70, 0.20)], sockets=[(0.44, 0.575, 0.26)],
                             clear=[(0.68, 0.26, 0.88, 0.90), (0.0, 0.42, 0.14, 1.0), (0.16, 0.82, 0.70, 1.0)]))
    A.save(T, "ram", A.sweep(64, 256, [CYAN, BLUE, VIOLET, PINK], upright=True))
    A.save(T, "cap", cap())
    A.save(T, "gpu", gpu())
    A.save(T, "vent-base", A.hexmesh(384, 96, cell=0.045, lights=[(0.25, 0.5, 0.16, PINK, 0.9), (0.75, 0.5, 0.16, VIOLET, 0.9)]))
    A.save(T, "vent-roof", A.behind_mesh(420, 384, [(fan_a, 0.22, 0.43, 0.42), (fan_a, 0.66, 0.43, 0.42)], cell=0.05))
    A.save(T, "vent-front", A.behind_mesh(184, 332, [(fan_b, 0.5, 0.42, 1.0)], cell=0.11))
    A.save(T, "rear", A.rear_panel(384, 416, glow=PINK))
    A.save(T, "side", A.side_panel(580, 400, vent=(0.10, 0.18, 0.46, 0.82, A.hexmesh(208, 256, cell=0.08, lights=[(0.5, 0.5, 0.30, VIOLET, 0.55)]))))
