# Cameras, tenth version: the painted collection of ten

C62 judged the first radioactive camera "a substantial improvement" and asked for the whole
ladder in that direction, painted, each camera one mesh with one texture, with the radioactive
camera's pipe as a mesh of its own. Status: **accepted.** C63: "This is our new artistic
benchmark." C64, after tier 10's second version: "I am extremely happy with the final camera
collection." Imported into a private Roblox place (C66) and inspected there by the user (C67):
"Overall, I am extremely happy with the results. The artistic quality translates very well
into Roblox, and I consider the new production workflow a substantial success", with three
kinds of defect to correct before final approval. They were corrected, in the scripts, and
the corrected cameras published beside the first import: see "Quality pass after Roblox".
**Approved, C68:** "The camera collection is now considered artistically and technically
approved."
"The artistic direction, colours, silhouettes and overall designs are approved." Earlier
approved cameras are untouched.

Built by `pipeline/blender/builds/camera_v10_tNN.py` (geometry and painting) and
`camera_v10_tNN_art.py` (swatches and pictures), on `camera_tiers_v10.py` and
`jamnova_paint.py`. How it works: TOOLKIT, "Painting an asset down".

## The ladder

| Tier | Camera | After | Triangles | Studs (w x h x d) |
|---|---|---|---|---|
| 1 | Disposable | concept sheet | 2,437 | 1.37 x 0.91 x 0.62 |
| 2 | Compact | concept sheet | 3,047 | 1.48 x 0.96 x 0.58 |
| 3 | Bridge | concept sheet | 3,748 | 1.65 x 1.28 x 1.49 |
| 4 | Reflex | concept sheet | 4,760 | 1.78 x 1.40 x 1.61 |
| 5 | Camcorder | C61 picture (thin), designed up | 3,595 | 1.69 x 1.24 x 2.05 |
| 6 | Instant | C61 picture | 2,633 | 1.59 x 1.42 x 1.88 |
| 7 | Security | C61 picture | 3,628 | 0.89 x 1.56 x 1.97 |
| 8 | Steampunk | C61 picture | 6,829 | 1.89 x 2.00 x 1.07 |
| 9 | Radioactive | C61 picture | 6,080 + 272 (pipe) | 1.92 x 1.42 x 1.40 |
| 10 | Futuristic, second version | the sci-fi pack | 4,796 | 2.26 x 1.44 x 1.54 |

(Triangles as corrected in C67; sizes are unchanged.) Each is one mesh with one 1024 texture (painted at 2048). The one exception is tier 9's pipe,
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
- The checks above were made on the collection as accepted (C64). They compared the exports
  with the scripts and with each other; none of them looked for what only a game shows. What
  was checked after the corrections of C67 is under "Quality pass after Roblox".

## Testing in Roblox

Imported on 2026-12-08 (C66) into a new private test place, never an existing game: the ten
`.glb` files were uploaded as Model assets through Open Cloud and inserted in tier order on
labelled plinths under neutral lighting. Each arrived at exactly its manifest size, facing
the right way, not mirrored, with its texture attached; nothing needed repair. Only the Neon
settings below were applied by hand, in the place, not in the uploaded asset. These are the
cameras as accepted in C64, the ones C67 judged:

| Tier | Model asset (first import) | Texture image |
|---|---|---|
| 1 | 110657016330846 | 87979813000664 |
| 2 | 111085066237737 | 75959219604698 |
| 3 | 140723098518224 | 82031735543998 |
| 4 | 129456671343220 | 95961400933550 |
| 5 | 106842864651895 | 111420160419779 |
| 6 | 87377742579279 | 117207162494923 |
| 7 | 138567598088950 | 77472498211272 |
| 8 | 114016126023542 | 140009163705235 |
| 9 | 117333881513739 | 86071501215787 |
| 10 | 84581881394130 | 130066061411348 |

- **Files.** `assets/roblox-ready/camera-tier-NN-v10/` (git-ignored, on this machine) holds
  for each camera `.fbx` and `.glb` with the texture inside, the texture again as `.png`, and
  a manifest. Either model file imports; they are in studs, so Scale Unit is Studs, and each
  stands on the ground at its own origin.
- **What arrives.** One MeshPart with one texture for every camera but tier 9, which arrives
  as two MeshParts in place: `CAM09v10` and `CAM09v10_Neon` (the pipe).
- **To set by hand.** On `CAM09v10_Neon`: Material Neon and a colour of about (165, 245, 35),
  the green it is painted. Neon ignores the texture, so it need not be removed.
- **Largest mesh** 6,829 triangles (tier 8); Roblox's limit is 20,000. Textures are 1024.
- **What to look at.** Colour and vibrancy under the game's light (C63's open question);
  whether the painted light and shadow fight the game's; lit parts that are only paint
  (weakness 1); small lettering at play distance; tier 10 beside tier 9.
- The first tier 10 is kept in `assets/roblox-ready/_kept/camera-tier-10-v10-first/`.

## Quality pass after Roblox (C67)

The user inspected the first import in Roblox Studio and named three kinds of defect. This
was "a quality assurance and refinement pass, not a redesign": designs, colours and sizes are
as accepted. The cameras as accepted are kept in
`<main checkout>/backups/2026-12-08-painted-cameras/` and as the first import's assets above.

**What was wrong, and why.**

1. *Holes and slits, on every camera* (lens assemblies, round fitted plates, the instant
   camera's slot). Not normals, and no face was inside out. When the parts are joined, faces
   buried inside other parts are removed; a face was judged buried by its *average* light, so
   a face that showed only a little went whole: the floor of the seam round every fitted
   plate, the faces between lens rings. In Blender the wall behind showed through and it read
   as a dark line; Roblox draws nothing there. Two further gaps were authored: the plate under
   the instant camera's base did not reach the base's corners, and a bevel on the radioactive
   camera's tank spine ended exactly in the body's side.
2. *Flicker (Z-fighting), on eight cameras, worst on the security camera.* Faces of two
   different parts written to the same number, so they lie in one plane: the security
   camera's yoke bridge was exactly as wide as the cheek plates beside it. Measured in Studio:
   such faces flicker at any distance, and 0.0005 studs apart they do not.
3. *The radioactive camera's texture.* Its texel density (135 a stud) was within the
   collection's range (126 to 276; the reflex and the futuristic camera were lower) and its
   texture is the same 1024, so room was not what set it apart. What did: a wide, soft caught
   line painted on every edge of ninety parts, rivets included, with broad grime round each,
   which reads as outlines and blur at 1024; and the most parts of the ten, so the least of
   its texture was surface (36%) and the most was margins.

**Why it was not found.** Every picture was of the whole asset, where a slit is a hairline
that reads as a seam. Blender draws both sides of a face and resolves depth far more finely
than a game. The checks compared exports with scripts and with each other; nothing measured
faces in one plane, back faces in view or texel density, and nothing was seen in Roblox
before C66.

**What was changed.** In the scripts and the tools; no export was patched.

- `jamnova_paint`: a face is removed only if it cannot be seen at all, by its texels and by
  rays from its corners and edges. This closed the slits on all ten.
- `camera_tiers_v10`: a smaller margin between pieces of the unwrap (5 texels as painted),
  which with the above raised the share of each texture that is surface from 36-65% to 50-74%.
- Faces moved out of one plane, each by a few hundredths of a unit: compact (the cone behind
  the lens glass); bridge and reflex (the flash shoe's end stop; the reflex's small dial top);
  instant (the shell's underside against the name plate's pocket; the lens grip); security
  (the yoke bridge); steampunk (the key's blade against its bow; the pipe's bend); radioactive
  (the prism frame against its pocket; the frame's rivets).
- Instant: the plate under the base now covers the flat it replaces, corners included.
  Radioactive: the tank's spine runs on into the body.
- Radioactive, repainted, same swatches and pictures: caught edges narrower and fainter
  (iron 0.040 wide to 0.024; rivets and copper their own finer line), rust in crisper smaller
  blooms, grime drawn in closer. 145 texels a stud, 52% of the texture surface.

**Measured, before and after** (`bin/jamnova inspect` on the exports; back faces as a share of
everything seen from 42 directions):

| Tier | Back faces in view | Pairs of faces in one plane | Loose pieces | Texels a stud | Texture used |
|---|---|---|---|---|---|
| 1 | 0.103% to 0 | 0 | 3 to 0 | 263 to 247 | 65% to 74% |
| 2 | 0.092% to 0 | 1 to 0 | 0 | 276 to 274 | 60% to 67% |
| 3 | 0.204% to 0 | 3 to 0 | 6 to 0 | 147 to 151 | 41% to 52% |
| 4 | 0.146% to 0 | 4 to 0 | 5 to 0 | 126 to 139 | 40% to 50% |
| 5 | 0.146% to 0 | 1 to 0 | 0 | 176 to 181 | 46% to 54% |
| 6 | 0.147% to 0 | 0 | 1 to 0 | 156 to 167 | 44% to 55% |
| 7 | 0.106% to 0 | 2 to 0 | 2 to 0 | 211 to 205 | 57% to 66% |
| 8 | 0.124% to 0 | 2 to 0 | 0 | 175 to 194 | 41% to 58% |
| 9 | 0.184% to 0 | 5 to 0 | 4 to 0 | 135 to 145 | 36% to 52% |
| 10 | 0.347% to 0 | 1 to 0 | 0 | 126 to 127 | 40% to 52% |

59 findings on the ten as accepted; one on the ten as corrected, and that one is meant: the
instant camera's underside is given little texture on purpose. Looked for again from 162
directions at nearly twice the resolution: at most 0.0001% on any camera, single samples.

**Checked after.** `prep` and `check_glb` on all ten as before: triangles unchanged by `prep`,
sizes to the studs as accepted, no plane mismatched, normals within 0.11 degrees.
`python3 pipeline/blender/tests/run.py`: seven of seven files, 513 checks, with a new
`inspect` test and a new check in `paint` that fails under the old rule.
`run.py cameras`: 73 checks; each camera made again from its scripts is the stored corrected
collection exactly, and inspects clean.
One-sided pictures of each (back faces red) are in
`assets/generated/blender/camera-tiers-v10-inspect/`; none shows red. The corrected
collection is backed up in `<main checkout>/backups/2026-12-08-painted-cameras-c67/`.

**Published again**, as new assets beside the first import, in the same private place: the
corrected cameras stand on the plinths, the first import a row behind them for comparison.

| Tier | Model asset | Mesh | Texture image |
|---|---|---|---|
| 1 | 106563066011257 | 99142787612114 | 131684408595580 |
| 2 | 108257615842071 | 86463493051198 | 139702441319416 |
| 3 | 118394910483643 | 108914827285709 | 120143192418966 |
| 4 | 73187511236275 | 136869333408679 | 130556429984839 |
| 5 | 116728641282929 | 79844532365200 | 126713876410713 |
| 6 | 118019616304439 | 126357489899594 | 79417642595133 |
| 7 | 129155074220561 | 83294738110924 | 74048427029189 |
| 8 | 100817191075873 | 112292870125994 | 111802726034541 |
| 9 | 117013868098266 | 129118199839917 (body), 138225421934549 (pipe) | 89677646162403 |
| 10 | 73344432938359 | 123097104176216 | 71375299793378 |

Each arrived at exactly its size, one MeshPart (two for tier 9, the pipe set to Neon in the
place). Looked at in Studio close up (security, instant, radioactive, futuristic): no opening
at the lens assemblies or the slot, colours as accepted. Stills cannot show flicker; that the
faces are out of one plane is measured, and the user's look decides. The place is open in
Studio with these changes unsaved. Folders: `Workspace.CameraTiersV10` (corrected) and
`Workspace.CameraTiersV10_FirstImport` (7 studs behind).

**The user's verdict (C68),** after inspecting the corrected import in Studio: "extremely
happy with the results"; the collection is approved, and nothing further is to be changed.

Pictures, in `c67/`: `tier-09-views.png` (the radioactive camera repainted; the same views as
`tier-09-views.png` above, which is the camera as accepted), `inspect-tier-NN.png` (each
corrected camera drawn one side only, where a back face would be red), and `roblox-*.jpg`
(Studio captures of the corrected import: both rows, and tiers 6, 7, 9 and 10 close up).

What the tools now do about this for any asset: TOOLKIT, "What a game shows that Blender
does not".
