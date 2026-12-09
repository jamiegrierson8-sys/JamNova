# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Recording-room furnishings, the floor pieces: the swatch atlas.

    cd pipeline/blender/builds && uv run -q room_rec_floor_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("furnishings", "room-recording-floor-v1")
    A.atlas({"X0": ((196, 178, 140), (250, 240, 214)),      # CREAM    the rug's ground, the pot, a box
             "X1": ((200, 196, 186), (252, 250, 244)),      # WHITE    bedding, the bookcase's back, the bedside table
             "X2": ((146, 94, 44), (236, 182, 108)),        # HONEY    honey oak, the house's timber
             "X3": ((18, 78, 86), (84, 170, 172)),          # TEAL     the quilt, the headboard pad, a drawer
             "X4": ((156, 46, 38), (240, 110, 84)),         # CORAL    the bean bag, accents
             "X5": ((172, 116, 22), (244, 196, 76)),        # MUSTARD  the throw, a cushion
             "X6": ((34, 98, 52), (128, 194, 92)),          # LEAF     plants
             "X7": ((150, 80, 50), (222, 138, 92)),         # TERRA    a small pot
             "X8": ((38, 40, 46), (100, 104, 112)),         # CHAR     the lamp's metal, the rug's underside
             "X9": ((232, 150, 62), (255, 238, 178)),       # WARM     lamp shades, painted lit
             "X10": ((52, 38, 30), (120, 90, 66)),          # SOIL     soil, the plant's trunk
             "X11": ((56, 98, 160), (136, 178, 226))})      # BLUE     a few books
