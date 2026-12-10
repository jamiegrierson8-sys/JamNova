# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Desk tier 2, fourth version (C87), the flat-pack desk built properly: its swatch atlas and pictures.

    cd pipeline/blender/builds && uv run -q desk_t02_v4_art.py
"""
import props_artlib as A

BLUE, YELLOW, INK, PAPER = (40, 104, 232), (255, 196, 36), (34, 38, 52), (244, 246, 252)


def screen(w=448, h=268):
    """An invented video editor in the pair's colours: a preview, a bin of clips, tracks, a play head."""
    view = A.landscape(200, 120, sky=((52, 120, 240), (150, 206, 255)), sun=(255, 226, 110), far=(40, 96, 210), near=(26, 62, 160), ground=(255, 190, 40))
    return A.timeline(w, h, bg=((58, 64, 84), (36, 40, 54)), a=YELLOW, b=(70, 140, 255), c=PAPER, panel=(26, 29, 40), picture=view, seed=4)


def keys(w=420, h=150):
    """Light grey keys; escape, enter and the arrows in yellow."""
    arrows = [(4, 12), (5, 6), (5, 7), (5, 8)]
    return A.keys(w, h, layout="75", cap=((176, 182, 196), (236, 239, 246)), gap=(96, 102, 118), legend=(120, 128, 146), accent=YELLOW,
                  accents=[(0, 0), (3, 12)] + arrows, key_gap=0.12)


if __name__ == "__main__":
    A.begin("desks", "desk-tier-02-v4")
    A.atlas({"X0": ((14, 52, 168), (48, 118, 246)),          # BLUE    the powder-coated frame and the pedestal
             "X1": ((232, 150, 8), (255, 212, 56)),          # YELLOW  the handles, the mat
             "X2": ((180, 114, 58), (238, 184, 118)),        # BIRCH   the top
             "X3": ((160, 168, 184), (242, 244, 250))})      # GREY    keyboard, mouse, bolt heads
    A.save("screen", screen())
    A.save("keys", keys())
