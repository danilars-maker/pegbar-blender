# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
import bpy.utils.previews
from .common import P


# ---------------------------------------------------------------------------
# Shortcut presets
# ---------------------------------------------------------------------------

_keymaps = []


# (keymap name, operator, key, modifiers, properties)
KEY_PRESETS = {
    # Toon Boom Harmony defaults (docs.toonboom.com): F/G drawings, , . frames, H/J columns, +/- exposure
    "TOONBOOM": [
        ("Frames", "pegbar.jump", "F", {}, {"direction": "PREV"}),
        ("Frames", "pegbar.jump", "G", {}, {"direction": "NEXT"}),
        ("Frames", "screen.frame_offset", "COMMA", {}, {"delta": -1}),
        ("Frames", "screen.frame_offset", "PERIOD", {}, {"delta": 1}),
        ("Frames", "pegbar.layer_step", "H", {}, {"direction": -1}),
        ("Frames", "pegbar.layer_step", "J", {}, {"direction": 1}),
        ("Frames", "pegbar.hold", "NUMPAD_PLUS", {}, {"delta": 1}),
        ("Frames", "pegbar.hold", "NUMPAD_MINUS", {}, {"delta": -1}),
        ("Frames", "pegbar.hold", "EQUAL", {"shift": True}, {"delta": 1}),
        ("Frames", "pegbar.hold", "MINUS", {}, {"delta": -1}),
        ("Frames", "pegbar.duplicate_drawing", "D", {"alt": True, "shift": True}, {}),
        ("Grease Pencil Draw Mode", "pegbar.jump", "F", {}, {"direction": "PREV"}),
        ("Grease Pencil Draw Mode", "pegbar.jump", "G", {}, {"direction": "NEXT"}),
    ],
    # TVPaint: [ flips the canvas. Up/Down for drawings, +/- exposure, Ctrl+Up/Down layers.
    "TVPAINT": [
        ("Frames", "pegbar.jump", "UP_ARROW", {}, {"direction": "NEXT"}),
        ("Frames", "pegbar.jump", "DOWN_ARROW", {}, {"direction": "PREV"}),
        ("Frames", "pegbar.layer_step", "UP_ARROW", {"ctrl": True}, {"direction": -1}),
        ("Frames", "pegbar.layer_step", "DOWN_ARROW", {"ctrl": True}, {"direction": 1}),
        ("Frames", "pegbar.flip_view", "LEFT_BRACKET", {}, {}),
        ("Frames", "pegbar.hold", "NUMPAD_PLUS", {}, {"delta": 1}),
        ("Frames", "pegbar.hold", "NUMPAD_MINUS", {}, {"delta": -1}),
    ],
}


# Shortcuts every preset gets (none of them clash with Blender's drawing keys)
KEY_COMMON = [
    ("3D View", "pegbar.canvas_rotate_drag", "LEFTMOUSE", {"ctrl": True, "alt": True}, {}),
    ("Grease Pencil Draw Mode", "pegbar.canvas_rotate_drag", "LEFTMOUSE", {"ctrl": True, "alt": True}, {}),
    ("3D View", "pegbar.canvas_reset", "ZERO", {"ctrl": True, "alt": True}, {}),
    ("Grease Pencil Draw Mode", "pegbar.canvas_reset", "ZERO", {"ctrl": True, "alt": True}, {}),
    ("Frames", "pegbar.new_drawing", "N", {"alt": True}, {}),
    ("Frames", "pegbar.onion_toggle", "O", {"alt": True}, {}),
    ("Frames", "pegbar.flip", "SPACE", {"alt": True}, {}),
]


def unregister_keymaps():
    for km, kmi in _keymaps:
        try:
            km.keymap_items.remove(kmi)
        except Exception:
            pass
    _keymaps.clear()


def register_keymaps(style=None):
    unregister_keymaps()
    kc = bpy.context.window_manager.keyconfigs.addon
    if kc is None:
        return
    style = style or P().keymap_style
    items = list(KEY_COMMON) + KEY_PRESETS.get(style, [])
    for km_name, idname, key, mods, props in items:
        space = "VIEW_3D" if km_name == "3D View" else "EMPTY"
        km = kc.keymaps.new(name=km_name, space_type=space)
        kmi = km.keymap_items.new(idname, key, "PRESS", **mods)
        for k, v in props.items():
            setattr(kmi.properties, k, v)
        _keymaps.append((km, kmi))
    if style == "TOONBOOM":
        # F is Harmony's "previous drawing"; brush size moves to Alt+F
        try:
            src = bpy.context.window_manager.keyconfigs.default.keymaps["Grease Pencil Draw Mode"]
            for item in src.keymap_items:
                if item.type == "F" and not (item.shift or item.ctrl or item.alt):
                    km = kc.keymaps.new(name="Grease Pencil Draw Mode", space_type="EMPTY")
                    kmi = km.keymap_items.new(item.idname, "F", "PRESS", alt=True)
                    for k in item.properties.bl_rna.properties.keys():
                        if k != "rna_type":
                            try:
                                setattr(kmi.properties, k, getattr(item.properties, k))
                            except Exception:
                                pass
                    _keymaps.append((km, kmi))
                    break
        except Exception:
            pass


def _keymap_style_update(self, context):
    register_keymaps(self.keymap_style)


def register():
    if not bpy.app.background:
        register_keymaps()


def unregister():
    unregister_keymaps()
