# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Counter set tier 8, the penthouse kitchen's units: the swatch atlas (everything else is painted by position).

The four tier 8 kitchen assets share these cells (`CELLS`), so one set of painting helpers serves them all.

    cd pipeline/blender/builds && uv run -q counter_t08_art.py
"""
import props_artlib as A

CELLS = {"X0": ((8, 8, 11), (46, 46, 54)),              # MARBLE   black marble (its veins are painted)
         "X1": ((68, 40, 25), (152, 98, 62)),           # WALNUT   walnut, fluted fronts
         "X2": ((176, 120, 36), (255, 216, 112)),       # GOLD     polished gold (its reflections are painted)
         "X3": ((36, 24, 14), (120, 90, 58)),           # BRONZE   bronze glass
         "X4": ((10, 10, 12), (50, 50, 56)),            # BLK      satin black: plinths, the hob
         "X5": ((255, 186, 92), (255, 238, 196)),       # LIGHT    the warm light lines
         "X6": ((198, 192, 178), (250, 246, 236)),      # CREAM    white marble, china, the fridge's liner
         "X7": ((26, 23, 22), (96, 88, 84)),            # CAVITY   the oven's inside
         "X8": ((8, 26, 18), (44, 86, 60)),             # BOTTLE   dark green glass
         "X9": ((150, 74, 16), (240, 166, 64)),         # AMBER    spirits, the back-lit onyx
         "X10": ((200, 120, 40), (255, 226, 170)),      # DISPLAY  the oven's clock
         "X11": ((206, 212, 224), (255, 253, 252)),     # PETAL    orchids, ice, crystal
         "X12": ((32, 80, 44), (104, 164, 92)),         # GREEN    stems and leaves
         "X13": ((84, 12, 22), (172, 40, 50))}          # WINE     a burgundy accent

if __name__ == "__main__":
    A.begin("counters", "counter-tier-08-v1")
    A.atlas(CELLS)
