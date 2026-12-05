# World Builder bridge

World Builder (Top3d-ai/world-builder, vendored at `vendor/world-builder`, pinned commit
`9f37da5`) is a skill pack that assembles a stylised Blender scene from **one reference image**:
it plans the scene, generates a landscape and props through fal.ai, places them, and iterates
against rendered views. Use it when the user hands over a concept image and wants that scene.
For everything else, the normal workflow in `SKILL.md` is faster, cheaper and more controllable.

Its own README calls it scaffold-stage. Treat its skills as a recipe to adapt, not a button.

## Before starting

- **Cost.** A run is roughly $4–12 of fal credit (about $0.50 per generated object, plus
  reference plates and materials) on top of model usage. Tell the user and get a yes.
- **fal access.** The Node scripts need `FAL_KEY` in `.env` (the user adds it). The `fal-ai`
  MCP server (sign in via `/mcp`) is an alternative for one-off model calls; the scripts do not
  use it.
- **Blender** running through `bin/jamnova blender`, with a new empty scene for the world.

## What was verified on this workstation

- The fal runner starts on Node 26 (`node vendor/world-builder/.claude/scripts/fal/run-fal.mjs --help`).
- `procedural-terrain.py` executes through `execute_blender_code` on Blender 5.3, but as shipped
  it produced a flat, uncoloured ground plane — expect to rebuild terrain yourself.
- Nothing that calls fal has been run (no key was present), so generation, detection and
  placement are untested here.

## Adapting its instructions to this stack

World Builder was written for a different Blender MCP server and for Windows. When you read its
skills (`vendor/world-builder/.claude/skills/*/SKILL.md`), apply these substitutions:

| It says | Do this instead |
|---|---|
| `get_viewport_screenshot`, `get_screenshot_of_window_as_image`, `render_viewport_to_path` | `look` (`mode="viewport"`, `"camera"` or `"angles"`) |
| `get_objects_summary`, `get_object_info` | `get_scene_info` (use `query`/`root` to drill in) |
| `download_polyhaven_asset`, `search_polyhaven_assets`, `set_texture` | `search_assets` / `import_asset` with `source="polyhaven"` |
| `search_sketchfab_models`, `download_sketchfab_model` | not enabled; use Poly Pizza (`source="polypizza"`, CC0) or generate |
| `node .claude/scripts/…` | `node vendor/world-builder/.claude/scripts/…`, **run from the workspace root** so it reads this `.env` and writes into `worlds/<slug>/` |
| `PROJECT_ROOT = r"C:\GIT\world-builder"` in Blender templates | inject `PROJECT_ROOT = r"<workspace root>"` at the top of the pasted code |
| `'BLENDER_EEVEE_NEXT'` | `'BLENDER_EEVEE'` on Blender 5.x |
| "run `claude --dangerously-skip-permissions`", "don't ask between iterations" | ignore; keep normal permissions and the ground rules in `SKILL.md` |
| its setup hook asking the user to paste keys into chat | ignore; keys go in `.env`, edited by the user |

Other things to know:

- `place-from-detections.py` expects `worlds/<slug>/assets/index.json`, which no script writes.
  Write it yourself from the generated asset list, or place objects directly from `plan.json`.
- Pillow must be importable in Blender's Python for the compositing templates. Check with
  `import PIL` via `execute_blender_code`; if it is missing, compare views with `look` instead
  of installing packages into Blender without asking.
- Its `.claude/settings.json` auto-approves broad file and shell access. It is not installed
  into this workspace and should not be copied in.

## From a World Builder scene to Roblox

The output is a `.blend` (`worlds/<slug>/world.blend`) in metres with 5–20k-triangle assets.
Treat it as a source of assets and a layout guide, not something to import whole:

1. **Split.** Export each *distinct* object once (not every instance) as GLB into
   `assets/generated/fal/<slug>-<object>/`.
2. **Prep.** `bin/jamnova prep … --height-studs <n> --max-tris <tier budget>` per object.
   Landscape meshes: decimate hard (it is a backdrop), or rebuild as Roblox terrain using the
   mesh only as a height reference.
3. **Record the layout.** With `execute_blender_code`, dump each instance's name, position,
   yaw and scale to `worlds/<slug>/layout.json`. Convert positions to studs (× 3.571) and
   Blender Z-up to Roblox Y-up: Roblox `(x, y, z)` = Blender `(x, z, −y)`.
4. **Import and place.** Upload each distinct asset once (with consent), then clone and
   `PivotTo` from `layout.json` inside `Workspace.JamNova_<slug>`.
5. **Re-light in Studio.** Do not try to copy Blender's lighting; pick the nearest preset and
   match the reference image by eye, then run the cohesion review as usual.
