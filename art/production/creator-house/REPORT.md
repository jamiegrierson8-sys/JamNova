# Creator house: production report (C77 and C78), 2026-12-09

Branch `experiment/creator-house` (checkpoint commits on `bddcfca`, not pushed, not merged). Private test
place 76060754118731, saved at version 59. Catalogue: `CATALOGUE.md` (91 assets, all in Roblox, with
mesh and texture ids); backlog and resume notes: `BACKLOG.md`; house system: `HOUSE.md`.

## Completed collections

| Brief | Delivered |
|---|---|
| Ten chairs | 10, tiered |
| Ten camera stands | 10; the approved cameras are untouched and mount on them |
| Modular house, three stages | Luau builder with a wall, floor, roof and opening kit; recording room, then kitchen wing, then vlogging wing; rebuilt and furnished by script in the place |
| Ten ovens, ten fridges | 10 each, doors as moving parts with hinges, attach points for trays, pans and shelves |
| Ten counter collections | 10 sets of six modules, plus 10 islands (an island was added to every tier) |
| Ten choppable foods | 10, whole and cut states, painted insides |
| Kitchenware | two sets (cooking tools; table and small appliances), placed on the kitchens' attach points by script |
| Baking | ingredients and mixtures (14 pieces); unbaked and baked goods (16 pieces: raw and baked pairs, iced cake, cut cake, slices) |
| Real or Cake | 10 objects (mug, book, soap, phone, plant pot, hamburger, rubber duck, game controller, sneaker, camera); the whole is the real object, the two cut halves show sponge, filling and icing; made with the food cutting module |
| Vlogging room furnishings | filming set (backdrop, sofa, table, lights, display stand, parcels), wall set, second seating group |
| Recording room furnishings | floor set and wall set, awards shelf |

Kitchen tiers, in order: starter, family, diner, modern; then 5 creator (teal, copper hood, ring
light), 6 chef (steel and orange), 7 artisan (green, marble, cast-iron range), 8 luxury (black
marble and gold), 9 laboratory (white pods, cyan light), 10 cosmic (captive-sun oven, moon-vault
fridge, floating island). Each tier 5 to 10 kitchen also sets its own wall and floor finish.

## Roblox validation

Every asset was uploaded as a new Model to the personal account, inserted into the private place
only, installed by the same script, and recorded with its ids. Looked at in the game's lighting:
all ten kitchens inside a house with kitchenware on their attach points; the vlogging room as a
filming set with its second seating group; the dining set; the recording room; foods and Real or
Cake whole and cut; both baking sets. Blender inspection for every new asset: no back faces, no
surfaces in one plane; the only "touching nothing" counts are one-piece objects (a false flag).

## Weaknesses (in order of how much they show)

1. One kitchenware set and one furnishing style serve all tiers: pastel kitchenware and a wooden
   dining set look out of place in the luxury, laboratory and cosmic kitchens.
2. Counter sets are the plainest part of every kitchen; tiers 9 and 10 are boxy.
3. The house kit's own textures are thin, and its tile picture is mint, so tiers 8 to 10 use boards
   or plain floors.
4. Real or Cake: the phone and controller have small cut faces; the sneaker is a simple shape.
5. Baking: flour pile and turned-out loaf are plain.

## Outstanding

Opened doors of tiers 5 to 10 and the baking fills in the bowl were not looked at in Roblox.
Showroom bays of tiers 2 to 10 stand beyond the baseplate. Shared-module findings from the builders
are listed in `BACKLOG.md` and were not fixed (C78 asked for no framework work).

## New capabilities

Sets (one upload, many modules with place points); moving parts with hinges; cuttable objects with
painted insides (`cut_v1`), reused for Real or Cake; batch upload and one installer for every
family; attach points that dress a kitchen by script; a house builder with stages, room placement
points and per-tier finishes; a generated catalogue; a standing brief for parallel builders.

## Time and resources

Work ran on 2026-12-09. Two interruptions: the weekly Fable limit was reached while six kitchen
builders were running (their drafts were kept and finished later), and usage credits ran out once.
C78 allowed 100 dollars: usage credits stood at 301.45 when it arrived and about 377 at the close,
so about 76 was used. That bought eleven builder runs (six kitchen tiers finished from drafts, two
baking sets, two Real or Cake groups, room extras), never more than four at once, and the
integration. No rebuilds of earlier work and no framework changes were made.

## Backups

`$JAMNOVA/backups/2026-12-09-creator-house-milestone-1`, `-milestone-2` and
`-milestone-3` (the last holds this state: sources, exports, textures, Roblox-ready batches,
records). Binaries stay out of Git; the repository is public and holds no reference material.

## Decisions for you

- Whether tiers 8 to 10 should get their own kitchenware and dining furniture.
- Whether the house needs its own floor and wall pictures per tier (a grey tile first).
- Whether to fix the shared-module findings before the next collection.
- Whether to push the branch; nothing has been pushed.
