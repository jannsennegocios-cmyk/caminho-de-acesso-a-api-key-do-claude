"""Anima cenas com o Veo (Gemini). Cenas com "animar": true.
- Se a cena já tem imagens/NNN.png: anima a própria imagem (imagem -> vídeo), mantendo o visual do estilo.
- Se não tem: cria o clipe só pelo texto (video_prompt ou imagem_prompt).
Saída: clipes/NNN.mp4. Veo é a etapa mais cara e mais lenta (minutos por clipe).
Uso: python scripts/animar.py producao/<pasta> [--cenas 2,5]
ATENÇÃO: confira o formato atual da requisição em ai.google.dev/gemini-api/docs/video
(o campo da imagem inicial pode mudar entre versões do Veo)."""
import base64
from comum import *

pasta = pasta_do_video()
rot = ler_roteiro(pasta)
est = ler_estilo(rot.get("estilo"))
modelo = env("GEMINI_VEO_MODEL")
aspecto = "9:16" if rot.get("formato") == "9:16" else "16:9"
cenas, refazer = cenas_selecionadas(rot)

for c in [c for c in cenas if c.get("animar")]:
    n = num(c["n"])
    destino = pasta / "clipes" / f"{n}.mp4"
    if destino.exists() and not refazer:
        continue
    movimento = c.get("video_prompt") or f"Subtle cinematic camera movement, gentle natural motion. {c['imagem_prompt']}"
    instancia = {"prompt": f"{est['prefixo_imagem']} {movimento}. No text, no subtitles."}
    img = pasta / "imagens" / f"{n}.png"
    if img.exists():
        instancia["image"] = {"bytesBase64Encoded": base64.b64encode(img.read_bytes()).decode(), "mimeType": "image/png"}
    op = gemini_post(f"models/{modelo}:predictLongRunning",
                     {"instances": [instancia], "parameters": {"aspectRatio": aspecto}}, timeout=180)
    print(f"cena {n}: gerando no Veo ({'imagem' if img.exists() else 'texto'})...")
    while True:
        time.sleep(15)
        st = gemini_get(op["name"])
        if st.get("done"):
            break
    if "error" in st:
        print(f"cena {n}: o Veo recusou ou falhou: {st['error'].get('message')}"); continue
    uri = st["response"]["generateVideoResponse"]["generatedSamples"][0]["video"]["uri"]
    video = requests.get(uri, headers={"x-goog-api-key": env("GEMINI_API_KEY")}, timeout=600, allow_redirects=True)
    video.raise_for_status()
    destino.write_bytes(video.content)
    print(f"cena {n}: clipe ok")
