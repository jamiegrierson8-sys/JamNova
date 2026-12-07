# Roblox game references

Three Roblox Studio exports the user supplied on 2026-12-06 (ART_STYLE C29), from earlier Roblox
games, as a broad standard: "I want you to learn from a diverse range of high-quality Roblox
assets, rather than becoming overly specialised in one particular aesthetic." Why they were
given: the JamNova assets "feel slightly too bubbly, rounded and toy-like". "Where previous
artistic assumptions conflict with the supplied references, give greater weight to the
references."

This file is the evidence: what was measured and seen, and what it means. The working playbook
that follows from it is `.claude/skills/roblox-environment-artist/references/roblox-styles.md`.
Everything here is my reading of the references; the user confirmed the files, not my figures.

Written before any asset was built from it. The user called it "Excellent analysis" and then
corrected where it led: "be careful not to overcorrect" (C30), and the first asset built from
it was "overcorrected" (C31). Read its figures as where the references sit, not as targets;
how the study turned into an approved asset is in `BENCHMARK.md`.

- **Where:** the exports stay where the user keeps them (`~/Documents/claude_exampe.obj`,
  `claude_example2.obj`, `claude_example3.obj`; 3 million triangles, too large for git).
  Read-only. Indexes, extracts and figures: `assets/generated/roblox-refs/` (git-ignored,
  rebuilt by the scripts below). Captures: `user/roblox-games/*.jpg`.
- **Tools:** `scripts/roblox_obj_scan.py` (index an export without loading it),
  `scripts/roblox_obj_extract.py` (pull an area or an asset out), `scripts/roblox_obj_specimens.py`
  (one example of every kind of asset on a grid), `pipeline/blender/ref_view.py` (look at an
  extract in a scene of its own and remove it again), `bin/jamnova measure` (reads `.obj`).
- **What an export holds:** one group per Part or MeshPart with its colour; meshes made in
  Blender keep their file name (`Meshes/<file>_<shape>`). It does not hold Roblox materials,
  lighting, or which parts glow. Part colours are stored linear; the hex values below are
  converted to sRGB (sand and grass only come out right that way).

## The three references

| | 1 · island adventure world | 2 · desk setups | 3 · awards hall and stage |
|---|---|---|---|
| What | dozens of islands, docks, towns, caves, temples, boats | six desk setups in one room, a ladder from a CRT on a plank desk to a red-and-black triple-screen station | a dark hall with seating stands, trusses, a red carpet; a small arc stage with cameras |
| Size | 23,289 parts, 2.86 M triangles, about 30,000 studs across | 1,352 parts, 36,292 triangles, 49 × 50 studs | 357 parts, 123,885 triangles, 113 × 74 studs |
| Built from | meshes made in Blender (about 120 asset files), blocks for floors and walls | Studio blocks: 1,246 of 1,352 parts are plain 12-triangle blocks | meshes and blocks; stepped and chamfered boxes, lathed fittings, lattice trusses |
| Approach (my names) | **faceted low-poly world** | **classic part-built** | **dark hard-surface** |
| Captures | `ex1-*.jpg` (specimen sheets 1–8, props, islands, mine, stall, cannon) | `ex2-*.jpg` | `ex3-*.jpg` |

## What they measure

`bin/jamnova measure` on 34 single assets pulled from references 1 and 3, beside four of mine.
L is the asset's longest dimension.

| | Roblox references | KayKit (`MODELS.md`) | Mine (PC V5 · tier 9 · chair v3) |
|---|---|---|---|
| Feature edges left as raw 90° corners | median 0.33; built things 0.68–0.99 (crate 0.69, barrel 0.82, house 0.89, plank 0.96, castle 0.99, truss 1.00) | 0.05–0.20 | 0.28 · 0.22 · 0.17 |
| Bevel when there is one | one flat facet, 0.03–0.07 L on a body, up to 0.15 L when it is a design feature (plinth, corner post) | 0.05–0.19 of the piece | 0.014 L, on almost every edge |
| Shading | built things flat (share of smooth corners: plank 0.04, crate 0.08, barrel 0.17, house 0.20, truss 0.00); grown things smooth (trees 0.76–0.97, vines 0.95) | all smooth | all smooth with weighted normals |
| Triangles per asset | quartiles 144 / 450 / 1,218; rock 56, gem 60, pillar 218, torch 246, barrel 1,353, cannon 2,476, boat 4,396 | 340–830 | 14,866 · 17,170 · 7,396 |
| Triangles per stud of L | quartiles 7 / 34 / 115, most 641 | — | about 7,100 · 6,500 · 1,400 |
| Connected pieces | median 10; cannon 22, barrel 15, crate 18 | 2–6 | 97 · 104 · 55 |
| Colours per asset | median 2; the top two cover 98 % or more of the surface; dominant colour 54–100 % | 2–4 | ten or more swatches, each a gradient, plus spectrum lights |
| Sides of a round form | by size: 6–9 on pegs, posts and wheels, 12 on a cannon barrel, 14–16 on a hero fitting, 19–21 on a tree canopy | 8 | 10 everywhere (C9) |
| Textured surface | 11 % (ref 1), 12 % (ref 2), 25 % (ref 3, mostly characters) | one gradient atlas | one gradient atlas on everything |

A whole desk setup in reference 2 (desk, chair, tower, screens, props) is 28 to 677 parts and
326 to 11,100 triangles in a footprint of about 9 × 9 studs. My tower alone is 14,866 triangles
in 2 studs.

Palettes, by share of surface (sRGB):

- **1:** mid-value earth colours. `#7D5C44` cliff brown 27 %, `#FF8262` 11 %, greens `#377E0D`
  `#438C10` 16 %, sand `#BD9C5D` 5 %, water blue `#81BCDC` 4 %. Value 0.37–1.0, median 0.49;
  saturation median 0.46. Near-black 0.1 %, near-white 0.2 %. 15 colours cover 80 % of a world.
- **2:** dark navy-black `#0F1C27` 30 %, wood `#74543E`, grey `#A0A2AD`, red `#84130A`, cream
  `#CDCAA6`, hazard yellow `#F5CE2C`. Pure black and pure white are used (3 % and 2 %).
- **3:** near-black blue-violet `#020204`–`#0A0518` for 80 % of the surface, carpet red `#320607`
  4 %, gold `#BBAF96` 1 %. Seven colours cover 80 %.
- **Inside one asset (ref 1):** two close values of one hue plus one neutral. Barrel: staves
  `#5A4130` 48 %, `#684C38` 31 %, hoops `#74757D` 21 %. Cannon: iron `#657382` and `#4F5B67`,
  wood `#5A4130` and `#684C38`. Castle: `#6EA4BE` 59 %, `#5F8DA4` 39 %. Tree: canopy 85 %, trunk 15 %.

## What every reference shares

These hold in all three, across styles that otherwise disagree. Each has its reason.

1. **The form follows what the thing is made of, not a house rule.** Built and mineral things
   (planks, crates, walls, rock, metal frames) are flat planes meeting at hard edges. Grown and
   soft things (canopies, cactus, fruit, rope, cloth, characters) are rounded and smooth. On
   mesh assets of reference 1 the hard-to-curved edge ratio is 4 : 1 on crates and 12 : 1 on
   planks, and 0 : 56 on trees. *Why it works:* the contrast is the information. A scene where
   the crate and the tree share one softness has lost the cue that tells them apart at 60 studs.
2. **A raw corner is the default; a bevel is a decision.** Most edges of a built thing are left
   at 90°. A bevel appears where it earns something: on the outline of a main mass that would
   otherwise look razor-thin against the sky (cannon rings, a pillar's cap), or as a designed
   plane big enough to be a face of its own (the stand's long chamfer, the corner posts).
   It is one flat facet with flat shading on each side, never a soft roll. *Why:* an edge
   highlight on every piece makes every piece look moulded from one plastic.
3. **Each face is one value.** Flat colour, flat shading, light from the engine. No gradients,
   no painted highlights, no baked shadow. *Why:* at play distance a prop is 40 to 150 pixels;
   three or four clean planes of different brightness read, a gradient with a rim light blurs.
4. **Detail is a few separate, chunky pieces with a real gap and a value step.** Staves with
   gaps and hoops standing proud; frame boards over a crate's panel; lighter bands on a barrel
   of a cannon; a lip of grass over a cliff. The step is small in hue and clear in value
   (`#5A4130` beside `#684C38`). *Why:* a gap is a dark line the engine draws for free, and it
   survives distance where an inset or a trim line does not.
5. **Triangles go to the outline, in proportion to how big the thing is on screen.** A rock is
   56 triangles, a pillar 218, a cannon 2,476. Round forms get more sides as they get bigger
   (6 to 21). Nothing is subdivided for smoothness. *Why:* worlds are built from hundreds of
   copies; and detail smaller than a pixel only costs.
6. **Exaggerate the one or two features that identify the thing, and leave the rest plain.**
   The cannon's fat barrel and thick-rimmed wheels, the barrel's hoops, the crate's corner
   brackets. Walls, planks and slabs are ordinary. In reference 3 nothing is chunky at all.
   *Why:* if every rim, foot and handle is doubled, nothing is emphasised and the whole reads
   as a toy.
7. **Irregularity is designed in.** Planks laid a little crooked and tinted piece by piece, a
   chipped pillar, a broken altar, leaning walls, patchwork canopy cloth. Reference 2 does it
   with composition: clutter, posters, a crooked sign. *Why:* perfect symmetry with a uniform
   edge is what manufactured plastic looks like.
8. **A world is a small kit, reused hard.** One 56-triangle rock at different sizes and turns
   builds every cave wall (205 placements). Bridge posts 280, crates 52, barrels 37, one tree 89.
   Every island is the same grammar (a faceted column, strata bands, a coloured lip, a cap), and
   a biome is that grammar in another hue with one signature prop. In reference 2 every setup is
   the same five components and the tier is carried by count, colour scheme and props. In
   reference 3 one near-black, one trim line and four modules make the hall.
9. **Two or three colours per asset, in a 55–85 / 15–40 / under 10 split,** separated by value.
   Saturated, bright colour is under 1 % of references 1 and 3: it is the accent (a gem, a
   carpet, a target's ring), not the surface.
10. **Textures are for what geometry cannot say cheaply:** printed things (screens, posters,
    flags, signs), a repeating pattern over a large face (brick courses on a house, a sand
    tile), and characters' clothing. Nine parts in ten have none.
11. **Materials are told by construction.** Wood: separate boards, gaps, two browns. Metal:
    a cool, darker neutral, thicker and plainer, with spikes or rivets at corners. Stone: large
    facets, chipped corners, strata. Cloth: sag and patchwork. Foliage: smooth blobs or flat
    leaf blades. Crystal: a few sharp facets in the one saturated colour.

## What is specific to each

**1 · Faceted low-poly world.** Chunky, warm and hand-made. Flat-shaded facets on everything
built; smooth blobs for foliage. Proportions exaggerated on identity features. Mid-value,
moderately saturated earth palette with no black or white. Terrain as large faceted columns
with bands. Detail by separate pieces and tint jitter. Assets are large (a barrel 3.3 studs, a
crate 3.8, a cannon 11.6, trees 15–22, houses 27–37) and seen from far away.
*Right for:* outdoor worlds, adventure and simulator maps, anything seen mostly from 30 studs
or more, anything instanced by the hundred, mobile.

**2 · Classic part-built.** Unbevelled blocks only; curves made of two or three steps (the CRT's
back); colour blocking and pattern made from parts (a checkerboard desk, hazard stripes);
decals for screens and posters; catalogue gear as trophies. Tiny parts are used freely (half
of the blocks are under 0.07 stud thick) because the player sits at the desk. The top-tier PC
is a dark box with one red vent strip: tier is told by the station around it.
*Right for:* interiors and tycoon-style stations, anything the player stands next to, games
that lean on Roblox's own look, and assets that must be editable in Studio.

**3 · Dark hard-surface.** Large calm planes in near-black; thin bright lines (gold, white,
light) as the only ornament; chamfers as planar design moves; real proportions, slim rails and
lattice trusses; lathed fittings with 14–16 sides and one small chamfer. The environment is a
backdrop: avatars, screens and light are the colour.
*Right for:* stages, lobbies, showrooms, modern and sci-fi interiors, and manufactured
hard-surface objects (electronics, vehicles, machines).

**4 · What I had been building (from KayKit, C12): moulded toy.** Every edge chamfered and
smooth-shaded, every box tapered or bulged, every joint collared, everything chunky, a soft
gradient on every piece. It is a real style, and none of the three Roblox references uses it.
*Right for:* deliberately cute or collectible objects, and only when asked for.

## Why my assets read as bubbly and toy-like

The same causes, in the order they matter. Each is a rule I wrote from KayKit and then applied
to everything.

1. **A chamfer on every edge of every piece** (A3, rule 8): raw corners 0.17–0.28 where the
   references' built things have 0.7–0.99. Every piece carries a highlight rim.
2. **Rounded plan corners on every main body** (A3) and **no plain boxes** (A2, rule 29):
   tapers, bulges, flares and lips turn slabs into pillows.
3. **Smooth shading with weighted normals everywhere** (A12): a chamfer shades as a roll.
4. **Everything chunky, every joint banded, every lid overhanging** (A6, rule 30): emphasis on
   everything is emphasis on nothing.
5. **A gradient on every piece** (the swatch atlas): an airbrushed, vinyl look where the
   references put one flat value per face.
6. **15 to 30 times the references' detail for the size**: about 100 pieces and 15,000 triangles
   in 2 studs. At play distance it averages into soft, busy highlights.
7. **One side count for every round form** (10): too many for a peg, too few for a hero drum.
8. **Many swatches and a full spectrum** where the references use two or three colours.

What is not at fault and stays: closed clean solids, the coplanar and export checks, objects
split by Roblox colour, naming, the kit as a toolbox, measuring before export.

## Where the references and standing direction disagree

Confirmed direction is the user's to change. These are flagged, not altered.

| Standing | The references | Status |
|---|---|---|
| C6, C7: "generous bevels", "noticeably rounded" | bevels rare, flat, deliberate | C29 is the later word on taste; I now take C6–C7 as said of the toy approach |
| C9: "exactly 10 radial sides" | 6 to 21, by size | withdrawn by the user on 2026-12-06 (C30): sides are chosen per form |
| C12: KayKit as "the standard" | a different, broader standard | KayKit kept as the reference for approach 4 only |
| C24: PC V5 "perfect"; C25: Desk V2 texturing liked | flat colour, a tenth of the geometry | V5 and the desk set are untouched; whether C29 is meant for them is open question 14 |
| C15: texturing opt-in | nine parts in ten untextured | agrees |
