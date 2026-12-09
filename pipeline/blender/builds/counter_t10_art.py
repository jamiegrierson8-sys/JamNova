# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Counter set tier 10, the cosmic kitchen's units: its swatch atlas, the tier's shared palette (see oven_t10_art.py).

    cd pipeline/blender/builds && uv run -q counter_t10_art.py
"""
import props_artlib as A
from oven_t10_art import PALETTE

if __name__ == "__main__":
    A.begin("counters", "counter-tier-10-v1")
    A.atlas(PALETTE)
