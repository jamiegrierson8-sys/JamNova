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
- **Good design comes first.** Convincing proportions, a clear product identity, a hierarchy of
  components and a desirable whole are what make an asset good. Slopes, tapers, chamfers,
  recesses and worked surfaces are tools for that. They are never aims, and they are not a sign
  of quality: a simple rectangular body can be the more sophisticated one. Geometry is added
  where it serves the design, and never to be distinctive or to show what I can model. (C60)
  The same holds for character: restraint, coherent construction and intentional simplicity,
  with one clear idea in place of stacked details (C89). The same judgement asks for more where
  more serves: stronger colour, bolder geometry, richer texture, fuller commitment (C99).
- **The benchmark set:** the lava desk and its Inferno Throne, deciding where guidance is
  ambiguous (C90); the futuristic and luxury desks; the best of the painted cameras; in one
  picture, `references/benchmark/benchmark-sheet.png`. Each succeeds in its own way; none is a
  formula. The C93 heroes are successful work, not benchmarks (C101). Other references are chosen for the job
  (REFERENCES): the sci-fi pack for how a machined body is built, the C93 packs for soft forms
  and drawn material. (C55, C90, C93, C99)
- **Treatment is chosen component by component.** One asset usually holds sharp, rounded, flat
  and smooth parts together. What a component is, and how it would be made, decides. (C50)
- **Approved assets are successful examples and stay exactly as they are.** They show what the
  user has accepted, and they are the starting point for new work of their kind: keep what
  makes them succeed and improve on it. They are not the ceiling. (C55, C60)
- **Colour, texture and mesh layout are chosen for the asset.** Colour follows its identity and
  its role in the game; a dark body is one option among many. The shared gradient atlas is
  still there for what it does well: simple parts, whole families, background props. Neither
  a low nor a high mesh count is an aim. (C55)
- **The user's pictures lead** when there are some: their richness, character, proportions
  and colour order are the target, and each asset has its own construction (C61, C62, C70).
  The painted cameras, built that way, are approved as they stand, colours included, after
  being seen in Roblox (C63, C64, C67, C68).
- **Hero assets are painted.** Light, shadow, occlusion, caught edges, glass, marks and
  controlled wear go into a texture of the asset's own; the clean gradient atlas is the
  starting colour, not the finish. Stylised, never photoreal, never noisy. A display's
  contents are a picture in the texture, never modelled. A finished asset is as few meshes as
  the game needs: one painted mesh, a second painted mesh only when a large setup outgrows one
  texture (the desks), and a mesh apart for each part Roblox must treat differently: it moves,
  is seen through, is recoloured, or is light itself and glows as Neon (the lava desk's lava,
  the PCs' light strips, the radioactive camera's pipe). How much glows is a design decision;
  it is never sprinkled on. (C62, C64, C72, C90; how: TOOLKIT, "Painting an asset down",
  "Glow") This is the workflow for equipment from here on, and earlier collections are
  revisited with it when the user asks. (C63)

## Working

None of this is a procedure to complete. It is what has separated our good work from our bad.

- **Start from a picture.** Put up what this asset should resemble: the user's picture if there
  is one, the nearest of the benchmark set or approved assets for the standard already reached,
  and a reference chosen for how this kind of thing is built (REFERENCES, "What to look at"). Say in a few lines what is in them: the masses, the
  signature feature, what is sharp and what is soft, where the colour goes, what makes it look
  valuable. A brief in words of degree ("more expressive") with no picture is a reason to find
  one, or to draw rough alternatives before building.
- **Read the picture, then interpret it.** A reference gives the masses, the signature, the
  order of colour, the materials and how much is going on; the asset is built to that
  richness in our own construction, and is not a tracing. Where the picture is thin or shows
  one side, design the rest up from what it does show. Marks and makers' names are replaced
  with our own. Keep the picture beside the work to the end: fidelity is judged by looking,
  from the picture's own angle. (C61, C62; C63: "reference fidelity")
- **Shape first.** Get the main forms right before anything is added to them: their
  proportions, how they sit together, which one leads. Right is not the same as elaborate.
  Detail does not rescue a badly proportioned body, and neither do facets.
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

- **Judge the look first, beside the references:** the target, the nearest of the benchmark set
  or approved assets, any construction reference the work leans on, and the new work in one
  capture, close up, at gameplay size and from the third-person view players have.
  Then ask plainly. Is it recognised at thumbnail size? What is its signature? Are the
  proportions convincing, and does it look like a product someone designed, with one thing
  leading and the rest in order? Does every slope, chamfer and recess earn its place? Where
  does the eye go, and is it rewarded there? Does it hold its place beside the references? Is it plainly worth more than
  the tier below? Would a player want it? Answer from the picture and these questions, never
  from liking it. Shown our judged work blind, with no standard to hand, I preferred the
  bubbly, toy-like PCs and toy-coloured cameras the user had rejected, my ratings followed the
  triangle count, and I was sure of them; with this standard I made the user's calls nine times
  in ten. The lesson is not to trust unaided liking, not a rule against colour or glow: the lava
  desk is vivid and glows.
  ([Blind study](archive/studies/blind-judgement-2026-12-07/README.md), 2026-12-07) I then
  ranked three faceted camera shells above the approved third-version camera because they
  were more elaborate; the user preferred that camera to all three. (C60)
- **Ask what could go, and what is missing.** Before showing an asset, ask whether each secondary
  detail adds to the design, and whether the whole is committed enough: the idea exaggerated, the
  colour confident, the theme carried through, where the design calls for it. I have erred both
  ways (C60, C89; C38, C44, C46). Judgement, not a procedure; an alternative version only where
  the choice is genuinely uncertain. (C92, C99)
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
- **In the game.** An asset is *finished in Blender* once judged, with `inspect` and its
  one-sided picture read (TOOLKIT, "What a game shows"); *validated in Roblox* once a test copy
  has been seen in an isolated place, near, far and in motion. Work made with techniques already
  seen in Roblox is validated in batches; anything TOOLKIT lists under "Not yet tested", or with
  a new export, shading, texture or functional risk, is seen there on its own first. The cameras
  went in with slits and flicker no Blender picture showed. (C66, C67, C99) Existing games are
  never modified or published. (C55)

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

- Approved and judged assets, their build scripts, pictures and exports are never edited. A
  new version is built beside the old one. Shared modules take backward-compatible additions
  that leave every approved asset's output unchanged, proven by the reproduction tests
  (TOOLKIT, "Tests"). (C99)
- Third-party packs and restricted reference pictures stay out of the repository, which is
  public; REFERENCES has the licence register. Nothing is copied from a pack into an asset.
- Triangle counts are read from Blender, never estimated.
- Nothing is committed, pushed, published or uploaded without the user's word.
