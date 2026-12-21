"""Enquadramento e cor parcial dos desenhos a lápis (grátis, sem gerar imagens novas).
- enquadrar(img): acha o desenho no papel, centraliza e amplia até preencher o quadro, sempre na mesma
  proporção. Devolve a imagem e a "caixa" usada (para a pose B da mesma cena usar exatamente o mesmo corte).
- colorir(img): cor parcial "aquarelada": tinta marrom-escuro, sombras em azul suave, luzes em creme quente,
  e as partes que já eram coloridas (luz dourada, trigo) um pouco mais vivas. Não é colorido total.
Uso direto: python scripts/colorir.py entrada.png saida.png"""
import sys
import numpy as np
from PIL import Image, ImageFilter


def cor_do_papel(img):
    a = np.asarray(img.convert("RGB")).astype(np.float32)
    borda = np.concatenate([a[:12].reshape(-1, 3), a[-12:].reshape(-1, 3), a[:, :12].reshape(-1, 3), a[:, -12:].reshape(-1, 3)])
    return np.median(borda, axis=0)


def caixa_do_desenho(img, folga=0.07, zoom_max=1.15):
    """Caixa (x0, y0, x1, y1) na proporção da imagem, em volta do desenho, centralizada nele."""
    w, h = img.size
    a = np.asarray(img.convert("RGB").filter(ImageFilter.GaussianBlur(2))).astype(np.float32)
    dif = np.abs(a - cor_do_papel(img)).max(axis=2) > 60   # só a tinta: ignora luz suave e degradês
    cols = np.where(dif.mean(axis=0) > 0.004)[0]
    rows = np.where(dif.mean(axis=1) > 0.004)[0]
    if len(cols) < 10 or len(rows) < 10:
        return (0, 0, w, h)
    x0, x1, y0, y1 = cols[0], cols[-1], rows[0], rows[-1]
    bw, bh = (x1 - x0) * (1 + 2 * folga), (y1 - y0) * (1 + 2 * folga)
    prop = w / h
    if bw / bh < prop:
        bw = bh * prop
    else:
        bh = bw / prop
    bw = min(max(bw, w / zoom_max), w * 1.0)      # não amplia demais (perde nitidez) nem sai da imagem
    bh = bw / prop
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    cx = min(max(cx, bw / 2), w - bw / 2)
    cy = min(max(cy, bh / 2), h - bh / 2)
    return (round(cx - bw / 2), round(cy - bh / 2), round(cx + bw / 2), round(cy + bh / 2))


def enquadrar(img, tamanho, caixa=None, ajuste=None):
    """ajuste (opcional, por cena): {"zoom": 1.3, "y": -0.08, "x": 0} amplia e move o corte (fração da imagem)."""
    caixa = caixa or caixa_do_desenho(img)
    if ajuste:
        w, h = img.size
        x0, y0, x1, y1 = caixa
        z = ajuste.get("zoom", 1)
        bw, bh = (x1 - x0) / z, (y1 - y0) / z
        cx = (x0 + x1) / 2 + ajuste.get("x", 0) * w
        cy = (y0 + y1) / 2 + ajuste.get("y", 0) * h
        cx, cy = min(max(cx, bw / 2), w - bw / 2), min(max(cy, bh / 2), h - bh / 2)
        caixa = (round(cx - bw / 2), round(cy - bh / 2), round(cx + bw / 2), round(cy + bh / 2))
    # Margem de papel em volta (mesma em todas as cenas): o esfumado das bordas e o zoom das animações nunca
    # cortam o desenho, principalmente embaixo (pés, chão).
    W, H = tamanho
    s = MARGEM["escala"]
    dentro = img.crop(caixa).resize((round(W * s), round(H * s)), Image.LANCZOS)
    tela = Image.new("RGB", tamanho, PAPEL)
    # bordas do desenho se dissolvem no papel (sem moldura visível, mesmo em cenas escuras)
    m = round(min(dentro.size) * 0.07)
    mascara = Image.new("L", dentro.size, 0)
    mascara.paste(255, (m, m, dentro.width - m, dentro.height - m))
    mascara = mascara.filter(ImageFilter.GaussianBlur(m * 0.6))
    tela.paste(dentro, ((W - dentro.width) // 2, round(H * MARGEM["topo"])), mascara)
    return tela, caixa


PAPEL = (240, 230, 212)   # papel creme em volta de todos os desenhos


MARGEM = {"escala": 0.92, "topo": 0.03}   # desenho em 92% do quadro, com esfumado; sobra 3% em cima e 5% embaixo


# mapa de tons: (luminosidade, cor)
TONS = [(0, (44, 32, 36)), (70, (50, 66, 104)), (140, (96, 128, 166)), (190, (226, 184, 148)),
        (226, (244, 226, 200)), (255, (251, 244, 228))]


SATURACAO = {"cor": 0.28, "mono": 0.12}   # média de saturação de cada nível: todas as cenas ficam parecidas


def nivelar(img, alvo):
    """Ajusta a saturação média da imagem para o alvo (evita cenas que "estouram" ou ficam cinzas)."""
    hsv = np.asarray(img.convert("HSV")).astype(np.float32)
    media = hsv[..., 1].mean() / 255
    fator = min(max(alvo / max(media, 1e-3), 0.2), 2.5)
    hsv[..., 1] = np.clip(hsv[..., 1] * fator, 0, 255)
    return Image.fromarray(hsv.astype(np.uint8), "HSV").convert("RGB")


def colorir_nivel(img, nivel="cor"):
    """nivel "cor": aquarela visível; "mono": lápis sépia quase sem cor. Saturação igual dentro de cada nível."""
    base = colorir(img, lavagem=0.85 if nivel == "cor" else 0.3)
    return nivelar(base, SATURACAO[nivel])


def colorir(img, forca=0.85, lavagem=0.55):
    """Cor parcial: tinta marrom/azul, papel creme, e uma "aquarela" suave nas áreas sombreadas
    (céu azulado no alto, terra/pele quente embaixo). Partes já coloridas ficam mais vivas."""
    a = np.asarray(img.convert("RGB")).astype(np.float32)
    h, w = a.shape[:2]
    lum = a @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    xs = np.array([t[0] for t in TONS], dtype=np.float32)
    mapa = np.stack([np.interp(lum, xs, [t[1][k] for t in TONS]) for k in range(3)], axis=2)
    # aquarela: campo de cor suave que muda de cima (azul) para baixo (ocre), com manchas largas
    y = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    ceu, terra = np.array([150, 186, 214], np.float32), np.array([222, 170, 120], np.float32)
    campo = ceu * (1 - y) + terra * y
    rng = np.random.default_rng(7)
    ruido = Image.fromarray((rng.random((9, 16)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
    ruido = (np.asarray(ruido.filter(ImageFilter.GaussianBlur(40))).astype(np.float32) / 255 - 0.5)[..., None]
    campo = np.clip(campo + ruido * 50, 0, 255)
    # a aquarela entra só nos tons médios (sombreado do lápis), nunca na tinta nem no papel limpo
    meio = np.clip(1 - np.abs(lum - 170) / 70, 0, 1)[..., None] * lavagem
    base = a * (1 - forca) + mapa * forca
    tinta_sobre = base * (1 - meio) + (campo * (lum[..., None] / 200)) * meio
    mx, mn = a.max(axis=2), a.min(axis=2)
    sat = (mx - mn) / np.maximum(mx, 1)
    peso = np.clip((sat - 0.12) / 0.18, 0, 1)[..., None]
    viva = np.clip(lum[..., None] + (a - lum[..., None]) * 1.5, 0, 255)
    saida = tinta_sobre * (1 - peso) + viva * peso
    return Image.fromarray(np.clip(saida, 0, 255).astype(np.uint8))


if __name__ == "__main__":
    im = Image.open(sys.argv[1]).convert("RGB")
    colorir_nivel(enquadrar(im, im.size)[0], sys.argv[3] if len(sys.argv) > 3 else "cor").save(sys.argv[2])
