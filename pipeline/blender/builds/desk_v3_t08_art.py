# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Tier 8, the luxury desk: its swatch atlas and its pictures.

    uv run pipeline/blender/builds/desk_v3_t08_art.py
"""
import math

import numpy as np
from PIL import Image

import desk_v3_artlib as A

T = 8
GOLD, PALE, GREEN, MINT, CREAM, INK = (226, 178, 74), (255, 226, 150), (40, 190, 120), (130, 240, 180), (240, 232, 208), (16, 13, 10)
SS = A.SS


def _field(w, h, cells, seed):
    """Smooth noise 0..1, `cells` blobs across the picture's width."""
    rng = np.random.default_rng(seed)
    gw, gh = max(2, int(cells)), max(2, int(round(cells * h / w)))
    small = Image.fromarray((rng.random((gh + 1, gw + 1)) * 255).astype(np.uint8), "L")
    return np.asarray(small.resize((w, h), Image.BICUBIC)).astype(float) / 255.0


def burl(w, h, seed=1, band=0.07, eyes=7):
    """A panel of burr walnut: a slow swirling figure with a few 'eyes', inside a darker straight-grained
    band and a hair line of gold. Calm: the figure is a change of tone, not a pattern."""
    W, H = w * SS, h * SS
    x, y = np.meshgrid((np.arange(W) + 0.5) / W, (np.arange(H) + 0.5) / H)
    ax = W / H
    n1, n2, n3 = _field(W, H, 3, seed), _field(W, H, 7, seed + 1), _field(W, H, 16, seed + 2)
    warp = (n1 - 0.5) * 1.6 + (n2 - 0.5) * 0.5
    v = 0.5 + 0.5 * np.sin((x * ax * 2.3 + y * 1.1 + warp * 2.0) * 2 * math.pi)       # the swirl
    rng = np.random.default_rng(seed + 9)
    for _ in range(eyes):
        ex, ey, er = rng.uniform(0.12, 0.88), rng.uniform(0.15, 0.85), rng.uniform(0.035, 0.07)
        r = np.hypot((x - ex) * ax, y - ey) / er
        k = np.exp(-(r / 1.6) ** 2)
        v = v * (1 - k) + k * (0.5 + 0.5 * np.cos(r * 5.0))
    t = np.clip(0.30 + 0.36 * v + 0.26 * (n3 - 0.5) + 0.30 * (n1 - 0.5), 0.0, 1.0)
    c = A.lerp((92, 46, 22), (204, 132, 66), t)
    c = c * (0.94 + 0.12 * _field(W, H, 40, seed + 3))[..., None]
    im = A.from_array(c)
    if band:
        b = band * min(1.0, 1.0 / ax) if ax > 1 else band
        bx, by = b / ax if ax > 1 else b, b if ax > 1 else b * ax
        bx, by = band / ax * 1.0, band
        edge = np.minimum(np.minimum(x / bx, (1 - x) / bx), np.minimum(y / by, (1 - y) / by))
        grain = 0.86 + 0.14 * np.sin((x * ax - y) * 60 + n2 * 6)
        dark = np.array((70, 36, 20), dtype=float)[None, None, :] * grain[..., None]
        a = np.asarray(im).astype(float)
        k = (edge < 1.0)[..., None]
        a[..., :3] = np.where(k, dark, a[..., :3])
        line = (np.abs(edge - 1.0) < 0.085)[..., None]
        a[..., :3] = np.where(line, np.array(GOLD, dtype=float) * (0.86 + 0.2 * n3[..., None]), a[..., :3])
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    return im


def tooling(w=840, h=250):
    """The gold line tooled into the leather: a fine double border with a small lozenge at each corner. Clear elsewhere."""
    im = A.new(w, h)
    ax = w / h
    m, m2 = 0.035, 0.050
    for mm, width, alpha in ((m, 0.0044, 255), (m2, 0.0026, 230)):
        mx, my = mm / ax * 1.9, mm * 1.9
        A.line(im, [(mx, my), (1 - mx, my), (1 - mx, 1 - my), (mx, 1 - my), (mx, my)], (*GOLD, alpha), width)
    for cx, cy in ((0.5, m * 1.9), (0.5, 1 - m * 1.9)):
        d = 0.012
        A.poly(im, [(cx - d * 2.2, cy), (cx, cy + d * ax), (cx + d * 2.2, cy), (cx, cy - d * ax)], (*PALE, 255))
    for cx in (m / ax * 1.9, 1 - m / ax * 1.9):
        for cy in (m * 1.9, 1 - m * 1.9):
            d = 0.007
            A.poly(im, [(cx - d, cy), (cx, cy + d * ax), (cx + d, cy), (cx, cy - d * ax)], (*PALE, 255))
    return im


def candles(im, x0, y0, x1, y1, n=34, seed=5):
    """A candlestick chart that climbs: green for a rise, gold for a fall."""
    rng = np.random.default_rng(seed)
    v, step = 0.14, (x1 - x0) / n
    for i in range(n):
        o = v
        v = float(np.clip(v + rng.uniform(-0.072, 0.108), 0.06, 0.94))
        lo, hi = min(o, v) - rng.uniform(0.01, 0.05), max(o, v) + rng.uniform(0.01, 0.05)
        col = GREEN if v >= o else GOLD
        cx = x0 + (i + 0.5) * step
        A.line(im, [(cx, y0 + (y1 - y0) * max(lo, 0.02)), (cx, y0 + (y1 - y0) * min(hi, 0.98))], (*col, 255), step * 0.12)
        a, b = y0 + (y1 - y0) * min(o, v), y0 + (y1 - y0) * max(o, v)
        A.rounded(im, cx - step * 0.30, a, cx + step * 0.30, max(b, a + 0.012), 0.001, (*col, 255))
    return im


def spark(im, x0, y0, x1, y1, colour, seed, up=True):
    rng = np.random.default_rng(seed)
    v, pts = 0.5, []
    for i in range(9):
        v = float(np.clip(v + rng.uniform(-0.22, 0.22) + (0.05 if up else -0.05), 0.05, 0.95))
        pts.append((x0 + (x1 - x0) * i / 8, y0 + (y1 - y0) * v))
    A.line(im, pts, (*colour, 255), 0.004 if im.size[0] > 900 else 0.013)
    return im


def main(w=760, h=270):
    """The wide screen: a market chart on near-black, a header, a column of holdings."""
    im = A.ui(w, h, (30, 25, 19), (13, 11, 9), glow=(0.36, 0.55, 0.30, (70, 52, 20)))
    for i in range(1, 5):                                              # faint rules
        A.line(im, [(0.03, 0.16 + i * 0.145), (0.70, 0.16 + i * 0.145)], (255, 226, 150, 26), 0.0012)
    A.line(im, [(0.035, 0.92), (0.20, 0.92)], (*CREAM, 255), 0.012)
    A.line(im, [(0.225, 0.92), (0.30, 0.92)], (*GREEN, 255), 0.012)
    A.rounded(im, 0.56, 0.895, 0.70, 0.945, 0.004, (*GOLD, 255))
    candles(im, 0.035, 0.24, 0.70, 0.86)
    A.bars(im, 0.035, 0.07, 0.70, 0.20, 34, colours=((92, 72, 34), (176, 138, 60)), seed=4, gap=0.4)
    A.window(im, 0.725, 0.07, 0.975, 0.945, fill=(34, 28, 20), alpha=255, r=0.006)
    for i in range(6):
        y = 0.86 - i * 0.135
        up = i not in (2, 4)
        A.disc(im, 0.752, y, 0.008, (*(GREEN if up else GOLD), 255))
        A.line(im, [(0.775, y + 0.012), (0.835, y + 0.012)], (*CREAM, 255), 0.007)
        A.line(im, [(0.775, y - 0.030), (0.815, y - 0.030)], (150, 136, 110, 255), 0.005)
        spark(im, 0.860, y - 0.040, 0.955, y + 0.035, GREEN if up else GOLD, 20 + i, up)
    return A.screen_done(im, gloss=0.09, vignette=0.22)


def tickers(w=210, h=370):
    """The left upright screen: a list of holdings, each a name, a small chart and a mark."""
    im = A.ui(w, h, (30, 25, 19), (13, 11, 9))
    A.rounded(im, 0.0, 0.925, 1.0, 1.0, 0.0, (40, 32, 22, 255))
    A.line(im, [(0.08, 0.962), (0.46, 0.962)], (*PALE, 255), 0.028)
    for i in range(8):
        y = 0.86 - i * 0.108
        up = i not in (1, 4, 6)
        col = GREEN if up else GOLD
        A.window(im, 0.05, y - 0.042, 0.95, y + 0.046, fill=(36, 30, 22), alpha=255, r=0.012)
        A.line(im, [(0.10, y + 0.014), (0.30, y + 0.014)], (*CREAM, 255), 0.022)
        A.line(im, [(0.10, y - 0.020), (0.22, y - 0.020)], (150, 136, 110, 255), 0.016)
        spark(im, 0.40, y - 0.030, 0.74, y + 0.032, col, 40 + i, up)
        d = 0.030
        A.poly(im, [(0.86 - d, y - d * 0.3 * (1 if up else -1)), (0.86 + d, y - d * 0.3 * (1 if up else -1)), (0.86, y + d * 0.45 * (1 if up else -1))], (*col, 255))
    return A.screen_done(im, gloss=0.09, vignette=0.22)


def estate(w=210, h=370):
    """The right upright screen: a clock, a ring of holdings, a few balances."""
    im = A.ui(w, h, (30, 25, 19), (13, 11, 9))
    cx, cy, r = 0.5, 0.775, 0.30
    A.disc(im, cx, cy, r, (*GOLD, 255))
    A.disc(im, cx, cy, r * 0.90, (22, 18, 13, 255))
    for k in range(12):
        a = math.radians(k * 30)
        r0 = r * (0.70 if k % 3 == 0 else 0.78)
        A.line(im, [(cx + r0 * math.sin(a), cy + r0 * math.cos(a) * w / h), (cx + r * 0.84 * math.sin(a), cy + r * 0.84 * math.cos(a) * w / h)], (*PALE, 255), 0.012)
    for ang, length, width in ((305, 0.44, 0.022), (48, 0.66, 0.016)):
        a = math.radians(ang)
        A.line(im, [(cx, cy), (cx + r * length * math.sin(a), cy + r * length * math.cos(a) * w / h)], (*CREAM, 255), width)
    A.disc(im, cx, cy, 0.022, (*GOLD, 255))
    A.window(im, 0.06, 0.30, 0.94, 0.545, fill=(36, 30, 22), alpha=255, r=0.014)
    A.donut(im, 0.26, 0.4225, 0.145, colours=(GOLD, GREEN, CREAM), shares=(0.5, 0.32, 0.18), back=(36, 30, 22))
    for i, c in enumerate((GOLD, GREEN, CREAM)):
        A.disc(im, 0.52, 0.485 - i * 0.062, 0.016, (*c, 255))
        A.line(im, [(0.58, 0.485 - i * 0.062), (0.86 - i * 0.07, 0.485 - i * 0.062)], (190, 176, 150, 255), 0.018)
    for i in range(3):
        y = 0.225 - i * 0.075
        A.line(im, [(0.08, y), (0.40, y)], (150, 136, 110, 255), 0.018)
        A.line(im, [(0.62, y), (0.92, y)], (*(PALE if i else MINT), 255), 0.022)
    return A.screen_done(im, gloss=0.09, vignette=0.22)


def dial(w=160, h=160):
    """The carriage clock's face: ivory, a gold rim, dark marks and hands."""
    im = A.ui(w, h, (250, 244, 226), (230, 218, 190))
    A.disc(im, 0.5, 0.5, 0.49, (*GOLD, 255))
    A.disc(im, 0.5, 0.5, 0.445, (247, 241, 222, 255))
    for k in range(12):
        a = math.radians(k * 30)
        r0 = 0.30 if k % 3 == 0 else 0.345
        A.line(im, [(0.5 + r0 * math.sin(a), 0.5 + r0 * math.cos(a)), (0.5 + 0.40 * math.sin(a), 0.5 + 0.40 * math.cos(a))], (66, 40, 22, 255), 0.030 if k % 3 == 0 else 0.018)
    for ang, length, width in ((305, 0.21, 0.040), (48, 0.32, 0.028)):
        a = math.radians(ang)
        A.line(im, [(0.5, 0.5), (0.5 + length * math.sin(a), 0.5 + length * math.cos(a))], (44, 26, 15, 255), width)
    A.disc(im, 0.5, 0.5, 0.04, (*GOLD, 255))
    return im


def ledger(w=180, h=240):
    """A ledger's cover: green leather, a gold border, our crown in the middle."""
    im = A.ui(w, h, (28, 112, 80), (16, 78, 56))
    A.line(im, [(0.08, 0.06), (0.92, 0.06), (0.92, 0.94), (0.08, 0.94), (0.08, 0.06)], (*GOLD, 255), 0.012)
    A.paste(im, A.crown(128, PALE), 0.5, 0.56, 0.36)
    A.line(im, [(0.34, 0.36), (0.66, 0.36)], (*GOLD, 255), 0.012)
    return im


if __name__ == "__main__":
    A.atlas(T, {"WALNUT": ((34, 17, 11), (112, 58, 31)),          # a deeper, redder walnut than the shared one
                "GOLD": ((112, 66, 12), (250, 200, 86)),
                "X0": ((6, 50, 38), (28, 118, 84)),               # EMERALD the leather
                "X1": ((190, 172, 138), (250, 244, 226)),         # IVORY   keys, mouse, pages
                "X2": ((96, 50, 24), (196, 124, 62)),             # BURL    the panels under their pictures
                "X3": ((6, 84, 54), (40, 200, 128)),             # SHADE   the lamp's green glass
                "X4": ((240, 186, 84), (255, 246, 204)),          # BULB    the lamp's light
                "X5": ((138, 62, 8), (250, 176, 60)),             # AMBER   what is in the decanter
                "X6": ((10, 62, 74), (48, 142, 146)),             # SEA     the globe
                "X7": ((150, 172, 184), (242, 250, 254))})        # CRYSTAL cut glass
    A.save(T, "main", main())
    A.save(T, "tickers", tickers())
    A.save(T, "estate", estate())
    A.save(T, "tooling", tooling())
    A.save(T, "ledger", ledger())
    A.save(T, "dial", dial())
    A.save(T, "burl-drawer", burl(340, 100, seed=3, band=0.12, eyes=5))
    A.save(T, "burl-side", burl(360, 264, seed=11, band=0.075, eyes=9))
    A.save(T, "burl-back", burl(300, 264, seed=17, band=0.075, eyes=8))
    A.save(T, "burl-wide", burl(520, 170, seed=23, band=0.10, eyes=9))
    A.save(T, "burl-pencil", burl(520, 36, seed=29, band=0.22, eyes=4))
    A.save(T, "burl-small", burl(300, 40, seed=31, band=0.20, eyes=3))
    A.save(T, "keys", A.keys(640, 232, layout="tkl", cap=((198, 180, 144), (244, 234, 208)), gap=(38, 22, 14), legend=(150, 116, 60),
                             accent=(118, 70, 42), accents=[(0, 0), (1, 13), (2, 0), (2, 13), (3, 0), (3, 12), (4, 0), (4, 11), (5, 0), (5, 1), (5, 2), (5, 4), (5, 5), (5, 6), (5, 7)]))
