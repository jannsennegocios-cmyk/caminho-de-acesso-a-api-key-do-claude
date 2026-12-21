"""Narração de cada cena com o Gemini TTS -> audio/001.wav, audio/002.wav ...
Uso: python scripts/gemini_tts.py producao/<pasta> [--cenas 2,5]"""
import base64, wave
from comum import *

pasta = pasta_do_video()
rot = ler_roteiro(pasta)
est = ler_estilo(rot.get("estilo"))
modelo = rot.get("modelo_voz") or est.get("modelo_voz") or env("GEMINI_TTS_MODEL")
voz = rot.get("voz") or est.get("voz") or env("GEMINI_TTS_VOICE", "Kore")
idioma = rot.get("idioma", "pt-BR")
cenas, refazer = cenas_selecionadas(rot)

for c in cenas:
    destino = pasta / "audio" / f"{num(c['n'])}.wav"
    if destino.exists() and not refazer:
        continue
    if modelo.startswith("gemini-2"):
        # Modelos 2.5: seguem as notas de direção (tom e emoção) sem lê-las.
        notas = (est["tom_narracao"].rstrip(". ") + f". Idioma: {idioma}."
                 + (f" Emoção: {c['emocao']}." if c.get("emocao") else ""))
        texto = f"## NOTAS DE DIREÇÃO\n{notas}\n\n## TRANSCRIÇÃO\n{c['narracao']}"
    else:
        # Modelos 3.x (ex.: gemini-3.8-flash-tts): leem em voz alta qualquer instrução junto do texto
        # (testado: notas, dois-pontos e colchetes). Vai só o texto; o tom vem da voz escolhida.
        texto = c["narracao"]
    resp = gemini_post(f"models/{modelo}:generateContent", {
        "contents": [{"parts": [{"text": texto}]}],
        "generationConfig": {"responseModalities": ["AUDIO"],
                             "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voz}}}}})
    audio = base64.b64decode(resp["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
    if audio[:4] == b"RIFF":                        # modelos novos (ex.: gemini-3.8-flash-tts): já vem em WAV
        destino.write_bytes(audio)
    else:                                           # modelos 2.5: PCM 16-bit, 24 kHz, mono, sem cabeçalho
        with wave.open(str(destino), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(audio)
    print(f"narração {num(c['n'])} ok ({voz})")
print("Narrações prontas em", pasta / "audio")
