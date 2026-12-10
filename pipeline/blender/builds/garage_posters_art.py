# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The pictures of the garage posters (C83): the hand-painted subscriber banner, the thumbnail-face
practice sheet, ME: THE MOVIE, the DREAM BIG pigeon, and the nine home-printed sheets of COMING
SOON. Big shapes, few words, bold letters, no outlines: they are read from across a room."""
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

NAVY = (36, 38, 78)
RED = (214, 52, 42)
GOLD = (246, 196, 48)
WHITE = (250, 248, 242)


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


def drips(layer, colour, rng, n, x0, x1, y0, y1, w=0.05, lo=0.08, hi=0.3):
    """Paint running down from the lowest point of the letters in a band: a few thin runs, round at the end."""
    a = np.array(layer)[..., 3]
    d = ImageDraw.Draw(layer)
    for _ in range(n):
        for _try in range(20):
            x = s(rng.uniform(x0, x1))
            col = a[s(y0):s(y1), x]
            ys = np.nonzero(col > 200)[0]
            if len(ys):
                break
        else:
            continue
        top = s(y0) + ys[-1] - s(0.03)
        L = s(rng.uniform(lo, hi))
        r = s(w) // 2
        d.rectangle((x - r, top, x + r, top + L), fill=colour + (255,))
        d.ellipse((x - r * 1.35, top + L - r * 1.35, x + r * 1.35, top + L + r * 1.35), fill=colour + (255,))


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
    # line 1: ROAD TO, then the number, which runs out of room: its last noughts squeezed and climbing
    lay = new(W, H)
    x = 0.12
    x = text(lay, "ROAD TO", MARKER, 0.56, x, 0.94, NAVY, track=0.02, rng=rng, wobble=0.012, turn=2.5)
    lay_r = new(W, H)
    num = "1,000,000"
    sizes = [1, 1, 1, 1, 1, 1, 0.9, 0.74, 0.58]
    lifts = [0, 0, 0, 0, 0, 0, 0.04, 0.1, 0.2]
    text(lay_r, num, MARKER, 0.95, x + 0.3, 1.0, RED, track=0.1, rng=rng, wobble=0.014, turn=3.0, sizes=sizes, lifts=lifts)
    drips(lay_r, RED, rng, 5, x + 0.4, W - 1.2, 0.15, 0.98, w=0.05, lo=0.04, hi=0.09)
    drips(lay, NAVY, rng, 2, 0.3, x - 0.2, 0.3, 0.96, w=0.04, lo=0.05, hi=0.1)
    # line 2
    centred(lay, "SUBSCRIBERS!!!", MARKER, 0.54, W / 2 + 0.3, 1.7, NAVY, track=0.03, rng=rng, wobble=0.012, turn=2.5)
    drips(lay, NAVY, rng, 3, 2.5, 7.0, 1.2, 1.72, w=0.04, lo=0.04, hi=0.09)
    img.alpha_composite(lay)
    img.alpha_composite(lay_r)
    # the progress bar: a long hand-painted box, the tiniest sliver filled in, and its label
    d = ImageDraw.Draw(img)
    bx0, bx1, by0, by1 = 0.3, W - 0.3, 1.88, 2.64
    brush_line(d, [(bx0, by0), (bx0 + 3, by0 - 0.02), (bx1 - 2.5, by0 + 0.03), (bx1, by0)], NAVY, 0.075, rng, 0.006)
    brush_line(d, [(bx1, by0), (bx1 + 0.02, by1)], NAVY, 0.075, rng, 0.006)
    brush_line(d, [(bx1 + 0.02, by1), (bx1 - 3, by1 + 0.02), (bx0 + 2.5, by1 - 0.02), (bx0, by1)], NAVY, 0.075, rng, 0.006)
    brush_line(d, [(bx0, by1), (bx0 - 0.01, by0)], NAVY, 0.075, rng, 0.006)
    d.rectangle((s(bx0 + 0.05), s(by0 + 0.07), s(bx0 + 0.16), s(by1 - 0.07)), fill=RED + (255,))
    # an arrow back to the sliver and the count
    brush_line(d, [(bx0 + 1.05, (by0 + by1) / 2), (bx0 + 0.3, (by0 + by1) / 2)], RED, 0.05, rng, 0.004)
    brush_line(d, [(bx0 + 0.48, (by0 + by1) / 2 - 0.13), (bx0 + 0.3, (by0 + by1) / 2), (bx0 + 0.48, (by0 + by1) / 2 + 0.13)], RED, 0.05, rng, 0.004)
    text(img, "3 (one is mum)", MARKER, 0.42, bx0 + 1.2, by1 - 0.18, RED, track=0.01, rng=rng, wobble=0.006, turn=2.0)
    text(img, "1M", MARKER, 0.4, bx1 - 0.85, by1 - 0.2, NAVY, rng=rng, wobble=0.004, turn=2.0)
    return done(img)


# --------------------------------------------------------------------------- thumbnail face practice
SKIN = (241, 192, 150)
HAIR = (78, 46, 34)
MOUTH = (110, 28, 36)
HOODIE = (232, 98, 44)


def face(d, cx, cy, sz, v):
    """The same face, shocked for a thumbnail: v picks the mouth, the eyes and the hands."""
    r = sz
    # shoulders in the orange hoodie
    d.ellipse((s(cx - r * 1.25), s(cy + r * 0.78), s(cx + r * 1.25), s(cy + r * 2.4)), fill=HOODIE + (255,))
    # head and hair
    d.ellipse((s(cx - r * 0.78), s(cy - r * 0.92), s(cx + r * 0.78), s(cy + r * 0.98)), fill=SKIN + (255,))
    d.chord((s(cx - r * 0.84), s(cy - r * 1.12), s(cx + r * 0.84), s(cy + r * 0.3)), 180, 360, fill=HAIR + (255,))
    d.polygon([(s(cx - r * 0.1), s(cy - r * 0.95)), (s(cx + r * 0.25), s(cy - r * 1.42)), (s(cx + r * 0.38), s(cy - r * 0.88))], fill=HAIR + (255,))
    # eyes: big and white, pupils small; brows high
    ew = r * (0.26 if v % 3 else 0.32)
    for sx in (-1, 1):
        ex, ey = cx + sx * r * 0.33, cy - r * 0.05
        d.ellipse((s(ex - ew), s(ey - ew * 1.15), s(ex + ew), s(ey + ew * 1.15)), fill=(255, 255, 255, 255))
        pr = ew * (0.35 if v != 4 else 0.22)
        d.ellipse((s(ex - pr), s(ey - pr), s(ex + pr), s(ey + pr)), fill=(30, 24, 30, 255))
        by = ey - ew * 1.6 - (r * 0.08 if v in (1, 5) else 0)
        d.line((s(ex - ew * 0.9), s(by + sx * r * 0.02 * (v == 7)), s(ex + ew * 0.9), s(by - r * 0.04)), fill=HAIR + (255,), width=s(r * 0.09))
    # the mouth
    mx, my = cx, cy + r * 0.5
    if v in (0, 3, 6, 8):
        d.ellipse((s(mx - r * 0.17), s(my - r * 0.2), s(mx + r * 0.17), s(my + r * 0.26)), fill=MOUTH + (255,))
    elif v in (1, 5):
        d.chord((s(mx - r * 0.34), s(my - r * 0.3), s(mx + r * 0.34), s(my + r * 0.3)), 0, 180, fill=MOUTH + (255,))
        d.rectangle((s(mx - r * 0.26), s(my), s(mx + r * 0.26), s(my + r * 0.07)), fill=(255, 255, 255, 255))
    elif v == 2:
        d.ellipse((s(mx - r * 0.07), s(my - r * 0.05), s(mx + r * 0.07), s(my + r * 0.1)), fill=MOUTH + (255,))
    else:
        d.rectangle((s(mx - r * 0.3), s(my - r * 0.1), s(mx + r * 0.3), s(my + r * 0.14)), fill=MOUTH + (255,))
        d.rectangle((s(mx - r * 0.3), s(my - r * 0.1), s(mx + r * 0.3), s(my - r * 0.02)), fill=(255, 255, 255, 255))
    # hands on the cheeks, as the thumbnails do it
    if v in (0, 5, 8):
        for sx in (-1, 1):
            hx = cx + sx * r * 0.86
            d.ellipse((s(hx - r * 0.24), s(cy + r * 0.05), s(hx + r * 0.24), s(cy + r * 0.75)), fill=SKIN + (255,))


def thumb(W=4.2, H=4.9):
    rng = np.random.default_rng(3)
    img = new(W, H, (248, 246, 239, 255))
    d = ImageDraw.Draw(img)
    centred(img, "THUMBNAIL FACE", MARKER, 0.36, W / 2, 0.58, RED, track=0.02, rng=rng, wobble=0.006, turn=2.0)
    centred(img, "PRACTICE", MARKER, 0.36, W / 2, 1.04, RED, track=0.04, rng=rng, wobble=0.006, turn=2.0)
    brush_line(d, [(1.25, 1.14), (2.2, 1.17), (3.0, 1.12)], RED, 0.05, rng, 0.006)
    bgs = [(250, 204, 46), (64, 196, 236), (244, 110, 160), (250, 140, 50), (140, 214, 80), (150, 100, 220),
           (232, 70, 60), (60, 120, 230), (250, 220, 90)]
    tw, th, gap = 1.22, 1.02, 0.09
    x0, y0 = (W - 3 * tw - 2 * gap) / 2, 1.32
    for k in range(9):
        r, cl = divmod(k, 3)
        x, y = x0 + cl * (tw + gap), y0 + r * (th + gap)
        d.rectangle((s(x), s(y), s(x + tw), s(y + th)), fill=bgs[k] + (255,))
        tile = new(tw, th)
        face(ImageDraw.Draw(tile), tw / 2, th * 0.47, 0.3, k)
        img.alpha_composite(tile, (s(x), s(y)))
    # the verdicts, in red marker: one circled, one crossed out
    k = 5
    r, cl = divmod(k, 3)
    x, y = x0 + cl * (tw + gap), y0 + r * (th + gap)
    for i in range(2):
        e = 0.06 + 0.03 * i
        d.ellipse((s(x - e), s(y - e + 0.02 * i), s(x + tw + e), s(y + th + e - 0.02 * i)), outline=RED + (255,), width=s(0.045))
    k = 6
    r, cl = divmod(k, 3)
    x, y = x0 + cl * (tw + gap), y0 + r * (th + gap)
    brush_line(d, [(x + 0.1, y + 0.1), (x + tw - 0.1, y + th - 0.1)], RED, 0.07, rng, 0.01)
    brush_line(d, [(x + tw - 0.1, y + 0.1), (x + 0.1, y + th - 0.1)], RED, 0.07, rng, 0.01)
    text(img, "DAY 47", MARKER, 0.2, W - 1.05, H - 0.07, (40, 40, 60), rng=rng, wobble=0.004, turn=2.0)
    return done(img)


# --------------------------------------------------------------------------- ME: THE MOVIE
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


def movie(W=3.8, H=5.4):
    rng = np.random.default_rng(11)
    img = vgrad(new(W, H), [(0.0, (22, 24, 64)), (0.55, (56, 30, 92)), (1.0, (30, 18, 52))])
    img = glow(img, W / 2, 2.45, 1.05, (250, 170, 60), 0.85)
    # two searchlight beams
    beams = new(W, H)
    bd = ImageDraw.Draw(beams)
    for sx in (-1, 1):
        x0 = W / 2 + sx * 1.6
        bd.polygon([(s(x0 - 0.12), s(H)), (s(x0 + 0.12), s(H)), (s(W / 2 - sx * 0.55), s(0)), (s(W / 2 - sx * 1.25), s(0))], fill=(255, 236, 170, 46))
    img.alpha_composite(beams)
    d = ImageDraw.Draw(img)
    cx = W / 2
    # the hero: a bath towel for a cape, then the silhouette, hands on hips
    d.polygon([(s(cx - 0.32), s(1.95)), (s(cx + 0.3), s(1.95)), (s(cx + 1.25), s(3.15)), (s(cx + 0.95), s(3.35)), (s(cx + 1.1), s(3.5)), (s(cx + 0.35), s(3.35))],
              fill=(214, 52, 42, 255))
    for k in range(3):
        y = 2.5 + k * 0.28
        d.line((s(cx + 0.2), s(y), s(cx + 0.9 + 0.12 * k), s(y + 0.25)), fill=(246, 196, 48, 255), width=s(0.06))
    sil = (18, 14, 34, 255)
    d.ellipse((s(cx - 0.24), s(1.32), s(cx + 0.24), s(1.86)), fill=sil)
    d.polygon([(s(cx - 0.42), s(1.98)), (s(cx + 0.42), s(1.98)), (s(cx + 0.32), s(2.95)), (s(cx - 0.32), s(2.95))], fill=sil)
    for sx in (-1, 1):
        d.polygon([(s(cx + sx * 0.4), s(2.0)), (s(cx + sx * 0.78), s(2.45)), (s(cx + sx * 0.34), s(2.72)), (s(cx + sx * 0.36), s(2.52)), (s(cx + sx * 0.56), s(2.43)), (s(cx + sx * 0.36), s(2.2))], fill=sil)
        d.polygon([(s(cx + sx * 0.06), s(2.9)), (s(cx + sx * 0.32), s(2.9)), (s(cx + sx * 0.52), s(3.95)), (s(cx + sx * 0.3), s(3.98))], fill=sil)
    d.ellipse((s(cx - 0.18), s(1.56), s(cx + 0.18), s(1.64)), fill=(40, 40, 60, 255))     # sunglasses, even in the dark
    # words
    centred(img, "ONE CREATOR. ZERO VIEWS.", CONDENSED, 0.15, cx, 0.42, (236, 232, 250), track=0.02)
    centred(img, "ME", IMPACT, 0.92, cx, 4.62, GOLD, track=0.05)
    centred(img, "THE MOVIE", IMPACT, 0.3, cx, 5.0, WHITE, track=0.04)
    centred(img, "COMING EVENTUALLY", CONDENSED, 0.12, cx, 5.24, (220, 200, 240), track=0.02)
    return done(img)


# --------------------------------------------------------------------------- DREAM BIG
def dream(W=3.6, H=4.6):
    img = vgrad(new(W, H), [(0.0, (70, 46, 132)), (0.36, (196, 72, 122)), (0.62, (248, 160, 70)), (0.64, (40, 28, 60)), (1.0, (28, 20, 44))])
    hz = H * 0.63
    d = ImageDraw.Draw(img)
    d.chord((s(2.05), s(hz - 0.62), s(3.29), s(hz + 0.62)), 180, 360, fill=(255, 228, 140, 255))
    img = glow(img, 2.67, hz - 0.1, 0.9, (255, 210, 120), 0.35)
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
    d.arc((s(0.82), s(1.3), s(1.5), s(1.8)), 280, 350, fill=(255, 196, 120, 255), width=s(0.04))
    cap = 0.46
    while width("DREAM BIG", SERIF, cap, 0.05) > W - 0.45:
        cap -= 0.01
    centred(img, "DREAM BIG", SERIF, cap, W / 2, 3.88, WHITE, track=0.05)
    centred(img, "(START WITH THE BIN)", CONDENSED, 0.13, W / 2, 4.2, (214, 196, 226), track=0.02)
    return done(img)


# --------------------------------------------------------------------------- COMING SOON, nine sheets
def coming(sw=2.55, sh=1.8, margin=0.09):
    pw, ph = sw - 2 * margin, sh - 2 * margin
    W, H = 3 * pw, 3 * ph
    rng = np.random.default_rng(5)
    img = new(W, H, (38, 70, 206, 255))
    img = glow(img, W / 2, H / 2, 2.4, (70, 112, 238), 0.7)
    d = ImageDraw.Draw(img)
    for x, y, r in ((0.45, 0.45, 0.28), (W - 0.5, 0.5, 0.24), (0.5, H - 0.55, 0.22), (W - 0.45, H - 0.5, 0.3), (W - 0.9, ph + 0.3, 0.14), (0.8, 2 * ph - 0.25, 0.14)):
        pts = []
        for k in range(10):
            a = -math.pi / 2 + k * math.pi / 5
            rr = r if k % 2 == 0 else r * 0.45
            pts.append((s(x + rr * math.cos(a)), s(y + rr * math.sin(a))))
        d.polygon(pts, fill=GOLD + (255,))
    centred(img, "COMING SOON:", IMPACT, 0.95, W / 2, ph * 0.5 + 0.5, GOLD, track=0.05)
    centred(img, "THE BIGGEST", IMPACT, 1.0, W / 2, ph * 1.5 + 0.52, WHITE, track=0.05)
    cap = 0.95
    while width("CREATOR IN THE WORLD", IMPACT, cap, 0.03) > W - 0.5:
        cap -= 0.02
    centred(img, "CREATOR IN THE WORLD", IMPACT, cap, W / 2, ph * 2.5 + cap / 2, WHITE, track=0.03)
    out = []
    for k in range(9):
        r, cl = divmod(k, 3)
        crop = img.crop((s(cl * pw), s(r * ph), s((cl + 1) * pw), s((r + 1) * ph)))
        if k == 8:                                         # the printer ran out of ink on the last sheet
            a = np.array(crop).astype(float)
            rows = np.arange(a.shape[0])
            band = 0.42 + 0.22 * ((rows // s(0.07)) % 2) + 0.1 * np.sin(rows / s(0.31))
            a[..., :3] = a[..., :3] * (1 - band[:, None, None]) + 250 * band[:, None, None]
            a[..., 0] = np.minimum(255, a[..., 0] * 1.08 + 12)          # and cyan went first
            crop = Image.fromarray(a.astype(np.uint8), "RGBA")
        sheet = new(sw, sh, (247, 246, 241, 255))
        sheet.alpha_composite(crop, (s(margin), s(margin)))
        out.append(done(sheet))
    return out


if __name__ == "__main__":
    A.begin("garage-room", "garage-posters-v1")
    A.atlas({
        "X0": ((222, 212, 190), (246, 238, 220)),      # the banner's old cream bedsheet (#F2E8D2)
        "X1": ((98, 180, 58), (134, 220, 84)),         # the lime bedsheet green screen (#7BD34A)
        "X2": ((236, 232, 222), (250, 248, 242)),      # paper
        "X3": ((206, 184, 132), (234, 214, 164)),      # masking tape (#E2C994)
        "X4": ((196, 48, 38), (236, 84, 64)),          # a red pin
        "X5": ((36, 98, 200), (72, 138, 236)),         # a blue pin
        "X6": ((58, 60, 68), (112, 114, 124)),         # nails
        "X7": ((178, 172, 162), (208, 202, 192)),      # the backs of paper and cloth
        "X8": ((222, 168, 38), (248, 204, 72)),        # a yellow pin
    })
    A.save("banner", banner(), reduce=False)
    A.save("thumb", thumb(), reduce=False)
    A.save("movie", movie(), reduce=False)
    A.save("dream", dream(), reduce=False)
    for k, im in enumerate(coming()):
        A.save(f"coming-{k + 1}", im, reduce=False)
