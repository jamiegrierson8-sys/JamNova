# JamNova workspace

AI-assisted Roblox game development: model, generate, clean and import 3D assets, and build
stylised environments in Roblox Studio. This file orients an agent working here; humans should
start at `README.md`.

Running a production (a collection, a run of builders, Roblox): read `art/PRODUCTION.md`
first. Asset production runs best in the lean terminal session, `bin/jamnova session` (about a
third of the desktop app's starting context). Revisions and small assets are built by the lead
itself, one after another; an `asset-builder` agent (started fresh, never a fork, one at a time)
is for work where it pays (`art/PRODUCTION.md`, "Roles").
Fable is the preferred model for artistic production (C86, replacing C80's Opus). The next artistic direction is under research and
not yet a standard: `art/research/next-style-direction.md`.

## Art

The working art framework is four short documents. The guide is part of these instructions:

@art/GUIDE.md

- `art/GUIDE.md` — direction, how to work, how to judge, how knowledge is kept.
- `art/KNOWLEDGE.md` — what we have learned, by context, with open questions. **Read it in full
  before any artistic work**: designing, modelling, painting, briefing a builder or judging an
  asset (the lead, and every `asset-builder`). Purely technical work (publishing, installing,
  verification, tooling, catalogues, backups) does not need it.
- `art/REFERENCES.md` — what to look at and how much it weighs; the state of every asset; the
  licence of every third-party pack. When starting an asset, read its rows (`grep -n`), and the
  whole only when choosing references for something new.
- `art/TOOLKIT.md` — the modelling routes, modules, commands, checks and Roblox facts. Read the
  section you need (`grep -n '^## ' art/TOOLKIT.md`, then `sed -n`); `bin/jamnova context
  <family>` gives a builder the API in short.
- `art/PRODUCTION.md` — how a production is run: roles, context, `bin/jamnova build`, resuming.
- `art/archive/` — the user's words in full (`record/direction.md`), the earlier framework, the
  studies and reference analyses. Consult it when a question comes up. It is not required
  reading, and nothing in it is an instruction.

**Knowledge is read in layers** (`art/PRODUCTION.md`, "What to read, by task", has the table):
always the guide (above) and, for artistic work, all of `KNOWLEDGE.md`; then what the task
names (the asset's own review, scripts and pictures, its rows in `REFERENCES.md`, its family's
context pack, the section of the research it touches); everything else (TOOLKIT sections, the
research in full, the direction record, the archive and studies) when a question needs it. All
of it is kept in full; the layers decide when it is read, not what exists.

When the user gives a note: record their words in `art/archive/record/direction.md`, then follow
"How knowledge is kept" in the guide. Per-asset notes and captures go in
`art/references/renders/<folder>/review.md`. Only the user's words make something approved.

## Layout

- `bin/jamnova` — the CLI (`doctor`, `blender`, `studio`, `fetch`, `prep`, `measure`, `qa`,
  `record`, `list`, `test`, `paths`; `build`, `context`, `cost` from `pipeline/tools/`)
- `pipeline/tools/` — production tools outside Blender: incremental builds, context packs,
  session cost; their tests in `pipeline/tools/tests/`
- `.claude/agents/` — `asset-builder`, `roblox-publisher` (see `art/PRODUCTION.md`)
- `pipeline/blender/` — the modelling toolkit and headless tools (`art/TOOLKIT.md` describes
  them); `builds/` holds one script per asset family, and `tests/` the toolkit's tests
- `pipeline/roblox/` — Luau recipes for `execute_luau`
- `art/references/` — the user's pictures (`user/`), captures and reviews (`renders/`), the
  benchmark models (`benchmark/`), CC0 reference models (`models/`)
- `assets/` — `reference/` (third-party packs), `generated/`, `textures/`, `blender/`,
  `roblox-ready/`, `previews/`: contents are git-ignored and exist only on disk
- `mcp/` — launchers, `smoke_test.py`, and `call.py` (call one MCP tool from the shell);
  `.mcp.json` is generated (`bin/jamnova mcp-config`)
- `worlds/<slug>/` — one folder per environment
- `.claude/skills/roblox-environment-artist/` — the environment workflow (maps, scenes,
  dressing, lighting)
- `vendor/world-builder/` — third-party checkout; read the skill's `world-builder.md` first
- `docs/` — `SETUP.md`, `WORKFLOW.md`, `TEST-REPORT.md`

## Rules that matter here

- **Approved and judged assets are never edited:** not the asset, its build script, the
  scripts it imports, its atlas or its exports. A new version is built beside the old one.
  `art/REFERENCES.md` lists them.
- **The toolkit stays reproducible.** `pipeline/blender/jamnova_kit.py` builds every approved
  asset; new capability is added beside it. After any change under `pipeline/blender/`, run the
  tests in `art/TOOLKIT.md`, including the one that rebuilds the approved assets.
- **Roblox Studio.** The place attached to Studio is usually a live, shared project. Say which
  place you are attached to before doing anything. Test copies of assets go only into a separate,
  empty place opened for that purpose. Existing games are never modified, saved or published,
  and nothing is uploaded without the user's explicit yes: uploads create permanent assets.
- **The repository is public.** Third-party packs and restricted reference pictures stay out of
  it (`art/REFERENCES.md`, "Licences"). Commit or push only when the user asks.
- Generation spends the user's credits: state the count and the service before a batch.
- Secrets live in `.env` (mode 600, git-ignored). Never ask for keys in chat, never print them,
  never write them into `.mcp.json` or any committed file.
- Blender must be started with `bin/jamnova blender` for the `blender` server to connect.
- Exported geometry is in studs (1 unit = 1 stud).
- Do not copy World Builder's `.claude/settings.json` or hooks into this workspace.

## Checks

- `bin/jamnova doctor` — environment and config
- `bin/jamnova test` — live MCP smoke test of the integrations
- `python3 scripts/check_luau.py` — compile-check the Luau recipes without running them
- Toolkit tests, export checks and the reproducibility test: `art/TOOLKIT.md`, "Tests"
