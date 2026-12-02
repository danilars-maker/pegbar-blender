# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
import bpy.utils.previews
from bpy.props import EnumProperty, IntProperty, BoolProperty
from .common import T, _enum_cache
from .templates import _template_items
from .keymaps import _keymap_style_update
from .light import _light_opacity_update
from .ui import COFFEE_URL


def _play_items(self, context):
    items = [(k, T("PM_" + k), "") for k in ("LOOP", "PINGPONG", "ONCE")]
    _enum_cache["play"] = items
    return items


def _cycle_items(self, context):
    items = [(k, T("CM_" + k), "") for k in ("LOOP", "PINGPONG", "RANDOM")]
    _enum_cache["cycle"] = items
    return items


def _ease_items(self, context):
    items = [(k, T("TE_" + k), "") for k in ("LINEAR", "SLOW_A", "SLOW_B", "BOTH")]
    _enum_cache["ease"] = items
    return items


class PEGBAR_Preferences(bpy.types.AddonPreferences):
    bl_idname = __package__
    language: EnumProperty(
        name="Idioma / Language / Idioma",
        items=[("PT", "Português", ""), ("EN", "English", ""), ("ES", "Español", "")],
        default="PT")
    thumbs: BoolProperty(name="Thumbnails", default=True)
    thumb_scale: bpy.props.FloatProperty(name="Thumbnail size", min=1.5, max=8.0, default=4.0)
    thumb_fit: EnumProperty(name="Zoom", items=[("LAYER", "Zoom: drawings", "Same zoom for every thumbnail, fitted to all drawings of the layer"), ("CAMERA", "Zoom: camera", "Show the whole camera frame")], default="LAYER")
    columns: IntProperty(name="Columns", min=3, max=10, default=4)
    dope_thumbs: BoolProperty(name="Thumbnails in dope sheet", default=True)
    dope_height: IntProperty(name="Dope sheet thumbnail height", min=20, max=200, default=48)
    flip_around: IntProperty(name="Drawings", min=1, max=10, default=2)
    flip_fps: IntProperty(name="Speed", min=1, max=24, default=6)
    cycle_repeats: IntProperty(name="Times", min=1, max=100, default=3)
    cycle_linked: BoolProperty(name="Linked", default=True)
    keymap_style: EnumProperty(
        name="Shortcuts",
        items=[("PEGBAR", "Pegbar (keeps Blender keys)", "Only Pegbar's extra shortcuts (Alt+N new drawing, Alt+O onion skin, Alt+Space flip)"),
               ("TOONBOOM", "Toon Boom Harmony", "F/G drawings, , . frames, H/J layers, + - exposure, Alt+Shift+D duplicate. Brush size moves to Alt+F"),
               ("TVPAINT", "TVPaint", "Up/Down drawings, Ctrl+Up/Down layers, [ flip canvas, + - exposure")],
        default="PEGBAR", update=_keymap_style_update)
    xsheet_cols: IntProperty(name="Columns", min=2, max=10, default=5)
    onion_before: bpy.props.FloatVectorProperty(name="Onion before", subtype="COLOR", size=3,
                                                min=0.0, max=1.0, default=(0.9, 0.15, 0.15))
    onion_after: bpy.props.FloatVectorProperty(name="Onion after", subtype="COLOR", size=3,
                                               min=0.0, max=1.0, default=(0.15, 0.7, 0.25))
    light_opacity: bpy.props.FloatProperty(name="Fade", min=0.0, max=1.0, default=0.25,
                                           update=_light_opacity_update)
    audio_wave: BoolProperty(name="Waveform", default=True)
    wave_height: IntProperty(name="Waveform height", min=16, max=120, default=36)
    lip_step: IntProperty(name="Step", min=1, max=4, default=2)
    lip_sensitivity: bpy.props.FloatProperty(name="Sensitivity", min=0.3, max=3.0, default=1.0)
    field_chart: BoolProperty(name="Field chart", default=False)
    field_opacity: bpy.props.FloatProperty(name="Field chart opacity", min=0.05, max=1.0, default=0.35)
    layer_template: EnumProperty(name="Layer template", items=_template_items)
    auto_workspace: BoolProperty(name="Open 2D files in the Pegbar workspace", default=True)
    dock_panels: BoolProperty(name="Pegbar panels in the right column too", default=False)
    new_hold: EnumProperty(name="New drawings on", items=[("1", "1", ""), ("2", "2", ""), ("3", "3", ""), ("4", "4", "")], default="1")
    play_mode: EnumProperty(name="Play", items=_play_items, default=0)
    cycle_mode: EnumProperty(name="Cycle", items=_cycle_items, default=0)
    tc_show: BoolProperty(name="Show timing chart", default=False)
    tc_count: IntProperty(name="Inbetweens", min=1, max=12, default=3)
    tc_ease: EnumProperty(name="Spacing", items=_ease_items, default=0)
    tween_factor: bpy.props.FloatProperty(name="Favor", min=0.0, max=1.0, default=0.5)
    xsheet_rows: IntProperty(name="Rows", min=6, max=60, default=16)
    xsheet_offset: IntProperty(name="First layer", min=0, max=100, default=0)
    def draw(self, context):
        lay = self.layout
        lay.prop(self, "language")
        lay.prop(self, "keymap_style")
        lay.label(text="Pegbar · Coffee Cat Studio — coffeecat.com.br")
        row = lay.row(align=True)
        row.operator("wm.url_open", text=T("support_btn")).url = COFFEE_URL
        row.operator("wm.url_open", text="coffeecat.com.br/pegbar-blender", icon="URL").url = "https://coffeecat.com.br/pegbar-blender/"


classes = (
    PEGBAR_Preferences,
)


def register():
    for c in classes:
        if issubclass(c, bpy.types.Panel) and "draw_header" in c.__dict__:
            c.bl_label = ""   # the translated title comes from draw_header
        bpy.utils.register_class(c)


def unregister():
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
