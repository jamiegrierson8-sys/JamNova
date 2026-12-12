# How presentation changes what I can see (C104), first test

**Status: research, one small blind test, kept at the user's request (C105).** Twenty-four
trials on one simple object: it suggests where to look next and settles nothing. No broad
conclusion is drawn from it, and nothing here is a rule.

## The test

`pipeline/blender/research/c104_perception.py`. One parametric object, the deco microphone
blockout, in flat colour from the player's elevated view. Each trial paired the base with a
variant in which one of eight proportions changed by ±4, 8 or 15%, or nothing changed (one
catch trial per format). The trials were drawn at random from `os.urandom`, and the key was
written to a file I did not open until I had answered all 24. The question each time was what
changed and on which side it is larger. The pictures, my answers and the score are in
`art/references/renders/concept-experiment-c104/perception/` (`show/`, `answers.json`,
`score.txt`).

| Presentation | What changed, right | And which way |
|---|---|---|
| S: two pictures, looked at one after the other (450 px each) | 3 / 6 | 2 / 6 |
| P: one picture, side by side, same scale and view (450 px a tile) | 5 / 6 | 5 / 6 |
| D: side by side plus both outlines laid over each other (red / cyan) | 5 / 6 | 5 / 6 |
| T: side by side at 128 px a tile | 1 / 6 (the catch trial only) | 1 / 6 |

- **Thumbnails.** Changes of 15% to the egg (the largest part) went unseen at 128 px. At that
  size I see a pictogram, not proportions.
- **Sequential pictures** lost a 15% ring change, a 4% egg change and an 8% neck change; the
  one 8% egg change seen got its direction backwards.
- **Side by side** found 15% changes reliably and one 4% change. The miss was a 15% change in
  base height, which I read as the egg's width: something looked different and I put it on
  the wrong part.
- **The overlay** told the side and size of every outline change at once and with certainty.
  Its one miss was attribution again: a thicker ring and a larger ring both draw a thin cyan
  line at 450 px, and only a zoom would tell them apart.
- **No false alarms:** all four catch trials were answered "none".

Twenty-four trials on one simple object in flat colour is little evidence. Proportion
judgements on a painted asset, judgements of quality and colour are untested. The direction is
clear, though, and it matches the blind study of 2026-12-07 (GUIDE, "Judging").

## Visual intelligence and presentation, as far as this shows

**Presentation, which we can change:**

1. **Comparison must happen inside one picture.** Holding one image in mind while looking at
   another roughly halved my accuracy. Production often shows me a stage, then the next stage,
   in separate pictures, and asks "is it better?".
2. **Resolution is a ceiling.** A picture the size of a game thumbnail is too small for me to
   judge proportion. "Does it read at 128 px?" is a question about how a small picture looks to
   a person; to answer it I should see that small picture enlarged (downsampled to 128, then
   blown up with hard pixels), not a 128 px image.
3. **Difference is easier to see than sameness.** An overlay turns "are these the same?" into
   "where is the colour?", which I answer reliably. The same holds for a reference picture: the
   C102 overlay does this for silhouettes.
4. **Attribution needs a closer look.** I see that something changed before I can say what. A
   crop at higher resolution of the place the overlay marks would close most of that gap.
5. **One view hides depth.** The concept turnaround showed a flat paddle that the player's
   view hid (`arm-b-visual.md`). Fixed views from front, side and above belong beside the
   player's view whenever a form is being judged.

**Underlying visual intelligence, which we cannot change:**

- Under the best presentation here I still missed one in six at 15%, by putting the change on
  the wrong part. Fine discrimination of proportion is limited, and below about 5% unreliable.
- The blind study's finding stands apart from presentation: my unaided liking follows
  elaboration and triangle count. A better picture shows me more clearly what I already
  over-rate. Only the standard (benchmark, KNOWLEDGE) corrects that, and the user's verdicts
  calibrate it.
- Whether an asset has the quality of the benchmark (KNOWLEDGE, open question 1) is a judgement
  of taste, not of measurement. Presentation can put the benchmark and the work in one frame at
  one scale; it cannot make the judgement.

## What this suggests (not adopted; evidence first)

Judging pictures made as one composition: the work and its comparison side by side, same scale,
same view, same light, at a size I can read (400 px a view or more), with the outline overlay
when proportion is the question, a zoom where the overlay marks, a turnaround (front, side,
top) beside the player's view, and the thumbnail shown enlarged. Most of the pieces exist
(`look_with`, `compare`, `overlay`); the habit of never judging across two separate pictures
does not.
