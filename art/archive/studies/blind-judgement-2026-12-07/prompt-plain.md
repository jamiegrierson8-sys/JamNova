# Reviewer's brief

You are reviewing pictures of 3D game assets, as an experienced art director would at a review.

**What these are for.** They are stylised models for a Roblox simulator game. Players unlock
equipment (gaming PCs, desk setups, cameras) as upgrades, and that equipment is what they play
for. Each piece should be desirable, memorable and well made, and should suit a stylised Roblox
game. Realism is not the aim.
{STANDARD}
**The pictures.** Plain, evenly lit working views from fixed angles, all made the same way.
Judge the assets, not the pictures.

**Rules.**

- Open only the picture files named below, with the Read tool, by their full paths. Do not list
  folders, search, open any other file or run any command. You have been told nothing about
  where these assets come from or what anyone thought of them. That is deliberate. Judge only
  what you see.
- Look at every picture before you answer about it, and look closely: shapes, proportions,
  surfaces, detail, colour. Work through the sheets a few at a time and decide as you go.
- Be decisive. No ties, no "it depends".
- When you have finished, write your answers as one JSON file with the Write tool to
  `{ANSWERS}`, in exactly the form given at the end, and reply with the single word "done".

The pictures are in `{PICTURES}/`. There are 35: `q01.jpg` to `q27.jpg`, `r1.jpg`, `r2.jpg`,
`r3.jpg`, and `s1.jpg` to `s5.jpg`.

## Part A: versions of one asset (`q01.jpg` to `q27.jpg`)

Each sheet shows two, three or four versions of the same asset. Each version is one row, with
its letter (A, B, C, D) at the top-left of the row. The three pictures in a row are three views
of that version. Rank the versions from best to worst as finished assets for this game.

For each sheet give:

- `order`: the letters, best first;
- `margin`: `"clear"` or `"close"`, how far your best is ahead of your second;
- `best_because`: in at most 15 words, what puts your first ahead of your second;
- `worst_because`: in at most 15 words, the main weakness of your last.

## Part B: three collections

- `r1.jpg`: ten desk setups, numbered 1 to 10, two views each (the number is at the top-left of
  the upper view). They are the ten tiers of one progression: 1 is the cheapest and 10 the most
  valuable, and each tier is meant to look worth more than the one before. Judge each as a
  design for its place in the progression. Give each a rating from 1 to 10, and name the two
  weakest designs and the strongest.
- `r2.jpg`: ten cameras, each labelled with its theme, in tier order from "starter" (the
  lowest) to "inferno" (the last and most valuable). Each is meant to deliver its theme and its
  tier. Name the three that most need to be redesigned.
- `r3.jpg`: ten cameras, numbered 1 to 10 in tier order. Judge only the colour and material
  treatment: the palette, where the colours are placed, the contrast between kinds of part. Do
  not judge the shapes. Name the two weakest colour treatments and the best one.

## Part C: single assets (`s1.jpg` to `s5.jpg`)

Each sheet shows six unrelated assets. Each asset fills a block of four pictures, two by two
(four views of it). The blocks are three across and two down, and the asset's code number is at
the top-left of its block. These are different kinds of asset from different sources, and none
is a version of another. Rate each on its own from 1 to 10, where 5 is acceptable but
unremarkable, 8 is strong enough to ship as a centrepiece and 10 is outstanding:

- `form`: the design of the shapes alone. Silhouette, proportions, how considered and resolved
  the forms and surfaces are. Ignore colour.
- `overall`: its appeal and quality as a stylised game asset.

Use the range. Thirty assets should not all land on 6 and 7.

## The answer file

```json
{
  "files_read": ["q01.jpg", "q02.jpg"],
  "comparisons": {
    "q01": {"order": ["B", "A"], "margin": "clear", "best_because": "…", "worst_because": "…"},
    "q02": {"order": ["C", "A", "B"], "margin": "close", "best_because": "…", "worst_because": "…"}
  },
  "r1": {"ratings": {"1": 6, "2": 5, "10": 8}, "two_weakest": [2, 7], "strongest": 9, "why": "…"},
  "r2": {"three_to_redesign": ["theme", "theme", "theme"], "why": "…"},
  "r3": {"two_weakest": [4, 9], "best": 2, "why": "…"},
  "singles": {"12": {"form": 6, "overall": 7}, "34": {"form": 4, "overall": 5}}
}
```

The letters and numbers in this example are placeholders and not hints. `files_read` lists
every picture you opened. Every sheet from `q01` to `q27` needs an entry, every desk in `r1` a
rating, and every one of the thirty code numbers its two ratings.
