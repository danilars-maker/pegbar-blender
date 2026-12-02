# SPDX-License-Identifier: GPL-3.0-or-later
import math
import os
import bpy
import bpy.utils.previews
import aud
from bpy.props import BoolProperty
from .common import P, active_gp, copy_drawing, tag_redraw


LIB_BASE = -50000


PHONEMES = ("A", "B", "C", "D", "E", "F", "G", "H", "X")


# Papagayo / Preston Blair / Moho names -> Rhubarb letters
PAPAGAYO = {"AI": "D", "A": "D", "E": "C", "O": "E", "U": "F", "WQ": "F", "W": "F", "Q": "F",
            "MBP": "A", "M": "A", "B": "A", "P": "A", "FV": "G", "F": "G", "V": "G", "L": "H",
            "ETC": "B", "REST": "X", "SIL": "X"}


RHUBARB_TO_PAPAGAYO = {"A": "MBP", "B": "etc", "C": "E", "D": "AI", "E": "O", "F": "U", "G": "FV",
                       "H": "L", "X": "rest"}


# if a mouth is missing, try a similar one
FALLBACK = {"A": ["X", "B"], "B": ["C", "A"], "C": ["B", "D"], "D": ["C", "B"], "E": ["C", "F", "D"],
            "F": ["E", "B"], "G": ["B", "A"], "H": ["C", "B"], "X": ["A", "B"]}


def lib_get(ob, layer):
    store = ob.get("pegbar_lib")
    if not store or layer.name not in store:
        return {}
    used = {f.frame_number for f in layer.frames}
    return {k: int(v) for k, v in store[layer.name].to_dict().items() if int(v) in used}


def lib_put(ob, layer, entries):
    store = ob.get("pegbar_lib")
    store = store.to_dict() if store else {}
    store[layer.name] = entries
    ob["pegbar_lib"] = store


def lib_sorted(entries):
    return sorted(entries.items(), key=lambda kv: -kv[1])     # in the order they were saved


def lib_free_frame(layer):
    used = {f.frame_number for f in layer.frames}
    n = LIB_BASE
    while n in used:
        n -= 1
    return n


def lib_find(entries, name):
    """Library frame for a mouth/drawing name, accepting Rhubarb and Papagayo names."""
    low = {k.lower(): v for k, v in entries.items()}
    sym = name.strip()
    cands = [sym]
    letter = PAPAGAYO.get(sym.upper(), sym.upper() if sym.upper() in PHONEMES else None)
    if letter:
        cands += [letter, RHUBARB_TO_PAPAGAYO[letter]]
        for alt in FALLBACK[letter]:
            cands += [alt, RHUBARB_TO_PAPAGAYO[alt]]
    for c in cands:
        if c.lower() in low:
            return low[c.lower()]
    return None


def place_from_library(layer, lib_frame, frame):
    """Put a linked copy of a library drawing at `frame` (replacing what is keyed there)."""
    old = layer.get_frame_at(frame)
    ktype = old.keyframe_type if old is not None and old.frame_number == frame else "KEYFRAME"
    if old is not None and old.frame_number == frame:
        layer.frames.remove(frame)
    layer.frames.copy(lib_frame, frame, instance_drawing=True)
    fr = layer.get_frame_at(frame)
    if fr is not None:
        fr.keyframe_type = ktype
    return fr


def store_in_library(ob, layer, name, src_frame):
    """Save the drawing at src_frame as `name`. The timeline drawing becomes a linked copy."""
    entries = lib_get(ob, layer)
    if name in entries:
        dst = layer.get_frame_at(entries[name])
        if src_frame != entries[name]:
            copy_drawing(layer.get_frame_at(src_frame).drawing, dst.drawing)
        lib_frame = entries[name]
    else:
        lib_frame = lib_free_frame(layer)
        layer.frames.copy(src_frame, lib_frame)
        entries[name] = lib_frame
        lib_put(ob, layer, entries)
    place_from_library(layer, lib_frame, src_frame)
    return lib_frame


# --- Audio --------------------------------------------------------------------

AUDIO_GLOB = "*.wav;*.mp3;*.ogg;*.flac;*.m4a;*.aac;*.aif;*.aiff;*.opus"


_env_cache = {}    # (path, fps) -> (peaks, rms) per frame


def sound_strips(scene):
    se = scene.sequence_editor
    if se is None:
        return []
    return [s for s in se.strips_all if s.type == "SOUND" and s.sound is not None]


def sound_envelope(sound, fps):
    import numpy as np
    path = bpy.path.abspath(sound.filepath, library=sound.library)
    key = (path, round(fps, 3), sound.name)
    if key in _env_cache:
        return _env_cache[key]
    try:
        snd = aud.Sound(path)
        data = snd.data()
        rate = snd.specs[0]
    except Exception:
        try:
            snd = sound.factory
            data = snd.data()
            rate = snd.specs[0]
        except Exception:
            _env_cache[key] = None
            return None
    a = np.abs(np.asarray(data, dtype=np.float32))
    if a.ndim > 1:
        a = a.max(axis=1)
    spf = rate / fps
    n = int(np.ceil(len(a) / spf))
    idx = (np.arange(len(a)) / spf).astype(np.int64)
    peaks = np.zeros(n, dtype=np.float32)
    np.maximum.at(peaks, idx, a)
    sq = np.bincount(idx, weights=a.astype(np.float64) ** 2, minlength=n)
    cnt = np.bincount(idx, minlength=n).clip(1)
    rms = np.sqrt(sq / cnt).astype(np.float32)
    _env_cache[key] = (peaks, rms)
    return _env_cache[key]


def scene_envelope(scene, f0, f1, use_rms=False, strips=None):
    """Loudest value of all unmuted sound strips for every scene frame f0..f1-1."""
    fps = scene.render.fps / scene.render.fps_base
    out = [0.0] * max(0, f1 - f0)
    for s in strips if strips is not None else sound_strips(scene):
        if s.mute:
            continue
        env = sound_envelope(s.sound, fps)
        if env is None:
            continue
        arr = env[1] if use_rms else env[0]
        vol = s.volume
        off = getattr(s, "sound_offset", 0.0) * fps
        lo, hi = max(f0, s.frame_final_start), min(f1, s.frame_final_end)
        for f in range(lo, hi):
            i = int(f - s.frame_start + off)
            if 0 <= i < len(arr):
                v = float(arr[i]) * vol
                if v > out[f - f0]:
                    out[f - f0] = v
    return out


_wave_handle = None


def _draw_wave():
    import gpu
    from gpu_extras.batch import batch_for_shader
    context = bpy.context
    if not P().audio_wave:
        return
    scene = context.scene
    strips = [s for s in sound_strips(scene) if not s.mute]
    if not strips:
        return
    region = context.region
    v2d = region.view2d
    x0 = v2d.region_to_view(0, 0)[0]
    x1 = v2d.region_to_view(region.width, 0)[0]
    f0, f1 = int(math.floor(x0)), int(math.ceil(x1)) + 1
    if f1 - f0 > 20000:
        return
    env = scene_envelope(scene, f0, f1, strips=strips)
    scale = context.preferences.system.ui_scale
    hgt = P().wave_height * scale
    y0 = 24 * scale + (P().dope_height * scale * 0.6 + 6 if P().dope_thumbs and active_gp(context) else 0)
    mid = y0 + hgt / 2
    ppf = (v2d.view_to_region(f0 + 1, 0, clip=False)[0] - v2d.view_to_region(f0, 0, clip=False)[0])
    bar = max(1.0, ppf * 0.7)
    tris = []
    for i, v in enumerate(env):
        if v <= 0.002:
            continue
        x = v2d.view_to_region(f0 + i, 0, clip=False)[0]
        h = max(1.0, min(1.0, v) * hgt / 2)
        a, b = x - bar / 2, x + bar / 2
        tris += [(a, mid - h), (b, mid - h), (b, mid + h), (a, mid - h), (b, mid + h), (a, mid + h)]
    gpu.state.blend_set("ALPHA")
    shader = gpu.shader.from_builtin("UNIFORM_COLOR")
    bg = [(0, y0), (region.width, y0), (region.width, y0 + hgt), (0, y0), (region.width, y0 + hgt), (0, y0 + hgt)]
    shader.bind()
    shader.uniform_float("color", (0.0, 0.0, 0.0, 0.35))
    batch_for_shader(shader, "TRIS", {"pos": bg}).draw(shader)
    if tris:
        shader.uniform_float("color", (0.35, 0.8, 0.55, 0.9))
        batch_for_shader(shader, "TRIS", {"pos": tris}).draw(shader)
    gpu.state.blend_set("NONE")


class PEGBAR_OT_audio_import(bpy.types.Operator):
    """Add a dialogue or music file. You hear it while scrubbing, and its waveform shows in the dope sheet"""
    bl_idname = "pegbar.audio_import"
    bl_label = "Import audio"
    bl_options = {"REGISTER", "UNDO"}

    filepath: bpy.props.StringProperty(subtype="FILE_PATH")
    filter_glob: bpy.props.StringProperty(default=AUDIO_GLOB, options={"HIDDEN"})
    at_current: BoolProperty(name="Start at current frame", default=False)

    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {"RUNNING_MODAL"}

    def execute(self, context):
        scene = context.scene
        se = scene.sequence_editor or scene.sequence_editor_create()
        channel = max([s.channel for s in se.strips_all], default=0) + 1
        start = scene.frame_current if self.at_current else scene.frame_start
        try:
            strip = se.strips.new_sound(os.path.basename(self.filepath), self.filepath, channel, start)
        except Exception as e:
            self.report({"ERROR"}, str(e))
            return {"CANCELLED"}
        strip.show_waveform = True
        scene.sync_mode = "AUDIO_SYNC"
        scene.use_audio_scrub = True
        if strip.frame_final_end - 1 > scene.frame_end:
            scene.frame_end = strip.frame_final_end - 1
        tag_redraw(context)
        return {"FINISHED"}


class PEGBAR_OT_audio_remove(bpy.types.Operator):
    """Remove this audio from the scene"""
    bl_idname = "pegbar.audio_remove"
    bl_label = "Remove audio"
    bl_options = {"REGISTER", "UNDO"}
    name: bpy.props.StringProperty()

    def execute(self, context):
        se = context.scene.sequence_editor
        s = se.strips_all.get(self.name) if se else None
        if s is None:
            return {"CANCELLED"}
        se.strips.remove(s)
        tag_redraw(context)
        return {"FINISHED"}


classes = (
    PEGBAR_OT_audio_import,
    PEGBAR_OT_audio_remove,
)


def register():
    global _wave_handle
    for c in classes:
        if issubclass(c, bpy.types.Panel) and "draw_header" in c.__dict__:
            c.bl_label = ""   # the translated title comes from draw_header
        bpy.utils.register_class(c)
    if not bpy.app.background:
        _wave_handle = bpy.types.SpaceDopeSheetEditor.draw_handler_add(_draw_wave, (), "WINDOW", "POST_PIXEL")


def unregister():
    global _wave_handle
    if _wave_handle is not None:
        bpy.types.SpaceDopeSheetEditor.draw_handler_remove(_wave_handle, "WINDOW")
        _wave_handle = None
    _env_cache.clear()
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
