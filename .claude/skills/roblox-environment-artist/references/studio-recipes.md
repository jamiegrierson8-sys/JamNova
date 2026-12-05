# Studio recipes

Ready-made Luau lives in `pipeline/roblox/` at the workspace root. Read the file, replace the
CONFIG values at the top, and send the whole text through `execute_luau` with
`datamodel_type: "Edit"`. Every recipe that edits ends with a ChangeHistory waypoint. All of
them have been compile-checked against Studio (`python3 scripts/check_luau.py` re-runs that
check without executing anything).

| File | Edits? | Use it for |
|---|---|---|
| `container.luau` | yes, adds a folder | create `Workspace.JamNova_<slug>` with its sub-folders — run first |
| `fit_to_manifest.luau` | yes, one model | after an import: rescale to the manifest, ground, anchor, collision defaults |
| `scatter.luau` | yes, adds clones | seeded scatter of one template: foliage, rocks, clutter |
| `terrain_palette.luau` | yes, **global** | tint terrain materials to palette swatches; returns the old colours |
| `lighting.luau` | yes, **global** | apply / restore a lighting preset (`MODE = "list"` only lists them) |
| `perf_audit.luau` | no | counts and findings for a container; run after each dressing pass |

"Global" means it changes the whole place, not just your container. In a shared or live place,
tell the user what will change and keep the returned "before" values in the world log.

## `execute_luau` habits

- Studio freezes while code runs. For bulk work, build each batch in a container that is not
  yet in the DataModel, parent it, then `task.wait()` — as `scatter.luau` does every 50 clones.
- Return a small table describing what happened; do not `print` and read the console.
- Look things up by full path and fail loudly (`assert`) when a path is wrong, so a typo cannot
  silently edit the wrong object.
- Check a property exists before relying on it: `inspect_instance` shows the live property
  list, and Studio's `http_get` can read the current API reference. Engine properties do get
  renamed; the recipes set lighting properties through `pcall` for that reason.

## Greybox

Plain anchored `Part`s in `JamNova_<slug>.Greybox`, `Material = SmoothPlastic`, three greys by
role (ground mid, structures dark, landmarks light) so value grouping can be judged before any
colour exists. Sizes from the scale chart. Add one 2 × 5 × 1 "character" block near the spawn
and next to every door and step for scale. Delete or hide the folder once real assets replace it.

## Terrain

- Shape with `Terrain:FillBlock`, `FillBall`, `FillWedge` for broad forms; work in regions and
  `task.wait()` between them. For large organic terrain, generate a heightfield in Blender and
  import it as a mesh instead, or let the user sculpt and you dress.
- Stylised scenes usually want two or three terrain materials at most. Tint them with
  `terrain_palette.luau`.
- Water: set `Terrain.WaterColor`, `WaterTransparency`, `WaterWaveSize`, `WaterWaveSpeed`,
  `WaterReflectance` to suit the bible (calmer and more opaque reads more stylised).
- Grass blades are `Terrain.Decoration`; colour follows the Grass material colour.

## Scatter guidance

Run `scatter.luau` once per template with a different `SEED`. Layer from large to small — trees,
then bushes and rocks, then tufts and pebbles — so smaller items can cluster around larger ones
(set `CENTER` to a tree's position with a small `RADIUS`). Use `KEEP_OUT` for paths, doors,
spawns and gameplay spaces. Typical settings:

| Layer | COUNT per 100×100 studs | MIN_SPACING | Scale range | BIAS |
|---|---|---|---|---|
| Trees | 8–20 | 14 | 0.85–1.25 | 1.0 |
| Bushes, rocks | 20–50 | 6 | 0.8–1.3 | 0.8 |
| Tufts, pebbles, flowers | 80–200 | 2 | 0.7–1.2 | 0.6 |

After scattering, look from player height. Delete anything that blocks a sightline to the
landmark, and leave deliberate empty patches: rest areas make the dense areas read.

## Lighting presets

`lighting.luau` presets: `golden_hour`, `bright_midday`, `overcast_soft`, `dusk_magic`,
`moonlit_night`. Each sets sun time and angle, ambient colours, an Atmosphere, a colour grade,
bloom and (where it suits) sun rays. Pass the bible's sky swatch as `SKY_HEX` so fog matches
the palette. Then adjust by eye:

- **Flat, formless scene** → rotate `ClockTime` so the sun rakes across the main view; shadows
  describe shape.
- **Shadows too black** → raise `OutdoorAmbient` toward the shadow swatch rather than adding
  lights.
- **Washed out** → lower Atmosphere `Density`/`Haze` before touching saturation.
- **Accent not popping** → reduce the grade's `Saturation` slightly and add a small light or
  `Neon` trim at the focal point instead of saturating everything.
- Interiors and night scenes: a few `PointLight`/`SpotLight`s with `Shadows` on for key lights
  only; the rest off. Warm practical lights against cool ambient is the reliable recipe.

The first apply stores the previous values on `Lighting`; `MODE = "restore"` puts them back.

## Capture cameras

Pick three or four fixed views in phase 2 and write them to `worlds/<slug>/cameras.json` as
`{ "name": …, "camera_position": [x,y,z], "look_at_position": [x,y,z] }`:

1. **Spawn view** — eye height (about 5 studs up) at the spawn, looking where the player looks.
2. **Hero view** — the best angle on the landmark, slightly below its midpoint looking up.
3. **Overview** — high three-quarter view of the whole area, for layout and density.
4. **Detail view** — close on one dressed corner, for material and scale checks.

Pass those arrays to `screen_capture` every round so rounds are comparable. Capture with the
Explorer selection cleared so selection boxes are not in the shot.

## Performance defaults

- Static scenery: `Anchored = true`. Decoration: `CanCollide`, `CanTouch`, `CanQuery` off.
- Props: `CollisionFidelity = Hull` (or `Box`); reserve precise collision for walkable meshes.
- `RenderFidelity = Automatic` so distant meshes drop detail.
- `CastShadow` off for anything smaller than about 3 studs.
- Keep `Workspace.StreamingEnabled` as the game has it; if it is on, group props in Models so
  they stream together and keep landmark models' `ModelStreamingMode` in mind (ask before
  changing streaming settings — it affects gameplay scripts).
- Reuse meshes. One mesh cloned 200 times is cheap; 200 different meshes are not.
- Semi-transparent surfaces overdraw; use them sparingly on mobile-first games.

Run `perf_audit.luau` on the container after every pass and act on its `findings`.
