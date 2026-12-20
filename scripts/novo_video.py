"""Cria a pasta de um vídeo novo e imprime o caminho.
Uso: python scripts/novo_video.py "tema do vídeo" """
import datetime as dt, re, unicodedata
from comum import RAIZ
import sys

tema = " ".join(sys.argv[1:]) or "video"
slug = unicodedata.normalize("NFKD", tema).encode("ascii", "ignore").decode().lower()
slug = re.sub(r"[^a-z0-9]+", "-", slug).strip("-")[:40]
pasta = RAIZ / "producao" / f"{dt.date.today()}-{slug}"
i = 2
while pasta.exists():
    pasta = RAIZ / "producao" / f"{dt.date.today()}-{slug}-{i}"; i += 1
for sub in ("entrada", "brutas", "imagens", "audio", "clipes"):
    (pasta / sub).mkdir(parents=True)
print(pasta.relative_to(RAIZ))
