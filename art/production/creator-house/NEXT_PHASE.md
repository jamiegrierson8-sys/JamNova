# Creator house: handover for the next phase (2026-12-09)

The production brief is approved as a first-version milestone (C79). No further modelling was done
after approval. This file gathers, in one place, what is weak, what is faulty in the shared
modules, and what would improve the work, for whoever continues (the user has said Opus will take
on artistic development and the consolidated efficiency branch becomes the main framework).
State and locations: `BACKLOG.md` ("Close of the C78 run"); assets and ids: `CATALOGUE.md`;
house system: `HOUSE.md`; the brief a builder gets: `BUILDERS.md`; the report: `REPORT.md`.

## 1. Weaknesses in the delivered assets

Ordered by how much they show in the game.

**Across the collection**
- One kitchenware pair of sets and one furnishing style serve all ten tiers. Pastel kitchenware and
  the wooden dining set look out of place in tiers 8 (luxury), 9 (laboratory) and 10 (cosmic).
  The same holds, less sharply, for room furnishings against high-tier desks and chairs.
- Counter sets are the plainest part of every kitchen: 14 to 31 texels a stud typical, where ovens
  and islands reach 50 to 85. Tier 5 fronts are flat; tier 9 has no rounded corners and its Corner
  module is two plain boxes; tier 10 fronts are simple.
- The house kit's own textures (siding, shingles, boards, tiles, plaster) are thin and there is one
  of each. The tile picture is mint, so a grey or dark tile floor cannot be tinted from it; tiers
  8 to 10 use boards or a plain floor instead.

**Kitchens**
- Tier 5: plain fridge. Tier 6: heat-lamp bulbs barely show below their shades; the fridge
  interior relies on Roblox glass. Tier 8: counter density 14. Tier 9: fridge density 47, counters
  boxy. Tier 10: the fridge's nebula wall is mostly hidden by shelves; the oven shows 0.001% back
  faces; the island's slab and rail hang free by design.
- Several builders did not look at their open-door sheets (tiers 9, 10) and none of the tier 5 to
  10 doors was opened in Roblox.

**Foods**
- Tomato and pear are about 5,600 triangles each with their pieces: heavy for hand props.

**Baking**
- Flour pile is a pale low blob; dough ball and dough fill read a little like a cracked plate; the
  turned-out loaf is a plain block under its crown; baked sponge's split marks are squiggly; tins
  read slate, not dark; the cookie's bite is modest. Chocolate's sleeve sits 0.022 below the base.
- The egg, bread slice and loaf are one-piece modules (see the inspection fault below).

**Real or Cake**
- Phone: the cut face is 0.14 thick and shows three bands. Controller: smallest reveal, no shoulder
  buttons. Sneaker: one simple loft, slab heel, painted ankle opening. Pot: its 20-sided rim shows
  from above. Book and soap have small cut faces.
- Each object is cut once, into two halves; there is no "slice out" state.
- The two groups name themselves differently in their modules' INFO ("Mug (real or cake)" and
  "Real or Cake: hamburger"); the installed Models carry the second form.
- The shared painted inside lives in two places: `cake()` in `cake_mug.py` (imported by book,
  soap, phone, pot) and `cake()`/`mix()` in `cake_burger.py` (imported by duck, controller,
  sneaker, camera). Editing either changes five objects.

**Furnishings and rooms**
- Room extras: the pouf is plain and faceted; the dining table's legs are thin.
- The recording room's back wall is full; its front half is carried by the bed, bean bag and
  bookcase only.
- A furnishing is found by module name in the first set that has it, so two sets cannot both have
  a `FloorLamp`; the extras set's was renamed `VlogLamp` (and `Main` to `Pouf`) by hand in the place.

**The test place**
- Showroom bays of tiers 2 to 10 and the baking sets stand beyond or at the edge of the baseplate;
  only the Real or Cake plinths were given a floor.
- Not looked at in Roblox: the baking fills seated in the mixing bowl; opened doors (above).

## 2. Faults and gaps in the shared modules

None was fixed: C78 asked for no framework work. Each was met by more than one builder or cost a
builder a round.

| Where | Fault | Workaround in use |
|---|---|---|
| `cut_v1` (`Cut.planes`) | a cut placed exactly on a symmetric pair of planes merges into one | offset the plane by 0.001 |
| `cut_v1` | at 0.001 off the pole of a lathed form a sliver can leave one pair of surfaces in a plane | the burger cuts at exactly 0 |
| `cut_v1` | lathe sides must be a multiple of the wedge count (even, for one plane) or the cut misses the edges | stated in each brief |
| inspection | a one-piece object or module is counted as "touching nothing" | declared as `FLOATING`, but see next line |
| inspection | `FLOATING` is not read when counting, so the count never reaches 0 for those assets | reported by hand |
| inspection | the printed list names only large pairs "in one plane", and `--fast` and full runs can disagree | builders read the returned list |
| inspection | free-hanging parts that are meant to float (tier 10 slab and rail) are not flagged at all | noted in the report |
| `props_v1` (`Frame`) | degenerates silently when its normal is parallel to the default up | builders pass an explicit up |
| painter | `c.t` tones run over the whole set's HEIGHT, not each module's | weights and per-part paint |
| painter | "thin texture" notes fire for Neon parts and deliberate undersides | ignored |
| shared palette | `STEEL` reads lilac in the place's lighting | tier 6 painted its own steel |
| `props_run` | no per-module picture sheet for a set | each builder copied a scratch group-picture script |
| `props_batch` | fails with "Please select a file" when given a slug it cannot find, and writes no data | pass slugs as separate arguments (zsh does not split an unquoted variable) |
| catalogue script | families are a fixed list; a new family is silently left out | `cakes` was added by hand |
| house furnisher | first-set-wins lookup by module name (see above) | unique names |
| house finish | walls are found through a plaster texture on a part named `Front_n` | works; fragile |

## 3. Improvements worth making next, in order of value

1. **Tiered kitchenware and dining furniture** for tiers 8 to 10 (three styles would cover it:
   dark and gold, white and cyan, navy and gold), chosen by tier in `creator_house_furnish.lua`.
2. **A second pass on the counter sets**, tiers 5, 8, 9 and 10 first: more texture on the fronts,
   radiused corners on tier 9, richer Corner modules.
3. **House pictures**: a neutral grey tile, a dark board and a second plaster, so every tier can
   have a floor and wall of its own; richer siding and shingles.
4. **Fix the inspection** so `FLOATING` and one-piece objects are counted correctly: it removes the
   only false alarm in every report and makes "0, 0, 0" mean what it says.
5. **One shared `cake()` inside** for all ten Real or Cake objects, a "slice out" state, and larger
   cut faces for the phone and controller (cut across the long side).
6. **Set lookup by set and module** in the furnisher (`Room_<Set>_<Module>`), ending the renaming
   by hand; a per-module sheet in `props_run`; families read from the modules in the catalogue.
7. **Lighter foods**: tomato and pear to about half their triangles.
8. **A showroom floor** under every bay in the test place, and an opened-door check of tiers 5 to 10.
9. **Per-tier room furnishings** for the recording and vlogging rooms, once kitchens are settled.

## 4. What is preserved, and where

- **Editable sources**: every asset is a pair of Python modules in `pipeline/blender/builds/`
  (`<name>.py`, `<name>_art.py`); rebuilding one is the build command in `BUILDERS.md`. Roblox
  scripts are in `pipeline/roblox/` and match the copies in the place byte for byte.
- **Exports and textures**: `assets/generated/blender/<slug>/` and `assets/roblox-ready/_batches/`
  in the worktree. These binaries are not in Git (the repository is public).
- **Roblox**: private test place, saved at version 59; every Model, mesh and texture id is in
  `roblox_installs.txt` and `CATALOGUE.md`.
- **Backups** (in the main checkout's git-ignored `backups/` folder): `2026-12-09-creator-house-
  milestone-1` to `-milestone-4`. Each holds a Git bundle of the branch, the exports, textures,
  pictures, Roblox-ready batches and the records. Milestone 4 is the state at handover.
- **Git**: branch `experiment/creator-house`, pushed at handover, not merged.
