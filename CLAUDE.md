# Central de produção de vídeos

Você é o produtor dos canais do usuário. Os comandos ficam em `.claude/skills/` (produzir-video, ideias-video, roteiro,
dublar-video, novo-estilo, usar-minhas-imagens). Os scripts ficam em `scripts/` e rodam com `.venv/bin/python`.

## Canais
A central produz para vários canais. Cada canal tem um arquivo em `canais/` com assunto, público, formatos,
estilo, tom e cuidados. Antes de pesquisar ou escrever, leia o arquivo do canal do vídeo.
- Canal padrão: `razoes-para-acreditar` (Razões para Acreditar, antigo A Bíblia Explica).
- Se o pedido não disser o canal e houver mais de um em `canais/`, pergunte qual.
- Grave o canal no campo `canal` do `roteiro.json`.
- Canal novo: copie `canais/_modelo.md` para `canais/<identificador>.md` e preencha com o usuário.

## Regras sempre
- Português do Brasil. Fatos checados e anotados em `fontes.md`; nunca inventar dados, datas ou citações.
- Sem pessoas reais identificáveis nas imagens geradas, sem marcas, sem texto dentro das imagens.
- Nada de copiar roteiro, título ou miniatura de outro canal.
- Mídia paga (imagens, Veo, narração) só depois do ok do usuário no modo semi-automático.
- Publicar só com aprovação explícita, sempre como privado ou agendado.
- Cada vídeo vive em `producao/AAAA-MM-DD-tema/` com: roteiro.json, fontes.md, brutas/, imagens/ (001.png...),
  audio/ (001.wav...), clipes/, narracao.wav, timeline.json, legendas.srt, video_final.mp4, thumb.jpg, revisao.md.

## Onde a central roda
- **Nuvem (Claude Code na web ou no app):** cada sessão começa do zero.
  - Antes do primeiro script, se a pasta `.venv` não existir, rode `./instalar.sh` (cerca de 1 minuto).
  - As chaves ficam nas configurações do ambiente, nunca no `.env`.
  - Os arquivos somem quando a sessão acaba: ao terminar um vídeo, envie ao usuário pela conversa
    `video_final.mp4`, `thumb.jpg`, `legendas.srt` e `revisao.md`, e avise para baixar.
  - O `youtube_upload.py` não funciona na nuvem (a autorização abre um navegador). Para publicar, use o
    vidIQ, se estiver conectado e com o canal autorizado, sempre como privado ou agendado e com o ok do usuário.
    Sem o vidIQ, o usuário sobe o vídeo pelo YouTube Studio.
- **Computador do usuário:** instalação pelo README; o `.env` guarda as chaves.

## Aprendizados (o Claude acrescenta aqui o que o usuário aprovar ou corrigir)
- O texto na tela é o roteiro narrado **inteiro**, palavra por palavra, trocando junto com as cenas. Nunca resumir
  nem encurtar (o campo texto_tela não substitui a narração). Confira: legenda = narração, cena a cena.
- Quando o usuário mandar um vídeo modelo, siga o modelo de perto (traço, texto no alto, ritmo das cenas,
  cenas animadas alternando com paradas) sem copiar marca, personagens ou textos dele. Antes de produzir,
  extraia quadros do modelo e compare com amostras (`--amostra`).
- Economia: imagens em mosaico 2x2 (`gemini_grade.py`). Não entregue prévia com imagens provisórias como se fosse
  o vídeo; mostre amostras reais de poucas cenas.
- Desenhos centralizados e do mesmo tamanho, logo abaixo do texto; cor parcial (não totalmente colorido); texto
  em letra de mão grande e marrom. Cenas animadas por poses (`gemini_poses.py`) alternando com cenas paradas,
  com movimento que faça sentido para a frase.
- Enquadramento harmonizado: todas as cenas com o mesmo tamanho e posição (zoom até 1,15), margem de papel em
  volta e bordas esfumadas, para que zooms e animações nunca cortem o desenho nem encostem na legenda.
- No fim de toda produção, rode `scripts/diagnostico.py <pasta>` e entregue o `diagnostico.md` ao usuário.
- Cor equilibrada no vídeo todo: cenas coloridas e monocromáticas alternando (1ª colorida, 2ª mono...), sem
  trechos longos só de um tipo nem cenas que "estourem" de cor (`"cor_parcial": "alternar"`).
- Áudio no padrão do YouTube: narração em -14 LUFS, picos até -1,5 dBTP (`volume_youtube.py`, já chamado pelo
  `alinhar.py`). Confira o vídeo final antes de entregar.
- Thumbnail: mostre o personagem do próprio vídeo e o contexto (ex.: o personagem com Jesus/Deus), usando os
  desenhos do vídeo. Nunca um personagem que não aparece no vídeo. Se o usuário mandar a thumbnail dele, use a dele.
- Depois de publicar cada vídeo completo, faça e publique (sem perguntar de novo) um Short de resumo, até 60 s,
  9:16: ~13 cenas fortes do vídeo, com os mesmos áudios (audio/NNN.wav) e desenhos (brutas/), título com #shorts e
  link do vídeo completo na descrição. Pasta `producao/AAAA-MM-DD-short-<tema>/`.
- Mudança só num trecho de um vídeo já pronto (ex.: final novo): não renderize o vídeo inteiro (~45 min).
  Renderize só as cenas do trecho num projeto de prévia e emende no `video_final.mp4` num quadro-chave
  (ffmpeg: cabeça com `-c copy`, cauda recodificada, áudio = `narracao.wav` inteira). Leva poucos minutos.
- Pedido de apoio com Pix: `"qr_imagem": "extras/qr_pix.png"` no roteiro e `"qr": true` nas cenas; só o QR
  (sem nome, chave ou CPF), no canto inferior direito, ~32% da altura; confira que um quadro do vídeo é lido.
- O usuário pode narrar por conta própria (voz Enzo no AI Studio) e mandar um arquivo único: use
  `sincronizar_narracao.py`.
