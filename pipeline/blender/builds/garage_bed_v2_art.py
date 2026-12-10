# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The swatches of the garage bed, second version (C84): pallet pine, a warm-white mattress, the
tomato-red duvet, a white pillow and one cardboard box. Nothing printed: the box has no label."""
import props_artlib as A


if __name__ == "__main__":
    A.begin("garage-room", "garage-bed-v2")
    A.atlas({
        "X0": ((172, 112, 58), (222, 160, 94)),       # pallet pine (#C98A4B)
        "X1": ((204, 198, 186), (246, 242, 232)),     # the mattress: warm white (#F2EEE4)
        "X2": ((140, 34, 30), (222, 70, 56)),         # the duvet: tomato red (#E0473A)
        "X3": ((214, 210, 200), (252, 250, 245)),     # the pillow: white
        "X4": ((160, 120, 72), (214, 172, 112)),      # the box: cardboard tan (#C49A62)
    })
