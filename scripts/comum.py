"""Funções usadas por todos os scripts da central."""
import json, os, subprocess, sys, time
from pathlib import Path

import requests
from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parent.parent
load_dotenv(RAIZ / ".env")
GEMINI = "https://generativelanguage.googleapis.com/v1beta"
# Nuvem do Claude Code: as chaves ficam nas configurações do ambiente e a rede as injeta nas chamadas.
NA_NUVEM = bool(os.getenv("CLAUDE_CODE_REMOTE"))
# O Whisper baixa o modelo pelo HTTP comum (o protocolo Xet do Hugging Face é bloqueado em algumas redes).
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")


def env(nome, padrao=None):
    v = os.getenv(nome, padrao)
    if (v is None or v == "") and NA_NUVEM and nome.endswith("_API_KEY"):
        return "injetada-pela-rede"   # valor de enfeite: a rede da nuvem troca pela chave real
    if v is None or v == "":
        sys.exit(f"Falta a variável {nome} no arquivo .env")
    return v


def pasta_do_video():
    if len(sys.argv) < 2:
        sys.exit(f"uso: python {Path(sys.argv[0]).name} producao/<pasta-do-video> [opções]")
    p = Path(sys.argv[1]).resolve()
    if not p.is_dir():
        sys.exit(f"Pasta não encontrada: {p}")
    for sub in ("brutas", "imagens", "audio", "clipes"):
        (p / sub).mkdir(exist_ok=True)
    return p


def salvar_roteiro(pasta, roteiro):
    (Path(pasta) / "roteiro.json").write_text(json.dumps(roteiro, ensure_ascii=False, indent=2), encoding="utf-8")


def ler_roteiro(pasta):
    return json.loads((pasta / "roteiro.json").read_text(encoding="utf-8"))


def salvar_json(caminho, dados):
    Path(caminho).write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")


def ler_estilo(nome):
    arq = RAIZ / "estilos" / f"{nome or 'realista'}.json"
    if not arq.exists():
        sys.exit(f"Estilo não encontrado: {arq.name}. Veja a pasta estilos/.")
    return json.loads(arq.read_text(encoding="utf-8"))


def dimensoes(formato):
    return (1080, 1920) if formato == "9:16" else (1920, 1080)


def num(n):
    return f"{int(n):03d}"


def duracao(arquivo):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                   "-of", "csv=p=0", str(arquivo)])
    return float(out.decode().strip())


def cenas_selecionadas(roteiro):
    """--cenas 3,5 refaz só essas cenas (apaga e gera de novo)."""
    if "--cenas" in sys.argv:
        alvo = {int(x) for x in sys.argv[sys.argv.index("--cenas") + 1].split(",")}
        return [c for c in roteiro["cenas"] if c["n"] in alvo], True
    return roteiro["cenas"], False


def gemini_post(caminho, corpo, tentativas=4, timeout=300):
    """POST na Gemini API com novas tentativas em erros temporários (429/5xx)."""
    chave = env("GEMINI_API_KEY")
    for i in range(tentativas):
        r = requests.post(f"{GEMINI}/{caminho}", headers={"x-goog-api-key": chave}, json=corpo, timeout=timeout)
        if r.status_code in (429, 500, 502, 503, 504) and i < tentativas - 1:
            espera = 20 * (i + 1)
            print(f"  Gemini respondeu {r.status_code}; tentando de novo em {espera}s...")
            time.sleep(espera)
            continue
        if r.status_code >= 400:
            sys.exit(f"Erro da Gemini API ({r.status_code}): {r.text[:600]}")
        return r.json()


def gemini_get(caminho):
    r = requests.get(f"{GEMINI}/{caminho}", headers={"x-goog-api-key": env("GEMINI_API_KEY")}, timeout=60)
    r.raise_for_status()
    return r.json()
