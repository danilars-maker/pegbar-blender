# SPDX-License-Identifier: GPL-3.0-or-later
# Pegbar by Coffee Cat — 2D frame-by-frame tools for Grease Pencil (Blender 5.x)
# https://coffeecat.com.br  ·  https://buymeacoffee.com/studiocoffeecat

import bpy
from . import (
    audio,
    canvas,
    drawing_library,
    drawings,
    field_chart,
    flip,
    inbetweens,
    keymaps,
    light,
    lipsync,
    onion,
    pose_tools,
    preferences,
    scene,
    settings,
    templates,
    thumbs,
    timing,
    trace_cycles,
    ui,
    ui_2d,
    xsheet,
)

_modules = (
    preferences,
    thumbs,
    scene,
    drawings,
    onion,
    flip,
    trace_cycles,
    audio,
    drawing_library,
    lipsync,
    canvas,
    field_chart,
    templates,
    settings,
    timing,
    pose_tools,
    inbetweens,
    xsheet,
    light,
    ui_2d,
    ui,
    keymaps,
)


def register():
    for m in _modules:
        m.register()
    ui_2d.register_dock([c for c in ui.classes if issubclass(c, bpy.types.Panel)])


def unregister():
    for m in reversed(_modules):
        m.unregister()
