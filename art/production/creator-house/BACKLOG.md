# Creator house: production backlog

The persistent record of the C77 run: what is done, what is next, what is waiting, what went
wrong. **Read this first when resuming.** Then `STANDARDS.md` (sizes and interfaces),
`BUILDERS.md` (the brief a parallel builder gets) and `CATALOGUE.md` (finished assets and IDs).

- Branch `experiment/creator-house`, worktree `$JAMNOVA/.claude/worktrees/creator-house`,
  cut from `bddcfca` (the approved Fable framework, desks approved). Never edit the main
  checkout or the other worktrees. Commits here are checkpoints the brief asked for; nothing is
  pushed or merged.
- Model: Fable 5.2 (commit trailer `Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>`).
- Roblox: private test place only (placeId 76060754118731), new assets only, personal account
  (userId <account-user-id>). C77 allows uploads there and saving the place at milestones.
- The user's steer (second text of C77): fewer exceptional assets rather than a rushed
  backlog; leave the rest documented for another run.

## Close of the C78 run (2026-12-09, 17:35): read this before the older checkpoint below

C78 gave a 100 dollar allowance to finish the brief with what already existed. Every collection in
the brief now has a complete first version in the private test place (saved at version 59).
The checkpoint table and the collection notes below were written earlier; where they disagree
with this section, this section is right.

| Collection | In Roblox | Where (`Workspace.CreatorHouse`) |
|---|---|---|
| Chairs x10, camera stands x10 (approved cameras untouched) | yes | `Chairs`, `Stands`, `StandsWithCameras` |
| House kit, three stages | yes | `House`; `RebuildShow({t1,t2,t3})` rebuilds the show houses at Z -200/-300/-400; now {5, 9, 10} |
| Ovens, fridges, counter sets, islands, tiers 1 to 10 | yes, all 40 | bays at Z -90 (tier n: fridge X = 60 + 200(n-1)); batches kitchen-1 to kitchen-4 |
| Kitchen finish per tier (walls, floor) | yes | `FINISH` in `creator_house_furnish.lua`; tier 8 dark boards, 9 graphite, 10 pale walls and a dark floor |
| Choppable foods x10 | yes | `Foods`, `FoodsShow` |
| Kitchenware, two sets | yes | `Kitchenware` |
| Baking: ingredients and mixtures; unbaked and baked goods | yes | `Baking` at X 140 and X 70, Z -40 |
| Real or Cake x10 (whole = the real object, two cut halves = cake) | yes | `Cakes` at X 87..33, Z -70; cut copies in `CakesShow` |
| Furnishings: recording room (2 sets), vlogging room (2 sets), room extras | yes | `Furnishings`; extras at X -600 (its `Main` is `Pouf`, its `FloorLamp` is `VlogLamp`) |

Outstanding, for a later run (none blocks use of what exists):

- One kitchenware set and one furnishing set serve all ten tiers; the pastel kitchenware and the
  wooden dining set look out of place in the luxury, laboratory and cosmic kitchens.
- Counter sets are the plainest part of each kitchen (14 to 31 texels a stud typical); tier 9 and
  tier 10 counters are boxy.
- The house kit's own textures are thin; the tile floor picture is mint, so dark or grey tile
  floors cannot be made from it (tiers 8 to 10 use boards or plain floors instead).
- Real or Cake: the phone's and the controller's cut faces are small; the sneaker is a simple loft.
  Catalogue names of the two groups differ in form ("Mug (real or cake)" and "Real or Cake: hamburger").
- Baking: the flour pile and the turned-out loaf are plain; tins read slate, not dark.
- Not looked at in Roblox: oven and fridge doors of tiers 5 to 10 opened (their hinges come from
  the same data as tiers 1 to 4, which were tested); the baking fills seated in the mixing bowl.
- Showroom bays of tiers 2 to 10 and the Real or Cake plinths stand beyond the baseplate (a floor
  slab was added under the plinths only).
- Shared-module findings from the builders were recorded, not fixed (C78 asked for no framework
  work): `Cut.planes` merges a cut on a symmetric pair of planes; a one-piece object is flagged as
  "touching nothing" and `FLOATING` is not read by the inspection; `Frame` degenerates when its
  normal is parallel to the default up; lathe sides must be a multiple of the wedge count.

## Where the run stands (checkpoint 2026-12-09, late evening)

| Collection | State |
|---|---|
| Shared modules, batch upload, Studio installer (sets, set glow), cuttable method, hinged doors | proven in Roblox |
| Chairs 1–10 | **studio**: at their desks beside `Workspace.DeskTiersV3`; ids recorded |
| Camera stands 1–10 | **studio**: row at Z -50, a copy of each approved camera on its mount; ids recorded |
| House: textures, openings kit, porch kit, builder, furnisher | **studio**: three assembled stages at Z -200, -300, -400 (`Workspace.CreatorHouse.House.CreatorHouse_Stage1..3`), furnished with tiers 1, 2, 3; stage switching proven |
| Kitchen tiers 1–4 (oven, fridge, counter set, island) | **studio**: showroom bays at Z -90 (tier 1 at X 60..-60; tier n at X 60+200(n-1) and left of it); tiers 2 and 3 stand in the stage 2 and 3 houses |
| Kitchen tiers 5–10 | **in flight** (six builders, see below) |
| Foods, all ten | **studio**: `Workspace.CreatorHouse.Foods` on plinths at Z -70, whole in front, a cut copy behind (`FoodsShow`); pieces seen fanned apart |
| Kitchenware A (tools, cookware) and B (tableware, small appliances) | **studio**: `Workspace.CreatorHouse.Kitchenware` at X 300 and 220, Z -60; the furnisher stands a selection on every kitchen's attach points |
| Recording-room furnishings (floor set, wall set) | **studio**: sets at X -200 and -300, Z -90; standing in all three houses |
| Vlogging-room furnishings (floor set, wall set) | **studio**: sets at X -400 and -500, Z -90; standing in the stage 3 house |
| Baking, Real or Cake, extra studio equipment | todo (second priority; not started) |
| Catalogue | generated (`CATALOGUE.md`, 54 assets, all in Roblox) |
| Independent backup | one at milestone 1; a second is due after tiers 5–10 |
| Final report | todo |

Place saved at version 44 after the kitchens were dressed.

**In flight (started 2026-12-09 late evening; a file on disk from one of these is a DRAFT until its builder has
reported and the lead has looked at it):**

| Builder | Files (in `pipeline/blender/builds/`) | Design |
|---|---|---|
| Kitchen tier 5 "Creator" | `oven_t05`, `fridge_t05`, `counter_t05`, `island_t05` (+`_art`) | see the kitchen table |
| Kitchen tier 6 "Chef" | `…_t06` | |
| Kitchen tier 7 "Artisan" | `…_t07` | |
| Kitchen tier 8 "Luxury" | `…_t08` | |
| Kitchen tier 9 "Laboratory future" | `…_t09` | |
| Kitchen tier 10 "Cosmic" | `…_t10` | |

When they report: look at `assets/generated/props-run/kitchen-tier-NN.png` (or the builder's sheet), batch
(`props_batch.py -- creator-house-kitchen-3 <12 slugs> --pitch 60`, twice: tiers 5–7 and 8–10, to stay under the
20 MB upload), upload, insert, install at `Vector3.new(1000, 0, -90)` and move each tier into its bay as tiers 2–4
were, paste the installer's lines into `roblox_installs.txt`, `RebuildShow` with the tiers to look at, capture, save
the place, regenerate the catalogue, commit, back up.

How the last batches were taken in (the routine): batch → `open_cloud_invoke` upload → `insert_asset` under
`Workspace.CreatorHouse` → installer with the trimmed `data.json` → rename a set's `Main` (Games, Hook, Microphone,
Headphones, OvenGlove, SaltPepper; the vlog wall set's Plant and Shelf are `HangingPlant` and `VlogShelf` in the
place) → `RebuildShow({t1, t2, t3})` → capture → `save_place`.

Known weaknesses to put right or report:
- The rooms are large (40 x 34 studs): the kitchen and vlogging room still have a bare front half. A rug and a second
  seating group for the vlogging room, and a dining table for the kitchen, would cure it.
- House kit textures are thin (18 and 29 texels a stud typical).
- Counter sets are 18–30 texels a stud typical (fronts and tops about 60); the vlog backdrop paper is 8 (plain).
- Tomato and pear are 5,600 triangles each with pieces (the apple 3,428); the carrot's fronds are flat plates.
- All tiers share one kitchenware set and one furnishing set per room; tiered versions are not made.
- The place's lighting is bright and saturated; interior colours are chosen about 15% darker than they should look.
- Studio lost a minute of unsaved work when it reconnected once: **save the place after every install or rebuild.**
- PCs are not stood on the desks (the approved desks already carry their screens).
- Shared-module findings from the builders, not yet applied: `Cut.planes()` merges symmetric cuts (uses `abs`); a
  one-piece cuttable is flagged "touching nothing"; lathe sides must be a multiple of the wedge count; shared `STEEL`
  reads lilac (each builder wrote its own metal); a per-module picture sheet is not in `props_run`; thin-texture
  notes are raised for Neon meshes; `c.t` tones over the whole set's HEIGHT.

## State legend

`todo` · `wip` · `built` (scripts run, pictures judged) · `checked` (inspected, exported,
prepped) · `studio` (uploaded and seen in Roblox) · `done` (catalogued, backed up, committed)

## Foundations

| Item | State | Notes |
|---|---|---|
| Branch, worktree, approved assets copied in | done | 2026-12-09 |
| Request recorded, references stored (git-ignored) | done | `requests/2026-12-09-c77-…` |
| `props_v1.py` (any asset family; moving parts, attach points, manifest), `props_run.py`, `props_artlib.py` | built | moving parts by shift proven on the apple; a hinged door still to prove |
| `soft_v1.py` (upholstery, piping, stitches, glow mask) | built | general helpers copied from the Opus chairs after reading each; unproven here until chair 1 |
| `cut_v1.py` (cuttable assets) | built | proven on the apple in Blender; Studio check pending |
| Standards | done | `STANDARDS.md` |
| House layout and construction system | todo | decide: Parts with tiling painted textures for big planes + painted mesh kit for everything with shape |
| Catalogue generator (manifests + Roblox IDs → `CATALOGUE.md`) | todo | |
| Upload helper (prep, check, Open Cloud, insert, Studio settings from the manifest) | todo | as the desks' collect and studio json |

## Collections

Order by dependency: prototypes of each new kind first (as far as Studio), then the rest side
by side, one builder an asset, each in its own two files; all of a collection judged together
at one scale; the weak ones sent back; then collect, prep, upload, Studio, catalogue, backup,
commit.

### Chairs (10) — each against its desk tier

Priority (C92): the chairs are where upholstery and soft furniture are to be worked out, as
part of the production and not as a separate study (TOOLKIT, "Not yet tested").

| Tier | Desk | Chair | State |
|---|---|---|---|
| 1 | Starter: pine table, beige tube monitor, red lamp | A hand-me-down wooden kitchen chair: turned legs, spindle back, a tied-on red seat pad | todo |
| 2 | Student: trestle, teal drawers, pinboard | A teal moulded shell stool-chair on bent steel legs with a clip cushion; or a simple task chair on castors | todo |
| 3 | Modern gaming: black top, red Z legs | An entry racing seat: black and red, plain shell, fixed arms, plastic star base | todo |
| 4 | Pro gaming: butcher block on steel, violet | An ergonomic mesh chair: steel spine, mesh back, headrest, violet stitching | todo |
| 5 | Streamer: walnut, lighting truss, pink and teal | The streamer's RGB bucket seat: quilted insert, light strips (glow mask), pink and teal | todo |
| 6 | Creator studio: white and oak, amber | A designer lounge chair: white moulded shell, oak ply back, tan leather pads, polished star base | todo |
| 7 | Battlestation: armoured L desk, cyan and pink | A cockpit seat: armoured side wings, harness slots, hydraulic struts, cyan light lines | todo |
| 8 | Luxury: walnut and burr, gilt | A buttoned leather wing chair on a walnut swivel frame, brass nails and castors | todo |
| 9 | Cyber: plates on pylons, holograms | A hover seat: a white shell floating in a ring of light, no legs, cyan and white | todo |
| 10 | Inferno: obsidian, basalt, lava | A throne of basalt columns and obsidian, lava in its veins, an ember-red cushion | todo |

### Camera stands (10) — each for its camera

| Tier | Camera | Stand | State |
|---|---|---|---|
| 1 | Disposable (yellow card sleeve) | Make-do: a wooden stool, a stack of books, the camera held by tape and a clothes peg | todo |
| 2 | Compact (blue) | A light aluminium travel tripod with blue leg locks | todo |
| 3 | Bridge (red shoulders) | A proper photo tripod: pan handle, centre column, red collars | todo |
| 4 | Reflex (black) | A carbon studio tripod: ball head, geared column, a sandbag on the hook | todo |
| 5 | Camcorder (long, grey) | A video tripod on a wheeled dolly: fluid head, pan bar, mid spreader | todo |
| 6 | Instant (cream, striped) | A retro wooden surveyor's tripod, cream and brass, the stripe carried round the collar | todo |
| 7 | Security (visor on a post) | A steel mast with a bracket arm, junction box, conduit and a warning plate | todo |
| 8 | Steampunk (brass dish and pipe) | A clockwork pedestal: claw feet, gears, a rising screw, valves and a pressure gauge | todo |
| 9 | Radioactive (green lens, tank) | A hazard rig: striped barrel base, lead-collared clamp arm, a glowing coolant line | todo |
| 10 | Futuristic (white shell, blue eye) | A gimbal of white rings over a floating base, blue energy between them | todo |

### Kitchen tiers (10): oven + fridge + counter set, designed together

| Tier | Theme | Notes | State |
|---|---|---|---|
| 1 | Hand-me-down | Chipped cream enamel cooker with coil rings; a small round-shouldered fridge; pine-effect laminate, cream doors | todo |
| 2 | Rental | Plain white units, grey worktop; black glass oven; white top-freezer fridge | todo |
| 3 | Retro diner | Mint and cherry with chrome: a domed cooker, a bullet fridge with a pull handle, checker trim | todo |
| 4 | Scandi | White and pale oak, black handles, induction hob; a tall fridge behind an oak door | todo |
| 5 | Creator | Deep teal shaker doors, butcher block, copper; warm light under the worktop; a fridge with a screen | todo |
| 6 | Chef | Stainless restaurant range with six burners and a shelf; steel tables; a glass-door reach-in fridge | todo |
| 7 | Artisan | A black cast-iron range cooker with brass rails; dark green cupboards, marble; fridge with a wine rack door | todo |
| 8 | Luxury | Black marble and gold: a double wall oven in a tower, a column fridge, a waterfall island | todo |
| 9 | Laboratory future | White gloss pods, floating induction, holographic displays, cyan lines; a cryo-capsule fridge | todo |
| 10 | Cosmic | Deep indigo star-field enamel and gold orbits: the oven a small sun behind a porthole, the fridge a nebula vault | todo |

### Choppable foods (10)

| Food | Cuts | State |
|---|---|---|
| Apple | 4 parallel slices; core slice keeps stem and leaf | built (prototype; Studio pending) |
| Banana, carrot, cucumber, potato | 4 cuts across the length | todo |
| Orange | 4 cuts across the axis: wheels | todo |
| Tomato, pear | 5 wedges round the core | todo |
| Watermelon | halved lengthwise; one half into 4 half-moons | todo |
| Strawberry | 4 lengthwise slices | todo |

### House

| Item | State |
|---|---|
| Layout file (rooms, openings, equipment places) | todo |
| Wall, floor and roof system; trim kit (windows, doors, posts, beams, porch, chimney) | todo |
| Stage 1 assembled in Roblox (complete cottage) | todo |
| Stage 2 (kitchen wing), stage 3 (vlogging wing), stage-specific walls and roof pieces | todo |
| Recording room furnishings: bed, bedside table, shelving, rug, curtains, wardrobe, awards, posters | todo |
| Kitchen dressing; vlogging room dressing | todo |

### Later collections

| Collection | State |
|---|---|
| Kitchenware and cooking equipment (boards, knives, bowls, plates, cups, pots, pans, trays, tins, utensils, rolling pin, measures, containers, scale, mixer, blender) | todo |
| Baking: ingredients, intermediate states, baked goods | todo |
| Real or Cake: ten objects, each real and cake, intact and cut (uses `cut_v1`) | todo |
| Vlogging equipment: sofa, tables, ring light, softbox, microphone, backdrop, display stand, shelving, acoustic panels, plants, LED sign, wall art, parcels | todo |

## Issues and decisions log

- 2026-12-10 (C92). Upholstery and soft furniture: a priority for the next suitable
  assignment (the chairs). Material behaviour at different texture scales: investigation
  approved, not implemented. Glow masks and other technical additions deferred.

- 2026-12-09. The joined mesh a `Painter` makes takes the first part's origin. With a moved
  first part every texel was offset; `props_v1.finish` now bakes that into the mesh and the
  texel positions. (Found on the apple: the cut faces came out blank.)
- 2026-12-09. Whole and pieces of a cuttable lie in the same place by design, so `inspect` is
  run on each alone (`props_run --inspect` does this when the module has `CUT`).

## Resume notes

Commands (from the worktree root):

- Art: `cd pipeline/blender/builds && uv run -q <module>_art.py`
- One asset: `/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python pipeline/blender/builds/props_run.py -- <module> [--source|--fast] [--open] [--cut] [--studio] [--inspect] [--export]`
  (pictures in `assets/generated/props-run/`)
- Tests: `JAMNOVA_STORED=$JAMNOVA python3 pipeline/blender/tests/run.py`
- Prep: `bin/jamnova prep assets/generated/blender/<slug>/<slug>.glb --slug <slug> --source-units studs --keep-parts --keep-normals --no-preview [--max-tris N] [--tex-size N]`
