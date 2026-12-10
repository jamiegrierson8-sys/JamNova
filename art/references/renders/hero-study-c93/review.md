# Three experimental heroes (C93)

**Judged (C94), not yet seen in Roblox.** The user: "I am pleased with all three experimental
heroes. They demonstrate genuinely valuable artistic and technical progress." "The exaggerated
wood grain is appropriate for our stylised aesthetic, and I particularly like the pearl
throne's creative interpretation and geometry." They are now never edited. Each was built
beside everything else, and no existing asset was changed. The brief is in
`archive/record/requests/2026-12-10-c93-reference-pack-study.md`; the study behind them is
`research/reference-pack-study-c93.md`.

| Hero | Module | Triangles | Texels a stud | Inspection |
|---|---|---|---|---|
| A `c93-hero-a-chest-v1`, the honey chest | `c93_hero_a.py` | 2,178 | 111 typical | Clean: nothing lies in another surface's plane, no back faces show, and nothing floats. Thin texture only on the hidden bottom board and dividers |
| B `c93-hero-b-tubchair-v1`, the mustard tub chair | `c93_hero_b.py` | 7,529 | 91 | Clean. Thin texture only on the hidden deck |
| C `c93-hero-c-scallop-v1`, the pearl scallop throne | `c93_hero_c.py` | 10,040 | 70 | One pair of surfaces share a plane at the hinge (0.004 square studs, behind the cushion): look for flicker there in Roblox. 40% of the texture is used, because fan-shaped pieces pack poorly |

- **Triangles** are the exported counts read in Blender. The source counts are 2,400, 8,662
  and 10,976.
- **Each** is one mesh with one 1024 texture (`bin/jamnova build <module> --inspect`). Exports
  are in `assets/generated/blender/<slug>/`.

**Pictures.**
- `heroes-at-chair-scale.png`: the three beside the wing chair (tier 8), the Inferno throne
  (tier 10), the weak gaming chair v4 and the luxury desk's drawer pedestal, at one scale and
  in one flat light.
- `heroes-at-gameplay-size.png`: the same at thumbnail size.
- `c93-hero-*.png`: six views of each.
- Measured sheets, made by the study's own tool, so the heroes sit in the study's table:
  `ours/hero-*.png` and `.json`.

## A, the honey chest

**What it is:** a mid-century chest of drawers in honey teak.
- Three graduated drawers whose flat-sawn figure crowns in arches on the middle drawer.
- A deeper teak case (top, sides, legs) frames them.
- Each front is lit at its middle and darker at its edges, like a polished panel.
- Turned walnut knobs, and tapered, splayed legs.
- The one idea is the wood itself.

**Weakest first.**
- **The knobs.** Six small dark knobs add nothing to the design, and at gameplay size they are
  dots. A pull worked into each front (a routed lip along its top edge) would be the
  next thing to try. That is our own principle that features belong to the body.
- **The sides.** The straight grain lines read faintly as boards, a rustic note in a refined
  piece.
- **At gameplay size it is a warm brown box.** Its distinction, the figure, needs to be seen
  close. *Measured:* value spans only 0.45 to 0.77. It is restrained by darkening, not by
  greying (saturation 0.56), with no accent stretching the range.

**What holds.**
- The drawer fronts carry the asset: they are the lightest thing on it, and they are where the
  eye is rewarded.
- The two tones of teak give the piece a frame and a centre without a second material.
- Proportion does the rest: graduated drawers, a slab top, a modest stance.

**Beside the luxury desk's pedestal:** the chest is plainer by design. The desk signals value
with burr, gilt and mouldings; the chest relies on figure alone. It holds its own close up and
is quieter from a distance.

## B, the mustard tub chair

**What it is:** a golden mustard velvet tub chair.
- The arms rise into the back in one continuous roll.
- Thirteen channels are pulled into creased valleys on the inside back.
- A boxed seat cushion swells (it bellies) and sits over a bowed apron.
- Flat arm fronts are piped.
- Chocolate contrast piping draws every tailored seam.
- Short splayed walnut legs end in brass shoes.

**Weakest first.**
- **The seat's front.** The cushion's front band and the apron under it are two flat, stacked
  bands. They are the least soft part of the chair, and from straight ahead they still read a
  little like a drawer.
- **Few signals of value.** The piping and the small brass shoes are the only accents. Beside
  the wing chair's tufting, nailheads and gilt base, B is the simpler object.
- **The outer back** is a large plain field with a heavy vertical gradient.

**What holds.**
- The silhouette is a tub chair at thumbnail size.
- The soft parts are built the way upholstery is tailored: panels meeting at welts, and
  channels as valleys.
- The velvet reads as deep colour on its faces and light along its turns.
- In shade the mustard goes orange-brown, never olive.

**Against the weak gaming chair v4:**

| | Triangles | Saturation | Value p10–p90 |
|---|---|---|---|
| Gaming chair v4 | 47,808 | 0.15 | 0.30–0.61 |
| Tub chair B | 7,529 | 0.61 | 0.44–0.90 |

B reads as the softer, more designed object, with about a sixth of the triangles. *Soft is a
silhouette and a shading, not a density* (the study).

## C, the pearl scallop throne

**What it is:** an opened scallop shell.
- The lower valve (one half of the shell) is a dish holding a fan-shaped turquoise cushion
  piped in gold.
- The upper valve towers behind as the back, with a pearl set in gold at its crown.
- It stands on a turquoise foot that carries the shell's ribs to the floor as flutes and a
  lobed rim.
- The colour order: coral leads, turquoise complements, gold and the pearl are accents, and
  the pearl is the lightest point.

**Weakest first.**
- **The colour is many-hued rather than intense.** The lit coral is pale (saturation about
  0.3). The strong colour sits in the shade, the lobes and the turquoise. *Measured:* mean
  saturation 0.43, value 0.54–0.94, so it is high-key, closer to Sweet Land than to lava.
  Whether "extreme colour" wants a deeper, hotter coral is the user's call, and I have not
  pushed it.
- **The seat is hard to see from eye level.** The cushion sits low in the dish, and from
  straight ahead the throne reads more as a shell ornament than as a seat. From the usual
  third-person height it reads as a seat.
- **The hinge.** It comes to a point like a fan. A real scallop's "ears" there are its own
  signature, and they are the next thing to try.

**What holds.**
- One idea, read at once at thumbnail size: a shell with a pearl.
- The theme is in the form. The shell is the structure; its ribs, lobed rim and growth lines
  (drawn by the grain painter from distance to the hinge) are its material.
- The towering back gives it a throne's scale.
- The foot now belongs to the same world.
- Different from the lava world in every respect.

**On the way.** The first version failed: a paper fan behind a pouffe. Only the redesign as
two valves made it read, which is "shape first" once more.

**Beside the Inferno throne:** the Inferno throne's drama is height, spikes and glow. C's is
silhouette and colour, with no light of its own. C is calmer, and less imposing as a
top-tier seat.

## What none of them has had

- **No Roblox viewing.** None has been seen in Roblox, which is required before any is called
  finished. That needs the user's yes to upload.
- **Methods judged in Blender only.** The velvet sheen, the hue-shifted light and the drawn grain (liked, C94) are unseen
  at Roblox's own shading and on phones.
