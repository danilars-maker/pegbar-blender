# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
import bpy.utils.previews
from bpy.props import IntProperty, BoolProperty
from .common import LIB_LIMIT, P, T, active_gp, active_layer, drawing_frame_at, frame_numbers, prefs, remap_frames, shift_after, tag_redraw
from .thumbs import LayerOperator
from .light import LIGHT_LAYER


# ---------------------------------------------------------------------------
# Timing tools (v0.13): exact hold, default hold for new drawings, split, retime,
# copy timing, play modes, pose test, symmetry, pivot points, formats, inbetweens.
# ---------------------------------------------------------------------------

def hold_of(layer, src):
    """Frames the drawing keyed at `src` stays on screen (None for the last drawing)."""
    later = [n for n in frame_numbers(layer) if n > src]
    return later[0] - src if later else None


class PEGBAR_OT_hold_set(LayerOperator, bpy.types.Operator):
    """Type how many frames the current drawing lasts (the drawings after it move)"""
    bl_idname = "pegbar.hold_set"
    bl_label = "Drawing length"
    frames: IntProperty(name="Frames", min=1, max=999, default=2)

    def invoke(self, context, event):
        layer = active_layer(context)
        src = drawing_frame_at(layer, context.scene.frame_current)
        if src is None:
            self.report({"WARNING"}, T("no_draw"))
            return {"CANCELLED"}
        self.frames = hold_of(layer, src) or P().new_hold
        return context.window_manager.invoke_props_dialog(self, width=220)

    def draw(self, context):
        self.layout.prop(self, "frames", text=T("hold_frames"))

    def execute(self, context):
        layer = active_layer(context)
        src = drawing_frame_at(layer, context.scene.frame_current)
        if src is None:
            return {"CANCELLED"}
        cur = hold_of(layer, src)
        if cur is None:
            # last drawing: put an empty key after it so its length is visible
            layer.frames.new(src + self.frames)
            return {"FINISHED"}
        shift_after(layer, src, self.frames - cur)
        tag_redraw(context)
        return {"FINISHED"}


class PEGBAR_OT_split_hold(LayerOperator, bpy.types.Operator):
    """Split a long exposure in two: from the current frame on (or from the middle), a copy of the drawing takes over so you can change it"""
    bl_idname = "pegbar.split_hold"
    bl_label = "Split exposure"

    def execute(self, context):
        layer = active_layer(context)
        cur = context.scene.frame_current
        src = drawing_frame_at(layer, cur)
        if src is None:
            self.report({"WARNING"}, T("no_draw"))
            return {"CANCELLED"}
        length = hold_of(layer, src) or 2
        at = cur if cur > src else src + length // 2
        if length < 2 or at <= src:
            self.report({"WARNING"}, T("split_short"))
            return {"CANCELLED"}
        layer.frames.copy(src, at)
        context.scene.frame_set(at)
        tag_redraw(context)
        return {"FINISHED"}


class PEGBAR_OT_retime(LayerOperator, bpy.types.Operator):
    """Stretch or squeeze the timing of the selected drawings (or the whole layer), keeping the proportions"""
    bl_idname = "pegbar.retime"
    bl_label = "Stretch / squeeze"
    percent: IntProperty(name="Speed", min=10, max=1000, default=150, subtype="PERCENTAGE")
    all_layers: BoolProperty(name="All layers", default=False)

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self, width=260)

    def draw(self, context):
        lay = self.layout
        lay.prop(self, "percent", text=T("retime_pct"))
        lay.prop(self, "all_layers", text=T("all_layers"))
        lay.label(text=T("retime_hint"), icon="INFO")

    def execute(self, context):
        ob = active_gp(context)
        layers = [l for l in ob.data.layers if l.name != LIGHT_LAYER] if self.all_layers else [active_layer(context)]
        f = self.percent / 100.0
        for layer in layers:
            nums = frame_numbers(layer)
            sel = [f_.frame_number for f_ in layer.frames if f_.select and f_.frame_number > LIB_LIMIT]
            scope = sorted(sel) if sel else nums
            if not scope:
                continue
            first, last = scope[0], scope[-1]
            after = [n for n in nums if n > last]
            end = after[0] if after else None
            mapping, prev = {}, None
            for n in scope:
                new = first + int(round((n - first) * f))
                if prev is not None and new <= prev:
                    new = prev + 1
                mapping[n] = new
                prev = new
            if end is not None:
                new_end = max(first + int(round((end - first) * f)), prev + 1)
                delta = new_end - end
                if delta > 0:
                    shift_after(layer, last, delta)
                    remap_frames(layer, mapping)
                else:
                    remap_frames(layer, mapping)
                    shift_after(layer, last, delta)
            else:
                remap_frames(layer, mapping)
        tag_redraw(context)
        return {"FINISHED"}


class PEGBAR_OT_timing_copy(LayerOperator, bpy.types.Operator):
    """Remember the timing of this layer (when each drawing comes in)"""
    bl_idname = "pegbar.timing_copy"
    bl_label = "Copy timing"

    def execute(self, context):
        nums = frame_numbers(active_layer(context))
        if not nums:
            return {"CANCELLED"}
        context.window_manager["pegbar_timing"] = [n - nums[0] for n in nums]
        self.report({"INFO"}, f"{len(nums)} {T('timing_saved')}")
        return {"FINISHED"}


class PEGBAR_OT_timing_paste(LayerOperator, bpy.types.Operator):
    """Give this layer the timing you copied: its drawings, in order, come in on the same frames"""
    bl_idname = "pegbar.timing_paste"
    bl_label = "Paste timing"

    @classmethod
    def poll(cls, context):
        return active_layer(context) is not None and "pegbar_timing" in context.window_manager

    def execute(self, context):
        layer = active_layer(context)
        pattern = list(context.window_manager["pegbar_timing"])
        nums = frame_numbers(layer)
        if not nums or not pattern:
            return {"CANCELLED"}
        start = nums[0]
        mapping, prev = {}, None
        step = (pattern[-1] - pattern[-2]) if len(pattern) > 1 else 1
        for i, n in enumerate(nums):
            new = start + (pattern[i] if i < len(pattern) else pattern[-1] + step * (i - len(pattern) + 1))
            if prev is not None and new <= prev:
                new = prev + 1
            mapping[n] = new
            prev = new
        remap_frames(layer, mapping)
        tag_redraw(context)
        return {"FINISHED"}


# --- Play modes: loop, ping-pong, once ------------------------------------------

_play = {"last": None, "busy": False}


def _play_range(scene):
    if scene.use_preview_range:
        return scene.frame_preview_start, scene.frame_preview_end
    return scene.frame_start, scene.frame_end


def _restart_play(scene, frame, reverse, stop=False):
    def go():
        try:
            wm = bpy.context.window_manager
            win = wm.windows[0]
            with bpy.context.temp_override(window=win, screen=win.screen):
                bpy.ops.screen.animation_cancel(restore_frame=False)
                scene.frame_set(frame)
                if not stop:
                    bpy.ops.screen.animation_play(reverse=reverse)
        except Exception:
            pass
        _play["busy"] = False
        _play["last"] = None
        return None
    _play["busy"] = True
    bpy.app.timers.register(go, first_interval=0.0)


@bpy.app.handlers.persistent
def _play_mode_handler(scene, *_):
    if prefs() is None or P().play_mode == "LOOP" or _play["busy"]:
        _play["last"] = None
        return
    screen = bpy.context.screen
    if screen is None or not screen.is_animation_playing:
        _play["last"] = None
        return
    f = scene.frame_current
    last = _play["last"]
    _play["last"] = f
    if last is None:
        return
    s, e = _play_range(scene)
    near = max(2, int(scene.render.fps / scene.render.fps_base / 6))
    wrapped_fwd = f < last and last >= e - near
    wrapped_back = f > last and last <= s + near
    if P().play_mode == "ONCE" and wrapped_fwd:
        _restart_play(scene, e, False, stop=True)
    elif P().play_mode == "PINGPONG":
        if wrapped_fwd:
            _restart_play(scene, e, True)
        elif wrapped_back:
            _restart_play(scene, s, False)


class PEGBAR_OT_pose_test(LayerOperator, bpy.types.Operator):
    """Pose test: play in real time showing only keys and extremes, each held until the next one. Esc or a click stops"""
    bl_idname = "pegbar.pose_test"
    bl_label = "Pose test"
    bl_options = {"REGISTER"}

    def invoke(self, context, event):
        layer = active_layer(context)
        self.keys = [f.frame_number for f in layer.frames if f.frame_number > LIB_LIMIT
                     and f.keyframe_type in {"KEYFRAME", "EXTREME"}]
        self.keys.sort()
        if len(self.keys) < 2:
            self.report({"WARNING"}, T("pose_need"))
            return {"CANCELLED"}
        scene = context.scene
        self.origin = scene.frame_current
        self.s, self.e = _play_range(scene)
        self.f = self.s
        self.shown = None
        fps = scene.render.fps / scene.render.fps_base
        wm = context.window_manager
        self.timer = wm.event_timer_add(1.0 / fps, window=context.window)
        wm.modal_handler_add(self)
        context.workspace.status_text_set(T("flip_hint"))
        return {"RUNNING_MODAL"}

    def modal(self, context, event):
        if event.type == "TIMER":
            show = max([k for k in self.keys if k <= self.f], default=self.keys[0])
            if show != self.shown:
                context.scene.frame_set(show)
                self.shown = show
            self.f = self.s if self.f >= self.e else self.f + 1
            return {"RUNNING_MODAL"}
        if event.type in {"ESC", "RET", "SPACE", "LEFTMOUSE", "RIGHTMOUSE"} and event.value == "PRESS":
            context.window_manager.event_timer_remove(self.timer)
            context.workspace.status_text_set(None)
            context.scene.frame_set(self.origin)
            return {"FINISHED"}
        return {"PASS_THROUGH"}


classes = (
    PEGBAR_OT_hold_set,
    PEGBAR_OT_split_hold,
    PEGBAR_OT_retime,
    PEGBAR_OT_timing_copy,
    PEGBAR_OT_timing_paste,
    PEGBAR_OT_pose_test,
)


def register():
    for c in classes:
        if issubclass(c, bpy.types.Panel) and "draw_header" in c.__dict__:
            c.bl_label = ""   # the translated title comes from draw_header
        bpy.utils.register_class(c)
    bpy.app.handlers.frame_change_post.append(_play_mode_handler)


def unregister():
    if _play_mode_handler in bpy.app.handlers.frame_change_post:
        bpy.app.handlers.frame_change_post.remove(_play_mode_handler)
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
