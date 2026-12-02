# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
import bpy.utils.previews
from bpy.props import EnumProperty, IntProperty, BoolProperty
from .common import P, T, active_gp, active_layer, drawing_frame_at, frame_numbers, shift_after, tag_redraw
from .thumbs import LayerOperator


# ---------------------------------------------------------------------------
# Shift and Trace (non-destructive offset of the previous/next drawing)
# ---------------------------------------------------------------------------

SHIFT_ATTR = "pegbar_shift"


def shift_drawing(drawing, delta):
    """Move every stroke of a drawing by `delta` and remember it per stroke."""
    pos = drawing.attributes.get("position")
    if pos is None or len(pos.data) == 0:
        return
    n = len(pos.data)
    buf = [0.0] * (n * 3)
    pos.data.foreach_get("vector", buf)
    for i in range(0, len(buf), 3):
        buf[i] += delta[0]; buf[i + 1] += delta[1]; buf[i + 2] += delta[2]
    pos.data.foreach_set("vector", buf)
    att = drawing.attributes.get(SHIFT_ATTR)
    if att is None:
        att = drawing.attributes.new(SHIFT_ATTR, "FLOAT_VECTOR", "CURVE")
    m = len(att.data)
    off = [0.0] * (m * 3)
    att.data.foreach_get("vector", off)
    for i in range(0, len(off), 3):
        off[i] += delta[0]; off[i + 1] += delta[1]; off[i + 2] += delta[2]
    att.data.foreach_set("vector", off)
    drawing.tag_positions_changed()


def unshift_drawing(drawing):
    """Put every stroke back where it was drawn. Strokes drawn later are untouched."""
    att = drawing.attributes.get(SHIFT_ATTR)
    if att is None:
        return False
    for i, stroke in enumerate(drawing.strokes):
        o = att.data[i].vector
        if o.length_squared == 0.0:
            continue
        for pt in stroke.points:
            pt.position = pt.position - o
    drawing.attributes.remove(att)
    drawing.tag_positions_changed()
    return True


def unshift_needed(drawing):
    att = drawing.attributes.get(SHIFT_ATTR)
    return att is not None and any(d.vector.length_squared > 1e-12 for d in att.data)


def shifted_drawings(ob):
    out = []
    for layer in ob.data.layers:
        for fr in layer.frames:
            if fr.drawing and fr.drawing.attributes.get(SHIFT_ATTR) is not None:
                out.append(fr.drawing)
    return out


class PEGBAR_OT_shift_trace(LayerOperator, bpy.types.Operator):
    """Move the previous or next drawing out of the way to trace over it (non-destructive: use Reset to put it back)"""
    bl_idname = "pegbar.shift_trace"
    bl_label = "Shift and Trace"
    target: EnumProperty(items=[("PREV", "Previous", ""), ("NEXT", "Next", "")])

    def invoke(self, context, event):
        from bpy_extras import view3d_utils  # noqa: F401  (checked here so errors are early)
        layer = active_layer(context)
        cur = context.scene.frame_current
        vis = drawing_frame_at(layer, cur)
        nums = frame_numbers(layer)
        if self.target == "PREV":
            cand = [n for n in nums if vis is not None and n < vis]
            tgt = cand[-1] if cand else None
        else:
            cand = [n for n in nums if n > cur]
            tgt = cand[0] if cand else None
        area = context.area
        if tgt is None or area is None or area.type != "VIEW_3D":
            self.report({"WARNING"}, T("no_target"))
            return {"CANCELLED"}
        self.drawing = layer.get_frame_at(tgt).drawing
        self.region = next(r for r in area.regions if r.type == "WINDOW")
        self.rv3d = area.spaces.active.region_3d
        self.ob = active_gp(context)
        self.last = self._world(event)
        self.total = [0.0, 0.0, 0.0]
        context.window_manager.modal_handler_add(self)
        context.workspace.status_text_set(T("shift_hint"))
        return {"RUNNING_MODAL"}

    def _world(self, event):
        from bpy_extras import view3d_utils
        co = (event.mouse_x - self.region.x, event.mouse_y - self.region.y)
        return view3d_utils.region_2d_to_location_3d(
            self.region, self.rv3d, co, self.ob.matrix_world.translation)

    def modal(self, context, event):
        if event.type == "MOUSEMOVE":
            now = self._world(event)
            delta = self.ob.matrix_world.inverted().to_3x3() @ (now - self.last)
            self.last = now
            shift_drawing(self.drawing, delta)
            for k in range(3):
                self.total[k] += delta[k]
            tag_redraw(context)
            return {"RUNNING_MODAL"}
        if event.type in {"LEFTMOUSE", "RET"} and event.value == "PRESS":
            context.workspace.status_text_set(None)
            return {"FINISHED"}
        if event.type in {"ESC", "RIGHTMOUSE"} and event.value == "PRESS":
            shift_drawing(self.drawing, [-v for v in self.total])
            if not unshift_needed(self.drawing):
                self.drawing.attributes.remove(self.drawing.attributes[SHIFT_ATTR])
            context.workspace.status_text_set(None)
            tag_redraw(context)
            return {"CANCELLED"}
        return {"RUNNING_MODAL"}


class PEGBAR_OT_shift_reset(bpy.types.Operator):
    """Put every shifted drawing of this object back in place"""
    bl_idname = "pegbar.shift_reset"
    bl_label = "Reset shifts"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None

    def execute(self, context):
        for d in shifted_drawings(active_gp(context)):
            unshift_drawing(d)
        tag_redraw(context)
        return {"FINISHED"}


# ---------------------------------------------------------------------------
# Layer pegbar (offset / rotate / scale a whole layer, with keys)
# ---------------------------------------------------------------------------

PEG_PROPS = ("translation", "rotation", "scale")


class PEGBAR_OT_peg_key(LayerOperator, bpy.types.Operator):
    """Key the layer pegbar (position, rotation, scale) on this frame"""
    bl_idname = "pegbar.peg_key"
    bl_label = "Key layer pegbar"

    def execute(self, context):
        ob = active_gp(context)
        layer = ob.data.layers.active
        for p in PEG_PROPS:
            ob.data.keyframe_insert(data_path=layer.path_from_id(p),
                                    frame=context.scene.frame_current)
        return {"FINISHED"}


class PEGBAR_OT_peg_reset(LayerOperator, bpy.types.Operator):
    """Put the layer pegbar back to zero (keys are kept)"""
    bl_idname = "pegbar.peg_reset"
    bl_label = "Reset layer pegbar"

    def execute(self, context):
        layer = active_layer(context)
        layer.translation = (0.0, 0.0, 0.0)
        layer.rotation = (0.0, 0.0, 0.0)
        layer.scale = (1.0, 1.0, 1.0)
        return {"FINISHED"}


# ---------------------------------------------------------------------------
# Cycles
# ---------------------------------------------------------------------------

class PEGBAR_OT_cycle_mark(LayerOperator, bpy.types.Operator):
    """Mark the drawing on this frame as the first drawing of the cycle"""
    bl_idname = "pegbar.cycle_mark"
    bl_label = "Mark cycle start"
    bl_options = {"REGISTER"}

    def execute(self, context):
        layer = active_layer(context)
        start = drawing_frame_at(layer, context.scene.frame_current)
        if start is None:
            self.report({"WARNING"}, T("no_draw"))
            return {"CANCELLED"}
        context.window_manager.pegbar_cycle_start = start
        return {"FINISHED"}


def make_cycle(layer, start, end, repeats, linked, mode="LOOP"):
    """Repeat the drawings from `start` to `end` (drawing frames), keeping their timing.
    mode: LOOP (in order), PINGPONG (forth and back) or RANDOM (shuffled, never the same twice in a row)."""
    import random
    nums = frame_numbers(layer)
    block = [n for n in nums if start <= n <= end]
    later = [n for n in nums if n > end]
    if later:
        length = later[0] - start
    else:
        last_hold = (block[-1] - block[-2]) if len(block) > 1 else 1
        length = block[-1] + last_hold - start
    holds = [(block[i + 1] if i + 1 < len(block) else start + length) - block[i] for i in range(len(block))]
    passes = []
    prev = block[-1]
    for k in range(1, repeats + 1):
        if mode == "PINGPONG":
            order = list(range(len(block) - 2, 0, -1)) if k % 2 else list(range(len(block)))
            if not order:
                order = list(range(len(block)))
        elif mode == "RANDOM":
            order = list(range(len(block)))
            random.shuffle(order)
            if len(order) > 1 and block[order[0]] == prev:
                order[0], order[-1] = order[-1], order[0]
        else:
            order = list(range(len(block)))
        passes.append(order)
        prev = block[order[-1]]
    total = sum(holds[i] for order in passes for i in order)
    shift_after(layer, end, total)
    pos = start + length
    for order in passes:
        for i in order:
            n = block[i]
            layer.frames.copy(n, pos, instance_drawing=linked)
            layer.get_frame_at(pos).keyframe_type = layer.get_frame_at(n).keyframe_type
            pos += holds[i]
    return total


class PEGBAR_OT_cycle(LayerOperator, bpy.types.Operator):
    """Repeat the drawings from the cycle start to the current drawing, keeping the timing. Linked copies change together when you edit one"""
    bl_idname = "pegbar.cycle"
    bl_label = "Repeat cycle"
    repeats: IntProperty(name="Times", min=1, max=100, default=3)
    linked: BoolProperty(name="Linked", default=True)

    def execute(self, context):
        layer = active_layer(context)
        start = context.window_manager.pegbar_cycle_start
        end = drawing_frame_at(layer, context.scene.frame_current)
        if end is None or start not in frame_numbers(layer) or start >= end:
            self.report({"WARNING"}, T("cycle_bad"))
            return {"CANCELLED"}
        make_cycle(layer, start, end, self.repeats, self.linked, P().cycle_mode)
        return {"FINISHED"}


classes = (
    PEGBAR_OT_shift_trace,
    PEGBAR_OT_shift_reset,
    PEGBAR_OT_peg_key,
    PEGBAR_OT_peg_reset,
    PEGBAR_OT_cycle_mark,
    PEGBAR_OT_cycle,
)


def register():
    for c in classes:
        if issubclass(c, bpy.types.Panel) and "draw_header" in c.__dict__:
            c.bl_label = ""   # the translated title comes from draw_header
        bpy.utils.register_class(c)
    bpy.types.WindowManager.pegbar_cycle_start = IntProperty(default=-1000000)


def unregister():
    del bpy.types.WindowManager.pegbar_cycle_start
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
