# SPDX-License-Identifier: GPL-3.0-or-later
import os
import bpy
import bpy.utils.previews
from bpy.props import BoolProperty
from .common import LIGHT_LAYER, P, T, _camera_frame, _hide_for_render, _restore_after_render, _view3d_space, active_gp, frame_numbers, safe_filename, tag_redraw
from .export import _RenderState, _set_png, last_drawing_frame


# ---------------------------------------------------------------------------
# Bridge: send the animation to Photoshop (Pegbar), Krita, Clip Studio or any program
# that reads image sequences, and bring finished art back on the camera.
# ---------------------------------------------------------------------------

KEY_MARK = {"KEYFRAME": "K", "EXTREME": "B", "BREAKDOWN": "I"}


SEQ_EXT = (".png", ".jpg", ".jpeg", ".tif", ".tiff", ".webp", ".exr", ".tga", ".bmp")


def _export_folder(scene):
    pr = P()
    if pr.export_dir or bpy.data.filepath:
        return bpy.path.abspath(pr.export_dir or "//pegbar_export")
    return os.path.join(os.path.expanduser("~"), "Pegbar export")


def _layer_timing(layer, scene, last):
    """[(start frame, hold, keyframe type, frame to render or None for an empty gap)] for the scene range."""
    s = scene.frame_start
    nums = [n for n in frame_numbers(layer) if n <= last]
    out = []
    if not nums or nums[0] > s:
        first = nums[0] if nums else last + 1
        out.append((s, first - s, "KEYFRAME", None))
    for i, n in enumerate(nums):
        nxt = nums[i + 1] if i + 1 < len(nums) else last + 1
        if nxt <= s:
            continue
        start = max(n, s)
        out.append((start, nxt - start, layer.get_frame_at(n).keyframe_type, n))
    return out


def _load_rgba(path):
    import numpy as np
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size
    px = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    px = np.flipud(px.reshape(h, w, 4))
    return (np.clip(px, 0.0, 1.0) * 255 + 0.5).astype(np.uint8)


def _render_layers(context, ob, layers, tmp, fast):
    """Render every drawing of each layer alone, on a transparent background.
    Returns {layer name: {frame: png path}}."""
    scene = context.scene
    hidden = {l.name: l.hide for l in ob.data.layers}
    others = [(o, o.hide_viewport, o.hide_render) for o in scene.objects
              if o is not ob and o.type not in {"CAMERA"}]
    v3d_area = next((a for a in context.window.screen.areas if a.type == "VIEW_3D"), None) if context.window else None
    result = {}
    try:
        for o, _v, _r in others:
            o.hide_viewport = True
            o.hide_render = True
        for lay in layers:
            for l in ob.data.layers:
                l.hide = (l != lay)
            result[lay.name] = {}
            for i, n in enumerate(frame_numbers(lay)):
                if n > scene.frame_end:
                    break
                scene.frame_set(n)
                path = os.path.join(tmp, f"{len(result)}_{i:04d}.png")
                scene.render.filepath = path
                if fast and v3d_area is not None:
                    region = next((r for r in v3d_area.regions if r.type == "WINDOW"), None)
                    with context.temp_override(area=v3d_area, region=region):
                        bpy.ops.render.opengl(write_still=True, view_context=True)
                elif fast:
                    bpy.ops.render.opengl(write_still=True)
                else:
                    bpy.ops.render.render(write_still=True)
                result[lay.name][n] = path
    finally:
        for l in ob.data.layers:
            l.hide = hidden.get(l.name, l.hide)
        for o, v, r in others:
            o.hide_viewport, o.hide_render = v, r
    return result


class PEGBAR_OT_bridge_export(bpy.types.Operator):
    """Send the animation to another program: a layered PSD for Pegbar in Photoshop, or image sequences for Krita, Clip Studio, TVPaint and video editors"""
    bl_idname = "pegbar.bridge_export"
    bl_label = "Send to another program"

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None

    def execute(self, context):
        import tempfile
        import shutil
        pr = P()
        scene = context.scene
        ob = active_gp(context)
        if pr.bridge_scope == "ACTIVE":
            layers = [ob.data.layers.active] if ob.data.layers.active else []
        else:
            layers = [l for l in ob.data.layers if l.name != LIGHT_LAYER and not l.hide]
        if not layers:
            self.report({"WARNING"}, T("no_layer"))
            return {"CANCELLED"}
        folder = _export_folder(scene)
        name = safe_filename(bpy.path.display_name_from_filepath(bpy.data.filepath) or scene.name, "pegbar")
        last = scene.frame_end
        if pr.export_until_last:
            ld = last_drawing_frame(scene)
            if ld is not None and ld >= scene.frame_start:
                last = min(last, ld)
        state = _RenderState(scene)
        undo = _hide_for_render(scene)
        tmp = tempfile.mkdtemp(prefix="pegbar_bridge_")
        try:
            _set_png(scene, True)
            scene.render.use_file_extension = True
            renders = _render_layers(context, ob, layers, tmp, pr.export_fast)
            r = scene.render
            w = int(r.resolution_x * r.resolution_percentage / 100)
            h = int(r.resolution_y * r.resolution_percentage / 100)
            if pr.bridge_target == "PSD":
                from . import psd
                items = [{"type": "layer", "name": T("br_paper"),
                          "rgba": _paper(w, h), "visible": True}]
                for lay in layers:          # bottom to top, like the Photoshop layer stack
                    items.append({"type": "group_start", "name": f"[ANIM] {lay.name}"})
                    for idx, (start, hold, ktype, n) in enumerate(_layer_timing(lay, scene, last)):
                        label = f"F{idx + 1:03d}" + (f" [x{hold}]" if hold > 1 else "")
                        mark = KEY_MARK.get(ktype, "") if n is not None else ""
                        if mark:
                            label += f" {{{mark}}}"
                        rgba = _load_rgba(renders[lay.name][n]) if n is not None and n in renders[lay.name] else None
                        if rgba is not None and rgba.shape[:2] != (h, w):
                            rgba = None
                        items.append({"type": "layer", "name": label, "rgba": rgba, "visible": idx == 0})
                    items.append({"type": "group_end"})
                os.makedirs(folder, exist_ok=True)
                result = os.path.join(folder, name + ".psd")
                psd.write_psd(result, w, h, items)
            else:
                base = os.path.join(folder, name + "_sequencias")
                os.makedirs(base, exist_ok=True)
                sheet = {}
                for lay in layers:
                    lname = safe_filename(lay.name, "camada")
                    out = os.path.join(base, lname)
                    os.makedirs(out, exist_ok=True)
                    for fn in os.listdir(out):
                        if fn.lower().endswith(".png"):
                            os.remove(os.path.join(out, fn))
                    timing = _layer_timing(lay, scene, last)
                    sheet[lay.name] = {}
                    for idx, (start, hold, ktype, n) in enumerate(timing):
                        src = renders[lay.name].get(n) if n is not None else None
                        rel = start - scene.frame_start + 1
                        sheet[lay.name][rel] = (idx + 1) if src else 0
                        if pr.bridge_target == "SEQ_FRAMES":
                            for k in range(hold):
                                dst = os.path.join(out, f"{lname}_{rel + k:04d}.png")
                                if src:
                                    shutil.copyfile(src, dst)
                                else:
                                    _blank_png(dst, w, h)
                        elif src:
                            shutil.copyfile(src, os.path.join(out, f"{lname}_{rel:04d}.png"))
                _write_xsheet(os.path.join(base, T("br_sheet_file") + ".csv"), sheet, last - scene.frame_start + 1)
                result = base
        except Exception as e:
            self.report({"ERROR"}, str(e))
            return {"CANCELLED"}
        finally:
            _restore_after_render(undo)
            state.restore()
            shutil.rmtree(tmp, ignore_errors=True)
        self.report({"INFO"}, f"{T('exp_done')} {result}")
        try:
            bpy.ops.wm.path_open(filepath=result if pr.bridge_open and pr.bridge_target == "PSD" else
                                 (result if os.path.isdir(result) else os.path.dirname(result)))
        except Exception:
            pass
        return {"FINISHED"}


def _paper(w, h):
    import numpy as np
    return np.full((h, w, 4), 255, dtype=np.uint8)


def _blank_png(path, w, h):
    img = bpy.data.images.new("pegbar_blank", w, h, alpha=True)
    img.pixels.foreach_set([0.0] * (w * h * 4))
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)


def _write_xsheet(path, sheet, length):
    """Exposure sheet: one row per frame, one column per layer, the drawing number where it changes."""
    names = list(sheet)
    with open(path, "w", encoding="utf-8-sig") as f:
        f.write(";".join(["Frame"] + names) + "\n")
        for fr in range(1, length + 1):
            cells = []
            for n in names:
                v = sheet[n].get(fr)
                cells.append("" if v is None else ("x" if v == 0 else str(v)))
            f.write(";".join([str(fr)] + cells) + "\n")


def _sequence_files(first_path):
    """Files of the numbered sequence the chosen file belongs to: [(number, path)]."""
    import re
    folder, fname = os.path.split(first_path)
    m = re.match(r"^(.*?)(\d+)(\.[^.]+)$", fname)
    if not m:
        return [(1, first_path)]
    prefix, ext = m.group(1), m.group(3).lower()
    pat = re.compile("^" + re.escape(prefix) + r"(\d+)" + re.escape(ext) + "$", re.IGNORECASE)
    found = []
    for fn in os.listdir(folder):
        mm = pat.match(fn)
        if mm:
            found.append((int(mm.group(1)), os.path.join(folder, fn)))
    return sorted(found)


class PEGBAR_OT_bridge_import(bpy.types.Operator):
    """Bring finished art back: an image sequence (from Photoshop, Krita, Clip Studio…) goes on a plane that fills the camera, on the right frames"""
    bl_idname = "pegbar.bridge_import"
    bl_label = "Bring back image sequence"
    bl_options = {"REGISTER", "UNDO"}

    filepath: bpy.props.StringProperty(subtype="FILE_PATH")
    filter_glob: bpy.props.StringProperty(default="*" + ";*".join(SEQ_EXT), options={"HIDDEN"})
    at_current: BoolProperty(name="Start at current frame", default=False)
    in_front: BoolProperty(name="In front of the drawings", default=True)

    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {"RUNNING_MODAL"}

    def execute(self, context):
        import shutil
        scene = context.scene
        files = _sequence_files(self.filepath)
        if not files:
            return {"CANCELLED"}
        nums = [n for n, _p in files]
        first_path = files[0][1]
        contiguous = nums == list(range(nums[0], nums[0] + len(nums)))
        if not contiguous:
            # holes (one image per drawing): make one file per frame, holding the previous image
            folder = os.path.join(os.path.dirname(first_path), "_pegbar_frames")
            os.makedirs(folder, exist_ok=True)
            ext = os.path.splitext(first_path)[1]
            bymap = dict(files)
            cur = None
            for k in range(nums[0], nums[-1] + 1):
                cur = bymap.get(k, cur)
                shutil.copyfile(cur, os.path.join(folder, f"f{k:05d}{ext}"))
            first_path = os.path.join(folder, f"f{nums[0]:05d}{ext}")
            nums = list(range(nums[0], nums[-1] + 1))
        img = bpy.data.images.load(first_path, check_existing=False)
        img.source = "SEQUENCE" if len(nums) > 1 else "FILE"
        win = _camera_frame(context, None)
        if win is None:
            self.report({"WARNING"}, T("br_nocam"))
            return {"CANCELLED"}
        x0, x1, z0, z1 = win
        y = -0.05 if self.in_front else 0.05
        name = os.path.splitext(os.path.basename(self.filepath))[0]
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [], [(0, 1, 2, 3)])
        uv = mesh.uv_layers.new()
        for loop, co in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))):
            loop.uv = co
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        tex.interpolation = "Linear"
        if len(nums) > 1:
            iu = tex.image_user
            iu.frame_duration = len(nums)
            iu.frame_start = scene.frame_current if self.at_current else scene.frame_start
            iu.frame_offset = nums[0] - 1
            iu.use_auto_refresh = True
        emit = nt.nodes.new("ShaderNodeEmission")
        clear = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(tex.outputs["Color"], emit.inputs["Color"])
        nt.links.new(tex.outputs["Alpha"], mix.inputs[0])
        nt.links.new(clear.outputs[0], mix.inputs[1])
        nt.links.new(emit.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
        try:
            mat.surface_render_method = "BLENDED"
        except AttributeError:
            pass
        mesh.materials.append(mat)
        plane = bpy.data.objects.new(name, mesh)
        scene.collection.objects.link(plane)
        plane.hide_select = True
        v3d = _view3d_space(context)
        if v3d is not None:
            v3d.shading.color_type = "TEXTURE"
            if hasattr(v3d, "show_object_viewport_mesh"):
                v3d.show_object_viewport_mesh = True
        self.report({"INFO"}, f"{len(nums)} {T('br_frames')}")
        tag_redraw(context)
        return {"FINISHED"}


classes = (
    PEGBAR_OT_bridge_export,
    PEGBAR_OT_bridge_import,
)


def register():
    for c in classes:
        if issubclass(c, bpy.types.Panel) and "draw_header" in c.__dict__:
            c.bl_label = ""   # the translated title comes from draw_header
        bpy.utils.register_class(c)


def unregister():
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
