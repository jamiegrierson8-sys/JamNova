# Gaming PC, hard-surface benchmark refined (`gaming-pc-hs-v3`) — review

Status: **approved 2026-12-06** — "This is perfect. I'm extremely happy with the final result, and I
consider this asset officially approved." "Do not make any further changes to the approved PC
itself." (ART_STYLE C33.) It is the benchmark: `../../BENCHMARK.md`; reference model
`../../benchmark/gaming-pc-hs-v3.glb`. · built 2026-12-06 · brief: ART_STYLE C32
Brief: the revision is "easily the strongest version so far… our new artistic benchmark, with a
few minor refinements" (six, below). "These are minor finishing touches. Do not substantially
change the silhouette, proportions, bevel treatment or overall artistic direction." "Preserve the
current version for comparison."
Approach: dark hard-surface, as the benchmark.
Captures (solid-shaded viewport; no renders, by instruction): `v3-beside-v2-viewport.png` (four
views; the benchmark is on the left in the first, third and fourth and on the right in the
second), `v3-six-views-viewport.png`, `v3-closeups-viewport.png` (handles, back, interior, fans).
Source: `pipeline/blender/builds/gaming_pc_hs_v3.py`, a copy of the benchmark's script with only
these changes · scene `assets/blender/gaming-pc-hs.blend` (V5, the test, the benchmark and this
version in a row) · exports `assets/roblox-ready/gaming-pc-hs-v3/` (`.glb`, `.fbx`, manifest).

The benchmark is untouched: `gaming_pc_hs_v2.py`, its exports and its objects in the scene are as
they were (file dates checked). So are V5, the test, the kit, `desk_set_common.py` and the atlas.

## The six refinements

| The user asked | What changed |
|---|---|
| "Top handles: Improve their mounting points slightly so they feel more naturally integrated into the chassis" | Each foot of the bar now turns out into a flat tab, held by a hex bolt to a steel mount with cut corners; the mount is seated in a pocket in the roof with a seam round it, like every other plate. Grip height, daylight under it and overall length are as before (one end of the far rail moved in by 0.03 stud to clear the control plate) |
| "Fans: Introduce slightly more contrast between the blades, central hubs and surrounding housing" | Blades a clear step lighter (slate), lightest at the tips; hub near-black under its bright cap; struts behind darker. Housing unchanged. Same geometry |
| "Internal components: Improve the separation between the GPU, motherboard and surrounding components through subtle colour and value variation" | Card in gunmetal (the lightest and coolest), supply cover in graphite (the darkest), memory and pump in the component colour as before, board a deeper indigo. Colour only |
| "Rear panel: Refine the arrangement of ports, ventilation and fasteners so the layout feels slightly more purposeful and representative of actual PC hardware" | Same three zones and pockets. The plate on the board's side is an IO shield (two ports, a network port, two jacks); the one opposite is a vent. Four screws hold the exhaust fan. The card's bracket takes the two middle slots, level with the card inside: a row of ports and a row of vents, blank covers above and below, each screwed at the end away from the board. The supply has a grille, a socket, a switch and a screw in each corner |
| "Base: Give the feet or underside slightly more definition so the chassis doesn't appear to sit directly on the floor" | The base plate is thinner and its underside stands 0.11 stud off the floor (was 0.07); the skids are taller with a chamfered profile, on rubber pads a little wider than themselves. Overall height unchanged |
| "Surface treatment: Introduce a very subtle amount of additional tonal variation" | A slightly longer fall of value down the shell and the far-side panel; the base a step darker than the roof; pocket floors under the mounts dark |

## Figures

| | Benchmark (`-v2`) | This version |
|---|---|---|
| Triangles | 14,890 | 15,744 |
| Objects | 29 | 29 |
| Pieces (primary / secondary / tertiary) | 150 (23 / 44 / 83) | 163 (23 / 44 / 96) |
| Raw 90-degree corners (`measure`) | 0.48 | 0.48 |
| Smooth-shaded share | 0.56 | 0.54 |
| Size, studs | 2.05 × 1.41 × 2.11 | 2.05 × 1.41 × 2.11 |

The 854 added triangles are twelve new bolts and screws, the mounts and their pockets, the taller
skids and pads, and the extra slots on the back.

## Technical checks

- `kit.coplanar`: nothing within 0.012 stud (first build).
- Prep: 15,744 → 15,744 triangles. `check_glb.py`: 5,276 plane buckets, 0 mismatched; largest
  vertex-normal drift 0.07 degrees.
- Object names as the benchmark with the prefix `PCH3_`.

## Weaknesses that remain

1. **The back is now the busiest face.** Jacks, ports and the switch are at the minimum
   feature size (about 0.06 stud); at play distance they will merge into texture.
2. **The lift is small.** 0.11 stud of air reads from low and level cameras; from the gameplay
   camera above, the base still reads mainly through the line of light. Lifting further would
   change the height, which I was asked not to do.
3. **The tonal changes are near the edge of visibility** side by side. That is what "very
   subtle" asked for, but it may be less than wanted.
4. **Fasteners stand on the surface** (fan screws, supply screws, thumbscrews): natural for
   screws, but they are proud parts.
5. **The handle's legs are shorter** now that each foot is a tab: a small change to the
   silhouette at four points.
6. Unchanged from the benchmark: the upper interior is hidden from the gameplay camera; the
   window-side face has only its trim; about 60 % of the triangles are fans.

## Decisions that rest on my assumptions

- That the refinements belong in a new version (`-v3`) beside the benchmark rather than in it.
- Handles: tab, bolt and seated mount as the reading of "more naturally integrated"; moving
  one rail end by 0.03 stud.
- Fans: lighter blades on a darker hub, rather than a lighter housing.
- Interior: which part takes which value (card lightest, cover darkest).
- Back: the IO shield on the board's side, the card's bracket level with the card rather than in
  the top slots, no colour on the switch.
- Base: thinning the plate rather than raising the whole chassis.
- Where the extra tonal variation went, and how much.

## Not checked

- Nothing has been imported into Roblox Studio (C18).
- No renders; judged from solid-shaded viewport captures only, not at play distance in engine.
- `pipeline/roblox/style_parts.luau` does not know the `PCH3_` prefix.
