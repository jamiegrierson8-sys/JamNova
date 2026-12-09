# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Fridge tier 7, the larder fridge: its swatch atlas (everything else is painted by position).

    cd pipeline/blender/builds && uv run -q fridge_t07_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("fridges", "fridge-tier-07-v1")
    A.atlas({"X0": ((14, 44, 32), (56, 116, 84)),           # GREEN    forest-green paint (the units')
             "X1": ((120, 78, 22), (250, 210, 112)),        # BRASS    latch, hinges, trims; gold capsules
             "X2": ((196, 192, 178), (252, 250, 240)),      # LINER    cream enamel inside
             "X3": ((150, 192, 202), (228, 246, 248)),      # SHELF    glass shelves
             "X4": ((240, 216, 160), (255, 250, 226)),      # LAMP     the lamp
             "X5": ((8, 30, 20), (44, 104, 70)),            # BOTTLE   dark green glass; green capsules
             "X6": ((84, 12, 28), (176, 40, 60)),           # WINE     burgundy capsules
             "X7": ((132, 92, 46), (232, 190, 124)),        # WICKER   the hamper
             "X8": ((150, 138, 118), (232, 222, 200)),      # STONE    the crock
             "X9": ((120, 170, 212), (226, 242, 254)),      # FROST    the ice tray
             "X10": ((8, 20, 15), (36, 62, 48)),            # PLINTH   the kickboard
             "X11": ((204, 196, 172), (252, 247, 230))})    # CREAM    (spare)
