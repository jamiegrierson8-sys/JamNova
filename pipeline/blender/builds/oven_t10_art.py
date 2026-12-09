# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Kitchen tier 10, "Cosmic": the swatch atlas all four assets share (everything else is painted by position).

    cd pipeline/blender/builds && uv run -q oven_t10_art.py

The fridge, counter set and island import PALETTE from here, so the four stay one kitchen.
"""
import props_artlib as A

PALETTE = {"X0": ((5, 8, 28), (27, 42, 108)),            # INDIGO   midnight enamel (blue, not violet)
           "X1": ((96, 54, 6), (255, 214, 104)),          # GOLDC    polished gold (painted by what it mirrors)
           "X2": ((5, 7, 18), (30, 38, 74)),              # NIGHT    polished night stone: worktops, the hob
           "X3": ((255, 150, 36), (255, 244, 196)),       # FIRE     star-fire: what is lit, amber to gold-white
           "X4": ((58, 20, 6), (214, 112, 34)),           # EMBER    the oven's chamber, lit by its sun
           "X5": ((176, 220, 255), (244, 252, 255)),      # ICE      the fridge's cold light
           "X6": ((132, 160, 208), (232, 242, 255)),      # LINER    the fridge's inside
           "X7": ((186, 180, 160), (252, 248, 230)),      # MOON     pearl: moons, the prep slab
           "X8": ((22, 104, 116), (120, 220, 208)),       # TEAL     a planet
           "X9": ((164, 62, 34), (250, 150, 98)),         # CORAL    a planet
           "X10": ((92, 136, 196), (214, 236, 255)),      # GLASS    shelves, jars
           "X11": ((20, 20, 30), (88, 86, 108)),          # METEOR   meteorite rock
           "X12": ((3, 4, 10), (18, 22, 42))}             # SHADOW   plinths, recesses

if __name__ == "__main__":
    A.begin("ovens", "oven-tier-10-v1")
    A.atlas(PALETTE)
