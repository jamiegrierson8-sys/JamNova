# The starter recording room: a converted garage (C83)

**Status: an experiment, awaiting the user's judgement.** Not approved, not a standard. Nothing
existing was edited. It is built beside the house, and the tier 1 desk and chair are copies of the
approved ones.

It stands in the private test place, in `Workspace.GarageRoomC83` at (0, 1, 300), with its own lawn,
the tier 1 desk (`desk-tier-01-v3`), the tier 1 chair (`chair-tier-01-v1`) and an avatar.

## The idea

A broke, over-ambitious would-be YouTuber has turned their parents' cheap garage into a bedroom
and "studio". The architecture stays a believable residential garage:

- wallpapered stud walls with chunky white skirting;
- a white-framed side window;
- an interior door from the house;
- plain pine trusses under a pitched roof;
- one cheap fluorescent batten;
- a bare painted-concrete floor.

The garage door is the signature. It has a thick pine frame and a cream sectional door, with its
tracks, spring and opener hung from the ties. The humour is all in what the owner has done to the
place:

- a mattress on pallets, one corner propped on "GO VIRAL!", a dictionary and "MATHS 2";
- a childhood star-and-moon bedsheet for a curtain and a lime bedsheet for a green screen;
- a "studio light" that is a desk lamp taped to a mop in a bucket;
- three power strips daisy-chained from one socket;
- "CRUST FUND" pizza boxes and "SUBFUEL" cans;
- boxes against the garage door marked "MUM'S STUFF" and "EGG BOXES (soundproofing)";
- an unsold box of merch;
- a door sign: "STUDIO / DO NOT DISTURB (THAT MEANS YOU MUM)".

The posters say who lives here:

- a bedsheet banner reading "ROAD TO 1,000,000 SUBSCRIBERS!!!", the noughts squeezed, the
  progress bar at "3 (one is mum)";
- a grid titled THUMBNAIL FACE PRACTICE;
- ME: THE MOVIE;
- DREAM BIG (a pigeon on a bin);
- COMING SOON: THE BIGGEST CREATOR IN THE WORLD, printed on nine sheets, one upside down.

The shelves hold real modelled objects:

- a tin-foil "100 SUBS SOON" award;
- a STUDIO FUND piggy bank;
- GET FAMOUS BY TUESDAY;
- a PARTICIPANT trophy with its price sticker.

## Colour

| Colour | Hex | Used on |
|---|---|---|
| Dusty plum wallpaper | `#5C425D`, stripe `#543B55` | The background; first `#6E3F6B`, see below |
| Warm white | `#F2EEE4` | Trims |
| Pine | `#C98A4B` | Structure |
| Blue-grey | `#7A84A0` | Concrete floor |
| Cream-grey | `#D9D2BE` | Garage door |
| Tomato red | | Duvet |
| Lime | | Green screen |
| Bright blue | | Laundry basket |
| Mustard | | Crate, bucket |
| Cardboard tan | | Boxes |
| Loud colours | | Posters only |

## The outline correction (C83, section 5)

No asset draws a line round its parts. The rules every builder worked to:

- Neighbouring parts are told apart by their own colour, a value step, soft warm occlusion and
  painted light.
- Caught-edge highlights appear only on a few chosen edges (timbers, metal tracks), at no more
  than a third of the old strength.
- Painted seams appear only where a real seam has no geometry.
- Boards and panels that must read separately are modelled, not grooved.

Two shared defaults go further than this:

- the `H.shade` edge highlight (0.14);
- the purple tint of `p.occlude`.

The builders left both unused. They were not changed, because shared modules are not edited in
an experiment.

## Geometry

The room is 15,948 triangles for all nine meshes.

| Asset | Triangles | What it is |
|---|---|---|
| shell | 897 | floor, walls, window, skirting, wall shelves |
| front | 633 | front wall and the door from the house |
| roof | 1,084 + 10 Neon | trusses, ceiling, roof, batten light |
| door | 3,242 | garage door, frame, tracks, opener |
| storage | 1,633 | steel shelving and boxes |
| bed | 2,025 | pallet bed, crate, pizza boxes |
| floor | 4,078 + 30 Neon | rug, laundry, mop light, cans, power strips |
| posters | 1,620 | posters, banner, green screen |
| shelf things | 696 | the objects on the wall shelves |

The architecture is cheap; the garage door, its frame and mechanism get the most, because they
are the room's signature. Cloth is a few big faceted folds.

Neon is used twice: the batten's diffuser and the mop lamp's bulb.

## What Roblox showed

- **The saturation boost turned the plum wallpaper violet.** The place's lighting adds +0.4
  saturation, and the dusty plum came out a loud violet-magenta. The wallpaper was made a step
  dustier and darker (`#6E3F6B` to `#5C425D`). The general finding stands: a large background
  colour has to be chosen in the place, or a step greyer in Blender.
- **The tie beams have to stay above the camera's sight line.** With the eaves at 12, the tie
  beams hid the subscriber banner from the play camera and filled the top of the frame. The eaves
  were raised to 14 and the tie beams' underside to 13.4.
- **Painted lettering reads at play distance at 55 to 80 texels a stud.** The posters were given
  most of their texture to reach that.
- **The floor turns lavender with the roof off.** The place's pink top colour shift reaches the
  floor once the sky falls on it, so the cutaway shows a lavender floor where play shows
  blue-grey.
- **The filler round the over-screwed shelf bracket reads as grey bubbles.** It is the weakest
  small detail left.
- **The doorway shows the lawn outside.** In the house it would open onto a corridor.

## Captures

`garage-room-sheet.jpg` comes first: gameplay, looking back, the desk corner and the cutaway. The
separate pictures are `roblox-1..4-*.jpg`, and `roblox-0-*` shows the violet wallpaper before
the correction. `blender-*.png` are the whole-room checks made before upload.

## Ids

- Batch `garage-room-c83`: Model 94312936623145; the rebuilt walls are in a second batch.
- Mesh and texture ids are in `art/production/creator-house/roblox_installs.txt`.

## Built by

`pipeline/blender/builds/garage_{shell,front,roof,door,storage,bed,floor,posters,shelf_things}.py`
and their `_art.py` files, family `garage-room`.
