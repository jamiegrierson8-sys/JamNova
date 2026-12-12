# JamNova toolkit

What I can build with, how to check it, and what Roblox accepts. The tools are in
`pipeline/blender/`. Each module's docstring is its reference; this page says which to reach
for and what is proven. None of the routes is required, and none replaces another.

## Capability index

Everything below is in use and kept: an older route is not obsolete because a newer one exists.
Choose per component, from what the component is; one asset usually mixes several. This table is
also printed in every builder's context pack (`bin/jamnova context`). "Proven" says what has
been approved with it; the sections and docstrings named say how.

**Form**

| Technique | Achieves | Reach for it when | How | Prefer something else when |
|---|---|---|---|---|
| Seated assembly | Hardware of parts that sit in and on each other, with seams, shadow gaps and fastenings. Proven: every approved PC, desk and camera, the Inferno Throne | the part is manufactured and could be named | `jamnova_kit` (through `props_v1` as `H.box`, `H.lathe` …): `seat`, `sunk`, `shadow_gap`, `chamfer`, `bevel`, `lathe`, `loft`, `rrect`, `collar`, `rotor`, `bar_handle`, `pipe`, `fillet`, `trim`, `cutrect`/`cut_ngon`/`slanted`/`spoke`, `H.sides(r, role, seen)`; "The kit's vocabulary" below | the features belong to one surface: a designed shell |
| Designed shell | One body whose recesses, lips, slopes, pads, grooves and tapers belong to its surface; edges treated one by one | consoles, housings, a sci-fi-pack kind of body | `jamnova_surface.Surface` (`recess`, `lip`, `groove`, `taper`, `bevel`, `sharp`/`soft`, `tag`) | the parts are really separate (seated assembly) |
| Lofted shell | A smooth product through shared cross-sections, with a few hard lines along it. Proven: the approved mouse (C42, C43) | mice, handsets, moulded casings | `kit.loft`, `kit.scaled`; `L.loft` keeps only the rows the form bends | it needs crisp chosen edges on a subdivided body: `Surface.subdivide(hold=)`, `Surface.crease` |
| Tailored soft forms | Cushions with crown, belly and a held seam that returns its piping line; welts, channels, flutes; thin parametric sheets (a shell, a fan). Proven: the tub chair and pearl throne (C94) | loose or boxed cushions, tailored upholstery, scallops | `jamnova_soft`: `pillow`, `sweep(shape=)`, `shell`, `plan_*` | a one-piece moulded seat or back |
| Moulded upholstery | One-piece upholstery from rows of front profiles (bolsters, rims, channels), piping laid onto a built surface. Proven: the creator-house chairs (C79), praised on the gaming chair (C76: "surface-following geometry") | gaming and office seats, a back in one moulding | `soft_v1`: `cushion`, `moulded` (`bump`, `roll`, `smax`, `clustered`), `tree` + `lay` + `piping` | separate panels meeting at welts: `jamnova_soft` |
| Resolution chosen as it is built | Each round form's sides and each profile ring from what they change on screen: the outline's miss in pixels at play distance; smooth shading and paint carry the rest. The rocket microphone, by hand: −30%, nothing lost at play size (C107) | every turned, swept or lofted part, when it is made | `H.sides(r, role, seen)` for a start, then look; rings only where the profile bends; parts that meet share a count; `EDGES = "shading"` so few sides are not outlined ("Economical topology") | the outline leads the design and is seen close, or the radius is large and seen edge-on: give it more |
| Economical sweeps and lofts | Rings only where the path, a taper or `shape` bends the surface | welts, piping, rails, cables, trims, lathe-like parts | `jamnova_lean`: `L.sweep`, `L.loft` ("Economical topology") | the section must carry even texture along a long straight run: `jamnova_soft.sweep` |
| Spare rows taken out | Removes edge loops and merges flats, each removal kept only within half a pixel and 4° of shading | anything smoothed by subdivision: cushions, pads, mouldings | `L.lean`, `L.dissolve_loops(keep=)`, `L.merge_flats` | the part will be sculpted or deformed; it is kit hard surface (already lean) |
| A rolled edge, cheaply | One chamfer facet shaded soft by weighted normals; corners over 60° stay hard | rounded props, rims, soft blocks, stones | `L.soft_chamfer` + `L.soft_piece` | a machined line of light (`kit.chamfer`); a true round seen close in silhouette (`kit.bevel`, more segments) |
| Poured and draped layers, drawn outlines | Icing, glaze, drips, lava or slime poured over a form; a silhouette drawn as an outline; welds with a fillet; tunnels | food, liquids, organic trim on hardware | `jamnova_forms` (`pour`, `drape`, `drips`, `glaze_ring`, `polar`, `to_outline`, `weld`, `tunnel`, `seam`); the cameras 5 to 8 use it | a form that is a soft cushion (`jamnova_soft`) |
| Sculpted form | Forms whose surface flows: grips, skulls, creatures. Dense, so a source, not an asset. Least proven | the form has to be grown, not assembled | `jamnova_organic.Clay`; build dense, look from front, side and above, then reduce | it can be lofted or swept |
| Light mesh from a dense one | A sculpt or heavy mesh made light enough, with detail in a normal map (a sculpt carried by a map is unproven in Roblox) | after sculpting | `jamnova_bake`: `reduce`, `requad`, `wrap`, `bake` | the light mesh can be designed directly |
| Working in steps | Finding a form in the open Blender: steps, undo, checkpoints, alternatives side by side, replay | the form must be found by looking ("Working in steps") | `jamnova_session`, `live.py` | it is clear in the head: write it whole |
| Shading by edge | Which edges read as edges: hard, soft, weighted. Roblox draws the stored normals (C97) | every part | `Surface.sharp`/`soft`/`sharp_by_angle`; the kit's shading; `soft_chamfer` | — |

**Paint and texture**

| Technique | Achieves | Reach for it when | How | Prefer something else when |
|---|---|---|---|---|
| Painting an asset down | Parts joined, buried faces removed, one unwrapped texture in which every texel knows where it lies. Proven: every painted collection | every hero | `jamnova_paint.Painter`, through `H.finish`; "Painting an asset down" below | a background prop or whole family on a budget: the gradient atlas |
| Light and shade by value | Occlusion, a key light, caught edges kept faint | neutrals, greys, black and white plastics, metal | `H.shade` (= `D.shade`), or `p.occlude`, `p.light`, `p.edges` | the colour is warm, saturated, wood or cloth: hue-shifting light |
| Hue-shifting light | Shade moves hue as well as value (yellow to orange, cyan to blue) | wood, cloth, strong and warm colour | `M.ramp(warm=, cool=)` in place of `p.light` (the C93 heroes) | greys stay grey: value is enough |
| Materials at camera scale | Wood, leather, brushed and turned metal, ribs, patina, seams, gloss, streaks, bounce | from about 100 texels a stud (cameras, small hardware) | `jp.wood`, `jp.leather`, `jp.brushed`, `jp.turned`, `jp.ribs`, `jp.patina`, `jp.seam`, `jp.gloss`, `jp.streaks`, `jp.bounce` | below about 60 texels a stud `brushed` and `leather` blotch: use the density-aware painters |
| Density-aware materials | Marks sized for the texels the player sees: drawn grain with tapered breaks, cathedral figure, velvet and linen, creases, sheen along turns | furniture scale; any material the identity rests on | `M.density`, `M.legible`, `M.drawable`, `M.carved`, `M.cathedral`, `M.fabric`, `M.crease`, `M.sheen`, `M.convexity`; `D.wood` (calm furniture wood) | the material does not carry the identity: broad light and colour are enough |
| Painted upholstery | Hide, weave, twill, stitches, cord | chairs and sofas built with `soft_v1` | `soft_v1`: `hide`, `weave`, `twill`, `stitches`, `cord`, `near_line` | velvet and linen read by density: `M.fabric` |
| Pictures | Screens, lettering, lens glass, gauges, vents, fans, circuit boards, hazard stripes, marks | anything flat, small or a picture | Pillow art libraries, laid on with `p.decal`: "Pictures and shared parts" below | it changes the silhouette or casts a shadow: geometry |
| Glow | Light as the game draws it | see "Glow" below: painted lit, a Neon mesh or a glow mask, by what the light is | `Lit*`/`Screen*` parts, `NEON = {...}`, `GLOW = True` | — |
| Glass | A pane that shows what is behind it, painted and transparent | windows, cases, domes | `clear=` / `*Glass*` parts, `GLASS = 0.5` | — |
| The shared gradient atlas | One swatch per part, no unwrapping | simple parts, background props, whole families | `kit.tone`, `kit.flat`, `kit.write_atlas` | a hero: painted |
| Baked maps | Normal, occlusion, curvature, colour, glow, from a dense form or from itself | detail on a flat-faced, hard-edged shell (proven safe in Roblox) | `jamnova_bake.bake`, `Canvas` | carrying a sculpt on a much lighter smooth mesh (unproven) |

**Looking and checking**

| Tool | Tells you | When |
|---|---|---|
| `bin/jamnova build --source / --fast / --inspect --with` | the form in studio light; colour and material at half size; the full run beside its companions | every stage of every asset |
| `kit.values(objects)` | the value of each part beside its neighbours | the first look at any coloured asset: missed on the first build five times (LESSONS rule 35) |
| `jamnova_inspect` (`bin/jamnova inspect`) | faces in one plane, back faces, thin texture, loose pieces, a one-sided picture | before an asset is called finished ("What a game shows") |
| `jamnova_topo` (`bin/jamnova topo`) | where a mesh's geometry goes; flats and loops that could go | a part looks heavy for what it does |
| `jamnova_method.measure`, `thickness` | per component: pieces pushed into pieces, smooth into smooth, slight pieces; real wall thickness | a component looks thin or badly joined (not adopted as a procedure, C51) |
| `Session.overlay`, `find_view` (`jamnova_session`) | the work and a reference picture laid over each other from one view (blend and outlines), with how well silhouette and aspect agree; the view, and lens, that best matches the picture | optional: checking fidelity when working from a particular picture. Match the picture's view first (`find_view`, `lens=` for perspective) and read the agreement before the picture: a poor match is usually the angle, not the design. Where the work interprets a picture, a difference is not an error (C102) |
| `Session.section`, `measure` | a cut through the work drawn flat on a stud grid, each profile's extent; distances between points and surfaces, crossings, box gaps, where a ray lands | optional: a question the outside cannot answer (a wall, a recess, a loft's section, whether parts meet) (C102) |
| `ref_study.py`, `ref_view.py` | any model measured the same way, ours or a pack's; the sci-fi pack opened safely | choosing or reading a reference (REFERENCES) |
| `bin/jamnova measure`, `qa`, `prep`, `scripts/check_glb.py` | sizes, turntables, the Roblox-ready export | `docs/WORKFLOW.md` |

They join up. A `Surface` becomes a kit piece with `Surface.piece()`, so a designed shell can
carry seated kit hardware. A `Clay` takes kit solids and Surfaces as its starting volumes.
`merge` makes several static parts one mesh; a part stays apart only where
Roblox must treat it differently: it moves, is seen through, is recoloured, or is Neon; and a
setup too large for one texture is two painted meshes (the desks, C72).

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
- **Glow** has three forms, chosen by what the light is (KNOWLEDGE, "Colour, material and
  light"):
  - *Painted lit*: a surface that carries a picture or is lit by something (a screen, a lit
    panel, the glow a lamp throws) stays in the one mesh, painted bright (`Lit*`, `Screen*`
    parts in `props_v1`); the game's light still shades it.
  - *A Neon mesh*: a part that is plain-coloured light itself (lava, a light strip, a lit pipe,
    fan rings) leaves as its own mesh (`split`; `NEON = {"A": (r, g, b)}` in `props_v1`),
    carries no picture and is given Material Neon and its colour in Studio. The lava desk and the
    Inferno Throne have two each, the PCs their light lines, the cameras one pipe.
  - *A glow mask*: a painted picture that must glow in its own colours (a rainbow strip, a
    display). `props_v1` writes it with `GLOW = True` (`<slug>-glow.png` from the lit texels,
    or `p.glow`), `soft_v1.glow_mask` makes one directly; in Studio it is a SurfaceAppearance
    with the texture as ColorMap and the mask as EmissiveMaskContent. Seen once (gaming chair,
    C74); it costs a second upload.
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
  than 28 degrees apart as edges, so by default a turned part of fewer than 14 sides gets a
  painted line at every facet. New assets set `EDGES = "shading"` (`Painter(edges="shading")`):
  an edge then counts only where the shading breaks across it (a hard edge, split normals) or
  past 65 degrees, so economical round forms are clean and deliberate hard edges keep their
  line (C108). Approved assets keep "angle", the default. A
  `lathe` profile that ends in front of the glass caps the lens. White marks go on after the
  shading, or the shadow's tint dims them.
- **Another kind of asset** needs nothing new from the tools. `Painter`, the materials, the
  order above and `finish` know nothing about cameras. **New work is built on `props_v1`**
  (C77): one module `builds/<name>.py` with `make()` and `paint(p, c)` and one art script, any
  family, with moving parts, sets, attachments, Neon, glass and a glow mask declared as
  constants, built by `bin/jamnova build`; its contract is the module's opening docstring and
  `bin/jamnova context <family>`. The collections before it are its ancestry and are kept as
  they are. The cameras were the first: `builds/camera_tiers_v10.py` (build one asset's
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
- **Looking aids** (optional, read-only, C102): `overlay` and `find_view` against a reference
  picture, `section` through the work, `measure` between points and objects; above, "Looking
  and checking".
- **`live.py`** sends code to the Blender on a given port; its docstring says how to start a
  second Blender beside the main one.

## Modules

- **`jamnova_kit.py`** builds every approved asset. Like every shared module it takes only
  backward-compatible additions that pass the reproduction tests ("Tests"); its defaults are the
  settings those assets were built with, not art direction, and are never changed silently.
  Its vocabulary: "The kit's vocabulary", below.
- **`builds/props_v1.py`** (C77) is the build module for new work in any family; its contract
  (`make`, `paint`, `NEON`, `GLASS`, `MOVING`, `ATTACH`, `GLOW` …) is printed by `bin/jamnova
  context`. Soft, poured and checking modules beside it: the capability index above.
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

**Choosing resolution as it is built (C107, C108).** Economy starts with the first geometry;
reduction afterwards (`lean`) removes spare rings but never revisits how many sides a part was
given. For each round form ask what its sides change on screen: a polygon of n sides misses its
circle by r(1 − cos(π/n)), and only at the outline, most where the radius is largest; smooth
shading and the paint carry the roundness everywhere else. At 40 pixels a stud (desk equipment
from the player's camera) a 0.5-stud grille misses by 0.06 px at 40 sides, 0.25 px at 20 and
0.7 px at 12; the user's hand edit of the rocket microphone (40 → 20 sides throughout, the pad
48 → 24, a 0.11-stud bezel 28 → 14) lost nothing at play size and was "conservative".

- `H.sides(r, role="part", seen=40, error=None)` gives a start from that miss: 0.6 px for a part,
  0.35 px for a hero form (a lit ring, the signature, a large outline seen edge-on), with floors
  of 8 and 12 (6 under 0.03 studs). On the microphone it gives 10 to 20 where the hand edit kept
  14 to 24. Raise `seen` for what is seen close and lower it for a room's furniture. Then look.
- Rings along a profile go where it bends: a ring on a straight run adds nothing, and one on a
  gentle curve of a small part almost nothing; a sharp turn may want one more.
- Parts that meet share a count (or a multiple), so their edges line up: a ring on a grille, a
  port in its bezel.
- The standard is as strong, not the same: a difference seen only close up, away from the
  signature, is a fair price for a large saving. Judge it in the desk and at play size, then close.
- Set `EDGES = "shading"` so few sides are not painted as outlines ("Painting an asset down").

None of these numbers is a rule: a form whose outline leads the design, or that players see
close, gets more. Evidence: `art/research/concept-experiment-c104/geometry-c107.md`.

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

## The kit's vocabulary

The hard-surface recipes behind the approved hardware, as starting points, never fixed values.
Each helper's docstring is in `jamnova_kit.py`; the reasoning is technique T*n* in
`archive/framework-until-2026-12-07/LESSONS_LEARNED.md`.

- **Seated, with a seam** (T41, `kit.seat`, `kit.sunk`): a pocket about 0.02 larger a side, the
  plate 0.01 to 0.015 proud, the pocket floor dark. **Shadow gap** (T43, `kit.shadow_gap`): a
  dark band about 0.035 inside the outline. Raised panels start a little inside what they sit
  on (T13).
- **Real depth cheaply** (T3, T21, T40): a framed recess, a raised plate; vents and ports cut
  through with a dark floor behind, all holes in one cut.
- **Edges** (T15, T30, T17): one wide chamfer of about 12% of the piece with weighted normals
  (`kit.chamfer`); a rolled rim of three segments; collars at joints (`kit.collar`).
- **A fan that reads as a fan** (T44, T46): seven pitched blades, about half the disc;
  housing near-black, blades a step lighter, hub darker under a bright cap (`kit.rotor`).
- **Blender scripting** (LESSONS rules 19 to 52): `view_layer.update()` after adding or removing
  objects; cutters in one boolean must not touch; print `traceback.format_exc()` (the Blender
  MCP does not return `print_exc()`).

## Pictures and shared parts

Drawn with Pillow in an art script and laid on with `p.decal` through the planes that placed
the geometry. `props_artlib` reaches all of them. Look before drawing something new.

| Library | Draws |
|---|---|
| `camera_v10_artlib` | lens glass, glass panels, landscapes and screen gloss for viewfinders and displays, bands, our own marks (`mountain_mark`, `zigzag_mark`, `trefoil`), text in our fonts |
| `pc_v3_artlib` | fans, circuit boards, hex mesh, perforation, slats, glow bars, lit fluid, gauges, hazard stripes, bolts, ports, rear and side panels, what is seen behind a mesh |
| `desk_v3_artlib` | monitor contents (`desktop`, `game`, `code`, `dash`, `timeline`, `chat`, windows, plots, bars), keys, tiles |

Shared geometry: `pc_v3_parts` (fans, a fan in a well, boards, memory, pumps, fittings, tubes,
cable bundles, tanks with their paint) and `desk_v3_parts` (monitor, keyboard, mouse, mat, sized
from the approved desk).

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
The unwrap cache (`jamnova_paint`, C80) keeps packed UVs by content, because packing by true
outline is most of a painted build's time. **It is off by default** (C100, C101): the packing
it keeps is not always repeatable, and the measured saving is small ("Not yet tested"); `JAMNOVA_UV_CACHE=on` (or `=DIR`) turns it on for an experiment,
never for an asset to be approved or a reproduction check. Deleting `assets/generated/uv-cache/`
is always safe.
`bin/jamnova context FAMILY|MODULE` prints what a builder needs (contract, API card read from
the code, standards, examples). `bin/jamnova cost SESSION.jsonl` measures what a session cost.
How a production uses them: [PRODUCTION.md](PRODUCTION.md).

## Tests

    python3 pipeline/blender/tests/run.py                  all in background Blender, then `tools`
    python3 pipeline/blender/tests/run.py tools            the production tools only (plain Python, a second)
    python3 pipeline/blender/tests/run.py surface bake     only these
    python3 pipeline/blender/tests/run.py --out DIR        also save each test's pieces
    python3 pipeline/blender/tests/run.py cameras          the slow check of the painted cameras (below)
    python3 pipeline/blender/tests/run.py approved         the slow check of every other painted asset (below)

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
| `reproduce` | The kit's self-test, then the approved assets coloured from the gradient atlas (the benchmark PC, PC v2 and its tiers, the third cameras, desk setup v4, the revised desks, the first desk set) are built and each compared, point for point, with the export stored when it was approved. The painted assets are in `cameras` and `approved`. |
| `session` | Surfaces and clay opened again and written back in place. Steps: failure without trace, undo, checkpoints, alternatives, a file changed outside a step, an edited journal. That a journal replayed in a clean Blender reproduces geometry, materials, images and object state, and that `verify` says so when it does not. Pictures, and that the scene on screen is left alone. The looking aids against known answers: an overlay agrees with its own view and not another, never stretches a reference, prefers the right lens; `find_view` recovers a turned view; sections and distances of boxes; and that none of them changes anything. |
| `uvcache` | The unwrap cache (off by default) changes nothing on its test asset: the same asset painted in fresh Blender processes with the cache off, empty and filled gives the same UV for every corner, the same UV report, faces removed, texture and GLB, and the filled run really is served from the cache; a moved vertex, another margin or angle, a hidden face, weights or a moved part each make a new key; an unreadable or mismatched entry is a miss, never used. The other tests run with the cache off, so they unwrap and pack for real. |
| `tools` | The production tools outside Blender (`pipeline/tools/tests`): `session_cost` counts a streamed request once and prices main thread and sub-agents apart; `jn_build` follows imports through local modules (and `H.module("name")`), goes stale when anything in a module's closure or its art script changes and only then, and when an output is missing; `context_pack` resolves every helper `props_v1` re-exports, so the API card cannot drift from the code. |
| `cameras` (slow; only when named) | The ten painted cameras, made again from their scripts, are the stored collection exactly: atlases, pictures, finished textures, geometry, normals, UVs, and one mesh each but for tier 9's pipe. Each is then inspected and must show no defect. |
| `approved` (slow; only when named) | Every other painted asset that is approved or judged (C99): the ten desks with the lava desk, the ten PCs, every `props_v1` asset (the creator house with the Inferno Throne, the C93 heroes, the C87 candidates, the C82 to C84 room studies), each made again from its scripts alone in a temporary root: the export point for point, its textures pixel for pixel, the manifest. Shown to fail on a tampered store. |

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

`approved` works the same way for the other 141 painted assets, a Blender for each, three at once
(`JAMNOVA_JOBS`), about 45 minutes in all at four, with the unwrap cache off (the default).
`JAMNOVA_APPROVED_ONLY="desk_v3_t10 chair_t*"` limits it. Its stores are git-ignored copies in
`<main checkout>/backups/`: `2026-12-08-painted-desks`, `2026-12-08-painted-pcs` and
`2026-12-10-approved-props-store` (frozen on 2026-12-10; its `MODULES.txt` lists what it covers).
Three recorded differences are let through (`KNOWN` in the test): counter tier 1's approved
export was made from a script state never committed, so the committed script cannot rebuild it;
the apple's stored manifest predates a deliberate change to manifests; desk tier 5's packing is
not repeatable ("Not yet tested"). A newly approved asset is added
by copying its export, manifest and textures into that store and its line into `MODULES.txt`.

**Changing a shared module** (C99). Every module an approved asset imports (the kit, `jamnova_paint`,
`jamnova_bake`, `jamnova_soft`, `jamnova_material`, `props_v1`, the desk, PC and camera modules and
their art libraries) takes backward-compatible additions only: a new function, or a new optional
argument whose default is the old behaviour. Defaults are never changed silently. Before such a
change is committed, `reproduce`, `cameras` and `approved` all pass; a change that would alter an
approved asset's output keeps the old route beside the new one, or is versioned (a new name or
an opt-in argument). Several implementations of one idea are not a reason to consolidate them.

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
- Documented by Roblox, not measured by us: separate meshes cost more than triangles, and the
  same mesh with the same SurfaceAppearance batches into one draw call (upload once, duplicate);
  the emissive mask reads red only and black cannot glow. Sources:
  `archive/studies/investigation-2026-12-07/data/web-research.md`.
- Seen in the test place: its lighting (`pipeline/roblox/jamnova_game_lighting.luau`, C85) shifts
  colour (kit `STEEL` reads lilac, black leather plum): judge colour under it, not under neutral
  light (`production/creator-house/HOUSE.md`). A matte MaterialVariant (`CreatorHouseMatte`)
  removes plastic glare on large plain Parts. A package that will not insert ("Request Failed")
  loads with `game:GetObjects` (`references/renders/desk-tiers-v3/review.md`).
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
- **Art.** Painting down has made the ten cameras (C63, C64), the ten PCs (C71), the ten desks
  (C73), the creator house (C79 milestone) and the three C93 heroes (C94). Sculpting by numbers is
  the least proven route: it made a believable grip, and nothing more demanding.
- **In Roblox, these have not been seen yet**, so an asset that uses one is checked in the game
  on its own (GUIDE, "In the game"):
  - `jamnova_soft` upholstery (the tub chair) and `jamnova_material`'s hue-shifted `ramp`, drawn
    grain, figure, velvet and sheen (the C93 heroes);
  - the SurfaceAppearance glow mask beyond the one gaming chair (C74).
- **Upholstery and soft furniture** (a priority, C92). What exists: tailored cushions, channels,
  welts and piping (`jamnova_soft`); one-piece moulded upholstery and piping laid on a surface
  (`soft_v1`); velvet, creases and sheen (`jamnova_material`); hide, weave, twill and stitches
  (`soft_v1`). Still missing: buttoning, carpet and foam.
- **Materials at different texture scales.** The camera-scale painters (`jp.brushed`,
  `jp.leather`) turn to blotches below about 60 texels a stud and are not corrected for it;
  `jamnova_material`'s painters size their marks by `M.density`.
- **Not built:** roughness and metalness maps (`material` takes one value for each); baking
  with a cage; levels of detail; rigging.
- **Repeatable packing.** Blender's packing by true outline gives desk tier 5's main mesh one of
  two layouts for the same input (UVs up to 0.17 apart): the approved one in three runs on
  2026-12-11, the other in the six after, with the unwrap cache off, empty or never written. The
  cache did not cause it; the operator has no time or seed setting, and the cause inside Blender
  is not known. So `approved` lets desk tier 5's UVs and texture through (`KNOWN`), and a rebuilt
  painted asset can differ in its UV layout from what was approved; its geometry, paint and look do
  not change. The cache's saving was measured at 15% on desk 5 and 7% on the full `approved` run.
- **Not exercised:** baking colour from a dense form that itself has textures; `requad` on forms with hard edges; textures of 4096;
  sculpts beyond a few tens of thousands of faces; any machine but this Mac, Blender 5.3.
