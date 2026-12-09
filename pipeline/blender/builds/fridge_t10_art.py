# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Fridge tier 10, the nebula vault: its swatch atlas, the tier's shared palette (see oven_t10_art.py).

    cd pipeline/blender/builds && uv run -q fridge_t10_art.py
"""
import props_artlib as A
from oven_t10_art import PALETTE

if __name__ == "__main__":
    A.begin("fridges", "fridge-tier-10-v1")
    A.atlas(PALETTE)
