# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The swatches of the converted garage's front wall v2 (C84): plum paper, warm white trim, cream
weatherboard, the slate-blue door, steel fittings, pine threshold."""
import props_artlib as A

if __name__ == "__main__":
    A.begin("garage-room", "garage-front-v2")
    A.atlas({
        "X0": ((80, 56, 81), (100, 72, 101)),        # plum wallpaper (#5C425D)
        "X1": ((214, 208, 194), (246, 242, 232)),    # warm white trim (#F2EEE4)
        "X2": ((196, 186, 160), (232, 222, 198)),    # cream weatherboard outside
        "X3": ((70, 88, 126), (100, 120, 162)),      # slate-blue door (#5A6E9A)
        "X4": ((120, 122, 128), (176, 178, 184)),    # steel hinges and handle
        "X5": ((168, 108, 54), (214, 150, 86)),      # pine threshold (#C98A4B)
    })
