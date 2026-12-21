"""Divide as cenas longas: cada texto que aparece na tela vira uma cena com imagem própria.
Quebra de preferência no fim de frase, depois na vírgula, em partes de tamanho parecido (máx. --max palavras).
As cenas novas ganham "imagem_prompt": null (o Claude escreve o desenho de cada uma antes de gerar).
Com --sem-repetir, as cenas que reaproveitavam a imagem de outra ("imagem_de") também ganham imagem própria.
As imagens já geradas (brutas/) acompanham a numeração nova; as antigas ficam em brutas_antes_da_divisao/.
Uso: python scripts/dividir_cenas.py producao/<pasta> [--max 16] [--sem-repetir] [--simular]"""
import re
from comum import *

pasta = pasta_do_video()
rot = ler_roteiro(pasta)
MAX = int(sys.argv[sys.argv.index("--max") + 1]) if "--max" in sys.argv else 16


def partes(pal):
    saida, ini = [], 0
    while ini < len(pal):
        resto = len(pal) - ini
        if resto <= MAX:
            saida.append(pal[ini:]); break
        alvo = ini + round(resto / -(-resto // MAX))
        melhor, nota = -1, -1e9
        for q in range(max(ini + 4, alvo - 6), min(ini + MAX, len(pal) - 3, alvo + 6) + 1):
            w = pal[q - 1]
            peso = 10 if re.search(r'[.!?:]["”]?$', w) else 6 if re.search(r"[,;]$", w) else \
                2 if re.match(r"^(e|ou|mas|que|porque|para|com)$", pal[q], re.I) else 0
            if peso - abs(q - alvo) * 0.8 > nota:
                nota, melhor = peso - abs(q - alvo) * 0.8, q
        if melhor < 0:
            melhor = min(ini + MAX, len(pal))
        saida.append(pal[ini:melhor]); ini = melhor
    return saida


novas = []
for c in rot["cenas"]:
    ps = partes(c["narracao"].split())
    for i, p in enumerate(ps):
        d = dict(c)
        d["narracao"] = " ".join(p)
        d["origem"] = c.get("origem", c["n"])
        d.pop("texto_tela", None)
        if i > 0 or ("--sem-repetir" in sys.argv and d.get("imagem_de")):
            d["imagem_prompt"] = None
            d.pop("imagem_de", None)
        d["_herda"] = c["n"] if d.get("imagem_prompt") and not d.get("imagem_de") else None
        novas.append(d)
for i, d in enumerate(novas, 1):
    d["n"] = i
print(f"{len(rot['cenas'])} cenas -> {len(novas)} cenas (máx. {MAX} palavras na tela por cena)")
print(f"Imagens novas a gerar: {sum(1 for d in novas if not d.get('imagem_prompt') and not d.get('imagem_de'))}")
if "--simular" not in sys.argv:
    import shutil
    velhas = pasta / "brutas_antes_da_divisao"
    if (pasta / "brutas").exists() and not velhas.exists():
        shutil.move(str(pasta / "brutas"), str(velhas))
    (pasta / "brutas").mkdir(exist_ok=True)
    for d in novas:
        o = d.pop("_herda")
        if o and (velhas / f"{num(o)}.png").exists():
            shutil.copy(velhas / f"{num(o)}.png", pasta / "brutas" / f"{num(d['n'])}.png")
        if d.get("imagem_de"):   # aponta para a nova numeração da cena de origem
            d["imagem_de"] = next(x["n"] for x in novas if x["origem"] == d["imagem_de"])
    for pasta_velha in ("imagens", "audio"):
        if (pasta / pasta_velha).exists():
            shutil.rmtree(pasta / pasta_velha)
    rot["cenas"] = novas
    salvar_roteiro(pasta, rot)
else:
    for d in novas:
        d.pop("_herda")
