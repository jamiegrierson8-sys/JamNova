# Economical geometry: the user's hand-optimised rocket microphone (C107)

**Status: findings, for the user to read before anything in the framework changes.** Both
versions are kept: `c104-mic-a-v1` (C106 "brilliant") is untouched (texture and export checked by
hash), and the user's edit is in `assets/blender/work/c104-mic-manual/c104-mic-user-edited.blend`
(git-ignored), with its starting and edited counts beside it (`start-counts.json`,
`edited-counts.json`). The user says the edit is conservative (C107).

## How it was compared

Both versions went through the production finish (`H.finish`, the asset's own paint, the same
pictures) by `pipeline/blender/research/c104_geometry_compare.py`, into a scratch folder. The
original rebuilt this way finishes at 6,870 triangles, exactly what shipped, so the two differ
only by the user's geometry. Pictures in `art/references/renders/concept-experiment-c104/geometry-c107/`:
`views-1.png`, `views-2.png` (six views, original beside the edit), `with-desk-orig-over-yours.png`
(in the desk it belongs to, the play scale), `gameplay-size-enlarged.png` (96 and 48 pixels
tall), `close-differences.png` (where a difference can be found, at twice size).

## The counts

| | Original | Edited | |
|---|---|---|---|
| Finished mesh (what Roblox gets) | 6,870 tris | **4,828 tris** | −30% |
| Source parts | 8,292 tris, 4,202 verts | 5,926 tris, 3,019 verts | −29%, −28% |

By part (source triangles), largest saving first:

| Part | Radius (studs) | Sides | Rings | Tris |
|---|---|---|---|---|
| Pad | 1.04 | 48 → 24 | same | 958 → 478 |
| Grille | 0.53 | 40 → 20 | same | 880 → 440 |
| Tip | 0.33 | 40 → 20 | 8 → 6 (two removed) | 560 → 200 |
| Band | 0.45 | 40 → 20 | 7 → 6 (one removed) | 556 → 278 |
| Nozzle | 0.28 | 40 → 20 | same | 558 → 290 |
| Body | 0.36 | 40 → 20 | 7 → 8 (one **added**, at the turn into the nozzle) | 478 → 278 |
| Collar | 0.41 | 40 → 20 | same | 398 → 198 |
| Bezel | 0.11 | 28 → 14 | same | 280 → 140 |
| Ribs, three fins, shoes, flame, lit port | | untouched | | 3,256 → 3,256 |

Almost the whole saving is radial: every turned part lost every second vertical loop. Rings
along the profile account for about 120 triangles of the 2,366, and one ring was added.

## What it looks like

- **In the desk, at gameplay size and from every production view the two cannot be told
  apart.** Mean picture difference about 1.4 of 255 in every view; about 1% of pixels differ by
  more than 32, nearly all along the woven grille pattern and the hazard stripes, where the
  texture's pattern moved slightly with the new surface.
- **Where a difference can be found** (`close-differences.png`, at twice size): the pad's outer
  rim, seen from above, shows its polygon faintly; the tip's top and the band's inner edge,
  from above, are slightly less round; the tip's profile from the front is a touch more
  conical. None of these is the signature, and none survives at the distance the microphone is
  played at.
- **Nothing that the user praised changed** (C106: the grille's integration, proportions,
  palette, launch pad).

## Why the edit is acceptable

1. **A side count is a pixel error, and the original's was far below a pixel.** A polygon of n
   sides misses its circle by r(1 − cos(π/n)) at the outline. At the size the microphone is
   played at (about 38 pixels per stud, 96 pixels tall), the original's 40-sided grille missed
   by 0.06 px; the edit's 20 sides by 0.25 px; 12 sides would be 0.7 px. The pad at 48 sides
   missed by 0.08 px, at 24 by 0.34. **The original spent half its triangles on an accuracy a
   quarter of a pixel finer than any screen shows.** Even at close inspection (about 250 px per
   stud) the edit's errors are one or two pixels.
2. **The facets only matter at the outline, and only at its widest.** On the faces turned to
   the viewer smooth shading hides the polygon completely; it shows only where the surface
   turns away, and most where the radius is largest. That is exactly where the only visible
   difference appeared (the pad, the largest radius, from above), and the user kept more sides
   there (24) than anywhere else. The small bezel went lowest (14).
3. **The paint carries the roundness.** The finish bakes the light, the gloss and the occlusion
   into the texture over the smooth normals, so a coarser polygon under it reads as the same
   moulded surface. The grille's richness is the painted weave, which no number of sides adds to.
4. **A ring on a straight run contributes nothing; a ring on a gentle curve of a small part,
   almost nothing.** The band's removed ring sat exactly on the line between its neighbours (a
   perfectly straight taper). The tip's two removed rings were each about 0.005 studs off the
   new outline: 0.2 px at play size. The one ring the user added is where the body turns sharply
   into the nozzle: geometry was moved to the curvature, not just taken away.
5. **The difference that remains is small, local and away from the signature**, which is the
   commercial standard C107 states: a slight visible difference is fine when the saving is
   large (30% here) and the artwork stays as strong.

## Why I built it that way

- **One number for the whole asset.** The build set `SIDES = 40` once and used it on parts
  from 0.11 to 0.53 studs, and 48 on the pad: a resolution decided for convenience, never for
  any component by its size, its outline, its distance or its importance.
- **The toolkit already had better advice that nobody used.** `jamnova_kit.sides(radius, role)`
  would have given 24 for a lit or signature round form of this size and 16 for an ordinary
  part; no build calls it. Across all builds the common counts are 6 to 16 (12 is the most
  frequent); 40 and 48 appear only a handful of times. So the excess was a lapse in this build,
  but nothing in the way we work would have caught it.
- **Our topology research asks the wrong question for this.** C96 and C97 (`jamnova_lean`) remove
  rings along a form only where the picture stays the same within half a pixel at 3 studs and
  4° of shading: a near-identity standard, and blind to side counts, which are chosen when the
  part is made and never revisited.

## Lessons that transfer

These complement KNOWLEDGE's topology principles (C96, C97); none is a rule or a budget.

1. **Decide every round form's resolution on its own,** from its size, whether its outline is
   seen, how far away it is played, how it is shaded and how much it matters to the design. A
   single constant for an asset is the thing to avoid, not any particular number.
2. **Think in pixels at the distance it is played.** The question for a side or a ring is how
   much of the picture it changes where players see it, not whether it changes anything at all.
   Sub-pixel accuracy at play distance is waste.
3. **Spend resolution on outlines and turns; let shading and paint carry the rest.** Large radii
   seen edge-on keep more sides; small parts, parts seen face-on and parts inside a silhouette
   need far fewer. Rings go where the profile bends, none on straight runs.
4. **The standard is "as strong", not "the same".** A difference visible only close up, away from
   the signature, is a good trade for a large saving. This revises the C97 tolerance for
   production, while the measuring itself (try a removal, compare) stays the honest method.
5. **Resolution is chosen when the part is made.** Reduction afterwards (`lean`) finds spare
   rings; it does not revisit how many sides a part was given. The first choice has to be the
   right one.

## Further than the user went, and a trap

- **What the conservative pass left.** The ribs are now the largest part, 2,112 triangles (36% of
  the edited source) for tubes 0.044 studs across, about 1.7 px wide in play: their six-sided
  section, eleven points on each meridian and the 48-segment ring round a now 20-sided grille are
  the next place to look. The shoes (372 for small chrome feet), the lit port (28 sides inside a
  bezel now of 14) and the flame (24) follow. Mating parts are best given matching counts, so the
  ring follows the grille and the port its bezel.
- **The painter's caught-edge pass** treats facets more than 28° apart as edges (TOOLKIT,
  "Easy to get wrong"): at 12 sides (30° apart) a smooth turned part would get painted edge
  lines unless `edge_angle` is raised. Not tested here; it has to be handled before fewer than
  14 sides becomes ordinary.

One asset and one hand edit: the judgement it shows is clear; the numbers are this asset's.

## What was done with it (C108)

- KNOWLEDGE: a principle that transfers ("Any hero asset": economy starts with the first
  geometry; as strong, not the same), the turned-parts preference extended, the topology
  principle told that `lean`'s tolerance is near-identity and blind to sides.
- TOOLKIT: "Economical topology" opens with choosing resolution as it is built; a row in the
  capability index; the painting trap rewritten. The builder's brief carries one line of it.
- `kit.sides(radius, role, seen=40, error=None)` recalibrated from the outline's miss in pixels
  at play distance (0.6 px for a part, 0.35 px for a hero; floors 8, 12, 6). Before, it gave 16
  to 24 whatever the size, from a 0.15-stud knob to a 2-stud drum, and nothing called it; now
  `H.sides` puts it in every builder's context pack. On the microphone it gives 10 to 20 where
  the hand edit kept 14 to 24. Checked in `run.py lean`.
- The painter's caught edges: `Painter(edges="shading")`, an asset's `EDGES = "shading"`. An edge
  counts only where the shading breaks across it (hard edges, flat faces, split custom
  normals), or past 65°; above `edge_angle` as before. With every turned part of the microphone
  at 12 sides, the old rule painted a line at each facet joint of the pad's steps; the new one
  leaves them and keeps the rims (`edges-12-sides-angle-vs-shading.png`,
  `edges-12-sides-pad-close.png`). The default stays "angle", so no approved asset changes;
  checked in `run.py paint`, `reproduce`, `cameras`, `approved`.
