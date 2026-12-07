# Lessons learned

What went wrong, what worked, and the rules that came out of it. Read the **Rules** before any
modelling task; add to the **Log** at the end of every assignment in which something
meaningful went wrong or unusually right (`QA.md`, step 7).

How entries work: each log entry says what happened, why, what it did to the result and how it
was fixed. If the same kind of mistake appears twice, or once with a clear cause, it becomes a
numbered rule. Rules are instructions, not history: keep them short and checkable.

## Rules

Rule numbers are stable and are not reused; they are grouped by subject, so they do not run in
order. Consolidated 2026-12-06 (L-057).

**Judging the work**

1. Technical validity is not quality. Triangle counts, normals and scale passing says nothing
   about whether the asset is good. Never present on technical checks alone. (L-001)
2. Judge critically from several fixed angles, including above and square on, not from one
   flattering orbit. Use solid-shaded viewport captures (`look`, shading "solid"). Do not
   render, add cameras or lights, or make presentation sheets (`bin/jamnova qa`) unless the
   user asks for renders: they said not to (ART_STYLE C11). (L-001, L-015, L-023)
3. Look at the gameplay tile and the distance tile first. If the asset is dull or unreadable
   there, fix that before anything else. (L-002, L-003)
4. Name at least three weaknesses before calling anything done. If none come to mind, the look
   was not critical enough.

**Design: approach, and the two ways to fail**

*The framework is in `roblox-styles.md` (the skill) and ART_STYLE section 3a; these are the
rules that came out of getting it wrong. They are judgement prompts, not limits: "avoid
creating rigid universal rules from decisions that were specific to this PC" (ART_STYLE C33).*

53. Choose the approach before modelling and say which: faceted low-poly world, classic
    part-built, dark hard-surface, or moulded toy (on request only). Never average them, never
    mix them inside one asset. The asset type decides: `roblox-styles.md` section 1. (ART_STYLE A15; L-050)
63. When a critique names one failure, do not answer it with its opposite. "Too rounded" was
    answered with a stripped box; the user had already said "be careful not to overcorrect".
    Name both failures for the asset (here: inflated, stripped) and look for the answer part by
    part. Triangle count is neither a goal nor a fault: ask what each thousand buys.
    (L-044, L-050, L-052, L-054)
66. Once the user says the balance is right, converge: change only what is named, at the
    strength given, in a new version beside the old one; leave silhouette, proportion and edge
    treatment alone. (L-044, L-056)
60. Judge beside the nearest reference capture at the same on-screen size
    (`art/references/user/roblox-games/`). If the reference is calmer, the asset is over-worked.
    A style learned from one reference set is one style: when a second set arrives, ask what
    the first one was specific to before applying its rules again. (L-050)
28. Before modelling, look at the benchmark (`art/references/BENCHMARK.md`) and the nearest
    captures of the user's Roblox references. In the moulded-toy approach, also open the two or
    three nearest KayKit models (`art/references/MODELS.md`) in solid and wireframe.
    (ART_STYLE C12, C29, C33; L-049)

**Design: geometry follows function and material**

64. Structure is angular, function is round (ART_STYLE C32, the user's principle for every
    asset type). Sort each part: does it hold or enclose, or does it turn, flow, get gripped or
    pressed? Planes for the first, properly round for the second. (L-056)
54. Form follows the material: built and mineral things are flat planes with hard edges and
    flat shading; grown and soft things are rounded and smooth. Decide it per piece. (L-050)
59. Hand-made and old things get designed irregularity: a board out of line, a chipped corner,
    a lean, a tint that varies by piece. Manufactured things stay exact.
40. Parts must read as what they are: a tube leaves its fitting straight through a nut on the
    same axis and only then bends; a handle stands clear of the surface. (L-034)
49. Upholstery is layers, not a pillow: shell, bolsters standing forward, a centre panel, stripes
    or inserts. On the chair its rims are rolled in three steps and its outline is one flowing
    curve, not facets and steps (ART_STYLE C26); the hard parts stay crisp. Follow a reference's
    layout before adding parts it does not have. (L-042, L-045)

**Design: edges**

55. Start from raw corners and name the job of every bevel; a plain box is a legitimate shape;
    no taper, bulge, flare or rounded plan corner without a reason. The `measure` raw-corner
    figure is a reading, not a pass mark (V5 0.28, the stripped test 0.84, its revision 0.48):
    very low, ask what the bevels are for; very high on a manufactured hero, ask whether it
    looks finished. (L-050, L-054)
61. Choose the tool per component, not per asset (ART_STYLE C31, A18). Ask of each part: how is
    it made (edge width: wide is moulded, narrow is folded or machined, raw is cut); does it
    turn, flow or get pressed (then round, with enough sides to read round at its size, and
    smooth); where does it meet its neighbour (a seam, a trim, a gap: not a fat frame, not a
    bare hole); how is it fixed on (construction is what makes a secondary part recognisable).
    `kit.edge` and `kit.sides` give starting values. Leanings from one asset family; hold them
    loosely. (L-054)
46. Crisp by default, soft by decision. A chamfer is a facet with two hard borders; flat tops
    stay flat; a lofted body gets hard character lines. Before calling a part done, ask of each
    soft edge whether it was meant to be soft. (L-040)
41. Turned and lofted hard parts get a hard ring wherever the profile bends (the kit marks
    them); `soft=True` is for cushions only. Booleans forget the marks: `kit.crease` after. (L-034)

**Design: round and angular forms**

24. Choose the number of sides of each round form from its size, purpose, silhouette and
    viewing distance (ART_STYLE C30, A17; the fixed 10 of C9 is withdrawn). Say what was chosen.
13. A fan reads as a fan when about half the disc is blade. More and it becomes a blob with a
    dark asterisk. (L-017)

**Design: hierarchy, proportion, silhouette**

5. Put the identifying feature where the gameplay camera sees it, usually on top. (L-002)
56. Exaggerate only the one or two features that identify the thing. Thickening every rim,
    foot and handle, banding every joint and overhanging every lid makes a toy. (L-050)
12. Check the main views for elements at different depths that line up with each other: they
    merge into one confusing shape. Move one or remove it. (L-016)
39. Compose every side, the back included: features on a centre line or a grid, in a few zones
    of matching width. Scattered, lopsided plates read as leftovers. (L-034)
48. Build every asset the way round it is used and check it in the layout: the first mouse had
    its buttons towards the chair. (L-041)

**Design: complexity that means something**

57. Place complexity; do not spread it and do not strip it (ART_STYLE C30: "be careful not to
    overcorrect"). Before building, name the one to three features that carry the asset and
    give them real sophistication; keep the rest plain and large faces empty. The references'
    counts (filler 50–250 triangles, props 400–1,500, heroes 1,500–5,000) are for asking what
    an excess is for, not caps. (L-050)
65. Before presenting, walk the secondary places: every attachment (seated or visibly fastened,
    not lying on the surface), the stance (feet, a gap or a shadow line), every moving part
    (part, centre and housing in three values), every layout (does it follow how the real thing
    works?). And fix a cheap weakness you have named instead of reporting it. Kit: `seat`, `sunk`,
    `shadow_gap`, `bar_handle`. (L-056)
22. Features sit in the form, not on it: recess fans, screens and strips, seat plates in
    pockets; never leave parts standing proud of a surface without a mount or a fastener.
    (L-018, L-056)
23. Detail comes from a few meaningful, bold shapes. One continuous strip beats a row of
    dashes; three fat fins beat ten thin ones. (L-018)
6. Nothing smaller than about 3 % of the asset's longest dimension. Fine repeated detail
   (dots, slats, thin lines) shimmers at distance: use a few chunky shapes instead. (L-003)
7. Outside the case, details have depth. Flat layers stacked a hair apart are for behind glass
   and for screens only: on open surfaces they float, and the gaps show at low angles. (L-004)
9. Spend triangles in order: silhouette and bevels, big forms, accents. Count what the small
   details cost before building them, and make no cut that leaves a face flat. (L-008, L-024)
25. Lay out an interior from what the window actually shows. Work out the visible rectangle
    (opening minus frame and strip, and what the walls cut off from the main angles) first,
    and test every part against the cavity's real outline, angled walls included. (L-019)
47. Close-view props the player handles (keyboard, mouse) get real geometry: individual
    flat-topped keys, split button plates, a wheel. Do not simplify them for a budget nobody
    set. (L-040)

**Design: value, colour, parts**

10. Deliver neutral grey: one material, no colour, texture, UVs, emission or transparency; the
    user colours in Studio. Texturing is opt-in: only when the user asks for it on that asset,
    and then by `art/references/TEXTURES.md`. Never leave detail for a texture to supply.
    (ART_STYLE C8, C15, L-027) Only if asked to colour: glass is smoked, never a pale
    tint (L-005), and shell, cavity and accent are three clear values (L-006).
11. Every colour break needs its own piece or edge loop. Join static geometry by the colour
    and material it will get in Roblox; keep glass, glow
    parts, screens and anything animated as separate, clearly named objects. Model repeated
    parts once and place copies; animated copies share one mesh. (ART_STYLE C10)
58. Detail is a few separate chunky pieces with a real gap and a small value step (same hue,
    about 6–8 % lighter or darker). Few colours per asset. One flat value per face is the
    starting point; a gradient is a tool for chosen components (rule 62), and whether an asset
    is coloured at all stays the user's call (ART_STYLE C15).
62. Plain is not empty. A large plane gets one structural reason to exist and then quiet.
    Gradient strength runs against the size of the plane: a narrow stretch of a swatch on a big
    panel, the whole gradient and glint on small turned metal. A value step between neighbours
    does more than a gradient within one (`kit.tone`). (L-054)
35. On the first look at a coloured asset, check values before anything else: neighbouring
    materials must differ in lightness from across the room, not only in hue. `kit.values(objects)`
    reads them back. This has been missed on the first build five times. (L-029, L-048, L-053,
    L-055)

**Design: the moulded-toy approach only**

*For assets the user asks for in that look, or that must match one approved in it (the desk
set, the chair, PC V5, the tiers). Applied to everything, these are what read as "too bubbly,
rounded and toy-like" (L-050).*

8. Moulded toy only: chamfer every hard edge of every piece, back rims and small parts included, sized from the
   piece: one 45-degree chamfer about 12 % of its middle dimension, smooth-shaded with weighted
   normals (`kit.chamfer`). Keep multi-segment bevels for a hero's main silhouette rims. Round
   the plan corners of main bodies, and give the silhouette a shape (overhangs, steps) before
   adding any detail. (L-007, L-018, L-024)
29. Moulded toy only: no untouched primitives. Taper, bulge or lean every box (`kit.loft`, `kit.block`); turn
    every round form from a profile with a flare, waist, collar or lip (`kit.lathe`). (L-024)
    Everywhere else a plain box is a legitimate shape (rule 55).
30. Moulded toy only: cover every joint between two pieces with a band, strap or stepped lip
    (`kit.collar`), and let lids, rims and bases overhang what they sit on. (L-024) Everywhere
    else a joint gets a seam, a seat or a shadow gap (rule 65).
31. Moulded toy only: fewer, bigger pieces: one to three masses, four to fifteen secondary forms, tertiary
    accents at most 40 % of the pieces and only in small clusters at joints, rims and ends.
    No separate piece shorter than about 0.08 of the longest dimension. (L-024)

**Process and files**

14. Before changing an asset that has been shown to the user, keep the old version: commit, or
    copy its `.blend`, exports and build script under a versioned name. (L-009)
15. Read a pipeline script before trusting it with a new kind of input. (L-010)
16. Hand-built meshes go through
    `jamnova prep --source-units studs --keep-parts --keep-normals --no-preview`. (L-010, L-020)
17. Verify an export against its source with `scripts/check_glb.py <final> <raw>`: zero
    mismatched plane buckets means no face changed direction, and the vertex-normal drift must
    be about 0 degrees, or the shading in Roblox is not the shading that was built. (T5, L-020)
18. Say plainly what could not be checked, every time. So far nothing has been seen in Roblox
    itself. (see "Not yet verified")
32. Before export, run `kit.audit(objects, approach=...)` or `bin/jamnova measure <slug>` and
    read the figures against the ranges for the approach the asset is built in (`kit.RANGES`;
    `art/references/ROBLOX_GAMES.md`; moulded toy: `MODELS.md`) and against the benchmark
    (`art/references/benchmark/`). The figures find faults; they do not prove quality (rule 1),
    and a figure outside its range is a question to answer, not a number to chase. (L-024, L-057)
33. Reference files are read-only: import them into a throwaway collection, look, remove the
    collection, and do not save the scene with them in it. (L-026)
36. Read the audit with the asset in mind: raw corners count edges nobody sees, and
    chamfer-to-piece is low on large flat panels. Explain a miss; do not chase the number
    with hidden bevels. (L-030)
42. Run `kit.coplanar(objects)` before export and clear it: no two same-facing faces of
    different pieces within 0.02 stud. Never add a separate dark floor behind a slot or under
    a light; paint the floor dark inside the panel's own piece (`slotted`). (L-034, L-035)
43. A family is built from one shared module (palette, atlas, components) and looked at
    together at set scale before any piece is called done. (L-038)
50. Iterate incrementally from the approved baseline: the framework as consolidated on
    2026-12-06 and the benchmark `gaming-pc-hs-v3` (ART_STYLE C33; before that, Desk V2, C23).
    One improvement at a time, shown to the user and judged before the next. No sweeping change
    to the workflow, the kit's defaults or the art direction unless explicitly requested. Apply
    a note to the thing named, at the strength given; leave what works alone; do only what was
    asked. (L-044)

**Blender scripting**

19. After creating or removing objects in a script, call `bpy.context.view_layer.update()`
    before touching selection or `view_layer.objects`. (L-011)
20. Look at what is already in the scene before building, build in a named collection, and
    rebuild only that collection. (L-012)
21. Build every face with an explicit outward direction, and keep back-face culling on in the
    materials so a wrong face is visible as a hole. (T1, T2)
26. After a boolean, dissolve flat leftovers (`bmesh.ops.dissolve_limit`, half a degree) before
    bevelling or exporting. (L-021)
27. Do only what the brief asks, quickly: simple techniques, no extra deliverables.
    (ART_STYLE C11)
34. Build with `pipeline/blender/jamnova_kit.py` instead of copying helpers into each build
    script; add a new helper there when a shape is needed twice.
37. A clamped chamfer and a boolean both leave geometry an exporter turns into zero-area
    triangles. The kit now welds after every chamfer and splits many-sided faces itself; if
    prep's triangle count differs from the build's, find out why before delivering. (L-031)
38. Derive paths in a build script from a known anchor and print them once. (L-032)
44. After a boolean, split concave many-sided faces before bevelling (`kit._boolean` does):
    a bevel on a face with holes fills the holes. Cutters in one boolean must not touch. (L-036)
45. Reload a shared module in one place only and rebuild everything that uses it; a second
    reload makes two copies of every class. Print `traceback.format_exc()`: the Blender MCP
    does not return `print_exc()`. (L-037)
51. A boolean opening stays inside one wall: keep the cutter's edge clear of the wall's inner
    corners and of other pieces' rounded edges, or it leaves zero-area triangles. Run
    `check_glb.py` on each asset as it is finished, not on the whole batch at the end. (L-046)
52. `kit.ring` needs outer and inner outlines with the same number of points: when rounding
    outlines with corners other than 90 degrees, pass the same explicit `segs` to both. (L-047)

## Techniques that worked

- **T1 — Frames and hints.** Draw on a plane with its own right / up / out axes, and pass the
  intended outward direction with every face; the helper flips the face if the winding
  disagrees. No inside-out faces in three builds. (`pipeline/blender/builds/gaming_pc.py`)
- **T2 — Back-face culling in the viewport materials.** Blender then shows what Roblox shows.
- **T3 — Cheap real depth.** Three shapes cover most hard-surface detail: a *picture-frame
  recess* (four sloped quads plus the floor), a *raised chamfered plate* (five quads), and a
  *puck* (tube plus cap; add an inward tube and a ring for a recessed one). Ten triangles buys
  an edge that catches light.
- **T4 — The QA sheet.** Reference beside hero, front, right, back, gameplay, silhouette and a
  distance-read tile. The silhouette tile also exposes floating layers as slivers of white.
- **T5 — Plane-bucket export check.** Compare area per (part, facing, plane) between the raw
  and final GLB; any flipped face shows up as a mismatch.
- **T6 — One object per colour.** Each becomes a single-colour MeshPart; a name prefix
  (`Glow…`, `Glass`) drives material and transparency in `pipeline/roblox/style_parts.luau`.
- **T7 — Sandwich silhouette.** Cap and base overhang the body by about 3 % and are chamfered;
  a glowing plinth is inset under the base. Turns a box into something with a profile.
- **T8 — Dark cavity, smoked glass, saturated glow.** The combination that made the PC's
  interior read; each one alone did not.
- **T9 — Glow on top.** Exposing the roof fans gave the gameplay view its focal point for
  about 400 triangles. (v3: keep them on top, but recessed in wells.)
- **T10 — Rounded solids from three moves.** A 2D outline with rounded corners (`round_poly`),
  extruded as a closed prism or ring, then a multi-segment bevel on the rims picked by plane.
  Finish with smooth faces, sharp edges over 40° and a baked WeightedNormal modifier. Closed
  shells let `recalc_face_normals` settle every face direction. (`gaming_pc.py`, version 3)
- **T11 — One asset, many places.** Model a part along +Z at the origin, keep it as plain
  vertex and face lists, and place copies with a matrix (position, facing, scale). Static
  copies merge into one object; animated copies become objects sharing one mesh.
- **T12 — Boolean only for holes.** Wells and window openings are cut with one exact boolean
  per solid, using a cutter that holds all the holes; everything else is built directly.
- **T13 — Embed, don't stack.** Raised panels and frames start a few hundredths inside the
  surface they sit on, so there is never a gap behind them or two faces in the same plane.

- **T14 — Measure the standard.** `bin/jamnova measure` turns "does it look like the
  references?" into figures relative to the model's size: chamfer width per piece, raw
  corners, piece tiers, flat cuts. It found faults in PC v3 that five viewport rounds had not.
- **T15 — One wide chamfer.** A single 45-degree chamfer of about 12 % of the piece, smooth
  shading and weighted normals: the references' whole edge treatment, at half the triangles
  of a two-segment bevel. (`kit.chamfer`; proven on the references, not yet on a JamNova asset.)
- **T16 — Turned profiles and lofts.** `kit.lathe` with five or six profile points makes a
  wheel, pot, knob or foot with a lip and a waist; `kit.loft` through two or three scaled
  outlines makes a box that tapers or bulges.
- **T17 — Collars.** A chamfered band at each joint hides the intersection and bumps the
  silhouette. (`kit.collar`; `kit.stud` for the rivets on it.)

- **T18 — Gradient-swatch colouring (opt-in).** The references colour a whole pack from one
  atlas of 32 vertical gradients: each piece in one swatch, mapped by height, so the texture
  is the top light and the grounding shadow and all detail stays in the geometry.
  (`uv="swatch"` in the kit; self-tested only, never used on an asset.)

- **T19 — Spectrum without a seam.** Map a light strip round its centre with a triangle wave
  of the angle (0 → 1 → 0), per vertex, onto a horizontal colour sweep: continuous, no wrap
  seam. Give each copy a different phase. (`around()` in `gaming_pc.py`)
- **T20 — Painted top light.** In the swatch mapping, let a face's upward tilt as well as its
  height choose how far up the gradient it sits (`kit.TOP_LIGHT`), and paint a soft glint band
  under the top of metal swatches (`kit.write_atlas`, third value of a cell).
- **T21 — Slots, not stickers.** Cut vents and ports through the panel, chamfer the rims in
  the same pass as the panel's edge, and put a dark floor behind. (`slotted()`)
- **T22 — One-piece rotor.** Union the blades into the hub (`kit.fuse`): one connected piece
  per fan instead of six, and a painted mapping can still colour hub and blades differently.

- **T23 — One atlas, one module, one family.** `desk_set_common.py` holds the swatches, the
  atlas painter and the shared parts (`foot`, `belt`, `light_bar`, `io_plate`, `slotted`,
  `plate`); `Asset` collects pieces by colour group and builds, places, exports and checks
  them. Nine assets took less code than the PC alone.
- **T24 — Bars from a path.** `kit.fillet` rounds the corners of a 3D polyline and `kit.pipe`
  runs a 10-sided bar along it: handles, tubes, lamp arms, headbands, drawer pulls.
- **T25 — A signature that repeats.** The spectrum belt or bar, the turned steel foot and the
  three-slot plate appear on nearly every asset; that, more than the palette, makes the set
  read as one hand.
- **T27 — Hard lines on a soft loft.** Loft with `soft=True`, then mark the lengthwise edges
  through chosen section points hard (`lines`): shoulder and skirt lines on the mouse, a
  nearly flat top between them.
- **T28 — Wedges by slicing.** `kit.trim` cuts any prism with a tilted plane and caps it: the
  keyboard's sloped case with cut corners, keys built on the same tilted frame.
- **T29 — One silhouette, drawn once.** `round_poly` now rounds inward corners, so a waisted,
  winged outline is a single list of points that every layer of the chair's back reuses.
- **T30 — Rolled rims.** A three-segment bevel turns 30 degrees a step, under the 40-degree limit,
  so a rim shades as one curve without marking the piece soft, and its hidden back rim stays
  crisp. Keep the outline's corner radii at or above the roll's width or the bevel clamps.
  (`kit.bevel(bm, width, 3, where)`, the chair)
- **T31 — A radius per corner.** `corners([(x, y, r), ...])` in `desk_set.py`: long flowing curves
  and tight ends in one outline; `wedge` tilts a prism's front face (a bolster that rises).
- **T32 — A lineup of twins.** `desk_set.lineup()` puts every asset in a row as objects sharing
  the scene's meshes (`JamNova_lineup`): nothing is duplicated or exported, and the scene's own
  objects do not move. Drop an asset's twins before rebuilding it or they keep the old mesh.
- **T33 — A second family on the same atlas layout.** `pc_tiers.py` paints its own atlas with
  the desk set's cells in the same places and new swatches only in cells its assets never use
  (furniture), and subclasses `Asset` to use it. Shared parts (`slotted`, `foot`, `io_plate`, V5's
  fan) work unchanged and the approved atlas file is never rewritten.
- **T34 — Progression by rationing.** Give each tier a ration of the benchmark's vocabulary, not a
  new style: light (a power LED; flat-colour bars; lit fans; one band of the spectrum; two; all of
  it), openings (slots; mesh; a window; two), and one new silhouette idea per tier (bezel, cut
  corner, prow, handles, skids, rails, pedestal and crown). The row then reads as a ladder.
- **T35 — Studying a huge export without loading it.** `scripts/roblox_obj_scan.py` streams a
  Roblox Studio `.obj` and indexes every part (size, triangles, edge mix, shading, colour, byte
  range); `roblox_obj_extract.py` pulls an area or chosen parts into a small file;
  `roblox_obj_specimens.py` clusters parts into placed objects and lays the commonest of each
  family on a grid, so 23,000 parts become 120 specimens to look at.
- **T36 — A reference scene of its own.** `pipeline/blender/ref_view.py` imports into a
  separate scene and `close()` removes it with its data; the working scene is never touched.
  Frame parts of a large sheet with small helper objects as `look` targets.
- **T37 — Read colour and reuse from the index.** Area-weighted part colours give a palette,
  colours per asset and the dominant share; counting identical clusters gives how hard a kit
  is reused. Both said more about cohesion than any single close-up.
- **T38 — Same subject, new approach.** To test an approach, rebuild an approved asset's subject
  and feature list in it at the same size and stand the two side by side (`common.place` a copy
  of the benchmark): the difference seen is then the approach, not the design.
  (`gaming_pc_hs.py` beside V5)
- **T39 — Square frame, round opening.** A fan in the hard-surface approach is a square block with
  a 16-sided hole and a 16-sided light ring, the rotor an 8-sided hub with flat separate blades:
  the sides go where the light is, and the frame stays planar.
- **T40 — All the holes in one cut, backings behind.** Collect every vent, port and window cutter
  and boolean the shell once (`kit.cut(shell, pieces(*holes))`); put a dark slab a few hundredths
  behind each field, clear of the wall's inner face. Flat-coloured objects get a material each
  and no UVs (`kit.build_objects(..., materials=)`); the one printed surface is built apart with
  `uv="swatch"` and moved in.
- **T41 — Seated, with a seam.** Cut a shallow pocket in the shell a little larger than the plate
  (0.02 a side), in the same boolean as the windows; stand the plate in it 0.01–0.015 proud with
  a small chamfer; paint pocket floors dark in the shell's own mapping. Every plate then has a
  real seam and nothing stands on the surface. (`kit.seat`, `kit.sunk`; `gaming_pc_hs_v3.py`)
- **T42 — A value step from a gradient atlas.** Map a piece into a narrow stretch of its swatch
  (`tone`, `flat`) instead of the whole of it, and map the pieces of one chassis by height over
  the whole asset (`body`): planes keep one value, neighbours differ by a step, the asset has
  one fall of light, and no new swatch or atlas is needed. (`kit.tone`, `kit.flat`)
- **T43 — Shadow gap.** Stop the body short of the lid and put a dark band 0.035 inside the
  outline between them: a lid reads as a lid without overhanging. (`kit.shadow_gap`)
- **T44 — A fan that reads as a fan.** A 24-sided lit ring in a square frame with cut corners;
  seven blades of four sections each, swept by the square of their length and pitched, fused
  to a 16-sided hub with a bright cap; four struts and a boss behind. About half the disc is
  blade (rule 13). (`kit.rotor`, `kit.cut_ngon`)
- **T45 — A bolted handle.** One flat bar bent as tab, 45-degree leg, grip, leg, tab; each tab
  lies on a steel mount with cut corners seated in a pocket (T41) and takes a hex bolt. The
  grip's height and the daylight under it stay as they were. (`kit.bar_handle`, `kit.seat`)
- **T46 — Three values for a moving part.** Housing near-black, blades a clear step lighter and
  lightest at the tips, hub darker than the blades under a bright cap, struts behind darkest:
  colour only, the same mesh. The same for a part family: one cell each for card, cover and
  board (gunmetal, graphite, deep indigo) so neighbours differ in value and slightly in hue.
- **T47 — A version beside its predecessor.** Copy the build script under the next name with
  its own slug and prefix, change only what was asked, place it next in the row: the earlier
  version's script, exports and objects are never touched, and one capture shows both.
- **T48 — Prove a kit change changed nothing.** Open the scene in background Blender, take a
  signature of every object of every approved asset (triangles, sorted vertices and UVs),
  rebuild each from its script with the changed kit, compare, and never save. Stub the atlas
  painter so the approved atlas file is not rewritten, and do it after importing `desk_set`,
  which reloads the shared module and undoes an earlier stub (the atlas was repainted once
  that way: byte-identical, checked against the copy embedded in the approved exports). Four
  PCs, the ten desk assets and the nine tiers came back identical after the kit gained
  fifteen helpers.
- **T49 — Read the values back.** `kit.values(objects)` samples each object's colour through
  its UVs and reports its lightness and the sizeable neighbours within a few hundredths of
  each other. A mean per object: an object holding pieces of different values, or dark inner
  faces, reads blurred. Use it on the first look, then judge by eye.
- **T26 — Measure overlap, don't look for it.** `kit.coplanar` clips same-facing faces against
  each other and skips buried ones. It found a covered roof fan that the viewport hid.

## Log

Entries L-001 to L-049 (2026-12-04 to 2026-12-06: PC versions 1 to 5, the KayKit study, the desk
set, the abandoned style experiments, chair v3, the tiers, workstation setup) are in
`art/lessons-archive.md`. Their rules are above.

### 2026-12-06 — study of three Roblox games (ART_STYLE C29; no asset built)

**L-050 — What the user had to say: "slightly too bubbly, rounded and toy-like".**
*What:* after the desk set, PC V5 and nine tiers, the user judged the technique sound and the
style wrong, and supplied three earlier Roblox games to learn from instead of more notes.
*Why:* I had one reference set (KayKit, a toy-like pack), measured it well, and turned its
traits into rules for everything: chamfer every edge, no plain boxes, smooth-shade it all,
make everything chunky, band every joint. Each later note ("crisper", "smoother on the
chair") adjusted the strength of that one style; none made me ask whether the style itself
was the question. My gate compared assets with their own benchmarks, never with a Roblox game.
*What the references showed:* built things keep 70–99 % of their edges raw (mine 17–28 %),
are flat-shaded, use two or three flat colours and a tenth to a thirtieth of my triangles for
their size; roundness is kept for things that grow. Three different approaches, none of them
mine. Full study: `references/ROBLOX_GAMES.md`.
*Fix:* approach chosen per assignment; rules 53–60; ART_STYLE A15–A17; the skill's
`roblox-styles.md`. Existing assets untouched; nothing built yet under the new rules.

**L-051 — Tool lessons from the study.**
*What:* (1) the system `python3` has no numpy; Blender's bundled Python does
(`/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13`). (2) A Studio export
names Studio's 128 × 2048 stud strip as the texture of every untextured part: left in, it hides
the part colours; the extractor drops it. (3) Part colours in the `.mtl` are linear: my first
palette read "dark and saturated" was wrong until converted to sRGB (sand and grass only come
out right that way). (4) `look` frames every visible object unless given a `target`, and a
single view is a square tile: a long strip of specimens came out tiny. (5) `cd` in a shell call
moved the working directory for later calls: use absolute paths.

### 2026-12-06 — gaming PC, hard-surface test (ART_STYLE C30; judged by C31: right direction, overcorrected)

**L-052 — "Be careful not to overcorrect."**
*What:* my study's example tower was "one sharp box… fans and internals only as large simple
shapes", and rule 57 as first written set the references' triangle counts as targets. The user
approved the test but corrected the aim before anything was built: not "the extreme geometric
simplicity of some of the reference assets", but being "much more selective about where that
complexity is applied".
*Why:* the same reflex as L-044 and L-050: having found a fault (too much, everywhere), I was
about to apply its opposite everywhere.
*Fix:* rule 57 and ART_STYLE A17 rewritten; the test PC keeps real fans, a full interior and 29
through-holes at 5,026 triangles (V5: 14,866), and leaves the shell plain.

**L-053 — What the first builds of the test PC got wrong.** (all caught at my own gate)
*What:* (1) values, a third time (rule 35, L-029, L-048): a near-black case merged with its
cavity; the case was lifted twice. (2) The light backing behind the card slots showed from
inside the window as a grey plate; it needed a dark cover on its inner side. (3) Memory, pump
and tubes sat behind the window jamb (rule 25 again) and are still hidden from the elevated
gameplay camera. (4) `kit.coplanar` found the shell and roof sharing side faces, the shroud and
board sharing a back plane, light bars 0.01 inside the memory sticks and thumbscrew backs 0.01
from the glass. (5) The card's light bar was a slab; as a thin strip it reads as light.
*Why:* dark-on-dark needs a wider value step than it looks in hex; a backing has two sides; I
again placed parts against the cavity and not the visible rectangle.
*Fix:* each fixed in the build script; four rebuilds. A dark hard-surface asset needs its case
well above its cavity in value (here `#414858` over `#0C0E12`).

**What worked:** V5's subject and layout numbers reused, so the build ran first time at the
right size; the kit and `desk_set_common.py` needed no change for a flat-coloured asset; the
export check passed first time (5,026 → 5,026, 0.02 degrees). → T38–T40.

### 2026-12-06 — gaming PC, hard-surface revision, and the three versions compared (ART_STYLE C31; approved as the benchmark by C32)

**L-054 — What the user had to say: "we've overcorrected somewhat and sacrificed too much visual quality".**
*What:* the test PC was judged "a step in the right direction" and stripped. The user had to
list what was missing: fans that look circular with real blades, cylindrical pipes and screws,
subtle chamfers, window frames integrated into the chassis, structure and value variation on
large surfaces, internals that look modelled. And to say that round forms, bevels, smooth
shading and gradients are tools, whose "indiscriminate application" was the fault.
*Why:* I had been warned ("be careful not to overcorrect", L-052) and still treated the
references' plainness as the target for a hero prop seen close: flat colour everywhere, boxes
for parts, 16-sided rings left faceted, holes with no frames. I moved the triangles into the
right features but took the finish away from all of them. My rules (55, 58) were written as
prohibitions, so I obeyed them as prohibitions.
*Fix:* the revision keeps the test's planar chassis and gives each component its own tool;
rules 61–63, ART_STYLE A18, `roblox-styles.md` (now section 2), written as questions and two named
failures rather than as limits. V5 and the test kept for comparison.

**L-055 — Tool lessons from the revision.** (all caught at my own gate)
*What:* (1) Three faces of the case came out black. A piece placed with a scale hands its
mapping function a normal scaled by the inverse (1.5 here), so `n.dot(axis) > 0.9` was true
for faces 45 degrees away. Normalise the normal in every mapping function that compares it.
V5's own mappings have the same wrinkle and happen not to trip on it. (2) `kit.coplanar` found
nested walls 0.015 apart facing the same way (a trim inside its opening, a ring inside its
hole, a fitting round its tube): keep concentric walls 0.02 or more apart at authored size.
(3) A plate with sunk slots laid on a host face: the slot floors ended up behind the host's
face, which then showed through. A sunk plate must be thicker than its slots are deep, plus
clearance. (4) A three-spoke guard in a ring reads as a car badge; a cross and a ring reads as
a grille. (5) Values, once more (rule 35): the first build's roof, shell and panel were one
dark mass; the steps had to be widened twice.
*What worked:* the build ran first time at the right size from the test's layout; the desk
set's atlas served a different approach without a new swatch (T42); pockets and seated plates
(T41) gave every face structure for about 1,600 triangles; the export check passed first time
(14,890 → 14,890, 0.13 degrees).

### 2026-12-06 — gaming PC, the benchmark and its six finishing touches (ART_STYLE C32; the refined version approved by C33)

**L-056 — Approved as the benchmark; what the user still had to ask for.**
*What:* the revision was judged "easily the strongest version so far" and made "our new artistic
benchmark". Six finishing touches were asked for: handle mounts that feel integrated, more
contrast between blades, hubs and housing, the card, board and neighbours separated by colour
and value, a back laid out more like real hardware, a base that does not sit on the floor, a
little more tonal variation. The user also named the principle to carry to other asset types:
"the balance between angular structural components and rounded functional components".
*Why they had to ask:* every item is a secondary place (a mount, a joint, a foot, a neighbour's
value, a back). My gate walks fixed views and big reads, not attachments and stances. And three
of the six were on my own list of remaining weaknesses ("thumbscrews and rails stand proud", "the
value range is narrow", "the motherboard is a plain indigo slab"): I reported them instead of
fixing them, though each cost minutes. The back was composed on a centre line (rule 39) without
asking what each plate was for.
*Fix:* `gaming-pc-hs-v3`, a copy of the benchmark's script with only the six changes; the
benchmark kept as built. Rules 64–66, `QA.md` check 12, ART_STYLE A19, `roblox-styles.md`
(now section 2: principles for any asset, not rules about PCs).
*What worked:* the first build passed `kit.coplanar` and the export check (15,744 → 15,744,
0.07 degrees); four of the six touches were colour or layout inside existing pieces; working
in a copy meant nothing approved could be damaged. → T45–T47.
*Tool note:* `look` with shading "material" shows the atlas colours lighter and flatter than
"solid"; judge and file in "solid" (rule 2). A `look` target that is one small object still
frames its whole collection's height: for a low close-up, give a distance and accept the crop.

### 2026-12-06 — consolidation after the benchmark's approval (ART_STYLE C33)

**L-057 — What the whole progression taught, and what in the workspace had been pulling the wrong way.**
*What:* the refined benchmark was approved ("This is perfect… officially approved") and the user
asked for everything learned from the bubbly PC, the stripped test and the approved model to be
consolidated into the skill and the code, with outdated assumptions removed or superseded.
*The root, twice over:* one observation turned into a rule for everything. First one reference
pack became "chamfer every edge, no plain boxes, everything chunky, smooth-shade it all"
(L-050). Then one critique became "raw corners, flat colour, fewer triangles, everywhere"
(L-052, L-054). Both times the fix was the same: decide per component, from what the part is
and does. The user's eight headings (edges, round and angular geometry, function and
material, hierarchy, material separation, meaningful complexity, Roblox suitability, approach
per asset type) are all the same question asked of different things.
*What was still pulling towards the old look:* the kit's docstring preached the toy method as
the method; `kit.audit` warned whenever an asset was not KayKit-like (so the approved
benchmark drew four warnings); `SIDES = 10` was labelled "the user's rule" after it was
withdrawn; the skill's "what good looks like" and the style file's own table defined stylised
as "exaggerated and chunky" and "chamfered"; ART_STYLE A16 demanded "at least half its edges
raw" as a pass mark; this file's rules were layered with "since C29… since C31…" notes
instead of being sorted. Guidance that has been corrected by a note above it is still read as
guidance.
*Fix:* ART_STYLE section 3 split into the framework (3a) and the moulded-toy approach (3b);
`roblox-styles.md` rewritten under the eight headings; these rules regrouped by subject with
the moulded-toy rules apart; the gate reworded; the kit given helpers for the framework
(`edge`, `sides`, `seat`, `sunk`, `shadow_gap`, `bar_handle`, `rotor`, `tone`, `flat`, `values`,
`audit(approach=)`) with its old defaults kept and labelled as legacy; the benchmark and its
predecessors filed as reference models (`art/references/BENCHMARK.md`).
*Checked:* kit self-test passes; V5, the test, the revision, the benchmark, the ten desk-set
assets and the nine tiers rebuild vertex-for-vertex and UV-for-UV with the changed kit (T48);
the approved PC's script and export were not touched, and its atlas is byte-identical.
*Tool notes:* a mapping function on a placed piece receives a scaled normal (L-055): the kit's
own mappings now normalise, `Piece.placed` is unchanged so V5 rebuilds exactly. `kit.values`
reports a mean per object (T49). zsh expands `--include=*.md` before grep sees it: quote it.
*When consolidating next time:* move superseded guidance out of the way instead of annotating
it, keep rule numbers stable, and prove the code change changed no approved asset.

### 2026-12-06 — the tiers' verdict, recorded a session late (ART_STYLE C34; no asset built)

**L-058 — What the user had to repeat: "already gave the verdict on the nine PC tiers last night".**
*What:* the "too bubbly, rounded and toy-like" note (C29) came straight after the nine tiers
were presented. I recorded it as general direction, wrote that which assets it covered "is not
stated", and left the tiers as "awaiting a verdict" through five more commits and the final
report. The next session repeated the stale status to the user, who had to give the verdict
again and say that the tiers are to be rebuilt.
*Why:* I never asked the one question the note left open, and a status nobody had touched
looked like a status that was still true.
*Fix:* C34 and the records corrected. From now on: a critique that follows a presentation is
first of all a verdict on what was just presented, so update that asset's status in the same
turn; if its reach beyond that asset is unclear, ask once then, not later. Before reporting
any "awaiting a verdict", check it against what the user said after the asset was shown.

**L-059 — Rebuilding the nine tiers on the benchmark: what worked, what my first look caught.**
*What worked:* one chassis class for the whole family (`Tower` in `pc_tiers_v2.py`), importing
the approved PC's script read-only and calling its own fan, seated plates and mappings, so nine
assets share the approved grammar by construction instead of by nine separate imitations. All
nine built first time and the audit raised no note on any of them.
*Caught at my gate, all by looking through the openings:* a hollow shell with an open front
showed its exhaust fan between the front fans (tier 6: needed a bulkhead); an interior part
visible through the side window also showed, as a loose block, through the front window (the
supply cover on 7 and 8); a fan bay sized to the fans left the rest of the face empty (tier 6).
A dark seam slab set 0.01 inside the solid it backs lay within the coplanar gap of that solid's
underside (tiers 1 and 2).
*Also:* a fresh Blender session opens with the default cube, camera and light, and with solid
shading set to material colour, so the first capture showed a grey tower inside a cube.
*From now on:* for a family, write the shared grammar once and feed it parameters. After the
first build of anything hollow or glazed, look in through every opening and ask what is seen
behind it. Before the first capture in a new session, clear the default objects and set solid
shading's colour to texture.

**L-060 — The nine tiers approved first time: "I approve of all 10."**
*What:* the second build went from the request to approval with no correction (C36). The first
build of the same nine concepts had been rejected on style (C29).
*Why it worked:* the concepts did not change; the grammar did. The approved PC was read line by
line before anything was designed, its parts were called rather than imitated, and the user was
shown the row with the approved PC standing at the end of it, so the comparison they had asked
for was on the page.
*From now on:* when a family is to follow an approved asset, reuse its code and put the approved
asset in the presentation beside the new work. Approved assets are left alone: the weaknesses
listed in their review stay notes unless the user asks for them.

**L-061 — A second family on the same grammar: twenty assets built on the first run.**
*What:* the ten cameras and ten stands (C37) all built on the first run of a new script, because
it calls the approved code (the benchmark's plates and sunk slots, the tiers' louvres and
one-piece vents) through three small helpers of its own: a body that collects its pockets and
cuts them once, a lens made of stages, and a tripod made of parameters. The faults were all
found by looking and by the gate, not by the build: a hood collar drawn as a capped lathe was a
solid disc across the lens; shade plates crossed the lens until they were cut with a hole; caps
hidden inside the lens stack lay 0.01 apart; a pocket that ended exactly on a chamfer line left
a zero-area sliver that only the export check saw (134.9 degrees of normal drift on three
corners); the first tripods were toothpicks; two neighbouring tiers had the same body colour.
*From now on:* a capped lathe is a solid, so use a ring wherever something must pass through.
Never end a pocket on an existing edge or chamfer line: stop short of it. When a helper stacks
turned parts, give every hidden cap its own depth. Thin real-world parts (legs, rods, aerials)
want about half as much again as feels right. Capture each asset alone (hide the rest) and the
family together: the first shows faults, the second shows which neighbours look alike. The
audit's corner figures were made for boxes; for an asset that is nearly all tubes, say so and
look instead of adding corners.

## Not yet verified

Nothing below has been observed; treat it as a risk until it has.

- How any JamNova asset looks in Roblox Studio: lighting, Neon, transparent glass.
- Whether 0.02-stud stacked layers z-fight in Roblox at distance.
- What Studio's importer does with the 24-part textured GLB (names, pivots, the eight identical
  rotors, the embedded atlas, the glass material), and whether it keeps the baked normals.
- Whether a textured part set to Neon still shows its texture, and how painted light parts
  look under Roblox lighting.
- Rotor pivots: each rotor is centred on its axis in Blender, but the export bakes transforms,
  so the pivot in Studio will be whatever the importer chooses.
- `pipeline/roblox/style_parts.luau` (now for version 4) has never been compiled or run in
  Studio.


- The desk set in Roblox: ten textured GLBs sharing one atlas (each import would embed its own
  copy), object names now prefixed per asset (`PC_…`, `Desk_…`), which
  `pipeline/roblox/style_parts.luau` does not yet understand.
- How the set reads at play distance: judged from viewport captures only.
- The nine PC tiers in Roblox: nothing imported; each GLB embeds its own copy of the tiers'
  atlas; `style_parts.luau` does not know the `PC01_…` to `PC09_…` prefixes.

- Everything in rules 53–60 and `references/ROBLOX_GAMES.md`: drawn from exports, without
  Roblox materials, lighting or the games running. One approach (dark hard-surface) has been
  built with and judged; the faceted and part-built approaches have not been tried, and the
  user has not yet said which approach they want where.
- The test PC and the revision (`gaming-pc-hs`, `gaming-pc-hs-v2`) in Roblox: nothing imported;
  whether flat GLB material colours arrive as part colours, how 24-sided smooth rings and
  narrow chamfers survive import and lighting; `style_parts.luau` does not know the `PCH_` and
  `PCH2_` prefixes.
- The framework (rules 53–66, `roblox-styles.md` section 2, ART_STYLE 3a) rests on four
  versions of one manufactured object. The asset is approved (C33) and "angular structure,
  rounded function" is the user's principle; the rest is my reading and has not been tried on
  any other asset type or approach.
- The benchmark (`gaming-pc-hs-v3`) in Roblox: nothing imported; `style_parts.luau` does not
  know the `PCH3_` prefix.
- The kit's new helpers (`edge`, `sides`, `seat`, `sunk`, `rotor`, `tone`, `values`, …) pass the
  self-test and reproduce the benchmark's shapes, but no asset has yet been built with them:
  the benchmark's script keeps its own copies. `EDGES` and `sides` are starting values from
  one asset.

## Maintenance

When the log passes about forty entries, fold the oldest into their rules, move the detail to
`art/lessons-archive.md`, and keep this file short enough to read in full before a task. Done
once, on 2026-12-06 (L-057): entries up to L-049 are archived. When guidance is superseded,
move or rewrite it; do not leave it in place under a correcting note.
