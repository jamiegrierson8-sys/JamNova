# Creator house: the brief every parallel builder works to

One builder makes ONE asset (or one small set) in its own files, on shared modules that were
proven first. The lead (the main session) designs the collection, starts the builders, judges
all their work side by side, sends weak work back, and does everything that touches Git or
Roblox. This file is the standing part of a builder's brief; the builder's own message names
its asset and its design.

## Rules

- Work only in the worktree your brief names (cd there in every command). Builders are started
  as the `asset-builder` agent (`.claude/agents/asset-builder.md`), fresh, never as forks of the
  lead. Create and edit ONLY your own files, named in your message (usually
  `pipeline/blender/builds/<name>.py` and `<name>_art.py`). Never edit a shared module
  (`props_v1.py`, `props_run.py`, `props_artlib.py`, `soft_v1.py`, `cut_v1.py`, anything
  `desk_*`, `pc_*`, `camera_*`, `jamnova_*`), another builder's files, tests, documents or
  memory. If a shared module is wrong or lacks something, work round it in your own file and
  say so in your report.
- No git command that changes anything. No Roblox, no uploads, no sub-agents. Background
  Blender only (`-b --factory-startup`); never the user's own Blender.
- No real maker's names, logos or interfaces. No photorealism, no noise, no indiscriminate wear.
- Other builders share the machine: iterate with `--source` and `--fast`; one full run at the end.

## Read first

1. `bin/jamnova context <family>`: the asset contract, an API card of every helper (signature,
   first docstring line, line number), your family's standards (from `STANDARDS.md`) and the
   worked examples. It replaces printing the shared modules: read one function by its line
   number when a signature is not enough.
2. ONE worked example in full, both files: the first the card lists for your family, or the
   one your brief names (`chair_t01.py` for furniture with a cushion and `WITH`, `food_apple.py`
   for a cuttable). The desk and PC of your tier are the look you are matching: look at their
   pictures; open their scripts only for a specific technique.
3. Upholstery in earnest (bucket seats, bolsters, piping, stitches): `soft_v1.py` is in the
   card; the two gaming chairs that proved it are `pipeline/blender/builds/chair_v3.py` and
   `chair_v4.py` (read only; references, not modules).

## Commands (from the worktree root)

- `bin/jamnova build <name> [flags]` runs the art script when it changed, builds in background
  Blender (log in `assets/generated/build-logs/<name>.log`) and prints only triangles, time,
  inspection findings and the export. An up-to-date build is skipped (`--force` to insist).
  - `--source` the unpainted parts in studio light, then stop (seconds: use it to get the form right)
  - `--fast` painted at half size
  - `--open` a sheet with moving parts open; `--cut` a cuttable's sheets; `--studio` a sheet in studio light
  - `--with` a sheet beside the approved assets it is used with (module-level `WITH`, `VIEWS_WITH`)
  - `--inspect` the inspection and the export (GLB and manifest)
- Pictures: `assets/generated/props-run/<slug>*.png`. LOOK at them (Read tool) at every stage.
- Underneath (only if the tool is unavailable): `/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python pipeline/blender/builds/props_run.py -- <name> [flags]`;
  art: `cd pipeline/blender/builds && uv run -q <name>_art.py`.

## What a module looks like

```python
import sys
import props_v1 as H
from props_v1 import UP, FA, FF, FX, FK, Frame, box, chamfer, jp, kit, lathe, prism, rect, ring, soft, v1
MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "chairs", "chair-tier-04-v1", "CHAIR04", 5.4
X0, X1 = H.X[0], H.X[1]            # free atlas cells, coloured in your _art.py; shared cells: H.BLACK GRAPHITE GUNMETAL STEEL ALU WHITE RUBBER DARK GOLD PINE OAK WALNUT BEIGE FELT
def make():
    c = H.Asset(MOD)
    c.add("Group", c.t(H.STEEL, 0.35, 0.90), solid, another_solid)      # c.t: a cell, toned by height
    c.soft("Cushion", paint, soft.cushion(...))                          # a Surface (upholstery)
    return c.done()
def paint(p, c): ...
```

Solids (all in studs, z up): `box(x0, x1, y0, y1, z0, z1, c=plan corner cut, e=edge fold)`,
`prism(frame, outline, d0, d1)`, `kit.loft(frame, [(outline, d), ...])` (equal point counts),
`lathe(frame, cx, cy, [(radius, d), ...], sides=, soft=)`, `ring(frame, outer, inner, d0, d1)`
(a plate with a hole; pair the outlines with `H.by_angle(outline, n)`), `v1.rod(a, b, r, sides=)`,
`v1.tube`, `chamfer(bm, width=)`, outlines `rect(cx, cy, w, h)`, `kit.rrect(cx, cy, w, h, r, segs)`,
`kit.ngon(cx, cy, r, sides)`, `H.cutrect`. Frames: `UP` p(x, y, z); `FA` p(x, z, depth to -Y);
`FF` p(-x, z, depth to +Y); `FX` p(y, z, depth to +X); `FK` p(-y, z, depth to -X);
`Frame(origin, normal, up=)` for any other plane. `H.Body` (`c.body(...)`) cuts seats and
slots into a solid (`.seat`, `.line`), as the desks and cameras do.

Painting (`p` is a `jamnova_paint.Painter`; every texel knows its place `p.P`, normal `p.N`,
part): masks `H.part(p, "Name*", ...)`, `p.facing(dir, cos)`; material `H.wood`, `jp.leather`,
`jp.brushed`, `jp.seam`, `jp.ribs`, `jp.noise`, `p.vary`, `soft.weave`, `soft.twill`,
`soft.hide`, `soft.stitches`; direct colour `p.colour[mask] = rgb array`; pictures
`c.picture(stage, group, frame, cx, cy, w, h, "name")` laid by `H.jobs(p, c, "colour" | "lit")`;
then light and shadow ONCE with `H.shade(p, occlusion=0.75, light=0.22, edge=0.10)` (edges faint;
a little more on metal with `p.edges(width, amount, mask=)`); then what is lit:
`lit = H.lit(p); p.colour[lit] = p.base[lit]; H.jobs(p, c, "lit")` and its light spilt on what is
near with `p.spill(source_mask, rgb, radius=, amount=, onto=mask)`. Order matters: colour,
then shade, then lit and spill.

Names: `Neon<K>*` leaves as its own mesh for Roblox's Neon material (declare
`NEON = {"A": (r, g, b)}`; keep neon parts simple, they carry no texture); `*Glass*` leaves as
glass (`GLASS = 0.5`); `Lit*`, `Screen*` stay in the mesh, painted lit; `MOVING` entries leave
as their own meshes with a hinge or a shift (see `props_v1`); `ATTACH` points go to the manifest.

## Standards every asset meets

- Parts that touch overlap by about 0.01; no two faces share a plane. The inspection must
  report **0 pairs of surfaces in one plane, 0 back faces, 0 pieces touching nothing** (a part
  meant to float is declared with `FLOATING = n` and named in your report).
- Under 20,000 triangles a mesh, and no more than the asset needs: a chair or stand 3,000 to
  12,000; an appliance 4,000 to 14,000. Spend them on the silhouette and on what is looked at.
- Texture 1024 (the default) unless your message says otherwise; at least about 60 texels a
  stud on what is looked at (the inspection prints it); give faces, screens and fabric room
  with `WEIGHTS`.
- A pane seen from both sides needs two faces. A thin sheet is a thin prism, never one face.
- It must read at a glance from 30 studs: a clear silhouette, two or three materials told
  apart by value and colour, one idea a player remembers. Then reward a close look.

## Sets (counter collections, kits): what the first three taught

- A set is one module whose `MOVING` holds an entry with `place=(x, y, z)` for each module of the set; draw the modules
  in a strip 6 studs apart or more (occlusion reaches far). The installer gives each its own Model in Roblox with its
  pivot on `place`. **The main mesh is a module too** (called `Main` in Roblox): its placement point is under its
  middle at y = 0, z = 0, so keep the main mesh small and self-contained (the peg rail of counter set 1).
- The inspection judges a set with the tolerance of a 12-stud asset (0.008), so the usual small steps work.
- One 1024 texture has to cover the whole set: weight tops and fronts (`WEIGHTS` by wildcard), split a part where only
  one face shows, and paint hidden sides plainly. Tops and fronts at about 60 texels a stud is the aim; a typical
  figure of 20 to 30 for the whole set is accepted.
- Judge each module alone with `H.look(..., only=[...])` or a scratch script; the standard sheet frames the whole strip.
  Do not set `RADIUS` on a set.
- `ATTACH` is per asset; the installer puts each attach point on the module nearest to it in x.
- A cell named `GLOW` switches on the glow texture; `Lit*` matches only at the start of a part's name; `c.t` tones over
  the whole asset's `HEIGHT` (use `kit.tone` over a module's own height).
- Hidden faces are trimmed with moving parts **open**: a fixed part that a door only covers when shut keeps its faces,
  but a part of the body buried by the open door comes out holed when shut. Put hinge barrels on the door.
- Counter modules (STANDARDS): Straight 4.0, Drawers 4.0, Sink 4.0, Prep 4.0, Corner 2.6 x 2.6 (placement point is the
  wall corner; the second wall is on its left, asset -x), End 1.3; worktop at 3.2; depth 2.6; the island 8.0 x 3.6.
  Use an even count of wall tiles per module so a pattern carries across joins.

## Judge your own work before you report

Look at your pictures as the user would (the questions in `art/GUIDE.md`): silhouette,
identity, material definition, colour, how desirable it is FOR ITS TIER, how it sits beside
the approved asset it goes with (`--with`). Is it better than "technically correct"? The user
asked for "fewer exceptional, commercially usable assets" over a rushed backlog, and to be
surprised. Improve what is weak, then run once in full with `--inspect --with` (plus `--open`
or `--cut` where they apply).

## Report (your final message, plain text, short)

Triangles per finished mesh; the inspection lines; NEON, GLASS, MOVING and ATTACH values;
typical texel density; the design in two sentences; what you changed after judging your
pictures; what you still think is weakest; anything wrong or missing in the shared modules.
