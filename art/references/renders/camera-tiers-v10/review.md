# Cameras, tenth version: the painted collection of ten

C62 judged the first radioactive camera "a substantial improvement" and asked for the whole
ladder in that direction, painted, each camera one mesh with one texture, with the radioactive
camera's pipe as a mesh of its own. Status: **C63: "This is our new artistic benchmark."** Nine
stand as they are, colours included, until seen in Roblox; tier 10 is to be redesigned.
Approved cameras are untouched. Nothing has been imported into Roblox.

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
| 10 | Futuristic | the sci-fi pack | 3,673 + 288 (lines of light) | 2.25 x 1.70 x 1.34 |

Each is one mesh with one 1024 texture (painted at 2048). Tier 9's pipe is `CAM09v10_Neon`,
in place beside `CAM09v10`. Tier 10's seam and lens rings are `CAM10v10_Neon`: my proposal,
not asked for. Every display, mark, sign, stripe, print and line of lettering is a picture in
the texture. No real maker's name or logo is drawn; the stripe on the instant camera is in our
own colours.

## Pictures

- `collection-1-front-as-painted.png`, `collection-2-back-as-painted.png`: all ten at one
  scale, shown exactly as painted, with no light of the viewer's.
- `collection-3-front-studio-light.png`, `collection-4-back-studio-light.png`: the same under
  the viewer's studio light, which shows form but darkens the texture to about half.
- `tier-NN-views.png`: four views of each, studio light.

Neither light is Roblox's. The board beside the references is in
`art/references/restricted/camera-collection-c61/collection-beside-references.png` (git-ignored).

## Judged by the written questions, beside the references

- **Recognised at thumbnail size?** Each by silhouette and one colour: yellow box, blue
  compact, red shoulders, black reflex, long grey camcorder, cream wedge with a stripe, visor
  on a post, dish and pipe, green lens and tank, white shell with a pink panel.
- **Does the ladder rise?** 1 to 4 rise by size, lens and controls, as the concept sheet does.
  5 to 10 rise by theme and richness. The weakest step is 4 to 5: the camcorder is a clear
  type but the plainest of the upper six, and the reflex beside it looks no poorer.
- **Is each its own construction?** Yes: moulded boxes, a two-moulding reflex, a wedge on a
  base, a visor on a jointed post, banded wood and leather, armour belts and a tank, a
  two-half shell with a seam.

## Weaknesses that remain, most serious first

1. **Lit parts are paint.** Flashes, lamps, lens glass on 9 and 10, tanks, displays: bright in
   the texture, but the game's light will shade them. Only the two Neon meshes will glow.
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
  compares by name: those eight were compared with the raw file's node renamed to match.)
- `python3 pipeline/blender/tests/run.py`: six of six test files pass, `paint` among them.
- Not done: an import into Roblox. Unknown until then: how Roblox compresses the textures,
  and how the painting reads under its light.
