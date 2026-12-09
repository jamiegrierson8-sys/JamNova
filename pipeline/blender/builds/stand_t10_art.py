# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Camera stand tier 10, the anti-gravity gimbal: its swatch atlas (the camera's own colours).

    cd pipeline/blender/builds && uv run -q stand_t10_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("stands", "camera-stand-10-v1")
    A.atlas({"X0": ((150, 164, 200), (246, 249, 255)),      # SHELL   white ceramic, cool in its shadow
             "X1": ((14, 22, 34), (62, 84, 104)),           # SLATE   the chassis: a blue slate
             "X2": ((0, 190, 255), (120, 240, 255)),        # SKY     light
             "X3": ((232, 150, 0), (255, 214, 40)),         # YELLOW  frames, as on the camera
             "X4": ((4, 8, 24), (24, 40, 92))})             # DEEP    dark glass
