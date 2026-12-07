"""Where each desk tier's painted screens lie in that tier's atlas (C43). Plain data, no imports:
read by `desk_tiers_atlas.py` (which paints them) and by `desk_tiers_parts.py` (which maps them).

Every tier has its own 1024 x 1024 atlas: the approved desk setup's swatches in the same cells, a few
cells repainted, and that tier's screens painted into three stretches no part of the new sets uses:

    A   cells (2, 2) to (4, 2)   384 x 256 px   the main screen
    B   cells (2, 1) to (4, 1)   384 x 256 px   second screens (two side by side, or two stacked)
    C   the lower half of row 0  1024 x 128 px  wide bars

A screen is named by tier and key; its window size is in authored units (the monitor is built round it).
"""
SIZE = 1024
A, B, C = (256, 256, 384, 256), (256, 512, 384, 256), (0, 896, 1024, 128)
BL, BR = (256, 512, 192, 256), (448, 512, 192, 256)          # B split side by side: two upright screens
BT, BB = (256, 512, 384, 128), (256, 640, 384, 128)          # B split one over the other: two wide screens
CL = (0, 896, 512, 128)

# tier: {key: (stretch, (window width, window height), what it shows)}
SCREENS = {
    1: {"main": (A, (2.90, 2.20), "retro")},
    2: {"main": (A, (3.90, 2.20), "docs")},
    3: {"main": (A, (4.60, 2.55), "game")},
    5: {"main": (A, (6.40, 2.70), "stream"), "b": (B, (3.90, 2.25), "chat")},
    6: {"main": (A, (5.60, 3.10), "timeline"), "l": (BL, (2.10, 3.30), "tools"), "r": (BR, (2.10, 3.30), "bins")},
    7: {"main": (A, (5.20, 2.90), "game"), "l": (BT, (4.10, 2.30), "map"), "r": (BB, (4.10, 2.30), "stats"), "top": (CL, (6.60, 1.85), "perf")},
    8: {"main": (A, (6.60, 2.80), "finance"), "l": (BL, (2.30, 3.10), "ticker"), "r": (BR, (2.30, 3.10), "clock")},
    9: {"main": (A, (7.00, 2.90), "hud"), "l": (BL, (2.40, 3.20), "radar"), "r": (BR, (2.40, 3.20), "wave"), "top": (CL, (7.00, 1.55), "bars")},
    10: {"main": (A, (6.40, 3.40), "hud"), "l": (BL, (2.60, 3.60), "radar"), "r": (BR, (2.60, 3.60), "wave"), "top": (CL, (6.40, 1.50), "bars")},
}


def pixels(tier, key):
    """The rectangle (x, y, width, height) in image pixels a screen is painted into: as large as fits its stretch."""
    (x, y, w, h), (ww, wh), _ = SCREENS[tier][key]
    pw = min(w, int(h * ww / wh))
    ph = min(h, int(round(pw * wh / ww)))
    return x, y, pw, ph


def region(tier, key):
    """The same rectangle as (u0, v0, u1, v1)."""
    x, y, pw, ph = pixels(tier, key)
    return x / SIZE, 1 - (y + ph) / SIZE, (x + pw) / SIZE, 1 - y / SIZE


def window(tier, key):
    return SCREENS[tier][key][1]
