# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
import bpy.utils.previews
from .texts import LANG_INDEX, TXT


def prefs():
    try:
        return bpy.context.preferences.addons[__package__].preferences
    except (KeyError, AttributeError):
        return None


class _Defaults:
    """Used when the add-on is not registered through Preferences (tests)."""
    keymap_style = "PEGBAR"
    xsheet_cols = 5
    light_opacity = 0.25
    export_format = "MP4"
    export_dir = ""
    export_transparent = True
    export_fast = True
    export_until_last = True
    gif_width = 640
    xsheet_rows = 16
    xsheet_offset = 0
    language = "PT"
    thumbs = True
    thumb_scale = 4.0
    thumb_fit = "LAYER"
    columns = 4
    dope_thumbs = True
    dope_height = 48
    flip_around = 2
    flip_fps = 6
    cycle_repeats = 3
    cycle_linked = True
    bridge_target = "PSD"
    bridge_scope = "VISIBLE"
    bridge_open = True
    new_hold = "1"
    play_mode = "LOOP"
    cycle_mode = "LOOP"
    tc_show = False
    tc_count = 3
    tc_ease = "LINEAR"
    tween_factor = 0.5
    field_chart = False
    field_opacity = 0.35
    layer_template = "CLASSIC"
    auto_workspace = True
    dock_panels = False
    audio_wave = True
    wave_height = 36
    lip_step = 2
    lip_sensitivity = 1.0
    swatch_cols = 6
    stab_level = "OFF"
    press_curve = "LINEAR"
    stroke_auto = False


def P():
    return prefs() or _Defaults


def T(key):
    p = prefs()
    lang = p.language if p else "PT"
    return TXT.get(key, (key, key, key))[LANG_INDEX[lang]]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

KEY_ICONS = {
    "KEYFRAME": "KEYTYPE_KEYFRAME_VEC",
    "BREAKDOWN": "KEYTYPE_BREAKDOWN_VEC",
    "MOVING_HOLD": "KEYTYPE_MOVING_HOLD_VEC",
    "EXTREME": "KEYTYPE_EXTREME_VEC",
    "JITTER": "KEYTYPE_JITTER_VEC",
    "GENERATED": "KEYTYPE_GENERATED_VEC",
}


CLIPBOARD_NAME = ".Pegbar Clipboard"


def active_gp(context):
    ob = context.active_object
    if ob and ob.type == "GREASEPENCIL":
        return ob
    return None


def active_layer(context):
    ob = active_gp(context)
    if ob is None:
        return None
    return ob.data.layers.active


LIB_LIMIT = -40000      # frames below this hold library drawings, not animation


def frame_numbers(layer):
    return sorted(f.frame_number for f in layer.frames if f.frame_number > LIB_LIMIT)


def drawing_frame_at(layer, frame):
    """Frame number of the drawing visible at `frame` (or None)."""
    fr = layer.get_frame_at(frame)
    return fr.frame_number if fr else None


def shift_after(layer, after, delta):
    """Move every keyframe > `after` by `delta` frames (ripple)."""
    nums = [n for n in frame_numbers(layer) if n > after]
    for n in (reversed(nums) if delta > 0 else nums):
        layer.frames.move(n, n + delta)


def remap_frames(layer, mapping):
    """Move frames using {old: new}; safe against collisions."""
    temp = 1_000_000
    staged = {}
    for i, (old, new) in enumerate(mapping.items()):
        if old == new:
            continue
        layer.frames.move(old, temp + i)
        staged[temp + i] = new
    for t, new in staged.items():
        layer.frames.move(t, new)


def tag_redraw(context):
    for area in context.screen.areas if context.screen else []:
        area.tag_redraw()


VALUE_FIELD = {
    "FLOAT": "value", "INT": "value", "BOOLEAN": "value", "INT8": "value",
    "FLOAT_VECTOR": "vector", "FLOAT2": "vector", "FLOAT_COLOR": "color",
    "BYTE_COLOR": "color", "QUATERNION": "value", "INT32_2D": "value",
    "INT16_2D": "value", "FLOAT4": "value",
}


def copy_drawing(src, dst):
    """Copy all strokes and attributes from one drawing into another."""
    if len(dst.strokes):
        dst.remove_strokes()
    sizes = [len(s.points) for s in src.strokes]
    if not sizes:
        return
    dst.add_strokes(sizes)
    for attr in src.attributes:
        if attr.domain not in {"POINT", "CURVE"} or attr.name.startswith("."):
            continue
        field = VALUE_FIELD.get(attr.data_type)
        if field is None:
            continue
        tgt = dst.attributes.get(attr.name)
        if tgt is None:
            try:
                tgt = dst.attributes.new(attr.name, attr.data_type, attr.domain)
            except (RuntimeError, TypeError):
                continue
        n = len(attr.data)
        if n == 0 or len(tgt.data) != n:
            continue
        width = len(getattr(attr.data[0], field)) if hasattr(getattr(attr.data[0], field), "__len__") else 1
        buf = [0] * (n * width)
        if attr.data_type in {"FLOAT", "FLOAT_VECTOR", "FLOAT2", "FLOAT_COLOR", "BYTE_COLOR", "QUATERNION", "FLOAT4"}:
            buf = [0.0] * (n * width)
        elif attr.data_type == "BOOLEAN":
            buf = [False] * (n * width)
        attr.data.foreach_get(field, buf)
        tgt.data.foreach_set(field, buf)
    dst.tag_positions_changed()


def clipboard_drawing(create=False):
    gp = bpy.data.grease_pencils.get(CLIPBOARD_NAME)
    if gp is None:
        if not create:
            return None
        gp = bpy.data.grease_pencils.new(CLIPBOARD_NAME)
    layer = gp.layers.get("clip") if hasattr(gp.layers, "get") else None
    if layer is None:
        layer = gp.layers[0] if len(gp.layers) else None
    if layer is None:
        if not create:
            return None
        layer = gp.layers.new("clip")
    fr = layer.get_frame_at(1)
    if fr is None:
        if not create:
            return None
        fr = layer.frames.new(1)
    return fr


_enum_cache = {}


def safe_filename(name, default="sem nome"):
    bad = '<>:"/\\|?*'
    out = "".join("_" if c in bad or ord(c) < 32 else c for c in name).strip(" .")
    return out or default
