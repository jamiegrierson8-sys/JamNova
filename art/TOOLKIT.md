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
  looking. `jamnova_material` (Modules) adds painters that know their density and a light
  that shifts hue: on wood, cloth and strong colour, `M.ramp` takes the place of `light`
  (the C93 heroes). Something new is written in the asset's own file first and moved here once a
  second asset wants it.
- **Room in the texture.** `weights` gives a part more or less of it; pictures need about 2.5.
  Paint at 2048 and write 1024 (`out=`): Roblox carries 1024, and the reduction smooths it.
- **Glow.** What is lit is painted lit and stays in the one mesh; the game's light will still
  shade it. Geometry agreed for Neon leaves as its own mesh (`split`), in place, and carries
  no picture: in Studio it is given Material Neon, a plain colour and no texture (see Roblox
  facts). Of the ten cameras, only the radioactive camera's pipe (C64); on the PCs, the light
  lines, fan rings and lit tubes. A glow mask (see Roblox facts) is the way to make painted
  parts glow with their pictures; `Painter` writes none yet.
- **Glass.** A part that will be see-through in the game is named in `clear=`: it hides
  nothing while buried faces are found and casts no painted shadow, so what stands behind it
  is whole and lit as if the pane were not there. It leaves by `split`, keeps its place in the
  one texture (a dark tint, a few streaks of reflection: `pc_tiers_v3.glass`) and is given
  Transparency in Studio. Draw it one-sided (`pc_tiers_v3.pane`, `sheet`).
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
  The PCs were the second collection made this way (`builds/pc_tiers_v3.py`, `pc_v3_parts.py`
  for what PCs share, `pc_v3_artlib.py`, `pc_v3_collect.py`): the tools gained only `clear=`.
  Anything Roblox recolours leaves by `split` like glow and glass.
  What made the PC run quick: three unlike tiers first as a checkpoint, taken as far as Studio,
  so that the shared parts and the Roblox settings were settled before the other seven were
  built side by side, each agent kept to its own two files. Pictures made at once by several
  agents need a scratch folder each (`shots` has one per asset). The agents reported four
  quirks in the shared modules, worked round and not looked into (C71: no further changes):
  `K.rrect` tilts flat sides slightly, `K.lit` resets an unlit `FanDisc` to its base colour,
  `Body.line` draws its strip 0.04 narrower than asked, `K.Frame` does not square `up`.
  The desks were the third, approved in C73 (`builds/desk_tiers_v3.py`, `desk_v3_parts.py` for the monitor,
  keyboard, mouse and mat they share, `desk_v3_artlib.py`, `desk_v3_collect.py`; C72), and the
  first asset too large for one texture: a setup is 6 to 15 studs across. Each is finished as
  two painted meshes with a 1024 texture each, the furniture and the equipment (parts named
  `G_...`). `finish` runs the Painter twice over the whole setup, the other half given a
  weight of 0.04 and dropped by `split`, so that contact shadows and the removal of hidden
  faces still see everything. What that run taught about a large asset:
  texture, not triangles, is what runs out (the largest desks are at 25 to 45 texels a stud
  typical, with tops, screens and keys held at 60 to 100 by `WEIGHTS`), and a face that shows
  any sliver is kept whole, so the underside of a top or the back of a wall can take a quarter
  of a texture. Make such a surface a part of its own with a low weight, or cut it back until
  its buried middle goes. The inspection's gap is 1/1500 of the asset's size, so on a 15 stud
  desk a plate less than 0.011 proud of what it sits on counts as in its plane: the shared
  parts stand 0.016 off. `jp.brushed` and `jp.leather` draw cells of 0.03 studs, which turn to
  blotches below about 60 texels a stud. Wood at furniture scale wants far calmer grain than a
  camera's (`D.wood`), and painted edge highlights are kept faint (`D.shade`: C72 found the
  PCs' occasionally too prominent). A desk that means pieces to float (embers; what hangs on
  a pane, once the pane is taken away) says how many (`FLOATING`, `FLOATING_BARE`).
  The run itself: tier 1 first as far as Studio, then nine builders at once, each given the
  brief kept in `references/renders/desk-tiers-v3/builders-brief.md` and working with
  `builds/desk_v3_run.py` (one desk: parts, a fast or full paint, pictures, inspection); then
  all ten seen side by side at one scale, the weak one sent back, and only then
  `desk_v3_collect.py`, `prep`, the upload and Studio.
- **Limits.** Parts that pass through each other keep both surfaces up to where they meet. A
  face is removed only if it cannot be seen at all, asked twice: no texel of it is lit, and no
  ray from just inside its corners and edges gets out. One that shows as little as the floor
  of a seam round a fitted plate stays whole. (Judged by its average light, as it first was,
  such faces went, and Roblox showed the slits: C67.) Unwrapping by angle fills about half
  the texture, and every piece costs a margin: the cameras run from 250 texels a stud (twelve
  parts) to 130 (sixty), so an asset of many small parts is the one to watch for softness.
  Look at the finished mesh, not the source.

## What a game shows that Blender does not

Blender draws both sides of every face and has depth precision to spare. Roblox draws one side
and has neither. Three kinds of defect passed every picture and every check we had, and were
first seen in Roblox on the accepted cameras (C67). `jamnova_inspect` measures them on any
finished mesh, whatever the asset:

    r = ji.inspect(objects, texture=1024); print(ji.text(r))      in a build
    bin/jamnova inspect SLUG|FILE|DIR --pictures DIR                 on an export

| Check | Finds | In Roblox it is |
|---|---|---|
| `overlaps` | Faces of different pieces that face the same way, lie parallel and are closer than 1/1500 of the asset's size. | Flicker (Z-fighting), at any distance when they share a plane. |
| `exposed` | Back faces seen from outside, looking from 42 directions. | A hole: nothing is drawn there. |
| `texels` | Texels per unit for each piece, and how much of the texture is used. | Softness, on the pieces given least. |
| `floating` | Pieces that touch nothing. | Debris, or a part that missed its seat. |

It reports figures and places, and `inspect` lists what exceeds the tolerances it is given.
A finding is a place to look, never a verdict: an asset may want an open back, an underside
may be given little texture on purpose (the instant camera's is), and tolerances are
arguments, not law. What makes them:

- **Faces in one plane** come from two parts authored to the same number: a bridge as wide as
  the plates beside it, a pocket wall at the height of the shell's underside. Move one clear
  or let it pass through; a few thousandths of the asset's size is enough.
- **Holes** on a painted asset were all faces removed as buried that were not quite (above),
  never normals. An edge that ends exactly on another part's surface, such as a bevel that
  starts in the neighbour's plane, leaves a hairline: run the part on into its neighbour.
- **Softness** is first too much painted on, then too little room. Caught edges and grime on
  every one of ninety small parts read as outlines and as blur at 1024; narrower, fainter
  lines made the radioactive camera clearer with the same texture. Check the density figure
  before reaching for a larger texture.

Numbers do not finish the job. The order of looking, for any asset going to Roblox:

1. `inspect`, and read every finding.
2. `ji.picture` (or `--pictures`): the asset drawn one side only, back faces red, findings
   dotted. Look close (`centre=`, `radius=`) wherever parts fit into one another: lens
   assemblies, seated plates, slots. A slit narrower than the sampling shows only here or with
   more `views` and `resolution`.
3. A test copy in the isolated Roblox place, from about 3 studs and about 40, moving round it:
   flicker shows only in motion, and whether painted detail reads as texture or as noise is
   judged only there. An asset is not finished before this.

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
- **`jamnova_soft.py`** (C93): soft forms from low cages, returned as Surfaces.
  - `pillow` is a cushion, boxed or not, with `rounding`, `crown`, `belly` and a held `seam`;
    it also returns its seam lines, for piping.
  - `sweep` carries a section along a path. `shape(i, s, j, a, b)` moves section points for
    channels, flutes or a lip; `ends` is round or flat.
  - `shell(fn, nu, nv, thickness)` thickens a parametric sheet (a shell, a fan).
  - Also `plan_rect`, `plan_round`, `plan_d`, `spline`, `circle` and `frames`.
  - Not to be confused with `jamnova_forms.py`, the older route the form studies and the fifth
    to eighth cameras import.
- **`jamnova_lean.py`** (C97): economical topology, beside the kit and `jamnova_soft`:
  `sweep`/`loft` keep only the rings a path needs, `dissolve_loops` and `merge_flats` (or
  both, `lean`) take a built form's spare rows, `soft_chamfer` and `soft_piece` give a rolled
  edge on one facet. When each is right: "Economical topology", below.
- **`jamnova_topo.py`** (C96, C97): where a mesh's geometry goes, to consider; reads only.
  `bin/jamnova topo FILE|SLUG` on exports, `--module M` on a build's parts.
- **`jamnova_material.py`** (C93): painters beside `jamnova_paint`, each a call on the
  Painter's arrays and a mask.
  - `density`, `legible`, `drawable`: what can be drawn at a part's texels a stud.
  - `ramp`: a key light that shifts hue as well as value. Set `warm` and `cool` per colour
    family: a warm target turns turquoise mint.
  - `carved`: drawn grain along any field. `breaks` sets how often lines stop; `lip` is near 0
    for a smooth finish and high for rustic.
  - `cathedral`: the flat-sawn arch figure, book-matched with `offset`.
  - `fabric` (velvet, linen and others) and `crease`.
  - `convexity`: how sharply the form turns, per texel, skipping hard edges.
  - `sheen`: cloth's light along its turns.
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
- **`jamnova_inspect.py`**: `inspect`, `overlaps`, `exposed`, `texels`, `floating`, `picture`,
  `owners` (which source parts a place belongs to): "What a game shows that Blender does not".
  It reads meshes and changes nothing. `inspect_models.py` runs it on files.
- **`jamnova_workshop.py`**: the temporary scene the last three modules do their Blender work in.
  Nothing in the scene on screen is selected, activated, added or re-rendered.

## Economical topology

Geometry earns its place by serving the outline, the light, a material or colour boundary, a
deformation, or a technical need (a cut that lets the painter drop a buried face, a ring a
taper needs). Anything else is spare, and spare rows are best never made. None of this is a
budget: a form that needs density gets it. (C96, C97; the evidence, with pictures:
`art/research/topology-c96.md`)

**Seeing it.** On the wire, look for rows that cross a surface in a direction it does not curve
(a seat curved front to back, gridded side to side), rings along a straight run of a tube or a
sweep, a grid on a face that stays flat, and rows doubled by smoothing where the form is
gentle. Then look for the rows that hold something: a support loop beside a turn keeps its
gradient there (remove it and the shading of the whole face drifts: the tub chair's shell went
dark when one went), and a cut may serve the painter. `bin/jamnova topo --module M` lists each
part's flats and dissolvable loops; it is a list of places to look, never of faults.

| Move | What it does | Right for | Prefer something else when |
|---|---|---|---|
| `L.sweep(path, section, ..., tolerance=None)` | a ring only where the path, a taper or `shape` bends the surface by more than the tolerance; the kept rings are the full sweep's own | welts, piping, rails, cables, trims: anything swept along runs and bends (half the triangles on a seat's piping) | the section must carry texture evenly along a long straight run (painting wants rings there); then `jamnova_soft.sweep` |
| `L.loft(rings, ...)` | the same choice for any loft | lathe-like or lofted parts with many profile rows | — |
| `L.lean(surface)` = `dissolve_loops` then `merge_flats` | removes whole edge loops, then merges flat regions, each tried and kept only if the part stays within the tolerance of its original form *and* within `angle` degrees of its shading, as the build will shade it | cushions, pads, mouldings, pillows, anything smoothed by subdivision: chair 5's seat pad 3,008 → 1,516 triangles, the whole chair −22%, no visible change | the part deforms or will be sculpted (it wants even quads); a flat must carry even texels (leave `flats=False`); the part is hard-surface from the kit (it is lean already: nothing to take) |
| `L.dissolve_loops(s, keep=...)` | loops only; `keep(edge)` protects loops with a purpose | when the flats must stay gridded | — |
| `L.merge_flats(s)` | a flat region as one face, where the shading allows | static flat backs and undersides | painted or baked flats, which want even triangles |
| `L.soft_chamfer(bm, w, where, hold=None)` + `L.soft_piece(bm)` | one chamfer facet left soft: weighted normals carry a rolled edge, corners over 60° stay hard; splits no vertices | the packs' rounded prop: a rolled rim, a soft block, a pillar, a stone (a quarter fewer triangles and a third fewer vertices than a 2-segment bevel) | a machined edge (the kit's `chamfer`: a crisp line of light); a true round seen close in silhouette (the kit's `bevel`, more segments) |

**What to know.**
- `angle` (default 4°) is how far the shading may move anywhere on the part. At 4° no picture
  we made changed visibly; 2° keeps more; wider opens more and must be judged by looking. The
  tolerance (default half a pixel at 3 studs, `L.seen()`) is the same for the outline.
- Merging a flat after the normals are made, or without the shading check, is not safe: on a
  ruled shell each strip is flat, and merged it becomes slivers whose weighted normals drift
  (C97, the tub chair). The checks in `lean` exist for that; do not bypass them.
- A large flat beside a soft chamfer is cut into fans at export, and a vertex that keeps only a
  sliver of it leans with the chamfer: a soft smudge by a corner. `hold=` sets a flat ring that
  keeps the lean at the edge.
- Making a cage coarser changes the form (the seat pad's bolsters softened); reduce after
  smoothing, or build a leaner cage on purpose and judge it as a new design.
- Run it before normals are made (on the Surface or bmesh, before `c.soft` / `kit.to_mesh`).
  `lean` is greedy: two builds of the same form in a different face order can keep different
  loops. Both stay within the tolerance.
- **Vertices are the hard-surface cost.** A painted hard-surface asset stores about two GLB
  vertices per position, because hard edges and UV seams split them. That is the price of crisp
  edges, not waste; a soft chamfer is one way to spend less where an edge may be soft.
- In Roblox the normals stored in the file are what is drawn, hard edges and weighted
  normals included ("Roblox facts", C97), so what `lean` and the soft chamfer keep in Blender
  holds there.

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
- **A new module's name.** Check that it is free (`ls pipeline/blender`) before writing it.
  Writing replaces a file without a word: a C93 module first went over `jamnova_forms.py`,
  which judged cameras import, and was caught and restored.
- **Caps on smooth parts.** A flat end cap on a smooth-shaded part streaks the faces round
  it. Mark the cap's edges sharp, or make the end a flat panel with piping round it.
- **Splines on what is already smooth.** A seam taken from a subdivided cushion is smooth
  already. Splining it again doubled a welt's triangles for nothing; take every third point
  instead.
- **Counts.** Triangles are read (`bake.triangles`, `Surface.triangles`, `Clay.check`), never
  estimated.
- **Steps.** A step may use only what the journal's own steps make; what was in the file
  before will not be there on replay, and `verify` says so. Change the file only in steps:
  anything else is refused at the next one. Keep a surface in a name while reading its `bm`
  (`Surface.of(x).bm.verts` frees the mesh under the loop and Blender crashes). An object that
  another tool changed after it was written opens as the mesh now is.

## Building and the production tools

`bin/jamnova build MODULE ... [--source|--fast] [--inspect --with --open --cut --studio]` builds
`props_v1` assets incrementally: each module's stamp is a hash of its own file, every local
module it imports, its art script and that script's imports, the Blender version and the flags.
Up-to-date modules are skipped, stale ones run four at a time (`--jobs`), the art script runs
only when it changed, the full log goes to `assets/generated/build-logs/`, and a few lines per
asset are printed. `--status` says what would run and why; `--verify DIR` compares the GLB and
manifest byte for byte with another checkout's (builds are deterministic, so this is a
reproducibility check). State is per module in `assets/generated/build-state/`, written only on
success, so an interrupted run resumes by running the same command.
Painted builds keep their packed UVs in `assets/generated/uv-cache/` (`jamnova_paint`, C80):
packing by true outline is most of a painted build's time, and the same surface always packs the
same way. The key is everything the UVs depend on (vertex positions after `weights`, every face
as its cycle of vertices, hidden faces, seams, angle, margin, the Blender build and the source of
the unwrapping code), so any change is a new key and a stale entry is never used; outputs are
identical with the cache on or off (`tests/test_uvcache.py`, and the chairs byte for byte).
`JAMNOVA_UV_CACHE=off` turns it off; `=DIR` keeps it elsewhere; deleting the folder is always safe.
`bin/jamnova context FAMILY|MODULE` prints what a builder needs (contract, API card read from
the code, standards, examples). `bin/jamnova cost SESSION.jsonl` measures what a session cost.
How a production uses them: [PRODUCTION.md](PRODUCTION.md).

## Tests

    python3 pipeline/blender/tests/run.py                  all in background Blender, then `tools`
    python3 pipeline/blender/tests/run.py tools            the production tools only (plain Python, a second)
    python3 pipeline/blender/tests/run.py surface bake     only these
    python3 pipeline/blender/tests/run.py --out DIR        also save each test's pieces
    python3 pipeline/blender/tests/run.py cameras          the slow check of the painted cameras (below)

| Test | Proves |
|---|---|
| `surface` | Every Surface operation, by measured volume, counts and shading; one housing that uses them together. |
| `organic` | Fusing, each brush, symmetry, cuts, and a sculpted grip, by volume and position. |
| `bake` | Reduction, quads, wrapping, UV quality, each bake (the normal map is decoded and compared with the dense form's true surface), `shading_error`, painting, glow, merging, export; that the scene on screen is left exactly as it was. |
| `paint` | Painting down, on four boxes: which buried faces go (and that a face showing only down a seam stays whole), what each texel starts as and where it lies, where a projected picture lands, where shadow, caught edges and spilled light fall, that a part named as see-through hides and shadows nothing, the split mesh, the written texture, the export. Each material: that it changes what it is given and nothing else, and does what it says (grain along its axis, patina only in hollows, a seam's dark and light lines). |
| `inspect` | Each defect made on purpose with boxes and found: tops in one plane or a hair apart (and not those clear of each other, crossing at an angle or back to back), an open box and a face turned inside out (and not a closed box), thin texture by the figure, a part in the air (and not one a hair off its seat); the one-sided picture shows an opening red. |
| `soft` | Each soft form, by measured fact: closed and facing out, where it lies, what it holds and costs, a seam held, a crown raised, a side pinched, a belly swelling at the middle and not at the seams, an end domed, a section kept upright or tapered. |
| `material` | Density read from neighbouring texels (half at half the size); a mark too thin is widened or left out, never blotched. A light that moves shade away from yellow (yellow to orange, cyan to blue) and leaves grey grey. Each painter changes what it is given and nothing else: grain along its field, broader and fainter on a thinner texture; a cathedral's arches; a crease dark along its line, fading at its ends; convexity near 1/r on a ball and a roll and 0 on a flat face; sheen that lights turning forms and leaves flat ones. |
| `lean` | Economical topology (`jamnova_lean`, `jamnova_topo`): a sweep keeps two rings on a straight run, more on a taper and its domed ends, and stays within tolerance; loops are found whole; a straight bar sheds its rows and a smoothed cube keeps its rounded corners within tolerance; support loops that hold a gradient stay; `keep` protects loops; a gridded box with hard corners merges to six faces; a soft chamfer costs the machined chamfer's triangles with fewer GLB vertices, keeps its corners hard, and with `hold` leaves its flat exactly flat; the inspection's GLB counts are a cube's 24 and 12, and its report says it gives no verdicts. |
| `reproduce` | The kit's self-test, then every approved build script is run and each asset compared, point for point, with the export stored when it was approved. |
| `session` | Surfaces and clay opened again and written back in place. Steps: failure without trace, undo, checkpoints, alternatives, a file changed outside a step, an edited journal. That a journal replayed in a clean Blender reproduces geometry, materials, images and object state, and that `verify` says so when it does not. Pictures, and that the scene on screen is left alone. |
| `uvcache` | The unwrap cache changes nothing: the same asset painted in fresh Blender processes with the cache off, empty and filled gives the same UV for every corner, the same UV report, faces removed, texture and GLB, and the filled run really is served from the cache; a moved vertex, another margin or angle, a hidden face, weights or a moved part each make a new key; an unreadable or mismatched entry is a miss, never used. The other tests run with the cache off, so they unwrap and pack for real. |
| `tools` | The production tools outside Blender (`pipeline/tools/tests`): `session_cost` counts a streamed request once and prices main thread and sub-agents apart; `jn_build` follows imports through local modules (and `H.module("name")`), goes stale when anything in a module's closure or its art script changes and only then, and when an output is missing; `context_pack` resolves every helper `props_v1` re-exports, so the API card cannot drift from the code. |
| `cameras` (slow; only when named) | The ten painted cameras, made again from their scripts, are the stored collection exactly: atlases, pictures, finished textures, geometry, normals, UVs, and one mesh each but for tier 9's pipe. Each is then inspected and must show no defect. |

The painted cameras have a check of their own, `cameras`, kept out of the ordinary run because
it takes about a minute a camera. It runs only when named, and is for after a change to
`jamnova_paint`, `jamnova_bake`, the kit, or anything the cameras' scripts import:

    python3 pipeline/blender/tests/run.py cameras                       all ten
    JAMNOVA_CAMERAS_ONLY=9,10 python3 pipeline/blender/tests/run.py cameras

It makes each camera again from its scripts alone (art script, build, paint, export) in a
temporary folder and compares every picture and the finished texture pixel for pixel, and the
export point for point, with what is stored; then it inspects each and allows no finding
but thin texture a camera's own script asked for. The stored collection is git-ignored: it
is this checkout's `assets/`, or the folder named by `JAMNOVA_CAMERAS` (the backup,
`<main checkout>/backups/2026-12-08-painted-cameras-c67`). The backup beside it without
`-c67` is the collection as accepted before it was seen in Roblox; the scripts no longer
make that one, on purpose. To store a collection again after a deliberate change:
`builds/camera_v10_collect.py`. It needs `uv`, to run the art scripts with Pillow.

Run them after any change under `pipeline/blender/`. `reproduce` needs the stored exports,
which are git-ignored and exist in the main checkout; it finds them from a worktree and writes
nothing there. Once a worktree holds exports of its own, name the store:
`JAMNOVA_STORED=/path/to/main python3 pipeline/blender/tests/run.py`. Nine assets of the first desk set match their stored exports in points and UVs
but not in normals: they were exported before the kit's normals last changed, on 5 December
2026. The test records this and allows only that.

Other checks: `scripts/check_glb.py <final> <raw>` on an export; `bin/jamnova inspect` on an
export (above); `bin/jamnova prep`, `qa` and `measure` as described in `docs/WORKFLOW.md`. What `measure` and the kit's `audit` report is
evidence to look at, never a target.

## Roblox facts

From Roblox's documentation and from test pieces built in memory in an empty, unsaved place
(EditableMesh, EditableImage; 7 December 2026; captures in
`art/references/renders/toolkit-tests/`), and from the real import of the ten painted cameras
into a private test place the next day (C66), which the user then inspected (C67).

- **Roblox draws the normals stored in the file; it does not make its own** (C97, a real
  import, place 76060754118731, model 71715947629907). Three identical flat grids with true,
  tilted and domed normals: the domed one shades like a cushion, near and at 40 studs. So
  weighted normals, hard edges kept by `sharp`, a soft chamfer's roll and a lean soft part
  look as they do in Blender: the machined chamfer kept its line, the soft chamfer and the
  bevel their roll, the lean seat pad and welt matched the existing ones.
  The default Plastic material lays a grain over the light that hides fine shading; judge
  shading on SmoothPlastic or a painted texture. Captures:
  `art/references/renders/topology-c96/roblox/`.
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
- Imported: a painted colour texture looks as painted. "The artistic quality translates very
  well into Roblox." (C67)
- Imported: a GLB in studs arrives as MeshParts at exactly its size, each object a MeshPart,
  with the texture as its `TextureID`. Uploading a GLB makes a Model, a Mesh and an Image
  asset. A GLB of two painted meshes with a texture each (the desks, C72) arrives as two
  MeshParts, each with its own `TextureID`.
- Tried (tier 5 PC, C70): a Neon MeshPart that keeps its texture shows the texture and looks
  no different from plastic; with the texture removed and a plain colour it glows. A textured
  MeshPart given Transparency keeps its painting, faded with it (SmoothPlastic; Glass looks
  whiter): a painted pane at 0.7 reads as glass with what is behind it clear.
  Seen once (tier 10 desk, C72): a Neon mesh whose texture was removed in the same script that
  had just inserted it drew nearly black, as if the texture were still bound. Setting the
  texture again, waiting and removing it put it right. Look at every glowing mesh after
  setting it.
- Tried (gaming chair, C74): a painted multicoloured light can glow in its own colours. The
  light mesh keeps its texture; a SurfaceAppearance on it takes the texture as `ColorMap` and
  a glow mask in the same layout (uploaded as a Decal; use the image ID its child operation
  names) as `EmissiveMaskContent`. Strength 1.5 brightened the rainbow dots; at 3 blues washed
  towards cyan. Shown on one asset only.
- Roblox draws one side of a face. A missing face is a hole, and so is one facing inwards.
- Measured: two faces in the same plane, facing the same way, flicker at any distance. The
  same faces 0.0005 studs apart draw cleanly from 14 and from 40 studs.
- Textures may be up to 4096 pixels; `prep` clamps to 1024 unless told otherwise.
- A real import uploads the mesh and its images to the Roblox account for good. It needs the
  user's yes and an upload folder approved in Studio, and goes only into a separate place.

## Not yet tested

- **What an import does to anything but a colour texture.** The ten cameras are imported:
  one mesh, one painted texture each. Unknown: whether the importer keeps the tangents
  `export_glb` writes or makes its own (`prep` exports none); whether `prep` handles an asset
  with a normal or roughness map; how the cameras look on phones and at low graphics settings,
  where Roblox may carry a smaller texture.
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
  (C63, accepted C64), and ten PCs (`pc-tiers-v3`, approved C71).
  Desks and other equipment are untried with it. The other
  routes' test pieces are technical, and no hero asset has been made by them. Sculpting by
  numbers is the least proven: it made a believable grip, and nothing more demanding.
- **Upholstery and soft furniture** (a priority, C92; first built C93).
  - What exists: low-cage cushions, channels, welts and piping (`jamnova_soft`), velvet,
    creases and sheen (`jamnova_material`).
  - Where it is used: one unjudged chair, `c93-hero-b-tubchair-v1`, at 7,529 triangles
    against the earlier chair's 47,808.
  - Still missing: buttoning, carpet and foam.
  - Unseen in Roblox.
- **Materials at different texture scales** (C92; built C93).
  - The proven materials were tuned at camera scale: `brushed` and `leather` turn to blotches
    below about 60 texels a stud, and the desks needed a calmer wood (`D.wood`).
  - `jamnova_material` sizes its marks by the density it is told (`M.density`,
    `M.legible`).
  - The old painters still need correcting by hand.
  - The hue-shifting `ramp` and the drawn grain are unseen in Roblox.
- **Glow on a painted asset** (deferred, C92). Lit parts are paint and are shaded by the game's light;
  `Painter` writes no glow mask yet.
- **Not built:** the Roblox form of glow (a one-channel mask, with the glow colour painted into
  the colour texture); roughness and metalness maps (`material` takes one value for each);
  baking with a cage; levels of detail; rigging.
- **Not exercised:** baking colour from a dense form that itself has textures; painting across
  several objects that share one texture; `requad` on forms with hard edges; textures of 4096;
  sculpts beyond a few tens of thousands of faces; any machine but this Mac, Blender 5.3.
