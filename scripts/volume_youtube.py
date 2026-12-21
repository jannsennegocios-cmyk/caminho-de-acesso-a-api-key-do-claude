"""Deixa a narração no volume padrão do YouTube: -14 LUFS integrado, picos até -1,5 dBTP.
Aplica um filtro de graves (corta ruído abaixo de 70 Hz), compressão suave e normalização em duas passadas.
O alinhar.py chama isto sozinho no narracao.wav. Uso direto: python scripts/volume_youtube.py arquivo.wav"""
import json, re, shutil, subprocess, sys, tempfile
from pathlib import Path

PRE = "highpass=f=70,acompressor=threshold=-24dB:ratio=3:attack=8:release=200:makeup=4dB"
ALVO = "I=-14:TP=-1.5:LRA=11"


def medir(arq, filtro=""):
    saida = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(arq), "-af",
                            (filtro + "," if filtro else "") + f"loudnorm={ALVO}:print_format=json", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
    return json.loads(re.search(r"\{[^{}]*\}", saida[saida.rfind("Parsed_loudnorm"):], re.S).group(0))


def normalizar(arq):
    arq = Path(arq)
    m = medir(arq, PRE)
    filtro = (f"{PRE},loudnorm={ALVO}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
              f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    tmp = Path(tempfile.mkstemp(suffix=".wav")[1])
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(arq), "-af", filtro, "-ar", "48000", str(tmp)], check=True)
    shutil.move(tmp, arq)
    final = medir(arq)
    print(f"Volume YouTube: {final['input_i']} LUFS, pico {final['input_tp']} dBTP (alvo -14 LUFS, pico até -1,5)")


if __name__ == "__main__":
    normalizar(sys.argv[1])
