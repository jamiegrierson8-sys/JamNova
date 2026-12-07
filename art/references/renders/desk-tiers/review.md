# The ten desk setups — review

Status: **judged 2026-12-07 (C44): not approved as a collection, kept for comparison** — "The underlying
modelling style is good, but several desk designs need improvement, particularly the progression and
creative direction." The mice are too large (strict), tiers 5 and 6 are the weakest, 9 and 10 not themed
enough; tier 1 "Good", tier 8 the favourite. In full: `feedback-2026-12-07.md`. The revision is beside
this one: `../desk-tiers-v2/review.md`. Nothing below was changed after the verdict.

Was: awaiting verdict · built 2026-12-06/07 · asked for by C43 (in full:
`brief-2026-12-06.md`): "I want you to create 9 additional desk setups, giving us a total of 10,
including the existing approved desk at tier 4."
Approach: the approved desk setup's (dark hard-surface, finished part by part), with it as the
benchmark. Nothing here is a rule: the C41 hold on the permanent framework is read as standing.

Tier 4 is the approved setup exactly as approved (`gaming-desk-v4`, `monitor-v4`,
`monitor-side-v4`, `keyboard-v4`, `mouse-v4`): its script, the third version's script it imports,
its atlas and its exports were not edited. Nine new setups, 56 new assets, stand beside it.

Captures (solid-shaded viewport, textures shown; no renders, by instruction):

- All ten together: `lineup-true-scale-viewport.png` (ten tiles, orthographic, every tile framed
  on the same box, so one scale throughout: about 39 px to the stud); the same ten in one
  frame, two rows: `lineup-one-frame-viewport.png` (orthographic, smaller).
- Each new tier: `tier-NN-inspection-viewport.png` (the setup, its back, keyboard with mouse and
  mat, its screens; the last three each framed on their own, so not to one scale). Tier 4's
  inspection views are the approved setup's own (`../desk-setup-v4/`).
- Every keyboard and mouse in one frame at true scale: `keyboards-mice-true-scale-viewport.png`.
- Gameplay distance: `gameplay-distance-viewport.png`, the lineup at half size (about 19 px to
  the stud, roughly what a 1080p screen shows from 40 studs at a 70-degree field of view; the
  full-size lineup is roughly 20 studs). Viewport captures scaled down — **a stand-in for
  gameplay distance, not Roblox**.

Source: `pipeline/blender/builds/desk_tiers.py` (the desks, each tier's gear, where each asset
stands) on `desk_tiers_parts.py` (a display built round a painted screen, three stands, a keyboard
laid out from rows of keys, the approved mouse's form with its parts as arguments, a mat),
`desk_tiers_layout.py` (where each screen lies in its atlas) and `desk_tiers_atlas.py` → one atlas a
tier, `assets/textures/desk-tiers/desk-tier-NN-atlas.png` (the approved setup's swatches, a few
cells repainted, that tier's screens painted in). Scene `assets/blender/desk-tiers.blend` (the
ten setups in two rows of five, 17 studs apart). Each asset separately:
`assets/roblox-ready/<slug>/` (`.glb`, `.fbx`, manifest) and `assets/blender/<slug>.blend`.

## The ten

Sizes are X × Y × Z in studs, each asset alone at its own origin. Triangle counts are read from
the evaluated meshes in Blender and agree with the exported files. Every desk's top is at 2.95
studs, the approved desk's.

| Tier | The idea | What stands on it |
|---|---|---|
| 1 Starter | Two pine boards on four tapered legs, an apron with one shallow drawer, an H of stretchers, steel corner plates. | A deep cream 4:3 monitor on a round swivel foot; a small cream keyboard; an off-white mouse without side buttons; a small pad. |
| 2 Student | A white top on a three-drawer pedestal with pine fronts and a pine slab leg, an open cubby, a back panel, a steel foot rail. | A slim black monitor on a silver neck; a black keyboard; a dark mouse; a pad with an edge. |
| 3 Modern gaming | A dark top with cut front corners and a cable notch, a light line in its front edge, two Z-shaped steel legs, a slotted beam. | A gaming display with a lit chin on a chevron foot; a tenkeyless keyboard with violet keys; a desk mat. |
| 4 Approved | The approved setup, unchanged. | Unchanged (two monitors, keyboard, mouse; its mat is part of the desk). |
| 5 Streamer | A wide walnut top scooped at the front, on two telescoping columns with light lines and long feet, a control paddle, a slim black bridge on posts with a light under it. | An ultrawide and a turned second display on the bridge; an aluminium keyboard with white keys and a wrist rest; a white mouse with three side buttons; a long mat. |
| 6 Creator | A thick oak top on two white pedestals (three drawers; a vented cabinet), a slotted back panel, a full-width hutch of four open bays with a light line. | A main display between two upright ones on the hutch; a full-size keyboard with number pad and teal keys; a larger mouse. |
| 7 Elite | An L: a long wing and a return, light lines in both inner edges, four cross-braced steel frames, a slotted beam, a vented power hub along the return. | Two displays stacked on one tall column (a main one and a wide bar above), two more turned in at the sides; a full-size keyboard with a macro column and a rest; a mouse with a lit base. |
| 8 Luxury | A thick walnut top with canted corners and gold inlay; two panelled three-drawer pedestals with plinths, cornices and turned gold feet; a fluted panel between them; a gallery of five small drawers along the back; the back and sides panelled too. Gold only as lines, pulls and feet. | A wide display on a walnut neck between two upright ones on gold columns, gold lines for lights; an ivory keyboard with walnut modifier keys and a gold dial in a walnut case; an ivory mouse on a gold base; a green leather blotter with a gold edge. |
| 9 Cyber | A dark metal top drawn in straight cuts with a notch for the user and cyan-to-violet lines in its front faces; hexagonal ring legs lit from inside on lit feet; a hexagonal spine; vent plates; a raised console with a slanted lit face. | Cut-cornered displays with side fins on blade stands with hexagonal lit feet: a main one with a wide bar above it, two upright ones; a keyboard with fins and a lit skirt; a mouse on a hexagonal skid with a lit base; a hexagonal mat with a lit edge. |
| 10 Inferno | A slab of obsidian knapped to a jagged outline and cracked with lava; clusters of basalt columns on rock plinths, lava seams down the front columns, broken stubs and spires with molten cores; a beam with a lava line; a raised altar; a crest of shards behind it. | Horned displays on leaning obsidian shards with jagged lit feet: a main one with a crown bar above it, two upright ones; an obsidian keyboard with a crest of shards, blade fins and a lit skirt; an obsidian mouse on a jagged skid with a lava base; a jagged mat with a lava edge. |

| Tier | Slug | Size X × Y × Z, studs | Triangles | Objects |
|---|---|---|---|---|
| 1 | `desk-tier-01` | 6.00 × 2.93 × 2.95 | 716 | 7 |
| | `monitor-tier-01` | 2.36 × 1.32 × 2.41 | 976 | 10 |
| | `keyboard-tier-01` | 2.57 × 1.09 × 0.31 | 960 | 6 |
| | `mouse-tier-01` | 0.63 × 1.09 × 0.41 | 2,088 | 7 |
| | `mousemat-tier-01` | 1.67 × 1.33 × 0.03 | 44 | 1 |
| | **setup** | | **4,784** | 31 |
| 2 | `desk-tier-02` | 7.20 × 3.12 × 2.95 | 1,326 | 10 |
| | `monitor-tier-02` | 2.83 × 1.13 × 2.35 | 1,122 | 12 |
| | `keyboard-tier-02` | 2.67 × 1.37 × 0.36 | 1,496 | 7 |
| | `mouse-tier-02` | 0.70 × 1.15 × 0.43 | 2,088 | 7 |
| | `mousemat-tier-02` | 1.63 × 1.36 × 0.03 | 108 | 2 |
| | **setup** | | **6,140** | 38 |
| 3 | `desk-tier-03` | 8.40 × 3.27 × 2.95 | 1,084 | 6 |
| | `monitor-tier-03` | 3.36 × 1.09 × 2.81 | 1,268 | 14 |
| | `keyboard-tier-03` | 3.25 × 1.37 × 0.36 | 1,728 | 9 |
| | `mouse-tier-03` | 0.78 × 1.17 × 0.45 | 2,224 | 8 |
| | `mousemat-tier-03` | 6.36 × 1.69 × 0.03 | 108 | 2 |
| | **setup** | | **6,412** | 39 |
| 4 | `gaming-desk-v4` | 9.24 × 4.09 × 3.58 | 4,816 | 14 |
| | `monitor-v4` | 3.53 × 1.25 × 3.00 | 1,872 | 15 |
| | `monitor-side-v4` | 1.67 × 1.16 × 3.27 | 1,680 | 14 |
| | `keyboard-v4` | 2.67 × 1.37 × 0.43 | 1,944 | 10 |
| | `mouse-v4` | 0.78 × 1.21 × 0.45 | 2,268 | 9 |
| | **setup (approved, unchanged)** | | **12,580** | 62 |
| 5 | `desk-tier-05` | 10.60 × 3.73 × 3.48 | 1,330 | 9 |
| | `monitor-tier-05` | 4.60 × 1.16 × 2.95 | 1,562 | 15 |
| | `monitor-tier-05-b` | 2.93 × 1.11 × 2.71 | 1,628 | 14 |
| | `keyboard-tier-05` | 3.25 × 1.81 × 0.43 | 2,194 | 11 |
| | `mouse-tier-05` | 0.79 × 1.21 × 0.45 | 2,336 | 9 |
| | `mousemat-tier-05` | 7.16 × 1.89 × 0.03 | 108 | 2 |
| | **setup** | | **9,158** | 60 |
| 6 | `desk-tier-06` | 11.40 × 3.95 × 3.79 | 1,936 | 11 |
| | `monitor-tier-06` | 4.07 × 1.25 × 3.19 | 1,518 | 15 |
| | `monitor-tier-06-l`, `-r` | 1.73 × 1.16 × 3.24 | 1,528 each | 14 each |
| | `keyboard-tier-06` | 4.00 × 1.37 × 0.43 | 2,522 | 10 |
| | `mouse-tier-06` | 0.86 × 1.21 × 0.48 | 2,336 | 9 |
| | `mousemat-tier-06` | 7.43 × 1.96 × 0.03 | 108 | 2 |
| | **setup** | | **11,476** | 75 |
| 7 | `desk-tier-07` | 12.00 × 6.80 × 3.25 | 3,028 | 8 |
| | `monitor-tier-07` (two screens) | 4.73 × 1.53 × 4.97 | 2,644 | 14 |
| | `monitor-tier-07-l`, `-r` | 3.07 × 1.12 × 2.86 | 1,624 each | 14 each |
| | `keyboard-tier-07` | 4.25 × 1.81 × 0.43 | 2,674 | 11 |
| | `mouse-tier-07` | 0.81 × 1.21 × 0.45 | 2,336 | 8 |
| | `mousemat-tier-07` | 6.09 × 1.89 × 0.03 | 108 | 2 |
| | **setup** | | **14,038** | 71 |
| 8 | `desk-tier-08` | 11.87 × 4.14 × 3.46 | 4,510 | 14 |
| | `monitor-tier-08` | 4.73 × 1.23 × 2.99 | 1,564 | 15 |
| | `monitor-tier-08-l`, `-r` | 1.87 × 1.09 × 3.14 | 1,554 each | 14 each |
| | `keyboard-tier-08` | 4.00 × 1.37 × 0.43 | 2,522 | 10 |
| | `mouse-tier-08` | 0.80 × 1.21 × 0.45 | 2,336 | 9 |
| | `mousemat-tier-08` | 6.09 × 1.83 × 0.03 | 108 | 2 |
| | **setup** | | **14,148** | 78 |
| 9 | `desk-tier-09` | 12.80 × 4.40 × 3.32 | 1,516 | 7 |
| | `monitor-tier-09` (two screens) | 5.27 × 1.18 × 4.57 | 1,680 | 13 |
| | `monitor-tier-09-l`, `-r` | 2.20 × 1.16 × 3.08 | 938 each | 13 each |
| | `keyboard-tier-09` | 4.57 × 1.44 × 0.43 | 2,696 | 11 |
| | `mouse-tier-09` | 1.07 × 1.32 × 0.45 | 2,196 | 8 |
| | `mousemat-tier-09` | 7.83 × 1.96 × 0.03 | 80 | 2 |
| | **setup** | | **10,044** | 67 |
| 10 | `desk-tier-10` | 13.73 × 4.80 × 4.22 | 1,732 | 7 |
| | `monitor-tier-10` (two screens) | 4.60 × 1.33 × 5.38 | 1,674 | 13 |
| | `monitor-tier-10-l`, `-r` | 2.07 × 1.29 × 3.78 | 924 each | 13 each |
| | `keyboard-tier-10` | 4.70 × 1.44 × 0.61 | 2,792 | 12 |
| | `mouse-tier-10` | 1.07 × 1.41 × 0.45 | 2,214 | 8 |
| | `mousemat-tier-10` | 7.77 × 1.99 × 0.03 | 136 | 2 |
| | **setup** | | **10,396** | 68 |

The nine new setups together: 86,596 triangles in 56 assets. With the approved setup: 99,176.

## Checks

- `kit.coplanar`, each of the 56 assets at the origin: **0**. Ten real pairs were found there on
  the first pass and fixed (tier 2's apron and shelf, tier 7's frame connector, tier 8's cornice
  against its apron, and tier 10's cracks, whose two tapering walls read as one plane and were
  redrawn with parallel sides).
- `kit.coplanar`, in the ten assembled setups in the lineup, each asset and across the assets of
  a tier: one report, tier 5's mouse (palm against chassis, 0.004 stud², in its lineup place 36
  studs out). In its setup with the desk at the origin and at two other places it is absent; at a
  fourth place it reports two. That is the same position-dependent report the approved mouse
  gave (the same form); I read it as false, which is a reading, not a proof. Four more reports of
  that kind (nearly parallel stand faces on tiers 9 and 10) were removed by making the faces
  exactly parallel.
- Resting and clipping, a check written for this task: from every asset's lowest points a ray
  down onto the desk and mat, and the triangles of every pair of assets in a tier tested for
  crossing. After fixes every new asset rests on its support over its whole footprint (0 points
  hanging, 0 above the surface) and no two assets cross. What it found and what was changed:
  tier 1's mouse was longer than its pad; tier 3's monitor foot overhung the cable notch; tier
  5's second monitor foot overhung the bridge; tier 7's main monitor stood in the power hub
  (the hub moved to the return); tier 9's side monitors overhung the console's ends.
  Run on the approved setup too, it reads both of its monitor bases as resting on a 0.03-stud
  step with part of each base over the lower surface. The approved setup was not changed.
- `kit.audit(approach="hard-surface")` on all 56: no notes on 38. Notes left: raw corners below
  the range on `desk-tier-03` (0.23), `desk-tier-07` (0.32), `mousemat-tier-01` (0.33) and the
  upright monitors of tiers 6 and 8 (0.34, 0.35; the approved upright monitor reads 0.346), which
  also read 0.088 and 0.081 for chamfer over piece (the approved one 0.087);
  chamfer over piece above the range on the mice of tiers 1, 3, 5, 6, 7, 8 (0.085–0.098, the
  approved mouse's curved body reads 0.089), the keyboards of tiers 1, 7, 10 (0.09–0.135),
  `desk-tier-02` (0.26, the thin shelf) and `desk-tier-10` (0.50: the slab's knapped underside
  is a 0.24 chamfer on a 0.46 slab, on purpose).
- `kit.values`: read on all 56; 39 report parts within 0.035 of each other in value. Most are
  the approved setup's own dark-on-dark pairs carried over (monitor shell, housing and base;
  keyboard case and top plate; mouse chassis and glide), separated there by seams and steps and
  not by value. New ones that touch where it shows: tier 1's legs and apron (0.025), tier 2's
  shelf and panel (0.002, one white) and its slab leg and drawer fronts (0.002, one pine),
  tier 6's top and hutch shelf (0.027, one oak), tier 8's walnut parts (pedestals, mouldings,
  gallery and frame within 0.015–0.031 of each other, and the flutes within 0.009 of their
  panel), tier 9's frame and console (0.028), tier 10's obsidian parts (columns, beam, top and
  altar within 0.005–0.032; monitor shells, housings and stands within 0.005–0.015). The themed
  tiers are meant to be one material, but it means their parts separate by edges and lights only.
- Export on all 56: triangle counts unchanged through prep. Plane buckets and vertex normals:
  53 come back with 0 mismatched buckets and at most 0.11 degrees of normal drift. Three did
  not, and each was looked at: `mousemat-tier-01` is a single part, which prep names after the
  slug, so the checker (which pairs parts by name) matched nothing; compared under one name it
  is 0 mismatched, 0 drift. `mouse-tier-02` and `mouse-tier-08` each have one facet of about
  0.001–0.002 stud² whose normal rounds into the neighbouring bucket; compared at one decimal
  both are 0 mismatched.

## Weaknesses that remain (most serious first)

1. **Tier 5 is simpler than tier 4 below it.** The approved desk has three drawers, a riser,
   a built-in mat and 4,816 triangles; the streamer desk above it is a top on two columns with
   a bridge, 1,330. It is wider and its screens and keyboard are a step up, but as a piece of
   furniture it reads plainer. The same holds, less strongly, for tier 6 (1,936). I did not
   pad them with detail to beat a number.
2. **The mice are one form in ten finishes.** Every mouse is the approved mouse's body with
   its size, buttons, colours and lights as arguments; tiers 9 and 10 add a skid plate under
   it. They progress in material and equipment, not in silhouette, and at about 2,100–2,340
   triangles the starter's mouse is heavier than its desk.
3. **The keyboards share one construction** (wedge case, top plate, separate caps). Layout,
   size, colour, rests, fins and crests differ; the cyber keyboard is not a new shape (I
   planned a split one and did not build it).
4. **Three of the last four tiers use the same screen arrangement**: a main display between
   two upright ones (6, 8), or that with a bar above (9, 10). The stands, shells and the
   desks under them differ; the arrangement does not.
5. **Lights are atlas colours, not light.** Cyan, violet and lava lines are flat swatches in
   grooves; nothing glows in the viewport and none was seen as Neon. The inferno's legs are
   near-black with thin seams: from the front they read as dark masses.
6. **The painted screens are small in the atlas** (384 × 256 px for a main screen, half that
   for side screens and bars) and soften up close, as the approved setup's do.
7. **The luxury keyboard's brown modifier keys** read as chocolate against ivory; whether that
   is elegant or heavy is a matter of taste I could not settle.
8. **The return of tier 7's L is empty** apart from the power hub: the brief excludes PCs, and
   nothing else was put there.
9. **Tier 10's left and right leg clusters are mirror images** with different heights, not two
   different clusters.

## Resting on my interpretation (not confirmed)

- Slugs `desk-tier-NN`, `monitor-tier-NN` (`-b`, `-l`, `-r` for further screens),
  `keyboard-tier-NN`, `mouse-tier-NN`, `mousemat-tier-NN`; tier 4 keeps its approved names.
- "Mouse mats where appropriate": every new tier has one as a separate asset; tier 4's stays
  part of its desk.
- A display stacked above another on one stand (tiers 7, 9, 10) is part of that monitor asset,
  not a separate one.
- One atlas and one material a tier, so a tier's assets share a texture but tiers do not.
- Sizes: every top at the approved desk's height; widths from 6.0 studs (tier 1) to 13.7
  (tier 10); mice and keys at the approved setup's scale throughout.
- Tier 8's gold is kept to inlay lines, pulls, feet, monitor columns and trims, the mouse base
  and the mat edge; "restrained" was my measure.
- Risers, hutch, gallery, console and altar are part of their desks, as the approved desk's
  riser is.
- "The lower tiers should remain grounded": tiers 1–3 use only ordinary furniture; the first
  themed geometry is tier 9.
- The support check's reading of the approved setup is reported, not acted on.

## Not checked

- Nothing imported into Roblox Studio, by standing instruction (C18): scale against a
  character, how the painted screens filter and compress, colours under Studio lighting, the
  lines as Neon, 56 separate imports.
- No renders, silhouette tiles or true distance views (C11): the distance sheet is a scaled
  viewport capture.
- Undersides were not captured.
- `pipeline/roblox/style_parts.luau` does not know the new prefixes.
- Triangle counts were read in Blender and from the exported `.glb`; the `.fbx` files were
  written by the same step and not read back.
