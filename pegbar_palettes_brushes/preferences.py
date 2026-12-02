# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
import bpy.utils.previews
from bpy.props import EnumProperty, IntProperty, BoolProperty
from .common import COFFEE_URL, T
from .stroke_feel import _stroke_update


_enum_cache = {}

def _stab_items(self, context):
    items = [(k, T(k), "") for k in ("OFF", "LIGHT", "MEDIUM", "STRONG")]
    _enum_cache["stab"] = items
    return items


def _press_items(self, context):
    items = [(k, T("P_" + k), "") for k in ("LIGHT", "LINEAR", "HEAVY")]
    _enum_cache["press"] = items
    return items


class PEGBAR_PB_Preferences(bpy.types.AddonPreferences):
    bl_idname = __package__

    language: EnumProperty(
        name="Idioma / Language / Idioma",
        description="Used only when the main Pegbar add-on is not installed",
        items=[("PT", "Português", ""), ("EN", "English", ""), ("ES", "Español", "")],
        default="PT")

    swatch_cols: IntProperty(name="Swatch columns", min=2, max=12, default=6)
    stab_level: EnumProperty(name="Stabilizer", items=_stab_items, default=0, update=_stroke_update)
    press_curve: EnumProperty(name="Pressure", items=_press_items, default=1, update=_stroke_update)
    stroke_auto: BoolProperty(name="Always use", default=False)

    def draw(self, context):
        lay = self.layout
        lay.prop(self, "language")
        lay.label(text="Pegbar Palettes & Brushes · Coffee Cat Studio — coffeecat.com.br")
        lay.operator("wm.url_open", text=T("support_btn")).url = COFFEE_URL


classes = (
    PEGBAR_PB_Preferences,
)


def register():
    for c in classes:
        if issubclass(c, bpy.types.Panel) and "draw_header" in c.__dict__:
            c.bl_label = ""   # the translated title comes from draw_header
        bpy.utils.register_class(c)


def unregister():
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
