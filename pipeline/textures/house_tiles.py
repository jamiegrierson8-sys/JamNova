# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The creator house's tiling textures (C77): painted, seamless, for Roblox `Texture` instances on plain Parts.

    uv run -q pipeline/textures/house_tiles.py            # writes assets/textures/house-tiles/<name>.png (512 square)

Each tile covers 4 x 4 studs unless said (the builder sets StudsPerTile). Painted the way the props
are: flat calm colour, form told by a soft shadow line and a faint caught edge, a little variation
from piece to piece, no noise. Everything is built on a repeating lattice, so the tiles are seamless.
"""
import os

import numpy as np
from PIL import Image

N = 512
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "textures", "house-tiles")


def grid():
    v, u = np.mgrid[0:N, 0:N]
    return (u + 0.5) / N, (v + 0.5) / N                     # u to the right, v DOWN the image, both 0..1


def noise(cells, seed, octaves=1):
    """Seamless value noise, 0..1."""
    u, v = grid()
    out, amp, total = np.zeros((N, N)), 1.0, 0.0
    for o in range(octaves):
        n = cells * 2 ** o
        r = np.random.default_rng(seed + o).random((n, n))
        x, y = u * n, v * n
        x0, y0 = np.floor(x).astype(int) % n, np.floor(y).astype(int) % n
        fx, fy = x - np.floor(x), y - np.floor(y)
        fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
        x1, y1 = (x0 + 1) % n, (y0 + 1) % n
        out += amp * ((r[y0, x0] * (1 - fx) + r[y0, x1] * fx) * (1 - fy) + (r[y1, x0] * (1 - fx) + r[y1, x1] * fx) * fy)
        total += amp
        amp *= 0.5
    return out / total


def rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=float) / 255


def save(name, img):
    os.makedirs(OUT, exist_ok=True)
    Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, name + ".png"))
    print(name)


def cells(rows, per_row, stagger=0.5, seed=1, jitter=0.0):
    """A coursed lattice: `rows` courses down the tile, `per_row` pieces a course, every other course
    shifted by `stagger` of a piece. Returns (row index, piece index, x within piece 0..1, y within
    course 0..1 downwards, a random value per piece)."""
    u, v = grid()
    row = np.floor(v * rows).astype(int)
    y = v * rows - row
    shift = (row % 2) * stagger
    x = u * per_row + shift
    if jitter:
        r = np.random.default_rng(seed + 7).random(rows)
        x = x + (r[row] - 0.5) * jitter
    col = np.floor(x).astype(int) % per_row
    fx = x - np.floor(x)
    rnd = np.random.default_rng(seed).random((rows, per_row))[row, col]
    return row, col, fx, y, rnd


def band(t, at, width):
    return np.clip(1 - np.abs(t - at) / width, 0, 1)


def siding():
    """Painted lap boards: eight to the tile (half a stud each). Each board's lower edge throws a line of shadow on the next."""
    row, col, fx, y, rnd = cells(8, 1, 0.0, seed=3)
    base = rgb("#EFE3C8")
    tone = 0.97 + 0.05 * rnd
    img = base[None, None, :] * tone[..., None]
    img *= (1 - 0.30 * band(y, 1.0, 0.10) ** 1.5 - 0.10 * band(y, 0.0, 0.05))[..., None]      # shadow under the lap
    img += (0.05 * band(y, 0.10, 0.06))[..., None]                                             # the caught top edge
    img *= (1 - 0.05 * (1 - y))[..., None]                                                     # each board leans a little into shade at its top
    img *= (0.985 + 0.03 * noise(3, 5))[..., None]
    save("siding", img)


def stone():
    """Coursed stone: four courses to the tile, two to three blocks a course, soft dark joints."""
    row, col, fx, y, rnd = cells(4, 2, 0.5, seed=11, jitter=0.5)
    base, dark = rgb("#9A948C"), rgb("#5E5A58")
    warm = np.random.default_rng(12).random((4, 2))[row, col]
    tone = 0.86 + 0.26 * rnd
    img = base[None, None, :] * tone[..., None] * (np.array([1.0, 0.99, 0.96])[None, None, :] ** (warm[..., None] * 3 - 1))
    jx = np.minimum(fx, 1 - fx) * 2.0                   # distance to a vertical joint, in studs (a block is 2 wide)
    jy = np.minimum(y, 1 - y) * 1.0                     # and to a bed joint (a course is 1 high)
    d = np.minimum(jx, jy)
    joint = np.clip(1 - d / 0.07, 0, 1) ** 1.2
    img = img * (1 - joint[..., None]) + dark[None, None, :] * joint[..., None]
    lit = np.clip(1 - np.abs(y * 1.0 - 0.12) / 0.07, 0, 1) * (jx > 0.10)       # a caught top edge
    img += 0.06 * lit[..., None]
    img *= (1 - 0.10 * np.clip((y - 0.6) / 0.4, 0, 1) * (d > 0.07))[..., None]   # each block darkens towards its foot
    img *= (0.97 + 0.06 * noise(4, 8, 2))[..., None]
    save("stone", img)


def shingles():
    """Slate-blue roof shingles: four courses to the tile, four tabs a course, each tab its own tone."""
    row, col, fx, y, rnd = cells(4, 4, 0.5, seed=21)
    base = rgb("#4E6078")
    odd = np.random.default_rng(22).random((4, 4))[row, col]
    tone = 0.88 + 0.22 * rnd
    img = base[None, None, :] * tone[..., None]
    img = np.where((odd > 0.82)[..., None], img * np.array([1.06, 1.02, 0.94]), img)        # the odd warmer slate
    gap = np.clip(1 - np.minimum(fx, 1 - fx) / 0.035, 0, 1)
    img *= (1 - 0.40 * gap)[..., None]
    img *= (1 - 0.45 * band(y, 0.0, 0.16) ** 1.3)[..., None]                                # the course above shades the top of this one
    img += (0.07 * band(y, 0.94, 0.05))[..., None]                                          # the butt edge catches light
    img *= (1 - 0.06 * (1 - y))[..., None]
    save("shingles", img)


def planks(name, colour, per_tile=6, seed=31, warm=0.04, spread=0.11):
    """Floor boards running along u: `per_tile` boards across the tile, each one board long (the tile is laid 8 x 4
    studs, so a board is 8 long), end joints staggered from board to board."""
    u, v = grid()
    board = np.floor(v * per_tile).astype(int)
    y = v * per_tile - board
    r = np.random.default_rng(seed)
    off, t = r.random(per_tile), r.random(per_tile)[board]
    x = (u + off[board]) % 1.0
    base = rgb(colour)
    img = base[None, None, :] * (1 - spread / 2 + spread * t)[..., None]
    img *= np.array([1.0 + warm, 1.0, 1.0 - warm])[None, None, :] ** ((t - 0.5) * 2)[..., None]
    fine = 0.5 + 0.5 * np.sin((y * 5 + 0.8 * np.sin(u * 2 * np.pi + board * 1.7) + board * 2.1) * 2 * np.pi)
    img *= (1 - 0.03 * fine * (0.4 + 0.6 * noise(2, seed + 3, 2)))[..., None]               # a calm grain along the board
    edge = np.clip(1 - np.minimum(y, 1 - y) / 0.045, 0, 1)
    end = np.clip(1 - np.minimum(x, 1 - x) / (0.045 / per_tile / 2), 0, 1)                  # the same width as the side seam, in studs
    seam = np.maximum(edge, end)
    img *= (1 - 0.34 * seam ** 1.4)[..., None]
    img += (0.03 * np.clip(1 - np.abs(y - 0.12) / 0.06, 0, 1))[..., None]
    save(name, img)


def tiles(name, a, b, grout, per_tile=2, seed=41):
    """Checker floor tiles, `per_tile` to the tile each way, with grout lines."""
    u, v = grid()
    i, j = np.floor(u * per_tile).astype(int), np.floor(v * per_tile).astype(int)
    x, y = u * per_tile - i, v * per_tile - j
    rnd = np.random.default_rng(seed).random((per_tile, per_tile))[j, i]
    col = np.where(((i + j) % 2 == 0)[..., None], rgb(a)[None, None, :], rgb(b)[None, None, :])
    img = col * (0.96 + 0.06 * rnd)[..., None]
    d = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y))
    g = np.clip(1 - d / 0.022, 0, 1)
    img = img * (1 - g[..., None]) + rgb(grout)[None, None, :] * g[..., None]
    img += (0.05 * np.clip(1 - np.abs(d - 0.05) / 0.03, 0, 1) * (y < 0.5))[..., None]       # a soft bevel, lit from above
    img *= (0.985 + 0.03 * noise(3, seed + 1))[..., None]
    save(name, img)


def plaster():
    """Painted plaster, near white so that the builder tints it a room's colour: a soft mottle, nothing more."""
    img = np.ones((N, N, 3)) * (0.955 + 0.045 * noise(3, 51, 2))[..., None]
    save("plaster", img)


def carpet(name, colour, seed=61):
    """A short-pile carpet: flat colour with a fine woven tick."""
    u, v = grid()
    tick = 0.5 + 0.5 * np.sin(u * 64 * 2 * np.pi) * np.sin(v * 64 * 2 * np.pi)
    img = rgb(colour)[None, None, :] * (0.93 + 0.05 * tick + 0.05 * noise(4, seed, 2))[..., None]
    save(name, img)


if __name__ == "__main__":
    siding()
    stone()
    shingles()
    planks("floor-oak", "#C9955A", seed=31)
    planks("floor-birch", "#E3C99A", seed=35, warm=0.03)
    planks("deck", "#B98450", per_tile=4, seed=37, spread=0.14)
    tiles("floor-kitchen", "#F2EAD8", "#B8D2C4", "#C9C2B4")
    plaster()
    carpet("carpet", "#8FA3B8")
