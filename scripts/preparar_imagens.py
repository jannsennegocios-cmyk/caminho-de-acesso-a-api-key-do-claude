"""Organiza, corta e numera as imagens do vídeo.

1. Imagens suas: coloque em producao/<pasta>/entrada/ (qualquer nome). Elas são ordenadas pelo nome
   e numeradas para as cenas com fonte_imagem = "minha" (ou para todas as cenas, se nenhuma for "minha").
2. Toda imagem em brutas/ (geradas, suas ou do Pexels) é cortada no formato do vídeo (16:9 ou 9:16),
   redimensionada e salva como imagens/001.png, 002.png ... na ordem das cenas.
3. Cria imagens/indice.csv: número, origem e o trecho da narração de cada imagem.
Uso: python scripts/preparar_imagens.py producao/<pasta> [--foco topo|centro|baixo]"""
import csv, re, shutil
from PIL import Image, ImageOps
from comum import *
from colorir import enquadrar, colorir, colorir_nivel

pasta = pasta_do_video()
rot = ler_roteiro(pasta)
W, H = dimensoes(rot.get("formato"))
foco = {"topo": (0.5, 0.2), "baixo": (0.5, 0.8)}.get(
    sys.argv[sys.argv.index("--foco") + 1] if "--foco" in sys.argv else "centro", (0.5, 0.5))
EXT = (".png", ".jpg", ".jpeg", ".webp")
est = ler_estilo(rot.get("estilo"))
ENQUADRAR, COR = est.get("enquadrar", False), est.get("cor_parcial", False)


def ordem_natural(p):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", p.name)]


# 1) importar imagens próprias
entrada = pasta / "entrada"
minhas = sorted([p for p in entrada.iterdir() if p.suffix.lower() in EXT], key=ordem_natural) if entrada.is_dir() else []
pedidas = [c for c in rot["cenas"] if c.get("fonte_imagem") == "minha"]
if minhas or pedidas:
    # Cenas marcadas como "minha" recebem as fotos; sem marcação, as fotos vão para as cenas em ordem.
    alvo = pedidas or rot["cenas"]
    for c, arq in zip(alvo, minhas):
        for velho in (pasta / "brutas").glob(f"{num(c['n'])}.*"):
            velho.unlink()
        shutil.copy(arq, pasta / "brutas" / f"{num(c['n'])}{arq.suffix.lower()}")
        c["fonte_imagem"] = "minha"
        print(f"{arq.name} -> cena {num(c['n'])}")
    if len(minhas) < len(alvo):
        print(f"Aviso: {len(alvo) - len(minhas)} cena(s) ficaram sem imagem sua.")
    salvar_json(pasta / "roteiro.json", rot)

# 3) cortar e numerar
faltando, linhas = [], []
# 2) cenas que reaproveitam a imagem de outra ("imagem_de": número da cena): copia a bruta de lá
for c in rot["cenas"]:
    if c.get("imagem_de"):
        origem = [p for p in (pasta / "brutas").glob(f"{num(c['imagem_de'])}.*") if p.suffix.lower() in EXT]
        if origem:
            for velho in (pasta / "brutas").glob(f"{num(c['n'])}.*"):
                velho.unlink()
            shutil.copy(origem[0], pasta / "brutas" / f"{num(c['n'])}{origem[0].suffix.lower()}")

for c in rot["cenas"]:
    n = num(c["n"])
    fontes = [p for p in (pasta / "brutas").glob(f"{n}.*") if p.suffix.lower() in EXT and "_b" not in p.stem]
    tem_clipe = (pasta / "clipes" / f"{n}.mp4").exists()
    if not fontes:
        if not tem_clipe:
            faltando.append(n)
        linhas.append([n, "clipe" if tem_clipe else "FALTANDO", c["narracao"][:90]])
        continue
    nivel = c.get("cor") or ("cor" if (len(linhas) % 2 == 0) else "mono")   # alternar: 1ª cor, 2ª mono, ...

    def tratar(arq, caixa=None):
        img = ImageOps.exif_transpose(Image.open(arq)).convert("RGB")
        if ENQUADRAR:   # acha o desenho, centraliza e amplia (o corte fica na proporção do vídeo)
            img = ImageOps.fit(img, (round(img.height * W / H), img.height), Image.LANCZOS) if abs(img.width / img.height - W / H) > 0.02 else img
            img, caixa = enquadrar(img, (W, H), caixa, None if caixa else c.get("enquadre"))
        else:
            img = ImageOps.fit(img, (W, H), Image.LANCZOS, centering=foco)
        if COR == "alternar":
            img = colorir_nivel(img, nivel)
        elif COR:
            img = colorir(img)
        return img, caixa

    img, caixa = tratar(fontes[0])
    img.save(pasta / "imagens" / f"{n}.png", compress_level=3)   # rápido; optimize=True levava ~5 s por imagem
    # pose B (animação): mesmo corte da pose A, para o personagem não "pular"
    pose_b = [p for p in (pasta / "brutas").glob(f"{n}_b.*") if p.suffix.lower() in EXT]
    if pose_b:
        tratar(pose_b[0], caixa if ENQUADRAR else None)[0].save(pasta / "imagens" / f"{n}_b.png", compress_level=3)
    linhas.append([n, c.get("fonte_imagem", "gerar"), c["narracao"][:90]])

with open(pasta / "imagens" / "indice.csv", "w", newline="", encoding="utf-8") as f:
    csv.writer(f).writerows([["numero", "origem", "narracao"]] + linhas)
print(f"Imagens prontas em {pasta / 'imagens'} ({W}x{H}).")
if faltando:
    print("Cenas sem imagem nem clipe:", ", ".join(faltando))
    sys.exit(1)
