"""Usa a SUA narração (um arquivo único com o roteiro inteiro, gravado ou feito no AI Studio) no vídeo.
- Transcreve o arquivo com o Whisper (grátis, local), com o tempo de cada palavra.
- Acha no áudio onde começa a fala de cada cena, comparando as palavras ouvidas com as do roteiro.
- Corta o arquivo em audio/001.wav, 002.wav ... (as pausas naturais da sua narração ficam como estão).
Depois rode alinhar.py e render_remotion.py: as imagens e o texto na tela seguem a sua voz.
Uso: python scripts/sincronizar_narracao.py producao/<pasta> <arquivo de áudio (wav, mp3, m4a...)>"""
import difflib, re, unicodedata, wave
from comum import *

pasta = pasta_do_video()
rot = ler_roteiro(pasta)
args = [a for a in sys.argv[2:] if not a.startswith("--")]
if not args:
    sys.exit("Diga o arquivo da narração: python scripts/sincronizar_narracao.py producao/<pasta> minha_narracao.mp3")
arquivo = Path(args[0]).expanduser()
if not arquivo.exists():
    sys.exit(f"Não achei o arquivo {arquivo}")
TAXA = 48000


def norm(p):
    p = unicodedata.normalize("NFD", p.lower())
    p = "".join(ch for ch in p if unicodedata.category(ch) != "Mn")
    return re.sub(r"[^a-z0-9]", "", p)


# 1) áudio inteiro em 48 kHz mono (para cortar) e 16 kHz (para o Whisper)
import numpy as np
bruto48 = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(arquivo), "-ac", "1", "-ar", str(TAXA),
                                   "-f", "s16le", "-"])
total = len(bruto48) / 2 / TAXA
bruto16 = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(arquivo), "-ac", "1", "-ar", "16000",
                                   "-f", "s16le", "-"])
print(f"Narração: {total / 60:.1f} min. Transcrevendo com o Whisper (alguns minutos)...")
from faster_whisper import WhisperModel
modelo = WhisperModel(os.getenv("WHISPER_MODEL", "small"), device="cpu", compute_type="int8")
segs, _ = modelo.transcribe(np.frombuffer(bruto16, np.int16).astype(np.float32) / 32768.0,
                            language=rot.get("idioma", "pt-BR")[:2], word_timestamps=True,
                            condition_on_previous_text=False)   # evita pular ou repetir trechos em áudio longo
ouvidas = [w for s in segs for w in (s.words or []) if norm(w.word)]

# 2) palavras do roteiro, com a cena de cada uma
rot_pal, cena_de = [], []
for i, c in enumerate(rot["cenas"]):
    for p in c["narracao"].split():
        if norm(p):
            rot_pal.append(norm(p)); cena_de.append(i)
sm = difflib.SequenceMatcher(None, rot_pal, [norm(w.word) for w in ouvidas], autojunk=False)
par = {}
for a, b, n in sm.get_matching_blocks():
    for k in range(n):
        par[a + k] = b + k
print(f"Palavras do roteiro reconhecidas na narração: {100 * len(par) / max(len(rot_pal), 1):.0f}%")

# 3) início de cada cena = início da 1ª palavra reconhecida dela (recuando pelas não reconhecidas antes)
inicios, sem_par = [], []
media = max(total / max(len(rot_pal), 1), 0.2)
for i in range(len(rot["cenas"])):
    idx = [k for k, ci in enumerate(cena_de) if ci == i]
    achou = [k for k in idx if k in par and len(rot_pal[k]) >= 3] or [k for k in idx if k in par]
    if not achou:
        sem_par.append(i + 1)
        inicios.append(None); continue
    k = achou[0]
    inicios.append(max(0.0, ouvidas[par[k]].start - (k - idx[0]) * media))
# cenas sem nenhuma palavra reconhecida: reparte o tempo entre as vizinhas pelo número de palavras
npal = [len(c["narracao"].split()) for c in rot["cenas"]]
for i, v in enumerate(inicios):
    if v is None:
        ant_j = next((j for j in range(i - 1, -1, -1) if inicios[j] is not None), None)
        prox_j = next((j for j in range(i + 1, len(inicios)) if inicios[j] is not None), None)
        ant_t = inicios[ant_j] if ant_j is not None else 0.0
        prox_t = inicios[prox_j] if prox_j is not None else total
        a0 = ant_j if ant_j is not None else 0
        b0 = prox_j if prox_j is not None else len(inicios)
        feitas, todas = sum(npal[a0:i]), sum(npal[a0:b0])
        inicios[i] = ant_t + (prox_t - ant_t) * feitas / max(todas, 1)
inicios[0] = 0.0
for i in range(1, len(inicios)):   # nunca para trás
    inicios[i] = max(inicios[i], inicios[i - 1] + 0.3)
# corta um pouco antes da 1ª palavra, para o texto e a imagem entrarem junto com a fala
# e nunca antes do fim da última palavra reconhecida da cena anterior
fim_cena = {}
for k, h in par.items():
    fim_cena[cena_de[k]] = max(fim_cena.get(cena_de[k], 0.0), ouvidas[h].end)
QUADRO = 0.02   # janelas de 20 ms: silêncio = volume 35 dB abaixo do pico
amostras = np.frombuffer(bruto16, np.int16).astype(np.float32)
n_q = len(amostras) // 320
rms = np.sqrt((amostras[: n_q * 320].reshape(n_q, 320) ** 2).mean(axis=1)) + 1e-6
silencioso = list(20 * np.log10(rms / rms.max()) < -35)
cortes = [0.0]
for i in range(1, len(inicios)):
    c = max(inicios[i - 1] + 0.3, inicios[i] - 0.12)
    fim_ant = fim_cena.get(i - 1)
    if fim_ant is not None and fim_ant < inicios[i] + 0.5:
        c = max(c, min(fim_ant + 0.05, inicios[i]))
    # ajuste fino pelo som: se houver silêncio perto, a cena troca no fim dele (logo antes da próxima frase)
    j0, j1 = int(max(c - 0.9, 0) / QUADRO), int(min(inicios[i] + 0.6, total) / QUADRO)
    melhor, atual = None, None
    for j in range(j0, min(j1, len(silencioso))):
        if silencioso[j]:
            atual = (atual[0], j) if atual else (j, j)
            if not melhor or atual[1] - atual[0] > melhor[1] - melhor[0]:
                melhor = atual
        else:
            atual = None
    if melhor and (melhor[1] - melhor[0] + 1) * QUADRO >= 0.12:
        c = max(cortes[-1] + 0.3, (melhor[1] + 1) * QUADRO - 0.08)
    cortes.append(c)
cortes.append(total)

# 3b) ajuste fino de cada troca: transcreve só os ~8 s em volta e acha a 1ª palavra da cena seguinte
amostras16 = np.frombuffer(bruto16, np.int16).astype(np.float32) / 32768.0
for i in range(1, len(rot["cenas"])):
    a0, a1 = max(cortes[i] - 4.5, 0.0), min(cortes[i] + 4.5, total)
    trecho = amostras16[int(a0 * 16000): int(a1 * 16000)]
    sj, _ = modelo.transcribe(trecho, language=rot.get("idioma", "pt-BR")[:2], word_timestamps=True,
                              condition_on_previous_text=False)
    ws = [w for x in sj for w in (x.words or []) if norm(w.word)]
    antes = [norm(p) for p in rot["cenas"][i - 1]["narracao"].split() if norm(p)][-4:]
    depois = [norm(p) for p in rot["cenas"][i]["narracao"].split() if norm(p)][:4]
    alvo = antes + depois
    m2 = difflib.SequenceMatcher(None, alvo, [norm(w.word) for w in ws], autojunk=False)
    mapa = {a + k: b + k for a, b, n in m2.get_matching_blocks() for k in range(n)}
    prim = next((k for k in range(len(antes), len(alvo)) if k in mapa), None)
    ult = next((k for k in range(len(antes) - 1, -1, -1) if k in mapa), None)
    if prim is None:
        continue
    ini_prox = a0 + ws[mapa[prim]].start
    fim_ant = a0 + ws[mapa[ult]].end if ult is not None and mapa[ult] < mapa[prim] else ini_prox - 0.3
    novo = max(fim_ant + 0.02, ini_prox - 0.1) if fim_ant < ini_prox else ini_prox - 0.05
    # o silêncio entre as duas palavras, se houver, decide o ponto exato
    j0, j1 = int(fim_ant / QUADRO), int(ini_prox / QUADRO) + 1
    sil = [j for j in range(j0, min(j1, len(silencioso))) if silencioso[j]]
    if sil and prim != len(antes) and ult is not None:
        # a 1ª palavra da cena não foi reconhecida: troca no 1º silêncio depois do fim da cena anterior
        fim_run = sil[0]
        while fim_run + 1 in sil:
            fim_run += 1
        novo = (fim_run + 1) * QUADRO - 0.06
    elif sil:
        novo = min(ini_prox - 0.02, (sil[-1] + 1) * QUADRO - 0.06)
    if cortes[i - 1] + 0.3 < novo < cortes[i + 1] - 0.3:
        cortes[i] = novo

# 4) grava audio/NNN.wav
print("Trocas de cena conferidas uma a uma.")
(pasta / "audio").mkdir(exist_ok=True)
for i, c in enumerate(rot["cenas"]):
    a, b = int(cortes[i] * TAXA) * 2, int(cortes[i + 1] * TAXA) * 2
    with wave.open(str(pasta / "audio" / f"{num(c['n'])}.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(TAXA); w.writeframes(bruto48[a:b])
rot["narracao_unica"] = arquivo.name   # alinhar.py não põe pausa extra: as pausas já estão na sua narração
salvar_roteiro(pasta, rot)
if sem_par:
    print(f"ATENÇÃO: não reconheci a fala das cenas {sem_par}. Confira se a narração segue o roteiro nesses trechos.")
print(f"Pronto: {len(rot['cenas'])} trechos em audio/. Agora rode alinhar.py e render_remotion.py.")
