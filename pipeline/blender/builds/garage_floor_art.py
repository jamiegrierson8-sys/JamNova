# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The swatches and pictures of the garage floor things (C83): the rug, which is a children's
road-map play mat (big bold shapes only: grass, a ring road with fat dashes, a zebra crossing, a
pond, three blocky houses, a few round trees); the laundry and its basket; the mop bucket and the
taped lamp; the power strips; the cans (SUBFUEL, and the store-brand COLA-ISH) and a crisp packet
(BAG O' AIR)."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import props_artlib as A

BLACK = "/System/Library/Fonts/Supplemental/Arial Black.ttf"
IMPACT = "/System/Library/Fonts/Supplemental/Impact.ttf"
PX = 150                      # pixels a stud on the rug


def rug(w_st=8.0, h_st=7.0):
    """The play mat, x -5..3 and y 8..15 of the room (the picture's top is the back, y 15)."""
    W, Hh = int(w_st * PX), int(h_st * PX)
    img = Image.new("RGBA", (W, Hh), (92, 176, 82, 255))
    d = ImageDraw.Draw(img)

    def box(x0, y0, x1, y1):           # studs from the mat's front-left corner, y up
        return (int(x0 * PX), int(Hh - y1 * PX), int(x1 * PX), int(Hh - y0 * PX))
    road, white = (72, 76, 92, 255), (244, 244, 236, 255)
    rw = 0.85
    # a ring road (a rounded rectangle) and one road across it
    d.rounded_rectangle(box(0.9, 0.9, 7.1, 6.1), radius=int(1.4 * PX), outline=road, width=int(rw * PX))
    d.rectangle(box(3.4, 0.9, 3.4 + rw, 6.1), fill=road)
    # fat white dashes down the middle of the runs, a zebra crossing on the front one
    for x in (2.0, 2.75, 4.65):
        d.rectangle(box(x, 1.325 - 0.07, x + 0.45, 1.325 + 0.07), fill=white)
    for x in (2.0, 2.75, 4.65, 5.4):
        d.rectangle(box(x, 5.675 - 0.07, x + 0.45, 5.675 + 0.07), fill=white)
    for y in (2.05, 3.0, 3.95):
        d.rectangle(box(3.825 - 0.07, y, 3.825 + 0.07, y + 0.45), fill=white)
    for k in range(4):
        x = 5.45 + k * 0.28
        d.rectangle(box(x, 0.97, x + 0.15, 0.9 + rw - 0.07), fill=white)
    # the pond, in the right-hand block
    d.ellipse(box(4.6, 3.75, 6.05, 4.95), fill=(64, 150, 222, 255))
    d.ellipse(box(4.95, 4.2, 5.55, 4.5), fill=(118, 190, 240, 255))
    # three blocky houses: a wall, a roof
    for x, y, wall, roof in ((2.05, 2.15, (250, 226, 120, 255), (222, 72, 58, 255)),
                             (4.85, 2.15, (244, 240, 230, 255), (60, 112, 210, 255)),
                             (2.05, 3.75, (244, 160, 70, 255), (130, 70, 150, 255))):
        d.rectangle(box(x, y, x + 1.0, y + 0.75), fill=wall)
        d.polygon([(int((x - 0.12) * PX), int(Hh - (y + 0.75) * PX)), (int((x + 1.12) * PX), int(Hh - (y + 0.75) * PX)),
                   (int((x + 0.5) * PX), int(Hh - (y + 1.3) * PX))], fill=roof)
    # round trees, outside the ring
    for x, y, r in ((0.5, 3.5, 0.3), (7.5, 3.2, 0.3), (7.45, 0.5, 0.26), (4.0, 6.55, 0.26)):
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=(48, 128, 64, 255))
    # the edge binding: a deep blue band
    d.rectangle((0, 0, W - 1, Hh - 1), outline=(46, 82, 170, 255), width=int(0.22 * PX))
    return img


def subfuel(w=800, h=400):
    """SUBFUEL, the subscriber's energy drink, wrapped round the can (two repeats)."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    lime, white = (140, 226, 70, 255), (250, 250, 250, 255)
    f = ImageFont.truetype(IMPACT, 104)
    for k in range(2):
        ox = k * w // 2
        bolt = [(ox + 120, 50), (ox + 50, 215), (ox + 100, 215), (ox + 40, 360), (ox + 170, 175), (ox + 115, 175), (ox + 165, 50)]
        d.polygon(bolt, fill=lime)
        layer = Image.new("RGBA", (h, 200), (0, 0, 0, 0))
        ImageDraw.Draw(layer).text((h // 2, 100), "SUBFUEL", font=f, fill=white, anchor="mm")
        img.alpha_composite(layer.rotate(90, expand=True), (ox + 180, 0))
    return img


def colaish(w=800, h=400):
    """COLA-ISH: the supermarket's own cola. White can, one red band, plain black lettering."""
    img = Image.new("RGBA", (w, h), (240, 238, 232, 255))
    d = ImageDraw.Draw(img)
    d.rectangle((0, int(h * 0.34), w, int(h * 0.70)), fill=(214, 52, 44, 255))
    f = ImageFont.truetype(BLACK, 70)
    for k in range(2):
        d.text((k * w // 2 + w // 4, int(h * 0.52)), "COLA-ISH", font=f, fill=(250, 246, 240, 255), anchor="mm")
    return img


def crisps(w=600, h=760):
    """BAG O' AIR: a crisp packet, mostly air. Orange, a big white name, a lonely crisp."""
    img = Image.new("RGBA", (w, h), (238, 112, 30, 255))
    d = ImageDraw.Draw(img)
    d.rectangle((0, int(h * 0.2), w, int(h * 0.62)), fill=(252, 196, 60, 255))
    d.text((w // 2, int(h * 0.31)), "BAG O'", font=ImageFont.truetype(BLACK, 96), fill=(170, 40, 30, 255), anchor="mm")
    d.text((w // 2, int(h * 0.50)), "AIR", font=ImageFont.truetype(BLACK, 150), fill=(170, 40, 30, 255), anchor="mm")
    d.ellipse((w // 2 - 70, int(h * 0.70), w // 2 + 70, int(h * 0.70) + 100), fill=(252, 220, 120, 255))
    return img


if __name__ == "__main__":
    A.begin("garage-room", "garage-floor-v1")
    A.atlas({
        "X0": ((70, 140, 64), (110, 196, 96)),        # the mat (under its picture)
        "X1": ((150, 140, 124), (206, 198, 180)),     # the mat's rubber back
        "X2": ((22, 70, 150), (70, 150, 250)),        # the laundry basket: bright plastic blue (#2F7BE0)
        "X3": ((92, 96, 110), (156, 160, 172)),       # grey hoodie
        "X4": ((196, 194, 188), (246, 244, 238)),     # white T-shirt
        "X5": ((40, 58, 104), (84, 112, 168)),        # jeans
        "X6": ((176, 112, 22), (248, 196, 72)),       # mustard T-shirt (#E8B23A)
        "X7": ((200, 196, 186), (248, 246, 240)),     # the sock: white
        "X8": ((178, 116, 18), (250, 200, 60)),       # the mop bucket: yellow
        "X9": ((30, 84, 170), (80, 150, 236)),        # the mop handle: blue plastic
        "X10": ((150, 146, 132), (214, 210, 194)),    # mop strings, grey-cream
        "X11": ((196, 194, 188), (248, 246, 240)),    # the lamp: white plastic
        "X12": ((34, 36, 42), (84, 88, 100)),        # gaffer tape: matt black, plain against the white lamp and blue handle
        "X13": ((190, 188, 182), (244, 242, 236)),    # power strips: off-white
        "X14": ((40, 42, 52), (78, 82, 96)),          # cables and plugs: dark grey
        "X15": ((84, 28, 112), (176, 74, 210)),       # SUBFUEL can: purple
        "X16": ((200, 198, 192), (246, 244, 238)),    # COLA-ISH can: white
        "X17": ((200, 90, 20), (252, 150, 48)),       # crisp packet: orange
    })
    A.save("rug", rug(), reduce=False)
    A.save("subfuel", subfuel(), reduce=False)
    A.save("colaish", colaish(), reduce=False)
    A.save("crisps", crisps(), reduce=False)
