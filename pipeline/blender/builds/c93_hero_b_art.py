# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Hero B (C93), the mustard tub chair: its swatch atlas.

    cd pipeline/blender/builds && uv run -q c93_hero_b_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("c93-heroes", "c93-hero-b-tubchair-v1")
    A.atlas({"X0": ((104, 52, 8), (214, 150, 36)),           # VELVET  mustard: deep, its light kept for the sheen
             "X1": ((40, 22, 14), (122, 76, 46)),            # WALNUT  the legs
             "X2": ((140, 96, 28), (250, 214, 122))})        # BRASS   the shoes
