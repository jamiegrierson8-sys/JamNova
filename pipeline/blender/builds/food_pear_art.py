# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The pear: its swatch atlas. Everything else on it is painted by position (`food_pear.paint`).

    cd pipeline/blender/builds && uv run -q food_pear_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("foods", "food-pear-v1")
    A.atlas({"X0": ((150, 160, 40), (226, 226, 90)),        # SKIN
             "X1": ((236, 220, 170), (255, 246, 214)),      # FLESH
             "X2": ((60, 40, 20), (120, 84, 40)),           # STEM
             "X3": ((40, 110, 40), (120, 200, 70))})         # LEAF
