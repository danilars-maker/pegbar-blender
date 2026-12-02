# SPDX-License-Identifier: GPL-3.0-or-later
import math
import bpy
import bpy.utils.previews
from bpy.props import BoolProperty
from .common import KEY_ICONS, P, T, active_gp, active_layer, drawing_frame_at, frame_numbers, prefs
from .thumbs import layer_window, thumbnail_icon
from .trace_cycles import shifted_drawings
from .audio import PHONEMES, lib_get, lib_sorted, sound_strips
from .timing import hold_of
from .pose_tools import FORMATS, PIVOT_POINTS, SYM_NAME
from .ui_2d import WORKSPACE_NAME, _view3d_space


# ---------------------------------------------------------------------------
# UI
# ---------------------------------------------------------------------------

class PegbarPanel:
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Pegbar"


class PEGBAR_PT_main(PegbarPanel, bpy.types.Panel):
    bl_order = 81
    bl_label = "Pegbar"

    def draw(self, context):
        lay = self.layout
        ob = active_gp(context)
        row = lay.row(align=True)
        row.scale_y = 1.3
        ws_open = context.window.workspace.name == WORKSPACE_NAME
        row.operator("pegbar.workspace", text=T("workspace"), icon="WORKSPACE", depress=ws_open)
        if context.space_data and context.space_data.type == "VIEW_3D":
            row.operator("pegbar.clean_view", text="", icon="GRID",
                         depress=not context.space_data.overlay.show_floor)
        if ob is None:
            lay.label(text=T("no_gp"), icon="INFO")
            lay.operator("pegbar.setup_scene", text=T("setup"), icon="OUTLINER_OB_GREASEPENCIL")
            return
        layer = ob.data.layers.active
        if layer is None:
            lay.label(text=T("no_layer"), icon="INFO")
            return

        if context.scene.camera and context.scene.camera.scale.x < 0:
            box = lay.box()
            box.alert = True
            box.label(text=T("flipped"), icon="ERROR")

        if shifted_drawings(ob):
            box = lay.box()
            box.alert = True
            box.label(text=T("shift_on"), icon="ERROR")
            box.operator("pegbar.shift_reset", text=T("shift_reset"), icon="LOOP_BACK")

        lay.label(text=f"{T('layer')}: {layer.name}", icon="OUTLINER_DATA_GP_LAYER")

        # --- Timeline strip ------------------------------------------------
        cur = context.scene.frame_current
        nums = frame_numbers(layer)
        index = {n: i + 1 for i, n in enumerate(nums)}
        visible = drawing_frame_at(layer, cur)
        wm = context.window_manager
        cols = P().columns
        start = max(context.scene.frame_start, cur - cols // 2)
        thumb_win = None
        if P().thumbs and P().thumb_fit == "LAYER":
            thumb_win = layer_window(ob, layer)
        wm = context.window_manager
        box = lay.box()
        grid = box.grid_flow(row_major=True, columns=cols, even_columns=True, align=True)
        for f in range(start, start + cols * 2):
            cell = grid.column(align=True)
            if f in index:
                ktype = layer.get_frame_at(f).keyframe_type
                txt, icon = str(index[f]), KEY_ICONS.get(ktype, "KEYTYPE_KEYFRAME_VEC")
            elif nums and f > nums[0]:
                txt, icon = "·", "NONE"
            else:
                txt, icon = " ", "NONE"
            if P().thumbs:
                icon_id = thumbnail_icon(context, ob, layer, f, thumb_win) if f in index else 0
                if icon_id:
                    cell.template_icon(icon_value=icon_id, scale=P().thumb_scale)
                else:
                    sub = cell.column()
                    sub.scale_y = P().thumb_scale * 0.6
                    sub.label(text="—" if txt == "·" else "")
            op = cell.operator("pegbar.goto", text=txt, icon=icon, depress=(f == cur))
            op.frame = f
        row = box.row(align=True)
        row.operator("pegbar.jump", text="", icon="TRIA_LEFT").direction = "PREV"
        row.operator("screen.frame_offset", text="", icon="FRAME_PREV").delta = -1
        row.label(text=f"{cur}  ({T('drawing')} {index.get(visible, '–')})")
        row.operator("screen.frame_offset", text="", icon="FRAME_NEXT").delta = 1
        row.operator("pegbar.jump", text="", icon="TRIA_RIGHT").direction = "NEXT"
        row = box.row(align=True)
        row.prop(P(), "thumbs", text=T("thumbs"), icon="IMAGE_DATA")
        if P().thumbs:
            row.prop(P(), "thumb_fit", text="")
            row = box.row(align=True)
            row.prop(P(), "thumb_scale", text=T("size"))
            row.prop(P(), "columns", text=T("columns"))
        if prefs() is not None:
            box.prop(P(), "keymap_style", text=T("keymap"), icon="KEYINGSET")
        row = box.row(align=True)
        row.prop(P(), "dope_thumbs", text=T("dope_thumbs"), icon="ACTION")
        if P().dope_thumbs:
            row.prop(P(), "dope_height", text="")


class PEGBAR_PT_drawing(PegbarPanel, bpy.types.Panel):
    bl_order = 82
    bl_label = "Drawing"
    bl_parent_id = "PEGBAR_PT_main"

    @classmethod
    def poll(cls, context):
        return active_layer(context) is not None

    def draw_header(self, context):
        self.layout.label(text=T("drawing"))

    def draw(self, context):
        col = self.layout.column(align=True)
        r = col.row(align=True)
        r.operator("pegbar.new_drawing", text=T("new"), icon="ADD")
        r.operator("pegbar.duplicate_drawing", text=T("duplicate"), icon="DUPLICATE")
        r = col.row(align=True)
        r.operator("pegbar.cut_drawing", text=T("cut"), icon="X")
        r.operator("pegbar.copy_drawing", text=T("copy"), icon="COPYDOWN")
        r.operator("pegbar.paste_drawing", text=T("paste"), icon="PASTEDOWN")
        col.operator("pegbar.delete_drawing", text=T("delete"), icon="TRASH")

        self.layout.label(text=T("labels"))
        grid = self.layout.grid_flow(columns=3, even_columns=True, align=True)
        for key in ("KEYFRAME", "EXTREME", "BREAKDOWN", "MOVING_HOLD", "JITTER"):
            grid.operator("pegbar.label", text=T(key), icon=KEY_ICONS[key]).label = key


class PEGBAR_PT_exposure(PegbarPanel, bpy.types.Panel):
    bl_order = 90
    bl_label = "Exposure"
    bl_parent_id = "PEGBAR_PT_main"

    @classmethod
    def poll(cls, context):
        return active_layer(context) is not None

    def draw_header(self, context):
        self.layout.label(text=T("exposure"))

    def draw(self, context):
        wm = context.window_manager
        lay = self.layout
        row = lay.row(align=True)
        for n in (1, 2, 3, 4):
            op = row.operator("pegbar.exposure", text=f"{n}s")
            op.step, op.from_here = n, wm.pegbar_from_here
        lay.prop(wm, "pegbar_from_here", text=T("from_here"))
        row = lay.row(align=True)
        row.operator("pegbar.hold", text=T("hold_less"), icon="REMOVE").delta = -1
        row.operator("pegbar.hold", text=T("hold_more"), icon="ADD").delta = 1
        layer = active_layer(context)
        src = drawing_frame_at(layer, context.scene.frame_current)
        h = hold_of(layer, src) if src is not None else None
        row = lay.row(align=True)
        row.operator("pegbar.hold_set", text=f"{T('hold_len')}: {h if h else '-'}", icon="TIME")
        row.operator("pegbar.split_hold", text=T("split"), icon="MOD_EDGESPLIT")
        if prefs() is not None:
            row = lay.row(align=True)
            row.label(text=T("new_hold"))
            row.prop(P(), "new_hold", expand=True)
        row = lay.row(align=True)
        row.operator("pegbar.retime", text=T("retime"), icon="ARROW_LEFTRIGHT")
        row.operator("pegbar.timing_copy", text="", icon="COPYDOWN")
        row.operator("pegbar.timing_paste", text="", icon="PASTEDOWN")


class PEGBAR_PT_onion(PegbarPanel, bpy.types.Panel):
    bl_order = 94
    bl_label = "Onion skin"
    bl_parent_id = "PEGBAR_PT_main"

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None

    def draw_header(self, context):
        self.layout.label(text=T("onion"))

    def draw(self, context):
        row = self.layout.row(align=True)
        row.operator("pegbar.onion", text=T("off")).preset = "OFF"
        for n in ("1", "2", "3"):
            row.operator("pegbar.onion", text=f"{n}|{n}").preset = n
        self.layout.operator("pegbar.onion", text=T("keys_only"),
                             icon="KEYTYPE_KEYFRAME_VEC").preset = "KEYS"
        gp = active_gp(context).data
        col = self.layout.column(align=True)
        col.prop(gp, "use_ghost_custom_colors", text=T("on_colors"))
        sub = col.row(align=True)
        sub.active = gp.use_ghost_custom_colors
        sub.prop(gp, "before_color", text=T("on_before"))
        sub.prop(gp, "after_color", text=T("on_after"))
        col = self.layout.column(align=True)
        col.prop(gp, "onion_factor", text=T("on_strength"), slider=True)
        col.prop(gp, "use_onion_fade", text=T("on_fade"))
        self.layout.operator("pegbar.onion_default", text=T("on_default"), icon="FILE_TICK")


class PEGBAR_PT_cycle(PegbarPanel, bpy.types.Panel):
    bl_order = 92
    bl_label = "Cycle"
    bl_parent_id = "PEGBAR_PT_main"

    @classmethod
    def poll(cls, context):
        return active_layer(context) is not None

    def draw_header(self, context):
        self.layout.label(text=T("cycle"))

    def draw(self, context):
        wm = context.window_manager
        layer = active_layer(context)
        nums = frame_numbers(layer)
        lay = self.layout
        row = lay.row(align=True)
        start = wm.pegbar_cycle_start
        label = f"{T('drawing')} {nums.index(start) + 1}" if start in nums else "–"
        row.label(text=f"{T('cycle_start')}: {label}")
        row.operator("pegbar.cycle_mark", text=T("cycle_mark"), icon="TRACKING_BACKWARDS_SINGLE")
        row = lay.row(align=True)
        row.prop(P(), "cycle_repeats", text=T("repeats"))
        op = row.operator("pegbar.cycle", text=T("cycle_make"), icon="FILE_REFRESH")
        op.repeats, op.linked = P().cycle_repeats, P().cycle_linked
        lay.row(align=True).prop(P(), "cycle_mode", expand=True)
        lay.prop(P(), "cycle_linked", text=T("linked"))


def draw_xsheet(layout, context):
    ob = active_gp(context)
    if ob is None:
        layout.label(text=T("no_gp"), icon="INFO")
        return
    pr = P()
    layers = list(ob.data.layers)[::-1]   # top layer first, like the X-sheet columns
    off = max(0, min(pr.xsheet_offset, max(0, len(layers) - pr.xsheet_cols)))
    shown = layers[off:off + pr.xsheet_cols]
    active = ob.data.layers.active
    cur = context.scene.frame_current
    rows = pr.xsheet_rows
    start = max(context.scene.frame_start, cur - rows // 3)
    info = []
    for lay in shown:
        nums = frame_numbers(lay)
        info.append((lay, nums, {n: i + 1 for i, n in enumerate(nums)}))
    grid = layout.grid_flow(row_major=True, columns=len(shown) + 1, even_columns=False, align=True)
    grid.label(text="#")
    for lay, _n, _i in info:
        op = grid.operator("pegbar.cell", text=lay.name[:8], depress=(lay == active),
                           icon="HIDE_ON" if lay.hide else "NONE")
        op.layer, op.frame = lay.name, cur
    for f in range(start, start + rows):
        op = grid.operator("pegbar.goto", text=str(f), depress=(f == cur), emboss=(f == cur))
        op.frame = f
        for lay, nums, index in info:
            if f in index:
                fr = lay.get_frame_at(f)
                empty = fr.drawing is None or len(fr.drawing.strokes) == 0
                txt = "×" if empty else str(index[f])
                icon = KEY_ICONS.get(fr.keyframe_type, "NONE")
            elif nums and nums[0] < f <= context.scene.frame_end:
                txt, icon = "│", "NONE"
            else:
                txt, icon = "", "NONE"
            op = grid.operator("pegbar.cell", text=txt, icon=icon,
                               depress=(f == cur and lay == active))
            op.layer, op.frame = lay.name, f
    row = layout.row(align=True)
    if len(layers) > pr.xsheet_cols:
        row.prop(pr, "xsheet_offset", text=T("layer"))
    row.prop(pr, "xsheet_rows", text=T("frame"))
    row = layout.row(align=True)
    row.operator("pegbar.frame_all", text=T("ins_frame"), icon="ADD").delta = 1
    row.operator("pegbar.frame_all", text=T("del_frame"), icon="REMOVE").delta = -1
    row = layout.row(align=True)
    row.operator("pegbar.move_drawing", text="", icon="TRIA_LEFT").delta = -1
    row.label(text=T("move_draw"))
    row.operator("pegbar.move_drawing", text="", icon="TRIA_RIGHT").delta = 1


class PEGBAR_PT_xsheet(PegbarPanel, bpy.types.Panel):
    bl_order = 91
    bl_label = "X-sheet"
    bl_parent_id = "PEGBAR_PT_main"
    bl_options = {"DEFAULT_CLOSED"}

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None

    def draw_header(self, context):
        self.layout.label(text=T("xsheet"))

    def draw(self, context):
        draw_xsheet(self.layout, context)


class PEGBAR_PT_xsheet_dope(bpy.types.Panel):
    bl_order = 104
    bl_space_type = "DOPESHEET_EDITOR"
    bl_region_type = "UI"
    bl_category = "Pegbar"
    bl_label = "X-sheet"

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None

    def draw_header(self, context):
        self.layout.label(text=T("xsheet"))

    def draw(self, context):
        draw_xsheet(self.layout, context)


class PEGBAR_PT_audio(PegbarPanel, bpy.types.Panel):
    bl_order = 86
    bl_label = "Audio"
    bl_parent_id = "PEGBAR_PT_main"
    bl_options = {"DEFAULT_CLOSED"}

    def draw_header(self, context):
        self.layout.label(text=T("audio"))

    def draw(self, context):
        lay = self.layout
        scene = context.scene
        lay.operator("pegbar.audio_import", text=T("audio_import"), icon="SOUND")
        strips = sound_strips(scene)
        col = lay.column(align=True)
        for s in strips:
            r = col.row(align=True)
            r.prop(s, "mute", text="", icon="HIDE_ON" if s.mute else "HIDE_OFF", emboss=False)
            r.label(text=s.name)
            r.prop(s, "volume", text="")
            r.operator("pegbar.audio_remove", text="", icon="X").name = s.name
        r = lay.row(align=True)
        r.prop(scene, "use_audio_scrub", text=T("audio_scrub"), toggle=True, icon="PLAY_SOUND")
        if prefs() is not None:
            r.prop(P(), "audio_wave", text=T("audio_wave"), toggle=True, icon="RNDCURVE")


def _lib_cell(layout, context, ob, layer, name, frame, win, current):
    cell = layout.column(align=True)
    icon = thumbnail_icon(context, ob, layer, frame, win)
    if icon:
        cell.template_icon(icon_value=icon, scale=2.6)
    r = cell.row(align=True)
    r.operator("pegbar.lib_place", text=name, depress=current).name = name
    op = r.operator("pegbar.lib_rename", text="", icon="GREASEPENCIL")
    op.name = name
    r.operator("pegbar.lib_remove", text="", icon="X").name = name


def _current_lib_frame(ob, layer, scene):
    fr = layer.get_frame_at(scene.frame_current)
    if fr is None or fr.drawing is None:
        return None
    for name, f in lib_get(ob, layer).items():
        lf = layer.get_frame_at(f)
        if lf is not None and lf.drawing == fr.drawing:
            return f
    return None


class PEGBAR_PT_library(PegbarPanel, bpy.types.Panel):
    bl_order = 85
    bl_label = "Library"
    bl_parent_id = "PEGBAR_PT_main"
    bl_options = {"DEFAULT_CLOSED"}

    @classmethod
    def poll(cls, context):
        return active_layer(context) is not None

    def draw_header(self, context):
        self.layout.label(text=T("lib"))

    def draw(self, context):
        lay = self.layout
        ob, layer = active_gp(context), active_layer(context)
        lay.label(text=f"{T('layer')}: {layer.name}", icon="OUTLINER_DATA_GP_LAYER")
        lay.operator("pegbar.lib_store", text=T("lib_store"), icon="ADD")
        entries = [(n, f) for n, f in lib_sorted(lib_get(ob, layer)) if n not in PHONEMES]
        if not entries:
            lay.label(text=T("lib_hint"), icon="INFO")
            return
        win = layer_window(ob, layer)
        cur = _current_lib_frame(ob, layer, context.scene)
        grid = lay.grid_flow(row_major=True, columns=2, even_columns=True, align=False)
        for name, f in entries:
            _lib_cell(grid, context, ob, layer, name, f, win, f == cur)


class PEGBAR_PT_lipsync(PegbarPanel, bpy.types.Panel):
    bl_order = 87
    bl_label = "Lip-sync"
    bl_parent_id = "PEGBAR_PT_main"
    bl_options = {"DEFAULT_CLOSED"}

    @classmethod
    def poll(cls, context):
        return active_layer(context) is not None

    def draw_header(self, context):
        self.layout.label(text=T("lip"))

    def draw(self, context):
        lay = self.layout
        ob, layer = active_gp(context), active_layer(context)
        lay.label(text=f"{T('lip_layer')}: {layer.name}", icon="OUTLINER_DATA_GP_LAYER")
        entries = lib_get(ob, layer)
        win = layer_window(ob, layer)
        cur = _current_lib_frame(ob, layer, context.scene)
        grid = lay.grid_flow(row_major=True, columns=3, even_columns=True, align=False)
        for ph in PHONEMES:
            cell = grid.column(align=True)
            f = entries.get(ph)
            if f is not None:
                icon = thumbnail_icon(context, ob, layer, f, win)
                if icon:
                    cell.template_icon(icon_value=icon, scale=2.0)
                r = cell.row(align=True)
                r.operator("pegbar.lib_place", text=ph, depress=(f == cur)).name = ph
                op = r.operator("pegbar.lib_store", text="", icon="FILE_REFRESH")
                op.name, op.ask = ph, False
            else:
                op = cell.operator("pegbar.lib_store", text=f"{ph} +", icon="ADD")
                op.name, op.ask = ph, False
            cell.label(text=T("ph_" + ph))
        lay.separator()
        if prefs() is not None:
            r = lay.row(align=True)
            r.prop(P(), "lip_step", text=T("lip_step"))
            r.prop(P(), "lip_sensitivity", text=T("lip_sens"))
        r = lay.row()
        r.scale_y = 1.3
        r.operator("pegbar.lipsync_volume", text=T("lip_volume"), icon="SOUND")
        lay.operator("pegbar.lipsync_file", text=T("lip_file"), icon="IMPORT")
        lay.label(text=T("lip_tip"), icon="INFO")


class PEGBAR_PT_canvas(PegbarPanel, bpy.types.Panel):
    bl_order = 88
    bl_label = "Canvas"
    bl_parent_id = "PEGBAR_PT_main"
    bl_options = {"DEFAULT_CLOSED"}

    def draw_header(self, context):
        self.layout.label(text=T("canvas"))

    def draw(self, context):
        lay = self.layout
        wm = context.window_manager
        lay.label(text=f"{T('canvas_turn')}: {round(math.degrees(wm.pegbar_canvas_angle)) % 360}°")
        r = lay.row(align=True)
        r.operator("pegbar.canvas_rotate", text="", icon="LOOP_BACK").degrees = 15.0
        r.operator("pegbar.canvas_reset", text=T("canvas_reset"), icon="CAMERA_DATA")
        r.operator("pegbar.canvas_rotate", text="", icon="LOOP_FORWARDS").degrees = -15.0
        lay.label(text=T("canvas_hint"), icon="MOUSE_LMB_DRAG")
        if prefs() is not None:
            pr = P()
            r = lay.row(align=True)
            r.prop(pr, "field_chart", text=T("field"), toggle=True, icon="MESH_GRID")
            r.prop(pr, "field_opacity", text="")
            lay.separator()
            lay.label(text=T("format"), icon="IMAGE_PLANE")
            grid = lay.grid_flow(columns=3, even_columns=True, align=True)
            for k, (key, w, h) in FORMATS.items():
                grid.operator("pegbar.format", text=T(key), depress=(context.scene.render.resolution_x == w
                              and context.scene.render.resolution_y == h)).preset = k
            cam = context.scene.camera
            grid.operator("pegbar.safe_areas", text=T("safe"), icon="SELECT_SET",
                          depress=bool(cam and cam.type == "CAMERA" and cam.data.show_safe_areas))
            lay.separator()
            lay.label(text=T("pivot"), icon="PIVOT_CURSOR")
            grid = lay.grid_flow(columns=3, even_columns=True, align=True)
            icons = {"C": "DOT"}
            for pt in PIVOT_POINTS:
                grid.operator("pegbar.pivot", text="", icon=icons.get(pt, "DECORATE")).point = pt
            lay.operator("pegbar.pivot_clear", text=T("pivot_center"), icon="PIVOT_BOUNDBOX")
            lay.separator()
            lay.label(text=T("sym"), icon="MOD_MIRROR")
            ob = active_gp(context)
            mod = ob.modifiers.get(SYM_NAME) if ob else None
            r = lay.row(align=True)
            r.operator("pegbar.symmetry", text=T("sym_x"), depress=bool(mod and mod.use_axis_x)).axis = "X"
            r.operator("pegbar.symmetry", text=T("sym_z"), depress=bool(mod and mod.use_axis_z)).axis = "Z"
            r.operator("pegbar.symmetry_apply", text=T("sym_apply"), icon="CHECKMARK")
            lay.separator()
            lay.label(text=T("lt"), icon="RENDERLAYERS")
            r = lay.row(align=True)
            r.prop(pr, "layer_template", text="")
            r.operator("pegbar.layer_template", text="", icon="ADD")
            lay.operator("pegbar.layer_template_save", text=T("lt_save"), icon="FILE_TICK")


class PEGBAR_PT_settings(PegbarPanel, bpy.types.Panel):
    bl_order = 101
    bl_label = "Settings"
    bl_parent_id = "PEGBAR_PT_main"
    bl_options = {"DEFAULT_CLOSED"}

    @classmethod
    def poll(cls, context):
        return prefs() is not None

    def draw_header(self, context):
        self.layout.label(text=T("settings"))

    def draw(self, context):
        lay = self.layout
        pr = P()
        lay.prop(pr, "language", text="")
        lay.prop(pr, "keymap_style", text="")
        lay.prop(pr, "auto_workspace", text=T("auto_ws"))
        lay.prop(pr, "dock_panels", text=T("dock_opt"))
        lay.separator()
        lay.operator("pegbar.save_startup", text=T("startup_save"), icon="HOME")
        lay.operator("pegbar.restore_startup", text=T("startup_restore"), icon="LOOP_BACK")
        lay.label(text=T("startup_hint"), icon="INFO")
        lay.separator()
        lay.label(text=T("cfg"), icon="COMMUNITY")
        row = lay.row(align=True)
        row.operator("pegbar.settings_save", text=T("cfg_save"), icon="EXPORT")
        row.operator("pegbar.settings_load", text=T("cfg_load"), icon="IMPORT")
        lay.label(text=T("cfg_hint"), icon="INFO")


COFFEE_URL = "https://buymeacoffee.com/studiocoffeecat"


def wrap_text(text, width):
    import textwrap
    return textwrap.wrap(text, width) or [""]


class PEGBAR_PT_support(PegbarPanel, bpy.types.Panel):
    bl_order = 102
    bl_label = "Support Pegbar"
    bl_parent_id = "PEGBAR_PT_main"
    bl_options = {"DEFAULT_CLOSED"}

    @classmethod
    def poll(cls, context):
        return prefs() is not None

    def draw_header(self, context):
        self.layout.label(text=T("support"), icon="FUND")

    def draw(self, context):
        col = self.layout.column(align=True)
        for chunk in wrap_text(T("support_msg"), 38):
            col.label(text=chunk)
        self.layout.operator("wm.url_open", text=T("support_btn")).url = COFFEE_URL


class PEGBAR_PT_timing(PegbarPanel, bpy.types.Panel):
    bl_order = 89
    bl_label = "Inbetweens"
    bl_parent_id = "PEGBAR_PT_main"
    bl_options = {"DEFAULT_CLOSED"}

    @classmethod
    def poll(cls, context):
        return active_layer(context) is not None and prefs() is not None

    def draw_header(self, context):
        self.layout.label(text=T("tc"))

    def draw(self, context):
        lay = self.layout
        pr = P()
        lay.label(text=T("tween"), icon="IPO_EASE_IN_OUT")
        row = lay.row(align=True)
        row.prop(pr, "tween_factor", text=T("tween_favor"), slider=True)
        row.operator("pegbar.tween", text=T("tween_go"), icon="ADD")
        lay.separator()
        lay.label(text=T("tc_chart"), icon="SEQ_LUMA_WAVEFORM")
        r = lay.row(align=True)
        r.prop(pr, "tc_show", text=T("tc_show"), toggle=True, icon="HIDE_OFF" if pr.tc_show else "HIDE_ON")
        r.prop(pr, "tc_count", text=T("tc_count"))
        lay.prop(pr, "tc_ease", text="")
        r = lay.row()
        r.scale_y = 1.2
        r.operator("pegbar.timing_chart", text=T("tc_go"), icon="KEYTYPE_BREAKDOWN_VEC")
        lay.label(text=T("tc_hint"), icon="INFO")


class PEGBAR_PT_light(PegbarPanel, bpy.types.Panel):
    bl_order = 95
    bl_label = "Light table"
    bl_parent_id = "PEGBAR_PT_main"

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None

    def draw_header(self, context):
        self.layout.label(text=T("light"))

    def draw(self, context):
        lay = self.layout
        on = False
        v3d = _view3d_space(context)
        if v3d is not None:
            on = v3d.overlay.use_gpencil_fade_layers
        row = lay.row(align=True)
        row.operator("pegbar.light_toggle", text=T("light_on"), icon="LIGHT_SUN", depress=on)
        if prefs() is not None:
            row.prop(P(), "light_opacity", text="")
        row = lay.row(align=True)
        row.operator("pegbar.light_pin", text=T("light_pin"), icon="PINNED")
        row.operator("pegbar.light_clear", text=T("light_clear"), icon="X")


class PEGBAR_PT_flipping(PegbarPanel, bpy.types.Panel):
    bl_order = 93
    bl_label = "Flipping"
    bl_parent_id = "PEGBAR_PT_main"

    @classmethod
    def poll(cls, context):
        return active_layer(context) is not None

    def draw_header(self, context):
        self.layout.label(text=T("flipping"))

    def draw(self, context):
        wm = context.window_manager
        lay = self.layout
        row = lay.row(align=True)
        op = row.operator("pegbar.flip", text=T("flip_around"), icon="PLAY")
        op.mode, op.around, op.fps = "AROUND", P().flip_around, P().flip_fps
        op = row.operator("pegbar.flip", text=T("flip_keys"), icon="KEYTYPE_KEYFRAME_VEC")
        op.mode, op.around, op.fps = "KEYS", P().flip_around, P().flip_fps
        row = lay.row(align=True)
        row.prop(P(), "flip_around", text=T("drawings"))
        row.prop(P(), "flip_fps", text=T("speed"))
        lay.operator("pegbar.pose_test", text=T("pose_test"), icon="KEYTYPE_EXTREME_VEC")
        if prefs() is not None:
            row = lay.row(align=True)
            row.label(text=T("play_mode"))
            row.prop(P(), "play_mode", expand=True)


class PEGBAR_PT_shift(PegbarPanel, bpy.types.Panel):
    bl_order = 96
    bl_label = "Shift and Trace"
    bl_parent_id = "PEGBAR_PT_main"

    @classmethod
    def poll(cls, context):
        return active_layer(context) is not None

    def draw_header(self, context):
        self.layout.label(text=T("shift"))

    def draw(self, context):
        lay = self.layout
        row = lay.row(align=True)
        row.operator("pegbar.shift_trace", text=T("shift_prev"), icon="BACK").target = "PREV"
        row.operator("pegbar.shift_trace", text=T("shift_next"), icon="FORWARD").target = "NEXT"
        lay.operator("pegbar.shift_reset", text=T("shift_reset"), icon="LOOP_BACK")


class PEGBAR_PT_peg(PegbarPanel, bpy.types.Panel):
    bl_order = 97
    bl_label = "Layer pegbar"
    bl_parent_id = "PEGBAR_PT_main"
    bl_options = {"DEFAULT_CLOSED"}

    @classmethod
    def poll(cls, context):
        return active_layer(context) is not None

    def draw_header(self, context):
        self.layout.label(text=T("pegbar"))

    def draw(self, context):
        layer = active_layer(context)
        col = self.layout.column(align=True)
        col.prop(layer, "translation", index=0, text="X")
        col.prop(layer, "translation", index=2, text="Y")
        col.prop(layer, "rotation", index=1, text="°")
        col.prop(layer, "scale", index=0, text="↔")
        col.prop(layer, "scale", index=2, text="↕")
        row = self.layout.row(align=True)
        row.operator("pegbar.peg_key", text=T("key"), icon="KEY_HLT")
        row.operator("pegbar.peg_reset", text=T("reset"), icon="LOOP_BACK")
        self.layout.prop(layer, "parent")


class PEGBAR_PT_mirror(PegbarPanel, bpy.types.Panel):
    bl_order = 103
    bl_label = "Mirror"
    bl_parent_id = "PEGBAR_PT_main"

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None

    def draw_header(self, context):
        self.layout.label(text=T("mirror"))

    def draw(self, context):
        row = self.layout.row(align=True)
        row.operator("pegbar.flip_drawing", text=T("flip_draw"), icon="MOD_MIRROR")
        row.operator("pegbar.flip_view", text=T("flip_view"), icon="IMAGE_BACKGROUND")
        self.layout.separator()
        self.layout.operator("wm.url_open", text=T("coffee"), icon="FUND").url = COFFEE_URL


classes = (
    PEGBAR_PT_main,
    PEGBAR_PT_drawing,
    PEGBAR_PT_exposure,
    PEGBAR_PT_onion,
    PEGBAR_PT_cycle,
    PEGBAR_PT_xsheet,
    PEGBAR_PT_xsheet_dope,
    PEGBAR_PT_audio,
    PEGBAR_PT_library,
    PEGBAR_PT_lipsync,
    PEGBAR_PT_canvas,
    PEGBAR_PT_settings,
    PEGBAR_PT_support,
    PEGBAR_PT_timing,
    PEGBAR_PT_light,
    PEGBAR_PT_flipping,
    PEGBAR_PT_shift,
    PEGBAR_PT_peg,
    PEGBAR_PT_mirror,
)


def register():
    for c in classes:
        if issubclass(c, bpy.types.Panel) and "draw_header" in c.__dict__:
            c.bl_label = ""   # the translated title comes from draw_header
        bpy.utils.register_class(c)
    bpy.types.WindowManager.pegbar_from_here = BoolProperty(default=False)


def unregister():
    del bpy.types.WindowManager.pegbar_from_here
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
