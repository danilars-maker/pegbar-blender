# Pegbar by Coffee Cat — 2D animation tools for Blender

**Friendly frame-by-frame animation for Grease Pencil, made by a 2D animator for animators.**

Pegbar turns Blender 5's Grease Pencil into a 2D animation desk: a "New drawing" button, holds, onion skin, light table, flipping, inbetweens, X-sheet and lip-sync — with named buttons and no 3D knowledge needed. The interface speaks Portuguese, English and Spanish.

[Download](https://github.com/danilars-maker/pegbar-blender/releases/latest) · [Manual (EN)](https://coffeecat.com.br/pegbar-blender/manual-en.html) · [Manual (PT)](https://coffeecat.com.br/pegbar-blender/manual.html) · [Manual (ES)](https://coffeecat.com.br/pegbar-blender/manual-es.html) · [Buy us a coffee ☕](https://buymeacoffee.com/studiocoffeecat)

![Pegbar 2D workspace in Blender](docs/img/pegbar-blender-interface.jpg)

## Features

- **2D workspace**: paper canvas, named buttons in the top bar (Draw, Edit, Move, New drawing, Duplicate, Onion, Light table, Mirror, turn ±15°, Field), timeline thumbnails and the full Pegbar sidebar. "Show 3D" brings regular Blender back.
- **Drawings and timing**: new/duplicate/cut/copy/paste drawings, hold ±1, set length, split, stretch/squeeze, put a layer on 1s–4s, copy timing between layers, insert or remove a frame in every layer, X-sheet.
- **Labels**: key, extreme, breakdown, moving hold and jitter, shown in color in the timeline.
- **Watching**: onion skin, light table with a pinned drawing, flip around / flip keys, Shift and Trace, pose test, loop / ping-pong / once playback.
- **Inbetweens**: one-click inbetween with favor, on-screen timing charts with easing, and auto inbetweens to the next key (as a rough to redraw).
- **Cycles**: in order, ping-pong or random, linked or independent.
- **Canvas**: canvas rotation (Ctrl+Alt+drag), canvas flip that never reaches the render, live mirrored drawing, drawing pivot, 12F field chart, safe areas, format presets (YouTube, Reels, Square, Feed, Cinema).
- **Layers**: layer templates (classic, character + background, storyboard, your own) and layer pegbars (parenting).
- **Audio and lip-sync**: waveform in the timeline, scrubbing, drawing library (hands, eyes, mouths), mouths from audio loudness or from Rhubarb / Papagayo files.
- **Shortcuts**: keep Blender's keys, or use Toon Boom Harmony or TVPaint style.
- **Startup**: open 2D files in the Pegbar workspace and make your setup the startup file (your old one is backed up).
- **Team settings**: save palettes, templates, shortcuts and options in one zip and load it on any computer — same setup for the whole team, and a backup for you.

## Three add-ons, install what you need

| Add-on | What it does | Folder |
|---|---|---|
| **Pegbar by Coffee Cat** | The 2D desk: workspace, drawings, timing, onion skin, light table, inbetweens, cycles, X-sheet, canvas tools, lip-sync | [`pegbar/`](pegbar) |
| **Pegbar Palettes & Brushes** | Color palettes from Photoshop, Procreate, Krita, GIMP and Toon Boom Harmony (.plt); global line/paint colors; stabilizer and pressure presets; .abr / Procreate brush import | [`pegbar_palettes_brushes/`](pegbar_palettes_brushes) |
| **Pegbar Export** | MP4, PNG, GIF and drawings export; bridge to Photoshop (layered PSD), Krita and Clip Studio, and back | [`pegbar_export/`](pegbar_export) |

Each one works alone. Together they share the language of the main add-on.

## Install

1. Get **Blender 5.0 or newer**.
2. Download `pegbar-blender-x.y.z.zip` from [Releases](https://github.com/danilars-maker/pegbar-blender/releases).
3. In Blender: **Edit › Preferences › Get Extensions › ⌄ › Install from Disk…** and pick the zip (or drag the zip into Blender).
4. In the 3D view press **N**, open the **Pegbar** tab, click **Create 2D scene**, then **Open Pegbar 2D workspace**.

Set the language in **Edit › Preferences › Add-ons › Pegbar**.

## Building from source

Each add-on lives in its own folder (`pegbar/`, `pegbar_palettes_brushes/`, `pegbar_export/`). To make an installable zip of one:

```bash
cd pegbar
blender --command extension build --output-dir ..
```

Or zip the contents of `pegbar/` (files at the root of the zip, not inside a folder).

## Reporting bugs

Open an [issue](https://github.com/danilars-maker/pegbar-blender/issues) with your Blender version, Pegbar version, operating system, and the steps to reproduce. Screenshots help a lot.

## Support

Pegbar is free and made by an independent animator. If it saves you time, [buy us a coffee](https://buymeacoffee.com/studiocoffeecat). ☕

Also by Coffee Cat: [Pegbar for Photoshop](https://coffeecat.com.br/pegbar).

## License

GPL-3.0-or-later, the same license as Blender. See [LICENSE](LICENSE).
Copyright © 2026 Coffee Cat Studio — Danila Ribeiro, São Bernardo do Campo, Brazil.

Blender is a trademark of the Blender Foundation. Pegbar is an independent project and is not affiliated with the Blender Foundation, Adobe, Toon Boom, TVPaint, Krita or Celsys.
