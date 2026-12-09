# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The cake mug: its swatch atlas. Everything else on it is painted by position (`cake_mug.paint`).

    cd pipeline/blender/builds && uv run -q cake_mug_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("cakes", "cake-mug-v1")
    A.atlas({"X0": ((8, 92, 115), (18, 143, 153)),          # GLAZE
             "X1": ((70, 38, 20), (120, 70, 40)),           # SPONGE  chocolate
             "X2": ((117, 64, 28), (178, 115, 61)),         # COFFEE
             "X3": ((230, 214, 180), (255, 244, 216))})     # CREAM
