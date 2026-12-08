# The skull and chocolate cameras, seventh version — review

Status: **no verdict of its own; treated as an unsuccessful experiment (art/REFERENCES.md)** · built 2026-12-07 · asked for by C51 (in full in `art/archive/framework-until-2026-12-07/ART_STYLE.md`
and `art/references/modelling-method/feedback-2026-12-07.md`):
"Proceed with applying the proposed methodology to the skull and chocolate cameras as a seventh
version. Compare the results against both the previous versions and our approved artistic
benchmarks. I want to see genuinely improved complete assets, not merely evidence that the new
methodology has been followed correctly. Do not permanently adopt the methodology or modify our
established defaults until we have evaluated the results."

Four new assets beside the sixth and fifth versions, which are kept and were only read:
`camera-tier-07-v7` (skull), `camera-tier-06-v7` (chocolate), `camera-stand-07-v7` and
`camera-stand-06-v7` (their supports). The method is still a draft. The kit (`jamnova_kit.py`)
has no diff, and no rule, kit default, benchmark note or lesson was changed.

The judgement asked for is whether these look better. The briefs and measurements further down
are there to explain choices and raise questions, not to argue that the assets pass.

## What is different to look at

### Skull camera (tier 7)

| Part | Sixth version | Seventh version | Why |
|---|---|---|---|
| Face | upper teeth only at the sides; the lens sat in an open mouth | a full upper row of teeth across the front, each cut short where the lens passes, so the skull bites the lens | the sixth version's face was sockets, a small nose and a lens |
| Nose | small, just above the lens ring | larger and deeper, a dark heart shape that reads from across a room | same |
| Brow and cheek | a soft overhang | a heavier brow ridge, a cheekbone and a cheek bar running back to the ear, with a dark opening under the bar | the side of the head was blank |
| Cranium | plain | three small nicks cut into the surface (pressed-in seams, not parts set on top) | something to carry "old bone" without the fifth version's stuck-on plates |
| Jaw | a slim swept bar | the same sweep, deeper and thicker, with a taller plate at the hinge | it looked slight beside the skull |
| Bone handle, leg bones | cylinders with balls pushed onto the ends | each bone one surface with two-lobed knuckles | C50: continuous forms modelled as continuous forms |
| Reels, foot plate | thin discs and plate | thicker flanges and plate | judged thin part by part, not by a multiplier |
| Support | the fifth version's, unchanged | redrawn with the one-surface bones | it was the worst case in the audit (23 smooth pieces pushed into smooth pieces) |

### Chocolate camera (tier 6)

| Part | Sixth version | Seventh version | Why |
|---|---|---|---|
| Icing | one poured layer, even drips | the same construction, thicker, with sixteen runs of uneven length, width and spacing and a hem that wanders | "the drips are regular" was my own weakness 7 on the sixth version |
| Cream | a loose rope that leaned | three tidy piped rings drawn to a short point, with the cherry seated on it | the sixth version's swirl was untidy from several angles |
| Cherry stalk | a straight stick | a curved stalk | a small part, decided quickly |
| Top | sprinkles only | a dark-chocolate drizzle laid across the show-side half | the top was empty next to the approved cameras' density of detail |
| Hood | thin walls | thicker walls; the cream band at the mouth resized to match | the walls looked like card |
| Support | melt and glaze as thin sheets | thicker melt and glaze | same judgement as the icing |

Hard-surface parts (chassis, lens, magazine, chocolate bar, wafer roll, dial, eyepiece) keep the
fifth version's designs and the kit's construction. Nothing about them asked to be softened.

## Against the approved benchmarks

`against-approved-benchmarks-viewport.png` puts the approved benchmark PC, the approved
third-version chocolate and skull cameras and the two seventh versions at one scale.

What I see, as my eye and not a verdict:

- **Edge quality on the hard parts holds up.** Chassis, lens and hood have the same crisp
  planes and narrow bevels as the approved cameras. That is expected, since it is the same
  construction.
- **Density of detail is lower than the PC.** The PC carries fans, a screen, tubes, trim and
  handles; the skull camera has one large bone surface, and that surface is still the quietest
  area of any asset on the sheet.
- **The organic parts have no approved equal to compare with.** The approved third-version
  cameras are all machine; there is no approved bone or icing. The nearest test is whether the
  bone and icing sit comfortably beside the machine parts on the same asset. I think the icing
  now does, and the skull does from the front and three-quarter views more than from the side.
- **Silhouette.** Both seventh versions have a stronger outline than their approved
  third-version counterparts, but the third versions are plainer tiers by design, so this says
  little.

Measured, for what it is worth: the approved PC and both approved cameras have 0 smooth pieces
pushed into smooth pieces. The seventh chocolate camera has 4 and the skull camera 34, nearly all
of the latter being teeth seated in bone, which is deliberate (C50: "Naturally separate
mechanical components should remain separate").

## The assets

Triangle counts are read from Blender (evaluated meshes), not estimated. Sizes in studs.

| Asset | Triangles | Sixth | Fifth | Approved third | Objects | Size (x × y × z) |
|---|---|---|---|---|---|---|
| `camera-tier-06-v7` chocolate | 8,430 | 7,508 | 4,866 | 6,084 | 28 | 2.53 × 1.66 × 2.17 |
| `camera-tier-07-v7` skull | 11,596 | 11,292 | 9,128 | 4,700 | 29 | 2.65 × 1.62 × 2.77 |
| `camera-stand-06-v7` chocolate support | 4,090 | 3,962 | 2,360 | | 9 | 1.89 × 1.96 × 2.48 |
| `camera-stand-07-v7` skull support | 2,004 | (used the fifth) | 3,072 | | 10 | 2.22 × 2.51 × 2.74 |

For scale, the approved benchmark PC is 15,744 triangles.

Largest parts: icing 3,452, cream 704, drizzle 360 (chocolate camera); skull 3,304, teeth 1,404,
spine 940, reels 880 (skull camera); glaze 1,272, melt 938 (chocolate support); bones 936 (skull
support).

Captures (lit solid viewport, textures shown; no renders, by standing instruction):

- Versions side by side, cameras alone (approved third, fifth, sixth, seventh):
  `tier-07-versions-viewport.png`, `tier-06-versions-viewport.png`
- A second view of fifth, sixth, seventh: `tier-07-front-fifth-sixth-seventh-viewport.png`,
  `tier-06-show-side-fifth-sixth-seventh-viewport.png`
- On their supports, fifth, sixth, seventh: `tier-07-on-support-viewport.png`,
  `tier-06-on-support-viewport.png`
- Against the approved benchmarks at one scale: `against-approved-benchmarks-viewport.png`
- Four views of each seventh-version camera: `tier-07-inspection-viewport.png`,
  `tier-06-inspection-viewport.png`
- Wireframes of all four: `wireframes-viewport.png`

## Briefs

C51: "Component briefs should be proportionate to the complexity and importance of the
component." Seven components got the full seven questions; eight got one line (teeth, bone
handle, spine, strap, reels, mount, wafer roll, cherry stalk); screws, rivets, sprinkles, glass
and the like got none.

Skull camera:

| Component | Material | Nature | Flat or curved | Sharp edges | Transitions | Weight | Technique |
|---|---|---|---|---|---|---|---|
| Skull (one form) | old bone | organic, rigid | smooth double curvature everywhere; flat only on the socket floors | socket and nose rims held; the nicks; nothing else | brow, cheek bar and muzzle rise out of the one surface; nothing is set on it | heavy | a drawn side profile on an all-quad ball, features raised and sunk in it, one subdivision level |
| Jaw_Lower (one form) | old bone | organic, rigid | a deep rounded bar; broad plates where it rises | none | plate, bar and chin are one sweep | heavy | one section swept along a filleted path |
| Chassis (one form) | dark iron | manufactured, rigid | flat planes | all, with narrow chamfers | screen and battery seated in it; rivets along the foot | heavy | kit block (the approved cameras' construction) |

Chocolate camera:

| Component | Material | Nature | Flat or curved | Sharp edges | Transitions | Weight | Technique |
|---|---|---|---|---|---|---|---|
| Icing (one form) | thick set icing | fluid | a level top; everything else curved | none | top rolls over a shoulder into the skirt; runs end in drops; the lip rolls under onto the cake | normal | forms.columns + forms.pour: one surface |
| Swirl (one form) | piped cream | soft, fluid | curved throughout | none | one rope laid in three rings and drawn to a point | heavy | one section swept along the rope's path |
| Chocolate (one form) | moulded chocolate | manufactured, rigid | flat faces | none hard: a moulded bar's edges are eased | layers stacked with a step between; segments stand proud of the sides | heavy | kit blocks with eased edges (none of the eight kinds; a cast solid) |
| Hood (one form) | biscuit | manufactured, rigid | flat flared walls | the mouth and the corners | flares out of the lens mount, banded with cream | normal | kit loft with the opening cut out |

The chocolate bar fits none of the eight kinds, so its brief names none. C51: the kinds "should
be useful starting points rather than restrictive classifications."

## Checks

- Closed surfaces: 0 open edges on all four.
- Z-fighting: `kit.coplanar` reports 0 with each asset at the origin and 0 for each
  camera-on-support pair placed at the origin.
- Floating parts: 0. Camera and support touch face to face by design.
- Export: all four through the normal path (`common.export_raw` → `jamnova prep
  --source-units studs --keep-parts --keep-normals --no-preview` → `scripts/check_glb.py`):
  `roblox_ready` true, no warnings, triangles in = out, 0 mismatched plane buckets, largest
  vertex-normal drift 0.53°. Files in `assets/roblox-ready/<slug>/`.
- Source `pipeline/blender/builds/camera_tiers_v7.py`; scene
  `assets/blender/camera-tiers-v7.blend` (the seventh versions with the sixth and fifth beside
  them for comparison; the approved imports used for the benchmark sheet were added after the
  save and are not in the file).

## Questions the measurements raise (prompts, not verdicts)

C51: "Technical measurements should help identify potential weaknesses, not dictate whether an
asset is aesthetically successful." These are the points where a number disagreed with a brief.
I looked at each in the captures and left them, for the reasons given.

- Jaw 7.2% of the asset's longest side against a "heavy" starting point of 8%. It reads heavy
  enough beside the skull; thicker and it crowds the lens.
- Teeth 4.2% against 5%. They are teeth; thicker reads as pegs.
- Bone handle 6.4% against 8%, cream swirl 6.1% against 8%. Both look right for what they are.
- Cherry stalk 2.9% against a 3% floor. It is a stalk.
- Smooth pieces pushed into smooth pieces: skull camera 34 (sixth 35, fifth 36), chocolate
  camera 4 (sixth 3). On the skull these are the teeth in the bone. The count barely moved
  because the count was never the thing to fix; the forms that looked assembled were.

## Weaknesses

1. **The side of the cranium is still plain.** The cheek bar and opening help the lower half,
   but above them the bone is one smooth area crossed by the strap. The three nicks are small
   and two of them are hard to find.
2. **The cheek opening reads as a narrow slot**, not as the arch-and-hollow of the reference
   skulls. From the show side it can look like a cut rather than anatomy.
3. **The brow is still rounded, not carved.** Heavier than the sixth version, but the planar,
   faceted quality of the second skull reference is not there.
4. **The skull camera grew.** 2.77 studs tall (sixth 2.64) and 2.65 long (sixth 2.55), and the
   lens is slimmer (radius 0.47 against 0.50 authored) to leave room for the upper teeth.
5. **Cost rose again on the chocolate camera.** 8,430 triangles: +12% on the sixth, +73% on the
   fifth, +39% on the approved third version. The icing alone is 3,452. I did not look for
   savings. The skull support is the one asset that got cheaper (2,004 against 3,072).
6. **The drizzle is thin and sits on one side.** From the lens side it reads as a few dark
   marks, and its end overhangs the icing edge slightly.
7. **The cream's tip is a small lump under the cherry.** Tidier than the sixth version's lean,
   but from the front the cherry looks balanced on a blob.
8. **The hard-surface parts were not redesigned.** They are the fifth version's. If the
   judgement is that those are what hold the tier back, this version does not address it.
9. **The method's part in this is not separable.** The gains came from looking at each part
   and asking what it is; whether the briefs caused that or only recorded it, I cannot show.

## Readings (mine, not the user's words)

- "Applying the proposed methodology to the skull and chocolate cameras as a seventh version" →
  tiers 7 and 6 and both supports as `-v7` assets beside the earlier ones; the other eight tiers
  untouched.
- "Compare the results against both the previous versions and our approved artistic benchmarks"
  → the same view of the approved third, fifth, sixth and seventh versions of each camera, and
  one sheet at a single scale with the benchmark PC and the approved third-version cameras.
- "Not merely evidence that the new methodology has been followed correctly" → this review
  leads with what changed to look at; the briefs and measurements come after and are labelled as
  prompts.
- "Do not permanently adopt the methodology or modify our established defaults" →
  `jamnova_method.py` stays a draft beside the kit; the kit, the rules, the benchmark notes and
  the lessons are unchanged.

## Not checked

- Not seen in Roblox Studio (not opened, by standing instruction).
- Lit viewport captures only; no renders.
- The benchmark comparison is against the PC and the two approved cameras, not the approved
  desks or chair.
- The sixth version has had no verdict of its own; it stays awaiting verdict and unedited.
- Nothing is committed.
