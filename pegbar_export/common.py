# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
import bpy.utils.previews
from .texts import TXT


def prefs():
    try:
        return bpy.context.preferences.addons[__package__].preferences
    except (KeyError, AttributeError):
        return None


class _Defaults:
    """Used when the add-on is not registered through Preferences (tests)."""
    export_format = "MP4"
    export_dir = ""
    export_transparent = True
    export_fast = True
    export_until_last = True
    gif_width = 640
    language = "PT"
    bridge_target = "PSD"
    bridge_scope = "VISIBLE"
    bridge_open = True


def P():
    return prefs() or _Defaults


def T(key):
    core = core_prefs()
    p = core or prefs()
    lang = p.language if p else "PT"
    return TXT.get(key, (key, key, key))[LANG_INDEX[lang]]


def active_gp(context):
    ob = context.active_object
    if ob and ob.type == "GREASEPENCIL":
        return ob
    return None


def tag_redraw(context):
    for area in context.screen.areas if context.screen else []:
        area.tag_redraw()


class PegbarPanel:
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Pegbar"


COFFEE_URL = "https://buymeacoffee.com/studiocoffeecat"


LANG_INDEX = {"PT": 0, "EN": 1, "ES": 2}


LIB_LIMIT = -40000      # frames below this hold library drawings, not animation


def frame_numbers(layer):
    return sorted(f.frame_number for f in layer.frames if f.frame_number > LIB_LIMIT)


LIGHT_LAYER = "Mesa de luz"


LIGHT_FRAME = -100000   # a key far before the scene, so the reference holds on every frame


def _light_layers():
    out = []
    for gp in bpy.data.grease_pencils:
        for lay in gp.layers:
            if lay.name == LIGHT_LAYER:
                out.append(lay)
    return out


def _hide_for_render(scene):
    """Things that must never appear in a render: light table, flipped camera. Returns an undo list."""
    undo = []
    for lay in _light_layers():
        undo.append(("hide", lay, lay.hide))
        lay.hide = True
    cam = scene.camera
    if cam and cam.scale.x < 0:
        cam.scale.x = -cam.scale.x
        undo.append(("flip", cam, None))
    return undo


def _restore_after_render(undo):
    for kind, item, value in undo:
        try:
            if kind == "hide":
                item.hide = value
            elif kind == "flip":
                item.scale.x = -item.scale.x
        except ReferenceError:
            pass


def _camera_frame(context, ob):
    """World-space window (x0, x1, z0, z1) seen by the camera, or None."""
    cam = context.scene.camera
    if cam is None or cam.data.type != "ORTHO":
        return None
    r = context.scene.render
    w, h = r.resolution_x, r.resolution_y
    s = cam.data.ortho_scale
    sx, sz = (s, s * h / w) if w >= h else (s * w / h, s)
    cx, cz = cam.location.x, cam.location.z
    return cx - sx / 2, cx + sx / 2, cz - sz / 2, cz + sz / 2


def _view3d_space(context):
    for area in context.screen.areas if context.screen else []:
        if area.type == "VIEW_3D":
            return area.spaces.active
    return None


def safe_filename(name, default="sem nome"):
    bad = '<>:"/\\|?*'
    out = "".join("_" if c in bad or ord(c) < 32 else c for c in name).strip(" .")
    return out or default


def core_prefs():
    """Preferences of the main Pegbar add-on, if it is installed (shared language and dock options)."""
    try:
        for key, addon in bpy.context.preferences.addons.items():
            if key == "pegbar" or key.endswith(".pegbar"):
                return addon.preferences
    except AttributeError:
        pass
    return None


WORKSPACE_NAME = "Pegbar 2D"


def in_pegbar_ui(context):
    try:
        return (context.workspace is not None and context.workspace.name == WORKSPACE_NAME
                and not context.window_manager.pegbar_full_ui)
    except AttributeError:
        return False
