# gaming-pc — review

Status: awaiting verdict
Version / date: 4 — 2026-12-04 (v1 superseded by my own review; v2 by the user's refinement
brief; v3 by the user's request to rebuild it with what the reference models taught, coloured
and textured: ART_STYLE C16)
Budget and result: no budget (C16); 14,426 triangles (10,534 if the eight rotors are counted
once), 3 × 3 × 2 studs (Roblox X/Y/Z), 24 objects, one 1024 px atlas, glass as its own material
Reference: `../../user/gaming-pc-product-render.webp` (subject); `../../MODELS.md` and
`../../TEXTURES.md` (style)
Source: `pipeline/blender/builds/gaming_pc.py` · `assets/blender/gaming-pc-edit.blend` ·
export `assets/roblox-ready/gaming-pc/` · atlas `assets/textures/gaming-pc/gaming-pc-atlas.png`
· version 3 kept as `gaming_pc_v3.py`, `gaming-pc-v3-edit.blend`, `assets/roblox-ready/gaming-pc-v3/`

## What it is trying to do

The same PC (3 × 2 × 3, the 45-degree screen corner, fans on the roof, side window) rebuilt
from shaped forms instead of extruded slabs, and coloured with the reference models' method.

## What changed from version 3

- **Forms:** base and cap are lofts that belly out and tuck in; feet, pump, fan hubs, tube
  fittings and the rear boss are turned profiles; the graphics card has cut corners; heatsink
  fins taper; fan rotors are one fused piece with chamfered, curved blades.
- **Edges:** one wide chamfer per piece (0.03–0.08 stud) instead of multi-segment bevels.
- **Silhouette:** two aluminium carry rails on the roof, a light bar belting the base, flared
  feet. The roof sits 0.13 lower so the rails fit inside 3 studs.
- **Joints:** collars on the rails and both ends of the coolant tubes.
- **Fewer, larger pieces:** 95 (v3: 137); tertiary 29 % (v3: 56 %). Eight fans, three memory
  sticks, two heatsinks.
- **Real depth:** vents and ports are slots cut through their panels with a dark floor behind.
- **Colour:** one atlas of 14 gradient swatches (light top, darker hue-shifted foot, a painted
  glint under the top edge on metals), each piece mapped into one swatch by height with
  up-facing faces lighter. RGB parts map round or along a cyan–blue–violet–magenta–pink
  sweep with a bright core, each fan ring starting at a different point. The screen is a
  drawn dashboard (gauge, bars, two cards; no text or branding).

## How the parts are split (one colour group per object)

`Case_Shell`, `Case_Caps`, `Case_Frames`, `Case_Dark`, `Metal_Light`, `Metal_Dark`,
`Components_Dark`, `Motherboard`, `Tubes`, `Screen`, `Glass` (own see-through material),
`Glow_Window_Strip`, `Glow_Fan_Rings`, `Glow_Base_Band`, `Glow_RAM`, `Glow_Accents`,
`Fan_Rotor_01`–`08` (animated; one mesh in Blender, origin on each axis).

## Rubric (solid-shaded viewport captures with the texture shown; no renders by instruction)

| # | Check | Result |
|---|---|---|
| 1 | Gameplay read | Pass: rails, three spectrum-ringed fans and the screen from above |
| 2 | Distance read | Not assessed: no distance tile without a render |
| 3 | Silhouette | Better, still a box at heart (weakness 1) |
| 4 | Proportion | Pass: chunky frames, rails, feet |
| 5 | Edges | Pass on what shows; the audit figure is low for a reason (weakness 2) |
| 6 | Depth | Pass: slots are cut, panels embedded, nothing stacked flat |
| 7 | Value and colour | Pass after one correction: the first palette merged shell, caps and frames |
| 8 | Detail | Pass: few accents, calm panels |
| 9 | Identity | Closer to the reference models than v3; no approved JamNova benchmark yet |
| 10 | Against the brief | Shaped forms, bevels, layering, palette, texture method, RGB all in |
| 11 | Every side | Pass: slotted far side, layered back, feet |

Audit (`kit.audit`): raw corners 30 % (v3 45 %, references up to 20 %), single 45-degree
chamfers, tertiary 29 %, smooth 100 %. Export: 14,426 → 14,426 triangles through prep,
0 mismatched plane buckets, normal drift 0.03 degrees, texture embedded at 1024 px.

## Weaknesses that remain (most serious first)

1. The body is still a straight-walled box: the windows and frames need flat faces, so the
   shaping went into the cap, base, rails and components.
2. Audit figures outside the reference range: raw corners 30 % (mostly edges nobody sees:
   lining, glass, backs of embedded panels) and chamfer-to-piece 4 % (measured against large
   flat panels; the chamfers are a third to two-thirds of each part's visible thickness).
3. Ten-sided fans read as decagons, more so now that their rings are bright.
4. Only the lower sweep of the coolant tubes shows in the window; the top is above the frame.
5. The light parts are painted, not emitting. Whether they glow in Roblox depends on settings
   I have not been able to test.
6. The power button (0.15 stud) and rail collars (0.22) are below my own minimum piece size.
7. Triangles rose from 11,244 to 14,426, mostly the chamfered fan blades (eight copies).

## Decisions resting on my interpretation

- The palette: graphite and gunmetal case, slate frames, aluminium trim, indigo board, and a
  cyan-to-magenta spectrum for every light.
- Dropping to eight fans, three memory sticks and two heatsinks (v3's brief asked for four
  sticks; this brief gave freedom over the design).
- Lowering the roof to make room for the rails; removing the interior rear fan.
- Object names changed from v3 to follow colour groups.
- An abstract dashboard on the screen, and no branding anywhere.

## Checks not performed

- No renders, silhouette tile or distance tile (by instruction).
- Not imported into Roblox Studio: how the importer treats 24 parts and the embedded texture,
  the glass's transparency, rotor pivots, whether baked normals survive, and how it looks
  under Roblox lighting are all unseen. `pipeline/roblox/style_parts.luau` was updated for
  this version and has not been run.

## Qualities worth reproducing

To be filled in after a verdict.
