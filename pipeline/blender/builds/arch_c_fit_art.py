# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The swatches of the loft garage fit (experiment C, C82): signal-orange steel, charcoal (window
steel, roll box), light concrete, hazard yellow, the slate duct, daylight panes, the cyan neon,
and black."""
import props_artlib as A

if __name__ == "__main__":
    A.begin("arch-study", "arch-c-fit-v1")
    A.atlas({
        "X0": ((178, 58, 18), (255, 132, 44)),        # signal-orange steel (#F26B1D)
        "X1": ((24, 26, 38), (64, 70, 92)),           # charcoal steel (#2B2F3A)
        "X2": ((104, 116, 132), (176, 186, 198)),     # light cool concrete (copings, sill)
        "X3": ((200, 140, 14), (255, 212, 60)),       # hazard yellow (#F2C230)
        "X4": ((48, 70, 96), (110, 140, 168)),        # the slate duct (#46607A)
        "X5": ((240, 230, 200), (255, 250, 236)),     # daylight panes
        "X6": ((60, 230, 255), (190, 255, 255)),      # cyan neon
        "X7": ((14, 12, 18), (44, 40, 52)),           # black
    })
