# The ten cameras, fourth collection — review

Status: **judged (C47, 2026-12-07): "Overall, the camera collection is good, but I want a targeted
improvement pass."** Kept as judged for comparison; the pass is the fifth version, `../camera-tiers-v5/`
(feedback in full: `feedback-2026-12-07.md`). · built 2026-12-07 · asked for by C46 (in full: `brief-2026-12-07.md`):
"The previous cameras were technically good, but creatively too conservative. This time, I want a
much more interesting, playful and memorable progression."
Approach: the approved revised desk collection's (hard-surface, finished part by part, one painted
atlas a tier, displays painted, not modelled). Nothing here is a rule: "Do not update the permanent
artistic framework until we have reviewed the results." No rule, kit default, benchmark note or
lesson was changed.

The three earlier camera collections are kept exactly as they were (`../camera-tiers/`,
`../camera-tiers-v2/`, `../camera-tiers-v3/` — the third is the approved one, C40 — with their
scripts, exports and scenes). This collection stands beside them as 20 new assets with `-v4` slugs:
`camera-tier-NN-v4` and `camera-stand-NN-v4`.

Concept images: `../../user/camera-tiers-v4/` (four files; the third image attached was the same as
the second). Used as direction, not copied.

Captures (solid-shaded viewport, textures shown; no renders, by instruction):

- All ten on their supports, one scale: `lineup-true-scale-viewport.png` (orthographic, every tile
  framed on the same 6.6 x 6.6 x 7 stud box) and `lineup-perspective-viewport.png` (the two rows of
  the scene from one perspective framing).
- Each tier: `tier-NN-inspection-viewport.png` — front, back, the camera alone from its show side
  and from its far side, the support alone (each framed on its own, so not to one scale).
- Against the approved third collection, one scale:
  `third-vs-fourth-true-scale-tiers-01-05-viewport.png`, `…-06-10-viewport.png` (the approved
  cameras built into the scene from their own script for the capture, then removed; none of their
  files were touched).

Source: `pipeline/blender/builds/camera_tiers_v4.py` (imports the earlier camera scripts, the PC
tiers and the desk setup read-only) and `camera_tiers_v4_atlas.py` (ten atlases in
`assets/textures/camera-tiers-v4/`). Scene `assets/blender/camera-tiers-v4.blend` (two rows of
five, 7 studs between neighbours, 9 between rows). Each asset separately:
`assets/roblox-ready/<slug>/` (`.glb`, `.fbx`, manifest) and `assets/blender/<slug>.blend`.

## Tier by tier

| # | Brief | Camera | Support |
|---|---|---|---|
| 1 | "Cheap disposable camera, simple construction and basic equipment." | Black plastic shell in a yellow card sleeve with a red corner flash; small fixed lens in a plate, finder, flash, ribbed thumb wheel, painted frame counter. | Plain three-leg tripod: aluminium legs with clip locks, a column, a plastic head with a pan handle. |
| 2 | "More modern compact camera with a retractable lens." | Silver compact, dark top deck, rubber grip, three-stage telescoping lens, blue trim, mode dial, painted rear screen with buttons. | Travel tripod: flat legs braced to a column collar, a crank, a pan-tilt head, blue locks. |
| 3 | "Polaroid-inspired camera. Retain the charming cream and red aesthetic" | Cream box camera with a sloped top, red shutter button, rainbow stripe, a painted print coming out of the slot, brown flash bar. | Wooden field tripod: twin walnut rails a leg, brass clamps and pointed feet, a turned head. |
| 4 | "White and silver futuristic camera with angular construction, cyan accents and unconventional technology." | Dark core in angular white armour split by a slanted cyan seam; octagonal lens shroud; bridge handle with a light bar; painted readout in the armour and a second display on an arm. | No legs: three armour fins on a hex hub, a telescoping column in a stabiliser ring, a gimbal fork with lit pivots. |
| 5 | "ocean-blue materials, wave-inspired geometry, transparent water chambers and restrained coral elements." | Ocean-blue housing with a see-through water chamber (coral, a fish, bubbles inside), bolted porthole lens, wave relief, periscope finder, one coral on the lid, painted gauge. | A fountain: a basin, a water-jet column with foam rings, three curling wave fins, a cradle, two corals and a shell. |
| 6 | "Chocolate-bar-inspired construction, layered chocolate and wafer components, melted chocolate details and cream accents." | Layers: dark chocolate, wafer with a cream line, milk chocolate with moulded segments, icing dripping down all four sides; chocolate lens in a wafer hood; bar pieces, wafer roll, cream swirl with a cherry. | Three wafer-roll legs dipped in chocolate, passing through a pink-glazed doughnut; a biscuit head with chocolate melting over its edge. |
| 7 | "Dark gothic camera incorporating stylised skull and bone geometry, with purple accents." | Riveted iron body behind a bone mask: the lens is the skull's mouth between two fangs over a toothed jaw, the sockets are purple; two spoked reels, vertebrae along the roof, iron spikes, a bone for a side handle, ribs on the far side, painted monitor. | Three long bones in a spiked iron collar, each on an iron claw; a lantern with a purple flame hanging between them. |
| 8 | "Extravagant black-and-gold camera with royal detailing, ornamental construction and premium materials." | Black lacquer in a gold frame: corner posts with jewels, velvet panels with a fleur-de-lis, hand crank, lacquer matte box with gold rims, two gold reels wound with red, a crown on a cushion, a velvet pennant. | A plinth: three black steps edged in gold on gold feet, a fluted column, a head turned by a spoked handwheel, two velvet banners. |
| 9 | "Advanced futuristic cinema camera with dark metallic construction, purple and cyan accents, sophisticated optics and technological components." | Gunmetal cinema camera in plate armour: cyan light line down both sides, fold-out painted monitor in a purple halo, geared lens with two lit rings on rails, matte box with three flags, slanted magazine with two data reels, second readout behind, finder tube, two aerials. | A walker: three armoured, jointed legs with lit knees, pistons and hex pads; a power core under the hub; actuators under the head. |
| 10 | "Large volcanic cinema camera with substantial obsidian geometry, molten lava channels and dramatic glowing orange components." | Obsidian body whose rock plates have split over a molten core, lava in every gap; matte box with a lit rim and a crown of shards; two horns with burning tips; reels wound with ember; a small vent behind them; magma canister; crystals on the far side. | A crag: a rock dais with a lava pool spilling over its edge, a spire with lava runs, three rock ribs carrying the head, crystal clusters. |

Against the progression lines of the brief:

- "The first three cameras should remain grounded and relatively simple." Tiers 1 to 3 are real
  camera types on real tripod types.
- "Later tiers should increasingly resemble professional movie and cinema cameras": 4 is a
  shoulder camcorder, 5 a housing, 6 a box camera with a hood; reels arrive at 7, the matte box
  at 8, rails, flags and a magazine at 9, and 10 is the largest of them.
- "Be creative with the support mechanisms": ten different ones — tripod, braced travel tripod,
  wooden field tripod, fin pedestal with gimbal, fountain column, legs through a doughnut, bone
  tripod with lantern, stepped plinth, jointed walker, rock crag.
- "Lens glass should have convincing depth without resembling an eyeball." The approved cameras'
  lens front (a coloured ring round a dark centre) was not reused. This front is dark steps down
  to a bright retaining ring and dark glass set back, with two off-centre reflections.
- "Use painted textures for display content rather than geometry." Every screen, counter, meter
  and the instant print are painted stretches of the tier's atlas on a flat plate.

## Sizes and triangles (read from Blender, evaluated meshes, at export)

Sizes in studs, length (lens direction) x width x height.

| Tier | Camera | Triangles | Support | Triangles | Camera on support, height |
|---|---|---|---|---|---|
| 1 Starter | 1.07 x 1.69 x 1.07 | 2,710 | 1.39 x 1.56 x 1.47 | 790 | 2.54 |
| 2 Digital | 1.22 x 1.67 x 1.19 | 3,474 | 1.54 x 1.74 x 1.60 | 1,242 | 2.79 |
| 3 Instant | 1.75 x 1.60 x 1.77 | 2,268 | 1.65 x 1.85 x 1.82 | 1,014 | 3.57 |
| 4 Futuristic | 2.56 x 1.33 x 1.68 | 2,310 | 1.76 x 1.94 x 2.13 | 996 | 3.81 |
| 5 Water | 1.79 x 1.89 x 1.86 | 3,986 | 1.88 x 1.81 x 2.27 | 1,786 | 4.13 |
| 6 Chocolate | 2.52 x 1.51 x 2.03 | 4,222 | 1.65 x 1.81 x 2.48 | 1,800 | 4.50 |
| 7 Skull | 2.81 x 1.67 x 2.34 | 4,542 | 2.22 x 2.51 x 2.73 | 1,792 | 5.07 |
| 8 Royal | 2.79 x 1.71 x 2.68 | 5,410 | 1.92 x 1.92 x 3.00 | 1,692 | 5.37 |
| 9 Cyber | 3.68 x 2.10 x 2.65 | 4,750 | 2.83 x 3.05 x 3.27 | 1,594 | 5.92 |
| 10 Inferno | 4.22 x 2.17 x 2.72 | 4,792 | 3.11 x 3.03 x 3.53 | 916 | 6.25 |

Cameras 38,464, supports 13,622, all twenty 52,086 triangles. One material an asset (the tier's
atlas), except tier 5's camera, which has a second, see-through one for the water.

## Checks

- Z-fighting (`kit.coplanar`: faces of different pieces facing the same way within 0.012 stud and
  overlapping): 0 on all twenty assets at the origin; 0 with each camera standing on its support.
  The first run found 31; each was moved apart or widened, not hidden.
- Floating parts (my own check for this collection: every piece must cross or touch another,
  measured on the meshes): 0 on all twenty. The first run found six (tier 3's print, tier 7's
  lantern flame, tier 9's two aerials and two side flags); each now sits in what holds it.
- Reels: on tiers 7 and 8 the two reels were cutting through each other; respaced, and tier 8's
  crown moved clear of the front reel.
- Export: raw GLB → `bin/jamnova prep` → `scripts/check_glb.py`, passed for all twenty (normals
  within 0.03 degrees of the source, none unmatched).
- `kit.audit` (hard-surface ranges; figures, not a pass mark): the cameras sit inside the ranges
  except tier 6 (raw corners 0.344 against 0.35) and wide-chamfer notes on tiers 5 and 7. Every
  support except tier 8's is below the raw-corner range (0.09 to 0.35 against 0.35-0.75), because
  supports are mostly turned and tapered parts (legs, columns, bones, wafer rolls) and not boxes.
  I did not chase the figure.

## Weaknesses

1. Tiers 9 and 10 are both dark bodies carrying lit accents. They separate by colour (cyan and
   purple against orange) and silhouette more than by value.
2. Tier 10's support is the plainest-built of the upper tiers (916 triangles): the spire is a
   tapered seven-sided prism. It is the largest, but tier 8's plinth and tier 9's walker are more
   worked.
3. Tier 10's horns are three straight segments each with a visible joint, and the matte box's
   shards are thin from some angles.
4. Footprints do not grow evenly: tier 6's support is narrower than tier 5's, and tier 8's plinth
   (1.92 studs) is narrower than tier 7's bone tripod (2.51). Height and mass grow; width does not
   at those two steps.
5. Tiers 1 and 2 stand on two ordinary tripods that look alike at a distance (kept grounded on
   purpose).
6. Tier 7's skull is on the front only; from behind it is a dark box with reels, spikes and ribs.
7. The lens glass is the same dark blue on every tier, including chocolate and lava.
8. Glow is paint. Nothing is emissive; in Roblox the neon and lava will only glow if those parts
   are given a glowing material there (they are separate pieces named `Glow…`, `Lava…`).
9. Tier 3's and tier 6's supports dip 0.018 and 0.009 stud below the floor at their foot tips.
10. Tier 8's pennant hangs 0.31 stud below the camera's base, beside the support's head. Off its
    support the camera would not sit flat on that side.
11. Painted screens on tiers 7 to 10 are small and dark; at gameplay distance they read as lit
    rectangles, not as content.

## Readings (mine; say if any is wrong)

- The concept images are direction. Where I left them: tier 10 has horns, shards and a vent and
  no dragon head (tier 7 already has the one face in the set); tier 8 is a lacquer cine camera,
  not a treasure chest; tier 6 is a layered bar, not a slice of cake.
- "Design your own tripods and stands. These have intentionally been excluded from the concept
  image." Two of the images do show supports; I did not follow them.
- "transparent water chambers": built as a see-through material of its own on that one asset.
- Scale: support heights 1.47 to 3.53 studs and cameras 1.07 to 4.22 studs long are my choice
  (the approved third collection ran 1.53 to 3.33 studs of support height).
- "Preserve our previous camera collection for comparison": all three earlier collections are
  kept; the comparison images use the approved third.
- The lens front differs from the approved cameras' on purpose (the eyeball line of the brief).

## Not checked

- Nothing was put into Roblox Studio. How the see-through water sorts there, and how the painted
  glow reads under Roblox lighting, is unknown.
- No renders; captures are the viewport.
- Clipping: parts are seated into each other by design, so there is no automatic test that tells
  wanted overlap from unwanted. I checked the cases I could name by measurement (reels against
  reels, crown, vent, handle; pennant against handwheel; rails against matte box) and by eye in
  the inspection views. An unwanted overlap I did not think to look for could remain.
- Gameplay-distance captures against a character were not taken.
