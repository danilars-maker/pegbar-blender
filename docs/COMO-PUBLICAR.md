# Como publicar a Pegbar para Blender (passo a passo)

Desde a versão 0.16.0 a Pegbar são **três add-ons independentes**:

| Add-on | id | Versão | Zip |
|---|---|---|---|
| Pegbar by Coffee Cat | `pegbar` | 0.16.0 | `pegbar-0.16.0.zip` |
| Pegbar Palettes & Brushes | `pegbar_palettes_brushes` | 0.1.0 | `pegbar_palettes_brushes-0.1.0.zip` |
| Pegbar Export | `pegbar_export` | 0.1.0 | `pegbar_export-0.1.0.zip` |

## 1. GitHub (danilars-maker/pegbar-blender)
1. Envie o código novo para a branch `main`.
2. **Releases › Draft a new release** › tag `v0.16.0` › título e texto do arquivo `docs/RELEASE-0.16.0.md` › anexe os **três zips** › **Publish release**.
3. Em **Settings › General › Features**, deixe **Issues** ligado (é por lá que chegam os erros).

## 2. Site (Hostinger)
1. No Gerenciador de Arquivos da Hostinger, abra `public_html/pegbar-blender`.
2. Envie o `pegbar-blender-site-<versão>.zip` e use **Extrair**, substituindo os arquivos. Apague os zips antigos da pasta.
3. Abra coffeecat.com.br/pegbar-blender/ com Ctrl+F5 e teste os botões Baixar (os três), Manual e Pague um café.
4. A cada versão nova: troque os zips e os nomes deles na página `index.html` e nos manuais.

## 3. Blender Extensions (extensions.blender.org)
- **Atualização da Pegbar:** na página da extensão, **Version history**, envie o zip novo. Depois comente na revisão e escolha **Await Review**.
- **Extensões novas** (Palettes & Brushes e Export): **Upload New Extension**, um zip por vez. Cada uma tem a sua página, com Description, Support, Release notes, Icon, Featured image e pelo menos uma Preview.
- Textos prontos: `docs/EXTENSIONS-LISTING.md`, `docs/EXTENSIONS-LISTING-PALETTES-BRUSHES.md` e `docs/EXTENSIONS-LISTING-EXPORT.md`.
- Cada extensão tem `id` fixo: não dá para reenviar a mesma versão, então use sempre um número maior.

## 4. Divulgar (depois que estiver no ar)
- Responder no post do Reddit que motivou a versão 2D, com o link do site.
- Post/Reel do Coffee Cat mostrando "Novo desenho + Segurar + play".
- Blender Artists (fórum) › Released Scripts and Themes.
- Ao divulgar, diga que a Pegbar principal funciona sozinha e que paletas, pincéis e exportação são complementos opcionais gratuitos.
