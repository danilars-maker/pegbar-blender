# SPDX-License-Identifier: GPL-3.0-or-later
import os
import bpy
import bpy.utils.previews
from bpy.props import BoolProperty
from .common import P, T, active_gp, active_layer, prefs


# ---------------------------------------------------------------------------
# 2D interface: inside the "Pegbar 2D" workspace the 3D view and the dope sheet get
# headers made for animators, and the right column becomes a Pegbar dock (Properties
# editor, Tool tab). "Show 3D" brings Blender's own headers back at any time.
# ---------------------------------------------------------------------------

_orig_draw = {}


def in_pegbar_ui(context):
    try:
        return (context.workspace is not None and context.workspace.name == WORKSPACE_NAME
                and not context.window_manager.pegbar_full_ui)
    except AttributeError:
        return False


def _view3d_space(context):
    for area in context.screen.areas if context.screen else []:
        if area.type == "VIEW_3D":
            return area.spaces.active
    return None


def draw_pegbar_view_header(layout, context):
    ob = active_gp(context)
    wm = context.window_manager
    row = layout.row(align=True)
    for mode, ctx_mode, key, icon in (("PAINT_GREASE_PENCIL", "PAINT_GREASE_PENCIL", "m_draw", "GREASEPENCIL"),
                                      ("EDIT", "EDIT_GREASE_PENCIL", "m_edit", "EDITMODE_HLT"),
                                      ("OBJECT", "OBJECT", "m_move", "OBJECT_DATAMODE")):
        sub = row.row(align=True)
        sub.enabled = ob is not None
        op = sub.operator("object.mode_set", text=T(key), icon=icon, depress=(context.mode == ctx_mode))
        op.mode = mode
    row = layout.row(align=True)
    row.operator("ed.undo", text="", icon="LOOP_BACK")
    row.operator("ed.redo", text="", icon="LOOP_FORWARDS")
    layout.separator()
    if ob is not None and ob.data.layers.active is not None:
        row = layout.row(align=True)
        row.operator("pegbar.layer_step", text="", icon="TRIA_UP").direction = -1
        row.label(text=ob.data.layers.active.name, icon="OUTLINER_DATA_GP_LAYER")
        row.operator("pegbar.layer_step", text="", icon="TRIA_DOWN").direction = 1
        row = layout.row(align=True)
        row.operator("pegbar.new_drawing", text=T("h_new"), icon="ADD")
        row.operator("pegbar.duplicate_drawing", text=T("h_dup"), icon="DUPLICATE")
    layout.separator()
    space = context.space_data
    row = layout.row(align=True)
    if space is not None and space.type == "VIEW_3D":
        row.operator("pegbar.onion_toggle", text=T("h_onion"), icon="ONIONSKIN_ON",
                     depress=space.overlay.use_gpencil_onion_skin)
        ob = active_gp(context)
        if ob is not None and space.overlay.use_gpencil_onion_skin and ob.data.use_ghost_custom_colors:
            sw = row.row(align=True)
            sw.scale_x = 0.35
            sw.prop(ob.data, "before_color", text="")
            sw.prop(ob.data, "after_color", text="")
        row.operator("pegbar.light_toggle", text=T("h_light"), icon="LIGHT_SUN",
                     depress=space.overlay.use_gpencil_fade_layers)
    row.operator("pegbar.flip_view", text=T("h_mirror"), icon="MOD_MIRROR")
    row = layout.row(align=True)
    row.operator("pegbar.canvas_rotate", text="-15°").degrees = 15.0
    row.operator("pegbar.canvas_reset", text="", icon="CAMERA_DATA")
    row.operator("pegbar.canvas_rotate", text="+15°").degrees = -15.0
    if prefs() is not None:
        layout.prop(P(), "field_chart", text=T("h_grid"), icon="MESH_GRID", toggle=True)
    layout.separator_spacer()
    if space is not None and space.type == "VIEW_3D":
        layout.prop(space, "show_region_ui", text="", icon="MENU_PANEL")
    layout.prop(wm, "pegbar_full_ui", text=T("show_3d"), icon="VIEW3D", toggle=True)


def draw_pegbar_dope_header(layout, context):
    scene = context.scene
    screen = context.screen
    wm = context.window_manager
    row = layout.row(align=True)
    row.operator("screen.frame_jump", text="", icon="REW").end = False
    row.operator("screen.keyframe_jump", text="", icon="PREV_KEYFRAME").next = False
    if screen is not None and screen.is_animation_playing:
        row.operator("screen.animation_cancel", text="", icon="PAUSE").restore_frame = False
    else:
        row.operator("screen.animation_play", text="", icon="PLAY")
    row.operator("screen.keyframe_jump", text="", icon="NEXT_KEYFRAME").next = True
    row.operator("screen.frame_jump", text="", icon="FF").end = True
    row = layout.row(align=True)
    row.scale_x = 0.8
    row.prop(scene, "frame_current", text="")
    layout.separator()
    row = layout.row(align=True)
    row.scale_x = 0.9
    row.prop(scene, "frame_start", text=T("t_start"))
    row.prop(scene, "frame_end", text=T("t_end"))
    row = layout.row(align=True)
    row.scale_x = 0.7
    row.prop(scene.render, "fps", text="fps")
    layout.separator()
    if active_layer(context) is not None:
        row = layout.row(align=True)
        row.operator("pegbar.new_drawing", text=T("new"), icon="ADD")
        row.operator("pegbar.duplicate_drawing", text="", icon="DUPLICATE")
        row = layout.row(align=True)
        row.operator("pegbar.hold", text="", icon="REMOVE").delta = -1
        row.label(text=T("t_hold"))
        row.operator("pegbar.hold", text="", icon="ADD").delta = 1
        row = layout.row(align=True)
        row.operator("pegbar.frame_all", text=T("t_insert"), icon="TRIA_RIGHT").delta = 1
        row.operator("pegbar.frame_all", text="", icon="TRIA_LEFT").delta = -1
    layout.separator_spacer()
    space = context.space_data
    if space is not None and space.type == "DOPESHEET_EDITOR":
        layout.prop(space, "show_region_ui", text=T("xsheet"), icon="SPREADSHEET", toggle=True)
    layout.prop(wm, "pegbar_full_ui", text=T("show_3d"), icon="VIEW3D", toggle=True)


def _view3d_header_draw(self, context):
    if in_pegbar_ui(context) and context.mode != "EDIT_GREASE_PENCIL":
        draw_pegbar_view_header(self.layout, context)
    else:
        _orig_draw["VIEW3D_HT_header"](self, context)


def _dope_header_draw(self, context):
    space = context.space_data
    if in_pegbar_ui(context) and space is not None and getattr(space, "ui_mode", "") == "GPENCIL":
        draw_pegbar_dope_header(self.layout, context)
    else:
        _orig_draw["DOPESHEET_HT_header"](self, context)


def patch_headers():
    for name, fn in (("VIEW3D_HT_header", _view3d_header_draw), ("DOPESHEET_HT_header", _dope_header_draw)):
        cls = getattr(bpy.types, name, None)
        if cls is None or name in _orig_draw:
            continue
        _orig_draw[name] = cls.draw
        cls.draw = fn


def unpatch_headers():
    for name, fn in list(_orig_draw.items()):
        cls = getattr(bpy.types, name, None)
        if cls is not None:
            cls.draw = fn
    _orig_draw.clear()


def _full_ui_update(self, context):
    for win in context.window_manager.windows:
        if win.workspace.name == WORKSPACE_NAME:
            for area in win.screen.areas:
                if area.type == "VIEW_3D":
                    clean_3d_view(area.spaces.active, not self.pegbar_full_ui, sidebar=area.spaces.active.show_region_ui)
                area.tag_redraw()


# --- Pegbar dock: the Pegbar panels again, inside the Properties editor (Tool tab) ----

_dock_classes = []


def _dock_poll(base):
    orig = getattr(base, "poll", None)

    def poll(cls, context):
        sp = context.space_data
        if sp is None or sp.type != "PROPERTIES" or not in_pegbar_ui(context):
            return False
        if prefs() is None or not P().dock_panels:
            return False
        return orig(context) if orig is not None else True
    return classmethod(poll)


def make_dock_panels(panel_classes):
    """Copies of the sidebar panels for the Properties editor, so the right column works like
    the docks of Toon Boom, Animate or Krita."""
    made = {}
    for c in panel_classes:
        if c.__name__ in ("PEGBAR_PT_xsheet_dope",):
            continue
        name = "PEGBAR_PT_dock_" + c.__name__[len("PEGBAR_PT_"):]
        # The Properties editor's Tool tab shows the 3D view sidebar panels of the "Tool" category;
        # the poll keeps these copies out of the sidebar itself and out of other workspaces.
        attrs = {"bl_space_type": "VIEW_3D", "bl_region_type": "UI", "bl_category": "Tool",
                 "bl_idname": name, "bl_label": c.__dict__.get("bl_label", getattr(c, "bl_label", "")),
                 "bl_options": set(getattr(c, "bl_options", set())), "poll": _dock_poll(c)}
        parent = getattr(c, "bl_parent_id", "")
        if parent:
            attrs["bl_parent_id"] = "PEGBAR_PT_dock_" + parent[len("PEGBAR_PT_"):]
        for key in ("draw", "draw_header"):
            fn = c.__dict__.get(key) or next((k.__dict__[key] for k in c.__mro__ if key in k.__dict__), None)
            if fn is not None:
                attrs[key] = fn
        # a fresh Panel class (not a subclass of the registered one, which would confuse Blender)
        made[c.__name__] = type(name, (bpy.types.Panel,), attrs)
    return list(made.values())


def configure_dock(screen):
    """Right column: layers on top (object data tab), Pegbar dock below (tool tab)."""
    view = next((a for a in screen.areas if a.type == "VIEW_3D"), None)
    right = [a for a in screen.areas if a.type in {"PROPERTIES", "OUTLINER"}
             and view is not None and a.x >= view.x + view.width - 4]
    if not right:
        return False
    right.sort(key=lambda a: a.height, reverse=True)
    wanted = [(right[0], "TOOL")] + [(a, "DATA") for a in right[1:]]
    for area, _ctx in wanted:
        if area.ui_type != "PROPERTIES":
            area.ui_type = "PROPERTIES"

    def _contexts():
        for area, ctx in wanted:
            try:
                area.spaces.active.context = ctx
                area.tag_redraw()
            except (AttributeError, TypeError, ReferenceError):
                pass
        return None
    _contexts()
    bpy.app.timers.register(_contexts, first_interval=0.2)     # a changed editor is live only after a redraw
    return True


# ---------------------------------------------------------------------------
# Pegbar 2D workspace: one click to a clean 2D animation screen
# ---------------------------------------------------------------------------

WORKSPACE_NAME = "Pegbar 2D"


def _template_blend():
    base = bpy.utils.resource_path("LOCAL")
    for sub in ("bl_app_templates_system",):
        p = os.path.join(base, "scripts", "startup", sub, "2D_Animation", "startup.blend")
        if os.path.isfile(p):
            return p
    return None


def clean_3d_view(space, clean=True, sidebar=True):
    """Hide everything that makes the viewport look like a 3D program."""
    ov = space.overlay
    for attr in ("show_floor", "show_axis_x", "show_axis_y", "show_axis_z",
                 "show_cursor", "show_object_origins", "show_extras"):
        if hasattr(ov, attr):
            setattr(ov, attr, not clean)
    space.show_gizmo_navigate = not clean
    for attr in ("show_object_viewport_mesh", "show_object_viewport_light"):
        if hasattr(space, attr):
            setattr(space, attr, not clean)
    space.show_region_ui = sidebar or not clean
    space.show_region_toolbar = True


def _set_tab(area, tab="Pegbar"):
    for region in area.regions:
        if region.type == "UI":
            try:
                region.active_panel_category = tab
            except Exception:
                pass


def configure_pegbar_screen(screen, scene):
    configure_dock(screen)
    docked = False      # the Pegbar sidebar stays open next to the canvas, as the easy guide
    cam = scene.camera
    if cam is not None and cam.type == "CAMERA":
        cam.data.show_passepartout = True
        cam.data.passepartout_alpha = 0.85
    for area in screen.areas:
        space = area.spaces.active
        if area.type == "VIEW_3D":
            clean_3d_view(space, True, sidebar=not docked)
            try:
                sh = space.shading
                sh.type = "SOLID"
                sh.light = "FLAT"
                sh.color_type = "TEXTURE"       # Grease Pencil keeps its colors; imported art shows its images
                sh.show_object_outline = False
                sh.background_type = "VIEWPORT"
                sh.background_color = (0.94, 0.94, 0.93)     # paper
            except (AttributeError, TypeError):
                pass
            if scene.camera is not None:
                space.region_3d.view_perspective = "CAMERA"
            _set_tab(area)
        elif area.type == "DOPESHEET_EDITOR":
            if space.mode == "TIMELINE":
                continue
            space.ui_mode = "GPENCIL"
            space.show_region_ui = True
            _set_tab(area)
        area.tag_redraw()


class PEGBAR_OT_workspace(bpy.types.Operator):
    """Open a clean 2D animation workspace: camera view, no 3D grid or gizmos, Pegbar panels open, dope sheet with the X-sheet"""
    bl_idname = "pegbar.workspace"
    bl_label = "Open Pegbar 2D workspace"

    def execute(self, context):
        ws = bpy.data.workspaces.get(WORKSPACE_NAME)
        if ws is None:
            path = _template_blend()
            before = set(bpy.data.workspaces.keys())
            try:
                if path:
                    bpy.ops.workspace.append_activate(idname="2D Animation", filepath=path)
                else:
                    bpy.ops.workspace.duplicate()
            except Exception as e:
                self.report({"ERROR"}, str(e))
                return {"CANCELLED"}
            new = [n for n in bpy.data.workspaces.keys() if n not in before]
            ws = bpy.data.workspaces[new[0]] if new else context.window.workspace
            ws.name = WORKSPACE_NAME
        context.window.workspace = ws
        scene = context.scene
        if active_gp(context) is None:
            gp_obs = [o for o in scene.objects if o.type == "GREASEPENCIL"]
            if gp_obs:
                for o in context.view_layer.objects:
                    o.select_set(False)
                gp_obs[0].select_set(True)
                context.view_layer.objects.active = gp_obs[0]
            else:
                bpy.ops.pegbar.setup_scene("EXEC_DEFAULT")
        for screen in ws.screens:
            configure_pegbar_screen(screen, scene)
        # mode change needs the new screen to be live, so do it right after this operator
        def _enter_draw():
            try:
                ctx = bpy.context
                if active_gp(ctx) is not None and ctx.mode != "PAINT_GREASE_PENCIL":
                    win = ctx.window_manager.windows[0]
                    area = next(a for a in win.screen.areas if a.type == "VIEW_3D")
                    with ctx.temp_override(window=win, area=area):
                        bpy.ops.object.mode_set(mode="PAINT_GREASE_PENCIL")
                for screen in bpy.data.workspaces[WORKSPACE_NAME].screens:
                    configure_pegbar_screen(screen, ctx.scene)
            except Exception:
                pass
            return None
        bpy.app.timers.register(_enter_draw, first_interval=0.2)
        return {"FINISHED"}


class PEGBAR_OT_clean_view(bpy.types.Operator):
    """Show or hide the 3D grid, axes, 3D cursor and navigation gizmos in this viewport"""
    bl_idname = "pegbar.clean_view"
    bl_label = "Clean canvas"

    def execute(self, context):
        space = context.space_data
        if space is None or space.type != "VIEW_3D":
            return {"CANCELLED"}
        clean_3d_view(space, space.overlay.show_floor)
        return {"FINISHED"}


classes = (
    PEGBAR_OT_workspace,
    PEGBAR_OT_clean_view,
)


def register_dock(panel_classes):
    """Called once every Pegbar panel exists: adds their copies to the Properties editor."""
    _dock_classes.extend(make_dock_panels(panel_classes))
    for c in _dock_classes:
        bpy.utils.register_class(c)


def register():
    for c in classes:
        if issubclass(c, bpy.types.Panel) and "draw_header" in c.__dict__:
            c.bl_label = ""   # the translated title comes from draw_header
        bpy.utils.register_class(c)
    bpy.types.WindowManager.pegbar_full_ui = BoolProperty(name="Show 3D", default=False, update=_full_ui_update,
        description="Show Blender's own 3D menus and tools in the Pegbar 2D workspace")
    patch_headers()


def unregister():
    del bpy.types.WindowManager.pegbar_full_ui
    unpatch_headers()
    for c in reversed(_dock_classes):
        try:
            bpy.utils.unregister_class(c)
        except RuntimeError:
            pass
    _dock_classes.clear()
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
