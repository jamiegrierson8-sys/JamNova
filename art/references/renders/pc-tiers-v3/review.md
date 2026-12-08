# PCs, third version: the painted collection of ten

C69 asked for ten new PCs that "substantially surpass our previously approved PC collection and
achieve the artistic standard of our final cameras"; C70 supplied one concept picture a tier and
said to work through all ten without intermediate approval and review the collection as a whole.
Status: **approved by the user (C71: "I'm very happy with the PC collection")**, after being
built, inspected and validated in Roblox Studio. The
approved PCs (`gaming_pc_hs_v3.py`, `pc_tiers_v2.py`) are untouched and remain the benchmark.

Built by `pipeline/blender/builds/pc_v3_tNN.py` (geometry and painting) and `pc_v3_tNN_art.py`
(swatches and pictures), on `pc_tiers_v3.py`, `pc_v3_parts.py`, `pc_v3_artlib.py` and
`jamnova_paint.py`; all ten are rebuilt, inspected and exported by `pc_v3_collect.py`. Tiers 1, 5
and 9 were made first as a checkpoint; the other seven were then built side by side by separate
agents on the shared modules, each in its own two files, and reviewed together.

## The ladder

| Tier | PC | Meshes (triangles) | Studs (l x h x w) | Light |
|---|---|---|---|---|
| 1 | Retro beige office | main 1,058 | 1.82 x 1.86 x 0.87 | a green lamp, painted |
| 2 | Black office tower | main 798 | 1.87 x 1.99 x 0.84 | two lamps, painted |
| 3 | Budget gaming | main 1,867, glass 6, Neon 198 | 2.00 x 2.01 x 1.15 | red |
| 4 | White minimalist | main 2,536, glass 10, Neon 766 | 2.07 x 2.08 x 1.13 | pale blue |
| 5 | Panoramic RGB | main 4,962, glass 6, Neon 1,066 + 486 | 2.29 x 2.22 x 1.44 | pink and blue |
| 6 | Industrial armoured | main 4,321, glass 6, Neon 162 | 2.14 x 2.15 x 1.60 | amber |
| 7 | Water-cooled | main 3,549, glass 6, Neon 1,030 | 2.46 x 2.29 x 1.36 | cyan |
| 8 | Open frame | main 6,275, Neon 624 | 2.50 x 2.41 x 1.48 | red |
| 9 | Reactor | main 4,603, glass 6, Neon 450 | 2.58 x 2.33 x 1.55 | green |
| 10 | Quantum | main 4,681, glass 6, Neon 1,122 + 252 | 2.68 x 2.55 x 1.47 | violet and lilac |

Each PC is one painted mesh with one 1024 texture (painted at 2048). Geometry is apart only where
Roblox must treat it differently: the pane of glass (`PCnnv3_GlassPane`, one-sided, sharing the
texture) and what glows (`PCnnv3_NeonGlowA`, `_NeonGlowB`). Fans' blades, boards, vents, gauges,
labels, stripes, the closed sides and the backs are pictures. No real maker's name or mark is
drawn: tier 8's picture carried one, and our own crown stands in its place.

## In Roblox Studio

Published as new Model assets to the personal account and inserted in the private test place
(placeId 76060754118731), folder `Workspace.PCTiersV3`, in a row at z = 14. The place was not
saved by me.

| Tier | Asset ID | | Tier | Asset ID |
|---|---|---|---|---|
| 1 | 76920370747099 | | 6 | 132340936486820 |
| 2 | 74087635252361 | | 7 | 104782376868246 |
| 3 | 98368390414138 | | 8 | 84073114785812 |
| 4 | 122926296001114 | | 9 | 114188509480012 |
| 5 | 72416841620200 | | 10 | 113006642014148 |

(109711978740548 is the tier 5 checkpoint upload, superseded; its instances were removed.)

Settings applied there, and written by the collect script to
`assets/generated/blender/pc-tiers-v3-studio.json`: every mesh SmoothPlastic; `GlassPane`
Transparency 0.7, CastShadow off; `NeonGlow` meshes Material Neon, TextureID removed, and the
tier's colour (`NEON` in its script). Tried on tier 5 first: a Neon mesh that keeps its texture
does not glow; a textured pane keeps its painting when made transparent.

## Checks

- `jamnova_inspect` on each PC, with and without its glass: 0 pairs of surfaces in one plane, 0
  pieces touching nothing, back faces 0.000% (tier 5: 0.006%, under the tolerance). The only
  notes are thin texture on glass and Neon, which is intended.
- `check_glb` on each prepared export against its raw export: planes and normals match (tiers 1
  and 2, single meshes, are renamed by `prep`, so that comparison finds no names to pair, as
  with the single-mesh cameras).
- Toolkit tests: 7 of 7 files pass, including the new check that a see-through part hides and
  shadows nothing.
- Seen in Studio from the glass side of all ten: glass clear with the interior showing, Neon
  glowing, no holes or flicker noticed from those views. The far sides and backs were seen in
  Studio only at a distance.

## Pictures

- `collection-as-painted.png`: the ten at one scale from the glass side and from behind, exactly
  as painted (no viewer's light; glass shown part clear; Neon as its painted fallback, which is
  duller than Roblox shows).

## My own judgement, beside the references

- **Identity.** Ten silhouettes: rounded beige tower, sharp black tower, faceted prow, soft
  white hoop, stepped panorama, bolted cube, white-and-gold jewel box, open splayed frame, long
  reactor with tank and handles, tall steel flagship on angled feet. One colour of light each.
- **Progression.** Office machines have no glass or light; 3 and 4 one window and one light; 5
  the first show machine; 6 to 9 each a theme; 10 the largest, with two lights, crowns and gold.
- **Weakest.** Tier 4 is the plainest by design and depends most on the game's own light; I
  deepened its interior and light once. Tier 2's front reads slate rather than black. Tier 10
  surpasses 9 in finish and size more than in spectacle. Backs are shared stock pictures,
  recoloured per tier.
