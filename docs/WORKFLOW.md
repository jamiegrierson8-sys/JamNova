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

**Build by script.** Hand-built props use `pipeline/blender/jamnova_kit.py`: planar solids
(`prism`, `ring`, `loft`, `trim`), round working parts (`lathe`, `pipe`, `rotor`), edges chosen
by how a part is made (`edge`), seated parts (`seat`, `sunk`), `cut`, `build_objects`, and the
readings `audit(objects, approach=)`, `values` and `coplanar`. The framework it serves is in
`.claude/skills/roblox-environment-artist/references/roblox-styles.md`; the approved benchmark
built with it is described in `art/references/BENCHMARK.md`. The kit's older defaults (`block`,
`collar`, `chamfer()` with no width, 10 sides) belong to the moulded-toy approach
(`art/references/MODELS.md`). Self-test:
`blender -b --factory-startup --python pipeline/blender/jamnova_kit.py -- --selftest`.

**Measure.** `bin/jamnova measure FILE|DIR|SLUG` reports how a model is built (chamfer size per
piece, raw corners, piece tiers, flat cuts) for comparison with the references for the chosen
approach and with the benchmark (`art/references/benchmark/`). The figures are readings, not
pass marks. It imports and reads only.

**Review.** Open `assets/previews/<slug>.png`. Reject fused parts, holes, baked shadows or a
melted silhouette here, where it costs nothing.

**Quality gate.** `bin/jamnova qa <slug> --reference image.png` renders one sheet: the
reference beside hero, front, right, back and gameplay views, a black silhouette, and a
"distance read" tile that shows what survives at play distance. The agent must look at it,
critique it against `art/QA.md`, fix what it finds and record what it learned before calling
the asset finished. Sheets are written to `assets/previews/qa/<slug>/`; the final one is filed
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
- **Budgets.** Hero ≤ 10,000 triangles / 1024 px; mid 1,500–3,000 / 512 px; filler 150–800 /
  256 px or flat colour.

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
