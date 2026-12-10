# JamNova asset library: handover (C85, 2026-12-09)

For an environment builder and a 3D modeller. You do not need any of the Python framework to use
what is here. Every asset below is approved, or delivered as the creator-house milestone (C79).

## Roblox

**Place.** The private test place, *Untitled Experience*, place id 76060754118731, saved to
Roblox as version 82 (version history kept). It has not been published.

**Where the library is.** Everything lives in `Workspace.JamNovaAssetLibrary`, on its own grey
floor north of the house: X from 0 to −139, Z from 600 to 1223.
- Stand at the −Z end and look +Z. Tier 1 is on the left of each row.
- A sign in front of every object gives its title and its Model name. Signs and floor are locked,
  so clicking selects the asset, not the sign.

| Folder | Contents (one Model per object) |
|---|---|
| `01 Equipment` | PCs (10), Desks (10, each item a separate Model: see below), Chairs (10), Cameras (10), Camera Stands (10) |
| `02 Kitchen Appliances` | Ovens (10), Fridges (10) |
| `03 Kitchen Units` | `Counters / Tier 01…10`: seven Models per tier (Straight, Drawers, Sink, Prep, Corner, End, WallAccessory); `Islands and Tables` (10) |
| `04 Food` | `Whole` (10, choppable) and `Cut` (10) |
| `05 Baking` | `Ingredients` (14), `Products` (16) |
| `06 Real or Cake` | `Whole` (10) and `Cut` (10) |
| `07 Kitchenware` | `Tools and Cookware` (15), `Tableware and Small Appliances` (16) |
| `08 Furniture and Decorations` | Recording room floor (8) and wall (8), Vlog room floor (8) and wall (6), Living and Dining Extras (10) |
| `09 Architecture` | `Doors and Windows` (6), `Porch and Roof` (5) |

That is 302 Models in all.

**Naming.**
- A whole asset is named by its slug, for example `oven-tier-03-v1`.
- One object from a set is named `<set slug>_<Object>`, for example `counter-tier-04-v1_Sink` or
  `kitchenware-tools-v1_FryingPan`.
- Attributes on each Model:
  - `Slug`, `Category`, `Tier` where there is one, `Module`;
  - `LibraryTitle`;
  - `Note` on food and Real or Cake.

**Pivots, scale and facing.**
- A Model's pivot is its placement point on the floor (Y = 0). A counter module's pivot is its own
  placement point, so modules butt together at their pivots.
- 1 stud is 1 unit everywhere.
- Every Model has identity rotation and its front faces −Z. A PC's "front" is the side it is meant
  to be seen from: its glass side panel.

**Moving and special parts.** All are kept inside their Model.
- **Hinged and turning parts.** Oven doors, fridge doors and freezers, the front door's two
  leaves and the vlog display's turntable are separate MeshParts. They carry
  `HingeAxis`/`OpenMin`/`OpenMax` attributes. No constraint or script drives them yet.
- **Food.** A whole food holds its five cut pieces (`_P1`–`_P5`), hidden at Transparency 1.
  To cut it, show the pieces and hide the main mesh. The `Cut` folder shows the result.
- **Real or Cake.** Each holds its two halves in the same way.
- **Desks.** Each `desk-tier-NN-v3-split` holds a Model `Desk` (the furniture, with its own
  glow) and one Model per desk-top item: `Monitor` or `Monitors`, `Keyboard`, `Mouse`,
  `DeskMat`, speakers as `SpeakerLeft`/`SpeakerRight`, and whatever that desk has (lamp, plant,
  mic arm, webcam, headset, mixer, drone…). Each item's pivot is the middle of its base, so it
  can be moved, removed or put on another desk on its own; its glow and glass are inside it.
  The geometry and paint are the approved desks', regrouped and not redrawn (C85, 2026-12-10).
- **Glow and glass.**
  - Glowing parts are Neon MeshParts. The paint around them carries their light.
  - Glass is a separate MeshPart at 0.45–0.7 transparency: PC panes, fridge doors, the blender
    jug, house windows.

**Packages.** The painted PCs and cameras are Packages, from their original import (the split
desks are plain Models).
- Duplicating them is fine.
- To change one copy on its own, right-click it and choose *Unlink Package* first.

**What is kept apart.** In `ServerStorage.JamNovaArchive`, nothing deleted:
- `ProductionInstalls`: the originals the library was cloned from, including the creator-house
  showcases.
- `Experiments (not approved)`: the C82 architecture study and the C83/C84 garage room.
- `AwaitingVerdict (not approved)`: gaming chairs v3 and v4.
- `Obsolete`: the first camera import.
- `LightingBefore_C85`: the previous lighting.
- `CombinedDesks_C85 (library copies replaced by the split desks)`: the ten desks as they stood in
  the library before the split. The approved originals are `ProductionInstalls.DeskTiersV3`; the
  split installs the library desks were cloned from are `CreatorHouse_Showcases.DesksSplit`.

The assembled creator house (stages 1–3) stays in `Workspace.CreatorHouse.House`.
`ServerStorage.CreatorHouseTools` holds the production installers. They expect the showcase
folders back under `Workspace.CreatorHouse` before they are re-run.

**Rebuilding the library.** `pipeline/roblox/jamnova_asset_library.luau` rebuilds it, after the
installs are moved back to the paths named at its top.

## Lighting

Applied to the place. The settings are stored in
`ServerStorage["JamNovaLighting_C85 (current game lighting)"]`, as attributes plus copies of the
effects. To reproduce them in another place, run `pipeline/roblox/jamnova_game_lighting.luau`
in the command bar.

| Setting | Value | Why |
|---|---|---|
| ClockTime / GeographicLatitude | 14.5 / 35 | an afternoon sun at an angle, so forms read |
| Brightness | 2.2 | bright, not blown out |
| Ambient | 160, 152, 146 | warm indoor fill, so rooms stay bright |
| OutdoorAmbient | 168, 168, 184 | soft, slightly cool shadows outdoors |
| ColorShift_Top / Bottom | 255, 246, 232 / black | a hint of warm sun; the old pink shift removed |
| EnvironmentDiffuse / SpecularScale | 0.45 / 0.2 | the painted highlights carry the shine, not reflections |
| GlobalShadows / ShadowSoftness | on / 0.35 | shadows present and soft |
| ExposureCompensation | 0 | |
| Atmosphere | Density 0.22, Offset 0.1, Color 205, 222, 245, Decay 150, 180, 230, Glare 0, Haze 0 | light depth at distance only |
| Bloom | Intensity 0.45, Size 22, Threshold 1.5 | Neon glows; white surfaces do not |
| ColorCorrection | Brightness 0.02, Contrast 0.06, Saturation 0.1, Tint 255, 252, 247 | was Saturation 0.4 and Brightness 0.1 |
| SunRays | Intensity 0.04, Spread 0.6 | barely there |
| `hatchingBlur` (DepthOfField) | disabled | it blurred near detail |
| Sky | unchanged | the place's cartoon sky |

Compared with before:
- Colours are no longer pushed or washed out. The pink cast is gone.
- Shadows exist and are soft.
- Painted highlights and edge lines stay visible on the tier 1 pieces (the pine desk, the beige
  PC, the hand-me-down kitchen).
- The tier 10 desk's lava and screens glow without the bloom spreading.

The dark top-tier bodies are darker than under the old flat white light. This is the price of
having shadows.

`Lighting.Technology` cannot be set from a script. Check it in the Properties panel; Future is
recommended.

## Blender

**The master file.** `assets/blender/JamNova_Master_Asset_Library.blend` in the
`production-efficiency` worktree. It is 138 MB, self-contained, with every image packed and no
linked libraries, and it was reopened and checked. All the individual Blender files are
unchanged beside it.

**Collections.**
- `01 Equipment` … `09 Architecture`, the same categories as Roblox. Each family has one
  subcollection per tier, for example `Counters / Tier 01 - Hand-me-down kitchen units`.
- `01 Equipment / Desks, Split (each item separate)`: the ten desks again, each item a module
  Empty, sharing the textures of `Desks`.
- `90 Awaiting Verdict (not approved)`: the two gaming chairs.
- `95 Editable Sources`: the part-level source scenes of the cameras, PCs and desks, on their
  gradient atlas. This collection is excluded from the view layer so the file opens light; tick
  it to see them.
- `99 Labels`: text in the viewport only.

**How an asset is built.**
- Each asset is an Empty named by its slug, at the asset origin. Its meshes, or for a set its
  module Empties (`<slug>_<Module>`, at each placement point), are parented under it.
- Origins:
  - a hinged part has its origin at its hinge;
  - a module mesh at its placement point;
  - anything else at the asset origin.
- Nothing is joined.
- UVs, custom normals, the painted texture and the materials come from the exports.
  Glass uses alpha blending; Neon parts carry an emission.
- Custom properties on the objects: role, tier, notes, hinge data and the Roblox mesh and texture
  ids.
- The `README` text block in the file explains all of this.

**Exporting one asset.** Select its Empty with its hierarchy, then use *File > Export > glTF* or
*FBX* with *Selected Objects*. Units are studs; z is up and the front faces −Y.

**Rebuilding the file.**
```
bin/jamnova master build
bin/jamnova master verify
```
Each prints a line or two; the full logs are in `logs/`, and the check's pictures and
`verify.json` in `assets/generated/master-verify/`.

## Limitations

- **Desk items that stay with the desk.** A few pieces are part of the furniture rather than
  something one would lift off: the shelf lights and LED strips built into the desks, and the
  tier 9 desk's pylons, core and floating globes (in its `Desk`). Desk 2's `Books` holds both
  the books on top and those on the lower shelf. The split was made by
  `pipeline/library/desk_split.py`, whose table lists which part went where.
- **Parts with no part-level source.** Only the cameras, PCs and desks have part-level sources.
  For every other asset, the editable form is the final painted mesh: fully editable, but its
  light and wear are painted into the texture.
- **Moving parts are not rigged.** They have hinge data but no constraints or scripts.
- **No local `.rbxl` copy.** Studio's assistant refuses localhost transfers, so the place could not
  be exported to disk from here. The Roblox version history holds it. To take a copy, use
  *File > Save to File As…* into the backup folder below.
- **Gaming chair glow.** The v3/v4 chairs' glow mask is not in the master file. Neon colours
  in Blender for the cameras, PCs and desks come from their Roblox settings.
- **Older versions.** Superseded approved versions (PC v2 tiers, the benchmark PC, cameras v3,
  desks v2 and earlier) are in neither library. They remain in their own files in the main
  checkout's `assets/blender/`.
- **House walls.** The house's plain walls and floors are dull under any lighting. That is their
  colour, noted for the coming style work (C80), not a lighting fault.

## Backups

`~/JamNova-Backups/2026-12-09-c85-final-handover/`, outside the repository, holds:
- the master `.blend`;
- every individual `.blend` from this worktree;
- all exports (`assets/generated/blender`, `assets/roblox-ready`);
- the Roblox recipes, the catalogue, the install log and id lists;
- this handover;
- `SHA256SUMS`.

None of it is in the repository, which is public.

Earlier backups remain in the main checkout's `backups/`.
