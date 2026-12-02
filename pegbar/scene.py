# SPDX-License-Identifier: GPL-3.0-or-later
import math
import bpy
import bpy.utils.previews
from bpy.props import EnumProperty, IntProperty
from .common import active_layer, frame_numbers
from .thumbs import LayerOperator


# ---------------------------------------------------------------------------
# Scene setup
# ---------------------------------------------------------------------------

class PEGBAR_OT_setup_scene(bpy.types.Operator):
    """Create a ready-to-draw 2D scene: front camera, resolution, fps, title safe and a Grease Pencil object"""
    bl_idname = "pegbar.setup_scene"
    bl_label = "Create 2D scene"
    bl_options = {"REGISTER", "UNDO"}

    resolution: EnumProperty(
        name="Resolution",
        items=[("1920x1080", "1920 × 1080 (HD)", ""),
               ("3840x2160", "3840 × 2160 (4K)", ""),
               ("1080x1920", "1080 × 1920 (Reels/Shorts)", ""),
               ("1080x1080", "1080 × 1080", "")],
        default="1920x1080")
    fps: EnumProperty(
        name="FPS",
        items=[("24", "24", ""), ("25", "25", ""), ("30", "30", ""), ("12", "12", "")],
        default="24")

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self)

    def execute(self, context):
        scene = context.scene
        w, h = (int(v) for v in self.resolution.split("x"))
        scene.render.resolution_x, scene.render.resolution_y = w, h
        scene.render.resolution_percentage = 100
        scene.render.fps, scene.render.fps_base = int(self.fps), 1.0
        scene.frame_start = 1
        coll = scene.collection

        # Camera looking at the XZ plane (Grease Pencil front view)
        cam_data = bpy.data.cameras.new("Pegbar Camera")
        cam_data.type = "ORTHO"
        cam_data.ortho_scale = 10.0  # 10 units across the longest side
        cam_data.show_safe_areas = True
        cam_data.passepartout_alpha = 0.85
        cam = bpy.data.objects.new("Pegbar Camera", cam_data)
        cam.location = (0.0, -20.0, 0.0)
        cam.rotation_euler = (math.radians(90), 0.0, 0.0)
        cam.lock_rotation = (True, True, True)
        coll.objects.link(cam)
        scene.camera = cam

        # Grease Pencil object with one layer and a black line material
        gp = bpy.data.grease_pencils.new("Animation")
        layer = gp.layers.new("Line")
        layer.frames.new(scene.frame_start)
        gp.layers.active = layer
        mat = bpy.data.materials.get("Pegbar Line")
        if mat is None:
            mat = bpy.data.materials.new("Pegbar Line")
            bpy.data.materials.create_gpencil_data(mat)
            mat.grease_pencil.color = (0.02, 0.02, 0.02, 1.0)
        gp.materials.append(mat)
        ob = bpy.data.objects.new("Animation", gp)
        coll.objects.link(ob)
        for o in context.view_layer.objects:
            o.select_set(False)
        ob.select_set(True)
        context.view_layer.objects.active = ob

        # Look through the camera in every 3D view
        for area in context.screen.areas if context.screen else []:
            if area.type == "VIEW_3D":
                rv3d = area.spaces.active.region_3d
                rv3d.view_perspective = "CAMERA"
        try:
            bpy.ops.object.mode_set(mode="PAINT_GREASE_PENCIL")
        except RuntimeError:
            pass
        return {"FINISHED"}


# ---------------------------------------------------------------------------
# Navigation
# ---------------------------------------------------------------------------

class PEGBAR_OT_goto(bpy.types.Operator):
    """Go to this frame"""
    bl_idname = "pegbar.goto"
    bl_label = "Go to frame"
    frame: IntProperty()

    def execute(self, context):
        context.scene.frame_set(self.frame)
        return {"FINISHED"}


class PEGBAR_OT_jump(LayerOperator, bpy.types.Operator):
    """Previous / next drawing on the active layer"""
    bl_idname = "pegbar.jump"
    bl_label = "Jump to drawing"
    bl_options = {"REGISTER"}
    direction: EnumProperty(items=[("PREV", "Previous", ""), ("NEXT", "Next", "")])

    def execute(self, context):
        cur = context.scene.frame_current
        nums = frame_numbers(active_layer(context))
        if self.direction == "NEXT":
            cand = [n for n in nums if n > cur]
            target = cand[0] if cand else None
        else:
            cand = [n for n in nums if n < cur]
            target = cand[-1] if cand else None
        if target is not None:
            context.scene.frame_set(target)
        return {"FINISHED"}


classes = (
    PEGBAR_OT_setup_scene,
    PEGBAR_OT_goto,
    PEGBAR_OT_jump,
)


def register():
    for c in classes:
        if issubclass(c, bpy.types.Panel) and "draw_header" in c.__dict__:
            c.bl_label = ""   # the translated title comes from draw_header
        bpy.utils.register_class(c)


def unregister():
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
