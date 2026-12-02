# SPDX-License-Identifier: GPL-3.0-or-later
import os
import bpy
import bpy.utils.previews
from .common import LIGHT_FRAME, LIGHT_LAYER, P, T, _hide_for_render, _restore_after_render, active_gp, frame_numbers


# ---------------------------------------------------------------------------
# Export
# ---------------------------------------------------------------------------

def last_drawing_frame(scene):
    """Last frame worth exporting: the last drawing of any Grease Pencil object, plus its hold."""
    last = None
    for ob in scene.objects:
        if ob.type != "GREASEPENCIL":
            continue
        for lay in ob.data.layers:
            if lay.name == LIGHT_LAYER or lay.hide:
                continue
            nums = frame_numbers(lay)
            if not nums:
                continue
            hold = (nums[-1] - nums[-2]) if len(nums) > 1 else 1
            end = nums[-1] + hold - 1
            last = end if last is None else max(last, end)
    return last


class _RenderState:
    """Save and restore every render setting the export touches."""
    KEYS = ("filepath", "film_transparent", "use_file_extension")

    def __init__(self, scene):
        self.scene = scene
        r = scene.render
        self.vals = {k: getattr(r, k) for k in self.KEYS}
        im = r.image_settings
        self.im = {k: getattr(im, k) for k in ("media_type", "file_format", "color_mode") if hasattr(im, k)}
        ff = r.ffmpeg
        self.ff = {k: getattr(ff, k) for k in ("format", "codec", "constant_rate_factor")}
        self.frames = (scene.frame_start, scene.frame_end, scene.frame_current)

    def restore(self):
        r = self.scene.render
        im = r.image_settings
        for k, v in self.im.items():
            try:
                setattr(im, k, v)
            except Exception:
                pass
        for k, v in self.ff.items():
            try:
                setattr(r.ffmpeg, k, v)
            except Exception:
                pass
        for k, v in self.vals.items():
            setattr(r, k, v)
        self.scene.frame_start, self.scene.frame_end = self.frames[0], self.frames[1]
        self.scene.frame_set(self.frames[2])


def _set_png(scene, transparent):
    im = scene.render.image_settings
    if hasattr(im, "media_type"):
        im.media_type = "IMAGE"
    im.file_format = "PNG"
    im.color_mode = "RGBA" if transparent else "RGB"
    scene.render.film_transparent = transparent


def _render_still(context, fast):
    if fast:
        bpy.ops.render.opengl(write_still=True, view_context=True)
    else:
        bpy.ops.render.render(write_still=True)


def _render_anim(context, fast):
    if fast:
        bpy.ops.render.opengl(animation=True, view_context=True)
    else:
        bpy.ops.render.render(animation=True)


def _load_rgb(path, width):
    import numpy as np
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size
    if width and w > width:
        img.scale(width, max(1, round(h * width / w)))
        w, h = img.size
    px = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    px = px.reshape(h, w, 4)
    rgb = px[..., :3] * px[..., 3:4] + (1.0 - px[..., 3:4])   # transparent -> white
    return (np.flipud(np.clip(rgb, 0, 1)) * 255).astype(np.uint8)


class PEGBAR_OT_export(bpy.types.Operator):
    """Export the animation: PNG sequence, MP4 video, animated GIF, or only the drawings as PNG (to take to Photoshop)"""
    bl_idname = "pegbar.export"
    bl_label = "Export animation"

    def execute(self, context):
        import tempfile, shutil
        pr = P()
        scene = context.scene
        folder = bpy.path.abspath(pr.export_dir or "//pegbar_export") if (pr.export_dir or bpy.data.filepath) \
            else os.path.join(os.path.expanduser("~"), "Pegbar export")
        os.makedirs(folder, exist_ok=True)
        name = bpy.path.clean_name(bpy.path.display_name_from_filepath(bpy.data.filepath) or scene.name)
        state = _RenderState(scene)
        undo = _hide_for_render(scene)
        fmt = pr.export_format
        try:
            if pr.export_until_last:
                last = last_drawing_frame(scene)
                if last is not None and last >= scene.frame_start:
                    scene.frame_end = last
            scene.render.use_file_extension = True
            if fmt == "PNG":
                _set_png(scene, pr.export_transparent)
                scene.render.filepath = os.path.join(folder, name + "_")
                _render_anim(context, pr.export_fast)
                result = folder
            elif fmt == "MP4":
                im = scene.render.image_settings
                if hasattr(im, "media_type"):
                    im.media_type = "VIDEO"
                im.file_format = "FFMPEG"
                ff = scene.render.ffmpeg
                ff.format, ff.codec, ff.constant_rate_factor = "MPEG4", "H264", "HIGH"
                scene.render.film_transparent = False
                scene.render.filepath = os.path.join(folder, name + "_")
                _render_anim(context, pr.export_fast)
                result = folder
            elif fmt == "DRAWINGS":
                ob = active_gp(context)
                if ob is None or ob.data.layers.active is None:
                    raise RuntimeError(T("no_layer"))
                _set_png(scene, True)
                for i, f in enumerate(frame_numbers(ob.data.layers.active)):
                    if f == LIGHT_FRAME:
                        continue
                    scene.frame_set(f)
                    scene.render.filepath = os.path.join(folder, f"{name}_desenho_{i + 1:03d}.png")
                    _render_still(context, pr.export_fast)
                result = folder
            else:  # GIF
                from . import gif
                tmp = tempfile.mkdtemp(prefix="pegbar_gif_")
                _set_png(scene, False)
                scene.render.filepath = os.path.join(tmp, "f_")
                _render_anim(context, pr.export_fast)
                files = sorted(os.path.join(tmp, f) for f in os.listdir(tmp) if f.endswith(".png"))
                frames = [_load_rgb(f, pr.gif_width) for f in files]
                if not frames:
                    raise RuntimeError("no frames")
                frames, delays = gif.merge_holds(frames, scene.render.fps / scene.render.fps_base)
                result = os.path.join(folder, name + ".gif")
                gif.write_gif(result, frames, delays)
                shutil.rmtree(tmp, ignore_errors=True)
        except Exception as e:
            self.report({"ERROR"}, str(e))
            return {"CANCELLED"}
        finally:
            _restore_after_render(undo)
            state.restore()
        self.report({"INFO"}, f"{T('exp_done')} {result}")
        try:
            bpy.ops.wm.path_open(filepath=folder)
        except Exception:
            pass
        return {"FINISHED"}


classes = (
    PEGBAR_OT_export,
)


def register():
    for c in classes:
        if issubclass(c, bpy.types.Panel) and "draw_header" in c.__dict__:
            c.bl_label = ""   # the translated title comes from draw_header
        bpy.utils.register_class(c)


def unregister():
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
