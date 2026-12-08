# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Tier 10, the quantum PC: its swatch atlas and its pictures.

    uv run pipeline/blender/builds/pc_v3_t10_art.py
"""
import numpy as np

import camera_v10_artlib as C
import pc_v3_artlib as A

T = 10
VIOLET, DEEP, LILAC, HOT = (150, 70, 255), (84, 30, 200), (206, 170, 255), (240, 226, 255)
STEEL, STEEL_DK, GOLD = (200, 194, 206), (88, 84, 98), (255, 206, 92)
INK = (9, 7, 16)


def crown_glass(size=160, colour=HOT, halo=VIOLET, mark=0.66):
    """Black glass with our crown lit in it: the pump's cap, the boss on the front."""
    im = A.new(size, size, INK)
    x, y = A.grid(im)
    r = np.hypot(x * 2 - 1, y * 2 - 1)
    a = A.arr(im)
    a[..., :3] = A.screen(a[..., :3], halo, 0.42 * (1 - A.smooth(0.0, 0.95, r)))
    im = A.img(a)
    glow = A.new(size, size)
    A.paste(glow, A.crown(256, halo), 0.5, 0.5, mark)
    A.over(im, A.blur(glow, 6))
    A.paste(im, A.crown(256, colour), 0.5, 0.5, mark)
    return C.screen_gloss(im, 0.12)


def gpu(w=560, h=150):
    """The card's face: a steel water block with faceted ends, a dark window, the crown in gold, two fine lines of light."""
    im = A.new(w, h)
    x, y = A.grid(im)
    im = A.from_array(A.lerp((18, 16, 28), (40, 36, 56), A.smooth(0.0, 1.0, y)))
    plate = A.new(w, h)
    A.poly(plate, [(0.02, 0.14), (0.30, 0.14), (0.36, 0.30), (0.64, 0.30), (0.70, 0.14), (0.985, 0.14), (0.985, 0.70), (0.955, 0.86), (0.045, 0.86), (0.02, 0.70)], (255, 255, 255, 255))
    px, py = A.grid(plate)
    a = A.arr(plate)
    streak = 0.94 + 0.06 * np.sin(py * 260.0 + np.sin(px * 9.0) * 2.0)
    a[..., :3] = A.lerp(STEEL_DK, STEEL, A.smooth(0.05, 0.95, py))[..., :3] * streak[..., None]
    A.over(im, A.img(a))
    A.poly(im, [(0.385, 0.38), (0.615, 0.38), (0.64, 0.56), (0.615, 0.78), (0.385, 0.78), (0.36, 0.56)], (*INK, 255))      # the dark window in the block
    for x0 in (0.075, 0.105, 0.135, 0.165, 0.835, 0.865, 0.895, 0.925):                                                 # cooling slots at both ends
        A.poly(im, [(x0, 0.30), (x0 + 0.014, 0.30), (x0 + 0.014, 0.72), (x0, 0.72)], (26, 22, 40, 255))
    glow = A.new(w, h)
    A.line(glow, [(0.03, 0.065), (0.97, 0.065)], (*VIOLET, 255), 0.010)
    A.line(glow, [(0.22, 0.93), (0.78, 0.93)], (*LILAC, 255), 0.008)
    A.over(im, A.blur(glow, 3))
    A.over(im, glow)
    A.paste(im, A.crown(256, GOLD), 0.5, 0.585, 0.085)
    return im


def deck(w=96, h=320):
    """The top's sockets: a lit power ring, and a strip of ports standing on end."""
    im = A.new(w, h)
    x, y = A.grid(im)
    im = A.from_array(A.lerp((14, 12, 24), (34, 30, 52), A.smooth(0.0, 1.0, y)))
    X, Y = (x - 0.5) * w, (y - 0.80) * h
    r = np.hypot(X, Y) / w
    a = A.arr(im)
    ring = np.exp(-((r - 0.30) / 0.05) ** 2)
    a[..., :3] = A.screen(a[..., :3], VIOLET, 0.55 * np.exp(-((r - 0.30) / 0.15) ** 2))
    a[..., :3] = A.screen(a[..., :3], HOT, ring)
    a[..., :3] = np.where((r < 0.23)[..., None], np.array(STEEL_DK) * (0.75 + 0.5 * (0.23 - r) / 0.23)[..., None], a[..., :3])
    im = A.img(a)
    return A.paste(im, A.ports(256, 72, usb=2).rotate(90, expand=True), 0.5, 0.34, 0.46)


def mesh(w, h, lights, cell=0.085):
    return A.hexmesh(w, h, cell=cell, web=(46, 42, 60), hole=(8, 5, 16), lights=lights, ambient=(VIOLET, 0.16))


if __name__ == "__main__":
    A.atlas(T, {"X0": ((112, 34, 236), (198, 132, 255)),        # GLOW    the violet light
                "X1": ((196, 160, 255), (246, 236, 255)),       # GLOW2   the pale light: lilac, near white
                "X2": ((50, 48, 60), (190, 184, 198)),          # QSTEEL  brushed steel, a little warm against the violet
                "X3": ((16, 12, 30), (54, 44, 84)),             # PLUM    dark violet-black: insets and the inside
                "X4": ((92, 36, 168), (196, 128, 255))})        # SLEEVE  violet cable sleeving
    fan = A.fan(256, ring=(VIOLET, LILAC), blade=((30, 16, 66), (214, 178, 255)), cap=(210, 196, 236), blades=9)
    A.save(T, "fan", fan)
    A.save(T, "board", A.pcb(576, 448, base=((10, 8, 22), (24, 20, 48)), trace=(52, 38, 98), pad=(138, 126, 170), accent=VIOLET, seed=10,
                             slots=[(0.10, 0.05, 0.62, 0.09), (0.10, 0.13, 0.62, 0.17)], sockets=[(0.44, 0.535, 0.20)],
                             clear=[(0.0, 0.40, 0.14, 1.0), (0.62, 0.20, 0.80, 0.86)]))
    A.save(T, "ram", A.sweep(64, 256, [HOT, LILAC, VIOLET, DEEP], upright=True))
    A.save(T, "cap", crown_glass(160))
    A.save(T, "crown-front", crown_glass(192, mark=0.60))
    A.save(T, "gpu", gpu())
    A.save(T, "fluid", A.fluid(256, 448, seed=10, bubbles=34, colour=(246, 232, 255)))
    A.save(T, "mesh-top", mesh(396, 270, [(0.5, 0.62, 0.42, VIOLET, 0.95), (0.5, 0.10, 0.30, LILAC, 0.55)]))
    A.save(T, "mesh-low", mesh(396, 240, [(0.5, 0.42, 0.42, VIOLET, 0.95), (0.5, 0.95, 0.30, LILAC, 0.55)]))
    A.save(T, "vent-base", A.hexmesh(520, 72, cell=0.026, web=(40, 36, 54), lights=[(0.2, 0.5, 0.10, VIOLET, 0.9), (0.5, 0.5, 0.10, LILAC, 0.8), (0.8, 0.5, 0.10, VIOLET, 0.9)]))
    A.save(T, "vent-roof", A.behind_mesh(518, 240, [(fan, 0.176, 0.45, 0.296), (fan, 0.50, 0.45, 0.296), (fan, 0.824, 0.45, 0.296)], cell=0.036, web=(44, 40, 58)))
    A.save(T, "deck", deck())
    A.save(T, "rear", A.rear_panel(384, 400, plate=((26, 24, 36), (60, 56, 76)), glow=VIOLET))
    A.save(T, "side", A.side_panel(640, 352, plate=((30, 27, 42), (70, 64, 90)),
                                   vent=(0.30, 0.22, 0.70, 0.78, A.hexmesh(256, 198, cell=0.07, web=(48, 44, 62), lights=[(0.5, 0.5, 0.34, VIOLET, 0.6)]))))
