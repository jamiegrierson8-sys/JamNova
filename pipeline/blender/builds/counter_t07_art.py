# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Counter set tier 7, the artisan kitchen's units: its swatch atlas (everything else is painted by position).

    cd pipeline/blender/builds && uv run -q counter_t07_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("counters", "counter-tier-07-v1")
    A.atlas({"X0": ((14, 44, 32), (56, 116, 84)),           # GREEN    forest-green paint
             "X1": ((196, 196, 194), (252, 252, 250)),      # MARBLE   white marble
             "X2": ((120, 78, 22), (250, 210, 112)),        # BRASS    rails, knobs, pulls, the tap
             "X3": ((204, 194, 166), (250, 244, 222)),      # TILE     cream glazed bricks, a cream jar
             "X4": ((204, 204, 198), (253, 252, 248)),      # CERAMIC  the sink, plates
             "X5": ((140, 62, 34), (246, 150, 100)),        # COPPER   pans, the stockpot; terracotta at its dark end
             "X6": ((8, 20, 15), (36, 62, 48)),             # PLINTH   the kickboard
             "X7": ((150, 138, 118), (232, 222, 200)),      # STONE    stoneware
             "X8": ((188, 182, 166), (250, 246, 234)),      # LINEN    folded cloths
             "X9": ((36, 92, 40), (132, 190, 96)),          # HERB     the herbs, a book
             "X10": ((14, 14, 16), (72, 72, 78)),           # IRON     brackets, pan handles
             "X11": ((70, 42, 24), (170, 116, 72))})        # WALNUT   the end-grain block
