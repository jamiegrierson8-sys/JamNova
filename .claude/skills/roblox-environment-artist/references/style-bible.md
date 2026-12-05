# Writing the style bible

The bible is one page that every later decision is checked against. Write it to
`worlds/<slug>/style-bible.md` with these sections. Be specific: "warm" is not a rule,
`#F2B36B key light, #5B6EA8 shadow` is.

## Contents

1. Pillars
2. Palette
3. Shape language
4. Scale chart (studs)
5. Materials and surfaces
6. Light and atmosphere intent
7. Prompt prefix for generators
8. Stylising an asset that arrived off-style

## 1. Pillars

Three short phrases that settle arguments, e.g. *chunky and toy-like · sun-bleached coastal ·
readable from 60 studs*. If a choice serves none of them, it does not belong.

## 2. Palette

- Pick **3–5 hue families**, not 15 colours. Give each a light, mid and dark swatch with hex.
- Use the **60 / 30 / 10** split: a dominant (ground, large surfaces), a secondary (structures,
  foliage) and an accent (10 % or less) reserved for what the player should look at —
  landmarks, interactables, paths.
- **Saturation is a budget.** The accent is the most saturated thing on screen. Large surfaces
  sit lower so they do not fight it. If everything is vivid, nothing is.
- **Group values.** Decide which third is lightest (usually sky), mid (ground) and darkest
  (structures or foliage) and keep each group inside its band. This is what makes a scene read
  when squinted at or seen on a small phone.
- Warm light with cool shadows (or the reverse) gives depth for free; choose one and note it.
- If the game already has a look, sample its existing swatches first and extend them.

Record swatches as a table: name, hex, where it is used. Luau wants `Color3.fromHex("#F2B36B")`.

## 3. Shape language

- **Primary shapes**: round and soft reads friendly; square reads stable or man-made; triangular
  and leaning reads fast or dangerous. Pick a dominant and a supporting one.
- **Chunkiness**: state a minimum feature size (commonly 0.4 studs). Thinner detail shimmers at
  distance, collides badly and looks realistic in a way that breaks stylisation.
- **Bevel rule**: one edge softness for the whole world (e.g. "every hard edge has a visible
  0.2-stud bevel" or "all edges sharp and faceted"). Mixed bevel sizes are the most common
  reason kitbashed scenes look inconsistent.
- **Proportion exaggeration**: stylised props are usually 1.2–1.5× real proportions with
  simplified silhouettes — fat tree trunks, oversized door handles — because the camera sits
  well behind the character.
- **Faceted or smooth**: decide whether low-poly faces show (flat shading) or not, and hold it.

## 4. Scale chart (studs)

1 stud = 28 cm. Design to the character, not to real-world metres.

| Thing | Studs | Why |
|---|---|---|
| R15 character | about 5–5.5 tall, 2 wide | measure everything against this |
| Doorway | 5 wide × 8 tall minimum | camera and accessories need clearance |
| Corridor | 8 one-way, 12+ comfortable | third-person camera sits ~12 studs back |
| Ceiling | 12 or more | lower ceilings push the camera into the head |
| Step | rise 1 or less, tread 1.5+ | walks up without jumping |
| Default jump | about 7 high | ledges under 6 are reachable, 9+ are walls |
| Walk speed | 16 studs/s | a 160-stud path is ten seconds of walking |
| Table / counter | 3–3.5 high | waist height on the character |
| Small prop (crate) | 3–4 | below 2 it vanishes at play distance |
| Tree | 18–40 | canopy above the camera, trunk 3+ thick |
| Landmark | 60+ | must clear everything between it and the spawn |

Put the tiers you will use (hero / mid / filler) and each one's typical size in the bible.

## 5. Materials and surfaces

Choose one of these approaches and write it down:

- **Flat colour** — no textures; colour and shape do the work. Cheapest, most consistent, and
  the easiest way to make assets from different sources match. Parts: `Material = SmoothPlastic`
  (or a single MaterialVariant) and palette colours.
- **Hand-painted** — soft gradients and painted edge highlights in the colour map, little or no
  normal detail, roughness high and even.
- **Stylised PBR** — real normal/roughness maps but simplified and large-scale. Needs consistent
  texel density or it falls apart.

Rules that hold for all three:

- One roughness range for the world (stylised usually 0.6–0.9); stray glossy assets look wet.
- No baked lighting or baked shadows in colour maps: Roblox lights the scene and a second,
  frozen light direction is the giveaway of an AI-generated or photo-scanned asset.
- Terrain colours are set to palette swatches with `Terrain:SetMaterialColor`, not left default.
- Limit unique materials. Tinting a neutral texture with `Color` gives variety without new maps.

## 6. Light and atmosphere intent

Write the intent in words before touching settings: time of day, sun direction relative to the
main view (side-lighting shows form; front-lighting flattens it), key colour, shadow colour,
fog colour and how far the player should see. Then pick the closest preset in
`studio-recipes.md` and adjust. Atmosphere colour should come from the palette's sky or horizon
swatch so distant objects fade *into the world's colours* rather than into grey.

## 7. Prompt prefix for generators

Every text-to-3D request starts with the same sentence so results share a look. Build it from
the bible and store it there. Template:

> `<art style>, <shape rule>, <surface rule>, <palette words>, single object centred on a plain
> background, neutral flat lighting, no baked shadows, no ground plane, game-ready low-poly`

Example for a chunky coastal town:

> `stylised low-poly game prop, chunky exaggerated proportions with thick bevels, flat
> hand-painted colours, sun-bleached pastel palette, single object centred on a plain
> background, neutral flat lighting, no baked shadows, no ground plane, game-ready`

Then add the subject: `…, a weathered wooden fishing crate with rope handles`.

Tips that hold across Meshy, Tripo and Studio's `generate_mesh`:

- One object per request. "A market stall with fruit and a cat" yields a fused blob.
- Name materials and two or three shape features; skip adjectives like "beautiful".
- For matching sets, generate one, then use **image-to-3D** from concept images made in the same
  style, or reuse the exact prefix and vary only the subject.
- Ask for a low or medium polycount at generation time; decimating a dense mesh later smears the
  silhouette more than generating it light.
- For anything that tiles or snaps (walls, fences, floors), build it procedurally instead;
  generators do not respect dimensions.

## 8. Stylising an asset that arrived off-style

In Blender, on a copy, in this order — stop as soon as it matches:

1. **Scale and proportion** — thicken thin parts, scale to the chart.
2. **Recolour to the palette** — replace the base colour texture with flat palette colours per
   material, or remap the texture's hues toward the nearest swatches.
3. **Remove baked light** — flatten value extremes in the colour map, or drop the map for flat
   colours.
4. **Simplify** — decimate to the tier budget; delete interior and underside faces nobody sees.
5. **Match the bevel and shading rule** — flat-shade or smooth to match its neighbours.

If it still stands out after that, replace it. One stubborn asset costs more cohesion than it
adds interest.
