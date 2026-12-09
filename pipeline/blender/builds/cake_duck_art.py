# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Real or Cake, the duck: its swatch atlas. Everything else on it is painted by position (`cake_duck.paint`).

    cd pipeline/blender/builds && uv run -q cake_duck_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("cakes", "cake-duck-v1")
    A.atlas({"X0": ((214, 150, 10), (255, 224, 60)),        # the outside
             "X1": ((150, 170, 70), (200, 220, 120)),        # the sponge
             "X2": ((200, 80, 10), (255, 150, 40))})       # the small parts
