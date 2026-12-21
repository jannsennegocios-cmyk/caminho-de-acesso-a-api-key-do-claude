"""Gera as imagens das cenas em mosaicos 2x2: 4 cenas por chamada do Gemini, depois corta cada painel.
Custa cerca de 1/4 de gerar uma imagem por cena e mantém o personagem mais parecido entre as cenas.
Saída: brutas/001.png ... (igual ao gemini_imagem.py). Depois rode preparar_imagens.py.
Uso: python scripts/gemini_grade.py producao/<pasta> [--cenas 2,5] [--tamanho 2K]"""
import base64, io
from PIL import Image
from comum import *

POS = ["top-left", "top-right", "bottom-left", "bottom-right"]


def gutter(perfil, n):
    """Acha a faixa clara (divisória) perto do meio; devolve (inicio, fim)."""
    meio = range(int(n * 0.4), int(n * 0.6))
    claros = [i for i in meio if perfil[i] > 238]
    if not claros:
        return n // 2, n // 2
    # maior sequência contínua
    melhor, atual = [claros[0]], [claros[0]]
    for i in claros[1:]:
        atual = atual + [i] if i == atual[-1] + 1 else [i]
        if len(atual) > len(melhor):
            melhor = atual
    return melhor[0], melhor[-1] + 1


def cortar(img):
    cinza = img.convert("L")
    w, h = cinza.size
    px = cinza.load()
    col = [sum(px[x, y] for y in range(0, h, 4)) / len(range(0, h, 4)) for x in range(w)]
    lin = [sum(px[x, y] for x in range(0, w, 4)) / len(range(0, w, 4)) for y in range(h)]
    x0, x1 = gutter(col, w)
    y0, y1 = gutter(lin, h)
    caixas = [(0, 0, x0, y0), (x1, 0, w, y0), (0, y1, x0, h), (x1, y1, w, h)]
    m = 6   # tira a borda da divisória
    return [img.crop((a + m * (a > 0), b + m * (b > 0), c - m * (c < w), d - m * (d < h))) for a, b, c, d in caixas]


def gerar(grupo, destino_grade):
    paineis = "\n".join(f"Panel {i + 1} ({POS[i]}): {c['imagem_prompt']}" for i, c in enumerate(grupo))
    for i in range(len(grupo), 4):   # sobra no último grupo: repete a 1ª cena com outro enquadramento
        paineis += f"\nPanel {i + 1} ({POS[i]}): {grupo[0]['imagem_prompt']}, seen from a different angle"
    texto = (f"A 2x2 grid of four separate illustration panels of equal size, each panel a {formato} frame, divided by thin "
             f"plain white gutters, the same character design in every panel. Style for every panel: {est['prefixo_imagem']}\n"
             f"{paineis}\n{est['negativo']}, no panel borders other than the white gutters.")
    for tentativa in range(2):
        resp = gemini_post(f"models/{modelo}:generateContent",
                           {"contents": [{"parts": [{"text": texto}]}],
                            "generationConfig": {"imageConfig": {"aspectRatio": formato, "imageSize": tamanho}}})
        for parte in resp["candidates"][0]["content"]["parts"]:
            if "inlineData" in parte:
                img = Image.open(io.BytesIO(base64.b64decode(parte["inlineData"]["data"]))).convert("RGB")
                img.save(destino_grade)
                cortes = cortar(img)
                prop = [c.width / c.height for c in cortes]
                alvo = 16 / 9 if formato == "16:9" else 9 / 16
                if all(abs(p - alvo) / alvo < 0.2 for p in prop):
                    return cortes
                print(f"  mosaico com painéis fora da proporção ({[round(p, 2) for p in prop]}); gerando de novo")
    sys.exit(f"Não consegui um mosaico 2x2 válido para as cenas {[c['n'] for c in grupo]}")


if __name__ == "__main__":
    pasta = pasta_do_video()
    rot = ler_roteiro(pasta)
    est = ler_estilo(rot.get("estilo"))
    modelo = est.get("modelo_grade") or env("GEMINI_GRADE_MODEL", "gemini-3.1-flash-image")
    tamanho = sys.argv[sys.argv.index("--tamanho") + 1] if "--tamanho" in sys.argv else "2K"
    formato = "9:16" if rot.get("formato") == "9:16" else "16:9"
    (pasta / "brutas").mkdir(exist_ok=True)
    (pasta / "grades").mkdir(exist_ok=True)


    cenas, refazer = cenas_selecionadas(rot)
    faltam = [c for c in cenas if c.get("fonte_imagem", "gerar") == "gerar" and not c.get("imagem_de")
              and c.get("imagem_prompt") and (refazer or not (pasta / "brutas" / f"{num(c['n'])}.png").exists())]
    print(f"{len(faltam)} imagens em {-(-len(faltam) // 4)} mosaicos ({modelo}, {tamanho})")
    for i in range(0, len(faltam), 4):
        grupo = faltam[i:i + 4]
        cortes = gerar(grupo, pasta / "grades" / f"grade_{num(grupo[0]['n'])}.png")
        for c, img in zip(grupo, cortes):
            img.save(pasta / "brutas" / f"{num(c['n'])}.png")
        print(f"mosaico {i // 4 + 1}: cenas {', '.join(num(c['n']) for c in grupo)} ok")
