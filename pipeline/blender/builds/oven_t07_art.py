# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Oven tier 7, the cast-iron range: its swatch atlas (everything else is painted by position).

    cd pipeline/blender/builds && uv run -q oven_t07_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("ovens", "oven-tier-07-v1")
    A.atlas({"X0": ((13, 14, 17), (84, 86, 96)),            # IRON     black cast iron
             "X1": ((120, 78, 22), (250, 210, 112)),        # BRASS    the rail, straps, rings, knobs
             "X2": ((96, 94, 88), (206, 204, 196)),         # ENAMEL   the oven's pale grey enamel
             "X3": ((200, 60, 10), (255, 214, 110)),        # EMBER    the fire behind the mica
             "X4": ((204, 194, 166), (250, 244, 222)),      # TILE     (spare: the tiles are painted by position)
             "X5": ((140, 62, 34), (246, 150, 100)),        # COPPER   the kettle
             "X6": ((204, 196, 172), (252, 247, 230)),      # CREAM    the enamel fascia, the dial, the tiles
             "X7": ((150, 20, 22), (232, 60, 50)),          # RED      the thermometer's needle
             "X8": ((120, 122, 128), (236, 238, 242))})     # WIRE     the rack, the coiled grip
