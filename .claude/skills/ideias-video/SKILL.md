---
name: ideias-video
description: Pesquisa o nicho e sugere ideias de vídeo e Shorts com demanda comprovada, títulos e ganchos. Use quando o usuário pedir ideias, pautas, temas em alta ou títulos.
argument-hint: "[nicho ou assunto, opcional]"
---
Assunto: $ARGUMENTS (se vazio, use o assunto do canal padrão em `canais/`; se houver mais de um canal, pergunte qual).
Leia o arquivo do canal para acertar público, formatos e tom das ideias.

1. Junte sinais de demanda de pelo menos duas fontes:
   - vidIQ (se conectado): palavras-chave com volume, vídeos outliers, tendências do nicho;
   - `.venv/bin/python scripts/pesquisar_youtube.py "<assunto>" --dias 30` (e `--shorts` para Shorts);
   - pesquisa na web (notícias, datas comemorativas, perguntas frequentes).
2. Entregue 10 ideias numa tabela: título (até 60 caracteres), gancho da primeira frase, prova de demanda
   (vídeo de referência com views e fator outlier, ou volume de busca), formato (longo ou Short), estilo sugerido.
3. Destaque as 3 melhores e explique por quê em uma frase cada.
4. Pergunte qual produzir. Quando o usuário escolher, siga a skill `produzir-video`.
Nunca copie título ou roteiro de outro canal: use a referência só como prova de demanda.
