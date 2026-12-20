"""Narração de cada cena com o Gemini TTS -> audio/001.wav, audio/002.wav ...
Uso: python scripts/gemini_tts.py producao/<pasta> [--cenas 2,5]"""
import base64, wave
from comum import *

pasta = pasta_do_video()
rot = ler_roteiro(pasta)
est = ler_estilo(rot.get("estilo"))
modelo = env("GEMINI_TTS_MODEL")
voz = rot.get("voz") or est.get("voz") or env("GEMINI_TTS_VOICE", "Kore")
idioma = rot.get("idioma", "pt-BR")
cenas, refazer = cenas_selecionadas(rot)

for c in cenas:
    destino = pasta / "audio" / f"{num(c['n'])}.wav"
    if destino.exists() and not refazer:
        continue
    instrucao = f"{est['tom_narracao']}."
    if c.get("emocao"):
        instrucao += f" Emoção desta parte: {c['emocao']}."
    texto = f"{instrucao} Leia exatamente o texto a seguir, em {idioma}, sem acrescentar nada:\n{c['narracao']}"
    resp = gemini_post(f"models/{modelo}:generateContent", {
        "contents": [{"parts": [{"text": texto}]}],
        "generationConfig": {"responseModalities": ["AUDIO"],
                             "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voz}}}}})
    pcm = base64.b64decode(resp["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
    with wave.open(str(destino), "wb") as w:        # Gemini TTS: PCM 16-bit, 24 kHz, mono
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
    print(f"narração {num(c['n'])} ok ({voz})")
print("Narrações prontas em", pasta / "audio")
