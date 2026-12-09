# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Counter set tier 2, the rented flat's kitchen units: the swatch atlas.

    cd pipeline/blender/builds && uv run -q counter_t02_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("counters", "counter-tier-02-v1")
    A.atlas({"X0": ((172, 174, 180), (244, 246, 248)),      # CARCASS  white flat-pack board (the cooker's white, a breath greyer)
             "X1": ((178, 184, 194), (252, 253, 254)),      # DOOR     the slab doors
             "X2": ((92, 98, 108), (164, 170, 180)),        # LAM      grey laminate
             "X3": ((14, 104, 106), (84, 198, 194)),        # TEAL     the crate, a mug, the clock's rim
             "X4": ((196, 198, 198), (250, 251, 250)),      # TILE     white tiles
             "X5": ((60, 64, 72), (128, 134, 144)),         # PLINTH   the grey kickboard
             "X6": ((196, 150, 96), (248, 216, 164))})      # BEECH    the chopping board
