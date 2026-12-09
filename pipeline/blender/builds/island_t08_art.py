# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Island tier 8, the waterfall island: its swatch atlas, the tier's shared cells (see counter_t08_art.py).

    cd pipeline/blender/builds && uv run -q island_t08_art.py
"""
import props_artlib as A
from counter_t08_art import CELLS

if __name__ == "__main__":
    A.begin("counters", "island-tier-08-v1")
    A.atlas(CELLS)
