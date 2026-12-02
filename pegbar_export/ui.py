# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
import bpy.utils.previews
from .common import P, PegbarPanel, T, active_gp, prefs


class PEGBAR_PT_bridge(PegbarPanel, bpy.types.Panel):
    bl_order = 100
    bl_label = "Bridge"
    bl_options = {"DEFAULT_CLOSED"}

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None and prefs() is not None

    def draw_header(self, context):
        self.layout.label(text=T("br"))

    def draw(self, context):
        lay = self.layout
        pr = P()
        lay.prop(pr, "bridge_target", text="")
        lay.row(align=True).prop(pr, "bridge_scope", expand=True)
        if pr.bridge_target == "PSD":
            lay.prop(pr, "bridge_open", text=T("br_open"))
        col = lay.column(align=True)
        for line in T("br_hint_" + pr.bridge_target).split("|"):
            col.label(text=line)
        r = lay.row()
        r.scale_y = 1.3
        r.operator("pegbar.bridge_export", text=T("br_send"), icon="EXPORT")
        lay.separator()
        lay.label(text=T("br_back"), icon="IMPORT")
        lay.operator("pegbar.bridge_import", text=T("br_import"), icon="IMAGE_DATA")


class PEGBAR_PT_export(PegbarPanel, bpy.types.Panel):
    bl_order = 99
    bl_label = "Export"

    def draw_header(self, context):
        self.layout.label(text=T("export"))

    def draw(self, context):
        lay = self.layout
        if prefs() is None:
            return
        pr = P()
        lay.prop(pr, "export_format", text="")
        lay.prop(pr, "export_dir", text=T("exp_folder"))
        col = lay.column(align=True)
        if pr.export_format in {"PNG", "DRAWINGS"}:
            if pr.export_format == "PNG":
                col.prop(pr, "export_transparent", text=T("exp_transp"))
        if pr.export_format == "GIF":
            col.prop(pr, "gif_width", text=T("gif_width"))
        col.prop(pr, "export_fast", text=T("exp_fast"))
        if pr.export_format != "DRAWINGS":
            col.prop(pr, "export_until_last", text=T("exp_last"))
        row = lay.row()
        row.scale_y = 1.4
        row.operator("pegbar.export", text=T("exp_go"), icon="EXPORT")


classes = (
    PEGBAR_PT_bridge,
    PEGBAR_PT_export,
)


def register():
    for c in classes:
        if issubclass(c, bpy.types.Panel) and "draw_header" in c.__dict__:
            c.bl_label = ""   # the translated title comes from draw_header
        bpy.utils.register_class(c)


def unregister():
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
