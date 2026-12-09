# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The vlogging room's furnishings, the floor set: its swatch atlas. Everything drawn on the pieces
(stripes, labels, pictures, print) is painted by position in `room_vlog_floor.paint`.

    cd pipeline/blender/builds && uv run -q room_vlog_floor_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("furnishings", "room-vlog-floor-v1")
    A.atlas({"X0": ((22, 62, 168), (84, 150, 255)),         # BLUE    the backdrop paper: the room's one saturated accent
             "X1": ((176, 58, 46), (252, 124, 98)),         # CORAL
             "X2": ((198, 138, 26), (255, 216, 96)),        # YELLOW  warm yellow
             "X3": ((204, 196, 182), (253, 249, 240)),      # CREAM   white things
             "X4": ((170, 132, 84), (242, 214, 164)),       # BIRCH
             "X5": ((98, 130, 100), (188, 214, 186)),       # SAGE
             "X6": ((146, 106, 64), (216, 178, 130)),       # KRAFT   cardboard
             "X7": ((246, 216, 150), (255, 252, 234)),      # WARM    lit diffusers
             "X8": ((70, 76, 88), (198, 204, 214)),         # METAL   stands
             "X9": ((30, 88, 56), (124, 196, 112)),         # FOREST  leaves, deep green
             "X10": ((150, 78, 48), (228, 144, 100)),       # TERRA   pots
             "X11": ((190, 40, 84), (255, 150, 176))})      # PINK    the sign's light on its board
