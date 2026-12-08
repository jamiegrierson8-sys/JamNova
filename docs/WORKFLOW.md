# Workflow: from idea to a mesh in Roblox Studio

```
            ┌────────────── generate ──────────────┐
 prompt or  │ Meshy · Tripo · Studio generate_mesh │
 reference ─┤ Blender (procedural / free libraries)│
            │ World Builder + fal (whole scenes)   │
            └──────────────────┬───────────────────┘
                               ▼
        assets/generated/<provider>/<slug>/        raw file + source.json   (jamnova fetch)
                               ▼
                 bin/jamnova prep                   headless Blender
   weld · decimate · scale to studs · origin to base · clamp textures · export
                               ▼
        assets/roblox-ready/<slug>/                 .glb · .fbx · manifest.json
        assets/previews/<slug>.png                  look before you upload
        assets/blender/<slug>.blend                 editable working file
                               ▼
        Roblox Studio MCP                           upload (with consent) → insert → fit
                               ▼
        Workspace.JamNova_<slug>/Props/…            anchored, sized to the manifest
```

## The stages

**Generate.** Any of the five integrations can be the source. Every request shares the style
bible's prompt prefix so results match. One object per request; generate one, check, then batch.

**Fetch.** Hosted generators return download links. `bin/jamnova fetch URL --provider … --slug …`
saves the file under `assets/generated/` with a `source.json` (provider, prompt, task id; never
the signed URL). Raw downloads are never edited.

**Prep.** `bin/jamnova prep INPUT --slug … [--height-studs N] [--max-tris N]` runs
`pipeline/blender/roblox_prep.py` in a fresh background Blender. It:

1. imports `.glb` / `.gltf` / `.fbx` / `.obj` / `.blend`
2. bakes transforms and joins parts (or keeps them, names included, with `--keep-parts`)
3. welds duplicate vertices, removes loose and degenerate geometry, fixes normals
   (`--keep-normals` trusts the source instead, with no welding, so custom normals survive: use it for hand-built meshes)
4. decimates each mesh to the budget (default 10,000; Roblox's hard limit is 20,000)
5. scales to studs — to an explicit height, or from metres at 1 m = 3.571 studs
6. moves the origin to the bottom centre
7. clamps textures (default 1024 px)
8. exports `.glb` and `.fbx` with embedded textures, saves a `.blend`, renders a preview
9. writes `<slug>.manifest.json` and appends to `assets/registry.jsonl`

**Build by script.** `art/TOOLKIT.md` describes the modelling toolkit under
`pipeline/blender/`: the kit (`jamnova_kit.py`) that builds every approved asset, and the added
modules for designed shells, organic forms, unwrapping, baking and hero textures. Its tests,
including the one that rebuilds the approved assets, are listed there.

**Measure.** `bin/jamnova measure FILE|DIR|SLUG` reports how a model is built (chamfer size per
piece, raw corners, piece tiers, flat cuts). The figures are evidence to look at, never targets.
It imports and reads only.

**Inspect.** `bin/jamnova inspect FILE|DIR|SLUG [--pictures DIR]` finds what a game shows
and a picture in Blender does not: faces of different parts in one plane (flicker), back
faces in view (holes), thin texture, loose pieces. Findings are places to look, and
`--pictures` writes the one-sided sheet to look at (`art/TOOLKIT.md`, "What a game shows that
Blender does not"). It imports and reads only; it exits 1 when there are findings.

**Review.** Open `assets/previews/<slug>.png`. Reject fused parts, holes, baked shadows or a
melted silhouette here, where it costs nothing.

**Quality gate.** `bin/jamnova qa <slug> --reference image.png` renders one sheet: the
reference beside hero, front, right, back and gameplay views, a black silhouette, and a
"distance read" tile that shows what survives at play distance. It is made only when renders
are asked for; day to day the agent judges by viewport capture beside the references
(`art/GUIDE.md`, "Judging"). Sheets are written to `assets/previews/qa/<slug>/`; the final one is filed
in `art/references/renders/<slug>/`.

**Modify.** Fix or restyle in Blender (through the `blender` MCP server or by hand) on a copy,
export, and prep again.

**Import.** Through the Studio MCP server: upload the `.glb` from `assets/roblox-ready/` with
Open Cloud, insert it, then run `pipeline/roblox/fit_to_manifest.luau` to match the manifest's
size, rest it on the ground and anchor it. Record the asset ID with
`bin/jamnova record <slug> --asset-id N`. Manual fallback: *File → Import 3D* with Scale Unit =
Studs.

## Conventions

- **Units.** Exported geometry is in studs: 1 unit = 1 stud. Studio imports GLB at one unit per
  stud, so GLB is the preferred upload format; FBX typically arrives 100× too large and is
  corrected by the fit script.
- **Up axis.** Blender Z-up → Roblox Y-up. The manifest's `roblox_size_studs` is already in
  Roblox's X/Y/Z order.
- **Origin.** Bottom centre, so `PivotTo` on a ground position places the asset correctly.
- **Slugs.** `lowercase-with-hyphens`, describing the object; variants end in a letter.
- **Budgets.** For environment props, as starting points: landmark up to 10,000 triangles /
  1024 px; mid 1,500–3,000 / 512 px; filler 150–800 / 256 px or flat colour. Unlockable hero
  assets get what their look needs, inside Roblox's limits (`art/TOOLKIT.md`).

## Building an environment

Ask in Claude Code; the `roblox-environment-artist` skill runs this sequence:

0. preflight — which place is attached, what is already there
1. brief and style bible — palette, shape language, scale chart, prompt prefix
2. greybox in Studio at final scale; screenshot review
3. asset plan — tier, size, budget and source for each distinct asset
4. produce assets through the pipeline above
5. import and fit
6. dress — terrain, structures, props, scatter, then lighting and atmosphere
7. cohesion review from fixed cameras until nothing structural changes
8. hand-off report; nothing saved or published without a yes

Everything it builds goes under `Workspace.JamNova_<slug>` so it can be hidden, moved or deleted
as one unit, and every edit is an undo step.

## Scripting without an agent

`mcp/call.py` calls one tool on a local MCP server from the shell:

```bash
uv run mcp/call.py Roblox_Studio --list
uv run mcp/call.py Roblox_Studio screen_capture '{"capture_id":"ScreenCapture_1"}' --save-images captures/
uv run mcp/call.py blender get_scene_info '{}'
uv run mcp/call.py blender execute_blender_code @args.json
```

For Studio it waits for a session to attach and fills in `studio_id` for you. Hosted servers
(Meshy, Tripo, fal) need a signed-in client and are used from Claude Code.
