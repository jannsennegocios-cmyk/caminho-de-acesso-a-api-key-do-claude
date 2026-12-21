---
name: produzir-video
description: Produz um vídeo completo do canal a partir de um tema (pesquisa, roteiro, imagens, narração, sincronia, animação, montagem, thumbnail e SEO) e só publica depois da aprovação do usuário. Use quando o usuário pedir para criar, produzir ou fazer um vídeo ou Short.
argument-hint: "[tema] [estilo] [short] [canal]"
---
Pedido: $ARGUMENTS

Antes de tudo, defina com o usuário (pergunte só o que não estiver no pedido, no CLAUDE.md ou no arquivo do canal):
**canal** (um arquivo em `canais/`; leia-o inteiro), **tema**, **estilo** (um dos arquivos em `estilos/`; padrão do
canal), **formato** (16:9 vídeo longo ou 9:16 Short),
**duração**, **motor** de montagem (`ffmpeg` rápido ou `remotion` profissional; padrão do canal)
e **modo**: semi-automático (padrão, com pausas para aprovar) ou automático (sem pausas até a entrega).

Diga em uma linha quando cada etapa começa. Rode os scripts sempre a partir da raiz do projeto, com `.venv/bin/python`.

1. **Pasta:** `.venv/bin/python scripts/novo_video.py "<tema>"` (imprime a pasta).
2. **Pesquisa:** pesquise o tema na web. Se o vidIQ estiver conectado, use-o para palavras-chave, títulos que
   funcionaram e vídeos em alta no nicho. Se houver `YOUTUBE_API_KEY`, rode
   `.venv/bin/python scripts/pesquisar_youtube.py "<tema>"`. Salve fatos e links em `<pasta>/fontes.md`.
3. **Roteiro:** siga a skill `roteiro`. No modo semi-automático, mostre título, gancho, número de cenas,
   duração estimada e custo estimado (cenas com "gerar" e "animar") e **espere o ok** antes de gastar com mídia.
3b. **Uma imagem por texto na tela:** depois do roteiro, rode
   `.venv/bin/python scripts/dividir_cenas.py <pasta> --sem-repetir` (máx. 16 palavras por cena). Cada texto que
   aparece no alto vira uma cena com desenho próprio; escreva o `imagem_prompt` das cenas novas (ficam `null`).
4. **Imagens:**
   - **Econômico (padrão para vídeos longos):** `.venv/bin/python scripts/gemini_grade.py <pasta>` gera 4 cenas
     por chamada (mosaico 2x2 em 2K, cortado sozinho): cerca de 1/4 do custo e personagem mais constante.
     Depois `.venv/bin/python scripts/gemini_imagem.py <pasta> --so-thumb` para a base da thumbnail.
   - Uma imagem por cena: `.venv/bin/python scripts/gemini_imagem.py <pasta>` (cenas "gerar" + thumbnail)
   - `.venv/bin/python scripts/pexels.py <pasta>` (cenas "pexels"; use `--fotos` se preferir fotos)
   - se o usuário mandou fotos, peça para colocá-las em `<pasta>/entrada/` (veja a skill `usar-minhas-imagens`)
   - `.venv/bin/python scripts/preparar_imagens.py <pasta>` (corta no formato, numera 001, 002... e cria indice.csv)
   Abra 3 ou 4 imagens com a ferramenta Read e confira se combinam com o estilo; refaça as ruins com `--cenas N`.
5. **Narração:** `.venv/bin/python scripts/gemini_tts.py <pasta>`.
5b. **Voz gratuita (sem custo):** se o usuário pedir voz grátis ou o estilo tiver `"modelo_voz": "piper"`, use
   `.venv/bin/python scripts/piper_tts.py <pasta>` no lugar do `gemini_tts.py` (voz neural local, sem chave).
5c. **Narração do usuário (arquivo único):** se o usuário mandar a própria narração do roteiro inteiro, rode
   `.venv/bin/python scripts/sincronizar_narracao.py <pasta> <arquivo>`: ele acha onde começa cada cena na voz
   e corta em audio/NNN.wav. Confira a % de palavras reconhecidas e as cenas avisadas.
6. **Sincronia:** `.venv/bin/python scripts/alinhar.py <pasta>` (timeline, legendas palavra por palavra).
7. **Animação (opcional):** se houver cenas `animar: true`, avise o custo e rode
   `.venv/bin/python scripts/animar.py <pasta>`, depois rode `alinhar.py` de novo para incluir os clipes.
7a. **Animação por poses (barata, recomendada):** escolha cerca de 1 em cada 3 cenas em que um gesto faz sentido
   (acenar, caminhar, despertador tocando, porta abrindo, luz que pulsa) e grave em cada uma
   `"animacao": {"pose_b": "<o que muda, em inglês>", "modo": "alternar"|"mudar"|"pulsar"}`. Avise o custo
   (1 imagem por 4 cenas, cerca de US$ 0,10 cada) e rode `.venv/bin/python scripts/gemini_poses.py <pasta>`, depois
   `preparar_imagens.py` e `alinhar.py` de novo. Confira as poses lado a lado; apague `brutas/NNN_b.png` quando o
   desenho inteiro tiver "andado".
7b. **Conferir o visual em segundos:** `render_remotion.py <pasta> --amostra 3,60,300` gera só esses quadros
   (em segundos) em `<pasta>/amostras/`; abra com Read antes do render completo.
8. **Rascunho:** `montar.py <pasta> --rascunho` (ou `render_remotion.py <pasta> --rascunho`). No modo
   semi-automático, mostre o caminho do rascunho e pergunte se o ritmo e as imagens estão bons.
9. **Final:** `.venv/bin/python scripts/montar.py <pasta>` ou `.venv/bin/python scripts/render_remotion.py <pasta>`.
10. **Thumbnail:** `.venv/bin/python scripts/thumbnail.py <pasta>`; mostre a imagem com Read.
11. **Revisão e SEO:** confira o roteiro contra `fontes.md` e escreva `<pasta>/revisao.md`: erros de fato, trechos
    fracos, 3 títulos alternativos, descrição com capítulos (use os tempos de `timeline.json`), tags e um texto
    para comentário fixado. Grave essa descrição final (com os capítulos) no campo `descricao` do `roteiro.json`,
    que é o texto que o `youtube_upload.py` envia. Se a descrição trouxer algo que o vídeo não cumpre, corrija.
11b. **Diagnóstico:** `.venv/bin/python scripts/diagnostico.py <pasta>` confere resolução, volume (-14 LUFS), silêncios,
   legenda = narração, imagens repetidas, ritmo, animação e cor; corrija o que der ATENÇÃO e entregue o `diagnostico.md`.
12. **Entrega:** liste `video_final.mp4`, `thumb.jpg`, `legendas.srt`, `revisao.md`, `imagens/indice.csv` e pergunte:
    publicar (privado ou agendado) ou ajustar?
13. **Ajustes:** altere o roteiro e refaça só o necessário (`--cenas N` nos scripts de imagem e narração), depois
    `preparar_imagens`, `alinhar` e a montagem. Volte ao passo 12.
14. **Publicação:** só com aprovação explícita nesta conversa:
    `.venv/bin/python scripts/youtube_upload.py <pasta> [--agendar AAAA-MM-DDTHH:MM:SS-03:00] [--legendas]`.
    Lembre de marcar "conteúdo sintético" no YouTube Studio quando houver cenas realistas feitas por IA.

Se um script falhar: leia o erro, corrija o que for do roteiro ou do código e tente de novo uma vez. Se o problema
estiver no `.env` (chave, nome de modelo), explique ao usuário o que trocar: você não lê esse arquivo.
