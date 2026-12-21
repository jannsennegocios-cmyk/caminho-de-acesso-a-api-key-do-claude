"""Motor profissional (Remotion): transições suaves, legendas animadas palavra por palavra,
vinheta, filtros de cor e barra de progresso conforme o estilo. Mais bonito e mais lento que o montar.py.
Uso: python scripts/render_remotion.py producao/<pasta> [--rascunho] [--amostra 12,95.5] (só quadros soltos, em segundos)
Saída: producao/<pasta>/video_final.mp4 (ou rascunho.mp4)
Para ajustar visualmente: cd remotion && npm run studio (abre o editor no navegador)."""
import shutil
from comum import *

pasta = pasta_do_video()
tl = json.loads((pasta / "timeline.json").read_text(encoding="utf-8"))
est = ler_estilo(tl["estilo"])
REM = RAIZ / "remotion"
if not (REM / "node_modules").exists():
    sys.exit("Rode antes: cd remotion && npm install")

job = REM / "public" / pasta.name
if job.exists():
    shutil.rmtree(job)
job.mkdir(parents=True)
for c in tl["cenas"]:
    for campo in ("imagem", "imagem_b", "clipe"):
        if c.get(campo):
            (job / c[campo]).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(pasta / c[campo], job / c[campo])
shutil.copy(pasta / tl["narracao"], job / tl["narracao"])
if tl.get("qr_imagem"):   # QR Code do Pix (cenas com "qr": true)
    (job / tl["qr_imagem"]).parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(pasta / tl["qr_imagem"], job / tl["qr_imagem"])
if tl.get("musica"):
    ext = Path(tl["musica"]).suffix
    shutil.copy(tl["musica"], job / f"musica{ext}")
    tl["musica"] = f"musica{ext}"

fonte_arquivo = None
mapa = RAIZ / "fontes" / "fontes.json"
if mapa.exists():
    nome = json.loads(mapa.read_text(encoding="utf-8")).get(est["legenda"]["fonte"])
    if nome and (RAIZ / "fontes" / nome).exists():
        shutil.copy(RAIZ / "fontes" / nome, job / nome)
        fonte_arquivo = nome
if not fonte_arquivo:
    print("Aviso: fonte do estilo não encontrada em fontes/. Rode: python scripts/baixar_fontes.py")

props = job / "props.json"
salvar_json(props, {"base": pasta.name, "timeline": tl, "estiloDados": est, "fonteArquivo": fonte_arquivo})
destino = pasta / ("rascunho.mp4" if "--rascunho" in sys.argv else "video_final.mp4")
cmd = ["npx", "remotion", "render", "src/index.ts", "Video", str(destino), f"--props={props}"]
if "--rascunho" in sys.argv:
    cmd += ["--scale=0.5", "--crf=28"]
navegador = os.getenv("REMOTION_BROWSER")
if not navegador:
    # Na nuvem do Claude Code já existe um Chromium; usá-lo evita baixar outro (download bloqueado lá).
    achados = sorted(Path("/opt/pw-browsers").glob("chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell"))
    navegador = str(achados[-1]) if achados else None
if navegador:
    cmd.append(f"--browser-executable={navegador}")
amostra = sys.argv[sys.argv.index("--amostra") + 1].split(",") if "--amostra" in sys.argv else None
try:
    if amostra:   # confere o visual em poucos segundos, sem renderizar o vídeo todo
        (pasta / "amostras").mkdir(exist_ok=True)
        for t in amostra:
            saida = pasta / "amostras" / f"{float(t):07.2f}.png"
            r = subprocess.run(["npx", "remotion", "still", "src/index.ts", "Video", str(saida), f"--props={props}",
                                f"--frame={round(float(t) * tl['fps'])}"] + cmd[cmd.index(f"--props={props}") + 1:],
                               cwd=REM, capture_output=True, text=True)
            if r.returncode:
                sys.exit(f"Falhou a amostra de {t} s:\n" + (r.stdout + r.stderr)[-3000:])
            print("amostra:", saida)
        sys.exit(0)
    print("Renderizando com Remotion (pode levar alguns minutos)...")
    subprocess.run(cmd, cwd=REM, check=True)
finally:
    shutil.rmtree(job, ignore_errors=True)
print("Vídeo pronto:", destino)
