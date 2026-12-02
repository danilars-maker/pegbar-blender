# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
import bpy.utils.previews
from .common import core_prefs, in_pegbar_ui


_dock_classes = []


def _dock_poll(base):
    orig = getattr(base, "poll", None)

    def poll(cls, context):
        sp = context.space_data
        if sp is None or sp.type != "PROPERTIES" or not in_pegbar_ui(context):
            return False
        core = core_prefs()
        if core is None or not core.dock_panels:
            return False
        return orig(context) if orig is not None else True
    return classmethod(poll)


def make_dock_panels(panel_classes):
    """Copies of the sidebar panels for the Properties editor (Tool tab), like the docks of Toon Boom or Krita."""
    made = []
    for c in panel_classes:
        name = "PEGBAR_PT_dock_" + c.__name__[len("PEGBAR_PT_"):]
        attrs = {"bl_space_type": "VIEW_3D", "bl_region_type": "UI", "bl_category": "Tool",
                 "bl_idname": name, "bl_label": c.__dict__.get("bl_label", getattr(c, "bl_label", "")),
                 "bl_options": set(getattr(c, "bl_options", set())), "poll": _dock_poll(c)}
        for key in ("draw", "draw_header"):
            fn = c.__dict__.get(key) or next((k.__dict__[key] for k in c.__mro__ if key in k.__dict__), None)
            if fn is not None:
                attrs[key] = fn
        made.append(type(name, (bpy.types.Panel,), attrs))
    return made


def register_dock(panel_classes):
    _dock_classes.extend(make_dock_panels(panel_classes))
    for c in _dock_classes:
        bpy.utils.register_class(c)


def unregister_dock():
    for c in reversed(_dock_classes):
        try:
            bpy.utils.unregister_class(c)
        except RuntimeError:
            pass
    _dock_classes.clear()


def register():
    pass


def unregister():
    pass
