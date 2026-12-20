"""Prepara a versão dublada de um vídeo: copia imagens, clipes e roteiro para uma pasta nova
(ex.: producao/2026-12-20-cafe-en) sem os áudios. Depois o Claude Code traduz as narrações do
roteiro.json e você roda gemini_tts.py, alinhar.py e montar.py nessa pasta.
Uso: python scripts/clonar_idioma.py producao/<pasta> en-US"""
import shutil
from comum import *

pasta = pasta_do_video()
idioma = sys.argv[2] if len(sys.argv) > 2 else sys.exit("Informe o idioma, ex.: en-US, es-ES")
nova = pasta.with_name(f"{pasta.name}-{idioma.split('-')[0].lower()}")
nova.mkdir(exist_ok=True)
for sub in ("imagens", "clipes", "brutas"):
    if (pasta / sub).exists():
        shutil.copytree(pasta / sub, nova / sub, dirs_exist_ok=True)
(nova / "audio").mkdir(exist_ok=True)
rot = ler_roteiro(pasta)
rot["idioma"] = idioma
rot["traduzir"] = True     # sinal para o Claude Code traduzir narração, título, descrição e tags
salvar_json(nova / "roteiro.json", rot)
for arq in ("thumb_base.png", "creditos.txt"):
    if (pasta / arq).exists():
        shutil.copy(pasta / arq, nova / arq)
print(nova.relative_to(RAIZ))
