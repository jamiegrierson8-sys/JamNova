# References and the state of the work

What to look at, how much each reference weighs, where every asset stands, and what each
third-party pack's licence allows. The reasoning behind the weights is in [GUIDE.md](GUIDE.md).

## What to look at

References are chosen for the job in hand, not from one ranking. For any asset, three things
are put up together (GUIDE, "Start from a picture"): what it should resemble, the standard
already reached, and how this kind of thing is built.

**1. What it should resemble.** The user's pictures for the asset lead when there are any: a
brief's concept images, `references/user/`, and the restricted folders named in its request
(the camera ladder's five pictures and concept sheet, C61 and C62, in
`references/restricted/camera-collection-c61/`; the PC and creator-house concepts likewise).
They are other people's work, kept out of git.

**2. The standard already reached: the benchmark set and the approved assets** (below). The
benchmark set in one picture, from the player's view and at one presentation:
`references/benchmark/benchmark-sheet.png` (made by `pipeline/blender/benchmark_sheet.py` from
the stored exports). It shows a standard of quality, not a style or a theme.

- The lava desk and its Inferno Throne (`desk-tier-10-v3`, `chair-tier-10-v1`): the absolute
  benchmark for how an individual asset is designed and judged, in every category and tier,
  and the deciding reference where other guidance is ambiguous (C90). Take their judgement,
  commitment, colour confidence and coherence; not their theme, glow or palette.
- The cyber and luxury desks (`desk-tier-09-v3`, `desk-tier-08-v3`), exceptional each in its
  own way (C93; read one by one in the C93 study); the painted cameras (`camera-tier-NN-v10`,
  "our new artistic benchmark", C63; "absolutely fantastic", C91), the standard for geometry,
  painting, material and fidelity to a picture. The C93 heroes (C94) are successful work and
  show restrained wood, tailored softness and extreme colour, but are not benchmarks (C101).
- The nearest approved asset of the same kind: the starting point for new work of its kind,
  not the ceiling.

**3. How this kind of thing is built**, by job:

| Job | Look at | What it teaches |
|---|---|---|
| A machined or assembled body: hardware, consoles, appliances | **The sci-fi pack** (`assets/reference/packs/scifi-props/Sci-Fi_Props.blend`): terminal 014 (one console surface holding a deck, a rolled lip, a leaning screen wall, sloping cheeks), vending machine 001 and generator 002 (openings, notches, a lip and a handle that belong to the body), security camera 013 (an eight-sided housing, soft only in its shading), turret 008 (a shroud round concentric rings, top-heavy and standing) | the strongest external reference for how well such a thing is designed and made: deliberate shells, considered transitions, features that belong to the form (C55, read with C60). Not its subject matter or its muted palette, and not a shape vocabulary to apply |
| Soft furniture, upholstery, wood, drawn material, colour by context, a world that holds together | **The C93 packs**: Sweet Land, Inferno World, Asgart's wooden furniture, Quaternius's furniture; read in [the C93 study](research/reference-pack-study-c93.md) (47 studied, 284 surveyed in C95) | soft forms on a small budget, drawn grain and figure, saturated darks, a theme carried into the category |
| How a top simulator signals value | **The Pet Simulator picture** (`references/user/investigation-2026-12-07/`) and the C81 screenshots (`references/restricted/style-research-c81/`) | colour, painted pattern, glow, thick trim; rooms and architecture |
| Background and gameplay props on a budget | **KayKit and Quaternius packs**; the three Roblox games and the first KayKit study ([ROBLOX_GAMES.md](archive/studies/ROBLOX_GAMES.md), [MODELS.md](archive/studies/MODELS.md)) | designed bodies on a small budget, the gradient atlas, trim sheets; never the measure for a hero |

Open the sci-fi pack in a scene of its own (`pipeline/blender/ref_view.py`), look at the mesh
and its wireframe as well as the picture, and close it without saving: only when a body's
construction needs it, not for every capture. `pipeline/blender/ref_study.py` measures any
model the same way, ours or a pack's (triangles, shading, edges, texels a stud, colours by area
and value range, one sheet); it opens pack files read-only with `--disable-autoexec`; pass
`--metres 0.28` for our exports, which are in studs. Pictures of the packs stay in
`references/restricted/` (`pack-study-c93/`, `pack-survey-c95/`); nothing is copied from them.

A verdict given after a presentation changes the asset's row below in the same turn
(LESSONS L-058). Approved and judged work is never edited, and every row below is covered by a
reproduction test (TOOLKIT, "Tests").

## Approved assets

The consolidated library (C85): every approved and milestone asset as one Model per object in
the private place's `Workspace.JamNovaAssetLibrary`, and in
`assets/blender/JamNova_Master_Asset_Library.blend`; see
[the handover](production/asset-library/HANDOVER.md).

Never edited. Exports (`assets/roblox-ready/<slug>/`) and scenes (`assets/blender/`) are
git-ignored and exist on disk in the main checkout; the painted cameras' are in the
experimental worktree, with `assets/blender/cameras.blend` holding all ten finished and
`cameras-source.blend` their parts, and are backed up in the main checkout's `backups/`:
`2026-12-08-painted-cameras/` as accepted in C64, `2026-12-08-painted-cameras-c67/` as
corrected after Roblox. The painted PCs' are there too (`pcs.blend`, `pcs-source.blend`),
backed up in `2026-12-08-painted-pcs/`; the painted desks' likewise (`desks.blend`,
`desks-source.blend`), backed up in `2026-12-08-painted-desks/`. Reviews and captures are in `references/renders/<folder>/`.

| Asset | Approved | Built by | Why it works |
|---|---|---|---|
| Ten painted cameras `camera-tier-NN-v10` | C63 "This is our new artistic benchmark"; C64 "extremely happy with the final camera collection" (tier 10 in its second version). C67, seen in Roblox: "The artistic direction, colours, silhouettes and overall designs are approved"; slits, flicker and the radioactive camera's texture were corrected in a quality pass. C68, after the corrected import: "now considered artistically and technically approved" | `camera_v10_tNN.py` and `_art.py`, on `camera_tiers_v10.py` and `jamnova_paint.py` | Each built after a picture, with its own construction; one mesh with one painted texture (the radioactive camera's pipe apart, for Neon); material told by painted light, edges and wear; displays and marks as pictures. Review in `references/renders/camera-tiers-v10/` |
| Ten painted PCs `pc-tier-NN-v3` | C71 "I'm very happy with the PC collection", after seeing them presented and placed in the private Roblox test place | `pc_v3_tNN.py` and `_art.py`, on `pc_tiers_v3.py`, `pc_v3_parts.py`, `pc_v3_artlib.py` and `jamnova_paint.py`; all rebuilt by `pc_v3_collect.py` | Each built after its own concept picture (C70), with its own silhouette and construction, not ten variations of one case; one painted mesh each, with a glass pane and glowing parts apart only where Roblox must treat them differently; internals seen through the glass are painted detail on simple parts. Review, asset IDs and Studio settings in `references/renders/pc-tiers-v3/` |
| Ten painted desks `desk-tier-NN-v3` | C73 "I am extremely happy with the entire desk collection. All ten are artistically approved", after seeing them presented with their weaknesses and placed in the private Roblox test place | `desk_v3_tNN.py` and `_art.py`, on `desk_tiers_v3.py`, `desk_v3_parts.py`, `desk_v3_artlib.py` and `jamnova_paint.py`; all rebuilt by `desk_v3_collect.py` | Each tier keeps its theme but is redesigned, not repainted: its own construction, materials and equipment, growing in size and spectacle up the ladder, the top tiers leaving realism; two painted meshes each (furniture, equipment) so a large setup stays sharp; faint edge highlights and natural material definition (C72). Review, asset IDs, Studio settings and accepted weaknesses in `references/renders/desk-tiers-v3/` |
| The creator house (C77 to C79): ten chairs `chair-tier-NN-v1` (the Inferno Throne `chair-tier-10-v1` is half of the C90 benchmark), ten camera stands, ten ovens, ten fridges, ten counter sets, islands, ten choppable foods, the Real or Cake props, kitchenware, baking, room furnishings and the three-stage house | C79 "approved as a first-version production milestone": a milestone, not a final verdict on every asset. C90 for the throne | `props_v1` modules (`chair_tNN.py`, `stand_tNN.py`, `oven_tNN.py` … and their `_art.py`), on `props_v1.py`, `soft_v1.py`, `cut_v1.py`, `props_artlib.py`; the house by `pipeline/roblox/creator_house_*.lua` | One build module for every family, with moving parts, sets and attachments for the game; the throne: one idea (an inferno seat) carried by construction, material, light and colour. Weaknesses in `production/creator-house/NEXT_PHASE.md`; assets and Roblox IDs in `CATALOGUE.md`; the consolidated library (C85) in `production/asset-library/HANDOVER.md` |
| Three experimental heroes (C93): `c93-hero-a-chest-v1` (honey chest), `c93-hero-b-tubchair-v1` (mustard tub chair), `c93-hero-c-scallop-v1` (pearl scallop throne) | C94 "I am pleased with all three experimental heroes. They demonstrate genuinely valuable artistic and technical progress"; C99 "successful artistic diversity". Not yet seen in Roblox | `c93_hero_a.py`, `c93_hero_b.py`, `c93_hero_c.py` and their `_art.py`, on `jamnova_soft.py`, `jamnova_material.py` and `jamnova_paint.py` | Each one idea, from study rather than a tracing: the chest's arched, exaggerated grain ("appropriate for our stylised aesthetic"); the tub chair's tailored upholstery, soft by silhouette and shading at 7,529 triangles; the scallop throne's "creative interpretation and geometry". One painted mesh and one 1024 texture each. Review and weaknesses in `references/renders/hero-study-c93/` |
| Benchmark PC `gaming-pc-hs-v3` | C33 "perfect… officially approved" | `gaming_pc_hs_v3.py` | A frame with cut corners and large openings; a rich, well-seated middle layer (fans, card, handle, side screen); crisp chamfers; value steps between neighbours |
| PC `gaming-pc-hs-v2` | C32, refined into the benchmark | `gaming_pc_hs_v2.py` | The balance of angular structure and round working parts |
| Nine PC tiers `pc-tier-NN-v2` | C36 | `pc_tiers_v2.py` | One chassis grammar; each tier adds light, openings and one silhouette idea |
| Ten cameras `camera-tier-NN-v3` | C40 (the stands were shown, not named) | `camera_tiers_v3.py`, on `camera_tiers.py` and `camera_tiers_v2.py` | Seated hardware, stepped lens rings, a base, secondary and accent colour each |
| Desk setup `gaming-desk-v4`, `monitor-v4`, `monitor-side-v4`, `keyboard-v4`, `mouse-v4` | C43 | `desk_setup_v4.py`, on `desk_setup_v3.py` | Substantial structure, painted screens, a tactile keyboard, a mouse of lofted shells |
| Ten desk setups, revised (`-v2`) | C45 "im a fan" | `desk_tiers_v2.py`, on `desk_tiers*.py` | Each desk shows its tier by itself; tier 8 was the user's favourite (C44); the top tiers leave realism |
| PC version 5 `gaming-pc`, chair `gaming-chair` | C24 "perfect", C27 | `gaming_pc.py`, `desk_set.py` | The earlier, softer style; the chair's smooth upholstery on a crisp frame |
| PC version 4 | C17 "broadly approved" | `gaming_pc_v4.py` | Superseded by version 5 |

The first desk set ("Desk V2", `desk_set.py`) was the baseline from C23 to C33, and its texturing
was liked (C25).

## Awaiting a verdict

| Work | State |
|---|---|
| Tier 2 desk and chair candidates `desk-tier-02-v4`, `chair-tier-02-v2` (C87) | Built beside the approved tier 2 by `desk_t02_v4.py`, `chair_t02_v2.py`; no verdict of their own (C89 spoke of tier 1). Not seen in Roblox. Review: `references/renders/desk-chair-revisions-c87/` |
| The garage stripped back, v2 pieces `garage-*-v2` (C84) | Built beside v1, architecture kept; no verdict before C85 paused room work. Review: `references/renders/garage-room-c84/` |
| Gaming chair `gaming-chair-v4` (C76, on the Opus branch `experiment/opus-production`) | The refinement pass on v3: the back's front is one moulding (no shoulder joins), padded quilted inserts with welts, cords and stitching, richer leather and fabric; same lights, glow and identity. Built by `chair_v4.py` and `chair_v4_art.py`; five meshes sharing one texture, 47,808 triangles. In the private test place beside v3 in front of desk tier 6 (saved, version 22). Not approved: review, numbers, asset IDs, the shoulder comparison and weaknesses in `references/renders/gaming-chair-v4/`; its new capabilities are documented there and not moved into the kit |
| Gaming chair `gaming-chair-v3` (C74, on the Opus branch `experiment/opus-production`) | Built by `chair_v3.py` and `chair_v3_art.py` on the desk and paint kit; one painted mesh and a painted LED mesh that glows through a SurfaceAppearance emissive mask. In the private test place in front of desk tier 6 (saved, version 20, C75). Judged in C76 ("promising", short of hero quality, shoulder artefacts); kept unchanged beside v4 for comparison: `references/renders/gaming-chair-v3/` |

## Judged and kept, not approved

Kept exactly as judged, for comparison. Some are imported by approved scripts.

| Work | Verdict |
|---|---|
| Cameras, first and second versions | C38 good at distance, plain close up; C39 colour flat. Both feed the approved third version |
| Cameras, fourth collection (themed) | C47 "good", a targeted pass asked for |
| Cameras, fifth to eighth versions | No verdict of their own. C52 restarted the collection, and C54 said the recent camera experiments showed the limits of my judgement and modelling. Treat as unsuccessful experiments |
| Desk setup, third version | C42 very close; polished into the approved fourth |
| Ten desk setups, first collection | C44 style good, designs revised |
| Form studies | C49 promising technique, looks below the approved standard |
| Nine PC tiers, first build | C29 too bubbly and toy-like; rebuilt |
| Test PC `gaming-pc-hs` | C31 right direction, overcorrected |
| PCs, versions 1 to 3; the style studies of C20 to C22 | Superseded; set aside by C23 |
| Reflex camera, three body shells (A Facet, B Shroud, C Deck) | C60: the approved camera preferred to all three; "generic low-poly props"; geometric novelty put before good design. Pictures and step files in `references/renders/reflex-shells/` |
| Camera `camera-tier-04-v9`: the approved tier 4 camera with its grip, small hardware and seams remade (C60) | C61 "a geometric improvement, but not a stylistic one". Built by `camera_tier_04_v9.py`; review in `references/renders/camera-tier-04-v9/` |
| Rocket microphone `c104-mic-a-v1` (C104, the word-led arm) | C106: "I actually think its brilliant"; "The integration of the microphone grille into the rocket body, the proportions, colour palette and launchpad are particularly successful". Kept as the C104 baseline, never edited. Built by `c104_mic_a.py` and `c104_mic_a_art.py` (Opus builder, Fable at its limit); not yet seen in Roblox. Research: `research/concept-experiment-c104/` |
| Tier 1 desk and chair candidates `desk-tier-01-v4`, `chair-tier-01-v2` (C87) | C89: "a tendency to overdesign assets when attempting to communicate personality, damage or visual humour". Built by `desk_t01_v4.py`, `chair_t01_v2.py`; review in `references/renders/desk-chair-revisions-c87/` |
| Three architectural corner scenes `arch-*-v1` (C82): Clubhouse, Pop Block Studio, Loft Garage | C83: the Loft Garage "my favourite of the three architectural experiments by a considerable margin". Built by `arch_a/b/c_shell.py` and `_fit.py`; review in `references/renders/arch-study-c82/` |
| The starter garage room, v1 pieces `garage-*-v1` (C83) | C84: "Strip the existing room back substantially … This is an exercise in restraint". Built by `garage_*.py`; review in `references/renders/garage-room-c83/` |

The full notes on each are in the [old index](archive/framework-until-2026-12-07/INDEX.md).

## Licences

The repository is public. Pack files sit in `assets/reference/packs/`, which git ignores.

| Material | Author and licence | What that allows | Kept out of git? |
|---|---|---|---|
| Sci-fi props (`scifi-props/`) | No licence in the file. Identified, with high confidence, as ithappy studios' "Sci-Fi Props" pack, sold under a royalty-free licence that forbids resale, redistribution and repackaging | Use by the purchaser, including as a study reference. I cannot verify the purchase | Yes: the pack, and every capture of it |
| KayKit Restaurant Bits 1.0, free (`kaykit-restaurant-bits/`) | Kay Lousberg, CC0 | Anything | Not required |
| Quaternius Fantasy Props MegaKit, standard (`fantasy-props-megakit/`) | Quaternius, CC0 | Anything | Not required |
| KayKit packs in `references/models/kaykit/` | Kay Lousberg, CC0 | Anything | Already in git |
| Fantasy Weapons, free sample (`fantasy-weapons-sample/`) | Arkast Studio. No sharing, no public repositories, no use to train AI | Use in the buyer's own projects | Yes. **No longer used** as a reference or as test input |
| Nature pack (`blends-nature/`) | No licence in the download. Probably Quaternius' "Ultimate Stylized Nature Pack" (CC0); not confirmed | Unknown until confirmed | Yes, until confirmed |
| Sweet Land (`ithappy-sweet-land/`, textures in `ithappy-tex-a/`), supplied by the user for the C93 study | ithappy studios. The user states the owners gave explicit permission for AI use, including training, and that the bundled terms are boilerplate (2026-12-10). The written one-time purchase agreement also permits AI assistants such as Claude Code to inspect and analyse the assets | Study, measurement and pictures for our own work | Yes: the pack, and every capture of it (the user's standing rule for a public repository) |
| Inferno World, free version (`ithappy-inferno-world-free/`, textures in `ithappy-tex-b/`), C93 | ithappy studios, free asset policy; the user's statement as above | As above | Yes, likewise |
| Stylized Wooden Furniture (`asgart-wooden-furniture/`), C93 | Asgart, custom licence 1.0 (commercial use and modification; no sale, NFTs or AI training); the user's statement as above | As above | Yes, likewise |
| Ultimate Furniture (`quaternius-ultimate-furniture/`), C93 | Quaternius, CC0 (from the listing; the download carries no licence file) | Anything | Not required; kept beside the others |
| The Pet Simulator picture, and the user's other reference pictures | Third parties | Looking at them | Yes for new ones. Earlier ones are already on the public remote: the user's decision |

Nothing from any pack is copied into an asset: no mesh, no texture. Captures that show a
restricted pack go in `references/restricted/`, which git ignores, as it does the investigation's
figures 1, 2, 6, 7, 8, 9, 10, 12 and 13 and the reference pictures supplied since the cameras
began (`.gitignore` lists them).
