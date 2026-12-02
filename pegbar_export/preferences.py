# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
import bpy.utils.previews
from bpy.props import EnumProperty, IntProperty, BoolProperty
from .common import COFFEE_URL, T


_enum_cache = {}

def _bridge_items(self, context):
    items = [(k, T("BT_" + k), "") for k in ("PSD", "SEQ_FRAMES", "SEQ_DRAWINGS")]
    _enum_cache["bridge"] = items
    return items


def _scope_items(self, context):
    items = [(k, T("BS_" + k), "") for k in ("VISIBLE", "ACTIVE")]
    _enum_cache["scope"] = items
    return items


class PEGBAR_EX_Preferences(bpy.types.AddonPreferences):
    bl_idname = __package__

    language: EnumProperty(
        name="Idioma / Language / Idioma",
        description="Used only when the main Pegbar add-on is not installed",
        items=[("PT", "Português", ""), ("EN", "English", ""), ("ES", "Español", "")],
        default="PT")

    export_format: EnumProperty(name="Format", items=[
        ("MP4", "Vídeo MP4", "H.264 video, ready for editing or sharing"),
        ("PNG", "Sequência de PNG", "One image per frame"),
        ("GIF", "GIF animado", "Small looping GIF; holds are merged so the file stays small"),
        ("DRAWINGS", "Só os desenhos (PNG)", "One transparent PNG per drawing of the active layer, to take to Photoshop / Pegbar")],
        default="MP4")
    export_dir: bpy.props.StringProperty(name="Folder", subtype="DIR_PATH", default="")
    export_transparent: BoolProperty(name="Transparent", default=True)
    export_fast: BoolProperty(name="Fast", default=True)
    export_until_last: BoolProperty(name="Until last drawing", default=True)
    gif_width: IntProperty(name="GIF width", min=120, max=1920, default=640)
    bridge_target: EnumProperty(name="Send as", items=_bridge_items, default=0)
    bridge_scope: EnumProperty(name="Layers", items=_scope_items, default=0)
    bridge_open: BoolProperty(name="Open when done", default=True)

    def draw(self, context):
        lay = self.layout
        lay.prop(self, "language")
        lay.label(text="Pegbar Export · Coffee Cat Studio — coffeecat.com.br")
        lay.operator("wm.url_open", text=T("support_btn")).url = COFFEE_URL


classes = (
    PEGBAR_EX_Preferences,
)


def register():
    for c in classes:
        if issubclass(c, bpy.types.Panel) and "draw_header" in c.__dict__:
            c.bl_label = ""   # the translated title comes from draw_header
        bpy.utils.register_class(c)


def unregister():
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
