# SPDX-License-Identifier: GPL-3.0-or-later
import os
import bpy
import bpy.utils.previews
from .common import P, T, _enum_cache, active_gp, prefs, safe_filename, tag_redraw
from .light import LIGHT_LAYER


# --- Layer templates ---------------------------------------------------------------

ROUGH_TINT = (0.2, 0.45, 1.0, 1.0)


LAYER_TEMPLATES = {
    #  bottom -> top: (name key, channel color, rough look)
    "CLASSIC": ("lt_classic", [("lt_color", (0.9, 0.6, 0.2), False), ("lt_line", (0.2, 0.2, 0.2), False),
                               ("lt_rough", (0.2, 0.45, 1.0), True)]),
    "CHARACTER": ("lt_character", [("lt_bg", (0.3, 0.7, 0.4), False), ("lt_shadow", (0.5, 0.4, 0.7), False),
                                   ("lt_color", (0.9, 0.6, 0.2), False), ("lt_line", (0.2, 0.2, 0.2), False),
                                   ("lt_rough", (0.2, 0.45, 1.0), True), ("lt_fx", (0.95, 0.85, 0.3), False)]),
    "BOARD": ("lt_board", [("lt_bg", (0.3, 0.7, 0.4), False), ("lt_chars", (0.2, 0.2, 0.2), False),
                           ("lt_notes", (0.95, 0.3, 0.3), False)]),
}


def layer_templates_dir():
    folder = os.path.join(os.path.expanduser("~"), "Documents", "Blender", "Pegbar", "Modelos")
    os.makedirs(folder, exist_ok=True)
    return folder


def _template_items(self, context):
    items = [(k, T(v[0]), "") for k, v in LAYER_TEMPLATES.items()]
    try:
        for fn in sorted(os.listdir(layer_templates_dir()), key=str.lower):
            if fn.lower().endswith(".json"):
                items.append(("FILE:" + fn, os.path.splitext(fn)[0], ""))
    except OSError:
        pass
    _enum_cache["layer_templates"] = items
    return items


def _template_layers(key):
    """[{name, color, rough, opacity, tint, tint_factor, blend}] bottom -> top."""
    import json as _json
    if key.startswith("FILE:"):
        with open(os.path.join(layer_templates_dir(), key[5:]), encoding="utf-8") as f:
            return _json.load(f).get("layers", [])
    out = []
    for name_key, color, rough in LAYER_TEMPLATES[key][1]:
        out.append({"name": T(name_key), "color": list(color), "rough": rough,
                    "opacity": 0.5 if rough else 1.0})
    return out


def apply_layer_template(ob, scene, layers):
    made = 0
    for spec in layers:
        if ob.data.layers.get(spec["name"]) is not None:
            continue
        lay = ob.data.layers.new(spec["name"])
        ob.data.layers.move_top(lay)
        try:
            lay.channel_color = spec.get("color", (0.5, 0.5, 0.5))[:3]
        except (AttributeError, TypeError):
            pass
        lay.opacity = spec.get("opacity", 1.0)
        if spec.get("rough"):
            lay.tint_color = ROUGH_TINT[:3]
            lay.tint_factor = 0.7
        elif "tint" in spec:
            lay.tint_color = spec["tint"][:3]
            lay.tint_factor = spec.get("tint_factor", 0.0)
        if spec.get("blend"):
            try:
                lay.blend_mode = spec["blend"]
            except TypeError:
                pass
        lay.frames.new(scene.frame_start)
        made += 1
    return made


class PEGBAR_OT_layer_template(bpy.types.Operator):
    """Add the layers of this template (layers that already exist are kept)"""
    bl_idname = "pegbar.layer_template"
    bl_label = "Add template layers"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None and prefs() is not None

    def execute(self, context):
        ob = active_gp(context)
        try:
            layers = _template_layers(P().layer_template)
        except Exception as e:
            self.report({"ERROR"}, str(e))
            return {"CANCELLED"}
        n = apply_layer_template(ob, context.scene, layers)
        self.report({"INFO"}, f"{n} {T('lt_made')}")
        tag_redraw(context)
        return {"FINISHED"}


class PEGBAR_OT_layer_template_save(bpy.types.Operator):
    """Save this object's layers (names, colors, opacity) as a template for other files"""
    bl_idname = "pegbar.layer_template_save"
    bl_label = "Save layers as template"
    name: bpy.props.StringProperty(name="Name", default="")

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None

    def invoke(self, context, event):
        self.name = active_gp(context).name
        return context.window_manager.invoke_props_dialog(self)

    def draw(self, context):
        self.layout.prop(self, "name", text=T("lib_name"))

    def execute(self, context):
        import json as _json
        ob = active_gp(context)
        layers = []
        for lay in ob.data.layers:
            if lay.name == LIGHT_LAYER:
                continue
            spec = {"name": lay.name, "opacity": round(lay.opacity, 3),
                    "tint": [round(v, 3) for v in lay.tint_color], "tint_factor": round(lay.tint_factor, 3),
                    "blend": lay.blend_mode}
            try:
                spec["color"] = [round(v, 3) for v in lay.channel_color]
            except (AttributeError, TypeError):
                pass
            layers.append(spec)
        path = os.path.join(layer_templates_dir(), safe_filename(self.name, "modelo") + ".json")
        with open(path, "w", encoding="utf-8") as f:
            _json.dump({"pegbar_layers": 1, "layers": layers}, f, ensure_ascii=False, indent=1)
        self.report({"INFO"}, path)
        return {"FINISHED"}


classes = (
    PEGBAR_OT_layer_template,
    PEGBAR_OT_layer_template_save,
)


def register():
    for c in classes:
        if issubclass(c, bpy.types.Panel) and "draw_header" in c.__dict__:
            c.bl_label = ""   # the translated title comes from draw_header
        bpy.utils.register_class(c)


def unregister():
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
