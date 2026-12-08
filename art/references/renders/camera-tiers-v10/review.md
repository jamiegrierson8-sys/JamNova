# Cameras, tenth version: the painted collection of ten

C62 judged the first radioactive camera "a substantial improvement" and asked for the whole
ladder in that direction, painted, each camera one mesh with one texture, with the radioactive
camera's pipe as a mesh of its own. Status: **accepted.** C63: "This is our new artistic
benchmark." C64, after tier 10's second version: "I am extremely happy with the final camera
collection." Colours stay as they are until seen in Roblox. All ten are exported and checked
for a Roblox test; nothing has been imported. Earlier approved cameras are untouched.

Built by `pipeline/blender/builds/camera_v10_tNN.py` (geometry and painting) and
`camera_v10_tNN_art.py` (swatches and pictures), on `camera_tiers_v10.py` and
`jamnova_paint.py`. How it works: TOOLKIT, "Painting an asset down".

## The ladder

| Tier | Camera | After | Triangles | Studs (w x h x d) |
|---|---|---|---|---|
| 1 | Disposable | concept sheet | 2,482 | 1.37 x 0.91 x 0.62 |
| 2 | Compact | concept sheet | 3,116 | 1.48 x 0.96 x 0.58 |
| 3 | Bridge | concept sheet | 4,027 | 1.65 x 1.28 x 1.49 |
| 4 | Reflex | concept sheet | 5,517 | 1.78 x 1.40 x 1.61 |
| 5 | Camcorder | C61 picture (thin), designed up | 3,752 | 1.69 x 1.24 x 2.05 |
| 6 | Instant | C61 picture | 2,777 | 1.59 x 1.42 x 1.88 |
| 7 | Security | C61 picture | 3,686 | 0.89 x 1.56 x 1.97 |
| 8 | Steampunk | C61 picture | 7,287 | 1.89 x 2.00 x 1.07 |
| 9 | Radioactive | C61 picture | 6,410 + 302 (pipe) | 1.92 x 1.42 x 1.40 |
| 10 | Futuristic, second version | the sci-fi pack | 5,532 | 2.26 x 1.44 x 1.54 |

Each is one mesh with one 1024 texture (painted at 2048). The one exception is tier 9's pipe,
`CAM09v10_Neon`, in place beside `CAM09v10` (C62, C64). I had proposed a second such mesh for
tier 10's lines of light; C64 declined it, and they are painted lit in the one mesh. All ten
finished cameras are in `assets/blender/cameras.blend`, their parts in `cameras-source.blend`
(git-ignored, on this machine). Every display, mark, sign, stripe, print and line of lettering is a picture in
the texture. No real maker's name or logo is drawn; the stripe on the instant camera is in our
own colours.

## Pictures

- `collection-1-front-as-painted.png`, `collection-2-back-as-painted.png`: all ten at one
  scale, shown exactly as painted, with no light of the viewer's.
- `collection-3-front-studio-light.png`, `collection-4-back-studio-light.png`: the same under
  the viewer's studio light, which shows form but darkens the texture to about half.
- `tier-NN-views.png`: four views of each, studio light. `tier-10-first-version-views.png`
  is the tier 10 that C63 judged, kept for comparison.

Neither light is Roblox's. The board beside the references is in
`art/references/restricted/camera-collection-c61/collection-beside-references.png` (git-ignored).

## Judged by the written questions, beside the references

- **Recognised at thumbnail size?** Each by silhouette and one colour: yellow box, blue
  compact, red shoulders, black reflex, long grey camcorder, cream wedge with a stripe, visor
  on a post, dish and pipe, green lens and tank, white shell with a visor and a blue eye.
- **Does the ladder rise?** 1 to 4 rise by size, lens and controls, as the concept sheet does.
  5 to 10 rise by theme and richness. The weakest step is 4 to 5: the camcorder is a clear
  type but the plainest of the upper six, and the reflex beside it looks no poorer.
- **Is each its own construction?** Yes: moulded boxes, a two-moulding reflex, a wedge on a
  base, a visor on a jointed post, banded wood and leather, armour belts and a tank, two
  white shells over a dark chassis.

## Tier 10, second version (C63)

C63: it "does not currently feel sufficiently desirable compared with the radioactive camera";
improve "silhouette, construction, technological detailing and overall artistic appeal";
keep the palette and the futuristic identity; not "overdesigned" or "covered in unnecessary
neon elements". The palette, the swatches and the lens, display and finder pictures are the
first version's.

What was wrong with the first: a plain box with nothing leading; a sign on a post for a
finder; a small lens beside tier 9's; seams of light all the way round doing the work that
design should; half tier 9's detail.

What changed:

- **The lens leads.** It is the largest of the ten: the eight-sided white collar and yellow
  frame are kept, then a ribbed ring, one thin yellow ring, a flared white bell and a hood
  with four notches. One ring of light at its mouth.
- **A visor replaces the crown, post and sign.** White cheeks either side of a dark channel
  that overhangs the collar: a strip of sensors on its brow, a service panel on top, and the
  pink finder set into its rear slope, hooded, facing whoever holds the camera.
- **The body is built in layers.** Two white shells over a dark chassis that shows between
  them; the far end's lower corner cut hard; a second small eye in a collar of its own.
- **Less light, placed.** Three lines where the first had seams all round: the lens's mouth,
  one conduit up the far end and over its shoulder, one line under the grip's cap. Since C64
  they are part of the one mesh and painted lit.
- **Technological detail is mostly paint:** model number and chevrons on the cheeks, a fine
  pink and ice line over the display, ribbed rubber on the grip and thumb rest, a grille.
  A mode dial with a lit face and a thumb rest are geometry.

Tried and dropped: a petal hood whose edge rose and fell all round. From the front it read
as a bent rim, twice; square notches read as cut on purpose.

Beside tier 9, in my judgement it now holds the top place: the largest and brightest lens, a
silhouette of its own, as much to look at. C64 accepted it. Its weaknesses:
the grip is the plainest part; white top faces are nearly bare; from the front the pink is
only a light on the brow and a line under the name, so the identity there is white, yellow
and blue.

## Weaknesses that remain, most serious first

1. **Lit parts are paint.** Flashes, lamps, lens glass on 9 and 10, tanks, displays, tier 10's
   lines of light: bright in the texture, but the game's light will shade them. Only tier
   9's pipe will glow.
   A glow mask in the SurfaceAppearance would fix this; it is not built.
2. **The camcorder** (5): its reference was thin; the body is still the least shaped.
3. **Tier 3 and tier 4 share a silhouette,** as the concept sheet does; tier 4's lens is only
   a little larger since tier 3's grew.
4. **Glass is cleaner and less painterly** than the concept's on 1 to 4.
5. **Small lettering** (counters, the steampunk plate's second line, REC marks) does not read
   at game distance.
6. **The steampunk body** is simpler than its reference: no stepped deck, fewer fittings.
7. **The security camera keeps a short bracket and foot plate** so that it stands. "No stands
   yet" was said; this is part of the camera, and is the user's to accept or not.
8. **Seams on the compact** are painted only.

## Technical checks (not a reason to like it)

- `jamnova prep --keep-parts --keep-normals` on all ten: triangles unchanged, one material,
  one image each.
- `scripts/check_glb.py`: no plane mismatched and no normal further than 0.05 degrees on any
  of the ten. (For a camera of one mesh `prep` names the mesh after the slug, and the check
  compares by name: those nine were compared with the raw file's node renamed to match.)
- `python3 pipeline/blender/tests/run.py`: six of six test files pass, `paint` among them.
- Repeated on 2026-12-08 after tier 10's second version, and again for tier 10 once it was
  made one mesh (C64): the same result; six of six test files pass (473 checks).
- Rebuilt from the scripts alone, in a clean Blender, into a scratch folder (2026-12-08): all
  96 pictures and swatch atlases, the ten finished textures, and every camera's geometry and
  normals came out identical to what is exported. The build scripts reproduce the collection.
  That check is now a test, `python3 pipeline/blender/tests/run.py cameras` (TOOLKIT, "Tests").
- Backed up outside the worktree on 2026-12-08: `<main checkout>/backups/2026-12-08-painted-cameras/`
  (git-ignored) holds `cameras.blend`, `cameras-source.blend`, every texture and picture, the
  raw and prepared exports, and a bundle of this branch.
- Not done: an import into Roblox. Unknown until then: how Roblox compresses the textures,
  and how the painting reads under its light.

## Testing in Roblox

Ready, and waiting for the user's yes: a real import uploads each mesh and texture to the
Roblox account for good, and goes only into a separate, empty place, never an existing game.

- **Files.** `assets/roblox-ready/camera-tier-NN-v10/` (git-ignored, on this machine) holds
  for each camera `.fbx` and `.glb` with the texture inside, the texture again as `.png`, and
  a manifest. Either model file imports; they are in studs, so Scale Unit is Studs, and each
  stands on the ground at its own origin.
- **What arrives.** One MeshPart with one texture for every camera but tier 9, which arrives
  as two MeshParts in place: `CAM09v10` and `CAM09v10_Neon` (the pipe).
- **To set by hand.** On `CAM09v10_Neon`: Material Neon, its texture removed, and a colour of
  about (165, 245, 35), the green it is painted.
- **Largest mesh** 7,287 triangles (tier 8); Roblox's limit is 20,000. Textures are 1024.
- **What to look at.** Colour and vibrancy under the game's light (C63's open question);
  whether the painted light and shadow fight the game's; lit parts that are only paint
  (weakness 1); small lettering at play distance; tier 10 beside tier 9.
- The first tier 10 is kept in `assets/roblox-ready/_kept/camera-tier-10-v10-first/`.
