# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The strawberry: its swatch atlas. Everything else on it is painted by position (`food_strawberry.paint`).

    cd pipeline/blender/builds && uv run -q food_strawberry_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("foods", "food-strawberry-v1")
    A.atlas({"X0": ((170, 10, 24), (245, 60, 60)),          # the skin
             "X1": ((240, 150, 150), (255, 230, 225)),          # the flesh
             "X2": ((40, 110, 36), (130, 200, 70))})        # sprout / leaf
