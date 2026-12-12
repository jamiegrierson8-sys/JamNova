"""C104, arm A: the tier 9 streaming microphone. "Launch your channel": a retro-futurist rocket.

One idea: the microphone is a rocket about to lift off. The capsule is the nose section, a fat
rounded cone whose lower two-thirds is a chrome grille cage (the microphone, read from above and
behind), a cream enamel tip over it, and a red band with one lit porthole between them. Below,
a short cream body tapering to an exhaust bell; three swept red fins reach down to the desk and
are the stand, landing on a stepped dark launch pad with hazard striping on its rim. Between
the fins the exhaust glows orange onto the pad (Neon A).

Values, darkest to brightest: the pad, the grille's holes, red, chrome, cream, the exhaust. The
brightest thing is the flame; the most detailed thing is the grille.

Origin at the middle of the pad's foot; its front (porthole, two fins flanking the flame) to -Y.
"""
import math
import sys

import numpy as np

import jamnova_soft as F
import jamnova_material as M
import props_v1 as H
from props_v1 import Frame, jp, kit

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "c104-experiment", "c104-mic-a-v1", "C104A", 2.6
CREAM, RED, CHROME, PAD, FLAME, HAZARD = H.X[0], H.X[1], H.X[2], H.X[3], H.X[4], H.X[5]
TEXTURE, PAINT = 1024, 2048
NEON = {"A": (255, 124, 28)}
LIGHT = (0.45, -0.55, 0.75)          # above, front and to the right as the player sees it

UPZ = Frame((0.0, 0.0, 0.0), (0.0, 0.0, 1.0), up=(0.0, 1.0, 0.0))
SIDES = 40

# the capsule's outline: height, radius. A fat bulb (the grille), narrowing to a rounded tip
CAPSULE = [(1.17, 0.30), (1.20, 0.37), (1.25, 0.43), (1.32, 0.48), (1.41, 0.515), (1.51, 0.53), (1.61, 0.525),
           (1.71, 0.505), (1.81, 0.47), (1.90, 0.43), (1.98, 0.395), (2.06, 0.365), (2.14, 0.335), (2.22, 0.295),
           (2.30, 0.245), (2.37, 0.19), (2.43, 0.135), (2.48, 0.08), (2.51, 0.04), (2.53, 0.0)]
GRILLE_TOP, BAND0, BAND1 = 1.96, 1.93, 2.17
FINS = (90.0, 210.0, 330.0)          # one behind, two flanking the front
FIN = [(0.24, 1.08), (0.38, 1.06), (0.52, 0.98), (0.64, 0.84), (0.73, 0.66), (0.79, 0.47), (0.83, 0.31),
       (0.85, 0.20), (0.56, 0.20), (0.54, 0.30), (0.49, 0.39), (0.41, 0.46), (0.31, 0.51), (0.22, 0.53)]
FIN_T = 0.13
MERIDIANS = 12

WEIGHTS = {"Grille": 1.8, "Ribs": 0.8, "Tip": 1.0, "Band": 0.7, "Body": 0.9, "Fin*": 1.0, "Pad": 1.0,
           "LitPort": 0.5, "Bezel": 0.4, "Collar": 0.5, "Nozzle": 0.6, "Neon*": 0.2}
ATTACH = {}
INFO = dict(tier=9, name="Rocket microphone", category="microphone",
            notes="A retro-futurist rocket: chrome grille nose cone, cream enamel tip, red band with a lit porthole, "
                  "three red fins as the stand on a hazard-striped launch pad. NeonGlowA is the exhaust flame.")
VIEWS = [("player", (0.25, -1.0, 0.95)), ("front", (0.0, -1.0, 0.15)), ("side", (1.0, 0.0, 0.2)),
         ("back right", (0.7, 1.0, 0.45)), ("above", (0.15, -0.35, 1.3)), ("front left, low", (-0.8, -1.0, 0.04))]
WITH = [dict(slug="desk-tier-09-v3", at=(-3.7, 0.85, -2.95))]
VIEWS_WITH = [("player", (0.1, -1.0, 0.85)), ("front", (0.0, -1.0, 0.25)), ("above", (0.2, -0.5, 1.3))]


def radius(z):
    zs, rs = zip(*CAPSULE)
    return float(np.interp(z, zs, rs))


def span(z0, z1, out=0.0):
    """The capsule's outline between two heights, pushed out by `out`."""
    pts = [(radius(z0) + out, z0)] + [(r + out, z) for z, r in CAPSULE if z0 < z < z1] + [(radius(z1) + out, z1)]
    return pts


def make():
    c = H.Asset(MOD)
    add = c.add

    # the launch pad: two dark steps and a blast dish where the flame lands
    add("Pad", c.t(PAD, 0.10, 0.45), kit.lathe(UPZ, 0.0, 0.0, [
        (1.03, 0.0), (1.04, 0.025), (0.91, 0.13), (0.84, 0.13), (0.82, 0.15), (0.82, 0.21),
        (0.79, 0.23), (0.42, 0.23), (0.38, 0.20), (0.30, 0.18), (0.0, 0.18)], sides=48))

    # the body: short, cream, tapering into the exhaust bell
    add("Body", c.t(CREAM, 0.50, 0.75), kit.lathe(UPZ, 0.0, 0.0, [
        (0.20, 0.60), (0.27, 0.64), (0.32, 0.72), (0.35, 0.84), (0.36, 0.98), (0.35, 1.10), (0.0, 1.13)],
        sides=SIDES, soft=True))
    add("Collar", c.t(CHROME, 0.5, 0.9), kit.lathe(UPZ, 0.0, 0.0, [
        (0.30, 1.08), (0.39, 1.09), (0.41, 1.11), (0.41, 1.17), (0.39, 1.19), (0.0, 1.19)], sides=SIDES))
    add("Nozzle", c.t(CHROME, 0.3, 0.7), kit.lathe(UPZ, 0.0, 0.0, [
        (0.21, 0.64), (0.22, 0.56), (0.25, 0.48), (0.28, 0.42), (0.26, 0.40), (0.21, 0.45), (0.14, 0.52),
        (0.0, 0.55)], sides=SIDES))
    # the exhaust: a short flame from inside the bell down onto the dish
    add("NeonA_Flame", c.t(FLAME, 0.5, 0.9), kit.lathe(UPZ, 0.0, 0.0, [
        (0.0, 0.19), (0.05, 0.21), (0.12, 0.25), (0.19, 0.31), (0.235, 0.38), (0.24, 0.44), (0.20, 0.50), (0.0, 0.53)],
        sides=24, soft=True))

    # the nose section: grille, red band, cream tip
    grille = [(r, z) for r, z in span(1.17, GRILLE_TOP)]
    add("Grille", c.t(CHROME, 0.35, 0.9), kit.lathe(UPZ, 0.0, 0.0, [(0.0, 1.16)] + grille + [(0.0, GRILLE_TOP)],
                                                    sides=SIDES, soft=True))
    band = span(BAND0, BAND1, 0.035)
    add("Band", c.t(RED, 0.40, 0.70), kit.lathe(UPZ, 0.0, 0.0, [(radius(BAND0) - 0.01, BAND0 - 0.005)] + band +
                                                [(radius(BAND1) - 0.01, BAND1 + 0.005)], sides=SIDES))
    tip = span(BAND1 - 0.01, 2.53)
    add("Tip", c.t(CREAM, 0.55, 0.85), kit.lathe(UPZ, 0.0, 0.0, [(0.0, BAND1 - 0.01)] + tip, sides=SIDES, soft=True))

    # the cage: chrome meridians over the mesh and one ring round its widest
    for k in range(MERIDIANS):
        a = 2.0 * math.pi * (k + 0.5) / MERIDIANS
        zs = np.linspace(1.19, GRILLE_TOP - 0.01, 11)
        path = [(math.cos(a) * (radius(z) + 0.006), math.sin(a) * (radius(z) + 0.006), z) for z in zs]
        c.soft("Ribs", c.t(CHROME, 0.5, 0.95), F.sweep(path, F.circle(0.022, 6), ends="flat"))
    ring = [(math.cos(2 * math.pi * j / 48) * 0.534, math.sin(2 * math.pi * j / 48) * 0.534, 1.55) for j in range(48)]
    c.soft("Ribs", c.t(CHROME, 0.5, 0.95), F.sweep(ring, F.circle(0.026, 6), closed=True))

    # the porthole, in the band's front
    zc = (BAND0 + BAND1) / 2
    lean = math.atan2(radius(BAND0) - radius(BAND1), BAND1 - BAND0)
    n = (0.0, -math.cos(lean), math.sin(lean))
    rc = radius(zc) + 0.035
    o = (0.0, -rc, zc)
    fr = Frame(o, n, up=(0.0, math.sin(lean), math.cos(lean)))
    add("Bezel", c.t(CHROME, 0.5, 0.95), kit.lathe(fr, 0.0, 0.0, [
        (0.0, -0.05), (0.125, -0.05), (0.125, 0.012), (0.110, 0.034), (0.088, 0.032), (0.084, 0.012), (0.0, 0.012)],
        sides=28))
    add("LitPort", c.t(FLAME, 0.6, 0.95), kit.lathe(fr, 0.0, 0.0, [(0.0, 0.0), (0.086, 0.0), (0.086, 0.018),
                                                                    (0.055, 0.03), (0.0, 0.034)], sides=28, soft=True))

    # three swept fins: the stand
    for turn in FINS:
        a = math.radians(turn)
        ffr = Frame((0.0, 0.0, 0.0), (math.sin(a), -math.cos(a), 0.0), up=(0.0, 0.0, 1.0))
        bm = kit.prism(ffr, FIN, -FIN_T / 2, FIN_T / 2)
        kit.bevel(bm, 0.03, segs=2)
        add(f"Fin{int(turn)}", c.t(RED, 0.30, 0.65), bm)
        # a chrome shoe where each fin lands on the pad
        sfr = Frame((math.cos(a) * 0.70, math.sin(a) * 0.70, 0.0), (0.0, 0.0, 1.0), up=(math.cos(a), math.sin(a), 0.0))
        shoe = kit.prism(sfr, kit.rrect(0.0, 0.0, 0.20, 0.34, 0.06), 0.21, 0.27)
        kit.bevel(shoe, 0.015, segs=1)
        add("Shoe", c.t(CHROME, 0.4, 0.8), shoe)
    return c.done()


# --------------------------------------------------------------------------- paint
def chrome(p, mask, glow=0.0):
    """Polished chrome as a stylised environment: a bright sky above, a dark horizon band, the
    warm desk below, and the exhaust's orange caught on what faces down."""
    if not mask.any():
        return
    N = p.N[mask]
    z = N[:, 2]
    sky = np.array([0.86, 0.90, 0.96])
    horizon = np.array([0.20, 0.22, 0.27])
    ground = np.array([0.46, 0.38, 0.32])
    t_up = jp.smooth(-0.05, 0.55, z)[:, None]
    t_dn = jp.smooth(-0.05, -0.6, z)[:, None]
    env = horizon * (1 - t_up) * (1 - t_dn) + sky * t_up + ground * t_dn
    side = 0.5 + 0.5 * np.sin(np.arctan2(N[:, 1], N[:, 0]) * 2.0 + 0.6)
    env = env * (0.88 + 0.18 * side[:, None])
    p.colour[mask] = np.clip(0.25 * p.colour[mask] + 0.75 * env, 0, 1)
    jp.gloss(p, mask, LIGHT, power=24.0, amount=0.8, colour=(1.0, 1.0, 1.0))
    if glow:
        jp.bounce(p, mask, colour=(1.0, 0.52, 0.16), amount=glow)


def paint(p, c):
    P = p.P
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    theta = np.arctan2(y, x)
    rr = np.hypot(x, y)

    grille, ribs = H.part(p, "Grille"), H.part(p, "Ribs")
    cream, red = H.part(p, "Body", "Tip"), H.part(p, "Band", "Fin*")
    metal = H.part(p, "Collar", "Bezel", "Shoe")
    bell = H.part(p, "Nozzle")
    pad, flame, port = H.part(p, "Pad"), H.part(p, "Neon*"), H.part(p, "LitPort")

    # the grille: a woven diamond mesh, bright wires over dark holes, holes darker deeper in the cage
    g = grille
    u = theta[g] * 0.5
    v = z[g]
    pitch = 0.07
    a = np.abs(((u + v) / pitch) % 1.0 - 0.5)
    b = np.abs(((u - v) / pitch) % 1.0 - 0.5)
    wire = np.clip(jp.smooth(0.30, 0.44, np.maximum(a, b)), 0, 1)
    hole = np.array([0.07, 0.07, 0.09])
    p.colour[g] = jp.mix(hole, p.colour[g], wire[:, None])
    p.colour[g] = jp.mix(p.colour[g], np.array([0.10, 0.10, 0.12]), 0.35 * jp.smooth(1.5, 1.2, z[g])[:, None])

    # enamel: a calm, even surface with slow life in it
    p.vary(cream, 0.04, 0.5, seed=3, warm=0.03)
    p.vary(red, 0.04, 0.5, seed=5)

    # the pad: dark machined metal, hazard stripes round its rim, scorched in its dish
    p.vary(pad, 0.06, 0.4, seed=8)
    # the sloped skirt carries the stripes: seen from above, a band round the pad, not a loud ring
    rim = pad & (rr > 0.905) & (z > 0.024) & (z < 0.128)
    phase = (theta[rim] * 13 / math.pi + z[rim] * 12.0) % 2.0
    stripe = jp.smooth(0.92, 1.08, np.abs(phase - 1.0) * 2.0)
    yellow, black = np.array([0.86, 0.56, 0.07]), np.array([0.07, 0.065, 0.07])
    p.colour[rim] = jp.mix(yellow, black, stripe[:, None])
    dish = pad & (rr < 0.43) & (z > 0.15)
    p.colour[dish] = jp.mix(p.colour[dish], np.array([0.05, 0.04, 0.04]), 0.6 * jp.smooth(0.42, 0.18, rr[dish])[:, None])
    H.jobs(p, c, "colour")

    # light and shadow, each family with its own hue
    p.occlude(0.75)
    M.ramp(p, cream, light=LIGHT, amount=0.24, sky=0.12, shift=0.05, warm=0.12, cool=0.02, rich=0.25, pale=0.08)
    M.ramp(p, red, light=LIGHT, amount=0.26, sky=0.12, shift=0.03, warm=0.01, cool=0.95, rich=0.25, pale=0.06)
    p.light(LIGHT, amount=0.22, sky=0.10, mask=pad | grille)
    chrome(p, metal | ribs, glow=0.25)
    # the bell is heat-blued, darker than the cream above it: burnt steel, hottest at its lip
    chrome(p, bell, glow=0.0)
    p.colour[bell] = p.colour[bell] * np.array([0.40, 0.41, 0.46])
    # the grille's wires are chrome too: lifted where they face the sky
    up = jp.smooth(0.0, 0.8, p.N[g][:, 2])
    p.colour[g] = np.clip(p.colour[g] * (0.85 + 0.45 * up[:, None] * wire[:, None]), 0, 1)
    jp.gloss(p, g, LIGHT, power=10.0, amount=0.35, colour=(0.95, 0.97, 1.0))

    # enamel gloss: one soft highlight each, and a faint caught edge on the fins
    jp.gloss(p, cream, LIGHT, power=16.0, amount=0.45, colour=(1.0, 0.98, 0.92))
    jp.gloss(p, red, LIGHT, power=16.0, amount=0.40, colour=(1.0, 0.85, 0.75))
    p.edges(0.018, 0.16, mask=H.part(p, "Fin*"), colour=(1.0, 0.85, 0.75))
    p.edges(0.014, 0.10, mask=pad)

    # what is lit: the flame (white-hot in its core, orange at the skin) and the porthole
    lit = H.lit(p)
    p.colour[lit] = p.base[lit]
    H.jobs(p, c, "lit")
    if flame.any():
        k = np.clip(0.5 - 0.5 * p.N[flame][:, 2], 0, 1)
        p.colour[flame] = jp.mix(np.array([1.0, 0.45, 0.08]), np.array([1.0, 0.86, 0.55]), k[:, None])
    if port.any():
        q = np.hypot(x[port], z[port] - (BAND0 + BAND1) / 2)
        p.colour[port] = jp.mix(np.array([1.0, 0.93, 0.62]), np.array([1.0, 0.62, 0.18]), jp.smooth(0.0, 0.08, q)[:, None])
        glint = (np.hypot(x[port] - 0.025, z[port] - (BAND0 + BAND1) / 2 - 0.03) < 0.018)
        pc = p.colour[port]
        pc[glint] = 1.0
        p.colour[port] = pc

    # the exhaust's heat on everything near it: the dish, the bell, the fins' inner faces
    rest = ~(lit | flame)
    p.spill(flame, (1.0, 0.46, 0.10), radius=0.36, amount=1.0, onto=rest, points=1500, seed=3)
    p.spill(flame, (0.80, 0.16, 0.05), radius=0.75, amount=0.3, onto=rest & ~grille, points=800, seed=4)
    p.spill(port, (1.0, 0.70, 0.25), radius=0.08, amount=0.5, onto=rest & H.part(p, "Bezel", "Band"), points=300, seed=5)
