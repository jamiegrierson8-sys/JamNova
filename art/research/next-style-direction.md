# The next artistic direction: under investigation (C80, C81)

**Status (2026-12-10): history and open experiments.** The experiments of C82 to C84 were judged
by the user, and what they settled (the play camera, stylised architecture, cheapness through
construction and humour, restraint in rooms, the outline correction) is now in `KNOWLEDGE.md`.
Room work paused at C85. What below is not in KNOWLEDGE is not a standard. The user's words:
`archive/record/requests/2026-12-09-c80-…` and `…-c81-artistic-direction-research.md`.

Pictures: the user's ten screenshots, `references/restricted/style-research-c81/` (kept out of
git); our house as it stands in the private test place, `references/renders/style-research-c81/`.

## What the user has asked (summary; their words decide)

- A distinctive, vibrant, exaggerated, cartoonish, recognisably Roblox identity. Pet Simulator
  99 is the main inspiration for environments. Learn its principles; copy nothing from it.
- A refinement, not a replacement. Most individual assets already fit, and the lava desk is
  "practically perfect". Modelling, painting style, materials and the technical pipeline stay.
- Colour: confident and chosen, not pastel by default. Muted where it is the object's identity
  (a yellowed computer, wood, metal). No saturation rules, and low tiers are not muted by default.
- Starting equipment is comically inadequate as equipment and excellent as an asset. Top
  tiers are extravagant. The gap between them is dramatic and readable without a price tag.
- Fewer loop cuts and segments where smoothness buys nothing. Faceting is allowed where it
  helps. No polygon limits, and the ability to model complex forms is kept.
- Detail goes where the player looks.
- Environments are the largest weakness. An empty room should already be interesting.

## Findings (first pass, 2026-12-09)

Where a point says **Seen**, it is read from a picture. **Judgement** is my interpretation.

### 1. What distinguishes the references from our rooms

- **Seen. Colour lives on structure, not on fill.** In the castle gate the walls are white and
  the roofs, trims and crenellations are red. The big blue pillars are stacks of chamfered blocks.
  Our rooms do the reverse: colour is a flat accent wall and a pastel wash, and the trim is thin
  white.
- **Seen. Pastel is there, but behind.** Pet Simulator 99 uses pale lilac, sky blue and cream
  for distant cliffs, sky and wall faces. The saturated colours (grass, gold, red roofs, the
  machines) are in the foreground and on the interactive objects. Our rooms put pastel on the
  very planes the player stands among. **Judgement:** the fault is where the pastel sits, not
  pastel itself. Banning it would cost us the depth it gives.
- **Seen. Thick, chunky, stacked.** Their walls, door frames, pillars and crenellations are
  heavy blocks, often stepped or tapered, with bevels that catch light. Our walls and trims are
  thin and true to life. **Judgement:** the "dollhouse" reading comes as much from thinness and
  real-house proportions in miniature as from colour.
- **Seen. Focal objects are huge.** The egg machine, chest and blender stand two to four avatars
  tall, with a glow ring on the floor and a sign. Our tier-10 desk is about 15 studs wide in a
  40 by 34 stud room, so a single object holds the eye.
- **Seen. Floors are graphic.** Flat saturated ground with a faint pattern, paths with borders
  and dashed lines. Our floors are realistic planks, and the floor fills about half of every
  interior capture. It is the largest single colour decision in a room.
- **Seen. Every reference is outdoors.** None of the Pet Simulator pictures shows a ceiling.
  **Judgement:** in a room, the ceiling and the camera matter more than anything else. A
  14-stud ceiling over a 40-stud floor reads as a squat box from any camera.
- **Seen, in the place.** Lighting has white ambient (1,1,1), a pink colour shift and colour
  correction saturation +0.4. Indoors that leaves no light fall-off and no form shadow, and the
  matte walls read as flat paper. **Judgement:** Pet Simulator's surfaces carry their own light
  (lighter tops, darker bases on the pillars and walls). We already paint light into hero
  assets, and architecture needs the same treatment.
- **Seen.** The shooter screenshots are less saturated and are not our palette. What they show
  is construction: heavy timber, overhangs, stepped volumes and colour-blocked panels on simple
  ramps. The restaurant shows dense, functional furniture clusters and dark window mullions
  giving a bright room its structure.

### 2. What already works (keep it)

- **Painted hero assets.** The painting, materials and light are excellent. Painted cameras,
  PCs and desks are approved in Roblox.
- **Top-tier ambition.** The lava desk, desk tiers 7 to 9, PCs 6 to 10, the steampunk and
  radioactive cameras, and the inferno throne chair.
- **The camera ladder's colour.** The disposable camera is yellow, purple and red, and it is
  cheap and cheerful. That is a low tier in confident colour. The oversized lenses are the right
  kind of exaggeration.
- **Seated, chunky hardware** with bevels that catch light (the reactor and industrial PCs).

**Why the lava desk works (Judgement, from the collection sheet).** It leaves the furniture
silhouette altogether, so it reads as a volcano at thumbnail size. One idea carries the
construction (basalt), the material (rock), the light (lava) and the colour. It holds the
darkest darks and brightest brights of the whole ladder: near-black mass and hot orange, with a
violet hint. Its faceting is the material: chunky basalt columns, 4,197 triangles for the main
mesh. The painting does the rest. And it commits completely to an absurd idea. The inferno
throne does the same in 5,083 triangles.

### 3. Most consequential weaknesses, in order

1. **Room architecture.** The house is a realistic suburban ranch on a flat lawn. Its rooms are
   rectangular boxes with flat ceilings, standard windows and thin trim. They contribute nothing
   when empty.
2. **Colour on large planes.** Mint, lilac and cream walls, pale ceilings and realistic floors,
   with no saturated structure and no dark value anchoring the room.
3. **Scale and composition.** The rooms are large and the furniture is small: most of the floor
   is empty, there is no stage, alcove or platform to frame the focal piece, and furniture lines
   the walls.
4. **Low tiers are modest, not funny.** Desk tier 1 is a tidy pine desk. PC tier 1 is a clean
   new beige box. The chair tier 1 is a pine ladder-back with a heart rail and a gingham
   cushion, which is the princess-house note in a single object. Tiers 1 to 4 of desks read
   "desk" at thumbnail size, while tier 10 reads "volcano".
5. **Furnishing coherence.** The tier-10 cosmic kitchen has a pine dining set and pastel
   kitchenware.

**How much each factor contributes to the environment weakness (Judgement, rough):**

| Factor | Share |
|---|---|
| Architecture and proportion | about a third |
| Colour of the large planes | about a quarter |
| Lighting (no painted light on architecture) | about a sixth |
| Scale and composition | about a sixth |
| Textures (thin and realistic) | the rest |

Geometry *count* is not the problem in rooms: they have too little shape, not too much.

### 4. Where geometry is spent and wasted

- **Seen. Chair v4: 47,808 triangles.** The back is a loft of 54 rows, then subdivided. Welt
  and piping cords are modelled as 8- to 12-sided tubes about 0.02 stud thick. The casters are
  18-sided. At gameplay distance the welts and casters are invisible. The result is a realistic,
  black-on-black product, and C76 judged it short of a hero.
- **Seen. The inferno throne: 5,083 triangles.**
- **Seen.** Tomato and pear are about 5,600 triangles each as hand props. Small lathed knobs
  and collars use 16 to 24 sides.
- **Seen, Pet Simulator 99.** The coins are octagons. Rocks, tiki posts and pillars are visibly
  faceted, and the forms are smooth only where they are big and soft.
- **Judgement:**
  - Remove: modelled stitching, welts, piping and cords (paint them), loft rows beyond what
    the silhouette needs, and high side counts on small turned parts.
  - Fewer segments with *smooth* shading gives soft upholstery without loops. Fewer segments
    with *hard* shading gives deliberate facets on rock, wood, coins and props.
  - Faceting as a style everywhere failed once already: the reflex shells, C60.
  - **Geometry should move from props to architecture:** thick walls, beams, stepped plinths,
    overhangs and chunky frames.

### 5. Colour, exaggeration and progression (Judgement)

- **Colour.** Give each room a palette:
  - a dominant colour on its structure (beams, trims, plinths, frames);
  - a lighter, cooler fill on walls and ceiling, where pastel belongs;
  - one hot accent kept for the focal object;
  - a dark anchor in the floor or the frames.

  The low-tier room can be vibrant through *cheap* materials in strong colour: painted
  plywood, plastic crates, tarpaulin, a coloured duct-tape repair. Tier is told by materials
  and construction, not by saturation.
- **Humour.** The joke has to read in silhouette at thumbnail size: a stacked-book prop under a
  leg, a door on two crates, a monitor on a shoebox. Painted details such as tape and stains
  are the second read. I would concentrate the comedy in tier 1, with a little in tier 2. The
  first tier is what players live with longest and their first impression of the game, so it
  must be charming junk, not dismal junk. Tiers 3 to 5 can be "cheap but honest".
- **Approved assets stay untouched.** The joke can live in new companion assets: a camera stand
  made of books, a chair, a desk set as one makeshift story. A new tier-1 desk or PC is built
  beside the old version.

## Experiments run

- **C82, three architectural corner scenes** (Clubhouse, Pop Block Studio, Loft Garage), in the
  private test place under `Workspace.ArchStudyC82`. The review and captures are in
  `references/renders/arch-study-c82/` (`comparison-play-camera.jpg` first). Awaiting the user's
  judgement.
- **C83, the starter recording room as a converted garage**, in the test place under
  `Workspace.GarageRoomC83`. The review is in `references/renders/garage-room-c83/`. It is built with
  restrained painting: no outlines, few caught edges and seams. Awaiting the user's judgement.
- **C84, the garage stripped back** (v2 pieces beside v1): a few meaningful things and a short
  palette. The review is in `references/renders/garage-room-c84/`. Awaiting the user's judgement.

## What I need from the user

See the report in the session of 2026-12-09. The questions are repeated here so the next
session has them:

1. **The play camera in a room.** Do players see rooms in third person from behind the avatar,
   from above, or with the roof and ceiling hidden? This decides the ceiling height and the
   whole architecture. And are 32 to 40 studs a gameplay need, or a figure from the brief?
2. **Does the room itself upgrade with the tiers,** or only the furniture inside a fixed room?
3. **How far from a real house?** A stylised creator HQ with oversized door, thick walls and big
   overhangs, or a recognisable home pushed further?
4. **The edges of humour.** Broken, taped, wobbly: yes? Grime, mould, old pizza boxes:
   acceptable or too gross?
5. **More references, in this order of value:**
   1. Interiors from Roblox games they like: shops, bases, VIP rooms, houses in simulators
      and tycoons, with an avatar in frame at the normal play camera.
   2. One or two rooms they dislike, the "Rapunzel" edge.
   3. Pet Simulator 99 indoor or enclosed spaces, if any exist.

   Screenshots are enough for style. Reference models would add little and are not
   available to us.

## Experiments proposed (none started)

Each is new work beside the existing house, in the private test place, judged with the same
cameras and the place's own lighting.

1. **Empty recording room, architecture.** The same footprint, built as painted architectural
   meshes: thick walls, a structural colour, a stage for the desk, framed openings, a graphic
   floor and painted light. Judged empty beside the current room, then with the same tier-5
   furniture in both.
2. **Palette trio** on that shell: three palettes, the shapes unchanged.
3. **A makeshift tier-1 set:** desk, chair, PC and camera stand as one story. Judged beside the
   lava desk at thumbnail size and at play distance.
4. **A low-loop chair:** chair v4's design rebuilt with painted welts and few segments, beside
   v4 in Roblox at play distance.
5. Later, **two house exteriors.**

**How each is judged:**

- The same capture set for every variant:
  - the play camera with an avatar in frame;
  - the doorway overview;
  - a 128-pixel thumbnail;
  - a greyscale copy to check value structure.
- Variants shown side by side.

**Capability (Judgement):** the existing framework is enough. The architecture is a new asset
family on the existing props and paint kits, like the house openings and porch, with no new
infrastructure. Two things are untested:

- how to carry painted light across 40-stud walls (modular painted wall pieces versus tiled
  textures);
- whether the place's lighting is fixed: `HOUSE.md` says it is the game's own.

## How the research works in this framework

- Experiments are new versions beside existing work, never edits to approved assets.
- Builders are the `asset-builder` agent on the lead's model (Fable, C86), started fresh with a brief.
- Findings stay on this page until the user decides. Then they go to `KNOWLEDGE.md` and to
  production `STANDARDS.md`, by "How knowledge is kept" in `GUIDE.md`.
