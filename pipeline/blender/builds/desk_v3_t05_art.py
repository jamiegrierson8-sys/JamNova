# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Tier 5, the streamer desk: its swatch atlas and its pictures.

    uv run pipeline/blender/builds/desk_v3_t05_art.py
"""
import numpy as np

import desk_v3_artlib as A

T = 5
PINK, TEAL, VIOLET, GOLD, WHITE = (255, 70, 180), (60, 236, 222), (150, 96, 255), (255, 206, 96), (244, 244, 252)


def game(w=528, h=300):
    """The main screen: the game in play, with what a stream lays over it (a LIVE badge with a
    count, the streamer's own picture in a corner, an alert)."""
    im = A.game(w, h, sky=((255, 120, 190), (64, 40, 150)), sun=(255, 220, 130), far=(124, 64, 196), near=(58, 34, 124), ground=(32, 20, 78),
                hud=(90, 240, 228), accent=PINK)
    A.rounded(im, 0.405, 0.885, 0.50, 0.955, 0.012, (232, 40, 70, 255))                        # the badge
    A.disc(im, 0.425, 0.92, 0.008, (255, 255, 255, 255))
    A.text(im, (w * 0.462, h * 0.082), "LIVE", 11, (255, 255, 255, 255))
    A.rounded(im, 0.508, 0.885, 0.60, 0.955, 0.012, (14, 12, 30, 200))
    A.disc(im, 0.527, 0.92, 0.008, A.rgba(TEAL))
    A.line(im, [(0.545, 0.92), (0.585, 0.92)], (236, 236, 246, 255), 0.012)
    A.rounded(im, 0.716, 0.135, 0.976, 0.475, 0.012, A.rgba(PINK))                             # the streamer, in a frame
    A.rounded(im, 0.724, 0.146, 0.968, 0.464, 0.008, (36, 26, 74, 255))
    A.rounded(im, 0.776, 0.146, 0.916, 0.285, 0.03, A.rgba(TEAL))                              # shoulders
    A.disc(im, 0.846, 0.335, 0.052, (255, 208, 170, 255))                                      # head
    A.rounded(im, 0.786, 0.345, 0.906, 0.42, 0.02, (40, 30, 60, 255))                          # headset band and cups
    A.disc(im, 0.846, 0.325, 0.046, (255, 208, 170, 255))
    A.disc(im, 0.792, 0.33, 0.017, A.rgba(PINK))
    A.disc(im, 0.900, 0.33, 0.017, A.rgba(PINK))
    A.rounded(im, 0.03, 0.14, 0.33, 0.25, 0.012, (14, 12, 30, 205))                            # an alert
    A.disc(im, 0.065, 0.195, 0.022, A.rgba(GOLD))
    A.line(im, [(0.105, 0.215), (0.30, 0.215)], A.rgba(PINK), 0.013)
    A.line(im, [(0.105, 0.175), (0.24, 0.175)], (226, 226, 240, 255), 0.011)
    return im


def mat(w=640, h=160):
    """The long mat: deep violet, slanted bands of the two lights at one end, a stitched rim, our pulse mark."""
    im = A.ui(w, h, (44, 30, 84), (24, 16, 50))
    A.poly(im, [(0.80, 0.0), (0.855, 0.0), (0.925, 1.0), (0.87, 1.0)], A.rgba(PINK))
    A.poly(im, [(0.87, 0.0), (0.895, 0.0), (0.965, 1.0), (0.94, 1.0)], A.rgba(TEAL))
    A.poly(im, [(0.91, 0.0), (0.92, 0.0), (0.99, 1.0), (0.98, 1.0)], A.rgba(VIOLET))
    for pts in ([(0.008, 0.035), (0.992, 0.035)], [(0.008, 0.965), (0.992, 0.965)], [(0.006, 0.035), (0.006, 0.965)], [(0.994, 0.035), (0.994, 0.965)]):
        A.line(im, pts, A.rgba(A.blend(PINK, VIOLET, 0.35)), 0.004)
    A.paste(im, A.zigzag_mark(128, (126, 96, 210)), 0.065, 0.5, 0.07)
    return im


def mixer(w=330, h=210):
    """The mixer's face: five faders in their slots, a knob over each, two meters, four pads."""
    im = A.ui(w, h, (40, 38, 54), (26, 24, 36))
    caps = (0.45, 0.30, 0.52, 0.38, 0.25)
    for i, v in enumerate(caps):
        u = 0.10 + i * 0.12
        A.line(im, [(u, 0.12), (u, 0.62)], (6, 6, 10, 255), 0.016)
        for k in range(6):
            A.line(im, [(u + 0.026, 0.14 + k * 0.092), (u + 0.045, 0.14 + k * 0.092)], (120, 122, 140, 255), 0.004)
        A.line(im, [(u, 0.12), (u, v)], A.rgba(TEAL if i % 2 else PINK), 0.008)
        A.disc(im, u, 0.82, 0.040, (12, 12, 18, 255))                                          # the shadow under a knob
        A.rounded(im, u - 0.045, 0.685, u + 0.045, 0.705, 0.004, A.rgba(VIOLET if i == 2 else (70, 72, 90)))
    for j, x0 in enumerate((0.69, 0.75)):                                                      # meters
        for k in range(10):
            lit = k < (8 if j == 0 else 6)
            col = (90, 240, 130) if k < 6 else (255, 214, 80) if k < 8 else (255, 80, 80)
            A.rounded(im, x0, 0.12 + k * 0.074, x0 + 0.042, 0.12 + k * 0.074 + 0.052, 0.004, A.rgba(col if lit else (40, 42, 54)))
    A.tiles(im, 0.825, 0.12, 0.975, 0.62, 2, 2, (PINK, TEAL), gap=0.22, r=0.16, seed=3, lit=1.0)
    A.rounded(im, 0.69, 0.74, 0.975, 0.90, 0.01, (8, 10, 16, 255))                             # a small display
    A.wave(im, 0.705, 0.76, 0.96, 0.88, colour=TEAL, n=20, seed=4)
    return im


def deck(w=260, h=176):
    """The stream deck: fifteen lit keys, each with a plain glyph."""
    im = A.new(w, h, (10, 10, 16))
    cols = (PINK, TEAL, VIOLET, GOLD, WHITE, (255, 110, 90), (90, 170, 255))
    rng = np.random.default_rng(5)
    for j in range(3):
        for i in range(5):
            c = cols[rng.integers(0, len(cols))]
            x0, y0 = 0.035 + i * 0.19, 0.05 + j * 0.31
            A.rounded(im, x0, y0, x0 + 0.165, y0 + 0.27, 0.022, A.rgba(A.shade(c, 0.34)))
            A.rounded(im, x0 + 0.012, y0 + 0.02, x0 + 0.153, y0 + 0.25, 0.018, A.rgba(A.shade(c, 0.55)))
            kind = rng.integers(0, 4)
            cx, cy = x0 + 0.0825, y0 + 0.135
            if kind == 0:
                A.disc(im, cx, cy, 0.034, A.rgba(c))
            elif kind == 1:
                A.poly(im, [(cx - 0.03, cy - 0.07), (cx + 0.04, cy), (cx - 0.03, cy + 0.07)], A.rgba(c))
            elif kind == 2:
                A.rounded(im, cx - 0.04, cy - 0.06, cx + 0.04, cy + 0.06, 0.01, A.rgba(c))
            else:
                A.line(im, [(cx - 0.04, cy - 0.05), (cx, cy + 0.05), (cx + 0.04, cy - 0.05)], A.rgba(c), 0.016)
    return im


def rack(w=320, h=176):
    """The rack in the left pedestal: an interface with knobs and lamps, and a unit with a display."""
    im = A.ui(w, h, (34, 34, 46), (20, 20, 28))
    A.line(im, [(0.0, 0.5), (1.0, 0.5)], (6, 6, 10, 255), 0.008)
    for x in (0.035, 0.965):
        for y in (0.13, 0.37, 0.63, 0.87):
            A.disc(im, x, y, 0.010, (150, 156, 170, 255))
    for i in range(6):                                                                         # upper unit
        u = 0.13 + i * 0.105
        A.disc(im, u, 0.72, 0.030, (10, 10, 14, 255))
        A.disc(im, u, 0.72, 0.022, (92, 96, 112, 255))
        A.line(im, [(u, 0.72), (u + 0.012, 0.745)], (240, 240, 250, 255), 0.005)
        A.disc(im, u, 0.86, 0.008, A.rgba((90, 240, 130) if i != 4 else PINK))
    A.rounded(im, 0.76, 0.62, 0.93, 0.88, 0.008, (8, 10, 16, 255))
    A.bars(im, 0.775, 0.65, 0.915, 0.85, 7, colours=(TEAL, PINK), seed=5)
    A.rounded(im, 0.09, 0.14, 0.60, 0.40, 0.008, (8, 10, 16, 255))                             # lower unit
    A.wave(im, 0.11, 0.17, 0.58, 0.37, colour=PINK, n=34, seed=2)
    A.tiles(im, 0.65, 0.14, 0.93, 0.40, 4, 2, (TEAL, VIOLET, (70, 72, 90)), gap=0.3, r=0.2, seed=6, lit=0.7)
    return im


def panel_front(w=760, h=260):
    """The wall behind the desk: squares of acoustic felt in two close tones, each cut with four ridges."""
    im = A.new(w, h, (12, 12, 20))
    cols, rows = 12, 4
    rng = np.random.default_rng(3)
    for j in range(rows):
        for i in range(cols):
            x0, y0 = i / cols, j / rows
            base = (40, 36, 62) if (i + j) % 2 else (33, 30, 52)
            A.rounded(im, x0 + 0.002, y0 + 0.006, x0 + 1 / cols - 0.002, y0 + 1 / rows - 0.006, 0.003, A.rgba(base))
            up = (i + j) % 2 == 0
            for k in range(1, 4):
                t = k / 4
                pts = [(x0 + t / cols, y0 + 0.012), (x0 + t / cols, y0 + 1 / rows - 0.012)] if up else [(x0 + 0.004, y0 + t / rows), (x0 + 1 / cols - 0.004, y0 + t / rows)]
                A.line(im, pts, A.rgba(A.shade(base, 0.72)), 0.0022)
            if rng.uniform() < 0.0:
                pass
    return im


def panel_back(w=760, h=260):
    """Its back: plain boards with a cable trunk, where nobody is meant to look."""
    im = A.ui(w, h, (40, 40, 52), (26, 26, 36))
    for k in range(1, 6):
        A.line(im, [(0.0, k / 6), (1.0, k / 6)], (14, 14, 20, 255), 0.0025)
    A.rounded(im, 0.02, 0.10, 0.98, 0.17, 0.004, (16, 16, 22, 255))
    for x in (0.2, 0.5, 0.8):
        A.rounded(im, x - 0.012, 0.085, x + 0.012, 0.185, 0.003, (70, 74, 90, 255))
    return im


def softbox(w=208, h=140):
    """A key light's face: warm white cloth, brightest in the middle, the seams of its quilting."""
    im = A.new(w, h)
    x, y = A.grid(im)
    r = np.hypot((x - 0.5) * 1.5, y - 0.5)
    im = A.from_array(A.lerp((255, 252, 240), (255, 222, 170), A.smooth(0.1, 0.75, r)))
    for k in range(1, 4):
        A.line(im, [(k / 4, 0.0), (k / 4, 1.0)], (240, 200, 150, 120), 0.004)
    for k in range(1, 3):
        A.line(im, [(0.0, k / 3), (1.0, k / 3)], (240, 200, 150, 120), 0.004)
    return im


if __name__ == "__main__":
    A.atlas(T, {"X0": ((214, 24, 140), (255, 122, 214)),        # PINK   the pink light
                "X1": ((0, 150, 150), (120, 255, 240)),         # TEAL   the teal light
                "X2": ((236, 196, 140), (255, 250, 236)),       # KEY    the key lights' warm white
                "X3": ((22, 16, 44), (64, 44, 110)),            # MAT    violet cloth
                "X4": ((22, 20, 36), (58, 52, 86)),             # FELT2  the acoustic wall
                "X5": ((170, 20, 30), (255, 84, 84)),           # REC    the red lamp
                "X6": ((30, 110, 120), (120, 230, 220))})       # CUP    the teal tumbler
    A.save(T, "game", game())
    A.save(T, "chat", A.chat(300, 488, bg=((40, 28, 78), (18, 12, 38)), colours=(PINK, TEAL, GOLD, VIOLET), head=(70, 44, 130)))
    A.save(T, "keys", A.keys(660, 236, layout="75", cap=((198, 198, 214), (246, 246, 252)), gap=(18, 12, 28), legend=(118, 108, 150), accent=PINK,
                             accents=[(0, 0), (1, 13), (3, 12), (5, 3), (2, 13), (4, 12)], glow=[PINK, VIOLET, TEAL], seed=5))
    A.save(T, "kbglow", A.sweep(330, 118, [PINK, VIOLET, TEAL]))
    A.save(T, "mat", mat())
    A.save(T, "mixer", mixer())
    A.save(T, "deck", deck())
    A.save(T, "rack", rack())
    A.save(T, "vent", A.slats(320, 110, 7, lip=(84, 86, 100), lights=[(0.3, 0.5, 0.3, TEAL, 0.5)]))
    A.save(T, "panel-front", panel_front())
    A.save(T, "panel-back", panel_back())
    A.save(T, "softbox", softbox())
    A.save(T, "pop", A.hexmesh(128, 128, cell=0.09, web=(60, 62, 76), hole=(14, 14, 20)))
