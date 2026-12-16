# Changelog

## Palettes and Brushes 0.1.2
- Add-on name changed from "Pegbar Palettes & Brushes" to "Pegbar Palettes and Brushes", because the ampersand showed as "&amp;" on extensions.blender.org. No change in features.

## 0.16.1 (Pegbar) · Palettes & Brushes 0.1.1 · Export 0.1.1 — Reviewer fixes
Changes requested by the extensions.blender.org reviewer.
- No donation links inside Blender: the "Support Pegbar" panel and the coffee buttons were removed from all three add-ons (the link stays on the website and on GitHub).
- **Palettes & Brushes**: removed the depsgraph handler (line and paint colors now match when you click **Sync line and paint**), removed the file-load handler that rewrote brush settings (use **Apply to active brush** or **Apply to all brushes** when you want the preset), removed the brush-list scan and its startup timer (imported brushes are assets and show up in the brush asset shelf), removed the "Paint" tag.
- **Pegbar**: removed the depsgraph handler that redrew the dope sheet thumbnails.

## 0.16.0 — Split into three add-ons
At the request of the extensions.blender.org reviewers, Pegbar is now three independent add-ons, each with its own page, so you only install what you use. Nothing was removed; the code was also split into small modules.
- **Pegbar by Coffee Cat** (`pegbar`): the 2D workspace, drawings, timing, onion skin, light table, flipping, inbetweens, cycles, X-sheet, canvas tools, audio and lip-sync, team settings.
- **Pegbar Palettes & Brushes** (`pegbar_palettes_brushes` 0.1.0): color palettes (Photoshop, Procreate, Krita, GIMP, Toon Boom Harmony, JSON), global line/paint colors, stabilizer and pen-pressure presets, .abr / Procreate brush import.
- **Pegbar Export** (`pegbar_export` 0.1.0): MP4 / PNG / GIF / drawings export and the bridge to Photoshop (PSD), Krita and Clip Studio.
- Each add-on works alone. When the main Pegbar is installed, the other two follow its language and its right-column dock option; otherwise they use their own language setting.
- Their panels now appear as their own panels in the Pegbar sidebar tab, below the main panel.
- "Save my settings" no longer includes imported brushes (they belong to Pegbar Palettes & Brushes); palettes and layer templates are still saved. Loading a team file refreshes the palette list when Pegbar Palettes & Brushes is installed.

## 0.15.1
- **Support Pegbar** panel (folded by default) and a button in the add-on preferences with the Buy Me a Coffee link. Pegbar stays free.

## 0.15.0
- **Toon Boom Harmony palettes**: import and export `.plt` (solid colors with their names; gradients use their middle color).
- **Team settings**: "Save my settings" packs palettes, layer templates, imported brushes, shortcuts, Pegbar options and (optionally) the startup interface into one `.zip`; "Load settings" installs it on another computer, so a whole team works with the same setup. It also works as a backup.
- Fix: "Always use these colors" in Onion skin now works (the button was not registered in 0.14.2).

## 0.14.2
- Onion skin: separate colors for before and after (red / green by default), shown as swatches next to the Onion button and in the Onion skin panel, plus strength and fade with distance. "Always use these colors" saves your pair for every file.

## 0.14.1
- Manifest declares the files permission (palettes, brushes, images, PSD and video), as required by extensions.blender.org. No change in features.

## 0.14.0 — Bridge
- **Send to another program**: Photoshop PSD in the Pegbar convention (one `[ANIM]` group per layer, one layer per drawing named `F003 [x2] {K}`, paper layer), image sequences per layer for Krita / Clip Studio / TVPaint, or one image per drawing plus an exposure sheet CSV.
- **Bring finished art back**: import an image sequence as a camera-filling plane; gaps in the numbering hold the previous image.
- Pure-Python PSD writer (no extra installs).

## 0.13.0 — Timing tools
- Set hold length, split a hold, stretch/squeeze selected frames, copy/paste timing between layers.
- Playback modes: loop, ping-pong, once. Pose test (keys and extremes only).
- Cycles in order, ping-pong or random.
- Live mirrored drawing (left/right, top/bottom) with apply.
- Drawing pivot (corners, edges, center); flip drawing uses it.
- Format presets (YouTube, Reels, Square, Feed, Cinema) and safe areas.
- Inbetween on the current frame with favor; on-screen timing charts with easing and auto inbetweens to the next key.
- "New drawing" honors the "New on" exposure and ripples the following drawings.

## 0.12.1
- The full Pegbar sidebar stays open in the 2D workspace as a guide.
- Header buttons now show their names (New drawing, Duplicate, Onion…).
- Optional: Pegbar panels in the Properties column too.

## 0.12.0 — 2D interface
- Pegbar 2D workspace with its own top bar and timeline bar, paper-colored canvas, 3D clutter hidden. "Show 3D" escape hatch.

## 0.11.0
- Canvas rotation (Ctrl+Alt+drag, ±15°, Ctrl+Alt+0 to straighten).
- 12F field chart.
- Layer templates (classic, character + background, storyboard, your own).
- Open 2D files in the Pegbar workspace; save/restore the startup file.

## 0.10.0
- Audio import, waveform in the timeline, scrubbing.
- Drawing library (save and swap hands, eyes, mouths).
- Lip-sync from audio loudness or Rhubarb / Papagayo files.

## 0.9.0
- Palettes: import .aco, .ase, .swatches, .kpl, .gpl, .json; global line/paint colors; save and export; "My palettes" library.
- Stroke feel: stabilizer and pen-pressure presets for every brush.

## 0.8.0
- Export to MP4, PNG sequence, GIF and drawings only.
- Light table (fade the rest, pin a drawing).

## 0.1.0 – 0.7.0
- Pegbar timeline: new / duplicate / cut / copy / paste drawings, holds, exposure on 1s–4s, labels, onion skin, canvas and drawing flip, flipping, Shift and Trace, layer pegbars, cycles, X-sheet, thumbnails, brush import (.abr, Procreate), Toon Boom and TVPaint shortcut presets, Portuguese / English / Spanish interface.
