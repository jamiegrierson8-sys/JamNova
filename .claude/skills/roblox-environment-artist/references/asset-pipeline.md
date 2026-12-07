# Asset pipeline: generate → fetch → prep → import

All paths are relative to the JamNova workspace root (`bin/jamnova paths` prints absolute ones).

## Contents

1. Folders and naming
2. Budgets and hard limits
3. Generating — by provider
4. `jamnova fetch`
5. `jamnova prep` and the manifest
6. Fixing an asset in Blender
7. Importing into Studio
8. Registry

## 1. Folders and naming

| Folder | Holds |
|---|---|
| `assets/reference/` | reference and concept images, mood boards |
| `assets/generated/<provider>/<slug>/` | raw downloads exactly as generated, plus `source.json` |
| `assets/textures/` | texture sets and palette images |
| `assets/blender/` | working `.blend` per asset (written by `prep`) and scene files |
| `assets/roblox-ready/<slug>/` | final `.glb`, `.fbx`, `<slug>.manifest.json` — the Studio upload folder |
| `assets/previews/` | one PNG per prepped asset |
| `worlds/<slug>/` | per-environment brief, bible, plan, captures, log |

Slugs are lowercase-with-hyphens and describe the object (`dock-crate`, `palm-tall-a`). Variants
get a letter suffix. Never overwrite a raw download; re-generate under a new slug.

## 2. Budgets and hard limits

Starting points for the props of an environment. They are not targets and not caps: an
unlockable hero asset is given the geometry and texture its look needs (`art/GUIDE.md`).

| | Landmark | Mid | Filler |
|---|---|---|---|
| Triangles per mesh | up to 10,000 | 1,500–3,000 | 150–800 |
| Texture | 1024 | 512 | 256 or flat colour |
| Typical count in a scene | 1–5 | 10–40 | hundreds (instanced) |

Hard limits from Roblox (checked December 2026 — re-read
`https://create.roblox.com/docs/art/modeling/specifications.md` with Studio's `http_get` if in
doubt): **20,000 triangles per mesh**; Open Cloud model uploads accept `.glb`, `.gltf`, `.fbx`
up to **20 MB** per file and arrive as packages. `prep` refuses to mark an asset ready above the
triangle limit and warns above 20 MB.

## 3. Generating — by provider

Always prepend the style bible's prompt prefix. Generate one, inspect, then batch.

### Studio `generate_mesh` / `generate_material` (Roblox_Studio)

Fastest path: the mesh appears directly in the open place, already an asset, no upload step and
no external credits. Pass `maxTriangles` from the tier budget. Use it for filler and mid props
and for quick stand-ins while a better hero asset is being made. `generate_material` returns a
MaterialVariant name to apply to parts and terrain — good for one consistent surface style.
Results cannot be edited in Blender unless exported, so off-style results are regenerated, not
fixed. Parent results into the environment container straight away.

### Meshy (`meshy`)

- Hosted server (default; sign in via `/mcp`): tools are unprefixed — `text_to_3d`,
  `image_to_3d`, `remesh`, `retexture`, task status and download. It returns **download links**;
  save them with `jamnova fetch`.
- Local server (when `MESHY_API_KEY` is in `.env`): tools are `meshy_*`, and
  `meshy_download_model` can save straight into `assets/generated/meshy/<slug>/` via `save_to`.
- Text to 3D is two steps: an untextured **preview** (cheap) then **refine** to texture it.
  Judge the silhouette on the preview before paying for refine.
- Ask for GLB. Use `remesh` with a target polycount when the mesh is far over budget; the
  result is cleaner than local decimation.
- API-created models are kept only a few days on Meshy's side: fetch what you want to keep.
- `check balance` / task listing tools are free; use them before a batch.

### Tripo (`tripo`)

Hosted Tripo Studio server (sign in via `/mcp`). Tool names are not fixed in this skill: list
the server's tools and use its text-to-model / image-to-model, task-status and download tools.
Treat it like Meshy: one object per request, prefer GLB, fetch the result. It is a good second
opinion when Meshy misreads a subject, and for image-to-3D from a concept sheet.

### Blender (`blender`)

- **Procedural** (`execute_blender_code`): exact dimensions, modular kits, rocks, trees,
  anything repeated with variation. Build in a collection named for the asset; verify with
  `look(mode="angles", shading="material")`; export the collection as GLB into
  `assets/generated/blender/<slug>/`.
- **Free libraries**: `search_assets(source="polypizza", query=…, licence="CC0")` then
  `import_asset(…, target_size=…)` for low-poly models; Poly Haven for CC0 textures and HDRIs.
  CC-BY assets require credit — keep to CC0 unless the user accepts attribution, and note any
  attribution string the tool writes onto the object.
- **`generate_3d`** runs Meshy/Tripo from inside Blender and imports the result into the scene.
  It needs that provider's key in `.env` and Blender restarted with `bin/jamnova blender`;
  without a key it reports that no generator is enabled — use the `meshy` / `tripo` servers
  instead.

### fal / World Builder (`fal-ai`)

Only for the reference-image-to-scene flow; see `world-builder.md`.

## 4. `jamnova fetch`

```
bin/jamnova fetch "<https download url>" --provider meshy --slug dock-crate \
    [--ext glb] [--prompt "…"] [--task-id …]
```

Saves to `assets/generated/<provider>/<slug>/<slug>.<ext>` with a `source.json` (provider,
prompt, task id, host — never the signed URL). HTTPS only, 300 MB cap, refuses to overwrite
without `--force`. Pass `--ext` when the URL has no file extension.

## 5. `jamnova prep` and the manifest

```
bin/jamnova prep <input.glb|.fbx|.obj|.blend> --slug dock-crate \
    [--height-studs 4] [--max-tris 3000] [--tex-size 512] \
    [--source-units metres|studs] [--origin bottom|center|keep] [--keep-parts] [--keep-normals]
```

What it does: imports, applies transforms, joins parts (unless `--keep-parts`), welds duplicate
vertices, removes loose and degenerate geometry, decimates each mesh to `--max-tris`, scales to
studs, moves the origin to the base, clamps textures, exports `.glb` and `.fbx`, saves a working
`.blend`, renders a preview and writes the manifest. Shading (flat or smooth) is preserved.

Sizing: with `--height-studs N` the asset is scaled so it is N studs tall — use this for
generated assets, whose native size is arbitrary. Without it, the source is assumed to be in
metres and converted (1 m = 3.571 studs); pass `--source-units studs` for assets you modelled
at 1 unit = 1 stud.

Use `--keep-parts` when pieces need separate materials, collisions or animation in Studio
(a door in a frame). Otherwise let it join: one MeshPart per prop is cheaper. Kept parts keep
their object names, which become the MeshPart names in Studio.

Hand-built flat-colour props (no textures) work best as **one object per colour**, named for
its role (`Case`, `Glass`, `GlowGreen`): a MeshPart has a single Color and Material, so this is
what lets glass be transparent and glow parts be Neon. Prep them with
`--source-units studs --keep-parts --keep-normals`, then run `pipeline/roblox/style_parts.luau`
after import. `--keep-normals` matters whenever the mesh has open flat details (decal-like
quads, discs): the default clean-up re-guesses which way faces point and can turn those
inside out, which makes them invisible in Roblox. `pipeline/blender/builds/gaming_pc.py` is a
worked example of building such a prop procedurally.

Exit code 0 = ready, 2 = exported but over a Roblox limit (see `warnings`), 1 = failed (the
log is in `logs/prep-<slug>.log`).

Manifest fields you will use (`assets/roblox-ready/<slug>/<slug>.manifest.json`):

- `roblox_size_studs` `{X, Y, Z}` — the size the asset must have in Studio (Y is up)
- `triangles_in` / `triangles_out`, `meshes[]` with per-mesh triangles and material names
- `textures[]` with original and final sizes
- `exports.glb.path`, `exports.fbx.path`, `preview.path`, `warnings[]`, `roblox_ready`

Always read the preview PNG before importing. Reject and regenerate if you see fused parts,
holes, baked shadows, or a silhouette that decimation has melted (raise `--max-tris` or remesh
at the source instead).

## 6. Fixing an asset in Blender

Open the working file (`assets/blender/<slug>.blend`) or import the raw download into the live
session, and work on a copy in its own collection. Typical fixes: delete floating fragments and
the generator's ground disc, thicken thin parts, recolour to the palette (see `style-bible.md`
§8), cap open bottoms that will be visible, split a part that must move. Check with
`look(mode="angles")`, export the collection as GLB into `assets/generated/blender/<slug>-fix/`
and run `prep` on that. Keep the raw download untouched so the change can be redone.

## 7. Importing into Studio

Preconditions the user controls (ask once, together, if any is missing):

- *Assistant → … → Settings → MCP Permissions → Publish & manage assets*: `asset:read` and
  `asset:write` on. Probe with the harmless GET from Studio's `rbx-permissions` skill.
- The folder `assets/roblox-ready` approved as an **upload folder** in the same dialog. There
  is no tool to list or add folders; a "not in an approved upload directory" error means the
  user needs to add it.
- Consent to create permanent assets, stated with the owner (user or group).

Then follow `get_roblox_skill("rbx-import-asset")` exactly. JamNova notes on top of it:

- Upload `exports.glb.path`. Our GLB is authored in studs, and Studio imports GLB at one unit
  per stud, so it should arrive at `roblox_size_studs`. FBX usually arrives 100× too large;
  either way `pipeline/roblox/fit_to_manifest.luau` corrects it — fill in `TARGET_PATH`, `SIZE`
  and `GROUND_Y` and run it with `execute_luau` (`datamodel_type: "Edit"`).
- Materials with only a base colour often import default grey. Re-apply colours from the
  manifest's material names and the bible's swatches (glTF base colours are linear; convert to
  sRGB as the Studio skill describes).
- Insert under `Workspace.JamNova_<slug>.Props` (pass `parentPath`), name the instance with the
  slug, and tag it: `model:SetAttribute("JamNovaSlug", "<slug>")`.
- Upload each asset once. Further copies are `:Clone()` calls.

Manual fallback when uploads are not permitted: *File → Import 3D* in Studio, choose the `.glb`,
keep **Scale Unit = Studs**, tick **Anchored**, import, then run `fit_to_manifest.luau`.

## 8. Registry

`assets/registry.jsonl` gets one line per `prep` run. After a successful upload:

```
bin/jamnova record dock-crate --asset-id 1234567890
bin/jamnova list
```

Check the registry before generating: if a slug already has an asset ID, insert it with
`insert_asset` instead of making and uploading a duplicate.
