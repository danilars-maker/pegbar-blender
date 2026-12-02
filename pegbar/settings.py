# SPDX-License-Identifier: GPL-3.0-or-later
import os
import bpy
import bpy.utils.previews
from bpy.props import BoolProperty
from .common import P, T, prefs, tag_redraw
from .ui_2d import WORKSPACE_NAME


# --- Startup defaults ----------------------------------------------------------------

class PEGBAR_OT_save_startup(bpy.types.Operator):
    """Make the current file (layout, Pegbar 2D workspace, scene settings) the one Blender opens with File > New and at start. Your previous startup file is kept as a backup"""
    bl_idname = "pegbar.save_startup"
    bl_label = "Use this as my startup file"

    def invoke(self, context, event):
        return context.window_manager.invoke_confirm(self, event, message=T("startup_confirm"))

    def execute(self, context):
        import shutil
        path = bpy.utils.user_resource("CONFIG", path="startup.blend")
        backup = os.path.join(os.path.dirname(path), "startup_antes_do_pegbar.blend")
        if os.path.exists(path) and not os.path.exists(backup):
            shutil.copy2(path, backup)
        try:
            bpy.ops.wm.save_homefile()
        except Exception as e:
            self.report({"ERROR"}, str(e))
            return {"CANCELLED"}
        self.report({"INFO"}, T("startup_done"))
        return {"FINISHED"}


CFG_MAGIC = "pegbar-settings"


def _addon_version():
    try:
        import tomllib
        with open(os.path.join(os.path.dirname(__file__), "blender_manifest.toml"), "rb") as f:
            return tuple(int(x) for x in tomllib.load(f)["version"].split("."))
    except Exception:
        return (0, 0, 0)


CFG_SKIP = {"rna_type", "bl_idname"}


def pegbar_folder():
    folder = os.path.join(os.path.expanduser("~"), "Documents", "Blender", "Pegbar")
    os.makedirs(folder, exist_ok=True)
    return folder


def _prefs_to_dict(p):
    out = {}
    for prop in p.bl_rna.properties:
        k = prop.identifier
        if k in CFG_SKIP or prop.type in {"POINTER", "COLLECTION"} or getattr(prop, "subtype", "") in {"DIR_PATH", "FILE_PATH"}:
            continue
        v = getattr(p, k)
        if hasattr(v, "__len__") and not isinstance(v, str):
            v = list(v)
        if isinstance(v, set):
            v = sorted(v)
        out[k] = v
    return out


def _dict_to_prefs(p, data):
    done = 0
    order = [k for k in data if k != "keymap_style"] + (["keymap_style"] if "keymap_style" in data else [])
    for k in order:
        if k in CFG_SKIP or not hasattr(p, k):
            continue
        try:
            v = data[k]
            setattr(p, k, set(v) if isinstance(getattr(p, k), set) else v)
            done += 1
        except Exception:
            pass
    return done


class PEGBAR_OT_settings_save(bpy.types.Operator):
    """Save palettes, layer templates, shortcuts and Pegbar options in one .zip, to share with your team or keep as a backup"""
    bl_idname = "pegbar.settings_save"
    bl_label = "Save Pegbar settings"
    filepath: bpy.props.StringProperty(subtype="FILE_PATH")
    filter_glob: bpy.props.StringProperty(default="*.zip", options={"HIDDEN"})
    with_startup: BoolProperty(name="Include the interface (startup file)", default=True)

    def invoke(self, context, event):
        import datetime
        self.filepath = "Pegbar_configuracoes_" + datetime.date.today().strftime("%Y-%m-%d") + ".zip"
        context.window_manager.fileselect_add(self)
        return {"RUNNING_MODAL"}

    def draw(self, context):
        self.layout.prop(self, "with_startup", text=T("cfg_startup"))

    def execute(self, context):
        import zipfile, json, datetime
        path = self.filepath
        if not path.lower().endswith(".zip"):
            path += ".zip"
        p = prefs()
        info = {"magic": CFG_MAGIC, "version": ".".join(map(str, _addon_version())),
                "date": datetime.datetime.now().isoformat(timespec="seconds"),
                "blender": bpy.app.version_string}
        try:
            with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
                z.writestr("pegbar_info.json", json.dumps(info, indent=1))
                if p:
                    z.writestr("preferencias.json", json.dumps(_prefs_to_dict(p), indent=1, ensure_ascii=False))
                root = pegbar_folder()
                for sub in ("Paletas", "Modelos"):
                    d = os.path.join(root, sub)
                    if os.path.isdir(d):
                        for fn in sorted(os.listdir(d)):
                            fp = os.path.join(d, fn)
                            if os.path.isfile(fp):
                                z.write(fp, sub + "/" + fn)
                if self.with_startup:
                    sp = bpy.utils.user_resource("CONFIG", path="startup.blend")
                    if os.path.exists(sp):
                        z.write(sp, "startup.blend")
        except OSError as e:
            self.report({"ERROR"}, str(e))
            return {"CANCELLED"}
        self.report({"INFO"}, f"{T('cfg_saved')} {path}")
        return {"FINISHED"}


class PEGBAR_OT_settings_load(bpy.types.Operator):
    """Load a Pegbar settings .zip (yours or your team's): palettes, layer templates, shortcuts and options. Files with the same name are replaced"""
    bl_idname = "pegbar.settings_load"
    bl_label = "Load Pegbar settings"
    filepath: bpy.props.StringProperty(subtype="FILE_PATH")
    filter_glob: bpy.props.StringProperty(default="*.zip", options={"HIDDEN"})
    with_startup: BoolProperty(name="Include the interface (startup file)", default=True)

    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {"RUNNING_MODAL"}

    def draw(self, context):
        self.layout.prop(self, "with_startup", text=T("cfg_startup"))

    def execute(self, context):
        import zipfile, json, shutil
        try:
            z = zipfile.ZipFile(self.filepath)
        except (OSError, zipfile.BadZipFile):
            self.report({"ERROR"}, T("cfg_bad"))
            return {"CANCELLED"}
        with z:
            names = z.namelist()
            try:
                info = json.loads(z.read("pegbar_info.json"))
                assert info.get("magic") == CFG_MAGIC
            except Exception:
                self.report({"ERROR"}, T("cfg_bad"))
                return {"CANCELLED"}
            root = pegbar_folder()
            restart = False
            for n in names:
                base = os.path.basename(n)
                if not base or ".." in n.replace("\\", "/").split("/"):
                    continue
                if n.startswith("Paletas/") or n.startswith("Modelos/"):
                    dest = os.path.join(root, n.split("/", 1)[0], base)
                elif n == "startup.blend" and self.with_startup:
                    dest = bpy.utils.user_resource("CONFIG", path="startup.blend")
                    backup = os.path.join(os.path.dirname(dest), "startup_antes_do_pegbar.blend")
                    if os.path.exists(dest) and not os.path.exists(backup):
                        shutil.copy2(dest, backup)
                    restart = True
                else:
                    continue
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                with z.open(n) as src, open(dest, "wb") as out:
                    shutil.copyfileobj(src, out)
            p = prefs()
            if p and "preferencias.json" in names:
                _dict_to_prefs(p, json.loads(z.read("preferencias.json")))
                try:
                    bpy.ops.wm.save_userpref()
                except Exception:
                    pass
        try:
            bpy.ops.pegbar.palette_scan()      # from the Pegbar Palettes & Brushes add-on, when installed
        except (AttributeError, RuntimeError):
            pass
        try:
            bpy.ops.asset.library_refresh()
        except Exception:
            pass
        self.report({"INFO"}, T("cfg_loaded") + (". " + T("cfg_restart") if restart else ""))
        tag_redraw(context)
        return {"FINISHED"}


class PEGBAR_OT_restore_startup(bpy.types.Operator):
    """Go back to the startup file you had before Pegbar"""
    bl_idname = "pegbar.restore_startup"
    bl_label = "Restore previous startup file"

    @classmethod
    def poll(cls, context):
        path = bpy.utils.user_resource("CONFIG", path="startup_antes_do_pegbar.blend")
        return os.path.exists(path)

    def execute(self, context):
        import shutil
        folder = bpy.utils.user_resource("CONFIG")
        shutil.copy2(os.path.join(folder, "startup_antes_do_pegbar.blend"), os.path.join(folder, "startup.blend"))
        self.report({"INFO"}, T("startup_restored"))
        return {"FINISHED"}


@bpy.app.handlers.persistent
def _open_workspace_on_load(*_):
    if prefs() is None or not P().auto_workspace:
        return
    ws = bpy.data.workspaces.get(WORKSPACE_NAME)
    if ws is None or not any(o.type == "GREASEPENCIL" for o in bpy.data.objects):
        return

    def _switch():
        try:
            for win in bpy.context.window_manager.windows:
                win.workspace = ws
        except Exception:
            pass
        return None
    bpy.app.timers.register(_switch, first_interval=0.1)


classes = (
    PEGBAR_OT_save_startup,
    PEGBAR_OT_settings_save,
    PEGBAR_OT_settings_load,
    PEGBAR_OT_restore_startup,
)


def register():
    for c in classes:
        if issubclass(c, bpy.types.Panel) and "draw_header" in c.__dict__:
            c.bl_label = ""   # the translated title comes from draw_header
        bpy.utils.register_class(c)
    bpy.app.handlers.load_post.append(_open_workspace_on_load)


def unregister():
    if _open_workspace_on_load in bpy.app.handlers.load_post:
        bpy.app.handlers.load_post.remove(_open_workspace_on_load)
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
