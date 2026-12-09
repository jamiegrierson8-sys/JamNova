# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Island tier 10, the meteorite island: its swatch atlas, the tier's shared palette (see oven_t10_art.py).

    cd pipeline/blender/builds && uv run -q island_t10_art.py
"""
import props_artlib as A
from oven_t10_art import PALETTE

if __name__ == "__main__":
    A.begin("counters", "island-tier-10-v1")
    A.atlas(PALETTE)
