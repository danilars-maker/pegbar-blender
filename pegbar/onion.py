# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
import bpy.utils.previews
from bpy.props import EnumProperty
from .common import T, active_gp, prefs


# ---------------------------------------------------------------------------
# Onion skin presets
# ---------------------------------------------------------------------------

def _set_onion_overlay(context, state):
    for area in context.screen.areas if context.screen else []:
        if area.type == "VIEW_3D":
            area.spaces.active.overlay.use_gpencil_onion_skin = state


def ensure_onion_colors(gp):
    """Before/after tint. Uses the saved default the first time, then respects what the user picked."""
    if not gp.get("pegbar_onion_set"):
        p = prefs()
        gp.before_color = tuple(p.onion_before) if p else (0.9, 0.15, 0.15)
        gp.after_color = tuple(p.onion_after) if p else (0.15, 0.7, 0.25)
        gp["pegbar_onion_set"] = 1
    gp.use_ghost_custom_colors = True


class PEGBAR_OT_onion_default(bpy.types.Operator):
    """Save the current before/after colors as the default for every file"""
    bl_idname = "pegbar.onion_default"
    bl_label = "Save onion colors as default"

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None and prefs() is not None

    def execute(self, context):
        gp = active_gp(context).data
        p = prefs()
        p.onion_before = tuple(gp.before_color)
        p.onion_after = tuple(gp.after_color)
        self.report({"INFO"}, T("on_saved"))
        return {"FINISHED"}


class PEGBAR_OT_onion(bpy.types.Operator):
    """Onion skin preset: red before, green after"""
    bl_idname = "pegbar.onion"
    bl_label = "Onion skin preset"
    bl_options = {"REGISTER", "UNDO"}
    preset: EnumProperty(items=[("OFF", "Off", ""), ("1", "1", ""), ("2", "2", ""),
                                ("3", "3", ""), ("KEYS", "Keys only", "")])

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None

    def execute(self, context):
        ob = active_gp(context)
        gp = ob.data
        if self.preset == "OFF":
            _set_onion_overlay(context, False)
            return {"FINISHED"}
        gp.onion_mode = "RELATIVE"
        ensure_onion_colors(gp)
        gp.use_onion_fade = True
        if self.preset == "KEYS":
            gp.onion_keyframe_type = "KEYFRAME"
            gp.ghost_before_range = gp.ghost_after_range = 1
        else:
            gp.onion_keyframe_type = "ALL"
            gp.ghost_before_range = gp.ghost_after_range = int(self.preset)
        for layer in gp.layers:
            layer.use_onion_skinning = True
        _set_onion_overlay(context, True)
        return {"FINISHED"}


classes = (
    PEGBAR_OT_onion_default,
    PEGBAR_OT_onion,
)


def register():
    for c in classes:
        if issubclass(c, bpy.types.Panel) and "draw_header" in c.__dict__:
            c.bl_label = ""   # the translated title comes from draw_header
        bpy.utils.register_class(c)


def unregister():
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
