# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The swatches of the garage floor things, second version (C84): the slate-blue rug (its lighter
border band is painted), a warm-white plastic basket, a grey hoodie and a white T-shirt."""
import props_artlib as A


if __name__ == "__main__":
    A.begin("garage-room", "garage-floor-v2")
    A.atlas({
        "X0": ((74, 88, 122), (82, 97, 134)),        # the rug: slate blue (#5A6E9A)
        "X1": ((186, 182, 174), (226, 222, 214)),     # the basket: warm-white plastic
        "X2": ((110, 110, 116), (170, 170, 174)),     # the hoodie: grey
        "X3": ((196, 194, 188), (234, 232, 226)),     # the T-shirt: white
    })
