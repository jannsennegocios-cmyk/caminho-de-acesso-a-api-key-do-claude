"""Motor rápido (FFmpeg): monta o vídeo a partir do timeline.json.
Cada imagem ganha movimento (zoom/pan) e fica na tela exatamente durante a sua fala.
Clipes (Veo ou Pexels) entram no lugar da imagem. Narração + música com abaixamento automático
(a música baixa quando a voz fala). Legendas no estilo escolhido, gravadas no vídeo.
Uso: python scripts/montar.py producao/<pasta> [--sem-legenda] [--rascunho]
--rascunho: 720p e mais rápido, para conferir o ritmo antes do render final."""
import math, shutil, tempfile
from comum import *

pasta = pasta_do_video()
tl = json.loads((pasta / "timeline.json").read_text(encoding="utf-8"))
est = ler_estilo(tl["estilo"])
leg = est["legenda"]
W, H, FPS = tl["largura"], tl["altura"], tl["fps"]
if "--rascunho" in sys.argv:
    W, H = (W * 2 // 3) // 2 * 2, (H * 2 // 3) // 2 * 2
X264 = ["-c:v", "libx264", "-preset", "veryfast" if "--rascunho" in sys.argv else "medium", "-crf", "20",
        "-pix_fmt", "yuv420p", "-r", str(FPS)]
tmp = Path(tempfile.mkdtemp())


def movimento(mov, n):
    centro = "x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
    return {
        "zoom_in": f"z='1+0.15*on/{n}':{centro}",
        "zoom_out": f"z='1.15-0.15*on/{n}':{centro}",
        "pan_dir": f"z='1.12':x='(iw-iw/zoom)*on/{n}':y='ih/2-(ih/zoom/2)'",
        "pan_esq": f"z='1.12':x='(iw-iw/zoom)*(1-on/{n})':y='ih/2-(ih/zoom/2)'",
    }.get(mov, f"z='1':{centro}")


partes = []
for c in tl["cenas"]:
    n = num(c["n"]); d = c["duracao"]; quadros = math.ceil(d * FPS)
    saida = tmp / f"{n}.mp4"
    if c.get("clipe"):
        cmd = ["-stream_loop", "-1", "-i", str(pasta / c["clipe"]), "-t", f"{d:.3f}", "-an",
               "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}"]
    elif c.get("imagem"):
        cmd = ["-loop", "1", "-framerate", str(FPS), "-t", f"{d:.3f}", "-i", str(pasta / c["imagem"]),
               "-vf", f"scale={W * 2}:{H * 2},zoompan={movimento(c['movimento'], quadros)}:d=1:s={W}x{H}:fps={FPS}"]
    else:
        sys.exit(f"A cena {n} não tem imagem nem clipe. Rode preparar_imagens.py.")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *cmd, "-frames:v", str(quadros), *X264, str(saida)], check=True)
    partes.append(saida)
    print(f"cena {n} montada ({d:.1f}s, {c.get('clipe') and 'clipe' or c['movimento']})")

(tmp / "lista.txt").write_text("".join(f"file '{p}'\n" for p in partes))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(tmp / "lista.txt"),
                "-c", "copy", str(tmp / "visual.mp4")], check=True)


def ass_cor(hexcor, alfa="00"):
    h = hexcor.lstrip("#"); return f"&H{alfa}{h[4:6]}{h[2:4]}{h[0:2]}".upper()


entradas = ["-i", str(tmp / "visual.mp4"), "-i", str(pasta / tl["narracao"])]
if tl.get("musica"):
    entradas += ["-stream_loop", "-1", "-i", tl["musica"]]
    vol = tl.get("musica_volume", 0.12) * 2
    audio = (f"[1:a]asplit=2[voz][chave];[2:a]volume={vol}[m];"
             f"[m][chave]sidechaincompress=threshold=0.03:ratio=6:attack=30:release=500[mf];"
             f"[voz][mf]amix=inputs=2:duration=first:normalize=0[a]")
else:
    audio = "[1:a]anull[a]"

video = "[0:v]null[v]"
if "--sem-legenda" not in sys.argv and (pasta / "legendas.srt").exists():
    shutil.copy(pasta / "legendas.srt", tmp / "legendas.srt")
    vertical = H > W   # libass mede em uma tela virtual de 288 de altura
    tam_fonte = leg["tamanho"] * (0.45 if not vertical else 0.26)
    estilo_ass = ",".join([
        f"Fontname={leg['fonte']}", f"Fontsize={round(tam_fonte)}",
        f"PrimaryColour={ass_cor(leg['cor'])}", "OutlineColour=&H00000000", "BorderStyle=1",
        "Outline=3", "Shadow=1", "Bold=1", f"Alignment={5 if leg['posicao'] == 'centro' else 2}",
        f"MarginV={70 if vertical else 30}", "MarginL=20", "MarginR=20"])
    video = (f"[0:v]subtitles=legendas.srt:fontsdir='{RAIZ / 'fontes'}':"
             f"force_style='{estilo_ass}'[v]")

destino = pasta / ("rascunho.mp4" if "--rascunho" in sys.argv else "video_final.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", *entradas, "-filter_complex", f"{video};{audio}",
                "-map", "[v]", "-map", "[a]", *X264, "-c:a", "aac", "-b:a", "192k",
                "-t", f"{tl['duracao_total']:.3f}", "-movflags", "+faststart", str(destino)],
               check=True, cwd=tmp)
print("Vídeo pronto:", destino)
