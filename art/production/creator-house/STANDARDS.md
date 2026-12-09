# Creator house: standards

The dimensions, interfaces and conventions every asset of the creator-house run (C77) is built
to. Set on 2026-12-09 after measuring the approved cameras, PCs and desks. A change here is a
change to every family that depends on it: change it in this file first, then in the assets.

The brief is in `art/archive/record/requests/2026-12-09-c77-creator-house-production.md`; the
concept pictures (AI-generated, inspiration only, mistakes included) are in the git-ignored
`art/references/restricted/creator-house-c77/` (`.png` copies for reading). Progress is in
`BACKLOG.md`; finished assets are listed in `CATALOGUE.md`.

## Measured, from the approved equipment

| | Studs |
|---|---|
| Roblox character (R15) | about 5.2 tall, 2 wide at the shoulders, hips at about 2 |
| Desk top (all ten desks) | 2.95 high; desks 6.2 to 15.5 wide, 3.1 to 6.7 deep, 5.2 to 8.4 tall |
| PCs | 1.8 to 2.7 long, 0.85 to 1.6 wide, 1.9 to 2.6 tall |
| Cameras | 0.9 to 2.3 across; lens along +X; origin at the bottom centre |
| Mouse | 0.58 x 0.90 x 0.335 (strict, C44) |
| Opus chairs v3 and v4 (for scale only) | 3.25 wide, 3.6 deep, 5.2 tall; seat at 2.05; arm pads at 2.80 |

## Axes and origins (in the build scripts)

Studs, z up. **-Y is the side a player sees or uses** (the front of an appliance, a sofa, a
bed; the user's side of a desk), +Y is the wall side. z = 0 is what the asset stands on.
The origin (0, 0, 0) is the asset's **placement point**, by family:

| Family | Origin | Faces |
|---|---|---|
| Chairs | floor, under the middle of the seat | the sitter looks to **+Y** (towards the desk) |
| Camera stands | floor (or table top), middle of the footprint | the camera looks along **+X**, as the cameras are authored |
| Ovens, fridges, counters, wall furniture | floor, middle of the **back edge** (the wall plane is y = 0; the asset lies in y < 0) | front to -Y |
| Islands, tables, free-standing furniture, rugs | floor, middle of the footprint | front to -Y |
| Food, kitchenware, small props | middle of the base | its natural front to -Y |

Seen in Roblox on the approved imports: a script's -Y arrives as Roblox -Z and +Y as +Z.

## Names inside an asset (`props_v1`)

`Neon<K>*` parts leave as `<PREFIX>_NeonGlow<K>` (Material Neon, texture removed, the colour in
`NEON`); `*Glass*` parts leave as `<PREFIX>_GlassPane` (Transparency `GLASS`); `Lit*` and
`Screen*` stay in the mesh, painted lit; `MOVING` entries leave as `<PREFIX>_<Label>` and are
written to the manifest with their hinge. Everything else is the one main mesh `<PREFIX>`.
A hero asset glows through Neon meshes; a glow mask (`GLOW = True`) is for a picture that must
glow (a display, a rainbow strip), used sparingly: it costs a second upload and a
SurfaceAppearance.

## Chairs (`chair-tier-NN-v1`, `CHAIRNN`)

- Seat top between 1.9 and 2.2 (a seated character's hips; the desk top is at 2.95). Arm pads,
  where there are any, at or below 2.85 so they pass under a desk top.
- Footprint no wider than 4.4 and no deeper than 4.4; height free (a throne may be 8).
- `ATTACH["Seat"]`: where the character's hips go, on the seat top, with yaw 0 (looking +Y).
- Each chair is designed against its desk tier (the table in `BACKLOG.md`).

## Camera stands (`camera-stand-NN-v1`, `STANDNN`)

- Floor standing; the camera's bottom centre sits at `ATTACH["Camera"]`, between 3.6 and 5.0
  above the floor (about a seated to standing character's head), looking along +X, level.
- The stand ends in a mounting plate or cradle sized for ITS camera (sizes in the table above
  and in each camera's manifest) and must not cover its lens, screen or controls.
- Footprint within a 4.5 circle. A stand never includes the camera: cameras stay their own assets.

## Kitchen (ovens `oven-tier-NN-v1` `OVENNN`, fridges `fridge-tier-NN-v1` `FRIDGENN`, counters `counter-tier-NN-v1` `COUNTERNN`)

All ten tiers fit the same slots, so a kitchen is re-equipped by swapping models.

| | Width (x) | Depth (y) | Height |
|---|---|---|---|
| Counter top surface | | | **3.20** |
| Counter module (straight, sink, prep, drawers) | **4.0** | **2.6** (y from -2.6 to 0) | 3.20 |
| Corner module (inside corner of an L) | 2.6 | 2.6 | 3.20 |
| End module | 1.3 | 2.6 | 3.20 |
| Island (free-standing, finished all round) | 8.0 | 3.6 | 3.20 |
| Oven slot | **4.0** | 2.6, plus a door that swings into y < -2.6 | hob or top at 3.20; back, hood or tower up to 8.0 |
| Fridge slot | **4.0** | 2.9 (its doors stand proud of the counter fronts) | up to 8.5 |

- A module may overhang its slot by at most 0.06 on its open sides (a worktop nosing). Backs
  are flat at y = 0. Toe-kicks, handles and nosings stay inside y > -2.85.
- **Oven:** at least one door on a real hinge (`MOVING`, axis and range in the manifest); a
  modelled, painted cavity at least 2.6 wide, 1.5 deep and 1.2 high with `ATTACH["Tray"]` on
  its rack (a baking tray is 2.4 x 1.4) and `ATTACH["Food"]`; controls and a display that
  read from 15 studs; a cooking top with `ATTACH["Pan1"]`.. where it has rings.
- **Fridge:** every door on a hinge at its outer edge, opening no further than 100 degrees so a
  neighbour is never struck (the door face stands in front of y = -2.6); shelves and door
  bins modelled and painted; `ATTACH["Shelf1"]`.. on the shelves for food (each at least 1.3
  deep and 0.9 clear above).
- **Counters:** one asset a tier holding its modules side by side as separate meshes
  (`MOVING` labels `Straight`, `Drawers`, `Sink`, `Prep`, `Corner`, `End`, `Island`), sharing one
  2048 texture. A module's placement point is the middle of the back edge of its own box on
  the floor (the island's: the middle of its box). `Prep` carries `ATTACH["Board"]` (a chopping
  board is 2.6 x 1.7) and the island `ATTACH["Work1"]`, `["Work2"]`.
- An oven, a fridge and a counter set of one tier are designed together and share colours.

## Food and cuttables (`food-<name>-v1`, `FOOD<NAME>`)

- Built with `cut_v1`: the whole is the main mesh, the five pieces are `_P1`.. `_P5` in place
  (P1 is freed first). One 512 texture (painted at 1024); 1024 for the watermelon.
- Larger than life, for hands of one stud: apple 1.0 across, banana 1.9 long, tomato 0.95,
  pear 1.25 tall, carrot 2.0 long, cucumber 2.1 long, orange 1.0, watermelon 2.6 long, potato
  1.3 long, strawberry 0.8 tall. Each rests on z = 0 where it would lie on a board.
- The cuts, chosen so each food shows what it is known by:
  apple 4 parallel slices; banana, carrot, cucumber, potato 4 cuts across the length; orange 4
  cuts across the axis (wheels); tomato and pear 5 wedges round the core; watermelon halved
  lengthwise, one half then cut into 4 half-moons; strawberry 4 lengthwise slices.

## Kitchenware and small props

- Sets: several props in one asset as separate meshes sharing one texture, each a `MOVING`
  label, so one upload carries a whole shelf of things.
- Sizes follow the hand (1 stud) and the slots: chopping board 2.6 x 1.7 x 0.18; baking tray
  2.4 x 1.4; plate 1.5 across; mug 0.6 across, 0.7 tall; mixing bowls 1.2 to 1.9 across; a
  kitchen knife 1.9 long.
- Interactive props (board, knife, bowl, tray, pan, rolling pin, mixer, scale) get real
  pivots and `ATTACH` points; decorative ones are plain and light.

## House

One house in three stages. Assembled in Roblox by `pipeline/roblox/creator_house_build.lua`
(kept in the place as `ServerStorage.CreatorHouseTools.House`) from big plain Parts carrying
tiling painted textures (floors, walls, roof slopes) and a kit of painted meshes for everything
with shape (windows, doors, porch, chimney). Sizes below are in Roblox studs; the house's origin
is the middle of the recording room's floor at ground level; **its front (the entrance) faces
-Z**, so the kitchen wing (the viewer's left, seen from the front) is at **+X** and the vlogging
wing at **-X**.

| | |
|---|---|
| Floor level | 1.0 above the ground (a stone plinth course; the porch steps climb it) |
| Recording room (stage 1) | inside 40 x 36: X -20..20, Z -18..18; walls 14 high (to Y 15); front door at X 0 |
| Kitchen (stage 2), vlogging room (stage 3) | inside 40 x 34: X 21..61 (kitchen) and -61..-21 (vlogging room), Z -17..17; walls 12 high (to Y 13) |
| Walls | 1 thick; the wings share the recording room's side walls (X -21..-20 and 20..21) |
| Roofs | slope 1 in 2; ridges along X; recording room ridge at Y 24.5, wings at 22: each wing's roof dies into the taller gable wall, no valleys |
| Porch | a gabled bay over the entrance, 16 wide, 6 deep, on timber posts; deck at floor level; slope 3 in 4 |
| Openings | windows 8 wide x 6 high, sill 4 above the floor; front door 6 x 9; doorways between rooms 8 x 10, centred on Z 0 |
| Whole house, stage 3 | 124 x 38 outside the walls |

Stages are sets of named parts: `Core` (always), `SideLeft_Wall` / `SideRight_Wall` (the
recording room's outside wall on that side, with windows: present while that wing is absent),
`SideLeft_Doorway` / `SideRight_Doorway` (the same wall with a doorway: present once the wing is
built), `Kitchen`, `Vlog`. Stage 1 = Core + both walls; stage 2 = Core + SideLeft_Doorway +
Kitchen + SideRight_Wall; stage 3 = Core + both doorways + Kitchen + Vlog.

Colours (not purple: the house is the calm frame for ten tiers of loud equipment): cream
siding `#EFE3C8`, white trim `#F7F3EA`, honey timber `#C98E4E`, warm grey stone `#9A948C`, a
coral-red front door `#D9523F`, a slate-blue roof `#4E6078`, brass lanterns with warm light.

The trim kit's modules (asset coordinates: x right, y back, z up; the OUTSIDE of a wall is -Y).
A module set in a wall has its origin at the middle of the bottom edge of its opening, on the
wall's centre plane (the wall is y -0.5..0.5):

| Module | Fits |
|---|---|
| `Window` | an opening 8.0 wide x 6.0 high; casing on both faces, a sill outside; glass as its own see-through mesh |
| `WindowBox` | hangs under a window's outside sill (same origin as the window) |
| `FrontDoor` | an opening 6.0 x 9.0; frame, threshold, two leaves that swing inwards (+Y) on hinges at their outer edges |
| `Doorway` | an opening 8.0 x 10.0 in an inside wall: a cased opening, the same on both faces |
| `Lantern` | a wall lantern; origin at the middle of its wall plate, on the wall face (it stands out to -Y) |
| `PorchPost` | a stone pier and a timber post with two brackets, 10.0 from the deck to the underside of the beam; origin at the middle of its foot |
| `PorchSteps` | 10 wide, climbing 1.0 over a depth of 3; origin at the middle of the top step's back edge; it descends to -Y |
| `GableTruss` | the porch gable's front: a triangle 16 wide and 6 high (slope 3 in 4), 0.6 thick; origin at the middle of its base on its front plane |
| `Chimney` | a stone stack 3.2 x 2.4 and 9 tall with a cap; origin at the middle of its foot (it is sunk into the roof) |

Equipment places (the floor points equipment is swapped at) are named in the builder's layout
table and the catalogue.
