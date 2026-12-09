# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The apple: its swatch atlas. Everything else on it is painted by position (`food_apple.paint`).

    cd pipeline/blender/builds && uv run -q food_apple_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("foods", "food-apple-v1")
    A.atlas({"X0": ((150, 16, 24), (240, 60, 50)),          # RED    the skin
             "X1": ((230, 214, 160), (255, 246, 214)),      # FLESH
             "X2": ((70, 44, 24), (130, 90, 50)),           # STEM
             "X3": ((40, 110, 40), (120, 200, 70))})        # LEAF
