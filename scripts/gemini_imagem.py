"""Gera as imagens das cenas (fonte_imagem = "gerar") e a base da thumbnail com o Gemini.
Saída: brutas/001.png ... e thumb_base.png. Depois rode preparar_imagens.py para cortar e numerar.
Uso: python scripts/gemini_imagem.py producao/<pasta> [--cenas 2,5] [--so-thumb]"""
import base64
from comum import *

pasta = pasta_do_video()
rot = ler_roteiro(pasta)
est = ler_estilo(rot.get("estilo"))
modelo = env("GEMINI_IMAGE_MODEL")
orient = "vertical 9:16 portrait composition" if rot.get("formato") == "9:16" else "horizontal 16:9 widescreen composition"


def gerar(prompt, destino):
    texto = f"{est['prefixo_imagem']} {prompt}. {orient}. {est['negativo']}."
    resp = gemini_post(f"models/{modelo}:generateContent", {"contents": [{"parts": [{"text": texto}]}]})
    for parte in resp["candidates"][0]["content"]["parts"]:
        if "inlineData" in parte:
            destino.write_bytes(base64.b64decode(parte["inlineData"]["data"]))
            return
    sys.exit(f"O modelo não devolveu imagem para: {prompt[:80]}")


if "--so-thumb" not in sys.argv:
    cenas, refazer = cenas_selecionadas(rot)
    for c in cenas:
        if c.get("fonte_imagem", "gerar") != "gerar":
            continue
        destino = pasta / "brutas" / f"{num(c['n'])}.png"
        if destino.exists() and not refazer:
            continue
        gerar(c["imagem_prompt"], destino)
        print(f"imagem {num(c['n'])} ok")

thumb = rot.get("thumbnail", {})
if thumb.get("prompt") and (not (pasta / "thumb_base.png").exists() or "--so-thumb" in sys.argv):
    gerar(thumb["prompt"] + ", eye-catching YouTube thumbnail, strong focal subject, high contrast, empty area for title text",
          pasta / "thumb_base.png")
    print("base da thumbnail ok")
