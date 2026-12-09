# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Oven tier 5, the creator's range: its swatch atlas (everything else is painted by position).

    cd pipeline/blender/builds && uv run -q oven_t05_art.py
"""
import props_artlib as A
from counter_t05_art import PALETTE

if __name__ == "__main__":
    A.begin("ovens", "oven-tier-05-v1")
    A.atlas({"X0": PALETTE["TEAL"], "X1": PALETTE["BLOCK"], "X2": PALETTE["COPPER"], "X3": PALETTE["CREAM"], "X4": PALETTE["DARK"], "X5": PALETTE["LED"],
             "X6": ((22, 18, 16), (84, 72, 64)),            # CAVITY   warm black oven enamel
             "X7": ((14, 12, 10), (96, 80, 66)),            # WINDOW   the door's dark glass
             "X8": ((150, 30, 24), (236, 84, 60)),          # RED      the gauge's needle
             "X9": ((34, 36, 40), (150, 154, 160))})        # PLATE    the hob's dark steel, the rack's wire
