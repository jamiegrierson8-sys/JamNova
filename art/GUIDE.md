# JamNova art guide

How we make art here. It is short on purpose: it gives the direction and the habits of working,
and it does not say what shape anything should be. That is decided for each asset, by looking.

- What we have learned so far: [KNOWLEDGE.md](KNOWLEDGE.md)
- What to look at, and the state of every asset: [REFERENCES.md](REFERENCES.md)
- The tools: [TOOLKIT.md](TOOLKIT.md)
- The history, and the user's words in full: [archive/](archive/README.md)

Direction comes from the user. Their words are kept in the
[direction record](archive/record/direction.md) and cited here by row (C1, C2, …).

## Direction

- **Hero assets.** The equipment a player unlocks (PCs, desks, cameras and whatever follows) is
  what they play for. It has to be desirable, memorable and exciting. Appeal and quality are
  requirements, and geometry, texture and effort are spent wherever they improve the look.
  Background props may be plain. Their plainness is never a reason for a plain hero. (C54, C55)
- **The geometric language is the sci-fi pack's.** It carries more weight than any other
  reference, the approved PCs and desks included. What we take from it: shells that are
  deliberately designed, interesting angular transitions, controlled tapering, substantial
  geometry and features integrated into the form. We do not take its subject matter. (C55)
- **Character comes from slopes, tapers, chamfers and changes of angle on firm forms.** It does
  not come from making things rounder, and it does not come from stripping them bare. (C55)
- **Treatment is chosen component by component.** One asset usually holds sharp, rounded, flat
  and smooth parts together. What a component is, and how it would be made, decides. (C50)
- **Approved assets are successful examples and stay exactly as they are.** They show what the
  user has accepted. They are not the ceiling. (C55)
- **Colour, texture and mesh layout are chosen for the asset.** Colour follows its identity and
  its role in the game; a dark body is one option among many. A hero may have its own painted
  texture, normal map, baked detail and glow, and the shared gradient atlas is still there for
  what it does well. Static geometry may be merged; parts stay separate when they move, are
  glass, glow, are re-coloured or need another material. Neither a low nor a high mesh count is
  an aim. (C55)
- **Cameras, for now,** are conventional photography and cinema equipment. Fantastical themes
  wait until the quality is consistent. (C55)

## Working

None of this is a procedure to complete. It is what has separated our good work from our bad.

- **Start from a picture.** Put up what this asset should resemble: the user's picture if there
  is one, the nearest sci-fi pack asset for how it should be built, the nearest approved asset
  for the standard already reached. Say in a few lines what is in them: the masses, the
  signature feature, what is sharp and what is soft, where the colour goes, what makes it look
  valuable. A brief in words of degree ("more expressive") with no picture is a reason to find
  one, or to draw rough alternatives before building.
- **Shape first.** Make the main forms interesting before anything is added to them. A body
  should be a designed shape with its features worked into it. Detail does not rescue a dull
  body.
- **Look often, and always beside something.** Results have followed how often I looked and
  what I compared with, more than any tool. Capture each stage beside the references from the
  same angle, and change one named thing at a time.
- **Write it whole, or find it in steps.** A part that is clear in the head is written as a
  script. A form that has to be found is worked in the open Blender a step at a time: make a
  move, look, correct that place, keep alternatives from the same start and choose between
  them by looking, without rebuilding what was already right (TOOLKIT, "Working in steps").
  Which to use is my judgement for each component. Neither is required, and no number of
  steps, looks or alternatives is. (C58)
- **Choose the construction for each component** from what it is; TOOLKIT lists the routes.
  Simple manufactured parts stay simple, and a screw needs no deliberation. (C51)
- **Give every note its scope.** Which component does it name, how strongly, and what does it
  not ask for? Apply it there, at that strength. A note about one part is not a note about the
  style. When something is restarted, restart what was criticised and keep what was working.

## Judging

- **Judge the look first, beside the references:** the target, the nearest sci-fi pack asset,
  the nearest approved asset and the new work in one capture, close up and at gameplay size.
  Then ask plainly. Is it recognised at thumbnail size? What is its signature? Is the body a
  designed shape, or a box or a lump with things on it? Where does the eye go, and is it
  rewarded there? Does it hold its place beside the references? Is it plainly worth more than
  the tier below? Would a player want it? Answer from the picture and these questions, never
  from liking it. Shown our judged work blind, with no standard to hand, I preferred the
  rounded, glowing, brightly coloured versions the user had rejected, and was sure of it; with
  this standard I made the user's calls nine times in ten.
  ([Blind study](archive/studies/blind-judgement-2026-12-07/README.md), 2026-12-07)
- **Find the weakest component and fix it.** A serious weakness that can reasonably be
  corrected is corrected before the asset is shown. If it cannot be, because it needs the
  user's decision or is beyond what I can yet do, the asset is presented as unresolved, with
  that weakness named first.
- **Correct construction and a satisfied brief are not success.** Technical checks are
  reported separately and never offered as a reason the look is acceptable. Measurements are
  evidence to look at. They are never targets. (C54, C55)
- **How much to show.** Where there is approved work (PCs, desks and their equipment,
  conventional cameras) I evaluate independently and present the finished asset. For an
  unfamiliar category or a major experiment I show an early design stage first. (C55; which
  categories count as established is my reading.)
- **In the game.** Test copies may be imported into an isolated Roblox place, to see them as
  players will. Existing games are never modified or published. (C55)

## How knowledge is kept

The framework should get better as we learn, not longer. (C55)

1. **Record the user's words exactly,** as a new row of the direction record.
2. **Decide what kind of thing the note is** before writing anything else: a correction to one
   asset, a preference, a convention for one kind of asset, or a principle that transfers. Most
   notes are corrections to one asset. Those go in that asset's review and nowhere else.
3. **Read what KNOWLEDGE already says on the point.** If the new finding disagrees with it,
   decide which is true:
   - the earlier conclusion was wrong: rewrite it, and leave the old version to the archive;
   - the two are about different things (another style, category, material or component):
     state each with its context;
   - both hold, in different circumstances: say which circumstances;
   - there is not enough evidence: it is an open question, and not a rule.
4. **Update in place.** Never add an entry beside the one it replaces.
5. **Consolidate** when a family of assets is finished, or when a document has grown: merge
   what repeats, drop what was never used, and list the contradictions that remain. The
   working documents together should stay near their present length.

## What does not change

- Approved and judged assets, their build scripts and their exports are never edited. A new
  version is built beside the old one.
- Third-party packs and restricted reference pictures stay out of the repository, which is
  public; REFERENCES has the licence register. Nothing is copied from a pack into an asset.
- Triangle counts are read from Blender, never estimated.
- Nothing is committed, pushed, published or uploaded without the user's word.
