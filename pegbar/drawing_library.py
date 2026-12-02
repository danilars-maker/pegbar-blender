# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
import bpy.utils.previews
from bpy.props import BoolProperty
from .common import LIB_LIMIT, T, active_gp, active_layer, drawing_frame_at, tag_redraw
from .thumbs import LayerOperator
from .audio import lib_find, lib_get, lib_put, place_from_library, store_in_library


# --- Library operators ---------------------------------------------------------

class PEGBAR_OT_lib_store(LayerOperator, bpy.types.Operator):
    """Save the current drawing in this layer's library (it becomes a linked copy: editing one changes all)"""
    bl_idname = "pegbar.lib_store"
    bl_label = "Save drawing in library"
    bl_options = {"REGISTER", "UNDO"}
    name: bpy.props.StringProperty(name="Name", default="")
    ask: BoolProperty(default=True, options={"HIDDEN", "SKIP_SAVE"})

    def invoke(self, context, event):
        if not self.name:
            n = len(lib_get(active_gp(context), active_layer(context))) + 1
            self.name = f"{T('drawing')} {n}"
        if self.ask:
            return context.window_manager.invoke_props_dialog(self)
        return self.execute(context)

    def draw(self, context):
        self.layout.prop(self, "name", text=T("lib_name"))

    def execute(self, context):
        ob, layer = active_gp(context), active_layer(context)
        src = drawing_frame_at(layer, context.scene.frame_current)
        if src is None or src < LIB_LIMIT:
            self.report({"WARNING"}, T("lib_nothing"))
            return {"CANCELLED"}
        name = self.name.strip() or T("drawing")
        store_in_library(ob, layer, name, src)
        tag_redraw(context)
        return {"FINISHED"}


class PEGBAR_OT_lib_place(LayerOperator, bpy.types.Operator):
    """Put this drawing on the current frame (linked copy)"""
    bl_idname = "pegbar.lib_place"
    bl_label = "Use drawing"
    bl_options = {"REGISTER", "UNDO"}
    name: bpy.props.StringProperty()

    def execute(self, context):
        ob, layer = active_gp(context), active_layer(context)
        entries = lib_get(ob, layer)
        frame = lib_find(entries, self.name) if self.name not in entries else entries[self.name]
        if frame is None:
            return {"CANCELLED"}
        place_from_library(layer, frame, context.scene.frame_current)
        tag_redraw(context)
        return {"FINISHED"}


class PEGBAR_OT_lib_remove(LayerOperator, bpy.types.Operator):
    """Take this drawing out of the library (copies already in the timeline stay)"""
    bl_idname = "pegbar.lib_remove"
    bl_label = "Remove from library"
    bl_options = {"REGISTER", "UNDO"}
    name: bpy.props.StringProperty()

    def execute(self, context):
        ob, layer = active_gp(context), active_layer(context)
        entries = lib_get(ob, layer)
        frame = entries.pop(self.name, None)
        if frame is None:
            return {"CANCELLED"}
        layer.frames.remove(frame)
        lib_put(ob, layer, entries)
        tag_redraw(context)
        return {"FINISHED"}


class PEGBAR_OT_lib_rename(LayerOperator, bpy.types.Operator):
    """Rename this library drawing"""
    bl_idname = "pegbar.lib_rename"
    bl_label = "Rename"
    bl_options = {"REGISTER", "UNDO"}
    name: bpy.props.StringProperty()
    new_name: bpy.props.StringProperty(name="Name")

    def invoke(self, context, event):
        self.new_name = self.name
        return context.window_manager.invoke_props_dialog(self)

    def draw(self, context):
        self.layout.prop(self, "new_name", text=T("lib_name"))

    def execute(self, context):
        ob, layer = active_gp(context), active_layer(context)
        entries = lib_get(ob, layer)
        new = self.new_name.strip()
        if self.name not in entries or not new or new in entries:
            return {"CANCELLED"}
        entries[new] = entries.pop(self.name)
        lib_put(ob, layer, entries)
        return {"FINISHED"}


classes = (
    PEGBAR_OT_lib_store,
    PEGBAR_OT_lib_place,
    PEGBAR_OT_lib_remove,
    PEGBAR_OT_lib_rename,
)


def register():
    for c in classes:
        if issubclass(c, bpy.types.Panel) and "draw_header" in c.__dict__:
            c.bl_label = ""   # the translated title comes from draw_header
        bpy.utils.register_class(c)


def unregister():
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
