"""The cells of the PCs' swatch atlases (third version of the PCs, C69): which cell is which, and the
colours every PC shares. Plain Python, read by both sides: the build scripts in Blender (which map
parts to cells) and the art scripts outside it (which paint each PC's atlas).

An atlas is 8 cells across and 4 up; a cell runs from its dark colour at the bottom to its light
colour at the top. The named cells are the same on every PC unless its art script repaints them;
X0 .. X20 are free, and each PC gives them its own colours and names.
"""
GRID = (8, 4)
_ROWS = [["BLACK", "GRAPHITE", "GUNMETAL", "STEEL", "ALU", "WHITE", "RUBBER", "PCB"],
         ["GOLD", "COPPER", "X0", "X1", "X2", "X3", "X4", "X5"],
         ["X6", "X7", "X8", "X9", "X10", "X11", "X12", "X13"],
         ["X14", "X15", "DARK", "X16", "X17", "X18", "X19", "X20"]]      # DARK is where the kit's pockets look for it
CELL = {name: (col, row) for row, names in enumerate(_ROWS) for col, name in enumerate(names)}

COMMON = {                                   # (dark, light), as they should look
    "BLACK": ((12, 12, 16), (50, 50, 58)),
    "GRAPHITE": ((28, 30, 38), (84, 88, 102)),
    "GUNMETAL": ((46, 50, 62), (122, 128, 146)),
    "STEEL": ((86, 92, 106), (198, 204, 216)),
    "ALU": ((138, 144, 158), (238, 242, 248)),
    "WHITE": ((170, 178, 198), (252, 252, 255)),
    "RUBBER": ((14, 14, 16), (42, 42, 46)),
    "PCB": ((10, 13, 20), (34, 42, 56)),
    "GOLD": ((150, 92, 18), (255, 214, 96)),
    "COPPER": ((98, 46, 26), (222, 132, 76)),
    "DARK": ((3, 3, 6), (18, 18, 26)),
}
SPARE = ((96, 96, 96), (160, 160, 160))
