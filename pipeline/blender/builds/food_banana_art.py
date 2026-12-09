# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The banana: its swatch atlas. Everything else on it is painted by position (`food_banana.paint`).

    cd pipeline/blender/builds && uv run -q food_banana_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("foods", "food-banana-v1")
    A.atlas({"X0": ((214, 160, 20), (255, 224, 70)),        # PEEL
             "X1": ((236, 220, 170), (255, 246, 214)),      # FLESH
             "X2": ((60, 40, 20), (120, 84, 40)),           # TIP    the brown ends
             "X3": ((120, 150, 40), (190, 200, 70))})       # GREEN  the neck
