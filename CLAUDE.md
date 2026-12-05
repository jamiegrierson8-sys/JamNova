# JamNova workspace

AI-assisted Roblox game development: generate, clean and import 3D assets, and build stylised
environments in Roblox Studio. This file orients an agent working here; humans should start at
`README.md`.

## Layout

- `bin/jamnova` — the CLI (`doctor`, `blender`, `studio`, `fetch`, `prep`, `measure`, `qa`, `record`, `list`, `test`, `paths`)
- `art/` — the artistic standard and its memory: `ART_STYLE.md`, `LESSONS_LEARNED.md`, `QA.md`,
  `references/` (annotated reference library; `references/MODELS.md` and `references/models/`
  are the reference 3D models the user set as the standard, read-only; `references/TEXTURES.md`
  is what their textures teach, for use only when the user asks for texturing). See the next section;
  this is mandatory reading
- `.mcp.json` — generated MCP config (run `bin/jamnova mcp-config` after editing `.env`); servers:
  `Roblox_Studio`, `blender`, `meshy`, `tripo`, `fal-ai`
- `mcp/` — launchers, `smoke_test.py`, and `call.py` (call one stdio MCP tool from the shell)
- `pipeline/blender/` — modelling kit (`jamnova_kit.py`: use it for every scripted build),
  headless prep (`roblox_prep.py`), `measure_models.py`, Blender startup hook, and `builds/`
  (procedural prop scripts; `desk_set_common.py` is the shared palette, atlas and components
  of the desk set, `desk_set.py` its assets, the desk scene's
  layout and the asset lineup)
- `pipeline/roblox/` — Luau recipes for `execute_luau` (container, fit, style parts, scatter, lighting, audit)
- `assets/` — `reference/`, `generated/<provider>/`, `textures/`, `blender/`, `roblox-ready/`, `previews/`, `registry.jsonl`
- `worlds/<slug>/` — one folder per environment: brief, style bible, plan, captures, log
- `.claude/skills/roblox-environment-artist/` — the environment-artist skill; use it for any
  map, scene, prop or look-and-feel task
- `vendor/world-builder/` — third-party reference checkout; read
  `.claude/skills/roblox-environment-artist/references/world-builder.md` before using it
- `docs/` — `SETUP.md` (reproduce), `WORKFLOW.md` (pipeline), `TEST-REPORT.md` (what was verified)

## Art direction, learning and the quality gate

JamNova's assets are held to a written standard that is meant to improve with every assignment,
so that the user has to give less direction each time. These two files are part of these
instructions and are imported here:

@art/ART_STYLE.md
@art/LESSONS_LEARNED.md

If their contents are not already in your context, read both in full before doing anything else
on an art task. This applies to every modelling, generation, set-dressing and look-and-feel
task, however small.

1. **Before starting:** read `art/ART_STYLE.md`, the Rules in `art/LESSONS_LEARNED.md` and
   `art/references/INDEX.md`, and look at the benchmark images nearest the task. Before
   modelling, open the nearest reference models listed in `art/references/MODELS.md`.
2. **Before presenting anything as finished:** run the gate in `art/QA.md` — capture the fixed
   views in the viewport, look at them, critique them against the rubric, name at least three
   weaknesses, fix what can be fixed and look again. Do not wait for the user to point out
   visible problems. Do not render, add cameras or lights, or build presentation sheets
   (`bin/jamnova qa`) unless the user asks for renders.
3. **When presenting:** state the weaknesses that remain, every decision that rested on an
   assumption rather than confirmed direction, and every check that could not be performed.
4. **When the user responds:** decide whether the feedback is about this asset or about taste
   in general (`art/QA.md`, "Feedback"). General taste is recorded in `art/ART_STYLE.md`
   section 1 with the date and their words. A verdict updates the asset's status in
   `art/references/INDEX.md`.
5. **After every assignment:** add what was learned to `art/LESSONS_LEARNED.md` — mistakes,
   failed tool calls and scripts, techniques that worked — and turn repeated mistakes into
   rules. File the final renders and a `review.md` under `art/references/renders/<slug>/`.

Keep confirmed direction and your own assumptions separate: only the user's words make
something confirmed or approved. Before changing an asset the user has already seen, keep the
previous version.

## Rules that matter here

- **Desk V2 is the baseline** (the desk set's second pass; `art/ART_STYLE.md` C23). Iterate
  incrementally: one improvement at a time, evaluated by the user before the next. No sweeping
  changes to the workflow, the kit or the art direction unless explicitly requested. Refine
  what works; do not reinvent it. Earlier and later experiments are in git
  (`archive/style-experiments-2026-12-05`), not in the working tree.
- The Roblox place attached to Studio is usually a **live, shared project**. Say which place you
  are attached to before editing, build only inside `Workspace.JamNova_<slug>`, end edits with a
  ChangeHistory waypoint, and never save, publish or upload without the user's explicit yes.
  Uploads create permanent assets owned by the game's owner.
- Models are neutral grey by default. Texturing is opt-in: no UVs, atlases, colours or materials
  unless the user explicitly asks for them on that asset.
- Generation spends the user's credits: state the count and service before a batch.
- Secrets live in `.env` (mode 600, git-ignored). Never ask for keys in chat, never print them,
  never write them into `.mcp.json` or any committed file.
- Blender must be started with `bin/jamnova blender` for the `blender` server to connect.
- Exported geometry is in studs (1 unit = 1 stud); upload the `.glb` and verify size with
  `pipeline/roblox/fit_to_manifest.luau`.
- Do not copy World Builder's `.claude/settings.json` or hooks into this workspace.

## Checks

- `bin/jamnova doctor` — environment and config
- `bin/jamnova qa <slug> [--reference image]` — rendered multi-angle QA sheet; only when the user asks for renders
- `python3 scripts/check_glb.py <final.glb> <raw.glb>` — parts, triangles, size, whether any face flipped, and vertex-normal drift
- `bin/jamnova measure <slug or files>` — how a model is built (chamfer size, raw corners, piece tiers), to compare with `art/references/MODELS.md`
- `bin/jamnova test` — live MCP smoke test of all five integrations
- `python3 scripts/check_luau.py` — compile-check Luau recipes in Studio without running them
