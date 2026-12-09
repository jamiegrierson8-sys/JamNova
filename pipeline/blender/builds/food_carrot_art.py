# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The carrot: its swatch atlas. Everything else on it is painted by position (`food_carrot.paint`).

    cd pipeline/blender/builds && uv run -q food_carrot_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("foods", "food-carrot-v1")
    A.atlas({"X0": ((210, 96, 10), (255, 150, 40)),         # SKIN
             "X1": ((240, 130, 30), (255, 190, 80)),        # FLESH
             "X2": ((50, 120, 30), (120, 200, 60)),         # STALK
             "X3": ((40, 100, 30), (100, 180, 60))})         # FROND
