"""Technical test of jamnova_organic: organic modelling and sculpt-like shaping.

Each check is a geometric fact: a fused volume against the analytic one, a brush moving exactly
the points it should by the amount asked, a deformer landing where the mathematics says. With
`--out DIR` it saves a hand grip modelled this way (`organic-pieces.blend`): a test piece of my
own design, not an asset.
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import kdtree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness
import jamnova_organic as jo
from jamnova_organic import Clay, ball, capsule, ellipsoid, limb
from jamnova_surface import Surface
from pieces import grip

T = harness.Run("organic")
SPHERE = 4.0 / 3.0 * math.pi


def radii(clay, centre=(0, 0, 0)):
    return np.linalg.norm(clay.co - np.array(centre, dtype=float), axis=1)


def lens(r1, r2, d):
    """Volume shared by two overlapping spheres."""
    return math.pi * (r1 + r2 - d) ** 2 * (d * d + 2 * d * r2 - 3 * r2 * r2 + 2 * d * r1 + 6 * r2 * r1 - 3 * r1 * r1) / (12 * d)


def asymmetry(clay, axis=0, samples=600):
    """Largest distance from a mirrored point of the skin back to the skin's points."""
    tree = kdtree.KDTree(len(clay.co))
    for i, p in enumerate(clay.co):
        tree.insert(p, i)
    tree.balance()
    worst = 0.0
    for i in np.linspace(0, len(clay.co) - 1, samples).astype(int):
        p = clay.co[i].copy()
        p[axis] = -p[axis]
        worst = max(worst, tree.find(p)[2])
    return worst


# ---------------------------------------------------------------------- mass
T.section("volumes fused into one skin")
c = Clay(ball((0, 0, 0), 1.0), detail=0.05)
s = c.check()
T.check("a ball: one closed skin facing outwards", s["sound"], f"({s})")
T.near("a ball: volume", s["volume"], SPHERE, 0.03 * SPHERE)
T.between("a ball: the skin is even", s["edge_spread"], 0.0, 0.35)
T.between("a ball: its faces are about the detail asked for", s["edge_mean"], 0.03, 0.07)
c = Clay([ball((-0.3, 0, 0), 0.5), ball((0.3, 0, 0), 0.5)], detail=0.03)
s = c.check()
T.check("two overlapping balls: one skin", s["sound"] and s["skins"] == 1, f"({s})")
T.near("two overlapping balls: the volume of their union", s["volume"], 2 * SPHERE * 0.125 - lens(0.5, 0.5, 0.6), 0.04)
c = Clay([ball((-1, 0, 0), 0.4), ball((1, 0, 0), 0.4)], detail=0.04)
s = c.check()
T.check("two balls apart are reported as two skins, not sound", s["skins"] == 2 and not s["sound"], f"({s})")
c = Clay(capsule((0, 0, 0), (0, 0, 2), 0.3), detail=0.04)
T.near("a capsule: volume", c.check()["volume"], math.pi * 0.09 * 2 + SPHERE * 0.027, 0.03)
c = Clay(capsule((0, 0, 0), (0, 0, 2), 0.4, 0.2), detail=0.04)
s = c.check()
T.check("a tapering capsule: sound", s["sound"])
T.near("a tapering capsule: bottom", s["low"][2], -0.4, 0.03)
T.near("a tapering capsule: top", s["high"][2], 2.2, 0.03)
c = Clay(limb([(0, 0, 0), (1, 0, 0), (1, 1, 0)], [0.25, 0.2, 0.15]), detail=0.04)
T.check("a limb through three points: one skin", c.check()["sound"])
c = Clay(ellipsoid((0, 0, 0), (1.0, 0.5, 0.25)), detail=0.04)
T.near("an ellipsoid: volume", c.check()["volume"], SPHERE * 0.125, 0.03 * SPHERE * 0.125 + 0.01)
box = Surface.box((1, 1, 1))
c = Clay([box, ball((0.5, 0.5, 0.5), 0.4)], detail=0.04)
T.check("a designed surface and a ball fuse", c.check()["sound"])
T.near("a box and a ball on its corner: volume", c.check()["volume"], 1.0 + SPHERE * 0.064 * 7 / 8, 0.03)

T.section("adding, cutting, remeshing")
c = Clay(ball((0, 0, 0), 1.0), detail=0.05)
c.cut(ball((1, 0, 0), 0.5))
s = c.check()
T.check("cut: one closed skin", s["sound"], f"({s})")
T.near("cut: volume", s["volume"], SPHERE - lens(1.0, 0.5, 1.0), 0.03 * SPHERE)
c.add(ball((-1, 0, 0), 0.5))
s = c.check()
T.check("add: one closed skin", s["sound"], f"({s})")
T.near("add: volume", s["volume"], SPHERE - lens(1.0, 0.5, 1.0) + SPHERE * 0.125 - lens(1.0, 0.5, 1.0), 0.03 * SPHERE)
c = Clay(ball((0, 0, 0), 1.0), detail=0.05)
c.slice((0, 0, 0.5), (0, 0, 1))
s = c.check()
T.check("slice: one closed skin", s["sound"], f"({s})")
T.near("slice: the cap is gone", s["volume"], SPHERE - math.pi * 0.25 * (3 - 0.5) / 3, 0.03 * SPHERE)
T.near("slice: the form ends at the plane", s["high"][2], 0.5, 0.03)
top = c.co[c.normals()[:, 2] > 0.95]
T.check("slice: a flat face where the cut was", len(top) > 100 and float(np.abs(top[:, 2] - 0.5).max()) < 0.03)
c = Clay(ball((0, 0, 0), 1.0), detail=0.05)
fresh = c.check()["edge_spread"]
c.grab((0, 0, 1), 0.9, (0, 0, 1.5))
stretched = c.check()["edge_spread"]
c.remesh()
again = c.check()
T.check("a big grab stretches the skin", stretched > 1.5 * fresh, f"({fresh:.3f} -> {stretched:.3f})")
T.check("remesh makes it even again", again["edge_spread"] < 1.2 * fresh and again["sound"], f"({again['edge_spread']:.3f})")
c.remesh(detail=0.1)
T.check("remesh at a coarser detail: fewer faces", c.check()["faces"] < 0.4 * again["faces"])

# ---------------------------------------------------------------------- brushes
T.section("brushes")
c = Clay(ball((0, 0, 0), 1.0), detail=0.06)
before = radii(c).mean()
c.inflate((0, 0, 0), 5.0, 0.1, falloff="flat")
T.near("inflate everywhere: the radius grows by the amount", radii(c).mean() - before, 0.1, 0.003)
c.inflate((0, 0, 0), 5.0, -0.1, falloff="flat")
T.near("a negative amount sinks it back", radii(c).mean(), before, 0.003)

c = Clay(ball((0, 0, 0), 1.0), detail=0.06)
was = c.co.copy()
far = np.linalg.norm(was - np.array([0, 0, 1.0]), axis=1) >= 0.6
c.grab((0, 0, 1), 0.6, (0, 0, 0.4))
T.check("grab: nothing outside the radius moves", float(np.abs(c.co - was)[far].max()) == 0.0)
T.near("grab: the middle moves by the whole vector", c.co[:, 2].max(), was[:, 2].max() + 0.4, 0.01)
T.check("grab: the move fades with distance", 0.0 < float((c.co - was)[~far][:, 2].min()) < 0.05)
T.check("grab: still one sound skin", c.check()["sound"])

c = Clay(ball((0, 0, 0), 1.0), detail=0.06)
near = np.linalg.norm(c.co - np.array([0, 0, 0.9]), axis=1) < 0.3
c.flatten((0, 0, 0.9), 0.3, normal=(0, 0, 1), through=(0, 0, 0.9), falloff="flat")
T.check("flatten to a given plane at full strength: the region lies on it", float(np.abs(c.co[near][:, 2] - 0.9).max()) < 1e-9)
c = Clay(ball((0, 0, 0), 1.0), detail=0.06)
top_before = c.co[:, 2].max()
c.flatten((0, 0, 1.0), 0.5, strength=0.5)
T.check("flatten to the region's own plane at half strength: the dome is lower, not flat",
        0.005 < top_before - c.co[:, 2].max() < 0.12, f"({top_before - c.co[:, 2].max():.4f})")
c = Clay(capsule((0, 0, 0), (0, 0, 2), 0.3), detail=0.04)
was = c.co.copy()
back = c.normals()[:, 1] < -0.05
c.flatten((0, 0.3, 1.0), 0.8, normal=(0, 1, 0), strength=0.8, facing=(0, 1, 0))
T.check("facing=: a wide brush on a thin form leaves the far side alone", float(np.abs(c.co - was)[back].max()) == 0.0
        and float(np.abs(c.co - was)[~back].max()) > 0.03)

c = Clay(ball((0, 0, 0), 1.0), detail=0.06)
was = c.co.copy()
c.draw((0, 0, 1), 0.5, 0.2)
moved = c.co - was
T.check("draw: the region moves along one direction (here straight up)",
        float(np.abs(moved[:, :2]).max()) < 0.02 and 0.19 < float(moved[:, 2].max()) <= 0.2001, f"({np.abs(moved[:, :2]).max():.4f}, {moved[:, 2].max():.4f})")

equator = [(math.cos(a), math.sin(a), 0.0) for a in np.linspace(0, 2 * math.pi, 49)]
c = Clay(ball((0, 0, 0), 1.0), detail=0.05)
r0 = radii(c)
band = np.abs(c.co[:, 2]) < 0.02
clear = np.abs(c.co[:, 2]) > 0.2
c.crease(equator, radius=0.15, depth=0.08, falloff="smooth")
T.near("crease: the line is cut to the depth asked", float((r0 - radii(c))[band].mean()), 0.08, 0.006)
T.check("crease: nothing beyond its radius moves", float(np.abs(radii(c) - r0)[clear].max()) < 1e-9)
T.check("crease: still sound", c.check()["sound"])
c = Clay(ball((0, 0, 0), 1.0), detail=0.05)
r0 = radii(c)
band = np.abs(c.co[:, 2]) < 0.02
c.ridge(equator, radius=0.15, height=0.08)
T.near("ridge: the line is raised by the height asked", float((radii(c) - r0)[band].mean()), 0.08, 0.006)
d0 = c._path_distance(equator)[0]
c.pinch(equator, radius=0.2, strength=0.5, falloff="flat")
d1 = c._path_distance(equator)[0]
inside = (d0 > 0.03) & (d0 < 0.18)
T.near("pinch at half strength: every point in reach is now half as far from the line",
       float((d1[inside] / d0[inside]).mean()), 0.5, 0.01)
T.check("pinch: nothing beyond its radius moves", float(np.abs(d1 - d0)[d0 > 0.2].max()) < 1e-9)

c = Clay(ball((0, 0, 0), 1.0), detail=0.05)
volume = c.check()["volume"]
c.noise(scale=0.25, amount=0.06, seed=3)
rough = radii(c).std()
T.check("noise: the skin is now irregular", rough > 0.012, f"({rough:.4f})")
T.check("noise: no higher than the amount asked", float(np.abs(radii(c) - 1.0).max()) < 0.06 + 0.03)
d = Clay(ball((0, 0, 0), 1.0), detail=0.05)
d.noise(scale=0.25, amount=0.06, seed=3)
T.check("noise: the same seed gives the same form", float(np.abs(c.co - d.co).max()) == 0.0)
d = Clay(ball((0, 0, 0), 1.0), detail=0.05)
d.noise(scale=0.25, amount=0.06, seed=4)
T.check("noise: another seed gives another", float(np.abs(c.co - d.co).max()) > 0.01)
# Fine roughness (lumps about two faces across) and broad lumps (about ten) behave differently.
# A fresh ball is not perfectly round (it is faceted), so roughness is measured over and above that.
plain_ball = radii(Clay(ball((0, 0, 0), 1.0), detail=0.05)).var()


def roughness(clay):
    return math.sqrt(max(radii(clay).var() - plain_ball, 0.0))


fine = Clay(ball((0, 0, 0), 1.0), detail=0.05)
jitter = np.random.default_rng(1).uniform(-0.02, 0.02, len(fine.co))      # every point on its own: the finest roughness there is
fine.co = fine.co + jitter[:, None] * fine.normals()
rough_fine, volume_fine = roughness(fine), fine.check()["volume"]
fine.smooth(repeat=20, strength=0.6, keep_volume=True)
T.check("smooth keeping volume: fine roughness goes", roughness(fine) < 0.35 * rough_fine, f"({rough_fine:.4f} -> {roughness(fine):.4f})")
T.near("smooth keeping volume: the form does not shrink", fine.check()["volume"], volume_fine, 0.01 * volume_fine)
broad = Clay(ball((0, 0, 0), 1.0), detail=0.05)
broad.noise(scale=0.5, amount=0.08, seed=5, octaves=1)
rough_broad, volume_broad = roughness(broad), broad.check()["volume"]
kept = Clay(ball((0, 0, 0), 1.0), detail=0.05)
kept.noise(scale=0.5, amount=0.08, seed=5, octaves=1)
kept.smooth(repeat=20, strength=0.6, keep_volume=True)
T.check("smooth keeping volume: broad lumps stay (they are shape)", roughness(kept) > 0.8 * rough_broad, f"({rough_broad:.4f} -> {roughness(kept):.4f})")
broad.smooth(repeat=150, strength=0.6)
T.check("plain smooth: broad lumps flatten too", roughness(broad) < 0.5 * rough_broad, f"({rough_broad:.4f} -> {roughness(broad):.4f})")
T.check("plain smooth: and the form shrinks a little", broad.check()["volume"] < 0.995 * volume_broad)
c = Clay(ball((0, 0, 0), 1.0), detail=0.05)
c.noise(scale=0.25, amount=0.06, seed=3)
was = c.co.copy()
c.smooth(at=(0, 0, 1), radius=0.4, repeat=10)
changed = np.linalg.norm(c.co - was, axis=1)
far = np.linalg.norm(was - np.array([0, 0, 1.0]), axis=1) >= 0.4
T.check("smooth in one place leaves the rest alone", float(changed[far].max()) == 0.0 and float(changed[~far].max()) > 0.003)

c = Clay(ball((0, 0, 0), 1.0), detail=0.06)
was = c.co.copy()
c.inflate((0, 0, 0), 5.0, 0.1, falloff="flat", only=lambda p, n: p[:, 2] > 0.0)
lower = was[:, 2] <= 0.0
T.check("only=: a brush limited to the upper half", float(np.abs(c.co - was)[lower].max()) == 0.0
        and float(np.linalg.norm(c.co - was, axis=1)[~lower].min()) > 0.09)

# ---------------------------------------------------------------------- symmetry
T.section("symmetry")
a = Clay(ball((0, 0, 0), 1.0), detail=0.06, symmetry="X")
b = Clay(ball((0, 0, 0), 1.0), detail=0.06)
a.inflate((0, 0, 1), 0.5, 0.1)
b.inflate((0, 0, 1), 0.5, 0.1)
T.check("a stroke on the mirror plane is not doubled", float(np.abs(a.co - b.co).max()) < 1e-9)
base = asymmetry(a)
was = a.co.copy()
a.grab((0.6, 0, 0.7), 0.5, (0.25, 0, 0.2))
a.crease([(0.5, -0.8, 0.2), (0.7, 0.0, 0.5), (0.5, 0.8, 0.2)], 0.12, 0.05)
T.check("a stroke off the plane is mirrored: the form stays symmetric", asymmetry(a) < max(base, 0.02) + 0.01, f"({base:.4f} -> {asymmetry(a):.4f})")
moved = np.linalg.norm(a.co - was, axis=1)
T.check("both sides moved, and by the same amount",
        moved[was[:, 0] > 0.3].max() > 0.25 and abs(moved[was[:, 0] > 0.3].max() - moved[was[:, 0] < -0.3].max()) < 0.01)
a.grab((0.9, 0, 0), 0.4, (0.2, 0, 0), only=lambda p, n: p[:, 0] > 0)      # break the symmetry on purpose
T.check("limited to one side, the form is lopsided", asymmetry(a) > 0.05)
a.symmetrize()
T.check("symmetrize: exact again, and sound", asymmetry(a) < 1e-5 and a.check()["sound"], f"({asymmetry(a):.6f})")

# ---------------------------------------------------------------------- the form as a whole
T.section("taper, twist, bend")
c = Clay(capsule((0, 0, 0), (0, 0, 2), 0.3), detail=0.04)
volume = c.check()["volume"]
c.bend((0, 0, 0.5), (0, 0, 1.5), 90, towards=(1, 0, 0))
s = c.check()
arc = 1.0 / (math.pi / 2)
T.near("bend a quarter turn: the far end now points along +x", s["high"][0], arc + 0.5 + 0.3, 0.03)
T.near("bend: the top of the arc", s["high"][2], 0.5 + arc + 0.3, 0.03)
T.near("bend: volume kept", s["volume"], volume, 0.03 * volume)
T.check("bend: what lay before the start has not moved", abs(s["low"][2] + 0.3) < 0.03 and s["sound"])
c = Clay(ellipsoid((0, 0, 0), (0.6, 0.2, 1.0)), detail=0.03)
c.twist((0, 0, -1), (0, 0, 1), 90)
ring = c.co[np.abs(c.co[:, 2] - 0.5) < 0.04][:, :2]
values, vectors = np.linalg.eigh(np.cov(ring.T))
long_axis = vectors[:, np.argmax(values)]
angle = math.degrees(math.atan2(long_axis[1], long_axis[0])) % 180
T.near("twist: a section three quarters of the way along has turned three quarters of the angle", angle, 67.5, 4.0)
T.check("twist: sound", c.check()["sound"])
c = Clay(capsule((0, 0, 0), (0, 0, 2), 0.3), detail=0.04)
c.taper((0, 0, 0), (0, 0, 2), to=0.5)
ring = c.co[np.abs(c.co[:, 2] - 1.5) < 0.05]
T.near("taper: three quarters of the way along, sections are 0.625 of their size", float(np.linalg.norm(ring[:, :2], axis=1).mean()), 0.3 * 0.625, 0.012)

# ---------------------------------------------------------------------- output
T.section("output")
c = Clay(ball((0, 0, 0), 0.5), detail=0.05)
ob = c.object("JN_clay_test", collection="JN_test")
T.equal("object: triangles as counted", sum(len(p.vertices) - 2 for p in ob.data.polygons), c.check()["triangles"])
T.check("object: smooth shaded", all(p.use_smooth for p in ob.data.polygons))
c.inflate((0, 0, 0), 5.0, 0.2, falloff="flat")
T.near("object: a copy, untouched by later work on the clay", max(v.co.length for v in ob.data.vertices), 0.5, 0.03)


# ---------------------------------------------------------------------- a piece to look at
T.section("a path that hugs the skin")
c = Clay(ball((0, 0, 0), 1.0), detail=0.05)
path = c.trace([(1.5, 0, 0), (1.2, 1.2, 0), (0, 1.5, 0)])
steps = np.linalg.norm(path[1:] - path[:-1], axis=1)
T.check("trace: every point lies on the skin", float(np.abs(np.linalg.norm(path, axis=1) - 1.0).max()) < 0.03)
T.check("trace: in even steps from one end to the other", 10 <= len(path) <= 40 and float(steps.max()) < 0.2
        and path[0][0] > 0.97 and path[-1][1] > 0.97, f"({len(path)} points, longest step {steps.max():.3f})")

T.section("a form made with them")
g = grip()
state = g.check()
T.check("grip: one closed skin facing outwards", state["sound"], f"({state})")
T.near("grip: stands on a flat base", state["low"][2], 0.03, 0.02)
mount = g.co[(g.normals()[:, 0] > 0.95) & (g.co[:, 1] > 0.0) & (np.abs(g.co[:, 2] - 0.75) < 0.4)]
T.check("grip: the face that meets the camera is flat", len(mount) > 50 and float(np.abs(mount[:, 0] - 0.40).max()) < 0.02,
        f"({len(mount)} points, worst {np.abs(mount[:, 0] - 0.40).max() if len(mount) else None})")
print(f"[organic] grip: {state['triangles']} triangles, volume {state['volume']:.3f}, "
      f"{state['high'][2] - state['low'][2]:.2f} studs tall")

out = harness.out_dir()
if out:
    g.object("OR_grip", collection="JN_organic")
    col = bpy.data.collections.get("JN_test")
    for o in list(col.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(col)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "organic-pieces.blend"))

T.done()
