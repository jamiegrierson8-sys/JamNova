# Audit of the modelling code (read-only), 2026-12-07

Made by a helper agent for the investigation; read-only (nothing in the project was edited). The text
below is its report as returned. Line numbers are as the files stood on 2026-12-07. Spot checks of its
figures and quotations are listed at the end of the main report.

# Modelling code audit (read-only)

Nothing in the project was edited and Blender was not run. Bare file names are under `pipeline/blender/` (kit modules) or `pipeline/blender/builds/` (build scripts).

**Coverage.** Read in full: `jamnova_kit.py`, `jamnova_forms.py`, `jamnova_method.py`, `roblox_prep.py`, `measure_models.py`, `scripts/check_glb.py`, and builds `desk_set_common`, `gaming_pc_hs_v3`, `pc_tiers_v2`, `desk_setup_v3`, `desk_setup_v4`, `desk_tiers_parts`, `camera_tiers`, `camera_tiers_v4`, `_v6`, `_v7`, `_v8`, `form_studies`. Read in part: `camera_tiers_v2` (to line 330), `_v3` (to 135), `_v5` (about 60%), `desk_tiers` (1-180, 495-725), `desk_tiers_v2` (1-175). The counts cover every file whole.

**Two things beyond source text, both read-only.** I read the project's stored audit `art/references/modelling-method/audit-2026-12-07.json` and the prep manifests. I also counted connected pieces in the exported GLBs under `assets/roblox-ready/` with a pure-python reader; it reproduces the stored audit's piece and triangle counts exactly on the 13 assets I compared. Scratch scripts are in `/private/tmp/claude-501/s/832786466312/scratchpad/codeaudit/`.

## 1. Kit vocabulary (`jamnova_kit.py`; line in brackets)

**Constants.** `SIDES = 10` (50); `SHARP` 40 degrees (51); `CREASE` 15 degrees (52); `GREY = 0.5` (53); `CHAMFER = 0.12` (54); `EDGES` cut 0, machined 0.006, folded 0.012, feature 0.024 of the longest dimension (58); `TARGETS` (61); `RANGES` (75); `TOP_LIGHT = 0.3` (730).

**2D outlines, no geometry.** `inset` (93, convex only), `round_poly(segs=3)` (107), `rect` (131), `rrect(segs=3)` (135), `ngon(sides=10)` (139), `sides(radius, role)` (144, picks 6 to 24), `cutrect` (160), `cut_ngon` (166), `slanted` (179), `spoke` (185), `scaled` (191), `bezier` (199).

**Frames and parts.** `Frame` (213) is a drawing plane with `p(x, y, d)`; `UP` (226). `Piece` (230) is vertex and face lists plus `swatch`, `sharp`, `soft`, with `of` (242), `placed` (249), `painted` (260). `to_bm` (264), `placement` (277), `solid` (283, faces outwards).

**Primitive creation.**
- `prism(fr, outline, d0, d1)` (342): a two-section loft.
- `ring` (346): prism between two outlines of equal point count.
- `block(share=0.12, taper=1.0)` (551): prism with every hard edge chamfered.
- `slab(segs=2)` (573): prism with bevelled rims.
- `collar` (408), `stud` (416), `bar_handle` (675).
- `rotor` (688): hand-built blades fused to a lathe hub.

**Profile, lathe, sweep.**
- `loft(fr, sections, soft=False)` (292): closed solid through `[(outline, depth)]` with equal point counts, stacked along the frame normal; n-gon caps; a hard ring where the wall turns more than `CREASE`.
- `lathe(fr, cx, cy, profile, sides=10, soft=False)` (361).
- `tube(path, r, y)` (422): X-Z plane only, 10 sides.
- `fillet(points, radius, steps=4)` (442); `pipe(points, r, sides=10)` (467): constant round section along a polyline.
- `trim` (333): plane cut and cap. `crease` (325): mark edges hard.

**Edge treatment.** Selectors `at` (495), `on_circles` (500). `bevel(width, segs=2, where)` (512); `chamfer(share=0.12, width, where)` (536), always one segment; `edge(bm, made, size, where)` (558), width from `EDGES`.

**Assembly and seating.**
- `cut` (617), `fuse` (622): EXACT boolean modifier on temporary objects, then `dissolve_limit` at 0.5 degrees and `connect_verts_concave` (588-614).
- `plate` (628); `seat(depth=0.04, proud=0.015, gap=0.02, width=0.012)` (633), returns cutter and plate.
- `sunk(width=0.012, depth=0.035)` (644): slots sunk into a one-piece plate.
- `shadow_gap(back=0.035, wall=0.14)` (669).

**Audit and gates.** `coplanar(gap=0.012, min_area=0.004)` (1053); `audit(objects, approach="moulded-toy")` (1160); `values` (875); `_selftest` (1195) asserts closed solids, positive volume, custom normals, no UVs by default.

**UV, atlas, paint.** `box_uv` (720); `write_atlas(size=1024, grid=(8, 4))` (738); `atlas_material` (778); `flat_material` (797); `grey_material` (927); `swatch_uv(margin=0.07)` (819); `cell_uv` (849); `tone(a=0.45, b=0.85, top=0.10)` (855); `flat` (870).

**Mesh build.** `to_mesh` (943): every face smooth, edges above `SHARP` marked sharp unless the piece is soft (973-977). `bake_weighted_normals` (985): `keep_sharp`, weight 50. `build_objects` (1004).

**Export.** None in the kit. `desk_set_common.export_raw` (342-359) is the only raw export.

## 2. `jamnova_forms.py` and `jamnova_method.py`

**forms** is marked "EXPERIMENTAL (C48, awaiting review)" (line 7). Everything returns a bmesh that goes into `kit.Piece.of`.
- Surfaces: `loops(rings, wrap)` (51), `shell` (114), `sweep(path, section)` (127), `quad_ball(cuts=6)` (150).
- Sections: `resample` (88), `superellipse` (103), `polar` (231), `rounded` (253), `respace` (453).
- Moving a surface: `bulge` (169), `ridge` (175), `sculpt` (186), `warp` (195), `relax` (401).
- Patches: `region` (204), `to_circle` (215), `to_outline` (274), `slice` (294), `recess` (305, two `inset_region` calls), `tagger` (323), `tunnel` (334), `seam` (583).
- Fitting: `caster` (264, BVH ray cast).
- Union: `weld(a, b, radius=0.06, segs=3)` (346): `kit.fuse` plus a bevelled seam.
- Subdivision: `subdivide(bm, levels=1, hold)` (374): SUBSURF modifier, Catmull-Clark, per-edge crease, evaluated then removed.
- Poured layers: `drape` (411), `drips` (440), `columns` (469), `pour` (514), `glaze_ring` (553).

Limits stated in comments: `tunnel` needs "borders of one edge count" (336); `slice` can leave "an edge too short to inset from" (298); `drape` and `pour` tuck "into the wall" and are "closed inside the block", so a poured layer is its own closed surface set into its host.

**method** is marked "DRAFT (C50, awaiting review)" (3). It holds per-component briefs (`brief` 130, `minor` 165), a `TREATMENTS` table naming a technique per kind (60-117) and `measure` (340). `measure` returns pieces, `pushed` ("pairs of pieces sunk into each other deeper than SINK", `SINK = 0.004`, line 43), `blobs` (pushed pairs where both are smooth forms), slight pieces and shading share. `EXPECT` ranges (49-50) are "read off approved assets".

## 3. How each build is constructed

**Call sites by kind.** These are static counts: a site in a loop or helper counts once. Local wrappers are counted by what they emit, checked against each helper body: `box` is prism plus chamfers (`camera_tiers.py:78`); `knob`, `disc`, `rod` are lathes (97-107); `profile` is prism plus chamfer (`desk_setup_v3.py:89`); `beam` is a two-section loft and `spindle`, `ball` are lathes (`camera_tiers_v4.py:90-107, 376`). The boolean column is explicit cuts plus bodies cut once on closing.

| Script | Box-like | Turned | Pipe | Loft, 3+ sections | forms surface | Hand verts/faces | Subdivision | Boolean | Chamfer/bevel | forms surface ops |
|---|---|---|---|---|---|---|---|---|---|---|
| `gaming_pc_hs_v3` | 67 | 16 | 2 | 0 | 0 | 7 | 0 | 5 | 21 | 0 |
| `pc_tiers_v2` | 159 | 30 | 2 | 0 | 0 | 0 | 0 | 13 | 28 | 0 |
| `desk_setup_v3` | 69 | 19 | 0 | 5 | 0 | 0 | 0 | 1+9 | 9 | 0 |
| `desk_setup_v4` (new mouse only) | 3 | 1 | 0 | 5 | 0 | 0 | 0 | 0 | 2 | 0 |
| `desk_tiers_parts` | 38 | 12 | 0 | 6 | 0 | 0 | 0 | 1+5 | 8 | 0 |
| `desk_tiers` | 130 | 22 | 0 | 0 | 0 | 0 | 0 | 0+26 | 25 | 0 |
| `desk_tiers_v2` | 165 | 38 | 0 | 1 | 0 | 0 | 0 | 1+31 | 28 | 0 |
| `camera_tiers` | 170 | 121 | 0 | 0 | 0 | 0 | 0 | 4+17 | 11 | 0 |
| `camera_tiers_v2` | 164 | 126 | 0 | 0 | 0 | 0 | 0 | 1+21 | 5 | 0 |
| `camera_tiers_v3` | 173 | 116 | 0 | 0 | 0 | 0 | 0 | 1+21 | 5 | 0 |
| `camera_tiers_v4` | 241 | 150 | 0 | 6 | 0 | 0 | 0 | 1+12 | 41 | 0 |
| `camera_tiers_v5` | 267 | 203 | 7 | 6 | 0 | 8 | 0 | 2+10 | 46 | 0 |
| `camera_tiers_v6` | 23 | 23 | 0 | 0 | 14 | 0 | 2 | 0+1 | 4 | 14 |
| `camera_tiers_v7` | 27 | 33 | 1 | 1 | 17 | 0 | 2 | 0+1 | 5 | 15 |
| `camera_tiers_v8` | 0 | 19 | 0 | 0 | 11 | 0 | 6 | 0 | 0 | 24 |
| `form_studies` | 18 | 9 | 0 | 0 | 6 | 0 | 1 | 3 | 6 | 29 |

- The six multi-section lofts in v4 and v5 are all three-section polygons (crystals, vent, dais: `camera_tiers_v4.py:726, 905, 978, 996, 1024, 1034`), so they are faceted too.
- The only curved lofts in approved code are the mouse bodies and the keycaps.
- No listed build script creates a modifier or calls `bpy.ops`. Modifiers live in the kit (BOOLEAN `jamnova_kit.py:598`, WEIGHTED_NORMAL 988), forms (SUBSURF `jamnova_forms.py:386`) and prep (DECIMATE `roblox_prep.py:159`). `bpy.ops` appears only in `export_raw` (349, 355).
- Direct `bmesh.ops` in builds: one each in v5 (1161), v6 (135) and v7 (184).

**Closed pieces per exported asset** (median, range in brackets):

| Family | Assets | Objects | Closed pieces | Triangles | Largest piece, share of triangles |
|---|---|---|---|---|---|
| Benchmark PC | 1 | 29 | 162 | 15,744 | 3% |
| PC tiers v2 | 9 | 11 | 40 (27-172) | 4,136 (1,830-17,598) | 10% |
| Desk setup v4 | 5 | 14 | 19 (11-69) | 1,944 | 15% |
| Desk tier desks | 16 | 10 | 40 (13-104) | 1,902 | 12% |
| Desk tier keyboards | 10 | 10 | 98 (45-112) | 2,522 | 12% |
| Desk tier mice | 18 | 8 | 12 (8-14) | 2,225 | 33% |
| Cameras v1 | 10 | 12 | 31 (15-90) | 3,151 | 11% |
| Cameras v3 | 10 | 24 | 47 (23-108) | 5,343 | 9% |
| Cameras v4 | 10 | 27 | 52 (27-106) | 4,104 | 8% |
| Cameras v5 | 10 | 28 | 68 (27-148) | 5,098 | 8% |
| Cameras v6 | 2 | 28 | 45, 103 | 7,508, 11,292 | 43%, 25% |
| Cameras v7 | 2 | 28 | 46, 101 | 8,430, 11,596 | 28-41% |
| Cameras v8 | 3 | 10 | 10 (8-13) | 2,538 (2,440-6,178) | 29-39% |

**Welded or pushed.** Pushed, everywhere.
- `to_bm` gives each piece its own vertices (`jamnova_kit.py:264-274`), and the kit docstring says "Whole closed solids pushed into each other" (28).
- All but 8 of the several thousand pieces I measured are closed.
- `fuse` has one call site in the listed builds (fan rotor, `gaming_pc_hs_v3.py:234`). `forms.weld` appears only in `form_studies.py` (two sites) and never in v6, v7 or v8.

**Stored audit: pushed pairs and blobs.**

| Asset | Pieces | Pushed pairs | Blobs |
|---|---|---|---|
| Benchmark PC | 162 | 84 | 0 |
| Approved camera 06-v3 | 55 | 14 | 0 |
| Approved camera 07-v3 | 44 | 14 | 0 |
| Camera 07-v4 | 81 | 92 | 0 |
| Camera 07-v5 | 106 | 136 | 36 |
| Camera 07-v6 | 103 | 132 | 35 |

The v7 review records 34 blobs for the skull camera (`art/references/renders/camera-tiers-v7/review.md:157`). The gaming chair, which `jamnova_method.py:48` calls "the approved chair", has 14.

## 4. Colour and texture

- **Path to a face.** `Asset.add(name, swatch, *items)` (`desk_set_common.py:303-306`) makes Pieces. `to_mesh` asserts "every piece needs a swatch cell" (`jamnova_kit.py:961`) and runs `swatch_uv` per piece. U is the centre of one atlas cell and V follows height (819-846). A swatch may instead be a function `(position, face normal, face centre) -> (u, v)`.
- **One material per asset.** `atlas_material` wires the image to Base Color only, with constant Roughness 0.6 and Metallic 0.0 (778-794). An optional second flat material covers see-through parts (`flat_material` 797; `GLASSY`, `camera_tiers_v4.py:1064`). Every GLB measured has one image and at most two materials.
- **Atlases.** 1024 x 1024, an 8 x 4 grid of vertical gradients. The first is painted in Blender with numpy (`write_atlas` 738). Later ones are painted outside Blender with Pillow by the `*_atlas.py` scripts (`camera_tiers_v4_atlas.py:21`, `SIZE, SS = 1024, 4`), one atlas per tier from the desk tiers onward.
- **Screens.** Painted into unused cells and mapped flat by `screen_uv` (`desk_setup_v4.py:72-81`; regions of 384 x 256 and 256 x 256 px, cameras 256 x 128).
- **Not present anywhere.** UV unwrapping, baking, normal or bump maps, vertex colours, roughness or metalness maps, a second texture.
- **Colour inside one mesh** (v6 to v8) is chosen by position tests: `forms.tagger` (`camera_tiers_v7.py:215, 268`), `banded` (`camera_tiers_v8.py:152-171`).

## 5. Pipeline constraints

- **`export_raw`.** `export_scene.gltf(..., export_format="GLB", use_selection=True, export_apply=True, export_yup=True)`. No thresholds.
- **`roblox_prep.py` thresholds.** `ROBLOX_HARD_TRI_LIMIT = 20000` (35); `--max-tris` default 10000 (46); `--tex-size` default 1024 (47).
- **Decimation.** `budget = min(args.max_tris, ROBLOX_HARD_TRI_LIMIT)`, then per object `decimate_to` (153-163): a COLLAPSE modifier with `ratio = max(0.01, (max_tris / current) * 0.98)`. The warning text is "exceeds Roblox's 20,000 limit".
- **The budget is per mesh object when parts are kept.** The manifest field is `max_tris_per_mesh: 10000`. `camera-tier-07-v7` has 11,596 triangles in 29 meshes (largest 3,304), no warnings, `roblox_ready: true`.
- **Welding.** `weld_and_fix` notes that welding a hand-built mesh "re-bases the custom normals ... (up to 45 degrees measured on gaming-pc v3)", hence `--keep-normals` (133-135).
- **Textures.** `clamp_textures` scales down any image above the limit (194-212). There is no cap on the number of materials or images. FBX export uses `mesh_smooth_type="FACE"` and `embed_textures=True` (216-235). A warning fires above 20 MB (356-357).
- **`check_glb.py`.** Prints triangles, UV presence, base colour factor, alpha mode and image counts, with an optional flipped-face and normal-drift comparison (90-113). It enforces nothing.

**Inference.**
- Nothing blocks subdivision, dense sources or more textures, and nothing supports them.
- The one hazard is the collapse decimator on any single mesh above 10,000 triangles, which would hit a subdivided hero mesh.
- Swatch UVs give each piece a constant U, so its UVs cover no area; a normal or detail map cannot be laid on a swatch-mapped piece without a second mapping.

## 6. Absent operations (grep over all 46 scripts)

- **None found:** voxel remesh, decimate in any build, sculpt mode, shrinkwrap or retopology, curve objects with bevel, geometry nodes, UV unwrap or packing, bake, normal maps, vertex colours, mirror or symmetrize, solidify, displace, lattice, convex hull, spin or screw, face-extrude operators.
- **Present but narrow:** boolean with cleanup (kit); union with a filleted seam (`forms.weld`, study only); subdivision, inset, bridge, vertex smoothing and ray casting (forms only).
- Symmetry is written as `for sy in (-1, 1)` loops.

## 7. Does the API shape the result?

**Evidence.**
- Every kit solid is an outline in a plane pushed along that plane's normal (`prism`, `ring`, `loft`, `lathe`) or a constant round section along a path (`pipe`). No kit function moves the vertices of a finished surface, insets or extrudes a face, or subdivides.
- The loft docstring discourages curvature in main masses: "bulging the main masses is what made the first PC read as inflated" (296-297).
- The cheapest call is axis-aligned by signature: `box(x0, x1, y0, y1, z0, z1, ...)` (`camera_tiers.py:78`). Four of the five standard frames are axis-aligned (`desk_set_common.py:35-38`).
- The themed versions added one-line organic helpers built from the same primitives rather than new operations: `bone` is a spindle plus four balls (`camera_tiers_v4.py:633-635`), and `drips` returns a flat 2D outline (389).
- A modelled form costs far more lines than a primitive one. `skull_form` is 77 lines (`camera_tiers_v7.py:142-218`). The studies' modelled casing is about 54 lines against about 15 assembled.
- A part is a closed `Piece` with one swatch, and objects are split by colour.
- Defaults fix a look: all faces smooth with a 40-degree sharp rule, weighted normals, one-segment chamfers, 10-sided rounds, one gradient per piece.

**Inference.** A colour change is cheapest as a new closed piece, which pushes towards more pieces. The v8 `banded` painter exists to work round that.

**One continuous form built from several primitives.**
1. v4 skull: one flat extruded outline, `chamfer(prism(FX, ccw(skull), 0.80, 1.26), ...)` (662), with fangs and jaw as more flat prisms (668-672).
2. v5 skull: a lathe sphere with a spindle brow, ball cheeks, two soft boxes for jaws and spindle teeth pushed in (`camera_tiers_v5.py:822-831`).
3. v4 icing: a box plus four flat drip prisms, one per face (564-569). The cream swirl is four stacked lathes (582-583).
4. v4 horns: two beams with balls at the joints (1004-1008). v5 volcano: three stacked lofts (1231-1233).
5. Still in v7: the spine is five soft boxes placed by ray hits (331-335).

**Where primitive assembly fits.**
- PC chassis: one ring prism with nine holes cut in one pass (`gaming_pc_hs_v3.py:257-270`).
- Fan: ring, spokes and hub (201-235).
- Lenses: stacked turned rings (`camera_tiers.py:191-218`).
- Keycaps: three-section lofts in a pocketed plate (`desk_setup_v3.py:341-344`).
- Inferno desk: basalt columns are hexagonal prisms and the slab is a jagged prism (`desk_tiers.py:586, 617`). This is a themed asset whose subject is itself faceted.

## 8. Approved against experiments

**Approved scripts do, experiments mostly do not:**
- Cut each host once and seat parts in the cut. Seat, line and pocket call sites: cameras v1 34, v3 35, desk tiers 39; v4 9; v5 7; v6 0; v7 0; v8 0. (v4 and v5 add about 14 more through `screen` and `window`.)
- Chamfer chosen edges with `where=`.
- Build the one curved approved form, the mouse, as several lofts that share the same section functions so the shells fit the chassis by construction (`desk_setup_v4.py:137-188`), with hard lines marked along it (`lines`, 120). It measures 0 blobs.

**Experiments do, approved do not:**
- v4 and v5 overlap closed pieces without pockets. That is about 1.1 to 1.3 pushed pairs per piece against 0.25 to 0.5 for the approved PC and cameras; the approved keyboard and mouse are near 0.9.
- v5 turns the overlapping pieces smooth, which produces the blobs.
- v6 to v8 use ring and sweep surfaces, displacement fields, recesses, creased subdivision and ray-cast fitting.
- v8 drops seating, chamfers and booleans altogether: 8 to 13 pieces per camera.

**Observations (inference, not a redesign).**
- Piece count does not separate approved from criticised. The benchmark PC is the most assembled asset in the project.
- What differs in the code is the subject (manufactured assemblies against organic and fluid forms), how pieces meet (seated in cut pockets against overlapped) and smooth pieces pushed into smooth pieces.
- **Preserve:** the seating grammar and the shared-section loft method of the mouse.
- **Refine:** forms pieces are still separate closed surfaces set against kit hosts, never welded to them.
- **Missing:** any UV layout, bake or normal-map path; any mesh budget step other than prep's collapse decimator; mirror and curve tools.