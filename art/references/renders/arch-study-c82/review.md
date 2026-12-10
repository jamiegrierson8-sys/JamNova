# Architectural study (C82): three corner scenes

**Status: an experiment, awaiting the user's judgement.** Not approved, not a standard. Nothing
existing was edited. The house, its rooms and every approved asset are untouched.

## The scenes

The three scenes share one frame, so that they can be compared:

- a 28 x 24 stud floor with a visibly thick slab;
- two walls, back and left, open to the camera at the front and right;
- an entrance, a window, structure, trim and a roofline that leaves the top open;
- the same approved streamer desk (`desk-tier-05-v3`) and its creator-house chair
  (`chair-tier-05-v1`) against the back wall;
- a default R15 avatar, 5.2 studs tall, for scale.

They stand side by side in the private test place, in `Workspace.ArchStudyC82` at Z 200 and X
+60, 0 and -60, under the place's own lighting. Each is two meshes, a shell and a fit, with one
1024 texture each.

| | A: The Clubhouse | B: Pop Block Studio | C: The Loft Garage |
|---|---|---|---|
| Idea | a den hand-built from big lumber | a bright, graphic, premium-toy studio | a converted garage or warehouse loft |
| Shape language | hand-built and angular: leaning posts, lapped beams, giant pegs and bolts, a jagged board skyline, exposed rafters | geometric and stacked: chamfered block pillars, a stepped cornice, a crenellated skyline with a star crown, an arch with a keystone | hard-surface and heavy: oversized I-beam portals, bolted knees, cross-bracing, a monopitch roofline, a gooseneck duct |
| Dominant colour (on structure) | orange-honey timber `#E3872B` | cobalt `#2350D8` | signal orange steel `#F26B1D` |
| Fill (background) | deep teal boards `#167780`, darkening to `#0A3D47` | warm white `#FFF3DC`, sky-blue wainscot | aubergine brick `#30122B`–`#57214A` |
| Accents | mustard frames `#EBB327`; the red door `#E5432F` (the one hot accent) | yellow frames `#FFC72C`, a coral arch `#FF5A4A`, a pink Neon stage ring | hazard yellow and black, one cyan Neon line |
| Floor | warm honey planks in four tones; a painted star rug | modelled diamond tiles, tangerine and sand, with a navy border | blue-grey slab with painted markings, a desk box and a big "03" |
| Value | mid, warm against cool | high-key | low-key, so the equipment glows |
| Focal point | the desk bay under the rafters; the CLUBHOUSE sign | a stage with a Neon ring and a sunburst | the desk box under pendant lamps |
| Triangles | shell 1,639; fit 710 + door 488 | shell 1,629; fit 2,662 + Neon 65 + glass 44 | shell 902; fit 1,721 + Neon 6 |
| Humour | the sign's last letters squeezed because the painter ran out of board; nailed scrap patches over cracks | none: it is all spectacle | the stencilled "03": a working space |

All three spend well under 5,000 triangles on the whole scene: geometry goes into the big
shapes, and the painting carries the light.

## What Roblox showed that Blender did not

- **The place's colour correction adds +0.4 saturation, and the ambient light is full white.**
  Every colour comes out hotter than in Blender: A's floor turns strongly orange, B's floor
  first glared, and C's brick shifts towards violet. Palettes for this game have to be judged in
  the place, or chosen a step calmer in Blender.
- **A painted graphic pattern cannot be crisp at the density one texture gives a room.** That
  is about 10 to 12 texels a stud. B's painted checker came out soft and stair-stepped, while
  everything modelled stayed sharp. Its floor was rebuilt with the tiles as geometry, one flat
  colour each, and is now as crisp as the walls; the painted-floor version is kept in
  `ServerStorage.ArchStudyC82Old`. A's planks are geometry too and hold up. C's painted markings
  are soft close to but acceptable at play distance.
  **Finding:** large graphic colour boundaries belong in the geometry; paint carries light,
  material and small marks.
- **The default desk model in the place faces +Z,** the other way from the build convention.
  The study's copies are turned to face the room.

## Captures

All taken in the private test place:

- `roblox-<scene>-third-person.jpg`: the play camera about 14 studs behind the avatar;
- `roblox-<scene>-overview.jpg`: from the front right;
- `roblox-<scene>-empty.jpg`: the same play view without the furniture.

The current room for comparison is in `../style-research-c81/02-recording-room-stage3-tier10.jpg`.

## Ids

- Batch `arch-study-c82`: Model 117067058341086. The rebuilt B shell is in batch
  `arch-study-c82-b2`.
- Mesh and texture ids are in `art/production/creator-house/roblox_installs.txt`.

## Built by

`pipeline/blender/builds/arch_{a,b,c}_{shell,fit}.py` and their `_art.py`, family `arch-study`.
