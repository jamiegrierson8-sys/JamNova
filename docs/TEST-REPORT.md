# Test report — 4 December 2026

A snapshot of the environment and integration tests on that date; it has not been re-run since
and says nothing of the modelling toolkit, whose tests are described in `art/TOOLKIT.md`, "Tests".

Re-run any time with `bin/jamnova test` (integrations), `python3 scripts/check_luau.py` (Luau
recipes) and `bin/jamnova doctor` (environment). Raw results are written to
`docs/test-results/`.

## Summary

| Integration | Status | What was actually exercised |
|---|---|---|
| Roblox Studio | **Working** | MCP handshake, 41 tools listed, live calls against the open place: `list_roblox_studios`, `get_studio_state`, `execute_luau` (read-only), `screen_capture`, `get_roblox_skill`, `open_cloud_invoke` (read-only GET) |
| Blender | **Working** | MCP handshake, 12 tools listed, live calls against Blender 5.3: `get_addon_status`, `get_scene_info`, `execute_blender_code`, `look` |
| Meshy | **Configured, not yet tested** | Endpoint answers as an MCP server and advertises sign-in. No tool has been called: it needs your sign-in |
| Tripo | **Configured, not yet tested** | Same as Meshy |
| World Builder | **Installed, partly tested** | Node runner starts; one Blender template executes on 5.3 (with a poor result, below); fal endpoint advertises sign-in. No generation has been run |
| Asset pipeline | **Working up to upload** | Generated in Blender via MCP → exported → prepped → verified. Upload into Studio deliberately not performed |

"Working" means a real tool call returned a real result. Nothing is reported as working on the
strength of a config file or a handshake alone.

## Integration tests (final run, 19:20)

```
[PASS   ] Roblox_Studio  41 tools; Studio session visible: "⚽Ultimate Soccer Team! (placeId: 97999527146474)"
[PASS   ] blender        12 tools; ran Python inside live Blender: JAMNOVA_OK 5.3.0
[PARTIAL] meshy          live MCP endpoint, OAuth via https://api.meshy.ai — sign in to test tools
[PARTIAL] tripo          live MCP endpoint, OAuth via https://oauth.tripo3d.ai — sign in to test tools
[PARTIAL] fal-ai         live MCP endpoint, OAuth via https://mcp.fal.ai — sign in to test tools
```

The Studio test was repeated three more times after fixing a start-up race (below): 4/4 passes.

## End-to-end asset test

Asset: `e2e-mushroom`, a stylised low-poly mushroom.

| Step | Tool | Result |
|---|---|---|
| Generate | `blender` MCP `execute_blender_code` | 7 objects, 208 triangles built procedurally in live Blender |
| Inspect | `blender` MCP `look` | four-view image returned; it showed the default cube intersecting the stem, which was then hidden — the visual loop caught a real problem |
| Export | `blender` MCP | `assets/generated/blender/e2e-mushroom/e2e-mushroom.glb` (19.9 kB) |
| Modify | `bin/jamnova prep --height-studs 6` | 7 parts → 1 mesh, 208 → 208 triangles, scaled ×3.24 to exactly 6.00 studs tall, origin at base, 3 materials kept |
| Verify | independent parse of the exported GLB | extents 6.013 × 6.000 × 6.017, min Y = 0, 208 triangles, 3 materials — matches the manifest |
| Preview | headless EEVEE (Metal) | `assets/previews/e2e-mushroom.png` rendered |
| Export | prep | `assets/roblox-ready/e2e-mushroom/` `.glb` 6.7 kB, `.fbx` 21.9 kB, manifest |
| Import to Studio | — | **not performed** (see below) |

Stress case (since deleted): a 251,904-triangle mesh with a 4096 px texture prepped to 9,800
triangles and a 1024 px texture, 381 kB GLB.

### Why the last step was held

The place attached to Studio is **⚽Ultimate Soccer Team!** — a group-owned, cloud-saved game
with a live Team Create session (2 people present). Uploading would create a permanent asset in
the group's inventory, and inserting it would edit the shared place for everyone. That is not a
call to make for a test mushroom. Read-only checks confirmed the path is otherwise ready:
`asset:read` and `asset:write` are already granted for this game. What remains is your choice of
where to test (a blank place is safest) and adding `assets/roblox-ready` as an upload folder.

Also not exercised for the same reason: any Studio tool that edits the place (`insert_asset`,
`generate_mesh`, the editing Luau recipes). They are compile-checked only.

## Luau recipes

`scripts/check_luau.py` sends each file to Studio inside `loadstring()`, which compiles it
without running it. All six compile; a deliberately broken snippet is reported as an error, so a
pass is meaningful.

| Recipe | Compiles | Executed for real |
|---|---|---|
| `container.luau` | yes | no (edits the place) |
| `fit_to_manifest.luau` | yes | no (edits the place) |
| `scatter.luau` | yes | no (edits the place) |
| `terrain_palette.luau` | yes | no (edits the place) |
| `lighting.luau` | yes | `MODE = "list"` only (read-only) |
| `perf_audit.luau` | yes | yes, read-only, on the whole Workspace |

The audit's read of the current game, for what it is worth: 1,339 parts, 354 MeshParts, 89
unique meshes (38 used once), 21 unique textures, 54 lights, StreamingEnabled on; it flagged 50
unanchored parts and 234 small parts casting shadows. Some of those are surely intentional
(balls, physics props) — it is a starting list, not a verdict.

## World Builder

- `node vendor/world-builder/.claude/scripts/fal/run-fal.mjs --help` runs on Node 26.
- `procedural-terrain.py`, pasted through `execute_blender_code` into a new scene, executed
  without error on Blender 5.3 but produced a flat, uncoloured square in a water plane — no
  island shape. The template runs; its output on this Blender version is not usable as is.
- Nothing that calls fal was run: no `FAL_KEY`, and each run costs money.
- Its skills name tools from a different Blender MCP server; the mapping is documented but the
  full reference-image-to-scene loop is **untested** here.

## Problems found and fixed during setup

| Problem | Fix |
|---|---|
| Blender quit when the shell that launched it ended | `bin/jamnova blender` now starts it through `open`, as a normal app |
| API keys would have been visible in the process environment/arguments | the Blender startup hook reads `.env` inside Blender instead |
| First `list_roblox_studios` after starting `StudioMCP` can return an empty list | smoke test and `mcp/call.py` wait up to 15 s for Studio to attach |
| MCP Python SDK renamed result fields (`serverInfo` → `server_info`) | test code accepts both |
| `prep` forced smooth shading and lost the faceted low-poly look | shading is now preserved from the source |
| Official Tripo add-on and the Blender MCP add-on both register `blendermcp_port` | use the hosted Tripo Studio server; documented in SETUP |

## Not done

- The environment-artist skill has not been run on a real brief. Doing so means editing a
  place, so it should happen in a test place you choose. No with/without-skill comparison has
  been made either.
- Meshy, Tripo and fal tool calls (need sign-in).
- Upload → insert → fit in Studio (needs your go-ahead, above).
- Nothing has been committed: the workspace is a git repository with no commits.
