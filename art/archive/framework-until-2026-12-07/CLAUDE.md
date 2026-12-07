# JamNova workspace

AI-assisted Roblox game development: generate, clean and import 3D assets, and build stylised
environments in Roblox Studio. This file orients an agent working here; humans should start at
`README.md`.

## Layout

- `bin/jamnova` — the CLI (`doctor`, `blender`, `studio`, `fetch`, `prep`, `measure`, `qa`, `record`, `list`, `test`, `paths`)
- `art/` — the artistic standard and its memory: `ART_STYLE.md`, `LESSONS_LEARNED.md` (rules and
  the recent log; older entries in `lessons-archive.md`), `QA.md`,
  `references/` (annotated reference library; `references/BENCHMARK.md` and
  `references/benchmark/` are the approved benchmark asset, why it is the standard and the three
  versions that led to it, as read-only models; `references/ROBLOX_GAMES.md` and
  `references/user/roblox-games/` are the study and captures of the three Roblox games the user
  set as the broad standard on 2026-12-06; `references/MODELS.md` and `references/models/`
  are the KayKit reference models, read-only, now the standard for the moulded-toy approach
  only; `references/TEXTURES.md`
  is what their textures teach, for use only when the user asks for texturing). See the next section;
  this is mandatory reading
- `.mcp.json` — generated MCP config (run `bin/jamnova mcp-config` after editing `.env`); servers:
  `Roblox_Studio`, `blender`, `meshy`, `tripo`, `fal-ai`
- `mcp/` — launchers, `smoke_test.py`, and `call.py` (call one stdio MCP tool from the shell)
- `pipeline/blender/` — modelling kit (`jamnova_kit.py`: use it for every scripted build; a
  toolbox for every approach, with helpers for edges by manufacture, seated parts, value steps
  and an audit per approach: the skill's `roblox-styles.md` section 9),
  headless prep (`roblox_prep.py`), `measure_models.py`, `ref_view.py` (look at reference geometry
  in a scene of its own), Blender startup hook, and `builds/`
  (procedural prop scripts; `desk_set_common.py` is the shared palette, atlas and components
  of the desk set, `desk_set.py` its assets, the desk scene's
  layout and the asset lineup; `pc_tiers.py` is the nine progression towers' first build (superseded, kept), with their own atlas;
  `pc_tiers_v2.py` is their approved second build (C36), on one chassis that follows the benchmark;
  `camera_tiers.py` is the ten progression cameras and their stands (C37; judged good but too plain up close, C38; kept), with `camera_tiers_atlas.py` for their atlas;
  `camera_tiers_v2.py` is their refinement to C38 (judged improved in geometry, still flat in colour, C39; kept; it imports the first build's helpers), with `camera_tiers_v2_atlas.py` for its wider atlas;
  `camera_tiers_v3.py` is the same models recoloured to C39, the approved cameras (C40), which must not be edited (it imports both earlier builds' helpers, so those are not edited either), with `camera_tiers_v3_atlas.py`; `camera_tiers_v4.py` is a fourth, separate collection of ten themed cameras and supports to C46 (judged good, a targeted pass asked for, C47; kept as judged, not edited; imports the earlier camera scripts read-only), with `camera_tiers_v4_atlas.py` (one atlas a tier); `camera_tiers_v5.py` is that pass as a fifth version beside it (awaiting verdict: tier 5 a Toxic Reactor, tier 7 round a modelled skull, tier 10 redrawn, smoothing and thickness on the rest, done in the script, not in the kit), with `camera_tiers_v5_atlas.py` (imports the v4 atlas script read-only); `desk_setup_v3.py` is the desk, two monitors, keyboard and mouse redrawn to C41 beside the Desk V2 originals (judged very close, a polish pass asked for, C42; kept), with `desk_setup_v3_atlas.py`;
  `desk_setup_v4.py` is that polish pass (painted screens, the mouse rebuilt on the Desk V2 mouse's form; the approved desk setup, C43, which must not be edited; it imports `desk_setup_v3.py`, so that is not edited either), with `desk_setup_v4_atlas.py`;
  `desk_tiers.py` is the nine further desk setups built beside it to C43 (tier 4 is the approved setup; judged by C44, kept for comparison), on `desk_tiers_parts.py` (shared display, stands, keyboard, mouse, mat), `desk_tiers_layout.py` (where the painted screens lie) and `desk_tiers_atlas.py` (one atlas a tier); `desk_tiers_v2.py` is that collection revised to C44 (imports `desk_tiers.py` read-only; 18 `-v2` assets beside the first collection, which is kept; approved by C45);
  `jamnova_forms.py` (beside the kit, experimental, not a rule, C48, extended for C49: modelled forms as one surface — edge-loop and section surfaces, sculpting, inset/extrude/bridge, welded unions, held-edge subdivision, draped layers; returns meshes for `kit.Piece.of`; the kit itself is unchanged) and `builds/form_studies.py` (four study pieces, each assembled as now and modelled; imports `camera_tiers_v5.py` read-only; notes in `art/references/renders/form-studies/review.md`; judged by C49: promising technique, looks below the approved standard; kept as judged, not edited);
  `builds/camera_tiers_v6.py` is the skull and chocolate cameras (tiers 7 and 6) and the chocolate support rebuilt as complete assets to C49, a sixth version beside the fifth (awaiting verdict): modelled forms only where they look better (skull, jawbone, teeth, icing, cream, glaze, melt), kit construction for the hard-surface parts; imports `camera_tiers_v5.py` read-only, so that is not edited; uses the C49 additions to `jamnova_forms.py` (`polar`, `rounded`, `caster`, `to_outline`, `columns`, `pour`, `glaze_ring`; the judged studies still build to the same counts); notes in `art/references/renders/camera-tiers-v6/review.md`;
  `builds/camera_tiers_v7.py` is the same two cameras and both their supports as a seventh version to C51 (awaiting verdict), the draft method applied with proportionate briefs: imports `camera_tiers_v5.py` and `camera_tiers_v6.py` read-only, so neither is edited; notes in `art/references/renders/camera-tiers-v7/review.md`;
  `builds/camera_tiers_v8.py` is three conventional cameras drawn from nothing as a study of shape to C53 (awaiting verdict; tiers 1, 5 and 10 of a restarted, unthemed progression): it takes no shape function from any earlier camera file (`camera_tiers_v5.py` is imported for the container, frames and atlas cells only), palettes from `builds/camera_tiers_v8_atlas.py`; notes in `art/references/renders/camera-tiers-v8/review.md`;
  `jamnova_method.py` (beside the kit, a draft awaiting review, C50, not a rule and no default changed: `brief` asks C50's seven questions for one component and refuses an unanswered one, `TREATMENTS` gives starting points for curvature, bevel width, resolution and shading by kind of component, `measure` / `measure_file` report per component the closed pieces, pieces pushed into pieces, slight free-standing pieces and shading, against the briefs if given) with `builds/camera_tiers_v6_briefs.py` (the worked example; builds nothing); lightened for C51: `minor` is a one-line brief for small parts, a treatment may be one kind, several or none, and nothing is questioned for having no brief; findings and the draft method in `art/references/modelling-method/findings.md`;
  `gaming_pc_hs.py` is the hard-surface test PC, flat colours, `gaming_pc_hs_v2.py` its
  polished revision and `gaming_pc_hs_v3.py` the approved benchmark, which must not be edited;
  all stand beside V5 in `assets/blender/gaming-pc-hs.blend`)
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
   `art/references/INDEX.md`, and look at the benchmark (`art/references/BENCHMARK.md`) and the
   benchmark images nearest the task. Before modelling, choose the approach
   (`.claude/skills/roblox-environment-artist/references/roblox-styles.md`) and look at the
   nearest captures in `art/references/user/roblox-games/`; in the moulded-toy approach also
   open the nearest reference models listed in `art/references/MODELS.md`.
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

- **The approved baseline** (`art/ART_STYLE.md` C33, section 3a; the skill's `roblox-styles.md`;
  `art/references/BENCHMARK.md`). The gaming PC `gaming-pc-hs-v3` is "perfect… officially
  approved" and is the benchmark; the framework consolidated from the four versions that led to
  it is "our new approved baseline". Do not change the approved PC, its script or its exports.
- **No single house look, and judgement per component** (C29–C33, A15–A19). Choose a modelling
  approach per assignment from the asset type and say which; big forms of built things stay
  planar. Inside the approach decide each component from what it is and does: "angular
  structural components and rounded functional components" (C32, the user's principle for every
  asset type); edges by how the part is made; bevels, round forms, smooth shading and gradients
  are "perfectly acceptable artistic tools" whose "indiscriminate application" was the fault
  (C31). Steer between the two failures the user has named: inflated ("too bubbly, rounded and
  toy-like", V5) and stripped ("overcorrected", the first hard-surface test). Carry the
  benchmark's questions to other asset types, not its numbers: "avoid creating rigid universal
  rules from decisions that were specific to this PC".
- **Converge, do not swing.** One improvement at a time, evaluated by the user before the next;
  apply a note to the thing named, at the strength given, in a new version beside the old one.
  No sweeping changes to the workflow, the kit's defaults or the art direction unless
  explicitly requested. Approved assets (the benchmark, the nine PC tiers' second build `pc-tier-0N-v2` (C36),
  PC V5, chair v3, and the desk set as the earlier baseline, C23) are not changed unless the user asks. Earlier experiments are in
  git (tags `archive/style-experiments-2026-12-05`, `baseline/desk-v2`), not in the working tree.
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
- `bin/jamnova measure <slug or files>` — how a model is built (chamfer size, raw corners, piece tiers), to compare with `art/references/ROBLOX_GAMES.md`, the benchmark (`art/references/benchmark/`) and, for the moulded-toy approach, `MODELS.md`
- `/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python pipeline/blender/jamnova_kit.py -- --selftest` — the kit's self-test; run it after any change to the kit, and prove approved assets still rebuild identically (`art/LESSONS_LEARNED.md` T48)
- `scripts/roblox_obj_scan.py`, `roblox_obj_extract.py`, `roblox_obj_specimens.py` — index a Roblox Studio `.obj` export, pull out an area, or lay one of every asset on a grid (run the scan with Blender's Python, which has numpy)
- `bin/jamnova test` — live MCP smoke test of all five integrations
- `python3 scripts/check_luau.py` — compile-check Luau recipes in Studio without running them
