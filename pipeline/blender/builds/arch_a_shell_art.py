# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The swatches of architectural study A, "The Clubhouse" (C82), shell: orange-honey timber,
deep teal boards, mustard trim, tomato red, charcoal iron, the floor's warm planks, the dark core
seen between boards, sky, bare patch wood."""
import props_artlib as A

CELLS = {
    "X0": ((150, 62, 14), (255, 172, 66)),         # orange-honey timber (#E3872B in the middle)
    "X1": ((6, 44, 54), (40, 150, 156)),           # deep teal boards (#167780 mid; nearly #0A3D47 at the floor)
    "X2": ((178, 108, 10), (255, 212, 76)),        # mustard trim (#EBB327)
    "X3": ((150, 28, 20), (255, 108, 74)),         # tomato red (#E5432F)
    "X4": ((22, 22, 28), (88, 88, 100)),           # charcoal iron (#34343D)
    "X5": ((84, 46, 22), (214, 146, 84)),          # the floor's honey-brown planks (#9C6434 in the middle), a step below the timber
    "X6": ((8, 22, 28), (26, 52, 58)),             # the dark core between boards
    "X7": ((88, 168, 224), (226, 246, 255)),       # sky in the glass
    "X8": ((168, 120, 70), (238, 198, 140)),       # bare patch wood, never painted
    "X9": ((10, 52, 64), (52, 122, 136)),          # roof boards, a cooler teal
}

if __name__ == "__main__":
    A.begin("arch-study", "arch-a-shell-v1")
    A.atlas(CELLS)
