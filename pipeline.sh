#!/usr/bin/env bash
# Modo 100% automático (sem pausas): do tema ao vídeo pronto para revisão.
# Uso: ./pipeline.sh "tema" [estilo] [16:9|9:16] [ffmpeg|remotion] [canal]
# Ex.:  ./pipeline.sh "A arca de Noé" biblico-amigavel 9:16 remotion razoes-para-acreditar
# Não publica: a publicação continua manual (ou pelo fluxo de aprovação do n8n).
set -euo pipefail
cd "$(dirname "$0")"
PY=.venv/bin/python; [ -x "$PY" ] || PY=python3
TEMA="$1"; CANAL="${5:-razoes-para-acreditar}"
[ -f "canais/$CANAL.md" ] || { echo "Canal não encontrado: canais/$CANAL.md"; exit 1; }
# Sem estilo/motor no comando, usa o padrão do arquivo do canal.
PADRAO_ESTILO=$(grep -o 'Estilo padrão:\*\* `[^`]*`' "canais/$CANAL.md" | grep -o '`[^`]*`' | tr -d '`' || true)
PADRAO_MOTOR=$(grep -o 'Motor de montagem padrão:\*\* `[^`]*`' "canais/$CANAL.md" | grep -o '`[^`]*`' | tr -d '`' || true)
ESTILO="${2:-${PADRAO_ESTILO:-realista}}"; FORMATO="${3:-16:9}"; MOTOR="${4:-${PADRAO_MOTOR:-ffmpeg}}"
PASTA=$($PY scripts/novo_video.py "$TEMA")
echo ">> Pasta: $PASTA"

claude -p "Use a skill roteiro. Canal: $CANAL (leia canais/$CANAL.md). Tema: $TEMA. Estilo: $ESTILO. Formato: $FORMATO.
Pasta: $PASTA. Pesquise o tema na web, salve as fontes em $PASTA/fontes.md e escreva $PASTA/roteiro.json.
Respeite a duração do formato: em 9:16 (Short), no máximo 45 s; calcule as palavras pelo campo ppm do estilo.
Não marque nenhuma cena com animar: true." \
  --allowedTools "Read,Write,Edit,WebSearch,WebFetch" > "$PASTA/log_roteiro.txt"

$PY scripts/gemini_imagem.py "$PASTA"
if grep -q '"pexels"' "$PASTA/roteiro.json" && grep -q '^PEXELS_API_KEY=.\+' .env 2>/dev/null; then
  $PY scripts/pexels.py "$PASTA"
fi
$PY scripts/preparar_imagens.py "$PASTA"
$PY scripts/gemini_tts.py "$PASTA"
$PY scripts/alinhar.py "$PASTA"
if [ "$MOTOR" = remotion ]; then $PY scripts/render_remotion.py "$PASTA"; else $PY scripts/montar.py "$PASTA"; fi
$PY scripts/thumbnail.py "$PASTA"

claude -p "Revise o vídeo da pasta $PASTA: confira $PASTA/roteiro.json contra $PASTA/fontes.md e escreva
$PASTA/revisao.md com erros de fato, trechos fracos, 3 títulos alternativos, descrição com capítulos usando
os tempos de $PASTA/timeline.json, tags e um comentário fixado. Depois grave essa descrição final (com os
capítulos) no campo descricao de $PASTA/roteiro.json, sem mudar mais nada nele." \
  --allowedTools "Read,Write,Edit" > /dev/null
echo "$PASTA"   # última linha = pasta do vídeo (usada pelo n8n)
