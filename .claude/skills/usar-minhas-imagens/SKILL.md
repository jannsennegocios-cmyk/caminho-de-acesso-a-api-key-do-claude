---
name: usar-minhas-imagens
description: Usa fotos ou imagens do próprio usuário no vídeo, cortando, numerando e encaixando nas cenas certas. Use quando o usuário disser que tem imagens, fotos, prints ou artes próprias para o vídeo.
---
1. Peça para o usuário colocar os arquivos em `producao/<pasta>/entrada/`. A ordem é a do nome do arquivo
   (ordem natural: "foto 2" vem antes de "foto 10"); sugira nomes 01, 02, 03...
2. No roteiro, marque `"fonte_imagem": "minha"` nas cenas que devem receber essas imagens
   (se nenhuma estiver marcada, as imagens vão para as primeiras cenas em ordem).
3. Rode `.venv/bin/python scripts/preparar_imagens.py <pasta>` (use `--foco topo` para retratos em que o rosto
   fica em cima). Ele corta no formato do vídeo, numera e gera `imagens/indice.csv`.
4. Abra algumas imagens com Read para conferir o corte e mostre o índice ao usuário.
