# Reference models

The user's first standard for stylised modelling (2026-12-04): "These assets represent the
standard of stylised 3D modelling I want you to achieve." **Since 2026-12-06 they are the
reference for one approach only, the moulded toy** (ART_STYLE C29–C33, section 3b): applied to
every asset, what is measured here produced work the user called "slightly too bubbly, rounded
and toy-like". Consult them when an asset is asked for in that look or must match one approved
in it (the desk set, the chair, PC V5, the tiers). For everything else start from
`BENCHMARK.md`, `ROBLOX_GAMES.md` and the skill's `roblox-styles.md`; the techniques below are
then tools to choose from, not requirements.

- **Where:** `models/kaykit/<pack>/Assets/fbx/*.fbx` (also gltf, obj). Three KayKit packs by
  Kay Lousberg, 177 models: Fantasy Weapons, Holiday, RPG Tools. Licence CC0 (`License.txt`).
  Read-only: never edit, re-save or convert them.
- **Take from them:** form, proportion, chamfers, layering, construction. Their textures and
  materials are studied in `TEXTURES.md` and applied only when the user asks (models are
  neutral grey by default). Side counts are chosen per form (ART_STYLE A17; the fixed 10 was withdrawn by C30).
- **Figures:** `models/stats/*.json`, made by `bin/jamnova measure`.

## How to consult

1. Open the pack's `contents.png` and pick the two or three models nearest the task.
2. Bring them into the live Blender beside the work, in a throwaway collection, and study them
   with `look` in solid and in wireframe. Remove the collection afterwards; do not save them.
   ```python
   bpy.ops.import_scene.fbx(filepath=".../Assets/fbx/anvil.fbx")
   ```
3. Before export, `kit.audit(collection.objects)` or `bin/jamnova measure <slug>` and compare
   with the table below.

| For | Look at |
|---|---|
| Machines, boxes with fittings | `train_locomotive`, `snowball_cannon`, `handplane`, `grindstone`, `anvil` |
| Containers, turned forms | `bucket_metal`, `hot_chocolate`, `lantern`, `bell`, `compass_base` |
| Furniture, soft forms | `chair_large_*`, `footstool_*`, `present_*`, `snowman_*` |
| Buildings, panels, trims | `gingerbread_house`, `tracks_straight_station`, `train_wagon` |
| Handles, blades, plates | `hammer`, `axe_B`, `shield_C`, `wrench_A`, `sword_*` |

## What they measure, and what my last asset measured

Every figure is relative, so it holds at any size. L is the model's longest dimension.

| | References (middle half) | Gaming PC v3 | Do this |
|---|---|---|---|
| Chamfer width ÷ the piece's middle dimension | 0.05–0.19, median 0.11 | 0.037 per segment | One chamfer of about 12 % of the piece |
| Segments per bevel | 1, turning 45° | 2–3 | One, plus smooth shading |
| Feature edges left raw 90° | 5–20 % | 45 % | Chamfer every edge, back rims included |
| Edge length that only subdivides a flat face | 6–21 % | 31 % | No cuts that do not change the shape |
| Pieces (connected solids) | 2–6; complex models 15–30 | 137 | Fewer, larger pieces |
| Primary / secondary / tertiary pieces | 1–2 / 2–3 / 0–1; complex 2 / 9 / 5 | 21 / 39 / 77 | Tertiary at most 40 % of pieces |
| Smallest piece (its longest side) ÷ L | 0.12–0.47 | 0.038 | No separate piece under about 0.08 L |
| Smooth-shaded faces | 100 % | 78 % | Smooth everything; chamfers carry the edges |
| Triangles | 340–830, largest 13,200 | 11,244 | No budget for now; spend on shape, not subdivision |

## Techniques, and the function that does each

All in `pipeline/blender/jamnova_kit.py` (`import jamnova_kit as kit`).

1. **No untouched primitives.** A box tapers, bulges or leans: `kit.loft` with sections made by
   `kit.scaled`, or `kit.block(..., taper=0.85)`. A round form is a turned profile with a
   flare, waist, collar or lip: `kit.lathe`. A plain `prism` or cylinder needs a reason.
2. **One wide chamfer on everything.** `kit.chamfer(bm)` sizes it from the piece: about 12 %
   of its middle dimension, up to 19 % on small chunky parts, so small parts get
   proportionally fatter edges than large ones. Multi-segment `kit.bevel` or `kit.slab` only
   on a hero silhouette rim.
3. **Whole solids pushed into each other.** Each piece is closed and chamfered on its own,
   then overlaps its neighbour by a few hundredths. Never model the join.
4. **Hide every joint with a band.** Where two pieces meet (handle to head, barrel to base,
   lid to body) put a `kit.collar`, a strap or a stepped lip. It is also where the silhouette
   gets its bumps.
5. **Three tiers, top-heavy.** One to three masses, then four to fifteen secondary forms, then
   tertiary accents (`kit.stud`: rivets, bolts, buttons) only in clusters of two to five at
   joints, rims and ends. Large faces stay empty.
6. **Silhouette from overhang.** Lids, roofs, rims and bases stick out past what they sit on;
   handles and spouts break the outline; one side is allowed to differ from the other.
7. **Chunky.** Rims, handles, straps and legs about twice as thick as real ones; nothing thin.
8. **Panels are steps.** A door, window or plate is a chamfered solid sunk into or standing a
   clear step out of its surface (0.03–0.06 L), not a line.
9. **Measure before export.** `kit.audit` prints what falls outside the reference range.

## Where my work fell short (gaming PC v3 against the references)

- Every piece was a straight extrusion of a rounded rectangle: no taper, bulge or turned
  profile anywhere, so the parts read as rounded slabs.
- Nearly half the feature edges were raw corners (back rims, strips, rings, liners).
- Multi-segment bevels spent two to three times the triangles of one wide chamfer for a
  narrower-looking edge.
- 77 of 137 pieces were tertiary, the smallest 0.038 L: detail by count, not by shape.
- Joints were bare: almost no collars, bands or lips.

Version 4 was rebuilt on these points (2026-12-04): 95 pieces, tertiary 29 %, raw corners
30 %, single chamfers, all faces smooth. Its review explains the figures still out of range.
