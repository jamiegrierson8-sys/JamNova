# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Recording-room furnishings, the wall pieces: the swatch atlas.

    cd pipeline/blender/builds && uv run -q room_rec_wall_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("furnishings", "room-recording-wall-v1")
    A.atlas({"X0": ((196, 178, 140), (250, 240, 214)),      # CREAM    pots, pads, a flag, the robot
             "X1": ((200, 196, 186), (252, 250, 244)),      # WHITE    the whiteboard, brackets
             "X2": ((146, 94, 44), (236, 182, 108)),        # HONEY    honey oak, the house's timber
             "X3": ((18, 78, 86), (84, 170, 172)),          # TEAL
             "X4": ((156, 46, 38), (240, 110, 84)),         # CORAL
             "X5": ((172, 116, 22), (244, 196, 76)),        # MUSTARD  the curtains, a foam tile, the blob
             "X6": ((34, 98, 52), (128, 194, 92)),          # LEAF     the trailing plant
             "X7": ((38, 40, 46), (112, 116, 124)),         # CHAR     foam, frames, the speaker
             "X8": ((150, 100, 26), (252, 216, 112)),       # GOLDY    the star award
             "X9": ((130, 136, 146), (238, 242, 246))})     # SILVER   the framed award
