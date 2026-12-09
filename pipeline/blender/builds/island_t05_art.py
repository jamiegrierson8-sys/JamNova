# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Island tier 5, the creator's island and overhead rig: its swatch atlas (everything else is painted by position).

    cd pipeline/blender/builds && uv run -q island_t05_art.py
"""
import props_artlib as A
from counter_t05_art import PALETTE

if __name__ == "__main__":
    A.begin("counters", "island-tier-05-v1")
    A.atlas({"X0": PALETTE["TEAL"], "X1": PALETTE["BLOCK"], "X2": PALETTE["COPPER"], "X3": PALETTE["CREAM"], "X4": PALETTE["DARK"], "X5": PALETTE["LED"],
             "X6": ((160, 28, 22), (240, 92, 62)),          # RED      tomatoes
             "X7": ((204, 150, 30), (250, 212, 84)),        # MUSTARD  a cookbook
             "X8": ((150, 56, 40), (228, 120, 92)),         # BRICK    a cookbook
             "X9": ((40, 104, 52), (136, 200, 108)),        # GREEN    the tomatoes' stalks
             "X10": ((96, 102, 110), (226, 230, 236))})     # BLADE    the knife
