# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
import bpy.utils.previews
from .common import P, T
from .palette_ops import _active_brush


# --- Stroke feel: stabilizer and pressure presets ---------------------------

STAB_PRESETS = {
    #          lazy mouse, radius, factor, post smooth, steps, smooth while drawing
    "OFF":    (False, 10, 0.50, 0.0, 1, 0.35),
    "LIGHT":  (True, 12, 0.50, 0.3, 1, 0.50),
    "MEDIUM": (True, 28, 0.75, 0.6, 2, 0.70),
    "STRONG": (True, 55, 0.90, 1.0, 3, 0.90),
}


PRESSURE_CURVES = {
    "LIGHT":  [(0.0, 0.0), (0.25, 0.62), (1.0, 1.0)],
    "LINEAR": [(0.0, 0.0), (1.0, 1.0)],
    "HEAVY":  [(0.0, 0.0), (0.62, 0.25), (1.0, 1.0)],
}


def _set_curve(cm, pts):
    c = cm.curves[0]
    while len(c.points) > 2:
        c.points.remove(c.points[1])
    c.points[0].location = pts[0]
    c.points[-1].location = pts[-1]
    for p in pts[1:-1]:
        c.points.new(*p)
    cm.update()


def apply_stroke_feel(brush, stab=None, curve=None):
    if brush is None or brush.gpencil_settings is None:
        return False
    pr = P()
    stab = stab or pr.stab_level
    curve = curve or pr.press_curve
    lazy, radius, factor, post, steps, active = STAB_PRESETS[stab]
    gs = brush.gpencil_settings
    try:
        brush.use_smooth_stroke = lazy
        brush.smooth_stroke_radius = radius
        brush.smooth_stroke_factor = factor
        if post > 0:
            gs.use_settings_postprocess = True
        gs.pen_smooth_factor = post
        gs.pen_smooth_steps = steps
        gs.active_smooth_factor = active
        if brush.gpencil_brush_type in {"DRAW", "TINT"}:
            pts = PRESSURE_CURVES[curve]
            _set_curve(brush.curve_size, pts)
            _set_curve(brush.curve_strength, pts)
            _set_curve(gs.curve_sensitivity, pts)
    except (AttributeError, RuntimeError, TypeError):
        return False   # brush from a read-only library
    return True


def _gp_brushes():
    return [b for b in bpy.data.brushes if b.use_paint_grease_pencil and b.library is None]


class PEGBAR_OT_stroke_active(bpy.types.Operator):
    """Apply this stabilizer and pressure to the active Grease Pencil brush"""
    bl_idname = "pegbar.stroke_active"
    bl_label = "Apply to active brush"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        if not apply_stroke_feel(_active_brush(context)):
            self.report({"WARNING"}, T("stroke_fail"))
            return {"CANCELLED"}
        return {"FINISHED"}


class PEGBAR_OT_stroke_all(bpy.types.Operator):
    """Apply this stabilizer and pressure to every Grease Pencil brush in this file"""
    bl_idname = "pegbar.stroke_all"
    bl_label = "Apply to all brushes"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        n = sum(apply_stroke_feel(b) for b in _gp_brushes())
        self.report({"INFO"}, f"{n} {T('brushes').lower()}")
        return {"FINISHED"}


classes = (
    PEGBAR_OT_stroke_active,
    PEGBAR_OT_stroke_all,
)


def register():
    for c in classes:
        if issubclass(c, bpy.types.Panel) and "draw_header" in c.__dict__:
            c.bl_label = ""   # the translated title comes from draw_header
        bpy.utils.register_class(c)


def unregister():
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
