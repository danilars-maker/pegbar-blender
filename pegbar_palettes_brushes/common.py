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
    language = "PT"
    swatch_cols = 6
    stab_level = "OFF"
    press_curve = "LINEAR"
    stroke_auto = False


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
