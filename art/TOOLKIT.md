# JamNova toolkit

What I can build with, how to check it, and what Roblox accepts. The tools are in
`pipeline/blender/`. Each module's docstring is its reference; this page says which to reach
for and what is proven. None of the routes is required, and none replaces another.

## Routes

Choose per component, from what the component is. One asset usually mixes several.

| Route | For | With |
|---|---|---|
| Seated assembly | Manufactured hardware made of parts that sit in and on each other. Every approved asset. | `jamnova_kit` |
| Designed shell | A body whose features belong to its surface: recesses, lips, slopes, raised pads, grooves, tapers, edges treated one by one. | `jamnova_surface` |
| Subdivision with held edges | Smooth manufactured forms that keep chosen edges crisp. | `Surface.subdivide(hold=)`, `Surface.crease` |
| Sculpted form | Forms whose surface flows: grips, padding, anything grown or worn. Dense, so it is a source, not an asset. | `jamnova_organic` |
| Light mesh from a dense one | Turning a sculpt, or any heavy mesh, into something Roblox can carry, with the detail kept in a normal map (for a sculpt that is unproven in Roblox: see "Not yet tested"). | `jamnova_bake`: `reduce`, `requad`, `wrap`, `bake` |
| Painting an asset down | Hero assets (C62, the benchmark of C63): the kit's parts become one mesh with one painted texture. See below. | `jamnova_paint`: `Painter`, materials |
| A texture built by hand | Anything `Painter` does not fit: a mesh with a dense version, a normal map, a glow mask. | `jamnova_bake`: `unwrap`, `bake`, `Canvas`, `material` |
| The shared gradient atlas | Simple parts and whole families. One swatch per part, no unwrapping. | `jamnova_kit` (`tone`, `flat`, `write_atlas`) |

They join up. A `Surface` becomes a kit piece with `Surface.piece()`, so a designed shell can
carry seated kit hardware. A `Clay` takes kit solids and Surfaces as its starting volumes.
`merge` makes several static parts one mesh; a part stays apart only where
Roblox must treat it differently: it moves, is seen through, is recoloured, or is Neon.

## Painting an asset down

The kit still builds the asset as parts coloured from a swatch atlas; that is the editable
source and is kept. `jamnova_paint.Painter` makes the finished article from it: the parts are
joined, faces buried inside other parts are removed, the whole is unwrapped into one texture,
occlusion is baked, and from then on every texel knows where it lies (in the build script's own
units), which way it faces, which part it is and what colour the kit gave it. Painting is array
arithmetic on those facts. (C62; first used on `camera-tiers-v10`.)

    p = Painter(parts, "CAM09v10", swatches=atlas, size=2048, scale=2 / 3, weights={"Screen": 2.6})
    p.occlude(0.8); p.light(); p.edges(0.04, 0.4, mask=p.part("Armour_*"), wear=0.8)
    p.decal(p.part("Screen"), FK, cx, cz, w, h, "screen.png")
    main, neon = p.finish(folder, slug, out=1024, split={"Neon": ["Pipe"]})

- **Order.** Colour first (what each surface is: `vary`, `tint`, `gradient`, pictures of
  stripes and marks, `chip`), then light and shadow (`occlude`, `light`, `edges`, `sheen`), then
  what is lit: set it back to its own colour, lay its picture on, and `spill` its light onto
  what is near. A picture on a lit part goes on after the shading or it is shaded too.
- **Pictures** (lens glass, displays, signs, lettering, panel seams) are drawn outside Blender
  with Pillow and laid on with `decal` through the same drawing planes and numbers that placed
  the geometry. A display is a plain plate plus a picture. `builds/camera_v10_artlib.py` holds
  the drawing helpers the cameras share; each camera's `_art.py` writes its own.
- **Shadow has a colour.** `occlude` takes the surface towards a darker, cooler version of
  itself, and a second pass with a tint and a `mask` puts grime in iron or verdigris in copper.
  `edges(wear=)` breaks the caught line up for worn metal; leave it at 0 for new plastic.
  White needs more painted light than anything else, and a blue shadow side, or it is flat.
- **Materials.** `jamnova_paint` carries the ones the cameras proved, each a call on a mask:
  `wood`, `leather`, `brushed`, `turned`, `ribs`, `patina` (anything that gathers in hollows),
  `seam` (a panel line with no geometry), and as light `gloss`, `streaks` (reflections round a
  turned part) and `bounce` (warm light from below). They are starting points to tune by
  looking. Something new is written in the asset's own file first and moved here once a
  second asset wants it.
- **Room in the texture.** `weights` gives a part more or less of it; pictures need about 2.5.
  Paint at 2048 and write 1024 (`out=`): Roblox carries 1024, and the reduction smooths it.
- **Glow.** What is lit is painted lit and stays in the one mesh; the game's light will still
  shade it. Roblox's Neon ignores textures, so geometry agreed for Neon leaves as its own
  mesh (`split`), in place, and carries no picture: of the ten cameras, only the radioactive
  camera's pipe (C64). A glow mask (see Roblox facts) is the way to make painted parts glow
  with their pictures; `Painter` writes none yet.
- **Looking.** The viewer's studio light (`camera_tiers_v10.look`) shows a painted texture at
  about half its brightness; `light="FLAT"` shows it exactly as painted. Judge form in the
  first and colour in the second. Neither is Roblox's light.
- **Easy to get wrong.** A kit paint is handed normals at the build's scale, not unit length:
  normalise before testing `n.z`. A boolean pocket merges coplanar faces, so a colour band
  chosen by height needs a small step in the geometry or a picture. `edges` treats facets more
  than 28 degrees apart as edges: turned parts need 14 sides or more, or `edge_angle=`. A
  `lathe` profile that ends in front of the glass caps the lens. White marks go on after the
  shading, or the shadow's tint dims them.
- **Another kind of asset** needs nothing new from the tools. `Painter`, the materials, the
  order above and `finish` know nothing about cameras. What is camera-named is thin and is
  the pattern to copy for a new collection: `builds/camera_tiers_v10.py` (build one asset's
  parts, `finish` it, `export`, `look` in studio or flat light, line a collection up at one
  scale), one `_tNN.py` per asset holding its geometry and its `paint(p)`, one `_tNN_art.py`
  writing its swatches and pictures, and `camera_v10_artlib.py` for drawing (screens, glass,
  lettering, bands; only its lens and marks are the cameras'). Assets of one collection can
  be built side by side by separate agents on those shared modules; the ten cameras were.
  Glass that must be seen through, and anything Roblox recolours, leave by `split` like glow.
- **Limits.** Parts that pass through each other keep both surfaces up to where they meet:
  buried faces go, half-buried ones stay whole. Unwrapping by angle fills about a third of the
  texture on a camera of sixty parts. A face seen only through a gap narrower than the bake's
  rays find could be removed; none has been yet. Look at the finished mesh, not the source.

## Working in steps

When to write a part whole and when to find it in steps is in GUIDE, "Working". This is how
steps are taken, in the Blender that is open. (C58)

    uv run pipeline/blender/live.py --session NAME --step "block out the body" --look step.py

- **`jamnova_session.py`**: `Session`. `step` runs code as the next step and keeps it in the
  journal; a failed step leaves no trace. `undo`, `checkpoint`, `restore`. `look` and `compare`
  show the same views at one scale and mark what differs. `outside` brings in a reference to
  stand beside the work. After the journal is edited by hand, `rebuild` re-runs only from the
  first changed step: change a proportion in step 1 and the later corrections are made again.
- **Opening again.** A step finds earlier work by name. `Surface.of("Body")` gives the surface
  back as it was worked and `Clay.of("Grip")` the clay point for point; `write()` puts either
  back in place. Kit-built and imported meshes open too.
- **Alternatives** are checkpoints: name a state, try a form, name it, `restore` the first, try
  another, `compare` them a row each, and `restore` the one to keep.
- **The journal is the build script**: ordinary code in `# %%` cells, in the session's folder
  (`assets/blender/work/<name>/`, git-ignored), run by `jamnova_session.replay`. `verify`
  replays it in a clean Blender and compares geometry, normals, UVs, materials, pixels and
  each object's place, parent, collections, modifiers and properties. A finished asset's
  journal is copied to `pipeline/blender/builds/`.
- **`live.py`** sends code to the Blender on a given port; its docstring says how to start a
  second Blender beside the main one.

## Modules

- **`jamnova_kit.py`** builds every approved asset and is not changed, only added beside. Its
  defaults are the settings those assets were built with, not art direction.
- **`jamnova_surface.py`**: `Surface`. Make one (`box`, `loft`, `grid`, `from_data`) or open
  an object's (`of`), choose
  faces and edges by where they are or which way they face, then `extrude`, `inset`, `recess`,
  `protrude`, `lip`, `groove`, `loop_cut`, `slide`, `cut_plane`, `taper`, `shear`, `flatten`,
  `bevel` (chosen edges, hard or soft), `sharp`/`soft`, `carve`/`union`, `mirror`. `tag` names
  a region so it can be found again, painted, or cut along.
- **`jamnova_organic.py`**: `Clay`. Block out with `ball`, `ellipsoid`, `capsule`, `limb`; fuse;
  shape with `grab`, `inflate`, `draw`, `flatten`, `smooth`, `ridge`, `crease`, `pinch`, `noise`,
  `taper`, `bend`, `twist`; change the mass with `add`, `cut`, `slice`, `remesh`. Brushes are
  calls with numbers, so a sculpt is repeatable.
- **`jamnova_bake.py`**: `reduce` (collapse to a triangle count), `requad` (even quads),
  `wrap` (a mesh I designed, snapped onto the dense form), `deviation`; `unwrap` by angle or
  along seams, `uv_report`; `bake` normal, occlusion, curvature, colour, glow; `shading_error`
  (how far the light mesh's shading is from the dense form, with its map and without); `Canvas`
  to paint knowing where every texel lies and which named region it is in; `material`; `merge`,
  `unwrap_together`; `export_glb`, `glb_report`.
- **`jamnova_paint.py`**: `Painter`, described under "Painting an asset down": `part`, `facing`,
  `on` choose texels; `fill`, `tint`, `add`, `vary`, `gradient`, `chip`, `decal` colour them;
  `occlude`, `light`, `edges`, `sheen`, `spill` light them; `finish` writes the texture and
  returns the mesh, and any split meshes. Beside it, the material painters listed there.
- **`jamnova_workshop.py`**: the temporary scene the last three modules do their Blender work in.
  Nothing in the scene on screen is selected, activated, added or re-rendered.

## Things that are easy to get wrong

- **Surface.** Name faces before working on a shell: a name stays with its faces through every
  later cut. After an operation, choose faces again rather than keeping old handles; a loop cut
  invalidates every point handle. Faces an operation makes have no name.
- **Clay.** A brush reaches the far side of a thin form unless limited with `facing=` or
  `only=`. A designed flat is a `slice`, not a `flatten`. After heavy grabbing, `remesh`.
- **Unwrapping.** By angle needs no decisions and suits hard surfaces, but makes many pieces.
  Along seams makes few, and every piece must be able to lie flat; if not, it is an error.
- **Baking.** `reach` is how far the dense surface may lie from the light one: too small bakes
  detail flat, too large picks up the far side of thin parts. A mesh with no dense version can
  still bake occlusion and curvature from itself; its colour and glow are painted.
- **What a normal map is asked to do.** Adding detail to a mesh whose own shading is already
  right (flat faces, hard edges) is the safe use. Correcting a much lighter smooth mesh works
  only if the renderer builds its tangents exactly as the bake did; `shading_error` without the
  map says how much correcting there is. In Roblox that second use is unproven: see below.
- **Counts.** Triangles are read (`bake.triangles`, `Surface.triangles`, `Clay.check`), never
  estimated.
- **Steps.** A step may use only what the journal's own steps make; what was in the file
  before will not be there on replay, and `verify` says so. Change the file only in steps:
  anything else is refused at the next one. Keep a surface in a name while reading its `bm`
  (`Surface.of(x).bm.verts` frees the mesh under the loop and Blender crashes). An object that
  another tool changed after it was written opens as the mesh now is.

## Tests

    python3 pipeline/blender/tests/run.py                  all six, in background Blender
    python3 pipeline/blender/tests/run.py surface bake     only these
    python3 pipeline/blender/tests/run.py --out DIR        also save each test's pieces
    python3 pipeline/blender/tests/run.py cameras          the slow check of the painted cameras (below)

| Test | Proves |
|---|---|
| `surface` | Every Surface operation, by measured volume, counts and shading; one housing that uses them together. |
| `organic` | Fusing, each brush, symmetry, cuts, and a sculpted grip, by volume and position. |
| `bake` | Reduction, quads, wrapping, UV quality, each bake (the normal map is decoded and compared with the dense form's true surface), `shading_error`, painting, glow, merging, export; that the scene on screen is left exactly as it was. |
| `paint` | Painting down, on four boxes: which buried faces go, what each texel starts as and where it lies, where a projected picture lands, where shadow, caught edges and spilled light fall, the split mesh, the written texture, the export. Each material: that it changes what it is given and nothing else, and does what it says (grain along its axis, patina only in hollows, a seam's dark and light lines). |
| `reproduce` | The kit's self-test, then every approved build script is run and each asset compared, point for point, with the export stored when it was approved. |
| `session` | Surfaces and clay opened again and written back in place. Steps: failure without trace, undo, checkpoints, alternatives, a file changed outside a step, an edited journal. That a journal replayed in a clean Blender reproduces geometry, materials, images and object state, and that `verify` says so when it does not. Pictures, and that the scene on screen is left alone. |
| `cameras` (slow; only when named) | The ten painted cameras, made again from their scripts, are the stored collection exactly: atlases, pictures, finished textures, geometry, normals, UVs, and one mesh each but for tier 9's pipe. |

The painted cameras have a check of their own, `cameras`, kept out of the ordinary run because
it takes about a minute a camera. It runs only when named, and is for after a change to
`jamnova_paint`, `jamnova_bake`, the kit, or anything the cameras' scripts import:

    python3 pipeline/blender/tests/run.py cameras                       all ten
    JAMNOVA_CAMERAS_ONLY=9,10 python3 pipeline/blender/tests/run.py cameras

It makes each camera again from its scripts alone (art script, build, paint, export) in a
temporary folder and compares every picture and the finished texture pixel for pixel, and the
export point for point, with what was stored when the collection was accepted. The stored
collection is git-ignored: it is this checkout's `assets/`, or the folder named by
`JAMNOVA_CAMERAS` (the backup, `<main checkout>/backups/2026-12-08-painted-cameras`). It needs
`uv`, to run the art scripts with Pillow.

Run them after any change under `pipeline/blender/`. `reproduce` needs the stored exports,
which are git-ignored and exist in the main checkout; it finds them from a worktree and writes
nothing there. Once a worktree holds exports of its own, name the store:
`JAMNOVA_STORED=/path/to/main python3 pipeline/blender/tests/run.py`. Nine assets of the first desk set match their stored exports in points and UVs
but not in normals: they were exported before the kit's normals last changed, on 5 December
2026. The test records this and allows only that.

Other checks: `scripts/check_glb.py <final> <raw>` on an export; `bin/jamnova prep`, `qa` and
`measure` as described in `docs/WORKFLOW.md`. What `measure` and the kit's `audit` report is
evidence to look at, never a target.

## Roblox facts

From Roblox's documentation, and from looking at the test pieces in an empty, unsaved place,
both on 7 December 2026. The pieces were built there in memory (EditableMesh, EditableImage),
which uploads nothing and is not an import. Captures:
`art/references/renders/toolkit-tests/`.

- A mesh may have up to 20,000 triangles. `prep` reduces to 10,000 unless told otherwise.
- One material and one UV set per mesh. A part that needs its own colour, transparency or
  light is its own mesh.
- A SurfaceAppearance carries colour, normal, roughness, metalness, and an emissive mask. There
  is no occlusion slot: multiply it into the colour (`shade`).
- Normal maps are tangent space, OpenGL convention, MikkTSpace basis: what `bake` writes. Seen:
  a baked bump reads as a bump and a dent as a dent, and with green flipped they do not.
- Seen: detail baked onto a mesh with flat faces and hard edges (a bevel on a cube) is clean.
- Seen: glow is the colour texture under the mask, times the tint and the strength. A red tint
  nearly put out a screen painted dark blue. So the glowing area is painted in its glow colour
  in the colour texture; the mask is one channel, with one tint for the mesh. The place had no
  bloom, and glow there is a brighter surface with no halo.
- Seen: a painted colour texture looks as painted.
- Textures may be up to 4096 pixels; `prep` clamps to 1024 unless told otherwise.
- A real import uploads the mesh and its images to the Roblox account for good. It needs the
  user's yes and an upload folder approved in Studio, and goes only into a separate place.

## Not yet tested

- **A real import into Roblox.** Everything seen there was built in memory. Unknown: whether
  the importer keeps the tangents `export_glb` writes or makes its own (`prep` exports none);
  how Roblox compresses the maps; phones and low graphics settings; whether `prep` handles an
  asset with a normal or roughness map (it handles a painted colour texture: the ten cameras).
- **A normal map carrying a sculpt on a much lighter smooth mesh, in Roblox.** Built in memory
  it failed: the lighter grips (1,400 to 4,000 triangles) and a smooth cube showed blotches and
  gradients with their maps that the same meshes do not show without. Roblox documents the
  basis `bake` uses, so this may belong to in-memory meshes only; an import will tell. Until
  then a sculpted part goes to Roblox as a moderately light mesh with no normal map: the test
  grip at 4,000 triangles kept the sculpt's form there, without its fine grain.
- **Working in steps on a real asset.** Used on one small test prop and on three reflex
  camera shells (`art/references/renders/reflex-shells/`), which were rejected for their
  design, not their making (C60). The painted cameras were written whole. So whether steps
  improve a hero asset is still not shown. A session's state does not include curves,
  text, armatures, lights or the world; a file a step writes to disk is not taken back;
  Blender's own undo is outside it.
- **Art.** Painting down has made ten cameras (`camera-tiers-v10`), the user's benchmark
  (C63, accepted C64), and nothing else yet: PCs, desks and other equipment are untried with
  it. The other
  routes' test pieces are technical, and no hero asset has been made by them. Sculpting by
  numbers is the least proven: it made a believable grip, and nothing more demanding.
- **A painted asset in Roblox.** The cameras' textures have been seen only in Blender. Lit
  parts are paint and will be shaded by the game's light; `Painter` writes no glow mask yet.
- **Not built:** the Roblox form of glow (a one-channel mask, with the glow colour painted into
  the colour texture); roughness and metalness maps (`material` takes one value for each);
  baking with a cage; levels of detail; rigging.
- **Not exercised:** baking colour from a dense form that itself has textures; painting across
  several objects that share one texture; `requad` on forms with hard edges; textures of 4096;
  sculpts beyond a few tens of thousands of faces; any machine but this Mac, Blender 5.3.
