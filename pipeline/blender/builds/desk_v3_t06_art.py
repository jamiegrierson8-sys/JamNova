# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Tier 6, the creator studio: its swatch atlas and its pictures.

    uv run pipeline/blender/builds/desk_v3_t06_art.py
"""
import math

import numpy as np

import camera_v10_artlib as C
import desk_v3_artlib as A

T = 6
ORANGE, AMBER, TEAL, VIOLET, INK = (255, 132, 40), (255, 190, 90), (70, 200, 190), (150, 120, 255), (30, 30, 38)
PANEL = (30, 30, 38)


def sunset(w=220, h=124):
    """The clip in the preview: a warm evening over two ranges."""
    return A.landscape(w, h, sky=((255, 140, 70), (255, 214, 150)), sun=(255, 244, 200), far=(196, 92, 96), near=(110, 54, 96), ground=(60, 40, 84),
                       snow=(255, 226, 200))


def timeline(w=624, h=246):
    """The main screen, very wide: bins, a large preview, scopes, and five tracks under a play head."""
    im = A.ui(w, h, (40, 40, 50), (20, 20, 26))
    view = sunset()
    vw = int(0.34 * im.size[0])
    view = view.resize((vw, int(0.50 * im.size[1])))
    im.alpha_composite(view, (int(0.33 * im.size[0]), int(0.04 * im.size[1])))
    A.window(im, 0.015, 0.46, 0.315, 0.96, fill=PANEL)                      # bins of clips
    A.tiles(im, 0.025, 0.49, 0.305, 0.93, 6, 3, (ORANGE, TEAL, VIOLET, AMBER), seed=6, lit=0.8)
    A.window(im, 0.685, 0.46, 0.84, 0.96, fill=PANEL)                       # scopes: a wave and a wheel
    A.wave(im, 0.695, 0.52, 0.83, 0.90, colour=TEAL, n=20, seed=6)
    A.window(im, 0.85, 0.46, 0.985, 0.96, fill=PANEL)
    A.donut(im, 0.9175, 0.71, 0.046, colours=(ORANGE, VIOLET, TEAL), back=PANEL)
    rng = np.random.default_rng(11)
    for t, col in enumerate((ORANGE, ORANGE, TEAL, VIOLET, TEAL)):
        y1 = 0.42 - t * 0.082
        A.rounded(im, 0.015, y1 - 0.068, 0.985, y1, 0.003, A.rgba(PANEL))
        A.rounded(im, 0.02, y1 - 0.058, 0.05, y1 - 0.010, 0.003, A.rgba((70, 70, 84)))
        x = 0.06 + rng.uniform(0, 0.05)
        while x < 0.93:
            seg = rng.uniform(0.04, 0.16)
            x1 = min(x + seg, 0.98)
            A.rounded(im, x, y1 - 0.060, x1, y1 - 0.008, 0.004, A.rgba(col))
            A.rounded(im, x, y1 - 0.060, x1, y1 - 0.040, 0.004, A.rgba(A.shade(col, 0.72)))
            x += seg + rng.uniform(0.006, 0.03)
    A.line(im, [(0.47, 0.012), (0.47, 0.435)], (255, 255, 255, 255), 0.0035)
    A.poly(im, [(0.462, 0.445), (0.478, 0.445), (0.47, 0.415)], (255, 255, 255, 255))
    return A.screen_done(im, gloss=0.08, vignette=0.22)


def grade(w=232, h=410):
    """The upright side screen: colour wheels, sliders, a strip of stills."""
    im = A.ui(w, h, (40, 40, 50), (20, 20, 26))
    A.rounded(im, 0.0, 0.955, 1.0, 1.0, 0.0, A.rgba((52, 52, 64)))
    A.line(im, [(0.07, 0.977), (0.40, 0.977)], (230, 230, 240, 255), 0.02)
    A.window(im, 0.05, 0.60, 0.95, 0.93, fill=PANEL, r=0.02)
    for i, (cx, col) in enumerate(((0.28, ORANGE), (0.72, TEAL))):
        x, y = A.grid(im)
        A.disc(im, cx, 0.80, 0.155, A.rgba((54, 54, 66)))
        ring = A.new(w, h)
        for k in range(36):                                                  # a wheel of hues, drawn as dots round a ring
            a = k * math.pi / 18
            hue = [int(128 + 127 * math.cos(a + s)) for s in (0.0, 2.1, 4.2)]
            A.disc(ring, cx + 0.125 * math.cos(a), 0.80 + 0.125 * math.sin(a) * w / h, 0.016, (*hue, 255))
        A.over(im, ring)
        A.disc(im, cx + 0.03 - 0.06 * i, 0.80 + 0.012, 0.022, A.rgba(col))
        A.line(im, [(cx - 0.14, 0.655), (cx + 0.14, 0.655)], A.rgba((70, 70, 84)), 0.014)
        A.line(im, [(cx - 0.14, 0.655), (cx + 0.02 + 0.06 * i, 0.655)], A.rgba(col), 0.014)
    A.window(im, 0.05, 0.27, 0.95, 0.57, fill=PANEL, r=0.02)
    for i, col in enumerate((ORANGE, AMBER, TEAL, VIOLET, (230, 230, 240))):
        y = 0.525 - i * 0.052
        A.line(im, [(0.10, y), (0.90, y)], A.rgba((70, 70, 84)), 0.012)
        end = 0.10 + 0.80 * (0.35 + 0.5 * abs(math.sin(i * 1.7 + 0.6)))
        A.line(im, [(0.10, y), (end, y)], A.rgba(col), 0.012)
        A.disc(im, end, y, 0.022, (250, 250, 252, 255))
    A.window(im, 0.05, 0.03, 0.95, 0.24, fill=PANEL, r=0.02)
    still = sunset(64, 44)
    for i in range(3):
        s = still.resize((int(0.25 * im.size[0]), int(0.15 * im.size[1])))
        im.alpha_composite(s, (int((0.09 + i * 0.285) * im.size[0]), int((1 - 0.21) * im.size[1])))
    return A.screen_done(im, gloss=0.08, vignette=0.22)


def tablet(w=330, h=206):
    """The pen display: a painting in progress, a tool strip down the left, swatches along the bottom."""
    im = A.landscape(w, h, sky=((110, 190, 255), (220, 240, 255)), sun=(255, 236, 150), far=(110, 150, 220), near=(70, 110, 190), ground=(255, 150, 60),
                     snow=(255, 255, 255))
    A.rounded(im, 0.0, 0.0, 0.075, 1.0, 0.0, A.rgba((40, 40, 50), 235))
    for i, col in enumerate(((230, 230, 240), (230, 230, 240), ORANGE, (230, 230, 240), (230, 230, 240), (230, 230, 240))):
        A.rounded(im, 0.016, 0.86 - i * 0.14, 0.060, 0.93 - i * 0.14, 0.006, A.rgba(col))
    for i, col in enumerate((ORANGE, AMBER, TEAL, VIOLET, (255, 255, 255), (60, 110, 190))):
        A.disc(im, 0.66 + i * 0.055, 0.075, 0.020, A.rgba(col))
    A.line(im, [(0.30, 0.20), (0.42, 0.30), (0.52, 0.26), (0.62, 0.36)], (255, 255, 255, 230), 0.008)      # the stroke being drawn
    return A.screen_done(im, gloss=0.10, vignette=0.15)


def surface(w=300, h=200):
    """The control surface's top: a small display, eight fader slots with scales, a transport row."""
    im = A.ui(w, h, (58, 58, 68), (44, 44, 52))
    A.rounded(im, 0.04, 0.80, 0.56, 0.95, 0.008, (14, 14, 20, 255))                               # its display
    A.wave(im, 0.06, 0.83, 0.54, 0.92, colour=ORANGE, n=40, seed=3)
    for i in range(8):
        x = 0.07 + i * 0.062
        A.rounded(im, x - 0.006, 0.20, x + 0.006, 0.72, 0.004, (16, 16, 22, 255))
        for k in range(6):
            A.line(im, [(x + 0.014, 0.24 + k * 0.088), (x + 0.026, 0.24 + k * 0.088)], (150, 150, 162, 255), 0.004)
    for i, col in enumerate(((230, 230, 240), (230, 230, 240), (120, 230, 150), (255, 90, 90), (230, 230, 240))):
        A.rounded(im, 0.06 + i * 0.10, 0.05, 0.14 + i * 0.10, 0.13, 0.008, A.rgba(A.shade(col, 0.82)))
    return im


def pads(w=120, h=120):
    """Sixteen lit pads."""
    im = A.ui(w, h, (16, 16, 22), (16, 16, 22))
    rng = np.random.default_rng(5)
    cols = (ORANGE, ORANGE, AMBER, (255, 255, 255), TEAL)
    for j in range(4):
        for i in range(4):
            col = cols[rng.integers(0, len(cols))]
            k = rng.uniform(0.55, 1.0)
            x0, y0 = 0.05 + i * 0.235, 0.05 + j * 0.235
            A.rounded(im, x0, y0, x0 + 0.195, y0 + 0.195, 0.03, A.rgba(A.shade(col, k * 0.8)))
            A.rounded(im, x0 + 0.03, y0 + 0.03, x0 + 0.165, y0 + 0.165, 0.02, A.rgba(A.shade(col, k)))
    return im


def unit_face(im, x0, y0, x1, y1, kind, seed=1):
    """One unit of equipment in a rack, drawn into `im`: a brushed face, ears with screws, and what `kind` says."""
    rng = np.random.default_rng(seed)
    A.rounded(im, x0, y0, x1, y1, 0.006, (30, 30, 36, 255))
    A.rounded(im, x0 + 0.004, y0 + 0.006, x1 - 0.004, y1 - 0.006, 0.005, (52, 53, 62, 255))
    w = x1 - x0
    cy = (y0 + y1) / 2
    for ex in (x0 + 0.035, x1 - 0.035):
        A.disc(im, ex, cy, 0.012, (120, 122, 134, 255))
    if kind == "knobs":
        for i in range(5):
            cx = x0 + w * (0.20 + i * 0.105)
            A.disc(im, cx, cy, 0.034, (20, 20, 26, 255))
            A.disc(im, cx, cy, 0.026, (190, 192, 204, 255))
            a = rng.uniform(0.6, 2.6)
            A.line(im, [(cx, cy), (cx + 0.022 * math.cos(a), cy + 0.022 * math.sin(a) * im.size[0] / im.size[1])], (30, 30, 36, 255), 0.007)
        for i in range(4):
            A.disc(im, x0 + w * (0.76 + i * 0.045), cy, 0.010, A.rgba(ORANGE if i < 3 else (120, 230, 150)))
    elif kind == "meters":
        for i in range(2):
            mx0 = x0 + w * (0.14 + i * 0.30)
            A.rounded(im, mx0, cy - (y1 - y0) * 0.26, mx0 + w * 0.24, cy + (y1 - y0) * 0.26, 0.006, (255, 214, 140, 255))
            A.line(im, [(mx0 + w * 0.12, cy - (y1 - y0) * 0.20), (mx0 + w * (0.16 + 0.05 * i), cy + (y1 - y0) * 0.16)], (60, 30, 10, 255), 0.006)
        for i in range(3):
            A.disc(im, x0 + w * (0.78 + i * 0.05), cy, 0.014, (190, 192, 204, 255))
    elif kind == "vent":
        for i in range(12):
            x = x0 + w * (0.16 + i * 0.058)
            A.rounded(im, x, cy - (y1 - y0) * 0.24, x + w * 0.030, cy + (y1 - y0) * 0.24, 0.004, (14, 14, 18, 255))
        A.disc(im, x1 - w * 0.10, cy, 0.012, A.rgba(ORANGE))
    else:                                                                    # "bars": a row of level bars and two buttons
        A.rounded(im, x0 + w * 0.14, cy - (y1 - y0) * 0.24, x0 + w * 0.62, cy + (y1 - y0) * 0.24, 0.006, (12, 12, 18, 255))
        A.bars(im, x0 + w * 0.16, cy - (y1 - y0) * 0.18, x0 + w * 0.60, cy + (y1 - y0) * 0.20, 14, colours=(TEAL, ORANGE), seed=seed)
        for i in range(2):
            A.rounded(im, x0 + w * (0.68 + i * 0.09), cy - 0.02, x0 + w * (0.74 + i * 0.09), cy + 0.02, 0.006, (190, 192, 204, 255))


def rack(w=240, h=380):
    """The front of the pedestal of equipment: five units in a dark bay."""
    im = A.ui(w, h, (22, 22, 28), (14, 14, 18))
    kinds = ("bars", "knobs", "meters", "knobs", "vent")
    n = len(kinds)
    for i, kind in enumerate(kinds):
        y1 = 0.975 - i * 0.19
        unit_face(im, 0.04, y1 - 0.17, 0.96, y1, kind, seed=i + 2)
    return im


def unit(w=300, h=150):
    """A unit standing under the bridge: two rows of equipment in a white case."""
    im = A.ui(w, h, (22, 22, 28), (14, 14, 18))
    unit_face(im, 0.03, 0.53, 0.97, 0.95, "knobs", seed=8)
    unit_face(im, 0.03, 0.05, 0.97, 0.47, "bars", seed=9)
    return im


def slatwall(w=640, h=110, n=44):
    """The panel behind the bridge: pale oak slats on dark felt."""
    im = A.ui(w, h, (26, 24, 26), (16, 15, 17))
    rng = np.random.default_rng(4)
    for i in range(n):
        x0 = (i + 0.18) / n
        x1 = (i + 0.82) / n
        k = rng.uniform(0.90, 1.06)
        A.rounded(im, x0, -0.05, x1, 1.05, 0.0, A.rgba(A.shade((226, 192, 140), k)))
        A.rounded(im, x0, -0.05, x0 + 0.0022, 1.05, 0.0, A.rgba(A.shade((250, 224, 180), k)))
        A.rounded(im, x1 - 0.0025, -0.05, x1, 1.05, 0.0, A.rgba(A.shade((170, 134, 92), k)))
    return im


def cone(size=160):
    """A speaker's driver seen square on: a rubber surround, an orange cone that darkens towards the middle, a dark cap."""
    im = A.new(size, size)
    x, y = A.grid(im)
    r = np.hypot(x * 2 - 1, y * 2 - 1)
    lightside = A.smooth(-0.8, 0.8, (y - x))
    c = A.lerp((200, 84, 16), (255, 168, 70), A.smooth(0.25, 0.80, r)) * (0.86 + 0.20 * lightside)[..., None]
    c = np.where((r > 0.80)[..., None], A.lerp((18, 18, 22), (60, 60, 68), np.exp(-((r - 0.90) / 0.05) ** 2) * (0.5 + 0.5 * lightside)), c)
    c = np.where((r < 0.27)[..., None], A.lerp((20, 20, 24), (78, 78, 88), A.smooth(0.27, 0.0, r) * lightside), c)
    return A.from_array(c, (1 - A.smooth(0.985, 1.0, r)) * 255)


def piano(w=560, h=88, whites=28):
    """The music keyboard's white keys from above: ivory, a dark line between each, a shade towards the back."""
    im = A.ui(w, h, (226, 224, 220), (252, 251, 248))
    for i in range(1, whites):
        A.line(im, [(i / whites, 0.0), (i / whites, 1.0)], (70, 70, 78, 255), 0.0022)
    A.rounded(im, 0.0, 0.0, 1.0, 0.05, 0.0, (150, 150, 158, 255))
    return im


def mat(w=370, h=120):
    """The desk mat: warm grey felt with a stitched orange line just inside its edge."""
    im = A.ui(w, h, (88, 90, 98), (78, 80, 88))
    x0, y0, x1, y1 = 0.012, 0.045, 0.988, 0.955
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        n = 60 if a[1] == b[1] else 18
        for i in range(n):
            t0, t1 = (i + 0.2) / n, (i + 0.8) / n
            A.line(im, [(a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0), (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)], A.rgba(ORANGE), 0.0028)
    A.paste(im, C.mountain_mark(96, (120, 122, 130)), 0.93, 0.22, 0.06)
    return im


if __name__ == "__main__":
    A.atlas(T, {"X0": ((255, 120, 20), (255, 204, 120)),        # GLOW     the warm light under the bridge
                "X1": ((196, 80, 18), (255, 152, 60)),          # ORANGE   the accent
                "X2": ((52, 54, 62), (100, 102, 112)),          # MATG     the felt mat
                "X3": ((24, 90, 44), (112, 196, 92)),           # LEAF
                "X4": ((172, 132, 86), (240, 210, 164)),        # PALEOAK
                "X5": ((184, 182, 188), (253, 251, 247)),       # LACQUER  warm white
                "X6": ((150, 74, 44), (226, 132, 86))})         # CLAY     the plant's pot
    A.save(T, "timeline", timeline())
    A.save(T, "grade", grade())
    A.save(T, "tablet", tablet())
    A.save(T, "surface", surface())
    A.save(T, "pads", pads())
    A.save(T, "rack", rack())
    A.save(T, "unit", unit())
    # (the slat wall is built, not pictured)
    A.save(T, "cone", cone())
    A.save(T, "mat", mat())
    A.save(T, "piano", piano())
    A.save(T, "lens", C.lens(160, body=(140, 70, 30), bloom=(255, 170, 90), flare=(255, 220, 160)))
    A.save(T, "keys", A.keys(640, 240, layout="75", cap=((206, 204, 208), (250, 249, 246)), gap=(70, 70, 78), legend=(120, 120, 132),
                             accent=ORANGE, accents=[(0, 0), (3, 12), (4, 12), (5, 6), (5, 7), (5, 8)]))
