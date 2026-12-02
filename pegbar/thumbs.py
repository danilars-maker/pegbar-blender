# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
import bpy.utils.previews
from .common import P, active_gp, active_layer, drawing_frame_at, frame_numbers


# ---------------------------------------------------------------------------
# Drawn thumbnails
# ---------------------------------------------------------------------------

THUMB_W, THUMB_H = 128, 72


_previews = None


_thumb_sig = {}


def _camera_frame(context, ob):
    """World-space window (x0, x1, z0, z1) seen by the camera, or None."""
    cam = context.scene.camera
    if cam is None or cam.data.type != "ORTHO":
        return None
    r = context.scene.render
    w, h = r.resolution_x, r.resolution_y
    s = cam.data.ortho_scale
    sx, sz = (s, s * h / w) if w >= h else (s * w / h, s)
    cx, cz = cam.location.x, cam.location.z
    return cx - sx / 2, cx + sx / 2, cz - sz / 2, cz + sz / 2


def _fit_aspect(window, out_w, out_h, pad=0.08):
    x0, x1, z0, z1 = window
    w, h = max(x1 - x0, 1e-6), max(z1 - z0, 1e-6)
    w, h = w * (1 + 2 * pad), h * (1 + 2 * pad)
    target = out_w / out_h
    if w / h < target:
        w = h * target
    else:
        h = w / target
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    return cx - w / 2, cx + w / 2, cz - h / 2, cz + h / 2


def layer_window(ob, layer):
    """World window that fits every drawing of the layer (same zoom for all thumbnails)."""
    from mathutils import Vector
    mw = ob.matrix_world
    xs, zs = [], []
    for fr in layer.frames:
        d = fr.drawing
        pos = d.attributes.get("position") if d else None
        if pos is None or len(pos.data) == 0:
            continue
        n = len(pos.data)
        buf = [0.0] * (n * 3)
        pos.data.foreach_get("vector", buf)
        for i in range(0, len(buf), 3):
            v = mw @ Vector((buf[i], buf[i + 1], buf[i + 2]))
            xs.append(v.x); zs.append(v.z)
    if not xs:
        return None
    return _fit_aspect((min(xs), max(xs), min(zs), max(zs)), THUMB_W, THUMB_H)


def _rasterize(drawing, mw, window, out_w, out_h):
    """Very small line rasterizer: dark strokes on white, as a flat RGBA list."""
    px = [1.0] * (out_w * out_h * 4)
    pos = drawing.attributes.get("position")
    if pos is None or len(pos.data) == 0:
        return px
    n = len(pos.data)
    buf = [0.0] * (n * 3)
    pos.data.foreach_get("vector", buf)
    pts = []
    for i in range(0, len(buf), 3):
        v = mw @ __import__("mathutils").Vector((buf[i], buf[i + 1], buf[i + 2]))
        pts.append((v.x, v.z))
    if window is None:
        xs = [p[0] for p in pts]; zs = [p[1] for p in pts]
        pad = 0.05 * max(max(xs) - min(xs), max(zs) - min(zs), 1e-6)
        window = (min(xs) - pad, max(xs) + pad, min(zs) - pad, max(zs) + pad)
    x0, x1, z0, z1 = window
    fx = (out_w - 1) / max(x1 - x0, 1e-9)
    fz = (out_h - 1) / max(z1 - z0, 1e-9)

    def put(x, y):
        for xx, yy in ((x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)):
            if 0 <= xx < out_w and 0 <= yy < out_h:
                k = (yy * out_w + xx) * 4
                px[k] = px[k + 1] = px[k + 2] = 0.08

    offs = drawing.curve_offsets
    starts = [offs[i].value for i in range(len(offs))] if len(offs) else [0, n]
    for c in range(len(starts) - 1):
        a, b = starts[c], starts[c + 1]
        prev = None
        for i in range(a, b):
            x = int(round((pts[i][0] - x0) * fx))
            y = int(round((pts[i][1] - z0) * fz))
            if prev is None:
                put(x, y)
            else:
                px0, py0 = prev
                steps = max(abs(x - px0), abs(y - py0), 1)
                for t in range(steps + 1):
                    put(px0 + (x - px0) * t // steps, py0 + (y - py0) * t // steps)
            prev = (x, y)
    return px


def _signature(drawing):
    pos = drawing.attributes.get("position")
    if pos is None:
        return (0,)
    n = len(pos.data)
    if n == 0:
        return (0,)
    buf = [0.0] * (n * 3)
    pos.data.foreach_get("vector", buf)
    return (n, round(sum(buf), 4), round(sum(buf[::7]), 4))


_thumb_cache = {}   # key -> (sig, pixels)


_gpu_tex = {}       # key -> (sig, GPUTexture)


def thumb_pixels(context, ob, layer, frame_number, window=None):
    """(key, sig, pixels) for a drawn thumbnail; pixels are recomputed only when the drawing changes."""
    fr = layer.get_frame_at(frame_number)
    if fr is None or fr.drawing is None:
        return None
    key = f"{ob.name}|{layer.name}|{frame_number}"
    if window is None:
        window = _camera_frame(context, ob)
    sig = (_signature(fr.drawing), window, tuple(round(v, 4) for row in ob.matrix_world for v in row))
    cached = _thumb_cache.get(key)
    if cached is None or cached[0] != sig:
        cached = (sig, _rasterize(fr.drawing, ob.matrix_world, window, THUMB_W, THUMB_H))
        _thumb_cache[key] = cached
    return key, cached[0], cached[1]


def thumbnail_icon(context, ob, layer, frame_number, window=None):
    """Icon id of a drawn thumbnail for this drawing (cached; redrawn when it changes)."""
    if _previews is None:
        return 0
    data = thumb_pixels(context, ob, layer, frame_number, window)
    if data is None:
        return 0
    key, sig, px = data
    prev = _previews.get(key) or _previews.new(key)
    if _thumb_sig.get(key) != sig:
        prev.image_size = (THUMB_W, THUMB_H)
        prev.image_pixels_float.foreach_set(px)
        _thumb_sig[key] = sig
    return prev.icon_id


# --- Dope sheet / timeline overlay -------------------------------------------

_dope_handle = None


def _gpu_texture(key, sig, px):
    import gpu
    item = _gpu_tex.get(key)
    if item is None or item[0] != sig:
        buf = gpu.types.Buffer("FLOAT", len(px), px)
        item = (sig, gpu.types.GPUTexture((THUMB_W, THUMB_H), format="RGBA16F", data=buf))
        _gpu_tex[key] = item
    return item[1]


def _draw_dope_thumbs():
    import gpu
    from gpu_extras.presets import draw_texture_2d
    from gpu_extras.batch import batch_for_shader
    context = bpy.context
    wm = context.window_manager
    if not P().dope_thumbs:
        return
    ob = active_gp(context)
    if ob is None or ob.data.layers.active is None:
        return
    layer = ob.data.layers.active
    region = context.region
    v2d = region.view2d
    nums = frame_numbers(layer)
    if not nums:
        return
    scale = context.preferences.system.ui_scale
    h = int(P().dope_height * scale)
    w = int(h * THUMB_W / THUMB_H)
    y = int(24 * scale)  # just above the horizontal scrollbar
    win = layer_window(ob, layer) if P().thumb_fit == "LAYER" else None
    cur = drawing_frame_at(layer, context.scene.frame_current)
    shader = gpu.shader.from_builtin("UNIFORM_COLOR")
    gpu.state.blend_set("ALPHA")
    for i, f in enumerate(nums):
        x0 = v2d.view_to_region(f, 0, clip=False)[0]
        x_next = v2d.view_to_region(nums[i + 1], 0, clip=False)[0] if i + 1 < len(nums) else x0 + w + 4
        if x_next < 0 or x0 > region.width:
            continue
        tw = min(w, int(x_next - x0) - 2)
        if tw < 10:
            continue
        data = thumb_pixels(context, ob, layer, f, win)
        if data is None:
            continue
        tex = _gpu_texture(*data)
        th = int(tw * THUMB_H / THUMB_W)
        draw_texture_2d(tex, (x0 + 1, y), tw, th)
        col = (1.0, 0.55, 0.1, 1.0) if f == cur else (0.0, 0.0, 0.0, 0.6)
        pts = [(x0 + 1, y), (x0 + 1 + tw, y), (x0 + 1 + tw, y + th), (x0 + 1, y + th), (x0 + 1, y)]
        batch = batch_for_shader(shader, "LINE_STRIP", {"pos": pts})
        shader.bind()
        shader.uniform_float("color", col)
        batch.draw(shader)
    gpu.state.blend_set("NONE")


@bpy.app.handlers.persistent
def _redraw_timelines(scene, depsgraph=None):
    wm = bpy.context.window_manager
    if not P().dope_thumbs:
        return
    for win in wm.windows:
        for area in win.screen.areas:
            if area.type == "DOPESHEET_EDITOR":
                area.tag_redraw()


class LayerOperator:
    """Mixin: operators that need an active GP layer."""
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        return active_layer(context) is not None


def register():
    global _previews, _dope_handle
    _previews = bpy.utils.previews.new()
    if not bpy.app.background:
        _dope_handle = bpy.types.SpaceDopeSheetEditor.draw_handler_add(_draw_dope_thumbs, (), "WINDOW", "POST_PIXEL")
    bpy.app.handlers.depsgraph_update_post.append(_redraw_timelines)


def unregister():
    global _previews, _dope_handle
    if _redraw_timelines in bpy.app.handlers.depsgraph_update_post:
        bpy.app.handlers.depsgraph_update_post.remove(_redraw_timelines)
    if _dope_handle is not None:
        bpy.types.SpaceDopeSheetEditor.draw_handler_remove(_dope_handle, "WINDOW")
        _dope_handle = None
    _gpu_tex.clear()
    _thumb_cache.clear()
    if _previews is not None:
        bpy.utils.previews.remove(_previews)
        _previews = None
        _thumb_sig.clear()
