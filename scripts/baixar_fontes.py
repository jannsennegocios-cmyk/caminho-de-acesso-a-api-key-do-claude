"""Baixa (uma vez) as fontes usadas pelos estilos e pela thumbnail para a pasta fontes/.
Assim legendas (FFmpeg e Remotion) e thumbnails funcionam mesmo sem internet na hora do render.
Uso: python scripts/baixar_fontes.py"""
import re
from comum import *

PESOS = {"Kalam": 700, "Montserrat": 800, "Baloo 2": 800, "Cinzel": 700, "Bangers": 400, "Oswald": 700, "Inter": 800, "Anton": 400}
familias = set(PESOS)
for e in (RAIZ / "estilos").glob("*.json"):
    familias.add(json.loads(e.read_text(encoding="utf-8"))["legenda"]["fonte"])

pasta = RAIZ / "fontes"
pasta.mkdir(exist_ok=True)
mapa = {}
for fam in sorted(familias):
    peso = PESOS.get(fam, 700)
    css = requests.get("https://fonts.googleapis.com/css2", params={"family": f"{fam}:wght@{peso}"}, timeout=60)
    if css.status_code != 200:
        print(f"{fam}: não encontrada no Google Fonts (confira o nome)"); continue
    url = re.search(r"url\((https://[^)]+\.ttf)\)", css.text)
    if not url:
        print(f"{fam}: o Google Fonts não devolveu arquivo .ttf"); continue
    arq = pasta / f"{fam.replace(' ', '')}-{peso}.ttf"
    arq.write_bytes(requests.get(url.group(1), timeout=120).content)
    mapa[fam] = arq.name
    print(f"{fam} ({peso}) -> fontes/{arq.name}")
salvar_json(pasta / "fontes.json", mapa)
print("Fontes prontas.")
