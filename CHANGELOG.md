# Changelog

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
