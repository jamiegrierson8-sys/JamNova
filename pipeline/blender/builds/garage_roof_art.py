# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The swatches of the converted garage's roof (C83): warm pine, pale plywood, dark grey felt, white
trim, the batten's white steel, chain, the flex, and the diffuser's cool white."""
import props_artlib as A

if __name__ == "__main__":
    A.begin("garage-room", "garage-roof-v1")
    A.atlas({
        "X0": ((168, 108, 54), (214, 150, 86)),      # warm pine (#C98A4B)
        "X1": ((190, 150, 98), (228, 192, 136)),     # plywood (#D9B27A)
        "X2": ((56, 58, 66), (92, 94, 104)),         # dark grey felt
        "X3": ((214, 208, 194), (246, 242, 232)),    # white trim
        "X4": ((214, 212, 206), (246, 246, 242)),    # the batten's white steel
        "X5": ((120, 122, 128), (186, 188, 194)),    # chain and staples
        "X6": ((200, 198, 190), (240, 238, 232)),    # the flex
        "X7": ((220, 236, 255), (240, 248, 255)),    # the diffuser
    })
