# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Island tier 2, the flat-pack breakfast bar: the swatch atlas.

    cd pipeline/blender/builds && uv run -q island_t02_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("counters", "island-tier-02-v1")
    A.atlas({"X0": ((172, 174, 180), (244, 246, 248)),      # CARCASS  white flat-pack board (the counters')
             "X1": ((178, 184, 194), (252, 253, 254)),      # DOOR     the slab doors
             "X2": ((92, 98, 108), (164, 170, 180)),        # LAM      grey laminate
             "X3": ((14, 104, 106), (84, 198, 194)),        # TEAL     the hand towel
             "X4": ((60, 64, 72), (128, 134, 144)),         # PLINTH   the grey kickboard
             "X5": ((34, 96, 40), (104, 176, 78))})        # GREEN    basil
