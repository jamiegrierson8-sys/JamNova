# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Tier 7, the premium water-cooled PC: its swatch atlas and its pictures.

    uv run pipeline/blender/builds/pc_v3_t07_art.py
"""
import numpy as np

import pc_v3_artlib as A

T = 7
CYAN, ICE, DEEP = (30, 226, 255), (190, 250, 255), (4, 60, 96)
GOLD, GOLD_HI, GOLD_LO = (244, 186, 62), (255, 232, 150), (150, 96, 22)
PEARL = ((172, 184, 208), (248, 250, 255))
PANEL = ((204, 212, 230), (248, 250, 255))               # the closed sides: pearl, lit more evenly
INK = ((10, 14, 24), (36, 44, 64))


def gem(size=256):
    """The crystal's light: brightest at its heart, a soft four-pointed sparkle, deeper at the girdle."""
    im = A.new(size, size)
    x, y = A.grid(im)
    x, y = x * 2 - 1, y * 2 - 1
    r = np.hypot(x, y)
    c = A.lerp(ICE, CYAN, A.smooth(0.10, 0.62, r))
    c = A.lerp(c, (0, 120, 200), A.smooth(0.62, 1.0, r) * 0.75)
    star = np.exp(-(np.abs(x * y) / 0.012)) * (1 - A.smooth(0.25, 0.80, r))
    c = c + (255 - c) * (0.85 * star)[..., None]
    c = c + (255 - c) * (0.80 * np.exp(-(r / 0.16) ** 2))[..., None]
    return A.from_array(c)


def cap(size=160):
    """The pump's cap: black glass carrying our crown in gold, a breath of cyan behind it."""
    im = A.new(size, size, (6, 9, 16))
    A.over(im, A.blur(A.crown(size, CYAN), 7))
    A.paste(im, A.crown(256, GOLD_HI), 0.5, 0.5, 0.62)
    return A.screen_gloss(im, 0.16)


def gpu(w=600, h=108):
    """The card's face: a pearl shroud, a long window on the water block's lit channels, gold ends."""
    im = A.new(w, h)
    x, y = A.grid(im)
    im = A.from_array(A.lerp(PEARL[0], PEARL[1], A.smooth(0.0, 1.0, y)))
    A.poly(im, [(0.16, 0.22), (0.80, 0.22), (0.84, 0.50), (0.80, 0.78), (0.16, 0.78), (0.12, 0.50)], (8, 20, 34, 255))      # the block's window
    glow = A.new(w, h)
    for k in range(9):                                                                                                    # slanted channels of lit fluid
        x0 = 0.20 + 0.066 * k
        A.poly(glow, [(x0, 0.30), (x0 + 0.030, 0.30), (x0 + 0.055, 0.70), (x0 + 0.025, 0.70)], (*CYAN, 255))
    A.over(im, A.blur(glow, 5))
    A.over(im, glow)
    for x0, x1 in ((0.0, 0.085), (0.915, 1.0)):                                                                           # gold end plates, lit from above
        plate = A.new(w, h)
        A.poly(plate, [(x0, 0.0), (x1, 0.0), (x1, 1.0), (x0, 1.0)], (255, 255, 255, 255))
        px, py = A.grid(plate)
        g = A.lerp(GOLD_LO, GOLD_HI, A.smooth(0.0, 1.0, py) * 0.8 + 0.2 * np.exp(-((py - 0.62) / 0.10) ** 2))
        A.over(im, A.from_array(g, A.arr(plate)[..., 3] * 255))
    A.line(im, [(0.10, 0.90), (0.90, 0.90)], (*GOLD, 255), 0.008)
    A.line(im, [(0.10, 0.10), (0.90, 0.10)], (*GOLD, 255), 0.008)
    return im


def front(w=348, h=420):
    """The front's dark field behind the crystal: fine machined lines that run to the middle, lit faintly."""
    im = A.new(w, h)
    x, y = A.grid(im)
    r = np.hypot((x - 0.5) * w / h, y - 0.5)
    im = A.from_array(A.lerp(INK[1], INK[0], A.smooth(0.10, 0.62, r)))
    lines = A.new(w, h)
    for k in range(-3, 4):
        if k:
            A.line(lines, [(0.5 + 0.105 * k, 0.03), (0.5 + 0.105 * k, 0.97)], (70, 84, 112, 255), 0.006)
    for yy in (0.11, 0.89):
        A.line(lines, [(0.06, yy), (0.94, yy)], (70, 84, 112, 255), 0.006)
    A.over(im, lines)
    glow = A.new(w, h)
    for sx in (-1, 1):
        for yy in (0.20, 0.80):
            A.line(glow, [(0.5 + sx * 0.20, yy), (0.5 + sx * 0.40, yy)], (*CYAN, 255), 0.012)
    A.over(im, A.blur(glow, 4))
    return A.over(im, glow)


def side(w=640, h=368):
    """The closed side: a pearl panel, a gold line pressed across it, a vent of lit mesh."""
    vent = A.hexmesh(220, 200, cell=0.085, web=(206, 212, 226), hole=(8, 26, 40), lights=[(0.5, 0.5, 0.40, CYAN, 0.75)], ambient=(CYAN, 0.25))
    im = A.side_panel(w, h, plate=PANEL, seam=(104, 116, 142), vent=(0.58, 0.24, 0.88, 0.76, vent), screws=GOLD)
    A.line(im, [(0.08, 0.15), (0.50, 0.15), (0.54, 0.24)], (*GOLD, 255), 0.007)
    A.line(im, [(0.08, 0.85), (0.50, 0.85), (0.54, 0.76)], (*GOLD, 255), 0.007)
    return im


if __name__ == "__main__":
    A.atlas(T, {"X0": ((0, 190, 240), (124, 246, 255)),         # GLOW   the cyan light and fluid
                "X1": PEARL,                                    # PEARL  the shell: white with a cool shadow
                "X2": INK,                                      # INK    what the white frames: a blue-black
                "GOLD": ((158, 98, 16), (255, 218, 104))})      # polished gold, deep in its shadows
    fan = A.fan(256, ring=(CYAN, ICE), blade=((8, 44, 70), (176, 244, 255)), cap=(236, 190, 84), blades=9)
    A.save(T, "fan", fan)
    A.save(T, "board", A.pcb(552, 384, base=((8, 12, 24), (20, 30, 52)), trace=(36, 62, 100), pad=(200, 170, 96), accent=CYAN, seed=7,
                             slots=[(0.10, 0.07, 0.70, 0.12)], sockets=[(0.39, 0.55, 0.22)], clear=[(0.0, 0.30, 0.14, 1.0), (0.56, 0.28, 0.74, 0.90)]))
    A.save(T, "cap", cap())
    A.save(T, "gem", gem())
    A.save(T, "gpu", gpu())
    A.save(T, "front", front())
    A.save(T, "fluid", A.fluid(256, 448, seed=7, bubbles=28, colour=(226, 255, 255)))
    A.save(T, "ram", A.sweep(64, 256, [ICE, CYAN, (0, 150, 240)], upright=True))
    A.save(T, "vent-roof", A.behind_mesh(576, 264, [(fan, 0.185, 0.42, 0.30), (fan, 0.50, 0.42, 0.30), (fan, 0.815, 0.42, 0.30)], cell=0.046,
                                         web=(34, 42, 60), ground=(4, 12, 20)))
    A.save(T, "rear", A.rear_panel(384, 400, plate=((196, 204, 224), (244, 246, 252)), metal=(214, 174, 84), glow=CYAN))
    A.save(T, "side", side())
