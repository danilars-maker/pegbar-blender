# SPDX-License-Identifier: GPL-3.0-or-later
# Pegbar Export — MP4 / PNG / GIF export and a bridge to Photoshop (PSD), Krita and Clip Studio
# https://coffeecat.com.br

import bpy
from . import (
    dock,
    bridge,
    export,
    preferences,
    ui,
)

_modules = (
    preferences,
    export,
    bridge,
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
