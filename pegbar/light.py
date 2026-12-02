# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
import bpy.utils.previews
from .common import P, T, active_gp, copy_drawing, drawing_frame_at, tag_redraw
from .thumbs import LayerOperator


# ---------------------------------------------------------------------------
# Light table
# ---------------------------------------------------------------------------

LIGHT_LAYER = "Mesa de luz"


LIGHT_FRAME = -100000   # a key far before the scene, so the reference holds on every frame


def _light_layers():
    out = []
    for gp in bpy.data.grease_pencils:
        for lay in gp.layers:
            if lay.name == LIGHT_LAYER:
                out.append(lay)
    return out


class PEGBAR_OT_light_toggle(bpy.types.Operator):
    """Light table: fade every other layer and object so the drawing you are working on stands out"""
    bl_idname = "pegbar.light_toggle"
    bl_label = "Light table"

    def execute(self, context):
        pr = P()
        state = None
        for area in context.screen.areas if context.screen else []:
            if area.type == "VIEW_3D":
                ov = area.spaces.active.overlay
                if state is None:
                    state = not ov.use_gpencil_fade_layers
                ov.use_gpencil_fade_layers = state
                ov.use_gpencil_fade_objects = state
                ov.gpencil_fade_layer = pr.light_opacity
                ov.gpencil_fade_objects = pr.light_opacity
        return {"FINISHED"}


def _light_opacity_update(self, context):
    for win in context.window_manager.windows:
        for area in win.screen.areas:
            if area.type == "VIEW_3D":
                ov = area.spaces.active.overlay
                ov.gpencil_fade_layer = self.light_opacity
                ov.gpencil_fade_objects = self.light_opacity


class PEGBAR_OT_light_pin(LayerOperator, bpy.types.Operator):
    """Put a copy of the current drawing on the light table: it stays visible on every frame, tinted blue, and never shows up in renders"""
    bl_idname = "pegbar.light_pin"
    bl_label = "Pin to light table"

    def execute(self, context):
        ob = active_gp(context)
        src_layer = ob.data.layers.active
        src = drawing_frame_at(src_layer, context.scene.frame_current)
        if src is None or src_layer.name == LIGHT_LAYER:
            self.report({"WARNING"}, T("no_draw"))
            return {"CANCELLED"}
        gp = ob.data
        light = None
        for lay in gp.layers:
            if lay.name == LIGHT_LAYER:
                light = lay
        if light is None:
            light = gp.layers.new(LIGHT_LAYER)
            try:
                gp.layers.move_bottom(light)
            except Exception:
                pass
        light.lock = False
        fr = light.get_frame_at(LIGHT_FRAME) or light.frames.new(LIGHT_FRAME)
        for n in [f.frame_number for f in light.frames if f.frame_number != LIGHT_FRAME]:
            light.frames.remove(n)
        copy_drawing(src_layer.get_frame_at(src).drawing, fr.drawing)
        light.tint_color = (0.2, 0.45, 1.0)
        light.tint_factor = 0.8
        light.opacity = 0.35
        light.lock = True
        gp.layers.active = src_layer
        tag_redraw(context)
        return {"FINISHED"}


class PEGBAR_OT_light_clear(bpy.types.Operator):
    """Remove the drawing pinned on the light table"""
    bl_idname = "pegbar.light_clear"
    bl_label = "Clear light table"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None

    def execute(self, context):
        gp = active_gp(context).data
        for lay in list(gp.layers):
            if lay.name == LIGHT_LAYER:
                gp.layers.remove(lay)
        tag_redraw(context)
        return {"FINISHED"}


def _hide_for_render(scene):
    """Things that must never appear in a render: light table, flipped camera. Returns an undo list."""
    undo = []
    for lay in _light_layers():
        undo.append(("hide", lay, lay.hide))
        lay.hide = True
    cam = scene.camera
    if cam and cam.scale.x < 0:
        cam.scale.x = -cam.scale.x
        undo.append(("flip", cam, None))
    return undo


def _restore_after_render(undo):
    for kind, item, value in undo:
        try:
            if kind == "hide":
                item.hide = value
            elif kind == "flip":
                item.scale.x = -item.scale.x
        except ReferenceError:
            pass


classes = (
    PEGBAR_OT_light_toggle,
    PEGBAR_OT_light_pin,
    PEGBAR_OT_light_clear,
)


def register():
    for c in classes:
        if issubclass(c, bpy.types.Panel) and "draw_header" in c.__dict__:
            c.bl_label = ""   # the translated title comes from draw_header
        bpy.utils.register_class(c)


def unregister():
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
