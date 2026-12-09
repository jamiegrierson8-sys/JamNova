# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Real or Cake, the controller: its swatch atlas. Everything else on it is painted by position (`cake_controller.paint`).

    cd pipeline/blender/builds && uv run -q cake_controller_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("cakes", "cake-controller-v1")
    A.atlas({"X0": ((14, 50, 150), (60, 130, 255)),        # the outside
             "X1": ((150, 16, 24), (220, 60, 60)),        # the sponge
             "X2": ((16, 16, 20), (70, 72, 84))})       # the small parts
