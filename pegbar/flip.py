# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
import bpy.utils.previews
from bpy.props import EnumProperty, IntProperty
from .common import T, active_gp, active_layer, drawing_frame_at, frame_numbers, tag_redraw
from .thumbs import LayerOperator


# ---------------------------------------------------------------------------
# Mirror
# ---------------------------------------------------------------------------

class PEGBAR_OT_flip_drawing(LayerOperator, bpy.types.Operator):
    """Mirror the current drawing horizontally around its own center"""
    bl_idname = "pegbar.flip_drawing"
    bl_label = "Mirror drawing"

    def execute(self, context):
        layer = active_layer(context)
        src = drawing_frame_at(layer, context.scene.frame_current)
        if src is None:
            self.report({"WARNING"}, T("no_draw"))
            return {"CANCELLED"}
        drawing = layer.get_frame_at(src).drawing
        pos = drawing.attributes.get("position")
        if pos is None or len(pos.data) == 0:
            return {"CANCELLED"}
        n = len(pos.data)
        buf = [0.0] * (n * 3)
        pos.data.foreach_get("vector", buf)
        xs = buf[0::3]
        center = (min(xs) + max(xs)) / 2.0
        if context.tool_settings.transform_pivot_point == "CURSOR":
            ob = active_gp(context)
            local = (ob.matrix_world @ layer.matrix_local).inverted() @ context.scene.cursor.location
            center = local.x
        for i in range(0, len(buf), 3):
            buf[i] = 2.0 * center - buf[i]
        pos.data.foreach_set("vector", buf)
        drawing.tag_positions_changed()
        tag_redraw(context)
        return {"FINISHED"}


class PEGBAR_OT_flip_view(bpy.types.Operator):
    """Mirror the canvas to check the drawing (flips the camera view; renders always come out the right way)"""
    bl_idname = "pegbar.flip_view"
    bl_label = "Mirror canvas"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        return context.scene.camera is not None

    def execute(self, context):
        cam = context.scene.camera
        cam.scale.x = -cam.scale.x
        tag_redraw(context)
        return {"FINISHED"}


_render_undo = []


@bpy.app.handlers.persistent
def _unflip_before_render(scene, *_):
    cam = scene.camera
    if cam and cam.scale.x < 0:
        cam.scale.x = -cam.scale.x
        scene["pegbar_reflip"] = True
    for gp in bpy.data.grease_pencils:
        for lay in gp.layers:
            if lay.name == "Mesa de luz" and not lay.hide:
                lay.hide = True
                _render_undo.append(lay)


@bpy.app.handlers.persistent
def _reflip_after_render(scene, *_):
    if scene.get("pegbar_reflip") and scene.camera:
        scene.camera.scale.x = -scene.camera.scale.x
        del scene["pegbar_reflip"]
    while _render_undo:
        try:
            _render_undo.pop().hide = False
        except ReferenceError:
            pass


# ---------------------------------------------------------------------------
# Flipping (flip through drawings like paper)
# ---------------------------------------------------------------------------

def flip_sequence(layer, current, mode, around):
    nums = frame_numbers(layer)
    if not nums:
        return []
    if mode == "KEYS":
        keys = [n for n in nums
                if layer.get_frame_at(n).keyframe_type in {"KEYFRAME", "EXTREME"}]
        return keys or nums
    vis = drawing_frame_at(layer, current)
    i = nums.index(vis) if vis in nums else 0
    return nums[max(0, i - around): i + around + 1]


class PEGBAR_OT_flip(LayerOperator, bpy.types.Operator):
    """Flip through drawings like paper. Esc, Enter or a click stops and goes back to where you were"""
    bl_idname = "pegbar.flip"
    bl_label = "Flip drawings"
    bl_options = {"REGISTER"}
    mode: EnumProperty(items=[("AROUND", "Around current", ""), ("KEYS", "Keys only", "")])
    around: IntProperty(name="Drawings", min=1, max=10, default=2)
    fps: IntProperty(name="Speed", min=1, max=24, default=6)

    def invoke(self, context, event):
        self.seq = flip_sequence(active_layer(context), context.scene.frame_current,
                                 self.mode, self.around)
        if len(self.seq) < 2:
            return {"CANCELLED"}
        self.origin = context.scene.frame_current
        self.index = 0
        wm = context.window_manager
        self.timer = wm.event_timer_add(1.0 / self.fps, window=context.window)
        wm.modal_handler_add(self)
        context.workspace.status_text_set(T("flip_hint"))
        return {"RUNNING_MODAL"}

    def finish(self, context):
        context.window_manager.event_timer_remove(self.timer)
        context.workspace.status_text_set(None)
        context.scene.frame_set(self.origin)
        return {"FINISHED"}

    def modal(self, context, event):
        if event.type == "TIMER":
            context.scene.frame_set(self.seq[self.index])
            self.index = (self.index + 1) % len(self.seq)
            return {"RUNNING_MODAL"}
        if event.type in {"ESC", "RET", "SPACE", "LEFTMOUSE", "RIGHTMOUSE"} and event.value == "PRESS":
            return self.finish(context)
        return {"PASS_THROUGH"}


classes = (
    PEGBAR_OT_flip_drawing,
    PEGBAR_OT_flip_view,
    PEGBAR_OT_flip,
)


def register():
    for c in classes:
        if issubclass(c, bpy.types.Panel) and "draw_header" in c.__dict__:
            c.bl_label = ""   # the translated title comes from draw_header
        bpy.utils.register_class(c)
    bpy.app.handlers.render_init.append(_unflip_before_render)
    bpy.app.handlers.render_complete.append(_reflip_after_render)
    bpy.app.handlers.render_cancel.append(_reflip_after_render)


def unregister():
    for hlist, fn in ((bpy.app.handlers.render_init, _unflip_before_render),
                      (bpy.app.handlers.render_complete, _reflip_after_render),
                      (bpy.app.handlers.render_cancel, _reflip_after_render)):
        if fn in hlist:
            hlist.remove(fn)
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
