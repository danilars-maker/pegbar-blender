# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
import bpy.utils.previews
from bpy.props import EnumProperty, IntProperty, BoolProperty
from .common import LIB_LIMIT, P, T, active_layer, clipboard_drawing, copy_drawing, drawing_frame_at, frame_numbers, remap_frames, shift_after, tag_redraw
from .thumbs import LayerOperator
from .timing import hold_of


# ---------------------------------------------------------------------------
# Drawings: new, duplicate, cut, copy, paste, delete
# ---------------------------------------------------------------------------

def _insert_slot(context, layer):
    """Return a frame where a new drawing can go, rippling later drawings."""
    cur = context.scene.frame_current
    nums = frame_numbers(layer)
    if cur not in nums:
        return cur
    shift_after(layer, cur, 1)
    return cur + 1


class PEGBAR_OT_new_drawing(LayerOperator, bpy.types.Operator):
    """New blank drawing. If there is already a drawing on this frame, the new one goes right after it and the following drawings move forward"""
    bl_idname = "pegbar.new_drawing"
    bl_label = "New drawing"

    def execute(self, context):
        layer = active_layer(context)
        n = max(1, int(P().new_hold))
        cur = context.scene.frame_current
        src = drawing_frame_at(layer, cur)
        if src is None or src <= LIB_LIMIT or cur != src:
            slot = cur              # empty frame, or the middle of an exposure: start here
        else:
            h = hold_of(layer, src)  # on a drawing: the new one goes after its whole exposure
            slot = src + (h if h is not None else n)
            if h is not None:
                shift_after(layer, slot - 1, n)
        layer.frames.new(slot)
        later = [k for k in frame_numbers(layer) if k > slot]
        if later and later[0] - slot < n:
            shift_after(layer, slot, n - (later[0] - slot))
        context.scene.frame_set(slot)
        return {"FINISHED"}


class PEGBAR_OT_duplicate_drawing(LayerOperator, bpy.types.Operator):
    """Duplicate the current drawing right after it (following drawings move forward)"""
    bl_idname = "pegbar.duplicate_drawing"
    bl_label = "Duplicate drawing"

    def execute(self, context):
        layer = active_layer(context)
        cur = context.scene.frame_current
        src = drawing_frame_at(layer, cur)
        if src is None:
            self.report({"WARNING"}, T("no_draw"))
            return {"CANCELLED"}
        if cur not in frame_numbers(layer):
            dest = cur  # on a hold: the copy starts here
        else:
            shift_after(layer, cur, 1)
            dest = cur + 1
        layer.frames.copy(src, dest)
        context.scene.frame_set(dest)
        return {"FINISHED"}


def _copy_to_clipboard(layer, src):
    clip = clipboard_drawing(create=True)
    copy_drawing(layer.get_frame_at(src).drawing, clip.drawing)
    clip.keyframe_type = layer.get_frame_at(src).keyframe_type


def _remove_drawing(layer, src):
    """Delete a drawing and close the gap it leaves (ripple)."""
    nums = frame_numbers(layer)
    later = [n for n in nums if n > src]
    length = (later[0] - src) if later else 1
    layer.frames.remove(src)
    shift_after(layer, src, -length)


class PEGBAR_OT_copy_drawing(LayerOperator, bpy.types.Operator):
    """Copy the current drawing (works between layers and objects)"""
    bl_idname = "pegbar.copy_drawing"
    bl_label = "Copy drawing"
    bl_options = {"REGISTER"}

    def execute(self, context):
        layer = active_layer(context)
        src = drawing_frame_at(layer, context.scene.frame_current)
        if src is None:
            self.report({"WARNING"}, T("no_draw"))
            return {"CANCELLED"}
        _copy_to_clipboard(layer, src)
        return {"FINISHED"}


class PEGBAR_OT_cut_drawing(LayerOperator, bpy.types.Operator):
    """Cut the current drawing and close the gap"""
    bl_idname = "pegbar.cut_drawing"
    bl_label = "Cut drawing"

    def execute(self, context):
        layer = active_layer(context)
        src = drawing_frame_at(layer, context.scene.frame_current)
        if src is None:
            self.report({"WARNING"}, T("no_draw"))
            return {"CANCELLED"}
        _copy_to_clipboard(layer, src)
        _remove_drawing(layer, src)
        context.scene.frame_set(max(src, context.scene.frame_start))
        return {"FINISHED"}


class PEGBAR_OT_paste_drawing(LayerOperator, bpy.types.Operator):
    """Paste the copied drawing after the current one (following drawings move forward)"""
    bl_idname = "pegbar.paste_drawing"
    bl_label = "Paste drawing"

    def execute(self, context):
        clip = clipboard_drawing()
        if clip is None:
            self.report({"WARNING"}, T("empty_clip"))
            return {"CANCELLED"}
        layer = active_layer(context)
        slot = _insert_slot(context, layer)
        fr = layer.frames.new(slot)
        copy_drawing(clip.drawing, fr.drawing)
        fr.keyframe_type = clip.keyframe_type
        context.scene.frame_set(slot)
        return {"FINISHED"}


class PEGBAR_OT_delete_drawing(LayerOperator, bpy.types.Operator):
    """Delete the current drawing and close the gap"""
    bl_idname = "pegbar.delete_drawing"
    bl_label = "Delete drawing"

    def execute(self, context):
        layer = active_layer(context)
        src = drawing_frame_at(layer, context.scene.frame_current)
        if src is None:
            self.report({"WARNING"}, T("no_draw"))
            return {"CANCELLED"}
        _remove_drawing(layer, src)
        context.scene.frame_set(max(src, context.scene.frame_start))
        return {"FINISHED"}


# ---------------------------------------------------------------------------
# Labels, exposure
# ---------------------------------------------------------------------------

class PEGBAR_OT_label(LayerOperator, bpy.types.Operator):
    """Color label for the current drawing"""
    bl_idname = "pegbar.label"
    bl_label = "Label drawing"
    label: EnumProperty(items=[(k, k.title(), "") for k in
                               ("KEYFRAME", "EXTREME", "BREAKDOWN", "MOVING_HOLD", "JITTER")])

    def execute(self, context):
        layer = active_layer(context)
        src = drawing_frame_at(layer, context.scene.frame_current)
        if src is None:
            self.report({"WARNING"}, T("no_draw"))
            return {"CANCELLED"}
        layer.get_frame_at(src).keyframe_type = self.label
        tag_redraw(context)
        return {"FINISHED"}


class PEGBAR_OT_exposure(LayerOperator, bpy.types.Operator):
    """Put the drawings of the active layer on 1s, 2s, 3s or 4s"""
    bl_idname = "pegbar.exposure"
    bl_label = "Set exposure"
    step: IntProperty(name="Frames per drawing", min=1, max=12, default=2)
    from_here: BoolProperty(name="From current drawing", default=False)

    def execute(self, context):
        layer = active_layer(context)
        nums = frame_numbers(layer)
        if not nums:
            return {"CANCELLED"}
        if self.from_here:
            start = drawing_frame_at(layer, context.scene.frame_current) or nums[0]
        else:
            start = nums[0]
        scope = [n for n in nums if n >= start]
        remap_frames(layer, {old: start + i * self.step for i, old in enumerate(scope)})
        return {"FINISHED"}


class PEGBAR_OT_hold(LayerOperator, bpy.types.Operator):
    """Make the current drawing stay on screen one frame longer or shorter"""
    bl_idname = "pegbar.hold"
    bl_label = "Change hold"
    delta: IntProperty(default=1)

    def execute(self, context):
        layer = active_layer(context)
        src = drawing_frame_at(layer, context.scene.frame_current)
        if src is None:
            return {"CANCELLED"}
        later = [n for n in frame_numbers(layer) if n > src]
        if self.delta < 0 and later and later[0] + self.delta <= src:
            return {"CANCELLED"}
        shift_after(layer, src, self.delta)
        return {"FINISHED"}


classes = (
    PEGBAR_OT_new_drawing,
    PEGBAR_OT_duplicate_drawing,
    PEGBAR_OT_copy_drawing,
    PEGBAR_OT_cut_drawing,
    PEGBAR_OT_paste_drawing,
    PEGBAR_OT_delete_drawing,
    PEGBAR_OT_label,
    PEGBAR_OT_exposure,
    PEGBAR_OT_hold,
)


def register():
    for c in classes:
        if issubclass(c, bpy.types.Panel) and "draw_header" in c.__dict__:
            c.bl_label = ""   # the translated title comes from draw_header
        bpy.utils.register_class(c)


def unregister():
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
