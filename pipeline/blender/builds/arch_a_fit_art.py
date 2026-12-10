# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The swatches of architectural study A, "The Clubhouse" (C82), fit: the same palette as the
shell (`arch_a_shell_art.CELLS`), so the two assets placed together are one place; and the
hand-painted name board: CLUBHOUSE in fat dark-teal letters that run out of room at the end."""
import os
import random

from PIL import Image, ImageDraw, ImageFont

import props_artlib as A
from arch_a_shell_art import CELLS

SS = 2
W, H = 1024, 240                                   # the board is 8.6 x 2.0 studs
INK = (12, 58, 68, 255)
BLACK = "/System/Library/Fonts/Supplemental/Arial Black.ttf"


def sign():
    img = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    rnd = random.Random(9)
    # the letters: full size, until the painter saw the board was not long enough
    sizes = [176, 176, 176, 176, 176, 166, 128, 96, 70]
    gaps = [6, 6, 6, 6, 6, 4, 2, 2, 0]
    total = sum(ImageFont.truetype(BLACK, s_).getbbox(ch)[2] - ImageFont.truetype(BLACK, s_).getbbox(ch)[0] + g for ch, s_, g in zip("CLUBHOUSE", sizes, gaps))
    k = min(1.0, (W - 70) / total)
    sizes = [int(s_ * k) for s_ in sizes]
    x = 36 * SS
    for i, (ch, size) in enumerate(zip("CLUBHOUSE", sizes)):
        f = ImageFont.truetype(BLACK, size * SS) if os.path.exists(BLACK) else ImageFont.load_default()
        box = f.getbbox(ch)
        w, h = box[2] - box[0], box[3] - box[1]
        tile = Image.new("RGBA", (w + 40 * SS, h + 40 * SS), (0, 0, 0, 0))
        ImageDraw.Draw(tile).text((20 * SS - box[0], 20 * SS - box[1]), ch, font=f, fill=INK)
        tile = tile.rotate(rnd.uniform(-7, 7), resample=Image.BICUBIC, expand=True)
        base = (H * SS) // 2 + int(rnd.uniform(-6, 6) * SS) - (i - 5) * 9 * SS * (i > 5)
        img.alpha_composite(tile, (int(x - 20 * SS), int(base - tile.size[1] / 2)))
        x += w + gaps[i] * SS
    # two drips where the brush was too full
    d = ImageDraw.Draw(img)
    for dx, length in ((96, 40), (452, 28)):
        d.line((dx * SS, 186 * SS, dx * SS, (186 + length) * SS), fill=INK, width=7 * SS)
        d.ellipse(((dx - 6) * SS, (186 + length - 6) * SS, (dx + 6) * SS, (186 + length + 6) * SS), fill=INK)
    return img


if __name__ == "__main__":
    A.begin("arch-study", "arch-a-fit-v1")
    A.atlas(CELLS)
    path = os.path.join(A.ROOT, "assets", "textures", "arch-study", "arch-a-fit-v1", "sign.png")
    im = sign()
    im.resize((W, H), Image.LANCZOS).save(path)
    print(path)
