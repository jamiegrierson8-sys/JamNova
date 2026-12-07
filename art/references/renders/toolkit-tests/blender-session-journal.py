"""Journal of radio: how it was made, one step at a time.

Each `# %%` cell is a step. `setup` runs before every step, and every step runs on its own:
what earlier steps made is found by name. `jamnova_session.replay(<this file>)` builds it again.
"""

# %% setup
import math

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

import jamnova_bake as bake
import jamnova_kit as kit
from jamnova_organic import Clay, ball, capsule, ellipsoid, limb
from jamnova_surface import Surface

WIDE, DEEP, TALL = 1.5, 0.85, 3.4          # the body, in studs
SPLIT = 1.3                                # where the speaker ends and the screen begins


def ring(x, y, z, radius, sides=8):
    """A flat ring of points round (x, y) at height z."""
    return [(x + radius * math.cos(i * math.tau / sides), y + radius * math.sin(i * math.tau / sides), z) for i in range(sides)]


# %% 1: block out the body
# A handheld radio, as a test piece of my own. Studs; the front faces -Y.
body = Surface.box((WIDE, DEEP, TALL), centre=(0, 0, TALL / 2))
body.cut_plane((0, 0, SPLIT), (0, 0, 1))
body.tag(body.faces(facing=(0, -1, 0)), "front")
body.tag(body.faces(facing=(0, 0, 1)), "top")
body.sharp_by_angle(30)
body.object("Body", material=kit.flat_material("RadioShell", "#2f3640"))


# %% 2: a speaker recess and a screen recess in the front
body = Surface.of("Body")
upper = [f for f in body.tagged("front") if f.calc_center_median().z > SPLIT]
lower = [f for f in body.tagged("front") if f.calc_center_median().z < SPLIT]
grille, _, _ = body.recess(upper, depth=0.07, margin=0.2, slope=0.03)
body.tag(grille, "speaker")
screen, _, _ = body.recess(lower, depth=0.05, margin=0.22)
body.tag(screen, "screen")
body.sharp_by_angle(30)
body.write()


# %% 3: alternative A: a short thick antenna and one large knob
# Alternative A: a short thick antenna and one large knob.
x = -WIDE / 2 + 0.32
aerial = Surface.loft([ring(x, 0, TALL, 0.24), ring(x, 0, TALL + 0.14, 0.24), ring(x, 0, TALL + 0.2, 0.17), ring(x, 0, TALL + 1.0, 0.15)])
aerial.sharp_by_angle(30)
aerial.object("Aerial", material=kit.flat_material("RadioRubber", "#16181c"))
k = WIDE / 2 - 0.36
knob = Surface.loft([ring(k, 0, TALL, 0.26, 10), ring(k, 0, TALL + 0.3, 0.26, 10), ring(k, 0, TALL + 0.36, 0.2, 10)])
knob.sharp_by_angle(30)
knob.object("Knob", material=kit.flat_material("RadioAccent", "#e0a12b"))


# %% 4: raise the antenna above its collar
# The stub reads a little short beside the body: raise everything above its collar.
aerial = Surface.of("Aerial")
aerial.move(aerial.verts(where=lambda v: v.co.z > TALL + 0.5), (0, 0, 0.4))
aerial.write()


# %% 5: chamfer the body's four upright corners
# The body is a plain box from the side: chamfer its four upright corners only.
body = Surface.of("Body")
uprights = body.edges(along=(0, 0, 1), where=lambda e: abs(abs(e.verts[0].co.x) - WIDE / 2) < 1e-4 and abs(abs(e.verts[0].co.y) - DEEP / 2) < 1e-4)
body.bevel(uprights, 0.09, shade="hard")
body.write()


# %% 6: a talk bar on the side, thick enough to read
# The talk bar from alternative B, thick enough to read.
bar = Surface.box((0.16, 0.42, 0.95), centre=(-WIDE / 2 - 0.08, 0, TALL * 0.66))
bar.bevel(bar.edges(along=(0, 1, 0), where=lambda e: e.verts[0].co.x < -WIDE / 2 - 0.1), 0.05, shade="hard")
bar.sharp_by_angle(30)
bar.object("Talk", material=bpy.data.materials["RadioAccent"])


# %% 7: a rubber boot round the base: a larger box with soft edges
# The clay boot was swallowed by the body's corners (an ellipsoid is smaller than a box where it matters).
# A boot is a box that is a little larger than the body, with soft edges: the surface tools are the right ones.
boot = Surface.box((WIDE + 0.22, DEEP + 0.22, 0.55), centre=(0, 0, 0.275))
soft = boot.edges(along=(0, 0, 1)) + boot.edges(border_of=boot.faces(facing=(0, 0, 1)))
boot.bevel(soft, 0.08, segments=2, shade="soft")
boot.sharp_by_angle(50)
boot.object("Boot", material=bpy.data.materials["RadioRubber"])


# %% 8: lower the boot clear of the screen
# The boot stands in front of the screen: lower its top edge, and leave its footprint alone.
boot = Surface.of("Boot")
boot.move(boot.verts(where=lambda v: v.co.z > 0.3), (0, 0, -0.2))
boot.write()
