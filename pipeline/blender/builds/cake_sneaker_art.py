# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Real or Cake, the sneaker: its swatch atlas. Everything else on it is painted by position (`cake_sneaker.paint`).

    cd pipeline/blender/builds && uv run -q cake_sneaker_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("cakes", "cake-sneaker-v1")
    A.atlas({"X0": ((150, 16, 24), (240, 60, 50)),        # the outside
             "X1": ((226, 200, 150), (255, 240, 200)),        # the sponge
             "X2": ((16, 16, 20), (70, 72, 84)),        # the dark parts
             "X3": ((150, 154, 164), (230, 232, 238))})       # the silver parts
