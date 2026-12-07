"""The method draft (`jamnova_method.py`, C50) tried on the sixth-version skull and chocolate cameras: the seven
questions answered for their main components, after the fact, and checked against what was built.

Nothing is built or changed here: `camera_tiers_v6.py` is not touched. It is the worked example for
`art/references/modelling-method/findings.md`. In new work the briefs are written first.

    import camera_tiers_v6_briefs as b; print(b.check(7)); print(b.check(6))
"""
import bpy

import jamnova_method as method

B = method.brief

BRIEFS = {
    7: [
        B("Skull", "organic", material="old bone", nature="organic, rigid",
          surfaces="smooth double curvature; flat only inside the sockets",
          sharp="socket and nose rims, half-held; nothing else",
          transitions="brow, cheekbone and muzzle rise out of the one surface; no feature set on it",
          weight="heavy", technique="a drawn side profile warped onto a ball, features sunk and raised in it, one subdivision level"),
        B("Teeth", "organic", one=False, material="bone teeth", nature="organic, rigid",
          surfaces="tapered, rounded", sharp="none",
          transitions="each tooth a separate thing seated in the gum line, neighbours not touching",
          weight="normal", technique="separate tapered pieces fitted to the skull by ray casts (both skull references)"),
        B("Jaw_Lower", "organic", material="old bone", nature="organic, rigid",
          surfaces="a deep curved bar with flat-ish rising plates", sharp="none",
          transitions="bar runs into the rising plates and the chin in one sweep",
          weight="heavy", technique="one section swept along a filleted path"),
        B("Bone_Handle", "organic", material="a long bone", nature="organic, rigid",
          surfaces="a shaft swelling into two knuckles each end", sharp="none",
          transitions="shaft swells into the knuckles; not balls set on a rod",
          weight="heavy", technique="one lofted or swept form"),
        B("Spine", "organic", one=False, material="vertebrae", nature="organic, rigid",
          surfaces="rounded blocks", sharp="none", transitions="separate vertebrae seated on the skull's back",
          weight="normal", technique="separate pieces placed by ray casts"),
        B("Chassis", "casing", material="dark iron casing", nature="manufactured, rigid",
          surfaces="flat planes", sharp="all, with narrow chamfers", transitions="panels meet at seams and bolted plates",
          weight="heavy", technique="kit block; screen and battery seated in it"),
        B("Strap", "member", material="iron band", nature="manufactured, rigid",
          surfaces="a flat band bent round the skull", sharp="its two long edges",
          transitions="lies on the bone, riveted", weight="normal", technique="kit ring fitted to the skull by ray casts"),
        B("Reels", "turned", one=False, material="steel film reels", nature="manufactured, rigid",
          surfaces="flat discs with spokes", sharp="rims", transitions="flanges, spokes and hub are separate made parts",
          weight="fine", technique="kit lathe and prisms"),
        B("Mount", "member", material="iron foot plate", nature="manufactured, rigid",
          surfaces="flat", sharp="all", transitions="bolted under the chassis",
          weight="normal", technique="kit block"),
    ],
    6: [
        B("Icing", "poured", material="set white icing", nature="fluid",
          surfaces="level top, everything else curved", sharp="none",
          transitions="top rolls over a shoulder into the skirt; runs end in drops; the lip rolls under onto the cake",
          weight="normal", technique="forms.columns + forms.pour: one surface"),
        B("Swirl", "poured", material="piped cream", nature="soft, fluid",
          surfaces="curved throughout", sharp="none", transitions="one rope coiling up to a tip",
          weight="heavy", technique="one section swept up a shrinking spiral"),
        # no treatment named: a cast solid with eased edges is none of the eight (a gap in the list, noted in the findings)
        B("Chocolate", material="moulded chocolate bar", nature="manufactured, rigid",
          surfaces="flat faces, softly broken edges", sharp="none hard: moulded, so every edge is eased",
          transitions="layers stacked with a step between", weight="heavy", technique="kit blocks with two-step bevels"),
        B("Hood", "casing", material="biscuit lens hood", nature="manufactured, rigid",
          surfaces="flat flared walls", sharp="the mouth and the corners",
          transitions="flares out of the lens mount", weight="normal", technique="kit ring / loft"),
        B("Wafer_Roll", "turned", material="rolled wafer", nature="manufactured, rigid",
          surfaces="a cylinder", sharp="its two ends", transitions="stands in the icing",
          weight="heavy", technique="kit lathe"),
        B("Cherry_Stalk", "member", material="cherry stalk", nature="organic, rigid",
          surfaces="a thin curved stem", sharp="none", transitions="grows out of the cherry's dimple",
          weight="fine", technique="kit pipe"),
        B("Mount", "member", material="chocolate foot plate", nature="manufactured, rigid",
          surfaces="flat", sharp="eased", transitions="under the bar", weight="normal", technique="kit block"),
    ],
}


def check(tier):
    """Measure the built sixth-version camera against its briefs. Returns the report text."""
    objects = list(bpy.data.collections[f"JamNova_camera-tier-{tier:02d}-v6"].all_objects)
    result = method.measure(objects, BRIEFS[tier])
    return method.report(result, f"camera-tier-{tier:02d}-v6")
