# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The tomato: its swatch atlas. Everything else on it is painted by position (`food_tomato.paint`).

    cd pipeline/blender/builds && uv run -q food_tomato_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("foods", "food-tomato-v1")
    A.atlas({"X0": ((150, 14, 10), (240, 60, 40)),          # SKIN
             "X1": ((220, 90, 60), (250, 150, 110)),        # FLESH
             "X2": ((40, 100, 30), (110, 190, 60)),         # CALYX
             "X3": ((70, 90, 30), (150, 170, 60))})         # STEM
