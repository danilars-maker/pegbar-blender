# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
import bpy.utils.previews
from .common import P, T, active_layer, drawing_frame_at, frame_numbers, prefs, shift_after, tag_redraw
from .thumbs import LayerOperator


# --- Inbetweens: tweener and timing chart ----------------------------------------

def ease(r, mode):
    if mode == "SLOW_A":      # spacing close to the first key
        return r * r
    if mode == "SLOW_B":      # spacing close to the second key
        return 1.0 - (1.0 - r) ** 2
    if mode == "BOTH":
        return r * r * (3.0 - 2.0 * r)
    return r


def _read_strokes(d):
    import numpy as np
    sizes = [len(s.points) for s in d.strokes]
    n = sum(sizes)

    def point_attr(name, width, default):
        a = d.attributes.get(name)
        if a is None or len(a.data) != n or n == 0:
            return np.full((n, width), default, dtype=np.float64)
        buf = np.zeros(n * width, dtype=np.float64)
        a.data.foreach_get("vector" if width == 3 else "value", buf)
        return buf.reshape(n, width)
    pos = point_attr("position", 3, 0.0)
    rad = point_attr("radius", 1, 0.01)
    opa = point_attr("opacity", 1, 1.0)
    out, i = [], 0
    for k, s in enumerate(d.strokes):
        m = sizes[k]
        out.append({"pos": pos[i:i + m], "rad": rad[i:i + m], "opa": opa[i:i + m],
                    "mat": s.material_index, "cyclic": s.cyclic})
        i += m
    return out


def _resample(arr, m):
    import numpy as np
    k = len(arr)
    if k == m:
        return arr
    if k == 1:
        return np.repeat(arr, m, axis=0)
    src = np.linspace(0.0, 1.0, k)
    dst = np.linspace(0.0, 1.0, m)
    return np.stack([np.interp(dst, src, arr[:, j]) for j in range(arr.shape[1])], axis=1)


def _resample_by_length(pos, m):
    import numpy as np
    if len(pos) < 2:
        return _resample(pos, m), np.linspace(0, 1, m)
    seg = np.linalg.norm(np.diff(pos, axis=0), axis=1)
    L = np.concatenate([[0.0], np.cumsum(seg)])
    if L[-1] <= 0:
        return np.repeat(pos[:1], m, axis=0), np.linspace(0, 1, m)
    u = L / L[-1]
    t = np.linspace(0.0, 1.0, m)
    return np.stack([np.interp(t, u, pos[:, j]) for j in range(3)], axis=1), t


def interpolate_drawings(dA, dB, dst, t):
    """Write into `dst` a drawing between dA (t=0) and dB (t=1). Strokes are matched in order."""
    import numpy as np
    A, B = _read_strokes(dA), _read_strokes(dB)
    result = []
    for i in range(max(len(A), len(B))):
        if i < len(A) and i < len(B):
            a, b = A[i], B[i]
            m = max(len(a["pos"]), len(b["pos"]), 2)
            pa, _ = _resample_by_length(a["pos"], m)
            pb, _ = _resample_by_length(b["pos"], m)
            result.append({"pos": pa + (pb - pa) * t,
                           "rad": _resample(a["rad"], m) * (1 - t) + _resample(b["rad"], m) * t,
                           "opa": _resample(a["opa"], m) * (1 - t) + _resample(b["opa"], m) * t,
                           "mat": a["mat"] if t < 0.5 else b["mat"], "cyclic": a["cyclic"]})
        elif i < len(A) and t < 0.5:
            result.append(A[i])
        elif i >= len(A) and t >= 0.5:
            result.append(B[i])
    if len(dst.strokes):
        dst.remove_strokes()
    if not result:
        return 0
    dst.add_strokes([len(r["pos"]) for r in result])
    pos = np.concatenate([r["pos"] for r in result]).ravel()
    dst.attributes["position"].data.foreach_set("vector", pos)
    for name, key in (("radius", "rad"), ("opacity", "opa")):
        a = dst.attributes.get(name) or dst.attributes.new(name, "FLOAT", "POINT")
        a.data.foreach_set("value", np.concatenate([r[key] for r in result]).ravel())
    for s, r in zip(dst.strokes, result):
        s.material_index = r["mat"]
        s.cyclic = r["cyclic"]
    dst.tag_positions_changed()
    return len(result)


def _keys_around(layer, frame):
    """(previous key frame, next key frame) around `frame`, skipping the frame itself."""
    nums = frame_numbers(layer)
    prev = [n for n in nums if n < frame]
    nxt = [n for n in nums if n > frame]
    return (prev[-1] if prev else None), (nxt[0] if nxt else None)


class PEGBAR_OT_tween(LayerOperator, bpy.types.Operator):
    """Draw an inbetween on the current frame from the drawings before and after it. The slider favors one key or the other (adjust it again in the panel that opens at the corner)"""
    bl_idname = "pegbar.tween"
    bl_label = "Inbetween here"
    factor: bpy.props.FloatProperty(name="Favor", min=0.0, max=1.0, default=0.5, subtype="FACTOR")

    def invoke(self, context, event):
        self.factor = P().tween_factor
        return self.execute(context)

    def execute(self, context):
        layer = active_layer(context)
        cur = context.scene.frame_current
        a, b = _keys_around(layer, cur)
        if a is None or b is None:
            self.report({"WARNING"}, T("tween_need"))
            return {"CANCELLED"}
        fr = layer.get_frame_at(cur)
        if fr is None or fr.frame_number != cur:
            fr = layer.frames.new(cur)
        interpolate_drawings(layer.get_frame_at(a).drawing, layer.get_frame_at(b).drawing, fr.drawing, self.factor)
        fr.keyframe_type = "BREAKDOWN"
        tag_redraw(context)
        return {"FINISHED"}


class PEGBAR_OT_timing_chart(LayerOperator, bpy.types.Operator):
    """Create the inbetweens of the timing chart between the current key and the next one (replaces what is between them)"""
    bl_idname = "pegbar.timing_chart"
    bl_label = "Create inbetweens"

    def execute(self, context):
        layer = active_layer(context)
        pr = P()
        a = drawing_frame_at(layer, context.scene.frame_current)
        nxt = [n for n in frame_numbers(layer) if a is not None and n > a]
        if a is None or not nxt:
            self.report({"WARNING"}, T("tween_need"))
            return {"CANCELLED"}
        b = nxt[0]
        count = pr.tc_count
        if b - a < count + 1:
            # not enough frames: make room so each inbetween gets at least one frame
            shift_after(layer, a, count + 1 - (b - a))
            b = a + count + 1
        dA = layer.get_frame_at(a).drawing
        dB = layer.get_frame_at(b).drawing
        for i in range(1, count + 1):
            r = i / (count + 1)
            frame = a + int(round((b - a) * r))
            fr = layer.get_frame_at(frame)
            if fr is None or fr.frame_number != frame:
                fr = layer.frames.new(frame)
            interpolate_drawings(dA, dB, fr.drawing, ease(r, pr.tc_ease))
            fr.keyframe_type = "BREAKDOWN"
        tag_redraw(context)
        return {"FINISHED"}


_tc_handle = None


def _draw_timing_chart():
    import gpu
    import blf
    from gpu_extras.batch import batch_for_shader
    context = bpy.context
    if prefs() is None or not P().tc_show:
        return
    pr = P()
    region = context.region
    scale = context.preferences.system.ui_scale
    x = 70 * scale
    y0, y1 = region.height * 0.25, region.height * 0.75
    w = 14 * scale
    lines = [(x, y0), (x, y1), (x - w, y1), (x + w, y1), (x - w, y0), (x + w, y0)]
    n = pr.tc_count
    for i in range(1, n + 1):
        p = ease(i / (n + 1), pr.tc_ease)
        yy = y1 - (y1 - y0) * p
        lines += [(x - w * 0.6, yy), (x + w * 0.6, yy)]
    gpu.state.blend_set("ALPHA")
    shader = gpu.shader.from_builtin("UNIFORM_COLOR")
    shader.bind()
    shader.uniform_float("color", (0.85, 0.3, 0.2, 0.9))
    batch_for_shader(shader, "LINES", {"pos": lines}).draw(shader)
    gpu.state.blend_set("NONE")
    blf.size(0, 11 * scale)
    blf.color(0, 0.85, 0.3, 0.2, 1.0)
    blf.position(0, x + w + 4, y1 - 4, 0)
    blf.draw(0, "1")
    blf.position(0, x + w + 4, y0 - 4, 0)
    blf.draw(0, str(n + 2))
    for i in range(1, n + 1):
        p = ease(i / (n + 1), pr.tc_ease)
        blf.position(0, x + w + 4, y1 - (y1 - y0) * p - 4, 0)
        blf.draw(0, str(i + 1))


classes = (
    PEGBAR_OT_tween,
    PEGBAR_OT_timing_chart,
)


def register():
    global _tc_handle
    for c in classes:
        if issubclass(c, bpy.types.Panel) and "draw_header" in c.__dict__:
            c.bl_label = ""   # the translated title comes from draw_header
        bpy.utils.register_class(c)
    if not bpy.app.background:
        _tc_handle = bpy.types.SpaceView3D.draw_handler_add(_draw_timing_chart, (), "WINDOW", "POST_PIXEL")


def unregister():
    global _tc_handle
    if _tc_handle is not None:
        bpy.types.SpaceView3D.draw_handler_remove(_tc_handle, "WINDOW")
        _tc_handle = None
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
