# Roblox modelling: choosing an approach and building with judgement

Read this before modelling anything. It is the consolidated framework (ART_STYLE C29 to C33):
what the user's Roblox game references showed (`art/references/ROBLOX_GAMES.md`, captures in
`art/references/user/roblox-games/`) and what four versions of one gaming PC taught on the way
to the approved benchmark (`art/references/BENCHMARK.md`).

Two things to hold on to. The approaches are not to be averaged: pick one for the assignment,
say which, and hold it. And section 2 is judgement, not regulation. The user: "Avoid creating
rigid universal rules from decisions that were specific to this PC. The objective is
transferable artistic judgement." Where a number appears it is where one approved asset
landed, offered as a starting point.

## Contents

1. Choose the approach for the asset
2. The judgement, in every approach
3. Faceted low-poly world
4. Classic part-built
5. Dark hard-surface
6. Moulded toy
7. Translating a new object
8. Checks before calling it done
9. The kit, by lesson

## 1. Choose the approach for the asset

Decide from the game and the asset, not from habit. If the user or the existing place has
already set a look, that wins. Otherwise:

| The asset | Approach | Why |
|---|---|---|
| Outdoor world, island, town, cave, biome; rocks, cliffs, trees, boats, stalls; props seen from 30 studs or more; anything instanced by the hundred | **Faceted low-poly world** | Big flat facets survive distance and cost little; warmth comes from hand-made irregularity |
| A station, room or build the player stands in or beside; tycoon and simulator plots; furniture and fittings that should look native to Roblox or be editable in Studio | **Classic part-built** | Blocks, colour blocking and decals are the platform's own language; identity comes from the ensemble |
| Electronics, vehicles, machines, tools, weapons, appliances; stages, lobbies, showrooms, modern or sci-fi interiors; any manufactured hero seen close | **Dark hard-surface**, finished component by component | Planar structure with truly round working parts reads as engineered; the approved benchmark is here |
| Deliberately cute, soft or collectible objects, and only on request | **Moulded toy** | One coherent toy look; wrong as a default |

A scene may mix approaches by role (a hard-surface machine in a faceted world), never inside one
asset. How close the camera gets decides how far to finish: the same crate is 12 triangles
across a map and a seated, banded, bolted object beside the player. State the choice when
presenting, as an assumption unless the user made it.

## 2. The judgement, in every approach

Organised under the eight things the user asked to be kept (C33). Each is a question to ask of
the asset, with what answered it well and what failed.

### 2.1 Geometry follows function and material

- **Structure is angular; function is round.** The user's own principle, for every asset type:
  "the balance between angular structural components and rounded functional components" (C32).
  Sort every part: does it hold or enclose (frame, panel, wall, leg, beam, casing, bracket,
  shelf), or does it do something (turn, roll, flow, hinge, get gripped, pressed or screwed)?
  The first is planes. The second is truly round. The contrast is what makes both read: round
  parts look functional because the body round them is not. A workbench: slab top and square
  legs; round vice screw, knobs and casters. A cart: plank bed and square frame; round wheels,
  axle ends and lamp. A door: flat slab; round knob, hinge pins and bolt heads.
- **Built or grown.** Built and mineral things (wood, stone, metal, plastic casings) are flat
  planes with hard edges. Grown and soft things (foliage, fruit, rope, cloth, cushions,
  characters) are rounded and smooth. Decide per piece which it is.
- **Construction is the stylisation.** A part becomes recognisable through how it is made and
  fixed (boards with gaps, a pump on a bracket with four screws, sticks standing in a socket,
  fins on a base), not through triangle count. A box in the right place is a placeholder.
- **Hand-made and old things get designed irregularity** (a board out of line, a chipped
  corner, a lean, a tint that varies by piece). Manufactured things stay exact.

### 2.2 Selective bevels and controlled edges

- **An edge says how the part was made.** Raw: sawn, cut, cast in place, part-built; also the
  right start when unsure. A narrow flat chamfer: folded or machined. One wider flat chamfer:
  a designed plane on a main mass (round a lid, down a post). Wide and soft: moulded or
  padded. Give each bevel a job; hidden edges get none.
- **One width everywhere is one material.** The same wide chamfer on every edge made V5 a
  single moulded lump. No chamfer anywhere made the test look like paper. The benchmark has
  three widths and about half its feature edges raw.
- **A chamfer is a flat facet with two hard borders,** not a roll. Soft shading across an edge
  is for things that are soft.
- Kit: `kit.edge(bm, "cut" | "machined" | "folded" | "feature" | "moulded", size, where)`.

### 2.3 Cylindrical, curved and angular geometry

- **Round only what is round in life, and then commit.** Enough sides that it reads as a
  circle at its on-screen size, and smooth shading. A circle that shows its polygon is worse
  than either a square or a true round. On the benchmark: 24 on a lit ring a third of a stud
  across, 16 on hubs and a pump, 12 on tubes, 6 on screw heads (a screw head is a hexagon).
  `kit.sides(radius, role)` gives a start; viewing distance moves it.
- **Do not round what is not round.** Rounded plan corners, bulged bodies and rolled frames on
  built things are where the bubbly look lived. Curves in a built outline come from function
  (an arch, a wheel arch, a spout), in two or three flat steps in the part-built approach.
- **Angular does not mean plain.** Planar forms carry design through cuts, steps, leans and one
  repeated motif (the benchmark's 45-degree cut corner appears on windows, plates, frames and
  mounts).

### 2.4 Visual hierarchy, proportions and silhouettes

- **The big forms set the genre.** Inflation in the primary masses cannot be detailed away;
  get them planar and believable first.
- **Design for the gameplay camera:** above and behind a 5-stud character. The identifying
  feature must show from there, usually on top.
- **Exaggerate the one or two features that identify the thing; leave the rest at believable
  weight.** Thickening every rim, foot and handle makes a toy.
- **Silhouette:** filled black, it should say what it is. Change an outline with a cut, a
  step, a lean or a functional part that breaks it, not with rounding. A plain box is a
  legitimate shape when the object is a box.
- **Three tiers:** one to three masses, a handful of secondary forms, accents in small
  clusters. Busy areas sit beside quiet ones.
- **Give it a stance.** Nothing manufactured sits flat on the floor: feet, skids, a plinth set
  back, a shadow gap, a foundation course. A line of air or shadow should show from the usual
  camera.

### 2.5 Meaningful complexity, not unnecessary detail

- **Place complexity; do not spread it and do not strip it.** "Be careful not to overcorrect…
  Retain your ability to produce sophisticated, detailed assets whilst being much more
  selective about where that complexity is applied" (C30). Name the one to three features that
  carry the asset and build those with real sophistication.
- **Plain is not empty.** A large plane gets one structural reason to exist (a seam, a vent
  field, a gap, a line of light) and is otherwise quiet. Empty planes read as unfinished;
  planes covered in plates read as cluttered.
- **Every piece is a part.** If nobody could say what a piece is or how it is fixed on, it is
  decoration: remove it or make it something.
- **Lay it out the way the real thing works.** Ports, vents, fasteners, drawers, pedals,
  gauges: take the arrangement from how the object is put together (what connects to what,
  which end is screwed), then simplify and compose it in zones. Inside and outside agree
  where both can be seen.
- **Seat it and show how it is fixed.** An attachment lying on a surface reads as stuck on.
  One that sits in a pocket with a seam, lands on a mount, or takes a visible fastener reads
  as built. Between a fat frame standing proud (toy) and a bare hole (unfinished): a seated
  plate, a slim trim, a shadow gap.
- **Minimum size:** nothing smaller than about 3 % of the asset's longest dimension; fine
  repeated detail shimmers at distance.
- **Triangle count is neither a goal nor a fault.** V5 and the benchmark spend the same
  (about 15,000) and look nothing alike; the test spent a third and looked unfinished. The
  references sit at 50–250 for filler, 400–1,500 for a prop, 1,500–5,000 for a hero seen from
  afar: use that to ask what an excess is for, not as a cap. "Do not… assume that minimising
  triangle counts is always desirable" (C31).

### 2.6 Material separation, colour variation and shading

Grey is the default and colour is opt-in (C15). When an asset is coloured:

- **Value first, hue second.** Neighbouring parts differ by a step in lightness (about 6–8 %)
  and only slightly in hue. Check it on the first look, every time: four assets in a row
  began as one dark mass (`kit.values`).
- **Three values where something moves:** the moving part, its centre and its housing (blade,
  hub, frame; wheel, hub, arch; drawer, pull, carcass).
- **Gradient strength runs against size.** One value per face is where to start. A large
  plane takes a narrow stretch of a swatch (really a value step, `kit.tone`); small turned
  metal takes the whole gradient and its glint. One fall of light over the whole asset ties
  separate pieces together.
- **Smooth shading follows roundness;** flat facets everywhere else. Weighted normals keep
  flat faces flat.
- **Tonal variation is depth, in small amounts:** a step darker where the thing meets the
  ground or turns into a recess. Never highlights or outlines painted on, never "excessive
  saturation" (C28).
- **Light is a scheme:** decide which light goes where before placing any (the benchmark: cool
  round the perimeter, warm in the core, always thin lines and rings).
- **Few colours:** two or three per asset by area, saturation kept for the accent. Texture
  only what geometry cannot say cheaply (print, a repeating pattern on a large face).

### 2.7 Visual sophistication balanced with Roblox suitability

- It must read from the gameplay camera and at distance before it is refined up close.
- Real depth beats decals on open surfaces (through-holes, pockets, seams), at sizes the
  camera resolves; no two same-facing faces within 0.02 stud (`kit.coplanar`).
- Split objects by the Roblox colour, material, transparency and animation they will get;
  model repeated parts once and place copies; keep meshes well under the engine's limits.
- Build a kit, not a collection: shared boards, brackets, trims, motifs and hues across a
  set. A new area is the same grammar in another hue with one signature prop.
- Beside the nearest reference capture at the same on-screen size, the asset should look as
  if it belongs to a Roblox game: no busier, no softer, and not barer.

### 2.8 Two ways to fail, and how to converge

**Inflated:** every edge wide, every body bulged or tapered, every joint banded, frames
standing proud, everything thick, full gradients on everything. **Stripped:** holes with no
frame, boxes standing in for parts, large empty planes, circles drawn as polygons, flat colour
on everything.

When a critique names one, do not answer with the other: look for the answer component by
component. Corrections should shrink each round (a change of approach, then of finish, then
touches). Once the user says the balance is right, change only what is named, at the strength
given, in a new version beside the old one. And before presenting, walk the secondary places
(mounts, joints, feet, fasteners, the back, neighbours' values): that is where the last round
of feedback always lands.

## 3. Faceted low-poly world

*Reads as:* warm, hand-made, adventurous. *Captures:* `ex1-*.jpg`.

- **Masses:** big faceted solids. Rocks are 40–60 triangles of large flat facets. Cliffs are
  leaning polygonal columns with two or three strata bands and a coloured lip under the cap.
- **Wood:** separate boards with gaps, ends slightly uneven, two browns alternating. Frames
  and hoops stand proud of what they hold.
- **Metal:** a darker cool neutral; thick plain bands; spikes or studs at corners only.
- **Stone and masonry:** walls lean in a few degrees; caps and bases are stepped slabs with
  cut corners; one or two blocks chipped or fallen.
- **Foliage:** the one place for smooth shading: canopies as two to five merged blobs, palms
  as flat blades, trunks with a bend.
- **Edges:** raw on boards, slabs and rock; a small flat chamfer on the main drum or rim of a
  hero only.
- **Colour:** mid values (0.35–0.75), moderate saturation, no black or white.
- **Scale:** large and seen from afar: barrel about 3.3 studs, crate 3.8, cannon 11, tree
  15–22, house 27–37.

## 4. Classic part-built

*Reads as:* native Roblox, graphic, playful through arrangement. *Captures:* `ex2-*.jpg`.

- **Everything is a block** (12 triangles), no bevels. Wedges and cylinders sparingly.
- **Curves are two or three steps,** not arcs.
- **Colour blocking is the design:** two-colour schemes, checkerboards and stripes made from
  parts, one hazard or accent colour. Pure black and white are allowed here.
- **Print is a decal:** screens, posters, flags, labels.
- **Identity and tier come from the ensemble:** how many screens, what stands on the desk, the
  colour scheme, the footprint. A single object stays simple: the top-tier tower in the
  reference is a dark box with one red vent strip.
- **Small parts are fine where the player stands next to them** (keys, buttons, bricks of
  0.05–0.25 stud); not on anything seen from across a map.
- Build these in Studio from parts where possible, or as plain boxes in Blender.

## 5. Dark hard-surface

*Reads as:* sleek, expensive, a backdrop for avatars and light. *Captures:* `ex3-*.jpg`.

- **Large calm planes,** near-black with a slight blue or violet cast (value under 0.2).
- **Ornament is a thin bright line:** an inset strip of gold, white or light following an edge
  or an arch; a carpet edge. One accent hue.
- **Chamfers are planar design moves:** one long flat chamfer on a body, cut vertical corners
  on a post (0.15–0.2 of its width), stepped caps. Flat, not rolled. Parts that are round in
  life (fans, fittings, tubes, buttons) are properly round.
- **Real proportions:** slim rails, lattice trusses with real members, thin panels. Not chunky.
- **Fittings are lathed** with 14–16 sides and one small chamfer (bollards, spotlights).
- **Detail by repetition of a module** (truss bay, seat row, post), not by surface clutter.
- **Manufactured objects** (a PC, a console, a speaker, a machine): a sharp planar body with
  one or two bold cuts is the start, not the finish. Built to exactly that, a PC was judged
  "overcorrected". Finish it with section 2: seated panels and slim trims, a narrow chamfer
  where metal is folded, round parts that are truly round, a value step between neighbours, a
  stance. The benchmark is in this approach: `art/references/BENCHMARK.md`.

## 6. Moulded toy

The KayKit-derived approach of the desk set, the chair, PC V5 and the tiers
(`art/references/MODELS.md`, ART_STYLE section 3b): every edge chamfered wide, smooth shading
throughout, tapered and bulged bodies, collars at joints, everything chunky, full gradient
swatches. It is well made and it is one look; applied to everything it produced what the user
called "slightly too bubbly, rounded and toy-like" (C29). None of the Roblox references uses
it. Use it only when the user asks for that look, or to stay consistent with an asset already
approved in it. Its kit defaults are `kit.chamfer()` with no width, `kit.block`, `kit.collar`,
`kit.stud`, 10 sides, and `kit.audit(..., approach="moulded-toy")`.

## 7. Translating a new object

Work through this before any geometry, in a few lines of notes:

1. **Approach** (section 1) and where the asset sits on screen: usual distance, height in pixels.
2. **Structure and function:** list the parts; mark each as holding or working (2.1). The
   working parts are the round ones.
3. **Materials:** for each part, built or grown, and how it is made (boards, folded sheet,
   machined plate, casting, facets, blobs). That sets its edges (2.2).
4. **Identity:** the one or two features that make it this object. Those get the exaggeration
   and most of the triangles (2.4, 2.5).
5. **Joints and stance:** how each attachment is seated or fastened; what stands the thing off
   the ground.
6. **Large planes:** the one structural move each will get.
7. **Values:** if it is to be coloured, the step between each pair of neighbours (2.6).
8. **Outline:** check the black silhouette; change it with a cut, step, lean or a working
   part, not with rounding.
9. **Kit:** what it shares with its neighbours (a board, a bracket, a trim line, a motif, a hue).

Example, a market stall in the faceted approach: four posts (plain square, raw), a counter of
five boards with gaps (two browns), a sagging canopy of patchwork panels (three close blues),
rope rings at the post tops (the only smooth forms), two crates from the kit. About 800
triangles, three hues.

Example, the approved gaming tower in the dark hard-surface approach (`gaming_pc_hs_v3.py`):
one sharp box with a 45-degree corner for the screen and a narrow chamfer down each corner; a
darker roof over a shadow gap; windows with a slim steel trim and cut corners; a side panel
seated in a pocket with a louvre field sunk into it; fans with round lit rings and swept
blades in square frames; a round pump on a bracket, tubes, memory in a socket; handles on
bolted tabs; a body lifted on skids. About 15,700 triangles, most of them in the fans.

## 8. Checks before calling it done

With the gate in `art/QA.md`:

- Does it sit in **one** approach, and the same one as its neighbours?
- Beside the nearest reference capture and, for a built or manufactured asset, beside the
  benchmark, at the same on-screen size: as calm, and as finished?
- Which failure is it nearer, inflated or stripped? Name it and say why it is neither.
- Is every round part a working part, and every working part truly round?
- Does every bevel have a reason, and do edge widths differ where the parts are made
  differently?
- Is every attachment seated or fastened, and does the thing have a stance?
- Squint at the distance view: three or four planes of clear value, or mush?
- Readings (`bin/jamnova measure`, `kit.audit(objects, approach=...)`, `kit.values`): raw
  corners, pieces, triangles for the size, values. A figure outside the approach's range is a
  question to answer in the review, not a number to chase.

## 9. The kit, by lesson

`pipeline/blender/jamnova_kit.py` is a toolbox for every approach. Its legacy defaults (10
sides, `chamfer()` with no width, `block`, `collar`, `stud`) belong to the moulded toy.

| The lesson | In the kit |
|---|---|
| Structure angular | `prism`, `ring`, `loft`, `trim`, `cutrect`, `cut_ngon`, `slanted`, `spoke` |
| Function round | `lathe`, `pipe` + `fillet`, `rotor`, with `sides=kit.sides(radius, role)` |
| Edges by how the part is made | `edge(bm, made, size, where)`; `chamfer(bm, width=, where=)` for a chosen width |
| Seated, fastened, with a seam | `seat` (pocket and plate), `sunk` (slots in one piece), `plate`, `shadow_gap`, `bar_handle` |
| Value steps, one fall of light (opt-in colour) | `tone`, `flat`, `cell_uv`; `values(objects)` to read them back |
| Figures as readings | `audit(objects, approach=)`, `coplanar(objects)`, `bin/jamnova measure` |
| All openings in one cut | `cut(shell, to_bm(pieces))`; cutters must not touch each other or an inner corner |
