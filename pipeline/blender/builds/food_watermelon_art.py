# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The watermelon: its swatch atlas. Everything else on it is painted by position (`food_watermelon.paint`).

    cd pipeline/blender/builds && uv run -q food_watermelon_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("foods", "food-watermelon-v1")
    A.atlas({"X0": ((14, 70, 28), (90, 170, 70)),          # SKIN
             "X1": ((200, 30, 44), (255, 110, 110)),          # FLESH
             "X2": ((80, 70, 30), (150, 130, 60))})         # STEM
