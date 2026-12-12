"""C104 concept experiment, arm B: sixteen microphone concepts as quick 3D blockouts.

    Blender -b --factory-startup --python pipeline/blender/research/c104_blockouts.py -- OUT_DIR
    uv run --no-project --with pillow python pipeline/blender/research/c104_blockouts.py --sheet OUT_DIR

Research only (C104): primitives in flat colour, seen from the player's elevated view, to
compare ideas by their silhouette, masses and colour order before anything is built. Nothing
here is production geometry or uses the kit.
"""
import math
import os
import sys

TILE = 420


def build_all(round_=1):
    import bpy
    from mathutils import Vector

    mats = {}

    def mat(rgb, glow=0.0):
        key = (rgb, glow)
        if key not in mats:
            m = bpy.data.materials.new("m%d" % len(mats))
            m.use_nodes = True
            b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            b.inputs["Base Color"].default_value = (*rgb, 1)
            b.inputs["Roughness"].default_value = 0.45
            if glow:
                b.inputs["Emission Color"].default_value = (*rgb, 1)
                b.inputs["Emission Strength"].default_value = glow
            mats[key] = m
        return mats[key]

    def put(o, rgb, glow=0.0, smooth=True):
        o.data.materials.append(mat(rgb, glow))
        if smooth:
            for p in o.data.polygons:
                p.use_smooth = True
        return o

    def cyl(r, h, z, rgb, r2=None, x=0, y=0, v=32, rot=None, glow=0.0):
        bpy.ops.mesh.primitive_cone_add(vertices=v, radius1=r, radius2=r if r2 is None else r2,
                                        depth=h, location=(x, y, z + h / 2))
        o = bpy.context.object
        if rot:
            o.rotation_euler = rot
        return put(o, rgb, glow, smooth=v > 8)

    def ball(r, z, rgb, x=0, y=0, s=(1, 1, 1), glow=0.0, seg=32):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=(x, y, z))
        o = bpy.context.object
        o.scale = s
        return put(o, rgb, glow, smooth=seg > 8)

    def box(sx, sy, sz, z, rgb, x=0, y=0, rot=None, glow=0.0):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z + sz / 2))
        o = bpy.context.object
        o.scale = (sx, sy, sz)
        if rot:
            o.rotation_euler = rot
        return put(o, rgb, glow, smooth=False)

    def ring(R, r, z, rgb, x=0, y=0, rot=(0, 0, 0), glow=0.0):
        bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=(x, y, z), rotation=rot)
        return put(bpy.context.object, rgb, glow)

    # colours
    CHROME, DARK, BLACK = (0.62, 0.64, 0.68), (0.07, 0.07, 0.09), (0.02, 0.02, 0.025)
    GOLD, CREAM, RED = (0.85, 0.58, 0.16), (0.88, 0.82, 0.66), (0.72, 0.07, 0.06)
    ORANGE, CYAN, PINK = (1.0, 0.38, 0.05), (0.1, 0.8, 1.0), (1.0, 0.2, 0.6)
    PURPLE, TEAL, WHITE = (0.35, 0.12, 0.6), (0.05, 0.45, 0.45), (0.9, 0.9, 0.92)
    GRILLE = (0.38, 0.40, 0.44)
    MARBLE, VELVET, GREEN = (0.85, 0.85, 0.82), (0.45, 0.03, 0.12), (0.2, 0.85, 0.3)

    def c01():  # heavy pedestal, oversized ball head, gold collar
        cyl(0.55, 0.18, 0, DARK); cyl(0.12, 1.2, 0.18, DARK, r2=0.09)
        cyl(0.14, 0.35, 1.38, GOLD, r2=0.2); ball(0.38, 1.98, GRILLE); ring(0.3, 0.05, 1.78, GOLD)

    def c02():  # deco lozenge in shock ring on stepped base
        for i, (r, h) in enumerate([(0.62, 0.1), (0.5, 0.1), (0.38, 0.1)]):
            cyl(r, h, i * 0.1, VELVET if i == 1 else GOLD, v=8)
        cyl(0.05, 0.75, 0.3, GOLD)
        ring(0.5, 0.04, 1.6, GOLD, rot=(math.pi / 2, 0, 0))
        ball(0.32, 1.6, CHROME, s=(1, 0.6, 1.5))
        box(0.2, 0.05, 0.12, 1.15, RED, y=-0.2, glow=3)

    def c03():  # rocket
        cyl(0.6, 0.14, 0, DARK)
        for a in range(3):
            t = a * 2 * math.pi / 3 + math.pi / 2
            box(0.06, 0.45, 0.8, 0.14, RED, x=0.25 * math.cos(t), y=0.25 * math.sin(t), rot=(0, 0, t + math.pi / 2))
        cyl(0.12, 0.3, 0.14, ORANGE, r2=0.18, glow=6)
        cyl(0.3, 0.6, 0.44, CREAM); cyl(0.31, 0.08, 1.0, RED)
        cyl(0.32, 0.6, 1.08, GRILLE, r2=0.22); cyl(0.22, 0.45, 1.68, CREAM, r2=0.0)

    def c04():  # studio condenser in spider mount on a boom arm with pop disc
        cyl(0.18, 0.12, 0, BLACK); cyl(0.04, 0.9, 0.12, BLACK)
        box(0.06, 0.06, 1.1, 0.95, BLACK, rot=(0.9, 0, 0), y=-0.4)
        ring(0.32, 0.03, 1.75, BLACK, y=-0.85)
        cyl(0.17, 0.75, 1.38, GRILLE, y=-0.85); ball(0.17, 2.13, GRILLE, y=-0.85)
        ring(0.32, 0.03, 1.75, GOLD, y=-1.2, rot=(math.pi / 2, 0, 0))
        cyl(0.3, 0.02, 1.75, (0.15, 0.15, 0.18), y=-1.2, rot=(math.pi / 2, 0, 0))

    def c05():  # satellite dish
        cyl(0.45, 0.12, 0, DARK)
        for a in range(4):
            t = a * math.pi / 2
            box(0.04, 0.04, 1.0, 0.12, CHROME, x=0.15 * math.cos(t), y=0.15 * math.sin(t))
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.75, location=(0, 0.25, 1.9))
        d = bpy.context.object; d.scale = (1, 0.35, 1); put(d, WHITE)
        cyl(0.03, 0.6, 1.9, CHROME, y=-0.35, rot=(math.pi / 2, 0, 0))
        ball(0.16, 1.9, GRILLE, y=-0.62); ring(0.3, 0.025, 1.9, CYAN, y=-0.62, rot=(math.pi / 2, 0, 0), glow=4)

    def c06():  # crowned king mic on a cushion
        box(0.9, 0.9, 0.35, 0, VELVET); ball(0.08, 0.45, GOLD, x=0.42, y=-0.42)
        cyl(0.1, 0.8, 0.35, GOLD, r2=0.14)
        ball(0.36, 1.45, GRILLE)
        cyl(0.36, 0.28, 1.55, GOLD, r2=0.4, v=10)
        for a in range(5):
            t = a * 2 * math.pi / 5
            cyl(0.06, 0.25, 1.83, GOLD, x=0.36 * math.cos(t), y=0.36 * math.sin(t), r2=0.0, v=6)
        ball(0.07, 1.6, RED, y=-0.37)

    def c07():  # fifties bullet, lying on a chrome yoke
        cyl(0.5, 0.12, 0, BLACK, r2=0.45); cyl(0.05, 1.0, 0.12, CHROME)
        ring(0.32, 0.04, 1.3, CHROME, rot=(0, math.pi / 2, 0))
        ball(0.34, 1.35, CREAM, s=(1.6, 1, 1))
        ball(0.31, 1.35, GRILLE, x=-0.28, s=(0.7, 1, 1))
        ring(0.33, 0.035, 1.35, RED, rot=(0, math.pi / 2, 0), x=0.15)

    def c08():  # lighthouse: the lamp room is the capsule
        cyl(0.55, 0.2, 0, DARK, v=8)
        for i in range(4):
            cyl(0.42 - i * 0.05, 0.3, 0.2 + i * 0.3, RED if i % 2 == 0 else WHITE, r2=0.37 - i * 0.05)
        cyl(0.36, 0.06, 1.4, DARK); cyl(0.26, 0.4, 1.46, GRILLE)
        ball(0.12, 1.66, (1.0, 0.85, 0.4), glow=5); cyl(0.32, 0.25, 1.86, RED, r2=0.0)

    def c09():  # tesla coil
        cyl(0.4, 0.25, 0, DARK, v=12)
        cyl(0.16, 1.0, 0.25, (0.8, 0.45, 0.2))
        for i in range(8):
            ring(0.17, 0.02, 0.32 + i * 0.12, (0.85, 0.5, 0.2))
        ring(0.45, 0.14, 1.5, CHROME)
        ball(0.3, 1.65, GRILLE); ball(0.36, 1.65, (0.55, 0.3, 1.0), glow=2.5, s=(1, 1, 0.15))

    def c10():  # trophy
        box(0.8, 0.8, 0.25, 0, MARBLE); box(0.6, 0.6, 0.15, 0.25, BLACK)
        cyl(0.12, 0.35, 0.4, GOLD, r2=0.05)
        cyl(0.05, 0.25, 0.75, GOLD, r2=0.3)
        ring(0.25, 0.05, 1.05, GOLD, x=-0.35, rot=(math.pi / 2, 0, 0))
        ring(0.25, 0.05, 1.05, GOLD, x=0.35, rot=(math.pi / 2, 0, 0))
        ball(0.34, 1.35, GOLD, s=(1, 1, 1.15))

    def c11():  # crystal in a claw on a geode
        ball(0.5, 0.15, DARK, s=(1, 1, 0.45), seg=8)
        ball(0.5, 0.18, PURPLE, s=(0.8, 0.8, 0.35), seg=6, glow=0.8)
        cyl(0.09, 0.8, 0.3, GOLD)
        for a in range(4):
            t = a * math.pi / 2
            box(0.05, 0.05, 0.6, 1.0, GOLD, x=0.22 * math.cos(t), y=0.22 * math.sin(t), rot=(0.4 * math.sin(t), -0.4 * math.cos(t), 0))
        ball(0.34, 1.55, PURPLE, s=(1, 1, 1.5), seg=6, glow=1.2)

    def c12():  # gramophone horn mic
        box(0.8, 0.6, 0.35, 0, (0.4, 0.2, 0.08))
        cyl(0.05, 0.6, 0.35, GOLD)
        cyl(0.1, 0.9, 1.0, GOLD, r2=0.6, rot=(-1.0, 0, 0), y=-0.3)
        ball(0.25, 0.95, GRILLE)

    def c13():  # robot head
        cyl(0.4, 0.12, 0, DARK); box(0.08, 0.08, 0.9, 0.1, CHROME, rot=(0.35, 0, 0), y=0.15)
        box(0.08, 0.08, 0.7, 0.85, CHROME, rot=(-0.6, 0, 0), y=0.0)
        box(0.75, 0.6, 0.6, 1.2, (0.9, 0.55, 0.1), y=-0.25)
        box(0.55, 0.05, 0.25, 1.25, GRILLE, y=-0.56)
        ball(0.09, 1.65, CYAN, x=-0.18, y=-0.56, glow=5); ball(0.09, 1.65, CYAN, x=0.18, y=-0.56, glow=5)
        cyl(0.02, 0.3, 1.8, CHROME); ball(0.05, 2.12, RED, glow=4)

    def c14():  # capsule in a glass dome, jukebox base
        box(0.8, 0.6, 0.5, 0, (0.55, 0.08, 0.1))
        box(0.7, 0.05, 0.3, 0.08, (1.0, 0.7, 0.2), y=-0.31, glow=3)
        cyl(0.36, 0.08, 0.5, CHROME)
        ball(0.36, 0.9, (0.7, 0.9, 1.0), s=(1, 1, 1.3))
        ball(0.2, 0.95, GRILLE)

    def c15():  # modern streaming cylinder on an RGB ring base
        cyl(0.42, 0.1, 0, BLACK); ring(0.4, 0.04, 0.1, PINK, glow=5)
        cyl(0.06, 0.4, 0.1, BLACK)
        ring(0.32, 0.04, 0.95, BLACK, rot=(0, math.pi / 2, 0))
        cyl(0.24, 1.2, 0.5, BLACK)
        cyl(0.245, 0.8, 0.8, (0.6, 0.2, 1.0), glow=2.5)
        cyl(0.25, 0.15, 1.7, BLACK)

    def c16():  # levitating capsule over a ring base
        cyl(0.55, 0.15, 0, DARK); ring(0.38, 0.05, 0.18, CYAN, glow=5)
        cyl(0.08, 0.2, 0.15, CHROME)
        cyl(0.35, 0.02, 0.6, CYAN, glow=1.5, r2=0.05)
        ball(0.34, 1.35, GRILLE, s=(1, 1, 1.25)); ring(0.35, 0.05, 1.05, WHITE)
        ring(0.36, 0.04, 1.6, WHITE)


    def crown(R, z, h, rgb, n=5, jewel=RED):
        cyl(R, h * 0.45, z, rgb, r2=R * 1.05, v=24)
        for a in range(n):
            t = a * 2 * math.pi / n + math.pi / 2
            cyl(R * 0.22, h * 0.7, z + h * 0.4, rgb, x=R * math.cos(t), y=R * math.sin(t), r2=0.0, v=6)
            ball(R * 0.1, z + h * 1.12, rgb, x=R * math.cos(t), y=R * math.sin(t))
        ball(R * 0.16, z + h * 0.22, jewel, y=-R * 1.04, glow=2)

    def r01():  # sceptre: staff in a heavy base, grille orb crowned
        cyl(0.55, 0.12, 0, GOLD, r2=0.5); cyl(0.46, 0.12, 0.12, VELVET, r2=0.42)
        cyl(0.07, 1.0, 0.24, GOLD); ball(0.12, 0.7, GOLD); ball(0.1, 1.2, GOLD)
        cyl(0.1, 0.12, 1.24, GOLD, r2=0.22)
        ball(0.36, 1.68, GRILLE); crown(0.34, 1.78, 0.36, GOLD)

    def r02():  # chunky: a big crowned head on a short thick neck
        cyl(0.62, 0.16, 0, GOLD, v=12); cyl(0.52, 0.14, 0.16, VELVET, v=12)
        cyl(0.16, 0.5, 0.3, GOLD, r2=0.12); cyl(0.2, 0.14, 0.8, GOLD, r2=0.32)
        ball(0.5, 1.35, GRILLE); crown(0.48, 1.48, 0.45, GOLD)

    def r03():  # the crown is the grille cage over a lit capsule
        cyl(0.5, 0.14, 0, VELVET, r2=0.45); cyl(0.42, 0.06, 0.14, GOLD)
        cyl(0.09, 0.8, 0.2, GOLD); cyl(0.28, 0.1, 1.0, GOLD, r2=0.38)
        ball(0.3, 1.45, (1.0, 0.5, 0.6), glow=1.5)
        for a in range(8):
            t = a * math.pi / 4
            box(0.05, 0.05, 0.75, 1.08, GOLD, x=0.36 * math.cos(t), y=0.36 * math.sin(t))
        ring(0.37, 0.05, 1.12, GOLD); ring(0.37, 0.05, 1.83, GOLD)
        for a in range(8):
            t = a * math.pi / 4
            cyl(0.06, 0.22, 1.83, GOLD, x=0.37 * math.cos(t), y=0.37 * math.sin(t), r2=0.0, v=6)

    def r04():  # the rocket, fairly: its nose is the grille
        cyl(0.6, 0.14, 0, DARK)
        for a in range(3):
            t = a * 2 * math.pi / 3 + math.pi / 2
            box(0.07, 0.5, 0.75, 0.14, RED, x=0.28 * math.cos(t), y=0.28 * math.sin(t), rot=(0, 0, t + math.pi / 2))
        cyl(0.13, 0.25, 0.14, ORANGE, r2=0.19, glow=6)
        cyl(0.27, 0.7, 0.39, CREAM, r2=0.31); cyl(0.33, 0.1, 1.09, RED)
        ball(0.36, 1.45, GRILLE, s=(1, 1, 1.25)); ball(0.06, 1.92, RED, glow=3)

    def r05():  # deco, chunkier
        for i, (r, h) in enumerate([(0.7, 0.12), (0.58, 0.12), (0.44, 0.12)]):
            cyl(r, h, i * 0.12, (VELVET, GOLD, BLACK)[i], v=8)
        box(0.12, 0.12, 0.7, 0.36, GOLD)
        ring(0.58, 0.07, 1.55, GOLD, rot=(math.pi / 2, 0, 0))
        ball(0.4, 1.55, CHROME, s=(1, 0.65, 1.35))
        for z in (1.25, 1.45, 1.65, 1.85):
            cyl(0.3, 0.03, z, BLACK, y=-0.02)
        box(0.3, 0.06, 0.14, 0.2, RED, y=-0.48, glow=3)

    def r06():  # levitating orb, chunkier
        cyl(0.62, 0.2, 0, DARK, r2=0.55); ring(0.45, 0.07, 0.22, CYAN, glow=5)
        cyl(0.3, 0.12, 0.2, CHROME)
        ball(0.42, 1.25, GRILLE); ring(0.6, 0.06, 1.25, WHITE, rot=(0.35, 0, 0))
        ring(0.6, 0.03, 1.25, CYAN, rot=(-0.35, 0.3, 0), glow=4)


    def deco_base(scale=1.0):
        for i, (r, h) in enumerate([(0.72, 0.13), (0.6, 0.13), (0.46, 0.12)]):
            cyl(r * scale, h, i * 0.13, (VELVET, GOLD, BLACK)[i], v=8)
        box(0.32 * scale, 0.06, 0.13, 0.13, RED, y=-0.6 * scale, glow=3)

    def d1():  # bigger egg, ribs, the same ring
        deco_base(); box(0.13, 0.13, 0.62, 0.38, GOLD)
        ring(0.62, 0.08, 1.52, GOLD, rot=(math.pi / 2, 0, 0))
        ball(0.46, 1.52, CHROME, s=(1, 0.66, 1.25))
        for z in (1.2, 1.38, 1.56, 1.74):
            cyl(0.36, 0.045, z, BLACK, y=-0.02)

    def d2():  # taller oval ring and a sunburst crest
        deco_base(0.92); box(0.12, 0.12, 0.6, 0.38, GOLD)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.55, minor_radius=0.07, location=(0, 0, 1.6), rotation=(math.pi / 2, 0, 0))
        o = bpy.context.object; o.scale = (1, 1, 1.0); o.scale = (1.0, 1.3, 1.0); put(o, GOLD)
        ball(0.38, 1.6, CHROME, s=(1, 0.62, 1.55))
        for z in (1.2, 1.4, 1.6, 1.8, 2.0):
            cyl(0.3, 0.04, z, BLACK, y=-0.02)
        for k in range(-2, 3):
            box(0.06, 0.06, 0.35, 2.28, GOLD, x=k * 0.06, rot=(0, k * 0.35, 0))

    def d3():  # wide and low: a fat broadcast egg
        deco_base(1.08); box(0.16, 0.16, 0.42, 0.38, GOLD)
        ring(0.7, 0.09, 1.35, GOLD, rot=(math.pi / 2, 0, 0))
        ball(0.56, 1.35, CHROME, s=(1.08, 0.66, 0.95))
        for z in (1.08, 1.26, 1.44, 1.62):
            cyl(0.42, 0.05, z, BLACK, y=-0.02)

    if round_ == 3:
        return [d1, d2, d3]
    if round_ == 2:
        return [r01, r02, r03, r04, r05, r06]
    return [c01, c02, c03, c04, c05, c06, c07, c08, c09, c10, c11, c12, c13, c14, c15, c16]


LABELS3 = ["deco: bigger egg", "deco: tall with crest", "deco: wide and low"]
LABELS2 = ["sceptre orb", "crowned head", "crown cage", "rocket, grille nose", "deco, chunkier", "levitating, chunkier"]
LABELS = ["pedestal ball", "deco lozenge", "launch rocket", "studio condenser", "satellite dish",
          "crowned king", "fifties bullet", "lighthouse", "tesla coil", "trophy", "crystal claw",
          "gramophone horn", "robot head", "dome jukebox", "RGB streamer", "levitating capsule"]


def render(out, round_=1, only=None, views=None):
    import bpy
    from mathutils import Vector
    os.makedirs(out, exist_ok=True)
    concepts = build_all(round_)
    sc = bpy.context.scene
    engines = [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    sc.render.engine = next(e for e in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE") if e in engines)
    sc.render.resolution_x = sc.render.resolution_y = TILE
    sc.render.film_transparent = True
    sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w"); w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.5, 0.52, 0.55, 1)
    sc.world = w
    views = views or [(-0.55, -1.0, 0.75)]
    for i, make in enumerate(concepts):
      if only is not None and i != only:
        continue
      for vi, vd in enumerate(views):
          for o in list(bpy.data.objects):
              bpy.data.objects.remove(o)
          make()
          cam_d = bpy.data.cameras.new("cam"); cam_d.lens = 70
          cam = bpy.data.objects.new("cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
          target = Vector((0, -0.1, 1.05))
          d = Vector(vd).normalized()
          cam.location = target + d * 7.2
          cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
          sun_d = bpy.data.lights.new("sun", "SUN"); sun_d.energy = 3.5
          sun = bpy.data.objects.new("sun", sun_d); sc.collection.objects.link(sun)
          sun.rotation_euler = (0.7, 0.2, -0.6)
          sc.render.filepath = os.path.join(out, ("c%02d.png" % (i + 1)) if len(views) == 1 else ("turn-%d.png" % vi))
          bpy.ops.render.render(write_still=True)
          print("TILE", i + 1)


def sheet(out, n=16, labels=None):
    from PIL import Image, ImageDraw, ImageFont, ImageOps
    f = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 18)
    tiles = [Image.open(os.path.join(out, "c%02d.png" % (i + 1))).convert("RGBA") for i in range(n)]

    def lay(name, conv, size, band=28, bg=(118, 122, 128)):
        s = Image.new("RGB", (4 * size, ((n + 3) // 4) * (size + band)), (30, 32, 36))
        d = ImageDraw.Draw(s)
        for i, t in enumerate(tiles):
            x, y = (i % 4) * size, (i // 4) * (size + band)
            s.paste(conv(t, size, bg), (x, y))
            d.text((x + 6, y + size + 4), "%d %s" % (i + 1, (labels or LABELS)[i]), fill=(230, 230, 230), font=f)
        s.save(os.path.join(out, name))

    def colour(t, size, bg):
        b = Image.new("RGBA", t.size, bg + (255,)); b.alpha_composite(t)
        return b.convert("RGB").resize((size, size), Image.LANCZOS)

    def grey(t, size, bg):
        return ImageOps.grayscale(colour(t, size, bg)).convert("RGB")

    def silhouette(t, size, bg):
        a = t.split()[3].point(lambda v: 255 if v > 40 else 0)
        s = Image.new("RGB", t.size, (240, 240, 240)); s.paste((15, 15, 15), mask=a)
        return s.resize((size, size), Image.LANCZOS)

    lay("sheet-colour.png", colour, 300)
    lay("sheet-grey.png", grey, 300)
    lay("sheet-silhouette-128.png", silhouette, 128, band=22)
    lay("sheet-thumb-128.png", colour, 128, band=22)
    print("SHEETS", out)


if "--sheet" in sys.argv:
    o = sys.argv[sys.argv.index("--sheet") + 1]
    sheet(o, 3, LABELS3) if "--round3" in sys.argv else sheet(o, 6, LABELS2) if "--round2" in sys.argv else sheet(o)
else:
    rnd = 3 if "--round3" in sys.argv else 2 if "--round2" in sys.argv else 1
    turn = int(sys.argv[sys.argv.index("--turn") + 1]) if "--turn" in sys.argv else None
    render(sys.argv[sys.argv.index("--") + 1], rnd, turn,
           [(0, -1, 0.05), (1, 0, 0.05), (0, -0.01, 1), (-0.55, -1.0, 0.75), (0.6, 1.0, 0.8)] if turn is not None else None)
