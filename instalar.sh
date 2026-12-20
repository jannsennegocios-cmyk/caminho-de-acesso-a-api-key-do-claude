#!/usr/bin/env bash
# Instala a central no Linux, macOS ou Windows (dentro do WSL/Ubuntu).
set -e
cd "$(dirname "$0")"
echo "== Conferindo programas =="
falta=0
for p in python3 ffmpeg node npm git; do
  if command -v $p >/dev/null; then echo "ok  $p"; else echo "FALTA  $p"; falta=1; fi
done
if [ $falta = 1 ]; then
  echo
  echo "Instale o que falta (veja o capítulo 3 do guia):"
  echo "  Ubuntu/WSL: sudo apt update && sudo apt install -y python3 python3-venv python3-pip ffmpeg git && (Node 20+ via nodejs.org ou nvm)"
  echo "  macOS:      brew install python ffmpeg node git"
  exit 1
fi
echo "== Claude Code =="
command -v claude >/dev/null || npm install -g @anthropic-ai/claude-code
echo "== Python (ambiente isolado .venv) =="
python3 -m venv .venv
.venv/bin/pip install -q --upgrade pip
.venv/bin/pip install -q -r requirements.txt
echo "== Remotion =="
(cd remotion && npm install --no-audit --no-fund)
echo "== Fontes =="
.venv/bin/python scripts/baixar_fontes.py
[ -f .env ] || { cp .env.example .env; echo "Criei o .env: abra e preencha as chaves."; }
chmod +x pipeline.sh
echo
echo "Pronto! Próximos passos:"
echo " 1) Preencha o .env e o CLAUDE.md"
echo " 2) Coloque config/client_secret.json (YouTube)"
echo " 3) Rode: claude   (faça login e aceite a pergunta \"confiar nesta pasta\")"
echo "    e digite /ideias-video ou /produzir-video"
