# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Fridge tier 3, the bullet fridge: its swatch atlas (everything else is painted by position).

    cd pipeline/blender/builds && uv run -q fridge_t03_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("fridges", "fridge-tier-03-v1")
    A.atlas({"X0": ((96, 168, 150), (188, 236, 218)),       # MINT     the enamel (the cooker's)
             "X1": ((186, 198, 206), (250, 252, 252)),      # LINER    the white inside
             "X2": ((236, 170, 70), (255, 240, 190)),       # BULB     the lamp
             "X3": ((150, 14, 30), (240, 56, 62)),          # CHERRY   the grip, the badge's star, bottle caps
             "X4": ((116, 168, 212), (224, 242, 254)),      # ICE      the ice tray, frost
             "X5": ((150, 196, 180), (230, 248, 238)),      # CRISPER  the salad drawer's pale green
             "X6": ((208, 204, 190), (252, 250, 240)),      # MILK     milk bottles, the checker's white
             "X7": ((212, 152, 24), (252, 210, 70))})       # MUSTARD  a squeeze bottle
