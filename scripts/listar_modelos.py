"""Lista os modelos do Gemini liberados para a sua chave: imagem, voz (TTS) e vídeo (Veo).
Use para conferir ou trocar os nomes GEMINI_IMAGE_MODEL, GEMINI_TTS_MODEL e GEMINI_VEO_MODEL do .env.
Uso: python scripts/listar_modelos.py"""
import requests
from comum import *

r = requests.get(f"{GEMINI}/models", params={"pageSize": 1000}, headers={"x-goog-api-key": env("GEMINI_API_KEY")}, timeout=60)
if r.status_code >= 400:
    sys.exit(f"Erro da Gemini API ({r.status_code}): {r.text[:600]}")
nomes = [m["name"].removeprefix("models/") for m in r.json().get("models", [])]

grupos = {
    "Imagem (GEMINI_IMAGE_MODEL)": [n for n in nomes if "image" in n or "imagen" in n],
    "Voz (GEMINI_TTS_MODEL)": [n for n in nomes if "tts" in n],
    "Vídeo (GEMINI_VEO_MODEL)": [n for n in nomes if "veo" in n],
}
atuais = {k: os.getenv(k, "") for k in ("GEMINI_IMAGE_MODEL", "GEMINI_TTS_MODEL", "GEMINI_VEO_MODEL")}
for titulo, lista in grupos.items():
    print(f"\n{titulo}:")
    for n in lista:
        print(f"  {n}{'   <- no seu .env' if n in atuais.values() else ''}")
    if not lista:
        print("  (nenhum liberado para esta chave)")

for var, valor in atuais.items():
    if valor and valor not in nomes:
        print(f"\nAtenção: {var}={valor} não está liberado para esta chave. Troque no .env por um nome da lista.")
if not grupos["Vídeo (GEMINI_VEO_MODEL)"]:
    print("\nSem Veo: ative o faturamento do projeto no Google Cloud (capítulo 4.1 do guia) e rode de novo.")
