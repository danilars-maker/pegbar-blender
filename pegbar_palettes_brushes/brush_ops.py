# SPDX-License-Identifier: GPL-3.0-or-later
import os
import bpy
import bpy.utils.previews
from .common import T, active_gp


# ---------------------------------------------------------------------------
# Brush import (Photoshop .abr, Procreate .brush / .brushset)
# ---------------------------------------------------------------------------

BRUSH_PREFIX = "PB · "


def _alpha_image(name, alpha):
    """Blender image: white RGB with the given 0..255 alpha array (packed in the .blend)."""
    import numpy as np
    h, w = alpha.shape
    rgba = np.ones((h, w, 4), dtype=np.float32)
    rgba[:, :, 3] = np.flipud(alpha).astype(np.float32) / 255.0
    img = bpy.data.images.new(name, w, h, alpha=True)
    img.pixels.foreach_set(rgba.ravel())
    img.pack()
    return img


def _gray_from_png(path):
    import numpy as np
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size
    px = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)
    gray = (px[:, :, :3].mean(axis=2) * px[:, :, 3] * 255).astype(np.uint8)
    bpy.data.images.remove(img)
    return np.flipud(gray)


def _brush_material(name, image, stamped, spacing):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if mat.grease_pencil is None:
        bpy.data.materials.create_gpencil_data(mat)
    g = mat.grease_pencil
    g.show_fill = False
    g.color = (0.02, 0.02, 0.02, 1.0)
    g.stroke_style = "TEXTURE"
    g.stroke_image = image
    g.mix_stroke_factor = 1.0
    g.mix_color = (0.02, 0.02, 0.02, 1.0)
    if stamped:
        g.mode = "DOTS"
        g.alignment_mode = "PATH"
        g.placement_mode = "RADIUS"
        g.placement_radius_spacing = max(5.0, float(spacing) * 2.0)
    else:
        g.mode = "LINE"
    mat.use_fake_user = True
    return mat


LIB_PREFIX = "Pegbar - "


_lib_cache = []   # [(file name, brush name)]


def brush_library():
    """(library name, folder) of the user's asset library where Pegbar keeps imported brushes."""
    libs = bpy.context.preferences.filepaths.asset_libraries
    for lib in libs:
        if lib.path:
            folder = bpy.path.abspath(lib.path)
            try:
                os.makedirs(folder, exist_ok=True)
            except OSError:
                continue
            return lib.name, folder
    folder = os.path.join(os.path.expanduser("~"), "Documents", "Blender", "Assets")
    os.makedirs(folder, exist_ok=True)
    lib = libs.new(name="User Library", directory=folder)
    return lib.name, folder


def scan_brush_library():
    global _lib_cache
    _lib_cache = []
    try:
        _name, folder = brush_library()
    except Exception:
        return
    for fn in sorted(os.listdir(folder)):
        if fn.startswith(LIB_PREFIX) and fn.endswith(".blend"):
            try:
                with bpy.data.libraries.load(os.path.join(folder, fn), assets_only=True) as (src, _dst):
                    names = list(src.brushes)
            except Exception:
                continue
            _lib_cache.extend((fn, n) for n in names)


def _make_brush(name, mat, diameter):
    brush = bpy.data.brushes.new(name, mode="PAINT_GREASE_PENCIL")
    gs = brush.gpencil_settings
    gs.use_material_pin = True
    gs.material = mat
    if diameter:
        brush.size = int(max(4, min(400, diameter)))
    brush.asset_mark()
    return brush


class PEGBAR_OT_import_brushes(bpy.types.Operator):
    """Import brush tips and grains from Photoshop (.abr) or Procreate (.brush, .brushset). They are saved in your asset library, so they show up in the brush shelf of every file"""
    bl_idname = "pegbar.import_brushes"
    bl_label = "Import brushes"
    bl_options = {"REGISTER", "UNDO"}

    filepath: bpy.props.StringProperty(subtype="FILE_PATH")
    filter_glob: bpy.props.StringProperty(default="*.abr;*.brush;*.brushset", options={"HIDDEN"})

    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {"RUNNING_MODAL"}

    def execute(self, context):
        from . import brushes
        ext = os.path.splitext(self.filepath)[1].lower()
        try:
            if ext == ".abr":
                items = brushes.read_abr(self.filepath)
            else:
                items = brushes.read_procreate(self.filepath, _gray_from_png)
        except Exception as e:  # report instead of crashing on unknown variants
            self.report({"ERROR"}, f"{T('brush_fail')}: {e}")
            return {"CANCELLED"}
        made = []
        for it in items:
            base = BRUSH_PREFIX + it["name"]
            if it["tip"] is not None and it["tip"].size:
                img = _alpha_image(base + " (tip)", it["tip"])
                mat = _brush_material(base, img, True, it["spacing"])
                made.append(_make_brush(it["name"], mat, it["diameter"]))
            if it["grain"] is not None and it["grain"].size:
                img = _alpha_image(base + " (grain)", it["grain"])
                gname = base + (" · grão" if it["tip"] is not None else "")
                mat = _brush_material(gname, img, False, it["spacing"])
                made.append(_make_brush(gname[len(BRUSH_PREFIX):], mat, it["diameter"]))
        if not made:
            self.report({"WARNING"}, T("brush_fail"))
            return {"CANCELLED"}
        lib_name, folder = brush_library()
        stem = bpy.path.clean_name(os.path.splitext(os.path.basename(self.filepath))[0])[:60]
        target = os.path.join(folder, f"{LIB_PREFIX}{stem}.blend")
        bpy.data.libraries.write(target, set(made), fake_user=True, compress=True)
        # Local copies are no longer needed: the brushes now live in the library file.
        for b in made:
            mat = b.gpencil_settings.material
            img = mat.grease_pencil.stroke_image if mat and mat.grease_pencil else None
            bpy.data.brushes.remove(b)
            if mat and mat.users <= 1:
                bpy.data.materials.remove(mat)
            if img and img.users == 0:
                bpy.data.images.remove(img)
        try:
            bpy.ops.asset.library_refresh()
        except Exception:
            pass
        scan_brush_library()
        self.report({"INFO"}, f"{len(made)} {T('brushes_made')} → {lib_name}")
        return {"FINISHED"}


class PEGBAR_OT_use_brush(bpy.types.Operator):
    """Draw with this brush"""
    bl_idname = "pegbar.use_brush"
    bl_label = "Use brush"
    file: bpy.props.StringProperty()
    name: bpy.props.StringProperty()

    def execute(self, context):
        lib_name, _folder = brush_library()
        try:
            if context.mode != "PAINT_GREASE_PENCIL" and active_gp(context):
                bpy.ops.object.mode_set(mode="PAINT_GREASE_PENCIL")
            bpy.ops.brush.asset_activate(asset_library_type="CUSTOM", asset_library_identifier=lib_name,
                                         relative_asset_identifier=f"{self.file}/Brush/{self.name}")
        except Exception as e:
            self.report({"ERROR"}, str(e))
            return {"CANCELLED"}
        return {"FINISHED"}


class PEGBAR_OT_scan_brushes(bpy.types.Operator):
    """Look again for brushes imported with Pegbar"""
    bl_idname = "pegbar.scan_brushes"
    bl_label = "Refresh brush list"

    def execute(self, context):
        scan_brush_library()
        return {"FINISHED"}


class PEGBAR_OT_use_material(bpy.types.Operator):
    """Draw with this brush material"""
    bl_idname = "pegbar.use_material"
    bl_label = "Use brush"
    bl_options = {"REGISTER", "UNDO"}
    name: bpy.props.StringProperty()

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None

    def execute(self, context):
        ob = active_gp(context)
        mat = bpy.data.materials.get(self.name)
        if mat is None:
            return {"CANCELLED"}
        if mat.name not in ob.data.materials:
            ob.data.materials.append(mat)
        ob.active_material_index = list(ob.data.materials).index(mat)
        return {"FINISHED"}


classes = (
    PEGBAR_OT_import_brushes,
    PEGBAR_OT_use_brush,
    PEGBAR_OT_scan_brushes,
    PEGBAR_OT_use_material,
)


def register():
    for c in classes:
        if issubclass(c, bpy.types.Panel) and "draw_header" in c.__dict__:
            c.bl_label = ""   # the translated title comes from draw_header
        bpy.utils.register_class(c)
    if not bpy.app.background:
        bpy.app.timers.register(lambda: (scan_brush_library(), None)[1], first_interval=1.0)


def unregister():
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
