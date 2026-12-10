# Topology and triangle efficiency (C96, 2026-12-10)

Research, presented for review. Nothing here changes the toolkit, an approved asset or the
guidance; the recommendations at the end wait for the user's word. The brief is in full in
`archive/record/requests/2026-12-10-c96-topology-research.md`.

Pictures: `references/renders/topology-c96/` (each sheet: the existing construction on the
first row, the alternative below it, same angles, same light, same frame; a wire view; the form
drawn at 1/5 size and enlarged, which is about how it stands at gameplay distance). Numbers:
`experiments.json` beside them. Scripts, research only: `pipeline/blender/research/`
(`topo_c96.py` measures any GLB or object, `funcs_c96.py` the modelling functions at their
defaults, `attrib_c96.py` an asset's parts, `experiments_c96.py` the comparisons).

## How it was measured

- **Triangles** as Blender counts them; **GLB vertices** as a GLB stores them: one per distinct
  position, normal and UV. This, not the welded vertex count, is what the file and the GPU carry.
- **Exactly flat**: a region whose faces lie within 0.05° of one plane *and* whose vertex
  normals all lie within 0.25° of the face normal, never across a hard edge or a UV seam. Only
  such a region can lose its inner vertices without any change in shape, shading or texture.
- **Oversampled**: a smooth curved edge whose two faces could be one, at half the density,
  with the outline moving less than half a pixel at 5 studs (close) or 20 studs (gameplay),
  for Roblox's default 70° field on 1080 lines. It marks places to look, not verdicts.
- **Picture difference**: the mean and the 99th percentile of the per-pixel difference (0 to
  255) between the two renders, over the pixels either covers, close and at gameplay size.

Two of my first figures were wrong, and the method above is what correcting them taught:

- A 0.5° flatness tolerance called 15–28% of the soft chairs and the gaming chair "waste".
  Much of it was a shell's slow curve and the weighted-normal gradient on ruled strips.
  Merged, that changed the shading (hero B: a broad shift of 3.6 on its back). Measured
  exactly, the figure is 1–6%.
- Restoring normals after a merge by nearest-face transfer put dark smears at every hard edge
  of chair 10. A GLB's split mesh has two faces at every hard edge, and the transfer took the
  wrong one. Each surviving vertex now keeps its own normal, which is exact.

These are the C67 kind of mistake (a cleanup that is "obviously" harmless), caught here in a
picture difference before anything shipped. Any pass that removes geometry needs a check that
measures pictures, not counts.

## What the references teach about topology

From the C93/C95 measurements (`reference-pack-study-c93.md`), seen again with this brief in mind:

- **Roundness costs a chamfer, not a grid.** Sweet Land's platforms (180 triangles), pillars
  (66) and Inferno's stones (62–160) are boxes or extruded outlines with one chamfer ring,
  shaded smooth with weighted normals. The flat faces stay flat and the chamfer carries the
  curve. Asgart does the same at 180–700 a piece with hard edges and a painted bevel.
- **Topology on a flat face does not matter.** Their tops are fans and slivers, and they
  shade cleanly because the face is flat and its normals agree. Wireframe-attractive and
  effective are different things. Our quads on flats are tidy, and they cost triangles.
- **Density sits where the outline or the light turns.** Their few dense places are
  silhouettes (a rolled arm, a gem's facets) and nothing else.

## Where our geometry goes

### Finished exports (exact figures)

| Family | Triangles | GLB vertices per welded | Exactly flat, removable | Oversampled close |
|---|---|---|---|---|
| Cameras v10 | 2,437–6,829 | ×1.55–2.27 | 0% | 8–44% |
| PCs v3 | 798–6,899 | ×1.81–2.44 | 0–2% | 0–63% |
| Desks v3 | 1,904–8,537 | ×2.06–2.48 | 0% | 3–16% |
| Chairs v1 | 3,416–13,672 | ×1.52–1.94 | 0–6% | 38–51% |
| Gaming chair v4 | 47,808 | ×1.27 | 4% | 80% |
| C93 heroes A, B, C | 2,178 / 7,529 / 10,040 | ×1.86 / 1.41 / 1.53 | 2 / 1 / 1% | 20 / 47 / 35% |

- **The hard-surface collections are lean.** Nothing in a camera, PC or desk is flat and
  removable, and their curves are mostly spent where the outline shows them. The kit's
  `lathe` and `loft` put rows only where the profile has points; the measurements confirm it.
- **Vertices, not triangles, are where hard surfaces pay.** A painted hard-surface asset
  stores about two vertices per position, because every hard edge and every UV seam splits
  them, and on our meshes the two mostly coincide (camera 4: 5,751 splits by normal, 5,351 by
  UV, 6,187 together of 6,196). This is inherent to crisp edges and is not waste.
- **The soft constructions carry the excess:** the chairs' 38–51% and the gaming chair's 80%
  oversampled curvature, and the flat rows below.

### Per part, as built (before painting)

`attrib_c96.py`. Exactly-flat triangles per part. What the construction could leave out is larger (E7):

- **chair 5**, 20,442 triangles: BackPad 1,364 of 4,032, SeatPad 828 of 3,008, the wings
  172 each, the neon slots 144 each. These are `soft_v1.cushion` and `moulded`: a flat back
  built as the same grid as the front, then subdivided.
- **chair 10**, 7,142: the columns' 552 of 1,224. They are cuts made on purpose:
  `bisect_plane` at each crack level, so that below it a face is wholly buried and the painter
  drops it. That geometry has a technical purpose, even though the metric flags it.
- **hero B**, 8,662: 350 in all. The welts carry none: their sweep follows a spline with no
  straight run. (At 0.5° they had looked wasteful. They are not.)

### The functions at their defaults

`funcs_c96.py`, each made the way a build makes it:

| Function | Triangles | Flat as built | Exactly flat after normals | Oversampled close / gameplay |
|---|---|---|---|---|
| `kit.lathe` knob r 0.15 (10 / `sides()` 16) | 58 / 94 | 3 / 2% | 0% | 0 / 0% |
| `kit.pipe` filleted rail | 136 | 0% | 0% | 0 / 11% |
| `kit.slab` with a 2-segment bevel | 124 | 0% | 0% | 0 / 10% |
| `kit.block` | 44 | 0% | 0% | 0 / 0% |
| `soft_v1.cushion` 2×2×0.4 | 1,208 | 10% | 0% | 21 / 49% |
| `soft_v1.piping` (12 sides) | 1,532 | 0% | 0% | 25 / 98% |
| `jamnova_soft.pillow` 2×2×0.4 | 640 | 55% | 13% | 19 / 65% |
| `jamnova_soft.sweep` welt on a rounded rectangle | 1,280 | 0% | 0% | 50 / 50% |
| `jamnova_soft.shell` 20×20 | 1,920 | 0% | 0% | 16 / 87% |
| `Surface.box` with cuts, subdivided | 432 | 31% | 0% | 0 / 40% |

"Flat as built" is the geometry a constructor could leave out. The geometry alone is
flat, and the normals have not yet been made. "Exactly flat after normals" is what a cleanup
could still take from the finished part. The gap between them is the weighted normals: made on
a gridded flat, they lean slightly towards the neighbouring curve, so the grid then seems to
matter. Made on the ungridded flat, they do not, and the picture is the same (E2, E7). So the
saving belongs in the construction, and a later pass cannot recover it.

The kit's hard-surface functions are economical at their defaults. Each soft function spends
in one of three ways:

1. a grid laid over regions that stay flat (`pillow`'s band and underside, `moulded`'s back,
   a cut box);
2. global subdivision, which doubles the rows everywhere, the flats included (`cushion`,
   `pillow`, `Surface.subdivide`);
3. uniform sampling along a path or across a sheet (`sweep` puts a ring at every spline point,
   straight runs included; `piping`'s 12 sides on a 0.02 welt; `shell`'s even grid).

## Experiments

### E1 Sweep: rings where the path bends (`e1-sweep-welt*.png`)

Piping round a 2×2 seat. The spline gives 128 points, and each carries a ring. Keeping only
the points needed to hold the line within 0.0015 studs (Douglas–Peucker) leaves 62, all of
them in the bends.

**1,280 → 620 triangles, 640 → 310 GLB vertices.** Close up, 0.96 mean and 6.7 at p99. With
the seat, 0.15 mean. The picture is the same and the wire is visibly better distributed.
Build time is negligible either way.

**Substantial**, for every welt, rail, trim or cable on a path with straight runs. It is a
construction change: `sweep` would sample by curvature, not a cleanup.

### E2 Pillow: flats not gridded (`e2-pillow.png`)

| | Triangles | GLB vertices | Difference, close |
|---|---|---|---|
| `pillow` at its defaults | 640 | 322 | — |
| the exact pass on the finished part | 558 | 281 | 0.17 / 1.0 |
| the flats ungridded before the normals are made | 286 | 145 | 1.14 / 15 |

Ungridded before the normals are made, the pillow uses half the triangles and reads the same.
The difference is a slightly tighter highlight where the band meets the roll.

**Substantial** for boxed cushions.

### E3 Rim: one soft chamfer against a two-segment bevel (`e3-rim*.png`)

This is the packs' construction tested on our kit: `slab` with `segs=1` and the chamfer's
borders left smooth, so the weighted normals carry the curve. Corners of 90° stay hard.

| | Triangles | GLB vertices | Difference, close |
|---|---|---|---|
| bevel, 2 segments (existing) | 124 | 96 | — |
| one chamfer, smooth, weighted normals | 92 | 64 | 4.2 / 23 |
| one chamfer, hard borders (the kit's machined chamfer) | 92 | 96 | 4.0 / 34 |

The soft chamfer reads as a rounded edge with a slightly narrower highlight. It saves a
quarter of the triangles and a third of the vertices, because a chamfer with no hard edges
splits nothing. My first try smoothed every edge, the bottom corner included, and left dark
wedges: the method needs real corners kept hard.

**Minor in triangles, worthwhile in vertices.** It is a choice between two looks (a rolled
edge or a machined one), so it is a technique to choose per component, never a default.

### E4 Side counts by what the eye can see (`e4-sides.png`)

Sides that keep a round's outline within half a pixel of a true circle:

| Radius (studs) | 1.5 studs away | 3 | 6 | 20 | `kit.sides()` |
|---|---|---|---|---|---|
| 0.02 | 11 | 8 | 5 | 3 | 6 (fastener) |
| 0.05 | 16 | 12 | 8 | 5 | 8–12 |
| 0.15 | 28 | 20 | 14 | 8 | 16 |
| 0.3 | 40 | 28 | 20 | 11 | 16 |
| 1.0 | 72 | 51 | 36 | 20 | 24 (hero) |

`sides()` is close to the 3-to-6-stud rule for small parts. It is *under* it for large rounds
seen near: a 1-stud hero round has 24 sides, where the rule asks for 36–51. Weighted normals
hide faceting in the shading, never in the outline.

**Diminishing returns** as a saving. It is useful as a judgement: a large round on a hero
seen close may deserve more sides, a knob seen from afar fewer. Wherever a part is seen,
the outline decides, not the shading.

### E5 The exact pass on finished, painted exports (`e5-exact-*.png`)

Flats merged after painting: no change to shape, shading or texture.

| Asset | Triangles | GLB vertices | Difference |
|---|---|---|---|
| hero B | 7,529 → 7,440 | 5,888 → 5,829 | 0.0 / 0.0 |
| chair 5 | 13,672 → 13,066 | 12,897 → 12,346 | 0.02 / 0.2 |
| chair 10 | 5,083 → 4,735 | 5,806 → 5,454 | 0.0 / 0.0 |
| gaming chair v4 | 47,808 → 45,898 | 33,701 → 32,700 | 0.0 / 0.0 |

Safe, pixel for pixel, and small: 1–7%.

**Minor.** At most it is an export step. It is no remedy for a construction that makes the
geometry in the first place.

### E6 For contrast: decimation (`e6-lossy-gaming-chair-v4.png`)

Blender's collapse decimation to 50% on the gaming chair: 47,808 → 23,901 triangles, but a
difference of 1.44 mean and 22 at p99, the largest here. Its triangles land wherever the
error metric allows, not where the design needs them.

**To avoid** as a production method on our assets, as the brief foresaw. It is kept only
for a mesh that has no construction to correct.

### E7 The construction fix on two approved chairs, as isolated copies (`e7-*.png`)

The chairs' parts were built from their own scripts (nothing painted, nothing written). Each
part then had its flats ungridded before its normals were made: the mesh a constructor would
produce if it laid no rows inside flat regions.

| | Triangles | GLB vertices | Difference, whole / worst part |
|---|---|---|---|
| chair 5 | 20,442 → 16,192 (−21%) | 30,338 → 27,278 | 0.7 / 6 (SeatPad 0.7 / 5) |
| chair 10 | 7,142 → 6,246 (−13%) | 11,606 → 10,710 | 0.3 / 4 |

The BackPad goes from 4,032 to 2,278 and the SeatPad from 3,008 to 1,820. Neither changes in
the close views or at gameplay size.

The leaner wire shows long slivers across the seat, the merge's own signature. They do not
show in the shading (the packs' finding), but they would be poor for painting and baking. A
constructor that put rows only along the curving direction would reach the same count with
clean quads. That is why I recommend fixing the constructors, not adding a cleanup pass.

Chair 10's columns lose their crack-level cuts here, and the painter would then keep faces
it now removes. The exact pass on the finished export (E5) keeps them. A purposeful cut stays.

## Roblox

**Confirmed** (TOOLKIT, "Roblox facts", and the camera imports, C66–C67):

- 20,000 triangles per mesh.
- One material and one UV set per mesh.
- A GLB in studs arrives as MeshParts at its exact size, one per object.
- One-sided drawing: a missing or inward face is a hole.
- Coplanar faces flicker; 0.0005 studs apart is clean.
- Painted colour textures look as painted.

**Assumed, to test in the isolated place with the user's yes** (an import uploads for good):

1. **Whether the importer keeps our custom (weighted) normals per corner, or recomputes them.**
   Everything in E3 and E7 depends on it. The imported cameras look right, but their light is
   painted, so they do not prove it. Test: one slab with a soft chamfer beside its two-segment
   twin, unpainted, seen close in Studio.
2. **Whether Roblox stores vertices per corner as a GLB does,** and so whether the split factor
   counts in memory and draw cost.
3. **Automatic LOD (`RenderFidelity` Automatic).** Roblox documents a lower-detail mesh at
   distance. If it holds for our meshes, much of the "oversampled at gameplay" figure is
   already paid back by the engine, and the close figure matters more. Unmeasured for us.
4. **Instancing.** Copies sharing one MeshId and texture are documented to draw together.
   Fifty identical chairs would then cost one mesh's memory, so splitting an asset into
   repeated parts may be worth more than shaving triangles. Unmeasured for us.
5. **Collision.** `CollisionFidelity` builds its own hull and does not follow the render
   triangles; Box or Hull suits furniture a player walks round. Lowering render triangles does
   not lower collision cost.

No test was run this time. No in-memory EditableMesh test answers 1 to 3, and the brief warns
against guessing about export shading.

## Findings, classified

| Finding | Kind | Class | Toolkit today |
|---|---|---|---|
| Soft constructors grid flats and subdivide globally (`cushion`, `moulded`, `pillow`, `Surface.subdivide`) | technique (constructor change) | **substantial**: 13–21% of an upholstered chair, half a cushion, picture unchanged | not handled |
| `sweep` puts a ring at every path point, straight runs too | technique | **substantial** for welts, trims and rails: half their triangles | not handled |
| Vertices: hard edges and seams double them | knowledge | substantial to understand; inherent to crisp edges | handled well (seams placed on hard edges) |
| One soft chamfer with weighted normals for a rolled edge | technique, chosen per component | minor in triangles, a third in vertices | the kit has the parts (`segs=1`, `bake_weighted_normals`), not the soft option |
| A density measure in pixels, not a budget | inspection | useful | not handled (`topo_c96.py`) |
| Side counts from size and viewing distance | knowledge, judgement | diminishing returns; large hero rounds may need *more* | `sides()` by radius only |
| Exact flat merge on export | export step | minor (1–7%) | not handled |
| General decimation | — | to avoid | `roblox_prep --max-tris` |
| Purposeful cuts (crack levels, buried-face separation) | knowledge | flags in a metric are not waste | — |
| Hard-surface kit (`lathe`, `loft`, `pipe`, `block`, `slab`) | — | already lean | — |

## Recommendations, for review

Approved in C97 and built: [topology-c97.md](topology-c97.md).

None is applied. Each would be built *beside* the existing functions, so every approved asset
rebuilds exactly as it is:

1. **Curvature-sampled sweeps.** A `sweep` option that keeps a ring only where the path bends
   past a tolerance in studs (E1).
2. **Soft constructors that lay rows only where the form curves.** A `pillow`, `cushion` and
   `moulded` variant whose flat back, band and underside are single regions, and whose
   subdivision is local to the rolled edges, not global (E2, E7). It should be built as quads
   along the curving direction, not merged afterwards.
3. **A soft-chamfer option** on `slab`/`block` (`segs=1` with smooth borders) as a choice
   beside the machined chamfer and the multi-segment bevel (E3).
4. **`topo_c96.py` as an inspection,** reported with `inspect`: GLB vertices, split causes,
   exactly flat regions and oversampled curves by part. It points to places to look, never a
   target.
5. **One Roblox test before any of 1–3 is relied on:** custom normals through a real import,
   with LOD and instancing seen at the same time (needs the user's yes; it uploads).
6. **Knowledge:** a short KNOWLEDGE entry, after review, covering three points: where geometry
   earns its place (outline, light, boundary, deformation, a technical cut); "exactly flat"
   means flat in shading too; and vertices, not triangles, are the hard-surface cost.

What I would not do: set budgets or segment caps; decimate; merge flats after normals are made
in production; lower side counts on hero rounds.
