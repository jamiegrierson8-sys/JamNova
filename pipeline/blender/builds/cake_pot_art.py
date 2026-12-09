# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The cake plant pot: its swatch atlas. Everything else on it is painted by position (`cake_pot.paint`).

    cd pipeline/blender/builds && uv run -q cake_pot_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("cakes", "cake-pot-v1")
    A.atlas({"X0": ((150, 66, 36), (225, 125, 75)),         # CLAY
             "X1": ((150, 175, 80), (200, 220, 130)),       # SPONGE  pistachio
             "X2": ((30, 100, 50), (120, 200, 80)),         # PLANT
             "X3": ((215, 60, 130), (255, 180, 215))})      # BLOOM
