# Creator house: construction notes

How the house is made, what has been tested, and the ids it uses. Sizes and module interfaces
are in `STANDARDS.md` (House). Read both before writing or changing the builder.

## System

Big plain Roblox Parts carry seamless painted textures as `Texture` instances (floors, walls,
roof slopes); a kit of painted meshes supplies everything with shape (windows, doors, porch
posts, steps, gable truss, chimney). A Luau module builds the house from a layout, in named
groups, so that a stage is a set of groups (see STANDARDS.md). Plain Parts take the matte
material variant `CreatorHouseMatte` (in the place's MaterialService: base Plastic, white colour
and roughness maps, flat normal map), which removes the plastic glare on large surfaces.

## Tested in Studio (2026-12-09)

- A `Texture` on a Part's **Top** face runs its U along the Part's X: floor boards laid with
  `StudsPerTileU = 8, StudsPerTileV = 4` run along X.
- A roof slab `Part` of size (length along X, 0.6, slope length) with
  `CFrame.new(p) * CFrame.Angles(-math.atan(0.5), 0, 0)` slopes down towards -Z, and the shingle
  texture on its Top face lies the right way up (rows along X, butt edges downhill). The far
  slope is the same slab turned half a turn about Y first.
- A `WedgePart` is tall at its +Z end and slopes down to -Z; a Texture on its Left and Right
  (triangular) faces runs boards level.
- Siding repeats every 0.5 stud of height and stone every 1.0, so wall pieces whose heights and
  levels are multiples of 0.5 (stone: 1.0) line up without texture offsets.
- The place's lighting is the game's own (white ambient, pink colour shift, bright sun): sunlit
  level surfaces come out bright and saturated. Tint with `Texture.Color3` if needed; do not
  change the place's Lighting.

## Decisions

- Flat ceilings in every room (they hide the attic and let a porch roof run into the main roof
  without showing inside); roof and ceilings in their own group so a game can hide them.
- The front of the house faces -Z; seen from the front the kitchen is on the left, which is +X (a viewer looking
  along +Z has -X on their right); the vlogging room is at -X.
- An asset's (x, y, z) is (-x, z, y) in its Roblox Model, and a module's outside (-Y) is the
  Model's -Z: place a module with `CFrame.lookAt(point, point + outward)`.
- Not purple: cream siding, white trim, honey timber, grey stone, coral door, slate-blue roof.

## Image ids (personal account, uploaded 2026-12-09)

| Tile | Image id | Lay |
|---|---|---|
| siding | 109006536188581 | 4 x 4 (eight boards a tile) |
| stone | 137695010621667 | 4 x 4 (four courses) |
| shingles | 106353623623636 | 4 x 4 |
| floor-oak | 117962822888812 | 8 x 4 |
| floor-birch | 135594112279009 | 8 x 4 |
| deck | 72912002280376 | 8 x 4 |
| floor-kitchen | 93313481235537 | 4 x 4 (2-stud tiles) |
| plaster | 89816078049653 | 8 x 8, tint with Color3 |
| carpet | 105369647325732 | 4 x 4 |
| matte-white | 121839568496697 | the matte material's colour and roughness |
| flat-normal | 99469290281370 | the matte material's normal map |

The first uploads of floor-oak, floor-birch and deck above are the long-board versions.

## Kitchen and room layout (Roblox studs, house origin = middle of the recording room floor)

Kitchen inside X 21..61, Z -17..17 (distances below are from the house's middle); appliances stand with their backs to the back wall (Z 17).
From the outer corner along the back wall: Corner (2.6), Straight, Sink (a window above it),
Prep, the oven slot, Drawers, End (1.3), a gap, the fridge slot (4 wide, 32 from the middle). Along the
outer wall from the corner towards the front: Straight, Drawers, End. Island in the middle of
the room. The doorway to the recording room is in the wall 21 from the middle, at Z -4..4.
Recording room: desk against the back wall, chair in front of it, a camera stand facing it.
Vlogging room: backdrop on the outer wall, a camera stand facing it.

## In the place (2026-12-09, evening)

- `ServerStorage.CreatorHouseTools`: `House` (builder), `Furnish` (stands a tier's equipment on the placement
  points), `Install` (batch installer), `HouseKit` (the kit modules by name, with `Doormat` and `Mailbox`).
- `House.build({parent, origin, stage, kit, name})`, `House.setStage(house, n)`, `Furnish(house, tier)`.
  Furnishings live inside each group, so they park with it.
- Placement points are Attachments on the `Places` part of each group; their look direction is the way the thing
  placed there faces. A camera stand's point is already turned so that its camera looks at the subject.
- Interior lamps are kept very low (0.16): the place's own ambient light is full white.
- The floor textures in the place are the first short-board uploads of oak, birch and deck laid 8 x 4; the script in
  `pipeline/textures/house_tiles.py` now paints long boards, not yet re-uploaded.

## Not yet done

Furnishings for all three rooms; a garden path and planting; re-upload of the long-board floor textures;
denser textures for the two kits (two textures, or split kits).
