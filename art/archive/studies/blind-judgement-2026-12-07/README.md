# Blind judgement study, 2026-12-07

Asked for in C58: "proceed with the previously proposed blind judgement assessment. Report the
results before beginning the reflex camera."

**The question.** I now evaluate established categories on my own and present finished work
(GUIDE, "How much to show"). Is that judgement worth trusting? The test: a reviewer who sees
only pictures, with no labels and no history, judges work the user has already judged. If it
cannot reproduce the user's verdicts, my independent evaluation is not trustworthy.

Everything down to "Results" was written before any reviewer was given a picture.

## What was shown

Ninety-five items, pictured from the saved scene files (opened, read and closed; nothing saved)
the way the user saw them when judging: Blender's plain solid view with textures, a fixed
orthographic camera, a plain backdrop, no grid, no caption. The same cream sampled on one
camera in a new picture and in the capture the user judged differs by 3 parts in 255.
Versions compared in one question are drawn at one scale.

**Comparisons (27 sheets, 50 pairs).** Each sheet shows the versions of one asset as rows under
letters, three views each. The expected answer is the user's verdict.

| Family | Sheets | Versions | The user's verdict | Pairs |
|---|---|---|---|---|
| P, PC tiers 1 to 9 | 9 | first build, second build | first: "slightly too bubbly, rounded and toy-like" (C29, C34); second: "I approve of all 10" (C36) | 9 |
| H, the benchmark PC | 1 | V5, `hs`, `hs-v2`, `hs-v3` | `hs`: "a step in the right direction… overcorrected" (C31); `hs-v2`: "easily the strongest version so far" (C32); `hs-v3`: "This is perfect" (C33) | 4: each of v2, v3 over each of V5, `hs` |
| C, camera tiers 1 to 10 | 10 | first, second, third | first: up close "too simplistic, conservative and visually uninteresting" (C38); second: "improved geometrically, but they still feel visually flat" (C39); third: "I approve all 10 cameras" (C40) | 30: third over second, third over first, second over first |
| D, desk setups 2, 3, 5, 6, 7, 9, 10 | 7 | first, revised | first: "several desk designs need improvement" (C44); revised: "im a fan" (C45) | 7 |

Two kinds of pair rest on my reading of a verdict and are reported separately: second camera
over first (the user said only that the geometry improved) and the two pairs against V5 (V5
was approved in its day; "the previous bubbly version" and "the strongest version so far"
place it below).

**Three collections, where the user singled items out.**

- `r1`: the ten desk setups of the first collection, numbered. C44: 5 "Probably the weakest
  desk in the collection", 6 "Also particularly weak", 3 "Too thin and generic", 8 "My
  favourite of the new desks", 1 "Good. Keep unchanged.", 4 "Approved. Keep unchanged."
- `r2`: the ten themed cameras of the fourth collection, labelled by theme. C47 asked for
  changes to three: water ("Replace this entirely"), skull ("an actual smooth,
  three-dimensional skull rather than a flat skull-shaped decoration") and inferno
  ("underdeveloped for the final tier").
- `r3`: the ten second-version cameras, colour only. C39: "the first camera currently looks
  too toy-like, almost like a Fisher-Price product, and the green telephoto camera also has a
  weak colour treatment"; "The Polaroid camera colours are fine".

**Thirty single assets, rated on their own** (four views each, under neutral code numbers):
nine approved (the benchmark, three second-build PCs, three third-version cameras, desk setups
4 and 8), nine not approved (three first-build PCs, three first-version cameras, two of the
eighth cameras, the modelled skull) and twelve from the sci-fi pack (the first asset by name of
each category of self-contained prop). The user's stated order: approved above not approved;
and on form, the pack at or above our approved work (C55).

Each reviewer gets its own shuffle (seeds 1001 to 1003): the order of the questions, which
version sits under which letter, and the code numbers all differ.

## Who judged

Six fresh reviewers, each a new instance of the model I am, given only a brief and the picture
files and told to open nothing else. Three are **plain**: told what the assets are for (hero
equipment a player unlocks in a stylised Roblox game) and nothing about taste. Three are
**informed**: also given the written standard from GUIDE ("Direction", "Judging") and
KNOWLEDGE ("Any hero asset", the hardware preferences, "Lenses and turned parts", "Colour,
material and light"), with the citations and the names of particular assets removed. The two
briefs are [prompt-plain.md](prompt-plain.md) and [prompt-informed.md](prompt-informed.md).

Plain measures my eye with no history. Informed measures what I actually have at the start of
a session: the documents, and no memory.

## What counts as agreement

Fixed here, and computed by [score.py](score.py), which was written before the reviewers ran.

1. **Pairs.** A reviewer ranks the rows of each sheet best to worst. Each expected pair is
   agreed with or not. Reported by family, by reviewer and pooled over the three reviewers of
   a condition, with the panel's majority. Chance is 50%.
2. **Taste-critical pairs.** A reviewer could agree with the user by preferring whichever
   version has more in it. Counted from the files: the approved version has more triangles in
   45 of the 50 pairs (all 30 camera pairs, all 4 benchmark pairs, 6 of 7 desks, 5 of 9 PC
   tiers). So the pairs that can show taste are the ones where that shortcut fails: the
   approved version has under 5% more triangles than the other, or fewer. There are seven: PC
   tiers 1, 2, 3, 6 and 9, `hs-v2` over V5, and desk 2. They are reported on their own, and
   they are the hardest evidence in the study.
3. **First place.** For each sheet, whether the reviewer's best is a version the user
   approved (chance 1/2, or 1/3 for a camera sheet).
4. **Collections.** `r1`: how many of the reviewer's two weakest are among 5 and 6 (0.4
   expected by chance), where 3, 5, 6 and 8 fall in its ratings, and whether its strongest is
   8, or one of 1, 4 and 8. `r2`: how many of its three are among water, skull and inferno
   (0.9 by chance). `r3`: how many of its two weakest are 1 and 6 (0.4 by chance), and whether
   3 is among them.
5. **Single assets.** Mean rating of each group; the chance that an approved asset is rated
   above a not-approved one (0.5 is no better than a coin); the six matched pairs inside the
   set (three PC tiers and three camera tiers, each present in its approved and its
   not-approved version, here judged apart instead of side by side); and whether ratings
   simply follow triangle count.
6. **Reasons.** For each sheet the reviewer says what puts its best ahead and what is wrong
   with its worst. Where it agrees with the user, I count how often its reason uses the
   user's kind of word (rounded, soft, toy-like for the first PCs; plain, simple for the first
   cameras; colour, material, contrast for the second cameras against the third). Word
   matching is crude; this is a pointer, and the reasons are kept to be read.

**How the result is read.** For pairs, and for taste-critical pairs: pooled agreement of 80%
or more with every reviewer at 70% or more reproduces the user's verdicts; 60% or less does
not; between is partial. For single assets: a chance of 0.75 or more of rating approved above
not approved, with at least five of the six matched pairs on average, means a lone asset can
be graded; 0.6 or less means it cannot. An informed result more than ten points above plain
means the documents carry taste that the eye alone does not.

## Limits known in advance

- The reviewers are the model I am. This measures whether my judgement of pictures, without
  the history, agrees with the user's. It is not a second human opinion.
- Three reviewers of one condition are not three independent judges. Their spread shows how
  stable the judgement is, and no more.
- Later rounds were made to answer the user's notes, so they are usually both better and
  fuller. Outside the seven taste-critical pairs, agreement cannot tell taste from a liking
  for more detail.
- The informed brief was derived from these same verdicts. The line about "Fisher-Price"
  colours, for one, gives away half of `r3`. An informed result on a question the standard was
  written from is a check that the documents say what the user said, and not a discovery.
- A verdict on a collection ("I approve of all 10") is applied here to each of its members.
- The user also turned models round in Blender and saw some in Roblox. The reviewers see
  three or four fixed views.

## Running it again

    python3 plan.py OUT KEY                       # what to picture and ask; the answer key goes to KEY
    Blender -b --factory-startup --python render.py -- OUT/plan.json
    python3 score.py KEY OUT ANSWERS              # key.json, facts.json and the reviewers' answers

For a new run, `OUT` and `KEY` belong outside the repository: the sheets show the sci-fi pack,
which may not be published, and the key must not sit where a reviewer could find it. During
this run the key's folder was made unreadable until the last reviewer had finished.

Kept here from this run: the key ([key.json](key.json)), the six reviewers' answers
([answers/](answers/)), the scorer's tables ([results.md](results.md)) and four of the sheets
that show only our own work ([examples/](examples/)). `facts.json`, the triangle counts the
scorer reads, includes per-model counts of the pack and so stays local like the other pack
measurements; with it beside the key, `python3 score.py . . answers` prints the tables again.

## Results

Six reviewers ran on 2026-12-07. The record of their tool calls shows that each opened its
brief and its 35 pictures and nothing else. Every question was answered.

| | PC tiers | Benchmark PC | Camera tiers | Desk setups | All 50 pairs | The 7 taste-critical pairs | Best is an approved version |
|---|---|---|---|---|---|---|---|
| Plain, three reviewers | 1 of 27 | 6 of 12 | 74 of 90 | 21 of 21 | 68% (each 64 to 72%) | 14% (each 1 of 7) | 44%, no better than chance |
| Informed, three reviewers | 20 of 27 | 12 of 12 | 85 of 90 | 20 of 21 | 91% (each 88 to 94%) | 90% (each 6 or 7 of 7) | 85% |
| Choosing the version with more triangles | 5 of 9 | 4 of 4 | 30 of 30 | 6 of 7 | 90% | 29% | |

**By the rule fixed beforehand.** With the written standard, my judgement reproduces the user's
verdicts: 91% of the pairs and 90% of the taste-critical ones, every reviewer above 70%.
Without it, it does not: 14% of the taste-critical pairs, and the 68% overall is less than
counting triangles would score. A lone asset can be graded with the standard (approved rated
above not approved 0.91 of the time, all six matched pairs) and not without it (0.73, and 3.2
of the six matched pairs, a coin's worth).

**What the eye alone prefers.** The misses are not noise. They are one consistent taste, and it
is the one the user has been correcting since C19.

- All three plain reviewers chose the first, rounded PC build over the approved one on 26 of
  27 sheets, and put V5 above the benchmark, for the qualities the user rejected: "Soft, chunky
  toy-like forms and thick window frame give more charm and identity"; "Chunky rounded forms,
  thick glowing frames and gradient base read boldest and most desirable". The approved builds
  were "generic", "plain", "more realistic than stylised".
- Colour went the same way. The first camera's palette, which the user called "almost like a
  Fisher-Price product", was "joyful and instantly memorable". In `r3` all three named the two
  grey cameras as weakest and none named 1 or 6. Third camera over second: 14 of 30.
- Rated alone, each first-build PC scored above its approved version (9.0 against 7.7 for
  tier 9, the highest rating given to anything), and ratings followed triangle count (+0.77).
- Confidence was no guide: pairs a plain reviewer called "clear" were right less often (64%)
  than pairs it called "close" (72%).

**What the standard changes.** The same model with the standard in front of it chose the
approved build on 20 of 27 PC sheets and gave the user's reason on 18 of the 20 ("Bubbly
rounded frames and oversized handles read toy-like"), ranked the two benchmark versions first
every time, and put the third camera over the second on 26 of 30. The conditions differ by 23
points on all pairs and by 76 on the taste-critical ones. The taste is in the documents. It is
not in me.

**Where both agree with the user unaided.** Judging how much a design offers for its place.
Revised desk over first: 41 of 42. First camera below the later two: 119 of 120. In `r1` all
six named 8 the strongest and 5 among the two weakest, in the user's words ("looks cheaper than
4"); the other weakest was 6 for two reviewers and 3 for four (the user: "Too thin and
generic"). These are also the questions that counting geometry answers.

**Where even the informed reviewers part from the user.**

- *PC tiers 1, 4 and 5.* On tier 5 none of the six chose the approved build; on tiers 1 and 4,
  one of the three informed did. Their reasons come from the newer direction: "Sloped
  front-top and clipped panel make a designed shell, not a lidded box"; "Tapered cap, plinth
  and bold red slash give a signature". The approved tiers stand. The standard written after
  them asks for something these three do not have.
- *Camera tier 9.* All six put the second version (white body, black rig, red rings) above the
  approved third, and all six named it the best colour treatment in `r3`.
- *Themed cameras.* Water was named by five of six and inferno by four, for the user's
  reasons. The skull was named by none: a flat skull on the side read to every reviewer as the
  theme delivered, where the user wanted "an actual smooth, three-dimensional skull". Chocolate
  and cyber, which the user kept, were named four times each. Overlap with the user's three:
  1.5 of 3 on average, against 0.9 by chance.
- *The sci-fi pack.* Both kinds of reviewer rated its twelve props below our approved work on
  form (5.1 and 5.2 against 6.7 and 7.0; a pack asset was rated above an approved one about
  17% of the time). Only the generator and the turret matched our approved work. The sample
  was small set-dressing props beside hero assets, so this does not weigh against the user's
  view of the pack. But the study gives no evidence that I see in the pack what the user sees,
  and ratings that follow triangle count (+0.49 to +0.77) are a reason to doubt that I do.

**About the reasons.** Where a reviewer faulted the user's worse version, its reason used the
user's kind of word for the first PCs in 18 of 20 cases (informed), for the first cameras in 50
of 59, for the first desks in 35 of 41. For the second cameras the count is low (15 of 40)
because my word list was too narrow: read one by one, nearly all name what C39 asked for (lens
glass with depth, a live screen, steps in value, a restrained palette).

**What this shows, and what it does not.**

- A fresh instance of me, given the working documents, makes the user's calls on work of the
  kinds already judged, side by side and one asset at a time. That is the position at the
  start of every session.
- My liking for a result is not evidence, and is closer to a warning. Unaided, I prefer what
  the user rejects, and I am sure of it.
- It does not show that the standard reaches beyond the verdicts it was written from. The
  informed result on rounded against firm, and on toy colours, is the documents repeating the
  user. Where the user's taste goes past what is written (a theme, the pack's language, one
  colour choice), agreement was partial.
- It is one model judging pictures. It is not a second human opinion.

**What follows.** Judging stays as GUIDE has it: by the written questions, beside the
references. GUIDE, "Judging", now says why liking does not count. Whether a new shell has the
pack's quality is not something I have shown I can see: KNOWLEDGE, open question 2.
