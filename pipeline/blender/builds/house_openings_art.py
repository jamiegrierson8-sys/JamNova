# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The swatches of the house openings kit (C77): white trim, honey timber, the coral door, brass,
dark iron, lamp light, pale glass, stone, coir, and the flower box's greens and petals."""
import props_artlib as A

if __name__ == "__main__":
    A.begin("house", "house-openings-v1")
    A.atlas({
        "X0": ((205, 198, 186), (250, 247, 240)),      # white trim (#F7F3EA where the light falls)
        "X1": ((150, 96, 46), (222, 166, 100)),        # honey timber (#C98E4E)
        "X2": ((150, 48, 38), (240, 104, 80)),         # the coral door (#D9523F)
        "X3": ((140, 96, 36), (240, 200, 112)),        # brass
        "X4": ((28, 28, 34), (84, 84, 96)),            # dark iron
        "X5": ((255, 176, 76), (255, 238, 176)),       # lamp light
        "X6": ((172, 204, 224), (228, 241, 249)),      # window glass
        "X7": ((122, 116, 108), (180, 174, 164)),      # warm grey stone (#9A948C)
        "X8": ((148, 110, 64), (208, 170, 114)),       # coir
        "X9": ((46, 98, 52), (122, 178, 84)),          # leaves
        "X10": ((208, 66, 56), (252, 132, 108)),       # coral petals
        "X11": ((230, 178, 52), (253, 228, 124)),      # butter petals
        "X12": ((224, 220, 212), (255, 252, 246)),     # white petals
        "X13": ((54, 40, 32), (98, 74, 56)),           # soil
        "X14": ((196, 110, 40), (236, 150, 60)),       # a flower's orange eye
    })
