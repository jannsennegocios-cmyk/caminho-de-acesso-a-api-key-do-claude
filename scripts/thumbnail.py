"""Thumbnail 1280x720: base gerada pelo Gemini (thumb_base.png) + título grande com contorno.
O texto vem de roteiro.json -> thumbnail.texto (3 a 5 palavras funcionam melhor).
Fonte: Anton por padrão (rode scripts/baixar_fontes.py uma vez); troque com "thumbnail": {"fonte": "Oswald"}.
Uso: python scripts/thumbnail.py producao/<pasta> [--lado esquerda|direita] [--sem-texto]"""
from PIL import Image, ImageDraw, ImageFont, ImageOps
from comum import *

pasta = pasta_do_video()
rot = ler_roteiro(pasta)
est = ler_estilo(rot.get("estilo"))
base = pasta / "thumb_base.png"
if not base.exists():
    base = pasta / "imagens" / "001.png"
img = ImageOps.fit(Image.open(base).convert("RGB"), (1280, 720), Image.LANCZOS)
texto = rot.get("thumbnail", {}).get("texto", "").upper()

if texto and "--sem-texto" not in sys.argv:
    mapa = RAIZ / "fontes" / "fontes.json"
    nomes = json.loads(mapa.read_text(encoding="utf-8")) if mapa.exists() else {}
    escolhida = nomes.get(rot.get("thumbnail", {}).get("fonte") or "Anton") or nomes.get(est["legenda"]["fonte"])
    caminho = str(RAIZ / "fontes" / escolhida) if escolhida else "DejaVuSans-Bold.ttf"
    if not escolhida:
        print("Aviso: rode python scripts/baixar_fontes.py para thumbnails com fonte profissional.")
    lado = sys.argv[sys.argv.index("--lado") + 1] if "--lado" in sys.argv else "esquerda"
    area_w = 700
    tam = 140
    while tam > 50:   # diminui até caber em no máximo 3 linhas
        fonte = ImageFont.truetype(caminho, tam)
        palavras, linhas, atual = texto.split(), [], ""
        for p in palavras:
            teste = (atual + " " + p).strip()
            if fonte.getlength(teste) <= area_w: atual = teste
            else: linhas.append(atual); atual = p
        linhas.append(atual)
        if len(linhas) <= 3: break
        tam -= 8
    # degradê escuro atrás do texto para dar leitura
    sombra = Image.new("L", (1280, 720), 0)
    ds = ImageDraw.Draw(sombra)
    for x in range(760):
        a = int(170 * (1 - x / 760))
        xx = x if lado == "esquerda" else 1279 - x
        ds.line([(xx, 0), (xx, 720)], fill=a)
    img = Image.composite(Image.new("RGB", (1280, 720), (0, 0, 0)), img, sombra)
    d = ImageDraw.Draw(img)
    altura = len(linhas) * int(tam * 1.05)
    y = (720 - altura) // 2
    destaque = est["legenda"]["destaque"]
    for i, linha in enumerate(linhas):
        x = 50 if lado == "esquerda" else 1230 - int(fonte.getlength(linha))
        cor = destaque if i == len(linhas) - 1 else "#FFFFFF"
        d.text((x, y), linha, font=fonte, fill=cor, stroke_width=max(4, tam // 14), stroke_fill="#000000")
        y += int(tam * 1.05)

destino = pasta / "thumb.jpg"
img.save(destino, quality=92)
print("Thumbnail pronta:", destino, f"({destino.stat().st_size // 1024} KB; o YouTube aceita até 2 MB)")
