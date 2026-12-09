# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Chair tier 10, the inferno throne: its swatch atlas and the flame worked in gold on its back cushion.

    cd pipeline/blender/builds && uv run -q chair_t10_art.py
"""
import props_artlib as A

GOLD, PALE, DEEP = (255, 196, 70), (255, 240, 170), (190, 110, 20)


def flame(w=200, h=260):
    """Our flame mark (the inferno desk's), as gold embroidery: a leaning tongue, a smaller one within, a row of sparks under it."""
    im = A.new(w, h)
    cx, cy, s = 0.5, 0.20, 0.86
    k = s * w / h
    outer = [(0.0, 0.0), (-0.30, 0.10), (-0.42, 0.34), (-0.30, 0.56), (-0.20, 0.44), (-0.10, 0.80), (0.06, 1.0), (0.04, 0.74), (0.26, 0.56), (0.40, 0.30), (0.28, 0.08)]
    inner = [(0.0, 0.06), (-0.16, 0.15), (-0.20, 0.30), (-0.06, 0.46), (0.02, 0.60), (0.12, 0.40), (0.20, 0.24), (0.13, 0.11)]
    A.poly(im, [(cx + x * s * 1.06, cy - 0.01 + y * k * 1.04) for x, y in outer], A.rgba(DEEP))
    A.poly(im, [(cx + x * s, cy + y * k) for x, y in outer], A.rgba(GOLD))
    A.poly(im, [(cx + x * s, cy + y * k) for x, y in inner], A.rgba(PALE))
    for dx, r in ((-0.30, 0.022), (-0.15, 0.030), (0.0, 0.038), (0.15, 0.030), (0.30, 0.022)):
        A.poly(im, [(0.5 + dx, 0.09 - r * 1.5), (0.5 + dx + r, 0.09), (0.5 + dx, 0.09 + r * 1.5), (0.5 + dx - r, 0.09)], A.rgba(GOLD))
    return im


if __name__ == "__main__":
    A.begin("chairs", "chair-tier-10-v1")
    A.atlas({"X0": ((214, 60, 0), (255, 170, 36)),           # LAVA      molten orange (the desk's)
             "X1": ((255, 176, 40), (255, 250, 206)),        # HOT       the yellow-white cores
             "X2": ((9, 8, 18), (58, 48, 96)),               # OBSIDIAN  black glass, violet where it catches light
             "X3": ((24, 20, 26), (92, 80, 88)),             # BASALT    the rock
             "X4": ((46, 18, 14), (132, 62, 40)),            # CRUST     rock that has been hot: red-brown
             "X5": ((50, 46, 54), (128, 118, 124)),          # ASH       paler rock for tops
             "X6": ((74, 6, 10), (206, 34, 22))})            # EMBER     the cushions' red
    A.save("flame", flame())
