# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
import bpy.utils.previews
from bpy.props import IntProperty
from .common import active_gp, active_layer, drawing_frame_at, frame_numbers, shift_after, tag_redraw
from .onion import ensure_onion_colors


# ---------------------------------------------------------------------------
# X-sheet (all layers) and layer navigation
# ---------------------------------------------------------------------------

class PEGBAR_OT_cell(bpy.types.Operator):
    """Go to this frame on this layer"""
    bl_idname = "pegbar.cell"
    bl_label = "Go to cell"
    layer: bpy.props.StringProperty()
    frame: IntProperty()

    def execute(self, context):
        ob = active_gp(context)
        if ob is not None:
            lay = ob.data.layers.get(self.layer) if hasattr(ob.data.layers, "get") else None
            if lay is None:
                for l in ob.data.layers:
                    if l.name == self.layer:
                        lay = l
            if lay is not None:
                ob.data.layers.active = lay
        context.scene.frame_set(self.frame)
        return {"FINISHED"}


class PEGBAR_OT_layer_step(bpy.types.Operator):
    """Previous / next layer (column)"""
    bl_idname = "pegbar.layer_step"
    bl_label = "Previous / next layer"
    bl_options = {"REGISTER"}
    direction: IntProperty(default=1)

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None

    def execute(self, context):
        gp = active_gp(context).data
        layers = list(gp.layers)
        if not layers:
            return {"CANCELLED"}
        cur = gp.layers.active
        i = layers.index(cur) if cur in layers else 0
        # columns run top layer -> bottom layer, so "next column" goes down the stack
        gp.layers.active = layers[max(0, min(len(layers) - 1, i - self.direction))]
        tag_redraw(context)
        return {"FINISHED"}


class PEGBAR_OT_onion_toggle(bpy.types.Operator):
    """Turn onion skin on / off"""
    bl_idname = "pegbar.onion_toggle"
    bl_label = "Toggle onion skin"

    def execute(self, context):
        state = None
        for area in context.screen.areas if context.screen else []:
            if area.type == "VIEW_3D":
                ov = area.spaces.active.overlay
                if state is None:
                    state = not ov.use_gpencil_onion_skin
                ov.use_gpencil_onion_skin = state
        ob = active_gp(context)
        if state and ob is not None:
            ensure_onion_colors(ob.data)
            for layer in ob.data.layers:
                layer.use_onion_skinning = True
        return {"FINISHED"}


def _all_layers(context):
    ob = active_gp(context)
    return list(ob.data.layers) if ob else []


class PEGBAR_OT_frame_all(bpy.types.Operator):
    """Insert or remove one frame at the current frame in every layer (like the X-sheet of Toon Boom / TVPaint)"""
    bl_idname = "pegbar.frame_all"
    bl_label = "Insert / remove frame in all layers"
    bl_options = {"REGISTER", "UNDO"}
    delta: IntProperty(default=1)

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None

    def execute(self, context):
        cur = context.scene.frame_current
        for layer in _all_layers(context):
            nums = frame_numbers(layer)
            if self.delta > 0:
                shift_after(layer, cur, 1)
            else:
                if cur in nums and (cur + 1) in nums:
                    layer.frames.remove(cur)       # the drawing only lasted this frame
                    shift_after(layer, cur, -1)
                elif cur in nums or any(n < cur for n in nums):
                    shift_after(layer, cur, -1)
        return {"FINISHED"}


class PEGBAR_OT_move_drawing(bpy.types.Operator):
    """Move the current drawing one frame earlier or later, without touching the others"""
    bl_idname = "pegbar.move_drawing"
    bl_label = "Move drawing"
    bl_options = {"REGISTER", "UNDO"}
    delta: IntProperty(default=1)

    @classmethod
    def poll(cls, context):
        return active_layer(context) is not None

    def execute(self, context):
        layer = active_layer(context)
        src = drawing_frame_at(layer, context.scene.frame_current)
        if src is None:
            return {"CANCELLED"}
        dst = src + self.delta
        nums = frame_numbers(layer)
        if dst in nums or dst < context.scene.frame_start - 1000:
            return {"CANCELLED"}
        layer.frames.move(src, dst)
        context.scene.frame_set(dst)
        return {"FINISHED"}


classes = (
    PEGBAR_OT_cell,
    PEGBAR_OT_layer_step,
    PEGBAR_OT_onion_toggle,
    PEGBAR_OT_frame_all,
    PEGBAR_OT_move_drawing,
)


def register():
    for c in classes:
        if issubclass(c, bpy.types.Panel) and "draw_header" in c.__dict__:
            c.bl_label = ""   # the translated title comes from draw_header
        bpy.utils.register_class(c)


def unregister():
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
