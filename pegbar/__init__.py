# SPDX-License-Identifier: GPL-3.0-or-later
# Pegbar by Coffee Cat — 2D frame-by-frame tools for Grease Pencil (Blender 5.x)
# https://coffeecat.com.br  ·  https://buymeacoffee.com/studiocoffeecat

import math
import os
import bpy
import bpy.utils.previews
from bpy.props import EnumProperty, IntProperty, BoolProperty

# ---------------------------------------------------------------------------
# Translations (PT / EN / ES)
# ---------------------------------------------------------------------------

TXT = {
    "setup":      ("Criar cena 2D", "Create 2D scene", "Crear escena 2D"),
    "no_gp":      ("Selecione um objeto Grease Pencil", "Select a Grease Pencil object", "Selecciona un objeto Grease Pencil"),
    "no_layer":   ("Crie ou selecione uma camada", "Create or select a layer", "Crea o selecciona una capa"),
    "timeline":   ("Timeline", "Timeline", "Línea de tiempo"),
    "layer":      ("Camada", "Layer", "Capa"),
    "drawing":    ("Desenho", "Drawing", "Dibujo"),
    "new":        ("Novo", "New", "Nuevo"),
    "duplicate":  ("Duplicar", "Duplicate", "Duplicar"),
    "cut":        ("Recortar", "Cut", "Cortar"),
    "copy":       ("Copiar", "Copy", "Copiar"),
    "paste":      ("Colar", "Paste", "Pegar"),
    "delete":     ("Apagar", "Delete", "Borrar"),
    "labels":     ("Etiquetas", "Labels", "Etiquetas"),
    "KEYFRAME":   ("Chave", "Key", "Clave"),
    "EXTREME":    ("Extremo", "Extreme", "Extremo"),
    "BREAKDOWN":  ("Intervalo", "Breakdown", "Intermedio"),
    "MOVING_HOLD": ("Hold", "Hold", "Hold"),
    "JITTER":     ("Tremido", "Jitter", "Temblor"),
    "exposure":   ("Exposição", "Exposure", "Exposición"),
    "from_here":  ("A partir daqui", "From here", "Desde aquí"),
    "hold_more":  ("Segurar +1", "Hold +1", "Mantener +1"),
    "hold_less":  ("Segurar −1", "Hold −1", "Mantener −1"),
    "onion":      ("Casca de cebola", "Onion skin", "Papel cebolla"),
    "off":        ("Desligada", "Off", "Apagado"),
    "keys_only":  ("Só chaves", "Keys only", "Solo claves"),
    "mirror":     ("Espelhar", "Mirror", "Espejo"),
    "flip_draw":  ("Desenho", "Drawing", "Dibujo"),
    "flip_view":  ("Tela", "Canvas", "Lienzo"),
    "flipped":    ("TELA ESPELHADA (o render sai normal)", "CANVAS FLIPPED (renders come out normal)", "LIENZO VOLTEADO (el render sale normal)"),
    "coffee":     ("Pague um café", "Buy us a coffee", "Invítanos un café"),
    "support":    ("Apoie a Pegbar", "Support Pegbar", "Apoya Pegbar"),
    "support_msg":("A Pegbar é grátis e feita por uma animadora independente. Se ela ajudou no seu trabalho, um café paga as próximas ferramentas.", "Pegbar is free and made by an independent animator. If it helped your work, a coffee pays for the next tools.", "Pegbar es gratis y la hace una animadora independiente. Si te ayudó en tu trabajo, un café paga las próximas herramientas."),
    "support_btn":("☕ Pague um café", "☕ Buy us a coffee", "☕ Invítanos un café"),
    "empty_clip": ("Nada copiado ainda", "Nothing copied yet", "Nada copiado todavía"),
    "no_draw":    ("Não há desenho neste quadro", "No drawing on this frame", "No hay dibujo en este cuadro"),
    "flipping":   ("Flipping", "Flipping", "Flipping"),
    "flip_around": ("Folhear em volta", "Flip around", "Hojear alrededor"),
    "flip_keys":  ("Folhear chaves", "Flip keys", "Hojear claves"),
    "drawings":   ("Desenhos", "Drawings", "Dibujos"),
    "speed":      ("Velocidade (fps)", "Speed (fps)", "Velocidad (fps)"),
    "flip_hint":  ("Esc ou clique para parar", "Esc or click to stop", "Esc o clic para parar"),
    "shift":      ("Shift and Trace", "Shift and Trace", "Shift and Trace"),
    "shift_prev": ("Mover anterior", "Shift previous", "Mover anterior"),
    "shift_next": ("Mover próximo", "Shift next", "Mover siguiente"),
    "shift_reset": ("Voltar ao lugar", "Reset shifts", "Volver al lugar"),
    "shift_on":   ("Há desenhos deslocados (volte antes de renderizar)", "Some drawings are shifted (reset before rendering)", "Hay dibujos desplazados (restablece antes de renderizar)"),
    "shift_hint": ("Arraste o mouse · clique confirma · Esc cancela", "Move the mouse · click confirms · Esc cancels", "Mueve el ratón · clic confirma · Esc cancela"),
    "no_target":  ("Não há desenho antes/depois deste", "No drawing before/after this one", "No hay dibujo antes/después de este"),
    "pegbar":     ("Pegbar da camada", "Layer pegbar", "Pegbar de la capa"),
    "key":        ("Chave", "Key", "Clave"),
    "cycle":      ("Ciclo", "Cycle", "Ciclo"),
    "cycle_start": ("Início do ciclo", "Cycle start", "Inicio del ciclo"),
    "cycle_mark": ("Marcar início aqui", "Mark start here", "Marcar inicio aquí"),
    "cycle_make": ("Repetir ciclo", "Repeat cycle", "Repetir ciclo"),
    "repeats":    ("Vezes", "Times", "Veces"),
    "linked":     ("Ligado (editar um muda todos)", "Linked (edit one, all change)", "Vinculado (editar uno cambia todos)"),
    "thumbs":     ("Miniaturas", "Thumbnails", "Miniaturas"),
    "size":       ("Tamanho", "Size", "Tamaño"),
    "dope_thumbs": ("Miniaturas na dope sheet", "Thumbnails in dope sheet", "Miniaturas en dope sheet"),
    "brushes":    ("Pincéis", "Brushes", "Pinceles"),
    "import_brushes": ("Importar pincéis (.abr, Procreate)", "Import brushes (.abr, Procreate)", "Importar pinceles (.abr, Procreate)"),
    "brushes_made": ("pincéis importados", "brushes imported", "pinceles importados"),
    "xsheet":     ("Folha de exposição", "X-sheet", "Hoja de exposición"),
    "ins_frame":  ("Inserir quadro (todas)", "Insert frame (all)", "Insertar cuadro (todas)"),
    "del_frame":  ("Remover quadro (todas)", "Remove frame (all)", "Quitar cuadro (todas)"),
    "move_draw":  ("Mover desenho", "Move drawing", "Mover dibujo"),
    "frame":      ("Quadro", "Frame", "Cuadro"),
    "keymap":     ("Atalhos", "Shortcuts", "Atajos"),
    "workspace":  ("Abrir área Pegbar 2D", "Open Pegbar 2D workspace", "Abrir área Pegbar 2D"),
    "clean_view": ("Tela limpa (sem 3D)", "Clean canvas (no 3D)", "Lienzo limpio (sin 3D)"),
    "export":     ("Exportar", "Export", "Exportar"),
    "exp_go":     ("Exportar agora", "Export now", "Exportar ahora"),
    "exp_folder": ("Pasta", "Folder", "Carpeta"),
    "exp_transp": ("Fundo transparente", "Transparent background", "Fondo transparente"),
    "exp_fast":   ("Rápido (como na tela)", "Fast (as on screen)", "Rápido (como en pantalla)"),
    "exp_last":   ("Parar no último desenho", "Stop at the last drawing", "Parar en el último dibujo"),
    "exp_done":   ("Exportado em", "Exported to", "Exportado en"),
    "gif_width":  ("Largura do GIF", "GIF width", "Ancho del GIF"),
    "light":      ("Mesa de luz", "Light table", "Mesa de luz"),
    "light_on":   ("Esmaecer o resto", "Fade the rest", "Atenuar el resto"),
    "light_pin":  ("Fixar este desenho", "Pin this drawing", "Fijar este dibujo"),
    "light_clear": ("Tirar da mesa", "Clear table", "Quitar de la mesa"),
    "no_brushes": ("Nenhum pincel importado ainda", "No brushes imported yet", "Aún no hay pinceles importados"),
    "brush_fail": ("Não consegui ler este arquivo", "Could not read this file", "No pude leer este archivo"),
    "columns":    ("Colunas", "Columns", "Columnas"),
    "cycle_bad":  ("O início do ciclo precisa vir antes do desenho atual", "Cycle start must be before the current drawing", "El inicio del ciclo debe estar antes del dibujo actual"),
    "colors":     ("Cores", "Colors", "Colores"),
    "pal_import": ("Importar paleta", "Import palette", "Importar paleta"),
    "pal_color":  ("Cor", "Color", "Color"),
    "pal_none":   ("Importe uma paleta ou crie uma cor (+)", "Import a palette or add a color (+)", "Importa una paleta o crea un color (+)"),
    "pal_made":   ("cores importadas", "colors imported", "colores importados"),
    "pal_lib":    ("Minhas paletas", "My palettes", "Mis paletas"),
    "pal_line":   ("Linha", "Line", "Línea"),
    "pal_fill":   ("Tinta", "Paint", "Pintura"),
    "pal_hint":   ("mudar a cor muda todos os desenhos", "changing it changes every drawing", "cambiarlo cambia todos los dibujos"),
    "pal_assign": ("Pintar seleção com esta cor", "Give selection this color", "Pintar selección con este color"),
    "pal_textured": ("Pincel com textura: a cor foi aplicada ao pincel", "Textured brush: the color was given to the brush", "Pincel con textura: el color se aplicó al pincel"),
    "stroke":     ("Traço", "Stroke feel", "Trazo"),
    "stab":       ("Estabilizador", "Stabilizer", "Estabilizador"),
    "stab_radius": ("Distância", "Distance", "Distancia"),
    "press":      ("Pressão da caneta", "Pen pressure", "Presión del lápiz"),
    "press_size": ("Espessura", "Size", "Grosor"),
    "press_strength": ("Opacidade", "Opacity", "Opacidad"),
    "stroke_all": ("Aplicar a todos os pincéis", "Apply to all brushes", "Aplicar a todos los pinceles"),
    "stroke_auto": ("Usar sempre ao abrir arquivos", "Always use when opening files", "Usar siempre al abrir archivos"),
    "OFF":        ("Sem", "Off", "No"),
    "LIGHT":      ("Leve", "Light", "Suave"),
    "MEDIUM":     ("Médio", "Medium", "Medio"),
    "STRONG":     ("Forte", "Strong", "Fuerte"),
    "P_LIGHT":    ("Mão leve", "Light hand", "Mano ligera"),
    "P_LINEAR":   ("Normal", "Normal", "Normal"),
    "P_HEAVY":    ("Mão pesada", "Heavy hand", "Mano pesada"),
    "audio":      ("Áudio", "Audio", "Audio"),
    "audio_import": ("Importar áudio (fala, música)", "Import audio (dialogue, music)", "Importar audio (diálogo, música)"),
    "audio_scrub": ("Ouvir ao arrastar", "Hear while scrubbing", "Oír al arrastrar"),
    "audio_wave": ("Onda na dope sheet", "Waveform in dope sheet", "Onda en dope sheet"),
    "lib":        ("Biblioteca de desenhos", "Drawing library", "Biblioteca de dibujos"),
    "lib_store":  ("Guardar desenho atual", "Save current drawing", "Guardar dibujo actual"),
    "lib_name":   ("Nome", "Name", "Nombre"),
    "lib_hint":   ("Guarde mãos, olhos, bocas… e troque com um clique. Editar uma cópia muda todas", "Save hands, eyes, mouths… and swap with one click. Editing a copy changes all", "Guarda manos, ojos, bocas… y cambia con un clic. Editar una copia cambia todas"),
    "lib_nothing": ("Não há desenho neste frame", "No drawing on this frame", "No hay dibujo en este frame"),
    "lip":        ("Lip-sync (bocas)", "Lip-sync (mouths)", "Lip-sync (bocas)"),
    "lip_layer":  ("Camada da boca", "Mouth layer", "Capa de la boca"),
    "lip_step":   ("De quantos em quantos", "Every n frames", "Cada n frames"),
    "lip_sens":   ("Sensibilidade", "Sensitivity", "Sensibilidad"),
    "lip_volume": ("Gerar pela voz do áudio", "Generate from the audio", "Generar desde el audio"),
    "lip_file":   ("Importar Rhubarb / Papagayo", "Import Rhubarb / Papagayo", "Importar Rhubarb / Papagayo"),
    "lip_tip":    ("Desenhe cada boca e clique na letra (+) para guardar", "Draw each mouth and click its letter (+) to save it", "Dibuja cada boca y haz clic en su letra (+) para guardarla"),
    "lip_need":   ("Guarde as bocas primeiro (letras A a X)", "Save the mouths first (letters A to X)", "Guarda las bocas primero (letras A a X)"),
    "lip_noaudio": ("Importe um áudio primeiro", "Import an audio file first", "Importa un audio primero"),
    "lip_keys":   ("bocas colocadas", "mouths placed", "bocas colocadas"),
    "lip_missing": ("faltam", "missing", "faltan"),
    "ph_A":       ("M B P", "M B P", "M B P"),
    "ph_B":       ("K S T", "K S T", "K S T"),
    "ph_C":       ("E", "EH", "E"),
    "ph_D":       ("A aberto", "AA open", "A abierta"),
    "ph_E":       ("O", "O", "O"),
    "ph_F":       ("U W", "OO W", "U W"),
    "ph_G":       ("F V", "F V", "F V"),
    "ph_H":       ("L", "L", "L"),
    "ph_X":       ("Repouso", "Rest", "Reposo"),
    "canvas":     ("Tela e camadas", "Canvas and layers", "Lienzo y capas"),
    "canvas_turn": ("Mesa girada", "Table turned", "Mesa girada"),
    "canvas_reset": ("Endireitar", "Straighten", "Enderezar"),
    "canvas_hint": ("Ctrl+Alt+arrastar gira · Ctrl+Alt+0 endireita", "Ctrl+Alt+drag turns · Ctrl+Alt+0 straightens", "Ctrl+Alt+arrastrar gira · Ctrl+Alt+0 endereza"),
    "field":      ("Grade de campo 12F", "12F field chart", "Guía de campo 12F"),
    "lt":         ("Modelos de camadas", "Layer templates", "Plantillas de capas"),
    "lt_save":    ("Salvar camadas como modelo", "Save layers as template", "Guardar capas como plantilla"),
    "lt_made":    ("camadas criadas", "layers added", "capas creadas"),
    "lt_classic": ("Animação clássica", "Classic animation", "Animación clásica"),
    "lt_character": ("Personagem + cenário", "Character + background", "Personaje + fondo"),
    "lt_board":   ("Storyboard", "Storyboard", "Storyboard"),
    "lt_color":   ("Cor", "Color", "Color"),
    "lt_line":    ("Linha", "Line", "Línea"),
    "lt_rough":   ("Rough", "Rough", "Boceto"),
    "lt_bg":      ("Cenário", "Background", "Fondo"),
    "lt_shadow":  ("Sombra", "Shadow", "Sombra"),
    "lt_fx":      ("Efeitos", "Effects", "Efectos"),
    "lt_chars":   ("Personagens", "Characters", "Personajes"),
    "lt_notes":   ("Setas e notas", "Arrows and notes", "Flechas y notas"),
    "settings":   ("Ajustes", "Settings", "Ajustes"),
    "auto_ws":    ("Abrir arquivos 2D na área Pegbar", "Open 2D files in the Pegbar workspace", "Abrir archivos 2D en el área Pegbar"),
    "startup_save": ("Usar este arquivo como inicial", "Use this file as my startup", "Usar este archivo como inicial"),
    "startup_restore": ("Voltar ao inicial de antes", "Restore previous startup", "Volver al inicial anterior"),
    "startup_hint": ("Arquivo > Novo abre igual a este (seu inicial antigo fica guardado)", "File > New opens like this one (your old startup is kept)", "Archivo > Nuevo abre igual a este (tu inicial anterior se guarda)"),
    "startup_confirm": ("Blender vai abrir sempre igual a este arquivo, com o que estiver nele. Continuar?", "Blender will always open like this file, with everything in it. Continue?", "Blender abrirá siempre igual a este archivo, con todo lo que tenga. ¿Continuar?"),
    "startup_done": ("Pronto: o Blender vai abrir assim", "Done: Blender will open like this", "Listo: Blender abrirá así"),
    "startup_restored": ("Arquivo inicial anterior restaurado", "Previous startup file restored", "Archivo inicial anterior restaurado"),
    "m_draw":     ("Desenhar", "Draw", "Dibujar"),
    "h_new":      ("Novo desenho", "New drawing", "Nuevo dibujo"),
    "h_dup":      ("Duplicar", "Duplicate", "Duplicar"),
    "h_onion":    ("Cebola", "Onion", "Cebolla"),
    "on_before":  ("Antes", "Before", "Antes"),
    "on_after":   ("Depois", "After", "Después"),
    "on_colors":  ("Cores antes / depois", "Before / after colors", "Colores antes / después"),
    "on_strength":("Força", "Strength", "Intensidad"),
    "on_fade":    ("Mais longe, mais fraco", "Fade with distance", "Más lejos, más suave"),
    "on_default": ("Usar estas cores sempre", "Always use these colors", "Usar siempre estos colores"),
    "on_saved":   ("Cores da cebola salvas como padrão", "Onion colors saved as default", "Colores de cebolla guardados"),
    "h_light":    ("Mesa de luz", "Light table", "Mesa de luz"),
    "h_mirror":   ("Espelhar", "Mirror", "Espejar"),
    "h_grid":     ("Grade", "Field", "Guía"),
    "dock_opt":   ("Pegbar também na coluna da direita", "Pegbar in the right column too", "Pegbar también en la columna derecha"),
    "m_edit":     ("Editar", "Edit", "Editar"),
    "m_move":     ("Mover", "Move", "Mover"),
    "show_3d":    ("Ver 3D", "Show 3D", "Ver 3D"),
    "t_start":    ("Início", "Start", "Inicio"),
    "t_end":      ("Fim", "End", "Fin"),
    "t_hold":     ("Segurar", "Hold", "Mantener"),
    "t_insert":   ("Frame em todas", "Frame in all", "Frame en todas"),
    "hold_len":   ("Duração", "Length", "Duración"),
    "hold_frames": ("Frames deste desenho", "Frames for this drawing", "Frames de este dibujo"),
    "new_hold":   ("Novos em", "New on", "Nuevos en"),
    "split":      ("Dividir", "Split", "Dividir"),
    "split_short": ("Este desenho tem só 1 frame", "This drawing lasts only 1 frame", "Este dibujo dura solo 1 frame"),
    "retime":     ("Esticar / encurtar", "Stretch / squeeze", "Estirar / acortar"),
    "retime_pct": ("Duração nova (%)", "New length (%)", "Duración nueva (%)"),
    "retime_hint": ("Usa os frames selecionados na timeline, ou a camada toda", "Uses the frames selected in the timeline, or the whole layer", "Usa los frames seleccionados, o toda la capa"),
    "all_layers": ("Todas as camadas", "All layers", "Todas las capas"),
    "timing_saved": ("tempos copiados", "timings copied", "tiempos copiados"),
    "play_mode":  ("Play", "Play", "Play"),
    "PM_LOOP":    ("Loop", "Loop", "Bucle"),
    "PM_PINGPONG": ("Vai e volta", "Ping-pong", "Ida y vuelta"),
    "PM_ONCE":    ("Uma vez", "Once", "Una vez"),
    "pose_test":  ("Teste de poses", "Pose test", "Prueba de poses"),
    "pose_need":  ("Marque pelo menos 2 desenhos como Chave ou Extremo", "Mark at least 2 drawings as Key or Extreme", "Marca al menos 2 dibujos como Clave o Extremo"),
    "CM_LOOP":    ("Em ordem", "In order", "En orden"),
    "CM_PINGPONG": ("Vai e volta", "Ping-pong", "Ida y vuelta"),
    "CM_RANDOM":  ("Aleatório", "Random", "Aleatorio"),
    "sym":        ("Desenho espelhado", "Mirrored drawing", "Dibujo espejado"),
    "sym_x":      ("Esq. / dir.", "Left / right", "Izq. / der."),
    "sym_z":      ("Cima / baixo", "Top / bottom", "Arriba / abajo"),
    "sym_apply":  ("Aplicar", "Apply", "Aplicar"),
    "pivot":      ("Pivô do desenho", "Drawing pivot", "Pivote del dibujo"),
    "pivot_center": ("Centro do desenho", "Drawing center", "Centro del dibujo"),
    "format":     ("Formato", "Format", "Formato"),
    "fmt_youtube": ("YouTube 16:9", "YouTube 16:9", "YouTube 16:9"),
    "fmt_reels":  ("Reels 9:16", "Reels 9:16", "Reels 9:16"),
    "fmt_square": ("Quadrado 1:1", "Square 1:1", "Cuadrado 1:1"),
    "fmt_feed":   ("Feed 4:5", "Feed 4:5", "Feed 4:5"),
    "fmt_cinema": ("Cinema 2.39", "Cinema 2.39", "Cine 2.39"),
    "safe":       ("Área segura", "Safe areas", "Área segura"),
    "tc":         ("Intervalos", "Inbetweens", "Intermedios"),
    "tween":      ("Intervalo no frame atual", "Inbetween on this frame", "Intermedio en este frame"),
    "tween_favor": ("Favorecer", "Favor", "Favorecer"),
    "tween_go":   ("Criar", "Create", "Crear"),
    "tween_need": ("Precisa de um desenho antes e outro depois", "Needs a drawing before and one after", "Necesita un dibujo antes y otro después"),
    "tc_chart":   ("Timing chart", "Timing chart", "Timing chart"),
    "tc_show":    ("Ver régua", "Show chart", "Ver regla"),
    "tc_count":   ("Intervalos", "Inbetweens", "Intermedios"),
    "tc_go":      ("Criar intervalos até a próxima chave", "Create inbetweens to the next key", "Crear intermedios hasta la próxima clave"),
    "tc_hint":    ("Os traços são casados em ordem: desenhe as chaves na mesma ordem", "Strokes are matched in order: draw the keys in the same order", "Los trazos se emparejan en orden: dibuja las claves en el mismo orden"),
    "TE_LINEAR":  ("Espaçamento igual", "Even spacing", "Espaciado igual"),
    "TE_SLOW_A":  ("Devagar saindo da 1ª chave", "Slow out of the 1st key", "Lento saliendo de la 1ª clave"),
    "TE_SLOW_B":  ("Devagar chegando na 2ª chave", "Slow into the 2nd key", "Lento llegando a la 2ª clave"),
    "TE_BOTH":    ("Devagar nas duas pontas", "Slow at both ends", "Lento en ambos extremos"),
    "undo":       ("Desfazer", "Undo", "Deshacer"),
    "redo":       ("Refazer", "Redo", "Rehacer"),
    "br":         ("Levar para outro programa", "Send to another program", "Llevar a otro programa"),
    "br_send":    ("Enviar", "Send", "Enviar"),
    "br_open":    ("Abrir no Photoshop ao terminar", "Open in Photoshop when done", "Abrir en Photoshop al terminar"),
    "br_back":    ("Trazer a arte final de volta", "Bring finished art back", "Traer el arte final de vuelta"),
    "br_import":  ("Importar sequência de imagens", "Import image sequence", "Importar secuencia de imágenes"),
    "br_paper":   ("Papel", "Paper", "Papel"),
    "br_sheet_file": ("folha_de_exposicao", "exposure_sheet", "hoja_de_exposicion"),
    "br_frames":  ("frames importados", "frames imported", "frames importados"),
    "br_nocam":   ("Precisa de uma câmera na cena", "The scene needs a camera", "La escena necesita una cámara"),
    "BT_PSD":     ("Photoshop (Pegbar) .psd", "Photoshop (Pegbar) .psd", "Photoshop (Pegbar) .psd"),
    "BT_SEQ_FRAMES": ("Sequência, 1 imagem por frame", "Sequence, 1 image per frame", "Secuencia, 1 imagen por frame"),
    "BT_SEQ_DRAWINGS": ("1 imagem por desenho + folha", "1 image per drawing + sheet", "1 imagen por dibujo + hoja"),
    "BS_VISIBLE": ("Camadas visíveis", "Visible layers", "Capas visibles"),
    "BS_ACTIVE":  ("Só a atual", "Active only", "Solo la actual"),
    "br_hint_PSD": ("Cada camada vira um grupo [ANIM] e cada desenho,|uma camada com a exposição no nome.|Abra com o Pegbar no Photoshop.", "Each layer becomes an [ANIM] group and each|drawing a layer with its exposure in the name.|Open it with Pegbar in Photoshop.", "Cada capa es un grupo [ANIM] y cada dibujo,|una capa con la exposición en el nombre.|Ábrelo con Pegbar en Photoshop."),
    "br_hint_SEQ_FRAMES": ("Uma pasta por camada, uma imagem por frame.|Krita: Arquivo > Importar quadros de animação.|Clip Studio, TVPaint e editores de vídeo também.", "One folder per layer, one image per frame.|Krita: File > Import Animation Frames.|Also Clip Studio, TVPaint and video editors.", "Una carpeta por capa, una imagen por frame.|Krita: Archivo > Importar fotogramas.|También Clip Studio, TVPaint y editores de video."),
    "br_hint_SEQ_DRAWINGS": ("Uma imagem por desenho, com o número do frame|no nome, e a folha de exposição (.csv)|com o timing de todas as camadas.", "One image per drawing, with the frame number|in its name, and the exposure sheet (.csv)|with the timing of every layer.", "Una imagen por dibujo, con el número de frame|en el nombre, y la hoja de exposición (.csv)|con el timing de todas las capas."),
    "reset":      ("Zerar", "Reset", "Restablecer"),
    "cfg":        ("Configurações da equipe", "Team settings", "Configuración del equipo"),
    "cfg_save":   ("Salvar minhas configurações", "Save my settings", "Guardar mi configuración"),
    "cfg_load":   ("Carregar configurações", "Load settings", "Cargar configuración"),
    "cfg_hint":   ("Paletas, modelos, pincéis, atalhos e ajustes num arquivo só. Mande para a equipe ou guarde como backup", "Palettes, templates, brushes, shortcuts and options in one file. Share it with the team or keep it as a backup", "Paletas, plantillas, pinceles, atajos y ajustes en un solo archivo. Compártelo con el equipo o guárdalo como copia"),
    "cfg_startup":("Incluir a interface (arquivo inicial)", "Include the interface (startup file)", "Incluir la interfaz (archivo inicial)"),
    "cfg_saved":  ("Configurações salvas em", "Settings saved to", "Configuración guardada en"),
    "cfg_loaded": ("Configurações carregadas", "Settings loaded", "Configuración cargada"),
    "cfg_bad":    ("Este arquivo não é um pacote de configurações da Pegbar", "This is not a Pegbar settings file", "Este archivo no es un paquete de configuración de Pegbar"),
    "cfg_restart":("Feche e abra o Blender para ver a interface nova", "Restart Blender to see the new interface", "Reinicia Blender para ver la nueva interfaz"),
}
LANG_INDEX = {"PT": 0, "EN": 1, "ES": 2}


def prefs():
    try:
        return bpy.context.preferences.addons[__package__].preferences
    except (KeyError, AttributeError):
        return None


class _Defaults:
    """Used when the add-on is not registered through Preferences (tests)."""
    keymap_style = "PEGBAR"
    xsheet_cols = 5
    light_opacity = 0.25
    export_format = "MP4"
    export_dir = ""
    export_transparent = True
    export_fast = True
    export_until_last = True
    gif_width = 640
    xsheet_rows = 16
    xsheet_offset = 0
    language = "PT"
    thumbs = True
    thumb_scale = 4.0
    thumb_fit = "LAYER"
    columns = 4
    dope_thumbs = True
    dope_height = 48
    flip_around = 2
    flip_fps = 6
    cycle_repeats = 3
    cycle_linked = True
    bridge_target = "PSD"
    bridge_scope = "VISIBLE"
    bridge_open = True
    new_hold = "1"
    play_mode = "LOOP"
    cycle_mode = "LOOP"
    tc_show = False
    tc_count = 3
    tc_ease = "LINEAR"
    tween_factor = 0.5
    field_chart = False
    field_opacity = 0.35
    layer_template = "CLASSIC"
    auto_workspace = True
    dock_panels = False
    audio_wave = True
    wave_height = 36
    lip_step = 2
    lip_sensitivity = 1.0
    swatch_cols = 6
    stab_level = "OFF"
    press_curve = "LINEAR"
    stroke_auto = False


def P():
    return prefs() or _Defaults


def T(key):
    p = prefs()
    lang = p.language if p else "PT"
    return TXT.get(key, (key, key, key))[LANG_INDEX[lang]]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

KEY_ICONS = {
    "KEYFRAME": "KEYTYPE_KEYFRAME_VEC",
    "BREAKDOWN": "KEYTYPE_BREAKDOWN_VEC",
    "MOVING_HOLD": "KEYTYPE_MOVING_HOLD_VEC",
    "EXTREME": "KEYTYPE_EXTREME_VEC",
    "JITTER": "KEYTYPE_JITTER_VEC",
    "GENERATED": "KEYTYPE_GENERATED_VEC",
}

CLIPBOARD_NAME = ".Pegbar Clipboard"


def active_gp(context):
    ob = context.active_object
    if ob and ob.type == "GREASEPENCIL":
        return ob
    return None


def active_layer(context):
    ob = active_gp(context)
    if ob is None:
        return None
    return ob.data.layers.active


LIB_LIMIT = -40000      # frames below this hold library drawings, not animation


def frame_numbers(layer):
    return sorted(f.frame_number for f in layer.frames if f.frame_number > LIB_LIMIT)


def drawing_frame_at(layer, frame):
    """Frame number of the drawing visible at `frame` (or None)."""
    fr = layer.get_frame_at(frame)
    return fr.frame_number if fr else None


def shift_after(layer, after, delta):
    """Move every keyframe > `after` by `delta` frames (ripple)."""
    nums = [n for n in frame_numbers(layer) if n > after]
    for n in (reversed(nums) if delta > 0 else nums):
        layer.frames.move(n, n + delta)


def remap_frames(layer, mapping):
    """Move frames using {old: new}; safe against collisions."""
    temp = 1_000_000
    staged = {}
    for i, (old, new) in enumerate(mapping.items()):
        if old == new:
            continue
        layer.frames.move(old, temp + i)
        staged[temp + i] = new
    for t, new in staged.items():
        layer.frames.move(t, new)


def tag_redraw(context):
    for area in context.screen.areas if context.screen else []:
        area.tag_redraw()


VALUE_FIELD = {
    "FLOAT": "value", "INT": "value", "BOOLEAN": "value", "INT8": "value",
    "FLOAT_VECTOR": "vector", "FLOAT2": "vector", "FLOAT_COLOR": "color",
    "BYTE_COLOR": "color", "QUATERNION": "value", "INT32_2D": "value",
    "INT16_2D": "value", "FLOAT4": "value",
}


def copy_drawing(src, dst):
    """Copy all strokes and attributes from one drawing into another."""
    if len(dst.strokes):
        dst.remove_strokes()
    sizes = [len(s.points) for s in src.strokes]
    if not sizes:
        return
    dst.add_strokes(sizes)
    for attr in src.attributes:
        if attr.domain not in {"POINT", "CURVE"} or attr.name.startswith("."):
            continue
        field = VALUE_FIELD.get(attr.data_type)
        if field is None:
            continue
        tgt = dst.attributes.get(attr.name)
        if tgt is None:
            try:
                tgt = dst.attributes.new(attr.name, attr.data_type, attr.domain)
            except (RuntimeError, TypeError):
                continue
        n = len(attr.data)
        if n == 0 or len(tgt.data) != n:
            continue
        width = len(getattr(attr.data[0], field)) if hasattr(getattr(attr.data[0], field), "__len__") else 1
        buf = [0] * (n * width)
        if attr.data_type in {"FLOAT", "FLOAT_VECTOR", "FLOAT2", "FLOAT_COLOR", "BYTE_COLOR", "QUATERNION", "FLOAT4"}:
            buf = [0.0] * (n * width)
        elif attr.data_type == "BOOLEAN":
            buf = [False] * (n * width)
        attr.data.foreach_get(field, buf)
        tgt.data.foreach_set(field, buf)
    dst.tag_positions_changed()


def clipboard_drawing(create=False):
    gp = bpy.data.grease_pencils.get(CLIPBOARD_NAME)
    if gp is None:
        if not create:
            return None
        gp = bpy.data.grease_pencils.new(CLIPBOARD_NAME)
    layer = gp.layers.get("clip") if hasattr(gp.layers, "get") else None
    if layer is None:
        layer = gp.layers[0] if len(gp.layers) else None
    if layer is None:
        if not create:
            return None
        layer = gp.layers.new("clip")
    fr = layer.get_frame_at(1)
    if fr is None:
        if not create:
            return None
        fr = layer.frames.new(1)
    return fr


# ---------------------------------------------------------------------------
# Drawn thumbnails
# ---------------------------------------------------------------------------

THUMB_W, THUMB_H = 128, 72
_previews = None
_thumb_sig = {}


def _camera_frame(context, ob):
    """World-space window (x0, x1, z0, z1) seen by the camera, or None."""
    cam = context.scene.camera
    if cam is None or cam.data.type != "ORTHO":
        return None
    r = context.scene.render
    w, h = r.resolution_x, r.resolution_y
    s = cam.data.ortho_scale
    sx, sz = (s, s * h / w) if w >= h else (s * w / h, s)
    cx, cz = cam.location.x, cam.location.z
    return cx - sx / 2, cx + sx / 2, cz - sz / 2, cz + sz / 2


def _fit_aspect(window, out_w, out_h, pad=0.08):
    x0, x1, z0, z1 = window
    w, h = max(x1 - x0, 1e-6), max(z1 - z0, 1e-6)
    w, h = w * (1 + 2 * pad), h * (1 + 2 * pad)
    target = out_w / out_h
    if w / h < target:
        w = h * target
    else:
        h = w / target
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    return cx - w / 2, cx + w / 2, cz - h / 2, cz + h / 2


def layer_window(ob, layer):
    """World window that fits every drawing of the layer (same zoom for all thumbnails)."""
    from mathutils import Vector
    mw = ob.matrix_world
    xs, zs = [], []
    for fr in layer.frames:
        d = fr.drawing
        pos = d.attributes.get("position") if d else None
        if pos is None or len(pos.data) == 0:
            continue
        n = len(pos.data)
        buf = [0.0] * (n * 3)
        pos.data.foreach_get("vector", buf)
        for i in range(0, len(buf), 3):
            v = mw @ Vector((buf[i], buf[i + 1], buf[i + 2]))
            xs.append(v.x); zs.append(v.z)
    if not xs:
        return None
    return _fit_aspect((min(xs), max(xs), min(zs), max(zs)), THUMB_W, THUMB_H)


def _rasterize(drawing, mw, window, out_w, out_h):
    """Very small line rasterizer: dark strokes on white, as a flat RGBA list."""
    px = [1.0] * (out_w * out_h * 4)
    pos = drawing.attributes.get("position")
    if pos is None or len(pos.data) == 0:
        return px
    n = len(pos.data)
    buf = [0.0] * (n * 3)
    pos.data.foreach_get("vector", buf)
    pts = []
    for i in range(0, len(buf), 3):
        v = mw @ __import__("mathutils").Vector((buf[i], buf[i + 1], buf[i + 2]))
        pts.append((v.x, v.z))
    if window is None:
        xs = [p[0] for p in pts]; zs = [p[1] for p in pts]
        pad = 0.05 * max(max(xs) - min(xs), max(zs) - min(zs), 1e-6)
        window = (min(xs) - pad, max(xs) + pad, min(zs) - pad, max(zs) + pad)
    x0, x1, z0, z1 = window
    fx = (out_w - 1) / max(x1 - x0, 1e-9)
    fz = (out_h - 1) / max(z1 - z0, 1e-9)

    def put(x, y):
        for xx, yy in ((x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)):
            if 0 <= xx < out_w and 0 <= yy < out_h:
                k = (yy * out_w + xx) * 4
                px[k] = px[k + 1] = px[k + 2] = 0.08

    offs = drawing.curve_offsets
    starts = [offs[i].value for i in range(len(offs))] if len(offs) else [0, n]
    for c in range(len(starts) - 1):
        a, b = starts[c], starts[c + 1]
        prev = None
        for i in range(a, b):
            x = int(round((pts[i][0] - x0) * fx))
            y = int(round((pts[i][1] - z0) * fz))
            if prev is None:
                put(x, y)
            else:
                px0, py0 = prev
                steps = max(abs(x - px0), abs(y - py0), 1)
                for t in range(steps + 1):
                    put(px0 + (x - px0) * t // steps, py0 + (y - py0) * t // steps)
            prev = (x, y)
    return px


def _signature(drawing):
    pos = drawing.attributes.get("position")
    if pos is None:
        return (0,)
    n = len(pos.data)
    if n == 0:
        return (0,)
    buf = [0.0] * (n * 3)
    pos.data.foreach_get("vector", buf)
    return (n, round(sum(buf), 4), round(sum(buf[::7]), 4))


_thumb_cache = {}   # key -> (sig, pixels)
_gpu_tex = {}       # key -> (sig, GPUTexture)


def thumb_pixels(context, ob, layer, frame_number, window=None):
    """(key, sig, pixels) for a drawn thumbnail; pixels are recomputed only when the drawing changes."""
    fr = layer.get_frame_at(frame_number)
    if fr is None or fr.drawing is None:
        return None
    key = f"{ob.name}|{layer.name}|{frame_number}"
    if window is None:
        window = _camera_frame(context, ob)
    sig = (_signature(fr.drawing), window, tuple(round(v, 4) for row in ob.matrix_world for v in row))
    cached = _thumb_cache.get(key)
    if cached is None or cached[0] != sig:
        cached = (sig, _rasterize(fr.drawing, ob.matrix_world, window, THUMB_W, THUMB_H))
        _thumb_cache[key] = cached
    return key, cached[0], cached[1]


def thumbnail_icon(context, ob, layer, frame_number, window=None):
    """Icon id of a drawn thumbnail for this drawing (cached; redrawn when it changes)."""
    if _previews is None:
        return 0
    data = thumb_pixels(context, ob, layer, frame_number, window)
    if data is None:
        return 0
    key, sig, px = data
    prev = _previews.get(key) or _previews.new(key)
    if _thumb_sig.get(key) != sig:
        prev.image_size = (THUMB_W, THUMB_H)
        prev.image_pixels_float.foreach_set(px)
        _thumb_sig[key] = sig
    return prev.icon_id


# --- Dope sheet / timeline overlay -------------------------------------------

_dope_handle = None


def _gpu_texture(key, sig, px):
    import gpu
    item = _gpu_tex.get(key)
    if item is None or item[0] != sig:
        buf = gpu.types.Buffer("FLOAT", len(px), px)
        item = (sig, gpu.types.GPUTexture((THUMB_W, THUMB_H), format="RGBA16F", data=buf))
        _gpu_tex[key] = item
    return item[1]


def _draw_dope_thumbs():
    import gpu
    from gpu_extras.presets import draw_texture_2d
    from gpu_extras.batch import batch_for_shader
    context = bpy.context
    wm = context.window_manager
    if not P().dope_thumbs:
        return
    ob = active_gp(context)
    if ob is None or ob.data.layers.active is None:
        return
    layer = ob.data.layers.active
    region = context.region
    v2d = region.view2d
    nums = frame_numbers(layer)
    if not nums:
        return
    scale = context.preferences.system.ui_scale
    h = int(P().dope_height * scale)
    w = int(h * THUMB_W / THUMB_H)
    y = int(24 * scale)  # just above the horizontal scrollbar
    win = layer_window(ob, layer) if P().thumb_fit == "LAYER" else None
    cur = drawing_frame_at(layer, context.scene.frame_current)
    shader = gpu.shader.from_builtin("UNIFORM_COLOR")
    gpu.state.blend_set("ALPHA")
    for i, f in enumerate(nums):
        x0 = v2d.view_to_region(f, 0, clip=False)[0]
        x_next = v2d.view_to_region(nums[i + 1], 0, clip=False)[0] if i + 1 < len(nums) else x0 + w + 4
        if x_next < 0 or x0 > region.width:
            continue
        tw = min(w, int(x_next - x0) - 2)
        if tw < 10:
            continue
        data = thumb_pixels(context, ob, layer, f, win)
        if data is None:
            continue
        tex = _gpu_texture(*data)
        th = int(tw * THUMB_H / THUMB_W)
        draw_texture_2d(tex, (x0 + 1, y), tw, th)
        col = (1.0, 0.55, 0.1, 1.0) if f == cur else (0.0, 0.0, 0.0, 0.6)
        pts = [(x0 + 1, y), (x0 + 1 + tw, y), (x0 + 1 + tw, y + th), (x0 + 1, y + th), (x0 + 1, y)]
        batch = batch_for_shader(shader, "LINE_STRIP", {"pos": pts})
        shader.bind()
        shader.uniform_float("color", col)
        batch.draw(shader)
    gpu.state.blend_set("NONE")


@bpy.app.handlers.persistent
def _redraw_timelines(scene, depsgraph=None):
    wm = bpy.context.window_manager
    if not P().dope_thumbs:
        return
    for win in wm.windows:
        for area in win.screen.areas:
            if area.type == "DOPESHEET_EDITOR":
                area.tag_redraw()


class LayerOperator:
    """Mixin: operators that need an active GP layer."""
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        return active_layer(context) is not None


# ---------------------------------------------------------------------------
# Scene setup
# ---------------------------------------------------------------------------

class PEGBAR_OT_setup_scene(bpy.types.Operator):
    """Create a ready-to-draw 2D scene: front camera, resolution, fps, title safe and a Grease Pencil object"""
    bl_idname = "pegbar.setup_scene"
    bl_label = "Create 2D scene"
    bl_options = {"REGISTER", "UNDO"}

    resolution: EnumProperty(
        name="Resolution",
        items=[("1920x1080", "1920 × 1080 (HD)", ""),
               ("3840x2160", "3840 × 2160 (4K)", ""),
               ("1080x1920", "1080 × 1920 (Reels/Shorts)", ""),
               ("1080x1080", "1080 × 1080", "")],
        default="1920x1080")
    fps: EnumProperty(
        name="FPS",
        items=[("24", "24", ""), ("25", "25", ""), ("30", "30", ""), ("12", "12", "")],
        default="24")

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self)

    def execute(self, context):
        scene = context.scene
        w, h = (int(v) for v in self.resolution.split("x"))
        scene.render.resolution_x, scene.render.resolution_y = w, h
        scene.render.resolution_percentage = 100
        scene.render.fps, scene.render.fps_base = int(self.fps), 1.0
        scene.frame_start = 1
        coll = scene.collection

        # Camera looking at the XZ plane (Grease Pencil front view)
        cam_data = bpy.data.cameras.new("Pegbar Camera")
        cam_data.type = "ORTHO"
        cam_data.ortho_scale = 10.0  # 10 units across the longest side
        cam_data.show_safe_areas = True
        cam_data.passepartout_alpha = 0.85
        cam = bpy.data.objects.new("Pegbar Camera", cam_data)
        cam.location = (0.0, -20.0, 0.0)
        cam.rotation_euler = (math.radians(90), 0.0, 0.0)
        cam.lock_rotation = (True, True, True)
        coll.objects.link(cam)
        scene.camera = cam

        # Grease Pencil object with one layer and a black line material
        gp = bpy.data.grease_pencils.new("Animation")
        layer = gp.layers.new("Line")
        layer.frames.new(scene.frame_start)
        gp.layers.active = layer
        mat = bpy.data.materials.get("Pegbar Line")
        if mat is None:
            mat = bpy.data.materials.new("Pegbar Line")
            bpy.data.materials.create_gpencil_data(mat)
            mat.grease_pencil.color = (0.02, 0.02, 0.02, 1.0)
        gp.materials.append(mat)
        ob = bpy.data.objects.new("Animation", gp)
        coll.objects.link(ob)
        for o in context.view_layer.objects:
            o.select_set(False)
        ob.select_set(True)
        context.view_layer.objects.active = ob

        # Look through the camera in every 3D view
        for area in context.screen.areas if context.screen else []:
            if area.type == "VIEW_3D":
                rv3d = area.spaces.active.region_3d
                rv3d.view_perspective = "CAMERA"
        try:
            bpy.ops.object.mode_set(mode="PAINT_GREASE_PENCIL")
        except RuntimeError:
            pass
        return {"FINISHED"}


# ---------------------------------------------------------------------------
# Navigation
# ---------------------------------------------------------------------------

class PEGBAR_OT_goto(bpy.types.Operator):
    """Go to this frame"""
    bl_idname = "pegbar.goto"
    bl_label = "Go to frame"
    frame: IntProperty()

    def execute(self, context):
        context.scene.frame_set(self.frame)
        return {"FINISHED"}


class PEGBAR_OT_jump(LayerOperator, bpy.types.Operator):
    """Previous / next drawing on the active layer"""
    bl_idname = "pegbar.jump"
    bl_label = "Jump to drawing"
    bl_options = {"REGISTER"}
    direction: EnumProperty(items=[("PREV", "Previous", ""), ("NEXT", "Next", "")])

    def execute(self, context):
        cur = context.scene.frame_current
        nums = frame_numbers(active_layer(context))
        if self.direction == "NEXT":
            cand = [n for n in nums if n > cur]
            target = cand[0] if cand else None
        else:
            cand = [n for n in nums if n < cur]
            target = cand[-1] if cand else None
        if target is not None:
            context.scene.frame_set(target)
        return {"FINISHED"}


# ---------------------------------------------------------------------------
# Drawings: new, duplicate, cut, copy, paste, delete
# ---------------------------------------------------------------------------

def _insert_slot(context, layer):
    """Return a frame where a new drawing can go, rippling later drawings."""
    cur = context.scene.frame_current
    nums = frame_numbers(layer)
    if cur not in nums:
        return cur
    shift_after(layer, cur, 1)
    return cur + 1


class PEGBAR_OT_new_drawing(LayerOperator, bpy.types.Operator):
    """New blank drawing. If there is already a drawing on this frame, the new one goes right after it and the following drawings move forward"""
    bl_idname = "pegbar.new_drawing"
    bl_label = "New drawing"

    def execute(self, context):
        layer = active_layer(context)
        n = max(1, int(P().new_hold))
        cur = context.scene.frame_current
        src = drawing_frame_at(layer, cur)
        if src is None or src <= LIB_LIMIT or cur != src:
            slot = cur              # empty frame, or the middle of an exposure: start here
        else:
            h = hold_of(layer, src)  # on a drawing: the new one goes after its whole exposure
            slot = src + (h if h is not None else n)
            if h is not None:
                shift_after(layer, slot - 1, n)
        layer.frames.new(slot)
        later = [k for k in frame_numbers(layer) if k > slot]
        if later and later[0] - slot < n:
            shift_after(layer, slot, n - (later[0] - slot))
        context.scene.frame_set(slot)
        return {"FINISHED"}


class PEGBAR_OT_duplicate_drawing(LayerOperator, bpy.types.Operator):
    """Duplicate the current drawing right after it (following drawings move forward)"""
    bl_idname = "pegbar.duplicate_drawing"
    bl_label = "Duplicate drawing"

    def execute(self, context):
        layer = active_layer(context)
        cur = context.scene.frame_current
        src = drawing_frame_at(layer, cur)
        if src is None:
            self.report({"WARNING"}, T("no_draw"))
            return {"CANCELLED"}
        if cur not in frame_numbers(layer):
            dest = cur  # on a hold: the copy starts here
        else:
            shift_after(layer, cur, 1)
            dest = cur + 1
        layer.frames.copy(src, dest)
        context.scene.frame_set(dest)
        return {"FINISHED"}


def _copy_to_clipboard(layer, src):
    clip = clipboard_drawing(create=True)
    copy_drawing(layer.get_frame_at(src).drawing, clip.drawing)
    clip.keyframe_type = layer.get_frame_at(src).keyframe_type


def _remove_drawing(layer, src):
    """Delete a drawing and close the gap it leaves (ripple)."""
    nums = frame_numbers(layer)
    later = [n for n in nums if n > src]
    length = (later[0] - src) if later else 1
    layer.frames.remove(src)
    shift_after(layer, src, -length)


class PEGBAR_OT_copy_drawing(LayerOperator, bpy.types.Operator):
    """Copy the current drawing (works between layers and objects)"""
    bl_idname = "pegbar.copy_drawing"
    bl_label = "Copy drawing"
    bl_options = {"REGISTER"}

    def execute(self, context):
        layer = active_layer(context)
        src = drawing_frame_at(layer, context.scene.frame_current)
        if src is None:
            self.report({"WARNING"}, T("no_draw"))
            return {"CANCELLED"}
        _copy_to_clipboard(layer, src)
        return {"FINISHED"}


class PEGBAR_OT_cut_drawing(LayerOperator, bpy.types.Operator):
    """Cut the current drawing and close the gap"""
    bl_idname = "pegbar.cut_drawing"
    bl_label = "Cut drawing"

    def execute(self, context):
        layer = active_layer(context)
        src = drawing_frame_at(layer, context.scene.frame_current)
        if src is None:
            self.report({"WARNING"}, T("no_draw"))
            return {"CANCELLED"}
        _copy_to_clipboard(layer, src)
        _remove_drawing(layer, src)
        context.scene.frame_set(max(src, context.scene.frame_start))
        return {"FINISHED"}


class PEGBAR_OT_paste_drawing(LayerOperator, bpy.types.Operator):
    """Paste the copied drawing after the current one (following drawings move forward)"""
    bl_idname = "pegbar.paste_drawing"
    bl_label = "Paste drawing"

    def execute(self, context):
        clip = clipboard_drawing()
        if clip is None:
            self.report({"WARNING"}, T("empty_clip"))
            return {"CANCELLED"}
        layer = active_layer(context)
        slot = _insert_slot(context, layer)
        fr = layer.frames.new(slot)
        copy_drawing(clip.drawing, fr.drawing)
        fr.keyframe_type = clip.keyframe_type
        context.scene.frame_set(slot)
        return {"FINISHED"}


class PEGBAR_OT_delete_drawing(LayerOperator, bpy.types.Operator):
    """Delete the current drawing and close the gap"""
    bl_idname = "pegbar.delete_drawing"
    bl_label = "Delete drawing"

    def execute(self, context):
        layer = active_layer(context)
        src = drawing_frame_at(layer, context.scene.frame_current)
        if src is None:
            self.report({"WARNING"}, T("no_draw"))
            return {"CANCELLED"}
        _remove_drawing(layer, src)
        context.scene.frame_set(max(src, context.scene.frame_start))
        return {"FINISHED"}


# ---------------------------------------------------------------------------
# Labels, exposure
# ---------------------------------------------------------------------------

class PEGBAR_OT_label(LayerOperator, bpy.types.Operator):
    """Color label for the current drawing"""
    bl_idname = "pegbar.label"
    bl_label = "Label drawing"
    label: EnumProperty(items=[(k, k.title(), "") for k in
                               ("KEYFRAME", "EXTREME", "BREAKDOWN", "MOVING_HOLD", "JITTER")])

    def execute(self, context):
        layer = active_layer(context)
        src = drawing_frame_at(layer, context.scene.frame_current)
        if src is None:
            self.report({"WARNING"}, T("no_draw"))
            return {"CANCELLED"}
        layer.get_frame_at(src).keyframe_type = self.label
        tag_redraw(context)
        return {"FINISHED"}


class PEGBAR_OT_exposure(LayerOperator, bpy.types.Operator):
    """Put the drawings of the active layer on 1s, 2s, 3s or 4s"""
    bl_idname = "pegbar.exposure"
    bl_label = "Set exposure"
    step: IntProperty(name="Frames per drawing", min=1, max=12, default=2)
    from_here: BoolProperty(name="From current drawing", default=False)

    def execute(self, context):
        layer = active_layer(context)
        nums = frame_numbers(layer)
        if not nums:
            return {"CANCELLED"}
        if self.from_here:
            start = drawing_frame_at(layer, context.scene.frame_current) or nums[0]
        else:
            start = nums[0]
        scope = [n for n in nums if n >= start]
        remap_frames(layer, {old: start + i * self.step for i, old in enumerate(scope)})
        return {"FINISHED"}


class PEGBAR_OT_hold(LayerOperator, bpy.types.Operator):
    """Make the current drawing stay on screen one frame longer or shorter"""
    bl_idname = "pegbar.hold"
    bl_label = "Change hold"
    delta: IntProperty(default=1)

    def execute(self, context):
        layer = active_layer(context)
        src = drawing_frame_at(layer, context.scene.frame_current)
        if src is None:
            return {"CANCELLED"}
        later = [n for n in frame_numbers(layer) if n > src]
        if self.delta < 0 and later and later[0] + self.delta <= src:
            return {"CANCELLED"}
        shift_after(layer, src, self.delta)
        return {"FINISHED"}


# ---------------------------------------------------------------------------
# Onion skin presets
# ---------------------------------------------------------------------------

def _set_onion_overlay(context, state):
    for area in context.screen.areas if context.screen else []:
        if area.type == "VIEW_3D":
            area.spaces.active.overlay.use_gpencil_onion_skin = state


def ensure_onion_colors(gp):
    """Before/after tint. Uses the saved default the first time, then respects what the user picked."""
    if not gp.get("pegbar_onion_set"):
        p = prefs()
        gp.before_color = tuple(p.onion_before) if p else (0.9, 0.15, 0.15)
        gp.after_color = tuple(p.onion_after) if p else (0.15, 0.7, 0.25)
        gp["pegbar_onion_set"] = 1
    gp.use_ghost_custom_colors = True


class PEGBAR_OT_onion_default(bpy.types.Operator):
    """Save the current before/after colors as the default for every file"""
    bl_idname = "pegbar.onion_default"
    bl_label = "Save onion colors as default"

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None and prefs() is not None

    def execute(self, context):
        gp = active_gp(context).data
        p = prefs()
        p.onion_before = tuple(gp.before_color)
        p.onion_after = tuple(gp.after_color)
        self.report({"INFO"}, T("on_saved"))
        return {"FINISHED"}


class PEGBAR_OT_onion(bpy.types.Operator):
    """Onion skin preset: red before, green after"""
    bl_idname = "pegbar.onion"
    bl_label = "Onion skin preset"
    bl_options = {"REGISTER", "UNDO"}
    preset: EnumProperty(items=[("OFF", "Off", ""), ("1", "1", ""), ("2", "2", ""),
                                ("3", "3", ""), ("KEYS", "Keys only", "")])

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None

    def execute(self, context):
        ob = active_gp(context)
        gp = ob.data
        if self.preset == "OFF":
            _set_onion_overlay(context, False)
            return {"FINISHED"}
        gp.onion_mode = "RELATIVE"
        ensure_onion_colors(gp)
        gp.use_onion_fade = True
        if self.preset == "KEYS":
            gp.onion_keyframe_type = "KEYFRAME"
            gp.ghost_before_range = gp.ghost_after_range = 1
        else:
            gp.onion_keyframe_type = "ALL"
            gp.ghost_before_range = gp.ghost_after_range = int(self.preset)
        for layer in gp.layers:
            layer.use_onion_skinning = True
        _set_onion_overlay(context, True)
        return {"FINISHED"}


# ---------------------------------------------------------------------------
# Mirror
# ---------------------------------------------------------------------------

class PEGBAR_OT_flip_drawing(LayerOperator, bpy.types.Operator):
    """Mirror the current drawing horizontally around its own center"""
    bl_idname = "pegbar.flip_drawing"
    bl_label = "Mirror drawing"

    def execute(self, context):
        layer = active_layer(context)
        src = drawing_frame_at(layer, context.scene.frame_current)
        if src is None:
            self.report({"WARNING"}, T("no_draw"))
            return {"CANCELLED"}
        drawing = layer.get_frame_at(src).drawing
        pos = drawing.attributes.get("position")
        if pos is None or len(pos.data) == 0:
            return {"CANCELLED"}
        n = len(pos.data)
        buf = [0.0] * (n * 3)
        pos.data.foreach_get("vector", buf)
        xs = buf[0::3]
        center = (min(xs) + max(xs)) / 2.0
        if context.tool_settings.transform_pivot_point == "CURSOR":
            ob = active_gp(context)
            local = (ob.matrix_world @ layer.matrix_local).inverted() @ context.scene.cursor.location
            center = local.x
        for i in range(0, len(buf), 3):
            buf[i] = 2.0 * center - buf[i]
        pos.data.foreach_set("vector", buf)
        drawing.tag_positions_changed()
        tag_redraw(context)
        return {"FINISHED"}


class PEGBAR_OT_flip_view(bpy.types.Operator):
    """Mirror the canvas to check the drawing (flips the camera view; renders always come out the right way)"""
    bl_idname = "pegbar.flip_view"
    bl_label = "Mirror canvas"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        return context.scene.camera is not None

    def execute(self, context):
        cam = context.scene.camera
        cam.scale.x = -cam.scale.x
        tag_redraw(context)
        return {"FINISHED"}


_render_undo = []


@bpy.app.handlers.persistent
def _unflip_before_render(scene, *_):
    cam = scene.camera
    if cam and cam.scale.x < 0:
        cam.scale.x = -cam.scale.x
        scene["pegbar_reflip"] = True
    for gp in bpy.data.grease_pencils:
        for lay in gp.layers:
            if lay.name == "Mesa de luz" and not lay.hide:
                lay.hide = True
                _render_undo.append(lay)


@bpy.app.handlers.persistent
def _reflip_after_render(scene, *_):
    if scene.get("pegbar_reflip") and scene.camera:
        scene.camera.scale.x = -scene.camera.scale.x
        del scene["pegbar_reflip"]
    while _render_undo:
        try:
            _render_undo.pop().hide = False
        except ReferenceError:
            pass


# ---------------------------------------------------------------------------
# Flipping (flip through drawings like paper)
# ---------------------------------------------------------------------------

def flip_sequence(layer, current, mode, around):
    nums = frame_numbers(layer)
    if not nums:
        return []
    if mode == "KEYS":
        keys = [n for n in nums
                if layer.get_frame_at(n).keyframe_type in {"KEYFRAME", "EXTREME"}]
        return keys or nums
    vis = drawing_frame_at(layer, current)
    i = nums.index(vis) if vis in nums else 0
    return nums[max(0, i - around): i + around + 1]


class PEGBAR_OT_flip(LayerOperator, bpy.types.Operator):
    """Flip through drawings like paper. Esc, Enter or a click stops and goes back to where you were"""
    bl_idname = "pegbar.flip"
    bl_label = "Flip drawings"
    bl_options = {"REGISTER"}
    mode: EnumProperty(items=[("AROUND", "Around current", ""), ("KEYS", "Keys only", "")])
    around: IntProperty(name="Drawings", min=1, max=10, default=2)
    fps: IntProperty(name="Speed", min=1, max=24, default=6)

    def invoke(self, context, event):
        self.seq = flip_sequence(active_layer(context), context.scene.frame_current,
                                 self.mode, self.around)
        if len(self.seq) < 2:
            return {"CANCELLED"}
        self.origin = context.scene.frame_current
        self.index = 0
        wm = context.window_manager
        self.timer = wm.event_timer_add(1.0 / self.fps, window=context.window)
        wm.modal_handler_add(self)
        context.workspace.status_text_set(T("flip_hint"))
        return {"RUNNING_MODAL"}

    def finish(self, context):
        context.window_manager.event_timer_remove(self.timer)
        context.workspace.status_text_set(None)
        context.scene.frame_set(self.origin)
        return {"FINISHED"}

    def modal(self, context, event):
        if event.type == "TIMER":
            context.scene.frame_set(self.seq[self.index])
            self.index = (self.index + 1) % len(self.seq)
            return {"RUNNING_MODAL"}
        if event.type in {"ESC", "RET", "SPACE", "LEFTMOUSE", "RIGHTMOUSE"} and event.value == "PRESS":
            return self.finish(context)
        return {"PASS_THROUGH"}


# ---------------------------------------------------------------------------
# Shift and Trace (non-destructive offset of the previous/next drawing)
# ---------------------------------------------------------------------------

SHIFT_ATTR = "pegbar_shift"


def shift_drawing(drawing, delta):
    """Move every stroke of a drawing by `delta` and remember it per stroke."""
    pos = drawing.attributes.get("position")
    if pos is None or len(pos.data) == 0:
        return
    n = len(pos.data)
    buf = [0.0] * (n * 3)
    pos.data.foreach_get("vector", buf)
    for i in range(0, len(buf), 3):
        buf[i] += delta[0]; buf[i + 1] += delta[1]; buf[i + 2] += delta[2]
    pos.data.foreach_set("vector", buf)
    att = drawing.attributes.get(SHIFT_ATTR)
    if att is None:
        att = drawing.attributes.new(SHIFT_ATTR, "FLOAT_VECTOR", "CURVE")
    m = len(att.data)
    off = [0.0] * (m * 3)
    att.data.foreach_get("vector", off)
    for i in range(0, len(off), 3):
        off[i] += delta[0]; off[i + 1] += delta[1]; off[i + 2] += delta[2]
    att.data.foreach_set("vector", off)
    drawing.tag_positions_changed()


def unshift_drawing(drawing):
    """Put every stroke back where it was drawn. Strokes drawn later are untouched."""
    att = drawing.attributes.get(SHIFT_ATTR)
    if att is None:
        return False
    for i, stroke in enumerate(drawing.strokes):
        o = att.data[i].vector
        if o.length_squared == 0.0:
            continue
        for pt in stroke.points:
            pt.position = pt.position - o
    drawing.attributes.remove(att)
    drawing.tag_positions_changed()
    return True


def unshift_needed(drawing):
    att = drawing.attributes.get(SHIFT_ATTR)
    return att is not None and any(d.vector.length_squared > 1e-12 for d in att.data)


def shifted_drawings(ob):
    out = []
    for layer in ob.data.layers:
        for fr in layer.frames:
            if fr.drawing and fr.drawing.attributes.get(SHIFT_ATTR) is not None:
                out.append(fr.drawing)
    return out


class PEGBAR_OT_shift_trace(LayerOperator, bpy.types.Operator):
    """Move the previous or next drawing out of the way to trace over it (non-destructive: use Reset to put it back)"""
    bl_idname = "pegbar.shift_trace"
    bl_label = "Shift and Trace"
    target: EnumProperty(items=[("PREV", "Previous", ""), ("NEXT", "Next", "")])

    def invoke(self, context, event):
        from bpy_extras import view3d_utils  # noqa: F401  (checked here so errors are early)
        layer = active_layer(context)
        cur = context.scene.frame_current
        vis = drawing_frame_at(layer, cur)
        nums = frame_numbers(layer)
        if self.target == "PREV":
            cand = [n for n in nums if vis is not None and n < vis]
            tgt = cand[-1] if cand else None
        else:
            cand = [n for n in nums if n > cur]
            tgt = cand[0] if cand else None
        area = context.area
        if tgt is None or area is None or area.type != "VIEW_3D":
            self.report({"WARNING"}, T("no_target"))
            return {"CANCELLED"}
        self.drawing = layer.get_frame_at(tgt).drawing
        self.region = next(r for r in area.regions if r.type == "WINDOW")
        self.rv3d = area.spaces.active.region_3d
        self.ob = active_gp(context)
        self.last = self._world(event)
        self.total = [0.0, 0.0, 0.0]
        context.window_manager.modal_handler_add(self)
        context.workspace.status_text_set(T("shift_hint"))
        return {"RUNNING_MODAL"}

    def _world(self, event):
        from bpy_extras import view3d_utils
        co = (event.mouse_x - self.region.x, event.mouse_y - self.region.y)
        return view3d_utils.region_2d_to_location_3d(
            self.region, self.rv3d, co, self.ob.matrix_world.translation)

    def modal(self, context, event):
        if event.type == "MOUSEMOVE":
            now = self._world(event)
            delta = self.ob.matrix_world.inverted().to_3x3() @ (now - self.last)
            self.last = now
            shift_drawing(self.drawing, delta)
            for k in range(3):
                self.total[k] += delta[k]
            tag_redraw(context)
            return {"RUNNING_MODAL"}
        if event.type in {"LEFTMOUSE", "RET"} and event.value == "PRESS":
            context.workspace.status_text_set(None)
            return {"FINISHED"}
        if event.type in {"ESC", "RIGHTMOUSE"} and event.value == "PRESS":
            shift_drawing(self.drawing, [-v for v in self.total])
            if not unshift_needed(self.drawing):
                self.drawing.attributes.remove(self.drawing.attributes[SHIFT_ATTR])
            context.workspace.status_text_set(None)
            tag_redraw(context)
            return {"CANCELLED"}
        return {"RUNNING_MODAL"}


class PEGBAR_OT_shift_reset(bpy.types.Operator):
    """Put every shifted drawing of this object back in place"""
    bl_idname = "pegbar.shift_reset"
    bl_label = "Reset shifts"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None

    def execute(self, context):
        for d in shifted_drawings(active_gp(context)):
            unshift_drawing(d)
        tag_redraw(context)
        return {"FINISHED"}


# ---------------------------------------------------------------------------
# Layer pegbar (offset / rotate / scale a whole layer, with keys)
# ---------------------------------------------------------------------------

PEG_PROPS = ("translation", "rotation", "scale")


class PEGBAR_OT_peg_key(LayerOperator, bpy.types.Operator):
    """Key the layer pegbar (position, rotation, scale) on this frame"""
    bl_idname = "pegbar.peg_key"
    bl_label = "Key layer pegbar"

    def execute(self, context):
        ob = active_gp(context)
        layer = ob.data.layers.active
        for p in PEG_PROPS:
            ob.data.keyframe_insert(data_path=layer.path_from_id(p),
                                    frame=context.scene.frame_current)
        return {"FINISHED"}


class PEGBAR_OT_peg_reset(LayerOperator, bpy.types.Operator):
    """Put the layer pegbar back to zero (keys are kept)"""
    bl_idname = "pegbar.peg_reset"
    bl_label = "Reset layer pegbar"

    def execute(self, context):
        layer = active_layer(context)
        layer.translation = (0.0, 0.0, 0.0)
        layer.rotation = (0.0, 0.0, 0.0)
        layer.scale = (1.0, 1.0, 1.0)
        return {"FINISHED"}



# ---------------------------------------------------------------------------
# Cycles
# ---------------------------------------------------------------------------

class PEGBAR_OT_cycle_mark(LayerOperator, bpy.types.Operator):
    """Mark the drawing on this frame as the first drawing of the cycle"""
    bl_idname = "pegbar.cycle_mark"
    bl_label = "Mark cycle start"
    bl_options = {"REGISTER"}

    def execute(self, context):
        layer = active_layer(context)
        start = drawing_frame_at(layer, context.scene.frame_current)
        if start is None:
            self.report({"WARNING"}, T("no_draw"))
            return {"CANCELLED"}
        context.window_manager.pegbar_cycle_start = start
        return {"FINISHED"}


def make_cycle(layer, start, end, repeats, linked, mode="LOOP"):
    """Repeat the drawings from `start` to `end` (drawing frames), keeping their timing.
    mode: LOOP (in order), PINGPONG (forth and back) or RANDOM (shuffled, never the same twice in a row)."""
    import random
    nums = frame_numbers(layer)
    block = [n for n in nums if start <= n <= end]
    later = [n for n in nums if n > end]
    if later:
        length = later[0] - start
    else:
        last_hold = (block[-1] - block[-2]) if len(block) > 1 else 1
        length = block[-1] + last_hold - start
    holds = [(block[i + 1] if i + 1 < len(block) else start + length) - block[i] for i in range(len(block))]
    passes = []
    prev = block[-1]
    for k in range(1, repeats + 1):
        if mode == "PINGPONG":
            order = list(range(len(block) - 2, 0, -1)) if k % 2 else list(range(len(block)))
            if not order:
                order = list(range(len(block)))
        elif mode == "RANDOM":
            order = list(range(len(block)))
            random.shuffle(order)
            if len(order) > 1 and block[order[0]] == prev:
                order[0], order[-1] = order[-1], order[0]
        else:
            order = list(range(len(block)))
        passes.append(order)
        prev = block[order[-1]]
    total = sum(holds[i] for order in passes for i in order)
    shift_after(layer, end, total)
    pos = start + length
    for order in passes:
        for i in order:
            n = block[i]
            layer.frames.copy(n, pos, instance_drawing=linked)
            layer.get_frame_at(pos).keyframe_type = layer.get_frame_at(n).keyframe_type
            pos += holds[i]
    return total


class PEGBAR_OT_cycle(LayerOperator, bpy.types.Operator):
    """Repeat the drawings from the cycle start to the current drawing, keeping the timing. Linked copies change together when you edit one"""
    bl_idname = "pegbar.cycle"
    bl_label = "Repeat cycle"
    repeats: IntProperty(name="Times", min=1, max=100, default=3)
    linked: BoolProperty(name="Linked", default=True)

    def execute(self, context):
        layer = active_layer(context)
        start = context.window_manager.pegbar_cycle_start
        end = drawing_frame_at(layer, context.scene.frame_current)
        if end is None or start not in frame_numbers(layer) or start >= end:
            self.report({"WARNING"}, T("cycle_bad"))
            return {"CANCELLED"}
        make_cycle(layer, start, end, self.repeats, self.linked, P().cycle_mode)
        return {"FINISHED"}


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


def _sync_handler(scene, depsgraph=None):
    try:
        sync_swatches()
    except Exception:
        pass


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


# --- Stroke feel: stabilizer and pressure presets ---------------------------

STAB_PRESETS = {
    #          lazy mouse, radius, factor, post smooth, steps, smooth while drawing
    "OFF":    (False, 10, 0.50, 0.0, 1, 0.35),
    "LIGHT":  (True, 12, 0.50, 0.3, 1, 0.50),
    "MEDIUM": (True, 28, 0.75, 0.6, 2, 0.70),
    "STRONG": (True, 55, 0.90, 1.0, 3, 0.90),
}
PRESSURE_CURVES = {
    "LIGHT":  [(0.0, 0.0), (0.25, 0.62), (1.0, 1.0)],
    "LINEAR": [(0.0, 0.0), (1.0, 1.0)],
    "HEAVY":  [(0.0, 0.0), (0.62, 0.25), (1.0, 1.0)],
}


def _set_curve(cm, pts):
    c = cm.curves[0]
    while len(c.points) > 2:
        c.points.remove(c.points[1])
    c.points[0].location = pts[0]
    c.points[-1].location = pts[-1]
    for p in pts[1:-1]:
        c.points.new(*p)
    cm.update()


def apply_stroke_feel(brush, stab=None, curve=None):
    if brush is None or brush.gpencil_settings is None:
        return False
    pr = P()
    stab = stab or pr.stab_level
    curve = curve or pr.press_curve
    lazy, radius, factor, post, steps, active = STAB_PRESETS[stab]
    gs = brush.gpencil_settings
    try:
        brush.use_smooth_stroke = lazy
        brush.smooth_stroke_radius = radius
        brush.smooth_stroke_factor = factor
        if post > 0:
            gs.use_settings_postprocess = True
        gs.pen_smooth_factor = post
        gs.pen_smooth_steps = steps
        gs.active_smooth_factor = active
        if brush.gpencil_brush_type in {"DRAW", "TINT"}:
            pts = PRESSURE_CURVES[curve]
            _set_curve(brush.curve_size, pts)
            _set_curve(brush.curve_strength, pts)
            _set_curve(gs.curve_sensitivity, pts)
    except (AttributeError, RuntimeError, TypeError):
        return False   # brush from a read-only library
    return True


def _gp_brushes():
    return [b for b in bpy.data.brushes if b.use_paint_grease_pencil and b.library is None]


def _stroke_update(self, context):
    apply_stroke_feel(_active_brush(context))


class PEGBAR_OT_stroke_all(bpy.types.Operator):
    """Apply this stabilizer and pressure to every Grease Pencil brush in this file"""
    bl_idname = "pegbar.stroke_all"
    bl_label = "Apply to all brushes"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        n = sum(apply_stroke_feel(b) for b in _gp_brushes())
        self.report({"INFO"}, f"{n} {T('brushes').lower()}")
        return {"FINISHED"}


@bpy.app.handlers.persistent
def _stroke_on_load(*_):
    if prefs() is not None and P().stroke_auto:
        for b in _gp_brushes():
            apply_stroke_feel(b)


# ---------------------------------------------------------------------------
# Drawing library (substitution) and lip-sync.
# Library drawings live on the same layer, far before the scene (frames below LIB_LIMIT),
# so placing one is a linked copy: editing any copy changes all of them, like Toon Boom.
# ---------------------------------------------------------------------------

import aud

LIB_BASE = -50000
PHONEMES = ("A", "B", "C", "D", "E", "F", "G", "H", "X")
# Papagayo / Preston Blair / Moho names -> Rhubarb letters
PAPAGAYO = {"AI": "D", "A": "D", "E": "C", "O": "E", "U": "F", "WQ": "F", "W": "F", "Q": "F",
            "MBP": "A", "M": "A", "B": "A", "P": "A", "FV": "G", "F": "G", "V": "G", "L": "H",
            "ETC": "B", "REST": "X", "SIL": "X"}
RHUBARB_TO_PAPAGAYO = {"A": "MBP", "B": "etc", "C": "E", "D": "AI", "E": "O", "F": "U", "G": "FV",
                       "H": "L", "X": "rest"}
# if a mouth is missing, try a similar one
FALLBACK = {"A": ["X", "B"], "B": ["C", "A"], "C": ["B", "D"], "D": ["C", "B"], "E": ["C", "F", "D"],
            "F": ["E", "B"], "G": ["B", "A"], "H": ["C", "B"], "X": ["A", "B"]}


def lib_get(ob, layer):
    store = ob.get("pegbar_lib")
    if not store or layer.name not in store:
        return {}
    used = {f.frame_number for f in layer.frames}
    return {k: int(v) for k, v in store[layer.name].to_dict().items() if int(v) in used}


def lib_put(ob, layer, entries):
    store = ob.get("pegbar_lib")
    store = store.to_dict() if store else {}
    store[layer.name] = entries
    ob["pegbar_lib"] = store


def lib_sorted(entries):
    return sorted(entries.items(), key=lambda kv: -kv[1])     # in the order they were saved


def lib_free_frame(layer):
    used = {f.frame_number for f in layer.frames}
    n = LIB_BASE
    while n in used:
        n -= 1
    return n


def lib_find(entries, name):
    """Library frame for a mouth/drawing name, accepting Rhubarb and Papagayo names."""
    low = {k.lower(): v for k, v in entries.items()}
    sym = name.strip()
    cands = [sym]
    letter = PAPAGAYO.get(sym.upper(), sym.upper() if sym.upper() in PHONEMES else None)
    if letter:
        cands += [letter, RHUBARB_TO_PAPAGAYO[letter]]
        for alt in FALLBACK[letter]:
            cands += [alt, RHUBARB_TO_PAPAGAYO[alt]]
    for c in cands:
        if c.lower() in low:
            return low[c.lower()]
    return None


def place_from_library(layer, lib_frame, frame):
    """Put a linked copy of a library drawing at `frame` (replacing what is keyed there)."""
    old = layer.get_frame_at(frame)
    ktype = old.keyframe_type if old is not None and old.frame_number == frame else "KEYFRAME"
    if old is not None and old.frame_number == frame:
        layer.frames.remove(frame)
    layer.frames.copy(lib_frame, frame, instance_drawing=True)
    fr = layer.get_frame_at(frame)
    if fr is not None:
        fr.keyframe_type = ktype
    return fr


def store_in_library(ob, layer, name, src_frame):
    """Save the drawing at src_frame as `name`. The timeline drawing becomes a linked copy."""
    entries = lib_get(ob, layer)
    if name in entries:
        dst = layer.get_frame_at(entries[name])
        if src_frame != entries[name]:
            copy_drawing(layer.get_frame_at(src_frame).drawing, dst.drawing)
        lib_frame = entries[name]
    else:
        lib_frame = lib_free_frame(layer)
        layer.frames.copy(src_frame, lib_frame)
        entries[name] = lib_frame
        lib_put(ob, layer, entries)
    place_from_library(layer, lib_frame, src_frame)
    return lib_frame


# --- Audio --------------------------------------------------------------------

AUDIO_GLOB = "*.wav;*.mp3;*.ogg;*.flac;*.m4a;*.aac;*.aif;*.aiff;*.opus"
_env_cache = {}    # (path, fps) -> (peaks, rms) per frame


def sound_strips(scene):
    se = scene.sequence_editor
    if se is None:
        return []
    return [s for s in se.strips_all if s.type == "SOUND" and s.sound is not None]


def sound_envelope(sound, fps):
    import numpy as np
    path = bpy.path.abspath(sound.filepath, library=sound.library)
    key = (path, round(fps, 3), sound.name)
    if key in _env_cache:
        return _env_cache[key]
    try:
        snd = aud.Sound(path)
        data = snd.data()
        rate = snd.specs[0]
    except Exception:
        try:
            snd = sound.factory
            data = snd.data()
            rate = snd.specs[0]
        except Exception:
            _env_cache[key] = None
            return None
    a = np.abs(np.asarray(data, dtype=np.float32))
    if a.ndim > 1:
        a = a.max(axis=1)
    spf = rate / fps
    n = int(np.ceil(len(a) / spf))
    idx = (np.arange(len(a)) / spf).astype(np.int64)
    peaks = np.zeros(n, dtype=np.float32)
    np.maximum.at(peaks, idx, a)
    sq = np.bincount(idx, weights=a.astype(np.float64) ** 2, minlength=n)
    cnt = np.bincount(idx, minlength=n).clip(1)
    rms = np.sqrt(sq / cnt).astype(np.float32)
    _env_cache[key] = (peaks, rms)
    return _env_cache[key]


def scene_envelope(scene, f0, f1, use_rms=False, strips=None):
    """Loudest value of all unmuted sound strips for every scene frame f0..f1-1."""
    fps = scene.render.fps / scene.render.fps_base
    out = [0.0] * max(0, f1 - f0)
    for s in strips if strips is not None else sound_strips(scene):
        if s.mute:
            continue
        env = sound_envelope(s.sound, fps)
        if env is None:
            continue
        arr = env[1] if use_rms else env[0]
        vol = s.volume
        off = getattr(s, "sound_offset", 0.0) * fps
        lo, hi = max(f0, s.frame_final_start), min(f1, s.frame_final_end)
        for f in range(lo, hi):
            i = int(f - s.frame_start + off)
            if 0 <= i < len(arr):
                v = float(arr[i]) * vol
                if v > out[f - f0]:
                    out[f - f0] = v
    return out


_wave_handle = None


def _draw_wave():
    import gpu
    from gpu_extras.batch import batch_for_shader
    context = bpy.context
    if not P().audio_wave:
        return
    scene = context.scene
    strips = [s for s in sound_strips(scene) if not s.mute]
    if not strips:
        return
    region = context.region
    v2d = region.view2d
    x0 = v2d.region_to_view(0, 0)[0]
    x1 = v2d.region_to_view(region.width, 0)[0]
    f0, f1 = int(math.floor(x0)), int(math.ceil(x1)) + 1
    if f1 - f0 > 20000:
        return
    env = scene_envelope(scene, f0, f1, strips=strips)
    scale = context.preferences.system.ui_scale
    hgt = P().wave_height * scale
    y0 = 24 * scale + (P().dope_height * scale * 0.6 + 6 if P().dope_thumbs and active_gp(context) else 0)
    mid = y0 + hgt / 2
    ppf = (v2d.view_to_region(f0 + 1, 0, clip=False)[0] - v2d.view_to_region(f0, 0, clip=False)[0])
    bar = max(1.0, ppf * 0.7)
    tris = []
    for i, v in enumerate(env):
        if v <= 0.002:
            continue
        x = v2d.view_to_region(f0 + i, 0, clip=False)[0]
        h = max(1.0, min(1.0, v) * hgt / 2)
        a, b = x - bar / 2, x + bar / 2
        tris += [(a, mid - h), (b, mid - h), (b, mid + h), (a, mid - h), (b, mid + h), (a, mid + h)]
    gpu.state.blend_set("ALPHA")
    shader = gpu.shader.from_builtin("UNIFORM_COLOR")
    bg = [(0, y0), (region.width, y0), (region.width, y0 + hgt), (0, y0), (region.width, y0 + hgt), (0, y0 + hgt)]
    shader.bind()
    shader.uniform_float("color", (0.0, 0.0, 0.0, 0.35))
    batch_for_shader(shader, "TRIS", {"pos": bg}).draw(shader)
    if tris:
        shader.uniform_float("color", (0.35, 0.8, 0.55, 0.9))
        batch_for_shader(shader, "TRIS", {"pos": tris}).draw(shader)
    gpu.state.blend_set("NONE")


class PEGBAR_OT_audio_import(bpy.types.Operator):
    """Add a dialogue or music file. You hear it while scrubbing, and its waveform shows in the dope sheet"""
    bl_idname = "pegbar.audio_import"
    bl_label = "Import audio"
    bl_options = {"REGISTER", "UNDO"}

    filepath: bpy.props.StringProperty(subtype="FILE_PATH")
    filter_glob: bpy.props.StringProperty(default=AUDIO_GLOB, options={"HIDDEN"})
    at_current: BoolProperty(name="Start at current frame", default=False)

    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {"RUNNING_MODAL"}

    def execute(self, context):
        scene = context.scene
        se = scene.sequence_editor or scene.sequence_editor_create()
        channel = max([s.channel for s in se.strips_all], default=0) + 1
        start = scene.frame_current if self.at_current else scene.frame_start
        try:
            strip = se.strips.new_sound(os.path.basename(self.filepath), self.filepath, channel, start)
        except Exception as e:
            self.report({"ERROR"}, str(e))
            return {"CANCELLED"}
        strip.show_waveform = True
        scene.sync_mode = "AUDIO_SYNC"
        scene.use_audio_scrub = True
        if strip.frame_final_end - 1 > scene.frame_end:
            scene.frame_end = strip.frame_final_end - 1
        tag_redraw(context)
        return {"FINISHED"}


class PEGBAR_OT_audio_remove(bpy.types.Operator):
    """Remove this audio from the scene"""
    bl_idname = "pegbar.audio_remove"
    bl_label = "Remove audio"
    bl_options = {"REGISTER", "UNDO"}
    name: bpy.props.StringProperty()

    def execute(self, context):
        se = context.scene.sequence_editor
        s = se.strips_all.get(self.name) if se else None
        if s is None:
            return {"CANCELLED"}
        se.strips.remove(s)
        tag_redraw(context)
        return {"FINISHED"}


# --- Library operators ---------------------------------------------------------

class PEGBAR_OT_lib_store(LayerOperator, bpy.types.Operator):
    """Save the current drawing in this layer's library (it becomes a linked copy: editing one changes all)"""
    bl_idname = "pegbar.lib_store"
    bl_label = "Save drawing in library"
    bl_options = {"REGISTER", "UNDO"}
    name: bpy.props.StringProperty(name="Name", default="")
    ask: BoolProperty(default=True, options={"HIDDEN", "SKIP_SAVE"})

    def invoke(self, context, event):
        if not self.name:
            n = len(lib_get(active_gp(context), active_layer(context))) + 1
            self.name = f"{T('drawing')} {n}"
        if self.ask:
            return context.window_manager.invoke_props_dialog(self)
        return self.execute(context)

    def draw(self, context):
        self.layout.prop(self, "name", text=T("lib_name"))

    def execute(self, context):
        ob, layer = active_gp(context), active_layer(context)
        src = drawing_frame_at(layer, context.scene.frame_current)
        if src is None or src < LIB_LIMIT:
            self.report({"WARNING"}, T("lib_nothing"))
            return {"CANCELLED"}
        name = self.name.strip() or T("drawing")
        store_in_library(ob, layer, name, src)
        tag_redraw(context)
        return {"FINISHED"}


class PEGBAR_OT_lib_place(LayerOperator, bpy.types.Operator):
    """Put this drawing on the current frame (linked copy)"""
    bl_idname = "pegbar.lib_place"
    bl_label = "Use drawing"
    bl_options = {"REGISTER", "UNDO"}
    name: bpy.props.StringProperty()

    def execute(self, context):
        ob, layer = active_gp(context), active_layer(context)
        entries = lib_get(ob, layer)
        frame = lib_find(entries, self.name) if self.name not in entries else entries[self.name]
        if frame is None:
            return {"CANCELLED"}
        place_from_library(layer, frame, context.scene.frame_current)
        tag_redraw(context)
        return {"FINISHED"}


class PEGBAR_OT_lib_remove(LayerOperator, bpy.types.Operator):
    """Take this drawing out of the library (copies already in the timeline stay)"""
    bl_idname = "pegbar.lib_remove"
    bl_label = "Remove from library"
    bl_options = {"REGISTER", "UNDO"}
    name: bpy.props.StringProperty()

    def execute(self, context):
        ob, layer = active_gp(context), active_layer(context)
        entries = lib_get(ob, layer)
        frame = entries.pop(self.name, None)
        if frame is None:
            return {"CANCELLED"}
        layer.frames.remove(frame)
        lib_put(ob, layer, entries)
        tag_redraw(context)
        return {"FINISHED"}


class PEGBAR_OT_lib_rename(LayerOperator, bpy.types.Operator):
    """Rename this library drawing"""
    bl_idname = "pegbar.lib_rename"
    bl_label = "Rename"
    bl_options = {"REGISTER", "UNDO"}
    name: bpy.props.StringProperty()
    new_name: bpy.props.StringProperty(name="Name")

    def invoke(self, context, event):
        self.new_name = self.name
        return context.window_manager.invoke_props_dialog(self)

    def draw(self, context):
        self.layout.prop(self, "new_name", text=T("lib_name"))

    def execute(self, context):
        ob, layer = active_gp(context), active_layer(context)
        entries = lib_get(ob, layer)
        new = self.new_name.strip()
        if self.name not in entries or not new or new in entries:
            return {"CANCELLED"}
        entries[new] = entries.pop(self.name)
        lib_put(ob, layer, entries)
        return {"FINISHED"}


# --- Lip-sync -------------------------------------------------------------------

def volume_shapes(levels, step, sensitivity):
    """Mouth letters from loudness: silence X, closing A, then B < C < D as it gets louder."""
    if not levels:
        return []
    top = sorted(levels)[int(len(levels) * 0.95)] or max(levels) or 1.0
    v = [min(1.0, x / top) for x in levels]
    k = 1.0 / max(0.2, sensitivity)
    t1, t2, t3 = 0.10 * k, 0.32 * k, 0.62 * k
    shapes = ["X" if x < t1 else "B" if x < t2 else "C" if x < t3 else "D" for x in v]
    for i in range(1, len(v) - 1):    # quick dips between syllables close the mouth
        if shapes[i] != "X" and v[i] < 0.6 * v[i - 1] and v[i] < 0.6 * v[i + 1]:
            shapes[i] = "A"
    out = []
    for i in range(0, len(shapes), step):
        win = list(range(i, min(i + step, len(shapes))))
        best = max(win, key=lambda j: v[j]) if any(shapes[j] != "X" for j in win) else win[0]
        out.append((i, shapes[best]))
    cues = []
    for f, s in out:            # keep only changes
        if not cues or cues[-1][1] != s:
            cues.append((f, s))
    return cues


def read_lipsync_file(path, fps):
    """[(frame offset from the start of the audio, mouth name)] from Rhubarb (.tsv, .json, .dat),
    Papagayo (.pgo, .dat) or Moho switch files."""
    import json as _json
    ext = os.path.splitext(path)[1].lower()
    with open(path, encoding="utf-8", errors="ignore") as f:
        text = f.read()
    cues = []
    if ext == ".json":
        doc = _json.loads(text)
        for c in doc.get("mouthCues", []):
            cues.append((int(round(float(c["start"]) * fps)), str(c["value"])))
    elif ext == ".pgo":
        lines = text.splitlines()
        file_fps = float(lines[2].strip()) if len(lines) > 2 else fps
        for ln in lines:
            if ln.startswith("\t\t\t\t") and not ln.startswith("\t\t\t\t\t"):
                bits = ln.split()
                if len(bits) == 2 and bits[0].lstrip("-").isdigit():
                    cues.append((int(round(int(bits[0]) * fps / file_fps)), bits[1]))
    else:
        for ln in text.splitlines():
            bits = ln.split()
            if len(bits) < 2 or bits[0].lower().startswith("moho"):
                continue
            try:
                if ext == ".dat":
                    cues.append((int(bits[0]) - 1, bits[1]))
                else:
                    cues.append((int(round(float(bits[0]) * fps)), bits[1]))
            except ValueError:
                continue
    cues.sort()
    return cues


def apply_cues(ob, layer, start, cues, end=None):
    """Key the mouth layer: one linked library drawing per cue. Returns (keys made, missing names)."""
    entries = lib_get(ob, layer)
    if not cues:
        return 0, set()
    first = start + cues[0][0]
    last = end if end is not None else start + cues[-1][0]
    for n in frame_numbers(layer):
        if first <= n <= last:
            layer.frames.remove(n)
    made, missing = 0, set()
    for off, name in cues:
        lf = lib_find(entries, name)
        if lf is None:
            missing.add(name)
            continue
        place_from_library(layer, lf, int(start + off))
        made += 1
    return made, missing


def _lipsync_start(context):
    strips = [s for s in sound_strips(context.scene) if not s.mute]
    if strips:
        return int(round(min(s.frame_start for s in strips))), strips
    return context.scene.frame_start, []


class PEGBAR_OT_lipsync_volume(LayerOperator, bpy.types.Operator):
    """Make the mouth follow the loudness of the audio (quick and automatic; for exact mouths use a Rhubarb or Papagayo file)"""
    bl_idname = "pegbar.lipsync_volume"
    bl_label = "Lip-sync from volume"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        ob, layer = active_gp(context), active_layer(context)
        if not lib_get(ob, layer):
            self.report({"WARNING"}, T("lip_need"))
            return {"CANCELLED"}
        start, strips = _lipsync_start(context)
        if not strips:
            self.report({"WARNING"}, T("lip_noaudio"))
            return {"CANCELLED"}
        end = max(s.frame_final_end for s in strips)
        f0 = min(s.frame_final_start for s in strips)
        levels = scene_envelope(context.scene, f0, end, use_rms=True, strips=strips)
        pr = P()
        cues = volume_shapes(levels, pr.lip_step, pr.lip_sensitivity)
        made, missing = apply_cues(ob, layer, f0, cues, end=end)
        msg = f"{made} {T('lip_keys')}"
        if missing:
            msg += f" · {T('lip_missing')}: {', '.join(sorted(missing))}"
        self.report({"INFO"}, msg)
        tag_redraw(context)
        return {"FINISHED"}


class PEGBAR_OT_lipsync_file(LayerOperator, bpy.types.Operator):
    """Import exact mouth timing made by Rhubarb Lip Sync (.tsv, .json, .dat) or Papagayo (.pgo, .dat)"""
    bl_idname = "pegbar.lipsync_file"
    bl_label = "Import lip-sync file"
    bl_options = {"REGISTER", "UNDO"}
    filepath: bpy.props.StringProperty(subtype="FILE_PATH")
    filter_glob: bpy.props.StringProperty(default="*.tsv;*.txt;*.json;*.dat;*.pgo", options={"HIDDEN"})

    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {"RUNNING_MODAL"}

    def execute(self, context):
        ob, layer = active_gp(context), active_layer(context)
        if not lib_get(ob, layer):
            self.report({"WARNING"}, T("lip_need"))
            return {"CANCELLED"}
        fps = context.scene.render.fps / context.scene.render.fps_base
        try:
            cues = read_lipsync_file(self.filepath, fps)
        except Exception as e:
            self.report({"ERROR"}, f"{T('brush_fail')}: {e}")
            return {"CANCELLED"}
        start, strips = _lipsync_start(context)
        end = max(s.frame_final_end for s in strips) - 1 if strips else None
        made, missing = apply_cues(ob, layer, start, cues, end=end)
        msg = f"{made} {T('lip_keys')}"
        if missing:
            msg += f" · {T('lip_missing')}: {', '.join(sorted(missing))}"
        self.report({"INFO"}, msg)
        tag_redraw(context)
        return {"FINISHED"}


# ---------------------------------------------------------------------------
# Canvas: rotate the view like a light-table disc (the camera and the render don't move),
# 12-field chart, layer templates, startup defaults.
# ---------------------------------------------------------------------------

def _view3d(context):
    area = context.area if context.area and context.area.type == "VIEW_3D" else None
    if area is None and context.window:
        area = next((a for a in context.window.screen.areas if a.type == "VIEW_3D"), None)
    if area is None:
        return None, None
    return area, area.spaces.active.region_3d


def set_canvas_angle(context, angle):
    from mathutils import Quaternion
    area, rv3d = _view3d(context)
    if rv3d is None:
        return False
    cam = context.scene.camera
    if rv3d.view_perspective == "CAMERA" and cam is not None:
        loc = cam.matrix_world.translation
        rv3d.view_perspective = "ORTHO"
        rv3d.view_location = (loc.x, 0.0, loc.z)
        scale = cam.data.ortho_scale if cam.data.type == "ORTHO" else 10.0
        rv3d.view_distance = scale * area.spaces.active.lens / 36.0 * 1.15
    elif rv3d.view_perspective != "ORTHO":
        rv3d.view_perspective = "ORTHO"
    base = Quaternion((0.7071068, 0.7071068, 0.0, 0.0))     # straight front view of the drawing plane
    rv3d.view_rotation = base @ Quaternion((0.0, 0.0, 1.0), angle)
    context.window_manager.pegbar_canvas_angle = angle
    area.tag_redraw()
    return True


class PEGBAR_OT_canvas_rotate(bpy.types.Operator):
    """Turn the drawing table (only the view turns; the camera and the render stay straight)"""
    bl_idname = "pegbar.canvas_rotate"
    bl_label = "Rotate canvas"
    degrees: bpy.props.FloatProperty(default=15.0)

    def execute(self, context):
        a = context.window_manager.pegbar_canvas_angle + math.radians(self.degrees)
        if not set_canvas_angle(context, a):
            return {"CANCELLED"}
        return {"FINISHED"}


class PEGBAR_OT_canvas_rotate_drag(bpy.types.Operator):
    """Turn the drawing table with the mouse (Ctrl+Alt+drag, like Toon Boom). Shift snaps to 15°"""
    bl_idname = "pegbar.canvas_rotate_drag"
    bl_label = "Rotate canvas (drag)"

    @classmethod
    def poll(cls, context):
        return context.area is not None and context.area.type == "VIEW_3D"

    def _mouse_angle(self, event):
        r = self.region
        return math.atan2(event.mouse_region_y - r.height / 2, event.mouse_region_x - r.width / 2)

    def invoke(self, context, event):
        self.region = context.region
        self.start = context.window_manager.pegbar_canvas_angle
        self.m0 = self._mouse_angle(event)
        context.window_manager.modal_handler_add(self)
        return {"RUNNING_MODAL"}

    def modal(self, context, event):
        if event.type == "MOUSEMOVE":
            a = self.start - (self._mouse_angle(event) - self.m0)
            if event.shift:
                step = math.radians(15)
                a = round(a / step) * step
            set_canvas_angle(context, a)
        elif event.type in {"LEFTMOUSE", "RET"} and event.value == "RELEASE":
            return {"FINISHED"}
        elif event.type in {"RIGHTMOUSE", "ESC"}:
            set_canvas_angle(context, self.start)
            return {"CANCELLED"}
        return {"RUNNING_MODAL"}


class PEGBAR_OT_canvas_reset(bpy.types.Operator):
    """Straighten the table and go back to the camera view (Ctrl+Alt+0)"""
    bl_idname = "pegbar.canvas_reset"
    bl_label = "Reset canvas"

    def execute(self, context):
        area, rv3d = _view3d(context)
        if rv3d is None:
            return {"CANCELLED"}
        context.window_manager.pegbar_canvas_angle = 0.0
        if context.scene.camera is not None:
            rv3d.view_perspective = "CAMERA"
            region = next((r for r in area.regions if r.type == "WINDOW"), None)
            try:
                with context.temp_override(area=area, region=region):
                    bpy.ops.view3d.view_center_camera()
            except Exception:
                pass
        area.tag_redraw()
        return {"FINISHED"}


# --- 12-field chart --------------------------------------------------------------

_field_handles = []


def _field_rect(context):
    win = _camera_frame(context, None)
    if win is None:
        return None
    x0, x1, z0, z1 = win
    return (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0


def _draw_field_lines():
    import gpu
    from gpu_extras.batch import batch_for_shader
    context = bpy.context
    if prefs() is None or not P().field_chart:
        return
    rect = _field_rect(context)
    if rect is None:
        return
    cx, cz, w, h = rect
    y = -0.5
    pts = []
    for k in range(1, 13):
        hw, hh = w * k / 24, h * k / 24
        c = [(cx - hw, y, cz - hh), (cx + hw, y, cz - hh), (cx + hw, y, cz + hh), (cx - hw, y, cz + hh)]
        for i in range(4):
            pts += [c[i], c[(i + 1) % 4]]
    pts += [(cx - w / 2, y, cz), (cx + w / 2, y, cz), (cx, y, cz - h / 2), (cx, y, cz + h / 2)]
    pts += [(cx - w / 2, y, cz - h / 2), (cx + w / 2, y, cz + h / 2),
            (cx - w / 2, y, cz + h / 2), (cx + w / 2, y, cz - h / 2)]
    gpu.state.blend_set("ALPHA")
    gpu.state.depth_test_set("NONE")
    shader = gpu.shader.from_builtin("UNIFORM_COLOR")
    shader.bind()
    shader.uniform_float("color", (0.25, 0.6, 1.0, P().field_opacity))
    batch_for_shader(shader, "LINES", {"pos": pts}).draw(shader)
    gpu.state.blend_set("NONE")


def _draw_field_labels():
    import blf
    from bpy_extras.view3d_utils import location_3d_to_region_2d
    context = bpy.context
    if prefs() is None or not P().field_chart:
        return
    rect = _field_rect(context)
    if rect is None or context.region_data is None:
        return
    cx, cz, w, h = rect
    font = 0
    blf.size(font, 11 * context.preferences.system.ui_scale)
    blf.color(font, 0.35, 0.7, 1.0, min(1.0, P().field_opacity + 0.3))
    for k in range(1, 13):
        p = location_3d_to_region_2d(context.region, context.region_data, (cx + w * k / 24, -0.5, cz))
        if p is not None:
            blf.position(font, p.x + 3, p.y + 3, 0)
            blf.draw(font, f"{k}" if k < 12 else "12F")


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
    """Save palettes, layer templates, imported brushes, shortcuts and Pegbar options in one .zip, to share with your team or keep as a backup"""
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
                try:
                    _n, bfolder = brush_library()
                    for fn in sorted(os.listdir(bfolder)):
                        if fn.startswith(LIB_PREFIX) and fn.endswith(".blend"):
                            z.write(os.path.join(bfolder, fn), "Pinceis/" + fn)
                except Exception:
                    pass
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
    """Load a Pegbar settings .zip (yours or your team's): palettes, layer templates, brushes, shortcuts and options. Files with the same name are replaced"""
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
            try:
                _n, bfolder = brush_library()
            except Exception:
                bfolder = None
            restart = False
            for n in names:
                base = os.path.basename(n)
                if not base or ".." in n.replace("\\", "/").split("/"):
                    continue
                if n.startswith("Paletas/") or n.startswith("Modelos/"):
                    dest = os.path.join(root, n.split("/", 1)[0], base)
                elif n.startswith("Pinceis/") and bfolder:
                    dest = os.path.join(bfolder, base)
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
        for fn in (scan_palette_library, scan_brush_library):
            try:
                fn()
            except Exception:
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


# ---------------------------------------------------------------------------
# 2D interface: inside the "Pegbar 2D" workspace the 3D view and the dope sheet get
# headers made for animators, and the right column becomes a Pegbar dock (Properties
# editor, Tool tab). "Show 3D" brings Blender's own headers back at any time.
# ---------------------------------------------------------------------------

_orig_draw = {}


def in_pegbar_ui(context):
    try:
        return (context.workspace is not None and context.workspace.name == WORKSPACE_NAME
                and not context.window_manager.pegbar_full_ui)
    except AttributeError:
        return False


def _view3d_space(context):
    for area in context.screen.areas if context.screen else []:
        if area.type == "VIEW_3D":
            return area.spaces.active
    return None


def draw_pegbar_view_header(layout, context):
    ob = active_gp(context)
    wm = context.window_manager
    row = layout.row(align=True)
    for mode, ctx_mode, key, icon in (("PAINT_GREASE_PENCIL", "PAINT_GREASE_PENCIL", "m_draw", "GREASEPENCIL"),
                                      ("EDIT", "EDIT_GREASE_PENCIL", "m_edit", "EDITMODE_HLT"),
                                      ("OBJECT", "OBJECT", "m_move", "OBJECT_DATAMODE")):
        sub = row.row(align=True)
        sub.enabled = ob is not None
        op = sub.operator("object.mode_set", text=T(key), icon=icon, depress=(context.mode == ctx_mode))
        op.mode = mode
    row = layout.row(align=True)
    row.operator("ed.undo", text="", icon="LOOP_BACK")
    row.operator("ed.redo", text="", icon="LOOP_FORWARDS")
    layout.separator()
    if ob is not None and ob.data.layers.active is not None:
        row = layout.row(align=True)
        row.operator("pegbar.layer_step", text="", icon="TRIA_UP").direction = -1
        row.label(text=ob.data.layers.active.name, icon="OUTLINER_DATA_GP_LAYER")
        row.operator("pegbar.layer_step", text="", icon="TRIA_DOWN").direction = 1
        row = layout.row(align=True)
        row.operator("pegbar.new_drawing", text=T("h_new"), icon="ADD")
        row.operator("pegbar.duplicate_drawing", text=T("h_dup"), icon="DUPLICATE")
    layout.separator()
    space = context.space_data
    row = layout.row(align=True)
    if space is not None and space.type == "VIEW_3D":
        row.operator("pegbar.onion_toggle", text=T("h_onion"), icon="ONIONSKIN_ON",
                     depress=space.overlay.use_gpencil_onion_skin)
        ob = active_gp(context)
        if ob is not None and space.overlay.use_gpencil_onion_skin and ob.data.use_ghost_custom_colors:
            sw = row.row(align=True)
            sw.scale_x = 0.35
            sw.prop(ob.data, "before_color", text="")
            sw.prop(ob.data, "after_color", text="")
        row.operator("pegbar.light_toggle", text=T("h_light"), icon="LIGHT_SUN",
                     depress=space.overlay.use_gpencil_fade_layers)
    row.operator("pegbar.flip_view", text=T("h_mirror"), icon="MOD_MIRROR")
    row = layout.row(align=True)
    row.operator("pegbar.canvas_rotate", text="-15°").degrees = 15.0
    row.operator("pegbar.canvas_reset", text="", icon="CAMERA_DATA")
    row.operator("pegbar.canvas_rotate", text="+15°").degrees = -15.0
    if prefs() is not None:
        layout.prop(P(), "field_chart", text=T("h_grid"), icon="MESH_GRID", toggle=True)
    layout.separator_spacer()
    if space is not None and space.type == "VIEW_3D":
        layout.prop(space, "show_region_ui", text="", icon="MENU_PANEL")
    layout.prop(wm, "pegbar_full_ui", text=T("show_3d"), icon="VIEW3D", toggle=True)


def draw_pegbar_dope_header(layout, context):
    scene = context.scene
    screen = context.screen
    wm = context.window_manager
    row = layout.row(align=True)
    row.operator("screen.frame_jump", text="", icon="REW").end = False
    row.operator("screen.keyframe_jump", text="", icon="PREV_KEYFRAME").next = False
    if screen is not None and screen.is_animation_playing:
        row.operator("screen.animation_cancel", text="", icon="PAUSE").restore_frame = False
    else:
        row.operator("screen.animation_play", text="", icon="PLAY")
    row.operator("screen.keyframe_jump", text="", icon="NEXT_KEYFRAME").next = True
    row.operator("screen.frame_jump", text="", icon="FF").end = True
    row = layout.row(align=True)
    row.scale_x = 0.8
    row.prop(scene, "frame_current", text="")
    layout.separator()
    row = layout.row(align=True)
    row.scale_x = 0.9
    row.prop(scene, "frame_start", text=T("t_start"))
    row.prop(scene, "frame_end", text=T("t_end"))
    row = layout.row(align=True)
    row.scale_x = 0.7
    row.prop(scene.render, "fps", text="fps")
    layout.separator()
    if active_layer(context) is not None:
        row = layout.row(align=True)
        row.operator("pegbar.new_drawing", text=T("new"), icon="ADD")
        row.operator("pegbar.duplicate_drawing", text="", icon="DUPLICATE")
        row = layout.row(align=True)
        row.operator("pegbar.hold", text="", icon="REMOVE").delta = -1
        row.label(text=T("t_hold"))
        row.operator("pegbar.hold", text="", icon="ADD").delta = 1
        row = layout.row(align=True)
        row.operator("pegbar.frame_all", text=T("t_insert"), icon="TRIA_RIGHT").delta = 1
        row.operator("pegbar.frame_all", text="", icon="TRIA_LEFT").delta = -1
    layout.separator_spacer()
    space = context.space_data
    if space is not None and space.type == "DOPESHEET_EDITOR":
        layout.prop(space, "show_region_ui", text=T("xsheet"), icon="SPREADSHEET", toggle=True)
    layout.prop(wm, "pegbar_full_ui", text=T("show_3d"), icon="VIEW3D", toggle=True)


def _view3d_header_draw(self, context):
    if in_pegbar_ui(context) and context.mode != "EDIT_GREASE_PENCIL":
        draw_pegbar_view_header(self.layout, context)
    else:
        _orig_draw["VIEW3D_HT_header"](self, context)


def _dope_header_draw(self, context):
    space = context.space_data
    if in_pegbar_ui(context) and space is not None and getattr(space, "ui_mode", "") == "GPENCIL":
        draw_pegbar_dope_header(self.layout, context)
    else:
        _orig_draw["DOPESHEET_HT_header"](self, context)


def patch_headers():
    for name, fn in (("VIEW3D_HT_header", _view3d_header_draw), ("DOPESHEET_HT_header", _dope_header_draw)):
        cls = getattr(bpy.types, name, None)
        if cls is None or name in _orig_draw:
            continue
        _orig_draw[name] = cls.draw
        cls.draw = fn


def unpatch_headers():
    for name, fn in list(_orig_draw.items()):
        cls = getattr(bpy.types, name, None)
        if cls is not None:
            cls.draw = fn
    _orig_draw.clear()


def _full_ui_update(self, context):
    for win in context.window_manager.windows:
        if win.workspace.name == WORKSPACE_NAME:
            for area in win.screen.areas:
                if area.type == "VIEW_3D":
                    clean_3d_view(area.spaces.active, not self.pegbar_full_ui, sidebar=area.spaces.active.show_region_ui)
                area.tag_redraw()


# --- Pegbar dock: the Pegbar panels again, inside the Properties editor (Tool tab) ----

_dock_classes = []


def _dock_poll(base):
    orig = getattr(base, "poll", None)

    def poll(cls, context):
        sp = context.space_data
        if sp is None or sp.type != "PROPERTIES" or not in_pegbar_ui(context):
            return False
        if prefs() is None or not P().dock_panels:
            return False
        return orig(context) if orig is not None else True
    return classmethod(poll)


def make_dock_panels(panel_classes):
    """Copies of the sidebar panels for the Properties editor, so the right column works like
    the docks of Toon Boom, Animate or Krita."""
    made = {}
    for c in panel_classes:
        if c.__name__ in ("PEGBAR_PT_xsheet_dope",):
            continue
        name = "PEGBAR_PT_dock_" + c.__name__[len("PEGBAR_PT_"):]
        # The Properties editor's Tool tab shows the 3D view sidebar panels of the "Tool" category;
        # the poll keeps these copies out of the sidebar itself and out of other workspaces.
        attrs = {"bl_space_type": "VIEW_3D", "bl_region_type": "UI", "bl_category": "Tool",
                 "bl_idname": name, "bl_label": c.__dict__.get("bl_label", getattr(c, "bl_label", "")),
                 "bl_options": set(getattr(c, "bl_options", set())), "poll": _dock_poll(c)}
        parent = getattr(c, "bl_parent_id", "")
        if parent:
            attrs["bl_parent_id"] = "PEGBAR_PT_dock_" + parent[len("PEGBAR_PT_"):]
        for key in ("draw", "draw_header"):
            fn = c.__dict__.get(key) or next((k.__dict__[key] for k in c.__mro__ if key in k.__dict__), None)
            if fn is not None:
                attrs[key] = fn
        # a fresh Panel class (not a subclass of the registered one, which would confuse Blender)
        made[c.__name__] = type(name, (bpy.types.Panel,), attrs)
    return list(made.values())


def configure_dock(screen):
    """Right column: layers on top (object data tab), Pegbar dock below (tool tab)."""
    view = next((a for a in screen.areas if a.type == "VIEW_3D"), None)
    right = [a for a in screen.areas if a.type in {"PROPERTIES", "OUTLINER"}
             and view is not None and a.x >= view.x + view.width - 4]
    if not right:
        return False
    right.sort(key=lambda a: a.height, reverse=True)
    wanted = [(right[0], "TOOL")] + [(a, "DATA") for a in right[1:]]
    for area, _ctx in wanted:
        if area.ui_type != "PROPERTIES":
            area.ui_type = "PROPERTIES"

    def _contexts():
        for area, ctx in wanted:
            try:
                area.spaces.active.context = ctx
                area.tag_redraw()
            except (AttributeError, TypeError, ReferenceError):
                pass
        return None
    _contexts()
    bpy.app.timers.register(_contexts, first_interval=0.2)     # a changed editor is live only after a redraw
    return True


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


# --- Symmetry, pivot points, formats --------------------------------------------

SYM_NAME = "Pegbar simetria"


class PEGBAR_OT_symmetry(bpy.types.Operator):
    """Mirrored drawing: what you draw on one side appears on the other (left-right or top-bottom). Turn it off or make it real with Apply"""
    bl_idname = "pegbar.symmetry"
    bl_label = "Mirrored drawing"
    bl_options = {"REGISTER", "UNDO"}
    axis: EnumProperty(items=[("X", "Left / right", ""), ("Z", "Top / bottom", "")], default="X")

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None

    def execute(self, context):
        ob = active_gp(context)
        mod = ob.modifiers.get(SYM_NAME)
        if mod is None:
            mod = ob.modifiers.new(SYM_NAME, "GREASE_PENCIL_MIRROR")
            mod.use_axis_x = mod.use_axis_y = mod.use_axis_z = False
        attr = "use_axis_" + self.axis.lower()
        setattr(mod, attr, not getattr(mod, attr))
        if not (mod.use_axis_x or mod.use_axis_z):
            ob.modifiers.remove(mod)
        tag_redraw(context)
        return {"FINISHED"}


class PEGBAR_OT_symmetry_apply(bpy.types.Operator):
    """Turn the mirrored half into real strokes on the current drawing"""
    bl_idname = "pegbar.symmetry_apply"
    bl_label = "Apply symmetry"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        ob = active_gp(context)
        return ob is not None and ob.modifiers.get(SYM_NAME) is not None

    def execute(self, context):
        ob = active_gp(context)
        mode = context.mode
        try:
            if mode != "OBJECT":
                bpy.ops.object.mode_set(mode="OBJECT")
            bpy.ops.object.modifier_apply(modifier=SYM_NAME)
        except Exception as e:
            self.report({"ERROR"}, str(e))
            return {"CANCELLED"}
        finally:
            try:
                if mode == "PAINT_GREASE_PENCIL":
                    bpy.ops.object.mode_set(mode="PAINT_GREASE_PENCIL")
                elif mode == "EDIT_GREASE_PENCIL":
                    bpy.ops.object.mode_set(mode="EDIT")
            except Exception:
                pass
        return {"FINISHED"}


PIVOT_POINTS = ("TL", "T", "TR", "L", "C", "R", "BL", "B", "BR")


def drawing_bounds(ob, layer, frame):
    from mathutils import Vector
    fr = layer.get_frame_at(frame)
    d = fr.drawing if fr else None
    pos = d.attributes.get("position") if d else None
    if pos is None or len(pos.data) == 0:
        return None
    n = len(pos.data)
    buf = [0.0] * (n * 3)
    pos.data.foreach_get("vector", buf)
    mw = ob.matrix_world @ layer.matrix_local
    pts = [mw @ Vector(buf[i:i + 3]) for i in range(0, len(buf), 3)]
    xs, zs = [p.x for p in pts], [p.z for p in pts]
    return min(xs), max(xs), min(zs), max(zs), sum(p.y for p in pts) / len(pts)


class PEGBAR_OT_pivot(LayerOperator, bpy.types.Operator):
    """Put the pivot (anchor point) on this point of the drawing. Rotate, scale and mirror then turn around it"""
    bl_idname = "pegbar.pivot"
    bl_label = "Set pivot"
    point: EnumProperty(items=[(p, p, "") for p in PIVOT_POINTS], default="C")

    def execute(self, context):
        ob, layer = active_gp(context), active_layer(context)
        b = drawing_bounds(ob, layer, context.scene.frame_current)
        if b is None:
            self.report({"WARNING"}, T("no_draw"))
            return {"CANCELLED"}
        x0, x1, z0, z1, y = b
        pt = self.point
        x = x0 if pt in {"TL", "L", "BL"} else x1 if pt in {"TR", "R", "BR"} else (x0 + x1) / 2
        z = z1 if pt in {"TL", "T", "TR"} else z0 if pt in {"BL", "B", "BR"} else (z0 + z1) / 2
        context.scene.cursor.location = (x, y, z)
        context.tool_settings.transform_pivot_point = "CURSOR"
        v3d = _view3d_space(context)
        if v3d is not None:
            v3d.overlay.show_cursor = True
        tag_redraw(context)
        return {"FINISHED"}


class PEGBAR_OT_pivot_clear(bpy.types.Operator):
    """Go back to turning around the drawing's own center"""
    bl_idname = "pegbar.pivot_clear"
    bl_label = "Pivot at center"

    def execute(self, context):
        context.tool_settings.transform_pivot_point = "BOUNDING_BOX_CENTER"
        v3d = _view3d_space(context)
        if v3d is not None and in_pegbar_ui(context):
            v3d.overlay.show_cursor = False
        tag_redraw(context)
        return {"FINISHED"}


FORMATS = {
    "YOUTUBE": ("fmt_youtube", 1920, 1080),
    "REELS": ("fmt_reels", 1080, 1920),
    "SQUARE": ("fmt_square", 1080, 1080),
    "FEED": ("fmt_feed", 1080, 1350),
    "CINEMA": ("fmt_cinema", 2048, 858),
}


class PEGBAR_OT_format(bpy.types.Operator):
    """Use this frame size (the camera adapts)"""
    bl_idname = "pegbar.format"
    bl_label = "Frame format"
    bl_options = {"REGISTER", "UNDO"}
    preset: EnumProperty(items=[(k, k, "") for k in FORMATS])

    def execute(self, context):
        _key, w, h = FORMATS[self.preset]
        r = context.scene.render
        r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
        r.pixel_aspect_x = r.pixel_aspect_y = 1.0
        tag_redraw(context)
        return {"FINISHED"}


class PEGBAR_OT_safe_areas(bpy.types.Operator):
    """Show the action (93%) and title (90%) safe areas inside the camera frame"""
    bl_idname = "pegbar.safe_areas"
    bl_label = "Safe areas"

    @classmethod
    def poll(cls, context):
        return context.scene.camera is not None

    def execute(self, context):
        cam = context.scene.camera.data
        sa = context.scene.safe_areas
        sa.action = (0.035, 0.035)
        sa.title = (0.05, 0.05)
        cam.show_safe_areas = not cam.show_safe_areas
        tag_redraw(context)
        return {"FINISHED"}


# --- Inbetweens: tweener and timing chart ----------------------------------------

def ease(r, mode):
    if mode == "SLOW_A":      # spacing close to the first key
        return r * r
    if mode == "SLOW_B":      # spacing close to the second key
        return 1.0 - (1.0 - r) ** 2
    if mode == "BOTH":
        return r * r * (3.0 - 2.0 * r)
    return r


def _read_strokes(d):
    import numpy as np
    sizes = [len(s.points) for s in d.strokes]
    n = sum(sizes)

    def point_attr(name, width, default):
        a = d.attributes.get(name)
        if a is None or len(a.data) != n or n == 0:
            return np.full((n, width), default, dtype=np.float64)
        buf = np.zeros(n * width, dtype=np.float64)
        a.data.foreach_get("vector" if width == 3 else "value", buf)
        return buf.reshape(n, width)
    pos = point_attr("position", 3, 0.0)
    rad = point_attr("radius", 1, 0.01)
    opa = point_attr("opacity", 1, 1.0)
    out, i = [], 0
    for k, s in enumerate(d.strokes):
        m = sizes[k]
        out.append({"pos": pos[i:i + m], "rad": rad[i:i + m], "opa": opa[i:i + m],
                    "mat": s.material_index, "cyclic": s.cyclic})
        i += m
    return out


def _resample(arr, m):
    import numpy as np
    k = len(arr)
    if k == m:
        return arr
    if k == 1:
        return np.repeat(arr, m, axis=0)
    src = np.linspace(0.0, 1.0, k)
    dst = np.linspace(0.0, 1.0, m)
    return np.stack([np.interp(dst, src, arr[:, j]) for j in range(arr.shape[1])], axis=1)


def _resample_by_length(pos, m):
    import numpy as np
    if len(pos) < 2:
        return _resample(pos, m), np.linspace(0, 1, m)
    seg = np.linalg.norm(np.diff(pos, axis=0), axis=1)
    L = np.concatenate([[0.0], np.cumsum(seg)])
    if L[-1] <= 0:
        return np.repeat(pos[:1], m, axis=0), np.linspace(0, 1, m)
    u = L / L[-1]
    t = np.linspace(0.0, 1.0, m)
    return np.stack([np.interp(t, u, pos[:, j]) for j in range(3)], axis=1), t


def interpolate_drawings(dA, dB, dst, t):
    """Write into `dst` a drawing between dA (t=0) and dB (t=1). Strokes are matched in order."""
    import numpy as np
    A, B = _read_strokes(dA), _read_strokes(dB)
    result = []
    for i in range(max(len(A), len(B))):
        if i < len(A) and i < len(B):
            a, b = A[i], B[i]
            m = max(len(a["pos"]), len(b["pos"]), 2)
            pa, _ = _resample_by_length(a["pos"], m)
            pb, _ = _resample_by_length(b["pos"], m)
            result.append({"pos": pa + (pb - pa) * t,
                           "rad": _resample(a["rad"], m) * (1 - t) + _resample(b["rad"], m) * t,
                           "opa": _resample(a["opa"], m) * (1 - t) + _resample(b["opa"], m) * t,
                           "mat": a["mat"] if t < 0.5 else b["mat"], "cyclic": a["cyclic"]})
        elif i < len(A) and t < 0.5:
            result.append(A[i])
        elif i >= len(A) and t >= 0.5:
            result.append(B[i])
    if len(dst.strokes):
        dst.remove_strokes()
    if not result:
        return 0
    dst.add_strokes([len(r["pos"]) for r in result])
    pos = np.concatenate([r["pos"] for r in result]).ravel()
    dst.attributes["position"].data.foreach_set("vector", pos)
    for name, key in (("radius", "rad"), ("opacity", "opa")):
        a = dst.attributes.get(name) or dst.attributes.new(name, "FLOAT", "POINT")
        a.data.foreach_set("value", np.concatenate([r[key] for r in result]).ravel())
    for s, r in zip(dst.strokes, result):
        s.material_index = r["mat"]
        s.cyclic = r["cyclic"]
    dst.tag_positions_changed()
    return len(result)


def _keys_around(layer, frame):
    """(previous key frame, next key frame) around `frame`, skipping the frame itself."""
    nums = frame_numbers(layer)
    prev = [n for n in nums if n < frame]
    nxt = [n for n in nums if n > frame]
    return (prev[-1] if prev else None), (nxt[0] if nxt else None)


class PEGBAR_OT_tween(LayerOperator, bpy.types.Operator):
    """Draw an inbetween on the current frame from the drawings before and after it. The slider favors one key or the other (adjust it again in the panel that opens at the corner)"""
    bl_idname = "pegbar.tween"
    bl_label = "Inbetween here"
    factor: bpy.props.FloatProperty(name="Favor", min=0.0, max=1.0, default=0.5, subtype="FACTOR")

    def invoke(self, context, event):
        self.factor = P().tween_factor
        return self.execute(context)

    def execute(self, context):
        layer = active_layer(context)
        cur = context.scene.frame_current
        a, b = _keys_around(layer, cur)
        if a is None or b is None:
            self.report({"WARNING"}, T("tween_need"))
            return {"CANCELLED"}
        fr = layer.get_frame_at(cur)
        if fr is None or fr.frame_number != cur:
            fr = layer.frames.new(cur)
        interpolate_drawings(layer.get_frame_at(a).drawing, layer.get_frame_at(b).drawing, fr.drawing, self.factor)
        fr.keyframe_type = "BREAKDOWN"
        tag_redraw(context)
        return {"FINISHED"}


class PEGBAR_OT_timing_chart(LayerOperator, bpy.types.Operator):
    """Create the inbetweens of the timing chart between the current key and the next one (replaces what is between them)"""
    bl_idname = "pegbar.timing_chart"
    bl_label = "Create inbetweens"

    def execute(self, context):
        layer = active_layer(context)
        pr = P()
        a = drawing_frame_at(layer, context.scene.frame_current)
        nxt = [n for n in frame_numbers(layer) if a is not None and n > a]
        if a is None or not nxt:
            self.report({"WARNING"}, T("tween_need"))
            return {"CANCELLED"}
        b = nxt[0]
        count = pr.tc_count
        if b - a < count + 1:
            # not enough frames: make room so each inbetween gets at least one frame
            shift_after(layer, a, count + 1 - (b - a))
            b = a + count + 1
        dA = layer.get_frame_at(a).drawing
        dB = layer.get_frame_at(b).drawing
        for i in range(1, count + 1):
            r = i / (count + 1)
            frame = a + int(round((b - a) * r))
            fr = layer.get_frame_at(frame)
            if fr is None or fr.frame_number != frame:
                fr = layer.frames.new(frame)
            interpolate_drawings(dA, dB, fr.drawing, ease(r, pr.tc_ease))
            fr.keyframe_type = "BREAKDOWN"
        tag_redraw(context)
        return {"FINISHED"}


_tc_handle = None


def _draw_timing_chart():
    import gpu
    import blf
    from gpu_extras.batch import batch_for_shader
    context = bpy.context
    if prefs() is None or not P().tc_show:
        return
    pr = P()
    region = context.region
    scale = context.preferences.system.ui_scale
    x = 70 * scale
    y0, y1 = region.height * 0.25, region.height * 0.75
    w = 14 * scale
    lines = [(x, y0), (x, y1), (x - w, y1), (x + w, y1), (x - w, y0), (x + w, y0)]
    n = pr.tc_count
    for i in range(1, n + 1):
        p = ease(i / (n + 1), pr.tc_ease)
        yy = y1 - (y1 - y0) * p
        lines += [(x - w * 0.6, yy), (x + w * 0.6, yy)]
    gpu.state.blend_set("ALPHA")
    shader = gpu.shader.from_builtin("UNIFORM_COLOR")
    shader.bind()
    shader.uniform_float("color", (0.85, 0.3, 0.2, 0.9))
    batch_for_shader(shader, "LINES", {"pos": lines}).draw(shader)
    gpu.state.blend_set("NONE")
    blf.size(0, 11 * scale)
    blf.color(0, 0.85, 0.3, 0.2, 1.0)
    blf.position(0, x + w + 4, y1 - 4, 0)
    blf.draw(0, "1")
    blf.position(0, x + w + 4, y0 - 4, 0)
    blf.draw(0, str(n + 2))
    for i in range(1, n + 1):
        p = ease(i / (n + 1), pr.tc_ease)
        blf.position(0, x + w + 4, y1 - (y1 - y0) * p - 4, 0)
        blf.draw(0, str(i + 1))


# ---------------------------------------------------------------------------
# X-sheet (all layers) and layer navigation
# ---------------------------------------------------------------------------

class PEGBAR_OT_cell(bpy.types.Operator):
    """Go to this frame on this layer"""
    bl_idname = "pegbar.cell"
    bl_label = "Go to cell"
    layer: bpy.props.StringProperty()
    frame: IntProperty()

    def execute(self, context):
        ob = active_gp(context)
        if ob is not None:
            lay = ob.data.layers.get(self.layer) if hasattr(ob.data.layers, "get") else None
            if lay is None:
                for l in ob.data.layers:
                    if l.name == self.layer:
                        lay = l
            if lay is not None:
                ob.data.layers.active = lay
        context.scene.frame_set(self.frame)
        return {"FINISHED"}


class PEGBAR_OT_layer_step(bpy.types.Operator):
    """Previous / next layer (column)"""
    bl_idname = "pegbar.layer_step"
    bl_label = "Previous / next layer"
    bl_options = {"REGISTER"}
    direction: IntProperty(default=1)

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None

    def execute(self, context):
        gp = active_gp(context).data
        layers = list(gp.layers)
        if not layers:
            return {"CANCELLED"}
        cur = gp.layers.active
        i = layers.index(cur) if cur in layers else 0
        # columns run top layer -> bottom layer, so "next column" goes down the stack
        gp.layers.active = layers[max(0, min(len(layers) - 1, i - self.direction))]
        tag_redraw(context)
        return {"FINISHED"}


class PEGBAR_OT_onion_toggle(bpy.types.Operator):
    """Turn onion skin on / off"""
    bl_idname = "pegbar.onion_toggle"
    bl_label = "Toggle onion skin"

    def execute(self, context):
        state = None
        for area in context.screen.areas if context.screen else []:
            if area.type == "VIEW_3D":
                ov = area.spaces.active.overlay
                if state is None:
                    state = not ov.use_gpencil_onion_skin
                ov.use_gpencil_onion_skin = state
        ob = active_gp(context)
        if state and ob is not None:
            ensure_onion_colors(ob.data)
            for layer in ob.data.layers:
                layer.use_onion_skinning = True
        return {"FINISHED"}


def _all_layers(context):
    ob = active_gp(context)
    return list(ob.data.layers) if ob else []


class PEGBAR_OT_frame_all(bpy.types.Operator):
    """Insert or remove one frame at the current frame in every layer (like the X-sheet of Toon Boom / TVPaint)"""
    bl_idname = "pegbar.frame_all"
    bl_label = "Insert / remove frame in all layers"
    bl_options = {"REGISTER", "UNDO"}
    delta: IntProperty(default=1)

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None

    def execute(self, context):
        cur = context.scene.frame_current
        for layer in _all_layers(context):
            nums = frame_numbers(layer)
            if self.delta > 0:
                shift_after(layer, cur, 1)
            else:
                if cur in nums and (cur + 1) in nums:
                    layer.frames.remove(cur)       # the drawing only lasted this frame
                    shift_after(layer, cur, -1)
                elif cur in nums or any(n < cur for n in nums):
                    shift_after(layer, cur, -1)
        return {"FINISHED"}


class PEGBAR_OT_move_drawing(bpy.types.Operator):
    """Move the current drawing one frame earlier or later, without touching the others"""
    bl_idname = "pegbar.move_drawing"
    bl_label = "Move drawing"
    bl_options = {"REGISTER", "UNDO"}
    delta: IntProperty(default=1)

    @classmethod
    def poll(cls, context):
        return active_layer(context) is not None

    def execute(self, context):
        layer = active_layer(context)
        src = drawing_frame_at(layer, context.scene.frame_current)
        if src is None:
            return {"CANCELLED"}
        dst = src + self.delta
        nums = frame_numbers(layer)
        if dst in nums or dst < context.scene.frame_start - 1000:
            return {"CANCELLED"}
        layer.frames.move(src, dst)
        context.scene.frame_set(dst)
        return {"FINISHED"}


# ---------------------------------------------------------------------------
# Shortcut presets
# ---------------------------------------------------------------------------

_keymaps = []

# (keymap name, operator, key, modifiers, properties)
KEY_PRESETS = {
    # Toon Boom Harmony defaults (docs.toonboom.com): F/G drawings, , . frames, H/J columns, +/- exposure
    "TOONBOOM": [
        ("Frames", "pegbar.jump", "F", {}, {"direction": "PREV"}),
        ("Frames", "pegbar.jump", "G", {}, {"direction": "NEXT"}),
        ("Frames", "screen.frame_offset", "COMMA", {}, {"delta": -1}),
        ("Frames", "screen.frame_offset", "PERIOD", {}, {"delta": 1}),
        ("Frames", "pegbar.layer_step", "H", {}, {"direction": -1}),
        ("Frames", "pegbar.layer_step", "J", {}, {"direction": 1}),
        ("Frames", "pegbar.hold", "NUMPAD_PLUS", {}, {"delta": 1}),
        ("Frames", "pegbar.hold", "NUMPAD_MINUS", {}, {"delta": -1}),
        ("Frames", "pegbar.hold", "EQUAL", {"shift": True}, {"delta": 1}),
        ("Frames", "pegbar.hold", "MINUS", {}, {"delta": -1}),
        ("Frames", "pegbar.duplicate_drawing", "D", {"alt": True, "shift": True}, {}),
        ("Grease Pencil Draw Mode", "pegbar.jump", "F", {}, {"direction": "PREV"}),
        ("Grease Pencil Draw Mode", "pegbar.jump", "G", {}, {"direction": "NEXT"}),
    ],
    # TVPaint: [ flips the canvas. Up/Down for drawings, +/- exposure, Ctrl+Up/Down layers.
    "TVPAINT": [
        ("Frames", "pegbar.jump", "UP_ARROW", {}, {"direction": "NEXT"}),
        ("Frames", "pegbar.jump", "DOWN_ARROW", {}, {"direction": "PREV"}),
        ("Frames", "pegbar.layer_step", "UP_ARROW", {"ctrl": True}, {"direction": -1}),
        ("Frames", "pegbar.layer_step", "DOWN_ARROW", {"ctrl": True}, {"direction": 1}),
        ("Frames", "pegbar.flip_view", "LEFT_BRACKET", {}, {}),
        ("Frames", "pegbar.hold", "NUMPAD_PLUS", {}, {"delta": 1}),
        ("Frames", "pegbar.hold", "NUMPAD_MINUS", {}, {"delta": -1}),
    ],
}
# Shortcuts every preset gets (none of them clash with Blender's drawing keys)
KEY_COMMON = [
    ("3D View", "pegbar.canvas_rotate_drag", "LEFTMOUSE", {"ctrl": True, "alt": True}, {}),
    ("Grease Pencil Draw Mode", "pegbar.canvas_rotate_drag", "LEFTMOUSE", {"ctrl": True, "alt": True}, {}),
    ("3D View", "pegbar.canvas_reset", "ZERO", {"ctrl": True, "alt": True}, {}),
    ("Grease Pencil Draw Mode", "pegbar.canvas_reset", "ZERO", {"ctrl": True, "alt": True}, {}),
    ("Frames", "pegbar.new_drawing", "N", {"alt": True}, {}),
    ("Frames", "pegbar.onion_toggle", "O", {"alt": True}, {}),
    ("Frames", "pegbar.flip", "SPACE", {"alt": True}, {}),
]


def unregister_keymaps():
    for km, kmi in _keymaps:
        try:
            km.keymap_items.remove(kmi)
        except Exception:
            pass
    _keymaps.clear()


def register_keymaps(style=None):
    unregister_keymaps()
    kc = bpy.context.window_manager.keyconfigs.addon
    if kc is None:
        return
    style = style or P().keymap_style
    items = list(KEY_COMMON) + KEY_PRESETS.get(style, [])
    for km_name, idname, key, mods, props in items:
        space = "VIEW_3D" if km_name == "3D View" else "EMPTY"
        km = kc.keymaps.new(name=km_name, space_type=space)
        kmi = km.keymap_items.new(idname, key, "PRESS", **mods)
        for k, v in props.items():
            setattr(kmi.properties, k, v)
        _keymaps.append((km, kmi))
    if style == "TOONBOOM":
        # F is Harmony's "previous drawing"; brush size moves to Alt+F
        try:
            src = bpy.context.window_manager.keyconfigs.default.keymaps["Grease Pencil Draw Mode"]
            for item in src.keymap_items:
                if item.type == "F" and not (item.shift or item.ctrl or item.alt):
                    km = kc.keymaps.new(name="Grease Pencil Draw Mode", space_type="EMPTY")
                    kmi = km.keymap_items.new(item.idname, "F", "PRESS", alt=True)
                    for k in item.properties.bl_rna.properties.keys():
                        if k != "rna_type":
                            try:
                                setattr(kmi.properties, k, getattr(item.properties, k))
                            except Exception:
                                pass
                    _keymaps.append((km, kmi))
                    break
        except Exception:
            pass


def _keymap_style_update(self, context):
    register_keymaps(self.keymap_style)


# ---------------------------------------------------------------------------
# Pegbar 2D workspace: one click to a clean 2D animation screen
# ---------------------------------------------------------------------------

WORKSPACE_NAME = "Pegbar 2D"


def _template_blend():
    base = bpy.utils.resource_path("LOCAL")
    for sub in ("bl_app_templates_system",):
        p = os.path.join(base, "scripts", "startup", sub, "2D_Animation", "startup.blend")
        if os.path.isfile(p):
            return p
    return None


def clean_3d_view(space, clean=True, sidebar=True):
    """Hide everything that makes the viewport look like a 3D program."""
    ov = space.overlay
    for attr in ("show_floor", "show_axis_x", "show_axis_y", "show_axis_z",
                 "show_cursor", "show_object_origins", "show_extras"):
        if hasattr(ov, attr):
            setattr(ov, attr, not clean)
    space.show_gizmo_navigate = not clean
    for attr in ("show_object_viewport_mesh", "show_object_viewport_light"):
        if hasattr(space, attr):
            setattr(space, attr, not clean)
    space.show_region_ui = sidebar or not clean
    space.show_region_toolbar = True


def _set_tab(area, tab="Pegbar"):
    for region in area.regions:
        if region.type == "UI":
            try:
                region.active_panel_category = tab
            except Exception:
                pass


def configure_pegbar_screen(screen, scene):
    configure_dock(screen)
    docked = False      # the Pegbar sidebar stays open next to the canvas, as the easy guide
    cam = scene.camera
    if cam is not None and cam.type == "CAMERA":
        cam.data.show_passepartout = True
        cam.data.passepartout_alpha = 0.85
    for area in screen.areas:
        space = area.spaces.active
        if area.type == "VIEW_3D":
            clean_3d_view(space, True, sidebar=not docked)
            try:
                sh = space.shading
                sh.type = "SOLID"
                sh.light = "FLAT"
                sh.color_type = "TEXTURE"       # Grease Pencil keeps its colors; imported art shows its images
                sh.show_object_outline = False
                sh.background_type = "VIEWPORT"
                sh.background_color = (0.94, 0.94, 0.93)     # paper
            except (AttributeError, TypeError):
                pass
            if scene.camera is not None:
                space.region_3d.view_perspective = "CAMERA"
            _set_tab(area)
        elif area.type == "DOPESHEET_EDITOR":
            if space.mode == "TIMELINE":
                continue
            space.ui_mode = "GPENCIL"
            space.show_region_ui = True
            _set_tab(area)
        area.tag_redraw()


class PEGBAR_OT_workspace(bpy.types.Operator):
    """Open a clean 2D animation workspace: camera view, no 3D grid or gizmos, Pegbar panels open, dope sheet with the X-sheet"""
    bl_idname = "pegbar.workspace"
    bl_label = "Open Pegbar 2D workspace"

    def execute(self, context):
        ws = bpy.data.workspaces.get(WORKSPACE_NAME)
        if ws is None:
            path = _template_blend()
            before = set(bpy.data.workspaces.keys())
            try:
                if path:
                    bpy.ops.workspace.append_activate(idname="2D Animation", filepath=path)
                else:
                    bpy.ops.workspace.duplicate()
            except Exception as e:
                self.report({"ERROR"}, str(e))
                return {"CANCELLED"}
            new = [n for n in bpy.data.workspaces.keys() if n not in before]
            ws = bpy.data.workspaces[new[0]] if new else context.window.workspace
            ws.name = WORKSPACE_NAME
        context.window.workspace = ws
        scene = context.scene
        if active_gp(context) is None:
            gp_obs = [o for o in scene.objects if o.type == "GREASEPENCIL"]
            if gp_obs:
                for o in context.view_layer.objects:
                    o.select_set(False)
                gp_obs[0].select_set(True)
                context.view_layer.objects.active = gp_obs[0]
            else:
                bpy.ops.pegbar.setup_scene("EXEC_DEFAULT")
        for screen in ws.screens:
            configure_pegbar_screen(screen, scene)
        # mode change needs the new screen to be live, so do it right after this operator
        def _enter_draw():
            try:
                ctx = bpy.context
                if active_gp(ctx) is not None and ctx.mode != "PAINT_GREASE_PENCIL":
                    win = ctx.window_manager.windows[0]
                    area = next(a for a in win.screen.areas if a.type == "VIEW_3D")
                    with ctx.temp_override(window=win, area=area):
                        bpy.ops.object.mode_set(mode="PAINT_GREASE_PENCIL")
                for screen in bpy.data.workspaces[WORKSPACE_NAME].screens:
                    configure_pegbar_screen(screen, ctx.scene)
            except Exception:
                pass
            return None
        bpy.app.timers.register(_enter_draw, first_interval=0.2)
        return {"FINISHED"}


class PEGBAR_OT_clean_view(bpy.types.Operator):
    """Show or hide the 3D grid, axes, 3D cursor and navigation gizmos in this viewport"""
    bl_idname = "pegbar.clean_view"
    bl_label = "Clean canvas"

    def execute(self, context):
        space = context.space_data
        if space is None or space.type != "VIEW_3D":
            return {"CANCELLED"}
        clean_3d_view(space, space.overlay.show_floor)
        return {"FINISHED"}


# ---------------------------------------------------------------------------
# Light table
# ---------------------------------------------------------------------------

LIGHT_LAYER = "Mesa de luz"
LIGHT_FRAME = -100000   # a key far before the scene, so the reference holds on every frame


def _light_layers():
    out = []
    for gp in bpy.data.grease_pencils:
        for lay in gp.layers:
            if lay.name == LIGHT_LAYER:
                out.append(lay)
    return out


class PEGBAR_OT_light_toggle(bpy.types.Operator):
    """Light table: fade every other layer and object so the drawing you are working on stands out"""
    bl_idname = "pegbar.light_toggle"
    bl_label = "Light table"

    def execute(self, context):
        pr = P()
        state = None
        for area in context.screen.areas if context.screen else []:
            if area.type == "VIEW_3D":
                ov = area.spaces.active.overlay
                if state is None:
                    state = not ov.use_gpencil_fade_layers
                ov.use_gpencil_fade_layers = state
                ov.use_gpencil_fade_objects = state
                ov.gpencil_fade_layer = pr.light_opacity
                ov.gpencil_fade_objects = pr.light_opacity
        return {"FINISHED"}


def _light_opacity_update(self, context):
    for win in context.window_manager.windows:
        for area in win.screen.areas:
            if area.type == "VIEW_3D":
                ov = area.spaces.active.overlay
                ov.gpencil_fade_layer = self.light_opacity
                ov.gpencil_fade_objects = self.light_opacity


class PEGBAR_OT_light_pin(LayerOperator, bpy.types.Operator):
    """Put a copy of the current drawing on the light table: it stays visible on every frame, tinted blue, and never shows up in renders"""
    bl_idname = "pegbar.light_pin"
    bl_label = "Pin to light table"

    def execute(self, context):
        ob = active_gp(context)
        src_layer = ob.data.layers.active
        src = drawing_frame_at(src_layer, context.scene.frame_current)
        if src is None or src_layer.name == LIGHT_LAYER:
            self.report({"WARNING"}, T("no_draw"))
            return {"CANCELLED"}
        gp = ob.data
        light = None
        for lay in gp.layers:
            if lay.name == LIGHT_LAYER:
                light = lay
        if light is None:
            light = gp.layers.new(LIGHT_LAYER)
            try:
                gp.layers.move_bottom(light)
            except Exception:
                pass
        light.lock = False
        fr = light.get_frame_at(LIGHT_FRAME) or light.frames.new(LIGHT_FRAME)
        for n in [f.frame_number for f in light.frames if f.frame_number != LIGHT_FRAME]:
            light.frames.remove(n)
        copy_drawing(src_layer.get_frame_at(src).drawing, fr.drawing)
        light.tint_color = (0.2, 0.45, 1.0)
        light.tint_factor = 0.8
        light.opacity = 0.35
        light.lock = True
        gp.layers.active = src_layer
        tag_redraw(context)
        return {"FINISHED"}


class PEGBAR_OT_light_clear(bpy.types.Operator):
    """Remove the drawing pinned on the light table"""
    bl_idname = "pegbar.light_clear"
    bl_label = "Clear light table"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None

    def execute(self, context):
        gp = active_gp(context).data
        for lay in list(gp.layers):
            if lay.name == LIGHT_LAYER:
                gp.layers.remove(lay)
        tag_redraw(context)
        return {"FINISHED"}


def _hide_for_render(scene):
    """Things that must never appear in a render: light table, flipped camera. Returns an undo list."""
    undo = []
    for lay in _light_layers():
        undo.append(("hide", lay, lay.hide))
        lay.hide = True
    cam = scene.camera
    if cam and cam.scale.x < 0:
        cam.scale.x = -cam.scale.x
        undo.append(("flip", cam, None))
    return undo


def _restore_after_render(undo):
    for kind, item, value in undo:
        try:
            if kind == "hide":
                item.hide = value
            elif kind == "flip":
                item.scale.x = -item.scale.x
        except ReferenceError:
            pass


# ---------------------------------------------------------------------------
# Export
# ---------------------------------------------------------------------------

def last_drawing_frame(scene):
    """Last frame worth exporting: the last drawing of any Grease Pencil object, plus its hold."""
    last = None
    for ob in scene.objects:
        if ob.type != "GREASEPENCIL":
            continue
        for lay in ob.data.layers:
            if lay.name == LIGHT_LAYER or lay.hide:
                continue
            nums = frame_numbers(lay)
            if not nums:
                continue
            hold = (nums[-1] - nums[-2]) if len(nums) > 1 else 1
            end = nums[-1] + hold - 1
            last = end if last is None else max(last, end)
    return last


class _RenderState:
    """Save and restore every render setting the export touches."""
    KEYS = ("filepath", "film_transparent", "use_file_extension")

    def __init__(self, scene):
        self.scene = scene
        r = scene.render
        self.vals = {k: getattr(r, k) for k in self.KEYS}
        im = r.image_settings
        self.im = {k: getattr(im, k) for k in ("media_type", "file_format", "color_mode") if hasattr(im, k)}
        ff = r.ffmpeg
        self.ff = {k: getattr(ff, k) for k in ("format", "codec", "constant_rate_factor")}
        self.frames = (scene.frame_start, scene.frame_end, scene.frame_current)

    def restore(self):
        r = self.scene.render
        im = r.image_settings
        for k, v in self.im.items():
            try:
                setattr(im, k, v)
            except Exception:
                pass
        for k, v in self.ff.items():
            try:
                setattr(r.ffmpeg, k, v)
            except Exception:
                pass
        for k, v in self.vals.items():
            setattr(r, k, v)
        self.scene.frame_start, self.scene.frame_end = self.frames[0], self.frames[1]
        self.scene.frame_set(self.frames[2])


def _set_png(scene, transparent):
    im = scene.render.image_settings
    if hasattr(im, "media_type"):
        im.media_type = "IMAGE"
    im.file_format = "PNG"
    im.color_mode = "RGBA" if transparent else "RGB"
    scene.render.film_transparent = transparent


def _render_still(context, fast):
    if fast:
        bpy.ops.render.opengl(write_still=True, view_context=True)
    else:
        bpy.ops.render.render(write_still=True)


def _render_anim(context, fast):
    if fast:
        bpy.ops.render.opengl(animation=True, view_context=True)
    else:
        bpy.ops.render.render(animation=True)


def _load_rgb(path, width):
    import numpy as np
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size
    if width and w > width:
        img.scale(width, max(1, round(h * width / w)))
        w, h = img.size
    px = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    px = px.reshape(h, w, 4)
    rgb = px[..., :3] * px[..., 3:4] + (1.0 - px[..., 3:4])   # transparent -> white
    return (np.flipud(np.clip(rgb, 0, 1)) * 255).astype(np.uint8)


class PEGBAR_OT_export(bpy.types.Operator):
    """Export the animation: PNG sequence, MP4 video, animated GIF, or only the drawings as PNG (to take to Photoshop)"""
    bl_idname = "pegbar.export"
    bl_label = "Export animation"

    def execute(self, context):
        import tempfile, shutil
        pr = P()
        scene = context.scene
        folder = bpy.path.abspath(pr.export_dir or "//pegbar_export") if (pr.export_dir or bpy.data.filepath) \
            else os.path.join(os.path.expanduser("~"), "Pegbar export")
        os.makedirs(folder, exist_ok=True)
        name = bpy.path.clean_name(bpy.path.display_name_from_filepath(bpy.data.filepath) or scene.name)
        state = _RenderState(scene)
        undo = _hide_for_render(scene)
        fmt = pr.export_format
        try:
            if pr.export_until_last:
                last = last_drawing_frame(scene)
                if last is not None and last >= scene.frame_start:
                    scene.frame_end = last
            scene.render.use_file_extension = True
            if fmt == "PNG":
                _set_png(scene, pr.export_transparent)
                scene.render.filepath = os.path.join(folder, name + "_")
                _render_anim(context, pr.export_fast)
                result = folder
            elif fmt == "MP4":
                im = scene.render.image_settings
                if hasattr(im, "media_type"):
                    im.media_type = "VIDEO"
                im.file_format = "FFMPEG"
                ff = scene.render.ffmpeg
                ff.format, ff.codec, ff.constant_rate_factor = "MPEG4", "H264", "HIGH"
                scene.render.film_transparent = False
                scene.render.filepath = os.path.join(folder, name + "_")
                _render_anim(context, pr.export_fast)
                result = folder
            elif fmt == "DRAWINGS":
                ob = active_gp(context)
                if ob is None or ob.data.layers.active is None:
                    raise RuntimeError(T("no_layer"))
                _set_png(scene, True)
                for i, f in enumerate(frame_numbers(ob.data.layers.active)):
                    if f == LIGHT_FRAME:
                        continue
                    scene.frame_set(f)
                    scene.render.filepath = os.path.join(folder, f"{name}_desenho_{i + 1:03d}.png")
                    _render_still(context, pr.export_fast)
                result = folder
            else:  # GIF
                from . import gif
                tmp = tempfile.mkdtemp(prefix="pegbar_gif_")
                _set_png(scene, False)
                scene.render.filepath = os.path.join(tmp, "f_")
                _render_anim(context, pr.export_fast)
                files = sorted(os.path.join(tmp, f) for f in os.listdir(tmp) if f.endswith(".png"))
                frames = [_load_rgb(f, pr.gif_width) for f in files]
                if not frames:
                    raise RuntimeError("no frames")
                frames, delays = gif.merge_holds(frames, scene.render.fps / scene.render.fps_base)
                result = os.path.join(folder, name + ".gif")
                gif.write_gif(result, frames, delays)
                shutil.rmtree(tmp, ignore_errors=True)
        except Exception as e:
            self.report({"ERROR"}, str(e))
            return {"CANCELLED"}
        finally:
            _restore_after_render(undo)
            state.restore()
        self.report({"INFO"}, f"{T('exp_done')} {result}")
        try:
            bpy.ops.wm.path_open(filepath=folder)
        except Exception:
            pass
        return {"FINISHED"}

# ---------------------------------------------------------------------------
# Bridge: send the animation to Photoshop (Pegbar), Krita, Clip Studio or any program
# that reads image sequences, and bring finished art back on the camera.
# ---------------------------------------------------------------------------

KEY_MARK = {"KEYFRAME": "K", "EXTREME": "B", "BREAKDOWN": "I"}
SEQ_EXT = (".png", ".jpg", ".jpeg", ".tif", ".tiff", ".webp", ".exr", ".tga", ".bmp")


def _export_folder(scene):
    pr = P()
    if pr.export_dir or bpy.data.filepath:
        return bpy.path.abspath(pr.export_dir or "//pegbar_export")
    return os.path.join(os.path.expanduser("~"), "Pegbar export")


def _layer_timing(layer, scene, last):
    """[(start frame, hold, keyframe type, frame to render or None for an empty gap)] for the scene range."""
    s = scene.frame_start
    nums = [n for n in frame_numbers(layer) if n <= last]
    out = []
    if not nums or nums[0] > s:
        first = nums[0] if nums else last + 1
        out.append((s, first - s, "KEYFRAME", None))
    for i, n in enumerate(nums):
        nxt = nums[i + 1] if i + 1 < len(nums) else last + 1
        if nxt <= s:
            continue
        start = max(n, s)
        out.append((start, nxt - start, layer.get_frame_at(n).keyframe_type, n))
    return out


def _load_rgba(path):
    import numpy as np
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size
    px = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    px = np.flipud(px.reshape(h, w, 4))
    return (np.clip(px, 0.0, 1.0) * 255 + 0.5).astype(np.uint8)


def _render_layers(context, ob, layers, tmp, fast):
    """Render every drawing of each layer alone, on a transparent background.
    Returns {layer name: {frame: png path}}."""
    scene = context.scene
    hidden = {l.name: l.hide for l in ob.data.layers}
    others = [(o, o.hide_viewport, o.hide_render) for o in scene.objects
              if o is not ob and o.type not in {"CAMERA"}]
    v3d_area = next((a for a in context.window.screen.areas if a.type == "VIEW_3D"), None) if context.window else None
    result = {}
    try:
        for o, _v, _r in others:
            o.hide_viewport = True
            o.hide_render = True
        for lay in layers:
            for l in ob.data.layers:
                l.hide = (l != lay)
            result[lay.name] = {}
            for i, n in enumerate(frame_numbers(lay)):
                if n > scene.frame_end:
                    break
                scene.frame_set(n)
                path = os.path.join(tmp, f"{len(result)}_{i:04d}.png")
                scene.render.filepath = path
                if fast and v3d_area is not None:
                    region = next((r for r in v3d_area.regions if r.type == "WINDOW"), None)
                    with context.temp_override(area=v3d_area, region=region):
                        bpy.ops.render.opengl(write_still=True, view_context=True)
                elif fast:
                    bpy.ops.render.opengl(write_still=True)
                else:
                    bpy.ops.render.render(write_still=True)
                result[lay.name][n] = path
    finally:
        for l in ob.data.layers:
            l.hide = hidden.get(l.name, l.hide)
        for o, v, r in others:
            o.hide_viewport, o.hide_render = v, r
    return result


class PEGBAR_OT_bridge_export(bpy.types.Operator):
    """Send the animation to another program: a layered PSD for Pegbar in Photoshop, or image sequences for Krita, Clip Studio, TVPaint and video editors"""
    bl_idname = "pegbar.bridge_export"
    bl_label = "Send to another program"

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None

    def execute(self, context):
        import tempfile
        import shutil
        pr = P()
        scene = context.scene
        ob = active_gp(context)
        if pr.bridge_scope == "ACTIVE":
            layers = [ob.data.layers.active] if ob.data.layers.active else []
        else:
            layers = [l for l in ob.data.layers if l.name != LIGHT_LAYER and not l.hide]
        if not layers:
            self.report({"WARNING"}, T("no_layer"))
            return {"CANCELLED"}
        folder = _export_folder(scene)
        name = safe_filename(bpy.path.display_name_from_filepath(bpy.data.filepath) or scene.name, "pegbar")
        last = scene.frame_end
        if pr.export_until_last:
            ld = last_drawing_frame(scene)
            if ld is not None and ld >= scene.frame_start:
                last = min(last, ld)
        state = _RenderState(scene)
        undo = _hide_for_render(scene)
        tmp = tempfile.mkdtemp(prefix="pegbar_bridge_")
        try:
            _set_png(scene, True)
            scene.render.use_file_extension = True
            renders = _render_layers(context, ob, layers, tmp, pr.export_fast)
            r = scene.render
            w = int(r.resolution_x * r.resolution_percentage / 100)
            h = int(r.resolution_y * r.resolution_percentage / 100)
            if pr.bridge_target == "PSD":
                from . import psd
                items = [{"type": "layer", "name": T("br_paper"),
                          "rgba": _paper(w, h), "visible": True}]
                for lay in layers:          # bottom to top, like the Photoshop layer stack
                    items.append({"type": "group_start", "name": f"[ANIM] {lay.name}"})
                    for idx, (start, hold, ktype, n) in enumerate(_layer_timing(lay, scene, last)):
                        label = f"F{idx + 1:03d}" + (f" [x{hold}]" if hold > 1 else "")
                        mark = KEY_MARK.get(ktype, "") if n is not None else ""
                        if mark:
                            label += f" {{{mark}}}"
                        rgba = _load_rgba(renders[lay.name][n]) if n is not None and n in renders[lay.name] else None
                        if rgba is not None and rgba.shape[:2] != (h, w):
                            rgba = None
                        items.append({"type": "layer", "name": label, "rgba": rgba, "visible": idx == 0})
                    items.append({"type": "group_end"})
                os.makedirs(folder, exist_ok=True)
                result = os.path.join(folder, name + ".psd")
                psd.write_psd(result, w, h, items)
            else:
                base = os.path.join(folder, name + "_sequencias")
                os.makedirs(base, exist_ok=True)
                sheet = {}
                for lay in layers:
                    lname = safe_filename(lay.name, "camada")
                    out = os.path.join(base, lname)
                    os.makedirs(out, exist_ok=True)
                    for fn in os.listdir(out):
                        if fn.lower().endswith(".png"):
                            os.remove(os.path.join(out, fn))
                    timing = _layer_timing(lay, scene, last)
                    sheet[lay.name] = {}
                    for idx, (start, hold, ktype, n) in enumerate(timing):
                        src = renders[lay.name].get(n) if n is not None else None
                        rel = start - scene.frame_start + 1
                        sheet[lay.name][rel] = (idx + 1) if src else 0
                        if pr.bridge_target == "SEQ_FRAMES":
                            for k in range(hold):
                                dst = os.path.join(out, f"{lname}_{rel + k:04d}.png")
                                if src:
                                    shutil.copyfile(src, dst)
                                else:
                                    _blank_png(dst, w, h)
                        elif src:
                            shutil.copyfile(src, os.path.join(out, f"{lname}_{rel:04d}.png"))
                _write_xsheet(os.path.join(base, T("br_sheet_file") + ".csv"), sheet, last - scene.frame_start + 1)
                result = base
        except Exception as e:
            self.report({"ERROR"}, str(e))
            return {"CANCELLED"}
        finally:
            _restore_after_render(undo)
            state.restore()
            shutil.rmtree(tmp, ignore_errors=True)
        self.report({"INFO"}, f"{T('exp_done')} {result}")
        try:
            bpy.ops.wm.path_open(filepath=result if pr.bridge_open and pr.bridge_target == "PSD" else
                                 (result if os.path.isdir(result) else os.path.dirname(result)))
        except Exception:
            pass
        return {"FINISHED"}


def _paper(w, h):
    import numpy as np
    return np.full((h, w, 4), 255, dtype=np.uint8)


def _blank_png(path, w, h):
    img = bpy.data.images.new("pegbar_blank", w, h, alpha=True)
    img.pixels.foreach_set([0.0] * (w * h * 4))
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)


def _write_xsheet(path, sheet, length):
    """Exposure sheet: one row per frame, one column per layer, the drawing number where it changes."""
    names = list(sheet)
    with open(path, "w", encoding="utf-8-sig") as f:
        f.write(";".join(["Frame"] + names) + "\n")
        for fr in range(1, length + 1):
            cells = []
            for n in names:
                v = sheet[n].get(fr)
                cells.append("" if v is None else ("x" if v == 0 else str(v)))
            f.write(";".join([str(fr)] + cells) + "\n")


def _sequence_files(first_path):
    """Files of the numbered sequence the chosen file belongs to: [(number, path)]."""
    import re
    folder, fname = os.path.split(first_path)
    m = re.match(r"^(.*?)(\d+)(\.[^.]+)$", fname)
    if not m:
        return [(1, first_path)]
    prefix, ext = m.group(1), m.group(3).lower()
    pat = re.compile("^" + re.escape(prefix) + r"(\d+)" + re.escape(ext) + "$", re.IGNORECASE)
    found = []
    for fn in os.listdir(folder):
        mm = pat.match(fn)
        if mm:
            found.append((int(mm.group(1)), os.path.join(folder, fn)))
    return sorted(found)


class PEGBAR_OT_bridge_import(bpy.types.Operator):
    """Bring finished art back: an image sequence (from Photoshop, Krita, Clip Studio…) goes on a plane that fills the camera, on the right frames"""
    bl_idname = "pegbar.bridge_import"
    bl_label = "Bring back image sequence"
    bl_options = {"REGISTER", "UNDO"}

    filepath: bpy.props.StringProperty(subtype="FILE_PATH")
    filter_glob: bpy.props.StringProperty(default="*" + ";*".join(SEQ_EXT), options={"HIDDEN"})
    at_current: BoolProperty(name="Start at current frame", default=False)
    in_front: BoolProperty(name="In front of the drawings", default=True)

    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {"RUNNING_MODAL"}

    def execute(self, context):
        import shutil
        scene = context.scene
        files = _sequence_files(self.filepath)
        if not files:
            return {"CANCELLED"}
        nums = [n for n, _p in files]
        first_path = files[0][1]
        contiguous = nums == list(range(nums[0], nums[0] + len(nums)))
        if not contiguous:
            # holes (one image per drawing): make one file per frame, holding the previous image
            folder = os.path.join(os.path.dirname(first_path), "_pegbar_frames")
            os.makedirs(folder, exist_ok=True)
            ext = os.path.splitext(first_path)[1]
            bymap = dict(files)
            cur = None
            for k in range(nums[0], nums[-1] + 1):
                cur = bymap.get(k, cur)
                shutil.copyfile(cur, os.path.join(folder, f"f{k:05d}{ext}"))
            first_path = os.path.join(folder, f"f{nums[0]:05d}{ext}")
            nums = list(range(nums[0], nums[-1] + 1))
        img = bpy.data.images.load(first_path, check_existing=False)
        img.source = "SEQUENCE" if len(nums) > 1 else "FILE"
        win = _camera_frame(context, None)
        if win is None:
            self.report({"WARNING"}, T("br_nocam"))
            return {"CANCELLED"}
        x0, x1, z0, z1 = win
        y = -0.05 if self.in_front else 0.05
        name = os.path.splitext(os.path.basename(self.filepath))[0]
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [], [(0, 1, 2, 3)])
        uv = mesh.uv_layers.new()
        for loop, co in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))):
            loop.uv = co
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        tex.interpolation = "Linear"
        if len(nums) > 1:
            iu = tex.image_user
            iu.frame_duration = len(nums)
            iu.frame_start = scene.frame_current if self.at_current else scene.frame_start
            iu.frame_offset = nums[0] - 1
            iu.use_auto_refresh = True
        emit = nt.nodes.new("ShaderNodeEmission")
        clear = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(tex.outputs["Color"], emit.inputs["Color"])
        nt.links.new(tex.outputs["Alpha"], mix.inputs[0])
        nt.links.new(clear.outputs[0], mix.inputs[1])
        nt.links.new(emit.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
        try:
            mat.surface_render_method = "BLENDED"
        except AttributeError:
            pass
        mesh.materials.append(mat)
        plane = bpy.data.objects.new(name, mesh)
        scene.collection.objects.link(plane)
        plane.hide_select = True
        v3d = _view3d_space(context)
        if v3d is not None:
            v3d.shading.color_type = "TEXTURE"
            if hasattr(v3d, "show_object_viewport_mesh"):
                v3d.show_object_viewport_mesh = True
        self.report({"INFO"}, f"{len(nums)} {T('br_frames')}")
        tag_redraw(context)
        return {"FINISHED"}


# ---------------------------------------------------------------------------
# UI
# ---------------------------------------------------------------------------

class PegbarPanel:
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Pegbar"


class PEGBAR_PT_main(PegbarPanel, bpy.types.Panel):
    bl_label = "Pegbar"

    def draw(self, context):
        lay = self.layout
        ob = active_gp(context)
        row = lay.row(align=True)
        row.scale_y = 1.3
        ws_open = context.window.workspace.name == WORKSPACE_NAME
        row.operator("pegbar.workspace", text=T("workspace"), icon="WORKSPACE", depress=ws_open)
        if context.space_data and context.space_data.type == "VIEW_3D":
            row.operator("pegbar.clean_view", text="", icon="GRID",
                         depress=not context.space_data.overlay.show_floor)
        if ob is None:
            lay.label(text=T("no_gp"), icon="INFO")
            lay.operator("pegbar.setup_scene", text=T("setup"), icon="OUTLINER_OB_GREASEPENCIL")
            return
        layer = ob.data.layers.active
        if layer is None:
            lay.label(text=T("no_layer"), icon="INFO")
            return

        if context.scene.camera and context.scene.camera.scale.x < 0:
            box = lay.box()
            box.alert = True
            box.label(text=T("flipped"), icon="ERROR")

        if shifted_drawings(ob):
            box = lay.box()
            box.alert = True
            box.label(text=T("shift_on"), icon="ERROR")
            box.operator("pegbar.shift_reset", text=T("shift_reset"), icon="LOOP_BACK")

        lay.label(text=f"{T('layer')}: {layer.name}", icon="OUTLINER_DATA_GP_LAYER")

        # --- Timeline strip ------------------------------------------------
        cur = context.scene.frame_current
        nums = frame_numbers(layer)
        index = {n: i + 1 for i, n in enumerate(nums)}
        visible = drawing_frame_at(layer, cur)
        wm = context.window_manager
        cols = P().columns
        start = max(context.scene.frame_start, cur - cols // 2)
        thumb_win = None
        if P().thumbs and P().thumb_fit == "LAYER":
            thumb_win = layer_window(ob, layer)
        wm = context.window_manager
        box = lay.box()
        grid = box.grid_flow(row_major=True, columns=cols, even_columns=True, align=True)
        for f in range(start, start + cols * 2):
            cell = grid.column(align=True)
            if f in index:
                ktype = layer.get_frame_at(f).keyframe_type
                txt, icon = str(index[f]), KEY_ICONS.get(ktype, "KEYTYPE_KEYFRAME_VEC")
            elif nums and f > nums[0]:
                txt, icon = "·", "NONE"
            else:
                txt, icon = " ", "NONE"
            if P().thumbs:
                icon_id = thumbnail_icon(context, ob, layer, f, thumb_win) if f in index else 0
                if icon_id:
                    cell.template_icon(icon_value=icon_id, scale=P().thumb_scale)
                else:
                    sub = cell.column()
                    sub.scale_y = P().thumb_scale * 0.6
                    sub.label(text="—" if txt == "·" else "")
            op = cell.operator("pegbar.goto", text=txt, icon=icon, depress=(f == cur))
            op.frame = f
        row = box.row(align=True)
        row.operator("pegbar.jump", text="", icon="TRIA_LEFT").direction = "PREV"
        row.operator("screen.frame_offset", text="", icon="FRAME_PREV").delta = -1
        row.label(text=f"{cur}  ({T('drawing')} {index.get(visible, '–')})")
        row.operator("screen.frame_offset", text="", icon="FRAME_NEXT").delta = 1
        row.operator("pegbar.jump", text="", icon="TRIA_RIGHT").direction = "NEXT"
        row = box.row(align=True)
        row.prop(P(), "thumbs", text=T("thumbs"), icon="IMAGE_DATA")
        if P().thumbs:
            row.prop(P(), "thumb_fit", text="")
            row = box.row(align=True)
            row.prop(P(), "thumb_scale", text=T("size"))
            row.prop(P(), "columns", text=T("columns"))
        if prefs() is not None:
            box.prop(P(), "keymap_style", text=T("keymap"), icon="KEYINGSET")
        row = box.row(align=True)
        row.prop(P(), "dope_thumbs", text=T("dope_thumbs"), icon="ACTION")
        if P().dope_thumbs:
            row.prop(P(), "dope_height", text="")


class PEGBAR_PT_drawing(PegbarPanel, bpy.types.Panel):
    bl_label = "Drawing"
    bl_parent_id = "PEGBAR_PT_main"

    @classmethod
    def poll(cls, context):
        return active_layer(context) is not None

    def draw_header(self, context):
        self.layout.label(text=T("drawing"))

    def draw(self, context):
        col = self.layout.column(align=True)
        r = col.row(align=True)
        r.operator("pegbar.new_drawing", text=T("new"), icon="ADD")
        r.operator("pegbar.duplicate_drawing", text=T("duplicate"), icon="DUPLICATE")
        r = col.row(align=True)
        r.operator("pegbar.cut_drawing", text=T("cut"), icon="X")
        r.operator("pegbar.copy_drawing", text=T("copy"), icon="COPYDOWN")
        r.operator("pegbar.paste_drawing", text=T("paste"), icon="PASTEDOWN")
        col.operator("pegbar.delete_drawing", text=T("delete"), icon="TRASH")

        self.layout.label(text=T("labels"))
        grid = self.layout.grid_flow(columns=3, even_columns=True, align=True)
        for key in ("KEYFRAME", "EXTREME", "BREAKDOWN", "MOVING_HOLD", "JITTER"):
            grid.operator("pegbar.label", text=T(key), icon=KEY_ICONS[key]).label = key


class PEGBAR_PT_exposure(PegbarPanel, bpy.types.Panel):
    bl_label = "Exposure"
    bl_parent_id = "PEGBAR_PT_main"

    @classmethod
    def poll(cls, context):
        return active_layer(context) is not None

    def draw_header(self, context):
        self.layout.label(text=T("exposure"))

    def draw(self, context):
        wm = context.window_manager
        lay = self.layout
        row = lay.row(align=True)
        for n in (1, 2, 3, 4):
            op = row.operator("pegbar.exposure", text=f"{n}s")
            op.step, op.from_here = n, wm.pegbar_from_here
        lay.prop(wm, "pegbar_from_here", text=T("from_here"))
        row = lay.row(align=True)
        row.operator("pegbar.hold", text=T("hold_less"), icon="REMOVE").delta = -1
        row.operator("pegbar.hold", text=T("hold_more"), icon="ADD").delta = 1
        layer = active_layer(context)
        src = drawing_frame_at(layer, context.scene.frame_current)
        h = hold_of(layer, src) if src is not None else None
        row = lay.row(align=True)
        row.operator("pegbar.hold_set", text=f"{T('hold_len')}: {h if h else '-'}", icon="TIME")
        row.operator("pegbar.split_hold", text=T("split"), icon="MOD_EDGESPLIT")
        if prefs() is not None:
            row = lay.row(align=True)
            row.label(text=T("new_hold"))
            row.prop(P(), "new_hold", expand=True)
        row = lay.row(align=True)
        row.operator("pegbar.retime", text=T("retime"), icon="ARROW_LEFTRIGHT")
        row.operator("pegbar.timing_copy", text="", icon="COPYDOWN")
        row.operator("pegbar.timing_paste", text="", icon="PASTEDOWN")


class PEGBAR_PT_onion(PegbarPanel, bpy.types.Panel):
    bl_label = "Onion skin"
    bl_parent_id = "PEGBAR_PT_main"

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None

    def draw_header(self, context):
        self.layout.label(text=T("onion"))

    def draw(self, context):
        row = self.layout.row(align=True)
        row.operator("pegbar.onion", text=T("off")).preset = "OFF"
        for n in ("1", "2", "3"):
            row.operator("pegbar.onion", text=f"{n}|{n}").preset = n
        self.layout.operator("pegbar.onion", text=T("keys_only"),
                             icon="KEYTYPE_KEYFRAME_VEC").preset = "KEYS"
        gp = active_gp(context).data
        col = self.layout.column(align=True)
        col.prop(gp, "use_ghost_custom_colors", text=T("on_colors"))
        sub = col.row(align=True)
        sub.active = gp.use_ghost_custom_colors
        sub.prop(gp, "before_color", text=T("on_before"))
        sub.prop(gp, "after_color", text=T("on_after"))
        col = self.layout.column(align=True)
        col.prop(gp, "onion_factor", text=T("on_strength"), slider=True)
        col.prop(gp, "use_onion_fade", text=T("on_fade"))
        self.layout.operator("pegbar.onion_default", text=T("on_default"), icon="FILE_TICK")


class PEGBAR_PT_cycle(PegbarPanel, bpy.types.Panel):
    bl_label = "Cycle"
    bl_parent_id = "PEGBAR_PT_main"

    @classmethod
    def poll(cls, context):
        return active_layer(context) is not None

    def draw_header(self, context):
        self.layout.label(text=T("cycle"))

    def draw(self, context):
        wm = context.window_manager
        layer = active_layer(context)
        nums = frame_numbers(layer)
        lay = self.layout
        row = lay.row(align=True)
        start = wm.pegbar_cycle_start
        label = f"{T('drawing')} {nums.index(start) + 1}" if start in nums else "–"
        row.label(text=f"{T('cycle_start')}: {label}")
        row.operator("pegbar.cycle_mark", text=T("cycle_mark"), icon="TRACKING_BACKWARDS_SINGLE")
        row = lay.row(align=True)
        row.prop(P(), "cycle_repeats", text=T("repeats"))
        op = row.operator("pegbar.cycle", text=T("cycle_make"), icon="FILE_REFRESH")
        op.repeats, op.linked = P().cycle_repeats, P().cycle_linked
        lay.row(align=True).prop(P(), "cycle_mode", expand=True)
        lay.prop(P(), "cycle_linked", text=T("linked"))


class PEGBAR_PT_brushes(PegbarPanel, bpy.types.Panel):
    bl_label = "Brushes"
    bl_parent_id = "PEGBAR_PT_main"
    bl_options = {"DEFAULT_CLOSED"}

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None

    def draw_header(self, context):
        self.layout.label(text=T("brushes"))

    def draw(self, context):
        lay = self.layout
        row = lay.row(align=True)
        row.operator("pegbar.import_brushes", text=T("import_brushes"), icon="IMPORT")
        row.operator("pegbar.scan_brushes", text="", icon="FILE_REFRESH")
        active = context.tool_settings.gpencil_paint.brush if context.tool_settings.gpencil_paint else None
        col = lay.column(align=True)
        last_file = None
        for fn, name in _lib_cache:
            if fn != last_file:
                col.label(text=fn[len(LIB_PREFIX):-6], icon="ASSET_MANAGER")
                last_file = fn
            op = col.operator("pegbar.use_brush", text=name, icon="BRUSH_DATA",
                              depress=bool(active and active.name == name))
            op.file, op.name = fn, name
        if not _lib_cache:
            lay.label(text=T("no_brushes"), icon="INFO")

def draw_xsheet(layout, context):
    ob = active_gp(context)
    if ob is None:
        layout.label(text=T("no_gp"), icon="INFO")
        return
    pr = P()
    layers = list(ob.data.layers)[::-1]   # top layer first, like the X-sheet columns
    off = max(0, min(pr.xsheet_offset, max(0, len(layers) - pr.xsheet_cols)))
    shown = layers[off:off + pr.xsheet_cols]
    active = ob.data.layers.active
    cur = context.scene.frame_current
    rows = pr.xsheet_rows
    start = max(context.scene.frame_start, cur - rows // 3)
    info = []
    for lay in shown:
        nums = frame_numbers(lay)
        info.append((lay, nums, {n: i + 1 for i, n in enumerate(nums)}))
    grid = layout.grid_flow(row_major=True, columns=len(shown) + 1, even_columns=False, align=True)
    grid.label(text="#")
    for lay, _n, _i in info:
        op = grid.operator("pegbar.cell", text=lay.name[:8], depress=(lay == active),
                           icon="HIDE_ON" if lay.hide else "NONE")
        op.layer, op.frame = lay.name, cur
    for f in range(start, start + rows):
        op = grid.operator("pegbar.goto", text=str(f), depress=(f == cur), emboss=(f == cur))
        op.frame = f
        for lay, nums, index in info:
            if f in index:
                fr = lay.get_frame_at(f)
                empty = fr.drawing is None or len(fr.drawing.strokes) == 0
                txt = "×" if empty else str(index[f])
                icon = KEY_ICONS.get(fr.keyframe_type, "NONE")
            elif nums and nums[0] < f <= context.scene.frame_end:
                txt, icon = "│", "NONE"
            else:
                txt, icon = "", "NONE"
            op = grid.operator("pegbar.cell", text=txt, icon=icon,
                               depress=(f == cur and lay == active))
            op.layer, op.frame = lay.name, f
    row = layout.row(align=True)
    if len(layers) > pr.xsheet_cols:
        row.prop(pr, "xsheet_offset", text=T("layer"))
    row.prop(pr, "xsheet_rows", text=T("frame"))
    row = layout.row(align=True)
    row.operator("pegbar.frame_all", text=T("ins_frame"), icon="ADD").delta = 1
    row.operator("pegbar.frame_all", text=T("del_frame"), icon="REMOVE").delta = -1
    row = layout.row(align=True)
    row.operator("pegbar.move_drawing", text="", icon="TRIA_LEFT").delta = -1
    row.label(text=T("move_draw"))
    row.operator("pegbar.move_drawing", text="", icon="TRIA_RIGHT").delta = 1


class PEGBAR_PT_xsheet(PegbarPanel, bpy.types.Panel):
    bl_label = "X-sheet"
    bl_parent_id = "PEGBAR_PT_main"
    bl_options = {"DEFAULT_CLOSED"}

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None

    def draw_header(self, context):
        self.layout.label(text=T("xsheet"))

    def draw(self, context):
        draw_xsheet(self.layout, context)


class PEGBAR_PT_xsheet_dope(bpy.types.Panel):
    bl_space_type = "DOPESHEET_EDITOR"
    bl_region_type = "UI"
    bl_category = "Pegbar"
    bl_label = "X-sheet"

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None

    def draw_header(self, context):
        self.layout.label(text=T("xsheet"))

    def draw(self, context):
        draw_xsheet(self.layout, context)


class PEGBAR_PT_colors(PegbarPanel, bpy.types.Panel):
    bl_label = "Colors"
    bl_parent_id = "PEGBAR_PT_main"

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None

    def draw_header(self, context):
        self.layout.label(text=T("colors"))

    def draw(self, context):
        lay = self.layout
        ob = active_gp(context)
        row = lay.row(align=True)
        row.operator("pegbar.palette_import", text=T("pal_import"), icon="IMPORT")
        groups = palettes_of(ob)
        if not groups:
            row.operator("pegbar.swatch_add", text="", icon="ADD").palette = ""
            lay.label(text=T("pal_none"), icon="INFO")
        active_line = swatch_line(ob.active_material)
        cols = P().swatch_cols if prefs() is not None else 6
        for pname, lines in groups.items():
            head = lay.row(align=True)
            head.label(text=pname or T("colors"), icon="COLOR")
            head.operator("pegbar.swatch_add", text="", icon="ADD").palette = pname
            head.operator("pegbar.palette_save", text="", icon="FILE_TICK").palette = pname
            head.operator("pegbar.palette_export", text="", icon="EXPORT").palette = pname
            grid = lay.grid_flow(row_major=True, columns=cols, even_columns=True, even_rows=True, align=True)
            for m in lines:
                op = grid.operator("pegbar.swatch_use", text="", icon_value=swatch_icon(m),
                                   depress=(m == active_line))
                op.name = m.name
        if active_line is not None:
            box = lay.box()
            r = box.row(align=True)
            r.prop(active_line.grease_pencil, "color", text="")
            r.prop(active_line, '["pegbar_name"]', text="")
            brush = _active_brush(context)
            mode = T("pal_fill") if brush is not None and brush.gpencil_brush_type == "FILL" else T("pal_line")
            box.label(text=f"{mode} · {T('pal_hint')}", icon="INFO")
            if context.mode == "EDIT_GREASE_PENCIL":
                box.operator("pegbar.swatch_assign", text=T("pal_assign"), icon="BRUSH_DATA")
        if _pal_lib:
            head = lay.row(align=True)
            head.label(text=T("pal_lib"), icon="ASSET_MANAGER")
            head.operator("pegbar.palette_scan", text="", icon="FILE_REFRESH")
            col = lay.column(align=True)
            for name, path in _pal_lib:
                col.operator("pegbar.palette_load", text=name, icon="COLOR").path = path


class PEGBAR_PT_stroke(PegbarPanel, bpy.types.Panel):
    bl_label = "Stroke"
    bl_parent_id = "PEGBAR_PT_main"
    bl_options = {"DEFAULT_CLOSED"}

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None and prefs() is not None

    def draw_header(self, context):
        self.layout.label(text=T("stroke"))

    def draw(self, context):
        lay = self.layout
        pr = P()
        lay.label(text=T("stab"))
        lay.row(align=True).prop(pr, "stab_level", expand=True)
        lay.label(text=T("press"))
        lay.row(align=True).prop(pr, "press_curve", expand=True)
        brush = _active_brush(context)
        if brush is not None:
            col = lay.column(align=True)
            col.label(text=brush.name, icon="BRUSH_DATA")
            r = col.row(align=True)
            r.prop(brush, "use_pressure_size", text=T("press_size"), toggle=True)
            r.prop(brush, "use_pressure_strength", text=T("press_strength"), toggle=True)
            if brush.use_smooth_stroke:
                col.prop(brush, "smooth_stroke_radius", text=T("stab_radius"))
        lay.operator("pegbar.stroke_all", text=T("stroke_all"), icon="BRUSHES_ALL")
        lay.prop(pr, "stroke_auto", text=T("stroke_auto"))


class PEGBAR_PT_audio(PegbarPanel, bpy.types.Panel):
    bl_label = "Audio"
    bl_parent_id = "PEGBAR_PT_main"
    bl_options = {"DEFAULT_CLOSED"}

    def draw_header(self, context):
        self.layout.label(text=T("audio"))

    def draw(self, context):
        lay = self.layout
        scene = context.scene
        lay.operator("pegbar.audio_import", text=T("audio_import"), icon="SOUND")
        strips = sound_strips(scene)
        col = lay.column(align=True)
        for s in strips:
            r = col.row(align=True)
            r.prop(s, "mute", text="", icon="HIDE_ON" if s.mute else "HIDE_OFF", emboss=False)
            r.label(text=s.name)
            r.prop(s, "volume", text="")
            r.operator("pegbar.audio_remove", text="", icon="X").name = s.name
        r = lay.row(align=True)
        r.prop(scene, "use_audio_scrub", text=T("audio_scrub"), toggle=True, icon="PLAY_SOUND")
        if prefs() is not None:
            r.prop(P(), "audio_wave", text=T("audio_wave"), toggle=True, icon="RNDCURVE")


def _lib_cell(layout, context, ob, layer, name, frame, win, current):
    cell = layout.column(align=True)
    icon = thumbnail_icon(context, ob, layer, frame, win)
    if icon:
        cell.template_icon(icon_value=icon, scale=2.6)
    r = cell.row(align=True)
    r.operator("pegbar.lib_place", text=name, depress=current).name = name
    op = r.operator("pegbar.lib_rename", text="", icon="GREASEPENCIL")
    op.name = name
    r.operator("pegbar.lib_remove", text="", icon="X").name = name


def _current_lib_frame(ob, layer, scene):
    fr = layer.get_frame_at(scene.frame_current)
    if fr is None or fr.drawing is None:
        return None
    for name, f in lib_get(ob, layer).items():
        lf = layer.get_frame_at(f)
        if lf is not None and lf.drawing == fr.drawing:
            return f
    return None


class PEGBAR_PT_library(PegbarPanel, bpy.types.Panel):
    bl_label = "Library"
    bl_parent_id = "PEGBAR_PT_main"
    bl_options = {"DEFAULT_CLOSED"}

    @classmethod
    def poll(cls, context):
        return active_layer(context) is not None

    def draw_header(self, context):
        self.layout.label(text=T("lib"))

    def draw(self, context):
        lay = self.layout
        ob, layer = active_gp(context), active_layer(context)
        lay.label(text=f"{T('layer')}: {layer.name}", icon="OUTLINER_DATA_GP_LAYER")
        lay.operator("pegbar.lib_store", text=T("lib_store"), icon="ADD")
        entries = [(n, f) for n, f in lib_sorted(lib_get(ob, layer)) if n not in PHONEMES]
        if not entries:
            lay.label(text=T("lib_hint"), icon="INFO")
            return
        win = layer_window(ob, layer)
        cur = _current_lib_frame(ob, layer, context.scene)
        grid = lay.grid_flow(row_major=True, columns=2, even_columns=True, align=False)
        for name, f in entries:
            _lib_cell(grid, context, ob, layer, name, f, win, f == cur)


class PEGBAR_PT_lipsync(PegbarPanel, bpy.types.Panel):
    bl_label = "Lip-sync"
    bl_parent_id = "PEGBAR_PT_main"
    bl_options = {"DEFAULT_CLOSED"}

    @classmethod
    def poll(cls, context):
        return active_layer(context) is not None

    def draw_header(self, context):
        self.layout.label(text=T("lip"))

    def draw(self, context):
        lay = self.layout
        ob, layer = active_gp(context), active_layer(context)
        lay.label(text=f"{T('lip_layer')}: {layer.name}", icon="OUTLINER_DATA_GP_LAYER")
        entries = lib_get(ob, layer)
        win = layer_window(ob, layer)
        cur = _current_lib_frame(ob, layer, context.scene)
        grid = lay.grid_flow(row_major=True, columns=3, even_columns=True, align=False)
        for ph in PHONEMES:
            cell = grid.column(align=True)
            f = entries.get(ph)
            if f is not None:
                icon = thumbnail_icon(context, ob, layer, f, win)
                if icon:
                    cell.template_icon(icon_value=icon, scale=2.0)
                r = cell.row(align=True)
                r.operator("pegbar.lib_place", text=ph, depress=(f == cur)).name = ph
                op = r.operator("pegbar.lib_store", text="", icon="FILE_REFRESH")
                op.name, op.ask = ph, False
            else:
                op = cell.operator("pegbar.lib_store", text=f"{ph} +", icon="ADD")
                op.name, op.ask = ph, False
            cell.label(text=T("ph_" + ph))
        lay.separator()
        if prefs() is not None:
            r = lay.row(align=True)
            r.prop(P(), "lip_step", text=T("lip_step"))
            r.prop(P(), "lip_sensitivity", text=T("lip_sens"))
        r = lay.row()
        r.scale_y = 1.3
        r.operator("pegbar.lipsync_volume", text=T("lip_volume"), icon="SOUND")
        lay.operator("pegbar.lipsync_file", text=T("lip_file"), icon="IMPORT")
        lay.label(text=T("lip_tip"), icon="INFO")


class PEGBAR_PT_canvas(PegbarPanel, bpy.types.Panel):
    bl_label = "Canvas"
    bl_parent_id = "PEGBAR_PT_main"
    bl_options = {"DEFAULT_CLOSED"}

    def draw_header(self, context):
        self.layout.label(text=T("canvas"))

    def draw(self, context):
        lay = self.layout
        wm = context.window_manager
        lay.label(text=f"{T('canvas_turn')}: {round(math.degrees(wm.pegbar_canvas_angle)) % 360}°")
        r = lay.row(align=True)
        r.operator("pegbar.canvas_rotate", text="", icon="LOOP_BACK").degrees = 15.0
        r.operator("pegbar.canvas_reset", text=T("canvas_reset"), icon="CAMERA_DATA")
        r.operator("pegbar.canvas_rotate", text="", icon="LOOP_FORWARDS").degrees = -15.0
        lay.label(text=T("canvas_hint"), icon="MOUSE_LMB_DRAG")
        if prefs() is not None:
            pr = P()
            r = lay.row(align=True)
            r.prop(pr, "field_chart", text=T("field"), toggle=True, icon="MESH_GRID")
            r.prop(pr, "field_opacity", text="")
            lay.separator()
            lay.label(text=T("format"), icon="IMAGE_PLANE")
            grid = lay.grid_flow(columns=3, even_columns=True, align=True)
            for k, (key, w, h) in FORMATS.items():
                grid.operator("pegbar.format", text=T(key), depress=(context.scene.render.resolution_x == w
                              and context.scene.render.resolution_y == h)).preset = k
            cam = context.scene.camera
            grid.operator("pegbar.safe_areas", text=T("safe"), icon="SELECT_SET",
                          depress=bool(cam and cam.type == "CAMERA" and cam.data.show_safe_areas))
            lay.separator()
            lay.label(text=T("pivot"), icon="PIVOT_CURSOR")
            grid = lay.grid_flow(columns=3, even_columns=True, align=True)
            icons = {"C": "DOT"}
            for pt in PIVOT_POINTS:
                grid.operator("pegbar.pivot", text="", icon=icons.get(pt, "DECORATE")).point = pt
            lay.operator("pegbar.pivot_clear", text=T("pivot_center"), icon="PIVOT_BOUNDBOX")
            lay.separator()
            lay.label(text=T("sym"), icon="MOD_MIRROR")
            ob = active_gp(context)
            mod = ob.modifiers.get(SYM_NAME) if ob else None
            r = lay.row(align=True)
            r.operator("pegbar.symmetry", text=T("sym_x"), depress=bool(mod and mod.use_axis_x)).axis = "X"
            r.operator("pegbar.symmetry", text=T("sym_z"), depress=bool(mod and mod.use_axis_z)).axis = "Z"
            r.operator("pegbar.symmetry_apply", text=T("sym_apply"), icon="CHECKMARK")
            lay.separator()
            lay.label(text=T("lt"), icon="RENDERLAYERS")
            r = lay.row(align=True)
            r.prop(pr, "layer_template", text="")
            r.operator("pegbar.layer_template", text="", icon="ADD")
            lay.operator("pegbar.layer_template_save", text=T("lt_save"), icon="FILE_TICK")


class PEGBAR_PT_settings(PegbarPanel, bpy.types.Panel):
    bl_label = "Settings"
    bl_parent_id = "PEGBAR_PT_main"
    bl_options = {"DEFAULT_CLOSED"}

    @classmethod
    def poll(cls, context):
        return prefs() is not None

    def draw_header(self, context):
        self.layout.label(text=T("settings"))

    def draw(self, context):
        lay = self.layout
        pr = P()
        lay.prop(pr, "language", text="")
        lay.prop(pr, "keymap_style", text="")
        lay.prop(pr, "auto_workspace", text=T("auto_ws"))
        lay.prop(pr, "dock_panels", text=T("dock_opt"))
        lay.separator()
        lay.operator("pegbar.save_startup", text=T("startup_save"), icon="HOME")
        lay.operator("pegbar.restore_startup", text=T("startup_restore"), icon="LOOP_BACK")
        lay.label(text=T("startup_hint"), icon="INFO")
        lay.separator()
        lay.label(text=T("cfg"), icon="COMMUNITY")
        row = lay.row(align=True)
        row.operator("pegbar.settings_save", text=T("cfg_save"), icon="EXPORT")
        row.operator("pegbar.settings_load", text=T("cfg_load"), icon="IMPORT")
        lay.label(text=T("cfg_hint"), icon="INFO")


COFFEE_URL = "https://buymeacoffee.com/studiocoffeecat"


def wrap_text(text, width):
    import textwrap
    return textwrap.wrap(text, width) or [""]


class PEGBAR_PT_support(PegbarPanel, bpy.types.Panel):
    bl_label = "Support Pegbar"
    bl_parent_id = "PEGBAR_PT_main"
    bl_options = {"DEFAULT_CLOSED"}

    @classmethod
    def poll(cls, context):
        return prefs() is not None

    def draw_header(self, context):
        self.layout.label(text=T("support"), icon="FUND")

    def draw(self, context):
        col = self.layout.column(align=True)
        for chunk in wrap_text(T("support_msg"), 38):
            col.label(text=chunk)
        self.layout.operator("wm.url_open", text=T("support_btn")).url = COFFEE_URL


class PEGBAR_PT_timing(PegbarPanel, bpy.types.Panel):
    bl_label = "Inbetweens"
    bl_parent_id = "PEGBAR_PT_main"
    bl_options = {"DEFAULT_CLOSED"}

    @classmethod
    def poll(cls, context):
        return active_layer(context) is not None and prefs() is not None

    def draw_header(self, context):
        self.layout.label(text=T("tc"))

    def draw(self, context):
        lay = self.layout
        pr = P()
        lay.label(text=T("tween"), icon="IPO_EASE_IN_OUT")
        row = lay.row(align=True)
        row.prop(pr, "tween_factor", text=T("tween_favor"), slider=True)
        row.operator("pegbar.tween", text=T("tween_go"), icon="ADD")
        lay.separator()
        lay.label(text=T("tc_chart"), icon="SEQ_LUMA_WAVEFORM")
        r = lay.row(align=True)
        r.prop(pr, "tc_show", text=T("tc_show"), toggle=True, icon="HIDE_OFF" if pr.tc_show else "HIDE_ON")
        r.prop(pr, "tc_count", text=T("tc_count"))
        lay.prop(pr, "tc_ease", text="")
        r = lay.row()
        r.scale_y = 1.2
        r.operator("pegbar.timing_chart", text=T("tc_go"), icon="KEYTYPE_BREAKDOWN_VEC")
        lay.label(text=T("tc_hint"), icon="INFO")


class PEGBAR_PT_bridge(PegbarPanel, bpy.types.Panel):
    bl_label = "Bridge"
    bl_parent_id = "PEGBAR_PT_main"
    bl_options = {"DEFAULT_CLOSED"}

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None and prefs() is not None

    def draw_header(self, context):
        self.layout.label(text=T("br"))

    def draw(self, context):
        lay = self.layout
        pr = P()
        lay.prop(pr, "bridge_target", text="")
        lay.row(align=True).prop(pr, "bridge_scope", expand=True)
        if pr.bridge_target == "PSD":
            lay.prop(pr, "bridge_open", text=T("br_open"))
        col = lay.column(align=True)
        for line in T("br_hint_" + pr.bridge_target).split("|"):
            col.label(text=line)
        r = lay.row()
        r.scale_y = 1.3
        r.operator("pegbar.bridge_export", text=T("br_send"), icon="EXPORT")
        lay.separator()
        lay.label(text=T("br_back"), icon="IMPORT")
        lay.operator("pegbar.bridge_import", text=T("br_import"), icon="IMAGE_DATA")


class PEGBAR_PT_light(PegbarPanel, bpy.types.Panel):
    bl_label = "Light table"
    bl_parent_id = "PEGBAR_PT_main"

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None

    def draw_header(self, context):
        self.layout.label(text=T("light"))

    def draw(self, context):
        lay = self.layout
        on = False
        v3d = _view3d_space(context)
        if v3d is not None:
            on = v3d.overlay.use_gpencil_fade_layers
        row = lay.row(align=True)
        row.operator("pegbar.light_toggle", text=T("light_on"), icon="LIGHT_SUN", depress=on)
        if prefs() is not None:
            row.prop(P(), "light_opacity", text="")
        row = lay.row(align=True)
        row.operator("pegbar.light_pin", text=T("light_pin"), icon="PINNED")
        row.operator("pegbar.light_clear", text=T("light_clear"), icon="X")


class PEGBAR_PT_export(PegbarPanel, bpy.types.Panel):
    bl_label = "Export"
    bl_parent_id = "PEGBAR_PT_main"

    def draw_header(self, context):
        self.layout.label(text=T("export"))

    def draw(self, context):
        lay = self.layout
        if prefs() is None:
            return
        pr = P()
        lay.prop(pr, "export_format", text="")
        lay.prop(pr, "export_dir", text=T("exp_folder"))
        col = lay.column(align=True)
        if pr.export_format in {"PNG", "DRAWINGS"}:
            if pr.export_format == "PNG":
                col.prop(pr, "export_transparent", text=T("exp_transp"))
        if pr.export_format == "GIF":
            col.prop(pr, "gif_width", text=T("gif_width"))
        col.prop(pr, "export_fast", text=T("exp_fast"))
        if pr.export_format != "DRAWINGS":
            col.prop(pr, "export_until_last", text=T("exp_last"))
        row = lay.row()
        row.scale_y = 1.4
        row.operator("pegbar.export", text=T("exp_go"), icon="EXPORT")


class PEGBAR_PT_flipping(PegbarPanel, bpy.types.Panel):
    bl_label = "Flipping"
    bl_parent_id = "PEGBAR_PT_main"

    @classmethod
    def poll(cls, context):
        return active_layer(context) is not None

    def draw_header(self, context):
        self.layout.label(text=T("flipping"))

    def draw(self, context):
        wm = context.window_manager
        lay = self.layout
        row = lay.row(align=True)
        op = row.operator("pegbar.flip", text=T("flip_around"), icon="PLAY")
        op.mode, op.around, op.fps = "AROUND", P().flip_around, P().flip_fps
        op = row.operator("pegbar.flip", text=T("flip_keys"), icon="KEYTYPE_KEYFRAME_VEC")
        op.mode, op.around, op.fps = "KEYS", P().flip_around, P().flip_fps
        row = lay.row(align=True)
        row.prop(P(), "flip_around", text=T("drawings"))
        row.prop(P(), "flip_fps", text=T("speed"))
        lay.operator("pegbar.pose_test", text=T("pose_test"), icon="KEYTYPE_EXTREME_VEC")
        if prefs() is not None:
            row = lay.row(align=True)
            row.label(text=T("play_mode"))
            row.prop(P(), "play_mode", expand=True)


class PEGBAR_PT_shift(PegbarPanel, bpy.types.Panel):
    bl_label = "Shift and Trace"
    bl_parent_id = "PEGBAR_PT_main"

    @classmethod
    def poll(cls, context):
        return active_layer(context) is not None

    def draw_header(self, context):
        self.layout.label(text=T("shift"))

    def draw(self, context):
        lay = self.layout
        row = lay.row(align=True)
        row.operator("pegbar.shift_trace", text=T("shift_prev"), icon="BACK").target = "PREV"
        row.operator("pegbar.shift_trace", text=T("shift_next"), icon="FORWARD").target = "NEXT"
        lay.operator("pegbar.shift_reset", text=T("shift_reset"), icon="LOOP_BACK")


class PEGBAR_PT_peg(PegbarPanel, bpy.types.Panel):
    bl_label = "Layer pegbar"
    bl_parent_id = "PEGBAR_PT_main"
    bl_options = {"DEFAULT_CLOSED"}

    @classmethod
    def poll(cls, context):
        return active_layer(context) is not None

    def draw_header(self, context):
        self.layout.label(text=T("pegbar"))

    def draw(self, context):
        layer = active_layer(context)
        col = self.layout.column(align=True)
        col.prop(layer, "translation", index=0, text="X")
        col.prop(layer, "translation", index=2, text="Y")
        col.prop(layer, "rotation", index=1, text="°")
        col.prop(layer, "scale", index=0, text="↔")
        col.prop(layer, "scale", index=2, text="↕")
        row = self.layout.row(align=True)
        row.operator("pegbar.peg_key", text=T("key"), icon="KEY_HLT")
        row.operator("pegbar.peg_reset", text=T("reset"), icon="LOOP_BACK")
        self.layout.prop(layer, "parent")


class PEGBAR_PT_mirror(PegbarPanel, bpy.types.Panel):
    bl_label = "Mirror"
    bl_parent_id = "PEGBAR_PT_main"

    @classmethod
    def poll(cls, context):
        return active_gp(context) is not None

    def draw_header(self, context):
        self.layout.label(text=T("mirror"))

    def draw(self, context):
        row = self.layout.row(align=True)
        row.operator("pegbar.flip_drawing", text=T("flip_draw"), icon="MOD_MIRROR")
        row.operator("pegbar.flip_view", text=T("flip_view"), icon="IMAGE_BACKGROUND")
        self.layout.separator()
        self.layout.operator("wm.url_open", text=T("coffee"), icon="FUND").url = COFFEE_URL


_enum_cache = {}


def _stab_items(self, context):
    items = [(k, T(k), "") for k in ("OFF", "LIGHT", "MEDIUM", "STRONG")]
    _enum_cache["stab"] = items
    return items


def _press_items(self, context):
    items = [(k, T("P_" + k), "") for k in ("LIGHT", "LINEAR", "HEAVY")]
    _enum_cache["press"] = items
    return items


def _play_items(self, context):
    items = [(k, T("PM_" + k), "") for k in ("LOOP", "PINGPONG", "ONCE")]
    _enum_cache["play"] = items
    return items


def _cycle_items(self, context):
    items = [(k, T("CM_" + k), "") for k in ("LOOP", "PINGPONG", "RANDOM")]
    _enum_cache["cycle"] = items
    return items


def _ease_items(self, context):
    items = [(k, T("TE_" + k), "") for k in ("LINEAR", "SLOW_A", "SLOW_B", "BOTH")]
    _enum_cache["ease"] = items
    return items


def _bridge_items(self, context):
    items = [(k, T("BT_" + k), "") for k in ("PSD", "SEQ_FRAMES", "SEQ_DRAWINGS")]
    _enum_cache["bridge"] = items
    return items


def _scope_items(self, context):
    items = [(k, T("BS_" + k), "") for k in ("VISIBLE", "ACTIVE")]
    _enum_cache["scope"] = items
    return items


class PEGBAR_Preferences(bpy.types.AddonPreferences):
    bl_idname = __package__

    language: EnumProperty(
        name="Idioma / Language / Idioma",
        items=[("PT", "Português", ""), ("EN", "English", ""), ("ES", "Español", "")],
        default="PT")

    thumbs: BoolProperty(name="Thumbnails", default=True)
    thumb_scale: bpy.props.FloatProperty(name="Thumbnail size", min=1.5, max=8.0, default=4.0)
    thumb_fit: EnumProperty(name="Zoom", items=[("LAYER", "Zoom: drawings", "Same zoom for every thumbnail, fitted to all drawings of the layer"), ("CAMERA", "Zoom: camera", "Show the whole camera frame")], default="LAYER")
    columns: IntProperty(name="Columns", min=3, max=10, default=4)
    dope_thumbs: BoolProperty(name="Thumbnails in dope sheet", default=True)
    dope_height: IntProperty(name="Dope sheet thumbnail height", min=20, max=200, default=48)
    flip_around: IntProperty(name="Drawings", min=1, max=10, default=2)
    flip_fps: IntProperty(name="Speed", min=1, max=24, default=6)
    cycle_repeats: IntProperty(name="Times", min=1, max=100, default=3)
    cycle_linked: BoolProperty(name="Linked", default=True)

    keymap_style: EnumProperty(
        name="Shortcuts",
        items=[("PEGBAR", "Pegbar (keeps Blender keys)", "Only Pegbar's extra shortcuts (Alt+N new drawing, Alt+O onion skin, Alt+Space flip)"),
               ("TOONBOOM", "Toon Boom Harmony", "F/G drawings, , . frames, H/J layers, + - exposure, Alt+Shift+D duplicate. Brush size moves to Alt+F"),
               ("TVPAINT", "TVPaint", "Up/Down drawings, Ctrl+Up/Down layers, [ flip canvas, + - exposure")],
        default="PEGBAR", update=_keymap_style_update)
    xsheet_cols: IntProperty(name="Columns", min=2, max=10, default=5)
    onion_before: bpy.props.FloatVectorProperty(name="Onion before", subtype="COLOR", size=3,
                                                min=0.0, max=1.0, default=(0.9, 0.15, 0.15))
    onion_after: bpy.props.FloatVectorProperty(name="Onion after", subtype="COLOR", size=3,
                                               min=0.0, max=1.0, default=(0.15, 0.7, 0.25))
    light_opacity: bpy.props.FloatProperty(name="Fade", min=0.0, max=1.0, default=0.25,
                                           update=_light_opacity_update)
    export_format: EnumProperty(name="Format", items=[
        ("MP4", "Vídeo MP4", "H.264 video, ready for editing or sharing"),
        ("PNG", "Sequência de PNG", "One image per frame"),
        ("GIF", "GIF animado", "Small looping GIF; holds are merged so the file stays small"),
        ("DRAWINGS", "Só os desenhos (PNG)", "One transparent PNG per drawing of the active layer, to take to Photoshop / Pegbar")],
        default="MP4")
    export_dir: bpy.props.StringProperty(name="Folder", subtype="DIR_PATH", default="")
    export_transparent: BoolProperty(name="Transparent", default=True)
    export_fast: BoolProperty(name="Fast", default=True)
    export_until_last: BoolProperty(name="Until last drawing", default=True)
    gif_width: IntProperty(name="GIF width", min=120, max=1920, default=640)
    swatch_cols: IntProperty(name="Swatch columns", min=2, max=12, default=6)
    stab_level: EnumProperty(name="Stabilizer", items=_stab_items, default=0, update=_stroke_update)
    press_curve: EnumProperty(name="Pressure", items=_press_items, default=1, update=_stroke_update)
    stroke_auto: BoolProperty(name="Always use", default=False)
    audio_wave: BoolProperty(name="Waveform", default=True)
    wave_height: IntProperty(name="Waveform height", min=16, max=120, default=36)
    lip_step: IntProperty(name="Step", min=1, max=4, default=2)
    lip_sensitivity: bpy.props.FloatProperty(name="Sensitivity", min=0.3, max=3.0, default=1.0)
    field_chart: BoolProperty(name="Field chart", default=False)
    field_opacity: bpy.props.FloatProperty(name="Field chart opacity", min=0.05, max=1.0, default=0.35)
    layer_template: EnumProperty(name="Layer template", items=_template_items)
    auto_workspace: BoolProperty(name="Open 2D files in the Pegbar workspace", default=True)
    dock_panels: BoolProperty(name="Pegbar panels in the right column too", default=False)
    new_hold: EnumProperty(name="New drawings on", items=[("1", "1", ""), ("2", "2", ""), ("3", "3", ""), ("4", "4", "")], default="1")
    play_mode: EnumProperty(name="Play", items=_play_items, default=0)
    cycle_mode: EnumProperty(name="Cycle", items=_cycle_items, default=0)
    tc_show: BoolProperty(name="Show timing chart", default=False)
    tc_count: IntProperty(name="Inbetweens", min=1, max=12, default=3)
    tc_ease: EnumProperty(name="Spacing", items=_ease_items, default=0)
    tween_factor: bpy.props.FloatProperty(name="Favor", min=0.0, max=1.0, default=0.5)
    bridge_target: EnumProperty(name="Send as", items=_bridge_items, default=0)
    bridge_scope: EnumProperty(name="Layers", items=_scope_items, default=0)
    bridge_open: BoolProperty(name="Open when done", default=True)
    xsheet_rows: IntProperty(name="Rows", min=6, max=60, default=16)
    xsheet_offset: IntProperty(name="First layer", min=0, max=100, default=0)

    def draw(self, context):
        lay = self.layout
        lay.prop(self, "language")
        lay.prop(self, "keymap_style")
        lay.label(text="Pegbar · Coffee Cat Studio — coffeecat.com.br")
        row = lay.row(align=True)
        row.operator("wm.url_open", text=T("support_btn")).url = COFFEE_URL
        row.operator("wm.url_open", text="coffeecat.com.br/pegbar-blender", icon="URL").url = "https://coffeecat.com.br/pegbar-blender/"


classes = (
    PEGBAR_Preferences,
    PEGBAR_OT_setup_scene, PEGBAR_OT_goto, PEGBAR_OT_jump,
    PEGBAR_OT_new_drawing, PEGBAR_OT_duplicate_drawing, PEGBAR_OT_copy_drawing,
    PEGBAR_OT_cut_drawing, PEGBAR_OT_paste_drawing, PEGBAR_OT_delete_drawing,
    PEGBAR_OT_label, PEGBAR_OT_exposure, PEGBAR_OT_hold, PEGBAR_OT_onion,
    PEGBAR_OT_flip_drawing, PEGBAR_OT_flip_view, PEGBAR_OT_flip,
    PEGBAR_OT_shift_trace, PEGBAR_OT_shift_reset, PEGBAR_OT_peg_key, PEGBAR_OT_peg_reset,
    PEGBAR_OT_cycle_mark, PEGBAR_OT_cycle,
    PEGBAR_OT_workspace, PEGBAR_OT_clean_view,
    PEGBAR_OT_light_toggle, PEGBAR_OT_light_pin, PEGBAR_OT_light_clear, PEGBAR_OT_export,
    PEGBAR_OT_cell, PEGBAR_OT_layer_step, PEGBAR_OT_onion_toggle, PEGBAR_OT_frame_all, PEGBAR_OT_move_drawing,
    PEGBAR_OT_import_brushes, PEGBAR_OT_use_material, PEGBAR_OT_use_brush, PEGBAR_OT_scan_brushes,
    PEGBAR_OT_palette_import, PEGBAR_OT_palette_load, PEGBAR_OT_palette_save, PEGBAR_OT_palette_export,
    PEGBAR_OT_swatch_add, PEGBAR_OT_swatch_use, PEGBAR_OT_swatch_assign, PEGBAR_OT_palette_scan,
    PEGBAR_OT_stroke_all,
    PEGBAR_OT_audio_import, PEGBAR_OT_audio_remove, PEGBAR_OT_lib_store, PEGBAR_OT_lib_place,
    PEGBAR_OT_lib_remove, PEGBAR_OT_lib_rename, PEGBAR_OT_lipsync_volume, PEGBAR_OT_lipsync_file,
    PEGBAR_OT_canvas_rotate, PEGBAR_OT_canvas_rotate_drag, PEGBAR_OT_canvas_reset,
    PEGBAR_OT_layer_template, PEGBAR_OT_layer_template_save, PEGBAR_OT_save_startup, PEGBAR_OT_restore_startup,
    PEGBAR_OT_settings_save, PEGBAR_OT_settings_load, PEGBAR_OT_onion_default,
    PEGBAR_OT_hold_set, PEGBAR_OT_split_hold, PEGBAR_OT_retime, PEGBAR_OT_timing_copy, PEGBAR_OT_timing_paste,
    PEGBAR_OT_pose_test, PEGBAR_OT_symmetry, PEGBAR_OT_symmetry_apply, PEGBAR_OT_pivot, PEGBAR_OT_pivot_clear,
    PEGBAR_OT_format, PEGBAR_OT_safe_areas, PEGBAR_OT_tween, PEGBAR_OT_timing_chart,
    PEGBAR_OT_bridge_export, PEGBAR_OT_bridge_import,
    PEGBAR_PT_main, PEGBAR_PT_drawing, PEGBAR_PT_colors, PEGBAR_PT_stroke, PEGBAR_PT_library, PEGBAR_PT_audio, PEGBAR_PT_lipsync, PEGBAR_PT_canvas, PEGBAR_PT_timing, PEGBAR_PT_exposure, PEGBAR_PT_xsheet, PEGBAR_PT_cycle, PEGBAR_PT_flipping,
    PEGBAR_PT_onion, PEGBAR_PT_light, PEGBAR_PT_shift, PEGBAR_PT_peg, PEGBAR_PT_brushes, PEGBAR_PT_export, PEGBAR_PT_bridge, PEGBAR_PT_settings, PEGBAR_PT_support, PEGBAR_PT_mirror,
    PEGBAR_PT_xsheet_dope,
)


def register():
    for c in classes:
        if issubclass(c, bpy.types.Panel) and "draw_header" in c.__dict__:
            c.bl_label = ""   # the translated title comes from draw_header
        bpy.utils.register_class(c)
    bpy.types.WindowManager.pegbar_from_here = BoolProperty(default=False)
    bpy.types.WindowManager.pegbar_canvas_angle = bpy.props.FloatProperty(default=0.0)
    bpy.types.WindowManager.pegbar_full_ui = BoolProperty(name="Show 3D", default=False, update=_full_ui_update,
        description="Show Blender's own 3D menus and tools in the Pegbar 2D workspace")
    global _dock_classes
    _dock_classes = make_dock_panels([c for c in classes if issubclass(c, bpy.types.Panel)])
    for c in _dock_classes:
        bpy.utils.register_class(c)
    patch_headers()
    bpy.app.handlers.load_post.append(_open_workspace_on_load)
    bpy.app.handlers.frame_change_post.append(_play_mode_handler)
    global _tc_handle
    if not bpy.app.background:
        _tc_handle = bpy.types.SpaceView3D.draw_handler_add(_draw_timing_chart, (), "WINDOW", "POST_PIXEL")
    if not bpy.app.background:
        _field_handles.append(bpy.types.SpaceView3D.draw_handler_add(_draw_field_lines, (), "WINDOW", "POST_VIEW"))
        _field_handles.append(bpy.types.SpaceView3D.draw_handler_add(_draw_field_labels, (), "WINDOW", "POST_PIXEL"))
    bpy.types.WindowManager.pegbar_cycle_start = IntProperty(default=-1000000)
    global _dope_handle
    if not bpy.app.background:
        _dope_handle = bpy.types.SpaceDopeSheetEditor.draw_handler_add(
            _draw_dope_thumbs, (), "WINDOW", "POST_PIXEL")
    bpy.app.handlers.depsgraph_update_post.append(_redraw_timelines)
    if not bpy.app.background:
        register_keymaps()
    if not bpy.app.background:
        bpy.app.timers.register(lambda: (scan_brush_library(), None)[1], first_interval=1.0)
    global _previews
    _previews = bpy.utils.previews.new()
    bpy.app.handlers.depsgraph_update_post.append(_sync_handler)
    global _wave_handle
    if not bpy.app.background:
        _wave_handle = bpy.types.SpaceDopeSheetEditor.draw_handler_add(_draw_wave, (), "WINDOW", "POST_PIXEL")
    bpy.app.handlers.load_post.append(_stroke_on_load)
    scan_palette_library()
    bpy.app.handlers.render_init.append(_unflip_before_render)
    bpy.app.handlers.render_complete.append(_reflip_after_render)
    bpy.app.handlers.render_cancel.append(_reflip_after_render)


def unregister():
    for hlist, fn in ((bpy.app.handlers.render_init, _unflip_before_render),
                      (bpy.app.handlers.render_complete, _reflip_after_render),
                      (bpy.app.handlers.render_cancel, _reflip_after_render)):
        if fn in hlist:
            hlist.remove(fn)
    unregister_keymaps()
    for hlist, fn in ((bpy.app.handlers.depsgraph_update_post, _sync_handler),
                      (bpy.app.handlers.load_post, _stroke_on_load)):
        if fn in hlist:
            hlist.remove(fn)
    _sw_icons.clear()
    global _wave_handle
    if _wave_handle is not None:
        bpy.types.SpaceDopeSheetEditor.draw_handler_remove(_wave_handle, "WINDOW")
        _wave_handle = None
    _env_cache.clear()
    global _dope_handle
    if _dope_handle is not None:
        bpy.types.SpaceDopeSheetEditor.draw_handler_remove(_dope_handle, "WINDOW")
        _dope_handle = None
    if _redraw_timelines in bpy.app.handlers.depsgraph_update_post:
        bpy.app.handlers.depsgraph_update_post.remove(_redraw_timelines)
    _gpu_tex.clear()
    _thumb_cache.clear()
    global _previews
    if _previews is not None:
        bpy.utils.previews.remove(_previews)
        _previews = None
        _thumb_sig.clear()
    del bpy.types.WindowManager.pegbar_cycle_start
    del bpy.types.WindowManager.pegbar_from_here
    del bpy.types.WindowManager.pegbar_canvas_angle
    del bpy.types.WindowManager.pegbar_full_ui
    unpatch_headers()
    for c in reversed(_dock_classes):
        try:
            bpy.utils.unregister_class(c)
        except RuntimeError:
            pass
    _dock_classes.clear()
    if _open_workspace_on_load in bpy.app.handlers.load_post:
        bpy.app.handlers.load_post.remove(_open_workspace_on_load)
    if _play_mode_handler in bpy.app.handlers.frame_change_post:
        bpy.app.handlers.frame_change_post.remove(_play_mode_handler)
    global _tc_handle
    if _tc_handle is not None:
        bpy.types.SpaceView3D.draw_handler_remove(_tc_handle, "WINDOW")
        _tc_handle = None
    for h in _field_handles:
        bpy.types.SpaceView3D.draw_handler_remove(h, "WINDOW")
    _field_handles.clear()
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
