# The ten desk setups, revised — review

Status: **APPROVED (C45, 2026-12-07)** — "verdict on the revised collection is that im a fan". Filed as
approved on my reading of those words; nothing below was changed after the verdict.

Was: awaiting verdict · built 2026-12-07 · asked for by C44 (in full:
`../desk-tiers/feedback-2026-12-07.md`): "The underlying modelling style is good, but several desk
designs need improvement, particularly the progression and creative direction."
Approach: unchanged, the approved desk setup's (dark hard-surface, finished part by part). Nothing
here is a rule: the C41 hold on the permanent framework is read as standing.

The first collection is kept exactly as it was judged (`../desk-tiers/`, its script, its 56 assets,
its exports, `assets/blender/desk-tiers.blend`). The revision stands beside it: 18 new assets with
`-v2` slugs (seven desks, nine mice, tier 9's keyboard and mat) and everything else reused as it
was. Tier 4 is the approved setup; none of its files were edited.

Captures (solid-shaded viewport, textures shown; no renders, by instruction):

- Old against new, tier by tier: `before-after-true-scale-viewport.png` (orthographic, every tile
  framed on the same box, so one scale throughout).
- The revised ten: `lineup-true-scale-viewport.png` (same framing and scale as above) and
  `lineup-perspective-viewport.png` (both rows of the lineup from one perspective framing).
- Each redrawn desk: `tier-NN-inspection-viewport.png` for tiers 2, 3, 5, 6, 7, 9 and 10 (three
  views each, each framed on its own, so not to one scale).
- Every mouse, first collection behind and revision in front, beside the approved keyboard:
  `mice-true-scale-viewport.png` (one scale; top-down and three-quarter).

Source: `pipeline/blender/builds/desk_tiers_v2.py`, which imports the first collection's script
read-only and draws only what changed. It uses the first collection's atlases; no texture was
repainted. Scene `assets/blender/desk-tiers-v2.blend` (the revised ten in two rows of five, 17
studs apart; the first collection's replaced assets stand 60 studs behind for comparison). Each
new asset separately: `assets/roblox-ready/<slug>/` (`.glb`, `.fbx`, manifest) and
`assets/blender/<slug>.blend`.

## The mice ("This is a strict requirement.")

"Use the manually corrected mouse size from our approved desk as the reference and verify the
relative dimensions programmatically."

The reference, measured: in the saved scene of the approved setup the mouse's nine objects carry a
hand-set object scale of 0.7483 (every other object is at 1.0), which makes the mouse
**0.581 × 0.903 × 0.336 studs**. The first collection built every mouse from the script's larger
size (0.776 × 1.207 × 0.449) and stood tier 4's at scale 1.0, so every mouse was a third too big.

Now every mouse is built at the reference scale (tier 1 slightly smaller, as a basic office mouse;
tiers 9 and 10 scaled down further so that their skids stay inside the reference). Table read from
Blender by `desk_tiers_v2.mouse_table()`; pass = every dimension between 0.85 and 1.05 of the
reference, and mouse width ÷ keyboard width no larger than the approved setup's 0.218.

| Tier | Size (studs) | × reference (W, L, H) | Width ÷ its keyboard's width | Length ÷ keyboard depth | Width ÷ desk width | |
|---|---|---|---|---|---|---|
| 1 | 0.503 × 0.873 × 0.328 | 0.866, 0.966, 0.975 | 0.195 | 0.803 | 0.084 | pass |
| 2 | 0.521 × 0.860 × 0.321 | 0.897, 0.952, 0.956 | 0.195 | 0.626 | 0.072 | pass |
| 3 | 0.581 × 0.877 × 0.336 | 1.000, 0.971, 0.999 | 0.179 | 0.639 | 0.062 | pass |
| 4 (reference) | 0.581 × 0.903 × 0.336 | 1, 1, 1 | 0.218 | 0.658 | 0.063 | — |
| 5 | 0.591 × 0.903 × 0.336 | 1.018, 1.000, 0.999 | 0.182 | 0.500 | 0.055 | pass |
| 6 | 0.606 × 0.903 × 0.336 | 1.044, 1.000, 0.999 | 0.152 | 0.657 | 0.052 | pass |
| 7 | 0.607 × 0.903 × 0.336 | 1.046, 1.000, 0.999 | 0.143 | 0.500 | 0.051 | pass |
| 8 | 0.602 × 0.903 × 0.336 | 1.036, 1.000, 0.999 | 0.150 | 0.657 | 0.051 | pass |
| 9 | 0.598 × 0.934 × 0.305 | 1.031, 1.034, 0.908 | 0.130 | 0.649 | 0.044 | pass |
| 10 | 0.590 × 0.938 × 0.301 | 1.015, 1.039, 0.895 | 0.125 | 0.651 | 0.039 | pass |

Notes on the table. Widths above 1.00 are the side buttons, which the approved mouse has fewer of.
Tier 1's length ÷ keyboard depth is high because its keyboard is shallow (1.09 studs), not because
the mouse is long. Tiers 5 and 7 read 0.500 because their keyboards carry a wrist rest. Width ÷
desk width is reported, not judged: the small desks make the same mouse a larger share.

**Tier 4's mouse.** In the lineup the approved mouse stands at the hand-set 0.7483, as in the
saved approved scene. The exported asset `mouse-v4` (GLB, FBX, its script) is still the size the
script builds, 0.776 × 1.207 × 0.449: it was not touched, because "Tier 4: Approved. Keep
unchanged." Asked whether to export it again at the corrected size, the user answered
(2026-12-07): "the current size is fine." Read as: leave the export as it is. Nothing was changed.

## What changed, against each line of the feedback

| Tier | The feedback | What was done |
|---|---|---|
| 1 | "Good. Keep unchanged." | Desk, monitor, keyboard and mat untouched. Only the mouse is smaller (the strict rule; my reading, see below). |
| 2 | "The white tabletop looks strange. Use a more natural wooden colour palette, similar to tier 1, while preserving its improved construction." | Same construction (pedestal, slab leg, cubby, back panel, foot rail). The top is now pine like tier 1's and a little thicker; the carcass, slab and panel are walnut; drawer fronts and shelf are pine. |
| 3 | "Too thin and generic. Give it more gaming-oriented personality and more substantial geometry." | Redrawn. A thick dark top with a scooped front, cut corners and two cable notches, over a stepped subframe with a slotted plate; light lines either side of the scoop; heavy plate legs with two triangular windows, a violet inlay and steel toe caps; a hexagonal foot bar; a louvred cable tray; a headset hook and a cup ring. |
| 4 | "Approved. Keep unchanged." | Untouched. Its mouse stands at the user's own corrected scale. |
| 5 | "Probably the weakest desk in the collection… Substantially redesign it with a more interesting silhouette, better construction and greater visual complexity." | Redrawn as a broadcast desk. Walnut top with a scoop on a dark subframe; an equipment rack on the left (drawer, louvres, a mixer with knobs and violet faders), three drawers on the right; a black monitor riser on walnut blocks with a light line; a stream deck with lit keys; and over it a rig: two clamped masts, a braced truss, two key lights, a recording sign with a red lamp, a microphone on a boom arm. 7.9 studs tall, the tallest silhouette in the collection. |
| 6 | "Also particularly weak. The monitor arrangement is good, but the desk itself is extremely uninspiring. Make it feel like a genuinely professional creator setup." | Redrawn as a studio production desk; the monitor arrangement is kept. Sculpted oak cheeks at both ends; an oak top with a padded front rest; a control surface let into the right (jog dial, faders, keys); a drawing tablet and pen on the left; drawers left, a gear rack right; a bridge shelf on two racks of equipment with a light line; a studio speaker at each end. |
| 7 | "Good foundation, but the right-hand extension feels unnecessarily empty. Improve its visual interest and functionality." | The L and its trusses are kept. The return now carries a console with a slanted face (lit macro keys, two dials, a vent), an indigo work mat let into the top, a charging dock and a headset on a stand; under it, a cabinet facing the player with two drawers and a louvred plate. |
| 8 | "My favourite of the new desks… Only make minor refinements where necessary." | The desk, screens, keyboard and blotter are untouched. The only change is the mouse at the reference size. I found nothing else that needed refining and did not invent changes. |
| 9 | "Not futuristic enough. Push the geometry, technology, lighting and peripheral designs considerably further." | Redrawn, not as furniture. Three plates parted by lit rails on a hexagonal spine; under the centre a reactor core (lit column, three containment rings, three blades, a lit hexagonal base); the wing tips do not have legs, they hover on beams of light between emitters and floor pads, with two floating rings on each beam; light lines in every front face; a console with a slanted lit face; a projector and floating hexagonal emblem on each wing. New keyboard (wider cut wings with lit inlays, underglow), new mouse (narrow prow skid, two cyan fins) and new mat (cut corners, lit rim, two lit traces). |
| 10 | "Not volcanic enough. Introduce stylised obsidian rock formations, molten lava channels and glowing structural elements. The volcanic theme should be immediately recognisable from the geometry alone." | Redrawn as an outcrop, not furniture. A thick jagged obsidian slab with five lava channels: two run off the ends as lava falls into pools on the floor, two drip off the front. It rests on two outcrops of four rock strata with glowing lava between the layers, basalt columns with molten cores at the front corners, and a rock arch with a lava line. Under the centre a three-strand lava fall drops between two rock ribs into a large pool with islands. Spire clusters at the back corners, a crest of nine shards, an altar for the screens. New mouse on a narrower knapped skid. |

General points. "Chunkier, more substantial": tops are thicker (tier 3 from thin to 0.28 stud,
tier 10 to 0.37 stud) and every redrawn desk has a subframe, pedestals or rock under it instead of
thin legs. "The desks themselves should communicate progression independently of the number of
monitors": the desks alone now go trestle → wooden pedestal desk → gaming frame → approved →
broadcast rig → studio console → L battlestation → panelled walnut → hovering reactor → lava
outcrop, and grow from 6.0 to 15.3 studs wide.

## The assets

Sizes are X × Y × Z in studs, each asset alone at its own origin; triangles are read from the
evaluated meshes in Blender (never estimated) and agree with the exported files.

| Asset (new) | Size | Triangles | Objects |
|---|---|---|---|
| `mouse-tier-01-v2` | 0.50 × 0.87 × 0.33 | 2,088 | 7 |
| `desk-tier-02-v2` | 7.20 × 3.12 × 2.95 | 1,324 | 10 |
| `mouse-tier-02-v2` | 0.52 × 0.86 × 0.32 | 2,088 | 7 |
| `desk-tier-03-v2` | 9.31 × 3.40 × 2.95 | 1,868 | 12 |
| `mouse-tier-03-v2` | 0.58 × 0.88 × 0.34 | 2,224 | 8 |
| `desk-tier-05-v2` | 10.80 × 4.00 × 7.92 | 4,952 | 29 |
| `mouse-tier-05-v2` | 0.59 × 0.90 × 0.34 | 2,336 | 9 |
| `desk-tier-06-v2` | 11.60 × 4.31 × 5.12 | 5,564 | 29 |
| `mouse-tier-06-v2` | 0.61 × 0.90 × 0.34 | 2,336 | 9 |
| `desk-tier-07-v2` | 12.00 × 6.80 × 4.78 | 5,562 | 18 |
| `mouse-tier-07-v2` | 0.61 × 0.90 × 0.34 | 2,336 | 8 |
| `mouse-tier-08-v2` | 0.60 × 0.90 × 0.34 | 2,336 | 9 |
| `desk-tier-09-v2` | 13.60 × 4.93 × 4.78 | 3,224 | 14 |
| `keyboard-tier-09-v2` | 4.60 × 1.44 × 0.43 | 2,720 | 11 |
| `mousemat-tier-09-v2` | 6.49 × 2.09 × 0.05 | 164 | 2 |
| `mouse-tier-09-v2` | 0.60 × 0.93 × 0.31 | 2,226 | 9 |
| `desk-tier-10-v2` | 15.33 × 5.48 × 5.22 | 2,462 | 9 |
| `mouse-tier-10-v2` | 0.59 × 0.94 × 0.30 | 2,214 | 8 |

The 18 new assets: 48,024 triangles. Whole setups, new and reused assets together:

| Tier | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | All ten |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Triangles | 4,784 | 6,138 | 7,196 | 12,580 | 12,780 | 15,104 | 16,572 | 14,148 | 11,890 | 11,126 | 112,318 |

Every desk top is at 2.95 studs, the approved desk's. Reused without change: all monitors, the
keyboards of every tier but 9, the mats of every tier but 9, and the desks of tiers 1, 4 and 8.

## Checks

- **Coplanar** (`kit.coplanar`, same-facing faces at least 0.012 stud apart, hidden ones included):
  0 for every new asset at its origin. In the assembled lineup, one report: tier 5's mouse, two of
  its own faces 0.0067 stud apart at its place on the desk only (0 at the origin). This is the same
  position-dependent rounding seen in the first collection, not a modelling overlap.
- **Supports**: every asset rests on what is under it (desk top or mat); no asset's triangles cut
  into another's.
- **Audit** (`kit.audit`, hard-surface): no failures. Notes: the mice's curved bodies, tier 2's
  desk and tier 10's knapped slab exceed the bevel-share note; tier 9's desk is just inside the
  raw-hard-edge note.
- **Tone values** (`kit.values`): read for every new asset. Neighbouring dark parts are close in
  tone on several desks (for example tier 5's frame, rig and riser within 0.03 of each other;
  tier 10's rock, columns and arch within 0.02). The separation there comes from the lit lines and
  the wood, not from the darks.
- **Export** (`check_glb.py`, prepared file against the raw one): 17 of 18 with no mismatched
  planes. `desk-tier-10-v2` reports two, both the same small chamfer facet on a basalt column whose
  normal falls on a rounding boundary (0.44 / 0.45); its triangle count is unchanged (2,462) and
  the largest normal drift is 0.14°.

## Weaknesses (mine, before any verdict)

1. **Tier 3 changes least at lineup distance from the front.** Its new legs, toe caps, tray and
   hook read from the side and three-quarter; face-on it is still a dark top on two legs. It may
   still be read as too plain between tiers 2 and 4.
2. **Tier 5's rig is thin.** The masts and truss are slim next to the desk and at a distance read
   as lines; the key lights and sign carry the silhouette more than the truss does.
3. **Tier 10's desk is light for an endgame piece**: 2,462 triangles, fewer than tiers 5 to 7. Its
   front corner columns still read as plain pillars, and in the unlit viewport the lava is an
   orange-tan colour, not a glow. How molten it looks depends on Roblox lighting and materials,
   which I have not seen.
4. **Tier 9's console face is light grey and bright**, the brightest surface on that desk, and
   competes with the cyan lines.
5. **Tier 6's speakers are small** against three large screens.
6. **Tier 8 is the first collection's desk exactly.** If "minor refinements" was meant as an
   invitation, I took the cautious reading.
7. **Tiers 9 and 10 keep the first collection's monitors**; tier 10 keeps its keyboard and mat.
   The feedback asked for "peripheral designs" to go further on tier 9 (keyboard, mouse and mat
   redrawn) but the screens were not redrawn on either.
8. **Dark-on-dark**: several desks separate their dark parts by 0.02–0.03 in tone only (see
   Checks).
9. **No new textures.** All colour comes from the first collection's atlases; wood grain and
   painted detail are no richer than before.

## My readings (say if any is wrong)

- "Tier 1: Good. Keep unchanged." and "Tier 4: Approved. Keep unchanged." cover the desks, screens,
  keyboards and mats; "The mice MUST be smaller… across the collection" covers their mice too.
  Tier 1 has a new smaller mouse; tier 4's is shown at the user's own corrected scale.
- Desks 5, 6 and 7 carry equipment the brief did not list (key lights, microphone, sign, speakers,
  tablet, control surface, headset, dock). It is modelled as part of each desk, not as separate
  assets. "Do not include PCs or chairs." is kept: there is neither.
- "stop restricting yourself to furniture that could realistically exist" is read as licence for
  tier 9 to hover on light and tier 10 to be a rock formation with lava pooling on the floor. Tier
  10 is therefore 15.3 studs wide including its pools.
- The mouse-to-desk-width ratio is reported but not used as a pass criterion.

## Not checked

- Nothing was put into Roblox Studio; how the lit parts, the lava and the hovering beams look
  in-game is unknown.
- No renders (viewport captures only, by instruction); the perspective lineup is a viewport view,
  not gameplay.
- Collision, pivots and how a player's character sits at the larger desks (tiers 5, 9, 10).
- `mouse-v4`'s export was not changed, by the user's decision (see the mice section).
