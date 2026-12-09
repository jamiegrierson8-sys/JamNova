# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Real or Cake, the hamburger: its swatch atlas. Everything else on it is painted by position (`cake_burger.paint`).

    cd pipeline/blender/builds && uv run -q cake_burger_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("cakes", "cake-burger-v1")
    A.atlas({"X0": ((150, 84, 24), (240, 190, 100)),        # BUN
             "X1": ((226, 190, 100), (255, 232, 150))})     # SPONGE
