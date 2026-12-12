# Painting from a camera view (C104, C105, C106): research in progress

**Status: research.** Nothing in the toolkit changes. The prototype lives in
`pipeline/blender/research/` (`c104_project.py`, `c104_project_render.py`, `c104_transfer.py`,
and one file per composition, `c104_project_<name>.py`). Approved and judged assets are never
edited: every run builds a copy in memory, and `c104_project_render.py` points props_v1's texture
folder at a scratch folder before finishing.

## What it is

The painter knows where every texel lies and which way it faces. A view (eye, target, lens)
projects every texel to a pixel of that view's picture; a z-buffer made from the texels says
which texels the view sees. So:

- a picture of the painted asset can be made from any view, in exact correspondence with the
  texels (`View.picture`);
- marks are drawn in that picture's own pixels (gradients, soft ellipses, polygons, pools of
  light), placed by looking at the asset from the player's camera (`View.to_pixel` and the
  pixel box of any part give where things are);
- they are laid back onto exactly the texels that carry those pixels (`View.lay`: over,
  multiply, screen), fading where the surface turns away, optionally limited to parts or
  weighted per texel (a 3D falloff, faces turned towards a light).

What the part-by-part painters cannot do and this can: **one mark that runs across several parts
as one shape** (a reflection across twelve ribs and two rings; a pool of light across the head),
**marks shaped and placed by eye** where the player looks, and **corrections exactly where a
weakness is seen**.

## Results so far

1. **Mechanics** (`c104_project_value.py` on the word-arm microphone in its unfinished state):
   projection, visibility and laying work; a fall of light top to base crosses every part as one
   gradient. Demonstrates the technique only.
2. **Carrying a concept picture's painting onto a model** (`c104_transfer.py`, the radioactive
   camera and the user's picture, in memory; pictures in `references/restricted/projection-c104/`,
   out of git): **failed, informatively.** The approved camera is an interpretation of the
   picture, not a tracing, so no single view registers the two: the best silhouette fit was
   nearly frontal, and the picture's lens landed beside the model's, leaving a ghost lens on the
   body. Colour and the symbol on the tank did carry. Transfer would need geometry built close
   to the picture and registration part by part, not by bounding box. Not pursued further now.
3. **A painter's correction on the rocket microphone**, a copy of the judged baseline:
   - First composition (`c104_project_mic.py`): darkened the hazard band because it was the
     brightest large area, carried the flame's light up, and pooled light on the head. C106
     withdrew the first part: the band is the launchpad's identity. Darkening it was the
     rule-following reflex GUIDE warns against (judging by a measurement, not by what the part
     does for the design).
   - Second composition (`c104_project_mic2.py`), from a close look at full size: the chrome
     cage painted as one polished reflection (sky, dark horizon, one streak), a shaped gloss on
     the enamel tip and band, and the flame's light onto the nozzle and what faces it. The band
     is left alone. Results below.

## Results on the rocket microphone (a copy; the baseline's texture checked unchanged by hash)

Pictures in `art/references/renders/concept-experiment-c104/projection-mic/`: `compare-player.png`,
`compare-front.png`, `compare-side.png`, `compare-gameplay-size-enlarged.png` (baseline, mic2,
mic3), `ablation-head-close.png` (baseline, mic3 without its view-placed marks, mic3). Every
picture is made by props_v1's own finish and `look`, the same code as the baseline's, so they
differ only by the composition.

- **mic2** (the reflection painted from the player's view): from the player's view the cage
  reads more metallic, but the dark horizon makes the lower cage murky, and **from the front and
  side the baked reflection is a dark stain.** A reflection depends on the view; baked into a
  texture that is seen from every side, it is wrong everywhere but where it was painted from.
- **mic3** (the reflection by surface direction: sky above, a dark horizon just below level,
  warm ground beneath, the woven mesh spared; the streak and the enamel gloss placed from the
  view; the flame's light stronger): holds from every side. The cage reads as polished chrome,
  the tip and band as glossy enamel.
- **The ablation** (mic3 with every view-placed mark removed) shows where the gain comes from.
  **Most of it, the chrome, came from the surface-direction reflection**: judgement about a
  material, made with what the existing painters can already do. **The view-placed marks add
  the shaped gloss on the tip and band** (lacquered enamel), visibly but modestly.
- **The flame's light** barely shows in any version: the faces it should reach (the body's
  underside, the fins' inner faces) face away from the player's camera, and a view cannot lay
  paint on faces it does not see. Light from a source in the scene belongs to the object's own
  space (`p.spill`, or a 3D falloff), not to a view.
- At gameplay size the differences are slight: mic3's head is a little crisper and its tip a
  little glossier; mic2's head is heavier.

## What this shows, and what it does not

- **A genuine but modest improvement on an asset that was already very good** (C106). Not a
  step change. The larger part of it was judgement from a close look at full size, in the
  object's own space.
- **The view's own niche is narrower than C103 suggested.** It suits marks that stay true from
  every side: shaped gloss and highlights on curved forms, pools of light on the side the player
  sees, a correction exactly where a weakness is seen. It does not suit reflections or light
  from a source, which depend on the view or on what faces the source.
- **Not yet tested, and where its promise is largest:** an asset whose weakness *is* its value
  composition, and architecture. The microphone's composition was already right, so the
  one-gradient-across-everything use was not tried on it. The research's open question "how to
  carry painted light across 40-stud walls" (`next-style-direction.md`) is exactly a projection
  problem: one fall of light across many modular wall pieces, placed from the play camera.
- **Carrying a concept picture onto a model** needs geometry built close to the picture and
  registration part by part; not shown to work.

One asset and four versions: a direction, not a conclusion.
