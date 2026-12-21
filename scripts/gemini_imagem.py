"""Gera as imagens das cenas (fonte_imagem = "gerar") e a base da thumbnail com o Gemini.
Saída: brutas/001.png ... e thumb_base.png. Depois rode preparar_imagens.py para cortar e numerar.
Uso: python scripts/gemini_imagem.py producao/<pasta> [--cenas 2,5] [--so-thumb]"""
import base64
from comum import *

pasta = pasta_do_video()
rot = ler_roteiro(pasta)
est = ler_estilo(rot.get("estilo"))
modelo = env("GEMINI_IMAGE_MODEL")
formato = "9:16" if rot.get("formato") == "9:16" else "16:9"
ORIENT = {"9:16": "vertical 9:16 portrait composition", "16:9": "horizontal 16:9 widescreen composition"}


def gerar(prompt, destino, proporcao=formato):
    # A proporção vai como parâmetro (imageConfig); só no texto, o modelo devolve imagem quadrada.
    texto = f"{est['prefixo_imagem']} {prompt}. {ORIENT[proporcao]}. {est['negativo']}."
    resp = gemini_post(f"models/{modelo}:generateContent",
                       {"contents": [{"parts": [{"text": texto}]}],
                        "generationConfig": {"imageConfig": {"aspectRatio": proporcao}}})
    for parte in resp["candidates"][0]["content"]["parts"]:
        if "inlineData" in parte:
            destino.write_bytes(base64.b64decode(parte["inlineData"]["data"]))
            return
    sys.exit(f"O modelo não devolveu imagem para: {prompt[:80]}")


if "--so-thumb" not in sys.argv:
    cenas, refazer = cenas_selecionadas(rot)
    for c in cenas:
        if c.get("fonte_imagem", "gerar") != "gerar" or c.get("imagem_de"):
            continue   # "imagem_de": a cena reaproveita a imagem de outra (preparar_imagens.py copia)
        destino = pasta / "brutas" / f"{num(c['n'])}.png"
        if destino.exists() and not refazer:
            continue
        gerar(c["imagem_prompt"], destino)
        print(f"imagem {num(c['n'])} ok")

thumb = rot.get("thumbnail", {})
if thumb.get("prompt") and (not (pasta / "thumb_base.png").exists() or "--so-thumb" in sys.argv):
    gerar(thumb["prompt"] + ", eye-catching YouTube thumbnail, strong focal subject, high contrast, empty area for title text",
          pasta / "thumb_base.png", "16:9")   # a thumbnail é sempre 1280x720
    print("base da thumbnail ok")
