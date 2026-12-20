"""Baixa vídeos ou fotos reais e gratuitos do Pexels para as cenas com fonte_imagem = "pexels".
Chave grátis em pexels.com/api. Vídeo vai para clipes/NNN.mp4; foto para brutas/NNN.jpg.
Uso: python scripts/pexels.py producao/<pasta> [--fotos] [--cenas 2,5]"""
from comum import *

pasta = pasta_do_video()
rot = ler_roteiro(pasta)
H = {"Authorization": env("PEXELS_API_KEY")}
orient = "portrait" if rot.get("formato") == "9:16" else "landscape"
fotos = "--fotos" in sys.argv
creditos = []
cenas, refazer = cenas_selecionadas(rot)

for c in cenas:
    if c.get("fonte_imagem") != "pexels":
        continue
    busca = c.get("pexels_busca") or c["imagem_prompt"][:80]
    n = num(c["n"])
    if fotos:
        destino = pasta / "brutas" / f"{n}.jpg"
        if destino.exists() and not refazer:
            continue
        r = requests.get("https://api.pexels.com/v1/search", headers=H, timeout=60,
                         params={"query": busca, "orientation": orient, "per_page": 5}).json()
        if not r.get("photos"):
            print(f"cena {n}: nada encontrado para '{busca}'"); continue
        f = r["photos"][0]
        destino.write_bytes(requests.get(f["src"]["original"], timeout=120).content)
        creditos.append(f"{n}: foto de {f['photographer']} (Pexels) {f['url']}")
    else:
        destino = pasta / "clipes" / f"{n}.mp4"
        if destino.exists() and not refazer:
            continue
        r = requests.get("https://api.pexels.com/videos/search", headers=H, timeout=60,
                         params={"query": busca, "orientation": orient, "per_page": 5, "size": "medium"}).json()
        videos = r.get("videos", [])
        if not videos:
            print(f"cena {n}: nada encontrado para '{busca}'"); continue
        v = videos[0]
        arquivos = sorted([a for a in v["video_files"] if a.get("width") and a["file_type"] == "video/mp4"],
                          key=lambda a: abs(a["width"] - (1080 if orient == "portrait" else 1920)))
        destino.write_bytes(requests.get(arquivos[0]["link"], timeout=600).content)
        creditos.append(f"{n}: vídeo de {v['user']['name']} (Pexels) {v['url']}")
    print(f"cena {n}: ok ({busca})")

if creditos:
    with open(pasta / "creditos.txt", "a", encoding="utf-8") as f:
        f.write("\n".join(creditos) + "\n")
    print("Créditos anotados em creditos.txt (bom colocar na descrição do vídeo).")
