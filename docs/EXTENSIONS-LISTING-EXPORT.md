# Blender Extensions — Pegbar Export

| Campo | Valor |
|---|---|
| id | `pegbar_export` |
| Name | Pegbar Export |
| Tagline (máx. 64) | Export video, GIF and PSD from 2D Grease Pencil animation |
| Type | add-on |
| Tags | Grease Pencil, Import-Export |
| Versão | 0.1.0 |
| Permissions | files: Export images, PSD, GIF and video |

## Description

Export tools for 2D Grease Pencil animation in Blender 5. It works on its own and pairs with Pegbar by Coffee Cat, but does not need it.

- Export MP4, PNG sequence, a light GIF (holds are merged to keep the file small) or one transparent PNG per drawing. Stops at the last drawing.
- Send to Photoshop as a layered PSD in the Pegbar convention: one group per layer, one layer per drawing named with its frame and hold, plus a paper layer.
- Send image sequences per layer to Krita, Clip Studio, TVPaint or a video editor, or one image per drawing with an exposure sheet CSV.
- Bring finished art back as an image sequence on a camera-filling plane.
- Pure Python, nothing extra to install. Interface in English, Portuguese and Spanish.

**Support / issues:** https://github.com/danilars-maker/pegbar-blender/issues

## Release notes (Initial Version)
First release as its own add-on. It was part of Pegbar by Coffee Cat 0.15.1 and was split out so each add-on does one thing.
