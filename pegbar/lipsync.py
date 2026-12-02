# SPDX-License-Identifier: GPL-3.0-or-later
import os
import bpy
import bpy.utils.previews
from .common import P, T, active_gp, active_layer, frame_numbers, tag_redraw
from .thumbs import LayerOperator
from .audio import lib_find, lib_get, place_from_library, scene_envelope, sound_strips


# --- Lip-sync -------------------------------------------------------------------

def volume_shapes(levels, step, sensitivity):
    """Mouth letters from loudness: silence X, closing A, then B < C < D as it gets louder."""
    if not levels:
        return []
    top = sorted(levels)[int(len(levels) * 0.95)] or max(levels) or 1.0
    v = [min(1.0, x / top) for x in levels]
    k = 1.0 / max(0.2, sensitivity)
    t1, t2, t3 = 0.10 * k, 0.32 * k, 0.62 * k
    shapes = ["X" if x < t1 else "B" if x < t2 else "C" if x < t3 else "D" for x in v]
    for i in range(1, len(v) - 1):    # quick dips between syllables close the mouth
        if shapes[i] != "X" and v[i] < 0.6 * v[i - 1] and v[i] < 0.6 * v[i + 1]:
            shapes[i] = "A"
    out = []
    for i in range(0, len(shapes), step):
        win = list(range(i, min(i + step, len(shapes))))
        best = max(win, key=lambda j: v[j]) if any(shapes[j] != "X" for j in win) else win[0]
        out.append((i, shapes[best]))
    cues = []
    for f, s in out:            # keep only changes
        if not cues or cues[-1][1] != s:
            cues.append((f, s))
    return cues


def read_lipsync_file(path, fps):
    """[(frame offset from the start of the audio, mouth name)] from Rhubarb (.tsv, .json, .dat),
    Papagayo (.pgo, .dat) or Moho switch files."""
    import json as _json
    ext = os.path.splitext(path)[1].lower()
    with open(path, encoding="utf-8", errors="ignore") as f:
        text = f.read()
    cues = []
    if ext == ".json":
        doc = _json.loads(text)
        for c in doc.get("mouthCues", []):
            cues.append((int(round(float(c["start"]) * fps)), str(c["value"])))
    elif ext == ".pgo":
        lines = text.splitlines()
        file_fps = float(lines[2].strip()) if len(lines) > 2 else fps
        for ln in lines:
            if ln.startswith("\t\t\t\t") and not ln.startswith("\t\t\t\t\t"):
                bits = ln.split()
                if len(bits) == 2 and bits[0].lstrip("-").isdigit():
                    cues.append((int(round(int(bits[0]) * fps / file_fps)), bits[1]))
    else:
        for ln in text.splitlines():
            bits = ln.split()
            if len(bits) < 2 or bits[0].lower().startswith("moho"):
                continue
            try:
                if ext == ".dat":
                    cues.append((int(bits[0]) - 1, bits[1]))
                else:
                    cues.append((int(round(float(bits[0]) * fps)), bits[1]))
            except ValueError:
                continue
    cues.sort()
    return cues


def apply_cues(ob, layer, start, cues, end=None):
    """Key the mouth layer: one linked library drawing per cue. Returns (keys made, missing names)."""
    entries = lib_get(ob, layer)
    if not cues:
        return 0, set()
    first = start + cues[0][0]
    last = end if end is not None else start + cues[-1][0]
    for n in frame_numbers(layer):
        if first <= n <= last:
            layer.frames.remove(n)
    made, missing = 0, set()
    for off, name in cues:
        lf = lib_find(entries, name)
        if lf is None:
            missing.add(name)
            continue
        place_from_library(layer, lf, int(start + off))
        made += 1
    return made, missing


def _lipsync_start(context):
    strips = [s for s in sound_strips(context.scene) if not s.mute]
    if strips:
        return int(round(min(s.frame_start for s in strips))), strips
    return context.scene.frame_start, []


class PEGBAR_OT_lipsync_volume(LayerOperator, bpy.types.Operator):
    """Make the mouth follow the loudness of the audio (quick and automatic; for exact mouths use a Rhubarb or Papagayo file)"""
    bl_idname = "pegbar.lipsync_volume"
    bl_label = "Lip-sync from volume"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        ob, layer = active_gp(context), active_layer(context)
        if not lib_get(ob, layer):
            self.report({"WARNING"}, T("lip_need"))
            return {"CANCELLED"}
        start, strips = _lipsync_start(context)
        if not strips:
            self.report({"WARNING"}, T("lip_noaudio"))
            return {"CANCELLED"}
        end = max(s.frame_final_end for s in strips)
        f0 = min(s.frame_final_start for s in strips)
        levels = scene_envelope(context.scene, f0, end, use_rms=True, strips=strips)
        pr = P()
        cues = volume_shapes(levels, pr.lip_step, pr.lip_sensitivity)
        made, missing = apply_cues(ob, layer, f0, cues, end=end)
        msg = f"{made} {T('lip_keys')}"
        if missing:
            msg += f" · {T('lip_missing')}: {', '.join(sorted(missing))}"
        self.report({"INFO"}, msg)
        tag_redraw(context)
        return {"FINISHED"}


class PEGBAR_OT_lipsync_file(LayerOperator, bpy.types.Operator):
    """Import exact mouth timing made by Rhubarb Lip Sync (.tsv, .json, .dat) or Papagayo (.pgo, .dat)"""
    bl_idname = "pegbar.lipsync_file"
    bl_label = "Import lip-sync file"
    bl_options = {"REGISTER", "UNDO"}
    filepath: bpy.props.StringProperty(subtype="FILE_PATH")
    filter_glob: bpy.props.StringProperty(default="*.tsv;*.txt;*.json;*.dat;*.pgo", options={"HIDDEN"})

    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {"RUNNING_MODAL"}

    def execute(self, context):
        ob, layer = active_gp(context), active_layer(context)
        if not lib_get(ob, layer):
            self.report({"WARNING"}, T("lip_need"))
            return {"CANCELLED"}
        fps = context.scene.render.fps / context.scene.render.fps_base
        try:
            cues = read_lipsync_file(self.filepath, fps)
        except Exception as e:
            self.report({"ERROR"}, f"{T('brush_fail')}: {e}")
            return {"CANCELLED"}
        start, strips = _lipsync_start(context)
        end = max(s.frame_final_end for s in strips) - 1 if strips else None
        made, missing = apply_cues(ob, layer, start, cues, end=end)
        msg = f"{made} {T('lip_keys')}"
        if missing:
            msg += f" · {T('lip_missing')}: {', '.join(sorted(missing))}"
        self.report({"INFO"}, msg)
        tag_redraw(context)
        return {"FINISHED"}


classes = (
    PEGBAR_OT_lipsync_volume,
    PEGBAR_OT_lipsync_file,
)


def register():
    for c in classes:
        if issubclass(c, bpy.types.Panel) and "draw_header" in c.__dict__:
            c.bl_label = ""   # the translated title comes from draw_header
        bpy.utils.register_class(c)


def unregister():
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
