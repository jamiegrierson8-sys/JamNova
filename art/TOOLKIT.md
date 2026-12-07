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
| Light mesh from a dense one | Turning a sculpt, or any heavy mesh, into something Roblox can carry, with the detail kept in a normal map. | `jamnova_bake`: `reduce`, `requad`, `wrap`, `bake` |
| The asset's own texture | Hero assets: unwrapped UVs, painted colour, baked shading, a glow mask. | `jamnova_bake`: `unwrap`, `bake`, `Canvas`, `material` |
| The shared gradient atlas | Simple parts and whole families. One swatch per part, no unwrapping. | `jamnova_kit` (`tone`, `flat`, `write_atlas`) |

They join up. A `Surface` becomes a kit piece with `Surface.piece()`, so a designed shell can
carry seated kit hardware. A `Clay` takes kit solids and Surfaces as its starting volumes.
`merge` makes several static parts one mesh; keep apart what moves, what is glass, and what
Roblox must recolour or light on its own.

## Modules

- **`jamnova_kit.py`** builds every approved asset and is not changed, only added beside. Its
  defaults are the settings those assets were built with, not art direction.
- **`jamnova_surface.py`**: `Surface`. Make one (`box`, `loft`, `grid`, `from_data`), choose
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
- **`jamnova_workshop.py`**: the temporary scene the last two modules do their Blender work in.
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
  right (flat faces, hard edges) is safe anywhere. Correcting a much lighter smooth mesh works
  only if the renderer builds its tangents exactly as the bake did; `shading_error` without the
  map says how much correcting there is. In Roblox that second use is unproven: see below.
- **Counts.** Triangles are read (`bake.triangles`, `Surface.triangles`, `Clay.check`), never
  estimated.

## Tests

    python3 pipeline/blender/tests/run.py                  all four, in background Blender
    python3 pipeline/blender/tests/run.py surface bake     only these
    python3 pipeline/blender/tests/run.py --out DIR        also save each test's pieces

| Test | Proves |
|---|---|
| `surface` | Every Surface operation, by measured volume, counts and shading; one housing that uses them together. |
| `organic` | Fusing, each brush, symmetry, cuts, and a sculpted grip, by volume and position. |
| `bake` | Reduction, quads, wrapping, UV quality, each bake (the normal map is decoded and compared with the dense form's true surface), `shading_error`, painting, glow, merging, export; that the scene on screen is left exactly as it was. |
| `reproduce` | The kit's self-test, then every approved build script is run and each asset compared, point for point, with the export stored when it was approved. |

Run them after any change under `pipeline/blender/`. `reproduce` needs the stored exports,
which are git-ignored and exist in the main checkout; it finds them from a worktree and writes
nothing there. Nine assets of the first desk set match their stored exports in points and UVs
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
  asset that carries its own maps.
- **A normal map carrying a sculpt on a much lighter smooth mesh, in Roblox.** Built in memory
  it failed: the lighter grips (1,400 to 4,000 triangles) and a smooth cube showed blotches and
  gradients with their maps that the same meshes do not show without. Roblox documents the
  basis `bake` uses, so this may belong to in-memory meshes only; an import will tell. Until
  then a sculpted part goes to Roblox as a moderately light mesh with no normal map: the test
  grip at 4,000 triangles kept the sculpt's form there, without its fine grain.
- **Art.** The test pieces are technical. No hero asset has been made by these routes. Sculpting
  by numbers is the least proven: it made a believable grip, and nothing more demanding.
- **Not built:** the Roblox form of glow (a one-channel mask, with the glow colour painted into
  the colour texture); roughness and metalness maps (`material` takes one value for each);
  baking with a cage; levels of detail; rigging.
- **Not exercised:** baking colour from a dense form that itself has textures; painting across
  several objects that share one texture; `requad` on forms with hard edges; textures of 4096;
  sculpts beyond a few tens of thousands of faces; any machine but this Mac, Blender 5.3.
