# Economical topology, built (C97)

The six C96 recommendations, approved by the user (C97), and the deeper investigation of
edge-loop dissolution they asked for. The C96 research is in [topology-c96.md](topology-c96.md);
pictures for both are in `art/references/renders/topology-c96/` (`c97-*` and `e3-*`); the
scripts that made them are in `pipeline/blender/research/` (`seatpad_c97.py`,
`tolerance_c97.py`, `experiments_c96.py e3 e8`, `roblox_c97.py`). How to use what was built:
TOOLKIT, "Economical topology".

## What was built

All of it is new files beside the kit; no existing module changed, and every approved asset
rebuilds as it was (`reproduce`).

- `jamnova_lean.py`: `sweep` and `loft` that keep a ring only where the form bends;
  `dissolve_loops`, `merge_flats` and `lean` (both); `soft_chamfer` and `soft_piece`.
- `jamnova_topo.py` (the C96 measure, promoted) and `bin/jamnova topo`: GLB vertices and
  their split causes, flats, loops that could go, dense curves; on an export, or on a build's
  parts (`--module`). Figures to consider, never findings.
- `tests/test_lean.py` (`run.py lean`), 30 checks.
- The context pack lists `jamnova_lean` for builders.

## Loop dissolution: what was found

The seat pad of chair 5 (`soft_v1.moulded`, smoothed once) is the test case. Counts are read
from the exported GLB after unwrapping (seams split vertices there), pictures compared with
the existing pad from the same angles, close and at gameplay size (`c97-seatpad.png`).

| Variant | GLB triangles | GLB vertices | Picture difference (mean / 99th pct, of 255) |
|---|---|---|---|
| A existing | 3,008 | 1,783 | — |
| B flats merged, unguarded (the C96 figure) | 1,820 | 1,182 | 0.7 / 5, slivers on the wire |
| C lean, 2° | 2,096 | 1,275 | 0.15 / 1 |
| **D lean, 4° (the default)** | **1,516** | **972** | **0.25 / 2** |
| E smoothed twice, then lean | 4,808 | 2,779 | a smoother surface, not the same one |
| F a coarser cage | 1,216 | 756 | 6.9 / 69: the bolsters lose their shape |

What decides it:

1. **A loop's worth is in the light, not only the outline.** The build gives every part
   area-weighted normals. A row that changes the outline by nothing may still hold a gradient:
   remove a support loop beside a roll and the large face beside it pulls the vertex normals
   its way, so the whole face darkens. Measuring a removal by position alone, or by normals
   that are not the build's own, passed removals that changed the picture.
2. **Every removal is tried and measured.** `lean` takes a loop out on a copy, cuts the copy
   as the export will (n-gons by BEAUTY, quads kept), gives it the build's weighted normals with
   hard edges parting them, and compares each face, at its centre, half-way points and edges,
   with the part as it was first built: within the tolerance in position (half a pixel at 3
   studs) and within `angle` degrees in shading. Only then is it kept. Errors never accumulate,
   because the comparison is always with the original.
3. **Flat merging needs the same check.** The C96 merge (B) was safe on the seat pad but
   darkened the tub chair's shell (27.7 mean difference): each strip of a ruled shell is flat,
   and merged into one face it is fanned into slivers whose weighted normals drift. Guarded, the
   shell keeps those strips and the chair is unchanged (0.01).
4. **Reduce after smoothing; do not coarsen the cage.** F is cheaper but a different, worse
   design. E shows the other side: smoothing more and then reducing gives a smoother surface
   for more triangles, a choice for a hero seen close, not a saving.
5. **The angle.** At 2° the tub chair loses 8%, at 4° 11%, at 10° 17%; the seat pad stops at
   1,516 from 4° on, because what remains holds its rolls (`c97-tolerance-*.png`). No 4° result
   changed visibly; wider angles are for judging by eye.
6. **What stays, on the wire (D):** rows gather on the bolster rolls and the waterfall front,
   the flat centre becomes a few large quads. That is the distribution the user asked about:
   intelligent, not uniform, from the existing construction.

Whole assets, lean at 4° on every part before normals are made (`c97-lean-*.png`):

| Asset | Triangles | Vertices | Difference |
|---|---|---|---|
| chair 5 (upholstered) | 20,442 → 15,912 (−22%) | 30,338 → 25,903 | 0.06 / 1 |
| chair 10 (hard throne) | 7,142 → 6,923 (−3%) | 11,606 → 11,351 | 0 |
| tub chair (C93 hero B) | 8,662 → 7,720 (−11%) | 12,804 → 11,904 | 0.01 / 0.5 |

The hard-surface kit is lean already: little to take from chair 10, as C96 found.

## Sweeps and the soft chamfer

- A welt swept along a seat's outline: 1,536 → 696 triangles, 768 → 348 vertices, within half
  a pixel; rings stay at the corners and go from the straight runs (`c97-blender-welts.png`).
- A rounded rim (`e3-rim.png`): the kit's 2-segment bevel 124 triangles, 96 vertices; the
  soft chamfer 92 and 64, reading as rolled; the machined chamfer 92 and 96, reading as cut.
  The soft chamfer's one weakness: a large flat beside it is fanned at export, and a vertex
  holding only a sliver of the flat leans with the chamfer, a soft smudge by a corner. `hold=`
  puts a flat ring beside the chamfer (124 triangles, 80 vertices) and the flat inside it shades
  exactly flat.

## In Roblox

The test model (`roblox_c97.py`; Roblox model 71715947629907, in the private test place
76060754118731, away from the house) holds the four rims, the pad and welt before and after,
and three probes: identical flat grids with true, tilted and domed stored normals. Captures in
`art/references/renders/topology-c96/roblox/`, beside the Blender pictures
`c97-blender-{rims,pads,welts,probes}.png`.

- **Roblox draws the stored normals.** The domed probe, flat in shape, shades like a cushion
  with a highlight; the tilted one is a shade off the true one, as in Blender. Seen close and
  at 40 studs, so the automatic level of detail did not undo it there.
- **Edges arrive as built.** The machined chamfer keeps its crisp line; the soft chamfer, held
  or not, and the 2-segment bevel read as rolled.
- **Lean parts match.** The lean seat pad and welt cannot be told from the existing ones.
- The default Plastic material lays a grain over the light; the rims were captured with it,
  the rest on SmoothPlastic.
- Not tested: phones and low graphics settings; a painted texture on a lean part.
