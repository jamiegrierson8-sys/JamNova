# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Oven tier 1, the hand-me-down cooker: its swatch atlas (everything else is painted by position).

    cd pipeline/blender/builds && uv run -q oven_t01_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("ovens", "oven-tier-01-v1")
    A.atlas({"X0": ((186, 168, 128), (252, 242, 214)),      # CREAM   the enamel
             "X1": ((14, 18, 30), (64, 74, 104)),           # CAVITY  dark blue oven enamel
             "X2": ((26, 24, 24), (96, 90, 86)),            # COIL    the rings and the hob
             "X3": ((150, 20, 16), (255, 96, 60)),          # LAMP    the red indicator
             "X4": ((236, 170, 70), (255, 240, 190)),       # BULB    the oven's light
             "X5": ((10, 14, 22), (70, 96, 120))})          # WINDOW  the door's dark glass
