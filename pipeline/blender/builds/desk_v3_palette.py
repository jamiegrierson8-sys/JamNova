"""The cells of the desks' swatch atlases (third version of the desks, C72): which cell is which, and
the colours every desk shares. Plain Python, read by both sides, as `pc_v3_palette` is.

An atlas is 8 cells across and 4 up; a cell runs from its dark colour at the bottom to its light
colour at the top. The named cells are the same on every desk unless its art script repaints them;
X0 .. X17 are free, and each desk gives them its own colours and names.
"""
GRID = (8, 4)
FREE = 18
_ROWS = [["BLACK", "GRAPHITE", "GUNMETAL", "STEEL", "ALU", "WHITE", "RUBBER", "FELT"],
         ["GOLD", "PINE", "OAK", "WALNUT", "BEIGE", "X0", "X1", "X2"],
         ["X3", "X4", "X5", "X6", "X7", "X8", "X9", "X10"],
         ["X11", "X12", "DARK", "X13", "X14", "X15", "X16", "X17"]]      # DARK is where the kit's pockets look for it
CELL = {name: (col, row) for row, names in enumerate(_ROWS) for col, name in enumerate(names)}

COMMON = {                                   # (dark, light), as they should look
    "BLACK": ((12, 12, 16), (50, 50, 58)),
    "GRAPHITE": ((28, 30, 38), (84, 88, 102)),
    "GUNMETAL": ((46, 50, 62), (122, 128, 146)),
    "STEEL": ((86, 92, 106), (198, 204, 216)),
    "ALU": ((138, 144, 158), (238, 242, 248)),
    "WHITE": ((170, 178, 198), (252, 252, 255)),
    "RUBBER": ((14, 14, 16), (42, 42, 46)),
    "FELT": ((18, 20, 30), (56, 60, 78)),
    "GOLD": ((150, 92, 18), (255, 214, 96)),
    "PINE": ((172, 112, 52), (248, 204, 128)),
    "OAK": ((140, 94, 50), (224, 174, 110)),
    "WALNUT": ((58, 32, 22), (148, 90, 54)),
    "BEIGE": ((164, 150, 122), (240, 232, 208)),
    "DARK": ((3, 3, 6), (18, 18, 26)),
}
SPARE = ((96, 96, 96), (160, 160, 160))

# Keyboards: key widths in units, back row first; a negative width is a space. Read by the art
# (which draws the keys) and by the geometry (which makes a bar for each run of keys).
LAYOUTS = {
    "60": [[1] * 13 + [2], [1.5] + [1] * 12 + [1.5], [1.75] + [1] * 11 + [2.25], [2.25] + [1] * 10 + [2.75], [1.25, 1.25, 1.25, 6.25, 1.25, 1.25, 1.25, 1.25]],
    "75": [[1] * 15, [1] * 13 + [2], [1.5] + [1] * 12 + [1.5], [1.75] + [1] * 11 + [2.25], [2.25] + [1] * 10 + [1.75, 1], [1.25, 1.25, 1.25, 6.25, 1, 1, 1, 1, 1]],
    "tkl": [[1, -1, 1, 1, 1, 1, -0.5, 1, 1, 1, 1, -0.5, 1, 1, 1, 1, -0.25, 1, 1, 1], [1] * 13 + [2, -0.25, 1, 1, 1], [1.5] + [1] * 12 + [1.5, -0.25, 1, 1, 1],
            [1.75] + [1] * 11 + [2.25, -3.25], [2.25] + [1] * 10 + [2.75, -1.25, 1, -1], [1.25, 1.25, 1.25, 6.25, 1.25, 1.25, 1.25, 1.25, -0.25, 1, 1, 1]],
}
LAYOUTS["full"] = [row + extra for row, extra in zip(LAYOUTS["tkl"], ([-0.25, 1, 1, 1, 1], [-0.25, 1, 1, 1, 1], [-0.25, 1, 1, 1, 1], [-0.25, 1, 1, 1, 1], [-0.25, 1, 1, 1, 1], [-0.25, 2, 1, 1]))]
