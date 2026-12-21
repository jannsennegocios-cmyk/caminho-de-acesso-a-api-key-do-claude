"""Narração GRATUITA de cada cena com o Piper (voz neural que roda no próprio computador, sem chave e sem custo).
Saída: audio/001.wav, audio/002.wav ... (mesmo formato que o gemini_tts.py; depois rode alinhar.py).
Uso: python scripts/piper_tts.py producao/<pasta> [--cenas 2,5] [--voz pt_BR-faber-medium] [--ritmo 1.05]
--ritmo: acima de 1 fala mais devagar (1.0 = normal). A voz é baixada na primeira vez (cerca de 60 MB) para vozes/."""
import subprocess, requests
from comum import *

pasta = pasta_do_video()
rot = ler_roteiro(pasta)
voz = sys.argv[sys.argv.index("--voz") + 1] if "--voz" in sys.argv else "pt_BR-faber-medium"
ritmo = sys.argv[sys.argv.index("--ritmo") + 1] if "--ritmo" in sys.argv else "1.05"
cenas, refazer = cenas_selecionadas(rot)

idioma, regiao = voz.split("-")[0], voz.split("-")[0].split("_")[0]
nome, qualidade = voz.split("-")[1], voz.split("-")[2]
pasta_vozes = RAIZ / "vozes"; pasta_vozes.mkdir(exist_ok=True)
modelo = pasta_vozes / f"{voz}.onnx"
for arq in (modelo, Path(f"{modelo}.json")):
    if not arq.exists():
        url = f"https://huggingface.co/rhasspy/piper-voices/resolve/main/{regiao}/{idioma}/{nome}/{qualidade}/{arq.name}"
        print(f"Baixando a voz {arq.name}...")
        r = requests.get(url, timeout=300)
        if r.status_code != 200:
            sys.exit(f"Não consegui baixar a voz ({r.status_code}): {url}")
        arq.write_bytes(r.content)

piper = Path(sys.executable).parent / "piper"
for c in cenas:
    destino = pasta / "audio" / f"{num(c['n'])}.wav"
    if destino.exists() and not refazer:
        continue
    subprocess.run([str(piper), "-m", str(modelo), "-f", str(destino), "--length-scale", ritmo],
                   input=c["narracao"].encode("utf-8"), check=True, capture_output=True)
    print(f"narração {num(c['n'])} ok (Piper, {voz})")
print("Narrações prontas em", pasta / "audio")
