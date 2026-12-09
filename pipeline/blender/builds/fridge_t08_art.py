# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Fridge tier 8, the bronze-glass column: its swatch atlas, the tier's shared cells (see counter_t08_art.py).

    cd pipeline/blender/builds && uv run -q fridge_t08_art.py
"""
import props_artlib as A
from counter_t08_art import CELLS

if __name__ == "__main__":
    A.begin("fridges", "fridge-tier-08-v1")
    A.atlas(CELLS)
