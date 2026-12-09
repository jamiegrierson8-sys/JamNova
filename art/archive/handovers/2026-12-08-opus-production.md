# Handover: `experiment/opus-production`

Prepared 2026-12-08 at the user's request (C73, in full in
`art/archive/record/requests/2026-12-08-c73-desks-approved-opus-branch.md`).

## What this is

A copy of the production system exactly as it stood when the painted desks were approved:
branch `experiment/opus-production`, cut from `bddcfca` on `experiment/framework-and-toolkit`,
in the worktree `.claude/worktrees/opus-production`. The user wants to learn whether Opus can
run this system to the same artistic standard at lower cost. The only thing meant to differ
is the model, so:

- Do not simplify, reorganise or optimise the framework, toolkit or workflow.
- Do not produce an asset until the user gives a brief.
- Sub-agents are part of the test: run them on the same model as the session (a fork does).
- The baseline is the worktree `.claude/worktrees/framework-v2` (branch
  `experiment/framework-and-toolkit`) and the main checkout `$JAMNOVA`. Never
  edit, commit to or push either from here. Work only in this worktree and on this branch.

## Read first

`CLAUDE.md`, then `art/GUIDE.md`, `art/KNOWLEDGE.md`, `art/REFERENCES.md`, `art/TOOLKIT.md`.
The user's words are in `art/archive/record/direction.md` (C1 to C73). The three painted
collections are the worked examples and the standard to match:

| Collection | Scripts in `pipeline/blender/builds/` | Review |
|---|---|---|
| Cameras | `camera_v10_*.py` | `art/references/renders/camera-tiers-v10/` |
| PCs | `pc_tiers_v3.py`, `pc_v3_*.py` | `art/references/renders/pc-tiers-v3/` |
| Desks | `desk_tiers_v3.py`, `desk_v3_*.py` | `art/references/renders/desk-tiers-v3/` |

The desks' review also holds the brief given to the parallel builders (`builders-brief.md`).

## What is here

- Tracked: the whole framework, toolkit (`pipeline/blender/`, the painter `jamnova_paint.py`,
  the inspector `jamnova_inspect.py`), shared parts and art libraries, build scripts, tests,
  the CLI `bin/jamnova`, and the record.
- Copied from the baseline worktree, not tracked (git-ignored): `assets/blender/` (finished and
  source scenes), `assets/textures/`, `assets/roblox-ready/`, `assets/generated/blender/`
  (raw exports, inspection reports, sheets), the user's reference pictures in
  `art/references/user/` and the restricted references. Reference pictures and restricted
  packs must never be committed: the repository is public.
- Not copied: scratch folders of earlier runs and logs.

## Verified on 2026-12-08, in this worktree

- `bin/jamnova doctor`: 23 of 25, the same result as the baseline. The two failures
  (`.mcp.json`, `vendor/world-builder`) also fail there and the equipment production does not
  use them; they exist in the main checkout if ever wanted.
- Desk tier 1 rebuilt from its scripts (art, parts, painting, inspection): 0 findings, and both
  textures identical, pixel for pixel, to the approved ones.
- Toolkit tests: 7 of 7 files pass.

## Commands

Run everything from this worktree's root.

- Tests: `JAMNOVA_STORED=$JAMNOVA python3 pipeline/blender/tests/run.py`
- One desk while working: `/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python pipeline/blender/builds/desk_v3_run.py -- N [--source|--fast] [--close] [--inspect]`
- A whole collection: `... --python pipeline/blender/builds/desk_v3_collect.py` (likewise
  `pc_v3_collect.py`, `camera_v10_collect.py`); about 50 minutes for the desks
- Art scripts: `cd pipeline/blender/builds && uv run -q <name>_art.py`
- Export for Roblox: `bin/jamnova prep assets/generated/blender/<slug>/<slug>.glb --slug <slug> --source-units studs --keep-parts --keep-normals --no-preview`, then
  `uv run -q scripts/check_glb.py assets/roblox-ready/<slug>/<slug>.glb assets/generated/blender/<slug>/<slug>.glb`

The production order that worked (TOOLKIT, "Another kind of asset"): shared modules and tier 1
first, as far as Studio; the rest in parallel, one builder a tier, each in its own two files;
all seen side by side at one scale and the weak ones sent back; then collect, prep, upload,
Studio, review, backup, and present with the weaknesses stated.

## Standing rules the user has set

- Only the user's words make something approved. Approved assets, their scripts, textures,
  exports and scenes are never edited; a new version is built beside them.
- Commit or push only when the user asks. Never merge into main. Never bare `git stash`.
- Roblox: uploads are permanent. Only new Model assets, to the personal account, placed only in
  the private test place (placeId 76060754118731); never overwrite an asset, never touch an
  existing game, never change Studio's MCP permission settings, save the place only on the
  user's yes. Upload route and Studio facts are in TOOLKIT, "Roblox facts".
- No real maker's names, logos or interfaces on assets. Third-party material needs a licence
  that permits the use (REFERENCES, "Licences").
- The user's own open Blender (port 9876) is never touched; background Blender only.
- Secrets in `.env` are never printed; the user's details never go to outside services.
- Equipment scale: desk top at 2.95 studs; the mouse is 0.581 x 0.903 x 0.336 studs (C44,
  strict); desks carry no PC or chair.
- Judge your own pictures as the user would before presenting, and state the weaknesses.

## To start

Open a session on this folder with Opus selected and give it the brief. Backups of the
approved collections are in `$JAMNOVA/backups/2026-12-08-painted-*/`.
