# The reference-pack study (C93, 2026-12-10)

**Research, kept for retrieval.** Nothing here is an instruction. What proved useful is
condensed into `KNOWLEDGE.md` and `TOOLKIT.md`; this page keeps the evidence and the reasoning,
including what turned out not to matter. The brief in full:
`archive/record/requests/2026-12-10-c93-reference-pack-study.md`. The framework as it stood
before the study is the git tag `framework-pre-study-c93`, for later tests of whether the
learning transferred.

Marks: **Measured** is read from the numbers below; **Seen** from a picture; **Judgement** is
my interpretation. Measurements are evidence to look at, never targets.

## How it was studied

Four packs the user supplied (licences and provenance: `REFERENCES.md`, "Licences"):
ithappy's *Sweet Land* and *Inferno World* (free), Asgart's *Wooden Furniture Pack*, and
Quaternius's *Ultimate Furniture* (CC0). Forty-seven pack assets (of about 350 distinct meshes in
the four packs) and seven of ours were opened in
Blender with `pipeline/blender/ref_study.py`, which draws one sheet per asset (as painted, lit,
its form with its own normals, plain smooth and flat, its wire, its texture with the UVs over
it, its back, its colours by area) and measures:

- triangles; size in studs;
- edges by length, after joining split vertices: *flowing* (under 10°), *soft turn* (10–45°,
  the steps of a rounded bevel), *corner* (45–100°), *sharp* (over 100°);
- texels per stud on the painted faces (median, as the faces are laid in the texture);
- colours by area, clustered; mean saturation and value; value at the 10th and 90th percentile.

Pack sheets are in `references/restricted/pack-study-c93/` (git-ignored); ours in
`references/renders/hero-study-c93/ours/`. A few textures were also cropped at full size.

| | Tris | Texels/stud | Corner+sharp | Soft turn | Sat. | Value p10–p90 | Largest colours |
|---|---|---|---|---|---|---|---|
| **Lava desk** (tier 10) | 7,254 | 31 | 0.36 | 0.08 | 0.32 | 0.40–1.00 | warm greys, violet #4b4161, lava #fab750 8% |
| **Inferno throne** | 5,083 | 83 | 0.26 | 0.11 | 0.41 | 0.54–1.00 | basalt #9e7363 23%, lava #fcb950 17% |
| **Luxury desk** (tier 8) | 7,814 | 54 | 0.24 | 0.17 | 0.38 | 0.48–0.91 | walnut #67493a 38%, #a07a5d, gilt #d1b381 11%, green |
| **Cyber desk** (tier 9) | 7,922 | 41 | 0.32 | 0.14 | 0.44 | 0.46–0.99 | blue-grey #598799 31%, #3c5d6e, cyan #9eeaf8 16% |
| Starter desk (tier 1) | 1,904 | 108 | 0.26 | 0.19 | 0.21 | 0.65–1.00 | pine #d3b991 40%, cream |
| Gaming chair v4 (weak) | 47,808 | 195 | 0.04 | 0.20 | 0.15 | 0.30–0.61 | greys #5c5d65 43%, #4b4a58 |
| Sweet Land throne | 1,900 | swatch | 0.33 | 0.36 | 0.52 | 0.58–1.00 | biscuit #f9cba1, magenta #ed4ede 22%, caramel |
| Sweet Land gift box | 1,078 | swatch | 0.23 | 0.39 | 0.90 | 0.87–1.00 | yellow #ffd600 54%, blue #2ba3df 34% |
| Sweet Land marshmallow | 610 | swatch | 0.08 | 0.62 | 0.36 | 0.97–1.00 | white, pink |
| Inferno brazier | 1,128 | swatch | 0.19 | 0.68 | 0.21 | 0.46–0.98 | grey stone 62%, gold #f7ac1f 16% |
| Inferno crag (background) | 2,390 | swatch | 0.03 | 0.44 | 0.07 | 0.49–0.54 | grey stone 100% |
| Asgart chair | 306 | 288 | 0.75 | 0.03 | 0.70 | 0.30–0.79 | woods #99723b, #4d2a0e, #684a21 |
| Asgart closet | 700 | 106 | 0.67 | 0.05 | 0.70 | 0.25–0.81 | woods #9d7539, #8d5d18, #301605 |
| Quaternius sofa | 2,392 | flat | 0.16 | 0.34 | 0.50 | one value | violet #30254b 99% |
| Quaternius chair | 736 | flat | 0.67 | 0.24 | 0.35 | one value | wood #7a6349 82% |
| *Hero A, honey chest (after)* | 2,178 | 96 | 0.13 | 0.32 | 0.56 | 0.45–0.77 | teaks #996143 21%, #74503c 20%, case #762b0e 16%, lit fronts #d1a871 14% |
| *Hero B, tub chair (after)* | 7,529 | 91 | 0.09 | 0.09 | 0.61 | 0.44–0.90 | mustard #cea751 27%, #9b793c 19%, #ae700e 14%, piping #675044 8% |
| *Hero C, scallop throne (after)* | 10,040 | 75 | 0.13 | 0.26 | 0.43 | 0.54–0.94 | coral #e3a9a2 28%, #d68c9e 19%, turquoise #45959c 9%, #016080 6% |

## Why our exceptional assets succeed, each in its own way

**The lava desk.** *Seen:* one idea carried by every component: a desk grown out of a volcano.
The legs are clusters of basalt columns, the top is a cooled crust, the back is a crown of
violet crystal, the monitors are obsidian slabs whose screens glow the lava's orange, the base
is rubble. Nothing is a desk with lava stuck on. The lava runs where the construction would
crack: between the masses, down the legs, pooling at the foot. The silhouette, a broad dark
mass under a jagged crown, reads at thumbnail size from the front and the back. *Measured:* the
body is warm violet-grey at saturation about 0.3; the lava is 8% of the surface and is both the
lightest and the most saturated colour on it, so the eye has exactly one place to go. The
crystals' violet is the lava's complement. The texture is the thinnest of all (31 texels a
stud): its richness is geometry and broad painted light, not fine paint.

**The Inferno throne.** *Seen:* the same world as the desk, a different idea: a tall back of
basalt columns rising like organ pipes to the centre, each capped with a violet spike, lava in
the joints between them. Against all that stone sits one soft thing, a deep red velvet cushion
and back panel with a gold flame. The hard and the soft explain each other: the stone says
power, the cushion says seat. *Measured:* lava is 17% here, twice the desk's share, and it
works because it is drawn as lines in joints, not spread as a field.

**The luxury ("rich guy") desk.** *Seen:* a believable executive pedestal desk: kneehole, two
drawer pedestals, moulded top. Its value is in materials and story, not in shape: dark walnut
framing burr-walnut panels, gilt lines, a green leather writing inset, and props that say
money (banker's lamp, globe, decanter, a trading graph on a curved screen). The forms are
plain rectangles; restraint in shape lets the materials talk. *Measured:* a brown family at
saturation 0.38 with gilt as the light accent (11%) and green as the complement to the brown.
(No asset is named "crypto"; the trading screens make this the desk the user meant.)

**The cyber ("futuristic") desk.** *Seen:* the structure is the idea: floating plates held on
pylons round a central hub, hexagonal feet ringed with light, holograms at several heights. A
hexagon is repeated (feet, hub, rings), so the shapes belong together. *Measured:* nearly one
hue, blue-teal greys from dark to mid, with the cyan light the lightest value (16%). Hierarchy
inside a single hue family, made by value and saturation alone.

**What they share, without a formula** (*Judgement*): each has one governing idea that every
component expresses; a silhouette that names it; a value structure in which the lightest and
most saturated colour is kept for the focal feature and follows the construction (joints,
cracks, edges, screens); a deliberate hue relationship (complement, or one family); substance
(nothing flimsy); and a finished back. **Where they differ** is as important: dark warm violet
with a hot accent, one cool hue family, or natural browns with green and gold; jagged and
grown, engineered and floating, or classical and rectilinear; richness from geometry and glow,
from structure and screens, or from material and props. The common ground is how decisions are
made, not which decisions.

**The weak comparison, gaming chair v4.** *Measured:* 47,808 triangles, saturation 0.15, value
between 0.30 and 0.61, corners 4%. *Seen:* no governing idea beyond "a gaming chair", no focal
colour, every edge soft, the triangles spent on a smoothness nobody sees. In the numbers it sits
with the Inferno pack's background rocks: a narrow, dark value range and no accent.

## The packs

**Sweet Land (ithappy).** A pastel world (value 0.9–1.0) with saturated accents: the gift box is
the most saturated object studied (0.90; yellow against blue). Every form is a simple primitive
with exaggerated thickness and a rounded, multi-step bevel (soft turns are 36–97% of edge
length); there is no painted detail at all. Every face samples a short line of one 1024 palette
texture laid out as gradient columns, so each part carries its own fall of light, and the
light is a **change of hue, not only of value**: the yellow ribbon goes to orange in shadow,
the blue box from light cyan-blue to deep blue. The throne (1,900 triangles) is the hero of the
set and is built differently from the background: magenta cushions as rounded, slightly domed
boxes, a dark modelled groove outlining the back cushion, scroll arms, a crown with gems; its
value range (0.58–1.00) is far wider than the candies' (most within 0.05). A marshmallow of 610
triangles, decimated and triangulated, reads soft purely through smooth shading.

**Inferno World (ithappy).** Props are 85–100% neutral grey stone (saturation 0.02–0.2). The
inferno is in the environment (emissive lava, fog, warm light), not in the props. Background
pieces (crag, rocks, pedestal, gear) have a value range under 0.17 and no accent; the pieces
meant to be noticed (brazier, column, lid, vase, well) add a 7–27% gold or orange accent that
stretches the range to about 0.5. The chest-like box (1,460) is the lava desk's logic at prop
scale: dark chunky frame, mid blue-grey inset panels, glowing slots, corner horns. Soft turns
dominate the edges here too (0.34–0.70): even the stone is bevelled round.

**Asgart, Wooden Furniture.** 180–700 triangles a piece, a 2048 texture set per group (colour,
normal, roughness, metal). Chunky members, slightly tapered, bent or uneven, as if made by hand.
Edges are mostly hard (corners 51–75%), all faces smooth-shaded with custom normals and a baked
normal map. The wood is **drawn, not generated**: each plank its own tone (some orange, some
dark brown), a painted light bevel along its top edge and a dark line at its bottom, carved
grain strokes (a dark groove with a lighter lip) that start and stop, knots as spirals, and
darker ends. It is painted at 106–288 texels a stud, three to nine times our desks. *Measured:*
the woods sit at saturation 0.67–0.70 and value about 0.5: brown here is a saturated dark
orange, and its calm comes from value, not from grey.

**Quaternius, Ultimate Furniture.** Untextured, one flat colour per material, flat-shaded in the
file. The sofa (2,392 triangles, one deep violet) has rolled arms, separate bulging cushions
with gaps between them, and a modest quad grid; shaded smooth it is convincing upholstery. The
chair (736) has more triangles than Asgart's (306) and less presence: triangles are not quality.

## Findings, by question

### Colour by context
- **Restrained natural colour is a saturated dark, not a grey.** Asgart's woods (0.7), our
  walnut (0.44) and Quaternius's wood (0.40) all keep their hue; the weak chair (0.15) went grey.
  Darkening keeps a material calm; desaturating makes it dull. (Refines C92's "colour follows
  the object": an old beige computer is low in saturation because its plastic is, not because
  restraint means grey.)
- **The focal colour is usually also the lightest value**, and its area runs from 7% to 27%
  across the benchmark and the packs. There is no right share: lines in joints carry more area
  than a field would.
- **A large neutral or single-hue field is what lets an accent sing** (Inferno's grey stone,
  the cyber desk's blues). A hero needs the field as much as the accent.
- **Pastel works as a world, saturation as its rewards** (Sweet Land): high value everywhere,
  hue doing the separating, full saturation kept for the objects that matter.
- **Light is a hue shift.** In shadow a colour moves away from yellow (yellow to orange, cyan to
  blue, red to crimson), and in light towards it. Our painter already shadows hollows towards
  violet (`occlude`), but its key light is value only, which turns a darkened yellow olive and a
  darkened orange muddy. *Judgement:* this matters most for extreme colour and for wood.

### Stylised, not simplified
- Stylisation is **exaggeration chosen per component**: thickness (Asgart's members, Sweet
  Land's slabs), proportion (the throne's tall back), and silhouette. Simplification is the
  absence of decisions; stylisation is decisions pushed further than life.
- **A consistent edge language is the cheapest unifier.** Sweet Land rounds everything with the
  same few bevel steps; Asgart keeps edges hard and paints the bevel; our desks chamfer and paint
  a caught line. Each is coherent; mixing them carelessly is what looks amateur.
- Slight irregularity (Asgart's bent planks) is a style for a hand-made, rustic or fantasy
  world. In a modern room it reads as cheap or broken: a choice by theme, not a quality.

### Restraint and complexity
- The ordinary objects that look exceptional (Asgart's chair, the luxury desk) omit hardware,
  thin parts and small mouldings, and spend everything on proportion and material. Damage and
  gimmicks are absent from all four packs' furniture.
- The complex ones stay readable because one idea organises the complexity (the lava desk's
  volcano, the throne's organ pipes, Sweet Land's crown) and the detail repeats one vocabulary.

### Soft and organic forms
- **Soft is a silhouette and a shading, not a density.** The Quaternius sofa (2,392) and Sweet
  Land's cushions (a few hundred each) read softer than our 47,808-triangle chair. What carries
  it: rounded corners in the outline, smooth normals over a modest quad grid, cushions as
  separate masses with dark gaps between them, and domed faces.
- Sweet Land separates soft parts with a **dark modelled groove**: a line of shadow that reads as
  a seam and gives the eye an edge where the form has none.
- Hard against soft explains both (the throne's stone and velvet; wooden legs under a cushion).

### One universe, many objects; background to hero
- A pack holds together through one construction language, one palette system, one density and
  painting method, and one degree of exaggeration. Hue, silhouette and proportion are free.
- Pack and benchmark alike tell a background prop from a featured one by **value range and a
  focal accent**, then by silhouette: background props sit in a narrow band (under about 0.2),
  featured ones stretch it with a small bright accent, heroes add a silhouette of their own.
  *Judgement:* as a question to ask, not a number to meet ("where is the lightest, most
  saturated thing on it, and does it deserve to be?").

### Texture density and material
- **Choose what to paint by the density the player will see.** At our desks' 31–54 texels a
  stud, only broad things read: light, occlusion, glow, colour zones, a caught edge two or three
  texels wide. At 100–300 texels a stud, material can be drawn: grain strokes, knots, stitches,
  weave. The lava desk is rich at 31 because its richness is form and light; a wooden chest's
  identity is its wood, so it needs the density.
- This is why `jp.brushed` and `jp.leather` turn to blotches below about 60 texels a stud and
  why the desks needed a calmer wood (TOOLKIT, "Not yet tested"): their features are sized in
  studs, not in texels. *Judgement:* a material should know the density it is painted at.
- **Drawn marks, not noise.** Asgart's wood is a few deliberate strokes with tapered ends; our
  `jp.wood` is noise-driven streaks. "Never noisy" (GUIDE) does not mean "never textured":
  stylised material is few, legible, drawn marks.

## What was built from it

Two new modules beside the kit and the painter, neither imported by any approved or judged asset:

- **`jamnova_soft.py`:** soft forms from low cages.
  - `pillow`: a cushion, boxed or not, with rounding, crown, belly and a held seam.
  - `sweep`: a section carried along a path. Its `shape` hook makes channels and flutes, and
    piping is a sweep of a small circle along a seam.
  - `shell`: a thick sheet from a parametric surface.
  - Plan outlines, `spline`, `circle`, and `frames` (a path's orientation).
  - The `soft` test makes 38 checks.
  - It was first written over the existing `jamnova_forms.py`, a name clash. That module
    feeds the form studies and the fifth to eighth cameras. It was restored from git before
    anything of theirs was built, and the new code was given its own name.
- **`jamnova_material.py`:** painting that knows its density and its light. The `material`
  test makes 42 checks.
  - `density`, `legible`, `drawable`: what can be drawn at a part's texels a stud.
  - `ramp`: a key light that shifts hue as well as value. Its targets are set per colour
    family.
  - `carved`: drawn grain, tapered strokes along any field, with `breaks` (how often a line
    stops) and `lip` (high for rustic, near 0 for a smooth finish).
  - `cathedral`: the flat-sawn arch figure, from ring geometry.
  - `fabric`, `crease`.
  - `convexity`: how sharply the form turns, read from the texture's own neighbours.
  - `sheen`: cloth's light along its turns.

## The three heroes

Pictures and the critical review are in `references/renders/hero-study-c93/` (`review.md`).
What each showed about the questions above:

- **A, wood (the honey chest).**
  - Drawn strokes with a figure read as wood at 111 texels a stud.
  - The first painting was lemony, with carved, rustic grooves. It came right by deepening
    the colour, closing the strokes' lips and letting lines break.
  - A darker case framing lighter fronts was worth more than any added part.
- **B, soft (the mustard tub chair).**
  - 7,529 triangles read softer than the gaming chair v4's 47,808.
  - The construction that worked is the upholsterer's: panels meeting at welts, channels as
    valleys, a boxed cushion that bellies, and flat piped panels where a domed end pinched
    into a ridge.
  - Velvet worked as deep colour on its faces and light along its turns.
  - Noise "crush" read as stains: drawn marks, not noise, again.
- **C, colour (the pearl scallop throne).**
  - Its first form, a fan behind a pouffe, failed. Only the two-valve shell read.
  - The hue-shifted light kept coral rich in shade, but turned turquoise mint under a warm
    target: cool colours need their own.
  - A generic turned foot was the weakest part until it took the shell's ribs.

## The survey of the remaining assets (C95)

The first pass studied 47 of the packs' assets. C95 asked for the rest to be looked at, by
contact sheet rather than by full analysis. Every remaining asset was drawn once, painted and
lit beside its wire, with its triangle count: 208 from Sweet Land (all its sweets, platforms,
scenery, interaction pieces, characters and weapons), 59 from Inferno World, 15 from
Quaternius, 2 from Asgart. That makes 331 assets seen in all. Each ithappy demonstration scene
was also drawn whole and close up. Nine assets that showed something new were then measured
with `ref_study.py`. Sheets, close-ups and measurements are in
`references/restricted/pack-survey-c95/` (git-ignored). The sheets were drawn by a scratch
script that reuses `ref_study.py`'s loading and pictures, and nothing was added to the toolkit.

**What was new.**

1. **Roundness costs a chamfer, not a grid** (*Measured*, *Seen*). Sweet Land's platforms
   (180 triangles), fence pillars (66), a bridge slab (28) and Inferno's stones (62 to 160)
   read as soft, chunky, rounded forms. Each is a box or an extruded outline with one chamfer
   ring, shaded smooth with weighted (custom) normals, so the flat faces stay flat and the
   chamfer carries the whole curve. Inferno's rocks (280 to 1,500) are the same move stacked:
   upright extruded prisms with one rounded top edge, the lava desk's basalt columns as
   scenery. The bridge slab is chamfered on one edge only, the edge a player walks off. Our
   kit has had `bake_weighted_normals` since the desks, so the method is not new to us. The
   scale is: a whole world of rounded props at a median of about 500 triangles, against our
   approved heroes' thousands. *Judgement:* this is the first evidence for the coming
   investigation of triangle efficiency, not a budget (C92).
2. **Topology on a flat face does not matter** (*Seen*). The tops of stones and platforms are
   fans and slivers (Stone_002, Platform_01, the quarter-round platforms). Shaded smooth with
   custom normals, they show nothing. Edge loops sit only where the surface or silhouette
   turns. Also for the next investigation.
3. **A world made of its own objects** (*Seen*). Sweet Land builds every category from
   recognisable confections. The hot-air balloon is a truffle on a waffle cone. The boats have
   donut and cookie hulls, wafer and candy-cane masts and a marshmallow cargo. Mountains are
   soft-serve swirls and iced cupcakes, towers are capped with soft-serve, trees are dipped
   chocolate cones. The characters wear the props: a snail with a cupcake shell, a knight in a
   cream cap. This is the lava desk's "a desk grown out of a volcano" at the scale of a whole
   collection. The joke is the theme carried into an unexpected category, never a decoration
   added to it.
4. **The walkable surface is the lightest** (*Seen*, in both demonstration scenes). Sweet
   Land's platforms put a pale caramel or lilac top on deep, saturated sides whose gradient
   darkens toward the ground, so the path reads instantly from above. Inferno's scenery is
   near-black stone (value about 0.45). Its colour is all in the lava floor (two flat values
   of red-brown, drawn as cel shapes, not noise) and in small focal pieces: gold, gems, the
   brazier's fire. The environment is composed the way a featured prop is: a calm field, the
   lightest thing where the player should look or walk.
5. **Each world is painted from one or two 1,024 palette textures** (*Measured*). 242 of Sweet
   Land's 243 meshes sample its two gradient palettes. The exception is a portal's plasma. 69
   of Inferno's 76 sample only its palette. The rest add a small texture of their own: two
   special pieces and the coins. The coin is a flat 36-triangle disc whose skull emblem and
   raised rim exist only in a 256-pixel normal map. A pickup seen small and often gets a
   picture in its normals rather than geometry.
6. **One mesh, many colourways** (*Seen*). Peppermints, gumdrops, jellies, macarons, gummy
   bears and most of the platforms are one mesh each, recoloured by moving their UVs on the palette. In
   the demonstration scene the variety comes from colour and arrangement, not from more
   models.

**Seen and confirming, not new:**
- The cream swirl and the swirled mountains are a twisted star section, a sweep `jamnova_soft`
  already makes.
- The cupcake wrappers' pleats and the jelly moulds' lobes are what the scallop's ribs became.
- The characters' faces are pictures in the texture on simple bodies, as GUIDE asks of
  displays.
- The Quaternius bedroom set (beds, wardrobes, doors, bookcases, sofas, 524 to 10,948
  triangles) is realistic in proportion, flat-coloured and dense where it is detailed: the
  modelled books alone add 8,000 triangles. Its leather armchair's coarse, blotchy texture is
  the stain effect our first velvet had. It is a weaker reference than the other three, and
  it confirms that triangles are not quality.
- Asgart's two remaining pieces (a table of 288 triangles, a shelf of 144) use the same drawn
  wood as the rest.

## Where this refines earlier guidance

- **"Never noisy" (GUIDE)** does not mean never textured. Stylised material is a few legible,
  drawn marks.
- **Colour by context (C55, C92):** restraint is a saturated dark, not a grey. Shade is a
  change of hue as well as of value.
- **The painter's `light`** is value only. Where colour carries the asset (yellows, oranges,
  wood, anything extreme), `M.ramp` replaces it. `light` stays right for the approved work it
  made.
- **Materials at different scales** (TOOLKIT, C92) are now handled by the density the
  material is told about, not by hand per collection.
- **Soft furniture** (TOOLKIT, C92): the first construction is in place, on one unjudged chair.

## Unexpected discoveries

1. The background/featured distinction is measurable, and our weakest chair measures as
   background.
2. Our most admired asset has the thinnest texture. Density follows what the material needs,
   not how important the asset is.
3. The Inferno pack's inferno is not in its props. A theme can live in light and environment;
   for equipment placed in a shared room it cannot, so our heroes must carry their own.
4. Sweet Land's "no painted detail" style still paints light, through the hue of a gradient.
5. Our painter already shades hollows towards violet, the move Sweet Land makes everywhere:
   the missing half is a key light that shifts hue.
6. Velvet needs no view-dependent shading. A texture that lights the form where it turns
   reads as pile, from every side.
7. The grain painter is a growth-line painter. Given the distance from a hinge instead of
   along a board, the same drawn strokes made the scallop's growth lines.
8. The hue shift is not one setting. A warm light that rescued mustard from olive turned
   turquoise mint, so a colour family's shade and light are chosen for that family.

## Interesting, of little practical use now

- Asgart's PBR normal maps: Roblox import of normal maps is unproven for us (TOOLKIT, "Not yet
  tested"), and the painted bevel does most of the work at our viewing distance.
- The palette-atlas method itself: our tone-mapped swatch atlas already does what it does.
- Quaternius's untextured flat colour: right for its style, not for painted heroes.
- Triangle counts across the packs (180–3,900, one statue 10,700): our heroes carry more parts
  and are seen closer. They say only that soft and stylised need not be dense.
