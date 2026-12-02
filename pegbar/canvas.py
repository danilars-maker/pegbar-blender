# SPDX-License-Identifier: GPL-3.0-or-later
import math
import bpy
import bpy.utils.previews


# ---------------------------------------------------------------------------
# Canvas: rotate the view like a light-table disc (the camera and the render don't move),
# 12-field chart, layer templates, startup defaults.
# ---------------------------------------------------------------------------

def _view3d(context):
    area = context.area if context.area and context.area.type == "VIEW_3D" else None
    if area is None and context.window:
        area = next((a for a in context.window.screen.areas if a.type == "VIEW_3D"), None)
    if area is None:
        return None, None
    return area, area.spaces.active.region_3d


def set_canvas_angle(context, angle):
    from mathutils import Quaternion
    area, rv3d = _view3d(context)
    if rv3d is None:
        return False
    cam = context.scene.camera
    if rv3d.view_perspective == "CAMERA" and cam is not None:
        loc = cam.matrix_world.translation
        rv3d.view_perspective = "ORTHO"
        rv3d.view_location = (loc.x, 0.0, loc.z)
        scale = cam.data.ortho_scale if cam.data.type == "ORTHO" else 10.0
        rv3d.view_distance = scale * area.spaces.active.lens / 36.0 * 1.15
    elif rv3d.view_perspective != "ORTHO":
        rv3d.view_perspective = "ORTHO"
    base = Quaternion((0.7071068, 0.7071068, 0.0, 0.0))     # straight front view of the drawing plane
    rv3d.view_rotation = base @ Quaternion((0.0, 0.0, 1.0), angle)
    context.window_manager.pegbar_canvas_angle = angle
    area.tag_redraw()
    return True


class PEGBAR_OT_canvas_rotate(bpy.types.Operator):
    """Turn the drawing table (only the view turns; the camera and the render stay straight)"""
    bl_idname = "pegbar.canvas_rotate"
    bl_label = "Rotate canvas"
    degrees: bpy.props.FloatProperty(default=15.0)

    def execute(self, context):
        a = context.window_manager.pegbar_canvas_angle + math.radians(self.degrees)
        if not set_canvas_angle(context, a):
            return {"CANCELLED"}
        return {"FINISHED"}


class PEGBAR_OT_canvas_rotate_drag(bpy.types.Operator):
    """Turn the drawing table with the mouse (Ctrl+Alt+drag, like Toon Boom). Shift snaps to 15°"""
    bl_idname = "pegbar.canvas_rotate_drag"
    bl_label = "Rotate canvas (drag)"

    @classmethod
    def poll(cls, context):
        return context.area is not None and context.area.type == "VIEW_3D"

    def _mouse_angle(self, event):
        r = self.region
        return math.atan2(event.mouse_region_y - r.height / 2, event.mouse_region_x - r.width / 2)

    def invoke(self, context, event):
        self.region = context.region
        self.start = context.window_manager.pegbar_canvas_angle
        self.m0 = self._mouse_angle(event)
        context.window_manager.modal_handler_add(self)
        return {"RUNNING_MODAL"}

    def modal(self, context, event):
        if event.type == "MOUSEMOVE":
            a = self.start - (self._mouse_angle(event) - self.m0)
            if event.shift:
                step = math.radians(15)
                a = round(a / step) * step
            set_canvas_angle(context, a)
        elif event.type in {"LEFTMOUSE", "RET"} and event.value == "RELEASE":
            return {"FINISHED"}
        elif event.type in {"RIGHTMOUSE", "ESC"}:
            set_canvas_angle(context, self.start)
            return {"CANCELLED"}
        return {"RUNNING_MODAL"}


class PEGBAR_OT_canvas_reset(bpy.types.Operator):
    """Straighten the table and go back to the camera view (Ctrl+Alt+0)"""
    bl_idname = "pegbar.canvas_reset"
    bl_label = "Reset canvas"

    def execute(self, context):
        area, rv3d = _view3d(context)
        if rv3d is None:
            return {"CANCELLED"}
        context.window_manager.pegbar_canvas_angle = 0.0
        if context.scene.camera is not None:
            rv3d.view_perspective = "CAMERA"
            region = next((r for r in area.regions if r.type == "WINDOW"), None)
            try:
                with context.temp_override(area=area, region=region):
                    bpy.ops.view3d.view_center_camera()
            except Exception:
                pass
        area.tag_redraw()
        return {"FINISHED"}


classes = (
    PEGBAR_OT_canvas_rotate,
    PEGBAR_OT_canvas_rotate_drag,
    PEGBAR_OT_canvas_reset,
)


def register():
    for c in classes:
        if issubclass(c, bpy.types.Panel) and "draw_header" in c.__dict__:
            c.bl_label = ""   # the translated title comes from draw_header
        bpy.utils.register_class(c)
    bpy.types.WindowManager.pegbar_canvas_angle = bpy.props.FloatProperty(default=0.0)


def unregister():
    del bpy.types.WindowManager.pegbar_canvas_angle
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
