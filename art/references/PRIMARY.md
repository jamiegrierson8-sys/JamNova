# Primary references, and how far to take them

The user, 2026-12-05 (ART_STYLE C20): "These attached images represent almost exactly the
artistic style I want. Treat them as our primary artistic references going forward." "Artistic
guidance, not a quality ceiling. Learn their shared characteristics rather than copying
individual designs."

Two attempts to follow them overshot, and the user set the limits (C21, C22):

- "I want sophisticated, recognisable objects with selectively exaggerated features, not
  ordinary objects made cartoonish by excessive tapering, thick borders and decorative
  attachments." (C21)
- "Avoid both extremes. I do not want excessively rounded cartoon models, nor do I want overly
  angular, faceted models with exaggerated proportions and harsh textures." "The original
  gaming PC is still a strong artistic benchmark. We should be evolving that style, not
  abandoning it entirely." (C22)

So these images adjust the gaming PC's style; they do not replace it. The benchmark to start
from is in `INDEX.md` ("Approved benchmarks"). The user's own historical Roblox assets are to
follow and will say more than my reading here.

| File (`primary/`) | Look at it for |
|---|---|
| `shrine-untextured.png` | Form with no texture: slabs with defined edges, flat faces, clear soft-against-hard, detail placed where the structure has it |
| `dj-stage-set.png` | Hard-surface props nearest our subject: layered cabinets, recessed drivers, dark bodies with a glow accent, drawn graphics on screens |
| `axes.png` | Restrained paint: a pale edge where the blade is sharp, soft dents, drawn grain; most edges carry no line at all |
| `kart-yellow.png` | A body in one rich colour kept in check by near-black recesses and trim |
| `sniper-skins.webp` | One form, many skins: two or three hues each, clear value steps, one painted motif |
| `dragon-racket.png` | A characterful object whose base shape (a racket) is still recognisable |
| `book-set.png` | A family: one base form, each member with its own corner pieces, raised emblem and palette |

## What to take from them (C22, "retain from the newer style")

| Quality | In practice |
|---|---|
| "More defined edges and flatter surfaces where appropriate" | Chamfer borders hard (`kit.chamfer` does it); flat tops flat; no bulged faces on hard parts |
| "Less excessive smoothing" | Profile bends creased; `soft=True` only on parts meant to be soft |
| "More deliberate shape language" | Decide what each part is (slab, housing, turned form, cushion) before building it |
| "Stronger distinction between soft and hard surfaces" | On one asset, soft parts rounded and fully smooth beside hard parts that are crisp and flat |
| "More purposeful placement of geometric details" | Every detail nameable by its job, composed on a centre line or grid |

## What not to take from them

Whole-part faceting and cut corners as a house style; warped masses, heavy tapers and
overhanging slabs; exaggerated proportions; a highlight on every edge; saturation on every
surface. Each of these was tried on the style study and rejected.

## What stays from the gaming PC (C22, "retain from the original style")

"Sophisticated, layered geometry", "generous but controlled bevelling", "smooth, rounded forms
where appropriate", "rich geometric detail", "cohesive, premium-looking textures", "natural and
recognisable proportions". In kit terms: shaped forms (`loft`, `lathe`, `hoop`), one wide
chamfer per piece as the default, features recessed into the form (`cut`, `slotted`), stepped
lips and collars where the object has them, a few value steps with glow as the accent.

## Techniques that came out of the style study and still hold

Tested in `pipeline/blender/builds/style_study.py` (a study; its cut-corner, faceted cabinet is
the angular extreme and is not a model to copy).

1. **Name the identifying features first** and give them the emphasis and the polygons: the
   study's woofer is a chamfered flange, a sunken light ring, a rolled surround, a cone and a
   domed cap, from `kit.hoop` and `kit.lathe`.
2. **Every detail has a job**: carry handle (a bar across a pocket), bass port, terminal cup,
   volume knob. If it cannot be named, remove it.
3. **A plane on a leaning wall**: `lean(p0, p1, out)` gives a drawing frame true to a sloped
   wall, for wells, pockets and plates.
4. **Selective smooth**: decide part by part; the study's surround and domes are smooth beside
   hard flanges.
5. **Check the form in plain grey first** (viewport colour Single, studio light), then paint.
6. Available when an object really is angular or worn, not otherwise: `cutrect` outlines,
   `kit.facet`, `kit.trim`, `chip` (edge nicks).

## Texturing, when the user asks for texture

Restrained (ART_STYLE A8). "Do not interpret hand-painted stylisation as outlining every edge
or exaggerating every colour." (C22)

`jamnova_paint.handpaint`, in its first form, is what the user called "much closer to what I
want" (C21) and "considerably better" than what followed (C22):

```python
BODY = dict(colour="#4B479E", kind="plastic")      # kinds: plastic, metal, wood, stone, fabric, glass, glow
piece.painted(BODY)                                 # then kit.build_objects(..., uv="paint")
paint.handpaint(objects, "<...>/assets/textures/<slug>/<slug>.png", size=1024)
```

It unwraps the visible faces and paints each texel from where it is on the model: a thin light
line on hard convex edges that face the key light, darkened creases, per-face light on top of a
height gradient, ray-cast contact shadows, shadows that keep their colour, a little brush
unevenness, a few soft marks. About 4 s per prop. Use `edge=` and `marks=` in a spec to turn
highlights and marks down on parts that should stay quiet.

Withdrawn (C22): highlight strokes that vary in weight and brightness with corner dabs ("too
thick, bright and uniform"), and a palette saturated on every surface.

Palette: dark and neutral colours carry most of the surface; saturation is for accents.

The gradient atlas the gaming PC was approved with (`TEXTURES.md`) also stands.

Look at a painted asset with the viewport's lighting set to Flat and colour to Texture (studio
lighting darkens it), then put the viewport back.

## Not known

How any of this looks in Roblox. Whether the painter holds up on a large asset, on instanced
parts that share a mesh (they would share one painting) or on scaled objects. It cannot draw
graphics (screens, decals, motifs).
