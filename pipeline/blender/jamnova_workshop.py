"""JamNova workshop: a scene of our own for the work Blender only does inside a scene.

Blender applies a modifier, runs an operator or exports a file only inside a scene. Done in
the scene on screen, that work would change what is selected and active there, add and remove
objects, and switch the render engine. So jamnova_organic, jamnova_bake and jamnova_paint do it in a temporary
scene, which is removed afterwards. It needs no particular context, so it behaves the same in
background Blender, in the interface, and when called from a timer.

    with Workshop(ob) as shop:
        mesh = shop.evaluated(ob)       `ob`'s mesh with its modifiers applied (a new mesh)
        shop.run(fn, ob)                call fn, which runs operators, with `ob` active
        shop.run(fn, ob, edit=True)     the same in edit mode with everything selected
        shop.show(fn)                   call fn with a window showing this scene

Objects are only linked into the workshop: they stay in whatever collections they were in. An
object that was in none is in none again afterwards, and is the caller's to place or remove.
Tests: pipeline/blender/tests/test_bake.py, "the scene in front of the user is left alone".
"""
import bpy


class Workshop:
    def __init__(self, *objects):
        self.scene = bpy.data.scenes.new("_jn_workshop")
        self.layer = self.scene.view_layers[0]
        for ob in objects:
            self.add(ob)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        bpy.data.scenes.remove(self.scene)
        return False

    def add(self, ob):
        if ob.name not in self.scene.collection.objects:
            self.scene.collection.objects.link(ob)
        return ob

    def evaluated(self, ob):
        """A new mesh: `ob` with its modifiers applied."""
        self.add(ob)
        self.layer.update()
        graph = self.layer.depsgraph
        return bpy.data.meshes.new_from_object(ob.evaluated_get(graph), preserve_all_data_layers=True, depsgraph=graph)

    def run(self, fn, active, selected=None, edit=False):
        """Call `fn` with `active` the active object and `selected` (default: just it) selected.
        Operators accept the scene they are handed, so the window keeps showing the user's scene
        and nothing there changes. `edit` runs `fn` in edit mode with everything selected."""
        selected = list(selected) if selected is not None else [active]
        context = dict(scene=self.scene, view_layer=self.layer, active_object=active, object=active,
                       selected_objects=selected, selected_editable_objects=selected)
        # An object remembers the selection it last had in any scene, and a view layer that
        # makes its entry for the object afterwards starts it out with that: an object new to
        # the user's scene would turn up selected there. So the selection each object has in
        # every other scene is read first (which makes those entries now) and put back after,
        # and nothing is left selected here for scenes the object joins later.
        elsewhere = self._selection_elsewhere(selected)
        try:
            with bpy.context.temp_override(**context):
                for ob in self.scene.objects:
                    ob.select_set(ob in selected)
                self.layer.objects.active = active
                try:
                    if not edit:
                        return fn()
                    bpy.ops.object.mode_set(mode="EDIT")
                    try:
                        # Edit-mode operators ask the window which object is being edited, and
                        # the window is showing the user's scene, so they are told outright.
                        with bpy.context.temp_override(edit_object=active, **context):
                            bpy.ops.mesh.select_all(action="SELECT")
                            return fn()
                    finally:
                        bpy.ops.object.mode_set(mode="OBJECT")
                finally:
                    for ob in self.scene.objects:
                        ob.select_set(False)
        finally:
            for name, scene, layer, was in elsewhere:
                ob = bpy.data.objects.get(name)                    # an operator may have removed it (join does)
                if ob is not None:
                    with bpy.context.temp_override(scene=scene, view_layer=layer):
                        if ob.select_get() != was:
                            ob.select_set(was)

    def _selection_elsewhere(self, objects):
        state = []
        for ob in objects:
            for scene in ob.users_scene:
                if scene != self.scene:
                    for layer in scene.view_layers:
                        with bpy.context.temp_override(scene=scene, view_layer=layer):
                            state.append((ob.name, scene, layer, ob.select_get()))
        return state

    def show(self, fn):
        """Call `fn` with a window showing this scene, then put the window back as it was. For
        the glTF exporter, which ignores the scene it is handed and takes the window's (it
        assigns `window.scene` itself); run under `run` it crashes Blender."""
        window = bpy.context.window or next(iter(bpy.context.window_manager.windows), None)
        if window is None:
            raise RuntimeError("Blender has no window to work in")
        scene, layer = window.scene, window.view_layer
        # A 3D view looking through a camera drops out of it when its window changes scene,
        # and does not go back by itself.
        views = []
        for area in window.screen.areas:
            space = area.spaces.active
            if space is not None and space.type == "VIEW_3D":
                regions = [r for r in (space.region_3d, *space.region_quadviews) if r is not None]
                views.append((space, space.camera, [(r, r.view_perspective) for r in regions]))
        window.scene = self.scene
        try:
            with bpy.context.temp_override(window=window):
                return fn()
        finally:
            window.scene = scene
            window.view_layer = layer
            for space, camera, regions in views:
                space.camera = camera
                for region, perspective in regions:
                    region.view_perspective = perspective
