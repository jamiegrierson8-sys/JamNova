# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The swatches of the converted garage's door, v2 (C84, stripped back): warm pine, the leaf's calm
light warm grey, dark-grey steel, black rubber, the opener's warm light grey, the red release cord,
paper (the opener's lens), sky, galvanised plate. No pictures: the note and the cardboard are gone."""
import props_artlib as A


if __name__ == "__main__":
    A.begin("garage-room", "garage-door-v2")
    A.atlas({
        "X0": ((150, 92, 46), (222, 154, 88)),        # warm pine (#C98A4B)
        "X1": ((150, 146, 138), (208, 204, 194)),     # the leaf: calm light warm grey
        "X2": ((48, 52, 62), (98, 104, 120)),         # dark-grey steel (#4A4F5C)
        "X3": ((28, 28, 32), (62, 62, 68)),           # rubber
        "X4": ((128, 122, 114), (192, 186, 176)),     # the opener's warm light-grey plastic
        "X5": ((176, 44, 34), (244, 96, 76)),         # the red release (#E0473A)
        "X8": ((218, 214, 204), (250, 248, 242)),     # paper, the opener's lens
        "X9": ((120, 170, 216), (204, 232, 250)),     # sky in the windows
        "X11": ((84, 90, 102), (150, 156, 170)),      # galvanised plate: brackets, straps, bolts
    })
