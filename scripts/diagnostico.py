"""Diagnóstico do vídeo final contra os padrões da central (rode no fim de toda produção e entregue ao usuário).
Confere: resolução e codecs, duração, tamanho, volume (LUFS e pico), silêncios longos, texto na tela = narração
inteira, velocidade de leitura, uma imagem por cena (sem repetidas), ritmo das cenas, cenas animadas e
equilíbrio de cor. Grava <pasta>/diagnostico.md.
Uso: python scripts/diagnostico.py producao/<pasta> [video.mp4]"""
import hashlib, json, re, subprocess, unicodedata
import numpy as np
from PIL import Image
from comum import *
from volume_youtube import medir

pasta = pasta_do_video()
rot = ler_roteiro(pasta)
tl = json.loads((pasta / "timeline.json").read_text(encoding="utf-8"))
video = Path(sys.argv[2]) if len(sys.argv) > 2 else pasta / "video_final.mp4"
linhas, falhas = [], 0


def item(ok, nome, detalhe):
    global falhas
    falhas += 0 if ok else 1
    linhas.append(f"| {'OK' if ok else 'ATENÇÃO'} | {nome} | {detalhe} |")


def norm(t):
    t = unicodedata.normalize("NFD", t.lower())
    return [w for w in re.sub(r"[^a-z0-9 ]", " ", "".join(ch for ch in t if not unicodedata.combining(ch))).split() if w]


info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate:format=duration,size",
                                  "-of", "json", str(video)], capture_output=True, text=True).stdout)
v = next(s for s in info["streams"] if s["codec_type"] == "video")
a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
dur = float(info["format"]["duration"])
item((v["width"], v["height"]) in ((1920, 1080), (1080, 1920)), "Resolução", f"{v['width']}x{v['height']}, {v['codec_name']}, {v['r_frame_rate']} fps")
item(a is not None and a["codec_name"] == "aac", "Áudio", a["codec_name"] if a else "sem áudio")
item(abs(dur - tl["duracao_total"]) < 0.5, "Duração", f"{dur:.1f} s (timeline {tl['duracao_total']:.1f} s)")
item(int(info["format"]["size"]) < 256 * 2**30, "Tamanho", f"{int(info['format']['size']) / 2**20:.0f} MB")

m = medir(video)
item(-15.5 <= float(m["input_i"]) <= -12.5, "Volume (YouTube -14 LUFS)", f"{m['input_i']} LUFS")
item(float(m["input_tp"]) <= -1.0, "Pico (até -1 dBTP)", f"{m['input_tp']} dBTP")
sil = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(video), "-af", "silencedetect=n=-45dB:d=2.5", "-f", "null", "-"],
                     capture_output=True, text=True).stderr
longos = re.findall(r"silence_duration: ([\d.]+)", sil)
item(not longos, "Silêncios longos (> 2,5 s)", ", ".join(f"{float(x):.1f} s" for x in longos) or "nenhum")

roteiro = norm(" ".join(c["narracao"] for c in rot["cenas"]))
tela = norm(" ".join(p["w"] for p in tl["palavras"]))
item(roteiro == tela, "Texto na tela = narração inteira", f"{len(tela)} de {len(roteiro)} palavras"
     + ("" if roteiro == tela else " (diferente do roteiro)"))
pps = len(tela) / dur
item(pps <= 3.5, "Velocidade de leitura", f"{pps:.1f} palavras/s")

cenas = tl["cenas"]
item(len(cenas) == len(rot["cenas"]), "Uma cena por bloco de texto", f"{len(cenas)} cenas")
hashes = {}
for c in cenas:
    if c.get("imagem"):
        hashes.setdefault(hashlib.md5((pasta / c["imagem"]).read_bytes()).hexdigest(), []).append(c["n"])
rep = [v for v in hashes.values() if len(v) > 1]
item(not rep, "Imagens repetidas", "nenhuma" if not rep else "; ".join(map(str, rep)))
d = [c["duracao"] for c in cenas]
item(max(d) <= 10, "Ritmo das cenas", f"média {np.mean(d):.1f} s, maior {max(d):.1f} s")
anim = sum(1 for c in cenas if c.get("imagem_b") or c.get("clipe"))
item(anim >= len(cenas) * 0.2, "Cenas animadas", f"{anim} de {len(cenas)} ({anim / len(cenas):.0%})")
sat = [np.asarray(Image.open(pasta / c["imagem"]).convert("HSV").resize((192, 108)))[..., 1].mean() / 255
       for c in cenas if c.get("imagem")]
maior_seq, seq = 1, 1
for x, y in zip(sat, sat[1:]):
    seq = seq + 1 if abs(x - y) < 0.05 else 1
    maior_seq = max(maior_seq, seq)
item(maior_seq <= 3, "Cor equilibrada (alternância)", f"saturação {min(sat):.2f} a {max(sat):.2f}; maior sequência parecida: {maior_seq} cenas")

texto = (f"# Diagnóstico: {rot.get('titulo', pasta.name)}\n\n| Resultado | Item | Detalhe |\n|---|---|---|\n"
         + "\n".join(linhas) + f"\n\n{'Tudo dentro dos padrões.' if not falhas else f'{falhas} item(ns) para olhar.'}\n")
(pasta / "diagnostico.md").write_text(texto, encoding="utf-8")
print(texto)
