# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The cucumber: its swatch atlas. Everything else on it is painted by position (`food_cucumber.paint`).

    cd pipeline/blender/builds && uv run -q food_cucumber_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("foods", "food-cucumber-v1")
    A.atlas({"X0": ((20, 80, 26), (90, 170, 60)),          # SKIN
             "X1": ((190, 220, 140), (235, 250, 190)),          # FLESH
             "X2": ((80, 70, 30), (150, 130, 60))})         # STEM
