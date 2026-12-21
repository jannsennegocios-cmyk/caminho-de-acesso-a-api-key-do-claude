"""Sincroniza tudo com a narração.
- Junta audio/001.wav, 002.wav ... (com a pausa do estilo entre as cenas) em narracao.wav.
- Calcula quando cada cena começa e termina: a imagem N fica na tela exatamente enquanto a fala N acontece.
- Descobre o tempo de cada palavra (Whisper, grátis e local) para legendas palavra por palavra.
- Gera timeline.json (usado na montagem) e legendas.srt (para o YouTube ou editores).
Uso: python scripts/alinhar.py producao/<pasta> [--sem-whisper]"""
import re, tempfile, wave
from comum import *

pasta = pasta_do_video()
rot = ler_roteiro(pasta)
est = ler_estilo(rot.get("estilo"))
W, H = dimensoes(rot.get("formato"))
FPS, TAXA = 30, 48000
pausa = float(est.get("pausa_entre_cenas", 0.35))
if rot.get("narracao_unica"):   # narração única do usuário: as pausas já estão no áudio
    pausa = 0.0
leg = est["legenda"]

whisper = None
if "--sem-whisper" not in sys.argv:
    try:
        from faster_whisper import WhisperModel
        whisper = WhisperModel(os.getenv("WHISPER_MODEL", "small"), device="cpu", compute_type="int8")
    except Exception as e:  # sem Whisper: tempos estimados pelo tamanho das palavras
        print(f"Whisper indisponível ({e.__class__.__name__}); usando tempos estimados.")


def palavras_da_cena(arquivo, texto, inicio, dur):
    roteiro_pal = texto.split()
    ouvidas = []
    if whisper:
        try:   # o áudio vai já decodificado (16 kHz) para não depender da biblioteca PyAV
            import numpy as np
            bruto = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(arquivo), "-ac", "1", "-ar", "16000",
                                             "-f", "s16le", "-"])
            audio = np.frombuffer(bruto, np.int16).astype(np.float32) / 32768.0
            segs, _ = whisper.transcribe(audio, language=rot.get("idioma", "pt-BR")[:2],
                                         word_timestamps=True, initial_prompt=texto)
            ouvidas = [w for s in segs for w in (s.words or [])]
        except Exception as e:
            print(f"  Whisper falhou nesta cena ({e.__class__.__name__}); usando tempos estimados.")
    if len(ouvidas) > len(roteiro_pal) * 1.5 + 3:     # bem mais fala que texto: a voz leu a instrução de tom?
        print(f"  AVISO: na cena {Path(arquivo).stem} a voz falou {len(ouvidas)} palavras, mas o roteiro tem "
              f"{len(roteiro_pal)}. Ouça o áudio; se ela leu a instrução de tom, refaça com "
              f"gemini_tts.py <pasta> --cenas {int(Path(arquivo).stem)}")
    if ouvidas and len(ouvidas) == len(roteiro_pal):   # mesmo número: tempos do Whisper, grafia do roteiro
        return [{"w": p, "inicio": round(inicio + w.start, 3), "fim": round(inicio + w.end, 3)}
                for p, w in zip(roteiro_pal, ouvidas)]
    if ouvidas:   # Whisper ouviu diferente: usa o trecho em que há fala e distribui as palavras do roteiro nele
        inicio, dur = inicio + ouvidas[0].start, max(ouvidas[-1].end - ouvidas[0].start, 0.3)
    pesos = [len(p) + 2 for p in roteiro_pal]
    total, t, saida = sum(pesos), inicio, []
    for p, peso in zip(roteiro_pal, pesos):
        d = dur * peso / total
        saida.append({"w": p, "inicio": round(t, 3), "fim": round(t + d, 3)}); t += d
    return saida


def ts(s):
    ms = int(round(s * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


tmp = Path(tempfile.mkdtemp())
silencio = b"\x00\x00" * int(TAXA * pausa)
cursor, cenas_tl, palavras, quadros = 0.0, [], [], []
mov_padrao = est.get("movimento_padrao", "zoom_in")
ciclo = est.get("ciclo_movimento") or ["zoom_in", "pan_dir", "zoom_out", "pan_esq"]

for i, c in enumerate(rot["cenas"]):
    n = num(c["n"])
    origem = pasta / "audio" / f"{n}.wav"
    if not origem.exists():
        sys.exit(f"Falta a narração da cena {n} (audio/{n}.wav). Rode gemini_tts.py antes.")
    norm = tmp / f"{n}.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(origem), "-ac", "1", "-ar", str(TAXA),
                    "-sample_fmt", "s16", str(norm)], check=True)
    with wave.open(str(norm)) as w:
        q = w.readframes(w.getnframes()); dur = w.getnframes() / TAXA
    ultima = i == len(rot["cenas"]) - 1
    resto = (0.8 if ultima else pausa) if not rot.get("narracao_unica") or ultima else 0.0
    quadros.append(q + (b"\x00\x00" * int(TAXA * resto) if ultima else silencio))
    mov = c.get("movimento") or mov_padrao
    if mov == "auto":
        mov = ciclo[i % len(ciclo)]
    clipe = pasta / "clipes" / f"{n}.mp4"
    imagem = pasta / "imagens" / f"{n}.png"
    cenas_tl.append({"n": c["n"], "inicio": round(cursor, 3), "fim_fala": round(cursor + dur, 3),
                     "fim": round(cursor + dur + resto, 3), "duracao": round(dur + resto, 3),
                     "imagem": f"imagens/{n}.png" if imagem.exists() else None,
                     "clipe": f"clipes/{n}.mp4" if clipe.exists() else None,
                     "imagem_b": f"imagens/{n}_b.png" if (pasta / "imagens" / f"{n}_b.png").exists() else None,
                     "animacao": (c.get("animacao") or {}).get("modo"),
                     "movimento": mov, "texto": c["narracao"], "texto_tela": c.get("texto_tela"), "qr": bool(c.get("qr"))})
    palavras += [{**p, "c": c["n"]} for p in palavras_da_cena(norm, c["narracao"], cursor, dur)]
    print(f"cena {n}: {cursor:7.2f}s -> {cursor + dur + resto:7.2f}s")
    cursor += dur + resto

with wave.open(str(pasta / "narracao.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(TAXA); w.writeframes(b"".join(quadros))

# legendas em blocos curtos (quantidade de palavras definida pelo estilo)
blocos, atual = [], []
for i, p in enumerate(palavras):
    atual.append(p)
    troca_cena = i + 1 < len(palavras) and palavras[i + 1]["c"] != p["c"]
    if len(atual) >= leg.get("palavras_por_bloco", 5) or re.search(r"[.!?;:,]$", p["w"]) or troca_cena:
        blocos.append(atual); atual = []
if atual:
    blocos.append(atual)
srt = []
for i, b in enumerate(blocos):
    fim = b[-1]["fim"]
    if i + 1 < len(blocos) and blocos[i + 1][0]["inicio"] - fim < 0.4:
        fim = blocos[i + 1][0]["inicio"]
    texto = " ".join(p["w"] for p in b)
    srt.append(f"{i + 1}\n{ts(b[0]['inicio'])} --> {ts(fim)}\n{texto.upper() if leg.get('maiusculas') else texto}\n")
(pasta / "legendas.srt").write_text("\n".join(srt), encoding="utf-8")

musica = None
if rot.get("musica"):
    for base in (pasta, RAIZ / "musicas"):
        if (base / rot["musica"]).exists():
            musica = str((base / rot["musica"]).resolve()); break
    if not musica:
        print(f"Aviso: música {rot['musica']} não encontrada em musicas/; o vídeo sai sem trilha.")

salvar_json(pasta / "timeline.json", {
    "fps": FPS, "largura": W, "altura": H, "duracao_total": round(cursor, 3),
    "estilo": est["nome"], "titulo": rot.get("titulo", ""), "narracao": "narracao.wav",
    "musica": musica, "musica_volume": rot.get("musica_volume", 0.12),
    "cenas": cenas_tl, "palavras": palavras, "qr_imagem": rot.get("qr_imagem")})
from volume_youtube import normalizar   # volume no padrão do YouTube (-14 LUFS)
normalizar(pasta / "narracao.wav")
print(f"Duração total: {cursor:.1f}s. Gerados narracao.wav, timeline.json e legendas.srt.")
