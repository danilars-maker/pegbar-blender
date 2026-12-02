# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
import bpy.utils.previews
from bpy.props import EnumProperty
from .common import T, active_gp, active_layer, tag_redraw
from .thumbs import LayerOperator
from .ui_2d import _view3d_space, in_pegbar_ui


# --- Symmetry, pivot points, formats --------------------------------------------

SYM_NAME = "Pegbar simetria"


class PEGBAR_OT_symmetry(bpy.types.Operator):
    """Mirrored drawing: what you draw on one side appears on the other (left-right or top-bottom). Turn it off or make it real with Apply"""
    bl_idname = "pegbar.symmetry"
    bl_label = "Mirrored drawing"
    bl_options = {"REGISTER", "UNDO"}
    axis: EnumProperty(items=[("X", "Left / right", ""), ("Z", "Top / bottom", "")], default="X")

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None

    def execute(self, context):
        ob = active_gp(context)
        mod = ob.modifiers.get(SYM_NAME)
        if mod is None:
            mod = ob.modifiers.new(SYM_NAME, "GREASE_PENCIL_MIRROR")
            mod.use_axis_x = mod.use_axis_y = mod.use_axis_z = False
        attr = "use_axis_" + self.axis.lower()
        setattr(mod, attr, not getattr(mod, attr))
        if not (mod.use_axis_x or mod.use_axis_z):
            ob.modifiers.remove(mod)
        tag_redraw(context)
        return {"FINISHED"}


class PEGBAR_OT_symmetry_apply(bpy.types.Operator):
    """Turn the mirrored half into real strokes on the current drawing"""
    bl_idname = "pegbar.symmetry_apply"
    bl_label = "Apply symmetry"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        ob = active_gp(context)
        return ob is not None and ob.modifiers.get(SYM_NAME) is not None

    def execute(self, context):
        ob = active_gp(context)
        mode = context.mode
        try:
            if mode != "OBJECT":
                bpy.ops.object.mode_set(mode="OBJECT")
            bpy.ops.object.modifier_apply(modifier=SYM_NAME)
        except Exception as e:
            self.report({"ERROR"}, str(e))
            return {"CANCELLED"}
        finally:
            try:
                if mode == "PAINT_GREASE_PENCIL":
                    bpy.ops.object.mode_set(mode="PAINT_GREASE_PENCIL")
                elif mode == "EDIT_GREASE_PENCIL":
                    bpy.ops.object.mode_set(mode="EDIT")
            except Exception:
                pass
        return {"FINISHED"}


PIVOT_POINTS = ("TL", "T", "TR", "L", "C", "R", "BL", "B", "BR")


def drawing_bounds(ob, layer, frame):
    from mathutils import Vector
    fr = layer.get_frame_at(frame)
    d = fr.drawing if fr else None
    pos = d.attributes.get("position") if d else None
    if pos is None or len(pos.data) == 0:
        return None
    n = len(pos.data)
    buf = [0.0] * (n * 3)
    pos.data.foreach_get("vector", buf)
    mw = ob.matrix_world @ layer.matrix_local
    pts = [mw @ Vector(buf[i:i + 3]) for i in range(0, len(buf), 3)]
    xs, zs = [p.x for p in pts], [p.z for p in pts]
    return min(xs), max(xs), min(zs), max(zs), sum(p.y for p in pts) / len(pts)


class PEGBAR_OT_pivot(LayerOperator, bpy.types.Operator):
    """Put the pivot (anchor point) on this point of the drawing. Rotate, scale and mirror then turn around it"""
    bl_idname = "pegbar.pivot"
    bl_label = "Set pivot"
    point: EnumProperty(items=[(p, p, "") for p in PIVOT_POINTS], default="C")

    def execute(self, context):
        ob, layer = active_gp(context), active_layer(context)
        b = drawing_bounds(ob, layer, context.scene.frame_current)
        if b is None:
            self.report({"WARNING"}, T("no_draw"))
            return {"CANCELLED"}
        x0, x1, z0, z1, y = b
        pt = self.point
        x = x0 if pt in {"TL", "L", "BL"} else x1 if pt in {"TR", "R", "BR"} else (x0 + x1) / 2
        z = z1 if pt in {"TL", "T", "TR"} else z0 if pt in {"BL", "B", "BR"} else (z0 + z1) / 2
        context.scene.cursor.location = (x, y, z)
        context.tool_settings.transform_pivot_point = "CURSOR"
        v3d = _view3d_space(context)
        if v3d is not None:
            v3d.overlay.show_cursor = True
        tag_redraw(context)
        return {"FINISHED"}


class PEGBAR_OT_pivot_clear(bpy.types.Operator):
    """Go back to turning around the drawing's own center"""
    bl_idname = "pegbar.pivot_clear"
    bl_label = "Pivot at center"

    def execute(self, context):
        context.tool_settings.transform_pivot_point = "BOUNDING_BOX_CENTER"
        v3d = _view3d_space(context)
        if v3d is not None and in_pegbar_ui(context):
            v3d.overlay.show_cursor = False
        tag_redraw(context)
        return {"FINISHED"}


FORMATS = {
    "YOUTUBE": ("fmt_youtube", 1920, 1080),
    "REELS": ("fmt_reels", 1080, 1920),
    "SQUARE": ("fmt_square", 1080, 1080),
    "FEED": ("fmt_feed", 1080, 1350),
    "CINEMA": ("fmt_cinema", 2048, 858),
}


class PEGBAR_OT_format(bpy.types.Operator):
    """Use this frame size (the camera adapts)"""
    bl_idname = "pegbar.format"
    bl_label = "Frame format"
    bl_options = {"REGISTER", "UNDO"}
    preset: EnumProperty(items=[(k, k, "") for k in FORMATS])

    def execute(self, context):
        _key, w, h = FORMATS[self.preset]
        r = context.scene.render
        r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
        r.pixel_aspect_x = r.pixel_aspect_y = 1.0
        tag_redraw(context)
        return {"FINISHED"}


class PEGBAR_OT_safe_areas(bpy.types.Operator):
    """Show the action (93%) and title (90%) safe areas inside the camera frame"""
    bl_idname = "pegbar.safe_areas"
    bl_label = "Safe areas"

    @classmethod
    def poll(cls, context):
        return context.scene.camera is not None

    def execute(self, context):
        cam = context.scene.camera.data
        sa = context.scene.safe_areas
        sa.action = (0.035, 0.035)
        sa.title = (0.05, 0.05)
        cam.show_safe_areas = not cam.show_safe_areas
        tag_redraw(context)
        return {"FINISHED"}


classes = (
    PEGBAR_OT_symmetry,
    PEGBAR_OT_symmetry_apply,
    PEGBAR_OT_pivot,
    PEGBAR_OT_pivot_clear,
    PEGBAR_OT_format,
    PEGBAR_OT_safe_areas,
)


def register():
    for c in classes:
        if issubclass(c, bpy.types.Panel) and "draw_header" in c.__dict__:
            c.bl_label = ""   # the translated title comes from draw_header
        bpy.utils.register_class(c)


def unregister():
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
