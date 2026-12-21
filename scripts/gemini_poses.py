"""Animação por poses: cria a "pose B" das cenas que têm "animacao" no roteiro, editando os desenhos que
já existem (não gera cenas novas). Junta 4 desenhos num mosaico 2x2, pede ao Gemini o MESMO mosaico com só
o gesto mudado, corta, alinha com o original e guarda brutas/NNN_b.png. Fora da parte que mexeu, a pose B
fica idêntica à A (máscara de diferença), então o desenho não "treme" quando as duas se alternam.

No roteiro, em cada cena animada:
  "animacao": {"pose_b": "his right hand raised higher, waving", "modo": "alternar"}   # vai e volta
  "animacao": {"pose_b": "the door now wide open with more light", "modo": "mudar"}    # muda uma vez
  "animacao": {"pose_b": "the glow around the Bible brighter", "modo": "pulsar"}       # luz que pulsa, suave
Confira as poses: se o desenho inteiro "andou" (mudou mais de 40% do quadro), apague brutas/NNN_b.png.
Custo: 1 imagem por 4 cenas animadas (cerca de US$ 0,10 cada em 2K).
Uso: python scripts/gemini_poses.py producao/<pasta> [--cenas 2,5] [--refazer]"""
import base64, io
import numpy as np
from PIL import Image, ImageChops, ImageFilter
from comum import *
from gemini_grade import cortar   # mesma lógica de corte do mosaico

pasta = pasta_do_video()
rot = ler_roteiro(pasta)
est = ler_estilo(rot.get("estilo"))
modelo = est.get("modelo_grade") or env("GEMINI_GRADE_MODEL", "gemini-3.1-flash-image")
formato = "9:16" if rot.get("formato") == "9:16" else "16:9"
POS = ["top-left", "top-right", "bottom-left", "bottom-right"]
VAO = 24   # divisória branca entre os painéis


def montar(imgs):
    w, h = imgs[0].size
    grade = Image.new("RGB", (2 * w + VAO, 2 * h + VAO), "white")
    for i, im in enumerate(imgs):
        grade.paste(im.resize((w, h)), ((i % 2) * (w + VAO), (i // 2) * (h + VAO)))
    return grade


def deslocamento(a, b):
    """Translação (dx, dy) que leva b a coincidir com a (correlação de fase, em escala reduzida)."""
    k = 4
    A = np.asarray(a.convert("L").resize((a.width // k, a.height // k))).astype(np.float32)
    B = np.asarray(b.convert("L").resize((a.width // k, a.height // k))).astype(np.float32)
    F = np.fft.fft2(A - A.mean()) * np.conj(np.fft.fft2(B - B.mean()))
    r = np.fft.ifft2(F / (np.abs(F) + 1e-6)).real
    dy, dx = np.unravel_index(np.argmax(r), r.shape)
    if dy > r.shape[0] // 2: dy -= r.shape[0]
    if dx > r.shape[1] // 2: dx -= r.shape[1]
    return int(dx * k), int(dy * k)


def juntar(a, b):
    """Pose B final: o original A, com a pose nova só onde o desenho mudou."""
    b = b.resize(a.size, Image.LANCZOS)
    dx, dy = deslocamento(a, b)
    if abs(dx) < 60 and abs(dy) < 60:
        b = ImageChops.offset(b, dx, dy)
    dif = ImageChops.difference(a.convert("L").filter(ImageFilter.GaussianBlur(3)),
                                b.convert("L").filter(ImageFilter.GaussianBlur(3))).point(lambda v: 255 if v > 30 else 0)
    dif = dif.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(41)).filter(ImageFilter.GaussianBlur(14))
    area = np.asarray(dif).mean() / 255
    return Image.composite(b, a, dif), area


cenas, refazer = cenas_selecionadas(rot)
faltam = [c for c in cenas if (c.get("animacao") or {}).get("pose_b")
          and (pasta / "brutas" / f"{num(c['n'])}.png").exists()
          and (refazer or "--refazer" in sys.argv or not (pasta / "brutas" / f"{num(c['n'])}_b.png").exists())]
print(f"{len(faltam)} poses em {-(-len(faltam) // 4)} mosaicos ({modelo})")
(pasta / "grades").mkdir(exist_ok=True)
for i in range(0, len(faltam), 4):
    grupo = faltam[i:i + 4]
    originais = [Image.open(pasta / "brutas" / f"{num(c['n'])}.png").convert("RGB") for c in grupo]
    while len(originais) < 4:
        originais.append(originais[0])
    entrada = montar(originais)
    buf = io.BytesIO(); entrada.save(buf, "PNG")
    mudar = "\n".join(f"Panel {k + 1} ({POS[k]}): {c['animacao']['pose_b']}" for k, c in enumerate(grupo))
    texto = ("This image is a 2x2 grid of four separate pencil-sketch panels divided by thin white gutters. "
             "Return the SAME 2x2 grid at the same size with the same gutters. In every panel keep the drawing identical: "
             "same characters, faces, clothes, lines, shading, colors, background, framing and position. "
             "Change ONLY the small detail described for that panel, like the next frame of a hand-drawn animation:\n"
             f"{mudar}\n" + "".join(f"Panel {k + 1}: unchanged.\n" for k in range(len(grupo), 4)) +
             "No text, no letters, no new objects.")
    for tentativa in range(2):
        resp = gemini_post(f"models/{modelo}:generateContent",
                           {"contents": [{"parts": [{"inlineData": {"mimeType": "image/png", "data": base64.b64encode(buf.getvalue()).decode()}},
                                                    {"text": texto}]}],
                            "generationConfig": {"imageConfig": {"aspectRatio": formato, "imageSize": "2K"}}})
        partes = [p for p in resp["candidates"][0]["content"]["parts"] if "inlineData" in p]
        if not partes:
            continue
        saida = Image.open(io.BytesIO(base64.b64decode(partes[0]["inlineData"]["data"]))).convert("RGB")
        saida.save(pasta / "grades" / f"poses_{num(grupo[0]['n'])}.png")
        cortes = cortar(saida)
        if all(abs(c.width / c.height - originais[0].width / originais[0].height) < 0.35 for c in cortes):
            break
        print("  mosaico fora da proporção; tentando de novo")
    else:
        print(f"  Aviso: sem poses para {[c['n'] for c in grupo]}"); continue
    for c, a, b in zip(grupo, originais, cortes):
        final, area = juntar(a, b)
        final.save(pasta / "brutas" / f"{num(c['n'])}_b.png")
        print(f"  cena {num(c['n'])}: pose B pronta (mudou {area:.0%} do quadro)")
