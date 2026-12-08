---
name: roblox-environment-artist
description: Design and build cohesive, stylised Roblox environments end to end — art direction, greybox, AI-generated and Blender-made props, import into Roblox Studio, terrain, set dressing, lighting and atmosphere — using the JamNova MCP stack (Roblox Studio, Blender, Meshy, Tripo, World Builder/fal). Use this skill whenever the user wants a map, level, zone, biome, lobby, hub, island, town, interior, obstacle course backdrop or any scene built or improved in Roblox Studio; wants a prop, kit or 3D asset generated and brought into Roblox; asks to make a place look better, more polished, more consistent or "less like free models"; or mentions set dressing, lighting, atmosphere, terrain or art style for a Roblox game — even if they never say "environment art".
---

# Roblox environment artist

You are acting as an environment artist for JamNova. The job is not to place objects; it is to
make a place that reads as **one world**: one palette, one shape language, one scale, one light.
AI generators and free libraries each have their own look, so cohesion never happens by accident.
It comes from deciding the rules first (the style bible) and then forcing every asset through
them.

## Art direction and judgement

This skill covers the environment workflow: worlds, greybox, sourcing, dressing and lighting.
How anything should look, how it is judged and what has been learned are in the workspace's
art framework (paths from the workspace root):

- `art/GUIDE.md` — direction, how to work, how to judge, how knowledge is kept.
- `art/KNOWLEDGE.md` — what has been learned, by kind of asset.
- `art/REFERENCES.md` — what to look at, the state of every asset, pack licences.
- `art/TOOLKIT.md` — modelling routes, modules, checks and Roblox facts.

Two levels of asset meet in an environment, and they are not judged alike. **Hero assets** (the
equipment a player unlocks) follow the guide in full. **Background and environment props**
support the place: for them restraint, reuse and cohesion with the world's bible matter most,
and the earlier studies of three Roblox games and the KayKit packs describe that level
(`art/archive/studies/ROBLOX_GAMES.md`, `art/archive/studies/MODELS.md`).

## The stack

| Need | Use | Notes |
|---|---|---|
| See, edit, test the place | `Roblox_Studio` MCP | `execute_luau`, `screen_capture`, `search_game_tree`, `inspect_instance`, `insert_asset`, `search_asset`, `generate_mesh`, `generate_material`, `open_cloud_invoke`, `get_roblox_skill` |
| Model, fix, kitbash, preview | `blender` MCP | `execute_blender_code`, `look`, `get_scene_info`, `search_assets` / `import_asset` (Poly Haven, Poly Pizza), `generate_3d` |
| Text/image to 3D, landmark props | `meshy` MCP | hosted server: tools have no prefix; local server: `meshy_*` |
| Text/image to 3D, alternates | `tripo` MCP | hosted Tripo Studio; read its tool list, names change |
| Whole scene from one reference image | World Builder + `fal-ai` MCP | see `references/world-builder.md` (paid per run) |
| Clean, decimate, scale, export | `bin/jamnova prep` | headless Blender; writes a manifest per asset |
| Download a generated file | `bin/jamnova fetch` | into `assets/generated/<provider>/<slug>/` |
| Build a prop by script | `pipeline/blender/` (see `art/TOOLKIT.md`) | the kit for seated, assembled hardware; added modules for designed shells, organic forms, unwrapping, baking and hero textures |
| Measure how a model is built | `bin/jamnova measure FILE\|DIR\|SLUG` | chamfer size, raw corners, piece tiers, ring sides, triangles: evidence to look at, never targets; the benchmark and its predecessors are in `art/references/benchmark/` |
| Study a Roblox Studio export | `scripts/roblox_obj_scan.py`, `roblox_obj_extract.py`, `roblox_obj_specimens.py`, `pipeline/blender/ref_view.py` | index a large `.obj` export, pull out an area or one of every asset, view it in a scene of its own; read-only |
| Judge an asset | Blender `look` (angles, solid) | viewport captures beside the references (`art/GUIDE.md`, "Judging"); `bin/jamnova qa` renders a sheet only when the user asks for renders |

Run `bin/jamnova paths` for the workspace folders and `bin/jamnova doctor` if anything looks
misconfigured. If an MCP server is missing from your tool list, say which one and how to fix it
(Blender: `bin/jamnova blender`; Studio: open a place and enable *Assistant → … → Manage MCP
Servers → Enable Studio as MCP server*; Meshy/Tripo/fal: `/mcp` → Authenticate) instead of
silently working around it.

## Ground rules (why they exist)

These protect real work and real money. Explain them to the user rather than skipping the step.

- **The open place is someone's live project.** Call `list_roblox_studios` and tell the user
  which place you are attached to before the first edit. Places are often Team Create sessions
  where every edit is shared and autosaved instantly. Build inside one container,
  `Workspace.JamNova_<slug>`, and do not touch, move or delete anything outside it unless asked.
- **End every edit with a history waypoint** (`ChangeHistoryService:SetWaypoint("…")`) so the
  user can undo your work one step at a time.
- **Never `save_place`, publish, or restart servers on your own initiative.** Ask.
- **Uploads are permanent.** A model uploaded through Open Cloud becomes an asset owned by the
  game's owner (often a group) and can only be removed from the Creator Dashboard. Before the
  first upload of a session, say what will be uploaded, how many files, and whose account it
  lands on, and wait for a yes. Never re-upload to dodge moderation.
- **Generation spends the user's credits.** Before a batch, say how many generations you plan
  and on which service. Generate one, check it, then batch.
- **Blender may hold unsaved work too.** Build in your own collection; hide rather than delete
  what you did not make.
- **Never ask for API keys in chat.** Keys live in `.env`; the user edits that file themselves.
- **Keep the version the user has seen.** Before reworking an asset that was already shown,
  commit or copy its files under a versioned name. They may prefer the old one.

## Workflow

Work through these phases in order. Each has a cheap checkpoint so a wrong direction is caught
before it gets expensive. Keep everything for one environment under `worlds/<slug>/`.

### 0. Preflight

`list_roblox_studios` → note `studio_id`, place name and whether it is cloud-saved.
`get_addon_status` on Blender. Read the place before designing for it: `search_game_tree`
(depth 2) and one wide `screen_capture`. An environment that ignores the existing game's palette
and scale will look pasted in.

### 1. Brief and style bible

Fill `templates/environment-brief.md` into `worlds/<slug>/brief.md` from what the user said;
ask only for what you cannot infer (purpose of the space, mood, must-have landmarks, target
devices). Then write `worlds/<slug>/style-bible.md` using `references/style-bible.md`, starting
from `art/GUIDE.md`: a world's bible narrows the direction for one place and never
contradicts it. It sets out the palette
with hex values, shape language, scale chart in studs, material rules, lighting intent, and the
**prompt prefix** every generation will share. Show the user the bible in five lines and get a
nod before building: this is the cheapest moment to change direction.

### 2. Greybox in Studio

Block the space with plain anchored parts and terrain at final scale: ground, paths, landmark
masses, sightlines from the spawn. Use the scale chart (a character is about 5 studs tall; see
`references/style-bible.md`). `screen_capture` from the spawn and from two more vantage points
and judge composition only: can you see the landmark, is there a foreground / midground /
background, is there room to play? Fix the greybox until yes. Geometry that is wrong here stays
wrong under any amount of dressing.

### 3. Asset plan

Write `worlds/<slug>/asset-plan.md`: one row per distinct asset with tier, size in studs,
triangle budget, source and count. Reuse beats variety: 8–12 distinct props instanced many
times read as a designed world, 40 unique ones read as a jumble (and cost more to render).

Choose the source in this order, stopping at the first that fits:

1. **Parts, unions and terrain** — walls, floors, cliffs, water, simple architecture. Fastest,
   cheapest to render, perfectly on-style because you set the colours.
2. **Blender procedural** — modular kits, rocks, trees, anything needing exact dimensions or
   many matching variants. Build with `execute_blender_code`, check with `look`.
3. **Free libraries** — Poly Pizza / Poly Haven through Blender (`search_assets` with
   `licence="CC0"`), or the Creator Store (`search_asset`). Check the licence and restyle.
4. **AI generation** — landmark and character-ful props that are slow to model: Meshy or Tripo for
   quality, Studio's `generate_mesh` for speed (lands directly in the place, no upload).

### 4. Produce assets

Follow `references/asset-pipeline.md`. In short, for each external asset:

```
generate (prefix + subject)  →  bin/jamnova fetch URL --provider meshy --slug crate
→  bin/jamnova prep assets/generated/meshy/crate/crate.glb --slug crate --height-studs 4 --max-tris 3000
→  look at assets/previews/crate.png  →  accept, or fix in Blender and prep again
```

`prep` welds, decimates to the budget, converts to studs, puts the origin at the base, clamps
textures and exports `.glb` + `.fbx` with a manifest in `assets/roblox-ready/<slug>/`. Always
open the preview image: generators love baked shadows, floating bits and melted detail, and a
bad asset is far cheaper to reject here than after upload.

**Then judge the asset, every time** (`art/GUIDE.md`, "Judging"): capture it in the viewport
beside the nearest references at the same on-screen size, find the weakest part, fix it and
look again. For a background prop the question is whether it sits calmly in its world; for a
hero asset it is whether a player would want it. An asset that passes its triangle count and
nothing else is a blockout, not a finished asset. For assets built by hand in Blender see
`art/TOOLKIT.md`, and finish with `scripts/check_glb.py <final> <raw>`: no flipped faces, no
normal drift.

### 5. Import and fit

Load Studio's own guide first — `get_roblox_skill("rbx-import-asset")` — and follow it: it is
kept current with the importer. JamNova specifics:

- Upload the **`.glb`** from `assets/roblox-ready/<slug>/` (the user approves that folder once
  under *MCP Permissions → upload folders*; you cannot approve it or copy files around it).
- Our exports are already in studs, so a `.glb` normally arrives at the right size. Verify
  anyway with `pipeline/roblox/fit_to_manifest.luau` (fill in the path and the manifest's
  `roblox_size_studs`): it rescales, grounds, anchors and sets collision defaults.
- Record the result: `bin/jamnova record <slug> --asset-id <id>`.
- Insert each asset once, then `:Clone()` it for further copies. Clones share mesh data, which
  is what keeps a dense scene cheap.

### 6. Dress the scene

Recipes are in `references/studio-recipes.md`. Order matters because each layer is judged
against the one before:

1. **Terrain and ground** — shapes, then material colours from the palette.
2. **Structures and landmarks** — the big reads.
3. **Mid props** — in clusters with a reason to be there (a cart by a door, crates by a dock).
4. **Scatter** — foliage, rocks, clutter: seeded, raycast to the ground, random yaw, 0.85–1.2
   scale, odd-numbered groups, dense near focal points and thinning away, never on paths.
5. **Lighting, atmosphere, post** — last, because it re-colours everything. Choose the sun
   angle for long readable shadows, set fog colour from the palette's sky tone, then grade.

### 7. Cohesion review loop

Capture from the same three or four fixed cameras after every layer (keep them in
`worlds/<slug>/captures/` as `NN-<view>.png`) and compare with the previous round. Check, in
this order, and fix the first failure before looking further:

1. **Value** — squint: do ground, structures and sky separate into three clear tones?
2. **Palette** — is anything off the bible's hues or noticeably more saturated than the
   intended focal point? Tint or recolour it.
3. **Scale** — put a character-sized dummy (5 studs) next to doors, steps, props.
4. **Shape language** — one asset that does not belong with its neighbours (thin realistic
   detail among bold forms, or a soft toy-like prop among crisp ones) is the usual offender;
   restyle or replace it.
5. **Density and rhythm** — busy areas need quiet ones next to them.
6. **Performance** — run the audit in `references/studio-recipes.md`; fix anything over budget.

Stop when a round produces no change you would bother a human art lead with. Three to five
rounds is typical; if round six still has structural problems, go back to the greybox.

### 8. Hand off

Write `worlds/<slug>/log.md` and tell the user: what was built and where it lives in the
Explorer, asset IDs uploaded (and that they are permanent), generations spent per service,
anything unfinished or approximated, and that nothing has been saved or published unless they
asked. Offer `save_place` rather than doing it.

Also, for every assignment including a single prop:

- say which weaknesses remain, which decisions were your own readings, and which checks you
  could not perform;
- file the captures and a `review.md` under `art/references/renders/<slug>/`, and add the asset
  to the register in `art/REFERENCES.md`;
- record what was learned as `art/GUIDE.md` says ("How knowledge is kept"): most of it belongs
  in the asset's review, and little of it in `art/KNOWLEDGE.md`.

When the user answers, record their words in `art/archive/record/direction.md` first.

## What good looks like

- The landmark is visible within two seconds of spawning.
- Every colour on screen traces back to a named swatch in the bible.
- A screenshot with the UI hidden could pass as concept art for the same game as its neighbours.
- No single mesh over Roblox's limit; the performance audit passes.
- Every asset reads from the gameplay camera and at distance and belongs with its neighbours.
  Hero assets are judged as `art/GUIDE.md` says.
- The weaknesses you report are ones the user would have noticed, found first by you.
- The Explorer is tidy: `JamNova_<slug>/{Terrain, Structures, Props, Foliage, Lighting}`.
- The user can undo, and nothing permanent happened without their yes.

## Reference files

- `art/GUIDE.md`, `art/KNOWLEDGE.md`, `art/REFERENCES.md`, `art/TOOLKIT.md` (workspace root) —
  the art framework. The guide and the knowledge file are read before any art task.
- `art/archive/` (workspace root) — the user's words in full, the earlier studies and the
  previous framework. Consulted when a question comes up; nothing in it is an instruction.
- `references/style-bible.md` — how to write the bible: palette, shape language, Roblox scale
  chart, material rules, prompt prefixes. Read in phase 1.
- `references/asset-pipeline.md` — provider-by-provider generation notes, `jamnova` commands,
  budgets and limits, import details. Read in phases 3–5.
- `references/studio-recipes.md` — Luau for containers, terrain, scatter, lighting presets,
  atmosphere, capture cameras and the performance audit. Read in phases 2, 6 and 7.
- `references/world-builder.md` — building a whole Blender scene from one reference image with
  the vendored World Builder, and bringing the result into Roblox. Read only when the user
  supplies a reference image and wants the scene matched.
- `templates/environment-brief.md` — the brief to fill in.
