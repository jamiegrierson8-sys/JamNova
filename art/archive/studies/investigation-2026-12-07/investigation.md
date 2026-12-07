# Artistic and technical investigation: findings

Written 2026-12-07 in answer to your request "Artistic and Technical Research"
([the request, word for word](request-2026-12-07.md)). Status: findings for us to review together.
Nothing has been adopted, and nothing in production was changed.

## How to read this

Every finding carries one of three labels.

- **[Seen]** I observed or measured it directly: in a mesh, a texture, a picture, a project file, or
  a test I ran.
- **[Inferred]** My reasoning from things I saw. It may be wrong.
- **[Untested]** A hypothesis nobody has tried yet.

Four things to keep in mind:

- The pictures are Blender viewport captures (colour, plain grey, wireframe), not renders. They show
  form and colour fairly. They do not show how Roblox lights a model.
- Nothing has been looked at inside Roblox Studio. Everything about how an asset looks in the game
  is either **[Untested]** or taken from Roblox's documentation.
- The measurements describe what exists. None of them is proposed as a target, a default or a pass
  mark.
- I made no production asset and changed no approved asset, script, export, rule, kit default,
  benchmark note or lesson. I ran two small technique tests in a scratch area; what they produced
  are test pieces, not assets.

## 1. The short version

1. **Our approved work is assembled, and that is not the problem.** [Seen] The benchmark PC is 163
   separate closed pieces and the approved top-tier PC is 174. What sets the approved work apart
   from the failed cameras is how the pieces meet and what they are. The body is cut once and parts
   are seated in pockets (35 and 44 such calls in the approved camera and desk-tier scripts, none
   in camera versions 6 to 8). The subjects really are assemblies. Smooth forms are not pushed into
   smooth forms (none in the benchmark PC, 36 in the fifth-version skull camera).

2. **The reference packs show a second way to be coherent that we have never used.** [Seen] In the
   sci-fi and KayKit packs the main body is itself a designed surface: slopes, recesses, wings, lips
   and openings are modelled into one shell, and the separate parts are few and large. In terminal
   014, two pieces carry 90 % of the surface. In the KayKit fridge one piece is 91 % of the surface
   and the door split is a groove in it.

3. **Those references get their liveliness from slopes, tapers and big chamfers on firm-edged
   forms, not from roundness.** [Seen] The sci-fi machines carry 10 to 21 % sloped flat surface
   against 3 to 8 % in our approved families, and both packs have about the same share of
   chamfer-angle edges as the benchmark PC. Your eighth brief asked for slopes, droops, curves and
   "unexpected changes in angles". I delivered almost only the curves: curved surface rose to
   73 %, sloped flat surface stayed at 4 %, and right-angle edges fell from 39 % to 7 % of the
   edge length.

4. **In the camera experiments I followed the words of each brief literally, on every camera at
   once, with no picture of the degree you meant.** [Seen] The eighth brief listed devices to
   experiment with (flared lenses, slopes, droops, varied thickness) and added "Do not apply every
   stylistic technique to every camera." All three cameras got a flared lens (its mouth at least
   1.7 times its narrowest diameter on the two I could measure), a soft sloping body and no
   secondary detail. The same brief asked for "a combination of angular and rounded geometry"; the
   result is 73 % curved. Your concept sheets, the only pictures of stylised cameras you have given
   me, show chunky cameras with straight lenses whose character comes from composition, thickness
   and surface. I never put them beside what I built. I did put the approved cameras beside the
   seventh and eighth versions, wrote down what that showed (the eighth cinema camera has "far
   less to look at"), and presented the work anyway.

5. **In the Pet Simulator image, value is carried mostly by surface and light.** [Seen] The chest
   is a simple, undistorted, crisply faceted chest. What makes it desirable is saturated colour,
   painted pattern, gradients, glow, sparkles and thick straps. Our pipeline cannot make most of
   those signals. None of our 230 exports has a glowing surface, a normal map or an unwrapped
   painted body; colour is one gradient swatch per piece plus painted screens.

6. **The swings between extremes have a mechanical cause.** [Seen in the records; the diagnosis is
   Inferred] Each note about one component was stored as a rule worded for everything, or applied
   as one switch across a whole collection. Eleven of your notes warn against exactly this. The
   working rules stop at C37. They were drawn from one PC and three environment references, so they
   describe calm background props. Nothing in the checklist asks whether an asset is appealing. Its
   one comparison with approved work asks whether the asset was made the same way, not whether it
   is as good to look at.

7. **The advanced techniques are feasible here, and they were never the limit.** [Seen] Reducing a
   780,000-triangle model to 4,000 triangles, unwrapping it and baking normal, colour and shading
   maps ran without a screen in 15.5 seconds, and the result passed through our existing export
   step. A skull built dense from added and carved volumes takes about 3 seconds per pass and reads
   more like a skull than anything I made before. It improved only when I looked at each pass and
   corrected a specific fault. Adjustments I made without looking made it worse.

8. **The most valuable changes are about judgement and evidence, not machinery.** [Inferred] Start
   each asset from its own picture. Keep that picture and the nearest approved asset beside every
   stage, and act on what the comparison shows. Choose the construction per component. Treat each
   note as scoped to what it names. Shrink the written framework. Add a texture route for hero
   assets. Section 11 sets these out for discussion.

---

## 2. Reference catalogue

### 2.1 The benchmark for your taste: approved PCs, desks and cameras

![Fifteen approved assets with their materials](img/04-approved-set.jpg)

*Figure 4. Fifteen approved assets, viewport colour.*

| Family | Your verdict | Assets measured | Triangles (median, range) | Mesh objects per asset |
|---|---|---|---|---|
| Benchmark PC | approved (C32, C33) | 1 | 15,744 | 29 |
| PC tiers, second version | approved | 9 | 4,136 (1,830 to 17,598) | 11 (9 to 33) |
| Desk setup, fourth version | approved (C43) | 5 | 1,944 (1,680 to 4,816) | 14 (9 to 15) |
| Desk tiers, revised | "im a fan" (C45) | 7 desks | 3,224 (1,324 to 5,564) | 14 (9 to 29) |
| Cameras, third version | "I approve all 10 cameras." (C40) | 10 | 5,343 (2,312 to 11,216) | 24.5 (16 to 32) |

These stay the primary benchmark, as you asked. Section 5 says why I think they work.

### 2.2 Roblox references you supplied in earlier investigations

| Reference | What it is [Seen] | What it is good for | What it cannot teach |
|---|---|---|---|
| Three Roblox Studio exports (2026-12-06): an island adventure world, a room of six desk setups, an awards hall and stage | 23,289 parts and 2.86 million triangles; 1,352 parts and 36,292 triangles (1,246 of them plain blocks); 357 parts and 123,885 triangles. 35 captures in `user/roblox-games/`. | Restraint in environments, raw corners, two-colour assets, how little geometry a background prop needs. | Hero items. All three are places. The export also carries no material, glow or lighting. |
| The desk-setup room in particular | A ladder of six setups from a beige CRT on a plank table to a red-and-black triple-screen station. Blocky, flat colours, painted screens. | Showing value by *adding*: more screens, a trophy, flags, props, a stronger colour scheme. | Form design. Almost everything is a plain block. |
| Five in-game desk setup screenshots (fire, skeleton, toxic, purple, white) and two chairs (2026-12-05) | Conventional PC, monitor and keyboard shapes themed by texture, glow and a few properly modelled organic parts. | The closest references to our subject. They show a themed hero beside plain furniture. | Their meshes. I have only the pictures. |
| The PC photograph, nine PC tier pictures, six real-camera photographs | Real products. | The archetypes the approved PCs and cameras were built from. | Stylisation. |
| Four camera concept sheets (with C46, 2026-12-07) | Ten themed cameras per sheet, drawn as chunky game icons. | The only finished pictures of cameras in the style you want. Your later brief (C53) set the themes aside; the form language is still evidence. See section 6. | Back and side views. Each camera is drawn from one angle. |
| Eight modelling-method pictures (C48, C50) | A retopologised skull, icing as one surface, a boss blended into a plate, a shaped casing, two stylised skulls, painted donuts, a stylised security camera. | What "properly modelled forms" look like, as against "assemblies of individual shapes". | Their meshes. |

The skeleton setup is worth a specific note. [Seen] The desk is a plain plank with a wood texture.
The monitor is a plain white frame on a rib-spiral stand. The keyboard is a black slab with a cyan
glow. Only the PC is elaborate: a dark rocky base, a ribcage wrapped over a glowing core, and a
cleanly modelled, anatomically correct skull. Three levels of finish sit in one picture, and only
one object is the hero.

### 2.3 The image supplied with this request

`user/investigation-2026-12-07/ref-01-chest-and-machine.webp`: a chest beside a machine, in the
style of Pet Simulator. [Seen in the picture]

- **The chest.** A squat, chunky, archetypal chest. The lid is an arc made of about five flat
  facets. Two thick straps stand proud of the body, each about a fifth of the chest's width, with
  their corners cut at 45 degrees. A large lock plate carries a diamond. Four chunky feet have
  inset glowing squares. The faces are flat and the chamfers large; nothing is rounded off.
- **Its surface.** The body is deep blue-violet with large painted cyan swirls. The straps run
  from magenta to violet. There are white four-point sparkles. No part of the chest is a neutral
  colour.
- **The machine behind it.** A plain two-tone grey box with a few bright square lights, two cyan
  bars, a lever, three vent slots, a thick yellow cable and spark effects.
- **The room.** Pale lavender, low contrast, large flat blocks, and a glowing dashed pad under the
  chest.

Three levels of finish share the frame: the room, the machine and the chest.

### 2.4 The five packs

![The new packs: KayKit appliances, Quaternius furniture, sci-fi machines, small items](img/01-new-reference-packs.jpg)

*Figure 1. A sample of the new packs. The pale faceted ball among the Quaternius furniture is a
stray mesh that ships inside that pack's chest file.*

I read the actual meshes, UVs, materials and textures of every model, not only pictures: 1,391
models across the five packs, with the same tool run over 230 of our own exports. The numbers are
in `data/`.

| Pack | Source and licence [Seen in the pack's files] | Size | How it is made [Seen] | What to learn from it | What not to take from it |
|---|---|---|---|---|---|
| **Sci-fi props** (one Blender file) | No author or licence file came with it. | 1,084 assets in named collections. Median 316 triangles; machines 372 (security cameras) to 2,713 (turrets). | 84 % four-sided faces. Bodies are designed shells. One 1,024 px colour palette, one 4,096 px sheet of painted screens, glowing strips on 813 assets, glass. | The best construction model we have for hero devices and machines: shells with features, slopes, selective smooth shading, glow. | Its palette, which is muted (92 % neutral colour), and its sci-fi styling. |
| **KayKit Restaurant Bits 1.0** (free version) | Kay Lousberg, CC0. | 144 models. Median 272 triangles; appliances 302. | 76 % four-sided faces; hard edges marked by hand on 138 models. One 1,024 px atlas of 32 gradient strips. Soft bevelled corners. | Designed bodies on a tiny budget, and the gradient atlas our own atlas copies. | It is bright and simple: background and gameplay-prop level, not hero level. |
| **Quaternius Fantasy Props MegaKit** (free version) | Quaternius, CC0. | 94 models. Median 763 triangles. | 96 % four-sided faces. Four 2,048 px trim sheets with normal maps, overlapping UVs, vertex colours on 63 models. | Trim-sheet texturing with normal maps on low-polygon props; the anvil as one continuous form. | The rustic styling. One file (the chest) carries a stray mesh, which spoils that one row of my survey. |
| **Fantasy Weapons, free sample** | Arkast Studio. Royalty-free; no redistribution of models or textures; not to be used to train AI. | 6 weapons, each as a dense original (15,462 to 780,272 triangles) and a game version (11,999 to 19,999). | The originals are single closed surfaces. The game versions are automatic reductions with baked 2,048 px maps: 3 to 1,078 loose pieces and 1,347 to 5,803 UV islands each. | Direct evidence of how much a baked normal map carries, and of the dense-to-game chain. | Its style (realistic dark fantasy), its triangle layout and its UV layout. The shield's skull has teeth above the eye sockets, so it is no anatomy reference either. |
| **Nature** (63 Blender files) | No author or licence file came with it. | Median 632 triangles; all four-sided faces. | Foliage as flat cards with transparency (one birch is 974 pieces), curved tapering trunks, faceted rocks. The textures were not in the download. | Organic silhouettes and taper with few polygons. | Colour and texture: with the images missing I could not assess them. |

![The nature pack as plain forms and wireframes, and six game-version weapons](img/13-nature-and-weapons.jpg)

*Figure 13. The nature pack as plain forms and as wireframes, and the six game-version weapons
with their maps.*

A note on handling. The weapons licence forbids redistribution, and figures 8, 9, 10 and 13 show
its models and small copies of its texture maps, so those figures should stay out of any public
repository. The pack files themselves sit in a git-ignored folder.

### 2.5 Pet Simulator, from public sources

- **Official screenshots.** [Seen] I looked at two screenshots on BIG Games' own site
  (`https://www.biggames.io/post/pet-simulator-99-update-105`) and did not copy them. They show a
  gumball machine (a glass sphere of large spotted balls on a round yellow base with a blue arched
  door), stud-topped brick blocks, blobby trees, rainbow arches, cube-shaped pets with flat faces,
  chained "Locked" eggs, gift boxes, pale ground and scalloped grass-topped cliffs. Big simple
  forms, candy colours, smooth gradients, very little fine detail.
- **How value is shown.** [From BIG Games' public data, read by the research helper] The studio's
  public item data lists a colour per rarity, a golden variant of each pet, separate "huge" and
  "titanic" size tiers, and animated textures; the studio's own posts add "shiny" variants. Value
  is shown by re-colouring, animated colour, sparkle and scale.
- **How the pets are made.** [Community sources, not verified] Each pet is described as one mesh
  with one painted texture that "uses a bit of gradient-based lighting". I found no account by the
  studio's own artists.
- **What I could not get.** I have not inspected a single real Pet Simulator mesh. Everything
  above comes from pictures and public data. Section 12 asks whether you want that gap closed.

The full source list, with each claim marked as verified, community or unverified, is in
[data/web-research.md](data/web-research.md).

---

## 3. What the successful work does: specific examples

Each example says what I saw and then, marked [Inferred], why I think it works.

![Nine reference assets, each connected piece a different colour, beside its largest piece alone](img/02-pieces-references.jpg)

*Figure 2. Nine reference assets. Left of each pair: every connected piece in its own colour.
Right: the largest piece on its own, in plain grey.*

![Five sci-fi assets with materials and as wireframes](img/06-scifi-closeups.jpg)

*Figure 6. Five sci-fi assets with their materials and as wireframes.*

### 3.1 Primary, secondary and tertiary forms

- **The chest.** [Seen] One primary mass: a squat box with a faceted lid. Seven secondary forms:
  two straps, a lock plate, four feet. Almost no modelled small detail: a diamond, four inset
  squares. The painted swirls do the work that small geometry would otherwise do.
- **Sci-fi terminal 014.** [Seen] The largest piece is the upper console, 49 % of the surface: a
  level deck with a rolled front lip, a screen wall that leans back with a recessed bay, and side
  cheeks that slope down from the wall to the deck, all in one surface. The base, with a knee
  recess between two legs, is a second large piece. The secondary parts are a few panels and a
  keyboard tray. The small detail is painted screens and a handful of buttons.
- **The benchmark PC.** [Seen] The primary form is a frame with cut corners and large openings.
  The richness is in the secondary layer: fans, graphics card, handle, side screen.

Where the triangles go, by size of piece [Seen]. "Large" means a piece longer than half the asset,
"small" means shorter than 15 % of it. The figures are medians, so a row need not add up to 100.

| | Large pieces | Middle pieces | Small pieces |
|---|---|---|---|
| KayKit appliances and furniture (50) | 49 % | 32 % | 9 % |
| Sci-fi terminals, vending machines, turrets, generators, security cameras (65) | 42 % | 37 % | 13 % |
| Benchmark PC | 12 % | 57 % | 31 % |
| PC tiers, second version (9) | 25 % | 42 % | 30 % |
| Cameras, third version, approved (10) | 2 % | 71 % | 21 % |
| Cameras, eighth version (3) | 58 % | 23 % | 5 % |

[Inferred] There are two working recipes here. The packs put the design into the large forms. Our
approved work keeps the large forms plain and puts the design into a rich, well-seated middle
layer. Both read as deliberate. The eighth cameras match the packs' numbers and miss their
substance: the triangles went into the large pieces, but those pieces carry no features (figure
3, bottom row), and the middle layer that made the approved cameras rich was removed.

### 3.2 Silhouette and exaggeration

- **Approved camera 6 (the telephoto).** [Seen] The lens is up to 1.2 times as tall as the body
  and about three times as long as the body is deep. It is still stepped and nearly straight, like
  a real telephoto lens: its widest step is 1.26 times its narrowest.
- **The other approved lenses.** [Seen] 0.57 of the body's height on camera 1, 0.85 on camera 7,
  about equal to it on camera 10. Widest step 1.1 to 1.4 times the narrowest.
- **The concept sheets.** [Seen in the pictures; sizes estimated by eye] Lenses between about half
  and nearly the full height of the body, straight-sided, with thick stepped rings.
- **The eighth cameras.** [Seen] The lens mouth is 1.02 and 1.13 times the body's height on the
  two I could measure, which is no larger than the approved telephoto. The difference is the
  shape: the mouth is at least 1.7 times the narrowest diameter. The third lens droops and flares
  the same way.
- **Sci-fi turret 008.** [Seen] An octagonal shroud far larger than the mount it sits on, over a
  squat trapezoid base with a flange. Top-heavy, yet it plainly stands.

[Inferred] The exaggeration that works enlarges and thickens the features that identify the object
(lens, reels, straps, shroud) while keeping enough of their shape for the object to be recognised
at once. Your eighth brief asked me to experiment with flared and cone-shaped lenses, so the flare
itself was asked for. What went wrong is the degree, and that all three cameras got it: at a
glance they read as megaphones. The size was never the fault; the approved telephoto lens is just
as large.

### 3.3 Curvature, tapering, slopes and changes of angle

- **Terminal 014.** [Seen] In side profile: an upright base, a deck that overhangs it, a slope
  rising from the deck, a screen wall that leans back, a flat top, an upright back. Five changes
  of direction, all between flat surfaces, with soft shading on the corners.
- **The chest lid.** [Seen] A curve stated as about five flat facets.
- **Security camera 013.** [Seen] A straight housing whose back end tapers, about 88 triangles.
- **Quaternius anvil.** [Seen] Nearly one continuous form (one piece is 92 % of its surface) in
  750 triangles: flat face, a waist that tapers in a concave curve, a flared foot, a tapering
  horn. The curves sit where the real object is forged.
- **KayKit fridge.** [Seen] Wide soft corners and gently bowed faces on a plain upright box.
- **Nature pack.** [Seen] Trunks that curve and taper along their whole length; rocks as single
  closed forms of about a hundred faces (figure 13).

How much surface is sloped but flat [Seen]: sci-fi terminals 17 %, generators 17 %, security
cameras 10 %, cargo drones 21 %. KayKit appliances 6 %. Ours: benchmark PC 8 %, PC tiers 3 %, desk
setup 3 %, desk tiers 6 %, approved cameras 7 %, eighth cameras 4 %.

[Inferred] When you asked for "sloping surfaces, droops, curves and unexpected changes in angles",
the nearest working examples are these: forms that stay firm and planar and change direction. I
reached for softness instead. The benchmark PC already uses the device once, in the 45-degree cut
corners of its plan, and that cut is a large part of its character.

### 3.4 Thickness and visual weight

- **The chest.** [Seen; sizes estimated by eye] Straps about a fifth of the width each, standing
  proud. Feet and lock plate on the same scale.
- **The concept cameras.** [Seen] Lens rings, grips and top plates are all thick enough to read at
  icon size.
- **The benchmark PC.** [Seen] Thick frame bars around the glass, a thick handle, solid feet.
- **Sci-fi turret and camera.** [Seen] Loop handles and lens rims far thicker than real ones.
- **The fourth cameras.** Your note: "Some parts feel too thin, fragile or insubstantial." (C47)

[Inferred] Thickness is applied to a small number of secondary forms, and it does two jobs. It
keeps them readable at gameplay distance, and it makes the object feel solid and worth having. The
main body keeps believable proportions. Thickening everything equally would bring back the toy
look.

### 3.5 Flat, angular and rounded surfaces together

- **Your own statement** (C50): "A PC chassis should predominantly use sharp, deliberate
  hard-surface geometry. A mouse should have a smooth, organic outer shell with defined panel
  separation. Chocolate icing should have soft, flowing, rounded geometry."
- **Turret 008.** [Seen] An octagonal shroud around concentric round rings; a round turntable on
  a faceted base.
- **The skeleton setup.** [Seen] A flat plank desk, a faceted rock base, smooth bone.
- **Inside one pack.** [Seen] The sci-fi containers and vending machines have no curved surface at
  all. Its armchairs are 84 % curved. Same pack, same palette.
- **Our approved set.** [Seen] The PCs are 1 to 7 % curved. The approved mouse is 40 % curved.

[Inferred] The treatment follows what each part is, and the contrast between treatments is itself
a source of appeal: round rings look rounder inside an angular shroud. One treatment across a
whole asset removes that contrast, whichever treatment it is.

### 3.6 Surface continuity and coherent construction

- **KayKit oven.** [Seen] The door frame, the window recess, the control slot and the overhanging
  top are all in the body. One piece is 77 % of the surface.
- **KayKit fridge.** [Seen] One piece is 91 % of the surface. The split between the doors is a
  groove in that piece.
- **Sci-fi vending machine 001.** [Seen] A frame whose openings have cut corners and whose side
  carries notches, in one piece.
- **Sci-fi generator 002.** [Seen] The cradle, its rolled lip and its carry handle are one piece.
- **How the packs are built.** [Seen] Mostly four-sided faces (76 %, 84 %, 96 % in the three
  manufactured packs), with hard edges marked by hand. That is the trace of modelling on one
  surface: extruding, insetting, cutting loops, moving points. The two packs that came as Blender
  files carry no subdivision or bevel modifiers; what ships is the finished low-polygon mesh.
- **Our one approved soft form, the mouse.** [Seen] Lofted shells that share their cross-sections,
  so they fit each other by construction. Its main piece holds 33 % of its triangles.

Section 7 draws this together.

### 3.7 Selective smoothing and bevelling

- **Security camera 013.** [Seen] The housing is an eight-sided box. Its faces are flat, and the
  shading runs smoothly across the chamfers, so it reads as a moulded shell with soft corners. No
  extra triangles are spent on the softness.
- **Across the packs.** [Seen] About a third of angled edges are shaded smooth (0.29 to 0.35 for
  KayKit appliances, Quaternius, terminals and security cameras; 0.49 for turrets).
- **Our approved work.** [Seen] Almost none: 0.01 to 0.10. The chamfers are flat facets with hard
  borders. That crispness is part of what you approved.
- **The eighth cameras.** [Seen] 0.45 of angled edges smooth, with hardly a firm edge left to
  contrast with.
- **KayKit.** [Seen] 138 of 144 models have their hard edges marked individually.

[Inferred] Softness is as much a shading decision as a modelling one, and it is made edge by edge.
A crisp chamfer says "cut or machined": right for a PC frame. A chamfer shaded smooth says
"moulded": right for a camera housing or an appliance. An asset can hold both. Our kit makes one
choice for every edge by an angle threshold, which is why my assets come out all crisp or all
soft.

### 3.8 Complexity and where the detail sits

- **The chest.** [Seen] Detail gathers at the lock and straps. The body carries pattern only.
- **Terminal 014.** [Seen] Detail gathers on the screen wall. The base has one inset panel.
- **The benchmark PC.** [Seen] Detail gathers behind the glass and on the top. The back and the
  far side are quiet.
- **The fifth cameras.** [Seen] Detail everywhere: teeth, studs, straps, reels, buttons (figure 5).
- **The eighth cameras.** [Seen] Detail nowhere.

[Inferred] The successful assets have one or two places where the eye is rewarded and large areas
where it rests. Both failures are failures of distribution, not of amount.

### 3.9 Colour hierarchy and separation of materials

- **The chest.** [Seen] Three roles: a deep blue-violet body with a cyan pattern, magenta-to-violet
  straps, white and cyan light. The background is pale and desaturated, so the chest stands out.
- **The concept cameras.** [Seen] One saturated theme colour, a dark neutral, and glow.
- **The approved PCs.** [Seen] A very dark blue-grey body (average brightness 0.30 on a scale of 0
  to 1) with one or two saturated accents on thin lines, fans and screens.
- **The packs.** [Seen] Much brighter: average brightness 0.43 to 0.83 by group.
- **Sci-fi pack.** [Seen] A neutral body with small bright glowing strips, on 813 of 1,084 assets.
- **Material separation.** [Seen] In the turret every material has its own brightness and its own
  boundary: light base, dark shroud, hazard stripe, glowing line. In the KayKit oven: light body,
  dark window, coloured knobs.

[Inferred] The dark body is right for gaming hardware and it makes the accents glow. It is not
obviously right for every category: the chest and the Pet Simulator screenshots have no dark
neutral at all. This is a question for you (section 12).

### 3.10 Texture painting and baking

![The packs' texture schemes](img/07-texture-schemes.jpg)

*Figure 7. Texture schemes. Top: the KayKit gradient atlas, the sci-fi palette, the sci-fi sheet of
painted screens. Bottom: a Quaternius trim sheet, its normal map, and a second trim sheet for
metal.*

| Scheme [Seen] | Who uses it | What it gives |
|---|---|---|
| One atlas of 32 gradient strips; each face mapped to a strip | KayKit; ours (copied from it) | Soft top-to-bottom shading for almost no cost. No pattern, no wear, no painted light. |
| A colour palette mapped by points, plus a sheet of painted screens, plus glowing strips | Sci-fi pack | Flat clean colour, real glow, rich screens. |
| Four shared trim sheets with normal and roughness maps; overlapping UVs | Quaternius | Wood grain, metal wear and bevelled-edge highlights on very low meshes. |
| One set of maps per asset, baked from a dense original | Fantasy weapons | All fine detail carried by the texture (figure 8). Their automatic UVs are confetti (figure 9). |
| One painted texture per item with painted light and pattern | The chest; Pet Simulator pets (community sources) | Pattern, gradient, rim light and glow painted where the artist wants them. |

![The shield as a 780,272-triangle original and as a 19,999-triangle game version](img/08-shield-high-to-low.jpg)

*Figure 8. The weapons pack's shield: the dense original, the game version with its maps, and the
game version's bare form and wireframe.*

![Base colour and normal maps of the shield and axe](img/09-weapons-baked-textures.jpg)

*Figure 9. Baked maps from the weapons pack. Thousands of tiny UV islands: nobody could paint on
these, and they are at risk when the game shows a smaller copy of the texture.*

[Inferred] Our texture scheme is the cheapest of the five and the least expressive. It suits the
approved PCs because their interest is in geometry and painted screens. It cannot make a chest
like the one you sent, and it cannot make lava cracks, icing sheen, bone shading or wear except
as more geometry.

### 3.11 How quality, rarity and value are communicated

- **Pet Simulator.** [From the studio's public data] A colour per rarity, golden and shiny
  variants, size tiers, animated textures.
- **The chest image.** [Seen] Saturation, pattern, glow, sparkles, a lit pad, and a pale room
  around it.
- **The desk-setup room export.** [Seen] More things: screens, trophy, flags, props.
- **The concept cameras.** [Seen] The theme's material and ornament (crown, flames, bones), more
  glow tier by tier, and a bigger class of camera (compact at the bottom, cinema at the top).
- **Our approved PC tiers.** [Seen] Material (beige plastic, then dark metal, then gold trim),
  accent colour, glass with lit insides, more fans.

[Inferred] There are at least six separate levers: material and colour; amount of glow; a
signature ornament; the size or class of the object; pattern and animated texture; effects around
the object. More geometry is only one lever, and in the Pet Simulator look it is not the main
one. Our tiers so far pull the first, third and fourth. The second and fifth need the texture
route in section 9.

---

## 4. Roblox's artistic language, and three levels of asset

### 4.1 What the language is

[Seen across the chest image, the official screenshots, the in-game setups and the concept sheets]

- Big, simple masses that read at a glance, on archetypes that stay themselves: a chest is a
  chest, a camera is a camera.
- Chunky proportions and thick secondary forms.
- Clean surfaces with deliberate large chamfers or soft rolled edges.
- Saturated colour in a few clear roles, smooth gradients, painted light.
- Glow, and effects around the object.
- Very little fine modelled detail.

[Inferred] How it differs from its neighbours:

- **Generic low-poly art** shows its facets as the look, as the rocks, crates and buildings of the
  island world export do. Here the facets are few, large and chosen, and the surfaces between them
  are clean.
- **Traditional cartoon art** bends and squashes forms. Here nothing is rubbery. The forms are
  geometric and stable: toy-solid, not elastic.
- **Realistic game art** keeps real proportions for small parts and adds fine wear and grime. Here
  small parts are enlarged or dropped, and the surface is clean.

### 4.2 Playful without childish

[Inferred, from comparing what you approved with what you rejected]

| Reads as playful and appealing | Reads as childish, bubbly or distorted |
|---|---|
| Squat, thick proportions on a form that keeps its real logic | The form itself bent, inflated or drooping |
| A few secondary forms made much thicker | Everything thickened and rounded equally |
| Large chamfers, or soft edges on flat faces | Rounding that eats the flat faces |
| Saturated colour against a dark or pale ground | Flat toy primaries with no ground to play against |
| One signature feature | Features competing everywhere, or none |

The evidence for the right-hand column is our own history: the first PC tiers ("slightly too
bubbly, rounded and toy-like"), the first camera of the second camera set ("too toy-like, almost
like a Fisher-Price product"), and the eighth cameras, which I think fail the same way though you
have not yet said so.

### 4.3 Different levels of stylisation in one scene

[Seen] In your chest image, in the skeleton setup and in the official screenshots, three levels of
finish sit side by side.

| | Background | Ordinary gameplay prop | Hero asset |
|---|---|---|---|
| Example | The lavender room; the plank desk | The grey machine; the plain monitor | The chest; the skeleton PC |
| Job | Give space and scale; stay out of the way | Be recognised and used | Be wanted |
| Form | Large flat blocks | One clear shape, a few features | An archetype with a signature feature, thick secondary forms, depth |
| Colour | Pale or dark, low contrast | Two tones and a few bright points | Saturated, patterned, several roles |
| Texture and light | Flat colour | Flat colour, small lights | Painted pattern and gradient, glow, effects |
| Reward for a close look | None needed | Little | A lot |

[Inferred] Our PCs, desks, cameras and other unlockable equipment belong in the right-hand column.
The three Roblox exports I studied earlier belong almost wholly in the left-hand and middle
columns, and our written rules were drawn from them. That mismatch is one root of the
"underdeveloped" results: I was holding hero assets to a background standard of restraint.

### 4.4 What the platform allows a hero asset

[From Roblox's documentation; sources in `data/web-research.md`]

- 20,000 triangles per mesh; no documented limit per model. A larger mesh is reduced
  automatically, not refused.
- Textures up to 4,096 px since 30 January 2026, shown smaller on weaker devices.
- Per mesh: one colour map, one normal map, one roughness map, one metalness map, and since 12
  February 2026 a glow mask.
- One UV layout and one material per mesh.
- The number of separate meshes drawn matters more to performance than the triangle count.

[Seen] The benchmark PC uses 15,744 triangles across 29 mesh objects, one 1,024 px colour map and
nothing else. There is room, above all in texture and glow. Whether the game should spend it is
your call, and how it looks on a phone is [Untested].

---

## 5. Our approved assets, and why they work

![Ten of our assets, each connected piece a different colour, beside its largest piece alone](img/03-pieces-ours.jpg)

*Figure 3. Ten of our assets, shown the same way as figure 2. Top two rows: approved. Bottom two
rows: camera experiments. The piece counts in the labels of figures 2 and 3 were taken in the
scene; the survey figures quoted in the text can differ from them by one or two.*

### 5.1 What they are [Seen]

- **Benchmark PC.** Built from one photograph of a real PC, and reached through four versions of
  the same subject at the same size with the same feature list. Its largest piece is a frame with
  cut corners and large openings. It has 163 pieces; pieces are sunk into each other in 84
  places, and in none of them is a smooth form sunk into a smooth form. Its edges are 45 %
  chamfer-angle and 45 % right-angle; only 8 % are shaded smooth. The body is very dark blue-grey
  with magenta and cyan lines. You look *into* it: glass, parts inside, lit edges, a painted side
  screen.
- **PC tiers.** One chassis family climbing from a beige office box, through dark towers with a
  single accent colour, to a gold-trimmed showpiece with lit insides. They were shown to you in a
  row with the approved PC standing at the end.
- **Desk setup and desk tiers.** Plain, solid furniture forms with one structural idea each
  (drawers, trusses, a raised shelf), painted screens, lit edges, and at the top tier a desk that
  stops being realistic (spikes and molten seams).
- **Cameras, third version.** Real camera types (a compact, a telephoto, a medium-format box with
  a matte box, a cinema camera with reels and rails) with enlarged lenses and grips. Their
  largest piece is a plain chamfered box with one shallow panel. The richness is a layer of some
  20 to 100 seated parts.
- **The mouse.** The one approved soft form: shells lofted through shared cross-sections, with
  hard lines marked along them.

### 5.2 Why I think they work [Inferred]

1. **Each started from a clear picture of a real thing.** The archetype is recognised instantly,
   and the stylisation is laid on top of it.
2. **The subjects are assemblies in real life.** A PC really is a frame with panels, fans and
   cards seated in it. Building it as seated parts is modelling it properly.
3. **The parts meet through designed joints.** Pockets, shadow gaps, collars, feet. Nothing simply
   overlaps.
4. **There is depth.** Glass with things behind it, insets, layers. This is the strongest single
   difference between the benchmark PC and everything I have made since.
5. **A dark quiet body carries a few saturated accents and painted screens.** The accents read as
   light.
6. **Detail gathers in one or two places** and the large planes stay calm.
7. **The primary forms were settled early** and then left alone while the secondary layer was
   refined.
8. **Your notes were specific to components and I applied them narrowly.** The benchmark's final
   pass was six named touches, none of them to a primary form.
9. **Most were judged beside something already approved.** The benchmark PC was compared across
   its own versions, the PC tiers stood in a row with the benchmark, and the desk tiers were built
   round the approved desk.

### 5.3 What this success does not cover [Seen]

- The approved bodies are simple: a frame, or a chamfered box. None is a designed shell of the
  kind in section 3.6.
- Apart from the mouse there is no organic or flowing form among them.
- None carries painted pattern, baked shading or glow.

So the approved recipe is proven for manufactured hardware and has not been stretched beyond it.
The camera experiments asked for three things outside it: organic forms (a skull, icing), bodies
with more character in their primary shape, and stronger exaggeration.

---

## 6. Our unsuccessful experiments, and why they failed

![The history of the experiments](img/05-experiments-history.jpg)

*Figure 5. Top row: camera 7 from the first to the seventh version. Middle: camera 10 in three
versions, then the three eighth-version cameras. Bottom: the two rejected PCs and the over-stripped
test PC, then camera 6 in three versions.*

### 6.1 The record [Seen]

| Work | What you asked or said | What I did | Result |
|---|---|---|---|
| PC tiers, first version | | Heavy soft bevels on every edge (33 to 46 % curved) | Our assets then, these among them: "slightly too bubbly, rounded and toy-like" (C29) |
| Test PC | "be careful not to overcorrect" (C30) | Sharp, thin, bare; 81 % of edges right-angle | "we've overcorrected somewhat and sacrificed too much visual quality" (C31) |
| Benchmark PC | A list of components; rounded tools "perfectly acceptable" where they fit (C31) | Each component given its own treatment | "This is perfect." (C33) |
| Cameras, first version | | Small, plain | "slightly too simplistic, conservative and visually uninteresting" (C38) |
| Cameras, second version | Larger lenses, chunkier grips, more colour (C38) | Bright colours, bigger parts | Colours "fine"; but "the first camera currently looks too toy-like, almost like a Fisher-Price product" (C39) |
| Cameras, third version | | Pulled back to real camera types | "I approve all 10 cameras." (C40) |
| Cameras, fourth version | Ten themes, with concept sheets: "a much more interesting, playful and memorable progression" (C46) | Themes applied as flat plates and bolted-on ornaments | "Overall, the camera collection is good, but I want a targeted improvement pass." Some surfaces "unnecessarily faceted", some parts "too thin". "Do not overcorrect." (C47) |
| Cameras, fifth version | Smooth selectively; thicken where appropriate; "Model an actual smooth, three-dimensional skull" (C47) | Soft bevels given to four whole tiers; hard chamfers elsewhere "a quarter wider"; tripod legs "about 1.4 times as thick"; a skull made of a ball with parts pushed in | "Our current assets frequently look like assemblies of individual shapes rather than properly modelled forms." (C48) |
| Form studies | Model forms properly (C48) | One surface per physical part | "I think you have interpreted my feedback too literally." Skull: "the anatomy, proportions and silhouette are poor." (C49) |
| Cameras, sixth version | Apply the methods to whole cameras (C49) | Skull and cake as modelled surfaces on unchanged camera parts | "You frequently oscillate between excessively rounded, bubbly geometry and excessively flat, angular geometry." (C50) |
| Cameras, seventh version | | Same two cameras, built from per-component briefs | "the primary shapes are too predictable and lack artistic personality" (C52) |
| Cameras, eighth version | Conventional cameras with "considerably more expressive, exaggerated and appealing proportions"; "Do not apply every stylistic technique to every camera." (C53) | A flared lens, a sloping soft body and one oversized feature on all three; no secondary detail | Awaiting your verdict. This investigation is your response. |

### 6.2 The camera versions in numbers [Seen]

| Version | Pieces (median) | Curved surface | Chamfer-angle edges | Right-angle edges | Edges shaded smooth | Triangles in middle-sized pieces |
|---|---|---|---|---|---|---|
| Third, approved (10) | 46.5 | 14 % | 36 % | 39 % | 1 % | 71 % |
| Fourth (10) | 52.5 | 13 % | 47 % | 36 % | 4 % | 69 % |
| Fifth (10) | 68.5 | 30 % | 40 % | 33 % | 10 % | 66 % |
| Sixth (2) | 74 | 46 % | 39 % | 21 % | 39 % | 35 % |
| Seventh (2) | 73.5 | 47 % | 37 % | 20 % | 41 % | 35 % |
| Eighth (3) | 10 | 73 % | 18 % | 7 % | 45 % | 23 % |

One camera followed through shows the swing most plainly. Camera 7 was 9 % curved when you
approved it, 19 % in the fourth version and 51 % from the fifth on. The first-tier camera went
from 8 % to 50 %, and its eighth-version replacement is 83 %.

### 6.3 Why they failed

**Cause 1: the subject moved outside what our tools build.** [Seen] The themed cameras needed a
skull, icing, horns and molten rock. The kit has no way to make such a form, so I built each from
its primitives: a flat extruded outline for the fourth-version skull, a ball with a spindle brow,
ball cheeks and box jaws for the fifth. The fifth-version skull camera has 36 places where one
smooth form is sunk into another. That is the "assemblies of individual shapes" you named.

**Cause 2: when I did model one surface, I did not know the form well enough.** [Seen] The sixth
and seventh skulls are single modelled shells, and they are still weak: a smooth dome with
openings cut into it, a brow and cheek too shallow to read as bone, and teeth as a row of pegs
(figures 3 and 11). You had said of the form-study skull they follow: "the anatomy, proportions
and silhouette are poor". [Inferred] I had studied the reference skulls as pictures of a style,
not as objects with a structure I had to reproduce from the front, the side and above.

**Cause 3: selective notes became switches.** [Seen] "Introduce slightly softer bevels where
components currently feel excessively rigid" became soft bevels for every box on four whole
tiers and wider chamfers on the rest. "Increase the thickness of components where appropriate"
became tripod legs 1.4 times as thick, feet 1.3 times, and "every thin tube" at least a third
thicker. The choice was made per tier and per kind of part, not per component by looking at it.
You had written "Do not overcorrect" in the same note.

**Cause 4: I changed the ornaments and left the bodies alone.** [Seen] Through versions 5, 6 and 7
the hard-surface camera parts were carried over unchanged; my seventh review says so. Your verdict
on the seventh was about exactly those: "the primary shapes are too predictable".

**Cause 5: in the eighth version I applied every device to every camera, at full strength.**
[Seen] My own review of it says: "Three ideas run through all three: 1. The lens is a cone, and
it is too big. [...] 2. Nothing is level and nothing is square. [...] 3. One feature per camera
is pushed much too far." That is the opposite of the instruction the review quotes straight
afterwards. Measured against the
brief:

| The brief asked for | What the eighth cameras have [Seen] |
|---|---|
| "Experiment with tapered, flared and cone-shaped lens barrels" | A flare on all three, at about the same strength |
| "a combination of angular and rounded geometry according to the needs of each individual component" | 73 % curved surface; 7 % right-angle edges |
| "Make the primary forms themselves visually appealing without relying on additional decorations" | Decoration removed; the primary forms carry no features of their own (figure 3, bottom) |
| "five beautifully shaped components" rather than fifty boring ones | 8 to 13 pieces, and the shaping is weak: my own review calls one body "close to a featureless bean" |
| "a recognisable identity" | At a glance they read as megaphones or toys |

**Cause 6: each restart threw away what worked.** [Seen] The eighth version dropped seating,
chamfers, depth, the dark body and the secondary layer all together. Those are five of the nine
things in section 5.2.

**Cause 7: I judged each version against the note, and did not act on what a comparison showed.**
[Seen; the count of eight is the helper audit's, the rest I recounted] Eight of my twenty reviews
are organised as a list of your points with my response to each. Only one contains the scoring
section the checklist asks for. All twenty list between 5 and 11 remaining weaknesses and present
the work anyway, although the checklist says to stop only "when the remaining weaknesses are
matters of taste or need the user's decision".

The fifth and sixth cameras were compared only with the version before them; the sixth review
records "Not compared side by side with the approved third-version cameras". The seventh and
eighth were put beside approved cameras, and that changed nothing. In the seventh review I wrote
that the skull's bone surface "is still the quietest area of any asset on the sheet". In the
eighth I wrote that the cinema camera has "the stronger outline and far less to look at" than the
approved one, that one body was "close to a featureless bean" and that the three lenses were "the
same idea three times". I presented both.

**Cause 8: there was no picture of the degree you meant.** [Inferred] Words such as "considerably
more expressive", "exaggerated" and "droops" have no natural limit. With the fourth version I had
concept sheets and you called the result good overall. With the eighth I had words only and went
to the far end of every one of them.

![Your concept sheets above six of the cameras I built](img/12-concepts-and-what-was-built.jpg)

*Figure 12. Your four concept sheets (top) and six cameras I built (bottom): the approved third
version, the fourth-version skull, the seventh-version skull and cake, and two of the eighth.*

### 6.4 What the concept sheets show [Seen in the pictures]

Set aside the themes, which your eighth brief dropped, and look only at the shapes.

- Every camera is recognisable as a camera at icon size.
- No body is a plain box. Each is two or three chunky masses locked together: a grip block, a top
  plate, a stepped or slanted front, an armoured shell.
- Faces are flat. Edges are soft and rolled, not sharp and not ballooned.
- Lenses are straight, short, and between about half and the full height of the body, with thick
  stepped rings.
- Thickness varies: thick rims, thick grips, thinner plates.
- Character comes from one dominant colour over a dark neutral, glow, and painted highlights.

[Inferred] Read this way, the sheets already answer much of what the later briefs asked for in
words: bodies that are not predictable boxes, varied thickness, exaggerated lenses, a mix of flat
and soft. They do it by composing firm masses, which is what the sci-fi pack does too. They do not
bend, droop or flare anything. Whether you want more distortion than the sheets show is something
only you can say (section 12).

---

## 7. Cohesive mesh construction

You wrote: "Do not confuse joining separate objects with actually constructing a coherent mesh."
The evidence supports that distinction and makes it sharper.

### 7.1 What coherence is not [Seen]

- **Not a low piece count.** The benchmark PC has 163 pieces and reads as one designed object. The
  eighth cameras have 8 to 13 and read as lumps.
- **Not a single mesh.** The weapons pack's game versions are single objects made of crumpled,
  unstructured triangles (figure 8). The seventh-version skull is one shell and is still weak.
- **Not smoothness.** The fifth-version skull is smooth and is the clearest case of parts pushed
  together.
- **Not welding.** Joining two primitives with a blended seam still gives two primitives with a
  seam.

### 7.2 What it is [Inferred from the references in section 3]

1. **The main form is designed as a whole.** Its profile, where it tapers, where it steps and
   where it leans are decided for this object. The terminal's shell could not be mistaken for any
   other object's.
2. **Features belong to the surface they sit on.** A recess, a lip, a slope or an opening is
   modelled into the surface: the oven's window, the vending machine's openings, the generator's
   rolled lip.
3. **Things that are separate in reality stay separate, and meet through a joint.** A knob sits in
   a collar. A panel sits in a pocket with a gap round it. A lens sits in a ring.
4. **Where material flows, the surface flows.** Brow into cranium, icing over an edge, a boss into
   a plate. Where two different parts meet, there is a line.
5. **Edge treatment is consistent within a part and chosen for that part.**

Our approved work does 3 and 5 well and 1 and 2 hardly at all. The experiments attempted 4 and
lost 3 and 5.

### 7.3 How the packs' artists get there [Seen in their meshes]

They model on the surface itself: extrude a face, inset it, cut a loop, bevel chosen edges, move
points, mirror the result. The meshes are mostly four-sided faces with hand-marked hard edges, and
that is the trace this way of working leaves. For organic forms the weapons pack shows the other
route: a dense form first, then a reduced mesh with the detail baked into maps.

### 7.4 What our tools do instead [Seen in the code]

Every solid the kit makes is an outline pushed along a line, or turned round an axis, or a round
section run along a path. No kit function changes a surface once it exists: there is no way to
inset or extrude a face of a body, cut a loop into it, or move its points. Each part is a closed
solid with one colour, and parts are "pushed into each other"; that phrase is in the kit's own
description. So a feature can only be a new part. That is exactly right for a fan seated in a
frame. It is the direct cause of "assembled" bodies.

---

## 8. Current capabilities and limits

### 8.1 Technique by technique [Seen in the code, unless marked]

The list is the one in your request. "Kit" is the approved modelling library. "Forms module" is
the experimental one written after C48; nothing approved uses it.

| Technique | Where we stand |
|---|---|
| Building points and faces by hand | Rare: 7 places in the benchmark PC script, 8 in the fifth cameras, none elsewhere. |
| Extruding, bridging, editing a surface | Not in the kit. The forms module can inset, bridge and recess; used only in the studies and camera versions 6 to 8. |
| Profile and curve modelling | Strong. Outlines, turned shapes, lofts, pipes. All approved work is made this way. |
| Booleans with cleanup | Strong for holes and pockets: an exact cut, then flat faces merged. A rule limits it to holes. Joining two forms into one is used once (a fan rotor). |
| Subdivision surfaces | In the forms module, with creased edges. Used in versions 6 to 8. Never in approved work. |
| Mesh deformation | In the forms module, by formula (bulge, ridge, warp). |
| Organic modelling and sculpting | Weak. Forms are shaped by formulas, not sculpted. Probe 2 (section 9.4) tries another route. |
| Dense procedural construction | Never used before this investigation. Probe 2. |
| Remeshing and retopology | Never used before. Probe 2 uses a volume remesh. A clean hand-laid low mesh has not been tried. [Untested] |
| Intelligent reduction | Only the export step's automatic collapse, which fires above 10,000 triangles per mesh. Probe 1 uses the same operator on purpose. |
| UV unwrapping | None. Every face is mapped to a point or a strip of the gradient atlas; screens are flat projections. |
| Texture baking; normal maps | None before. Probe 1. |
| Painted textures | Present and working: atlases and screens are painted in code. No painted pattern on a body yet. |
| Mirror symmetry | Written out as loops; there is no mirror tool. |

Three facts about how the kit shapes results [Seen]:

- The cheapest call makes an axis-aligned box, and nearly all the working planes the scripts set
  up face along an axis. The PC scripts add one diagonal plane, for the corner screen.
- A modelled form costs several times the code of an assembled one: the seventh-version skull is
  77 lines; the studies' modelled casing is about 54 lines against about 15 assembled.
- A change of colour is cheapest as a new closed piece, which pushes every asset towards more
  pieces.

### 8.2 What the pipeline exports [Seen]

- Of 230 exports: 216 have one material, 12 have two, one has three, and one (the bare test PC)
  has ten flat colours. The other 229 each carry exactly one 1,024 px colour image and no other
  map. None has a normal map. None has a glowing surface: what looks lit is bright flat colour.
- An approved asset is 9 to 33 separate mesh objects. The packs ship one mesh per asset (median).
  [Inferred] Each mesh object becomes a separate part to draw in Roblox. Whether that matters for
  JamNova depends on how many are on screen and on whether parts must stay separate (section 12).

### 8.3 My own limits as the artist [Seen in the records and the probes; the wording is my judgement]

1. **I model without seeing.** I write code and then look at a capture. The quality of a result
   has followed how often I looked and what I compared it with, more than any tool. In probe 2
   every improvement came from looking at a pass and fixing one named fault; a set of flat planes
   I placed without looking made the skull worse.
2. **I answer the latest note more strongly, and more widely, than it was meant.** The helper's
   timeline of the record flags nine such over-corrections, one of them by its own inference.
3. **I judge better by comparison than alone, and a comparison is still not enough.** Alone I
   accept a result that satisfies the words of the brief. The benchmark PC was reached by
   comparing versions of one subject. But the seventh and eighth cameras stood beside approved
   ones in my own captures, and I presented them all the same.
4. **I notice a fault and present anyway.** Every review lists faults I had already seen. The
   lessons file says the same of the benchmark PC's last pass: "I reported them instead of fixing
   them, though each cost minutes."
5. **I do not carry a reliable inner picture of organic forms.** I need a specific reference seen
   from the front, the side and above, and I need to check against it as I go.
6. **I have tended to reason from a rule or a number to a shape**, where an artist goes from a
   picture to a shape.
7. **I have never seen one of our assets in the game.**

None of these is fixed by a new tool. Items 1 to 4 are fixed by how the work is staged and
checked (section 11).

---

## 9. More advanced workflows

### 9.1 Five routes, and what each is for

| Route | What it is | Suited to | Evidence that it works here | Cost or risk |
|---|---|---|---|---|
| **A. Seated assembly** (what we have) | Cut the body once, seat parts in pockets, chamfer chosen edges. | Things that really are assemblies: PCs, desks, camera hardware, rigs. | [Seen] All the approved work. | Bodies come out plain. |
| **B. Designed shell** | Model the body as one surface: the profile first, then recesses, lips, slopes and openings worked into it; mark each edge hard or soft. | Housings, casings, appliances, chests: any body that should have character. | [Seen] The packs. Our form-study casing (its body one lofted shell of 1,400 triangles) shows it can be scripted. I have not yet done it well. | Needs surface-editing steps the kit lacks, and much more looking. |
| **C. Dense first, then reduce and bake** | Build the form as dense as it needs, reduce it, bake its fine shape and shading into maps. | Organic and sculptural pieces: skull, bone, icing, rock, creatures, ornament. | [Seen] Probes 1 and 2. | Needs an unwrapped texture of its own. [Untested] in Roblox. |
| **D. Painted texture on simple geometry** | Unwrap the body; paint pattern, gradient, rim light, wear and a glow mask. | Pattern, cracks, lava, sheen, wear; the Pet Simulator look. | [Seen] Our painted atlases and screens already work this way in small. The chest shows the result. | One texture per hero asset. Its cost in the game is [Untested]. |
| **E. Subdivision with held edges** | A coarse cage, smoothed, with chosen edges kept firm. | Soft manufactured shells: a mouse, a cushion, a moulded housing. | [Seen] Used in versions 6 to 8. The approved mouse reaches a similar result with lofts. | Easy to over-soften. |

You asked that simple manufactured objects not be complicated. Route A stays the right one for
them. The other four are for the components A cannot make. One asset can use several: a camera
body by B, its lens rings by A, a skull ornament by C, lava cracks by D.

### 9.2 What Roblox requires of these routes [From Roblox's documentation unless marked]

- **Normal maps** must be tangent-space in the OpenGL convention, and the mesh must be exported
  with tangents. Blender's defaults match.
- **There is no slot for baked shadow.** It has to be multiplied into the colour map. [Community
  sources]
- **Glow** is a mask on the surface, live since 12 February 2026. It takes its colour from the
  colour map and does not light nearby objects.
- **One UV layout and one material per mesh.**
- **Textures are shown smaller on weaker devices.** Detail that lives in tiny UV islands may blur.
  There are user reports of this on phones. [Community sources]
- **A script can tint a textured surface and change its glow strength, but cannot swap its
  maps.** [Inferred] One hero mesh could therefore be re-coloured per rarity without new art.
  [Untested]
- **Draw count matters more than triangle count**, and identical meshes with identical surfaces
  are drawn together.

### 9.3 Probe 1: reduce, unwrap, bake

I took the weapons pack's shield, the densest model I had, and ran the whole chain without a
screen in Blender 5.3.

![The shield: source, the pack's game version, the probe's result, its bare form and wireframe](img/10-probe-bake-chain.jpg)

*Figure 10. Left to right: the 780,272-triangle source; the pack's own 19,999-triangle game
version; my 4,000-triangle result with baked maps; the same without maps; its wireframe.*

[Seen]

| Step | Result | Time |
|---|---|---|
| Reduce | 780,258 triangles (the source after merging coincident points) to 4,000 | 2.6 s |
| Automatic unwrap | 935 UV islands | 0.1 s |
| Bake at 2,048 px | normal map 1.2 s, colour 1.1 s, shading 9.2 s | 11.5 s |
| Whole run | one 9.6 MB file | 15.5 s |
| Our existing export step, run into a scratch folder | Kept both maps, reduced them from 2,048 to 1,024 px, left the 4,000 triangles alone, raised no warning | |

- At the size of figure 10 the 4,000-triangle result reads close to the pack's 19,999-triangle
  version.
- Without its maps the reduced form is crumpled (fourth panel). The maps carry almost everything.
- The automatic unwrap gives the same confetti as the pack's.

[Inferred] The chain is cheap and it fits our pipeline as it stands. It is the right tool for a
sculptural piece. It is the wrong tool for clean manufactured surfaces: automatic reduction
destroys the tidy edges that make a PC frame look machined.

### 9.4 Probe 2: an organic form built dense first

Your request used a skull as its example, so I used one too. I built it from volumes: a shaped
cranium, side walls, a face block, brow ridges, cheekbones, arches, a jaw, a nose bridge and eight
teeth added; eye sockets, a nose opening, temples and under-cheek hollows carved out. The volumes
are merged into one dense surface and smoothed, then reduced to 1,800 triangles with a baked
normal map and baked shading.

![Earlier skulls and the probe](img/11-probe-organic.jpg)

*Figure 11. Top: the fifth-version, seventh-version and form-study skulls, then the probe's first
and third passes. Bottom: the third pass from the front and the side, reduced to 1,800 triangles
with its maps, as a wireframe, and with flat planes I added without looking.*

[Seen]

- One pass takes about 3.3 seconds: 0.7 s to build 109,000 to 122,000 triangles, 0.2 s to reduce,
  2.2 s to bake.
- **Pass 1** had a recognisable face under a balloon of a cranium made of visible lobes.
- **Pass 2** joined face and cranium with side walls. The forehead was still a separate lobe.
- **Pass 3** has one cranium rising from the brow. From the front and at three-quarters it reads
  as a skull, with sockets, brow, nose opening, cheekbones, arch and teeth. It is more anatomical
  than any skull I made before.
- It is still crude: tube-like brow and socket rims, a knob where the cheek arch ends, a plain
  dome, comb-like teeth, and no stylisation at all.
- Flat planes that I scripted without looking left round dents on the dome and a blocky jaw. Only
  the brow improved.

[Inferred]

- The route works and is fast enough to try many passes.
- Each pass improved because I looked and changed one named thing. The tool did not improve it.
- A stylised skull like your references needs designed planes, and those have to be placed by
  looking, not by formula.
- This is a test piece. It is not at the standard of your references and I am not presenting it
  as one.

### 9.5 What the probes do not show [Untested]

- Nothing was imported into Roblox. How a baked normal map, baked shading and a glow mask look
  under Roblox's lighting, on a phone, or at low graphics settings is unknown.
- I did not try a clean hand-laid low mesh over a dense form (true retopology).
- I did not try route B on a real body, or route D on a real pattern.
- I did not try a glow mask.

---

## 10. The existing framework

Two helper audits read the written framework and the modelling code in full. Their reports are
[data/audit-written-framework.md](data/audit-written-framework.md) and
[data/audit-modelling-code.md](data/audit-modelling-code.md). I spot-checked their quotations and
figures (section 13). Your request asked six questions; here are the answers.

### 10.1 Do our utilities encourage primitive-based modelling?

**Yes.** [Seen] See 7.4 and 8.1. Every kit solid is an outline pushed, turned or run along a path.
Nothing edits a finished surface. The kit's own description is "Whole closed solids pushed into
each other". Its loft function carries a warning against bulging main masses. When the themed
cameras needed organic forms, I added one-line helpers built from the same primitives: a bone was
a spindle plus four balls.

### 10.2 Has previous feedback become overly restrictive?

**Yes.** [Seen] Notes about one asset were written down as rules for all. Some examples, with the
file's own admission where there is one:

| Rule as written | Where it came from |
|---|---|
| "big forms of built things stay planar" | The reference study and the test PC |
| "Crisp by default, soft by decision"; soft shading "is for cushions only" | Notes on the fourth PC's feet and on the desk set. "How I turned C19 into rules is mine." |
| "A raw corner is where to start"; "no taper, bulge, flare or rounded plan corner without a reason" | Four PCs and the environment references |
| "one to three features carry the asset… keep everything else as plain as it can be" | The environment references |
| "Exaggerate only the one or two features" | The reference study |
| "Models are neutral grey by default. Texturing is opt-in" | A technical requirement of one PC pass: "kept as the default for every asset" |
| "Use simple modelling techniques" | One PC pass (C11), kept as standing |

The text often says these are starting points. The wording is still an order, and I followed it
as one; the lessons file says so itself: "My rules (55, 58) were written as prohibitions, so I
obeyed them as prohibitions."

Two rules in that list answer the eighth brief directly and in the opposite sense: no taper,
bulge or flare without a reason; exaggerate only one or two features. So for the eighth cameras I
set the rules aside wholesale. There was nothing between obeying them and abandoning them.

Your warnings against this are on record in eleven notes, from "This does not mean making
everything hard-surface or harsh" (C19) to "Do not apply every stylistic technique to every
camera" (C53).

### 10.3 Do our instructions contradict each other?

**Yes.** [Seen] The audit found twelve. The ones that matter most:

| One instruction | Another |
|---|---|
| Big forms planar; change an outline "with a cut, a step, a lean… not with rounding" | "Avoid excessive reliance on rectangular bodies, parallel surfaces and predictable right angles" (C53) |
| "what holds or encloses is planar" | "A mouse should have a smooth, organic outer shell" (C50) |
| "Real proportions… Not chunky" (the dark hard-surface recipe) | "Make the desks chunkier" (C44); "chunkier, more substantial proportions" (C47) |
| "never mix them inside one asset" (approaches) | "Even within a single asset, there should often be a combination of sharp, rounded, flat and smooth surfaces" (C50) |
| "let large faces stay empty" | "Plain is not empty" (same list of rules) |
| Models grey by default | Every asset since C16 is textured; "Typically in-game they will be textured" (C18) |
| "Do not render… or build presentation sheets" | Three rows of the scoring table need a gameplay tile, a distance tile and a filled silhouette, which exist only in a rendered sheet |
| "Converge, do not swing… change only what is named" | "creatively too conservative" (C46); "Be more ambitious and creative" (C44) |

### 10.4 Do technical constraints discourage more sophisticated techniques?

**By habit and wording, not by any hard limit.** [Seen]

- "Use simple modelling techniques" and "Simple techniques, fast turnaround" are standing rules.
- "Boolean only for holes… everything else is built directly."
- "no colours, textures, UVs, emission, transparency, baked lighting or lights. Detail is
  geometry"; "UVs are projections, not unwraps."
- "make no cut that leaves a face flat"; "spend on shape, not subdivision."
- Normal maps, dense-to-low baking and remeshing are never mentioned as methods, and never
  forbidden.
- The export step automatically reduces any single mesh above 10,000 triangles. That is a setting
  of ours; Roblox's own limit is 20,000. A dense hero mesh would be reduced by it unless the
  setting is raised.
- Each face's UVs are a point or a line, so no detail map can be laid on our meshes without a
  second way of mapping them.

Nothing here blocks the routes in 9.1. Nothing supports them either.

### 10.5 Does our evaluation reward compliance over artistic quality?

**Yes.** [Seen]

- Of the 13 rows in the scoring table, most check compliance with the framework's own rules
  (proportion, edges, depth, value, detail, secondary places). Three check readability. Three
  compare with a reference.
- The words "appeal", "memorable" and "exciting" occur nowhere in the checklist, the lessons, the
  skill or the benchmark notes. "Desirable" occurs once, in a quotation of yours about triangle
  counts. As qualities to judge an asset by, they appear only in your own notes.
- One row does set the asset beside approved work: "Beside the references for its approach and
  the approved benchmarks in that approach it looks like the same hand made it: few large pieces,
  material told by construction". That asks whether it was made the same way. It does not ask
  whether it is as good to look at. No step requires a capture of the new work beside approved
  work, and the review template has no section for one. I made one for the fourth, seventh and
  eighth cameras and none for the fifth or sixth.
- The scoring table is seldom filled in at all: one review of twenty has it.
- The checklist asks for "at least three" weaknesses, requires fixing only what fits the budget,
  and says to stop "when the remaining weaknesses are matters of taste or need the user's
  decision". I did not hold to that last part: the weaknesses are listed and the work is
  presented (6.3, cause 7). Here the fault is mine and not the checklist's.
- Cost comes first among the weaknesses. The fifth cameras' list of weaknesses begins "Triangles
  are up by 42 per cent".
- The other comparisons the framework asks for are tests of restraint. The table's first row
  passes an asset that is "no softer, and no busier" than the nearest Roblox reference, apart from
  its one to three chosen features. A rule in the lessons adds: "If the reference is calmer, the
  asset is over-worked." For a hero asset these point the wrong way.

### 10.6 Has the framework become over-engineered?

**Yes.** [Seen]

- About 43,000 words must be read before any art task, "however small".
- The same principle is restated in eight files. The no-render rule is in five. There are two
  different sets of triangle tiers and four lists of side counts.
- Three layers of method sit on top of each other (kit, forms module, method module with briefs,
  eight kinds of component and thresholds), and neither of the last two is adopted. You warned about
  this: "be careful not to overengineer the solution" (C51).
- Each asset carries a versioned script, an atlas, exports, a review of 600 to 3,400 words, an
  index entry, a row in the style record, a change-log line and a line in the project
  instructions.
- The working rules stop at the brief for the first cameras (C37). Sixteen later notes of yours
  (C38 to C53), including the approvals of the cameras and desks, are recorded word for word and
  not digested. That followed your instruction to hold the framework while experiments ran. Its
  side effect is that the working rules still describe one PC and three environments.

### 10.7 Preserve, refine, missing

**Preserve** [Seen to work]

- The seating grammar: cut the host once, seat the part in the pocket, leave a shadow gap.
- The approved mouse's method: shells lofted through shared cross-sections.
- Chamfers chosen edge by edge on machined parts.
- The gradient atlas for simple parts, and painted screens.
- The tier ladders of the PCs and desks.
- Building against one clear picture, and the benchmark PC's four-version comparison.
- Reading triangle counts from Blender, and the technical checks before export.
- Recording your words exactly.

**Refine** [Inferred]

- Rules worded as universal: reword as observations with the asset they came from, or drop them.
- The scoring table: judge the look first and separately from compliance.
- The reading load.
- The review format: from a list of what I changed against each note to how the work looks beside
  its target.
- The grey-by-default and no-render wording, which no longer match what we do.
- The 10,000-triangle automatic reduction in the export step, if dense hero meshes are ever used.

**Missing** [Seen to be absent]

- Any criterion for appeal, and any hero level separate from background props.
- A required capture of the new work beside its target and beside approved work, judged for how
  it looks. The checklist's one comparison with approved work tests how the asset was made.
- Hero references. The style rules come from environments.
- A way to edit a surface: inset, extrude, loop cut, per-edge hard or soft.
- A dense-first route for organic pieces.
- A texture route: unwrapped UVs, painted pattern, baked shading, normal map, glow.
- Any look at our assets in Roblox itself.
- Lessons from the approved desks and cameras.

---

## 11. Recommendations for discussion

None of these is adopted. They are ordered by how much I think each would help, and each names
the evidence behind it. I have tried to keep them to habits of looking and judging. None adds a
number, a default or a classification.

### On artistic judgement

1. **Begin from this asset's own picture.** Before modelling, put up the picture this asset
   should resemble (your concept, a reference, an approved sibling) and write a few lines on what
   is in it: the masses, the signature feature, which parts are sharp, soft or organic, the colour
   roles, what says "valuable". If the brief is in words of degree with no picture ("considerably
   more expressive", "exaggerated"), ask for one, or offer two or three rough silhouettes to choose
   from before building anything. *Evidence: 6.3 cause 8; the fourth cameras, which had concept
   sheets, were "good" overall; the benchmark PC was built from one photograph.*

2. **Work in stages and look between them.** Grey masses first. Then the primary forms with their
   own features. Then the secondary layer. Then colour, texture and glow. For a new kind of asset,
   show you the grey stage before going on. It costs minutes to redirect there and hours later.
   *Evidence: 8.3 item 1; probe 2; cause 4, where three versions refined ornament on bodies that
   were the real problem.*

3. **Choose the construction per component.** Routes A to E in 9.1, picked by what the component
   is. *Evidence: your C50 note; 3.5; 7.2.*

4. **Exaggerate what identifies the object, and keep it recognisable.** Push size and thickness
   on the lens, the reels, the straps. Check at thumbnail size that it still reads as the object.
   *Evidence: 3.2.*

5. **When restarting, restart the thing criticised and keep the rest.** Seating, depth, colour
   roles and the secondary layer were never what you criticised. *Evidence: cause 6.*

### On handling your notes

6. **Give every note a scope before acting on it.** Which component does it name, how strongly,
   and what does it not ask for? Apply it there. Where the scope is unclear, ask, or show the
   change at two strengths. Do not turn a note into a rule until it has held across several
   different assets, and then write it as an observation with its origin. *Evidence: 10.2; the
   chair note, applied once at the strength given and accepted without another round.*

### On reference selection

7. **Match the reference to the level and the job.** For a hero asset: one target picture, the
   nearest approved asset for taste, and one pack asset built the way this one should be built.
   Environment references for background props only. *Evidence: 4.3; 10.5.*

### On self-evaluation

8. **Judge the look first, beside the target, and keep the technical report separate.** One
   capture with the target, the nearest approved asset and the new work at the same angle, at
   gameplay size and close. Then a few plain questions. Is it recognised at thumbnail size? What
   is its signature feature? Where does the eye rest and where is it rewarded? Does it belong
   beside the approved PC? What makes it better than the tier below? Name the weakest component
   and fix it before presenting. Never present something with a fault I have already written
   down as serious. Technical checks are reported after, and never offered as a reason the look
   is acceptable. *Evidence: 10.5; cause 7, where two side-by-sides were made and not acted on.*

### On the framework

9. **Put it on a diet.** One short page of working principles and a gallery of approved assets
   with a line each on why they work. The history and the verbatim record move to an archive that
   is consulted, not re-read every time. Remove the contradictions in 10.3. Digest the approved
   desks and cameras. *Evidence: 10.6.*

10. **Add routes beside the kit; do not rewrite it.** The kit stays as it is for the approved
    families, which also keeps them rebuildable. Surface editing, the dense-first route and a
    texture route would be separate, small and optional. *Evidence: 10.7; your instruction not to
    discard what works.*

11. **Close the two gaps in the evidence.** Look at our assets inside Roblox. Study real items
    from the games you are aiming at. *Evidence: 13.*

### A possible next step, only if you want it

One asset taken through recommendations 1, 2, 3 and 8, with you looking at the grey stage. A
single camera against a picture you choose would test the most with the least. I have not started
it and will not without your word.

---

## 12. Questions only you can answer

1. **Cameras: what is the target now?** Your concept sheets show chunky, conventional cameras with
   straight lenses. Your eighth brief asked in words for something more exaggerated. Is there a
   picture, from any game, that shows the degree of exaggeration you want? And are the themes
   gone for good, or only for that experiment?
2. **Textures on hero assets.** May a hero asset have its own unwrapped, painted texture with
   glow, and a normal map where it helps? Or should everything stay on the shared gradient atlas?
3. **Separate parts.** Must an asset stay as separate parts in the game (for glow, glass, moving
   or re-coloured parts), or may a hero be merged into one or a few meshes?
4. **Roblox Studio.** May I import test copies into an empty place to look at them under Roblox's
   lighting, with nothing saved or published unless you say so?
5. **The target games.** Besides Pet Simulator, which Roblox games show the look you want? May I
   study real items from them where they are openly available?
6. **Dark bodies.** The approved PCs and desks are dark with bright accents. The chest and the
   Pet Simulator screenshots are bright and saturated throughout. Is the dark look for gaming
   hardware only?
7. **Order of work.** Of the gaps in 10.7, which matter most to you?

---

## 13. Limits of this investigation

- **Nothing was seen in Roblox.** Every statement about in-game appearance or cost is from
  documentation or is untested.
- **I inspected no real Pet Simulator mesh.** That part rests on your image, two official
  screenshots, the studio's public data and community descriptions.
- **The pictures are viewport captures**, lit by Blender's default studio light.
- **The nature pack came without its textures**, so its colour figures in the data are
  meaningless and I have not used them.
- **One row of the Quaternius survey (the chest) includes a stray mesh** that ships in the file.
- **Two packs came without licence or author files** (sci-fi, nature). I have treated all five as
  study material only.
- **My survey's "neutral colour" figure is unreliable for very dark colours**, so I have not used
  it for our dark assets. I describe their colour from the swatches and from looking.
- **"Curved surface" in my survey means surface shaded smoothly across a bend.** A flat-faced box
  with smooth-shaded chamfers scores as partly curved. I have read the figures with that in mind
  (3.7).
- **The lens measurements** (3.2) come from slicing the named lens parts of five exports. Two of
  the three eighth-version lenses measured cleanly; the third droops and did not.
- **The helper audits** were spot-checked, not re-done: 26 of 26 sampled quotations were found at
  or beside the cited lines, and the kit constants, export thresholds and absent operations were
  confirmed by search. I recounted the reading load, the weaknesses per review, the scoring
  sections and the seating calls myself. The other counts are theirs. My checks found three
  statements in the audits that were too broad, and this report corrects them: the checklist does
  contain one comparison with approved benchmarks (10.5); "desirable" does occur once in the
  skill's notes (10.5); and the working planes are described more exactly in 8.1.
- **The web research** marks each claim as verified from a primary source, community, or
  unverified. I have repeated only the first kind without a caveat.
- **"Why it works" is always my inference.** You approved the assets; you did not confirm my
  reasons.
- **The eighth cameras have no verdict from you.** My reading of them as a failure is mine.

---

## Appendix A. How the measurements are defined

| Term | Meaning |
|---|---|
| Piece | A connected part of the surface, after welding points that coincide. |
| Mesh object | A separate object in the exported file. Each becomes its own part in Roblox. |
| Largest piece | The piece with the most surface. |
| Large, middle, small pieces | Longer than 50 % of the asset's longest dimension; 15 to 50 %; shorter than 15 %. |
| Curved surface | Share of surface shaded smoothly across a bend of 2 to 60 degrees. |
| Sloped flat surface | Share of flat surface not facing along an axis. |
| Chamfer-angle edges | Share of angled edge length where the faces meet at 25 to 50 degrees. |
| Right-angle edges | The same for 75 degrees and more. |
| Edges shaded smooth | Share of angled edge length (25 degrees and more) with smooth shading across it. |
| Brightness | Average of the surface colour's value, 0 to 1, weighted by area. |
| Pushed pair, smooth-into-smooth | From the project's stored audit: two pieces sunk into each other deeper than 0.004 of the asset; both smooth forms. |

## Appendix B. Medians by group [Seen]

| Group (number of assets) | Triangles | Pieces | Curved | Sloped flat | Chamfer-angle edges | Right-angle edges | Edges shaded smooth | Brightness |
|---|---|---|---|---|---|---|---|---|
| KayKit appliances and furniture (50) | 302 | 8 | 0.24 | 0.06 | 0.51 | 0.27 | 0.34 | 0.67 |
| Quaternius fantasy props (94) | 763 | 9 | 0.42 | 0.01 | 0.24 | 0.30 | 0.35 | 0.54 |
| Sci-fi, all (1,084) | 316 | 6 | 0.02 | 0.05 | 0.27 | 0.17 | 0.00 | 0.56 |
| Sci-fi terminals (17) | 649 | 12 | 0.31 | 0.17 | 0.50 | 0.25 | 0.29 | 0.59 |
| Sci-fi security cameras (13) | 372 | 8 | 0.50 | 0.10 | 0.40 | 0.38 | 0.30 | 0.64 |
| Sci-fi turrets (14) | 2,713 | 40.5 | 0.55 | 0.08 | 0.47 | 0.19 | 0.49 | 0.43 |
| Sci-fi generators (14) | 2,188 | 34.5 | 0.49 | 0.17 | 0.34 | 0.18 | 0.22 | 0.55 |
| Benchmark PC (1) | 15,744 | 163 | 0.07 | 0.08 | 0.45 | 0.45 | 0.08 | 0.30 |
| PC tiers, second version (9) | 4,136 | 40 | 0.04 | 0.03 | 0.45 | 0.48 | 0.02 | 0.33 |
| Desk setup, fourth version (5) | 1,944 | 19 | 0.04 | 0.03 | 0.57 | 0.34 | 0.10 | 0.32 |
| Desk tiers, revised desks (7) | 3,224 | 74 | 0.04 | 0.06 | 0.55 | 0.37 | 0.05 | 0.37 |
| Cameras, third version (10) | 5,343 | 46.5 | 0.14 | 0.07 | 0.36 | 0.39 | 0.01 | 0.40 |
| Cameras, fourth version (10) | 4,104 | 52.5 | 0.13 | 0.09 | 0.47 | 0.36 | 0.04 | 0.54 |
| Cameras, fifth version (10) | 5,098 | 68.5 | 0.30 | 0.06 | 0.40 | 0.33 | 0.10 | 0.55 |
| Cameras, sixth version (2) | 9,400 | 74 | 0.46 | 0.06 | 0.39 | 0.21 | 0.39 | 0.62 |
| Cameras, seventh version (2) | 10,013 | 73.5 | 0.47 | 0.06 | 0.37 | 0.20 | 0.41 | 0.62 |
| Cameras, eighth version (3) | 2,538 | 10 | 0.73 | 0.04 | 0.18 | 0.07 | 0.45 | 0.53 |
| Test PC, over-stripped (1) | 5,026 | 141 | 0.04 | 0.07 | 0.12 | 0.81 | 0.07 | 0.26 |

The full table, with quartiles and every column, is `data/summary-medians.csv`. It is rebuilt by
`python3 -I tools/summarise.py data --csv data/summary-medians.csv`.

## Appendix C. Files

| File | What it holds |
|---|---|
| `request-2026-12-07.md` | Your request, word for word. |
| `investigation.md` | This report. |
| `img/01` to `img/13` | The figures. |
| `data/*.json` | The survey of every pack and of 230 of our exports. |
| `data/summary-medians.csv` | Medians and quartiles by group. |
| `data/audit-written-framework.md` | The helper's audit of the written framework. |
| `data/audit-modelling-code.md` | The helper's audit of the modelling code. |
| `data/web-research.md` | Roblox limits, simulator style, baking workflow, pack authors, with sources. |
| `data/probes/*.json` | Timings and counts from the two probes. |
| `tools/survey.py`, `tools/summarise.py` | The survey tools. |
| `tools/probes/*.py` | The probe scripts. Research tools only; not part of the pipeline. |

The probes' models and maps are in a scratch area and are not kept: they are test pieces, and the
shield is a modified copy of a pack model that must not be redistributed.

The request is also entered in the project's record of your words (`art/ART_STYLE.md`, row C54,
with a change-log line) and in the reference index (`art/references/INDEX.md`), as findings
awaiting review. Those two entries are the only changes outside this folder.
