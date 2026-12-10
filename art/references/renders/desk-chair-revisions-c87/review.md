# Tier 1 and tier 2 desks and chairs: revision candidates (C87)

Not approved. Candidates built beside the originals, which are untouched. Not yet seen in Roblox.

| Candidate | Module | Triangles | Texels a stud (typical) | Inspection |
|---|---|---|---|---|
| `desk-tier-01-v4`, the door desk | `desk_t01_v4.py` | 1,729 | 49 | 0 in one plane, 0 back faces, 0 floating |
| `chair-tier-01-v2`, the broken garden chair | `chair_t01_v2.py` | 2,908 | 80 | clean |
| `desk-tier-02-v4`, the flat-pack desk | `desk_t02_v4.py` | 1,739 | 53 | clean |
| `chair-tier-02-v2`, the budget task chair | `chair_t02_v2.py` | 3,719 | 98 | clean |

All four are `props_v1` assets (`bin/jamnova build <module> --inspect`); each desk's equipment
leaves as its own mesh (`Gear`) sharing the one 1024 texture. Exports are in
`assets/generated/blender/<slug>/`.

Pictures here: `setup-tier-1-original-and-revision.png`, `setup-tier-2-original-and-revision.png`,
`all-four-setups-gameplay-distance.png` (flat light, one scale). Single-asset sheets:
`assets/generated/props-run/<slug>.png`.

How they were made: three were started by `asset-builder` agents (Fable 5.2, effort low) and
stopped part-way on cost; the lead (Fable 5.2, effort low) finished them and built the tier 1
desk itself.

Weaknesses, as I see them:

- Tier 1 chair is wide and, seen from behind, hides much of the desk's crates and books. Its
  broom-for-a-leg reads less clearly than the taped back.
- Tier 1 desk: the door's panels and crack are painted, not modelled; the sad screen is partly
  hidden by the tape. The desk textures are at about 50 texels a stud, under the 60 aimed for.
- Tier 2 is deliberately plain; whether it is too plain beside the approved tier 3 has not been
  looked at side by side.
- None has been seen in Roblox, which is required before any is called finished.

## The user's verdict on tier 1 (C89)

Overdesigned. The desk carries books under it, several improvised supports and tape on the
monitor all at once; the chair has more than one missing leg, taped parts and an elaborate
cushion. Each says the same thing again. A revision keeps one coherent idea for each, makes
every repair make sense, and stays recognisably a working desk and chair. The candidates are
left as they are until a revision is asked for.
