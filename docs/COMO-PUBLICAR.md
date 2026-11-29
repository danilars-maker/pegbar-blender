# Como publicar a Pegbar para Blender (passo a passo)

Nada disto foi publicado ainda. Faça quando terminar os testes da semana.

## 1. GitHub (danilars-maker/pegbar-blender)
1. Em github.com, clique em **New repository**. Nome: `pegbar-blender`. Público. **Não** marque README nem licença (já estão no pacote).
2. Na página do repositório vazio, clique em **uploading an existing file** e arraste **todo o conteúdo** da pasta `pegbar-blender-repo` (incluindo a pasta `.github`; se o Windows esconder, ative "Mostrar itens ocultos"). Mensagem: `Pegbar 0.15.1`. **Commit changes**.
3. Confira: o GitHub deve mostrar "GPL-3.0 license" na lateral e o botão **Sponsor** (vem do `.github/FUNDING.yml`).
4. **Releases › Draft a new release** › tag `v0.15.1` › título e texto do arquivo `docs/RELEASE-0.15.1.md` › anexe `pegbar-blender-0.15.1.zip` › **Publish release**.
5. Em **Settings › General › Features**, deixe **Issues** ligado (é por lá que chegam os erros).

## 2. Site (Hostinger)
1. No Gerenciador de Arquivos da Hostinger, dentro de `public_html`, crie a pasta `pegbar-blender`.
2. Envie para ela tudo da pasta `pegbar-blender-site`: `index.html`, `manual.html`, `manual-en.html`, `manual-es.html`, `style.css`, a pasta `img` e o zip.
3. Abra coffeecat.com.br/pegbar-blender/ e teste os botões Baixar, Manual e Pague um café.
4. Na home do site (seção Ferramentas para animadores), aponte o card da Pegbar Blender para `/pegbar-blender/`.
5. A cada versão nova: troque o zip e o nome dele nos 3 lugares do `index.html` (ou me peça a página atualizada).

## 3. Blender Extensions
Siga `docs/EXTENSIONS-LISTING.md` (texto pronto e checklist). Envie o `pegbar-blender-0.15.1.zip` (já tem a permissão de arquivos).

## 4. Divulgar (depois que estiver no ar)
- Responder no post do Reddit que motivou a versão 2D, com o link do site.
- Post/Reel do Coffee Cat mostrando "Novo desenho + Segurar + play".
- Blender Artists (fórum) › Released Scripts and Themes.
