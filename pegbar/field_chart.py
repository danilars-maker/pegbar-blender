# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
import bpy.utils.previews
from .common import P, prefs
from .thumbs import _camera_frame


# --- 12-field chart --------------------------------------------------------------

_field_handles = []


def _field_rect(context):
    win = _camera_frame(context, None)
    if win is None:
        return None
    x0, x1, z0, z1 = win
    return (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0


def _draw_field_lines():
    import gpu
    from gpu_extras.batch import batch_for_shader
    context = bpy.context
    if prefs() is None or not P().field_chart:
        return
    rect = _field_rect(context)
    if rect is None:
        return
    cx, cz, w, h = rect
    y = -0.5
    pts = []
    for k in range(1, 13):
        hw, hh = w * k / 24, h * k / 24
        c = [(cx - hw, y, cz - hh), (cx + hw, y, cz - hh), (cx + hw, y, cz + hh), (cx - hw, y, cz + hh)]
        for i in range(4):
            pts += [c[i], c[(i + 1) % 4]]
    pts += [(cx - w / 2, y, cz), (cx + w / 2, y, cz), (cx, y, cz - h / 2), (cx, y, cz + h / 2)]
    pts += [(cx - w / 2, y, cz - h / 2), (cx + w / 2, y, cz + h / 2),
            (cx - w / 2, y, cz + h / 2), (cx + w / 2, y, cz - h / 2)]
    gpu.state.blend_set("ALPHA")
    gpu.state.depth_test_set("NONE")
    shader = gpu.shader.from_builtin("UNIFORM_COLOR")
    shader.bind()
    shader.uniform_float("color", (0.25, 0.6, 1.0, P().field_opacity))
    batch_for_shader(shader, "LINES", {"pos": pts}).draw(shader)
    gpu.state.blend_set("NONE")


def _draw_field_labels():
    import blf
    from bpy_extras.view3d_utils import location_3d_to_region_2d
    context = bpy.context
    if prefs() is None or not P().field_chart:
        return
    rect = _field_rect(context)
    if rect is None or context.region_data is None:
        return
    cx, cz, w, h = rect
    font = 0
    blf.size(font, 11 * context.preferences.system.ui_scale)
    blf.color(font, 0.35, 0.7, 1.0, min(1.0, P().field_opacity + 0.3))
    for k in range(1, 13):
        p = location_3d_to_region_2d(context.region, context.region_data, (cx + w * k / 24, -0.5, cz))
        if p is not None:
            blf.position(font, p.x + 3, p.y + 3, 0)
            blf.draw(font, f"{k}" if k < 12 else "12F")


def register():
    if not bpy.app.background:
        _field_handles.append(bpy.types.SpaceView3D.draw_handler_add(_draw_field_lines, (), "WINDOW", "POST_VIEW"))
        _field_handles.append(bpy.types.SpaceView3D.draw_handler_add(_draw_field_labels, (), "WINDOW", "POST_PIXEL"))


def unregister():
    for h in _field_handles:
        bpy.types.SpaceView3D.draw_handler_remove(h, "WINDOW")
    _field_handles.clear()
