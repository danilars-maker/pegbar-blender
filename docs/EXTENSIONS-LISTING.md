# Blender Extensions (extensions.blender.org) — texto da página

Copie e cole cada campo no formulário de envio. O site lê nome, tagline, tags, licença e versão do `blender_manifest.toml` dentro do zip; o resto você preenche lá.

## Campos que vêm do manifesto (já prontos)
| Campo | Valor |
|---|---|
| id | `pegbar` |
| Name | Pegbar by Coffee Cat |
| Tagline (máx. 64) | Friendly 2D frame-by-frame animation tools for Grease Pencil *(60 caracteres)* |
| Type | add-on |
| Tags | Animation, Grease Pencil |
| License | GPL-3.0-or-later |
| Blender mínimo | 5.0.0 |
| Website | https://coffeecat.com.br |
| Permissions | files: Import/export palettes, brushes, images, PSD and video |

## Description (cole no campo de descrição — aceita Markdown)

Pegbar turns Grease Pencil into a friendly 2D frame-by-frame animation desk. It was made by a 2D animator for animators coming from paper, Toon Boom, TVPaint or Photoshop who want to animate in Blender without learning 3D first.

**A workspace made for drawing**
- Paper canvas with named buttons: Draw, Edit, Move, New drawing, Duplicate, Onion, Light table, Mirror, turn the canvas, Field chart.
- Timeline with drawing thumbnails, holds and frame-in-all-layers buttons.
- The full Pegbar sidebar stays open as a guide. "Show 3D" brings regular Blender back any time.

**Timing like on paper**
- New drawing / duplicate / cut / copy / paste, hold ±1, set length, split, stretch and squeeze, 1s–4s, copy timing between layers, X-sheet.
- Key, extreme, breakdown labels; pose test; loop, ping-pong or once playback.
- Onion skin, light table with a pinned drawing, flipping, Shift and Trace.
- Timing charts with easing and auto inbetweens as a rough to redraw.
- Cycles in order, ping-pong or random.

**Animator comforts**
- Canvas rotation (Ctrl+Alt+drag), canvas flip that never reaches the render, live mirrored drawing, drawing pivot.
- 12F field chart, safe areas, format presets (YouTube, Reels, Square, Feed, Cinema), layer templates.
- Palettes from Photoshop, Procreate, Krita, GIMP and Toon Boom Harmony with global line and paint colors; stabilizer and pen-pressure presets; .abr / Procreate brush import.
- Audio waveform, drawing library and lip-sync from audio or Rhubarb / Papagayo.
- Export to MP4, PNG, GIF; bridge to Photoshop (layered PSD), Krita and Clip Studio, and bring finished art back.
- Team settings: share palettes, templates, brushes, shortcuts and options as one zip.
- Toon Boom Harmony and TVPaint shortcut presets. Interface in English, Portuguese and Spanish.

Manual: https://coffeecat.com.br/pegbar-blender/manual-en.html

## Outros campos
- **Support / issues:** https://github.com/danilars-maker/pegbar-blender/issues
- **Source:** https://github.com/danilars-maker/pegbar-blender
- **Release notes da 0.15.1:** use o bloco "Highlights" do arquivo `RELEASE-0.15.1.md`.

## Imagens
- **Ícone:** quadrado, 256×256 PNG (pode ser o gatinho Coffee Cat com um lápis).
- **Imagem destacada (featured):** 1920×1080, PNG ou JPG. Sugestão: `docs/img/pegbar-blender-interface.jpg` (1920×1009 — recorte/complete para 1920×1080).
- **Previews (até 6):** `pegbar-blender-interface.jpg`, `pegbar-blender-barra.jpg` e, se der, prints novos de: casca de cebola ligada, timing chart na tela, folha de exposição, painel Cores com paleta, lip-sync com a onda na timeline. Um GIF curto de "Novo desenho + Segurar + play" ajuda muito.

## Checklist antes de enviar
- [ ] Conta criada em extensions.blender.org (login com a Blender ID).
- [ ] Zip testado num Blender 5.x limpo (instalar, Criar cena 2D, desenhar, exportar MP4).
- [ ] Versão no manifesto igual à do zip (`0.15.1`).
- [ ] O add-on não baixa nada da internet sozinho (a Pegbar não baixa — ok). Se um dia baixar, o manifesto precisa declarar `[permissions]`.
- [x] Permissão de arquivos declarada no manifesto (desde a 0.14.1) e zip validado com a ferramenta oficial do Blender.
- [ ] Texto, ícone e imagens prontos.
- [ ] A revisão da Blender leva de alguns dias a algumas semanas; responda às observações pelo próprio site.
