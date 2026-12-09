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

## Where the run stands (checkpoint 2026-12-09, evening)

| Collection | State |
|---|---|
| Shared modules, batch upload, Studio installer (sets included), cuttable method, hinged doors | proven in Roblox |
| Chairs 1–10 | **studio**: uploaded, standing at their desks beside `Workspace.DeskTiersV3`; ids recorded |
| Camera stands 1–10 | **studio**: uploaded, in a row at Z -50 with a copy of each approved camera on its mount (`Workspace.CreatorHouse.StandsWithCameras`); ids recorded |
| House: tiling textures, openings kit, porch kit, builder script, furnisher script | **studio**: three assembled stages stand at Z -200, -300, -400 (`Workspace.CreatorHouse.House.CreatorHouse_Stage1..3`) with tier 1 equipment; a fourth (`CreatorHouse_Switch`, Z -520) was stepped 1→2→3→1→3→2 with `House.setStage` and came out right each time |
| Kitchen tier 1 (oven, fridge, counter set, island) | **studio**: uploaded and standing in the kitchens of the stage 2 and 3 houses; the set mechanism is proven |
| Kitchen tiers 2–10 | todo (one builder per tier: oven, fridge, counter set, island) |
| Foods 2–10 | todo (`food_apple.py` is the example); the apple needs re-uploading with matched normals in the foods batch |
| Kitchenware, recording-room and vlogging furnishings | todo |
| Baking, Real or Cake, extra studio equipment | todo (second priority) |
| Catalogue, independent backup, final report | todo |

**In flight (builders started 2026-12-09 evening; a file on disk from one of these is a DRAFT until its builder has
reported and the lead has looked at it):**

| Builder | Files (in `pipeline/blender/builds/`) | Brief in one line |
|---|---|---|
| Kitchen tier 2 "Rental" | `oven_t02`, `fridge_t02`, `counter_t02`, `island_t02` (+`_art`) | four assets to tier 1's interfaces |
| Kitchen tier 3 "Retro diner" | `oven_t03`, `fridge_t03`, `counter_t03`, `island_t03` | the same |
| Kitchen tier 4 "Scandi" | `oven_t04`, `fridge_t04`, `counter_t04`, `island_t04` | the same |
| Foods A | `food_banana`, `food_tomato`, `food_pear`, `food_carrot` | intact + five pieces each, the apple's interface |
| Foods B | `food_cucumber`, `food_orange`, `food_watermelon`, `food_potato`, `food_strawberry` | the same |
| Recording-room furnishings | `room_rec_floor` (ROOMA), `room_rec_wall` (ROOMB) | rug, bookcase, bed, bedside table, floor lamp, plant; foam panels, shelf with awards, posters, pinboard, curtains |
| Vlogging-room furnishings | `room_vlog_floor` (ROOMC), `room_vlog_wall` (ROOMD) | backdrop, sofa, table, ring light, softbox, display plinth, parcels, microphone; LED sign, panels, shelf, wall art, plant |
| Kitchenware A | `kitchenware_tools` (KWAREA) | board, knife, bowl, whisk, spatula, spoon, rolling pin, pans, lid, tray, tin, jug, scales |
| Kitchenware B | `kitchenware_table` (KWAREB) | plates, dish, mug, cup, glass, containers, stand mixer + bowl, blender + jug, toaster or kettle |

Next after these report: look at each, batch, upload, install, stand in the houses (extend `Furnish` for the
furnishing sets: wall pieces need positions on the walls), save the place, regenerate the catalogue, back up; then
kitchen tiers 5–10 (one builder a tier, the same brief with the design from the kitchen table below).

Known weaknesses to put right or report:
- The house is roomy and bare: rooms are 40 x 36/34 studs and hold only a tier's equipment. Furnishings are the cure.
- House kit textures are thin (18 and 29 texels a stud typical): a 1024 texture over a whole kit. Fine at a house's
  viewing distance, weak close to (the front door, the lantern).
- Counter set 1 is 21 texels a stud typical (fronts and tops about 60).
- The place's lighting is bright and saturated; interior colours are chosen about 15% darker than they should look.
- Studio lost a minute of unsaved work when it reconnected once: **save the place after every install or rebuild.**
- PCs are not stood on the desks (the approved desks already carry their screens; the PC towers stand in their own row).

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
