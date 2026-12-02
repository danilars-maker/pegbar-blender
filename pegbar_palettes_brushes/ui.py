# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
import bpy.utils.previews
from .common import P, PegbarPanel, T, active_gp, prefs
from .brush_ops import LIB_PREFIX, _lib_cache
from .palette_ops import _active_brush, _pal_lib, palettes_of, swatch_icon, swatch_line


class PEGBAR_PT_brushes(PegbarPanel, bpy.types.Panel):
    bl_order = 98
    bl_label = "Brushes"
    bl_options = {"DEFAULT_CLOSED"}

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None

    def draw_header(self, context):
        self.layout.label(text=T("brushes"))

    def draw(self, context):
        lay = self.layout
        row = lay.row(align=True)
        row.operator("pegbar.import_brushes", text=T("import_brushes"), icon="IMPORT")
        row.operator("pegbar.scan_brushes", text="", icon="FILE_REFRESH")
        active = context.tool_settings.gpencil_paint.brush if context.tool_settings.gpencil_paint else None
        col = lay.column(align=True)
        last_file = None
        for fn, name in _lib_cache:
            if fn != last_file:
                col.label(text=fn[len(LIB_PREFIX):-6], icon="ASSET_MANAGER")
                last_file = fn
            op = col.operator("pegbar.use_brush", text=name, icon="BRUSH_DATA",
                              depress=bool(active and active.name == name))
            op.file, op.name = fn, name
        if not _lib_cache:
            lay.label(text=T("no_brushes"), icon="INFO")


class PEGBAR_PT_colors(PegbarPanel, bpy.types.Panel):
    bl_order = 83
    bl_label = "Colors"

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None

    def draw_header(self, context):
        self.layout.label(text=T("colors"))

    def draw(self, context):
        lay = self.layout
        ob = active_gp(context)
        row = lay.row(align=True)
        row.operator("pegbar.palette_import", text=T("pal_import"), icon="IMPORT")
        groups = palettes_of(ob)
        if not groups:
            row.operator("pegbar.swatch_add", text="", icon="ADD").palette = ""
            lay.label(text=T("pal_none"), icon="INFO")
        active_line = swatch_line(ob.active_material)
        cols = P().swatch_cols if prefs() is not None else 6
        for pname, lines in groups.items():
            head = lay.row(align=True)
            head.label(text=pname or T("colors"), icon="COLOR")
            head.operator("pegbar.swatch_add", text="", icon="ADD").palette = pname
            head.operator("pegbar.palette_save", text="", icon="FILE_TICK").palette = pname
            head.operator("pegbar.palette_export", text="", icon="EXPORT").palette = pname
            grid = lay.grid_flow(row_major=True, columns=cols, even_columns=True, even_rows=True, align=True)
            for m in lines:
                op = grid.operator("pegbar.swatch_use", text="", icon_value=swatch_icon(m),
                                   depress=(m == active_line))
                op.name = m.name
        if active_line is not None:
            box = lay.box()
            r = box.row(align=True)
            r.prop(active_line.grease_pencil, "color", text="")
            r.prop(active_line, '["pegbar_name"]', text="")
            brush = _active_brush(context)
            mode = T("pal_fill") if brush is not None and brush.gpencil_brush_type == "FILL" else T("pal_line")
            box.label(text=f"{mode} · {T('pal_hint')}", icon="INFO")
            if context.mode == "EDIT_GREASE_PENCIL":
                box.operator("pegbar.swatch_assign", text=T("pal_assign"), icon="BRUSH_DATA")
        if _pal_lib:
            head = lay.row(align=True)
            head.label(text=T("pal_lib"), icon="ASSET_MANAGER")
            head.operator("pegbar.palette_scan", text="", icon="FILE_REFRESH")
            col = lay.column(align=True)
            for name, path in _pal_lib:
                col.operator("pegbar.palette_load", text=name, icon="COLOR").path = path


class PEGBAR_PT_stroke(PegbarPanel, bpy.types.Panel):
    bl_order = 84
    bl_label = "Stroke"
    bl_options = {"DEFAULT_CLOSED"}

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None and prefs() is not None

    def draw_header(self, context):
        self.layout.label(text=T("stroke"))

    def draw(self, context):
        lay = self.layout
        pr = P()
        lay.label(text=T("stab"))
        lay.row(align=True).prop(pr, "stab_level", expand=True)
        lay.label(text=T("press"))
        lay.row(align=True).prop(pr, "press_curve", expand=True)
        brush = _active_brush(context)
        if brush is not None:
            col = lay.column(align=True)
            col.label(text=brush.name, icon="BRUSH_DATA")
            r = col.row(align=True)
            r.prop(brush, "use_pressure_size", text=T("press_size"), toggle=True)
            r.prop(brush, "use_pressure_strength", text=T("press_strength"), toggle=True)
            if brush.use_smooth_stroke:
                col.prop(brush, "smooth_stroke_radius", text=T("stab_radius"))
        lay.operator("pegbar.stroke_all", text=T("stroke_all"), icon="BRUSHES_ALL")
        lay.prop(pr, "stroke_auto", text=T("stroke_auto"))


classes = (
    PEGBAR_PT_brushes,
    PEGBAR_PT_colors,
    PEGBAR_PT_stroke,
)


def register():
    for c in classes:
        if issubclass(c, bpy.types.Panel) and "draw_header" in c.__dict__:
            c.bl_label = ""   # the translated title comes from draw_header
        bpy.utils.register_class(c)


def unregister():
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
