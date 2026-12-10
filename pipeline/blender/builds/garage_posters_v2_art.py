# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The pictures of the stripped-back garage posters (C84): the hand-painted subscriber banner in tomato
red and dark slate with its progress bar, and the DREAM BIG pigeon in calmer sunset colours. Big
shapes, few words, bold letters, no outlines, no drips: they are read from across a room."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import props_artlib as A

SUP = "/System/Library/Fonts/Supplemental/"
MARKER = ("/System/Library/Fonts/MarkerFelt.ttc", 1)
IMPACT = (SUP + "Impact.ttf", 0)
SERIF = (SUP + "Times New Roman Bold.ttf", 0)
CONDENSED = (SUP + "Futura.ttc", 4)

PX = 150          # pixels per stud saved
K = 2             # drawn at K times that, then reduced

NAVY = (52, 62, 92)            # dark slate
RED = (224, 71, 58)            # tomato #E0473A
WHITE = (242, 238, 228)        # warm white #F2EEE4


def s(v):
    return int(round(v * PX * K))


def new(w, h, bg=(0, 0, 0, 0)):
    return Image.new("RGBA", (s(w), s(h)), bg)


def done(img):
    return img.resize((img.width // K, img.height // K), Image.LANCZOS)


def font_cap(spec, cap):
    """The font at the size whose capital H is `cap` studs tall."""
    probe = ImageFont.truetype(spec[0], 200, index=spec[1])
    b = probe.getbbox("H")
    return ImageFont.truetype(spec[0], max(4, int(200 * s(cap) / (b[3] - b[1]))), index=spec[1])


def width(text, spec, cap, track=0.0):
    f = font_cap(spec, cap)
    return sum(f.getlength(ch) for ch in text) / (PX * K) + track * (len(text) - 1)


def text(img, t, spec, cap, x, base, colour, track=0.0, rng=None, wobble=0.0, turn=0.0, sizes=None, lifts=None):
    """Letters one by one, the left at x and the baseline at `base` (studs). `wobble` (studs) and
    `turn` (degrees) jitter each letter as a hand would; `sizes` and `lifts` give letters their own
    scale and rise. Returns the x where the text ends."""
    for i, ch in enumerate(t):
        sc = sizes[i] if sizes else 1.0
        f = font_cap(spec, cap * sc)
        adv = f.getlength(ch) / (PX * K)
        if ch != " ":
            asc = f.getbbox("H")
            pad = s(cap) // 2 + 4
            tile = Image.new("RGBA", (int(f.getlength(ch)) + 2 * pad, (asc[3] - asc[1]) * 2 + 2 * pad), (0, 0, 0, 0))
            ImageDraw.Draw(tile).text((pad, pad), ch, font=f, fill=colour + (255,))
            dy = dx = 0.0
            ang = 0.0
            if rng is not None:
                dx, dy = rng.normal(0, wobble), rng.normal(0, wobble)
                ang = rng.normal(0, turn)
            if ang:
                tile = tile.rotate(ang, resample=Image.BICUBIC, center=(pad + f.getlength(ch) / 2, pad + asc[3]))
            lift = (lifts[i] if lifts else 0.0)
            img.alpha_composite(tile, (s(x + dx) - pad, s(base - lift + dy) - pad - asc[3]))
        x += adv + track
    return x


def centred(img, t, spec, cap, cx, base, colour, track=0.0, **kw):
    return text(img, t, spec, cap, cx - width(t, spec, cap, track) / 2, base, colour, track, **kw)


def brush_line(d, pts, colour, w, rng, jitter=0.02):
    """A hand-painted line: a little wobble at every point."""
    q = [(s(x + rng.normal(0, jitter)), s(y + rng.normal(0, jitter))) for x, y in pts]
    d.line(q, fill=colour + (255,), width=s(w), joint="curve")
    r = s(w) / 2
    for x, y in (q[0], q[-1]):
        d.ellipse((x - r, y - r, x + r, y + r), fill=colour + (255,))


# --------------------------------------------------------------------------- the banner
def banner(W=9.4, H=2.72):
    rng = np.random.default_rng(7)
    img = new(W, H)
    lay = new(W, H)
    total = width("ROAD TO", MARKER, 0.56, 0.02) + 0.34 + width("1,000,000", MARKER, 0.9, 0.05)
    x = text(lay, "ROAD TO", MARKER, 0.56, (W - total) / 2, 0.94, NAVY, track=0.02, rng=rng, wobble=0.008, turn=1.5)
    text(lay, "1,000,000", MARKER, 0.9, x + 0.34, 1.0, RED, track=0.05, rng=rng, wobble=0.008, turn=1.5)
    centred(lay, "SUBSCRIBERS", MARKER, 0.56, W / 2, 1.7, NAVY, track=0.05, rng=rng, wobble=0.008, turn=1.5)
    img.alpha_composite(lay)
    # the progress bar: a long hand-painted box, the tiniest sliver filled in, and its label
    d = ImageDraw.Draw(img)
    bx0, bx1, by0, by1 = 0.3, W - 0.3, 1.88, 2.64
    brush_line(d, [(bx0, by0), (bx0 + 3, by0 - 0.02), (bx1 - 2.5, by0 + 0.03), (bx1, by0)], NAVY, 0.07, rng, 0.005)
    brush_line(d, [(bx1, by0), (bx1 + 0.02, by1)], NAVY, 0.07, rng, 0.005)
    brush_line(d, [(bx1 + 0.02, by1), (bx1 - 3, by1 + 0.02), (bx0 + 2.5, by1 - 0.02), (bx0, by1)], NAVY, 0.07, rng, 0.005)
    brush_line(d, [(bx0, by1), (bx0 - 0.01, by0)], NAVY, 0.07, rng, 0.005)
    d.rectangle((s(bx0 + 0.05), s(by0 + 0.07), s(bx0 + 0.16), s(by1 - 0.07)), fill=RED + (255,))
    my = (by0 + by1) / 2
    brush_line(d, [(bx0 + 1.05, my), (bx0 + 0.3, my)], RED, 0.05, rng, 0.004)
    brush_line(d, [(bx0 + 0.48, my - 0.13), (bx0 + 0.3, my), (bx0 + 0.48, my + 0.13)], RED, 0.05, rng, 0.004)
    text(img, "3 (one is mum)", MARKER, 0.42, bx0 + 1.2, by1 - 0.18, RED, track=0.01, rng=rng, wobble=0.006, turn=1.5)
    text(img, "1M", MARKER, 0.4, bx1 - 0.85, by1 - 0.2, NAVY, rng=rng, wobble=0.004, turn=1.5)
    return done(img)


# --------------------------------------------------------------------------- pictures
def vgrad(img, stops):
    a = np.array(img).astype(float)
    h = a.shape[0]
    t = np.linspace(0, 1, h)
    ys = [p for p, _ in stops]
    for ch in range(3):
        a[:, :, ch] = np.interp(t, ys, [c[ch] for _, c in stops])[:, None]
    a[..., 3] = 255
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def glow(img, cx, cy, r, colour, amount):
    a = np.array(img).astype(float)
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    g = np.exp(-((xx - s(cx)) ** 2 + (yy - s(cy)) ** 2) / (2 * s(r) ** 2)) * amount
    for ch in range(3):
        a[..., ch] = a[..., ch] * (1 - g) + colour[ch] * g
    return Image.fromarray(a.astype(np.uint8), "RGBA")


# --------------------------------------------------------------------------- DREAM BIG
def dream(W=3.6, H=4.6):
    img = vgrad(new(W, H), [(0.0, (78, 66, 120)), (0.36, (176, 92, 118)), (0.62, (226, 150, 92)), (0.64, (52, 48, 70)), (1.0, (44, 40, 60))])
    hz = H * 0.63
    d = ImageDraw.Draw(img)
    d.chord((s(2.05), s(hz - 0.62), s(3.29), s(hz + 0.62)), 180, 360, fill=(246, 222, 160, 255))
    img = glow(img, 2.67, hz - 0.1, 0.9, (240, 200, 140), 0.25)
    d = ImageDraw.Draw(img)
    # the wheelie bin, a silhouette against the sky
    bin_ = (34, 46, 52, 255)
    d.polygon([(s(0.62), s(1.98)), (s(1.72), s(1.98)), (s(1.64), s(hz + 0.02)), (s(0.7), s(hz + 0.02))], fill=bin_)
    d.rectangle((s(0.54), s(1.86), s(1.8), s(2.0)), fill=(44, 60, 66, 255))
    d.ellipse((s(1.42), s(hz - 0.2), s(1.72), s(hz + 0.1)), fill=(20, 22, 30, 255))
    # the pigeon on its lid, looking at the sun
    grey, dark = (150, 152, 172, 255), (108, 108, 130, 255)
    d.polygon([(s(0.66), s(1.46)), (s(0.86), s(1.6)), (s(0.98), s(1.58)), (s(0.78), s(1.38))], fill=dark)      # tail
    d.ellipse((s(0.82), s(1.3), s(1.5), s(1.8)), fill=grey)                                               # body
    d.ellipse((s(0.92), s(1.38), s(1.34), s(1.66)), fill=dark)                                            # wing
    d.ellipse((s(1.3), s(1.18), s(1.56), s(1.46)), fill=(120, 150, 140, 255))                             # neck, iridescent
    d.ellipse((s(1.34), s(1.0), s(1.62), s(1.26)), fill=grey)                                             # head
    d.polygon([(s(1.6), s(1.1)), (s(1.74), s(1.15)), (s(1.6), s(1.17))], fill=(60, 50, 50, 255))          # beak
    d.ellipse((s(1.5), s(1.07), s(1.56), s(1.13)), fill=(245, 130, 40, 255))                              # eye
    for x in (1.1, 1.24):
        d.line((s(x), s(1.76), s(x), s(1.87)), fill=(236, 120, 130, 255), width=s(0.035))
    # the sunset's rim on the bird's back
    cap = 0.46
    while width("DREAM BIG", SERIF, cap, 0.05) > W - 0.45:
        cap -= 0.01
    centred(img, "DREAM BIG", SERIF, cap, W / 2, 3.88, WHITE, track=0.05)
    centred(img, "(START WITH THE BIN)", CONDENSED, 0.13, W / 2, 4.2, (206, 200, 214), track=0.02)
    return done(img)


if __name__ == "__main__":
    A.begin("garage-room", "garage-posters-v2")
    A.atlas({
        "X0": ((226, 222, 210), (246, 242, 232)),      # the banner's warm-white bedsheet (#F2EEE4)
        "X1": ((98, 180, 58), (134, 220, 84)),         # the lime bedsheet green screen (#7BD34A)
        "X2": ((232, 228, 218), (246, 242, 232)),      # paper
        "X3": ((180, 146, 98), (206, 170, 120)),       # masking tape, near cardboard tan
        "X4": ((58, 60, 68), (112, 114, 124)),         # nails
        "X5": ((178, 172, 162), (208, 202, 192)),      # the backs of paper and cloth
    })
    A.save("banner", banner(), reduce=False)
    A.save("dream", dream(), reduce=False)
