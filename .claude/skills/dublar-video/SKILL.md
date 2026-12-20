---
name: dublar-video
description: Cria a versão dublada de um vídeo pronto em outro idioma, reaproveitando as imagens. Use quando o usuário pedir dublagem, tradução ou versão em inglês, espanhol etc.
argument-hint: "[pasta do vídeo] [idioma, ex.: en-US]"
---
Pedido: $ARGUMENTS

1. `.venv/bin/python scripts/clonar_idioma.py <pasta> <idioma>` (cria `<pasta>-<idioma>` sem áudios).
2. Traduza no `roteiro.json` novo: narração de cada cena (natural, não literal, com duração parecida),
   título, descrição, tags e texto da thumbnail. Apague o campo `traduzir`.
3. Rode na pasta nova: `gemini_tts.py`, `alinhar.py`, montagem (`montar.py` ou `render_remotion.py`) e `thumbnail.py`.
4. Entregue e pergunte se publica como vídeo separado. Lembre que o YouTube também aceita várias faixas de áudio
   no mesmo vídeo para alguns canais (YouTube Studio > Idiomas): nesse caso, entregue só o `narracao.wav`.
Para dublagem com a voz clonada do próprio usuário, explique a opção ElevenLabs (paga) descrita no guia.
