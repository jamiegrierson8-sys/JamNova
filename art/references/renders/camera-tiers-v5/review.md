# The ten cameras, fifth version — review

Status: **no verdict of its own; treated as an unsuccessful experiment (art/REFERENCES.md)** · built 2026-12-07 · the targeted improvement pass asked for by C47 on
the fourth collection (in full: `../camera-tiers-v4/feedback-2026-12-07.md`): "Overall, the camera
collection is good, but I want a targeted improvement pass. Keep the successful designs broadly
unchanged".

Nothing here is a rule: "do not permanently update our artistic framework until we have reviewed
the results." No rule, kit default, benchmark note or lesson was changed; the smoothing and bevel
changes live in this version's own script (`pipeline/blender/builds/camera_tiers_v5.py`), not in
the kit.

The fourth collection is kept exactly as it was judged (`../camera-tiers-v4/`, its script, atlases,
exports and scene), as are the three before it. This version stands beside them as 20 new assets
with `-v5` slugs: `camera-tier-NN-v5` and `camera-stand-NN-v5`.

Captures (solid-shaded viewport, textures shown; no renders, by standing instruction). These are
**lit** viewport captures, because smoothing cannot be seen under flat lighting; the fourth
collection's own sheets were flat-lit, so colours look brighter there. In the before-and-after
sheets both versions are lit the same way, in the same scene.

- All ten on their supports, one scale: `lineup-true-scale-viewport.png` (orthographic, every tile
  framed on the same 5.6 x 5.6 x 7 stud box) and `lineup-perspective-viewport.png`.
- Fourth against fifth, one scale: `fourth-vs-fifth-true-scale-tiers-01-05-viewport.png`,
  `…-06-10-viewport.png` (the fourth collection built into the scene from its own script for the
  capture, then removed; none of its files were touched). Closer, cameras only, for the three
  redrawn tiers: `tier-05-fourth-vs-fifth-viewport.png`, `tier-07-…`, `tier-10-…`.
- Each tier: `tier-NN-inspection-viewport.png` — front, back, the camera alone from its show side
  and from its far side, the support alone (each framed on its own, so not to one scale).

## What changed, against each line of the feedback

**"Water: Replace this entirely with a Toxic Reactor camera."** Tier 5 is new, camera and support.
A dark steel body on a hazard-yellow skid band, bolted reinforced panels on both sides, a tall
containment chamber of lit green fluid on the show side between flanged collars and tie rods (ooze
dripping under it), two smaller chambers on the far side, a bolted core flange under a glass dome
and a yellow roll bar, two vent stacks, three copper pipes with yellow joints, a valve wheel and
bolted hatch behind, a bolted lens port with a lit ring. Painted: a gauge readout and hazard
stripes; a trefoil on the far side. The support is a reactor pedestal: a hazard-rimmed base on four
outriggers, a bolted drum, a glass column of fluid, three steel pillars, copper pipes, a leaking
waste barrel. The glass is a see-through material of its own (my reading; see below).

**"Skull: … Model an actual smooth, three-dimensional skull … Build the camera around this form."**
Tier 7's camera is new. The skull is the housing: a smooth cranium (a shaped sphere, no hard edge
on it), eye sockets and nose cut into it with a purple light deep in each socket, brow ridges,
cheekbones, an upper jaw with fangs and a hinged lower jaw. The lens comes out of the open mouth.
The camera is fitted round it: an iron chassis it sits in (with the painted monitor), a riveted
iron strap over the crown carrying the magazine and two reels, a bone handle, a spine down the
back, an eyepiece. The bone tripod is kept, with thicker bones.

**"Inferno: … considerably more extravagant …"** Tier 10 is redrawn, camera and support. Rock
plates two layers deep over the lava core; a stepped three-tier volcano at the back with lava
standing on each ledge and running down its faces; two lava channels along the top between rock
kerbs that pour over the brow onto a back-lit lens collar; a magazine of two rock strata with lava
in the seam; larger ember reels; two long smooth curved horns with burning tips on hexagonal
roots; a crown of eight shards and layered rock doors on a larger matte box; a porthole onto the
molten core and the flame meter on the show side; more crystals on the far side; a larger magma
canister. The crag: two strata with lava in the seam, a rim and pool that spill down both steps, a
cone between two rock collars with lava on six faces, three claws two layers deep, three pairs of
spires, larger crystals.

**Smoothing ("too many curved surfaces feel unnecessarily faceted").** The kit shades a turned part
round only when its facets meet at under 40 degrees, so an eight-sided barrel was drawn faceted.
In this script turned parts are drawn finer (8 to 12 sides, 10 to 14, 12 to 16), knobs and tubes
have at least 12 to 14 sides, and organic pieces (balls, bones, the skull, horns, cream, domes) are
marked so no edge on them is hard. Lenses, barrels, columns, wheels, pipes and rounded housings
now shade round.

**"Preserve sharp edges and intentional hard-surface transitions."** Kept faceted on purpose: tier
4's octagonal lens housing, hexagonal bolts and hubs, crystals, rock, tier 9's armour and hex
pads, tier 8's lacquered box. Creases along a turned profile stay hard.

**"Slightly softer bevels where components currently feel excessively rigid."** On tiers 1, 2, 3
and 6 only (the plastic, metal-bodied and confection tiers), boxes get rounded plan corners and a
two-step, smooth-shaded bevel in place of a single flat chamfer. The other tiers keep single hard
chamfers, a quarter wider than before. Which tiers get the softer bevel is my reading.

**Thickness ("tripod legs, handles, lens housings, support mechanisms and decorative
components").** Tripod leg sections are about 1.4 times as thick and feet 1.3 times; every thin
tube is at least a third thicker. By tier: 1 lens barrel, column, crown, grip, leg locks; 2
column, collars, crank, grip, locks; 3 rails, clamps, feet; 4 display arm, stabiliser ring and
struts; 6 wafer roll, stalk, sprinkles, legs and bands, a larger doughnut; 7 bones, chain, lantern
bars, claws, spikes; 8 crank, grip, pennant rod, crossbar, wheel spokes and grip; 9 aerials,
rails, flags. The seven kept cameras are within 0.04 studs of the fourth collection's in every direction; their
supports are the same height and up to 0.09 studs wider from thicker feet, except tier 6's, which
is 0.19 wider (the larger doughnut).

**"Additional purposeful geometric detail" and "higher-tier cameras … increasingly sophisticated,
extravagant".** Done on the three redrawn tiers (bolts, flanges, tie rods, rivets, a strap, studs,
kerbs, strata). Not done on tiers 8 and 9: see weaknesses.

**"Maintain strong colour hierarchy and material separation."** Nine atlases are the same pictures
as the fourth collection's. Tier 5's is new: dark steel and panel steel as the mass, hazard yellow
as the accent, lit green only on fluid, copper only on pipes.

## The assets (read from Blender; sizes in studs, long x wide x tall; triangles evaluated, fourth collection in brackets)

| Tier | Camera size | Camera triangles | Support size | Support triangles | Height on its support |
|---|---|---|---|---|---|
| 1 Starter | 1.08 x 1.69 x 1.07 | 2,916 (2,710) | 1.44 x 1.62 x 1.47 | 1,090 (790) | 2.54 |
| 2 Digital | 1.22 x 1.67 x 1.19 | 3,938 (3,474) | 1.60 x 1.80 x 1.60 | 1,726 (1,242) | 2.79 |
| 3 Instant | 1.75 x 1.60 x 1.77 | 2,680 (2,268) | 1.73 x 1.94 x 1.82 | 1,286 (1,014) | 3.57 |
| 4 Futuristic | 2.56 x 1.33 x 1.68 | 2,310 (2,310) | 1.76 x 1.94 x 2.13 | 1,060 (996) | 3.81 |
| 5 Toxic Reactor | 2.49 x 1.86 x 2.09 | 8,036 (3,986) | 1.84 x 1.84 x 2.27 | 3,756 (1,786) | 4.36 |
| 6 Chocolate | 2.52 x 1.51 x 2.05 | 4,866 (4,222) | 1.84 x 1.96 x 2.48 | 2,360 (1,800) | 4.52 |
| 7 Skull | 2.50 x 1.64 x 2.64 | 9,128 (4,542) | 2.22 x 2.51 x 2.74 | 3,072 (1,792) | 5.37 |
| 8 Royal | 2.79 x 1.73 x 2.68 | 6,930 (5,410) | 1.92 x 1.92 x 3.00 | 1,980 (1,692) | 5.37 |
| 9 Cyber | 3.68 x 2.14 x 2.65 | 5,330 (4,750) | 2.83 x 3.05 x 3.27 | 1,966 (1,594) | 5.92 |
| 10 Inferno | 4.60 x 2.66 x 2.97 | 7,770 (4,792) | 3.58 x 3.62 x 3.53 | 1,826 (916) | 6.51 |

Total 74,026 triangles (cameras 53,904, supports 20,122); the fourth collection was 52,086
(cameras 38,464, supports 13,622).

## Checks

- Near-coplanar faces (z-fighting), each asset at the origin and each camera on its support: 0.
  The first run found about a dozen cases (reactor skid and port, barrel ooze, fluid dome, tier 8 crank grip,
  tier 9 rail seats, inferno horn tips, channels and spills); each was moved or resized and the
  check re-run.
- Floating parts, each asset alone: 0. The first run found the inferno's six rock doors and a claw
  plate short of what they sit on; both were seated. Cameras 6, 7 and 8 rest on their supports face
  to face, by design, as in the fourth collection.
- Export: all 20 passed `scripts/check_glb.py` against the raw export (plane buckets matched,
  vertex normals kept; e.g. tier 10 camera: largest normal drift 0.03 degrees).
- The kit's audit figures are in the gate output; on the soft-bevel tiers its bevel share sits
  above the hard-surface band, as expected of a deliberate softer bevel.

## Weaknesses

1. **Triangles are up by 42 per cent** (52,086 to 74,026). The finer turned parts and two-step
   bevels cost most of it; the three redrawn cameras are the heaviest (skull 9,128, reactor 8,036,
   inferno 7,770). Nothing was trimmed.
2. **Tiers 8 and 9 got smoothing and thickness only.** No new detail was added to them, so beside
   the redrawn 7 and 10 they may now read as the plainer two of the top five. The line asking for
   the higher tiers to feel increasingly extravagant is only met by 5, 7 and 10.
3. **The reactor may out-rank tier 6.** It is busier and heavier than the chocolate camera above
   it, which could disturb the progression.
4. **The skull is stylised, not anatomical.** The upper jaw is a rounded block, the lens fills the
   mouth so most of the teeth are hidden from straight ahead, the eye lights are plain balls, and
   the cranium's outline shows slight facets close up (18 sides).
5. **Inferno's lava channels are partly hidden** from the show side by their kerbs and the reels;
   they read best from above. The crag's claws are still flat-sided slabs. The camera also grew
   (4.22 to 4.60 studs long, 2.17 to 2.66 wide over the horns), so some of its presence is size.
6. **The differences on tiers 1 to 4, 6, 8 and 9 are subtle at lineup size.** That is the brief
   ("broadly unchanged"), but it means the smoothing has to be judged in the inspection sheets.
7. **Tier 4's octagonal lens housing is still faceted**, deliberately; it may still read as one of
   the "unnecessarily faceted" surfaces.
8. **Tripod legs on tiers 1 and 2 are still the thinnest parts of the set**, though thicker.

## Readings (mine, not confirmed)

- "Targeted improvement pass" as a fifth version with `-v5` slugs beside the fourth, not edits to
  the fourth.
- Softer two-step bevels on tiers 1, 2, 3 and 6 only.
- The reactor's glass as a separate see-through material (`Tank_Glass`), which Roblox will need
  set as transparent by hand.
- The skull keeps tier 7's bone tripod; "Skull" was read as the camera.

## Not checked

- Nothing was opened in Roblox Studio: smoothing there depends on the exported normals (kept, and
  checked against the raw export), and the reactor's glass is untested there.
- No renders; viewport captures only.
- Collision, in-game scale against a character, and how the atlases look under Roblox lighting.
