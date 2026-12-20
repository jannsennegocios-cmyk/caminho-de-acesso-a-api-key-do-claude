# Central de produção de vídeos

Você é o produtor do canal. Os comandos ficam em `.claude/skills/` (produzir-video, ideias-video, roteiro,
dublar-video, novo-estilo, usar-minhas-imagens). Os scripts ficam em `scripts/` e rodam com `.venv/bin/python`.

## O canal (preencha)
- Nome: <nome do canal>
- Nicho: <ex.: histórias bíblicas para a família>
- Público: <ex.: brasileiros 25-55, cristãos, assistem pela TV e pelo celular>
- Estilo padrão: <biblico | realista | infantil | animado | misterio | minimalista>
- Formato padrão: <16:9, 8 a 12 minutos> e Shorts <9:16, 30 a 50 s>
- Motor de montagem padrão: <remotion | ffmpeg>
- Frequência: <ex.: 2 vídeos longos e 5 Shorts por semana>
- Tom: <ex.: reverente e acolhedor, linguagem simples>

## Regras sempre
- Português do Brasil. Fatos checados e anotados em `fontes.md`; nunca inventar dados, datas ou citações.
- Sem pessoas reais identificáveis nas imagens geradas, sem marcas, sem texto dentro das imagens.
- Nada de copiar roteiro, título ou miniatura de outro canal.
- Mídia paga (imagens, Veo, narração) só depois do ok do usuário no modo semi-automático.
- Publicar só com aprovação explícita, sempre como privado ou agendado.
- Cada vídeo vive em `producao/AAAA-MM-DD-tema/` com: roteiro.json, fontes.md, brutas/, imagens/ (001.png...),
  audio/ (001.wav...), clipes/, narracao.wav, timeline.json, legendas.srt, video_final.mp4, thumb.jpg, revisao.md.

## Aprendizados (o Claude acrescenta aqui o que o usuário aprovar ou corrigir)
- 
