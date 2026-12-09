# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Camera stand tier 9, the hazard rig: its swatch atlas (signs, stripes and the dial are painted by position).

    cd pipeline/blender/builds && uv run -q stand_t09_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("stands", "camera-stand-09-v1")
    A.atlas({"X0": ((176, 118, 6), (255, 208, 36)),         # HAZ     hazard yellow: the barrel
             "X1": ((92, 226, 0), (192, 255, 52)),          # TOXIC   the lit fluid (the camera's own green)
             "X2": ((66, 58, 54), (176, 162, 148)),         # IRON    worn plate, as the camera's
             "X3": ((38, 42, 56), (118, 128, 150)),         # LEAD    the collars
             "X4": ((136, 66, 34), (244, 152, 96)),         # COPPER  fittings
             "X5": ((196, 40, 8), (255, 176, 60)),          # HOT     the beacon
             "X6": ((196, 190, 170), (250, 248, 234)),      # DIAL    the gauge's face
             "X7": ((150, 226, 120), (226, 255, 206))})     # HOSE    the hose's sleeve, pale against the fluid inside it
