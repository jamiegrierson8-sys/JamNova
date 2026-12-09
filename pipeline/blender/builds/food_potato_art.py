# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The potato: its swatch atlas. Everything else on it is painted by position (`food_potato.paint`).

    cd pipeline/blender/builds && uv run -q food_potato_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("foods", "food-potato-v1")
    A.atlas({"X0": ((150, 110, 60), (215, 175, 115)),          # the skin
             "X1": ((235, 220, 150), (255, 245, 200)),          # the flesh
             "X2": ((170, 110, 160), (235, 220, 190))})        # sprout / leaf
