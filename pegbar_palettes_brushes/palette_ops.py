# SPDX-License-Identifier: GPL-3.0-or-later
import os
import bpy
import bpy.utils.previews
from .common import T, active_gp, tag_redraw


_previews = None


# ---------------------------------------------------------------------------
# Colors: palettes that work like Toon Boom color pots. Each color is a Grease Pencil
# material, so changing a color changes every drawing that uses it.
# A color has a line material and, created when first used with the Fill tool, a paint
# material; both stay the same color.
# ---------------------------------------------------------------------------

from . import palettes as pal


PALETTE_DIR_NAME = os.path.join("Blender", "Pegbar", "Paletas")


_pal_lib = []          # [(display name, path)]


_sw_icons = {}         # material name -> (hex, icon id)


def safe_filename(name, default="sem nome"):
    bad = '<>:"/\\|?*'
    out = "".join("_" if c in bad or ord(c) < 32 else c for c in name).strip(" .")
    return out or default


def palette_library():
    folder = os.path.join(os.path.expanduser("~"), "Documents", PALETTE_DIR_NAME)
    os.makedirs(folder, exist_ok=True)
    return folder


def scan_palette_library():
    global _pal_lib
    try:
        folder = palette_library()
        _pal_lib = [(os.path.splitext(fn)[0], os.path.join(folder, fn))
                    for fn in sorted(os.listdir(folder), key=str.lower) if fn.lower().endswith(".json")]
    except OSError:
        _pal_lib = []


def _lin3(rgb):
    return [pal.srgb_to_linear(c) for c in rgb]


def _srgb3(lin):
    return tuple(pal.linear_to_srgb(c) for c in lin[:3])


def swatch_line(mat):
    """The line material of a palette color, given either of its two materials."""
    if mat is None or mat.get("pegbar_role") is None:
        return None
    if mat.get("pegbar_role") == "LINE":
        return mat
    return bpy.data.materials.get(mat.get("pegbar_pair", ""))


def swatch_rgb(line):
    return _srgb3(line.grease_pencil.color)


def palettes_of(ob):
    """{palette name: [line materials]} in slot order."""
    groups = {}
    for m in ob.data.materials:
        if m is not None and m.get("pegbar_role") == "LINE" and m.grease_pencil is not None:
            groups.setdefault(m.get("pegbar_swatch", ""), []).append(m)
    return groups


def make_swatch(ob, name, rgb, palette):
    for m in ob.data.materials:   # importing the same palette again updates its colors
        if m is not None and m.get("pegbar_role") == "LINE" and m.get("pegbar_swatch") == palette \
                and m.get("pegbar_name") == name:
            set_swatch_color(m, rgb)
            return m
    mat = bpy.data.materials.new(name)
    if mat.grease_pencil is None:
        bpy.data.materials.create_gpencil_data(mat)
    g = mat.grease_pencil
    lin = _lin3(rgb)
    g.color = (*lin, 1.0)
    g.fill_color = (*lin, 1.0)
    g.show_stroke = True
    g.show_fill = False
    mat["pegbar_role"] = "LINE"
    mat["pegbar_swatch"] = palette
    mat["pegbar_name"] = name
    mat["pegbar_rgb"] = lin
    ob.data.materials.append(mat)
    return mat


def set_swatch_color(line, rgb):
    lin = _lin3(rgb)
    line.grease_pencil.color = (*lin, line.grease_pencil.color[3])
    line["pegbar_rgb"] = lin
    fill = bpy.data.materials.get(line.get("pegbar_pair", ""))
    if fill is not None and fill.grease_pencil is not None:
        fill.grease_pencil.fill_color = (*lin, fill.grease_pencil.fill_color[3])
        fill["pegbar_rgb"] = lin


def paint_partner(ob, line):
    fill = bpy.data.materials.get(line.get("pegbar_pair", ""))
    if fill is None or fill.get("pegbar_role") != "FILL":
        fill = bpy.data.materials.new(f"{line.get('pegbar_name', line.name)} · {T('pal_fill')}")
        if fill.grease_pencil is None:
            bpy.data.materials.create_gpencil_data(fill)
        g = fill.grease_pencil
        g.show_stroke = False
        g.show_fill = True
        g.fill_color = (*line.grease_pencil.color[:3], 1.0)
        fill["pegbar_role"] = "FILL"
        fill["pegbar_swatch"] = line.get("pegbar_swatch", "")
        fill["pegbar_name"] = line.get("pegbar_name", line.name)
        fill["pegbar_pair"] = line.name
        fill["pegbar_rgb"] = list(line.grease_pencil.color[:3])
        line["pegbar_pair"] = fill.name
    if fill.name not in ob.data.materials:
        ob.data.materials.append(fill)
    return fill


def sync_swatches():
    """Keep line and paint of each color identical, whichever one was edited."""
    changed = False
    for m in bpy.data.materials:
        role = m.get("pegbar_role")
        if role is None or m.grease_pencil is None:
            continue
        g = m.grease_pencil
        cur = list(g.color[:3] if role == "LINE" else g.fill_color[:3])
        last = list(m.get("pegbar_rgb", cur))
        if len(last) == 3 and max(abs(a - b) for a, b in zip(cur, last)) < 1e-5:
            continue
        m["pegbar_rgb"] = cur
        other = bpy.data.materials.get(m.get("pegbar_pair", ""))
        if other is not None and other.grease_pencil is not None:
            og = other.grease_pencil
            if other.get("pegbar_role") == "LINE":
                og.color = (*cur, og.color[3])
            else:
                og.fill_color = (*cur, og.fill_color[3])
            other["pegbar_rgb"] = cur
        changed = True
    return changed


def swatch_icon(line):
    if _previews is None or line.grease_pencil is None:
        return 0
    rgb = swatch_rgb(line)
    hx = pal.hex_name(rgb)
    cached = _sw_icons.get(line.name)
    if cached and cached[0] == hx:
        return cached[1]
    key = f"sw_{line.name}_{hx}"
    prev = _previews.get(key) or _previews.new(key)
    n = 32
    px = [0.0] * (n * n * 4)
    for y in range(n):
        for x in range(n):
            i = (y * n + x) * 4
            edge = x in (0, n - 1) or y in (0, n - 1)
            px[i:i + 4] = (0.15, 0.15, 0.15, 1.0) if edge else (*rgb, 1.0)
    prev.image_size = (n, n)
    prev.image_pixels_float.foreach_set(px)
    _sw_icons[line.name] = (hx, prev.icon_id)
    return prev.icon_id


def _active_brush(context):
    gp = context.tool_settings.gpencil_paint
    return gp.brush if gp else None


def _apply_palette(ob, name, colors):
    made = [make_swatch(ob, n, c, name) for n, c in colors]
    if made:
        ob.active_material_index = list(ob.data.materials).index(made[0])
    return made


def _save_palette_json(name, lines):
    path = os.path.join(palette_library(), safe_filename(name) + ".json")
    pal.write_json(path, name, [(m.get("pegbar_name", m.name), swatch_rgb(m)) for m in lines])
    scan_palette_library()
    return path


class PEGBAR_OT_palette_import(bpy.types.Operator):
    """Import a color palette from Photoshop (.aco, .ase), Procreate (.swatches), Krita (.kpl, .gpl), GIMP (.gpl) or Toon Boom Harmony (.plt). It is also saved in your Pegbar palette library, so you can use it in any file"""
    bl_idname = "pegbar.palette_import"
    bl_label = "Import palette"
    bl_options = {"REGISTER", "UNDO"}

    filepath: bpy.props.StringProperty(subtype="FILE_PATH")
    filter_glob: bpy.props.StringProperty(default=pal.EXTENSIONS, options={"HIDDEN"})

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None

    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {"RUNNING_MODAL"}

    def execute(self, context):
        try:
            colors = pal.read_palette(self.filepath)
        except Exception as e:
            self.report({"ERROR"}, f"{T('brush_fail')}: {e}")
            return {"CANCELLED"}
        if not colors:
            self.report({"WARNING"}, T("pal_none"))
            return {"CANCELLED"}
        name = os.path.splitext(os.path.basename(self.filepath))[0]
        made = _apply_palette(active_gp(context), name, colors)
        try:
            _save_palette_json(name, made)
        except OSError:
            pass
        self.report({"INFO"}, f"{len(made)} {T('pal_made')}")
        tag_redraw(context)
        return {"FINISHED"}


class PEGBAR_OT_palette_load(bpy.types.Operator):
    """Use this palette from your Pegbar library in this drawing"""
    bl_idname = "pegbar.palette_load"
    bl_label = "Use palette"
    bl_options = {"REGISTER", "UNDO"}
    path: bpy.props.StringProperty()

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None

    def execute(self, context):
        try:
            colors = pal.read_palette(self.path)
        except Exception as e:
            self.report({"ERROR"}, str(e))
            return {"CANCELLED"}
        name = os.path.splitext(os.path.basename(self.path))[0]
        _apply_palette(active_gp(context), name, colors)
        tag_redraw(context)
        return {"FINISHED"}


class PEGBAR_OT_palette_save(bpy.types.Operator):
    """Save this palette in your Pegbar library (Documents/Blender/Pegbar/Paletas) to use it in other files"""
    bl_idname = "pegbar.palette_save"
    bl_label = "Save palette"
    palette: bpy.props.StringProperty()

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None

    def execute(self, context):
        lines = palettes_of(active_gp(context)).get(self.palette, [])
        if not lines:
            return {"CANCELLED"}
        path = _save_palette_json(self.palette or T("colors"), lines)
        self.report({"INFO"}, path)
        return {"FINISHED"}


class PEGBAR_OT_palette_export(bpy.types.Operator):
    """Export this palette for Photoshop (.aco), Krita / GIMP (.gpl) or Toon Boom Harmony (.plt)"""
    bl_idname = "pegbar.palette_export"
    bl_label = "Export palette"
    palette: bpy.props.StringProperty()
    filepath: bpy.props.StringProperty(subtype="FILE_PATH")
    filter_glob: bpy.props.StringProperty(default="*.aco;*.gpl;*.plt", options={"HIDDEN"})

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None

    def invoke(self, context, event):
        self.filepath = safe_filename(self.palette, "paleta") + ".aco"
        context.window_manager.fileselect_add(self)
        return {"RUNNING_MODAL"}

    def execute(self, context):
        lines = palettes_of(active_gp(context)).get(self.palette, [])
        colors = [(m.get("pegbar_name", m.name), swatch_rgb(m)) for m in lines]
        path = self.filepath
        if path.lower().endswith(".gpl"):
            pal.write_gpl(path, self.palette, colors)
        elif path.lower().endswith(".plt"):
            pal.write_plt(path, colors)
        else:
            if not path.lower().endswith(".aco"):
                path += ".aco"
            pal.write_aco(path, colors)
        self.report({"INFO"}, path)
        return {"FINISHED"}


class PEGBAR_OT_swatch_add(bpy.types.Operator):
    """Add a new color to this palette"""
    bl_idname = "pegbar.swatch_add"
    bl_label = "New color"
    bl_options = {"REGISTER", "UNDO"}
    palette: bpy.props.StringProperty()

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None

    def execute(self, context):
        ob = active_gp(context)
        cur = swatch_line(ob.active_material)
        rgb = swatch_rgb(cur) if cur else (0.05, 0.05, 0.05)
        pname = self.palette or (cur.get("pegbar_swatch") if cur else T("colors"))
        count = len(palettes_of(ob).get(pname, []))
        mat = make_swatch(ob, f"{T('pal_color')} {count + 1}", rgb, pname)
        ob.active_material_index = list(ob.data.materials).index(mat)
        tag_redraw(context)
        return {"FINISHED"}


class PEGBAR_OT_swatch_use(bpy.types.Operator):
    """Draw with this color (with the Fill tool it paints with it)"""
    bl_idname = "pegbar.swatch_use"
    bl_label = "Use color"
    bl_options = {"REGISTER", "UNDO"}
    name: bpy.props.StringProperty()

    @classmethod
    def description(cls, context, props):
        m = bpy.data.materials.get(props.name)
        if m is None:
            return ""
        return f"{m.get('pegbar_name', m.name)}  {pal.hex_name(swatch_rgb(m))}"

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None

    def execute(self, context):
        ob = active_gp(context)
        line = bpy.data.materials.get(self.name)
        if line is None:
            return {"CANCELLED"}
        if line.name not in ob.data.materials:
            ob.data.materials.append(line)
        brush = _active_brush(context)
        mat = line
        if brush is not None and brush.gpencil_brush_type == "FILL":
            mat = paint_partner(ob, line)
        if brush is not None and brush.gpencil_settings.use_material_pin:
            pinned = brush.gpencil_settings.material
            if pinned is not None and pinned.get("pegbar_role") is None and pinned.grease_pencil is not None \
                    and pinned.grease_pencil.stroke_style == "TEXTURE":
                # Imported textured brush: it keeps its own material, so give it this color.
                lin = line.grease_pencil.color[:3]
                pinned.grease_pencil.color = (*lin, 1.0)
                pinned.grease_pencil.mix_color = (*lin, 1.0)
                self.report({"INFO"}, T("pal_textured"))
            else:
                brush.gpencil_settings.material = mat
        ob.active_material_index = list(ob.data.materials).index(mat)
        tag_redraw(context)
        return {"FINISHED"}


class PEGBAR_OT_swatch_assign(bpy.types.Operator):
    """Give the selected strokes this color (Edit mode)"""
    bl_idname = "pegbar.swatch_assign"
    bl_label = "Color selection"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        ob = active_gp(context)
        return ob is not None and context.mode == "EDIT_GREASE_PENCIL" and swatch_line(ob.active_material)

    def execute(self, context):
        ob = active_gp(context)
        try:
            bpy.ops.grease_pencil.stroke_material_set(material=ob.active_material.name)
        except Exception as e:
            self.report({"ERROR"}, str(e))
            return {"CANCELLED"}
        return {"FINISHED"}


class PEGBAR_OT_palette_scan(bpy.types.Operator):
    """Look again for palettes in your Pegbar library"""
    bl_idname = "pegbar.palette_scan"
    bl_label = "Refresh palettes"

    def execute(self, context):
        scan_palette_library()
        return {"FINISHED"}


class PEGBAR_OT_swatch_sync(bpy.types.Operator):
    """Make the line and paint of each color match, after editing one of them"""
    bl_idname = "pegbar.swatch_sync"
    bl_label = "Sync line and paint"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        sync_swatches()
        return {"FINISHED"}


classes = (
    PEGBAR_OT_swatch_sync,
    PEGBAR_OT_palette_import,
    PEGBAR_OT_palette_load,
    PEGBAR_OT_palette_save,
    PEGBAR_OT_palette_export,
    PEGBAR_OT_swatch_add,
    PEGBAR_OT_swatch_use,
    PEGBAR_OT_swatch_assign,
    PEGBAR_OT_palette_scan,
)


def register():
    global _previews
    for c in classes:
        if issubclass(c, bpy.types.Panel) and "draw_header" in c.__dict__:
            c.bl_label = ""   # the translated title comes from draw_header
        bpy.utils.register_class(c)
    _previews = bpy.utils.previews.new()


def unregister():
    global _previews
    _sw_icons.clear()
    if _previews is not None:
        bpy.utils.previews.remove(_previews)
        _previews = None
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
