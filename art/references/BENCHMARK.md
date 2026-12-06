# The benchmark: the approved gaming PC, and how it was reached

`gaming-pc-hs-v3` is the reference asset for JamNova's artistic standard. The user, 2026-12-06:
"This is perfect. I'm extremely happy with the final result, and I consider this asset
officially approved." "This is our new approved baseline." "Do not make any further changes to
the approved PC itself." (ART_STYLE C33.)

Look at it before any manufactured or built asset. What it teaches is meant to transfer; its
numbers are not: "Avoid creating rigid universal rules from decisions that were specific to
this PC. The objective is transferable artistic judgement."

## Where it is

| | |
|---|---|
| Reference model (tracked; read-only) | `benchmark/gaming-pc-hs-v3.glb`, the approved export |
| Its predecessors, for comparison | `benchmark/history/1-gaming-pc-v5-moulded-toy.glb`, `2-gaming-pc-hs-test-stripped.glb`, `3-gaming-pc-hs-v2-revision.glb` |
| Captures | `renders/gaming-pc-hs-v3/` (six views, close-ups, beside its predecessor); `renders/gaming-pc-hs-v2/v2-three-versions-viewport.png` (the first three side by side, solid and wireframe) |
| Build script (do not edit) | `pipeline/blender/builds/gaming_pc_hs_v3.py`; its helpers now live in `pipeline/blender/jamnova_kit.py` for other assets |
| Reviews | `renders/gaming-pc/` (V5), `renders/gaming-pc-hs/`, `renders/gaming-pc-hs-v2/`, `renders/gaming-pc-hs-v3/` |
| Working scene and exports (not tracked; rebuilt from the scripts) | `assets/blender/gaming-pc-hs.blend`, `assets/roblox-ready/gaming-pc-hs-v3/` |

Open the models with `pipeline/blender/ref_view.py` (a scene of their own); compare figures
with `bin/jamnova measure art/references/benchmark art/references/benchmark/history`.

## The progression

One subject, the same feature list and the same size four times, so that what changed was the
art and not the design.

| | 1. V5, moulded toy | 2. Hard-surface test | 3. Revision | 4. Refined (the benchmark) |
|---|---|---|---|---|
| Verdict | "perfect" (C24), then of the work as a whole: "slightly too bubbly, rounded and toy-like" (C29) | "a step in the right direction… overcorrected… sacrificed too much visual quality" (C31) | "easily the strongest version so far… our new artistic benchmark" (C32) | "This is perfect… officially approved" (C33) |
| Triangles | 14,866 | 5,026 | 14,890 | 15,744 |
| Raw 90-degree corners | 0.28 | 0.84 | 0.48 | 0.48 |
| Smooth-shaded share | 0.73 | 0.35 | 0.56 | 0.54 |
| Round sides | 10 everywhere | 16 / 12 / 8, shown as facets | 24 / 16 / 12 / 6, smooth | the same |
| Colour | gradient atlas, the whole spectrum on every light | flat part colours, two light hues | the same atlas in narrow stretches, light by zone | the same, with wider value steps between parts |

### 1. V5: why it read as bubbly

Technically sound and liked at first, because it was rich, consistent and well finished. It
failed as a direction because one treatment was applied to everything:

- the **primary masses** were bellied and tapered, with rounded plan corners: the inflation
  was in the big forms, where no later detail work could remove it;
- **every edge of every piece** took the same wide chamfer, smooth-shaded: one edge width
  says one material, and that material was moulded plastic;
- **roundness went to things that are not round** (window frames, plates, bars), and things
  that are round had 10 sides because a rule said so;
- **frames and bars stood proud** of the surfaces they sat on, every joint was banded, every
  rim thickened: features sat on the form, not in it;
- **every part carried the full gradient and glint**, every light the whole spectrum.

The source was one reference set (a toy-like pack) turned into universal rules, and a gate
that compared the work with itself.

### 2. The test: why it read as stripped

Right in its big decisions, which is why it was "considerably more appropriate for Roblox":
planar primary forms, one bold cut corner, complexity moved into the features that identify
the object, sides chosen per form, calm on large planes. It failed because the correction was
applied to everything in turn:

- **holes had no frames** and planes had no seams: nothing said how the thing was assembled;
- **boxes stood in for parts**: internals were placeholders, not components;
- **round things showed their polygons** and stayed flat-shaded: fans did not look circular;
- **large planes were empty**, not calm: no structural reason to exist, no value variation;
- **flat colour everywhere** removed material separation along with the excess.

The source was the same reflex as before with the sign changed: a critique of "too much,
everywhere" answered with "less, everywhere", and reference triangle counts read as targets.
The user had already warned: "be careful not to overcorrect".

### 3. The revision: why it balanced

It kept the test's structure and gave each component the tool that suits what it is:

- **structure angular, function round**: chassis, panels, plates, frames and brackets are
  planes; fans, pump, tubes, fittings, buttons and screws are properly round, with enough
  sides to read as circles, and smooth;
- **edges by manufacture**: a narrow chamfer down folded corners, one wider one round the
  lid, a small one on machined plates and trims, none on what is hidden or cut;
- **joints designed**: plates seated in pockets with a seam, slim trims in openings, a shadow
  gap between body and lid, slots sunk into one-piece plates;
- **one structural move per large plane**, then quiet;
- **colour as value steps**: a narrow stretch of a swatch per part and one fall of light over
  the asset; the full gradient only on small turned metal; light as thin lines, by zone;
- **parts recognisable through construction**: a pump on a bracket with screws, memory in a
  socket, fins on a base;
- **the same triangle count as V5**, spent where the identity is. The count was never the
  problem.

### 4. The refinement: what "finished" added

Six touches, none of them a primary form: handles on bolted tabs and seated mounts; blades,
hubs and housings in three values; card, board and cover each in a value of their own; a back
laid out as the hardware is; the body lifted on defined feet; a slightly longer fall of tone.
Three of the six had been on my own list of remaining weaknesses. Finish is read at mounts,
joints, feet, fasteners and backs, and a named weakness that is cheap to fix should be fixed.

## Why this is the balance

The user's words for it: "a very good balance between visual quality, stylisation and Roblox
suitability", and "the balance between angular structural components and rounded functional
components". In the terms of the eight things the framework must keep (C33):

| | What the benchmark shows |
|---|---|
| Selective bevels, controlled edges | Three edge widths and raw corners, each with a reason; about half the feature edges raw |
| Cylindrical, curved and angular geometry | Round only where something turns, flows or is pressed, and then truly round; everything else planar, with one repeated planar motif (the 45-degree cut corner) |
| Geometry follows function and material | Folded metal, machined plate, cast housing, rubber, glass and tube each built the way that thing is made |
| Hierarchy, proportion, silhouette | One sharp mass with one bold cut; believable thicknesses; the fans and the lit interior carry the identity and most of the geometry; quiet planes beside busy ones |
| Material separation, colour, shading | Neighbours differ by a value step first and a slight hue second; smooth shading on round parts, flat facets elsewhere; light by zone |
| Meaningful complexity | Every piece is a part someone could name and say how it is fixed; nothing is decoration |
| Sophistication and Roblox suitability | Real through-holes and seams at sizes the gameplay camera can read; under the engine's mesh limits; split by colour, transparency and animation; one atlas |
| The right approach for the asset type | Dark hard-surface for a manufactured object, finished part by part. Not the answer for a rock, a market stall or a tree: `roblox-styles.md` section 1 |

## What to carry to other assets, and what not to

Carry the questions (`roblox-styles.md` section 2): what holds and what works; how each part
is made; where parts meet; what the large planes are for; where the value steps are; what
stands the thing off the ground; where the complexity earns its place; which of the two
failures, inflated or stripped, the asset is nearer.

Do not carry the numbers: its side counts, chamfer widths, triangle count, palette, light
scheme and layout belong to a gaming PC seen close. Nothing here has yet been tried on another
asset type, and nothing has been seen in Roblox Studio.
