# The brief given to each parallel builder of the desks (C72), as used

Kept as the worked example of how a collection is built side by side: one builder a desk, each
confined to its own two files, on shared modules proven first with tier 1. Each builder was a
fork of the main session, so it also had the whole conversation: the user's brief, the framework
and tier 1. A builder without that needs those named in its brief. The runner it names
(`assets/generated/c72/work.py`, a scratch file) is now `pipeline/blender/builds/desk_v3_run.py`,
which writes its pictures to `assets/generated/desk-tiers-v3-run/`. What the builders reported
about the shared modules is in `art/TOOLKIT.md`, "Another kind of asset". Nothing below is a
standing rule: it is what was asked of these builders.

---

# Rules for the builders of the C72 desks (one builder, one desk)

You are one of nine parallel builders of the C72 desk collection. You build ONE desk: tier N (NN is N
with two digits). You have the whole conversation: the brief (C72), the framework
(`pipeline/blender/builds/desk_tiers_v3.py`, `desk_v3_parts.py`, `desk_v3_artlib.py`,
`desk_v3_palette.py`), tier 1 as the worked example (`desk_v3_t01.py`, `desk_v3_t01_art.py`), and the PC
modules for richer painting (`pc_v3_t05.py`, `pc_v3_parts.py` ...).

## Rules
- Work in the experimental worktree (cd there in every command; its full path was given here). Create and
  edit ONLY `pipeline/blender/builds/desk_v3_tNN.py` and `desk_v3_tNN_art.py`. Do not edit any shared
  module, any other tier, tests, documents or memory. If a shared module has a bug or lacks something,
  work round it in your own file and say so in your report. No git command that changes anything, no
  Roblox, no uploads, no new sub-agents.
- Art: `cd pipeline/blender/builds && uv run -q desk_v3_tNN_art.py`.
  Build: `/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python assets/generated/c72/work.py -- N [--source | --fast] [--close] [--inspect]`
  Pictures land in `assets/generated/c72/out/tNN*.png`. Iterate with `--source` and `--fast` (eight
  other builders share the machine); finish with ONE full run with `--close --inspect`. For other
  views write a small script of your own in the scratchpad that calls `D.look(...)`.
- Look at your pictures with the Read tool at every stage and judge them as the user would:
  silhouette, identity, material definition, colour, how desirable it is for its tier, what the old
  desk had that yours lacks. Compare with the old desk's picture. Improve what is weak before you
  finish. Technically correct is not enough; "surprise me with something exceptional".
- Standards: the desk top is at `D.TOP` (2.95) unless the design leaves furniture behind. The mouse
  keeps the reference size (`P.mouse` default; only small variations). Keyboards about 2.6 to 4.2
  studs wide. Equipment groups are named `G_...`. Light that should glow in Roblox goes in groups
  `NeonA*` / `NeonB*`, with a module-level `NEON = {"A": (r, g, b), "B": ...}`. Glass is `Glass*` /
  `G_Glass*`, with an optional module-level `GLASS` transparency. Things that shine but stay in the
  texture are `Lit*` / `G_Lit*` (screens are `G_Screen*`). A pane seen from both sides needs two faces
  (a thin prism), a game draws one side only.
- Parts that touch must overlap a little (sink a part 0.01 into what it stands on), and no two faces
  may share a plane. The inspection must report 0 pairs of surfaces in one plane, 0 back faces and 0
  pieces touching nothing (a deliberately floating part is the exception: say so).
- Give screens and keys room with `WEIGHTS`. Tier 1 has 108 texels a stud; keep at least about 60 on
  the furniture and 80 on the equipment, and move things between the two halves (`G_` or not) if one
  texture is starved.
- Painting: material told by its surface (`D.wood`, `jp.brushed`, `jp.leather`, `p.vary`, pictures),
  contact shadow and a gentle light (`D.shade`). Edge highlights faint (C72), a little stronger on
  metal only. No outlines, no heavy weathering, no noise. Lit things are painted lit and their light is
  spilt on what is near (`p.spill`): that is what makes these assets look alive. No real maker's
  names, logos or interfaces; our own marks only (`A.crown`, `A.zigzag_mark`, `A.mountain_mark`).
- `paint(p, c)` runs twice, once for each texture (`p.half` is "desk" or "gear"); a part may have been
  wholly hidden and removed, so ask with `D.part(p, ...)` / `D.has(p, ...)` where that can happen.

## Report (your final message, plain text)
Triangles per finished mesh; the inspection lines; NEON and GLASS values; typical texel density; what
you changed after judging your own pictures; what you still think is weakest; anything wrong or
missing in the shared modules.
