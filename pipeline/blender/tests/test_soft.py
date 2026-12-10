"""Technical test of jamnova_soft (C93): cushions from low cages, sweeps and thick sheets.

Each check is a measured fact: closed and facing outwards, where the form lies, how much it
holds, what it costs in triangles, that a seam is held, a crown raised, a side pinched, an end
domed, a section kept upright or tapered."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness
import jamnova_soft as F

T = harness.Run("soft")


def co(s):
    return np.array([v.co[:] for v in s.bm.verts])


def sound(label, s):
    c = s.check()
    T.check(f"{label} is closed and faces outwards", c["sound"], f"({c})")
    return c


def width_at(s, axis, coord, at, tol=0.03):
    """The extent of the surface's points along `axis` among those lying near `coord` = `at`."""
    p = co(s)
    near = np.abs(p[:, coord] - at) < tol
    return float(np.ptp(p[near][:, axis])) if near.sum() > 1 else 0.0


T.section("a boxed cushion from a low cage")
W, D, H = 2.0, 1.6, 0.4
s, seams = F.pillow(W, D, H, rounding=0.12, crown=0.06, seam=1.0)
c = sound("the cushion", s)
p = co(s)
T.near("it is as wide as asked", float(np.ptp(p[:, 0])), W, 0.03)
T.near("and as deep", float(np.ptp(p[:, 1])), D, 0.03)
T.near("it stands on its foot", float(p[:, 2].min()), 0.0, 0.01)
top = float(p[:, 2].max())
T.between("its top is crowned above its thickness", top, H + 0.02, H + 0.065)
edge = p[(np.abs(p[:, 0]) > 0.85) & (np.abs(p[:, 1]) < 0.1)][:, 2].max()
T.check("the crown is in the middle: higher there than near the edge", top > edge + 0.02, f"({top}, {edge})")
T.between("it is nearly the box it was drawn in (corners rounded)", c["volume"] / (W * D * H), 0.88, 1.06)
T.check("one subdivision of a low cage stays light", c["triangles"] <= 1400, f"({c['triangles']})")
T.equal("a boxed cushion has two seams", len(seams), 2)
T.near("the upper seam runs round its top edge", float(np.mean([q[2] for q in seams[1]])), H, 0.01)
T.near("and is as wide as the cushion", float(np.ptp([q[0] for q in seams[1]])), W, 0.05)
melted, _ = F.pillow(W, D, H, rounding=0.12, crown=0.06, seam=0.0)
T.check("a held seam keeps the cushion fuller than a melted one", c["volume"] > melted.check()["volume"] + 0.01,
        f"({c['volume']}, {melted.check()['volume']})")
heavy, _ = F.pillow(W, D, H, rounding=0.12, levels=2)
T.check("a second level costs four times the faces", abs(heavy.check()["faces"] / s.check()["faces"] - 4.0) < 0.01)

T.section("a knife-edge cushion and a D-shaped one")
k, kseams = F.pillow(1.4, 1.4, 0.5, boxed=False, pinch=0.35, crown=0.0)
sound("the knife-edge cushion", k)
T.equal("it has one seam", len(kseams), 1)
T.near("round its middle", float(np.mean([q[2] for q in kseams[0]])), 0.25, 0.01)
T.check("its side is pinched: wider at the seam than near the top",
        width_at(k, 0, 2, 0.25, 0.02) > width_at(k, 0, 2, 0.45, 0.03) + 0.1)
dd, _ = F.pillow(2.0, 2.0, 0.4, plan=F.plan_d(2.0, 2.0, back=-1), rounding=0.1)
sound("the D-shaped cushion", dd)
back, front = co(dd)[co(dd)[:, 1] < -0.7], co(dd)[co(dd)[:, 1] > 0.7]
T.check("its back half is round and its front square", np.ptp(back[:, 0]) < np.ptp(front[:, 0]) - 0.4,
        f"({np.ptp(back[:, 0])}, {np.ptp(front[:, 0])})")

def band(s, z):
    """How far the middle of a side stands out at height z."""
    p = co(s)
    side = p[(np.abs(p[:, 1]) < 0.05) & (np.abs(p[:, 2] - z) < 0.004)]
    return float(side[:, 0].max())


plain, _ = F.pillow(1.6, 1.6, 0.5, rounding=0.12, crown=0.0)
full, _ = F.pillow(1.6, 1.6, 0.5, rounding=0.12, crown=0.0, belly=0.06)
sound("a cushion with a swelling band", full)
T.between("its band swells about as far as asked, most at its middle", band(full, 0.25) - band(plain, 0.25), 0.04, 0.06)
T.check("and not at its seams", abs(band(full, 0.003) - band(plain, 0.003)) < 0.002)

T.section("sweeps")
r, L = 0.1, 2.0
tube = F.sweep([(x, 0.0, 0.0) for x in np.linspace(0, L, 9)], r, ends="flat")
c = sound("a straight tube with flat ends", tube)
area = 0.5 * 12 * r * r * math.sin(2 * math.pi / 12)
T.near("holds its section's area times its length", c["volume"], area * L, area * L * 0.01)
dome = F.sweep([(x, 0.0, 0.0) for x in np.linspace(0, L, 9)], r, ends="round")
sound("a tube with round ends", dome)
T.between("round ends add about a radius at each end", float(np.ptp(co(dome)[:, 0])), L + 1.8 * r, L + 2.0 * r)
R = 1.0
loop = F.sweep([(R * math.cos(t), R * math.sin(t), 0.0) for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)], r, closed=True)
c = sound("a closed loop", loop)
T.near("a ring holds its section times its centre line", c["volume"], area * 2 * math.pi * R, area * 2 * math.pi * R * 0.02)
plank = [(-0.2, -0.05), (0.2, -0.05), (0.2, 0.05), (-0.2, 0.05)]
arc = [(math.cos(t), math.sin(t), 0.0) for t in np.linspace(0, math.pi, 16)]
wall = F.sweep(arc, plank, up=(0, 0, 1), ends="flat")
sound("a flat section along an arc in plan", wall)
T.near("kept upright, it stays its own height", float(np.ptp(co(wall)[:, 2])), 0.10, 1e-6)
cone = F.sweep([(0.0, 0.0, z) for z in np.linspace(0, 1, 6)], r, scale=np.linspace(1.0, 0.2, 6), ends="flat")
sound("a tapered tube", cone)
tipr = np.hypot(*co(cone)[co(cone)[:, 2] > 0.999][:, :2].T).max()
T.near("its last section is a fifth the size", float(tipr), 0.2 * r, 1e-6)
flute = F.sweep([(x, 0.0, 0.0) for x in np.linspace(0, 1, 11)], r, ends="flat",
                shape=lambda i, s, j, a, b: (a * 1.5, b * 1.5) if i == 5 else (a, b))
reach = np.hypot(co(flute)[:, 1], co(flute)[:, 2])
T.near("the shape hook moves the sections it is asked to", float(reach.max()), 1.5 * r, 1e-6)

T.section("thick sheets")
flat = F.shell(lambda u, v: (u, v, 0.0), 8, 8, 0.1, rim=0.0)
c = sound("a flat sheet", flat)
T.near("holds its area times its thickness", c["volume"], 0.1, 0.001)
T.near("its face is where it was drawn and its back behind", float(co(flat)[:, 2].max()), 0.0, 1e-9)
rounded = F.shell(lambda u, v: (u, v, 0.0), 8, 8, 0.1, rim=0.5)
T.check("a round rim bulges past the flat one", rounded.check()["volume"] > c["volume"] + 0.001)
bowl = F.shell(lambda u, v: (math.cos(math.pi * u), v, math.sin(math.pi * u)), 16, 6,
               lambda u, v: 0.05 + 0.05 * v, both=True)
sound("a curved sheet of varying thickness", bowl)

T.done()
