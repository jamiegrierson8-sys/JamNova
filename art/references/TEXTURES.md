# Textures and materials in the reference models

**One of two standing methods** (ART_STYLE A8, C22): the gradient atlas below is what the gaming
PC's "texture quality" was approved with (C17), and "cohesive, premium-looking textures" is on
the user's list of what to keep. The other is the restrained painter in `PRIMARY.md`. Which
suits an asset is an open question (ART_STYLE question 15).

**Texturing is opt-in** (the user, 2026-12-04, ART_STYLE C15). Every model is neutral grey by
default, with no UVs, textures, atlases or coloured materials. Use this file only when the
user explicitly asks for textures, colours or materials on an asset. What it teaches about
*splitting* a model applies always (last section but one).

Studied: the three pack atlases, the map and blueprint textures, the author's overview
sheets, and the UVs of 25 models (how each piece maps onto the atlas).

## What the artist does

- **One small atlas for a whole pack.** 1024 px, an 8 × 4 grid of 32 swatches, shared by every
  model. Each model is one mesh with one material.
- **Every swatch is a vertical gradient and nothing else.** No painted highlights, shadows,
  grain, scratches, outlines or noise anywhere on the atlas.
- **The gradient is the shading.** Light at the top, dark at the bottom: value falls by
  0.2–0.3, saturation rises a little, and the hue drifts 5–20 degrees (warm colours towards
  red, cool towards blue), so the dark end is a richer colour, not a greyer one.
  Wood `#B27052 → #7D3D2B`, steel `#A8B8BF → #2E4759`, snow `#FFFFFF → #87C9E6`,
  yellow `#FAD478 → #EB7829`, dark iron `#263336 →` black.
- **Each piece sits in one swatch, mapped by height.** 76 % of connected pieces use a single
  swatch; the piece's top takes the light end and its base the dark end (V follows height in
  most colour regions). That paints a soft top light and a grounding shadow that survive any
  lighting. Small or flat pieces use a short stretch of the gradient, tall ones most of it.
- **UVs are projections, not unwraps.** Kept 15–20 % inside the cell so colours never bleed;
  only V matters, and a fifth of faces are collapsed to a line in UV. No seams to manage.
- **Few colours, unevenly shared.** Two to four per model (nine on the busiest); the main
  colour covers about 70 % of the surface, the second about 20 %, accents the rest.
- **Colour changes only where geometry changes.** A new colour is a separate piece or an edge
  loop (ball seams, stripes), never a line painted across a face.
- **All surface detail is geometry.** Plank gaps, rivets, buttons, rope wraps and panel lines
  are modelled and chamfered; the texture adds none. The one exception is printed flat things
  (map, blueprint, book pages): a second material with its own small 512 px drawing.

## How each material is shown

| Material | Colour | Geometry that sells it |
|---|---|---|
| Steel, tools | Cool blue-grey, the widest light-to-dark range | Firm chamfers, flat faces, thin tapered edges |
| Dark iron | Blue-black, narrow range, never pure black where it shows | Chunky, rounded, riveted |
| Wood | Warm browns drifting to red-brown; two or three browns to part handle, plank and trim | Modelled plank gaps, stepped ends, slight irregularity |
| Fabric, paint, plastic | Saturated, moderate range | Bulged forms, dimples, soft wide chamfers |
| Snow, icing, paper | White to pale blue, or cream to tan; never grey | Drooping overhangs, rolled edges |
| Rope, bindings | Light tan against a darker handle | Wraps modelled as collars |
| Glow, flame, magic | The lightest, most saturated swatches, with a strong hue shift (cyan to magenta, yellow to orange) | Placed beside dark neighbours |

Neighbouring pieces differ in value first, hue second. Greys and browns carry the bulk;
saturated colour is kept for accents, or for a whole object that is meant to be a toy.

## What this changes in untextured work (always applies)

- Nothing about delivery: grey, one material, no UVs.
- Split objects where a reference would change swatch. Expect two to four colour groups on a
  simple prop and six to nine on a hero, in roughly 70 / 20 / 10 proportions.
- Where the user will want a colour break, give them a separate piece or an edge loop to put
  it on. A colour break cannot be added later to a face that has none.
- Geometry carries all the detail, exactly as in the references. Never leave a surface plain
  on the grounds that a texture would fill it.

## If the user asks for it (the opt-in recipe)

1. Settle which they want: flat colours per part in Studio (no UVs needed), or a shared
   gradient atlas.
2. Flat colours: pick each part's colour by the table above; check the parts separate in
   value before hue.
3. Gradient atlas: one atlas for the whole set, laid out as above. Give each piece its cell
   (`kit.Piece.of(bm, swatch=(col, row))`) and build with `kit.build_objects(..., uv="swatch")`,
   which maps each piece into its cell by height. Parts that share the atlas can then be
   joined into fewer objects.
4. Printed flat surfaces only (screens, signs, maps) get a drawn texture of their own.

Used on gaming PC v4 (its "texture quality" approved, ART_STYLE C17) and on the desk set, whose
ten assets share one atlas and one material (`pipeline/blender/builds/desk_set_common.py`: 24
swatches, the spectrum strip, two drawn screens). Recess floors can be painted dark inside the
panel's own piece (`slotted`), which removes a layer that could z-fight. How it was built:
`kit.write_atlas` paints the atlas
(gradients with an optional glint band, plus drawn regions), `kit.atlas_material` and
`kit.flat_material` make the materials, a swatch may be a function for strips, rings and
screens, and `jamnova prep` carries the embedded texture through. Two additions of mine to the
reference method, both unconfirmed: up-facing faces sit higher on the gradient, and light
parts map onto a spectrum sweep. Not tested: how Roblox shows any of it (texture upload is a
permanent asset and needs the user's yes; a textured part may not recolour in Studio the way a
grey one does).
