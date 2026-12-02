# SPDX-License-Identifier: GPL-3.0-or-later
# Pegbar Palettes & Brushes — Toon Boom style color palettes and Photoshop/Procreate brushes for Grease Pencil
# https://coffeecat.com.br

import bpy
from . import (
    dock,
    brush_ops,
    palette_ops,
    preferences,
    stroke_feel,
    ui,
)

_modules = (
    preferences,
    brush_ops,
    palette_ops,
    stroke_feel,
    ui,
)


def register():
    for m in _modules:
        m.register()
    dock.register_dock([c for c in ui.classes if issubclass(c, bpy.types.Panel)])


def unregister():
    dock.unregister_dock()
    for m in reversed(_modules):
        m.unregister()
