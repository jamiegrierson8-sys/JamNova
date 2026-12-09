# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The orange: its swatch atlas. Everything else on it is painted by position (`food_orange.paint`).

    cd pipeline/blender/builds && uv run -q food_orange_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("foods", "food-orange-v1")
    A.atlas({"X0": ((200, 90, 10), (255, 160, 40)),         # PEEL
             "X1": ((240, 150, 30), (255, 210, 110)),       # FLESH
             "X2": ((70, 90, 30), (120, 140, 50)),          # STEM
             "X3": ((40, 110, 40), (120, 200, 70))})        # LEAF
