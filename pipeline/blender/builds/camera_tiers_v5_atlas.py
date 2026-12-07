# /// script
# dependencies = ["pillow"]
# ///
"""Paint the atlases of the cameras' fifth version (C47): one 1024 x 1024 atlas a tier.

    uv run pipeline/blender/builds/camera_tiers_v5_atlas.py

The fourth collection's painter (`camera_tiers_v4_atlas.py`, imported and not edited) with one tier
changed: tier 5 is the toxic reactor's colours and its two painted stretches (a radiation gauge, hazard
stripes). The other nine come out as they were, into this version's own folder.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import camera_tiers_v4_atlas as a4  # noqa: E402

T1, T2, T3, T4, T5, T6 = a4.T1, a4.T2, a4.T3, a4.T4, a4.T5, a4.T6
THEME = dict(a4.THEME)
THEME[5] = {T1: ((60, 196, 24), (190, 255, 92)),        # the fluid, lit
            T2: ((206, 146, 6), (255, 224, 64)),        # hazard yellow
            T3: ((28, 34, 34), (88, 98, 96)),           # dark steel
            T4: ((98, 110, 108), (196, 208, 204)),      # reinforced panels
            T5: ((12, 70, 26), (46, 148, 54)),          # deep green: fluid in shadow, ooze
            T6: ((146, 72, 28), (234, 140, 70))}        # copper pipework


def gauge(c):
    """The reactor's gauge: a dial with its needle in the red, a column of level bars, a trefoil."""
    c.fall((10, 34, 16), (4, 12, 8))
    c.ring(0.26, 0.60, 0.40, 0.07, (36, 110, 44), 180, 300)
    c.ring(0.26, 0.60, 0.40, 0.07, (255, 214, 60), 300, 335)
    c.ring(0.26, 0.60, 0.40, 0.07, (240, 70, 50), 335, 360)
    c.line([(0.26, 0.60), (0.41, 0.36)], (220, 255, 150), 0.045)
    c.disc(0.26, 0.60, 0.06, (220, 255, 150))
    for k in range(6):
        s = (0.35, 0.55, 0.70, 0.85, 0.95, 0.62)[k]
        c.rect(0.50 + 0.045 * k, 0.86 - 0.60 * s, 0.53 + 0.045 * k, 0.86, (130, 240, 70) if s < 0.8 else (255, 214, 60), 0.01)
    x, y, r = 0.88, 0.50, 0.26
    c.disc(x, y, r, (255, 214, 60))
    for k in range(3):
        a0 = math.radians(90 + 120 * k - 30)
        a1 = math.radians(90 + 120 * k + 30)
        hx, hy = r * c.h / c.w, r
        c.poly([(x, y), (x + 0.92 * hx * math.cos(a0), y - 0.92 * hy * math.sin(a0)), (x + 0.92 * hx * math.cos((a0 + a1) / 2), y - 0.92 * hy * math.sin((a0 + a1) / 2)),
                (x + 0.92 * hx * math.cos(a1), y - 0.92 * hy * math.sin(a1))], (20, 24, 20))
    c.disc(x, y, 0.075, (255, 214, 60))
    c.disc(x, y, 0.045, (20, 24, 20))


def hazard(c):
    """Hazard stripes: yellow and black diagonals, to lie along bands and edges."""
    c.rect(0.0, 0.0, 1.0, 1.0, (250, 206, 40))
    for k in range(-2, 12):
        x = k * 0.125
        c.poly([(x, 1.0), (x + 0.0625, 1.0), (x + 0.0625 + 0.125, 0.0), (x + 0.125, 0.0)], (22, 24, 22))


SHOWS = dict(a4.SHOWS)
SHOWS[5] = {"S1": gauge, "S2": hazard}

if __name__ == "__main__":
    a4.THEME, a4.SHOWS = THEME, SHOWS
    a4.OUT = os.path.join(a4.ROOT, "assets", "textures", "camera-tiers-v5", "camera-tier-{:02d}-v5-atlas.png")
    a4.main()
